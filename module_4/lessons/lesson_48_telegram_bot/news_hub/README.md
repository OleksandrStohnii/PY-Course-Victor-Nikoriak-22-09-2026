# news_hub — урок 48: Telegram-бот (крок 9 книги)

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM → безпека →
Telegram-бот → Docker. Кожен урок — рефакторинг проєкту попереднього. Код цієї папки — крок 9 книги
[news_hub](https://nikoriakviktor.github.io/news_hub/) без змін.

**Що додає цей урок.** Новини приходять самі: бот на aiogram 3 показує останні новини (`/news`), дайджест за
аналізом LLM (`/digest`), приймає підписки на слова (`/subscribe`) і після кожного збору надсилає нові новини
підписникам (`notify.py`: `403` — видалити підписки чату, `429` — почекати `retry_after`). Бот — ще один вхід у той
самий застосунок: та сама база через `NewsRepository`, той самий `analyze_news`, ті самі ліміти й правило «хто адмін».
Два режими: polling (`python -m news_hub.bot`) і webhook у FastAPI (`POST /api/telegram/webhook` з секретним
заголовком). Запускається зі справжнім ботом від @BotFather; тести — без мережі й токена, проти двійника Telegram Bot API. Тестів 356 (+2 живі LLM).

| Урок | Крок книги | Що додається |
|---|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/) | 1 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/) | 2 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/) | 3 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/) | 4 | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/) | 5 | тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/) | 6 | Claude Code у проєкті: `CLAUDE.md`, дозволи, hook; друге джерело — RSS «Української правди», написане AI за тестами |
| [44](../../lesson_44_llm_api/news_hub/) | 7 | LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic) за спільним інтерфейсом, перевірка Pydantic, кеш, circuit breaker |
| [47](../../lesson_47_security_advanced/news_hub/) | 8 | безпека: запис лише адміну з JWT, RSS-джерела за URL без SSRF, підписані webhook |
| **48** | **9** | **Telegram-бот: `/news`, `/digest`, підписки на слова й сповіщення, webhook у FastAPI** ← ти тут |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/) | 10 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/) | 11 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим кроком, бот, бекап |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/) | 12 | CI/CD: GitHub Actions — тести, мінімальні версії, PostgreSQL, mypy, образ + smoke |

## Що змінилось порівняно з попереднім уроком

Порівняння з [`lesson_47_security_advanced/news_hub`](../../lesson_47_security_advanced/news_hub/) (`diff -r`, без `README.md`):

| Файл | Що змінилось |
|---|---|
| `news_hub/bot/` (новий пакет) | `factory.py` — `create_bot` (з `TELEGRAM_API_URL`), `create_dispatcher`, `build_router()` на кожен диспетчер, `set_commands`; `handlers.py` — команди; `middlewares.py` — `RateLimitMiddleware` (той самий `RateLimiter`, що в API) і `InjectMiddleware` (сесія бази на update + COMMIT); `formatting.py` — `esc` / `link`, `split_message` (≤ 4096, між рядками); `settings.py` — `load_bot_settings` з env; `__main__.py` — polling |
| `news_hub/notify.py` (новий) | нові новини → підписникам; `403` → видалити підписки чату, `429` → `retry_after` |
| `migrations/versions/0004_subscriptions_table.py` (новий), `tables.py`, `repository.py` | таблиця `subscriptions` (`chat_id` — BigInteger), `SubscriptionRepository`; `insert_new` повертає лише справді нові новини (`RETURNING`) |
| `news_hub/security.py` | `BOT_ADMIN_IDS` — частина `AdminSettings` (`parse_telegram_ids`, `telegram_admin_ids`): одне правило «хто адмін» для API і бота |
| `news_hub/jobs.py` | фоновий збір зберігає через `insert_new` і сповіщає підписників про нові новини; збій розсилки — не збій збору |
| `news_hub/middleware.py` | лише docstring: ліміт збору бот бере з тієї самої таблиці `LIMITS` |
| `news_hub/api.py` | `POST /api/telegram/webhook` (секрет — `verify_secret_token`); у `lifespan` — бот, диспетчер, `setWebhook`; webhook лишається після зупинки; сповіщення після `POST /api/scrape*`, `/api/sources/{id}/fetch`, `/api/webhooks/scrape`; версія `0.9.0` |
| `requirements.txt` | `aiogram>=3.32` (перша з підтримкою Pydantic 2.14) |
| `tests/telegram_twin.py` (новий) | двійник Telegram Bot API (aiohttp): записує виклики, правила HTML, `401` / `403` / `429`; `python -m tests.telegram_twin` |
| `tests/integration/test_bot.py`, `test_notify.py`, `test_telegram_webhook.py`, `tests/unit/test_bot_formatting.py` (нові) | команди бота проти двійника, сповіщення, webhook, HTML і 4096 |
| `tests/integration/conftest.py`, `test_admin_api.py`, `test_api.py`, `tests/unit/test_security.py`, `CLAUDE.md` | фікстури бота й двійника; `/api/telegram/webhook` серед публічних маршрутів; `BOT_ADMIN_IDS` |

