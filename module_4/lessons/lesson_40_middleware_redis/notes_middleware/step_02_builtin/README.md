# Крок 2. Готові middleware: CORS і GZip

> Частина [`notes_middleware`](../README.md). [← Крок 1](../step_01_middleware/README.md) · [Карта кроків](../README.md) · [Крок 3 →](../step_03_redis_cache/README.md)

**Що нового порівняно з [кроком 1](../step_01_middleware/README.md):** два **готові** middleware з FastAPI: `CORSMiddleware` (браузер з іншого сайту може звертатися до API) і `GZipMiddleware` (великі відповіді стискаються). Підключаються одним рядком `app.add_middleware(...)`.

**Що не змінилось:** усе, крім `main.py` і тестів.

## Проблема: браузер не пускає

Тарас, окрім мобільного застосунку, робить вебверсію: сторінка на `http://localhost:5173` (так запускаються фронтенди на Vite) робить `fetch("http://127.0.0.1:8000/notes")`. У консолі браузера — червоне:

```text
Access to fetch at 'http://127.0.0.1:8000/notes' from origin 'http://localhost:5173'
has been blocked by CORS policy
```

`curl`, `requests`, мобільний застосунок — працюють. Не пускає лише **браузер**.

> **🔮 Подумай.** Чому браузер обережніший за `curl`? Що могла б зробити чужа сторінка, якби браузер дозволяв їй будь-які запити до будь-яких сайтів?
>
> <details><summary>Відповідь</summary>
>
> У браузері ти залогінений у банк, пошту, адмінку. Якби сторінка `evil.example` могла зробити `fetch` до твого банку **і прочитати відповідь**, вона читала б твої дані від твого імені. Тому браузер за замовчуванням не дає JavaScript читати відповіді з **іншого** сайту (іншого «origin»: схема + домен + порт). Сервер може дозволити це явно — заголовками CORS.
>
> `curl` і мобільний застосунок не мають твоїх cookies від чужих сайтів — їх це правило не стосується.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/main.py` | `app.add_middleware(GZipMiddleware, ...)`, `app.add_middleware(CORSMiddleware, ...)`, `CORS_ORIGINS` з оточення |
| `tests/test_main.py` | + 3 тести: CORS (дозволений і чужий сайт), GZip лише для великих відповідей |

## Запуск

З папки `step_02_builtin`:

```bash
alembic upgrade head
```

```bash
fastapi dev
```

Дозволені сайти — у змінній `CORS_ORIGINS` (через кому). Не задана — лише `http://localhost:5173`.

## 1. Готовий middleware — клас

```python
# main.py
app.add_middleware(GZipMiddleware, minimum_size=500)   # найближчий до ендпоінта: бачить готову відповідь і її розмір
app.middleware("http")(add_process_time)
app.middleware("http")(add_request_id)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,                       # з яких сайтів можна
    allow_methods=["GET", "POST", "PATCH", "DELETE"],  # якими методами
    allow_headers=["Content-Type", "X-Request-ID"],    # які заголовки браузер може надіслати
    expose_headers=["X-Request-ID", "X-Process-Time"], # які заголовки відповіді JavaScript може прочитати
)
log_requests(app)                            # найзовнішній
```

`app.add_middleware(Клас, налаштування=...)` — для готових middleware-класів. Правило порядку те саме: **останній підключений — зовнішній**.

```text
запит ──► request_log ──► CORS ──► add_request_id ──► add_process_time ──► GZip ──► ендпоінт
```

## 2. CORS: хто відповідає на «попередній» запит

Перед `PATCH`, `DELETE` чи `POST` з JSON браузер спершу питає дозволу — надсилає **попередній** запит (preflight) методом `OPTIONS`. Справжній запуск (`curl` імітує браузер заголовками `Origin` і `Access-Control-Request-Method`):

