# Крок 1. Шари тестів: unit та integration

> Частина [`notes_testing`](../README.md). [Карта кроків](../README.md) · [Крок 2 →](../step_02_overrides/README.md)

**Що нового порівняно з [кроком 4 уроку 41](../../../lesson_41_auth_security/notes_auth/step_04_login_limit/README.md):**

- тести розкладено у дві папки: `tests/unit/` (функції й класи без HTTP) і `tests/integration/` (застосунок цілком через HTTP);
- хук `pytest_collection_modifyitems` у `tests/conftest.py` сам ставить кожному тесту маркер за назвою папки;
- `pytest.ini` описує маркери `unit` та `integration`, тож можна запустити лише швидкі тести: `pytest -m unit`;
- спільні фікстури `db_path`, `client`, `olena`, `taras` замінили однакові рядки на початку кожного тесту.

**Що не змінилось:** `notes_app/` — той самий застосунок, що в уроці 41 (змінився лише опис у `main.py`). Цей урок не додає жодного ендпоінта, він змінює **тести**.

## Проблема: один файл на 15 тестів

В уроці 41 усі тести кроку жили в `tests/test_main.py`. Кожен тест спершу створював базу, запускав міграції, входив як Олена і лише потім перевіряв одну річ. Навіть перевірка «хеш пароля не дорівнює паролю», якій сервер не потрібен, чекала на базу.

> **🔮 Подумай.** Які з цих перевірок потребують запущеного застосунку, а які ні?
>
> 1. `hash_password("x")` повертає рядок, що починається з `$argon2id$`.
> 2. Тарас отримує `404` на нотатку Олени.
> 3. `NoteCreate(title="")` не проходить валідацію.
> 4. Шостий вхід з поганим паролем отримує `429`.
>
> <details><summary>Відповідь</summary>
>
> Застосунок не потрібен для 1 і 3. Це звичайні функція й клас: виклик, а потім `assert`. Перевірки 2 і 4 — про **поведінку API**: токен, залежності, сховище, Redis і rate limit мають спрацювати разом. Їх перевіряють через HTTP. Перша група — **unit-тести**, друга — **інтеграційні**.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `pytest.ini` | маркери `unit` та `integration` з описом |
| `tests/conftest.py` | хук маркерів; фікстури `db_path`, `client`, `olena`, `taras`; функція `login` |
| `tests/unit/test_security.py` | **новий**: хеш, сіль, токен туди й назад, поганий токен → `None` |
| `tests/unit/test_cache_and_limits.py` | **новий**: ключ кешу з власником, версія, TTL, вікно ліміту — на `fakeredis` |
| `tests/unit/test_schemas_and_log.py` | **новий**: правила `NoteCreate`, `NoteUpdate`, `UserCreate`; пароль у журналі → `***` |
| `tests/integration/test_auth.py` | **новий**: `401`, `/users/me`, однакова відповідь на поганий вхід, форма, підроблений токен |
| `tests/integration/test_notes.py` | **новий**: CRUD, власник, `404` на чуже, кеш до першого запису |
| `tests/integration/test_limits_and_middleware.py` | **новий**: заголовки middleware, CORS, GZip, `429` |
| `tests/integration/test_migrations.py` | **новий**: схема після `upgrade`, `downgrade` і знову `upgrade`, підказка без таблиці |
| `tests/test_main.py` | **видалено**: його перевірки розійшлися по файлах вище |

## Запуск

З папки `step_01_layers`:

```bash
pip install -r requirements.txt
```

```bash
pytest -q
```

```bash
pytest -m unit -q
```

```bash
pytest -m integration -q
```

## 1. Два шари

```text
tests/
├── conftest.py              маркери + фікстури для integration
├── unit/                    функція чи клас: виклик → assert. Без HTTP, бази й сервера Redis
│   ├── test_security.py
│   ├── test_cache_and_limits.py
│   └── test_schemas_and_log.py
└── integration/             застосунок цілком: TestClient → HTTP → залежності → SQLite → fakeredis
    ├── test_auth.py
    ├── test_notes.py
    ├── test_limits_and_middleware.py
    └── test_migrations.py
```

Unit-тест кешу не бачить HTTP. Він створює `NoteCache` на `fakeredis` і перевіряє лише ключі:

```python
# tests/unit/test_cache_and_limits.py
def test_cache_key_has_owner_and_ignores_param_order(redis) -> None:
    olena, taras = NoteCache(redis, 1), NoteCache(redis, 2)
    assert olena.key(limit=10, search="") == olena.key(search="", limit=10)
    assert olena.key(limit=10) != taras.key(limit=10)
    assert olena.key(limit=10).startswith("notes:1:list:v0:")
```

Інтеграційний тест про те саме правило йде через HTTP і бачить лише відповіді:

```python
# tests/integration/test_notes.py
def test_each_user_sees_only_own_notes(client, olena, taras) -> None:
    assert [n["id"] for n in client.get("/notes", headers=olena).json()] == [1, 2, 3]
    assert [n["title"] for n in client.get("/notes", headers=taras).json()] == ["Купити корм коту"]
```

