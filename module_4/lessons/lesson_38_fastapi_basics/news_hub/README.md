# news_hub — урок 38: перший API на FastAPI

`news_hub` — новинний агрегатор, наскрізний проєкт FastAPI-гілки курсу. Кожен урок бере проєкт попереднього і додає один шар. У цій версії перевірені новини з уроку 37 стають **HTTP API**: їх можна зібрати, прочитати з фільтрами, порахувати й видалити через `/docs`, Postman або будь-який HTTP-клієнт.

Код цієї папки збігається з кроком 2 книги [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/).

| Урок | Версія `news_hub` |
|---|---|
| [37](../../lesson_37_typing_pydantic/news_hub/README.md) | типізований парсер, `NewsItem` на Pydantic |
| **38** | **FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman** ← ти тут |
| [39](../../lesson_39_fastapi_sqlalchemy/news_hub/README.md) | SQLAlchemy: новини в базі, повний CRUD, Alembic |
| [40](../../lesson_40_middleware_redis/news_hub/README.md) | middleware, кеш і rate limit на Redis, фоновий збір |
| [42](../../lesson_42_api_testing/news_hub/README.md) | тести: unit / integration, фікстури, моки, покриття |
| [43](../../lesson_43_ai_dev_tools/news_hub/README.md) | Claude Code у проєкті, друге джерело — RSS |
| [44](../../lesson_44_llm_api/news_hub/README.md) | LLM: підсумок, тема, тональність |
| [47](../../lesson_47_security_advanced/news_hub/README.md) | безпека: JWT для адміна, захист від SSRF, підписані webhook |
| [48](../../lesson_48_telegram_bot/news_hub/README.md) | Telegram-бот |
| [49](../../../../module_5/lessons/lesson_49_docker/news_hub/README.md) | Docker-образ |
| [50](../../../../module_5/lessons/lesson_50_compose_deploy/news_hub/README.md) | Compose: nginx, PostgreSQL, Redis, міграції |
| [51](../../../../module_5/lessons/lesson_51_ci_cd/news_hub/README.md) | CI/CD на GitHub Actions |

## Що додає ця версія

- **FastAPI-застосунок** `news_hub/api.py`: 6 ендпоінтів, відповідь — та сама модель `NewsItem` з уроку 37.
- **`POST /api/scrape`** — збір новин: з сайту (`"source": "live"`, сторінки одночасно або по черзі) або зі знімка (`"source": "snapshot"`, мережа не потрібна). Чужі сайти в `pages` → `422`.
- **`NewsStore`** — сховище в пам'яті процесу. Ендпоінти отримують його через `Depends`, а створює його `lifespan`. Після перезапуску сервера сховище порожнє — це виправить урок 39.
- **Скрапер на `aiohttp`** — `scrape_all_async` (усі сторінки разом, `asyncio.gather`) і `scrape_sequential` (по черзі). У звіті — час кожної сторінки.
- **Опис API** — кожен ендпоінт має `summary` і `description`, тож `/docs` пояснює, що робить запит, які параметри приймає й які помилки повертає.
- **Postman-колекція** — 7 запитів з автоматичними перевірками.

## Що змінилось порівняно з попереднім уроком

Порівняння з [`news_hub` уроку 37](../../lesson_37_typing_pydantic/news_hub/README.md) (`parser.py` і `snapshot.py` не змінились; у `models.py` полям `NewsItem` додано лише `description` і приклади для `/docs`):

| Файл | Зміна |
|---|---|
| `news_hub/api.py` | **новий**: FastAPI-застосунок, `lifespan`, залежності `get_store` / `get_scrapers`, 6 ендпоінтів |
| `news_hub/schemas.py` | **новий**: моделі запитів і відповідей — `NewsQuery`, `ScrapeRequest`, `HealthStatus`, `NewsCount`, `Stats`, `ScrapeReport`, `DeleteResult` |
| `news_hub/store.py` | **новий**: `NewsStore` — `add_many`, `find`, `count`, `stats`, `clear`; новина з тим самим `url` не дублюється |
| `news_hub/scraper.py` | **новий**: завантаження сторінок rbc.ua через `aiohttp`, `PageResult`, `ScrapeOutcome` |
| `news_hub/DOCS/api_docs.py` | **новий**: тексти документації API для `/docs` |
| `postman/news_hub.postman_collection.json` | **новий**: 7 запитів з перевірками |
| `tests/test_api.py` | **новий**: 11 тестів API через `TestClient` (разом 23) |
| `requirements.txt` | + `fastapi`, `uvicorn[standard]`, `aiohttp`, `httpx`, `httpx2` |

