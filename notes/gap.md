# 차이 분석 (gap) — 올리기를 막는 것과 깨질 위험

목표 판: Wagtail 8.1 · Django 6 · Python 3.12.
지금 판: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 · Pillow 9.5.0 (설치 38개, `lock-2022.txt` 기준).
조사일: 2026-12-15. 설치하거나 고치지 않고 읽기만 했다. 아직 올려 보지 않았다.

## 근거로 읽은 것
- 설치된 판: `kituv.py pip list -p .venv` (시스템에 `py -3.12`가 없어 `.tools`의 Python 3.12.16으로 실행)
- 요구 범위: PyPI 메타데이터, Wagtail 8.1 wheel의 파일 목록(열어 보기만 함)
- 공식 문서: Upgrading Wagtail의 지원 표, Wagtail 3.0~8.1 릴리스 노트, Django 5.0~6.1 릴리스 노트

## 목표 판 결정
- Wagtail 8.1은 Django 5.2 · 6.0 · 6.1, Python 3.11~3.15를 지원한다. (지원 표)
- 8.1.1은 2026-12-07 릴리스라 잠금 기준일(2026-12-05, `setup/kit.json`)에 걸려 8.1이 상한이다.
- 공식 문서는 한 번에 한 feature release씩 올리라고 권한다. "한 번에 올린다"는 이 권고를 벗어나는 선택이라 아래 데이터 위험이 커진다.

표시: **확정** = 코드·메타데이터·릴리스 노트로 확인, **추측** = 직접 확인하지 못함.
이 작업은 서버가 시작하지 못하는 문제(`wagtail.core`, 패널, `wagtailfontawesome`, `modeladmin`, 마이그레이션 import)가 가장 앞에 있어서, `keep.md`의 모든 항목이 "서버가 뜨는 것"에 달려 있다.

