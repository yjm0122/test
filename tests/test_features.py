"""유지할 기능 고정 테스트 (harness/CONTRACT.md K01~K36).

기대값 = 2022 원본(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)이 실제로 낸 값이다.
파일은 tests/expected/features.json 한 개다. 이 테스트는 그 파일을 읽기만 한다.

기대값을 새로 뽑을 때(원본 환경 .venv 에서만): CAPTURE=1 로 돌리면 비교 대신 JSON 을 낸다.
CAPTURE_TO=<파일> 을 함께 주면 그 파일에 쓴다(이미 있으면 덮어쓰지 않는다). 없으면 표준 출력에 낸다.
검증용으로 다른 폴더의 기대값을 읽으려면 EXPECTED_DIR=<폴더> 를 준다.

원본과 새 판 양쪽에서 돌도록 Django 테스트 클라이언트 · 표준 라이브러리만 쓴다.
"""
import contextlib
import html as htmllib
import io
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from unittest import mock

from django.core import mail
from django.core.management import call_command
from django.test import TestCase, override_settings

try:
    from wagtail.models import Page
except ImportError:  # 2022 원본
    from wagtail.core.models import Page
try:
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # 2022 원본
    from wagtail.search.models import Query
from wagtail.images import get_image_model

HERE = os.path.dirname(os.path.abspath(__file__))
EXPECTED_PATH = os.path.join(
    os.environ.get('EXPECTED_DIR') or os.path.join(HERE, 'expected'), 'features.json')
CAPTURE = os.environ.get('CAPTURE') == '1'

_captured = {}
_expected = None


def _norm(value):
    """JSON 으로 한 번 오갔다 와서 튜플 · 키 순서 같은 차이를 없앤다."""
    return json.loads(json.dumps(value, ensure_ascii=False))


def tearDownModule():
    if CAPTURE:
        import sys
        # 항목마다 한 줄(안쪽은 한 줄로 줄임): 사람이 항목 단위로 읽고, 파일이 너무 커지지 않게
        lines = ['  %s: %s' % (json.dumps(k, ensure_ascii=False),
                                json.dumps(_captured[k], ensure_ascii=False, sort_keys=True, separators=(',', ':')))
                 for k in sorted(_captured)]
        text = '{\n' + ',\n'.join(lines) + '\n}\n'
        target = os.environ.get('CAPTURE_TO')
        if target:
            if os.path.exists(target):  # 기대값은 한 번 쓰면 덮어쓰지 않는다
                raise RuntimeError('이미 있는 파일이라 덮어쓰지 않는다: %s' % target)
            os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
            with open(target, 'w', encoding='utf-8', newline='\n') as fh:
                fh.write(text)
            text = '기대값을 썼다: %s\n' % target
        else:
            text = '\n@@CAPTURE@@\n' + text
        sys.stdout.buffer.write(text.encode('utf-8'))  # 윈도우 콘솔 인코딩(cp949)과 무관하게 UTF-8로 낸다
        sys.stdout.flush()


# ---------- 화면에서 읽어 내는 도구 ----------

def visible_text(markup):
    markup = re.sub(r'(?is)<(script|style)\b.*?</\1>', ' ', markup)
    markup = re.sub(r'(?s)<!--.*?-->', ' ', markup)
    markup = re.sub(r'(?s)<[^>]+>', ' ', markup)
    return re.sub(r'\s+', ' ', htmllib.unescape(markup)).strip()


def heads(markup):
    return [visible_text(m) for m in re.findall(r'(?is)<h[1-4]\b[^>]*>(.*?)</h[1-4]>', markup)]


def digest(response):
    """화면 하나를 사람이 읽을 만큼 + 어긋남을 잡을 만큼 줄인 값."""
    body = response.content.decode('utf-8', 'replace')
    import hashlib
    links = re.findall(r'(?is)<a\b[^>]*?href="([^"]*)"[^>]*>(.*?)</a>', body)
    link_list = [[h, visible_text(t)] for h, t in links]
    title = re.search(r'(?is)<title>(.*?)</title>', body)
    return {
        'status': response.status_code,
        'title': visible_text(title.group(1)) if title else None,
        'headings': heads(body),
        'images': len(re.findall(r'(?i)<img\b', body)),
        'links': len(link_list),
        'links_sha1': hashlib.sha1(json.dumps(link_list, ensure_ascii=False).encode()).hexdigest(),
        'text_sha1': hashlib.sha1(visible_text(body).encode()).hexdigest(),
        'words': len(visible_text(body).split()),
    }


