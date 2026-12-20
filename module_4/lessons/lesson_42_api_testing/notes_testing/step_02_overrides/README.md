# Крок 2. Підміна залежностей і таблиці випадків

> Частина [`notes_testing`](../README.md). [← Крок 1](../step_01_layers/README.md) · [Карта кроків](../README.md) · [Крок 3 →](../step_03_coverage/README.md)

**Що нового порівняно з [кроком 1](../step_01_layers/README.md):**

- `app.dependency_overrides` — тест каже FastAPI, яку функцію викликати **замість** справжньої залежності;
- фікстури `as_user` (хто робить запит, без токена), `no_limits` (вимкнути `429`), `redis` (свій fakeredis, у який тест може зазирнути), `make_note` (фабрика нотаток);
- `@pytest.mark.parametrize` — одна функція перевіряє цілу таблицю випадків;
- нові файли `tests/integration/test_overrides.py` і `tests/integration/test_validation.py`.

**Що не змінилось:** `notes_app/` (лише опис у `main.py`) і всі тести кроку 1.

## Проблема: щоб перевірити фільтр, треба увійти

Хочемо перевірити, що `?search=молоко` знаходить одну нотатку. Але кожен запит до `/notes` вимагає токен. Тест спершу йде через `POST /token`: форма, пошук користувача, Argon2 (навмисно повільний), лічильник спроб входу в Redis. Тест про фільтр залежить від усього входу. Якщо зламається вхід, впадуть і тести фільтрів, і звіт покаже десятки червоних рядків замість одного.

А тест «20 нотаток підряд» узагалі неможливий: шоста нотатка отримує `429`.

> **🔮 Подумай.** У Django-тестах є `self.client.force_login(user)` і `APIClient().force_authenticate(user)`: запит одразу «від користувача», без пароля. У FastAPI користувача дає залежність `get_current_user`. Як зробити те саме?
>
> <details><summary>Відповідь</summary>
>
> Підмінити залежність. FastAPI зберігає словник `app.dependency_overrides`: ключ — справжня функція, значення — функція-заміна. Якщо `get_current_user` замінити на `lambda: User(id=2, username="taras")`, кожен ендпоінт, що залежить від `CurrentUser`, отримає Тараса, і токен не потрібен. Решта ланцюжка (сховище з `owner_id`, кеш, `404` на чуже) працює по-справжньому.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `tests/conftest.py` | + фікстури `app`, `redis`, `as_user`, `no_limits`, `make_note` |
| `tests/integration/test_overrides.py` | **новий**: користувач без токена, зміна користувача посеред тесту, 20 нотаток без `429`, ключі в Redis |
| `tests/integration/test_validation.py` | **новий**: `parametrize` — п'ять випадків `422`, чотири фільтри, нотатка 1 для двох користувачів |

## Запуск

З папки `step_02_overrides`:

```bash
pytest -q
```

```bash
pytest -v tests/integration/test_validation.py
```

## 1. `dependency_overrides`: «ти — Тарас»

```python
# tests/conftest.py
@pytest.fixture
def app():
    from notes_app.main import app

    yield app
    app.dependency_overrides.clear()


@pytest.fixture
def as_user(app):
    """as_user(2, "taras") — наступні запити від Тараса без токена й без POST /token.

    Django: APIClient.force_authenticate(user) / Client.force_login(user).
    """
    def switch(user_id: int, username: str) -> None:
        app.dependency_overrides[get_current_user] = lambda: User(id=user_id, username=username)

    return switch
```

Ключ словника — **сама функція** `get_current_user`, а не анотація `CurrentUser`. FastAPI шукає підміну за функцією з `Depends(...)`.

`clear()` після `yield` обов'язковий. `app` — один об'єкт на весь процес pytest. Підміна, яку не прибрали, «протече» в наступні тести, і вони пройдуть з Оленою, хоча мали отримати `401`. Ми перевірили: без `clear()` запуск `test_validation.py` разом з `test_auth.py` дає `4 failed` (`assert 200 == 401` у `test_notes_need_token`).

```python
# tests/integration/test_overrides.py
@pytest.fixture(autouse=True)
def olena_logged_in(as_user, no_limits) -> None:
    as_user(1, "olena")                      # кожен тест цього файлу — від Олени, без POST /token


def test_switch_user_mid_test(client, as_user) -> None:
    as_user(2, "taras")
    assert [n["title"] for n in client.get("/notes").json()] == ["Купити корм коту"]
    assert client.get("/notes/1").status_code == 404


def test_real_dependency_back_after_clear(client, app) -> None:
    app.dependency_overrides.clear()
    assert client.get("/notes").status_code == 401
```

`autouse=True` — фікстура працює для кожного тесту файлу, хоча тести її не просять.

## 2. Вимкнути ліміти й побачити Redis