## Карта коду

| Файл | Роль |
|---|---|
| `news_hub/parser.py` | `RawNews` і `parse_rbc_news`: HTML стрічки → `list[RawNews]` |
| `news_hub/models.py` | `NewsItem`, `validate_news` — перевірка новин (з уроку 37) |
| `news_hub/snapshot.py` | `load_snapshot()`: знімок стрічки → `list[RawNews]` |
| `news_hub/scraper.py` | Сторінки rbc.ua через `aiohttp`: разом або по черзі, звіт по кожній сторінці |
| `news_hub/store.py` | `NewsStore` — новини в пам'яті процесу |
| `news_hub/schemas.py` | Моделі запитів і відповідей: у кожного ендпоінта модель на вході й на виході |
| `news_hub/api.py` | FastAPI: `/health`, `/api/news`, `/api/news/count`, `/api/news/stats`, `POST /api/scrape`, `DELETE /api/news` |
| `news_hub/DOCS/api_docs.py` | Тексти для `/docs`: опис API, теги, опис кожного ендпоінта |
| `data/rbc_news_snapshot.json` | Знімок стрічки — 168 новин |
| `postman/news_hub.postman_collection.json` | Колекція Postman: 7 запитів з перевірками |
| `examples/` | `before_dict.py` / `after_typed.py` — що бачить `mypy` (з уроку 37) |
| `tests/` | `test_models.py`, `test_parser.py`, `test_api.py` |
| `requirements.txt`, `pytest.ini` | Залежності й налаштування pytest |

## Структура модулів

### Дерево проєкту

```text
news_hub/                         ← корінь проєкту: тут запускаєш uvicorn, pytest, mypy
├── README.md                     цей файл
├── requirements.txt              fastapi, uvicorn, pydantic, aiohttp, beautifulsoup4, httpx, pytest, mypy
├── pytest.ini                    налаштування pytest
├── data/
│   └── rbc_news_snapshot.json    знімок стрічки rbc.ua: 168 новин
├── news_hub/                     ← Python-пакет: імпорт news_hub.api, news_hub.models, …
│   ├── __init__.py               порожній: робить папку пакетом
│   ├── api.py                    HTTP: app, lifespan, залежності, 6 ендпоінтів
│   ├── schemas.py                HTTP: моделі запитів і відповідей
│   ├── DOCS/
│   │   ├── __init__.py
│   │   └── api_docs.py           HTTP: тексти для /docs
│   ├── models.py                 дані: NewsItem, Rejected, validate_news
│   ├── store.py                  дані: NewsStore — сховище в пам'яті
│   ├── scraper.py                джерело: сторінки rbc.ua через aiohttp
│   ├── snapshot.py               джерело: знімок з data/
│   └── parser.py                 джерело: HTML → RawNews
├── tests/                        23 тести, без мережі й без uvicorn
│   ├── test_api.py              11 · TestClient, підміна скрапера
│   ├── test_models.py           10 · NewsItem, validate_news, знімок
│   └── test_parser.py            2 · parse_rbc_news
├── postman/
│   └── news_hub.postman_collection.json   7 запитів з перевірками
└── examples/
    ├── before_dict.py            урок 37: словник — mypy не бачить помилок
    └── after_typed.py            урок 37: TypedDict і NewsItem — бачить
```

### Хто кого імпортує

Стрілка `A --> B` означає «A імпортує B». Усі стрілки йдуть вниз: нижній модуль ніколи не імпортує верхній, тому кожен шар можна тестувати й замінювати окремо.

```mermaid
flowchart TB
    uv(["uvicorn news_hub.api:app"]) --> api

    subgraph L1["HTTP"]
        api["api.py"]
    end
    subgraph L2["Контракт HTTP і сховище"]
        docs["DOCS/api_docs.py"]
        schemas["schemas.py"]
        store["store.py"]
    end
    subgraph L3["Дані й джерела"]
        models["models.py"]
        snapshot["snapshot.py"]
        scraper["scraper.py"]
    end
    subgraph L4["Сирі дані"]
        parser["parser.py"]
    end

    api --> docs
    api --> schemas
    api --> store
    api --> models
    api --> snapshot
    api --> scraper
    schemas --> scraper
    store --> models
    models --> parser
    snapshot --> parser
    scraper --> parser
```