## Карта коду

```
news_hub/
├── news_hub/
│   ├── parser.py, rss.py, snapshot.py, scraper.py   ← джерела новин → list[RawNews]
│   ├── models.py     ← NewsItem (Pydantic), validate_news, is_allowed_host
│   ├── db.py, tables.py, repository.py               ← база; урок 48: subscriptions, insert_new … RETURNING
│   ├── cache.py, middleware.py, jobs.py              ← Redis, ліміти, фонові задачі (+ сповіщення)
│   ├── llm.py, analysis.py                           ← аналіз LLM (урок 44)
│   ├── security.py, safe_fetch.py, webhooks.py       ← адмін і JWT, SSRF, підписи (урок 47); BOT_ADMIN_IDS
│   ├── bot/          ← урок 48: aiogram — factory.py (Bot, Dispatcher), handlers.py (команди), middlewares.py,
│   │                   formatting.py (HTML, 4096), settings.py, __main__.py (polling)
│   ├── notify.py     ← урок 48: нові новини → підписникам (403 / 429)
│   └── api.py        ← FastAPI: … + POST /api/telegram/webhook, setWebhook у lifespan
├── migrations/       ← Alembic (0001: news; 0002: аналіз LLM; 0003: sources; 0004: subscriptions)
├── alembic.ini, docker-compose.yml, pytest.ini, .coveragerc, CLAUDE.md, .claude/
├── postman/news_hub.postman_collection.json   ← 18 запитів; змінна adminPassword
└── tests/
    ├── telegram_twin.py ← урок 48: двійник Telegram Bot API
    ├── unit/         ← … + test_bot_formatting.py
    ├── integration/  ← … + test_bot.py (команди), test_notify.py, test_telegram_webhook.py
    └── live/         ← справжні виклики моделі — лише pytest -m llm
```

## Книга

Крок книги: [Крок 9. Telegram-бот](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/) — розбір кожної зміни з «було → стало».

