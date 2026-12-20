# news_hub — урок 49: Docker-образ

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM →
Telegram-бот → **Docker** → Compose → CI/CD. Кожен урок — рефакторинг проєкту попереднього.
Код цієї папки збігається з кроком 10 книги [News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/).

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
| **49** | **Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready`** ← ти тут |
| 50 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим сервісом, бот; бекап |
| 51 | CI/CD: GitHub Actions на кожен PR; образ у ghcr.io з `main` |

## Що додає цей урок

До уроку 49 News Hub запускався «у мене на комп'ютері»: потрібні правильний Python, `pip install`, змінні
середовища, `alembic upgrade head`. Тепер є **один рецепт** — `Dockerfile`, з якого на будь-якій машині з Docker
виходить той самий застосунок:

- **`.dockerignore`** — в образ не потрапляють `.env` (секрети), `.venv`, тести, `*.db`, кеші;
- **два файли залежностей** — `requirements.txt` (лише те, що потрібно для роботи; йде в образ) і
  `requirements-dev.txt` (+ pytest, mypy, fakeredis; для розробки);
- **шари й кеш** — спершу залежності, код останнім: після зміни одного `.py` перезбирання триває секунди;
- **користувач `app` (UID 10001)** замість root; код належить root, тож процес не може його переписати;
- **SQLite на томі `/data`** — дані переживають новий контейнер; PostgreSQL і Redis — через змінні середовища;
- **`GET /health`** (liveness, його питає `HEALTHCHECK`) і новий **`GET /health/ready`** (readiness: `SELECT 1`
  у базі й `PING` у Redis, інакше `503`);
- **`CMD` в exec-формі** — `docker stop` надсилає `SIGTERM` прямо uvicorn, і той завершується за 1–2 с;
- **`python -m news_hub.security --env-file`** — рядки без лапок для `docker run --env-file`;
- **тести образу** `tests/docker/test_image.py` — `pytest -m docker`.

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 48](../../../../module_4/lessons/lesson_48_telegram_bot/news_hub/README.md)
(`git diff --no-index --stat`, без README і кешів): 16 файлів, +378 / −26 рядків.

| Файл | Що змінилось |
|---|---|
| `Dockerfile` | **новий**: `python:3.12-slim`, залежності окремим шаром, `USER app`, `DATABASE_URL` на `/data`, `HEALTHCHECK` через python (curl у slim немає), `CMD` в exec-формі |
| `.dockerignore` | **новий**: `.env`, `.venv`, `tests/`, `*.db`, `**/__pycache__`, файли збірки |
| `requirements-dev.txt` | **новий**: `-r requirements.txt` + fakeredis, httpx2, pytest, pytest-asyncio, pytest-cov, mypy |
| `requirements.txt` | тестові залежності переїхали в `requirements-dev.txt` |
| `news_hub/api.py` | `GET /health/ready` (база + Redis, `200` / `503`), `/health` описано як liveness, `version="0.10.0"` |
| `news_hub/security.py` | `env_lines()` і прапорець `--env-file` (рядки без лапок) |
| `pytest.ini` | маркер `docker`; `addopts = -m "not llm and not docker"` |
| `tests/conftest.py` | папка `tests/docker/` отримує маркер `docker` |
| `tests/docker/test_image.py` | **новий**: 6 тестів образу |
| `tests/integration/test_health.py` | **новий**: 3 тести `/health/ready` |
| `tests/unit/test_security.py` | + 2 тести `env_lines` (з лапками й без) |
| `tests/integration/test_api.py`, `test_admin_api.py` | `/health/ready` у переліку маршрутів і серед публічних |
| `tests/telegram_twin.py` | `--host` — щоб двійника Telegram бачив бот у контейнері |
| `CLAUDE.md` | команди Docker і правило «один процес на контейнер» |

Тестів було 356, стало 361 (+3 для `/health/ready`, +2 для `env_lines`); ще 6 тестів образу запускаються окремо.

## Карта коду

```
news_hub/
├── Dockerfile            ← урок 49: рецепт образу
├── .dockerignore         ← урок 49: що НЕ потрапляє в контекст збірки й образ
├── requirements.txt      ← залежності роботи (в образ)
├── requirements-dev.txt  ← урок 49: + pytest, mypy, fakeredis (не в образ)
├── docker-compose.yml    ← PostgreSQL 16 (db) і Redis 7 (redis) для розробки — з уроків 39–40
├── alembic.ini, migrations/  ← схема бази: 0001 news, 0002 аналіз LLM, 0003 sources, 0004 subscriptions
├── data/rbc_news_snapshot.json  ← знімок стрічки (168 новин) для POST /api/scrape {"source": "snapshot"}
├── postman/news_hub.postman_collection.json  ← 18 запитів з перевірками
├── examples/             ← before_dict.py / after_typed.py — що бачить mypy (урок 37)
├── CLAUDE.md, .claude/   ← інструкції й налаштування для AI-асистента (урок 43)
├── pytest.ini, .coveragerc
├── news_hub/
│   ├── api.py            ← FastAPI: /health, /health/ready (урок 49), /api/news (CRUD, кеш), /api/scrape*,
│   │                       /api/news/{id}/analyze, /api/analyze/jobs, /api/admin/token, /api/sources*,
│   │                       /api/webhooks/scrape, /api/telegram/webhook
│   ├── security.py       ← bcrypt, JWT, require_admin; python -m news_hub.security [--env-file]
│   ├── parser.py, rss.py, models.py, snapshot.py, scraper.py   ← звідки беруться новини
│   ├── db.py, tables.py, repository.py                          ← база (DATABASE_URL)
│   ├── cache.py, middleware.py, jobs.py                         ← Redis (REDIS_URL), middleware, фонові задачі
│   ├── llm.py, analysis.py                                      ← аналіз LLM
│   ├── safe_fetch.py, webhooks.py                               ← захист від SSRF, підпис webhook
│   └── bot/, notify.py                                          ← Telegram-бот і сповіщення
└── tests/
    ├── unit/, integration/   ← звичайний pytest (SQLite у пам'яті + fakeredis + FakeLLM)
    ├── docker/test_image.py  ← урок 49: pytest -m docker
    ├── telegram_twin.py      ← двійник Telegram Bot API
    └── live/                 ← справжні виклики LLM: pytest -m llm
```

## Книга

Крок 10 книги News Hub — розбір кожної зміни цього уроку:

- [Крок 10. Docker-образ](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/) — огляд, архітектура «було → стало», запуск;
- [Що потрапляє в образ](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/image_contents/) — старий Dockerfile, `.dockerignore`, два файли залежностей;
- [Шари й кеш](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/layers_cache/) — чому перезбирання триває секунду;
- [Користувач, дані й змінні середовища](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/user_data_env/) — не root, том, `localhost` у контейнері, `--env-file`;
- [Здоров'я і зупинка](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/health_shutdown/) — liveness і readiness, `HEALTHCHECK`, `SIGTERM`;
- [Контрольна точка: крок 10](https://nikoriakviktor.github.io/news_hub/tutorials/10_docker/checkpoint/) — тести образу, типові помилки, практика.

Теорія:

- [Частина X. Docker, Compose і CI/CD](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/) і розділ [Docker-образ: база, етапи, процес](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/docker_image/);
- [Сервер у production: воркери, проксі, TLS](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/production_server/);
- [OpenAPI: опис API з коду](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) — звідки беруться `/docs`, `/redoc`, `/openapi.json`;
- довідка: [Змінні середовища](https://nikoriakviktor.github.io/news_hub/reference/env_vars/), [Команди](https://nikoriakviktor.github.io/news_hub/reference/commands/), [Типові помилки](https://nikoriakviktor.github.io/news_hub/reference/troubleshooting/);
- практика: [Лаба 6. Укріплений образ Docker](https://nikoriakviktor.github.io/news_hub/labs/lab_06_docker_hardening/).

Сторінка уроку в книзі курсу — [Урок 49](../../../../docs/modules/m5/lesson_49.md); загальний посібник з Docker —
[`docker_guide.md`](../docker_guide.md).

## Покроково

Усі команди — з цієї папки (`module_5/lessons/lesson_49_docker/news_hub`). Потрібні Python 3.11+ і
[Docker](https://docs.docker.com/get-started/get-docker/) (Docker Desktop у Windows і macOS).

### 1. Віртуальне середовище й залежності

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

### 2. Тести й типи

```bash
pytest -q
```

Очікувано: `361 passed, 8 deselected` (вимкнені 2 тести `llm` і 6 тестів `docker`).

```bash
mypy --strict news_hub
```

Очікувано: `Success: no issues found in 26 source files`.

### 3. Запуск без Docker (як у попередніх уроках)

Без `DATABASE_URL` база — файл `news_hub.db` (SQLite). Redis не потрібен: `fakeredis://` тримає його в пам'яті.

Linux / macOS:

```bash
export REDIS_URL=fakeredis://
```

Windows PowerShell:

```powershell
$env:REDIS_URL = "fakeredis://"
```

Далі однаково:

```bash
alembic upgrade head
```

```bash
uvicorn news_hub.api:app --reload
```

Відкрий http://127.0.0.1:8000/docs (див. [Що відкрити](#що-відкрити)). Зупинити — `Ctrl+C`.

### 4. Зібрати образ

```bash
docker build -t news_hub:10 .
```

Зміни будь-який `.py` і збери ще раз: шар `pip install` береться з кешу (`CACHED`), перезбирається лише `COPY . .`.

```bash
docker image ls news_hub
```

### 5. Мережа, Redis і міграції на томі

Контейнери бачать одне одного за іменем у спільній мережі: `localhost` у контейнері — це сам контейнер.

```bash
docker network create news
```

```bash
docker run -d --name redis --network news redis:7-alpine
```

Схема бази — на іменованому томі `news_data` (SQLite у `/data`):

```bash
docker run --rm -v news_data:/data news_hub:10 alembic upgrade head
```

### 6. Секрети адміна (необов'язково)

Без `JWT_SECRET` і `ADMIN_PASSWORD_HASH` застосунок працює, але запис, збір і аналіз відповідають `503` —
це безпечне значення за замовчуванням. Щоб увійти як адмін, створи `.env` (він у `.dockerignore`, в образ не
потрапляє). `docker run --env-file` бере значення **буквально, разом з лапками**, тому рядки — без лапок:

```bash
python -m news_hub.security --env-file
```

Команда спитає пароль і надрукує два рядки `ADMIN_PASSWORD_HASH=$2b$12$…` і `JWT_SECRET=…` — скопіюй їх у файл
`.env` у цій папці. Пароль запам'ятай: він знадобиться для `POST /api/admin/token`.

### 7. Запустити API

З `.env` із кроку 6 (команда однакова для Linux / macOS і PowerShell — вона в один рядок, без перенесень `\`):

```bash
docker run -d --name api --network news -p 8000:8000 -v news_data:/data -e REDIS_URL=redis://redis:6379/0 --env-file .env news_hub:10
```

Без `.env` — та сама команда без `--env-file .env`:

```bash
docker run -d --name api --network news -p 8000:8000 -v news_data:/data -e REDIS_URL=redis://redis:6379/0 news_hub:10
```

Порт 8000 зайнятий — `-p 8010:8000` (ліворуч порт твого комп'ютера, праворуч — контейнера).

### 8. Перевірити, журнали, зупинка

Linux / macOS:

```bash
curl localhost:8000/health/ready
```

Windows PowerShell (`curl.exe`, бо `curl` у PowerShell — інша команда):

```powershell
curl.exe localhost:8000/health/ready
```

Очікувано: `{"status":"ok","checks":{"database":"ok","redis":"ok"}}`. Стан `HEALTHCHECK` — у колонці `STATUS`
(`healthy` за ~30 с):

```bash
docker ps
```

```bash
docker logs -f api
```

Хто працює в контейнері (очікувано `uid=10001(app)`):

```bash
docker exec api id
```

Зупинка: `SIGTERM` → uvicorn закриває з'єднання й виходить сам, за 1–2 с:

```bash
docker stop api
```

Прибрати за собою (останній крок видаляє і базу на томі):

```bash
docker rm -f api redis
```

```bash
docker network rm news
```

```bash
docker volume rm news_data
```

### 9. Тести образу

```bash
pytest -m docker -q
```

Очікувано: `6 passed` за хвилину-дві (без Docker тести пропускаються). Вони збирають образ з копії проєкту, куди
навмисно покладено `.env`, `.venv`, базу й `__pycache__`, і перевіряють: цього немає в образі, dev-залежностей
немає, користувач не root і не може змінити код, `HEALTHCHECK` стає `healthy`, `docker stop` — менше 8 с з кодом 0,
`alembic upgrade head` працює на томі.

У WSL з диска Windows (`/mnt/c/…`) тест `test_runs_as_non_root_and_cannot_change_code` падає: файли там мають
права `777`, і `COPY` переносить їх в образ. Склонуй репозиторій у файлову систему Linux (`~/…`) — буде `6 passed`.

### 10. PostgreSQL замість SQLite (для розробки)

`docker-compose.yml` цього уроку — лише база й Redis для розробки (уся система в Compose — урок 50):

```bash
docker compose up -d db redis
```

Linux / macOS:

```bash
export DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub
```

```bash
export REDIS_URL=redis://localhost:6379/0
```

Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql+asyncpg://news:news@localhost:5432/news_hub"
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

Пароль `news` — лише для навчання на своєму комп'ютері. Зупинити — `docker compose down` (`down -v` видалить і
дані). Контейнер API з PostgreSQL — `-e DATABASE_URL=postgresql+asyncpg://…` у `docker run`; адреса бази тоді —
ім'я контейнера в спільній мережі, а не `localhost`.

## Що відкрити

Після кроку 3 (локально) або кроку 7 (у контейнері) — за адресою http://127.0.0.1:8000:

- **`/docs`** — Swagger UI. Ендпоінти згруповано тегами (`system`, `news`, `scrape`, `analyze`, `admin`,
  `webhooks`, `telegram`); у кожного є короткий заголовок і опис, закриті позначено замком. Спробуй по черзі
  (**Try it out** → **Execute**):
  1. `GET /health` → `{"status": "ok"}`; `GET /health/ready` → `checks` для бази й Redis;
  2. `GET /api/news` — читати може будь-хто; до збору список порожній;
  3. `POST /api/admin/token` з тілом `{"username": "admin", "password": "<пароль із кроку 6>"}` → скопіюй
     `access_token` (без `.env` тут буде `503`);
  4. кнопка **Authorize** угорі праворуч → встав `access_token` → **Authorize**;
  5. `POST /api/scrape` з тілом `{"source": "snapshot"}` → `news_saved` (знімок стрічки, мережа не потрібна);
  6. `GET /api/news` з `lang=uk`, `limit=5`; `GET /api/news/stats`; `GET /api/news/search` з `q=гривн`;
  7. `POST /api/news` з тілом
     `{"title": "Гривня зміцнилася до долара на міжбанку", "url": "https://www.rbc.ua/ukr/news/hryvnia-777.html", "published_time": "09:05"}`
     → `201` і `id`; удруге — `409`;
  8. `PATCH /api/news/{news_id}` з `{"category": "Економіка"}`, потім `DELETE /api/news/{news_id}` → `204`;
  9. `POST /api/scrape/jobs` з `{"source": "snapshot"}` → `202` і `job_id` → `GET /api/scrape/jobs/{job_id}`.
- **`/redoc`** — та сама специфікація, зручна для читання.
- **`/openapi.json`** — сама специфікація OpenAPI (з неї будуються `/docs` і `/redoc`).
- **`/health`** — liveness: процес живий; база й Redis не перевіряються (`HEALTHCHECK` образу питає саме її).
- **`/health/ready`** — readiness: `200` або `503` з назвою помилки в `checks` (зупини контейнер `redis` — побачиш `503`).
- **Postman**: Import → `postman/news_hub.postman_collection.json` → змінна `adminPassword` → Run collection.
  Без Postman: `npx newman run postman/news_hub.postman_collection.json --env-var adminPassword=…`.

`DOCS_ENABLED=false` вимикає `/docs`, `/redoc` і `/openapi.json` (так буде на сервері в уроці 50).

## Тести

| Команда | Що перевіряє |
|---|---|
| `pytest -q` | 361 тест: unit + integration на SQLite у пам'яті, fakeredis, локальних aiohttp-серверах, двійнику Telegram і FakeLLM |
| `pytest -m unit -q` | лише швидкі, без бази, Redis і мережі |
| `pytest -m docker -q` | 6 тестів образу (потрібен Docker) |
| `pytest -m llm` | справжні виклики LLM (потрібен ключ; без нього — пропускаються) |
| `pytest --cov=news_hub` | покриття (налаштування — `.coveragerc`) |
| `mypy --strict news_hub` | типи: `Success: no issues found in 26 source files` |

Ті самі тести на справжніх PostgreSQL і Redis (крок 10 вище запускає обидва): створи базу `news_hub_test`, задай
`TEST_DATABASE_URL=postgresql+asyncpg://news:news@localhost:5432/news_hub_test` і
`TEST_REDIS_URL=redis://localhost:6379/15`, потім `pytest -q`.

Далі — [урок 50: Compose і деплой](../../lesson_50_compose_deploy/news_hub/README.md).
