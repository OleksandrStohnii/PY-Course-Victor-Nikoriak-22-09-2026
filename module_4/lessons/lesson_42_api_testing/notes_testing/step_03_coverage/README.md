# Крок 3. Покриття: які рядки не виконав жоден тест

> Частина [`notes_testing`](../README.md). [← Крок 2](../step_02_overrides/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_ci/README.md)

**Що нового порівняно з [кроком 2](../step_02_overrides/README.md):**

- `pytest-cov` і файл `.coveragerc`: рахуємо рядки **й гілки** `if`, вимагаємо 100 %, `__repr__` не рахуємо;
- `tests/integration/test_gaps.py` — тести, дописані за звітом покриття: `409` «ім'я зайняте», службові сторінки не потрапляють у журнал;
- `tests/unit/test_redis_url.py` — гілка `get_redis` зі справжньою адресою, перевірена через `monkeypatch` без сервера Redis;
- `migrations/env.py` — **виправлена помилка**, яку знайшов новий тест журналу.

**Що не змінилось:** `notes_app/` (лише опис у `main.py`).

## Проблема: зелені тести — це скільки коду?

48 тестів проходять. Але зелений звіт каже лише, що **написані** тести не знайшли помилок. Про код, до якого жоден тест не дійшов, він мовчить.

> **🔮 Подумай.** У `routers/users.py` є рядок `raise HTTPException(status_code=409, ...)` — ім'я вже зайняте. Чи перевіряє його хоч один з 48 тестів? Як дізнатися, не читаючи всі тести?
>
> <details><summary>Відповідь</summary>
>
> Запустити тести з **вимірюванням покриття**. Пакет `coverage` (через плагін `pytest-cov`) запам'ятовує кожен виконаний рядок і кожен перехід між рядками. Після тестів він показує, які рядки не виконались **жодного разу**. Рядок з `409` якраз серед них: усі тести реєстрували лише нові імена.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `.coveragerc` | **новий**: `branch = True`, `fail_under = 100`, `exclude_also = def __repr__`, `partial_branches` для `if not logger.handlers:` |
| `tests/integration/test_gaps.py` | **новий**: `409`; `/openapi.json` не в журналі, `/health` — у журналі |
| `tests/unit/test_redis_url.py` | **новий**: `get_redis` з `REDIS_URL` — `monkeypatch` замість сервера |
| `migrations/env.py` | `fileConfig(..., disable_existing_loggers=False)` — див. розділ 3 |
| `requirements.txt` | + `pytest-cov` |

## Запуск

З папки `step_03_coverage`:

```bash
pip install -r requirements.txt
```

```bash
pytest --cov
```

```bash
pytest --cov --cov-report=html
```

Другий звіт — сторінка `htmlcov/index.html`: непокриті рядки там підсвічено червоним, а частково покриті гілки — жовтим.

## 1. Звіт до нових тестів

Тести кроку 2 з налаштуваннями цього кроку (справжній запуск):

```text
$ pytest -q --cov --cov-config=../step_03_coverage/.coveragerc      # з папки step_02_overrides
Name                         Stmts   Miss Branch BrPart  Cover   Missing
notes_app/cache.py              67      3      4      1    94%   39-41
notes_app/request_log.py        65      1     10      1    97%   97
notes_app/routers/users.py      15      1      2      1    88%   24
TOTAL                          450      5     36      3    98%
FAIL Required test coverage of 100.0% not reached. Total coverage: 98.35%
48 passed in 22.23s
```

Як читати колонки:

- `Stmts` — скільки виконуваних рядків у файлі, `Miss` — скільки з них не виконав жоден тест;
- `Branch` — скільки переходів `if` / `else` / циклів, `BrPart` — скільки умов ішли лише в один бік;
- `Missing` — номери рядків. `40->48` означав би, що з рядка 40 ні разу не перейшли на 48.

`48 passed`, але pytest завершився з помилкою: `fail_under = 100` з `.coveragerc`. У CI це червоний хрестик.

Три пропуски — три питання до тестів:

| Де | Що там | Чому не виконувалось |
|---|---|---|
| `routers/users.py:24` | `raise HTTPException(409, "Ім'я … вже зайняте")` | жоден тест не реєстрував зайняте ім'я |
| `request_log.py:97` | `if request.url.path in _SKIP: return await call_next(request)` | жоден тест не відкривав `/docs` чи `/openapi.json` |
| `cache.py:39-41` | `if url: client = Redis.from_url(url); client.ping()` | у тестах `REDIS_URL` не задано, працює fakeredis |

## 2. Тести за звітом

```python
# tests/integration/test_gaps.py
def test_username_taken_409(client) -> None:                       # routers/users.py: гілка «ім'я зайняте»
    r = client.post("/users", json={"username": "olena", "password": "інший-пароль"})
    assert r.status_code == 409
    assert r.json() == {"detail": "Ім'я olena вже зайняте"}
```