- [Бот над news_hub: фабрики, роутер, залежності](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/bot_structure/)
- [Відповідь у HTML: екранування і 4096](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/html_replies/)
- [Підписки і сповіщення](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/subscriptions_notify/)
- [Polling і webhook у FastAPI](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/polling_webhook/)
- [Контрольна точка: крок 9](https://nikoriakviktor.github.io/news_hub/tutorials/09_telegram_bot/checkpoint/)

Теорія до уроку:

- [Частина IX. Інтеграції: AI, LLM, Telegram — огляд](https://nikoriakviktor.github.io/news_hub/09_integrations/)
- [Telegram-бот: Bot API і aiogram](https://nikoriakviktor.github.io/news_hub/09_integrations/telegram_bots/)
- [Webhook і підписи (секретний заголовок Telegram)](https://nikoriakviktor.github.io/news_hub/08_security/webhooks_and_signatures/)
- [Підміни: dummy, stub, mock, spy, fake (двійник Telegram)](https://nikoriakviktor.github.io/news_hub/07_testing/test_doubles/)
- [Лаба 5. Команда бота /top](https://nikoriakviktor.github.io/news_hub/labs/lab_05_bot_command/)

Сторінка уроку в книзі курсу: [Урок 48](../../../../docs/modules/m4/lesson_48.md).

## Запуск крок за кроком

### 1. Папка проєкту

Усі команди нижче — з папки `news_hub/` цього уроку (поруч із `alembic.ini` і `requirements.txt`). З кореня репозиторію курсу:

```bash
cd module_4/lessons/lesson_48_telegram_bot/news_hub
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

### 9. Telegram-бот

Без `BOT_TOKEN` бота немає — API працює, як в уроці 47. Бот читає ту саму базу, тож спершу збери новини
(Swagger: `POST /api/scrape` з `{"source": "snapshot"}` — див. «Що відкрити»).

#### А. Справжній бот у Telegram (основний спосіб)

**Крок 1. Отримай токен у @BotFather.** Токен — це «логін і пароль» бота в одному рядку: хто його знає, той керує
ботом.

1. Відкрий Telegram (телефон або [Telegram Desktop](https://desktop.telegram.org/)) і знайди
   [@BotFather](https://t.me/BotFather) — офіційний бот Telegram з синьою галочкою.
2. Натисни **Start** (або напиши `/start`), потім надішли `/newbot`.
3. BotFather спитає **ім'я** бота — як його бачитимуть люди, наприклад `News Hub Олени`.
4. Потім спитає **username** — унікальну адресу латиницею, яка закінчується на `bot`, наприклад
   `olena_news_hub_bot`. Якщо зайнято — спробуй інший.
5. У відповідь прийде повідомлення з токеном на кшталт `7412345678:AAH…` — скопіюй його повністю.

Правила для токена:

- не пиши його в код, у `README`, у Git і не надсилай у чат — лише в змінну середовища `BOT_TOKEN`;
- якщо токен «втік» — у @BotFather надішли `/revoke`, вибери бота, і старий токен перестане діяти;
- забув токен — `/token` у @BotFather покаже його ще раз (або видасть новий).

**Крок 2. Твій `user_id` (лише для `/scrape` у боті).** Збирати новини з бота може тільки адмін. Напиши
[@userinfobot](https://t.me/userinfobot) — він відповість твоїм числовим `Id`. Це число піде в `BOT_ADMIN_IDS`.
Без нього все інше в боті працює.

**Змінні з `.env`.** Щоб не задавати змінні щоразу в кожному терміналі, поклади їх у файл `.env` у папці
`news_hub/` (рядки `ІМ'Я=значення`; `.env` уже в `.gitignore` — у Git він не потрапить). Приклад:

```text
BOT_TOKEN=токен-від-BotFather
REDIS_URL=fakeredis://
LLM_PROVIDER=fake
ADMIN_PASSWORD_HASH='$2b$12$…'
JWT_SECRET='…'
```

Завантажити `.env` у поточний термінал — Windows PowerShell:

```powershell
Get-Content .env | Where-Object { $_ -match '^\s*[A-Za-z_]+=' } | ForEach-Object { $k, $v = $_ -split '=', 2; Set-Item "env:$($k.Trim())" $v.Trim().Trim("'", '"') }
```

Linux / macOS:

```bash
set -a; source .env; set +a
```

Після цього — одразу `python -m news_hub.bot` (і в другому терміналі так само — `uvicorn news_hub.api:app --reload`).

**Крок 3. Запусти бота.** Новий термінал: папка `news_hub/`, активований venv, змінні з кроків 4–6
(`REDIS_URL`, `ADMIN_PASSWORD_HASH`, `JWT_SECRET`, `LLM_PROVIDER`; `DATABASE_URL` — якщо задавав).

Windows PowerShell:

```powershell
$env:BOT_TOKEN = "токен-від-BotFather"
```

```powershell
$env:BOT_ADMIN_IDS = "твій-user-id"
```

```powershell
python -m news_hub.bot
```

Linux / macOS:

```bash
export BOT_TOKEN=токен-від-BotFather
```

```bash
export BOT_ADMIN_IDS=твій-user-id
```

```bash
python -m news_hub.bot
```

У терміналі з'явиться `INFO aiogram.dispatcher: Start polling` — бот на зв'язку. Це режим **polling**: бот сам
раз у раз питає Telegram «є нові повідомлення?». Тому йому не потрібна публічна адреса — працює з твого
комп'ютера. Зупинити — `Ctrl+C`.

**Крок 4. Поговори з ботом.** Знайди в Telegram свого бота за username і напиши:

| Команда | Що буде |
|---|---|
| `/start` | привітання і список команд |
| `/news 3` | три останні новини з бази |
| `/digest` | дайджест за аналізом LLM (з `LLM_PROVIDER=fake` — тестові підсумки) |
| `/subscribe Україна` | підписка: нові новини зі словом «Україна» в заголовку прийдуть у чат |
| `/subscriptions`, `/unsubscribe Україна` | твої підписки; скасувати підписку |
| `/scrape snapshot` | лише адміну з `BOT_ADMIN_IDS`: зібрати новини зі знімка |
| `/help` | довідка |

Меню команд (кнопка `/` у полі вводу) бот налаштовує сам при старті.

**Крок 5. Сповіщення після збору через API.** Сповіщення надсилає процес, який збирав новини. Щоб вони приходили
після `POST /api/scrape` у Swagger, перезапусти uvicorn (крок 8) з тим самим `BOT_TOKEN`. Далі: `/subscribe Україна`
у боті → у Swagger `DELETE /api/news`, потім `POST /api/scrape` з `{"source": "snapshot"}` → у Telegram приходять
нові новини зі словом у заголовку.

**Якщо бот мовчить:**

| Що бачиш | Причина і що робити |
|---|---|
| `Задай BOT_TOKEN (від @BotFather)…` | змінна не задана в **цьому** терміналі — задай ще раз |
| `TelegramUnauthorizedError` | токен неправильний або відкликаний — скопіюй заново (`/token` у @BotFather) |
| `TelegramConflictError: … terminated by other getUpdates request` | цього бота вже запущено деінде (інший термінал, сервер, одногрупник з тим самим токеном) — зупини другу копію |
| бот запущений, але на команди не відповідає | ти пишеш іншому боту — перевір username; або в базі немає новин — зроби `POST /api/scrape` |
| `/scrape` → «Ця команда — лише для адміністратора.» | твого `user_id` немає в `BOT_ADMIN_IDS` |

#### Б. Webhook у FastAPI (на сервері)

Telegram сам надсилає update на `POST /api/telegram/webhook`; потрібна публічна адреса `https://` (сервер,
уроки 49–50). Задай `BOT_TOKEN`, `TELEGRAM_WEBHOOK_URL=https://твій-домен/api/telegram/webhook` і
`TELEGRAM_WEBHOOK_SECRET` (32–256 символів `A-Z a-z 0-9 _ -`) і запусти uvicorn: при старті він викличе `setWebhook`.
Один бот не може працювати в обох режимах одночасно: `python -m news_hub.bot` при старті вимикає webhook.

#### В. Без мережі й токена — двійник Telegram (для тестів)

Двійник (`tests/telegram_twin.py`) — маленький локальний «Telegram» на aiohttp: відповідає боту так само, як
справжній Bot API, і записує все, що бот надіслав. На ньому працюють тести (`pytest`): без інтернету, без токена,
і з помилками, які в справжньому Telegram на замовлення не відтвориш (`403` — бота заблокували, `429` — забагато
повідомлень). Можна поговорити з ботом і вручну — три термінали, у кожному папка `news_hub/`, venv і змінні з
кроків 4–6.

Термінал 1 — «Telegram» на 127.0.0.1:8081:

```bash
python -m tests.telegram_twin --port 8081
```

Термінал 2 — бот з тестовим токеном і адресою двійника.

Windows PowerShell:

```powershell
$env:BOT_TOKEN = "123456:TEST-TOKEN"
```

```powershell
$env:TELEGRAM_API_URL = "http://127.0.0.1:8081"
```

```powershell
python -m news_hub.bot
```

Linux / macOS:

```bash
export BOT_TOKEN=123456:TEST-TOKEN
```

```bash
export TELEGRAM_API_URL=http://127.0.0.1:8081
```

```bash
python -m news_hub.bot
```

Термінал 3 — «користувач» пише боту і читає відповідь:

Windows PowerShell:

```powershell
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8081/_twin/say -Body '{"text": "/news 3", "chat_id": 1001}'
```

```powershell
Invoke-RestMethod "http://127.0.0.1:8081/_twin/sent?chat_id=1001"
```

Linux / macOS:

```bash
curl -X POST localhost:8081/_twin/say -d '{"text": "/news 3", "chat_id": 1001}'
```

```bash
curl 'localhost:8081/_twin/sent?chat_id=1001'
```

#### Змінні бота

| Змінна | За замовчуванням | Що робить |
|---|---|---|
| `BOT_TOKEN` | — | токен бота; без нього бот вимкнений |
| `TELEGRAM_WEBHOOK_URL` / `TELEGRAM_WEBHOOK_SECRET` | — | webhook у FastAPI; секрет — 32–256 символів `A-Z a-z 0-9 _ -` |
| `TELEGRAM_API_URL` | api.telegram.org | інший сервер Bot API (двійник, локальний Bot API server) |
| `BOT_ADMIN_IDS` | — | `user_id` Telegram через кому — кому дозволено `/scrape` у боті. Частина адмін-доступу: без `JWT_SECRET` і `ADMIN_PASSWORD_HASH` (крок 5) — помилка при старті, як і не числовий id |

Команди бота: `/news [N]`, `/digest`, `/subscribe <слово>`, `/unsubscribe <слово>`, `/subscriptions`, `/help`;
адміну — `/scrape [snapshot]` (під тим самим лімітом, що `POST /api/scrape*`). Після кожного збору (API, фонова
задача, RSS-джерело) нові новини, у заголовку яких є слово підписки, приходять у чат.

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

**Telegram (урок 48):**

16. `POST /api/telegram/webhook` → `503`, поки бот вимкнений або працює через polling. У режимі webhook (варіант Б)
    запит без правильного заголовка `X-Telegram-Bot-Api-Secret-Token` → `401`, тіло не update → `400`. Справжні
    update надсилає сам Telegram.
17. Підписка й сповіщення. Сповіщення після збору через API надсилає процес uvicorn, тож запусти його з тим самим
    `BOT_TOKEN`, що й бота (крок 9, варіант А). Напиши своєму боту в Telegram `/subscribe Україна`, потім у Swagger
    `DELETE /api/news` і `POST /api/scrape` з `{"source": "snapshot"}` — нові новини зі словом у заголовку прийдуть
    тобі в Telegram. (З двійником, варіант В, — у чат `1001`: `/_twin/sent?chat_id=1001`.)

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

Тестам не потрібні ні Docker, ні мережа, ні ключі: SQLite у пам'яті, fakeredis, локальні фейкові сервери, двійник Telegram і `FakeLLM`.

```bash
pytest
```

Очікуваний результат: `356 passed, 2 deselected`.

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
