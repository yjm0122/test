# 문제 기록 (problems) — 초안

`gap.md`의 36줄에서, 올리기를 막는 줄과 `keep.md`의 기능을 깨뜨릴 수 있는 줄만 문제로 올렸다.
무엇을 올릴지는 고르는 사람이 정한다. 뺀 줄은 맨 아래 「올리지 않은 줄」에 이유를 한 줄씩 적었다.

- 근거: `gap.md`의 줄 + 파일:줄. 「추측」은 설치해서 돌려 보지 못한 것이다.
- 완료 상태: 풀렸다고 볼 상태. 판 번호나 화면으로 적었다.
- 확인 방법: 직접 열어 볼 화면이나 실행할 명령. 모두 올린 뒤에 실행한다. (이 문서를 쓰는 동안에는 실행하지 않았다)
- 명령은 `bakerydemo` 폴더에서 친다. `kituv`는 `py -3.12 ..\setup\kituv.py`이다.

## 얽힌 문제 (따로 풀 수 없다)
- P1 · P2 · P3은 한 묶음이다. 패키지 하나만 올리면 다른 것이 깨진다 (같이 올릴 범위가 서로 묶여 있다).
- P4 · P5 · P6 · P7 · P9는 서버가 뜨기 위한 조건이다. 하나라도 남으면 `keep.md`의 모든 항목을 확인할 수 없다.
- P10 · P11 · P13은 검색에 같이 걸려 있다 (`Query`가 옮겨 가고, 색인이 바뀐다).
- P12 · P14는 DB 변환이라 같은 복사본 DB에서 한 번에 확인한다.

## 올리기를 막는 문제

### P1. Wagtail · Django가 옛 판에 고정되어 있다
- 문제: `wagtail<2.17`, `Django<4.1`이 목표 판을 막는다. 8.1은 Python≥3.11, Django≥5.2가 필요하다. Django 6.0 · 6.1은 Python 3.12 이상이다.
- 근거: `requirements/base.txt:1,3` (gap 「패키지」 1 · 2번째 줄), Wagtail 8.1 지원 표(Django 5.2 · 6.0 · 6.1, Python 3.11~3.15).
- 완료 상태: Wagtail 8.1 · Django 6.0 또는 6.1 · Python 3.12.x로 돈다.
- 확인 방법: `kituv pip list -p .venv`에서 wagtail과 django의 판을 본다. `.venv\Scripts\python.exe --version`이 3.12.x이다.

### P2. 같이 올려야 하는 패키지 범위
- 문제: 8.1이 요구하는 범위: modelcluster `>=6.5,<7`(설치 5.3), treebeard `>=4.8,<6`(4.7.1), taggit `>=5.0,<7`(2.1.0), DRF `>=3.18`(3.15.1), django-filter `>=23.3`(21.1), draftjs_exporter `>=7.3,<8`(2.1.7), beautifulsoup4 `>=4.13.3`(4.9.3), Willow `>=1.11`(1.4.1). taggit 최신 7.0.0과 treebeard 최신 7.0.3은 상한에 걸려 못 쓴다(taggit 6.1.0, treebeard 5.x를 써야 한다).
- 근거: PyPI wagtail 8.1 `requires_dist`, `kituv pip list` (gap 「패키지」 3 · 4번째 줄).
- 완료 상태: 위 패키지가 모두 범위 안이고 충돌이 없다.
- 확인 방법: `kituv pip list -p .venv`로 판을 대조하고 `kituv pip check -p .venv`가 "All installed packages are compatible"이다.

### P3. 8.1이 새로 요구하는 패키지 7개
- 문제: `django-ninja`, `pydantic`, `laces`, `django-tasks`, `modelsearch`, `swapper`, `django-permissionedforms`가 새로 필요하다. 설치와 동작은 해 보지 못했다. (추측)
- 근거: PyPI wagtail 8.1 `requires_dist` (gap 「패키지」 5번째 줄).
- 완료 상태: 7개가 설치되어 있고 서버 점검이 오류 없이 끝난다.
- 확인 방법: `kituv pip list -p .venv`에 7개가 있다. `.venv\Scripts\python.exe manage.py check`가 "no issues"이다.

