# news_hub — урок 51: CI/CD на GitHub Actions

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM →
Telegram-бот → Docker → Compose → **CI/CD**. Кожен урок — рефакторинг проєкту попереднього.
Код цієї папки збігається з кроком 12 книги [News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/) —
фінальна версія проєкту. Поруч у цьому уроці — `crispy_notes_project/` (Django-гілка) зі своїм README і своїм workflow.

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
| 50 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим сервісом, бот; бекап |
| **51** | **CI/CD: GitHub Actions на кожен PR — тести ×2 Python, мінімальні версії, PostgreSQL, mypy, образ + smoke; образ у ghcr.io з `main`** ← ти тут |

## Що додає цей урок

У уроках 49–50 тести, типи, збірку образу й запуск стеку перевіряли руками. Тепер це робить
[GitHub Actions](https://docs.github.com/en/actions) на кожен pull request, а з `main` — ще й публікує образ:

- **workflow** [`.github/workflows/news_hub.yml`](../../../../.github/workflows/news_hub.yml) у корені репозиторію
  (GitHub шукає workflows лише там); на цю папку він посилається через `env.PROJECT` і
  `defaults.run.working-directory`;
- **`requirements.lock`** — точні версії всіх пакетів образу з sha256; `Dockerfile` ставить їх з
  `pip install --require-hashes -r requirements.lock` (а не діапазони `>=` з `requirements.txt`);
- **`scripts/make_env.py`** — `.env` з `.env.example` і випадковими секретами (наявний `.env` не чіпає);
- **`scripts/smoke.sh`** — увесь стек через nginx, як у CI: готовність, вхід адміна, `401` без токена, збір,
  новини в PostgreSQL, `/docs` закрито, заголовки безпеки, nginx без версії, база без портів; завжди `down -v`.

## Як працює CI

Workflow `news_hub — CI/CD` запускається:

- на кожен **pull request** (у будь-яку гілку), що змінює `module_5/lessons/lesson_51_ci_cd/news_hub/**` або сам
  workflow;
- на **push у `main`** з тими самими `paths`, і вручну (`workflow_dispatch`);
- новий push у той самий PR скасовує попередній прогін (`concurrency`); права за замовчуванням —
  `contents: read`.

| Job | Що робить | Коли |
|---|---|---|
| `tests` (matrix) | `pytest -m unit -q`, потім `pytest -q` на Python 3.11 і 3.13 (`fail-fast: false`) | завжди |
| `min-versions` | `uv pip install --resolution lowest-direct` — найменші версії з `requirements.txt`, Python 3.11, `pytest -q` | завжди |
| `postgres` | `services`: PostgreSQL 16 і Redis 7; `alembic upgrade head`, `alembic check`, `pytest -q` | завжди |
| `types` | `mypy --strict news_hub` | завжди |
| `docker` | `pytest -m docker`, `make_env.py` з випадковим паролем (замаскованим у журналі), `smoke.sh` | після `tests` |
| `publish` | образ у `ghcr.io/<власник>/<репозиторій>/news_hub` з тегами `sha-…` і `latest`; `packages: write` лише тут | лише push у `main`, після всіх інших |

Перші чотири job ідуть паралельно; `docker` чекає на `tests` (`needs`), `publish` — на всі. Workflow книги має ще
job `supply-chain` (lock відповідає `requirements.txt`, `pip-audit`, gitleaks по історії git) — у репозиторії курсу
його немає, але ті самі перевірки lock і вразливостей можна запустити локально (крок 5 нижче).

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 50](../../lesson_50_compose_deploy/news_hub/README.md)
(`git diff --no-index --stat`, без README і кешів): 7 файлів, +2583 / −13 рядків, з них 2463 — `requirements.lock`.

