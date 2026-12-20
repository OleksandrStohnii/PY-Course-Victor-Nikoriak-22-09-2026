# Крок 5. Параметри запиту

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 4](../step_04_not_found/README.md) · [Карта кроків](../README.md) · [Крок 6 →](../step_06_create/README.md)

**Що нового порівняно з [кроком 4](../step_04_not_found/README.md):** параметри запиту `?search=&done=&limit=`.

Порівняй з попереднім кроком: у PyCharm виділи `../step_04_not_found/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

## Файли

| Файл | Що в ньому |
|---|---|
| `main.py` | застосунок цього кроку: `app` і ендпоінти. Угорі docstring — що нового, як запустити, що спробувати |
| `request_log.py` | логи запитів у консоль uvicorn (однаковий у всіх кроках, розбирати не треба) |
| `pyproject.toml` | `[tool.fastapi] entrypoint` — що запускає `fastapi dev` |
| `requirements.txt` | залежності: `fastapi[standard]`, `httpx2`, `pytest` |
| `pytest.ini` | налаштування тестів: шукати в `tests/`, імпортувати `main` з цієї папки |
| `tests/test_main.py` | тести: перевіряють те, що обіцяє крок |

## Ендпоінти

| Метод | Шлях | Що робить | Відповіді |
|---|---|---|---|
| `GET` | `/notes?search=&done=&limit=` | пошук, фільтр, кількість | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_05_query_params
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Параметри функції, яких **немає** в шляху, FastAPI бере з рядка запиту після `?`. Значення за замовчуванням робить параметр необов'язковим:

```python
@app.get("/notes")
def list_notes(search: str = "", done: bool | None = None, limit: int = 10):
    ...
```

`done: bool | None = None` розрізняє три стани: `None` — фільтр не задано, `True` — лише виконані, `False` — лише невиконані.

**Що спробувати:**

- http://127.0.0.1:8000/notes?search=молоко → одна нотатка
- http://127.0.0.1:8000/notes?done=true → лише виконані (FastAPI розуміє також `1`, `yes`, `on`)
- http://127.0.0.1:8000/notes?done=false&limit=1 → кілька параметрів через `&`. Як будувати такі адреси — [нижче](#як-побудувати-рядок-запиту)
- http://127.0.0.1:8000/notes?limit=abc → `422`

У консолі видно, які значення отримала функція — і ті, яких не було в адресі (значення за замовчуванням):

```text
──► GET /notes?search=молоко&done=false
    ендпоінт list_notes(search='молоко', done=False, limit=10)
◄── 200 GET /notes?search=молоко&done=false · 3.0 мс
```

Рядок `"false"` з адреси став `False` (тип `bool`), а `limit=10` узявся із замовчування.

**Правило:** параметр функції є в шляху (`{note_id}`) → береться зі шляху; немає в шляху → з рядка запиту після `?`.

**У книзі:**

- [Параметри рядка запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query) і [обов'язковий, необов'язковий, так/ні](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#required)
- [Звідки береться кожен параметр](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#where-from)

## Як побудувати рядок запиту

Рядок запиту (query string) — це все, що в адресі стоїть після `?`. Його збирає **клієнт**: браузер, Swagger, Postman, Python-код. Сервер лише читає.

### 1. З чого складається адреса

```text
http://127.0.0.1:8000/notes?search=молоко&done=false&limit=2
└───────────┬───────┘└─┬──┘└──────────────┬────────────────┘
         сервер       шлях          рядок запиту
