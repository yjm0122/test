# 지킬 기능 체크리스트 (keep)

기준: 지금 사이트(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22).
확인일: 2026-12-15, 로컬 `runserver 8040` + 저장소의 `bakerydemodb`(SQLite).
범위: 유저가 쓰는 화면과 외부 연동 API, 그리고 화면에 바로 안 보이는 결과. `/admin/`(관리 화면)은 넣지 않는다.
목표 판(Wagtail 8.1 · Django 6 · Python 3.12)으로 올린 뒤에도 아래가 그대로여야 한다.

"그대로"는 지금 동작 그대로라는 뜻이다. 이상해 보이는 동작도 고치지 않고 기대값으로 잡는다. (고칠지는 따로 정한다)

## 유저 화면

### 메뉴·공통
- [ ] 홈 `/`과 위 메뉴로 모든 화면에 간다. 메뉴는 6개다: Breads · Locations · Blog · Gallery · Contact Us · About. (`/about/`, 지금 모두 200)
- [ ] 현재 페이지의 메뉴 항목에 `active` 표시가 붙는다. (`navigation_tags.py:48`)
- [ ] 좁은 화면에서 ☰ 단추를 누르면 메뉴가 열리고, 다시 누르면 닫힌다.
      지금은 jQuery 1.12.4 + bootstrap.js 3.3.7이 한다 (`templates/includes/header.html:8`의 `data-toggle="collapse"`). JS를 바꾸면 가장 먼저 깨질 곳이다.
- [ ] 홈이 아닌 화면에 빵 부스러기 경로가 보이고, 홈에서는 숨긴다. (`templates/tags/breadcrumbs.html`, `navigation_tags.py:79-91`)
- [ ] 푸터에 아이콘 3개와 푸터 문구(`FooterText`)가 보인다. 아이콘은 FontAwesome 글꼴이다. (`templates/includes/footer.html`)
- [ ] 헤더 검색창이 `/search`로 보내고 301을 거쳐 `/search/?q=…`로 간다. (`header.html:15`)
- [ ] (코드만 있고 지금은 안 쓰임) 하위 메뉴 드롭다운 `data-toggle="dropdown"`. (`templates/tags/top_menu.html:7`)

### 홈
- [ ] 히어로: 사진 · 제목 · `hero_text` · CTA 문구와 링크(대상은 About)가 보인다. (`templates/base/home_page.html:7-25`)
- [ ] 홍보 영역(이미지 · 제목 · 문구)이 보인다. (`home_page.html:29-37`)
- [ ] 추천 구간 3개: Breads 하위 최대 4개 · Locations 하위 3개 · Blog 하위 6개. (`home_page.html:39-61, 80-97, 105-119`)
- [ ] 홈 본문 블록이 보인다. (`home_page.html:65-75`)

### 블로그
- [ ] 글 목록이 `date_published` 내림차순이다. 6개: The Great Icelandic Baking Show → Desserts with Benefits → Bread and Circuses → The Joy of (Baking) Soda → The Greatest Thing Since Sliced Bread → Tracking Wild Yeast. (`blog/models.py:170-175`)
- [ ] 목록 위쪽에 태그 목록이 나온다. 글이 달린 태그만 나온다(예: yeast 3, grain 2). 글이 없는 태그(pineapple 등)는 안 나온다. (`blog/models.py:213-219`)
- [ ] 태그를 누르면 `/blog/tags/<태그>/`로 가서 그 태그의 글만 남고, 위에 "Viewing all blog posts by <태그>"가 보인다. (`blog_index_page.html:8-14`)
- [ ] 태그 화면의 글 순서는 일반 목록과 다르다(정렬 없이 트리 순서). 예: yeast → Tracking Wild Yeast, Bread and Circuses, The Joy of (Baking) Soda. 이 순서를 그대로 잡는다. (`blog/models.py:206-210`)
- [ ] 없는 태그나 `/blog/tags/`는 302로 블로그 목록에 돌아오고, 없는 태그면 "There are no blog posts tagged with …" 메시지가 뜬다. (`blog/models.py:185-191`)
- [ ] 목록 카드에 사진 · 제목 · 소개글(15단어까지) · 게시일 · 저자가 보인다. (`blog_index_page.html:27-44`)
- [ ] 글 상세에 저자 사진과 이름 · 게시일 · 본문 · "Tagged with" 태그 링크가 보인다. (`templates/blog/blog_page.html:16-40`)

