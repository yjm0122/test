# 올리기를 막는 문제 (problems)

목표 판: Wagtail 8.1 · Django 6 · Python 3.12.
지금 판: Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22 · Pillow 9.5.0.
조사일: 2026-12-15. 코드와 설정을 읽어서 찾은 것이며, 아직 올려 보지 않았다.

표시: **확정** = 코드에서 확인한 사실, **확인 필요** = 목표 판 문서/실제 설치로 확인해야 한다.
(Wagtail 8.1 · Django 6에서의 변경은 내가 기억하는 변경 이력에 기반한 것이라, 4부에서 릴리스 노트로 다시 확인한다.)

## A. 버전이 묶여 있다 (requirements)
| 문제 | 근거 | 상태 |
|---|---|---|
| `Django>=4.0,<4.1` 로 고정 | `requirements/base.txt` | 확정 |
| `wagtail>=2.16,<2.17` 로 고정 | `requirements/base.txt` | 확정 |
| Wagtail 2.16이 Pillow를 10 미만으로 묶는데, Pillow 9.5는 Python 3.12용 설치 파일이 없다 | 1부 문제 목록 | 확정 |
| `runtime.txt` 가 `python-3.10.2` (실제 .venv는 3.10.22) | `runtime.txt` | 확정 |
| 오래된 상한 고정: `whitenoise<5.1`, `django-storages<1.9`, `dj-database-url==0.4.1`, `boto3==1.9.189`, `botocore<1.13`, `google-cloud-storage==1.20.0`, `django-redis==5.2.0`, `django_cache_url==2.0.0`, `django-debug-toolbar<4`, `wagtailfontawesome<1.2`, `psycopg2<3`, `uwsgi<2.1` | `requirements/*.txt` | 확정 (Django 6 · Python 3.12와 맞는지는 확인 필요) |
| `elasticsearch==5.5.3` 과 `elasticsearch5` 백엔드 | `requirements/production.txt`, `settings/production.py:54` | 확정 (목표 판에서 이 백엔드가 남아 있는지 확인 필요) |

## B. 목표 판에서 바뀐 코드 (import와 설정)
| 문제 | 위치 | 상태 |
|---|---|---|
| `wagtail.core` import (`wagtail.core.models`, `.fields`, `.blocks`, `.urls`) | `base`, `blog`, `breads`, `locations`, `search`, `urls.py` 등 약 15곳 | 확정 사용 / 목표 판에서 제거 여부 확인 필요 (3.0에서 `wagtail` 로 옮겨짐) |
| `wagtail.admin.edit_handlers`, `ImageChooserPanel`, `StreamFieldPanel`, `SnippetChooserPanel` | 각 앱 models.py | 확정 사용 / 확인 필요 (`wagtail.admin.panels` 로 통합, 개별 패널은 제거됨) |
| `StreamField([...])` 를 옛 방식으로 정의 | `base/models.py`, `blog/models.py`, `breads/models.py` | 확인 필요 (`use_json_field` 등 새 규칙) |
| `wagtail.contrib.modeladmin` 사용 | `base/wagtail_hooks.py`, `settings/base.py:57` | 확인 필요 (별도 패키지로 분리됨) |
| `wagtail.contrib.simple_translation`, `wagtail.locales` | `settings/base.py:56,59` | 확인 필요 |
| `USE_L10N = True` | `settings/base.py:152` | 확정 사용 / Django 5.0에서 제거됨 |
| `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE` | `settings/production.py:92,101,110` | 확정 사용 / Django 5.1에서 제거됨 → `STORAGES` 로 바꿔야 함 |
| `DEFAULT_AUTO_FIELD = AutoField` | `settings/base.py:91` | 확정 (그대로 둬야 DB가 안 바뀐다) |
| 옛 `0001_initial` 등 마이그레이션이 옛 import를 담고 있음 | 각 앱 `migrations/` | 확인 필요 |

## C. 개발·실행 도구
| 문제 | 위치 | 상태 |
|---|---|---|
| `django-dotenv` 의 `dotenv.read_dotenv()` | `manage.py:9`, `wsgi.py:16` | 확정 (오래돼 Django 6에서 동작이 불확실) |
| `debug_toolbar` 가 INSTALLED_APPS·MIDDLEWARE·urls에 항상 들어 있음 | `settings/base.py:66,78`, `urls.py:6,20` | 확정 (운영·테스트에서도 켜짐; 목표 판과의 호환은 확인 필요) |
| `wagtailfontawesome` (FontAwesome 글꼴 아이콘) | `settings/base.py:65`, `templates/includes/footer.html` | 확정 (관리 화면용 패키지, 화면 아이콘은 글꼴 글자) |

## D. 화면 JS (지원 끝)
| 문제 | 위치 | 상태 |
|---|---|---|
| jQuery 1.12.4, bootstrap.js 3.3.7, html5shiv, respond (IE8용) | `templates/base.html:42-43`, `templates/includes/head.html:46-47`, `static/js/` | 확정 |
| 모바일 메뉴(☰)가 `data-toggle="collapse"` 로 jQuery + bootstrap.js에 의존 | `templates/includes/header.html:8` | 확정 |
| `bootstrap.min.css.map` 이 0.5MB 정적 파일로 저장소에 들어 있음 | `static/css/` | 확정 (영향 작음) |

## E. 테스트·검증
| 문제 | 근거 | 상태 |
|---|---|---|
| 테스트가 하나도 없다 | `tests*.py`, `test_*.py` 없음 | 확정 |
| 올린 뒤 같다는 것을 비교할 기준이 없다 | API 응답·DB 개수·화면 | 확정 → `keep.md` 값으로 4부에서 고정 |

## F. 보안 (올리는 이유)
| 문제 | 위치 | 상태 |
|---|---|---|
| 알려진 취약점이 설치된 판에 100건 넘게 걸림, 그 절반이 Pillow | 1부 | 1부 자료 인용 (직접 재측정하지 않음) |
| 하드코딩된 `SECRET_KEY`, Google Maps API 키 | `settings/base.py:23,176` | 확정 (원본 공개 값. 올리기와 별개로 교체 대상) |
| `DEBUG = True`, `ALLOWED_HOSTS = []`(base), `'*'`(dev, production 기본) | `settings/*.py` | 확정 |

## 순서 메모
- A(버전 고정)와 B(코드)는 서로 물려 있어 따로 올릴 수 없다. 한 번에 올린다.
- 먼저 `keep.md` 를 테스트로 고정한 뒤(4부), 그 테스트가 통과할 때까지 A·B·C·D를 고친다.
- 테스트와 기대값은 고치지 않는다.