### Що в кожному модулі

| Модуль | Шар | Що всередині | Імпортує (з проєкту) | Його імпортують | Бібліотеки |
|---|---|---|---|---|---|
| `api.py` | HTTP | `app`, `lifespan`, `get_store`, `get_scrapers`, `StoreDep`, `ScrapersDep`; ендпоінти `health`, `list_news`, `news_count`, `news_stats`, `scrape`, `delete_all_news` | `DOCS.api_docs`, `schemas`, `models`, `store`, `scraper`, `snapshot` | — (запускає uvicorn) | `fastapi` |
| `schemas.py` | HTTP | `HealthStatus`, `NewsQuery`, `NewsCount`, `Stats`, `ScrapeRequest` (+ валідатор `only_rbc`), `ScrapeReport`, `DeleteResult` | `scraper` (`PageResult`) | `api` | `pydantic` |
| `DOCS/api_docs.py` | HTTP | `API_DESCRIPTION`, `OPENAPI_TAGS`, `HEALTH_DOC`, `LIST_NEWS_DOC`, `NEWS_COUNT_DOC`, `NEWS_STATS_DOC`, `SCRAPE_DOC`, `DELETE_ALL_NEWS_DOC` | — | `api` | — |
| `store.py` | дані | `NewsStore`: `add_many`, `find`, `count`, `stats`, `clear`; `STATS_FIELDS` | `models` | `api` | `collections` |
| `models.py` | дані | `NewsItem` (+ `derive_from_url`, `only_rbc`, `from_raw`), `Rejected`, `validate_news`, `CATEGORIES`, `LANGS` | `parser` (`RawNews`) | `api`, `store` | `pydantic`, `urllib.parse` |
| `scraper.py` | джерело | `PageResult`, `ScrapeOutcome`, `fetch_one`, `_outcome`, `scrape_all_async`, `scrape_sequential`, `HEADERS`, `PAGES`, `PAGE_TIMEOUT` | `parser` | `api`, `schemas` | `aiohttp`, `asyncio`, `pydantic` |
| `snapshot.py` | джерело | `load_snapshot`, `SNAPSHOT` | `parser` (`RawNews`) | `api` | `json`, `pydantic` |
| `parser.py` | сирі дані | `RawNews`, `parse_rbc_news`, `_parse_containers`, `_parse_links`, `_classes`, `_find_tag`, `_absolute`, `BASE_URL`, `ITEM_SELECTORS`, `MIN_TITLE_LENGTH` | — | `models`, `scraper`, `snapshot` | `bs4`, `typing_extensions` |

Кожна функція й клас у модулях має docstring з описом аргументів і результату, а в `parser.py`, `models.py` і `store.py` є приклади, які перевіряє `doctest`.

## Архітектура

### Ідея: один напрямок залежностей

Проєкт складається з чотирьох шарів. Кожен знає лише про шари під собою, а не про ті, що над ним:

1. **HTTP** — `api.py`, `schemas.py` і `DOCS/api_docs.py`. Тільки тут є FastAPI: маршрути, моделі запитів і відповідей, коди відповідей, Swagger.
2. **Сховище** — `store.py`. Зберігає перевірені новини, шукає їх і рахує. Про HTTP нічого не знає.
3. **Збір даних** — `scraper.py` (сайт), `snapshot.py` (файл), `parser.py` (HTML → рядки). Дістають *сирі* новини.
4. **Модель** — `models.py`. `NewsItem` вирішує, яка новина правильна. Це центр проєкту: на нього спираються всі інші шари.

Що з цього випливає:

- `NewsItem` не імпортує ні FastAPI, ні `aiohttp`. Ту саму модель без змін використовують тести, база (урок 39) і LLM (урок 44).
- `NewsStore` не знає, звідки прийшов запит. У уроці 39 його замінить клас на SQLAlchemy з тими самими методами, а ендпоінти не зміняться.
- Скрапер не знає про сховище: він лише повертає `ScrapeOutcome`. Що з цим робити, вирішує ендпоінт.

### Схема

