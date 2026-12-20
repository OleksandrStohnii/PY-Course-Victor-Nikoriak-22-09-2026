# news_hub — урок 39: база даних (SQLAlchemy і Alembic)

> **Додатковий проєкт.** Основа уроку — [`notes_db`](../notes_db/README.md): ті самі ідеї на знайомих нотатках, простіше і крок за кроком. `news_hub` відкривай після нього.

`news_hub` — новинний агрегатор, наскрізний проєкт FastAPI-гілки курсу. Кожен урок бере проєкт попереднього і додає один шар. У цій версії новини переїжджають зі словника в пам'яті до **бази даних**: вони переживають перезапуск сервера, `url` унікальний на рівні бази, а API отримує повний CRUD. Схему бази описують міграції Alembic.

Код цієї папки збігається з кроком 3 книги [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/).

| Урок | Версія `news_hub` |
|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/README.md) | типізований парсер, `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/README.md) | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| **39** | **SQLAlchemy: новини в базі, повний CRUD, Alembic** ← ти тут |
| [40](../../lesson_40_middleware_redis/news_hub/README.md) | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/README.md) | тести: unit / integration, фікстури, моки, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/README.md) | Claude Code у проєкті, друге джерело — RSS |
| [44](../../lesson_44_llm_api/news_hub/README.md) | LLM: підсумок, тема, тональність |
| [47](../../lesson_47_security_advanced/news_hub/README.md) | безпека: JWT для адміна, захист від SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/README.md) | Telegram-бот |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/README.md) | Docker-образ |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/README.md) | Compose: nginx, PostgreSQL, Redis, міграції |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/README.md) | CI/CD на GitHub Actions |

## Що додає ця версія

- **Async SQLAlchemy 2** — `db.py` (engine, фабрика сесій, `get_db`: одна сесія й одна транзакція на запит, COMMIT до відповіді) і `tables.py` (`NewsRow` — таблиця `news`, `url` з `unique=True`).
- **`NewsRepository`** замість `NewsStore` — **ті самі методи** (`add_many`, `find`, `count`, `stats`, `clear`), тож ендпоінти уроку 38 не змінились. Увесь SQL — тільки в репозиторії. Дублікати відсікає `ON CONFLICT DO NOTHING`.
- **Повний CRUD** — `POST /api/news` (`201`, дублікат `url` → `409`), `GET` / `PATCH` / `DELETE /api/news/{news_id}` (`404`, якщо немає; `PATCH` змінює лише передані поля; `DELETE` → `204`).
- **Пошук** — `GET /api/news/search?q=…` у заголовках.
- **Alembic** — `migrations/versions/0001_news_table.py` створює таблицю. `lifespan` таблиць не створює: спершу `alembic upgrade head`.
- **Дві бази** — без `DATABASE_URL` це файл SQLite `news_hub.db`; з `DATABASE_URL` — PostgreSQL 16 з `docker-compose.yml`.

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 38](../../lesson_38_fastapi_basics/news_hub/README.md) (`parser.py`, `models.py`, `snapshot.py`, `scraper.py` не змінились):

| Файл | Зміна |
|---|---|
| `news_hub/store.py` | **видалено**: сховище в пам'яті замінив `NewsRepository` |
| `news_hub/db.py` | **новий**: `DATABASE_URL`, `make_engine`, `SessionFactory`, `get_db` |
| `news_hub/tables.py` | **новий**: `NewsRow` — таблиця `news` |
| `news_hub/repository.py` | **новий**: `BaseRepository` (загальний CRUD) і `NewsRepository` |
| `news_hub/api.py` | `StoreDep` → `RepoDep`; нові ендпоінти `POST /api/news`, `GET /api/news/search`, `GET` / `PATCH` / `DELETE /api/news/{news_id}`; моделі `NewsOut`, `NewsCreate`, `NewsPatch`; `lifespan` закриває пул з'єднань; описи помилок `404` / `409` для `/docs` |
| `migrations/`, `alembic.ini` | **нові**: Alembic, міграція `0001` — таблиця `news` |
| `docker-compose.yml` | **новий**: PostgreSQL 16 для розробки |
| `postman/news_hub.postman_collection.json` | 7 → 13 запитів: створити, дублікат, змінити, прочитати, видалити, «вже немає» |
| `tests/conftest.py`, `tests/test_crud.py` | **нові**: окрема база для тестів (SQLite у пам'яті або `TEST_DATABASE_URL`), 9 тестів CRUD |
| `tests/test_api.py` | фікстура `client` переїхала в `conftest.py` |
| `requirements.txt` | + `sqlalchemy[asyncio]`, `asyncpg`, `aiosqlite`, `alembic` |

## Карта коду

| Файл | Роль |
|---|---|
| `news_hub/parser.py`, `models.py`, `snapshot.py` | Парсер, `NewsItem`, знімок — з уроку 37 |
| `news_hub/scraper.py` | Сторінки rbc.ua через `aiohttp` — з уроку 38 |
| `news_hub/db.py` | Підключення до бази: engine, сесії, `get_db` (сесія й транзакція на запит) |
| `news_hub/tables.py` | `NewsRow` — таблиця `news` (SQLAlchemy 2.0, `Mapped`) |
| `news_hub/repository.py` | `NewsRepository` — увесь SQL: `add_many`, `create`, `find`, `search`, `stats`, `clear` |
| `news_hub/api.py` | FastAPI: 11 ендпоінтів — список, пошук, кількість, статистика, збір, CRUD |
| `migrations/env.py` | Alembic: адреса бази — з `DATABASE_URL`, async-підключення |
| `migrations/versions/0001_news_table.py` | Перша міграція: таблиця `news` з індексами |
| `alembic.ini` | Налаштування Alembic |
| `docker-compose.yml` | Сервіс `db`: PostgreSQL 16, користувач / пароль / база `news` / `news` / `news_hub` |
| `postman/news_hub.postman_collection.json` | Колекція Postman: 13 запитів з перевірками |
| `tests/conftest.py` | Тестова база й `TestClient` з підміненою `get_db` |
| `tests/test_api.py`, `tests/test_crud.py` | Тести API і CRUD |
| `examples/` | Що бачить `mypy` (з уроку 37) |

## Книга

Крок 3 «База даних: SQLAlchemy і Alembic» у книзі FastAPI News Hub:

- [Огляд кроку](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/) — проблема, ідея, архітектура «було → стало»
- [Engine, сесії й таблиця](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/engine_and_table/)
- [Репозиторій замість `NewsStore`](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/repository/)
- [Сесія на запит і COMMIT](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/session_per_request/)
- [Повний CRUD](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/crud/)
- [Міграції Alembic](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/alembic/)
- [Контрольна точка](https://nikoriakviktor.github.io/news_hub/tutorials/03_sqlalchemy_alembic/checkpoint/) — практика й самоперевірка

Теорія — [Частина V. Бази даних: SQLAlchemy async і Alembic](https://nikoriakviktor.github.io/news_hub/05_databases/):

- [SQL для API](https://nikoriakviktor.github.io/news_hub/05_databases/sql_for_api/)
- [SQLAlchemy async](https://nikoriakviktor.github.io/news_hub/05_databases/sqlalchemy_async/)
- [Транзакції й Unit of Work](https://nikoriakviktor.github.io/news_hub/05_databases/transactions_and_uow/)
- [Патерн Repository](https://nikoriakviktor.github.io/news_hub/05_databases/repository_pattern/)
- [Пул з'єднань](https://nikoriakviktor.github.io/news_hub/05_databases/connection_pool/)
- [Міграції Alembic](https://nikoriakviktor.github.io/news_hub/05_databases/migrations/)

і [Залежності: коли виконується код після `yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#yield-timing).