| 구분 | 막는 것 · 위험 | 근거 | 영향받는 keep 항목 | 확실도 |
|---|---|---|---|---|
| 패키지 | `wagtail>=2.16,<2.17`이 8.1(Python≥3.11, Django≥5.2)을 막음 | `requirements/base.txt:3`, PyPI wagtail 8.1 | 전부 | 확정 |
| 패키지 | `Django>=4.0,<4.1`이 8.1의 `Django>=5.2`와 충돌. Django 6.0·6.1은 Python 3.12 이상 필요 | `base.txt:1`, Django 6.0 노트 | 전부 | 확정 |
| 패키지 | 8.1이 같이 올릴 범위를 요구: modelcluster `>=6.5,<7`(설치 5.3), treebeard `>=4.8,<6`(4.7.1), taggit `>=5.0,<7`(2.1.0), DRF `>=3.18`(3.15.1), django-filter `>=23.3`(21.1), draftjs_exporter `>=7.3,<8`(2.1.7), beautifulsoup4 `>=4.13.3`(4.9.3), Willow `>=1.11`(1.4.1). 하나씩 올릴 수 없음 | PyPI wagtail 8.1 `requires_dist`, `pip list` | 전부 | 확정 |
| 패키지 | `django-taggit` 최신 7.0.0(2026-11-02)은 8.1의 `<7`에 걸려 못 씀 → 6.1.0 사용. `django-treebeard`도 최신 7.0.3 대신 5.x(5.3.1) | PyPI taggit · treebeard | 블로그 태그 | 확정 |
| 패키지 | 8.1에서 새로 들어오는 의존: `django-ninja`, `pydantic`, `laces`, `django-tasks`, `modelsearch`, `swapper`, `django-permissionedforms`. 설치와 동작은 해 보지 않음 | PyPI wagtail 8.1 `requires_dist` | 전부 | 설치·동작은 추측 |
| 패키지 | `Pillow` 9.5.0: 8.1은 `>=9.1.0`(상한 없음)이라 2.16이 묶던 Pillow<10 문제는 사라짐. 최신 13.0.0은 Python≥3.11. 9.5→13에서 사본 이미지 결과가 달라질지는 못 봄 | PyPI, 1부 문제 표 | 이미지 사본, 갤러리, 홈 | 요구 범위는 확정, 화면 영향은 추측 |
| 패키지 | `wagtailfontawesome` 1.1.4(최신 1.2.1, 2020년 이후 갱신 없음, 후속 패키지 없음). `wagtail_hooks.py`가 `from wagtail.core import hooks`와 `from pkg_resources import ...`를 씀 → 8.1에는 `wagtail/core`가 없어 앱 로드 시 ImportError | `.venv/.../wagtailfontawesome/wagtail_hooks.py`, 8.1 wheel에 `wagtail/core/` 없음, `settings/base.py:65` | 전부 | 확정 |
| 패키지 | `wagtail.contrib.modeladmin`이 6.0에서 제거됨. 8.1 wheel에도 없어서 `INSTALLED_APPS`에서 시작 실패. 대안은 `wagtail-modeladmin 2.5.0`(`Wagtail>=7.0`)이나 스니펫으로 이전 | `settings/base.py:57`, `base/wagtail_hooks.py:1`, Wagtail 6.0 노트 | 전부(관리 화면은 범위 밖) | 확정, 대체품의 8.1 동작은 추측 |
| 패키지 | `setuptools==81.0.0` 고정. 82부터 `pkg_resources`가 wheel에 없음. 이걸 쓰는 `wagtailfontawesome`과 `django-debug-toolbar` 3.8.1이 새 환경(최신 setuptools)에서 깨짐 | `setup/lock-2022.txt:2`, setuptools 82 · 83 · 84 wheel 목록, `debug_toolbar/__init__.py` | 전부 | 확정 |
| 패키지 | `django-debug-toolbar<4`(설치 3.8.1). 최신 8.0.0은 Django≥5.2. 항상 켜져 있음 | `base.txt:6`, `settings/base.py:66,78`, `urls.py:6,20` | 전부 | 핀은 확정, 8.0 동작은 추측 |
| 패키지 | `django-dotenv` 1.4.1(최신 1.4.2, 2017). 소스는 `os`, `re`, `sys`, `warnings`만 import해서 3.12에서도 돌 가능성이 높음. 실행은 안 해 봄 | `manage.py:9`, `wsgi.py:16`, `.venv/.../dotenv.py` | 전부 | 추측 |
| 패키지 | 운영용 핀이 모두 낡음: `whitenoise<5.1`, `django-storages<1.9`(최신 1.14.6의 Django 분류는 5.1까지), `dj-database-url==0.4.1`, `boto3==1.9.189`, `google-cloud-storage==1.20.0`, `django-redis==5.2.0`, `django_cache_url==2.0.0`, `elasticsearch==5.5.3`, `uwsgi<2.1`. `requirements.txt`가 production을 포함해 한 번에 풀려면 모두 걸림 | `requirements/production.txt`, PyPI 최신판 | 직접 영향은 낮음(로컬은 SQLite) | 핀은 확정, 호환은 추측 |
| 코드 | `wagtail.core` import가 5.0에서 삭제됨(3.0에서 `wagtail`로 이동) | `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:13`, `breads/models.py:10-11`, `locations/models.py:9-11`, `search/views.py:5`, `urls.py:9`, `navigation_tags.py:3`, `load_initial_data.py:8` 등 | 전부(서버가 안 뜸) | 확정 |
| 코드 | `wagtail.admin.edit_handlers`와 패널 `StreamFieldPanel` · `ImageChooserPanel` · `SnippetChooserPanel`이 5.0에서 삭제됨(`FieldPanel` 하나로 통합). 8.1의 `wagtail/images/edit_handlers.py`에는 `ImageChooserPanel`이 없음 | `base/models.py:8-15,19,60,129,253-277,320-321,356-357`, `blog/models.py:14-16,38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170`, Wagtail 3.0 · 5.0 노트, 8.1 wheel | 전부 | 확정 |
| 코드 | `from wagtail.search.models import Query`: 8.1에서 `Query`는 `wagtail.contrib.search_promotions.models`에 있고 `wagtail.search.models`에는 `IndexEntry`만 있음 | `search/views.py:6`, 8.1 wheel, Wagtail 5.0 · 6.0 노트 | 검색, 검색어 기록 | 확정 |
| 코드 | 검색 백엔드 `elasticsearch5`가 없음(8.1에는 elasticsearch 7 · 8 · 9와 opensearch 2 · 3). `ELASTICSEARCH_ENDPOINT`를 설정한 운영에서만 해당. 로컬 `database` 백엔드는 있음 | `settings/production.py:54`, 8.1 wheel, Wagtail 6.0 노트 | 검색(운영만) | 확정 |
| 코드 | `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE`가 Django 5.1에서 제거됨 → `STORAGES`로 바꿔야 하고, 그대로 두면 정적 파일 압축·해시와 S3·GCS 저장이 조용히 기본값으로 바뀔 수 있음 | `settings/production.py:92,101,110`, Django 5.1 노트 | 이미지 표시(운영만) | 제거는 확정, 증상은 추측 |
| 코드 | `USE_L10N = True`: Django 5.0에서 제거. 설정이 남아 있어 에러가 날지는 못 봄 | `settings/base.py:152`, Django 5.0 노트 | 없음(낮음) | 제거는 확정, 증상은 추측 |
| 코드 | `DEFAULT_AUTO_FIELD`의 기본값이 Django 6.0에서 `BigAutoField`로 바뀜. 프로젝트가 `AutoField`를 명시해서 영향은 없음 | `settings/base.py:91`, Django 6.0 노트 | 데이터(안전) | 확정 |
| 코드 | v2 API: 8.1에서 "변경 없이 지원"이고 8.2부터 경고, 9.0에서 제거 예정. `api.py`가 쓰는 파일은 모두 8.1에 있음. 응답 값이 같은지는 DRF 3.15→3.18, django-filter 21→26 때문에 보장 못 함 | `api.py:1-4`, 8.1 노트, 8.1 wheel | API 전부 | 존재는 확정, 값 동일성은 추측 |
| 코드 | 마이그레이션 파일 16개가 `wagtail.core.blocks` · `wagtail.core.fields`를 import함 → `migrate` · `makemigrations`가 ImportError. 마이그레이션 수정이 필요한데, 그러면 "DB 데이터 그대로"를 직접 검증해야 함 | `base/migrations/0001_initial.py:8-11,58` 외 15개, 마이그레이션 파일 20개 | 데이터 전부 | 확정 |
| 템플릿 | `{% load wagtailfontawesome %}` + `{% fontawesome_css %}`가 패키지에 의존. 패키지를 빼면 base 템플릿 오류로 모든 화면이 500이 될 수 있음 | `templates/includes/head.html:30-31` | 모든 화면, 푸터 · 빵 부스러기 아이콘 | 의존은 확정, 500 여부는 추측 |
| 템플릿 | 템플릿 변수 `self`(`self.get_verbose_name`, `self.image` 등)가 8.1에서도 컨텍스트에 있는지 확인하지 못함 | `templates/base.html:7,12`, `locations/location_page.html:14`, `blog/blog_page.html:6`, `base/gallery_page.html:5` | 매장 · 블로그 · 갤러리 히어로, body 클래스 | 추측 |
| 템플릿 | `{% load wagtailuserbar %}`: 8.1에서 `wagtail/admin/templatetags/wagtailuserbar.py`로 있음 | `templates/base.html:1,8`, 8.1 wheel | 모든 화면(낮음) | 위치는 확정, 동작은 추측 |
| 템플릿 | Django 5 · 6에서 제거된 `length_is` 같은 필터는 쓰지 않음 | `bakerydemo/**/*.html` 검색 결과 없음 | 없음 | 확정(안전) |
| 프런트 | jQuery 1.12.4 · bootstrap.js 3.3.7 · html5shiv · respond는 정적 파일로 그대로 서빙돼 업그레이드와 무관하게 돎. 지원 끝난 JS라는 보안 이슈는 별개 | `templates/base.html:42-43`, `includes/head.html:46-47`, `static/js/` | ☰ 메뉴(유지 대상) | 낮음, 실제 동작은 추측 |
| 프런트 | FontAwesome CSS의 출처가 `wagtailfontawesome` 패키지의 정적 파일 → 패키지를 빼면 CSS를 따로 두어야 함 | `head.html:30-31`, 설치된 `wagtailfontawesome/static` | 푸터, 빵 부스러기 | 구조는 확정, 대체 방법은 추측 |
| 프런트 | 매장 지도는 외부 Google Maps JS와 데모 키(`GOOGLE_MAP_API_KEY`) 의존. 업그레이드와 무관하나 로컬에서 확인할 수 없음 | `location_page.html:109`, `settings/base.py:176` | 매장 지도 | 확인 불가 |
| 데이터 | `StreamField` 컬럼이 TEXT(JSON 문자열). Wagtail 5.0이 JSONField로의 이전을 요구했고(3.0 노트: `use_json_field=True`로 마이그레이션 후 변환), 한 번에 8.1로 올리면 이 변환 경로가 문서 권장 밖이라 변환이 안 될 수 있음. `StreamField(...)` 7곳에는 인자가 없음 | `blog_blogpage.body` TEXT(DB), `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, Wagtail 5.0 · 6.0 노트 | 홈, 블로그, 빵, 매장 본문 | 현황은 확정, 변환 성공 여부는 추측(위험 큼) |
| 데이터 | `wagtailforms_formsubmission.form_data`가 TEXT이고 DB는 `wagtailforms 0004`. 8.1에는 `0005_alter_formsubmission_form_data`가 있어 변환됨. 저장된 문의 1건이 보존되는지 확인 필요 | DB, 8.1 wheel | 보낸 문의 저장 | 마이그레이션 존재는 확정, 보존은 추측 |
| 데이터 | `wagtailcore`는 DB가 `0066`, 8.1은 `0067`~`0098`까지 있어 이어짐(32개를 한 번에 적용). 한 번에 올리면 실패 시 원인을 못 가름 | DB, 8.1 wheel, Upgrading 문서 | 전부 | 연결은 확정, 성공은 추측 |
| 데이터 | `Query`(검색어 기록)가 `search_promotions`로 이동. 8.1에 `0004_copy_queries`가 있어 복사되는 구조인데, 현재 기록이 그대로 옮겨지는지는 못 봄 | `search_promotions/migrations/0004,0005`(8.1 wheel), Wagtail 5.0 노트 | 검색어 기록 | 추측 |
| 데이터 | 검색 색인(`wagtailsearch_indexentry` 72행 + FTS 테이블)이 modelsearch 기반으로 바뀜. 8.1 `wagtailsearch` 마이그레이션은 `0010`까지, DB는 `0006` → 색인 재구성(`update_index`)이 필요할 수 있음 | DB, 8.1 wheel, Wagtail 7.2 노트 | 검색 결과 | 추측 |
| 데이터 | 이미지 사본 50개(원본 37개)는 Pillow가 바뀌면 재생성될 수 있고, 사본 개수가 달라질 수 있음 | DB `wagtailimages_rendition` | 이미지, 갤러리, 홈 | 추측 |
| 데이터 | **기준 DB 오염**: 조사 중 읽기 확인용 검색(`zzzqq`, `bread` 등)이 `Query`에 기록돼 `wagtailsearch_query`가 5건(chocolate 2, london 1, circus 1, bread 4, zzzqq 1)이 됨. 원래는 4건(chocolate · london · circus · bread)이었다. `bakerydemodb`는 gitignore라 git에도 원본이 없다 | DB 조회 | 데이터, 검색어 기록 | 확정 |
| 데이터 | Docker/Heroku 쪽 Python이 3.9/3.10(`FROM python:3.9-slim`, `python-3.10.2`)이라 같이 올려야 함. SQLite 3.54.1은 문제없음 | `Dockerfile:1,33`, `runtime.txt:1` | 없음(배포) | 확정 |

## 직접 확인하지 못한 것
- 실제로 설치해서 돌리지 않았으므로 "추측"으로 표시한 줄이 모두 해당한다.
- 특히 StreamField 변환, 문의 · 검색어 데이터 이전, 템플릿 변수 `self`, 응답 값 동일성은 4부에서 테스트로 확인해야 한다.
