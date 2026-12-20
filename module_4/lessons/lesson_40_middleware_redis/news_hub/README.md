# news_hub — урок 40: middleware, кеш і Redis

> **Додатковий проєкт.** Основа уроку — [`notes_middleware`](../notes_middleware/README.md): ті самі middleware, кеш і rate limit на простому API нотаток, з порівнянням з Django. Сюди — коли нотатки зрозумілі.

`news_hub` — новинний агрегатор, наскрізний проєкт FastAPI-гілки курсу. Кожен урок бере проєкт попереднього і додає один шар. У цій версії поруч із базою з'являється **Redis**. Стрічка й статистика кешуються, частий збір новин обмежено (`429`), а довгий збір іде у фоні (`202` і статус задачі). **Middleware** додає до кожної відповіді id запиту й час обробки.

Код цієї папки збігається з кроком 4 книги [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/).

| Урок | Версія `news_hub` |
|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/README.md) | типізований парсер, `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/README.md) | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/README.md) | SQLAlchemy: новини в базі, повний CRUD, Alembic |
| **40** | **middleware, кеш і rate limit на Redis, фоновий збір** ← ти тут |
| [42](../../lesson_42_api_testing/news_hub/README.md) | тести: unit / integration, фікстури, моки, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/README.md) | Claude Code у проєкті, друге джерело — RSS |
| [44](../../lesson_44_llm_api/news_hub/README.md) | LLM: підсумок, тема, тональність |
| [47](../../lesson_47_security_advanced/news_hub/README.md) | безпека: JWT для адміна, захист від SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/README.md) | Telegram-бот |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/README.md) | Docker-образ |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/README.md) | Compose: nginx, PostgreSQL, Redis, міграції |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/README.md) | CI/CD на GitHub Actions |

## Що додає ця версія

- **Middleware навколо кожного запиту:** `request_context` дає заголовки `X-Request-ID` і `X-Process-Time` та рядок журналу. `rate_limit` пропускає не більше 5 запитів `POST /api/scrape…` за 60 с з однієї адреси; понад ліміт — `429` і `Retry-After`. `invalidate_cache` скидає кеш після успішного запису в новини — уже після COMMIT.
- **Кеш у Redis (cache-aside):** `GET /api/news` і `GET /api/news/stats` зберігаються на 60 с. Заголовок `X-Cache: MISS` означає «порахували в базі», `HIT` — «взяли з кешу». Кеш скидається збільшенням версії (`INCR`), а не перебором ключів.
- **Фоновий збір:** `POST /api/scrape/jobs` одразу відповідає `202` з `job_id`. Сам збір іде в `BackgroundTasks` зі своєю сесією бази. Статус (`queued` → `running` → `done` / `failed`) зберігається в Redis добу: `GET /api/scrape/jobs/{job_id}`.
- **Redis без сервера:** `REDIS_URL=fakeredis://` тримає дані в пам'яті процесу. Це для тестів і пробного запуску.

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 39](../../lesson_39_fastapi_sqlalchemy/news_hub/README.md). `repository.py`, `tables.py`, `db.py`, міграції й модулі з уроків 37–38 не змінились: Redis з'явився **поруч** із базою, а не замість неї.

| Файл | Зміна |
|---|---|
| `news_hub/cache.py` | **новий**: `REDIS_URL`, `make_redis` (зокрема `fakeredis://`), `get_redis`, `NewsCache` (ключ з параметрів + версія, TTL 60 с) |
| `news_hub/middleware.py` | **новий**: `request_context`, `RateLimiter` + `rate_limit` (`RATE_LIMIT_REQUESTS`, `RATE_LIMIT_WINDOW`), `invalidate_cache` |
| `news_hub/jobs.py` | **новий**: `JobStatus`, `JobStore` (hash `job:<id>` у Redis, TTL доба), `run_scrape_job` |
| `news_hub/api.py` | `lifespan` налаштовує журнал і відкриває / закриває Redis; три middleware; `GET /api/news` і `/stats` читають кеш; нові `POST /api/scrape/jobs` (`202`) і `GET /api/scrape/jobs/{job_id}`; у `/docs` описано `429` з `Retry-After`; версія API 0.4.0 |
| `docker-compose.yml` | + сервіс `redis` (Redis 7) поруч із `db` |
| `postman/news_hub.postman_collection.json` | 13 → 16 запитів: «ще раз — з кешу», «фоновий збір», «статус задачі» |
| `tests/conftest.py` | `REDIS_URL` = `fakeredis://` (або `TEST_REDIS_URL`), Redis очищується перед кожним тестом |
| `tests/test_redis.py` | **новий**: 9 тестів — кеш, інвалідація, rate limit, фоновий збір |
| `tests/test_api.py` | список шляхів OpenAPI доповнено `/api/scrape/jobs…` |
| `requirements.txt` | + `redis`, `fakeredis` |

