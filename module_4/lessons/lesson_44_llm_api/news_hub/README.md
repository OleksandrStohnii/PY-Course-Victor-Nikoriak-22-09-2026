# news_hub — урок 44: аналіз новин через LLM API (крок 7 книги)

> **Додатковий проєкт.** Основа уроку — [`notes_llm`](../notes_llm/README.md): Claude у знайомому API нотаток, сім варіантів промпту й eval зі справжніми відповідями моделі. Довідник по Claude API — [`CLAUDE_API.md`](../CLAUDE_API.md). Сюди — коли нотатки зрозумілі: тут два провайдери, пул моделей, circuit breaker і фонові задачі.

Наскрізний проєкт FastAPI-гілки курсу: парсер новин → перевірені моделі → API → база → кеш → аналіз LLM → безпека →
Telegram-бот → Docker. Кожен урок — рефакторинг проєкту попереднього. Код цієї папки — крок 7 книги
[news_hub](https://nikoriakviktor.github.io/news_hub/) без змін.

**Що додає цей урок.** Мовна модель робить для новини підсумок, тему, тональність і ключові слова. Клієнти Gemini
(основний, пул моделей) і Anthropic — за одним інтерфейсом `LLMClient`; для тестів і запуску без ключа — `FakeLLM`.
Відповідь моделі запитується за JSON Schema і перевіряється Pydantic (`NewsAnalysis`, один повтор); новина в промпті
— лише дані між `<news>` і `</news>`. Circuit breaker у Redis перестає смикати провайдера, що лежить; кеш за хешем
тексту не платить двічі за той самий аналіз. Нові ендпоінти: `POST /api/news/{news_id}/analyze` і фоновий
`/api/analyze/jobs`. Тестів 168 (+2 живі, лише `pytest -m llm`).

| Урок | Крок книги | Що додається |
|---|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/) | 1 | стартовий парсер з анотаціями типів; `NewsItem` на Pydantic |
| [38](../../lesson_38_fastapi_basics/news_hub/) | 2 | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/) | 3 | SQLAlchemy: новини в базі, унікальний `url`, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/) | 4 | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/) | 5 | тести: unit / integration, HTML-фікстури, мок і фейк мережі, httpx, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/) | 6 | Claude Code у проєкті: `CLAUDE.md`, дозволи, hook; друге джерело — RSS «Української правди», написане AI за тестами |
| **44** | **7** | **LLM: підсумок, тема, тональність, ключові слова — Gemini (або Anthropic) за спільним інтерфейсом, перевірка Pydantic, кеш, circuit breaker** ← ти тут |
| [47](../../lesson_47_security_advanced/news_hub/) | 8 | безпека: запис лише адміну з JWT, RSS-джерела за URL без SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/) | 9 | Telegram-бот: `/news`, `/digest`, підписки на слова й сповіщення, webhook у FastAPI |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/) | 10 | Docker: `Dockerfile`, `.dockerignore`, користувач без root, HEALTHCHECK, `/health/ready` |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/) | 11 | Compose: nginx → api → PostgreSQL + Redis, міграції окремим кроком, бот, бекап |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/) | 12 | CI/CD: GitHub Actions — тести, мінімальні версії, PostgreSQL, mypy, образ + smoke |

## Що змінилось порівняно з попереднім уроком

Порівняння з [`lesson_43_ai_dev_tools/news_hub`](../../lesson_43_ai_dev_tools/news_hub/) (`diff -r`, без `README.md`):