| Файл | Що змінилось |
|---|---|
| `requirements.lock` | **новий**: `uv pip compile requirements.txt --universal --python-version 3.11 --generate-hashes` |
| `Dockerfile` | `COPY requirements.lock` і `pip install --no-cache-dir --require-hashes -r requirements.lock` |
| `scripts/make_env.py` | **новий** |
| `scripts/smoke.sh` | **новий** |
| `docker-compose.yml` | тег образу `news_hub:12` |
| `news_hub/api.py` | `version="0.12.0"` і опис кроку в OpenAPI |
| `CLAUDE.md` | команда smoke, де живе CI, правило «нижня межа в `requirements.txt` — справжня», lock після зміни `requirements.txt` |
| поза папкою | [`.github/workflows/news_hub.yml`](../../../../.github/workflows/news_hub.yml) |

Код застосунку й тести — ті самі, що в уроці 50: 364 тести.

## Карта коду

```
news_hub/
├── requirements.lock       ← урок 51: точні версії з sha256 — їх ставить образ
├── scripts/make_env.py     ← урок 51: .env з випадковими секретами
├── scripts/smoke.sh        ← урок 51: smoke-тест стеку через nginx (CI і локально)
├── scripts/backup.sh, restore.sh  ← урок 50
├── Dockerfile, .dockerignore      ← урок 49 (урок 51: --require-hashes)
├── docker-compose.yml, docker-compose.dev.yml, nginx/nginx.conf, .env.example, .gitignore  ← урок 50
├── requirements.txt, requirements-dev.txt
├── alembic.ini, migrations/        ← 0001 news, 0002 аналіз LLM, 0003 sources, 0004 subscriptions
├── data/, postman/, examples/, CLAUDE.md, .claude/, pytest.ini, .coveragerc
├── news_hub/   ← api.py, security.py, parser.py, rss.py, models.py, snapshot.py, scraper.py, db.py, tables.py,
│                 repository.py, cache.py, middleware.py, jobs.py, llm.py, analysis.py, safe_fetch.py, webhooks.py,
│                 bot/, notify.py
└── tests/      ← unit/, integration/, docker/, live/, telegram_twin.py

../../../../.github/workflows/news_hub.yml   ← урок 51: CI/CD цієї папки
```

## Книга

Крок 12 книги News Hub:

- [Крок 12. CI/CD на GitHub Actions](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/) — огляд, архітектура «було → стало», запуск;
- [Коли CI запускається](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/triggers/) — анатомія workflow, `pull_request`, `paths`, `concurrency`;
- [Що саме перевіряти](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/what_to_check/) — matrix, мінімальні версії, `alembic check`, mypy, smoke, lock і `pip-audit`;
- [Порядок і паралельність](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/order_and_parallel/) — граф `needs`, хвилі, `fail-fast`, `timeout-minutes`;
- [Права, секрети, публікація](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/permissions_and_publish/) — `GITHUB_TOKEN`, `::add-mask::`, образ у `ghcr.io`;
- [Контрольна точка: крок 12](https://nikoriakviktor.github.io/news_hub/tutorials/12_ci_cd/checkpoint/) — перевірки, типові помилки, практика.

Теорія:

- [CI/CD на GitHub Actions](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/ci_cd/) (уся [Частина X](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/));
- [Якість тестів: покриття, мутації, мінімальні версії, рецензія AI-коду](https://nikoriakviktor.github.io/news_hub/07_testing/quality/);
- практика: [Лаба 7. Job CI: міграції туди й назад](https://nikoriakviktor.github.io/news_hub/labs/lab_07_ci_job/);
- фінальна версія «як влаштовано зараз» — [News Hub Deep Dive](https://nikoriakviktor.github.io/news_hub/deep_dive/).

Сторінка уроку в книзі курсу — [Урок 51](../../../../docs/modules/m5/lesson_51.md).

## Покроково: перевірки CI локально

Усе, що робить CI, запускається тими самими командами з цієї папки (`module_5/lessons/lesson_51_ci_cd/news_hub`).
Потрібні Python 3.11+, Docker з Compose v2 і (для кроків 4–5) [`uv`](https://docs.astral.sh/uv/).
`scripts/smoke.sh` — bash: у Windows запускай його з Git Bash або WSL.

### 1. Середовище (job `tests`, `types`)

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
pytest -m unit -q
```

Так починає job `tests`: швидкі тести падають за секунди.

```bash
pytest -q
```

Очікувано: `364 passed, 8 deselected`.

```bash
mypy --strict news_hub
```

Очікувано: `Success: no issues found in 26 source files`.

### 2. Образ і smoke (job `docker`)

```bash
pytest -m docker -q
```

Очікувано: `6 passed` (у WSL з `/mnt/c/…` один тест падає через права `777` — див.
[урок 49](../../lesson_49_docker/news_hub/README.md)).

`.env` з випадковими секретами (якщо `.env` уже є — скрипт його не чіпає). Пароль адміна задай сам —
smoke-тест входить з ним. Linux / macOS (bash):

```bash
export ADMIN_PASSWORD=$(python -c "import secrets; print(secrets.token_hex(16))")
```

Windows PowerShell:

```powershell
$env:ADMIN_PASSWORD = python -c "import secrets; print(secrets.token_hex(16))"
```

Далі однаково:

```bash
python scripts/make_env.py
```

Порт 80 зайнятий — запусти з `HTTP_PORT=8080` у середовищі або зміни `HTTP_PORT` у `.env`. Smoke-тест (bash; у
Windows — Git Bash або WSL, з тим самим `ADMIN_PASSWORD` у середовищі):

```bash
./scripts/smoke.sh
```

Наприкінці — `smoke: усе гаразд`; стек прибирається (`docker compose down -v`) і при успіху, і при помилці
(тоді спершу друкуються `docker compose ps` і журнали).

### 3. PostgreSQL і Redis (job `postgres`)

База й Redis з Compose уроку (потрібен `.env` з кроку 2):

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d postgres redis
```

Створи тестову базу (пароль і користувач — з `.env`; `news` — значення за замовчуванням):

```bash
docker compose exec postgres createdb -U news news_hub_test
```

Linux / macOS (`<POSTGRES_PASSWORD>` — значення з `.env`, без лапок):

```bash
export TEST_DATABASE_URL=postgresql+asyncpg://news:<POSTGRES_PASSWORD>@localhost:5432/news_hub_test
```

```bash
export TEST_REDIS_URL=redis://localhost:6379/15
```

```bash
export DATABASE_URL=$TEST_DATABASE_URL
```

Windows PowerShell:

```powershell
$env:TEST_DATABASE_URL = "postgresql+asyncpg://news:<POSTGRES_PASSWORD>@localhost:5432/news_hub_test"
```

```powershell
$env:TEST_REDIS_URL = "redis://localhost:6379/15"
```

```powershell
$env:DATABASE_URL = $env:TEST_DATABASE_URL
```

Далі однаково:

```bash
alembic upgrade head
```

```bash
alembic check
```

Очікувано: `No new upgrade operations detected.` — моделі й міграції збігаються.

```bash
pytest -q
```

Redis-база 15 очищується перед кожним тестом. Зупинити: `docker compose down`.

### 4. Мінімальні версії (job `min-versions`)

Окреме середовище — поза папкою проєкту, щоб воно не потрапило ні в git, ні в контекст збірки образу.

Linux / macOS:

```bash
uv venv --python 3.11 ~/.venvs/news_hub_min
```

```bash
VIRTUAL_ENV=~/.venvs/news_hub_min uv pip install --resolution lowest-direct -r requirements-dev.txt
```

```bash
~/.venvs/news_hub_min/bin/pytest -q
```

Windows PowerShell:

```powershell
uv venv --python 3.11 $HOME\.venvs\news_hub_min
```

```powershell
$env:VIRTUAL_ENV = "$HOME\.venvs\news_hub_min"
```

```powershell
uv pip install --resolution lowest-direct -r requirements-dev.txt
```

```powershell
& "$HOME\.venvs\news_hub_min\Scripts\pytest.exe" -q
```

Очікувано: `364 passed`. Так перевіряється, що нижні межі `>=` у `requirements.txt` правдиві, а не лише
«працює з найновішими». У CI це `.venv` у папці проєкту — там щоразу свіжа машина.

### 5. Lock і відомі вразливості (job `supply-chain` у книзі)

Після будь-якої зміни `requirements.txt` — перегенерувати lock (uv бере версії з наявного lock, тож файл
змінюється, лише коли змінився `requirements.txt`):

```bash
uv pip compile requirements.txt --universal --python-version 3.11 --generate-hashes -o requirements.lock
```

```bash
git diff --exit-code -- requirements.lock
```

Нічого не надруковано — lock відповідає `requirements.txt`. Відомі вразливості в пакетах образу:

```bash
uvx pip-audit==2.10.1 -r requirements.lock --require-hashes --disable-pip --progress-spinner off
```

Очікувано: `No known vulnerabilities found`.

### 6. CI на GitHub

1. Створи гілку, зміни щось у `news_hub/`, зроби push і відкрий pull request.
2. Вкладка **Actions** або блок перевірок у PR: шість job; `publish` у PR — `skipped`.
3. Після злиття в `main` — job `publish`; образ з'явиться в **Packages** репозиторію
   (`ghcr.io/<власник>/<репозиторій>/news_hub:latest`).

Запустити образ з реєстру (після `docker login ghcr.io`, якщо пакет приватний) — так само, як локальний образ
з [уроку 49](../../lesson_49_docker/news_hub/README.md), лише з іменем `ghcr.io/…/news_hub:latest`.

### Усе разом у Compose

Запуск, журнали, міграції, бот, бекап — як в [уроці 50](../../lesson_50_compose_deploy/news_hub/README.md):

```bash
docker compose up -d --build --wait
```

```bash
docker compose logs -f api
```

```bash
docker compose down
```

## Що відкрити

Через nginx — http://localhost (або `localhost:<HTTP_PORT>`); локально через `uvicorn news_hub.api:app --reload` —
http://127.0.0.1:8000.

- **`/docs`** — Swagger UI. У Compose — лише з `DOCS_ENABLED=true` у `.env` (smoke-тест перевіряє, що за
  замовчуванням там `404`). Спробуй по черзі: `GET /health/ready` → `POST /api/admin/token` з
  `{"username": "admin", "password": "<ADMIN_PASSWORD>"}` → **Authorize** з `access_token` →
  `POST /api/scrape` з `{"source": "snapshot"}` → `GET /api/news` (`lang=uk`, `limit=5`) → `GET /api/news/stats`
  → `POST /api/scrape/jobs` з `{"source": "snapshot"}` → `GET /api/scrape/jobs/{job_id}`. У кожного ендпоінта —
  тег, короткий заголовок і опис; закриті позначено замком.
- **`/redoc`**, **`/openapi.json`** — та сама специфікація (теж лише з `DOCS_ENABLED=true`). Версія API в ній — `0.12.0`.
- **`/health`** — liveness (HEALTHCHECK образу); **`/health/ready`** — readiness (healthcheck `api` у Compose і
  перша перевірка smoke-тесту).
- **Postman**: Import → `postman/news_hub.postman_collection.json` → змінні `baseUrl` і `adminPassword` → Run collection.
- На GitHub: вкладка **Actions** (прогони workflow) і **Packages** (опубліковані образи).

## Тести

| Команда | Job CI | Що перевіряє |
|---|---|---|
| `pytest -m unit -q` | `tests` | швидкі тести без бази, Redis і мережі |
| `pytest -q` | `tests`, `postgres`, `min-versions` | 364 тести |
| `mypy --strict news_hub` | `types` | типи |
| `alembic upgrade head` + `alembic check` | `postgres` | міграції на чистій базі й відповідність моделям |
| `pytest -m docker -q` | `docker` | 6 тестів образу |
| `./scripts/smoke.sh` | `docker` | стек через nginx |
| `uvx pip-audit …` | (`supply-chain` у книзі) | відомі вразливості в lock |

Це останній урок FastAPI-гілки: далі — [урок 52, фінальний проєкт](../../../../module_6/lessons/lesson_52_final_project/README.md).
