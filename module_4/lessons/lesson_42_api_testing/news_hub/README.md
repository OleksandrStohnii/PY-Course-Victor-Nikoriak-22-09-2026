# news_hub — урок 42: тести API (крок 5 книги)

> **Додатковий проєкт.** Основа уроку — [`notes_testing`](../notes_testing/README.md): ті самі шари тестів, підміна залежностей, покриття й CI на простому API нотаток, з порівнянням з Django. Сюди — коли нотатки зрозумілі.

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM → безпека →
Telegram-бот → Docker. Кожен урок — рефакторинг проєкту попереднього. Код цієї папки — крок 5 книги
[news_hub](https://nikoriakviktor.github.io/news_hub/) без змін.

**Що додає цей урок.** Ззовні застосунок майже не змінюється — змінюються його тести. 41 тест уроку 40 лежав у п'яти
файлах і мовчав про чотири помилки в коді. Тести перебудовано в шари `unit/` та `integration/` з маркерами, додано
збережені HTML-сторінки, мок мережі за правилом «patch where used», фейковий HTTP-сервер замість моку, асинхронний
клієнт `httpx.AsyncClient`, справжній `get_db` і звіт покриття гілок. Кожна з чотирьох знахідок виправлена в коді.
Тепер тестів 86.

| Урок | Крок книги | Що додається |
|---|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/) | 1 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/) | 2 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/) | 3 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/) | 4 | middleware, кеш і rate limit на Redis, фоновий збір |
| **42** | **5** | **тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття** ← ти тут |
| [43](../../lesson_43_ai_dev_tools/news_hub/) | 6 | Claude Code у проєкті: `CLAUDE.md`, дозволи, hook; друге джерело — RSS «Української правди», написане AI за тестами |
| [44](../../lesson_44_llm_api/news_hub/) | 7 | LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic) за спільним інтерфейсом, перевірка Pydantic, кеш, circuit breaker |
| [47](../../lesson_47_security_advanced/news_hub/) | 8 | безпека: запис лише адміну з JWT, RSS-джерела за URL без SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/) | 9 | Telegram-бот: `/news`, `/digest`, підписки на слова й сповіщення, webhook у FastAPI |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/) | 10 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/) | 11 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим кроком, бот, бекап |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/) | 12 | CI/CD: GitHub Actions — тести, мінімальні версії, PostgreSQL, mypy, образ + smoke |

## Що змінилось порівняно з попереднім уроком

Порівняння з [`lesson_40_middleware_redis/news_hub`](../../lesson_40_middleware_redis/news_hub/) (`diff -r`, без `README.md`):

**Тести — перебудовано**

| Було (урок 40) | Стало (урок 42) |
|---|---|
| `tests/test_models.py`, `test_parser.py`, `test_api.py`, `test_crud.py`, `test_redis.py` — 41 тест в одній папці | `tests/unit/` (`test_models.py`, `test_parser.py`, `test_pipeline.py`, `test_scraper.py`) і `tests/integration/` (`test_api.py`, `test_async_api.py`, `test_crud.py`, `test_db.py`, `test_redis.py`, `test_scraper_server.py`) — 86 тестів |
| HTML-розмітка рядками в тестах | `tests/fixtures/rbc_newsline_item.html` (фрагмент справжньої стрічки) і `demo_newsline.html`; фікстура `html("…")` у `tests/conftest.py` |
| тестова новина — словник у кожному тесті | `tests/factories.py`: `make_raw(**зміни)` |
| маркерів немає | `pytest.ini`: маркери `unit` / `integration` (ставляться за назвою папки), `asyncio_default_fixture_loop_scope` |
| — | `tests/integration/conftest.py`: `client` (TestClient) і `aclient` (`httpx.AsyncClient`), SQLite у пам'яті або PostgreSQL з `TEST_DATABASE_URL` |
| — | `.coveragerc`: покриття гілок, `concurrency = thread,greenlet` (async SQLAlchemy) |
| — | `requirements.txt`: `pytest-asyncio`, `pytest-cov` |