```text
$ curl -i -X OPTIONS http://127.0.0.1:8000/notes/1 -H "Origin: http://localhost:5173" -H "Access-Control-Request-Method: PATCH"
HTTP/1.1 200 OK
vary: Origin, Access-Control-Request-Method, Access-Control-Request-Headers, Access-Control-Request-Private-Network
access-control-allow-methods: GET, POST, PATCH, DELETE
access-control-max-age: 600
access-control-allow-headers: Accept, Accept-Language, Content-Language, Content-Type, X-Request-ID
access-control-allow-origin: http://localhost:5173
content-length: 2
content-type: text/plain; charset=utf-8

OK

$ curl -i -X OPTIONS http://127.0.0.1:8000/notes/1 -H "Origin: https://evil.example" -H "Access-Control-Request-Method: PATCH"
HTTP/1.1 400 Bad Request
...
Disallowed CORS origin
```

Консоль сервера:

```text
──► OPTIONS /notes/1
◄── 200 OPTIONS /notes/1 · 1.1 мс   ← FastAPI відповів сам, наш код не викликався

──► OPTIONS /notes/1
◄── 400 OPTIONS /notes/1 · 0.1 мс   ← FastAPI відповів сам, наш код не викликався
```

Ні `add_request_id`, ні ендпоінт не викликались: **CORSMiddleware відповів сам** і далі запит не передав. Ендпоінта для `OPTIONS` у нас взагалі немає.

Звичайний запит з дозволеного сайту — відповідь від ендпоінта плюс заголовки CORS:

```text
$ curl -i http://127.0.0.1:8000/notes/1 -H "Origin: http://localhost:5173"
HTTP/1.1 200 OK
x-process-time: 39.4ms
x-request-id: 9f7a244b
access-control-expose-headers: X-Request-ID, X-Process-Time
access-control-allow-origin: http://localhost:5173
vary: Origin
```

| Заголовок відповіді | Що каже браузеру |
|---|---|
| `access-control-allow-origin` | цьому сайту можна читати відповідь |
| `access-control-allow-methods` | які методи дозволені (у відповіді на `OPTIONS`) |
| `access-control-allow-headers` | які заголовки запиту дозволені (`Accept`, `Content-Type` тощо Starlette додає сам) |
| `access-control-expose-headers` | які **наші** заголовки JavaScript може прочитати. Без нього `response.headers.get("X-Request-ID")` у браузері дасть `null` |
| `access-control-max-age: 600` | 10 хвилин браузер не питатиме дозволу повторно |

> **🔮 Подумай.** Чи захищає CORS сервер від `curl` з `-H "Origin: https://evil.example"`?
>
> <details><summary>Відповідь</summary>
>
> Ні. Звичайний `GET` з чужим `Origin` сервер **виконає** і поверне дані — лише без `access-control-allow-origin`. Відмовить у читанні **браузер**, не сервер. CORS захищає користувача браузера від чужих сторінок, а не сервер від клієнтів. Захист сервера — це вхід і права (урок 41) та rate limit ([крок 4](../step_04_rate_limit/README.md)).
> </details>

## 3. GZip: стискати лише великі відповіді

`GZipMiddleware` стискає відповідь, якщо клієнт написав `Accept-Encoding: gzip` (браузери і `requests` пишуть завжди) і відповідь не менша за `minimum_size` байтів. Додамо одну довгу нотатку (900 символів) і подивимось:

```text
$ curl -s -D - -o /dev/null http://127.0.0.1:8000/notes -H "Accept-Encoding: gzip"
HTTP/1.1 200 OK
content-length: 187
content-type: application/json
vary: Accept-Encoding, Origin
content-encoding: gzip

$ curl -s -D - -o /dev/null http://127.0.0.1:8000/notes -H "Accept-Encoding: identity"
HTTP/1.1 200 OK
content-length: 1920
content-type: application/json

$ curl -s -D - -o /dev/null http://127.0.0.1:8000/health -H "Accept-Encoding: gzip"
HTTP/1.1 200 OK
content-length: 15
content-type: application/json
```

1920 байтів → 187: у 10 разів менше (повторюваний текст стискається дуже добре). А `{"status":"ok"}` (15 байтів) не стискається: менше за 500.

