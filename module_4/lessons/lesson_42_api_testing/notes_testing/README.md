# notes_testing — як переконатися, що API нотаток працює

Продовження [`notes_auth`](../../lesson_41_auth_security/notes_auth/README.md). Там API нотаток отримав користувачів, вхід з JWT і правило «лише свої нотатки». Тести в кожному кроці були, але один файл `test_main.py` на все: кожен тест входив через `POST /token`, створював базу й мовчав про код, до якого не доходив. Тут ми не додаємо жодного ендпоінта. Змінюються **тести**: шари, підміна залежностей, покриття, справжній Redis і CI.

**Головне правило папки:** код застосунку `notes_app/` у всіх чотирьох кроках той самий, що в останньому кроці уроку 41. Одна зміна поза тестами — `migrations/env.py` у кроці 3, бо новий тест знайшов там справжню помилку.

**Поруч — Django:** [`crispy_notes_project`](../../lesson_41_auth_security/crispy_notes_project/README.md) з уроку 41 має 30 тестів на `TestCase`, `Client` і `APIClient`. Кожен крок порівнює себе з ними. Усі виводи Django в README — зі справжніх запусків (Django 5.2).

Цей файл — **карта**: обираєш крок і переходиш у його README.

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — той самий шлях як історія: розділ [17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Піраміда тестів](#піраміда-тестів)
- [Підготовка](#підготовка)
- [Django ↔ FastAPI: тестування](#django--fastapi-тестування)
- [Типові помилки](#типові-помилки)
- [Далі](#далі)

## Карта кроків

| Крок | Папка | Тема | Що нового | Аналогія в Django |
|---|---|---|---|---|
| 1 | [`step_01_layers/`](step_01_layers/README.md) | Шари тестів | `tests/unit/` і `tests/integration/`, маркер за папкою (хук `pytest_collection_modifyitems`), фікстури `db_path`, `client`, `olena`, `taras`; `pytest -m unit` | `TestCase`, `Client`, `@tag` + `--tag` |
| 2 | [`step_02_overrides/`](step_02_overrides/README.md) | Підміна залежностей | `app.dependency_overrides`: користувач без токена, ліміти вимкнено, свій fakeredis; порядок фікстур для `scope="lifespan"`; `parametrize` з `ids` | `force_login`, `force_authenticate`, `override_settings`, `subTest` |
| 3 | [`step_03_coverage/`](step_03_coverage/README.md) | Покриття | `pytest --cov`, `.coveragerc` (гілки, `fail_under = 100`), тести за звітом, `monkeypatch`; знайдена помилка в `migrations/env.py`; 100 % ≠ правильно | `coverage run manage.py test` |
| 4 | [`step_04_ci/`](step_04_ci/README.md) | Справжній Redis і CI | `REDIS_URL=…/15`, `FLUSHDB` із запобіжником, `skipif`; покриття залежить від середовища; GitHub Actions: `unit` → `integration` з Redis-сервісом | `cache.clear()` у `setUp`, `skipIf`, той самий YAML |

```text
урок 41, крок 4          крок 1                крок 2                  крок 3                   крок 4
один test_main.py,   →   unit / integration, → без входу:          →   pytest --cov:        →   справжній Redis,
кожен тест входить       маркери, фікстури      dependency_overrides,   100 % гілок,             GitHub Actions
                                                parametrize             знайдена помилка
```

```text
notes_testing/
├── README.md             ← ти тут: карта
├── step_01_layers/       tests/unit/, tests/integration/, conftest.py з хуком маркерів, pytest.ini
├── step_02_overrides/    + test_overrides.py, test_validation.py; фікстури app, redis, as_user, no_limits, make_note
├── step_03_coverage/     + .coveragerc, test_gaps.py, unit/test_redis_url.py; виправлено migrations/env.py
└── step_04_ci/           + test_real_redis.py, clean_real_redis, docker-compose.yml, ci/tests.yml
```

## Що міняється від кроку до кроку

| Файл | Урок 41, крок 4 | Крок 1 | Крок 2 | Крок 3 | Крок 4 |
|---|---|---|---|---|---|
| `notes_app/` (код API) | вхід, свої нотатки, ліміти | = | = | = | = |
| `migrations/env.py` | `fileConfig(...)` | = | = | `disable_existing_loggers=False` | = |
| `pytest.ini` | `testpaths`, `pythonpath` | + маркери `unit`, `integration` | = | = | = |
| `tests/conftest.py` | `login(client, …)` | хук маркерів, `db_path`, `client`, `olena`, `taras` | + `app`, `redis`, `as_user`, `no_limits`, `make_note` | = | + `clean_real_redis` |
| `tests/unit/` | — | security, кеш і ліміт, моделі й журнал | = | + `test_redis_url.py` | + гілка без `REDIS_URL` |
| `tests/integration/` | — (`tests/test_main.py`) | auth, notes, limits і middleware, migrations | + overrides, validation | + gaps | + real_redis |
| `.coveragerc` | — | — | — | гілки, `fail_under = 100` | = |
| `docker-compose.yml`, `ci/tests.yml` | — | — | — | — | Redis 7; GitHub Actions |
| `requirements.txt` | | = | = | + `pytest-cov` | = |
| тести | 15 | 31 | 48 | 51 | 52 + 2 пропущені (54 з Redis) |

`=` — без змін.

## Піраміда тестів

Швидких тестів багато, повільних — менше, а тестів на справжньому сервері ще менше. Кожен рівень ловить те, чого не бачить нижчий:

```mermaid
flowchart TB
    ci["CI: GitHub Actions<br>усі тести на кожен push"]
    real["справжній Redis — 2 тести<br>test_real_redis.py · s без REDIS_URL"]
    integ["integration — 38 тестів · ~20 с<br>TestClient → залежності → SQLite → fakeredis"]
    unit["unit — 14 тестів · ~1 с<br>функція чи клас → assert"]
    cov["pytest --cov<br>які рядки не виконав ніхто"]
    ci --> real --> integ --> unit
    cov -.-> integ
    cov -.-> unit
    class unit success;
    class integ step;
    class real decision;
    class ci warning;
    class cov error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

Цифри — для кроку 4 (`pytest --co -m unit` / `-m integration`: 14 і 40 тестів, з них 2 лише зі справжнім Redis). Справжні запуски кроку 1: `pytest -m unit` — `12 passed, 19 deselected in 1.04s`; `pytest -m integration` — `19 passed, 12 deselected in 9.42s`. Майже весь час інтеграційних тестів — фікстури: своя база, чотири міграції й вхід з Argon2 на кожен тест.

## Підготовка

Середовище — те саме, що для `notes_auth` ([Підготовка](../../lesson_41_auth_security/notes_auth/README.md#підготовка)). Нове — лише `pytest-cov` з кроку 3:

```bash
pip install -r step_04_ci/requirements.txt
```

Кожен крок запускається з **його** папки. Міграції для тестів запускати не треба: фікстура `db_path` робить це сама для кожного тесту.

```bash
cd step_01_layers
```

```bash
pytest -q
```

**Справжній Redis** (крок 4) — у Docker:

```bash
docker compose up -d redis
```

```bash
REDIS_URL=redis://localhost:6390/15 pytest --cov -q
```

**Django для порівняння** — з папки [`crispy_notes_project`](../../lesson_41_auth_security/crispy_notes_project/README.md): `pip install -r requirements.txt`, потім `python manage.py test`. Покриття: `pip install coverage`, `coverage run --branch --source=hello_app manage.py test`, `coverage report`.

## Django ↔ FastAPI: тестування

| Що | Django + DRF ([`crispy_notes_project`](../../lesson_41_auth_security/crispy_notes_project/README.md)) | FastAPI (`notes_testing`) |
|---|---|---|
| запуск | `python manage.py test` — вбудований `unittest` | `pytest` — окрема бібліотека |
| де тести | модулі `tests*.py` у застосунку | `tests/unit/`, `tests/integration/` |
| тест | клас `TestCase`, методи `test_…`, `self.assertEqual` | функція `test_…`, звичайний `assert` |
| тестова база | **готова**: окрема база на запуск, транзакція з відкатом на кожен тест | **збираєш сам**: фікстура `db_path` — тимчасовий SQLite і `alembic upgrade head` |
| дані | `setUp` / `setUpTestData`, `User.objects.create_user` | фікстури, фабрика `make_note`, дані з міграцій |
| HTTP-клієнт | `Client` (сторінки), `APIClient` (DRF) | `TestClient(app)` |
| «я — цей користувач» | `force_login`, `force_authenticate` | `app.dependency_overrides[get_current_user]` |
| змінити налаштування | `@override_settings`, `self.settings(...)` | `dependency_overrides`, `monkeypatch.setenv` |
| таблиця випадків | `self.subTest(...)` у циклі | `@pytest.mark.parametrize(..., ids=[...])` |
| вибір тестів | `@tag` + `--tag` / `--exclude-tag`, шлях `hello_app.tests_auth` | маркери + `-m unit`, шлях `tests/unit`, `-k назва` |
| спільний кеш / Redis | `cache.clear()` у `setUp` (лічильники throttle) | новий fakeredis на кожен `TestClient`; справжній Redis — `FLUSHDB` бази `/15` |
| покриття | `coverage run manage.py test` | `pytest --cov` |
| справжні запуски | 30 тестів за 14,8 с; покриття гілок 54 % | 52 тести за ~20 с; покриття 100 % |

**Коротко:** у Django тестова інфраструктура вже є: окрема база, відкат транзакцій, клієнти, `force_login`. У FastAPI її будують з pytest-фікстур. Зате будь-яку залежність можна замінити одним рядком `dependency_overrides`, а фікстури складаються, як залежності FastAPI.

Покриття Django-проєкту — не оцінка Django: тести уроку 41 перевіряють нове (групи, JWT, паролі), а сторінки уроків 33–36 майже без тестів. Звіт показує, де їх дописувати першими.

## Типові помилки

| Що бачиш | Причина | Як виправити |
|---|---|---|
| `PytestUnknownMarkWarning: Unknown pytest.mark.unit` | маркер не зареєстровано | секція `markers =` у `pytest.ini` |
| `DependencyScopeError: Lifespan dependency <function get_redis …> was not initialized … use TestClient as a context manager.` | `TestClient(app)` без `with`: lifespan не запустився | `with TestClient(app) as c: yield c` |
| тест проходить сам, але падає в повному запуску (або навпаки) | підміна з попереднього тесту не прибрана | `app.dependency_overrides.clear()` після `yield` у фікстурі |
| підміна `get_redis` не діє, Redis у тесті порожній | фікстура `redis` створена **після** `client`; `scope="lifespan"` уже розв'язано | `def test(redis, client)` — підміна до старту клієнта |
| у назвах тестів `\u043c\u043e…` | `parametrize` без `ids` з кирилицею в значеннях | `ids=["search", …]` |
| журнал запитів у тестах порожній | `fileConfig` з Alembic вимкнув логери | `fileConfig(..., disable_existing_loggers=False)` |
| `caplog` не бачить записів | логер має `propagate = False` | свій `StreamHandler` на цей логер |
| `Couldn't read config file .coveragerc: Not a boolean` | коментар у кінці значення в ini | коментарі — окремими рядками |
| покриття 100 % на ноутбуці й 99 % у CI | гілку вибирає змінна оточення | перевір обидві гілки: `monkeypatch.setenv` / `delenv` |
| інтеграційні тести на справжньому Redis падають лише в другому запуску | ключі з попереднього тесту (лічильники лімітів, кеш) | `FLUSHDB` перед кожним тестом, лише окрема база `/15` |
| у WSL зрідка падає тест TTL (`assert 211 <= 60`) або ліміту | годинник WSL стрибає (синхронізація часу), а fakeredis рахує TTL за `time.time()` | перезапусти тест; у CI та на Linux цього немає. `wsl --shutdown` вирівнює годинник |

## Далі

- **[Урок 43: `notes_ai`](../../lesson_43_ai_dev_tools/notes_ai/README.md)** — AI-агент у проєкті нотаток: `CLAUDE.md`, дозволи, hook з `pytest -m unit`; агент пише `GET /notes/stats` за тестами-специфікацією, а ми перевіряємо рецензією й мутаціями.
- [Урок 42, ноутбук](../note_lesson_42_testing.ipynb) — тести з ноутбука.
- [`news_hub` уроку 42](../news_hub/README.md) — **додатково**, складніше: ті самі шари на новинному агрегаторі, плюс async (`httpx.AsyncClient`), збережені HTML-сторінки, мок мережі й фейковий HTTP-сервер. У книзі — [туторіал «Тестування API»](https://nikoriakviktor.github.io/news_hub/tutorials/05_api_testing/) і [частина VII: тестування](https://nikoriakviktor.github.io/news_hub/07_testing/).
- Що лишилось поза кроками: тести продуктивності (скільки запитів за секунду), контрактні тести (клієнт і сервер погоджують схему OpenAPI), мутаційне тестування інструментом (`mutmut` робить автоматично те, що ми робили руками в кроці 3), тести на PostgreSQL замість SQLite.
