# news_hub — урок 43: AI-асистент у проєкті (крок 6 книги)

> **Додатковий проєкт.** Основа уроку — [`notes_ai`](../notes_ai/README.md): той самий підхід (`CLAUDE.md`, дозволи, hook, специфікація → агент → рецензія) на простому API нотаток, зі справжніми прогонами Claude Code. Сюди — коли нотатки зрозумілі.

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM → безпека →
Telegram-бот → Docker. Кожен урок — рефакторинг проєкту попереднього. Код цієї папки — крок 6 книги
[news_hub](https://nikoriakviktor.github.io/news_hub/) без змін. Друга частина уроку — проєкт [`depression_dashboard`](../depression_dashboard/).

**Що додає цей урок.** У проєкт приходить AI-агент Claude Code. `CLAUDE.md` пояснює йому команди, структуру й правила,
яких не видно з коду; `.claude/settings.json` дозволяє, питає або забороняє дії; hook запускає `pytest -m unit` після
кожної правки `.py`. Друге джерело новин — RSS «Української правди» (`news_hub/rss.py`) — агент написав за
специфікацією-тестами `tests/unit/test_pravda.py`, а рецензія його коду знайшла помилку, яку специфікація не ловила
(`tests/unit/test_pravda_review.py`). Тестів 107.

| Урок | Крок книги | Що додається |
|---|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/) | 1 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/) | 2 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/) | 3 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/) | 4 | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/) | 5 | тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття |
| **43** | **6** | **Claude Code у проєкті: `CLAUDE.md`, дозволи, hook; друге джерело — RSS «Української правди», написане AI за тестами** ← ти тут |
| [44](../../lesson_44_llm_api/news_hub/) | 7 | LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic) за спільним інтерфейсом, перевірка Pydantic, кеш, circuit breaker |
| [47](../../lesson_47_security_advanced/news_hub/) | 8 | безпека: запис лише адміну з JWT, RSS-джерела за URL без SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/) | 9 | Telegram-бот: `/news`, `/digest`, підписки на слова й сповіщення, webhook у FastAPI |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/) | 10 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/) | 11 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим кроком, бот, бекап |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/) | 12 | CI/CD: GitHub Actions — тести, мінімальні версії, PostgreSQL, mypy, образ + smoke |

## Що змінилось порівняно з попереднім уроком

Порівняння з [`lesson_42_api_testing/news_hub`](../../lesson_42_api_testing/news_hub/) (`diff -r`, без `README.md`):

| Файл | Що змінилось |
|---|---|
| `CLAUDE.md` (новий) | інструкції для агента: команди (`pytest -m unit`, `mypy --strict`), структура, правила проєкту (домени — лише точний збіг або піддомен; тести не ходять у мережу; не змінювати тести, щоб вони пройшли; секрети — лише з env) |
| `.claude/settings.json` (новий) | дозволи: `allow` — pytest, mypy, `git diff/status`; `ask` — правка `tests/`; `deny` — читання `.env`, `pip install`, `git push`, `alembic downgrade`, WebFetch; hook `PostToolUse` |
| `.claude/hooks/unit_tests.py` (новий) | після кожної зміни `.py` — `pytest -m unit` у теці проєкту (`$CLAUDE_PROJECT_DIR`); впав → код виходу 2, агент бачить хвіст stdout **і** stderr pytest (помилка імпорту в `conftest.py` йде саме в stderr) і мусить виправити |
| `tests/integration/test_agent_setup.py` (новий) | hook запускається так, як його запускає Claude Code: зелений, червоний, помилка імпорту |
| `.claude/skills/add-news-source/SKILL.md` (новий) | skill `/add-news-source` — порядок роботи з новим джерелом |
| `news_hub/rss.py` (новий) | `parse_pravda_rss`: RSS 2.0 «Української правди» → `list[RawNews]`, час у Києві (`ZoneInfo("Europe/Kyiv")`), лише stdlib |
| `news_hub/models.py` | `ALLOWED_DOMAINS` і `is_allowed_host` (rbc.ua, pravda.com.ua, epravda.com.ua); новини правди — `lang = "uk"`; категорія з першого сегмента шляху (виправлення з рецензії: агент брав другий і отримував «2026»); валідатор `only_allowed` замість `only_rbc` |
| `news_hub/api.py` | версія `0.6.0`; в описах `POST /api/news` — три дозволені домени. `POST /api/scrape` і далі приймає лише сторінки rbc.ua (`is_rbc_host`) |
| `tests/fixtures/pravda_rss.xml`, `tests/unit/test_pravda.py`, `tests/unit/test_pravda_review.py` (нові) | навчальний знімок RSS, 18 тестів-специфікацій для агента, 3 тести рецензента |
| `requirements.txt` | `tzdata` — база часових поясів для Windows |

Нових ендпоінтів немає: RSS-парсер підключиться до API в уроці 47 (`/api/sources`).

