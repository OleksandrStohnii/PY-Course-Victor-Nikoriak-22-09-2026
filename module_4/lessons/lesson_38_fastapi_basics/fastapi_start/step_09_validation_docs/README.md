# Крок 9. Правила і документація

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 8](../step_08_crud/README.md) · [Карта кроків](../README.md) · [Крок 10 →](../step_10_depends/README.md)

**Що нового порівняно з [кроком 8](../step_08_crud/README.md):** `Field`, `Query(ge=, le=)`, `summary`, `tags`, опис API.

Порівняй з попереднім кроком: у PyCharm виділи `../step_08_crud/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/health` | сервер працює (тег `system`) | 200 |
| `GET` | `/notes?search=&done=&limit=` | список, `limit` 1–100 | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити, `title` 1–100 символів | 201, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_09_validation_docs
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Правила для даних і описи для `/docs`:

| Що | Де в коді | Результат |
|---|---|---|
| `Field(min_length=1, max_length=100)` | поле моделі | порожня назва → `422` |
| `Query(ge=1, le=100)` | параметр запиту | `limit=0` → `422` |
| `description=`, `examples=` | `Field`, `Query` | підказки і приклади в `/docs` |
| `summary=`, `tags=` | декоратор | заголовок ендпоінта і група в `/docs` |
| `title=`, `description=`, `version=` | `FastAPI(...)` | опис усього API вгорі `/docs` |

**Що спробувати:**

- **POST /notes** з тілом `{"title": ""}` → `422 String should have at least 1 character`
- http://127.0.0.1:8000/notes?limit=0 → `422`
- http://127.0.0.1:8000/health → `{"status": "ok"}`
- `/docs` → ендпоінти згруповані (`notes`, `system`), у кожного короткий заголовок і опис. Розгорни **Schemas → NoteCreate**: там правила `minLength`, `maxLength` і приклад.

**Як записані правила в коді цього кроку:**

```python
def list_notes(
    search: Annotated[str, Query(max_length=50, description="шукати текст у назві")] = "",
    done: Annotated[bool | None, Query(description="true — виконані, false — невиконані")] = None,
    limit: Annotated[int, Query(ge=1, le=100, description="скільки нотаток віддати (1–100)")] = 10,
):
```

Тип і правила — всередині `Annotated[...]`, значення за замовчуванням — після `=`, як у звичайній функції Python. Так радять офіційна документація FastAPI і книга.

**Старий запис, який ти зустрінеш у чужому коді:** `limit: int = Query(10, ge=1, le=100)` — значення за замовчуванням передано першим аргументом у `Query`. Працює так само, але змішує «значення» і «правила» в одному місці. Обов'язковий параметр там писали як `Query(...)` — три крапки. У новому записі обов'язковий — просто без `= значення`.

## Як будувати параметр запиту з правилами: `Query`