```python
@pytest.fixture
def no_limits(app) -> None:
    """Ліміти вимкнено: тест на 20 нотаток не впирається в 429. Django: @override_settings(REST_FRAMEWORK=...)."""
    app.dependency_overrides[limit_writes] = lambda: None
    app.dependency_overrides[limit_login] = lambda: None


@pytest.fixture
def redis(app) -> fakeredis.FakeRedis:
    fake = fakeredis.FakeRedis(server=fakeredis.FakeServer(), decode_responses=True)
    app.dependency_overrides[get_redis] = lambda: fake
    return fake
```

Тепер тест може запитати Redis напряму, а не лише вгадувати за відповідями:

```python
def test_write_bumps_only_own_version(redis, client, make_note) -> None:
    make_note("Хліб")
    assert redis.get("notes:1:version") == "1"
    assert redis.get("notes:2:version") is None
```

## 3. Порядок фікстур має значення

```python
# redis — ПЕРЕД client: get_redis має scope="lifespan", його викликають один раз, коли TestClient стартує.
# Підміна, поставлена після старту, вже нічого не змінить (поміняй місцями — тест упаде).
def test_cache_keys_visible(redis, client) -> None:
    client.get("/notes?limit=5")
    keys = sorted(redis.keys("notes:*"))
    assert keys == ["notes:1:list:v0:done=None&limit=5&search=&skip=0"]
    assert 0 < redis.ttl(keys[0]) <= 60
```

> **🔮 Подумай.** pytest створює фікстури в порядку параметрів. Що станеться, якщо написати `test_cache_keys_visible(client, redis)`?
>
> <details><summary>Відповідь</summary>
>
> Спершу стартує `TestClient`, і lifespan викликає справжній `get_redis`: застосунок отримує **свій** fakeredis. Потім фікстура `redis` ставить підміну, але `get_redis` з `scope="lifespan"` більше не викликається до кінця тесту. Застосунок пише ключі в один Redis, а тест читає інший, порожній.
> </details>

Справжній запуск з переставленими параметрами:

```text
$ pytest -q tests/integration/test_overrides.py
E       AssertionError: assert [] == ['notes:1:lis...arch=&skip=0']
E
E         Right contains one more item: 'notes:1:list:v0:done=None&limit=5&search=&skip=0'
FAILED tests/integration/test_overrides.py::test_cache_keys_visible - Asserti...
1 failed, 5 passed in 2.86s
```

Залежності на кожен запит (`get_current_user`, `limit_writes`) можна підміняти будь-коли, навіть посеред тесту, як `as_user(2, "taras")`. Залежності з `scope="lifespan"` — лише **до** старту клієнта.

## 4. `parametrize`: таблиця випадків

П'ять способів отримати `422` на `POST /notes` — одна функція:

```python
@pytest.mark.parametrize(
    ("body", "error_type", "field"),
    [
        ({}, "missing", "title"),
        ({"title": ""}, "string_too_short", "title"),
        ({"title": "x" * 201}, "string_too_long", "title"),
        ({"title": "Хліб", "done": "можливо"}, "bool_parsing", "done"),
        ("Хліб", "model_attributes_type", None),
    ],
    ids=["no-title", "empty", "too-long", "done-not-bool", "not-object"],
)
def test_create_422(client, body, error_type, field) -> None:
    response = client.post("/notes", json=body)
    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["type"] == error_type
    if field:
        assert error["loc"] == ["body", field]
```

У звіті кожен рядок таблиці — окремий тест:

```text
$ pytest -v tests/integration/test_validation.py
tests/integration/test_validation.py::test_create_422[no-title]
tests/integration/test_validation.py::test_create_422[empty]
tests/integration/test_validation.py::test_create_422[too-long]
tests/integration/test_validation.py::test_create_422[done-not-bool]
tests/integration/test_validation.py::test_create_422[not-object]
tests/integration/test_validation.py::test_list_filters[-titles0]
tests/integration/test_validation.py::test_list_filters[?search=\u043c\u043e\u043b\u043e\u043a\u043e-titles1]
tests/integration/test_validation.py::test_list_filters[?done=true-titles2]
tests/integration/test_validation.py::test_list_filters[?done=false&limit=1&skip=1-titles3]
tests/integration/test_validation.py::test_note_1_per_user[1-olena-200]
tests/integration/test_validation.py::test_note_1_per_user[2-taras-404]
```

(вивід скорочено: прибрано `PASSED` і відсотки)

Порівняй назви. Для `test_create_422` назви задано в `ids=[...]`, тож вони короткі й зрозумілі. Для `test_list_filters` pytest склеїв їх із значень сам: кирилицю записав як `\u043c…`, а для списку взяв `titles1`. Коли тест упаде, перша назва одразу скаже, який випадок зламано.

Якщо впаде один рядок, решта продовжать перевірятися. Цикл `for` усередині одного тесту зупинився б на першій помилці.