## Карта коду

| Файл | Роль |
|---|---|
| `news_hub/parser.py`, `models.py`, `snapshot.py` | Парсер, `NewsItem`, знімок — з уроку 37 |
| `news_hub/scraper.py` | Сторінки rbc.ua через `aiohttp` — з уроку 38 |
| `news_hub/db.py`, `tables.py`, `repository.py` | База: сесія на запит, таблиця `news`, `NewsRepository` — з уроку 39 |
| `news_hub/cache.py` | Клієнт Redis і `NewsCache` — cache-aside з версією |
| `news_hub/middleware.py` | `X-Request-ID` / `X-Process-Time`, rate limit → `429`, інвалідація кешу |
| `news_hub/jobs.py` | Фоновий збір: статус задачі в Redis |
| `news_hub/api.py` | FastAPI: 13 ендпоінтів — список (кеш), пошук, статистика (кеш), збір одразу й у фоні, CRUD |
| `migrations/`, `alembic.ini` | Alembic, міграція `0001` — таблиця `news` (з уроку 39) |
| `docker-compose.yml` | `db` — PostgreSQL 16, `redis` — Redis 7, для розробки |
| `postman/news_hub.postman_collection.json` | Колекція Postman: 16 запитів з перевірками |
| `tests/conftest.py` | Тестова база й Redis (`fakeredis://` або `TEST_REDIS_URL`) |
| `tests/test_api.py`, `test_crud.py`, `test_redis.py` | Тести API, CRUD, кешу, лімітів і фонового збору |

## Книга

Крок 4 «Middleware, кеш і Redis» у книзі FastAPI News Hub:

- [Огляд кроку](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/) — проблема, ідея, архітектура «було → стало»
- [Middleware](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/middleware/)
- [Кеш стрічки в Redis](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/cache/)
- [Rate limit: 429 і Retry-After](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/rate_limit/)
- [Фоновий збір: 202 і статус](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/background_jobs/)
- [Контрольна точка](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/checkpoint/) — практика, самоперевірка, [типові помилки](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/checkpoint/#mistakes)

Теорія — [Частина VI. Middleware, кеш і фонові задачі](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/):

- [Middleware](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/middleware/)
- [CORS](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/cors/)
- [Redis для API](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/redis_basics/)
- [Стратегії кешу](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/caching/)
- [Rate limit](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/rate_limiting/)
- [Фонові задачі й черги](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/background_jobs/)

Сторінка уроку в книзі курсу — [урок 40](../../../../docs/modules/m4/lesson_40.md).

## Запуск крок за кроком

Потрібен Python 3.11 або новіший. Docker потрібен для Redis і PostgreSQL. Без Docker можна працювати з `REDIS_URL=fakeredis://` і SQLite.

**1. Перейди в папку проєкту** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_40_middleware_redis/news_hub
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
python -m venv .venv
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

**4. Встанови залежності:**

```bash
pip install -r requirements.txt
```

**5. Запусти Redis і PostgreSQL** (PostgreSQL можна не запускати — тоді база буде SQLite; запусти лише `redis`):

```bash
docker compose up -d db redis
```

**6. Перевір, що обидва сервіси `healthy`:**

```bash
docker compose ps
```

**7. Вкажи адреси.** Windows PowerShell — по одній команді:

```powershell
$env:REDIS_URL = "redis://localhost:6379/0"
```

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub"
```

Linux / macOS:

```bash
export REDIS_URL=redis://localhost:6379/0
```

```bash
export DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub
```

Без `DATABASE_URL` база — файл SQLite `news_hub.db` у цій папці. Без `REDIS_URL` застосунок іде на `redis://localhost:6379/0`. Без Docker вистав `REDIS_URL` у `fakeredis://`: кеш і ліміти працюватимуть, але в пам'яті процесу — зникнуть після перезапуску. Необов'язкові `RATE_LIMIT_REQUESTS` (типово `5`) і `RATE_LIMIT_WINDOW` (типово `60` с) змінюють ліміт збору.

**8. Створи таблиці міграцією** (з тією самою `DATABASE_URL`, що й сервер):

```bash
alembic upgrade head
```

**9. Запусти сервер:**

```bash
uvicorn news_hub.api:app --reload
```

Сервер слухає `http://127.0.0.1:8000`. У журналі на кожен запит є рядок з id запиту, методом, шляхом, кодом і часом. Забув запустити Redis — `/health` працює, а `GET /api/news` поверне `500` з `redis.exceptions.ConnectionError` у журналі.

**10. Зупинити контейнери** (дані PostgreSQL лишаються в томі `pgdata`):

```bash
docker compose down
```

## Що відкрити

### http://127.0.0.1:8000/docs — Swagger UI

Кожен ендпоінт: **Try it out** → заповни параметри чи тіло → **Execute**. Нове в цьому уроці видно в блоці **Response headers** під відповіддю. Порядок:

1. **`GET /health`** → `200`. У заголовках — `x-request-id` і `x-process-time`.
2. **`POST /api/scrape`** — зібрати знімок:

    ```json
    {"source": "snapshot"}
    ```

3. **`GET /api/news`** з `lang` = `uk` і `limit` = `5` → заголовок `x-cache: MISS`. **Execute ще раз** протягом 60 с → `x-cache: HIT`, а `x-process-time` помітно менший: база не потрібна.
4. **`GET /api/news/stats`** — так само: `MISS`, потім `HIT`.
5. **`POST /api/news`** → `201`:

    ```json
    {
      "title": "Гривня зміцнилася до долара на міжбанку",
      "url": "https://www.rbc.ua/ukr/news/hryvnia-777.html",
      "published_time": "09:05"
    }
    ```

    Повтори `GET /api/news` з кроку 3 → знову `x-cache: MISS`: після запису кеш скинуто.

6. **`PATCH`**, **`GET`**, **`DELETE /api/news/{news_id}`** з `id` з кроку 5 — як в уроці 39 (`{"category": "Економіка"}` → `200`, `DELETE` → `204`, потім `GET` → `404`).
7. **`POST /api/scrape/jobs`** → `202` одразу, у відповіді `job_id` і `"status": "queued"`:

    ```json
    {"source": "snapshot"}
    ```

8. **`GET /api/scrape/jobs/{job_id}`** з `job_id` з кроку 7 → `"status": "done"`, `news_found: 168`. Неіснуючий `job_id` → `404`.
9. **Rate limit:** повторюй `POST /api/scrape` з `{"source": "snapshot"}`. Ліміт спільний для `/api/scrape` і `/api/scrape/jobs`: шостий запит за 60 с отримає `429`, заголовок `retry-after` і `{"detail": "забагато запитів: 5 за 60 с; спробуй через … с"}`.
10. **`DELETE /api/news`** — очистити таблицю (і скинути кеш).

### Інші адреси

- http://127.0.0.1:8000/redoc — ReDoc: той самий опис API. Тут видно опис кешу й лімітів у вступі та приклади відповідей `404`, `409`, `429`.
- http://127.0.0.1:8000/openapi.json — опис у форматі OpenAPI 3.1, версія API `0.4.0`.
- http://127.0.0.1:8000/health — перевірка, що сервер працює (Redis і базу не чіпає).

### Postman

**Import** → `postman/news_hub.postman_collection.json` → **Run collection**: 16 запитів з перевірками. Серед них «ще раз — з кешу» (`X-Cache: HIT`), «фоновий збір» (`202`) і «статус задачі». Ліміт збору — 5 запитів за 60 с, тож між двома прогонами колекції почекай хвилину.

Без Postman (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json
```

## Тести і типи

Усі тести на SQLite у пам'яті й fakeredis (очікується `41 passed`). Ні сервер, ні Docker не потрібні:

```bash
pytest -q
```

Перевірка типів пакета (очікується `Success: no issues found in 12 source files`):

```bash
mypy --strict news_hub
```

### Ті самі тести на справжніх PostgreSQL і Redis

Потрібні запущені `db` і `redis` (крок 5). Тести очищують базу, тож їм потрібна окрема база `news_hub_test`. Створи її один раз:

```bash
docker compose exec db createdb -U news news_hub_test
```

Вкажи адреси. Redis-база `15` очищується перед кожним тестом — не використовуй її для інших даних. Windows PowerShell — по одній команді:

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

Запусти тести (очікується `41 passed`):

```bash
pytest -q
```