### P4. `wagtail.core` import가 삭제되었다
- 문제: `wagtail.core`는 3.0에서 `wagtail`로 옮겨졌고 5.0에서 삭제되었다. 8.1 배포 파일에 `wagtail/core/`가 없다. 서버가 뜨지 않는다.
- 근거: `bakerydemo/base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:13`, `breads/models.py:10-11`, `locations/models.py:9-11`, `search/views.py:5`, `urls.py:9`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` (gap 「코드」 1번째 줄), Wagtail 3.0 · 5.0 릴리스 노트.
- 완료 상태: 마이그레이션을 뺀 코드에 `wagtail.core`가 없다 (마이그레이션은 P6).
- 확인 방법: `grep -rn "wagtail\.core" bakerydemo --include=*.py`에서 마이그레이션 외에는 0건이다. `manage.py check`가 통과한다.

### P5. 패널 클래스와 `edit_handlers`가 삭제되었다
- 문제: `wagtail.admin.edit_handlers`, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 5.0에서 삭제되었다(`FieldPanel`로 통합). 8.1의 `wagtail/images/edit_handlers.py`에도 `ImageChooserPanel`이 없다. 모든 페이지 모델이 import에서 실패한다.
- 근거: `base/models.py:8-15,19,60,129,253-277,320-321,356-357`, `blog/models.py:14-16,38,82-83,156`, `breads/models.py:127-128,174`, `locations/models.py:123,169-170` (gap 「코드」 2번째 줄), Wagtail 3.0 · 5.0 노트, 8.1 배포 파일.
- 완료 상태: `edit_handlers`와 `*ChooserPanel` · `StreamFieldPanel` 사용이 없다.
- 확인 방법: `grep -rnE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" bakerydemo --include=*.py`가 마이그레이션 외에 0건이다. `manage.py check`가 통과한다.

### P6. 마이그레이션 파일 16개가 `wagtail.core`를 import한다
- 문제: `migrate` · `makemigrations`가 ImportError로 멈춘다. 고치려면 마이그레이션 파일을 건드려야 해서, DB 데이터가 그대로인지 따로 검증해야 한다.
- 근거: `base/migrations/0001_initial.py:8-11,58` 외 15개 (마이그레이션 파일 총 20개) (gap 「코드」 마지막 줄).
- 완료 상태: 복사한 DB에서 `migrate`가 오류 없이 끝나고, 새 마이그레이션이 의도치 않게 생기지 않는다.
- 확인 방법: 복사한 DB로 `manage.py makemigrations --check --dry-run`이 "No changes detected"이고, `manage.py migrate`가 오류 없이 끝난다.

### P7. `wagtailfontawesome`가 8.1에서 로드되지 않고, 화면 아이콘이 이 패키지에 의존한다
- 문제: 설치된 1.1.4(최신 1.2.1, 2020년 이후 갱신 없음, 후속 패키지 없음)의 `wagtail_hooks.py`가 `from wagtail.core import hooks`를 쓴다 → 앱 로드 시 ImportError. 또 `head.html`이 이 패키지의 템플릿 태그로 FontAwesome CSS를 불러오고, 그 정적 파일이 푸터와 빵 부스러기 아이콘이다. 패키지를 빼면 base 템플릿이 깨져 모든 화면이 500이 될 수 있다(500 여부는 추측).
- 근거: `.venv/Lib/site-packages/wagtailfontawesome/wagtail_hooks.py`, `settings/base.py:65`, `templates/includes/head.html:30-31` (gap 「패키지」 7번째 줄 · 「템플릿」 1번째 줄 · 「프런트」 2번째 줄).
- 완료 상태: 서버가 뜨고, 푸터 아이콘 3개와 빵 부스러기 홈 아이콘이 원래 화면과 같다.
- 확인 방법: `runserver`로 `/breads/`를 열어 푸터 아이콘 3개와 빵 부스러기 홈 아이콘이 보이고, 올리기 전 화면과 같다.

