# news_hub — урок 37: типи і Pydantic

`news_hub` — новинний агрегатор, наскрізний проєкт FastAPI-гілки курсу. Кожен урок бере проєкт попереднього і додає один шар. Ця папка — **перша версія**: парсер стрічки rbc.ua з анотаціями типів і модель `NewsItem` на Pydantic. Сервера, бази й HTTP тут ще немає — лише Python, перевірка даних і тести.

Код цієї папки збігається з кроком 1 книги [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/).

| Урок | Версія `news_hub` |
|---|---|
| **37** | **типізований парсер, `NewsItem` на Pydantic** ← ти тут |
| [38](../../lesson_38_fastapi_basics/news_hub/README.md) | FastAPI: `GET /api/news`, `POST /api/scrape`, `/docs`, Postman |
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

- **`RawNews`** (`TypedDict`) — точний опис того, що парсер дістає з HTML: `title`, `url`, `category`, `description`, `datetime`. Тепер `mypy` бачить одруківку в ключі (`item["titel"]`).
- **`NewsItem`** (Pydantic) — новина, якій можна довіряти: заголовок 10–300 символів, `url` лише з `rbc.ua`, `source`, `lang` і `category` виводяться з URL, `published_time` — `time` або `None`. Модель незмінна (`frozen=True`).
- **`validate_news`** — межа довіри: ділить сирі новини на перевірені й відхилені (`Rejected` з причинами). Жодна новина не губиться мовчки.
- **Знімок стрічки** — 168 новин у `data/rbc_news_snapshot.json`. Проєкт працює і без доступу до сайту.

## Що змінилось порівняно з попереднім уроком

Це перша версія проєкту, тож порівнюємо зі стартовим кодом — простою функцією `parse_rbc_news`, яка повертала `list[dict]` без жодних гарантій:

| Було | Стало |
|---|---|
| `parse_rbc_news(html) -> list[dict]` | `parse_rbc_news(html: str) -> list[RawNews]`; пошук тегів винесено в `_find_tag` |
| Будь-який рядок — «новина», порожній заголовок проходить | `NewsItem` або перевірений, або не створений (`ValidationError`) |
| `source`, `lang`, категорію рахує той, хто читає словник | Модель виводить їх з URL сама (`derive_from_url`) |
| Помилку в ключі видно лише під час виконання | `mypy --strict news_hub` — без помилок; `examples/` показує, що саме він ловить |
| Тестів немає | 12 тестів `pytest` |

Як урок 37 продовжує урок 36 (міст DRF → Pydantic) — у [README уроку](../README.md).

## Карта коду

| Файл | Роль |
|---|---|
| `news_hub/parser.py` | `RawNews` і `parse_rbc_news`: HTML стрічки → `list[RawNews]` |
| `news_hub/models.py` | `NewsItem`, `Rejected`, `validate_news` — перевірка сирих новин |
| `news_hub/snapshot.py` | `load_snapshot()`: `data/rbc_news_snapshot.json` → `list[RawNews]` |
| `data/rbc_news_snapshot.json` | Знімок стрічки rbc.ua — 168 новин |
| `examples/before_dict.py` | `list[dict]`: `mypy` мовчить про одруківку й порожній час |
| `examples/after_typed.py` | Те саме з `RawNews` і `NewsItem`: `mypy` знаходить обидві помилки |
| `tests/test_models.py` | Поля з URL, неправильні значення, незмінність, знімок без відхилених |
| `tests/test_parser.py` | Дві стратегії парсера на демо-розмітці |
| `requirements.txt` | Pydantic 2.14+, BeautifulSoup, pytest, mypy |
| `pytest.ini` | Налаштування pytest (шлях до пакета) |

## Книга

Крок 1 «Типи і Pydantic» у книзі FastAPI News Hub:

- [Огляд кроку](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/) — проблема, ідея, архітектура «було → стало»
- [Анотації і `TypedDict`](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/type_hints_typeddict/)
- [Модель `NewsItem`](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/newsitem_model/)
- [Межа довіри](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/trust_boundary/)
- [Контрольна точка](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/checkpoint/) — практика й самоперевірка

Теорія — [Частина II. Типи і Pydantic](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/):

- [Анотації типів](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/type_hints/)
- [Моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/)
- [Валідатори і `computed_field`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/validators/)
- [`ValidationError`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/validation_error/)
- [`ConfigDict`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/config_dict/)
- [Межа довіри](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/trust_boundary/)

Сторінка уроку в книзі курсу — [урок 37](../../../../docs/modules/m4/lesson_37.md).

## Запуск крок за кроком

Потрібен Python 3.11 або новіший.

**1. Перейди в папку проєкту** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_37_typing_pydantic/news_hub
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
python -m venv .venv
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

**4. Встанови залежності:**

```bash
pip install -r requirements.txt
```

**5. Перевір знімок стрічки:**

```bash
python -c "from news_hub.snapshot import load_snapshot; from news_hub.models import validate_news; print([len(x) for x in validate_news(load_snapshot())])"
```

Очікуваний вивід — `[168, 0]`: 168 перевірених новин і 0 відхилених.

**6. Подивись, що бачить mypy.** Спершу версія зі словниками — помилок немає, хоча в коді одруківка:

```bash
mypy examples/before_dict.py
```

Тепер типізована версія — `mypy` знаходить 2 помилки: ключ `titel` і `.hour` у значення, яке може бути `None`:

```bash
mypy examples/after_typed.py
```

**7. Свіжа стрічка (необов'язково).** Потрібен доступ до `www.rbc.ua` і пакет `requests` — його немає в `requirements.txt`:

```bash
pip install requests
```

```python
import requests
from news_hub.parser import parse_rbc_news
from news_hub.models import validate_news

html = requests.get("https://www.rbc.ua/ukr/news/", headers={"User-Agent": "EduScraper/1.0"}, timeout=15).text
valid, rejected = validate_news(parse_rbc_news(html))
```

## Що відкрити

HTTP-сервера в цій версії ще немає: `/docs`, `/redoc`, `/openapi.json` і `/health` з'являться в [уроці 38](../../lesson_38_fastapi_basics/news_hub/README.md). Тут працюємо з Python напряму — у REPL або в ноутбуці уроку. Наприклад, JSON Schema моделі (з неї в уроці 38 FastAPI побудує опис API):

```bash
python -c "import json; from news_hub.models import NewsItem; print(json.dumps(NewsItem.model_json_schema(), ensure_ascii=False, indent=2))"
```

## Тести і типи

Усі тести (очікується `12 passed`):

```bash
pytest -q
```

Перевірка типів пакета (очікується `Success: no issues found in 4 source files`):

```bash
mypy --strict news_hub
```