```mermaid
flowchart TB
    client["Клієнт<br/>Swagger /docs · Postman · curl · TestClient"]

    subgraph http["Шар HTTP: news_hub/api.py"]
        direction TB
        app["app = FastAPI(lifespan=lifespan)"]
        endpoints["Ендпоінти<br/>GET /health<br/>GET /api/news · /count · /stats<br/>POST /api/scrape<br/>DELETE /api/news"]
        deps["Залежності<br/>get_store → StoreDep<br/>get_scrapers"]
    end

    schemas["schemas.py: моделі запиту й відповіді<br/>NewsQuery · ScrapeRequest<br/>HealthStatus · NewsCount · Stats · ScrapeReport · DeleteResult"]
    docs["DOCS/api_docs.py<br/>API_DESCRIPTION · OPENAPI_TAGS<br/>*_DOC для кожного ендпоінта"]

    subgraph storage["Сховище: news_hub/store.py"]
        store["NewsStore<br/>dict: url → NewsItem<br/>add_many · find · count · stats · clear"]
    end

    subgraph sources["Збір даних"]
        scraper["scraper.py<br/>scrape_all_async · scrape_sequential<br/>aiohttp → PageResult, ScrapeOutcome"]
        snapshot["snapshot.py<br/>load_snapshot()"]
        parser["parser.py<br/>parse_rbc_news: HTML → list[RawNews]"]
    end

    subgraph domain["Модель: news_hub/models.py"]
        model["NewsItem · validate_news<br/>RawNews → перевірені + відхилені"]
    end

    site[("www.rbc.ua")]
    file[("data/rbc_news_snapshot.json")]

    client -- "HTTP-запит / JSON" --> app
    app --> endpoints
    docs -. "тексти для /docs" .-> app
    endpoints --> schemas
    endpoints -- "Depends" --> deps
    deps -- "request.app.state.store" --> store
    deps -- "словник режимів" --> scraper
    endpoints -- "source = snapshot" --> snapshot
    endpoints -- "validate_news" --> model
    scraper --> parser
    scraper -- "GET сторінок" --> site
    snapshot --> file
    store -- "зберігає" --> model
    parser -. "RawNews" .-> model
```

Суцільні стрілки — «викликає / імпортує», пунктирні — «дає дані або тексти». Усі стрілки йдуть зверху вниз: нижній шар ніколи не імпортує верхній.

### Шлях даних: від HTML до JSON

Новина по дорозі змінює тип. Кожен тип показує, наскільки даним можна довіряти:

| Етап | Тип | Що гарантує |
|---|---|---|
| Сторінка rbc.ua або файл знімка | `str` (HTML) / JSON | нічого |
| `parse_rbc_news`, `load_snapshot` | `list[RawNews]` (`TypedDict`) | є ключі `title`, `url`, `category`, `description`, `datetime`; значення — будь-які рядки |
| `validate_news` | `list[NewsItem]` + `list[Rejected]` | заголовок 10–300 символів, `url` — адреса rbc.ua, `lang` — `uk`/`ru`; поганий рядок не губиться, а потрапляє в `rejected` з причиною |
| `NewsStore` | `dict[str, NewsItem]` | кожен `url` лише один раз |
| Відповідь API | JSON за `response_model` | FastAPI серіалізує саме ті поля, що описані в `NewsItem` і моделях `schemas.py` |

Головне правило: у сховище потрапляє тільки `NewsItem`. Тому `find`, `stats` і ендпоінти читання вже не перевіряють дані: їх перевірили один раз, на вході.

### Звідки ендпоінт бере сховище: `lifespan` і `Depends`

Ендпоінт не створює `NewsStore` сам і не імпортує глобальну змінну. Він *просить* сховище в параметрі, а FastAPI його підставляє:

1. **`lifespan`** працює один раз за життя сервера. До першого запиту створює `app.state.store = NewsStore()`. Після `Ctrl+C` очищає його.
2. **`get_store(request)`** — залежність: дістає сховище з `request.app.state`.
3. **`StoreDep = Annotated[NewsStore, Depends(get_store)]`** — скорочення. Параметр `store: StoreDep` у ендпоінті означає «викличи `get_store` і передай результат».
4. **`get_scrapers()`** так само віддає словник `{"async": scrape_all_async, "sequential": scrape_sequential}`.