### 빵
- [ ] 빵 11개가 보이고, 목록은 `first_published_at` 내림차순이다. (`breads/models.py:182-184`)
- [ ] 빵마다 원산지(Origin)와 종류(Type)가 같은 값으로 보인다.
- [ ] 12개씩 쪽이 나뉘고, 이상한 `page` 값은 첫 쪽이나 마지막 쪽으로 처리된다(200). (`breads/models.py:195-204`)
- [ ] 상세에 사진 · 소개 · 본문이 보인다. 재료(Ingredients)는 재료가 있을 때만 나오고, 지금 DB는 재료 연결이 0건이라 안 보인다. (`bread_page.html:44-57`)

### 매장
- [ ] 매장 6개가 제목순으로 나온다. (`locations/models.py:114-119`)
- [ ] 목록 카드에 사진 · 제목 · 주소 · "Map" 링크(`https://google.com/maps/?q=<위도,경도>`)가 있다. (`locations_index_page.html:21-28`)
- [ ] 상세에 요일별 영업시간(42행)이 보이고, `Closed`인 요일(8건)은 "Closed"로 나온다. (`location_page.html:44-58`)
- [ ] 상세에 주소가 보이고, Google 지도가 위도 · 경도 · 제목 마커와 함께 뜬다. 키는 `GOOGLE_MAP_API_KEY`다. (`location_page.html:68-72, 88-109`)
- [ ] 영업 상태 문구는 "This location is currently open" / "Sorry, this location is currently closed" 두 가지다.
      시각 판정은 시간대 없는 `datetime.now()`를 쓴다. 테스트는 시각을 고정해서 확인한다. (`location_page.html:22-26`, `locations/models.py:185-197`)

### 갤러리
- [ ] 선택한 컬렉션(Bakeries)의 이미지 11장이 제목 캡션과 함께 나온다. (`gallery_tags.py:9-16`, `templates/tags/gallery.html`)

### 본문 블록 (모든 상세 화면 공통)
- [ ] 제목(h2~h4) · 문단 · 이미지(캡션 - 출처) · 인용문 블록이 렌더링된다. embed 블록은 지금 쓰는 곳이 0개다. (`base/blocks.py:8-67`, `templates/blocks/*.html`)

### 검색
- [ ] `/search/?q=<검색어>`가 블로그 글 · 빵 · 매장의 공개 페이지만 찾는다. (예: `bread` → 200)
- [ ] 결과에 종류 표시가 붙는다: "Blog post:" · "Location:" · 그 외는 "Bread"(콜론 없음). (`search_results.html:20-26`)
- [ ] 10개씩 나뉘지만 화면에 쪽 이동 링크는 없고 `?page=`로만 간다. (`search/views.py:48-55`)
- [ ] 결과 없음 "No results found", 검색어 없음 "You didn't search for anything!". (`search_results.html:33-37`)

### 문의
- [ ] `/contact-us/` 폼의 항목 5개: Subject · Your Name · Your Email(이메일 형식) · Purpose(드롭다운) · Body(여러 줄). 모두 필수다.
- [ ] 채워 보내면 감사 화면이 뜨고, 문구는 페이지의 `thank_you_text`다.
- [ ] 필수 항목을 비우면 오류가 보이고 전송되지 않는다.

### 그 밖의 화면
- [ ] 없는 주소는 404 화면을 보여 준다.