def menu_items(markup):
    return [
        {'classes': c.split(), 'href': h, 'text': visible_text(t)}
        for c, h, t in re.findall(
            r'<li class="presentation ([^"]*)">\s*<a href="([^"]*)"[^>]*>(.*?)</a>', markup, re.S)
    ]


def fixed_now(year, month, day, hour, minute):
    """locations.models 의 datetime.now() 를 고정한다(시간대 없는 지금 시각)."""
    when = datetime(year, month, day, hour, minute)
    patcher = mock.patch('bakerydemo.locations.models.datetime')
    fake = patcher.start()
    fake.now.return_value = when
    return patcher


class SiteTestCase(TestCase):
    """픽스처 데이터(load_initial_data)를 채운 사이트. 미디어는 임시 폴더에 둔다."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix='bakerydemo-media-')
        cls._override = override_settings(MEDIA_ROOT=cls._media)
        cls._override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command('load_initial_data')

    # 기대값과 비교한다(CAPTURE=1 이면 모아서 출력만 한다)
    def fact(self, key, value):
        global _expected
        value = _norm(value)
        if CAPTURE:
            _captured[key] = value
            return
        if _expected is None:
            with open(EXPECTED_PATH, encoding='utf-8') as fh:
                _expected = json.load(fh)
        self.assertIn(key, _expected, '기대값 파일에 없는 항목: %s' % key)
        self.assertEqual(value, _expected[key], '2022 원본과 다르다: %s' % key)

    def get(self, url, **kw):
        return self.client.get(url, **kw)

    def live_page_urls(self):
        urls = []
        for page in Page.objects.live().exclude(depth=1).order_by('path'):
            if page.url:
                urls.append(page.url)
        return urls


class MenuAndCommonTests(SiteTestCase):
    def test_k01_k02_menu_and_active(self):
        # K01 메뉴 6개, K02 현재 페이지 메뉴에 active
        home = self.get('/').content.decode()
        items = menu_items(home)
        self.fact('K01.menu', [[i['text'], i['href']] for i in items])
        active = {}
        for url in ['/'] + [i['href'] for i in items]:
            active[url] = [i['text'] for i in menu_items(self.get(url).content.decode())
                           if 'active' in i['classes']]
        self.fact('K02.active_by_page', active)

    def test_k03_mobile_menu_button(self):
        # K03 ☰ 단추(부트스트랩 collapse)와 스크립트 파일
        home = self.get('/').content.decode()
        scripts = [s.split('?')[0].rsplit('/', 1)[-1] for s in re.findall(r'<script[^>]+src="([^"]+)"', home)]
        self.fact('K03.toggle', {
            'button': 'data-toggle="collapse"' in home and 'data-target="#main-navigation"' in home,
            'nav_id': 'id="main-navigation"' in home,
            'scripts': scripts,
        })

    def test_k04_breadcrumbs(self):
        # K04 홈이 아닌 화면에 빵 부스러기, 홈에서는 숨김
        out = {}
        for url in ['/'] + self.live_page_urls():
            body = self.get(url).content.decode()
            m = re.search(r'(?s)<ol class="breadcrumb">(.*?)</ol>', body)
            out[url] = visible_text(m.group(1)) if m else None
        self.fact('K04.breadcrumbs', out)

    def test_k05_footer(self):
        # K05 푸터 아이콘 · 문구
        body = self.get('/').content.decode()
        m = re.search(r'(?is)<footer\b.*?</footer>', body) or re.search(r'(?is)<div class="footer.*', body)
        footer = m.group(0) if m else ''
        self.fact('K05.footer', {
            'text': visible_text(footer),
            'icons': re.findall(r'class="([^"]*\bfa[ -][^"]*)"', footer),
        })

    def test_k06_header_search(self):
        # K06 헤더 검색창이 /search 로 보내고 301 을 거쳐 /search/?q= 로 간다
        body = self.get('/').content.decode()
        form = re.search(r'(?is)<form[^>]*class="search".*?</form>', body)
        r = self.get('/search?q=bread')
        self.fact('K06.header_search', {
            'form_action': re.search(r'action="([^"]*)"', form.group(0)).group(1) if form else None,
            'redirect': [r.status_code, r['Location'] if r.status_code in (301, 302) else None],
        })

    def test_k30_not_found(self):
        # K30 없는 주소는 404 화면
        self.fact('K30.not_found', digest(self.get('/no-such-page/')))


class PageScreenTests(SiteTestCase):
    """K07·K08·K12~K19·K21·K22: 모든 공개 페이지 화면. 매장 영업 문구가 시각에 따라 달라서 월요일 12:00 으로 고정."""

    def test_all_pages(self):
        patcher = fixed_now(2022, 4, 11, 12, 0)
        try:
            urls = ['/'] + self.live_page_urls()
            self.fact('pages.urls', urls)
            self.fact('pages.digest', {u: digest(self.get(u)) for u in urls})
        finally:
            patcher.stop()

    def test_k20_location_open_closed(self):
        # K20 영업 중 / 닫음 문구 두 가지
        urls = [u for u in self.live_page_urls() if u.startswith('/locations/') and u != '/locations/']
        out = {}
        for label, moment in [('월 12:00', (2022, 4, 11, 12, 0)), ('월 03:00', (2022, 4, 11, 3, 0)),
                              ('일 12:00', (2022, 4, 10, 12, 0))]:
            patcher = fixed_now(*moment)
            try:
                for u in urls:
                    text = visible_text(self.get(u).content.decode())
                    out.setdefault(u, {})[label] = [
                        'This location is currently open' in text,
                        'Sorry, this location is currently closed' in text,
                    ]
            finally:
                patcher.stop()
        self.fact('K20.status_by_time', out)

    def test_k18_k19_location_detail(self):
        # K18 영업시간 표 · Closed 행, K19 주소 · 지도
        patcher = fixed_now(2022, 4, 11, 12, 0)
        try:
            urls = [u for u in self.live_page_urls() if u.startswith('/locations/') and u != '/locations/']
            out = {}
            for u in urls:
                body = self.get(u).content.decode()
                rows = re.findall(r'(?s)<time\b[^>]*class="location-time".*?</time>', body)
                out[u] = {
                    'rows': [visible_text(r) for r in rows],
                    'closed': sum('Closed' in visible_text(r) for r in rows),
                    'map_marker_lat_lng': re.findall(r'(?:lat|lng)\w*\s*[:=]\s*(-?\d+\.\d+)', body)[:4],
                    'google_map_key_used': 'maps.googleapis.com' in body or 'maps.google.com' in body,
                }
            self.fact('K18_K19.locations', out)
        finally:
            patcher.stop()

    def test_k15_bread_pagination(self):
        # K15 쪽 나눔과 이상한 page 값
        out = {}
        for q in ['', '?page=1', '?page=2', '?page=999', '?page=abc', '?page=0']:
            out['/breads/' + q] = digest(self.get('/breads/' + q))
        self.fact('K15.bread_pages', out)


class BlogTests(SiteTestCase):
    def test_k08_to_k11_blog_and_tags(self):
        # K08 목록 정렬, K09 태그 목록, K10 태그 화면 순서, K11 없는 태그
        index = self.get('/blog/')
        tag_links = sorted(set(re.findall(r'href="(/blog/tags/[^"]+)"', index.content.decode())))
        out = {'index': digest(index), 'tag_links': tag_links, 'tags': {}}
        for link in tag_links:
            r = self.get(link, follow=True)  # 링크가 슬래시 없이 끝나 301 을 거친다. 따라간 뒤의 화면을 본다
            out['tags'][link] = dict(digest(r), redirects=[[u, c] for u, c in r.redirect_chain])
        r = self.get('/blog/tags/')
        out['tags_root'] = [r.status_code, r['Location'] if r.status_code == 302 else None]
        r = self.get('/blog/tags/no-such-tag/')
        out['missing_tag'] = [r.status_code, r['Location'] if r.status_code == 302 else None]
        r2 = self.get('/blog/tags/no-such-tag/', follow=True)
        out['missing_tag_followed_message'] = 'There are no blog posts tagged with' in r2.content.decode()
        self.fact('K08_K11.blog', out)


class SearchTests(SiteTestCase):
    def test_k23_k24_k28_search(self):
        # K23 검색 범위, K24 결과 표시 · 쪽 · 빈 결과, K28 Query 기록
        out = {}
        for q in ['bread', 'chocolate', 'london', 'circus', 'zzzqq', 'baking', 'bread&page=2', 'bread&page=99']:
            url = '/search/?q=' + q
            r = self.get(url)
            body = r.content.decode()
            out[url] = dict(
                digest(r),
                result_labels=re.findall(r'(Blog post:|Location:|Bread)', visible_text(body)),
                empty_message='No results found' in body,
            )
        no_q = self.get('/search/')
        out['/search/'] = dict(digest(no_q), nothing_message="You didn't search for anything!" in no_q.content.decode())
        self.fact('K23_K24.search', out)
        self.fact('K28.query_log', sorted(
            [q.query_string, int(q.hits)] for q in Query.objects.all()))


class ContactTests(SiteTestCase):
    def _form(self):
        body = self.get('/contact-us/').content.decode()
        fields = []
        for tag, attrs in re.findall(r'(?is)<(input|select|textarea)\b([^>]*)>', body):
            name = re.search(r'name="([^"]*)"', attrs)
            if not name or name.group(1) == 'csrfmiddlewaretoken':
                continue
            fields.append({
                'tag': tag.lower(),
                'name': name.group(1),
                'type': (re.search(r'type="([^"]*)"', attrs) or [None, None])[1],
                'required': ' required' in attrs,
            })
        return body, fields

    def test_k25_form_fields(self):
        # K25 폼 항목 5개 · 모두 필수
        body, fields = self._form()
        fields = [f for f in fields if f['name'] not in ('q',)]
        self.fact('K25.form_fields', fields)

    def test_k25_k26_k27_submit(self):
        # K25 비우면 오류, 채우면 감사 화면 / K26 저장 / K27 메일
        from django.apps import apps
        Submission = apps.get_model('wagtailforms', 'FormSubmission')
        body, fields = self._form()
        fields = [f for f in fields if f['name'] != 'q']
        empty = self.client.post('/contact-us/', {})
        self.fact('K25.empty_post', {
            'status': empty.status_code,
            'has_error': 'This field is required' in empty.content.decode(),
            'saved': Submission.objects.count(),
            'mails': len(mail.outbox),
        })
        data = {}
        for f in fields:
            if f['type'] == 'email':
                data[f['name']] = 'tester@example.com'
            elif f['tag'] == 'select':
                m = re.search(r'(?is)<select[^>]*name="%s".*?<option[^>]*value="([^"]+)"' % f['name'], body)
                data[f['name']] = m.group(1)
            else:
                data[f['name']] = 'hello ' + f['name']
        ok = self.client.post('/contact-us/', data)
        saved = Submission.objects.all()
        self.fact('K25_K26.valid_post', {
            'status': ok.status_code,
            'thank_you_digest': digest(ok),
            'saved': saved.count(),
            'saved_form_data_keys': sorted(json.loads(saved[0].form_data).keys()) if saved else None,
        })
        self.fact('K27.mail', [
            {'subject': m.subject, 'from': m.from_email, 'to': list(m.to)} for m in mail.outbox])


class ApiAndDataTests(SiteTestCase):
    API_URLS = [
        '/api/v2/pages/', '/api/v2/pages/3/', '/api/v2/pages/1/',
        '/api/v2/images/', '/api/v2/images/8/', '/api/v2/images/1/', '/api/v2/documents/',
        '/api/v2/pages/?type=blog.BlogPage', '/api/v2/pages/?search=bread',
        '/api/v2/pages/?order=-title', '/api/v2/pages/?slug=breads', '/api/v2/pages/?locale=en',
        '/api/v2/pages/?offset=20', '/api/v2/pages/?type=breads.BreadPage',
        '/api/v2/pages/?type=locations.LocationPage',
        '/api/v2/pages/?limit=21', '/api/v2/pages/?offset=-1',
        '/api/v2/pages/?type=breads.BreadPage&fields=origin,bread_type',
    ]

    def test_k31_to_k35_api(self):
        out = {}
        for url in self.API_URLS:
            r = self.get(url)
            try:
                payload = json.loads(r.content)
            except ValueError:
                payload = r.content.decode()[:200]
            out[url] = {'status': r.status_code, 'body': payload}
        self.fact('K31_K35.api', out)

    def test_k36_data_and_images(self):
        # K34 이미지 개수, K36 페이지 · 이미지 데이터, K29 크기별 사본
        pages = [
            [p.id, p.title, p.slug, p.url_path, p.first_published_at.isoformat() if p.first_published_at else None,
             p.live, p.specific_class.__name__]
            for p in Page.objects.order_by('path')
        ]
        Image = get_image_model()
        images = [[i.id, i.title, i.width, i.height, os.path.basename(i.file.name)] for i in Image.objects.order_by('id')]
        self.fact('K36.pages', pages)
        self.fact('K36.images', images)

    def test_k29_renditions(self):
        # 모든 공개 화면을 연 뒤 만들어진 이미지 크기별 사본 수
        from wagtail.images.models import Rendition
        patcher = fixed_now(2022, 4, 11, 12, 0)
        try:
            for u in ['/'] + self.live_page_urls():
                self.get(u)
        finally:
            patcher.stop()
        self.fact('K29.rendition_filters', sorted(
            {r.filter_spec for r in Rendition.objects.all()}))
        self.fact('K29.rendition_count_after_all_pages', Rendition.objects.count())
