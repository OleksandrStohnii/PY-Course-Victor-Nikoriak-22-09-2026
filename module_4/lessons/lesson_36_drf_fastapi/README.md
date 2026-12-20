# Урок 36. DRF і FastAPI: той самий API нотаток двічі

У цьому уроці API нотаток з'являється двічі — щоб порівняти два підходи на одній задачі:

- **DRF** — у Django-проєкті [`crispy_notes_project/`](crispy_notes_project/README.md): `NoteViewSet` над тими самими
  selectors і services, що й HTML-сторінки, з входом і базою. Інструкція до нього — у його README.
- **FastAPI** — один файл `fastapi_notes.py`: ті самі адреси `/api/notes/`, ті самі поля, але дані в словнику
  в пам'яті й без входу. Цей README — про нього і про урок загалом.

Розбір — [урок 36 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_36/).

## Що змінилось порівняно з уроком 35

| Урок 35 | Урок 36 |
|---|---|
| Нотатки — HTML-сторінки з формами (crispy forms) | Плюс JSON API: `/api/notes/` для інших програм (мобільний застосунок, скрипт, фронтенд) |
| Перевірка вводу — `NoteForm` | Перевірка JSON — серіалізатор DRF або модель Pydantic `NoteIn` |
| Документація — README | Swagger з коду: `/docs` у FastAPI, `/api/docs/` у DRF (drf-spectacular) |

## Карта коду

| Файл | Роль |
|---|---|
| `fastapi_notes.py` | API нотаток на FastAPI: `NoteIn` / `NotePatch` / `NoteOut` (Pydantic), шість ендпоінтів, дані в `NOTES` (словник) |
| [`crispy_notes_project/`](crispy_notes_project/README.md) | Django-проєкт нотаток; API — `hello_app/api.py` (`NoteViewSet`), маршрути — `hello_project/urls.py` |
| `note_lesson_36_drf.ipynb` | Ноутбук уроку (з розв'язками); `…_student.ipynb` — без розв'язків |
| `Як Django і FastAPI віддають JSON.html` | Презентація: шлях запиту в DRF і у FastAPI поруч — відкрий у браузері |

## Ендпоінти `fastapi_notes.py`

| Метод і шлях | Що робить | Помилки |
|---|---|---|
| `GET /api/notes/` | Список: спершу закріплені, далі за пріоритетом; `?search=` — пошук у заголовку | — |
| `POST /api/notes/` | Створити нотатку → 201 | 422 |
| `GET /api/notes/{note_id}/` | Одна нотатка | 404, 422 |
| `PATCH /api/notes/{note_id}/` | Змінити надіслані поля | 404, 422 |
| `DELETE /api/notes/{note_id}/` | Видалити → 204 без тіла | 404, 422 |
| `POST /api/notes/{note_id}/pin/` | Закріпити / відкріпити | 404, 422 |

Ті самі адреси в DRF відповідають інакше: без входу — 403, погане тіло — 400 (а не 422), чужа нотатка — 404.
Опис кожного DRF-ендпоінта з прикладами запитів і відповідей — у
[README проєкту, розділ «Ендпоінти API»](crispy_notes_project/README.md#ендпоінти-api).

## Книга

| Тема | Де читати |
|---|---|
| DRF і FastAPI на одній задачі | [FastAPI і Django REST Framework](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_vs_drf/) (книга FastAPI) |
| Таблиця відповідностей Django → FastAPI | [Від Django до FastAPI: серіалізатори](https://nikoriakviktor.github.io/news_hub/reference/django_to_fastapi/#serializers) |
| Маршрути, параметри, 422 | [Параметри шляху і запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/), [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) |
| Звідки береться `/docs` | [OpenAPI: опис API з коду](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) |
| DRF: серіалізатори, ViewSet, роутер | [REST API на DRF](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/drf_rest_api_full/) і крок [10. REST API](https://nikoriakviktor.github.io/notes_chat_app/tutorials/10_rest_api/) книги Django |

## Запуск крок за кроком (`fastapi_notes.py`)

**1. Перейди в папку уроку** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_36_drf_fastapi
```

**2. Створи віртуальне середовище:**

```bash
python -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

**4. Встанови FastAPI і сервер:**

```bash
pip install fastapi uvicorn
```

**5. Запусти API** (Ctrl+C — зупинити; `--reload` перезапускає сервер після збереження файлу):

```bash
uvicorn fastapi_notes:app --reload
```

DRF-версію запускай за інструкцією [`crispy_notes_project/README.md`](crispy_notes_project/README.md) — вона теж
слухає порт 8000, тож запускай їх по черзі або дай одному `--port 8001`.

## Що відкрити

| Адреса | Що спробувати |
|---|---|
| http://127.0.0.1:8000/docs | Swagger UI: у кожного ендпоінта — опис і коди помилок. `POST /api/notes/` з `{"title": "Купити молоко", "priority": 2}` — 201; з `{"title": "", "priority": 9}` — 422 і список помилок по полях; `GET /api/notes/abc/` — 422, `/api/notes/99/` — 404 |
| http://127.0.0.1:8000/redoc | Та сама документація як довідник — порівняй зі схемою DRF |
| http://127.0.0.1:8000/openapi.json | Сира схема OpenAPI, з якої малюються обидві сторінки |

Перезапусти сервер — нотатки зникнуть: вони в пам'яті процесу. Базу для FastAPI підключаємо в уроці 39.