```

```text
?  search=молоко  &  done=false  &  limit=2
│  └─ ім'я=значення  │
│                    └─ & відділяє один параметр від наступного
└─ ? — початок рядка запиту, пишеться один раз
```

Маршрут обирається **лише за шляхом** `/notes`. Рядок запиту на вибір маршруту не впливає: `/notes`, `/notes?limit=2` і `/notes?search=молоко` — той самий ендпоінт `list_notes`.

### 2. Які імена можна писати: дивись на підпис функції

```python
@app.get("/notes")
def list_notes(search: str = "", done: bool | None = None, limit: int = 10):
```

Кожен параметр функції, якого немає в шляху, — це ім'я, яке можна поставити після `?`:

| Параметр функції | Ім'я в адресі | Тип: на що FastAPI перетворить текст | Немає в адресі → |
|---|---|---|---|
| `search: str = ""` | `search=` | `str` — рядок як є | `""` (не шукаємо) |
| `done: bool \| None = None` | `done=` | `bool` — `True` / `False` | `None` (фільтр не задано) |
| `limit: int = 10` | `limit=` | `int` — ціле число | `10` |

Значення за замовчуванням (`= ""`, `= None`, `= 10`) робить параметр **необов'язковим**: його можна не писати зовсім.

### 3. Будуємо крок за кроком

Завдання: «невиконані нотатки, де в назві є „ти“, не більше однієї».

| # | Що додаємо | Адреса | Що отримала функція (консоль) | Результат |
|---|---|---|---|---|
| 1 | нічого | `/notes` | `search='', done=None, limit=10` | id 1, 2, 3 |
| 2 | `?` і перший параметр | `/notes?search=ти` | `search='ти', done=None, limit=10` | 1, 2, 3 |
| 3 | `&` і другий | `/notes?search=ти&done=false` | `search='ти', done=False, limit=10` | 1, 2 |
| 4 | `&` і третій | `/notes?search=ти&done=false&limit=1` | `search='ти', done=False, limit=1` | 1 |

Порядок параметрів не важливий: `/notes?done=false&search=ти&limit=1` дасть те саме.

### 4. Як FastAPI перетворює текст на значення

В адресі все — текст. FastAPI дивиться на анотацію типу і перетворює. Не вдалося — `422`, і функція не викликається. Перевірено на цьому кроці:

| В адресі | Функція отримує | Відповідь |
|---|---|---|
| `search=молоко` | `search='молоко'` | 200 |
| `search=` (порожньо) | `search=''` | 200, усі нотатки |
| `done=true`, `done=1`, `done=yes`, `done=on` | `done=True` | 200 |
| `done=false`, `done=0`, `done=no`, `done=off` | `done=False` | 200 |
| `done=maybe` | — | **422** `bool_parsing` |
| `done=` (порожньо) | — | **422**: порожній рядок не є ні `true`, ні `false` |
| `limit=2` | `limit=2` (число, не рядок) | 200 |
| `limit=abc` | — | **422** `int_parsing` |
| `limit=-1` | `limit=-1` | 200, але **2 нотатки**: `result[:-1]` відрізає останню. Правила «від 1» ще немає — його додасть [крок 9](../step_09_validation_docs/README.md) |

Тіло помилки 422 каже, де і що не так:

```json
{"detail": [{"type": "int_parsing", "loc": ["query", "limit"],
             "msg": "Input should be a valid integer, unable to parse string as an integer", "input": "abc"}]}
```

`loc: ["query", "limit"]` — помилка в рядку запиту, у параметрі `limit`. Порівняй із кроком 3: там було `["path", "note_id"]`.

### 5. Дрібниці, на яких спотикаються

| Що | Приклад | Що буде |
|---|---|---|
| Ім'я з іншим регістром | `?SEARCH=молоко` | параметр не знайдено → `search=''`, усі нотатки. Імена чутливі до регістру |
| Невідомий параметр | `?foo=bar` | просто ігнорується, помилки немає |
| Помилка в імені | `?serch=молоко` | так само ігнорується — і фільтр «мовчки» не працює. Перевіряй у консолі, що отримала функція |
| Параметр двічі | `?limit=1&limit=2` | береться **останнє**: `limit=2` |
| Пробіл у значенні | `?search=купити молоко` | браузер сам перетворить на `купити%20молоко`; можна писати й `купити+молоко` — функція отримає `'купити молоко'` |
| Кирилиця | `?search=молоко` | браузер передає як `%D0%BC%D0%BE…` (URL-кодування), FastAPI розкодовує назад. У консолі ми показуємо вже розкодоване |
| Спецсимволи у значенні | `&`, `=`, `?`, `#` | їх треба кодувати (`&` → `%26`), інакше `&` почне новий параметр. Swagger, Postman і `httpx` кодують самі |

### 6. Де будувати рядок запиту

**Браузер** — пишеш адресу руками: `http://127.0.0.1:8000/notes?search=ти&done=false&limit=1`.

**Swagger `/docs`** — **GET /notes → Try it out**: для кожного параметра окреме поле (`search`, `done` — список `true`/`false`, `limit`). Заповни → **Execute**. Нижче Swagger покаже, яку адресу він зібрав (**Request URL**), і готову команду `curl`.

**Postman** — вкладка **Params**: рядок «Key / Value» на кожен параметр. Postman сам допише `?` і `&` в адресу. Зніми галочку — параметр зникне з адреси.