Сторінка уроку в книзі курсу — [урок 39](../../../../docs/modules/m4/lesson_39.md).

## Запуск крок за кроком

Потрібен Python 3.11 або новіший. Docker — лише для PostgreSQL (кроки 5–7); без нього проєкт працює на SQLite.

**1. Перейди в папку проєкту** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_39_fastapi_sqlalchemy/news_hub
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

Python 3.11+; macOS, WSL і типові помилки (`py` / `python3`, «running scripts is disabled», Windows блокує бібліотеку): [Запуск на Windows, Linux, macOS](../../RUNNING.md).

**4. Встанови залежності:**

```bash
pip install -r requirements.txt
```

**5. Обери базу.** Без `DATABASE_URL` проєкт працює з файлом `news_hub.db` (SQLite) у цій папці — тоді переходь одразу до кроку 8. Для PostgreSQL спершу запусти контейнер:

```bash
docker compose up -d db
```

**6. Перевір, що PostgreSQL готовий** — у колонці `STATUS` має бути `healthy`:

```bash
docker compose ps
```

**7. Вкажи адресу бази.** Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub"
```

Linux / macOS:

```bash
export DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub
```

Змінна діє лише в цьому вікні терміналу. Сервер і Alembic мають бачити **ту саму** `DATABASE_URL`.

**8. Створи таблиці міграцією:**

```bash
alembic upgrade head
```

Пропустиш цей крок — сервер стартує, `/health` відповідає, але `GET /api/news` поверне `500` (`no such table: news`): `lifespan` таблиць не створює.

**9. Запусти сервер:**

```bash
uvicorn news_hub.api:app --reload
```

Сервер слухає `http://127.0.0.1:8000`. Зупинити — `Ctrl+C`. Новини тепер у базі: після перезапуску вони на місці.

