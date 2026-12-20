# news_hub — урок 47: безпека API — адмін, SSRF, webhook (крок 8 книги)

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM → безпека →
Telegram-бот → Docker. Кожен урок — рефакторинг проєкту попереднього. Код цієї папки — крок 8 книги
[news_hub](https://nikoriakviktor.github.io/news_hub/) без змін.

**Що додає цей урок.** Після уроку 44 будь-хто міг стерти базу одним `DELETE /api/news` і запустити платний аналіз
за наш рахунок. Тепер:

- **хто може писати** — лише адмін: пароль (bcrypt) → `POST /api/admin/token` → JWT; `AdminDep` на кожному
  ендпоінті запису, збору й аналізу (`401` / `403` / `503`); ліміт спроб входу з адреси і лічильник невдач на ім'я;
  заголовки безпеки, ліміт тіла запиту 1 МіБ, `DOCS_ENABLED`;
- **куди ходить сервер** — RSS-джерела за URL (`/api/sources`) завантажує `safe_fetch`: схема, порт, IP після DNS,
  кожне перенаправлення, розмір і тип — без SSRF;
- **хто нам пише** — `POST /api/webhooks/scrape` з підписом HMAC-SHA256 від часу, id доставки й тіла, вікно 5 хв;
  повтор доставки → `200` з тим самим завданням.

Тестів 295 (+2 живі LLM).

| Урок | Крок книги | Що додається |
|---|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/) | 1 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/) | 2 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/) | 3 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/) | 4 | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/) | 5 | тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/) | 6 | Claude Code у проєкті: `CLAUDE.md`, дозволи, hook; друге джерело — RSS «Української правди», написане AI за тестами |
| [44](../../lesson_44_llm_api/news_hub/) | 7 | LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic) за спільним інтерфейсом, перевірка Pydantic, кеш, circuit breaker |
| **47** | **8** | **безпека: запис лише адміну з JWT, RSS-джерела за URL без SSRF, підписані webhook** ← ти тут |
| [48](../../lesson_48_telegram_bot/news_hub/) | 9 | Telegram-бот: `/news`, `/digest`, підписки на слова й сповіщення, webhook у FastAPI |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/) | 10 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/) | 11 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим кроком, бот, бекап |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/) | 12 | CI/CD: GitHub Actions — тести, мінімальні версії, PostgreSQL, mypy, образ + smoke |

## Що змінилось порівняно з попереднім уроком

Попередній урок news_hub — 44 (уроки 45–46 — Django-проєкт). Порівняння з
[`lesson_44_llm_api/news_hub`](../../lesson_44_llm_api/news_hub/) (`diff -r`, без `README.md`):