## 4. Пастка: GZip у неправильному місці

Спершу `GZipMiddleware` був підключений **після** наших двох middleware (тобто зовні від них). Тест `test_gzip_only_big_responses` упав: стиснулась навіть відповідь `/health` на 15 байтів.

Мінімальний приклад, справжній вивід:

```python
app.middleware("http")(mw); app.add_middleware(GZipMiddleware, minimum_size=500)   # GZip зовні
app.add_middleware(GZipMiddleware, minimum_size=500); app.middleware("http")(mw)   # GZip всередині
```

```text
GZip зовні → content-encoding: gzip  content-length: None
GZip всередині → content-encoding: None  content-length: 15
```

**Чому.** Middleware з `@app.middleware("http")` передає тіло відповіді далі **потоком**: шматками з позначкою «буде ще» (`more_body=True`) і порожнім останнім шматком. GZip, що стоїть зовні, бачить перший шматок, але не знає, що він і є вся відповідь, — і стискає «про всяк випадок». Коли GZip стоїть **найближче до ендпоінта**, він отримує відповідь цілою, одним шматком, і бачить: 15 байтів < 500.

**Правило:** порядок middleware — це не косметика. Перевіряй тестом те, що middleware має робити.

## 5. Стандартні middleware Django — і що з ними у FastAPI

У Django-проєкті нотаток ([урок 36](../../../lesson_36_drf_fastapi/crispy_notes_project/hello_project/settings.py)) список уже заповнений:

```python
MIDDLEWARE = [
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
```

У FastAPI список **порожній**: ти підключаєш лише те, що потрібно. Що робить кожен Django-middleware і що замість нього в API на FastAPI:

| Django | Що робить | У FastAPI |
|---|---|---|
| `DebugToolbarMiddleware` | панель з SQL-запитами і часом на HTML-сторінках | немає; для API — `/docs` і консоль з SQL (`request_log.py`) |
| `SecurityMiddleware` | безпечні заголовки (`X-Content-Type-Options`, `Referrer-Policy`, HSTS), редирект на HTTPS | `HTTPSRedirectMiddleware` (лише редирект); заголовки — свій middleware або nginx |
| `SessionMiddleware` | сесія з cookie в `request.session` | є `SessionMiddleware` у Starlette (сесія в підписаній cookie); API зазвичай без сесій — токени (урок 41) |
| `CommonMiddleware` | `APPEND_SLASH`: `/notes` → `/notes/`; блокування `DISALLOWED_USER_AGENTS` | вбудоване в маршрутизацію: `GET /notes/` → `307` на `/notes` (перевірено); middleware не потрібен |
| `CsrfViewMiddleware` | токен CSRF у кожній формі `POST` | немає: API з токеном у заголовку `Authorization` не покладається на cookies, яких браузер надсилає сам |
| `AuthenticationMiddleware` | `request.user` з сесії | **залежність** `get_current_user` на потрібних ендпоінтах (урок 41) |
| `MessageMiddleware` | одноразові повідомлення «Нотатку збережено» в шаблонах | немає: у JSON API немає шаблонів; повідомлення — у відповіді |
| `XFrameOptionsMiddleware` | `X-Frame-Options: DENY` — сторінку не вставиш у чужий `<iframe>` | немає: JSON у `iframe` не вставляють; за потреби — свій middleware на один рядок |
| — (`ALLOWED_HOSTS` у `settings.py`) | відповідати лише на свої домени | `TrustedHostMiddleware(allowed_hosts=[...])` |
| `django-cors-headers` (окремий пакет) | CORS | `CORSMiddleware` — вбудований |
| `django.middleware.gzip.GZipMiddleware` (не в списку за замовчуванням) | стискання | `GZipMiddleware` — вбудований |

**Висновок:** Django заточений під **сайт** з формами, сесіями і шаблонами — тому стільки middleware з коробки. FastAPI заточений під **API** — і більшість цих задач там або не виникає, або розв'язується залежностями.