**Код — чотири виправлення, які знайшли нові тести**

| Файл | Що виправлено | Хто знайшов |
|---|---|---|
| `news_hub/models.py` | `published_time` приймає і «HH:MM», і ISO з атрибута `<time datetime="2024-05-08T10:30:00">` (раніше модель відхиляла такі новини) | тест конвеєра «парсер → модель» на збереженій сторінці |
| `news_hub/scraper.py` | `resp.text(errors="replace")`: один битий байт UTF-8 більше не валить увесь збір | скрапер проти локального aiohttp-сервера |
| `news_hub/models.py`, `news_hub/api.py` | `is_rbc_host` замість `endswith("rbc.ua")`: `https://fakerbc.ua/` більше не проходить у `pages` і `url` | непокрита гілка у звіті покриття |
| `news_hub/parser.py` | `_classes` пропускає `None`: з beautifulsoup4 4.12 (дозволена в `requirements.txt`) парсер падав з `TypeError` | прогін на мінімальних версіях залежностей |

У `api.py` ще оновлено версію (`0.5.0`) і опис для Swagger. Ендпоінти ті самі, що в уроці 40.

## Карта коду

```
news_hub/
├── news_hub/
│   ├── parser.py     ← parse_rbc_news + типи: HTML → list[RawNews]; урок 42: _classes на bs4 4.12
│   ├── models.py     ← NewsItem (Pydantic), validate_news; урок 42: ISO-час, is_rbc_host
│   ├── snapshot.py   ← знімок стрічки: data/rbc_news_snapshot.json → list[RawNews]
│   ├── scraper.py    ← сторінки rbc.ua через aiohttp — разом (gather) або по черзі; урок 42: errors="replace"
│   ├── db.py         ← engine, сесії, get_db (сесія й транзакція на запит)
│   ├── tables.py     ← NewsRow — таблиця news (SQLAlchemy 2.0)
│   ├── repository.py ← NewsRepository — увесь SQL
│   ├── cache.py      ← клієнт Redis, NewsCache (cache-aside з версією)
│   ├── middleware.py ← X-Request-ID / X-Process-Time, rate limit → 429, інвалідація кешу
│   ├── jobs.py       ← фоновий збір, статус задачі в Redis
│   └── api.py        ← FastAPI: /api/news (+ CRUD, кеш), /stats, POST /api/scrape, /api/scrape/jobs
├── data/rbc_news_snapshot.json   ← 168 новин, зібраних parse_rbc_news
├── migrations/       ← Alembic (0001: таблиця news)
├── alembic.ini
├── docker-compose.yml ← PostgreSQL 16 і Redis 7 для розробки
├── postman/news_hub.postman_collection.json   ← 16 запитів з перевірками
├── examples/         ← before_dict.py / after_typed.py — що бачить mypy
├── pytest.ini        ← урок 42: маркери unit / integration, asyncio
├── .coveragerc       ← урок 42: покриття гілок, concurrency = thread,greenlet
└── tests/
    ├── conftest.py   ← фікстура html("…"), маркер за папкою
    ├── factories.py  ← make_raw(**зміни) — тестова новина
    ├── fixtures/     ← збережені сторінки: справжній фрагмент rbc.ua і демо-розмітка
    ├── unit/         ← парсер, модель, конвеєр, скрапер під моком (без бази й мережі)
    └── integration/  ← API (TestClient і httpx.AsyncClient), CRUD, Redis, справжній get_db,
                        скрапер проти локального aiohttp-сервера
```

## Книга

Крок книги: [Крок 5. Тестування API](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/) — розбір кожної зміни з «було → стало».