## 5. Фабрика `make_note`

```python
@pytest.fixture
def make_note(client):
    """Фабрика: make_note("Хліб", done=True) → створена через API нотатка (dict)."""
    def make(title: str = "Нотатка", **fields) -> dict:
        response = client.post("/notes", json={"title": title, **fields})
        assert response.status_code == 201, response.text
        return response.json()

    return make


def test_twenty_notes_without_429(client, make_note) -> None:
    ids = [make_note(f"№{i}")["id"] for i in range(20)]
    assert len(ids) == 20
    assert len(client.get("/notes?limit=100").json()) == 23
```

Фікстура повертає **функцію**, тому тест сам вирішує, скільки нотаток і яких. `assert … , response.text` у фабриці: якщо створення зламається, у звіті буде тіло відповіді (наприклад, `422` з причиною), а не загадкове `KeyError: 'id'` у тесті.

## Підміна — не на все

`as_user` пропускає токен. Тому самі токени (підпис, `exp`, підробка) перевіряють тести `test_auth.py` з кроку 1, які йдуть через справжній `POST /token`. Правило таке: підмінюй те, що **не** перевіряєш у цьому тесті, і хоча б один тест має йти без підміни.

## Що спробувати

1. Прибери `app.dependency_overrides.clear()` з фікстури `app` і запусти `pytest -q`. Усі 48 зелені: файли з підміною йдуть **останніми** за абеткою. Тепер запусти `pytest -q tests/integration/test_validation.py tests/integration/test_auth.py`. У нас упали 4 тести `test_auth.py` (`assert 200 == 401`): Олена з попереднього файлу «протекла». Тест, що проходить лише в певному порядку, — найгірший вид помилки. Поверни `clear()`.
2. Додай до `test_list_filters` `ids=["all", "search", "done", "page"]` і подивись `pytest -v`.
3. Додай у таблицю `test_create_422` випадок `{"title": "Хліб", "content": 5}`. Яку `error_type` повертає Pydantic?
4. Напиши тест «Тарас створює нотатку через `as_user`, Олена її не бачить», використавши `make_note` і `as_user` двічі.
5. Підміни `get_current_user` на функцію, що кидає `HTTPException(403)`. Що отримає `GET /notes`?

## Django-проєкт уроку 41 ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../../lesson_41_auth_security/crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| запит «від користувача» без пароля | `self.client.force_login(user)`; `APIClient().force_authenticate(user)` (`hello_app/tests_auth.py`) | `app.dependency_overrides[get_current_user] = lambda: User(...)` |
| змінити налаштування на тест | `@override_settings(...)` / `with self.settings(...)` | `dependency_overrides` або `monkeypatch.setenv` |
| вимкнути throttle | `override_settings(REST_FRAMEWORK={...})` або `cache.clear()` у `setUp` (лічильники throttle — у кеші) | `dependency_overrides[limit_writes] = lambda: None` |
| дані для тесту | `setUp`: `User.objects.create_user(...)`, `services.create_note(...)` | фабрика `make_note`, дані з міграцій |
| таблиця випадків | `with self.subTest(case=...)` у циклі | `@pytest.mark.parametrize` |
| прибрати після тесту | Django відкочує транзакцію і повертає налаштування сам | `yield` + `dependency_overrides.clear()` у фікстурі |

Так виглядає `force_authenticate` у Django-проєкті уроку 41:

```python
# hello_app/tests_auth.py
def test_api_stranger_gets_404_owner_can_write(self):
    api = APIClient()
    api.force_authenticate(self.stranger)
    ...
    api.force_authenticate(self.owner)
```

## Документація простими словами

- FastAPI: [Тестування залежностей з підміною](https://fastapi.tiangolo.com/advanced/testing-dependencies/).
- pytest: [`parametrize`](https://docs.pytest.org/en/stable/how-to/parametrize.html), [фікстура-фабрика](https://docs.pytest.org/en/stable/how-to/fixtures.html#factories-as-fixtures), [`autouse`](https://docs.pytest.org/en/stable/how-to/fixtures.html#autouse-fixtures-fixtures-you-don-t-have-to-request), [порядок створення фікстур](https://docs.pytest.org/en/stable/reference/fixtures.html#fixture-instantiation-order).
- Django: [`force_login`](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#django.test.Client.force_login), [`override_settings`](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#django.test.override_settings), [DRF `force_authenticate`](https://www.django-rest-framework.org/api-guide/testing/#forcing-authentication).

## Тести

```bash
pytest -q
```

48 тестів: 31 з кроку 1, 6 у `test_overrides.py` і 11 у `test_validation.py` (три `parametrize`-таблиці).

## У книзі

[17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/) — ті самі кроки як історія.

## Далі

[Крок 3: покриття](../step_03_coverage/README.md). 48 тестів зелені. А чи є в коді рядки, яких не виконав жоден з них?