Гілку з `REDIS_URL` можна перевірити без сервера Redis. `monkeypatch.setattr` на час одного тесту підміняє `Redis.from_url`:

```python
# tests/unit/test_redis_url.py
def test_get_redis_uses_url(monkeypatch) -> None:
    calls = []
    fake = fakeredis.FakeRedis(server=fakeredis.FakeServer(), decode_responses=True)

    def fake_from_url(url: str, **options):
        calls.append((url, options))
        return fake

    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/15")
    monkeypatch.setattr(cache.Redis, "from_url", fake_from_url)

    dependency = cache.get_redis()                  # генератор: до yield — старт, після — зупинка
    assert next(dependency) is fake
    assert calls == [("redis://localhost:6379/15", {"decode_responses": True})]
    dependency.close()                              # finally: client.close()
```

Тест перевіряє **наш** код: прочитати змінну, передати `decode_responses=True`, викликати `ping`, закрити. Що бібліотека `redis` уміє підключатися, перевіряють її автори.

Після трьох нових тестів:

```text
$ pytest -q --cov
Name    Stmts   Miss Branch BrPart  Cover   Missing
---------------------------------------------------
TOTAL     450      0     36      0   100%

16 files skipped due to complete coverage.
Required test coverage of 100.0% reached. Total coverage: 100.00%
51 passed in 21.10s
```

## 3. Тест знайшов справжню помилку

Тест журналу спершу не пройшов:

```python
def test_docs_pages_not_logged(client) -> None:
    printed = io.StringIO()
    handler = logging.StreamHandler(printed)
    logger.addHandler(handler)
    try:
        client.get("/openapi.json")
        client.get("/health")
    finally:
        logger.removeHandler(handler)
    printed = printed.getvalue()
    assert "GET /openapi.json" not in printed
    assert "──► GET /health" in printed
```

```text
E       AssertionError: assert '──► GET /health' in ''
1 failed, 1 passed in 1.39s
```

Журнал був **порожній** навіть для `/health`. Причина — у фікстурі `db_path`: вона запускає міграції з коду (`command.upgrade(...)`), а `migrations/env.py` налаштовує логи з `alembic.ini`:

```python
fileConfig(config.config_file_name)
```

За замовчуванням `fileConfig` **вимикає всі логери, що вже існують** (`disable_existing_loggers=True`). Логер `notes.requests` створено під час імпорту `notes_app` раніше, тож після першої міграції в тому самому процесі він мовчав. Перевірка в консолі Python:

```text
before False
after True          # logger.disabled після command.upgrade(...)
```

Виправлення в `migrations/env.py`:

```python
# disable_existing_loggers=False: інакше міграція, запущена з коду (тести, conftest), вимикає
# вже створені логери — і журнал запитів notes.requests замовкає. Знайшов тест test_docs_pages_not_logged.
fileConfig(config.config_file_name, disable_existing_loggers=False)
```

Сервер, запущений через `uvicorn` після `alembic upgrade head` в окремому процесі, цієї помилки не мав. Вона проявлялась лише тоді, коли міграції й застосунок працюють в одному процесі: у тестах або якщо колись запускати `upgrade` під час старту сервера.

> **🔮 Подумай.** Чому `caplog` — стандартна фікстура pytest для перевірки логів — тут не допоміг би?
>
> <details><summary>Відповідь</summary>
>
> `caplog` збирає записи, які доходять до **кореневого** логера. Наш логер має `propagate = False`, щоб у консолі не було дублів, тож його записи туди не потрапляють. Тому тест додає власний обробник (`StreamHandler` у `StringIO`) прямо до `notes.requests` і прибирає його в `finally`.
> </details>

## 4. 100 % покриття ≠ правильний код

Покриття відповідає на питання «чи **виконався** рядок», а не «чи **перевірено**, що він робить правильне». Досвід: зламаємо ключ кешу — приберемо з нього власника (помилку з кроку 3 уроку 41):

```python
# notes_app/cache.py — навмисна помилка
return f"notes:list:v{version}:" + urlencode(sorted(params.items()))
```

Справжній запуск:

```text
$ pytest -q --cov
TOTAL     450      0     36      0   100%
Required test coverage of 100.0% reached. Total coverage: 100.00%
FAILED tests/integration/test_notes.py::test_each_user_sees_only_own_notes - ...
FAILED tests/integration/test_overrides.py::test_cache_keys_visible - Asserti...
FAILED tests/unit/test_cache_and_limits.py::test_cache_key_has_owner_and_ignores_param_order
FAILED tests/unit/test_cache_and_limits.py::test_invalidate_only_own_version
4 failed, 47 passed in 22.41s
```