| Файл | Що змінилось |
|---|---|
| `news_hub/llm.py` (новий) | протокол `LLMClient`, `LLMReply`, `make_llm` (з `LLM_PROVIDER`); `GeminiClient` (`client.aio`, пул моделей, рішення за кодом помилки), `AnthropicClient`, `FakeLLM`; `CircuitBreaker` у Redis і `GuardedLLM` (`CircuitOpen` → `503`) |
| `news_hub/analysis.py` (новий) | `NewsAnalysis` (Pydantic), `SYSTEM_PROMPT` і `build_prompt` (новина — як дані), `analyze_news` (перевірка + 1 повтор), `AnalysisCache` за хешем тексту + `PROMPT_VERSION` |
| `migrations/versions/0002_llm_analysis.py` (новий), `news_hub/tables.py` | колонки `summary`, `ai_category`, `sentiment`, `keywords`, `analyzed_at` у таблиці `news` (NULL — ще не аналізували) |
| `news_hub/repository.py` | `save_analysis`, `find_unanalyzed`; фільтри й статистика за `ai_category` і `sentiment` |
| `news_hub/jobs.py` | `JobStatus.kind` (`scrape` / `analyze`), лічильники `news_analyzed` / `news_failed`; `run_analyze_job` — по одній новині, кожна комітиться окремо |
| `news_hub/middleware.py` | окремий ліміт для LLM: `ANALYZE_RATE_LIMIT` (ключ `rate:analyze:<адреса>`) |
| `news_hub/api.py` | `POST /api/news/{news_id}/analyze`, `POST /api/analyze/jobs`, `GET /api/analyze/jobs/{job_id}`; фільтри `ai_category` / `sentiment` у `GET /api/news`; обробник `LLMError` → `502`; версія `0.7.0` |
| `tests/unit/test_llm.py`, `test_analysis.py`, `tests/integration/test_analyze_api.py`, `tests/live/` (нові) | клієнти без мережі, промпт і перевірка, API з `FakeLLM`; живі тести з маркером `llm` |
| `pytest.ini` | маркер `llm`, за замовчуванням `-m "not llm"` |
| `requirements.txt` | `google-genai`, `anthropic`; вищі нижні межі `aiohttp` і `httpx` (їх вимагає google-genai) |
| `CLAUDE.md`, `tests/integration/conftest.py`, `test_api.py` | нові модулі в описі для агента; фікстури з `FakeLLM` |

## Карта коду

```
news_hub/
├── news_hub/
│   ├── parser.py, rss.py, snapshot.py, scraper.py   ← джерела новин → list[RawNews]
│   ├── models.py     ← NewsItem (Pydantic), validate_news, is_allowed_host
│   ├── db.py, tables.py, repository.py               ← база; урок 44: колонки аналізу, save_analysis
│   ├── cache.py      ← клієнт Redis, NewsCache (cache-aside з версією)
│   ├── middleware.py ← X-Request-ID / X-Process-Time, rate limit (scrape і analyze) → 429, інвалідація кешу
│   ├── jobs.py       ← фоновий збір; урок 44: пакетний аналіз LLM
│   ├── llm.py        ← урок 44: LLMClient — GeminiClient (пул моделей), AnthropicClient, FakeLLM; CircuitBreaker у Redis
│   ├── analysis.py   ← урок 44: NewsAnalysis, промпт, analyze_news (перевірка + 1 повтор), кеш за хешем тексту
│   └── api.py        ← FastAPI: /api/news (+ CRUD, кеш), /stats, /api/scrape, /api/scrape/jobs,
│                       урок 44: POST /api/news/{id}/analyze, /api/analyze/jobs
├── data/rbc_news_snapshot.json   ← 168 новин
├── migrations/       ← Alembic (0001: таблиця news; 0002: колонки аналізу LLM)
├── alembic.ini, docker-compose.yml, pytest.ini, .coveragerc
├── postman/news_hub.postman_collection.json   ← 16 запитів з перевірками
├── CLAUDE.md, .claude/   ← інструкції й дозволи для AI-агента (урок 43)
└── tests/
    ├── unit/         ← … + test_llm.py, test_analysis.py
    ├── integration/  ← … + test_analyze_api.py (аналіз через API з FakeLLM)
    └── live/         ← урок 44: справжні виклики моделі — лише pytest -m llm (потрібен ключ і мережа)
```

## Книга

Крок книги: [Крок 7. Аналіз новин через LLM API](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/) — розбір кожної зміни з «було → стало».