Навіщо так складно, якщо можна імпортувати функції напряму? Через **підміну**. Тест робить `app.dependency_overrides[get_scrapers] = ...` і віддає ендпоінту фальшивий скрапер. Тест іде без мережі, а код ендпоінта той самий. Так само в уроці 39 `get_store` почне віддавати сесію бази, а ендпоінти цього не помітять.

```mermaid
sequenceDiagram
    autonumber
    participant U as uvicorn
    participant L as lifespan
    participant F as FastAPI
    participant D as get_store
    participant E as list_news
    participant S as NewsStore

    U->>L: старт сервера
    L->>S: NewsStore()
    L-->>F: app.state.store готове, yield
    Note over U,S: сервер приймає запити
    U->>F: GET /api/news?lang=uk&limit=5
    F->>F: параметри URL → NewsQuery: skip ≥ 0, 1 ≤ limit ≤ 1000, lang ∈ {uk, ru}
    F->>D: Depends(get_store)
    D-->>F: request.app.state.store
    F->>E: list_news(store, query=NewsQuery(limit=5, lang="uk"))
    E->>S: find(skip, limit, category, source, lang)
    S-->>E: list[NewsItem]
    E-->>F: list[NewsItem]
    F-->>U: 200 JSON за response_model
    U->>L: Ctrl+C
    L->>S: clear()
```

### `POST /api/scrape` крок за кроком

Найскладніший ендпоінт: він зводить разом усі шари.

```mermaid
sequenceDiagram
    autonumber
    actor C as Клієнт
    participant F as FastAPI
    participant E as scrape()
    participant Sn as load_snapshot
    participant Sc as scraper
    participant P as parse_rbc_news
    participant M as validate_news
    participant S as NewsStore

    C->>F: POST /api/scrape {"source": "...", "mode": "...", "pages": [...]}
    F->>F: тіло → ScrapeRequest: Literal для source/mode, HttpUrl, ≤ 20 сторінок, лише rbc.ua
    alt тіло не пройшло перевірку
        F-->>C: 422 {"detail": [...]}
    end
    F->>E: scrape(request, store, scrapers)
    alt source = snapshot
        E->>Sn: load_snapshot()
        Sn-->>E: list[RawNews], 168 шт.
    else source = live
        E->>Sc: scrapers[mode](pages)
        loop кожна сторінка: разом (gather) або по черзі
            Sc->>Sc: aiohttp GET, тайм-аут 15 с
            Sc->>P: HTML
            P-->>Sc: list[RawNews]
        end
        Sc-->>E: ScrapeOutcome: pages, news без дублікатів, total_time
    end
    E->>M: validate_news(news)
    M-->>E: valid: list[NewsItem], rejected: list[Rejected]
    E->>S: add_many(valid)
    S-->>E: скільки нових збережено
    E-->>C: 200 ScrapeReport: found / valid / saved / total, pages[], rejected[:5]
```

Зверни увагу на три різні види «невдачі»:

- **Поганий запит** (чужий сайт у `pages`, `mode="fast"`) — `422`. Ендпоінт навіть не викликається.
- **Сторінка не завантажилась** (тайм-аут, 500 у rbc.ua) — це не помилка запиту. Відповідь `200`, а помилка лежить у `pages[i].error`. Решта сторінок збереглась.
- **Новина не пройшла перевірку** — теж `200`. Новина потрапляє в `rejected` з причиною, у сховище вона не йде.

### Моделі ендпоінтів

У кожного ендпоінта є модель на вході (параметри URL або тіло) і модель на виході (`response_model`). Усі вони лежать у `news_hub/schemas.py`. Модель новини `NewsItem` лежить у `models.py`.

| Ендпоінт | Вхід | Вихід | Приклад відповіді |
|---|---|---|---|
| `GET /health` | — | `HealthStatus` | `{"status": "ok"}` |
| `GET /api/news` | `NewsQuery`: `skip`, `limit`, `category`, `source`, `lang` | `list[NewsItem]` | `[{"title": "…", "url": "…", "source": "rbc.ua", "lang": "uk", "category": "Новини", "published_time": "14:35:00"}]` |
| `GET /api/news/count` | — | `NewsCount` | `{"count": 168}` |
| `GET /api/news/stats` | — | `Stats` | `{"total": 168, "category": {…}, "lang": {…}, "source": {…}}` |
| `POST /api/scrape` | `ScrapeRequest`: `source`, `mode`, `pages` | `ScrapeReport` (у ньому `list[PageResult]`) | `{"news_found": 168, "news_valid": 168, "news_saved": 168, …}` |
| `DELETE /api/news` | — | `DeleteResult` | `{"deleted": 168}` |

