# bakerydemo 현대화 — Claude가 매 대화마다 읽는 규칙

## 목표

- 2022판 사이트(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10)를 **Wagtail 8.1 · Django 6 · Python 3.12**로 올린다.
- 유저가 쓰는 화면과 외부 연동 API(`/api/v2/…`)는 지금 동작 그대로 둔다. `/admin/`은 범위 밖이다.
- 요청서는 `notes/request.md`, 지킬 기능은 `notes/keep.md`, 막는 것과 위험은 `notes/gap.md` · `notes/problems.md`다.
- 검증 기준(완료 조건 · 변경 범위)은 `harness/CONTRACT.md` 한 장이다.

## 실행 명령

앱 Python은 원본 가상환경 것이다. 가상환경을 켜지 않고 직접 부른다. 명령은 이 저장소 최상위 폴더에서 한 줄에 하나씩 실행한다.

| 하는 일 | PowerShell | Git Bash |
|---|---|---|
| 서버 | `.\.venv\Scripts\python.exe manage.py runserver 8040` | `.venv/Scripts/python.exe manage.py runserver 8040` |
| 테스트 | `.\.venv\Scripts\python.exe manage.py test` | `.venv/Scripts/python.exe manage.py test` |
| Django 점검 | `.\.venv\Scripts\python.exe manage.py check` | `.venv/Scripts/python.exe manage.py check` |
| 마이그레이션 빠짐 점검 | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` | `.venv/Scripts/python.exe manage.py makemigrations --check --dry-run` |

- 서버 8040은 사람이 켜 두었을 수 있다. 다시 켜기 전에 확인하고, 내가 켜지 않은 서버는 끄지 않는다.
- `pip install` · 키트(`kituv.py`) 실행 · 가상환경 만들기는 실행 전에 묻는다.
- Python 3.12는 이 PC의 `py -3.12`로 안 잡힌다. 키트의 것은 `..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe`다(설치하지 않고 찾아서 쓴다).

## 폴더 규칙

| 폴더 · 파일 | 규칙 |
|---|---|
| `notes/` | 묻지 않고 쓴다. 분석(`analysis-*.md`) · 리뷰(`review-*.md`) · 기대값 초안(`expected-draft/`)도 여기에 쓴다 |
| `tests/expected/` | **절대 고치지 않는다** (기대값 파일) |
| `tests/` 나머지 | 테스트는 `feature-tests` 스킬로만 쓴다. 기대값은 위 규칙을 따른다 |
| `requirements/` · `requirements.txt` | 고치기 전에 묻는다 |
| `.claude/` · `CLAUDE.md` · `harness/` | 고치기 전에 묻는다 |
| 앱 코드(`bakerydemo/` · 템플릿 등) | 4부 업그레이드에서 고친다. 근거 없이 고치지 않는다 |

## 공통 규칙

- 목표 판(Wagtail 8.1 · Django 6 · Python 3.12)까지 **한 번에** 올린다. 중간 판을 하나씩 거치지 않는다.
- 테스트가 실패하면 **멈춘다**. 테스트와 기대값은 그대로 두고, 실패한 기능 이름과 출력을 보고한다. 통과시키려고 테스트를 고치지 않는다.
- 기대값은 **2022 원본이 실제로 내는 값**이다. 업무 규칙으로 계산하지 않고, 새 판이 내는 값도 베끼지 않는다. 이상해 보이는 동작도 기대값으로 잡는다(`notes/keep.md` 머리글).
- 커밋 · 태그는 사용자가 한다. 요청받지 않으면 `git commit` · `git tag` · `git push`를 하지 않는다.
- 파일은 편집 도구로만 고친다. 명령(셸 · 파이썬)으로 파일을 쓰지 않는다.
- 이 저장소 밖에 파일을 만들지 않는다(임시 파일은 스크래치 폴더).
- 답과 보고는 한국어로 쓴다.

## 보고 형식

1. 결론 한 줄
2. 표 하나: 구분 | 항목 | 결과 | 근거(`파일:줄` 또는 명령 출력)
3. 사람이 정할 것 1~3줄
- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
- 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다.

## 스킬

`/`로 부르는 스킬이다. 모두 이 파일의 규칙을 따른다. 규칙은 스킬에 다시 옮겨 적지 않는다.

| 스킬 | 하는 일 |
|---|---|
| `analyze-cause` | 막는 문제(`notes/problems.md`)의 원인 · 수정 범위 · 영향받는 기능을 코드로 따라가 `notes/analysis-*.md`에 적는다(코드는 고치지 않는다) |
| `feature-tests` | `notes/keep.md`의 기능을 테스트로 고정한다. 기대값은 2022 원본의 실제 출력이다 |
| `fix-issue` | 분석에서 정한 파일만 고친다 |
| `review-diff` | 이 대화를 모르는 눈으로 바뀐 것을 리뷰한다(`legacy-start` 태그부터의 diff) |
| `upgrade-wagtail` | 공개 스킬(Wagtail 코어 팀, MIT). 릴리스 노트 · 의존성 확인용 |

- **`upgrade-wagtail`이 이 파일과 부딪치면 이 파일이 먼저다.** 특히 ① 거칠 판을 하나씩 올리라는 말 → 한 번에 올린다 ② 단계마다 커밋하라는 말 → 커밋은 사용자가 하니 멈추고 알린다 ③ 동작이 바뀌면 테스트를 고치라는 말 → 고치지 않고 멈춘다.
- 기준 커밋은 태그 `legacy-start`(2022 원본)다.
