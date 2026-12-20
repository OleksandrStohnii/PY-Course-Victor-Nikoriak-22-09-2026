# Урок 38. FastAPI basics + Postman + OpenAPI

У папці чотири речі. **Починай з першої.**

- [`fastapi_start/`](fastapi_start/README.md) — FastAPI з нуля для новачка: 12 кроків від «Привіт, FastAPI» до маленького CRUD-проєкту нотаток з кількох файлів;
- [`news_hub/`](news_hub/README.md) — крок 2 новинного агрегатора: перший FastAPI-застосунок курсу (інструкція — в його README);
- [`fastapi_demo/`](fastapi_demo/README.md) — сервер «async чи blocking: що витримає сервер» з бенчмарком;
- `bridge_drf_vs_fastapi.py` — міст з уроку 36: ті самі HTTP-запити до DRF і до FastAPI. Цей README — про нього.

Розбір — [урок 38 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_38/).

## Що змінилось порівняно з уроком 37

| Урок 37 | Урок 38 |
|---|---|
| Pydantic перевіряє словник у скрипті | Pydantic перевіряє тіло HTTP-запиту, FastAPI віддає 422 |
| Міст: серіалізатор DRF ↔ модель Pydantic | Міст: `NoteViewSet` (DRF) ↔ ендпоінти FastAPI — хто розбирає адресу, параметри й тіло |
| Без сервера | `news_hub` стає API: `/docs`, Postman-колекція; `fastapi_demo` — що робить `async def` з сервером |

## Карта коду

| Файл | Роль |
|---|---|
| [`fastapi_start/`](fastapi_start/README.md) | **Почни тут.** 12 кроків: hello → кілька ендпоінтів → параметри шляху й запиту → 404 → POST → response_model → CRUD → валідація й /docs → залежності (Depends) і їх ланцюжок → проєкт з файлів |
| `bridge_drf_vs_fastapi.py` | Скорочені API нотаток на FastAPI (3 ендпоінти) і на DRF (ViewSet без бази й входу); п'ять однакових запитів до обох через тестові клієнти, статуси й тіла — поруч |
| [`news_hub/`](news_hub/README.md) | Новинний агрегатор, крок 2: FastAPI-застосунок, Postman-колекція, тести |
| [`fastapi_demo/`](fastapi_demo/README.md) | async vs blocking: 8 ендпоінтів, `load_test.py`, Streamlit-панель |
| `Як працює FastAPI.html` | Презентація — відкрий у браузері |

Ендпоінти FastAPI в мості (описані для Swagger, хоча скрипт викликає їх без сервера):

| Метод і шлях | Що робить | Помилки |
|---|---|---|
| `GET /api/notes/` | Список, `?search=` | — |
| `GET /api/notes/{note_id}/` | Одна нотатка | 404, 422 |
| `POST /api/notes/` | Створити → 201 | 422 |

## Книга

| Тема | Де читати (книга FastAPI News Hub) |
|---|---|
| DRF і FastAPI на одній задачі | [FastAPI і Django REST Framework](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_vs_drf/) |
| Маршрути, параметри, 422 | [Параметри шляху і запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/), [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) |
| `/docs` і Postman | [OpenAPI: опис API з коду](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/), [OpenAPI і Postman](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/openapi_and_postman/) |
| Перший застосунок `news_hub` | [Застосунок FastAPI](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/fastapi_app/) |

## Запуск моста крок за кроком

**1. Перейди в папку уроку** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_38_fastapi_basics
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
py -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

Python 3.11+; macOS, WSL і типові помилки (`py` / `python3`, «running scripts is disabled», Windows блокує бібліотеку): [Запуск на Windows, Linux, macOS](../RUNNING.md).

**4. Встанови бібліотеки** (без Django і DRF скрипт покаже лише FastAPI):

```bash
pip install fastapi httpx django djangorestframework
```

**5. Спершу передбач статус кожного запиту в обох стовпцях, потім запусти:**

```bash
python bridge_drf_vs_fastapi.py
```

**Swagger моста (необов'язково).** Той самий `app` можна підняти сервером:

```bash
pip install uvicorn
```

```bash
uvicorn bridge_drf_vs_fastapi:app
```

## Що відкрити

- Вивід скрипта: `/api/notes/abc/` — DRF 404 (перевірку пише програміст), FastAPI 422 (перевіряє анотація `int`);
  погане тіло — DRF 400, FastAPI 422; `"priority": "3"` обидва перетворюють на число.
- http://127.0.0.1:8000/docs (якщо запустив uvicorn) — три ендпоінти з описами й кодами помилок; `GET /api/notes/{note_id}/` з `abc` — та сама 422, що у виводі.