**10. Зупинити PostgreSQL** (дані лишаються в томі `pgdata`):

```bash
docker compose down
```

## Що відкрити

### http://127.0.0.1:8000/docs — Swagger UI

Кожен ендпоінт: **Try it out** → заповни параметри чи тіло → **Execute**. Пройди запити в такому порядку:

1. **`GET /health`** → `200`, `{"status": "ok"}`.
2. **`POST /api/scrape`** — зібрати новини зі знімка (мережа не потрібна):

    ```json
    {"source": "snapshot"}
    ```

    Перший раз `news_saved: 168`; повторно — `0`: унікальний `url` перевіряє сама база.

3. **`GET /api/news`** з `lang` = `uk` і `limit` = `5`. У кожної новини тепер є `id` і `scraped_at` — їх дає база.
4. **`GET /api/news/search`** з `q` = `гривн` — пошук у заголовках (без урахування регістру).
5. **`GET /api/news/count`** і **`GET /api/news/stats`**.
6. **`POST /api/news`** — додати новину вручну → `201`. Запам'ятай `id` з відповіді:

    ```json
    {
      "title": "Гривня зміцнилася до долара на міжбанку",
      "url": "https://www.rbc.ua/ukr/news/hryvnia-777.html",
      "published_time": "09:05"
    }
    ```

7. **Той самий `POST /api/news` ще раз** → `409`, `{"detail": "новина з url … уже є"}`.
8. **`PATCH /api/news/{news_id}`** з `id` з кроку 6 — змінюються лише передані поля → `200`:

    ```json
    {"category": "Економіка"}
    ```

    Спробуй `{"title": null}` → `422`: обов'язкове поле не можна стерти.

9. **`GET /api/news/{news_id}`** → `200` з новою категорією.
10. **`DELETE /api/news/{news_id}`** → `204` без тіла. Ще раз `GET` → `404`, `{"detail": "новини … немає"}`.
11. **Помилки перевірки:** `GET /api/news` з `lang` = `en` → `422`; `POST /api/scrape` з `{"pages": ["https://example.com/"]}` → `422`.
12. **`DELETE /api/news`** → `{"deleted": …}` — очистити таблицю.

Зупини сервер і запусти знову — без кроку 12 новини з кроку 2 лишаються в базі.

### Інші адреси

- http://127.0.0.1:8000/redoc — ReDoc: той самий опис API для читання; тут добре видно приклади відповідей `404` і `409`.
- http://127.0.0.1:8000/openapi.json — опис у форматі OpenAPI 3.1.
- http://127.0.0.1:8000/health — перевірка, що сервер працює (базу не чіпає).

### Postman

**Import** → `postman/news_hub.postman_collection.json` → **Run collection**: 13 запитів з перевірками, від `health` до «очистити». Запити передають `id` один одному через змінну колекції `newsId`.

Без Postman (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json
```

## Тести і типи

Усі тести на SQLite у пам'яті (очікується `32 passed`). Ні сервер, ні PostgreSQL не потрібні:

```bash
pytest -q
```

Перевірка типів пакета (очікується `Success: no issues found in 9 source files`):

```bash
mypy --strict news_hub
```

### Ті самі тести на PostgreSQL

Потрібен запущений контейнер `db` (крок 5). Тести очищують базу, тож їм потрібна окрема база `news_hub_test`. Створи її один раз:

```bash
docker compose exec db createdb -U news news_hub_test
```

Вкажи адресу тестової бази. Windows PowerShell:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub_test"
```

Linux / macOS:

```bash
export TEST_DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub_test
```

Запусти тести (очікується `32 passed`):

```bash
pytest -q
```