## 화면에 바로 안 보이는 결과
- [ ] **보낸 문의가 DB에 저장된다.** 지금 `wagtailforms_formsubmission`에 1건이 있다. (`base/models.py:342`)
- [ ] **문의 메일이 발송된다.** 제목 "Contact message from Wagtail Demo site", 보내는 `you@example.com`, 받는 `us@example.com`. dev · production 모두 콘솔 백엔드라 서버 콘솔에 출력된다. (`settings/dev.py:5`, `settings/production.py:31`)
- [ ] **검색하면 검색어와 횟수가 `Query`에 기록된다.** 원래 4건(chocolate · london · circus · bread)이다. (`search/views.py:38-41`)
      주의: 2부 조사 중 확인용 검색(`zzzqq`, `bread` 등)이 기록돼 지금 DB는 5건이다. 기준값은 원래의 4건으로 잡는다.
- [ ] **이미지 크기별 사본(rendition)이 만들어져 화면에 나온다.** 지금 사본 50개, 원본 37개. (`{% image fill-… %}` 전반)

## 외부 연동 API
- [ ] `/api/v2/pages/`가 페이지 30개를 돌려준다. 목록 항목은 `id` · `meta` · `title`이고,
      `meta`는 `type` · `detail_url` · `html_url` · `slug` · `first_published_at` · `locale`이다.
- [ ] 종류별 개수가 같다: BreadPage 11 · LocationPage 6 · BlogPage 6 ·
      HomePage · BreadsIndexPage · LocationsIndexPage · BlogIndexPage · GalleryPage · FormPage · StandardPage 각 1.
- [ ] 상세 응답(`/api/v2/pages/3/`)은 목록보다 항목이 많다: `show_in_menus` · `seo_title` · `search_description` · `alias_of` · `parent` 등.
- [ ] `detail_url` · `html_url`의 주소는 Site 설정의 호스트를 따른다(`http://127.0.0.1:8000/...`). 비교는 경로와 값은 엄격히, 호스트는 설정 값을 따르게 한다.
- [ ] `/api/v2/images/`가 이미지 37개를 돌려준다. 항목 `meta`는 `type` · `detail_url` · `tags` · `download_url`(예: `/media/original_images/roberta_johnson.jpeg`). 예제 ID는 8이고, 1번은 404다.
- [ ] `/api/v2/documents/`는 0개다.
- [ ] 페이지 ID 1(루트)은 404, ID 3은 200이다.
- [ ] 필터가 지금처럼 동작한다. 200: `type=blog.BlogPage` · `search=bread` · `order=-title` · `slug=breads` · `locale=en`. 400: `limit=21` · `offset=-1`.
- [ ] `fields=origin,bread_type` 같은 추가 항목은 지금 400이다. 올린 뒤에도 같은 400이어야 "그대로"다.

## 데이터
- [ ] DB의 페이지와 이미지가 그대로다. 개수뿐 아니라 각 페이지의 제목 · slug · 게시일이 같다.
      올리기 전에 `bakerydemodb`를 복사해 기준으로 둔다.

## 넣지 않은 것 (이유)
- `/sitemap.xml`: 호스트가 로컬 값(`127.0.0.1:8000`)이다. 외부에서 쓰는 곳이 있으면 그때 넣는다.
- 리다이렉트 · 검색 추천 · 문서: DB에 0건이라 지금 쓰이지 않는다.
- 언어 전환: 설정에 en · de · ar가 있지만 템플릿에 전환이 없고 DB 로케일은 `en` 하나다.
- `/test404/` · `/test500/` · `favicon.ico`: `DEBUG`일 때만 있다.
- 빵 쪽나눔 링크 조건(빵 개수 기준)과 `?page=&page=N` 꼴 주소: 이상한 동작이라 기능으로 고정하지 않는다. 4부에서 고칠지 따로 정한다. (`breads_index_page.html:41`, `pagination.html:19`)
- 헤더 돋보기 아이콘(`<a href="#">`): 하는 일을 확인하지 못했다. 확인한 뒤에 넣는다. (`header.html:17`)