Перший тест скаже, **де** помилка: у ключі кешу. Другий скаже, **що** користувач побачить, якщо помилка є. Потрібні обидва.

## 2. Маркер за папкою: хук `pytest_collection_modifyitems`

Можна написати `@pytest.mark.unit` над кожним тестом, але одного разу хтось забуде. Тому маркер ставить pytest, коли зібрав усі тести:

```python
# tests/conftest.py
def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Хук pytest: викликається, коли всі тести знайдено. Додаємо маркер за назвою папки."""
    for item in items:
        layer = Path(item.fspath).parent.name                 # "unit" або "integration"
        if layer in ("unit", "integration"):
            item.add_marker(layer)
```

`pytest.ini` реєструє маркери. Без реєстрації pytest попереджає `PytestUnknownMarkWarning`, бо назва могла бути з одруківкою:

```ini
markers =
    unit: одна функція чи клас — без HTTP, бази й Redis
    integration: застосунок цілком через HTTP (TestClient)
```

Справжній запуск:

```text
$ pytest -m unit -q
............                                                             [100%]
12 passed, 19 deselected in 1.04s

$ pytest -m integration -q
...................                                                      [100%]
19 passed, 12 deselected in 9.42s
```

12 unit-тестів проходять за секунду, 19 інтеграційних — за дев'ять. Куди йде час, показує `--durations`:

```text
$ pytest -q --durations=5
============================= slowest 5 durations ==============================
0.50s setup    tests/integration/test_notes.py::test_each_user_sees_only_own_notes
0.47s setup    tests/integration/test_notes.py::test_crud
0.45s setup    tests/integration/test_notes.py::test_list_cached_until_write
0.45s call     tests/integration/test_migrations.py::test_down_and_up
0.45s setup    tests/integration/test_notes.py::test_foreign_note_is_404
31 passed in 9.65s
```

Майже весь час — `setup`, тобто фікстури. Кожен інтеграційний тест отримує **свою** базу і проганяє чотири міграції, плюс вхід з хешем Argon2. Це ціна чесної перевірки: тест бачить ту саму схему, що й справжній сервер.

> **🔮 Подумай.** Ти виправляєш правило в `NoteCreate`. Який набір тестів запускати після кожного збереження файлу, а який — перед комітом?
>
> <details><summary>Відповідь</summary>
>
> Після кожного збереження — `pytest -m unit`: секунда, і ти одразу бачиш, чи правило працює. Перед комітом — усі тести: правило могло зламати й те, що бачить клієнт (`422` замість `201`). У кроці 4 CI робить так само: спершу unit, потім integration.
> </details>

## 3. Фікстури замість однакових рядків

```python
# tests/conftest.py
@pytest.fixture
def db_path(tmp_path, monkeypatch) -> Path:
    path = tmp_path / "test_notes.db"
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path}")
    command.upgrade(Config("alembic.ini"), "head")            # migrations/env.py читає DATABASE_URL
    return path


@pytest.fixture
def client(db_path) -> Iterator[TestClient]:
    from notes_app.main import app

    with TestClient(app) as c:                                # with → lifespan: engine і Redis для цього тесту
        yield c


@pytest.fixture
def olena(client) -> dict[str, str]:
    return login(client, "olena")
```

Фікстури залежать одна від одної, як залежності FastAPI: тест просить `olena`, `olena` просить `client`, `client` просить `db_path`. pytest сам будує ланцюжок і після тесту закриває все у зворотному порядку: спершу `TestClient`, а `tmp_path` з базою видаляє pytest.

Тест читається як речення:

```python
def test_foreign_note_is_404(client, taras) -> None:
    for r in (client.get("/notes/1", headers=taras), client.patch("/notes/1", json={"done": True}, headers=taras),
              client.delete("/notes/1", headers=taras)):
        assert r.status_code == 404
```

`with TestClient(app)` важливий: без `with` не запускається lifespan, і залежності з `scope="lifespan"` (engine, Redis) не створюються.

## 4. Що перевіряє кожен шар