- [Один інтерфейс LLMClient](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/llm_client/)
- [Асинхронний клієнт і пул моделей](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/gemini_pool/)
- [JSON за схемою + Pydantic](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/json_schema/)
- [Промпт: інструкція окремо, новина — як дані](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/prompt_injection/)
- [Circuit breaker: атомарний і окремо від провайдера](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/circuit_breaker/)
- [База, кеш і вартість](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/db_cache_cost/)
- [Нові ендпоінти й тести](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/endpoints_and_tests/)
- [Контрольна точка: крок 7](https://nikoriakviktor.github.io/news_hub/tutorials/07_llm_api/checkpoint/)

Теорія до уроку:

- [Частина IX. Інтеграції: AI, LLM, Telegram — огляд](https://nikoriakviktor.github.io/news_hub/09_integrations/)
- [LLM API: повідомлення, системна інструкція, схема відповіді](https://nikoriakviktor.github.io/news_hub/09_integrations/llm_api/)
- [Надійність LLM: тайм-аути, повтори, breaker, кеш, ін'єкції, тести](https://nikoriakviktor.github.io/news_hub/09_integrations/llm_reliability/)
- [Підміни: dummy, stub, mock, spy, fake (FakeLLM)](https://nikoriakviktor.github.io/news_hub/07_testing/test_doubles/)
- [Довідник: змінні середовища](https://nikoriakviktor.github.io/news_hub/reference/env_vars/)

Сторінка уроку в книзі курсу: [Урок 44](../../../../docs/modules/m4/lesson_44.md).

## Запуск крок за кроком

### 1. Папка проєкту

Усі команди нижче — з папки `news_hub/` цього уроку (поруч із `alembic.ini` і `requirements.txt`). З кореня репозиторію курсу:

```bash
cd module_4/lessons/lesson_44_llm_api/news_hub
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

### 5. Мовна модель (LLM)

Ключ — лише змінна середовища, ніколи не в коді й не в git. Без ключа працює все, крім аналізу
(`POST /api/news/{news_id}/analyze` → `503`).

**Без ключа й мережі — фейкова модель** (детермінована відповідь, для знайомства з ендпоінтами):

Windows PowerShell:

```powershell
$env:LLM_PROVIDER = "fake"
```

Linux / macOS:

```bash
export LLM_PROVIDER=fake
```

**Gemini** (безкоштовний ключ: [aistudio.google.com](https://aistudio.google.com) → Get API key). Встав свій ключ
замість `твій-ключ`; `LLM_PROVIDER` за замовчуванням — `gemini`, тож якщо раніше ставив `fake`, прибери його:

Windows PowerShell:

```powershell
$env:GEMINI_API_KEY = "твій-ключ"
```

```powershell
Remove-Item Env:LLM_PROVIDER -ErrorAction SilentlyContinue
```

Linux / macOS:

```bash
export GEMINI_API_KEY=твій-ключ
```

```bash
unset LLM_PROVIDER
```

**Anthropic замість Gemini:** `LLM_PROVIDER=anthropic`, `ANTHROPIC_API_KEY` і `ANTHROPIC_MODEL` (назва моделі —
обов'язкова). Задаються так само, як змінні вище.

| Змінна | За замовчуванням | Що робить |
|---|---|---|
| `LLM_PROVIDER` | `gemini` | `gemini`, `anthropic` або `fake` |
| `GEMINI_API_KEY` | — | ключ Gemini |
| `GEMINI_MODELS` | `gemini-2.5-flash,…` | пул моделей через кому — перша, що відповіла |
| `ANTHROPIC_API_KEY` / `ANTHROPIC_MODEL` | — | ключ і модель Anthropic |
| `LLM_TIMEOUT` / `LLM_MAX_TOKENS` | `30` / `2048` | секунд на запит / стеля відповіді |
| `ANALYZE_RATE_LIMIT` | `10` | запитів до LLM за хвилину з однієї адреси |

### 6. Міграції

Створює або оновлює таблиці в базі з `DATABASE_URL` (або у `news_hub.db`):

```bash
alembic upgrade head
```

### 7. Сервер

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
10. `POST /api/news/{news_id}/analyze` з `news_id=1` → підсумок, тема (`category`), тональність (`sentiment`),
    ключові слова, `"source": "llm"`. Вдруге → `"source": "db"`: аналіз уже в базі, модель не викликається
    (`cache` — коли той самий текст уже аналізували для іншої новини). Без ключа й без `LLM_PROVIDER=fake` → `503`.
11. `POST /api/analyze/jobs` з `{"limit": 20}` → `202` і `job_id`; `GET /api/analyze/jobs/{job_id}` — скільки
    проаналізовано (`news_analyzed`) і скільки ні (`news_failed`).
12. `GET /api/news/stats` — нові розділи `ai_category` і `sentiment`; `GET /api/news` з `sentiment=негативна`.

### Postman

Postman → **Import** → файл `postman/news_hub.postman_collection.json` → **Run collection**. 16 запитів по черзі
збирають знімок, читають з кешу, перевіряють помилки, проходять CRUD і фоновий збір; у кожного — тести відповіді.
Останній запит (`13. очистити`) видаляє всі новини.

Без Postman — той самий прогін у терміналі (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json
```

## Тести

Тестам не потрібні ні Docker, ні мережа, ні ключі: SQLite у пам'яті, fakeredis, локальні фейкові сервери і `FakeLLM` замість моделі.

```bash
pytest
```

Очікуваний результат: `168 passed, 2 deselected`.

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

Живі тести — справжні виклики моделі, витрачають квоту; без ключа пропускаються:

```bash
pytest -m llm
```