### P8. `setuptools` 81 고정과 `pkg_resources` 의존 (debug-toolbar 포함)
- 문제: `setuptools==81.0.0`이 고정되어 있다. 82부터 `pkg_resources`가 배포 파일에 없다. 이를 쓰는 `wagtailfontawesome`과 `django-debug-toolbar` 3.8.1이 새 환경의 최신 setuptools에서 깨진다. debug-toolbar는 `<4`로 묶여 있어(8.0.0은 Django≥5.2), 올리면 항상 켜진 설정(`INSTALLED_APPS` · 미들웨어 · `urls.py`)이 같이 바뀐다.
- 근거: `setup/lock-2022.txt:2`, `requirements/base.txt:6`, `settings/base.py:66,78`, `urls.py:6,20`, `debug_toolbar/__init__.py` (gap 「패키지」 8 · 9번째 줄), setuptools 82~84 배포 파일 목록.
- 완료 상태: 새 환경에서 `pkg_resources`가 필요 없거나 허용되는 판이고, 서버가 뜬다.
- 확인 방법: `kituv pip list -p .venv`로 setuptools와 django-debug-toolbar의 판을 본다. `manage.py check`가 통과하고 `/`가 200이다.

### P9. `wagtail.contrib.modeladmin`이 제거되었다
- 문제: 6.0에서 제거되어 8.1 배포 파일에 없다. `INSTALLED_APPS`에서 시작이 실패한다. 대안은 `wagtail-modeladmin`(2.5.0, `Wagtail>=7.0`)이나 스니펫으로 옮기는 것이다. 관리 화면은 범위 밖이지만 서버 시작을 막는다.
- 근거: `settings/base.py:57`, `base/wagtail_hooks.py:1`, Wagtail 6.0 노트 (gap 「패키지」 7번째 줄 다음, modeladmin 줄).
- 완료 상태: 서버가 뜬다. 대안 패키지를 쓰면 그 패키지의 8.1 동작이 확인되었다(추측).
- 확인 방법: `manage.py check`가 통과하고 `/`가 200이다.

## 기능을 깨뜨릴 수 있는 문제

### P10. `Query` 모델이 옮겨 갔다 (검색 · 검색어 기록)
- 문제: 8.1에서 `Query`는 `wagtail.contrib.search_promotions.models`에 있고 `wagtail.search.models`에는 `IndexEntry`만 있다. 검색 화면이 import에서 실패한다. 8.1에 `0004_copy_queries`가 있어 기록이 복사되는 구조인데, 현재 기록이 그대로 옮겨지는지는 못 봤다(추측). 영향: `keep.md`의 검색, 검색어 기록.
- 근거: `bakerydemo/search/views.py:6,38-41` (gap 「코드」 3번째 줄 · 「데이터」 `Query` 줄), 8.1 배포 파일, Wagtail 5.0 · 6.0 노트.
- 완료 상태: `/search/?q=bread`가 200이고, 검색하면 기록이 쌓이고, 올리기 전의 기록(원래 4건)이 보존된다.
- 확인 방법: 복사한 DB로 올린 뒤 `/search/?q=bread`를 열어 200인지 보고, DB에서 검색어 기록 테이블의 행을 센다. (기준값은 P18)

### P11. 검색 색인이 바뀐다 (검색 결과)
- 문제: 검색이 modelsearch 기반으로 바뀌었다. DB는 `wagtailsearch 0006`, 8.1은 `0010`까지 있고 색인(`wagtailsearch_indexentry` 72행)을 다시 만들어야 할 수 있다(추측). 영향: `keep.md`의 검색 결과.
- 근거: DB 조회, 8.1 배포 파일, Wagtail 7.2 노트 (gap 「데이터」 색인 줄).
- 완료 상태: 같은 검색어에서 올리기 전과 같은 결과가 나온다(블로그 · 빵 · 매장).
- 확인 방법: 올리기 전에 `bread` 등 몇 개 검색어의 결과(제목 목록)를 저장해 두고, 올린 뒤 `/search/?q=<같은 검색어>` 결과와 비교한다. 다르면 `manage.py update_index` 후 다시 본다.

