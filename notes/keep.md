# 지킬 기능 (keep)

`request.md`의 "유지할 기능" 8개를, 지금 사이트(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)에서
확인한 사실로 풀어 쓴 목록이다. 올린 뒤에도 아래가 그대로여야 한다.
확인일: 2026-12-15, 로컬 `runserver 8040` + 저장소의 `bakerydemodb`(SQLite) 기준.

## 1. 메뉴
- 확인: `/`, `/breads/`, `/locations/`, `/blog/`, `/gallery/`, `/contact-us/` 가 모두 200이다.
- 좁은 화면: ☰ 단추(`templates/includes/header.html`의 `navbar-toggle`, `data-toggle="collapse"`)가
  `#main-navigation`을 연다. 지금은 jQuery 1.12.4 + bootstrap.js 3.3.7이 이 동작을 한다.
- 점검할 것: 단추를 누르면 메뉴가 열리고 다시 누르면 닫힌다. (브라우저에서 눈으로 확인한다)

## 2. 블로그
- 글 목록은 `-date_published` 내림차순이다 (`blog/models.py` `get_context`).
- 태그: `/blog/tags/<태그>/` 경로(RoutablePage)가 그 태그의 글만 남긴다.
- 점검할 것: 목록의 글 제목 순서가 같고, 태그별 글 수와 제목이 같다.

## 3. 빵
- 빵 페이지 11개. 각 빵에 `origin`(원산지)과 `bread_type`(종류)이 화면에 보인다.
- 빵 목록은 `-first_published_at` 순이다 (`breads/models.py`).
- 점검할 것: 11개 모두 원산지와 종류가 같은 값으로 보인다.

## 4. 매장
- 매장 페이지 6개. 영업시간(`hours_of_operation`)과 영업 상태 문구(`is_open`)가 보인다.
- 영업 상태는 현재 시각에 따라 바뀐다. 테스트는 시각을 고정해서 확인해야 한다.
- 점검할 것: 매장마다 요일별 영업시간 표기와 영업 중/아님 문구가 같다.

## 5. 검색
- `/search/?q=<검색어>` 는 Wagtail DB 검색 백엔드(`wagtail.search.backends.database`)를 쓴다.
- 결과는 블로그 글 · 빵 · 매장 세 종류의 라이브 페이지이고, 10개씩 쪽나눔한다.
- 검색어가 없으면 결과가 없다. 검색 횟수는 `Query`에 기록된다.
- 점검할 것: 같은 검색어에 같은 결과 집합이 나온다. (예: `bread`)

## 6. 문의
- `/contact-us/` 의 폼(`FormPage`)을 보내면 감사 화면(`form_page_landing.html`)이 뜬다.
- 감사 문구는 페이지의 `thank_you_text`다.
- 점검할 것: 필수 입력을 채워 보내면 감사 화면이 뜨고, 비우면 오류가 보인다.

## 7. 외부 연동 API
- `/api/v2/pages/`, `/api/v2/images/`, `/api/v2/documents/` 세 개가 열려 있다.
- 기본 응답 항목: 각 항목이 `id`, `meta`, `title`이고, `meta`는
  `type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `locale`이다.
- 한 번에 최대 20개까지만 받고(`limit=100`은 400), `offset`으로 넘긴다.
- 현재 값: 페이지 30개, 이미지 37개, 문서 0개.
- 점검할 것: 올리기 전후로 위 응답의 항목 이름과 값(날짜·slug 포함)이 같다.
  주의: `fields=origin,bread_type` 같은 추가 항목은 지금 API에 공개돼 있지 않아 400이 난다.
  올린 뒤에도 같은 400이 나는 것이 "그대로"다.

## 8. 데이터
- 페이지 30개: BreadPage 11 · LocationPage 6 · BlogPage 6 ·
  HomePage · BreadsIndexPage · LocationsIndexPage · BlogIndexPage · GalleryPage · FormPage · StandardPage 각 1.
- 이미지 37개.
- 점검할 것: 올린 뒤 마이그레이션을 돌려도 위 개수와 각 페이지의 제목·slug가 같다.
  기준 DB는 올리기 전에 복사해 둔다.

## 범위 밖
- `/admin/` (Wagtail 관리 화면)은 이번 범위에 넣지 않는다.
