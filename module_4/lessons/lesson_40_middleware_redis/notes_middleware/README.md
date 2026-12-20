# notes_middleware — навколо кожного запиту: middleware, кеш у Redis, rate limit

Продовження [`notes_db`](../../lesson_39_fastapi_sqlalchemy/notes_db/README.md). Там API нотаток навчився зберігати дані в базі. Тут — те, що відбувається **навколо** кожного запиту: заголовки для всіх відповідей, CORS для браузера, стискання, кеш частого списку і захист від клієнта, що надсилає сотні запитів.

**Головне правило папки:** `routers/notes.py` у всіх чотирьох кроках — той самий файл, що в уроках 38–39, ні символу різниці. Middleware обгортають застосунок зовні, кеш ховається в сховищі, rate limit підключається в `main.py`.

І **поруч — Django**: [`django_compare/`](django_compare/README.md) — ті самі middleware і кеш у Django, щоб порівнювати не на словах, а запусками.

Цей файл — **карта**: обираєш крок і переходиш у його README.

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — той самий шлях як історія: розділи [12. Middleware](https://nikoriakviktor.github.io/news_hub/notes_tutorial/12_middleware/), [13. Кеш у Redis](https://nikoriakviktor.github.io/news_hub/notes_tutorial/13_cache/), [14. Rate limit](https://nikoriakviktor.github.io/news_hub/notes_tutorial/14_rate_limit/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Підготовка](#підготовка)
- [Клієнт з Python: ноутбук `requests`](#клієнт-з-python-ноутбук-requests)
- [Django ↔ FastAPI: middleware](#django--fastapi-middleware)
- [Middleware чи залежність: що куди](#middleware-чи-залежність-що-куди)
- [Типові помилки](#типові-помилки)
- [Далі: урок 41 — `notes_auth`](#далі-урок-41--notes_auth)
- [Далі: `news_hub`](#далі-news_hub)

## Карта кроків

| Крок | Папка | Тема | Що нового | Аналогія в Django |
|---|---|---|---|---|
| 1 | [`step_01_middleware/`](step_01_middleware/README.md) | Свої middleware | `async def mw(request, call_next)`, «цибуля», `X-Request-ID`, `X-Process-Time`, `request.state` | клас з `__call__`, список `MIDDLEWARE` |
| 2 | [`step_02_builtin/`](step_02_builtin/README.md) | Готові middleware | `CORSMiddleware`, `GZipMiddleware`, пастка з порядком | стандартні 7 у `settings.MIDDLEWARE`, `django-cors-headers` |
| 3 | [`step_03_redis_cache/`](step_03_redis_cache/README.md) | Кеш у Redis | Redis, `fakeredis`, `CachedNoteStorage`, скидання версією | `CACHES`, `cache.get/set`, `@cache_page` |
| 4 | [`step_04_rate_limit/`](step_04_rate_limit/README.md) | Rate limit | `INCR` + `EXPIRE NX` у транзакції, `429`, `Retry-After`, залежність на роутер | DRF throttling |
| — | [`django_compare/`](django_compare/README.md) | Django поруч | ті самі 3 middleware, `process_view`, кеш списку | — |

```text
урок 39, крок 4        крок 1                крок 2              крок 3                 крок 4
нотатки в базі    →    свої middleware   →   CORS + GZip     →   кеш списку в Redis →   rate limit на зміни
                       X-Request-ID,         браузер з іншого    GET удруге —            6-й POST за хвилину
                       X-Process-Time        сайту, стискання    без SQL                 → 429
```

```text
notes_middleware/
├── README.md                   ← ти тут: карта
├── requests_middleware.ipynb   клієнт: requests до FastAPI і Django поруч — заголовки, CORS, кеш, 429
├── step_01_middleware/         middleware.py: add_process_time, add_request_id
├── step_02_builtin/            + CORSMiddleware, GZipMiddleware
├── step_03_redis_cache/        + cache.py: Redis, NoteCache, CachedNoteStorage
├── step_04_rate_limit/         + rate_limit.py: RateLimiter, limit_writes
└── django_compare/             Django: ті самі middleware і кеш
```

## Що міняється від кроку до кроку

| Файл | Урок 39, крок 4 | Крок 1 | Крок 2 | Крок 3 | Крок 4 |
|---|---|---|---|---|---|
| `routers/notes.py` | ендпоінти | = | = | = | = |
| `storage.py` | ORM | = | = | = | = |
| `middleware.py` | — | `add_process_time`, `add_request_id` | = | = | = |
| `main.py` | `log_requests` | + 2 middleware | + CORS, GZip | = (опис) | + `dependencies=[limit_writes]` |
| `cache.py` | — | — | — | `get_redis`, `NoteCache`, `CachedNoteStorage` | = |
| `dependencies.py` | `StorageDep` | = | = | `StorageDep` → `CachedNoteStorage` | = |
| `rate_limit.py` | — | — | — | — | `RateLimiter`, `limit_writes` |
| `requirements.txt` | | = | = | + `redis`, `fakeredis` | = |

Порядок middleware у кроках 2–4 (зовнішній → внутрішній):

```text
запит ──► request_log ──► CORS ──► add_request_id ──► add_process_time ──► GZip ──► [limit_writes] ──► ендпоінт
```

| | Один раз під час старту (`scope="lifespan"`) | На кожен запит |
|---|---|---|
| урок 39 | `get_engine` | `get_session` |
| крок 3 | `get_engine`, **`get_redis`** | `get_session`, **`get_cached_storage`** |
| крок 4 | так само | так само + **`limit_writes`** (лише зміни) |

## Підготовка

Середовище — те саме, що для `notes_db` ([Підготовка](../../lesson_39_fastapi_sqlalchemy/notes_db/README.md#підготовка)). Нові бібліотеки — у `requirements.txt` кроків 3–4:

```bash
pip install -r step_04_rate_limit/requirements.txt
```

Кожен крок запускається з **його** папки, спершу міграції:

```bash
cd step_01_middleware
```

```bash
alembic upgrade head
```

```bash
fastapi dev
```

**Redis.** Кроки 3–4 без змінної `REDIS_URL` працюють з `fakeredis` — Redis у пам'яті процесу, Docker не потрібен. Справжній Redis:

```bash
docker run -d --name notes-redis -p 6379:6379 redis:7-alpine
```

```bash
REDIS_URL=redis://localhost:6379/0 fastapi dev
```

Зазирнути в Redis: `docker exec notes-redis redis-cli KEYS "*"`. Зупинити: `docker stop notes-redis`, видалити: `docker rm notes-redis`.

**Django для порівняння** — з папки `django_compare`: `pip install -r requirements.txt`, потім `python manage.py runserver 8001`.

## Клієнт з Python: ноутбук `requests`

[`requests_middleware.ipynb`](requests_middleware.ipynb) — запити з Python до кроку 4 і до `django_compare` одночасно: заголовки `X-Request-ID` і `X-Process-Time`, «цибуля» в консолі, CORS-запит `OPTIONS`, стискання, `HIT`/`MISS` кешу, цикл `POST` до `429` і `Retry-After`.

## Django ↔ FastAPI: middleware

| Що | Django | FastAPI |
|---|---|---|
| що таке middleware | клас: `__init__(get_response)` — один раз, `__call__(request)` — на кожен запит | функція `async def mw(request, call_next)` або клас (`add_middleware`) |
| «передати далі» | `self.get_response(request)` | `await call_next(request)` |
| де підключають | список `MIDDLEWARE` у `settings.py` | `app.middleware("http")(...)`, `app.add_middleware(...)` |
| хто зовнішній | **перший** у списку | **останній** підключений |
| знати view до виклику | `process_view(request, view_func, args, kwargs)` | немає; для цього — залежності |
| виняток у view | `process_exception(request, exception)` | `@app.exception_handler(...)` |
| sync / async | синхронні (бувають і async) | `async`; синхронний блокуючий код у middleware гальмує весь сервер |
| стандартний набір | 7 middleware в новому проєкті: безпека, сесії, CSRF, вхід, повідомлення, `iframe` | порожньо; є готові CORS, GZip, TrustedHost, HTTPSRedirect, Session |
| CORS | окремий пакет `django-cors-headers` | `CORSMiddleware` — вбудований |
| кеш | вбудований: `CACHES`, `cache.get/set`, `@cache_page`, кеш усього сайту middleware | немає; Redis підключаєш сам (`redis-py`) |
| rate limit | немає; DRF — throttling на view | немає; пишеш сам — залежність на Redis |
| `request.user` | `AuthenticationMiddleware` | залежність `get_current_user` (урок 41) |

**Коротко:** Django дає більше готового, бо робить **сайт** (сесії, форми, CSRF, адмінка). FastAPI робить **API**: список middleware порожній, а більшість «вбудованого Django» тут або не потрібна, або робиться залежностями — з доступом до інших залежностей і з описом у `/docs`.

## Middleware чи залежність: що куди

| Задача | Куди | Чому |
|---|---|---|
| заголовок у **кожну** відповідь (`X-Request-ID`, час) | middleware | залежність не викличеться на `404`/`422` від FastAPI |
| журнал усіх запитів | middleware | те саме |
| CORS, GZip, HTTPS-редирект | готовий middleware | стосується всіх відповідей, про ендпоінти не знає |
| кеш даних | сховище (або залежність) | лише там відомо, коли дані змінились |
| rate limit на конкретні дії | залежність (`include_router(..., dependencies=...)`) | лише потрібні ендпоінти, доступ до `RedisDep`, `429` у `/docs` |
| хто користувач, чи має права | залежність | потрібна на частині ендпоінтів, видно в `/docs` (урок 41) |
| сесія бази на запит | залежність з `yield` | урок 39 |

## Типові помилки

| Що бачиш | Причина | Як виправити |
|---|---|---|
| рядки `ДО` в консолі друкуються над `──►` | `log_requests(app)` підключено до інших middleware — він не зовнішній | `log_requests(app)` — **останнім** |
| `{"status":"ok"}` приходить з `content-encoding: gzip` | `GZipMiddleware` стоїть зовні від `@app.middleware("http")` | `add_middleware(GZipMiddleware, ...)` — **першим** (найближче до ендпоінта) |
| у браузері `response.headers.get("X-Request-ID")` — `null` | заголовок не дозволено читати | `expose_headers=["X-Request-ID", ...]` у `CORSMiddleware` |
| `400 Disallowed CORS origin` на `OPTIONS` | сайту немає в `allow_origins` | додай його в `CORS_ORIGINS` |
| сервер не стартує: `ConnectionError` | задано `REDIS_URL`, а Redis не запущений (`client.ping()`) | `docker start notes-redis` або прибери `REDIS_URL` |
| зміна в базі не видна в списку | кеш ще живий (60 с), зміна пройшла повз API | міняй через API або зачекай TTL |
| клієнт заблокований назавжди | ключ ліміту без TTL (`INCR` і `EXPIRE` окремо) | одна транзакція з `EXPIRE ... NX` |
| `429` на `GET` | ліміт стоїть на всіх методах | у `limit_writes` — `if request.method == "GET": return` |

## Далі: урок 41 — `notes_auth`

У цій папці будь-хто читає, змінює й видаляє **будь-яку** нотатку. [`notes_auth`](../../lesson_41_auth_security/notes_auth/README.md) додає користувачів, хеш пароля, вхід з JWT, правило «лише свої нотатки» і ліміт спроб входу. Він бере крок 4 звідси й використовує `RateLimiter` ще раз, тепер на `POST /token`.

## Далі: `news_hub`

[`news_hub`](../news_hub/README.md) — **додатково**, складніше: новинний агрегатор з тими самими ідеями, але **async** (`redis.asyncio`) і з фоновими задачами.

| Нотатки (тут) | `news_hub` | Різниця |
|---|---|---|
| `add_request_id` + `add_process_time` | `request_context` у `news_hub/middleware.py` | один middleware робить обидва заголовки і пише рядок журналу |
| `CachedNoteStorage` скидає кеш після запису | middleware `invalidate_cache` | там `COMMIT` робить залежність **після** ендпоінта, тому скидання — в middleware, коли `COMMIT` уже відбувся |
| `NoteCache` (синхронний `redis-py`) | `NewsCache` (`redis.asyncio`, `await`) | ендпоінти `async def` |
| `RateLimiter` + залежність `limit_writes` | `RateLimiter` + middleware `rate_limit` на `POST /api/scrape*` | там middleware: клієнт `redis.asyncio` не блокує сервер |
| кеш лише в консолі (`HIT`/`MISS`) | заголовок `X-Cache: HIT/MISS` | |
| — | фоновий збір: `202` і статус задачі в Redis | |