## Що спробувати

1. Запусти з `CORS_ORIGINS=http://localhost:5173,http://localhost:3000` і повтори `OPTIONS` з `Origin: http://localhost:3000`.
2. Прибери `expose_headers=...` і подивись, чи є в звичайній відповіді `access-control-expose-headers`.
3. Перенеси `app.add_middleware(GZipMiddleware, ...)` нижче двох `app.middleware("http")` і запусти `pytest -q` — який тест упаде і чому?
4. Порівняй `content-length` для `/notes` з `Accept-Encoding: gzip` і без, коли в базі лише три короткі нотатки.

## Django ↔ FastAPI

| Що | Django | FastAPI |
|---|---|---|
| стандартний набір | 7 middleware в новому проєкті | порожньо |
| підключити готовий | рядок у `MIDDLEWARE` | `app.add_middleware(Клас, ...)` |
| налаштування middleware | змінні в `settings.py` (`CORS_ALLOWED_ORIGINS`, `SECURE_HSTS_SECONDS`) | аргументи `add_middleware(..., allow_origins=[...])` |
| CORS | пакет `django-cors-headers` | `CORSMiddleware` — вбудований |
| стискання | `django.middleware.gzip.GZipMiddleware` | `GZipMiddleware` |
| де ставити GZip | вище (зовні) за middleware, що змінюють тіло відповіді | найближче до ендпоінта — інакше стискає й малі відповіді (див. пастку) |

## Документація простими словами

- FastAPI: [CORS](https://fastapi.tiangolo.com/tutorial/cors/) — [`CORSMiddleware` і його параметри](https://fastapi.tiangolo.com/tutorial/cors/#use-corsmiddleware); [інші готові middleware](https://fastapi.tiangolo.com/advanced/middleware/): [`GZipMiddleware`](https://fastapi.tiangolo.com/advanced/middleware/#gzipmiddleware), [`TrustedHostMiddleware`](https://fastapi.tiangolo.com/advanced/middleware/#trustedhostmiddleware), [`HTTPSRedirectMiddleware`](https://fastapi.tiangolo.com/advanced/middleware/#httpsredirectmiddleware).
- Starlette: [усі middleware](https://starlette.dev/middleware/) — [`CORSMiddleware`](https://starlette.dev/middleware/#corsmiddleware), [`GZipMiddleware`](https://starlette.dev/middleware/#gzipmiddleware) («не стискати відповіді, менші за `minimum_size`»), [`SessionMiddleware`](https://starlette.dev/middleware/#sessionmiddleware), [`BaseHTTPMiddleware`](https://starlette.dev/middleware/#basehttpmiddleware).
- MDN: [CORS простими словами](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CORS) — origin, preflight, усі заголовки.
- Django: [довідник вбудованих middleware](https://docs.djangoproject.com/en/5.2/ref/middleware/) — [Security](https://docs.djangoproject.com/en/5.2/ref/middleware/#security-middleware), [CSRF](https://docs.djangoproject.com/en/5.2/ref/middleware/#csrf-protection-middleware), [X-Frame-Options](https://docs.djangoproject.com/en/5.2/ref/middleware/#x-frame-options-middleware), [порядок](https://docs.djangoproject.com/en/5.2/ref/middleware/#middleware-ordering); [`django-cors-headers`](https://pypi.org/project/django-cors-headers/).

## Тести

```bash
pytest -q
```

7 тестів: 4 з кроку 1 + `OPTIONS` з дозволеного сайту (`200`) і чужого (`400`, `Disallowed CORS origin`); звичайний запит отримує `access-control-allow-origin` і `expose-headers`; GZip стискає великий список, але не `/health`.

## У книзі

[12. Middleware: обгортка кожного запиту](https://nikoriakviktor.github.io/news_hub/notes_tutorial/12_middleware/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 3](../step_03_redis_cache/README.md): список нотаток просять сотні разів на хвилину — кешуємо його в Redis.