Навіщо модель навіть для `{"count": 168}`:

- **Вхід перевіряє FastAPI.** Запит не пройшов модель → `422`, а функція ендпоінта навіть не викликається. Параметри `GET /api/news` зібрані в одну модель `NewsQuery` (`Annotated[NewsQuery, Query()]`), тож вони описані й перевіряються в одному місці. `extra="forbid"`: `?lnag=uk` → `422`, а не тихо вимкнений фільтр.
- **Вихід теж іде через модель.** Клієнт отримує рівно ті поля, що описані, і тих типів, що обіцяні.
- **Модель — це документація.** Docstring класу стає описом схеми в `/docs`, `Field(description=...)` — описом поля, `examples` — прикладом. Схеми видно внизу Swagger, у розділі **Schemas**.

### Де перевіряються дані

| Що | Де | Чим | Наслідок помилки |
|---|---|---|---|
| Параметри URL (`skip`, `limit`, `lang`, …) | `schemas.py`, `NewsQuery` | `Field(ge=, le=)`, `Literal`, `extra="forbid"` (параметр з помилкою в назві) | `422` |
| Тіло `POST /api/scrape` | `schemas.py`, `ScrapeRequest` | `Literal`, `HttpUrl`, `max_length`, `field_validator` | `422` |
| Новини з сайту чи файлу | `models.py`, `NewsItem` | `Field`, `HttpUrl`, `model_validator`, `field_validator` | новина в `rejected`, відповідь `200` |
| Структура файлу знімка | `snapshot.py` | `TypeAdapter(list[RawNews])` | `ValidationError` — файл зіпсований |
| Відповідь сервера | FastAPI | `response_model` | помилка сервера `500` — це баг у коді, а не в запиті |

### Документація API — окремо від коду

Тексти, які бачить користувач `/docs`, лежать у `news_hub/DOCS/api_docs.py`: загальний опис `API_DESCRIPTION`, теги `OPENAPI_TAGS` і `*_DOC` для кожного ендпоінта. `api.py` лише імпортує їх у `FastAPI(description=..., openapi_tags=...)` та `@app.get(..., description=...)`. Так `api.py` читається як код, а текст документації можна правити, не чіпаючи логіки. Короткі `description` полів (`Query(...)`, `Field(...)`) лишились поруч із полями: вони описують саме це поле.

FastAPI збирає з цього всього `/openapi.json`, а з нього — Swagger UI (`/docs`) і ReDoc (`/redoc`). Postman імпортує той самий `/openapi.json`.

### Рішення цієї версії і що зміниться далі

| Рішення | Чому зараз так | Що далі |
|---|---|---|
| Сховище в пам'яті (`dict`) | найпростіше, щоб зосередитись на FastAPI | урок 39: SQLAlchemy + Alembic, ті самі методи `NewsStore` |
| Сховище через `Depends`, а не глобальна змінна | підміна в тестах, заміна на базу без змін ендпоінтів | урок 39: `get_store` віддає сесію бази |
| Збір усередині запиту `POST /api/scrape` | видно весь шлях даних в одній відповіді | урок 40: фоновий збір, кеш і rate limit на Redis |
| `async def` ендпоінти + `aiohttp` | сторінки вантажаться одночасно, сервер не блокується | розділ книги «Async чи blocking: виміри» |
| `pages` — лише rbc.ua | сервер не ходить на довільні адреси на прохання клієнта | урок 47: повний захист від SSRF |
| Немає авторизації, `DELETE` доступний усім | навчальна версія, один користувач | урок 47: JWT для адміна |

## Книга

Крок 2 «Перший API на FastAPI» у книзі FastAPI News Hub:

- [Огляд кроку](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/) — проблема, ідея, архітектура «було → стало»
- [FastAPI над `NewsItem`](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/fastapi_app/)
- [`Depends` і `lifespan`](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/depends_and_lifespan/)
- [`POST /api/scrape`](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/scrape_endpoint/)
- [OpenAPI і Postman](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/openapi_and_postman/)
- [Async чи blocking: виміри](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/async_measurements/)
- [Контрольна точка](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/checkpoint/) — практика й самоперевірка

Теорія — [Частина III. Ядро FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/):