У [кроці 5](../step_05_query_params/README.md#як-побудувати-рядок-запиту) параметр запиту мав лише тип: `limit: int = 10`. Тип перевіряє «чи це число», але не «чи це розумне число»: `?limit=-1` проходив і ламав результат. `Query(...)` додає правила.

### 1. Від типу до правил — той самий `limit`

| Етап | Запис | `?limit=-1` | `?limit=500` | `?limit=abc` |
|---|---|---|---|---|
| крок 5: лише тип | `limit: int = 10` | 200, неправильний результат | 200, усе | 422 |
| крок 9: тип + правила (так у коді) | `limit: Annotated[int, Query(ge=1, le=100)] = 10` | **422** | **422** | 422 |
| те саме, старий запис (у чужому коді) | `limit: int = Query(10, ge=1, le=100)` | **422** | **422** | 422 |

Як читати рекомендований запис — зліва направо:

```python
limit: Annotated[int, Query(ge=1, le=100, description="скільки нотаток віддати")] = 10
#      │         │    │      └─ правила й опис для /docs
#      │         │    └─ Query: «бери з рядка запиту»
#      │         └─ тип: на що перетворити текст з адреси
#      └─ Annotated: «тип + додаткові примітки»
#                                                                                 └─ значення за замовчуванням
```

### 2. Збери параметр за три запитання

1. **Який тип?** `int`, `str`, `bool`, `list[str]` → перша частина `Annotated[...]`.
2. **Обов'язковий?** Ні → допиши `= значення` в кінці. Так → нічого не пиши.
3. **Які межі?** Вибери з таблиці нижче і впиши в `Query(...)`.

### 3. Що можна вписати в `Query(...)`

Перевірено на тестовому застосунку:

| Аргумент | Для чого | Приклад | Порушення → 422 `type` |
|---|---|---|---|
| `ge=1` / `gt=0` | число ≥ / > | `?limit=0` | `greater_than_equal` |
| `le=100` / `lt=101` | число ≤ / < | `?limit=101` | `less_than_equal` |
| `min_length=2` | рядок не коротший | `?q=a` | `string_too_short` |
| `max_length=20` | рядок не довший | `?search=` + 21 символ | `string_too_long` |
| `pattern=r"^\d{4}-\d{2}-\d{2}$"` | рядок за шаблоном | `?day=вчора` | `string_pattern_mismatch` |
| `alias="q-text"` | ім'я в адресі інше, ніж у Python (дефіс у Python-імені не можна) | `?q-text=ab` | — |
| `description=`, `examples=` | лише документація в `/docs` | — | — |
| `deprecated=True` | `/docs` покаже параметр перекресленим | — | — |

Кілька значень одного параметра — тип `list[str]`: `?tag=a&tag=b` → `tag=['a', 'b']`. Без `list` береться лише останнє значення (див. крок 5).

### 4. Що спробувати в цьому кроці

| Адреса | Результат | Чому |
|---|---|---|
| `/notes?limit=1` | 200, одна нотатка | межа `ge=1` включна |
| `/notes?limit=100` | 200 | межа `le=100` включна |
| `/notes?limit=0` | 422 `greater_than_equal` | `ge=1` |
| `/notes?limit=101` | 422 `less_than_equal` | `le=100` |
| `/notes?limit=-1` | 422 | у кроці 5 тут було 200 і неправильний результат |

У консолі для `limit=0` немає рядка «ендпоінт»: правило перевірене до виклику функції.

У `/docs` → **GET /notes**: біля `limit` видно `minimum: 1`, `maximum: 100` і опис — правила з `Query` потрапили в документацію. Відкрий http://127.0.0.1:8000/openapi.json і знайди там `"minimum": 1`.

**У книзі:**

- [Правила для рядка запиту: `Query`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-validation)
- [Куди записати правила: `Annotated`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#annotated) і [старий запис, який ти ще зустрінеш](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#old-style)
- [OpenAPI: опис API з коду](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/): [що звідки береться](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/#mapping) в `/docs`
- [Валідатори і `computed_field`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/validators/): правила, складніші за `min_length`

### `PATCH` з `null`: валідатор `not_null`

Раніше (крок 8) тіло `PATCH {"title": null}` проходило перевірку — `title: str | None` дозволяє `None`, — а потім сервер падав з `500`. `None` у `NoteUpdate` означав і «поле не надіслали», і «надіслали `null`».

Тепер у `NoteUpdate` є **валідатор** — власна перевірка поля:

```python
@field_validator("title", "done")
@classmethod
def not_null(cls, value):
    if value is None:
        raise ValueError("не може бути null; щоб не змінювати поле, просто не надсилай його")
    return value
```

Якщо поле не надіслали, Pydantic бере значення за замовчуванням і валідатор **не викликає**. Якщо `null` прийшов у тілі — валідатор бачить `None` і відповідає `422` (перевірено, тест `test_step_09_patch_null_is_422`):

```text
{"title": null} → 422  loc: ['body', 'title']  msg: Value error, не може бути null; щоб не змінювати поле, просто не надсилай його
{"done": true}  → 200
```

Детально про валідатори — [довідник, §10](../PYDANTIC.md#10-власні-перевірки-валідатори).

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Параметри запиту та валідація рядків](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/)

- [Query всередині Annotated](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#add-query-to-annotated-in-the-q-parameter): `q: Annotated[str | None, Query(max_length=50)] = None` — тип і правила в `Annotated`, значення за замовчуванням — після `=`.
- [Старий спосіб: Query як значення за замовчуванням](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#alternative-old-query-as-the-default-value) — `q: str = Query(None, max_length=50)`. Документація радить новий запис і пояснює [переваги Annotated](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#advantages-of-annotated): функцію можна викликати як звичайну Python-функцію, значення за замовчуванням видно одразу.
- [Більше правил](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#add-more-validations): `min_length`, `max_length`, [pattern](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#add-regular-expressions) (регулярний вираз).
- [Обов'язкові параметри](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#required-parameters): просто не пиши значення за замовчуванням.
- [Кілька значень](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#query-parameter-list-multiple-values): `tag: Annotated[list[str] | None, Query()] = None` → `?tag=a&tag=b`.
- [Метадані](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#declare-more-metadata) (`title`, `description`), [псевдонім](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#alias-parameters) (`alias="item-query"`), [застарілий параметр](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/#deprecating-parameters) (`deprecated=True`).

### [Параметри шляху та валідація числових даних](https://fastapi.tiangolo.com/uk/tutorial/path-params-numeric-validations/)

- Числові межі однакові для `Query` і `Path`: `ge` (≥), `gt` (>), `le` (≤), `lt` (<). [Приклад](https://fastapi.tiangolo.com/uk/tutorial/path-params-numeric-validations/#number-validations-greater-than-and-less-than-or-equal): `limit` від 1 до 100 → `Query(ge=1, le=100)`.

### [Тіло — поля](https://fastapi.tiangolo.com/uk/tutorial/body-fields/)

- `Field(...)` — те саме, що `Query`, але для полів моделі: `title: str = Field(min_length=1, max_length=100)`. [Додаткова інформація](https://fastapi.tiangolo.com/uk/tutorial/body-fields/#add-extra-information): `description`, `examples` → у `/docs`.

### [Налаштування операції шляху](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/)

- [tags](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/#tags) — групи в `/docs`; [summary і description](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/#summary-and-description) — заголовок і опис ендпоінта; [опис з docstring](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/#description-from-docstring) — якщо `description` немає, FastAPI бере docstring функції; [deprecated](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/#deprecate-a-path-operation) — позначити ендпоінт застарілим.

### [Метадані та URL документації](https://fastapi.tiangolo.com/uk/tutorial/metadata/)

- [Метадані API](https://fastapi.tiangolo.com/uk/tutorial/metadata/#metadata-for-api): `FastAPI(title=..., description=..., version=...)` — шапка `/docs`. [Метадані тегів](https://fastapi.tiangolo.com/uk/tutorial/metadata/#metadata-for-tags): опис кожної групи. [URL документації](https://fastapi.tiangolo.com/uk/tutorial/metadata/#docs-urls): `/docs` і `/redoc` можна перенести або вимкнути.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [7. правила `Field`](../PYDANTIC.md#7-правила-полів-field), [10. валідатори](../PYDANTIC.md#10-власні-перевірки-валідатори), [8. як читати помилки](../PYDANTIC.md#8-помилки-перевірки-як-їх-читати).

- [Обмеження полів](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints): `Field(min_length=1, max_length=100)`, `ge`, `le` — повний список правил. Ті самі слова працюють у `Query(...)`.
- [Шаблон Annotated](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern): `title: Annotated[str, Field(min_length=1)]` — той самий запис, що в FastAPI.
- Помилки правил: [`string_too_short`](https://docs.pydantic.dev/latest/errors/validation_errors/#string_too_short), [`string_too_long`](https://docs.pydantic.dev/latest/errors/validation_errors/#string_too_long), [`greater_than_equal`](https://docs.pydantic.dev/latest/errors/validation_errors/#greater_than_equal), [`less_than_equal`](https://docs.pydantic.dev/latest/errors/validation_errors/#less_than_equal).
- [Валідатори](https://docs.pydantic.dev/latest/concepts/validators/#field-validators): власна перевірка поля функцією (`@field_validator`) — коли правил `Field` мало. У кроці не потрібно.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 10](../step_10_depends/README.md) — **залежності** `Depends`: спільна пагінація і `get_note_or_404`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