## Карта коду

```
news_hub/
├── news_hub/
│   ├── parser.py     ← parse_rbc_news + типи: HTML → list[RawNews]
│   ├── rss.py        ← урок 43: parse_pravda_rss — RSS «Української правди» → list[RawNews] (написав Claude Code)
│   ├── models.py     ← NewsItem (Pydantic), validate_news, is_allowed_host (rbc.ua, pravda.com.ua, epravda.com.ua)
│   ├── snapshot.py   ← знімок стрічки: data/rbc_news_snapshot.json → list[RawNews]
│   ├── scraper.py    ← сторінки rbc.ua через aiohttp — разом (gather) або по черзі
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
├── CLAUDE.md         ← урок 43: інструкції для AI-агента
├── .claude/          ← урок 43: settings.json (дозволи, hook), hooks/unit_tests.py, skills/add-news-source/
├── pytest.ini        ← маркери unit / integration, asyncio
├── .coveragerc       ← покриття гілок
└── tests/
    ├── conftest.py, factories.py
    ├── fixtures/     ← сторінки rbc.ua, демо-розмітка, pravda_rss.xml (навчальний знімок RSS)
    ├── unit/         ← парсер, модель, конвеєр, скрапер; test_pravda.py — специфікація для AI,
    │                   test_pravda_review.py — що знайшла рецензія його коду
    └── integration/  ← API, CRUD, Redis, get_db, скрапер проти локального aiohttp-сервера
```

## Книга

Крок книги: [Крок 6. AI-інструменти розробника](https://nikoriakviktor.github.io/news_hub/tutorials/06_ai_dev_tools/) — розбір кожної зміни з «було → стало».

- [Проєкт, у якому AI може працювати](https://nikoriakviktor.github.io/news_hub/tutorials/06_ai_dev_tools/ai_ready_project/)
- [Експеримент: одне завдання — два запити](https://nikoriakviktor.github.io/news_hub/tutorials/06_ai_dev_tools/two_prompts/)
- [Рецензія AI-коду тестами](https://nikoriakviktor.github.io/news_hub/tutorials/06_ai_dev_tools/review_with_tests/)
- [Контрольна точка: крок 6](https://nikoriakviktor.github.io/news_hub/tutorials/06_ai_dev_tools/checkpoint/)

Теорія до уроку:

- [Частина IX. Інтеграції: AI, LLM, Telegram — огляд](https://nikoriakviktor.github.io/news_hub/09_integrations/)
- [AI-агент у проєкті: CLAUDE.md, дозволи, hooks, skills, MCP](https://nikoriakviktor.github.io/news_hub/09_integrations/ai_dev_tools/)
- [Довідник: Claude Code](https://nikoriakviktor.github.io/news_hub/reference/claude_code/)
- [Якість тестів: покриття, мутації, рецензія AI-коду](https://nikoriakviktor.github.io/news_hub/07_testing/quality/)
- [Лаба 1. Нове джерело: Atom-стрічка](https://nikoriakviktor.github.io/news_hub/labs/lab_01_new_source/)

Сторінка уроку в книзі курсу: [Урок 43](../../../../docs/modules/m4/lesson_43.md).

## Запуск крок за кроком

### 1. Папка проєкту

Усі команди нижче — з папки `news_hub/` цього уроку (поруч із `alembic.ini` і `requirements.txt`). З кореня репозиторію курсу:

```bash
cd module_4/lessons/lesson_43_ai_dev_tools/news_hub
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
   → `201` і `id` нової новини; той самий запит удруге → `409`; адреса не з rbc.ua, pravda.com.ua чи epravda.com.ua → `422`.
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

### RSS-парсер без сервера

`parse_pravda_rss` ще не має ендпоінта — спробуй його на навчальному знімку. З активованим venv у папці `news_hub/`
запусти `python` і встав:

```python
from pathlib import Path
from news_hub.rss import parse_pravda_rss
from news_hub.models import validate_news

raw = parse_pravda_rss(Path("tests/fixtures/pravda_rss.xml").read_text(encoding="utf-8"))
valid, rejected = validate_news(raw)
print(len(raw), len(valid), len(rejected))   # 4 3 1
print(valid[0])
```

### Claude Code у цій папці

Відкрий термінал у `news_hub/` і запусти `claude` — він прочитає `CLAUDE.md` і `.claude/settings.json` цієї папки.
Попроси, наприклад, «додай джерело за /add-news-source» і подивись, як hook запускає `pytest -m unit` після кожної
правки. Як встановити Claude Code — [довідник у книзі](https://nikoriakviktor.github.io/news_hub/reference/claude_code/).

## Тести

Тестам не потрібні ні Docker, ні мережа, ні ключі: SQLite у пам'яті, fakeredis, локальні фейкові сервери.

```bash
pytest
```

Очікуваний результат: `107 passed`.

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