| Файл | Що змінилось |
|---|---|
| `news_hub/security.py` (новий) | `hash_password` / `verify_password` (bcrypt напряму, у пулі потоків), `create_access_token` / `decode_token` (HS256, обов'язкові `exp`, `sub`, `role`), `AdminSettings` з env (не налаштовано → `503`, поганий секрет → помилка при старті), `require_admin` / `AdminDep`, `python -m news_hub.security` |
| `news_hub/safe_fetch.py` (новий) | `FetchPolicy`, `check_url`, `PolicyResolver` (перевіряє IP після DNS), ручні перенаправлення з повторною перевіркою, порти 80/443, ліміти розміру й типу |
| `news_hub/webhooks.py` (новий) | `sign` / `verify_signature` (HMAC від часу, id доставки й тіла, `compare_digest`), `claim_delivery` (Redis `SET NX` на id доставки), `verify_secret_token` (для Telegram в уроці 48) |
| `migrations/versions/0003_sources_table.py` (новий), `tables.py`, `repository.py` | таблиця `sources` і `SourceRepository` |
| `news_hub/middleware.py` | ліміт спроб входу (`login`), `LoginGuard` — невдачі під одним ім'ям з усіх адрес, `SecurityHeadersMiddleware` |
| `news_hub/jobs.py` | `new_job_id`, `create(..., job_id=)` — щоб webhook знав id задачі до її створення |
| `news_hub/api.py` | `POST /api/admin/token`; `/api/sources` (GET, POST, DELETE, `/{source_id}/fetch`); `POST /api/webhooks/scrape`; `dependencies=[AdminDep]` на всіх ендпоінтах запису; `max_body_size` 1 МіБ → `413`; `DOCS_ENABLED`; версія `0.8.0` |
| `postman/news_hub.postman_collection.json` | змінні `adminUser` / `adminPassword` / `token`, запити «Вхід адміна» і «Без токена — 401» |
| `requirements.txt` | `PyJWT`, `bcrypt` (без passlib: 1.7.4 не працює з bcrypt 5) |
| `tests/unit/test_security.py`, `test_safe_fetch.py`, `test_webhooks.py`, `tests/integration/test_admin_api.py`, `test_sources_ssrf.py`, `test_webhooks_api.py` (нові) | атаки як тести; `test_admin_api.py` обходить усі маршрути й перевіряє, що закрите без токена → `401` |
| `tests/integration/conftest.py`, `test_api.py`, `test_crud.py`, `CLAUDE.md` | фікстура `client` надсилає токен адміна, нова фікстура `anon` — «будь-хто»; правила безпеки для агента |

## Карта коду

```
news_hub/
├── news_hub/
│   ├── parser.py, rss.py, snapshot.py, scraper.py   ← джерела новин → list[RawNews]
│   ├── models.py     ← NewsItem (Pydantic), validate_news, is_allowed_host
│   ├── db.py, tables.py, repository.py               ← база; урок 47: таблиця sources, SourceRepository
│   ├── cache.py      ← клієнт Redis, NewsCache
│   ├── middleware.py ← request id, rate limit (scrape / analyze / login), LoginGuard, заголовки безпеки
│   ├── jobs.py       ← фонові збір і аналіз, статус у Redis
│   ├── llm.py, analysis.py   ← аналіз LLM (урок 44)
│   ├── security.py   ← урок 47: пароль адміна (bcrypt), JWT, require_admin (401 / 403 / 503)
│   ├── safe_fetch.py ← урок 47: завантаження чужого URL без SSRF
│   ├── webhooks.py   ← урок 47: підпис HMAC (час + id доставки + тіло), вікно 5 хв, повтор доставки
│   └── api.py        ← FastAPI: /api/news, /api/scrape, /api/analyze; урок 47: /api/admin/token, /api/sources,
│                       POST /api/webhooks/scrape; запис — лише з токеном адміна
├── migrations/       ← Alembic (0001: news; 0002: аналіз LLM; 0003: sources)
├── alembic.ini, docker-compose.yml, pytest.ini, .coveragerc, CLAUDE.md, .claude/
├── postman/news_hub.postman_collection.json   ← 18 запитів; змінна adminPassword
└── tests/
    ├── unit/         ← … + test_security.py, test_safe_fetch.py, test_webhooks.py
    ├── integration/  ← … + test_admin_api.py (хто може писати), test_sources_ssrf.py, test_webhooks_api.py
    └── live/         ← справжні виклики моделі — лише pytest -m llm
```

## Книга

Крок книги: [Крок 8. Безпека: JWT, SSRF, webhook](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/) — розбір кожної зміни з «було → стало».

- [Адмін і JWT](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/admin_jwt/)
- [SSRF: куди ходить сервер](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/ssrf/)
- [Підписані webhook](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/webhooks/)
- [Тести безпеки](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/security_tests/)
- [Контрольна точка: крок 8](https://nikoriakviktor.github.io/news_hub/tutorials/08_security/checkpoint/)

Теорія до уроку:

- [Частина VIII. Безпека API — огляд](https://nikoriakviktor.github.io/news_hub/08_security/)
- [Паролі: хеш, сіль, вартість](https://nikoriakviktor.github.io/news_hub/08_security/passwords/)
- [Автентифікація: сесії, JWT і OAuth2 у FastAPI](https://nikoriakviktor.github.io/news_hub/08_security/authentication/)
- [Авторизація: ролі, scopes, перевірка об'єктів](https://nikoriakviktor.github.io/news_hub/08_security/authorization/)
- [SSRF і вихідні запити](https://nikoriakviktor.github.io/news_hub/08_security/ssrf_and_outbound/)
- [Webhook і підписи](https://nikoriakviktor.github.io/news_hub/08_security/webhooks_and_signatures/)
- [Секрети, заголовки, проксі й ліміт входу](https://nikoriakviktor.github.io/news_hub/08_security/secrets_and_headers/)
- [OWASP API Security Top 10 на FastAPI і News Hub](https://nikoriakviktor.github.io/news_hub/08_security/owasp_api_top10/)
- [Лаба 4. Роль редактора](https://nikoriakviktor.github.io/news_hub/labs/lab_04_editor_role/)

Сторінка уроку в книзі курсу: [Урок 47](../../../../docs/modules/m4/lesson_47.md).

## Запуск крок за кроком

### 1. Папка проєкту

Усі команди нижче — з папки `news_hub/` цього уроку (поруч із `alembic.ini` і `requirements.txt`). З кореня репозиторію курсу:

```bash
cd module_4/lessons/lesson_47_security_advanced/news_hub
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

### 5. Адмін: пароль і секрет JWT

Читати новини може будь-хто; змінювати, збирати, аналізувати й додавати джерела — лише адмін з токеном. Без
`JWT_SECRET` і `ADMIN_PASSWORD_HASH` ці ендпоінти відповідають `503`; секрет коротший за 32 символи не дасть серверу
стартувати. У середовищі — **хеш** пароля, а не сам пароль.

Згенеруй обидва рядки (команда спитає пароль і не покаже його на екрані):

```bash
python -m news_hub.security
```

Вона надрукує два рядки на кшталт `ADMIN_PASSWORD_HASH='$2b$12$…'` і `JWT_SECRET='…'`. Перенеси їхні значення —
в **одинарних** лапках: у хеші є `$`, а в подвійних лапках PowerShell і bash підставили б замість нього змінні.

Windows PowerShell:

```powershell
$env:ADMIN_PASSWORD_HASH = '$2b$12$…'
```

```powershell
$env:JWT_SECRET = '…'
```

Linux / macOS:

```bash
export ADMIN_PASSWORD_HASH='$2b$12$…'
```

```bash
export JWT_SECRET='…'
```

Ім'я адміна — `admin` (змінна `ADMIN_USERNAME`). Інші налаштування:

| Змінна | За замовчуванням | Що робить |
|---|---|---|
| `JWT_SECRET` | — | ключ підпису токенів, ≥ 32 символи |
| `ADMIN_USERNAME` / `ADMIN_PASSWORD_HASH` | `admin` / — | вхід адміна |
| `JWT_EXPIRE_MINUTES` | `30` | скільки живе токен |
| `LOGIN_RATE_LIMIT` / `LOGIN_RATE_WINDOW` | `5` / `300` | спроб входу з однієї адреси за вікно, с |
| `LOGIN_FAIL_LIMIT` / `LOGIN_FAIL_WINDOW` | `20` / `900` | невдалих входів під одним ім'ям з усіх адрес за вікно, с; далі — `429` до кінця вікна |
| `DOCS_ENABLED` | `true` | `false` / `0` / `no` / `off` — без `/docs`, `/redoc` і `/openapi.json` |
| `WEBHOOK_SECRET` | — | спільний секрет для підпису `POST /api/webhooks/scrape`; без нього — `503` |

**Webhook (необов'язково).** Випадковий секрет для `POST /api/webhooks/scrape`:

Windows PowerShell:

```powershell
$env:WEBHOOK_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Linux / macOS:

```bash
export WEBHOOK_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(48))')"
```

### 6. Мовна модель (LLM)

Як в уроці 44: без ключа аналіз відповідає `503`; для знайомства — фейкова модель.

Windows PowerShell:

```powershell
$env:LLM_PROVIDER = "fake"
```

Linux / macOS:

```bash
export LLM_PROVIDER=fake
```

Справжня модель — `GEMINI_API_KEY` (або `LLM_PROVIDER=anthropic` + `ANTHROPIC_API_KEY` + `ANTHROPIC_MODEL`), усі
змінні — у [README уроку 44](../../lesson_44_llm_api/news_hub/README.md#5-мовна-модель-llm).

### 7. Міграції

Створює або оновлює таблиці в базі з `DATABASE_URL` (або у `news_hub.db`):

```bash
alembic upgrade head
```

### 8. Сервер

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

**Спершу — токен адміна:**

1. `POST /api/admin/token` з тілом (пароль — той, який ти вводив у `python -m news_hub.security`):
   ```json
   {"username": "admin", "password": "твій-пароль"}
   ```
   → `200` і `access_token`. Неправильний пароль → `401`; 5 спроб за 300 с з однієї адреси → `429`.
2. Кнопка **Authorize** угорі сторінки → встав `access_token` (без слова `Bearer`) → **Authorize** → **Close**.
   Відтепер Swagger сам додає заголовок `Authorization: Bearer …`; біля закритих ендпоінтів — замок.
3. Перевір, що без токена запис закрито: **Authorize** → **Logout** → `DELETE /api/news` → `401`. Потім знову
   **Authorize** з токеном. Токен живе 30 хв; прострочився → `401`, повтори крок 1.

**Далі — як в уроках 42–44** (читання — без токена, запис — з ним):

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
   → `201` і `id` нової новини; той самий запит удруге → `409`; адреса не з rbc.ua, pravda.com.ua чи epravda.com.ua → `422`.
7. `PATCH /api/news/{news_id}` (id з кроку 6) з `{"category": "Політика"}` → `200`; `DELETE /api/news/{news_id}` → `204`.
8. `POST /api/scrape/jobs` з `{"source": "snapshot"}` → `202` і `job_id`; потім `GET /api/scrape/jobs/{job_id}` —
   `queued` → `running` → `done`.
9. Помилки перевірки: `GET /api/news?lang=en` → `422`, у `detail` видно поле й причину.
10. `POST /api/news/{news_id}/analyze` з `news_id=1` → підсумок, тема (`category`), тональність (`sentiment`),
    ключові слова, `"source": "llm"`. Вдруге → `"source": "db"`: аналіз уже в базі, модель не викликається
    (`cache` — коли той самий текст уже аналізували для іншої новини). Без ключа й без `LLM_PROVIDER=fake` → `503`.
11. `POST /api/analyze/jobs` з `{"limit": 20}` → `202` і `job_id`; `GET /api/analyze/jobs/{job_id}` — скільки
    проаналізовано (`news_analyzed`) і скільки ні (`news_failed`).
12. `GET /api/news/stats` — нові розділи `ai_category` і `sentiment`; `GET /api/news` з `sentiment=негативна`.

**RSS-джерела і SSRF (урок 47):**

13. `POST /api/sources` з
    ```json
    {"url": "https://www.pravda.com.ua/rss/view_news/", "name": "Українська правда"}
    ```
    → `201`; `GET /api/sources` — список; `POST /api/sources/{source_id}/fetch` — зібрати новини з RSS (потрібна
    мережа; без неї → `502`).
14. Внутрішні адреси сервер не завантажує: `POST /api/sources` з
    ```json
    {"url": "http://169.254.169.254/latest/meta-data/", "name": "Метадані хмари"}
    ```
    → `400`. Так само `http://localhost:6379/`, `http://10.0.0.1/`, `file:///etc/passwd`.
15. `POST /api/webhooks/scrape` без підпису → `401` (або `503`, якщо `WEBHOOK_SECRET` не задано). Підписаний запит
    Swagger не складе — див. «Webhook з підписом» нижче.

Кожна відповідь має заголовки безпеки (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
`Referrer-Policy: no-referrer`; для JSON — ще `Content-Security-Policy: default-src 'none'`). Тіло запиту більше
1 МіБ → `413`.

### Postman

Postman → **Import** → файл `postman/news_hub.postman_collection.json` → вкладка **Variables** колекції →
`adminPassword` = твій пароль адміна → **Run collection**. Запит «Вхід адміна → token» кладе токен у змінну `token`,
решта запитів на запис надсилають його самі. Останній запит (`13. очистити`) видаляє всі новини.

Без Postman (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json --env-var adminPassword=твій-пароль
```

### Webhook з підписом

Відправник рахує `X-Webhook-Signature: sha256=<HMAC-SHA256(WEBHOOK_SECRET, "<час>.<id доставки>." + тіло)>` і надсилає
ще `X-Webhook-Timestamp` (unix-час) і `X-Webhook-Delivery` (id події, 8–64 символи `A-Z a-z 0-9 _ -`). Спробуй як
відправник: у тому самому терміналі, де задано `WEBHOOK_SECRET` і активовано venv, запусти `python` і встав:

```python
import os, time, uuid
import httpx
from news_hub.webhooks import sign

secret = os.environ["WEBHOOK_SECRET"].encode()
body = b'{"source": "snapshot"}'
timestamp, delivery = int(time.time()), uuid.uuid4().hex
headers = {"X-Webhook-Timestamp": str(timestamp), "X-Webhook-Delivery": delivery,
           "X-Webhook-Signature": sign(secret, timestamp, delivery, body), "Content-Type": "application/json"}
first = httpx.post("http://127.0.0.1:8000/api/webhooks/scrape", content=body, headers=headers)
again = httpx.post("http://127.0.0.1:8000/api/webhooks/scrape", content=body, headers=headers)
print(first.status_code, again.status_code, first.json()["job_id"] == again.json()["job_id"])   # 202 200 True
```

Повтор тієї самої доставки (той самий id — навіть з новим часом і підписом) → `200` з тим самим завданням, збір не
запускається вдруге. Змінене тіло → `401 підпис не збігається`; запит, старший за 5 хвилин → `401`.

## Тести

Тестам не потрібні ні Docker, ні мережа, ні ключі: SQLite у пам'яті, fakeredis, локальні фейкові сервери і `FakeLLM`.

```bash
pytest
```

Очікуваний результат: `295 passed, 2 deselected`.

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