```text
$ pytest -v
tests/integration/test_auth.py::test_notes_need_token
tests/integration/test_auth.py::test_me
tests/integration/test_auth.py::test_wrong_password_and_unknown_user_look_the_same
tests/integration/test_auth.py::test_login_is_form_not_json
tests/integration/test_auth.py::test_forged_payload_is_401
tests/integration/test_auth.py::test_register_then_login
tests/integration/test_limits_and_middleware.py::test_middleware_headers_even_on_401
tests/integration/test_limits_and_middleware.py::test_cors_preflight
tests/integration/test_limits_and_middleware.py::test_gzip_only_big
tests/integration/test_limits_and_middleware.py::test_write_limit
tests/integration/test_limits_and_middleware.py::test_login_limit
tests/integration/test_migrations.py::test_head_schema
tests/integration/test_migrations.py::test_down_and_up
tests/integration/test_migrations.py::test_no_table_gives_hint
tests/integration/test_notes.py::test_crud
tests/integration/test_notes.py::test_each_user_sees_only_own_notes
tests/integration/test_notes.py::test_foreign_note_is_404
tests/integration/test_notes.py::test_owner_from_token_not_body
tests/integration/test_notes.py::test_list_cached_until_write
tests/unit/test_cache_and_limits.py::test_cache_key_has_owner_and_ignores_param_order
tests/unit/test_cache_and_limits.py::test_invalidate_only_own_version
tests/unit/test_cache_and_limits.py::test_cache_set_get_and_ttl
tests/unit/test_cache_and_limits.py::test_rate_limiter_window
tests/unit/test_schemas_and_log.py::test_note_create_rules
tests/unit/test_schemas_and_log.py::test_note_update_null_is_error_but_missing_is_ok
tests/unit/test_schemas_and_log.py::test_username_rules
tests/unit/test_schemas_and_log.py::test_password_hidden_in_log
tests/unit/test_security.py::test_hash_is_not_password_and_salted
tests/unit/test_security.py::test_verify_password
tests/unit/test_security.py::test_token_round_trip
tests/unit/test_security.py::test_bad_tokens_give_none
```

(вивід скорочено: прибрано `PASSED` і відсотки)

Назва тесту — це вимога: `test_owner_from_token_not_body`, `test_wrong_password_and_unknown_user_look_the_same`. Коли тест упаде, звіт одразу скаже, яке правило порушене.

## Що спробувати

1. Створи `tests/unit/test_new.py` з одним тестом і запусти `pytest -m unit -v`. Чи отримав він маркер, хоч ти його не писав?
2. Додай над будь-яким тестом `@pytest.mark.slow` і запусти `pytest -q`. Яке попередження видав pytest? Як його прибрати?
3. Прибери `with` у фікстурі `client` (`c = TestClient(app)`, потім `yield c`). Які тести впадуть і з якою помилкою? (У нас: `4 failed, 9 errors` і `DependencyScopeError: Lifespan dependency … get_redis … was not initialized`. Прочитай підказку в кінці повідомлення.)
4. У `test_security.py` заміни `assert first != second` на `assert first == second`. Як pytest показує різницю двох хешів?
5. Запусти `pytest -m "not integration" -q`. Скільки тестів вибрано?

## Django-проєкт уроку 41 ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../../lesson_41_auth_security/crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| запуск | `python manage.py test` | `pytest` |
| де тести | `hello_app/tests.py`, `tests_api.py`, `tests_auth.py` — модулі `tests*.py` | `tests/unit/`, `tests/integration/` |
| тестова база | `TestCase` сам створює тестову базу один раз і обгортає кожен тест транзакцією з відкатом | фікстура `db_path`: свій файл SQLite і `alembic upgrade head` на кожен тест |
| підготовка даних | `setUp` (на кожен тест) або `setUpTestData` (раз на клас) | фікстури (`olena`, `taras`) і дані з міграцій |
| HTTP-клієнт | `self.client` (`Client`) — сторінки; `APIClient` — DRF | `TestClient(app)` — і те, і те |
| шари / вибір | `@tag("unit")` + `manage.py test --tag unit` / `--exclude-tag` | маркери + `pytest -m unit` |
| порівняння | `self.assertEqual(a, b)` | звичайний `assert a == b` — pytest сам показує різницю |

Справжній запуск Django-проєкту уроку 41 (Django 5.2):

```text
$ python manage.py test
Found 30 test(s).
System check identified no issues (0 silenced).
...
Ran 30 tests in 14.809s

OK
Destroying test database for alias 'default'...
```

## Документація простими словами

- FastAPI: [Тестування — `TestClient`](https://fastapi.tiangolo.com/uk/tutorial/testing/), [події lifespan у тестах](https://fastapi.tiangolo.com/advanced/testing-events/).
- pytest: [фікстури](https://docs.pytest.org/en/stable/how-to/fixtures.html), [маркери](https://docs.pytest.org/en/stable/how-to/mark.html), [вибір тестів `-m`](https://docs.pytest.org/en/stable/example/markers.html), [хук `pytest_collection_modifyitems`](https://docs.pytest.org/en/stable/reference/reference.html#pytest.hookspec.pytest_collection_modifyitems), [`tmp_path`](https://docs.pytest.org/en/stable/how-to/tmp_path.html).
- Django: [тестові інструменти](https://docs.djangoproject.com/en/5.2/topics/testing/tools/), [теги тестів](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#tagging-tests).

## Тести

```bash
pytest -q
```

31 тест: 12 unit (`tests/unit/`) і 19 інтеграційних (`tests/integration/`).

## У книзі

[17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/) — ті самі кроки як історія.

## Далі

[Крок 2: підміна залежностей](../step_02_overrides/README.md). Кожен інтеграційний тест входить через `POST /token`: Argon2, база, ліміт входу. Чи можна сказати тесту «ти — Тарас» без входу?
