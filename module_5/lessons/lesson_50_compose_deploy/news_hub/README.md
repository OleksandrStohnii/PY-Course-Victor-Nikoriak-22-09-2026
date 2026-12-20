# news_hub — урок 50: Docker Compose і деплой

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM →
Telegram-бот → Docker → **Compose** → CI/CD. Кожен урок — рефакторинг проєкту попереднього.
Код цієї папки збігається з кроком 11 книги [News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/).
Поруч у цьому уроці — `crispy_notes_project/` (Django-гілка) зі своїм README.

| Урок | Що додається |
|---|---|
| 37 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| 38 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| 39 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| 40 | middleware, кеш і rate limit на Redis, фоновий збір |
| 42 | тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття |
| 43 | Claude Code у проєкті: CLAUDE.md, дозволи, hook; друге джерело — RSS «Української правди» |
| 44 | LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic), перевірка Pydantic, кеш, circuit breaker |
| 47 | безпека: запис лише адміну з JWT, RSS-джерела без SSRF, підписані webhook |
| 48 | Telegram-бот: `/news`, `/digest`, підписки й сповіщення, webhook у FastAPI |
| 49 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| **50** | **Compose: nginx → api → PostgreSQL + Redis, міграції окремим сервісом, бот; реальний IP клієнта за nginx; бекап** ← ти тут |
| 51 | CI/CD: GitHub Actions на кожен PR; образ у ghcr.io з `main` |

## Що додає цей урок

В уроці 49 система — це чотири команди `docker run` у правильному порядку, мережа й том. Тепер вона описана
одним `docker-compose.yml` і запускається однією командою:

- **сервіси** `postgres` і `redis` з healthcheck; **`migrate`** — `alembic upgrade head` один раз, до API;
  **`api`** стартує, лише коли міграції завершились (`service_completed_successfully`) і Redis `healthy`;
  **`nginx`** — коли `api` `healthy` (healthcheck api питає `/health/ready`);
- **дві мережі**: `backend` (api, база, Redis) і `edge` (nginx ↔ api); база й Redis портів назовні не мають;
- **справжній IP клієнта за nginx**: nginx перезаписує `X-Forwarded-For`, а uvicorn вірить лише адресі nginx
  (`FORWARDED_ALLOW_IPS`) — ліміт спроб входу адміна рахує клієнтів, а не nginx;
- **`.env`** поза git і поза образом; `.env.example` — усі змінні стеку; значення з `$` (хеш bcrypt) — в одинарних
  лапках; обрізаний хеш тепер зупиняє старт, а не дає `500` при вході;
- **`/docs`, `/redoc`, `/openapi.json` на сервері вимкнено** (`DOCS_ENABLED: ${DOCS_ENABLED:-false}`);
  nginx не показує своєї версії (`server_tokens off`);
- **бот**: профіль `polling` або webhook усередині `api`; реєстрація в Telegram — фонова задача з повторами,
  недоступний Telegram більше не зупиняє API; профіль `twin` — двійник Telegram для локальної перевірки;
- **`docker-compose.dev.yml`** — порти бази й Redis лише на `127.0.0.1` для `uvicorn --reload`;
- **`scripts/backup.sh` / `restore.sh`** — `pg_dump` / `psql` у контейнері, `set -euo pipefail`.

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 49](../../lesson_49_docker/news_hub/README.md)
(`git diff --no-index --stat`, без README і кешів): 14 файлів, +367 / −33 рядки.

| Файл | Що змінилось |
|---|---|
| `docker-compose.yml` | **переписаний**: було лише `db` і `redis` для розробки; стало `x-app`, `postgres`, `redis`, `migrate`, `api`, `nginx`, `bot` (профіль `polling`), `twin` (профіль `twin`), мережі `backend` / `edge`, том `pgdata` |
| `docker-compose.dev.yml` | **новий**: порти `127.0.0.1:5432` і `127.0.0.1:6379` |
| `nginx/nginx.conf` | **новий**: `upstream api:8000`, `/nginx-health`, `X-Forwarded-For $remote_addr`, `client_max_body_size 1m`, `server_tokens off` |
| `.env.example` | **новий**: змінні стеку, правило про `$` і одинарні лапки, `EDGE_SUBNET` / `NGINX_IP`, `DOCS_ENABLED=false` |
| `.gitignore` | **новий**: `.env`, `backups/` |
| `scripts/backup.sh`, `scripts/restore.sh` | **нові** |
| `news_hub/api.py` | `register_bot()` — реєстрація в Telegram фоновою задачею з повторами (`TELEGRAM_RETRY_DELAYS`); `version="0.11.0"` |
| `news_hub/security.py` | `BCRYPT_HASH.fullmatch` замість «починається з `$2`» |
| `.dockerignore` | + `nginx/`, `scripts/`, `backups/` |
| `Dockerfile` | лише тег у коментарях: `news_hub:11` |
| `tests/unit/test_security.py` | + `test_truncated_hash_fails_at_startup` |
| `tests/integration/test_telegram_webhook.py` | + `test_api_starts_while_telegram_is_down`, `test_wrong_token_does_not_stop_api` |
| `CLAUDE.md` | команди Compose |