### P12. `StreamField` 본문이 TEXT 컬럼이다 (본문 전체)
- 문제: 본문이 TEXT(JSON 문자열)로 저장되어 있다. Wagtail 5.0이 JSONField로 변환할 것을 요구했고, 한 번에 8.1로 올리면 문서가 권장한 단계(한 번에 한 feature release)를 건너뛴다. 변환이 안 되거나 값이 깨질 수 있다(추측, 위험 큼). 영향: 홈 · 블로그 · 빵 · 매장 본문과 본문 블록.
- 근거: DB의 `blog_blogpage.body` TEXT, `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, Wagtail 3.0 · 5.0 · 6.0 노트 (gap 「데이터」 1번째 줄).
- 완료 상태: 변환 후에도 모든 상세 화면의 본문이 같게 보이고, 본문이 있는 페이지의 본문이 비어 있지 않다.
- 확인 방법: 홈, 블로그 글 6개, 빵 11개, 매장 6개의 상세 화면을 올리기 전 화면과 비교한다. DB에서 `body` 컬럼의 형식과 길이를 확인한다.

### P13. 저장된 문의 데이터의 형식이 바뀐다 (문의 저장)
- 문제: `form_data`가 TEXT이고 DB는 `wagtailforms 0004`이다. 8.1의 `0005_alter_formsubmission_form_data`로 변환된다. 저장된 문의 1건이 보존되는지는 확인이 필요하다(추측). 영향: `keep.md`의 문의 저장, 보낸 문의.
- 근거: DB `wagtailforms_formsubmission`, 8.1 배포 파일 (gap 「데이터」 2번째 줄).
- 완료 상태: 올린 뒤에도 문의 1건이 같은 내용으로 남아 있고, 문의를 새로 보내면 저장되며 감사 화면이 뜬다.
- 확인 방법: `/contact-us/`에서 문의를 보내 감사 화면을 보고, DB의 `wagtailforms_formsubmission`에서 행 수가 2건이고 기존 1건의 내용이 같은지 본다.

### P14. `wagtailcore` 마이그레이션 32개를 한 번에 적용한다 (데이터 전체)
- 문제: DB는 `0066`, 8.1은 `0098`까지다. 이어지긴 하지만 한 번에 적용하면 실패했을 때 어느 판에서 깨졌는지 알 수 없다(문서가 단계별 업그레이드를 권한다). 영향: 페이지와 이미지 데이터 전체.
- 근거: DB `django_migrations`, 8.1 배포 파일, Upgrading Wagtail 문서 (gap 「데이터」 3번째 줄).
- 완료 상태: `migrate`가 끝나고, 페이지 30개 · 이미지 37개가 그대로다.
- 확인 방법: `manage.py showmigrations wagtailcore`가 모두 `[X]`이다. `/api/v2/pages/`의 `total_count`가 30, `/api/v2/images/`의 `total_count`가 37이다.

### P15. Pillow가 올라가면 이미지 사본이 달라질 수 있다 (이미지 · 갤러리 · 홈)
- 문제: Pillow 9.5.0 → 8.1이 허용하는 최신(13.0.0은 Python≥3.11)으로 올라가면 이미지 사본(rendition) 결과가 달라질 수 있다. 사본 50개가 재생성될 수 있다(추측). 영향: 홈 히어로, 갤러리 11장, 블로그 · 빵 · 매장 이미지.
- 근거: `requirements/base.txt`(Pillow는 Wagtail 쪽 의존), DB `wagtailimages_rendition` 50행, PyPI (gap 「패키지」 6번째 줄 · 「데이터」 이미지 사본 줄).
- 완료 상태: 이미지가 모두 보이고 사본 생성 오류가 없으며, 갤러리가 11장이다.
- 확인 방법: `/gallery/`에서 이미지 11장이 보이는지, `/`의 히어로 이미지가 나오는지 본다. `/api/v2/images/`의 `total_count`가 37이다.

### P16. 외부 연동 API의 응답 값이 달라질 수 있다 (API)
- 문제: v2 API는 8.1에서 변경이 없지만, DRF 3.15 → 3.18, django-filter 21 → 26으로 올라가므로 응답의 항목 이름과 값이 같은지는 보장할 수 없다(추측). 영향: `keep.md`의 API 전부(목록 · 상세 · 이미지 · 필터 · 400 응답).
- 근거: `bakerydemo/api.py:1-4`, Wagtail 8.1 노트, 8.1 배포 파일 (gap 「코드」 API 줄).
- 완료 상태: `keep.md`의 API 항목이 올리기 전 응답과 같다(`detail_url`의 호스트는 Site 설정을 따른다).
- 확인 방법: 올리기 전에 `/api/v2/pages/`(offset 0, 20), `/api/v2/pages/3/`, `/api/v2/images/?limit=2`의 응답을 파일로 저장해 두고, 올린 뒤 같은 주소의 응답을 비교(diff)한다. `?limit=21`과 `?fields=origin,bread_type`은 400이어야 한다.

### P17. 템플릿 변수 `self`가 8.1에도 있는지 확인하지 못했다 (매장 · 블로그 · 갤러리)
- 문제: 템플릿이 `self`(`self.image`, `self.get_verbose_name`)를 쓴다. 8.1에서 이 변수가 컨텍스트에 있는지 확인하지 못했다(추측). 없으면 히어로 이미지와 body 클래스가 비게 된다. 영향: 매장 · 블로그 · 갤러리 상세의 히어로, 모든 화면의 body 클래스.
- 근거: `templates/base.html:7,12`, `templates/locations/location_page.html:14`, `templates/blog/blog_page.html:6`, `templates/base/gallery_page.html:5` (gap 「템플릿」 2번째 줄).
- 완료 상태: 매장 · 블로그 상세와 갤러리의 히어로 이미지가 보이고, 화면의 `<body class>`가 올리기 전과 같다.
- 확인 방법: `/locations/`의 매장 하나, `/blog/`의 글 하나, `/gallery/`를 열어 히어로 이미지가 보이는지 보고, 개발자 도구로 `<body class="template-…">`를 올리기 전과 비교한다.

### P18. 기준 DB가 오염되어 있다 (검색어 기록 기준값)
- 문제: 2부 조사 중 확인용 검색이 `Query`에 기록되어 DB가 5건(chocolate 2, london 1, circus 1, bread 4, zzzqq 1)이 되었다. 원래는 4건이었다. `bakerydemodb`는 gitignore라 git에도 원본이 없다. 비교 기준이 되는 값이 어긋난다. 영향: `keep.md`의 검색어 기록, 데이터.
- 근거: DB 조회, `.gitignore` (gap 「데이터」 기준 DB 오염 줄).
- 완료 상태: 올리기 전에 DB를 복사해 기준으로 두고, 검색어 기록의 기준을 원래의 4건(또는 복사 시점의 값)으로 못 박는다.
- 확인 방법: 복사본 `bakerydemodb`가 있는지 보고, `wagtailsearch_query`의 행을 센다. `keep.md`의 기준값과 같은지 대조한다.

## 올리지 않은 줄 (이유)
- 운영용 핀 9개(whitenoise · django-storages · dj-database-url · boto3 · google-cloud-storage · django-redis · django_cache_url · elasticsearch · uwsgi): `keep.md`는 로컬 SQLite와 `runserver` 기준이다. 배포를 올릴 때 따로 푼다.
- 검색 백엔드 `elasticsearch5`(`settings/production.py:54`): `ELASTICSEARCH_ENDPOINT`를 설정한 운영에서만 쓰인다. 로컬의 `database` 백엔드는 8.1에도 있다.
- `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE`(`settings/production.py:92,101,110`): production 설정 전용이라 `keep.md` 확인에 쓰이지 않는다. 운영 배포 때 `STORAGES`로 옮긴다.
- `USE_L10N`(`settings/base.py:152`): Django 5.0에서 설정이 제거되었지만 남아 있다고 기능이 깨질 가능성은 낮다(추측). `manage.py check`로 경고만 본다.
- `DEFAULT_AUTO_FIELD`(`settings/base.py:91`): 프로젝트가 `AutoField`를 명시해서 Django 6.0의 기본값 변경에 영향이 없다.
- `django-dotenv`(`manage.py:9`, `wsgi.py:16`): 소스에 3.12에서 막힐 요소가 없다(추측). 서버가 뜨면 자연히 확인된다.
- `{% load wagtailuserbar %}`(`templates/base.html:1,8`): 8.1에서 위치가 있고(`wagtail/admin/templatetags/`) 편집자가 로그인했을 때만 보인다.
- `length_is` 같은 제거된 템플릿 필터: 쓰지 않는다.
- jQuery · bootstrap.js · html5shiv · respond: 정적 파일이라 업그레이드가 건드리지 않는다. ☰ 메뉴 동작은 `keep.md`의 메뉴 항목에서 확인한다.
- Google Maps JS와 데모 키(`templates/locations/location_page.html:109`): 외부 서비스라 업그레이드와 무관하고 로컬에서 확인할 수 없다.
- v2 API 폐지 예정(8.2부터 경고, 9.0 제거): 8.1에서는 변경 없이 지원된다.
- Docker와 Heroku의 Python 버전(`Dockerfile:1,33`, `runtime.txt:1`): 배포 파일이고 `keep.md` 기능이 아니다.
- SQLite 3.54.1: 문제 없음.
