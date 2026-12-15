# 검증 기준 — 올린 뒤 무엇이 참이어야 하나

한 장이다. 4부에서 이 문서의 표를 채우고 테스트를 붙인다. 기준 코드는 태그 `legacy-start`(2022 원본)다.

## 목표

올린 뒤 다음이 참이다.

| 항목 | 지금(2022) | 올린 뒤 |
|---|---|---|
| Python | 3.10.22 | 3.12.x |
| Django | 4.0.10 | 6.x (6.0 또는 6.1) |
| Wagtail | 2.16.3 | 8.1 (키트 잠금 기준일 2026-12-05 때문에 8.1.1은 아니다) |
| 유저 화면 · 외부 API | — | 아래 「유지할 기능」이 그대로 |
| 범위 밖 | `/admin/` | `/admin/` (검증하지 않는다) |

## 유지할 기능

`notes/keep.md`의 한 줄이 한 항목이다(원문은 거기). 4부에서 항목마다 테스트 하나 이상을 붙이고 「테스트」 칸을 채운다. 기대값은 2022 원본이 실제로 내는 값이다(CLAUDE.md).

| 번호 | 묶음 | 항목 (`notes/keep.md`) | 테스트 |
|---|---|---|---|
| K01 | 메뉴 · 공통 | 메뉴 6개(Breads · Locations · Blog · Gallery · Contact Us · About)로 모든 화면에 간다 | |
| K02 | 메뉴 · 공통 | 현재 페이지 메뉴에 `active` 표시 | |
| K03 | 메뉴 · 공통 | ☰ 단추가 좁은 화면에서 메뉴를 열고 닫는다 | |
| K04 | 메뉴 · 공통 | 빵 부스러기 경로(홈에서는 숨김) | |
| K05 | 메뉴 · 공통 | 푸터 아이콘 3개(FontAwesome) · 푸터 문구 | |
| K06 | 메뉴 · 공통 | 헤더 검색창 → `/search` → 301 → `/search/?q=…` | |
| K07 | 홈 | 히어로 · 홍보 영역 · 추천 구간 3개(4 · 3 · 6) · 본문 블록 | |
| K08 | 블로그 | 목록 `date_published` 내림차순 6개 | |
| K09 | 블로그 | 태그 목록(글 있는 태그만) | |
| K10 | 블로그 | 태그 화면(그 태그 글만 · 트리 순서 · 안내 문구) | |
| K11 | 블로그 | 없는 태그 · `/blog/tags/`는 302 + 메시지 | |
| K12 | 블로그 | 목록 카드 · 글 상세(저자 · 게시일 · 본문 · 태그 링크) | |
| K13 | 빵 | 11개, `first_published_at` 내림차순 | |
| K14 | 빵 | 원산지(Origin) · 종류(Type) 표시 | |
| K15 | 빵 | 12개씩 쪽 나눔, 이상한 `page` 값은 200 | |
| K16 | 빵 | 상세(사진 · 소개 · 본문, 재료는 있을 때만) | |
| K17 | 매장 | 6개 제목순 · 카드(주소 · Map 링크) | |
| K18 | 매장 | 상세 영업시간 42행 · `Closed` 8건 | |
| K19 | 매장 | 주소 · Google 지도(위도 · 경도 · 제목 · 키) | |
| K20 | 매장 | 영업 중 / 닫음 문구 두 가지(시각 고정해서 확인) | |
| K21 | 갤러리 | Bakeries 컬렉션 이미지 11장 + 캡션 | |
| K22 | 본문 블록 | 제목 · 문단 · 이미지 · 인용문 블록 렌더링 | |
| K23 | 검색 | `/search/?q=`가 블로그 · 빵 · 매장 공개 페이지만 찾는다 | |
| K24 | 검색 | 종류 표시("Blog post:" · "Location:" · "Bread") · 10개씩 · 빈 결과 문구 두 가지 | |
| K25 | 문의 | 폼 항목 5개 모두 필수 · 채우면 감사 화면 · 비우면 오류 | |
| K26 | 문의 | 문의가 `wagtailforms_formsubmission`에 저장된다 | |
| K27 | 문의 | 문의 메일이 콘솔 백엔드로 나간다(제목 · 보내는 · 받는) | |
| K28 | 검색 | 검색어와 횟수가 `Query`에 기록된다 | |
| K29 | 이미지 | 크기별 사본(rendition)이 만들어져 화면에 나온다 | |
| K30 | 그 밖 | 없는 주소는 404 화면 | |
| K31 | API | `/api/v2/pages/` 30개 · 목록 항목 모양 · 종류별 개수 | |
| K32 | API | 상세 응답 항목(`/api/v2/pages/3/`) · ID 1은 404 | |
| K33 | API | `detail_url` · `html_url`이 Site 호스트를 따른다 | |
| K34 | API | `/api/v2/images/` 37개 · `/api/v2/documents/` 0개 | |
| K35 | API | 필터 200(`type` · `search` · `order` · `slug` · `locale`) · 400(`limit=21` · `offset=-1` · `fields=origin,bread_type`) | |
| K36 | 데이터 | 페이지 · 이미지가 그대로(제목 · slug · 게시일) | |

## 완료 기준

아래 명령을 모두 돌려 기대한 결과가 나오면 완료다. 명령은 저장소 최상위 폴더에서 새 환경(Python 3.12)의 Python으로 돌린다. 새 환경의 위치는 4부에서 정한다.

| # | 명령 | 기대 결과 |
|---|---|---|
| 1 | `python --version` | `Python 3.12.x` |
| 2 | `python -m pip list` (Django · wagtail 줄) | Django 6.x · wagtail 8.1 |
| 3 | `python -m pip check` | `No broken requirements found.` |
| 4 | `python manage.py check` | `System check identified no issues (0 silenced).` |
| 5 | `python manage.py makemigrations --check --dry-run` | `No changes detected` |
| 6 | `python manage.py migrate` (원본 DB의 **복사본**에서) | 오류 없이 끝난다 |
| 7 | `python manage.py test` | 실패 0 · 오류 0, `tests/expected/`의 기대값과 모두 같다 |
| 8 | 위 6의 복사본 DB로 `runserver` 한 뒤 `K01~K36`의 화면 · API를 연다 | 2022 원본과 같은 응답(200 · 302 · 400 · 404 포함) |
| 9 | `git diff --stat legacy-start -- tests/expected` | 출력 없음 (기대값이 바뀌지 않았다) |

- 위 2의 정확한 Django 6.x 마이너와 4의 출력 문구는 새 판에서 아직 돌려 보지 않았다 「추측」. 4부에서 처음 돌릴 때 실제 출력으로 이 표를 고친다.

## 변경 범위

| 바꿔도 되는 것 | 바꾸면 안 되는 것 |
|---|---|
| 앱 코드: `bakerydemo/**`(임포트 · 설정 · 마이그레이션 · 템플릿 · 정적 파일) | `tests/expected/**` (기대값) |
| `requirements/` · `requirements.txt` · `runtime.txt` (묻고 나서) | 원본 `.venv/` (2022 환경) · 원본 `bakerydemodb` (기준 데이터) |
| `notes/**` | `notes/request.md`의 요청 내용 |
| 새 가상환경 · 복사본 DB (원본과 다른 이름으로) | `.claude/` · `CLAUDE.md` · `harness/` (묻고 나서) |
| `tests/` 나머지(테스트 코드) | `/admin/` 관련 동작을 바꾸는 일 |

- 커밋 · 태그는 사용자가 한다.