- [Параметри шляху і запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/), [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/)
- [Залежності і `lifespan`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/)
- [OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/)

і [Частина IV. Async і конкурентність](https://nikoriakviktor.github.io/news_hub/04_async/):

- [Три типи ендпоінтів](https://nikoriakviktor.github.io/news_hub/04_async/endpoint_types/)
- [Блокуючий код](https://nikoriakviktor.github.io/news_hub/04_async/blocking_code/)
- [Паралельні запити](https://nikoriakviktor.github.io/news_hub/04_async/concurrency_patterns/)

Сторінка уроку в книзі курсу — [урок 38](../../../../docs/modules/m4/lesson_38.md).

## Запуск крок за кроком

Потрібен Python 3.11 або новіший (FastAPI 0.166+).

**1. Перейди в папку проєкту** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_38_fastapi_basics/news_hub
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
py -m venv .venv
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

Python 3.11+; macOS, WSL і типові помилки (`py` / `python3`, «running scripts is disabled», Windows блокує бібліотеку): [Запуск на Windows, Linux, macOS](../../RUNNING.md).

**4. Встанови залежності:**

```bash
pip install -r requirements.txt
```

**5. Запусти сервер** (змінні середовища в цій версії не потрібні):

```bash
uvicorn news_hub.api:app --reload
```

Сервер слухає `http://127.0.0.1:8000`. Зупинити — `Ctrl+C`. Новини живуть у пам'яті: після зупинки їх немає.

## Що відкрити

### http://127.0.0.1:8000/docs — Swagger UI

Кожен ендпоінт: **Try it out** → заповни параметри чи тіло → **Execute**. Swagger покаже команду `curl`, URL, код і тіло відповіді. Пройди запити в такому порядку:

1. **`GET /health`** → `200`, `{"status": "ok"}`.
2. **`GET /api/news/count`** → `{"count": 0}`: сховище поки порожнє.
3. **`POST /api/scrape`** з тілом — зібрати новини зі знімка, мережа не потрібна:

    ```json
    {"source": "snapshot"}
    ```

    У відповіді `news_found: 168`, `news_valid: 168`, `news_saved: 168`. Виконай ще раз — `news_saved: 0`: новини з тим самим `url` не дублюються.

4. **`GET /api/news`** з `lang` = `uk` і `limit` = `5` — п'ять новин українською. Друга сторінка по 20 новин — `skip` = `20`, `limit` = `20`. Є ще фільтри `category` (`Новини`, `Економіка`, …) і `source` (`rbc.ua`, …).
5. **`GET /api/news/stats`** — скільки новин у кожній категорії, мові й джерелі.
6. **Помилки перевірки:** `GET /api/news` з `lang` = `en` → `422`. `POST /api/scrape` з тілом нижче → `422` з поясненням у `detail`:

    ```json
    {"pages": ["https://example.com/"]}
    ```

7. **Живий збір** (потрібен доступ до `www.rbc.ua`) — `POST /api/scrape` з тілом `{}` або:

    ```json
    {"mode": "sequential"}
    ```

    У `pages` відповіді — час кожної сторінки й помилка, якщо сторінка не завантажилась. Порівняй `total_time` для `async` і `sequential`.

8. **`DELETE /api/news`** → `{"deleted": …}` — очистити сховище.

### Інші адреси

- http://127.0.0.1:8000/redoc — ReDoc: той самий опис API, зручний для читання.
- http://127.0.0.1:8000/openapi.json — сам опис у форматі OpenAPI 3.1: з нього генерують клієнтів, його імпортує Postman.
- http://127.0.0.1:8000/health — перевірка, що сервер працює.

### Postman

**Import** → файл `postman/news_hub.postman_collection.json` → **Run collection**. 7 запитів пройдуть по черзі, у кожного є вкладка **Tests** з перевірками. Змінна колекції `baseUrl` = `http://127.0.0.1:8000`.

Без Postman ту саму колекцію запускає newman (потрібен Node.js):

```bash
npx newman run postman/news_hub.postman_collection.json
```

## Тести і типи

Усі тести (очікується `23 passed`). Сервер для них не потрібен: `TestClient` викликає застосунок напряму, а мережу підміняють:

```bash
pytest -q
```

Перевірка типів пакета (очікується `Success: no issues found in 10 source files`):

```bash
mypy --strict news_hub
```