**Python** (`httpx`, так само `requests`) — словник замість ручного склеювання, кодування робиться саме:

```python
import httpx

response = httpx.get("http://127.0.0.1:8000/notes", params={"search": "ти", "done": False, "limit": 1})
print(response.url)       # http://127.0.0.1:8000/notes?search=%D1%82%D0%B8&done=false&limit=1
print(response.json())
```

**Термінал** — адресу обов'язково в лапках: без них `&` командний рядок сприйме як свій символ і відріже решту.

```powershell
curl.exe "http://127.0.0.1:8000/notes?done=false&limit=1"
```

(Linux / macOS: `curl "http://127.0.0.1:8000/notes?done=false&limit=1"`. У PowerShell 5 саме `curl.exe`: просто `curl` там — інша команда.)

### 7. Обов'язковий параметр запиту

Прибери значення за замовчуванням: `search: str` замість `search: str = ""`. Збережи файл і відкрий `/notes`:

```json
{"detail": [{"type": "missing", "loc": ["query", "search"], "msg": "Field required", "input": null}]}
```

Немає значення за замовчуванням → параметр обов'язковий, без нього — `422`. У `/docs` біля нього з'явиться `* required`. Поверни `= ""`.

| Як оголошено | Що це означає |
|---|---|
| `search: str` | обов'язковий |
| `search: str = ""` | необов'язковий, за замовчуванням порожній рядок |
| `done: bool \| None = None` | необов'язковий; `None` = «клієнт нічого не сказав» |

Як додати до параметра правила (`limit` від 1 до 100, довжина `search`) — [крок 9](../step_09_validation_docs/README.md): там `Query(...)`.

**У книзі:** [Параметри рядка запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query), [Обов'язковий, необов'язковий, так/ні](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#required), [Кілька значень одного параметра](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#list), [Багато параметрів — одна модель](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-model), [Анатомія HTTP-запиту](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/).

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Параметри запиту](https://fastapi.tiangolo.com/uk/tutorial/query-params/)

- Параметр функції, якого **немає** в шляху, FastAPI бере з рядка запиту після `?`. Пари `ім'я=значення` розділяє `&`.
- [Значення за замовчуванням](https://fastapi.tiangolo.com/uk/tutorial/query-params/#defaults): `limit: int = 10` — не прийшов `limit` в адресі → функція отримає `10`.
- [Необов'язкові параметри](https://fastapi.tiangolo.com/uk/tutorial/query-params/#optional-parameters): `done: bool | None = None` — «не задано» (`None`) відрізняється від `False`.
- [Перетворення типу](https://fastapi.tiangolo.com/uk/tutorial/query-params/#query-parameter-type-conversion): для `bool` підходять `true`, `1`, `on`, `yes` (і навпаки `false`, `0`, `off`, `no`) у будь-якому регістрі.
- [Кілька параметрів шляху і запиту](https://fastapi.tiangolo.com/uk/tutorial/query-params/#multiple-path-and-query-parameters): порядок у функції не важливий — FastAPI розпізнає параметри за іменами.
- [Обов'язкові параметри запиту](https://fastapi.tiangolo.com/uk/tutorial/query-params/#required-query-parameters): без значення за замовчуванням (`search: str`) параметр обов'язковий; немає в адресі → `422`.

### [Моделі параметрів запиту](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/)

- Коли параметрів запиту багато і вони однакові в кількох ендпоінтах, їх збирають в одну модель Pydantic. Так зробимо в кроці 10 з `skip` і `limit`.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [5. перетворення](../PYDANTIC.md#5-перетворення-що-pydantic-приймає-а-що--ні), [8. як читати помилки](../PYDANTIC.md#8-помилки-перевірки-як-їх-читати).

- [Таблиця перетворень](https://docs.pydantic.dev/latest/concepts/conversion_table/): чому для `bool` підходять `true`, `1`, `yes`, `on` — це правила Pydantic.
- Помилки з рядка запиту: `?done=maybe` → [`bool_parsing`](https://docs.pydantic.dev/latest/errors/validation_errors/#bool_parsing), `?limit=abc` → [`int_parsing`](https://docs.pydantic.dev/latest/errors/validation_errors/#int_parsing).

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 6](../step_06_create/README.md) — `POST`, тіло JSON, модель `NoteCreate`, статус 201. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