- [Шари тестів: unit і integration](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/test_layers/)
- [Збережені сторінки замість рядків](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/html_fixtures/)
- [Мок мережі: patch where used](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/mock_network/)
- [Фейк замість моку: локальний HTTP-сервер](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/fake_server/)
- [API асинхронно: httpx.AsyncClient](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/async_client/)
- [Покриття: що тести не зачепили](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/coverage/)
- [Мінімальні версії залежностей](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/min_versions/)
- [Контрольна точка: крок 5](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/checkpoint/)

Теорія до уроку:

- [Частина VII. Тестування API — огляд](https://nikoriakviktor.github.io/news_hub/07_testing/)
- [Основи pytest: тест, assert, parametrize, маркери](https://nikoriakviktor.github.io/news_hub/07_testing/pytest_basics/)
- [Фікстури: scope, yield, conftest.py, tmp_path, monkeypatch](https://nikoriakviktor.github.io/news_hub/07_testing/fixtures/)
- [Підміни: dummy, stub, mock, spy, fake](https://nikoriakviktor.github.io/news_hub/07_testing/test_doubles/)
- [Тестування FastAPI: TestClient, AsyncClient, dependency_overrides](https://nikoriakviktor.github.io/news_hub/07_testing/testing_fastapi/)
- [Тести з базою даних: SQLite чи PostgreSQL, транзакція на тест](https://nikoriakviktor.github.io/news_hub/07_testing/test_databases/)
- [Якість тестів: покриття, мутації, мінімальні версії](https://nikoriakviktor.github.io/news_hub/07_testing/quality/)
- [Карта тестів проєкту](https://nikoriakviktor.github.io/news_hub/deep_dive/test_map/)
- [OpenAPI: опис API з коду (Swagger, ReDoc)](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/)

Сторінка уроку в книзі курсу: [Урок 42](../../../../docs/modules/m4/lesson_42.md).

## Запуск крок за кроком

### 1. Папка проєкту

Усі команди нижче — з папки `news_hub/` цього уроку (поруч із `alembic.ini` і `requirements.txt`). З кореня репозиторію курсу:

```bash
cd module_4/lessons/lesson_42_api_testing/news_hub
```

### 2. Віртуальне середовище (Python 3.11+)

Windows PowerShell:

```powershell
py -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

Якщо PowerShell не дає запустити скрипт активації, один раз дозволь локальні скрипти й повтори активацію:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

Linux / macOS:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

### 3. Залежності

```bash
pip install -r requirements.txt
```

### 4. База і Redis

Змінні середовища живуть лише в поточному терміналі: відкрив новий — задай їх ще раз (і активуй venv).

**Варіант А — без Docker.** База — файл `news_hub.db` (SQLite, створюється сам, коли `DATABASE_URL` не задано),
Redis — у пам'яті процесу (пакет fakeredis). Кеш і лічильники лімітів зникають після перезапуску сервера.

Windows PowerShell:

```powershell
$env:REDIS_URL = "fakeredis://"
```

Linux / macOS:

```bash
export REDIS_URL=fakeredis://
```

**Варіант Б — PostgreSQL 16 і Redis 7 у Docker** (`docker-compose.yml` поруч; потрібен Docker Desktop або Docker Engine):

```bash
docker compose up -d db redis
```

Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub"
```

```powershell
$env:REDIS_URL = "redis://localhost:6379/0"
```

Linux / macOS:

```bash
export DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub
```

```bash
export REDIS_URL=redis://localhost:6379/0
```

Зупинити контейнери, коли закінчиш (дані бази лишаються в томі `pgdata`):

```bash
docker compose down
```

### 5. Міграції

Створює або оновлює таблиці в базі з `DATABASE_URL` (або у `news_hub.db`):

```bash
alembic upgrade head
```

### 6. Сервер

```bash
uvicorn news_hub.api:app --reload
```

Сервер слухає http://127.0.0.1:8000. Зупинити — `Ctrl+C`.

## Що відкрити

| Адреса | Що там |
|---|---|
| http://127.0.0.1:8000/docs | Swagger UI: усі ендпоінти з описами, прикладами й кнопкою **Try it out** |
| http://127.0.0.1:8000/redoc | ReDoc: той самий опис для читання — зручно шукати коди відповідей і поля |
| http://127.0.0.1:8000/openapi.json | сам опис OpenAPI (JSON), з якого побудовані обидві сторінки й Postman |
| http://127.0.0.1:8000/health | `{"status": "ok"}` — сервер працює |

### Swagger: що спробувати по черзі

Відкрий ендпоінт → **Try it out** → заповни → **Execute**. Під відповіддю видно код, тіло й заголовки.

1. `GET /health` → `200 {"status": "ok"}`.
2. `POST /api/scrape` з тілом `{"source": "snapshot"}` — збережений знімок стрічки rbc.ua, мережа не потрібна →
   `news_saved: 168`. Не більше 5 зборів за 60 с з однієї адреси, далі `429` і заголовок `Retry-After`.
3. `GET /api/news` з `limit=5`, `lang=uk` → п'ять українських новин. Виконай ще раз і подивись заголовок `x-cache`:
   `MISS` → `HIT` (відповідь з Redis).
4. `GET /api/news/search` з `q=Україна`; `GET /api/news/count`; `GET /api/news/stats`.
5. `GET /api/news/{news_id}` з `news_id=1`; з `news_id=999999` → `404 {"detail": "новини 999999 немає"}`.
6. `POST /api/news` (новина вручну):
   ```json
   {"title": "Тестова новина курсу про API", "url": "https://www.rbc.ua/ukr/news/test-course-1.html", "published_time": "14:30"}
   ```
   → `201` і `id` нової новини; той самий запит удруге → `409`; адреса не з rbc.ua → `422`.
7. `PATCH /api/news/{news_id}` (id з кроку 6) з `{"category": "Політика"}` → `200`; `DELETE /api/news/{news_id}` → `204`.
8. `POST /api/scrape/jobs` з `{"source": "snapshot"}` → `202` і `job_id`; потім `GET /api/scrape/jobs/{job_id}` —
   `queued` → `running` → `done`.
9. Помилки перевірки: `GET /api/news?lang=en` → `422`, у `detail` видно поле й причину.

### Postman

Postman → **Import** → файл `postman/news_hub.postman_collection.json` → **Run collection**. 16 запитів по черзі
збирають знімок, читають з кешу, перевіряють помилки, проходять CRUD і фоновий збір; у кожного — тести відповіді.
Останній запит (`13. очистити`) видаляє всі новини.

Без Postman — той самий прогін у терміналі (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json
```

Свіжа стрічка (коли `www.rbc.ua` доступний з мережі) — `POST /api/scrape` з `{}` або `{"mode": "sequential"}`;
у відповіді — час кожної сторінки й помилки, якщо сторінка не завантажилась.

## Тести

Тестам не потрібні ні Docker, ні мережа, ні ключі: SQLite у пам'яті, fakeredis, локальні фейкові сервери.

```bash
pytest
```

Очікуваний результат: `86 passed`.

Лише швидкі unit-тести (без бази, Redis і мережі):

```bash
pytest -m unit
```

Покриття гілок (налаштування — `.coveragerc`):

```bash
pytest --cov=news_hub
```

Перевірка типів:

```bash
mypy --strict news_hub
```

Ті самі тести на справжніх PostgreSQL і Redis (Варіант Б вище; базу `news_hub_test` створи заздалегідь, Redis-база 15
очищується перед кожним тестом). Лише так ловиться гонка в rate limit: fakeredis не віддає керування циклу подій.

```bash
docker compose exec db createdb -U news news_hub_test
```

Windows PowerShell:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub_test"
```

```powershell
$env:TEST_REDIS_URL = "redis://localhost:6379/15"
```

Linux / macOS:

```bash
export TEST_DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub_test
```

```bash
export TEST_REDIS_URL=redis://localhost:6379/15
```

```bash
pytest
```