Покриття — ті самі 100 %: рядок з помилкою виконався. Помилку зловили `assert`-и, які перевіряють, **що саме** повернув код. Покриття знаходить код **без** тестів. Чи тести добрі, вирішують їхні перевірки.

`fail_under = 100` у маленькому проєкті — чесна планка: кожен непокритий рядок або потребує тесту, або має бути явно виключений у `.coveragerc` з поясненням. У великому проєкті часто ставлять 80–90 % і вимагають, щоб покриття **не падало**.

## `.coveragerc`

```ini
[run]
source = notes_app
# рахувати не лише рядки, а й гілки if: «чи був випадок, коли умова хибна?»
branch = True

[report]
show_missing = True
skip_covered = True
fail_under = 100
# __repr__ — рядок для налагодження, поведінки API не змінює
exclude_also =
    def __repr__
# виконується один раз під час імпорту; друга гілка — лише при повторному імпорті модуля
partial_branches =
    if not logger.handlers:
```

Коментарі в `.coveragerc` — лише окремими рядками. Коментар у кінці значення (`branch = True  # …`) ламає читання файлу: `Not a boolean: True  # …`.

## Що спробувати

1. Запусти `pytest --cov --cov-report=html` і відкрий `htmlcov/index.html`. Знайди файл `cache.py`: які рядки зелені?
2. Видали `test_username_taken_409` і запусти `pytest --cov`. Який рядок з'явився в `Missing`?
3. Прибери `branch = True` з `.coveragerc`. Як змінився відсоток у кроці 2 (`--cov-config=../step_03_coverage/.coveragerc`)? Яку гілку тепер не видно?
4. Поверни `fileConfig(config.config_file_name)` без `disable_existing_loggers=False`. Який тест упав?
5. Зроби мутацію сам: у `rate_limit.py` заміни `count <= self.limit` на `count < self.limit`. Покриття змінилось? А тести?

## Django-проєкт уроку 41 ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../../lesson_41_auth_security/crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| вимірювання | `coverage run --branch --source=hello_app manage.py test` | `pytest --cov` (налаштування в `.coveragerc`) |
| звіт | `coverage report`, `coverage html` | `--cov-report=term-missing`, `--cov-report=html` |
| підмінити на тест | `unittest.mock.patch(...)`, `override_settings` | `monkeypatch.setattr`, `monkeypatch.setenv` |
| лог у тесті | `self.assertLogs("logger")` | `caplog` або свій обробник, якщо `propagate = False` |

Справжній звіт Django-проєкту уроку 41 (30 тестів, міграції не рахуємо):

```text
$ coverage run --branch --source=hello_app manage.py test
$ coverage report --skip-covered --omit="*/migrations/*"
Name                              Stmts   Miss Branch BrPart  Cover
-------------------------------------------------------------------
hello_app/context_processors.py      15      4      2      1    71%
hello_app/forms.py                  141     55      8      1    58%
hello_app/models.py                 126     11      0      0    91%
hello_app/selectors.py               54     25      8      2    53%
hello_app/services.py               162     98     28      6    40%
hello_app/views.py                  414    298    148      4    22%
-------------------------------------------------------------------
TOTAL                              1229    491    208     14    54%
```

54 %: тести уроку 41 перевіряють нове (групи, JWT, паролі), а сторінки й сервіси з уроків 33–36 майже без тестів. Звіт одразу показує, де їх дописувати першими: `views.py` (298 рядків без жодного виконання).

## Документація простими словами

- pytest-cov: [параметри запуску](https://pytest-cov.readthedocs.io/en/latest/config.html), [звіти](https://pytest-cov.readthedocs.io/en/latest/reporting.html).
- coverage.py: [покриття гілок](https://coverage.readthedocs.io/en/latest/branch.html), [файл налаштувань](https://coverage.readthedocs.io/en/latest/config.html), [виключення коду](https://coverage.readthedocs.io/en/latest/excluding.html).
- pytest: [`monkeypatch`](https://docs.pytest.org/en/stable/how-to/monkeypatch.html), [`caplog`](https://docs.pytest.org/en/stable/how-to/logging.html#caplog-fixture).
- Python: [`logging.config.fileConfig` і `disable_existing_loggers`](https://docs.python.org/3/library/logging.config.html#logging.config.fileConfig).
- Django: [покриття тестів](https://docs.djangoproject.com/en/5.2/topics/testing/advanced/#integration-with-coverage-py).

## Тести

```bash
pytest --cov
```

51 тест, покриття 100 % (рядки й гілки).

## У книзі

[17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/) — ті самі кроки як історія.

## Далі

[Крок 4: справжній Redis і CI](../step_04_ci/README.md). Усі тести йдуть на fakeredis. Чи поводиться справжній Redis так само? І хто запускатиме тести, якщо ти забудеш?