Тестів було 361, стало 364 (+3).

## Карта коду

```
news_hub/
├── docker-compose.yml      ← урок 50: уся система — postgres, redis, migrate, api, nginx; профілі polling і twin
├── docker-compose.dev.yml  ← урок 50: порти бази й Redis на 127.0.0.1 для розробки
├── nginx/nginx.conf        ← урок 50: проксі до api, X-Forwarded-For перезаписується, server_tokens off
├── .env.example            ← урок 50: усі змінні стеку (копіюєш у .env)
├── .gitignore              ← урок 50: .env, backups/
├── scripts/backup.sh, restore.sh  ← урок 50: бекап і відновлення PostgreSQL
├── Dockerfile, .dockerignore      ← урок 49: образ застосунку
├── requirements.txt, requirements-dev.txt
├── alembic.ini, migrations/       ← схема: 0001 news, 0002 аналіз LLM, 0003 sources, 0004 subscriptions
├── data/rbc_news_snapshot.json    ← знімок стрічки (168 новин)
├── postman/news_hub.postman_collection.json  ← 18 запитів з перевірками
├── examples/, CLAUDE.md, .claude/, pytest.ini, .coveragerc
├── news_hub/
│   ├── api.py            ← FastAPI; урок 50: register_bot() з повторами
│   ├── security.py       ← урок 50: повна перевірка хешу bcrypt при старті
│   ├── parser.py, rss.py, models.py, snapshot.py, scraper.py
│   ├── db.py, tables.py, repository.py
│   ├── cache.py, middleware.py, jobs.py
│   ├── llm.py, analysis.py, safe_fetch.py, webhooks.py
│   └── bot/, notify.py
└── tests/   ← unit/, integration/, docker/ (pytest -m docker), live/ (pytest -m llm), telegram_twin.py
```

## Книга

Крок 11 книги News Hub:

- [Крок 11. Docker Compose і деплой](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/) — огляд, архітектура «було → стало», запуск;
- [Порядок запуску: healthy, а не «запущено»](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/startup_order/) — `depends_on` з умовами, `migrate`, хронологія старту;
- [nginx і справжній IP клієнта](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/nginx_real_ip/) — `X-Forwarded-For`, `FORWARDED_ALLOW_IPS`;
- [Секрети в `.env`: `$` і лапки](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/env_secrets/) — `${VAR:?…}`, хеш bcrypt у `.env`;
- [Зовнішній сервіс не зупиняє старт](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/external_services/) — Telegram недоступний, а API працює; двійник у Compose;
- [Деплой на сервер](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/deploy/) — firewall, HTTPS, оновлення, репліки;
- [Бекап і відновлення](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/backup_restore/) — `pg_dump`, `pipefail`, перевірка відновленням;
- [Контрольна точка: крок 11](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/checkpoint/) — чекліст, типові помилки, практика.

Теорія:

- [Docker Compose: сервіси, мережі, томи](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/compose/) (уся [Частина X](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/));
- [Сервер у production: воркери, проксі, TLS](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/production_server/);
- [Мікросервіси: коли варто](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/microservices/);
- [Секрети, заголовки, проксі й ліміт входу](https://nikoriakviktor.github.io/news_hub/08_security/secrets_and_headers/);
- чому `$` у `.env` поводиться по-різному — [`$` у `.env`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/settings/#dollar);
- довідка: [Змінні середовища](https://nikoriakviktor.github.io/news_hub/reference/env_vars/), [Типові помилки](https://nikoriakviktor.github.io/news_hub/reference/troubleshooting/).

Сторінка уроку в книзі курсу — [Урок 50](../../../../docs/modules/m5/lesson_50.md).

## Покроково

Усі команди — з цієї папки (`module_5/lessons/lesson_50_compose_deploy/news_hub`). Потрібні Python 3.11+ і Docker
з Compose v2 (`docker compose version`). Скрипти `scripts/*.sh` — bash: у Windows запускай їх з Git Bash або WSL.

### 1. Віртуальне середовище, тести й типи

Linux / macOS:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
```

```powershell
.venv\Scripts\Activate.ps1
```

Далі однаково:

```bash
pip install -r requirements-dev.txt
```

```bash
pytest -q
```

Очікувано: `364 passed, 8 deselected`.

```bash
mypy --strict news_hub
```

Очікувано: `Success: no issues found in 26 source files`.

### 2. Файл `.env`

Linux / macOS:

```bash
cp .env.example .env
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Заповни в `.env` три обов'язкові значення (без `POSTGRES_PASSWORD` Compose не стартує: `${POSTGRES_PASSWORD:?…}`).
Пароль бази — без символів `@ : / ? #` (він стає частиною URL):

```bash
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

Рядки адміна — команда спитає пароль і надрукує `ADMIN_PASSWORD_HASH='$2b$12$…'` і `JWT_SECRET='…'` уже з
одинарними лапками (без них Compose підставить `$2b`, `$12` як змінні й зіпсує хеш):

```bash
python -m news_hub.security
```

Встав обидва рядки в `.env` замість порожніх `ADMIN_PASSWORD_HASH=` і `JWT_SECRET=`. Решта змінних необов'язкова:
без `GEMINI_API_KEY` аналіз відповідає `503`, без `BOT_TOKEN` бота немає. `.env` у `.gitignore` і `.dockerignore` —
у git і в образ він не потрапляє.

Порт 80 на твоєму комп'ютері зайнятий (часто у Windows) — у `.env` `HTTP_PORT=8080`, і далі всюди
`localhost:8080` замість `localhost`. Docker пише `Pool overlaps with other one on this address space` — у `.env`
розкоментуй `EDGE_SUBNET` і `NGINX_IP` з іншою підмережею.

### 3. Зібрати й запустити стек

```bash
docker compose up -d --build --wait
```

Порядок: `postgres` і `redis` стають `healthy` → `migrate` виконує `alembic upgrade head` і завершується →
`api` стартує й стає `healthy` → `nginx`. `--wait` чекає, доки все це станеться.

```bash
docker compose ps -a
```

`migrate` — `Exited (0)`: це нормально, міграції — разова задача, а не сервіс.

### 4. Перевірити й подивитись журнали

Linux / macOS:

```bash
curl localhost/health/ready
```

Windows PowerShell:

```powershell
curl.exe localhost/health/ready
```

Очікувано: `{"status":"ok","checks":{"database":"ok","redis":"ok"}}` — запит пройшов через nginx до api.

```bash
docker compose logs -f api
```

```bash
docker compose logs migrate
```

### 5. Swagger у Compose

На сервері `/docs` вимкнено (`DOCS_ENABLED=false` у `.env.example`): `curl localhost/docs` → `404`. Для локальної
перевірки постав у `.env` `DOCS_ENABLED=true` і перезапусти — Compose перестворить лише `api`:

```bash
docker compose up -d --wait
```

Тепер `/docs` доступний через nginx: http://localhost/docs (див. [Що відкрити](#що-відкрити)). Перед деплоєм
поверни `DOCS_ENABLED=false`.

### 6. Оновлення після змін у коді

```bash
docker compose up -d --build --wait
```

Перезбирається образ, `migrate` виконується знову (один раз), `api` перестворюється; база й Redis не чіпаються.

### 7. Бот

Polling — окремий сервіс з профілем `polling`. Потрібен `BOT_TOKEN` у `.env`: як отримати токен у @BotFather і
поговорити з ботом — [README уроку 48, крок 9](../../../../module_4/lessons/lesson_48_telegram_bot/news_hub/README.md#а-справжній-бот-у-telegram-основний-спосіб).

```bash
docker compose --profile polling up -d
```

Без справжнього Telegram — двійник: у `.env` `BOT_TOKEN=123456:TEST-TOKEN`, `TELEGRAM_API_URL=http://twin:8081`,
`TELEGRAM_WEBHOOK_URL=http://nginx/api/telegram/webhook` і `TELEGRAM_WEBHOOK_SECRET` (32+ символи `A-Z a-z 0-9 _ -`).
Потім:

```bash
docker compose --profile twin up -d
```

Подробиці — у книзі: [двійник Telegram у Compose](https://nikoriakviktor.github.io/news_hub/tutorials/11_compose_deploy/external_services/#twin).

### 8. Бекап і відновлення (bash)

```bash
./scripts/backup.sh
```

Файл — `backups/news_hub-<дата>.sql.gz`. Відновлення **замінює** поточні дані в базі:

```bash
./scripts/restore.sh backups/news_hub-20260928-101500.sql.gz
```

(ім'я файлу — твоє, з виводу `backup.sh`).

### 9. Зупинити

```bash
docker compose down
```

Дані лишаються в томі `pgdata`. Видалити і їх:

```bash
docker compose down -v
```

### 10. Розробка: база й Redis з Compose, API через `uvicorn --reload`

Потрібен `.env` з кроку 2 (Compose бере з нього `POSTGRES_PASSWORD`):

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d postgres redis
```

Linux / macOS (`<POSTGRES_PASSWORD>` — значення з `.env`):

```bash
export DATABASE_URL=postgresql+asyncpg://news:<POSTGRES_PASSWORD>@localhost:5432/news_hub
```

```bash
export REDIS_URL=redis://localhost:6379/0
```

Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://news:<POSTGRES_PASSWORD>@localhost:5432/news_hub"
```

```powershell
$env:REDIS_URL = "redis://localhost:6379/0"
```

Далі однаково:

```bash
alembic upgrade head
```

```bash
uvicorn news_hub.api:app --reload
```

Без Docker узагалі — як в [уроці 49](../../lesson_49_docker/news_hub/README.md): `REDIS_URL=fakeredis://`, база —
файл SQLite. Без `.env` і змінних адміна запис відповідає `503` — це безпечне значення за замовчуванням.

### 11. Тести образу

```bash
pytest -m docker -q
```

Очікувано: `6 passed` (потрібен Docker; у WSL з `/mnt/c/…` один тест падає через права `777` — див.
[урок 49](../../lesson_49_docker/news_hub/README.md)).

## Що відкрити

Через nginx — http://localhost (або `localhost:<HTTP_PORT>`); при `uvicorn --reload` (крок 10) — http://127.0.0.1:8000.

- **`/docs`** — Swagger UI (у Compose — лише з `DOCS_ENABLED=true`, крок 5). Спробуй по черзі:
  1. `GET /health`, `GET /health/ready`;
  2. `POST /api/admin/token` з тілом `{"username": "admin", "password": "<твій пароль>"}` → `access_token`;
  3. **Authorize** (угорі праворуч) → встав `access_token`;
  4. `POST /api/scrape` з `{"source": "snapshot"}` → новини в PostgreSQL;
  5. `GET /api/news` (`lang=uk`, `limit=5`), `GET /api/news/count`, `GET /api/news/stats`;
  6. `POST /api/news` з `{"title": "Гривня зміцнилася до долара на міжбанку", "url": "https://www.rbc.ua/ukr/news/hryvnia-777.html", "published_time": "09:05"}`,
     `PATCH /api/news/{news_id}` з `{"category": "Економіка"}`, `DELETE /api/news/{news_id}`;
  7. `POST /api/sources` з `{"url": "https://www.pravda.com.ua/rss/view_news/", "name": "Українська правда"}`
     (потрібна мережа для `POST /api/sources/{source_id}/fetch`; адреси всередині мережі — `400`).
- **`/redoc`** і **`/openapi.json`** — та сама специфікація (теж лише з `DOCS_ENABLED=true`).
- **`/health`** — liveness; **`/health/ready`** — readiness (саме її питає healthcheck `api` у Compose).
- **`/nginx-health`** — відповідає сам nginx, без api.
- **Postman**: Import → `postman/news_hub.postman_collection.json` → змінні `baseUrl` (`http://localhost`) і
  `adminPassword` → Run collection.

Спроби входу обмежено: 5 за 300 с з однієї адреси і 20 невдач за 900 с на одне ім'я. Завдяки nginx і
`FORWARDED_ALLOW_IPS` ліміт рахує твою адресу, а не адресу nginx.

## Тести

| Команда | Що перевіряє |
|---|---|
| `pytest -q` | 364 тести: SQLite у пам'яті, fakeredis, локальні aiohttp-сервери, двійник Telegram, FakeLLM |
| `pytest -m unit -q` | лише швидкі |
| `pytest -m docker -q` | 6 тестів образу |
| `mypy --strict news_hub` | типи |
| `docker compose config -q` | `docker-compose.yml` і `.env` складаються в правильну конфігурацію (без виводу — усе гаразд) |

Ті самі тести на PostgreSQL і Redis зі стеку (крок 10): створи базу `news_hub_test`, задай `TEST_DATABASE_URL` і
`TEST_REDIS_URL=redis://localhost:6379/15`, потім `pytest -q`.

Далі — [урок 51: CI/CD](../../lesson_51_ci_cd/news_hub/README.md): усе, що тут перевіряли руками, робитиме
GitHub Actions на кожен pull request.
