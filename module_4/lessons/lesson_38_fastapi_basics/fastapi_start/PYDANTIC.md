# Pydantic докладно

> Довідник до уроку 38. Повертайся до нього з будь-якого кроку, де є моделі: [6](step_06_create/README.md), [7](step_07_response_model/README.md), [8](step_08_crud/README.md), [9](step_09_validation_docs/README.md), [10](step_10_depends/README.md), [12](step_12_project/README.md). Карта уроку — [README.md](README.md).

**Pydantic** — бібліотека, яка перевіряє дані за типами. FastAPI сам дані не перевіряє: він віддає їх Pydantic. Тому все, що тут написано про моделі, працює і в ендпоінтах.

Кожен приклад нижче — справжній код: його запустили, і під ним — справжній вивід (Pydantic 2.14.4). Скопіюй будь-який приклад у файл `try.py` і запусти `python try.py` — побачиш те саме.

Офіційна документація: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (англійською). У FastAPI про моделі — [Тіло запиту](https://fastapi.tiangolo.com/uk/tutorial/body/), [Тіло — поля](https://fastapi.tiangolo.com/uk/tutorial/body-fields/), [Тіло — вкладені моделі](https://fastapi.tiangolo.com/uk/tutorial/body-nested-models/), [Додаткові моделі](https://fastapi.tiangolo.com/uk/tutorial/extra-models/), [Додаткові типи даних](https://fastapi.tiangolo.com/uk/tutorial/extra-data-types/), [Приклади в схемі](https://fastapi.tiangolo.com/uk/tutorial/schema-extra-example/).

## Зміст

0. [Як читати приклади](#як-читати-приклади)
1. [Де Pydantic у FastAPI](#1-де-pydantic-у-fastapi)
2. [Перша модель](#2-перша-модель)
3. [Обов'язкові й необов'язкові поля — усі варіанти](#3-обовязкові-й-необовязкові-поля--усі-варіанти)
4. [Типи полів — найчастіші](#4-типи-полів--найчастіші)
5. [Перетворення: що Pydantic приймає, а що — ні](#5-перетворення-що-pydantic-приймає-а-що--ні)
6. [Вкладені моделі і списки моделей](#6-вкладені-моделі-і-списки-моделей)
7. [Правила полів: `Field`](#7-правила-полів-field)
8. [Помилки перевірки: як їх читати](#8-помилки-перевірки-як-їх-читати)
9. [Зайві поля: ігнорувати, заборонити, дозволити](#9-зайві-поля-ігнорувати-заборонити-дозволити)
10. [Власні перевірки: валідатори](#10-власні-перевірки-валідатори)
11. [Модель → словник / JSON](#11-модель--словник--json)
12. [Словник / JSON / об'єкт → модель](#12-словник--json--обєкт--модель)
13. [Копія і часткове оновлення (`PATCH`)](#13-копія-і-часткове-оновлення-patch)
14. [Кілька моделей для однієї сутності: наслідування](#14-кілька-моделей-для-однієї-сутності-наслідування)
15. [Псевдоніми: `camelCase` у JSON, `snake_case` у Python](#15-псевдоніми-camelcase-у-json-snake_case-у-python)
16. [Обчислювані поля і незмінні моделі](#16-обчислювані-поля-і-незмінні-моделі)
17. [Як усе це виглядає у FastAPI](#17-як-усе-це-виглядає-у-fastapi)
18. [Старий Pydantic (v1) у чужому коді](#18-старий-pydantic-v1-у-чужому-коді)
19. [Типові помилки](#19-типові-помилки)

## Як читати приклади

Під кожним прикладом — блок **«Вивід»**: що надрукував цей код. Багато прикладів перевіряють дані допоміжною функцією `show_errors`: вона друкує або готову модель, або **всі** помилки — по одній у рядку: тип помилки, поле, пояснення. Скопіюй її на початок свого файлу, коли повторюєш приклади:

```python
from pydantic import ValidationError

def show_errors(model, data):
    """Перевірити дані: надрукувати модель або всі помилки."""
    try:
        print(repr(model.model_validate(data)))
    except ValidationError as e:
        for err in e.errors():
            print(f"{err['type']:<20} поле {err['loc']}: {err['msg']}")
```

## 1. Де Pydantic у FastAPI

```text
клієнт ── JSON ──► FastAPI ──► Pydantic: перевірити і перетворити ──► твоя функція отримує модель
                                   │
                                   └── не пройшло ──► 422 з переліком помилок (функція НЕ викликається)

твоя функція ── повертає модель / dict ──► Pydantic: відфільтрувати поля і перетворити на JSON ──► клієнт
```

| Де в ендпоінті | Що робить Pydantic | Крок уроку |
|---|---|---|
| `note: NoteCreate` (тіло) | читає JSON, перевіряє, дає готову модель | [6](step_06_create/README.md) |
| `-> Note` або `response_model=Note` | фільтрує відповідь, перетворює на JSON | [7](step_07_response_model/README.md), [12](step_12_project/README.md) |
| `note_id: int`, `limit: int = 10` (шлях, запит) | перетворює текст з адреси на число / bool | [3](step_03_path_params/README.md), [5](step_05_query_params/README.md) |
| `Query(ge=1, le=100)`, `Field(min_length=1)` | перевіряє правила | [9](step_09_validation_docs/README.md) |
| `Annotated[Pagination, Query()]` | збирає параметри запиту в модель | [10](step_10_depends/README.md) |
| `/docs` | бере схеми з моделей ([JSON Schema](https://docs.pydantic.dev/latest/concepts/json_schema/)) | усі |

## 2. Перша модель

Модель — клас, що наслідує `BaseModel`. Поля — анотації типів. Офіційно: [Models](https://docs.pydantic.dev/latest/concepts/models/), [Basic model usage](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage).

```python
from pydantic import BaseModel

class NoteCreate(BaseModel):
    title: str            # обов'язкове: значення за замовчуванням немає
    done: bool = False    # необов'язкове: не передали → False

note = NoteCreate(title="Купити молоко")
print(note)               # як модель виглядає
print(note.title)         # поле — через крапку
print(repr(note))         # те саме, що бачиш у логах кроків
```

Вивід:

```text
title='Купити молоко' done=False
Купити молоко
NoteCreate(title='Купити молоко', done=False)
```

**Що відбулося:** Pydantic перевірив, що `title` — рядок, а `done` не передали і поставив `False`. Помилки немає — значить, модель створена і всі поля правильного типу. **Це головна обіцянка Pydantic: якщо модель існує, дані в ній правильні.**

## 3. Обов'язкові й необов'язкові поля — усі варіанти

Офіційно: [Default values](https://docs.pydantic.dev/latest/concepts/fields/#default-values), [Mutable default values](https://docs.pydantic.dev/latest/concepts/fields/#mutable-default-values).

| Запис | Обов'язкове? | Може бути `None`? | Не передали → |
|---|---|---|---|
| `title: str` | так | ні | помилка `missing` |
| `done: bool = False` | ні | ні | `False` |
| `note: str \| None = None` | ні | так | `None` |
| `note: str \| None` | **так** | так | помилка `missing` — найчастіша плутанина |
| `tags: list[str] = []` | ні | ні | новий порожній список (окремий для кожної моделі) |
| `tags: list[str] = Field(default_factory=list)` | ні | ні | те саме, явніше |
| `created: datetime = Field(default_factory=datetime.now)` | ні | ні | час створення моделі |

```python
from datetime import datetime
from pydantic import BaseModel, Field, ValidationError

class Note(BaseModel):
    title: str
    done: bool = False
    comment: str | None = None
    due: str | None              # без "= None": ОБОВ'ЯЗКОВЕ, хоч і може бути None
    tags: list[str] = []
    created: datetime = Field(default_factory=datetime.now)

show_errors(Note, {"title": "Хліб"})                 # немає due
show_errors(Note, {"title": "Хліб", "due": None})    # due є, хоч і None
```

Вивід:

```text
missing              поле ('due',): Field required
Note(title='Хліб', done=False, comment=None, due=None, tags=[], created=datetime.datetime(2026, 12, 17, 16, 55, 16, 227865))
```

Порожній список за замовчуванням **безпечний** — у Pydantic кожна модель отримує свою копію (у звичайному Python-класі чи функції так робити не можна):

```python
a = Note(title="a", due=None)
b = Note(title="b", due=None)
a.tags.append("дім")
print(a.tags, b.tags)
```

Вивід:

```text
['дім'] []
```

## 4. Типи полів — найчастіші

Офіційно: [Standard library types](https://docs.pydantic.dev/latest/api/standard_library_types/). У FastAPI: [Додаткові типи даних](https://fastapi.tiangolo.com/uk/tutorial/extra-data-types/).

| Тип | Приклад значення в JSON | Що отримає Python |
|---|---|---|
| `str`, `int`, `float`, `bool` | `"Хліб"`, `3`, `2.5`, `true` | те саме |
| `list[str]` | `["дім", "покупки"]` | список рядків ([lists](https://docs.pydantic.dev/latest/api/standard_library_types/#lists)) |
| `dict[str, int]` | `{"молоко": 2}` | словник ([dictionaries](https://docs.pydantic.dev/latest/api/standard_library_types/#dictionaries)) |
| `datetime`, `date` | `"2026-12-17T10:30:00"`, `"2026-12-17"` | об'єкт дати ([datetime types](https://docs.pydantic.dev/latest/api/standard_library_types/#datetime-types)) |
| `Literal["low", "high"]` | `"low"` | лише одне з перелічених ([literals](https://docs.pydantic.dev/latest/api/standard_library_types/#literals)) |
| `Enum` | `"active"` | елемент переліку ([enums](https://docs.pydantic.dev/latest/api/standard_library_types/#enums)) |
| `UUID` | `"a8098c1a-…"` | об'єкт `UUID` ([uuid](https://docs.pydantic.dev/latest/api/standard_library_types/#uuid)) |
| інша модель | `{"name": "Оля"}` | модель — див. [розділ 6](#6-вкладені-моделі-і-списки-моделей) |

```python
from datetime import date, datetime
from enum import Enum
from typing import Literal
from pydantic import BaseModel, ValidationError

class Status(str, Enum):
    active = "active"
    archived = "archived"

class Task(BaseModel):
    title: str
    priority: Literal["low", "normal", "high"] = "normal"
    status: Status = Status.active
    due: date | None = None
    created: datetime
    tags: list[str] = []
    counts: dict[str, int] = {}

show_errors(Task, {
    "title": "Звіт",
    "priority": "high",
    "status": "archived",
    "due": "2026-12-31",
    "created": "2026-12-17T10:30:00",
    "tags": ["робота"],
    "counts": {"сторінок": "5"},
})
show_errors(Task, {"title": "Звіт", "priority": "urgent", "status": "deleted", "due": "31.12.2026", "created": "вчора"})
```

Вивід:

```text
Task(title='Звіт', priority='high', status=<Status.archived: 'archived'>, due=datetime.date(2026, 12, 31), created=datetime.datetime(2026, 12, 17, 10, 30), tags=['робота'], counts={'сторінок': 5})
literal_error        поле ('priority',): Input should be 'low', 'normal' or 'high'
enum                 поле ('status',): Input should be 'active' or 'archived'
date_from_datetime_parsing поле ('due',): Input should be a valid date or datetime, invalid character in year
datetime_from_date_parsing поле ('created',): Input should be a valid datetime or date, invalid character in year
```

Перша спроба: усе перетворилось — рядки стали датами, `"archived"` — елементом `Status`, `"5"` у словнику — числом `5`.

Друга — **чотири** помилки одразу: Pydantic перевіряє всі поля і повідомляє про все, а не зупиняється на першій.

## 5. Перетворення: що Pydantic приймає, а що — ні

За замовчуванням Pydantic **м'який**: якщо значення можна перетворити без втрат, він перетворить. Офіційно: [Conversion table](https://docs.pydantic.dev/latest/concepts/conversion_table/), [Data conversion](https://docs.pydantic.dev/latest/concepts/models/#data-conversion).

`TypeAdapter` — спосіб перевірити **одне значення** без моделі. Він зручний, щоб побачити правила:

```python
from datetime import date
from pydantic import TypeAdapter, ValidationError

def check(tp, value):
    try:
        result = TypeAdapter(tp).validate_python(value)
        print(f"{tp.__name__:<5} ← {value!r:<14} → {result!r}")
    except ValidationError as e:
        print(f"{tp.__name__:<5} ← {value!r:<14} → ПОМИЛКА {e.errors()[0]['type']}")

for v in ["7", 7.0, 7.5, "abc", True]:
    check(int, v)
for v in [3, "2.5", "abc"]:
    check(float, v)
for v in ["true", "yes", "on", "1", 1, "false", "no", "off", "0", 0, "maybe", 2]:
    check(bool, v)
for v in ["Хліб", 5, None]:
    check(str, v)
for v in ["2026-12-17", "17.12.2026"]:
    check(date, v)
```

Вивід:

```text
int   ← '7'            → 7
int   ← 7.0            → 7
int   ← 7.5            → ПОМИЛКА int_from_float
int   ← 'abc'          → ПОМИЛКА int_parsing
int   ← True           → 1
float ← 3              → 3.0
float ← '2.5'          → 2.5
float ← 'abc'          → ПОМИЛКА float_parsing
bool  ← 'true'         → True
bool  ← 'yes'          → True
bool  ← 'on'           → True
bool  ← '1'            → True
bool  ← 1              → True
bool  ← 'false'        → False
bool  ← 'no'           → False
bool  ← 'off'          → False
bool  ← '0'            → False
bool  ← 0              → False
bool  ← 'maybe'        → ПОМИЛКА bool_parsing
bool  ← 2              → ПОМИЛКА bool_parsing
str   ← 'Хліб'         → 'Хліб'
str   ← 5              → ПОМИЛКА string_type
str   ← None           → ПОМИЛКА string_type
date  ← '2026-12-17'   → datetime.date(2026, 12, 17)
date  ← '17.12.2026'   → ПОМИЛКА date_from_datetime_parsing
```

Що з цього варто запам'ятати:

- рядок з числом (`"7"`) → `int` — **так**; саме тому `note_id: int` працює з адресою `/notes/7`;
- `7.5` → `int` — **ні** (втратилась би частина), а `7.0` → так;
- `5` → `str` — **ні**: число не стає рядком саме собою;
- для `bool` — `true/false`, `yes/no`, `on/off`, `1/0`; усе інше — помилка;
- дата — лише у форматі `РРРР-ММ-ДД` (ISO 8601).

**Строгий режим** ([Strict mode](https://docs.pydantic.dev/latest/concepts/strict_mode/)) вимикає перетворення: `"7"` для `int` вже помилка. Вмикають для поля `Field(strict=True)` або для моделі `model_config = ConfigDict(strict=True)`. У параметрах шляху й запиту строгий режим не вмикай: там усе приходить текстом.

```python
from pydantic import BaseModel, ConfigDict, Field

class Soft(BaseModel):
    count: int

class StrictCount(BaseModel):
    count: int = Field(strict=True)

print(repr(Soft(count="7")))
try:
    StrictCount(count="7")
except ValidationError as e:
    print(e.errors()[0]["type"])
```

Вивід:

```text
Soft(count=7)
int_type
```

## 6. Вкладені моделі і списки моделей

Поле може мати тип іншої моделі або списку моделей — так описують JSON з вкладеними об'єктами. Офіційно: [Nested models](https://docs.pydantic.dev/latest/concepts/models/#nested-models). У FastAPI: [Тіло — вкладені моделі](https://fastapi.tiangolo.com/uk/tutorial/body-nested-models/#nested-models).

```python
from pydantic import BaseModel, ValidationError

class Author(BaseModel):
    name: str

class Comment(BaseModel):
    text: str
    likes: int = 0

class Note(BaseModel):
    title: str
    author: Author                  # один вкладений об'єкт
    comments: list[Comment] = []    # список об'єктів

show_errors(Note, {
    "title": "Хліб",
    "author": {"name": "Оля"},
    "comments": [{"text": "ок"}, {"text": "дякую", "likes": 2}],
})
show_errors(Note, {"title": "Хліб", "author": {}, "comments": [{"text": "ок"}, {"likes": "багато"}]})
```

Вивід:

```text
Note(title='Хліб', author=Author(name='Оля'), comments=[Comment(text='ок', likes=0), Comment(text='дякую', likes=2)])
missing              поле ('author', 'name'): Field required
missing              поле ('comments', 1, 'text'): Field required
int_parsing          поле ('comments', 1, 'likes'): Input should be a valid integer, unable to parse string as an integer
```

Подивись на `loc` помилок: `('comments', 1, 'text')` читається «у списку `comments`, елемент з індексом **1**, поле `text`». Так само FastAPI покаже клієнту, де саме помилка в глибоко вкладеному JSON.

Доступ — через крапки: `note.author.name`, `note.comments[0].text`.

Тіло запиту може бути й просто списком: `def create_many(notes: list[NoteCreate])` → клієнт надсилає `[{...}, {...}]` ([тіла зі списків](https://fastapi.tiangolo.com/uk/tutorial/body-nested-models/#bodies-of-pure-lists)).

## 7. Правила полів: `Field`

Тип каже «що це», `Field` додає «яким воно має бути». Офіційно: [Field constraints](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints), [The annotated pattern](https://docs.pydantic.dev/latest/concepts/fields/#the-annotated-pattern). У FastAPI: [Тіло — поля](https://fastapi.tiangolo.com/uk/tutorial/body-fields/).

| Для чого | Правило | Приклад | Помилка, якщо порушено |
|---|---|---|---|
| рядок | `min_length`, `max_length` | `Field(min_length=1, max_length=100)` | `string_too_short`, `string_too_long` |
| рядок | `pattern` (регулярний вираз) | `Field(pattern=r"^#[0-9a-f]{6}$")` | `string_pattern_mismatch` |
| число | `ge` ≥, `gt` >, `le` ≤, `lt` < | `Field(ge=1, le=100)` | `greater_than_equal`, `less_than_equal`… |
| число | `multiple_of` | `Field(multiple_of=5)` | `multiple_of` |
| список | `min_length`, `max_length` | `Field(max_length=5)` | `too_short`, `too_long` |
| документація | `description`, `examples`, `title` | `Field(description="назва")` | — (лише `/docs`) |

Ті самі слова (`ge`, `le`, `min_length`, `pattern`…) працюють у `Query(...)` і `Path(...)` FastAPI.

Два записи — **однакові**, обирай `Annotated` (так у FastAPI і в кроці 9):

```python
from typing import Annotated
from pydantic import BaseModel, Field, ValidationError

class NoteOld(BaseModel):
    title: str = Field(min_length=1, max_length=100)

class Note(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=100)]
    color: Annotated[str, Field(pattern=r"^#[0-9a-f]{6}$")] = "#ffffff"
    priority: Annotated[int, Field(ge=1, le=5)] = 3
    minutes: Annotated[int, Field(multiple_of=5)] = 0
    tags: Annotated[list[str], Field(max_length=3)] = []

show_errors(Note, {"title": "", "color": "red", "priority": 9, "minutes": 7, "tags": ["a", "b", "c", "d"]})
```

Вивід:

```text
string_too_short     поле ('title',): String should have at least 1 character
string_pattern_mismatch поле ('color',): String should match pattern '^#[0-9a-f]{6}$'
less_than_equal      поле ('priority',): Input should be less than or equal to 5
multiple_of          поле ('minutes',): Input should be a multiple of 5
too_long             поле ('tags',): List should have at most 3 items after validation, not 4
```

**Правило, яке повторюється, — винеси в псевдонім типу** і використовуй у кількох моделях:

```python
Title = Annotated[str, Field(min_length=1, max_length=100, description="Назва нотатки")]

class NoteCreate(BaseModel):
    title: Title

class NoteRename(BaseModel):
    new_title: Title

show_errors(NoteRename, {"new_title": ""})
```

Вивід:

```text
string_too_short     поле ('new_title',): String should have at least 1 character
```

**Як це видно в `/docs`** — правила і `examples` потрапляють у схему ([Field-level customization](https://docs.pydantic.dev/latest/concepts/json_schema/#field-level-customization); у FastAPI: [приклади](https://fastapi.tiangolo.com/uk/tutorial/schema-extra-example/#field-additional-arguments)):

```python
import json

class NoteCreate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=100, description="Назва нотатки", examples=["Купити молоко"])]
    done: bool = False

print(json.dumps(NoteCreate.model_json_schema(), ensure_ascii=False, indent=2))
```

Вивід:

```text
{
  "properties": {
    "title": {
      "description": "Назва нотатки",
      "examples": [
        "Купити молоко"
      ],
      "maxLength": 100,
      "minLength": 1,
      "title": "Title",
      "type": "string"
    },
    "done": {
      "default": false,
      "title": "Done",
      "type": "boolean"
    }
  },
  "required": [
    "title"
  ],
  "title": "NoteCreate",
  "type": "object"
}
```

## 8. Помилки перевірки: як їх читати

Якщо дані не підходять, Pydantic кидає `ValidationError`. Офіційно: [Error handling](https://docs.pydantic.dev/latest/concepts/models/#error-handling), [список усіх типів помилок](https://docs.pydantic.dev/latest/errors/validation_errors/).

```python
from pydantic import BaseModel, Field, ValidationError

class Note(BaseModel):
    id: int
    title: str = Field(min_length=1)

try:
    Note(id="abc", title="")
except ValidationError as e:
    print(e)                     # текст для людини
    print("---")
    for err in e.errors():       # список словників — те, що FastAPI віддає у 422
        print(err)
```

Вивід:

```text
2 validation errors for Note
id
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='abc', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/int_parsing
title
  String should have at least 1 character [type=string_too_short, input_value='', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/string_too_short
---
{'type': 'int_parsing', 'loc': ('id',), 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'abc', 'url': 'https://errors.pydantic.dev/2.14/v/int_parsing'}
{'type': 'string_too_short', 'loc': ('title',), 'msg': 'String should have at least 1 character', 'input': '', 'ctx': {'min_length': 1}, 'url': 'https://errors.pydantic.dev/2.14/v/string_too_short'}
```

Кожна помилка має поля:

| Поле | Що означає | Приклад |
|---|---|---|
| `type` | код помилки — однаковий завжди, зручно перевіряти в коді й тестах | `int_parsing` |
| `loc` | де помилка: шлях до поля | `('id',)`; у FastAPI ще й звідки: `["body", "id"]`, `["query", "limit"]` |
| `msg` | пояснення для людини (англійською) | `Input should be a valid integer…` |
| `input` | що прийшло насправді | `'abc'` |
| `ctx` | параметри правила (не завжди) | `{'min_length': 1}` |
| `url` | посилання на опис цієї помилки в документації Pydantic (FastAPI його не віддає) | `https://errors.pydantic.dev/…/int_parsing` |

Найчастіші `type`:

| `type` | Коли | Опис |
|---|---|---|
| `missing` | обов'язкового поля немає | [missing](https://docs.pydantic.dev/latest/errors/validation_errors/#missing) |
| `int_parsing`, `float_parsing`, `bool_parsing` | текст не перетворюється на число / bool | [int_parsing](https://docs.pydantic.dev/latest/errors/validation_errors/#int_parsing) |
| `string_type`, `int_type`… | зовсім не той тип (`5` замість рядка) | [string_type](https://docs.pydantic.dev/latest/errors/validation_errors/#string_type) |
| `string_too_short`, `string_too_long` | порушено `min_length` / `max_length` | [string_too_short](https://docs.pydantic.dev/latest/errors/validation_errors/#string_too_short) |
| `greater_than_equal`, `less_than_equal` | порушено `ge` / `le` | [greater_than_equal](https://docs.pydantic.dev/latest/errors/validation_errors/#greater_than_equal) |
| `literal_error`, `enum` | значення не з переліку | [literal_error](https://docs.pydantic.dev/latest/errors/validation_errors/#literal_error) |
| `extra_forbidden` | зайве поле при `extra="forbid"` | [extra_forbidden](https://docs.pydantic.dev/latest/errors/validation_errors/#extra_forbidden) |
| `value_error` | твій валідатор кинув `ValueError` | [value_error](https://docs.pydantic.dev/latest/errors/validation_errors/#value_error) |
| `json_invalid` | тіло — не JSON | [json_invalid](https://docs.pydantic.dev/latest/errors/validation_errors/#json_invalid) |

## 9. Зайві поля: ігнорувати, заборонити, дозволити

Що робити з полем, якого немає в моделі? Налаштування моделі — `model_config`. Офіційно: [Extra data](https://docs.pydantic.dev/latest/concepts/models/#extra-data), [Configuration](https://docs.pydantic.dev/latest/concepts/config/#configuration-on-pydantic-models).

| `extra=` | Зайве поле | Коли брати |
|---|---|---|
| `"ignore"` (за замовчуванням) | мовчки відкидається | майже завжди; так працює фільтрація відповіді (крок 7) |
| `"forbid"` | помилка `extra_forbidden` | щоб клієнт помітив друкарську помилку (`tittle` замість `title`) |
| `"allow"` | зберігається в моделі | рідко: коли структура наперед невідома |

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class Ignore(BaseModel):
    title: str

class Forbid(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str

class Allow(BaseModel):
    model_config = ConfigDict(extra="allow")
    title: str

data = {"title": "Хліб", "tittle": "опечатка"}
show_errors(Ignore, data)
show_errors(Forbid, data)
show_errors(Allow, data)
```

Вивід:

```text
Ignore(title='Хліб')
extra_forbidden      поле ('tittle',): Extra inputs are not permitted
Allow(title='Хліб', tittle='опечатка')
```

Для моделі параметрів запиту (крок 10) `extra="forbid"` ловить `?serch=` замість `?search=` — у FastAPI: [Заборона зайвих параметрів](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/#forbid-extra-query-parameters).

## 10. Власні перевірки: валідатори

Коли правил `Field` мало, пишеш функцію-перевірку. Офіційно: [Validators](https://docs.pydantic.dev/latest/concepts/validators/), [Raising validation errors](https://docs.pydantic.dev/latest/concepts/validators/#raising-validation-errors).

| Що треба | Чим | Приклад нижче |
|---|---|---|
| прибрати пробіли з усіх рядків | `ConfigDict(str_strip_whitespace=True)` — без коду | 10.1 |
| перевірити / змінити **одне поле** після перевірки типу | `@field_validator("поле")` | 10.2 |
| підготувати сире значення **до** перевірки типу | `@field_validator("поле", mode="before")` | 10.3 |
| перевірити **кілька полів разом** | `@model_validator(mode="after")` | 10.4 |

Валідатор кидає `ValueError("пояснення")` → Pydantic робить з нього помилку `value_error`, а FastAPI — відповідь `422`. Не кидай у валідаторі `HTTPException`: модель не знає про HTTP.

### 10.1. Без коду: налаштування моделі

```python
from pydantic import BaseModel, ConfigDict, ValidationError, field_validator, model_validator

class NoteCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)
    title: str

show_errors(NoteCreate, {"title": "   Хліб  "})
```

Вивід:

```text
NoteCreate(title='Хліб')
```

### 10.2. Одне поле: `@field_validator`

```python
class NoteCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("назва не може складатися з самих пробілів")
        return value.capitalize()      # що повернеш — те й буде в полі

show_errors(NoteCreate, {"title": "  купити хліб "})
show_errors(NoteCreate, {"title": "    "})
```

Вивід:

```text
NoteCreate(title='Купити хліб')
value_error          поле ('title',): Value error, назва не може складатися з самих пробілів
```

Валідатор після (`mode="after"`, за замовчуванням) отримує **вже перевірений тип**: тут `value` точно `str`.

### 10.3. До перевірки типу: `mode="before"`

```python
class NoteCreate(BaseModel):
    title: str
    tags: list[str] = []

    @field_validator("tags", mode="before")
    @classmethod
    def split_text(cls, value):
        if isinstance(value, str):             # прийшов рядок "дім, покупки"?
            return [t.strip() for t in value.split(",") if t.strip()]
        return value                            # інакше — нехай перевіряє Pydantic

show_errors(NoteCreate, {"title": "Хліб", "tags": "дім, покупки"})
show_errors(NoteCreate, {"title": "Хліб", "tags": ["дім"]})
```

Вивід:

```text
NoteCreate(title='Хліб', tags=['дім', 'покупки'])
NoteCreate(title='Хліб', tags=['дім'])
```

### 10.4. Кілька полів разом: `@model_validator`

```python
from datetime import date

class Trip(BaseModel):
    start: date
    end: date

    @model_validator(mode="after")
    def end_after_start(self):
        if self.end < self.start:
            raise ValueError("end має бути не раніше за start")
        return self                       # обов'язково повернути self

show_errors(Trip, {"start": "2026-12-20", "end": "2026-12-25"})
show_errors(Trip, {"start": "2026-12-20", "end": "2026-12-01"})
```

Вивід:

```text
Trip(start=datetime.date(2026, 12, 20), end=datetime.date(2026, 12, 25))
value_error          поле (): Value error, end має бути не раніше за start
```

`loc` тут порожній — `()`: помилка стосується **всієї моделі**, а не одного поля. У FastAPI це буде `["body"]`.

Те саме для одного поля можна записати без декоратора — `Annotated[str, AfterValidator(функція)]` ([Field after validator](https://docs.pydantic.dev/latest/concepts/validators/#field-after-validator)): зручно, коли одна перевірка потрібна в кількох моделях.

## 11. Модель → словник / JSON

FastAPI робить це сам, коли віддає відповідь. Тобі це потрібно, щоб зберегти модель (у словник, у базу) або злити з іншими даними. Офіційно: [Serialization](https://docs.pydantic.dev/latest/concepts/serialization/#serializing-data), [Field inclusion and exclusion](https://docs.pydantic.dev/latest/concepts/serialization/#field-inclusion-and-exclusion).

| Метод | Результат |
|---|---|
| `model_dump()` | словник Python (дати лишаються об'єктами `date`) |
| `model_dump(mode="json")` | словник, у якому все вже як у JSON (дати — рядки) |
| `model_dump_json()` | рядок JSON |
| `model_dump(exclude_unset=True)` | лише поля, які **передали** (основа `PATCH`) |
| `model_dump(exclude_none=True)` | без полів зі значенням `None` |
| `model_dump(exclude={"secret"})` / `include={"id", "title"}` | без цих полів / лише ці поля |

```python
from datetime import date
from pydantic import BaseModel

class Note(BaseModel):
    id: int
    title: str
    done: bool = False
    due: date | None = None
    secret: str = "hash"

note = Note(id=1, title="Хліб", due=date(2026, 12, 31))
print(note.model_dump())
print(note.model_dump(mode="json"))
print(note.model_dump_json())
print(note.model_dump(exclude={"secret"}))
print(note.model_dump(include={"id", "title"}))
print(Note(id=2, title="Сир").model_dump(exclude_none=True))
print(Note(id=2, title="Сир").model_dump(exclude_unset=True))
```

Вивід:

```text
{'id': 1, 'title': 'Хліб', 'done': False, 'due': datetime.date(2026, 12, 31), 'secret': 'hash'}
{'id': 1, 'title': 'Хліб', 'done': False, 'due': '2026-12-31', 'secret': 'hash'}
{"id":1,"title":"Хліб","done":false,"due":"2026-12-31","secret":"hash"}
{'id': 1, 'title': 'Хліб', 'done': False, 'due': datetime.date(2026, 12, 31)}
{'id': 1, 'title': 'Хліб'}
{'id': 2, 'title': 'Сир', 'done': False, 'secret': 'hash'}
{'id': 2, 'title': 'Сир'}
```

Останні два рядки — різні речі:

- `exclude_none` — прибрати поля, де **значення** `None`;
- `exclude_unset` — прибрати поля, які **не передали**, хоч би яке там значення за замовчуванням (`done=False` теж прибрано).

Розпакувати модель в аргументи іншої — `Note(id=3, **create.model_dump())`: так у кроці 6 нотатка-словник отримує `id` ([про `**model_dump()`](https://fastapi.tiangolo.com/uk/tutorial/extra-models/#about-user-in-model-dump)).

## 12. Словник / JSON / об'єкт → модель

Офіційно: [Validating data](https://docs.pydantic.dev/latest/concepts/models/#validating-data), [Arbitrary class instances](https://docs.pydantic.dev/latest/concepts/models/#arbitrary-class-instances).

| Звідки | Як | Де знадобиться |
|---|---|---|
| аргументи | `Note(id=1, title="Хліб")` | у своєму коді |
| словник | `Note.model_validate({...})` | дані зі словника `NOTES`, з файлу |
| рядок JSON | `Note.model_validate_json('{...}')` | відповідь іншого API, файл `.json` |
| об'єкт з атрибутами | `Note.model_validate(obj)` + `from_attributes=True` | рядок з бази (ORM) — урок 39 |

```python
from pydantic import BaseModel, ConfigDict, ValidationError

class Note(BaseModel):
    id: int
    title: str

print(repr(Note.model_validate({"id": 1, "title": "Хліб"})))
print(repr(Note.model_validate_json('{"id": 2, "title": "Сир"}')))

class NoteRow:                         # так виглядає рядок з бази: об'єкт з атрибутами
    def __init__(self, id, title):
        self.id, self.title = id, title

row = NoteRow(3, "Молоко")
try:
    Note.model_validate(row)
except ValidationError as e:
    print(e.errors()[0]["type"], "— звичайна модель не читає атрибути об'єкта")

class NoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str

print(repr(NoteOut.model_validate(row)))
```

Вивід:

```text
Note(id=1, title='Хліб')
Note(id=2, title='Сир')
model_type — звичайна модель не читає атрибути об'єкта
NoteOut(id=3, title='Молоко')
```

## 13. Копія і часткове оновлення (`PATCH`)

Офіційно: [Model copy](https://docs.pydantic.dev/latest/concepts/models/#model-copy). У FastAPI: [Часткові оновлення з PATCH](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#partial-updates-with-patch). У курсі: [крок 8](step_08_crud/README.md) (словник), [крок 12](step_12_project/README.md) (модель).

```python
from pydantic import BaseModel

class Note(BaseModel):
    id: int
    title: str
    done: bool = False

class NoteUpdate(BaseModel):          # для PATCH: усі поля необов'язкові
    title: str | None = None
    done: bool | None = None

stored = Note(id=1, title="Хліб")
changes = NoteUpdate.model_validate({"done": True})     # клієнт надіслав лише done

print(changes.model_dump())                    # НЕ так: title=None зітре назву
print(changes.model_dump(exclude_unset=True))  # так: лише надіслане
updated = stored.model_copy(update=changes.model_dump(exclude_unset=True))
print(repr(updated))
print(repr(stored))                            # оригінал не змінився
```

Вивід:

```text
{'title': None, 'done': True}
{'done': True}
Note(id=1, title='Хліб', done=True)
Note(id=1, title='Хліб', done=False)
```

**Обережно:** `model_copy(update=...)` **не перевіряє** нові значення. Тому дані для `update` мають пройти через модель (`NoteUpdate`), як вище — а не братись з сирого словника:

```python
broken = stored.model_copy(update={"done": "може"})
print(repr(broken))
```

Вивід:

```text
Note(id=1, title='Хліб', done='може')
```

## 14. Кілька моделей для однієї сутності: наслідування

Одна сутність «нотатка» — кілька моделей: що приходить при створенні, що при оновленні, що бачить клієнт, що лежить у сховищі. Спільні поля — у базовій моделі. У FastAPI: [Додаткові моделі](https://fastapi.tiangolo.com/uk/tutorial/extra-models/#reduce-duplication).

| Модель | Для чого | Поля |
|---|---|---|
| `NoteBase` | спільні поля | `title`, `done` |
| `NoteCreate(NoteBase)` | тіло `POST` | ті самі |
| `NoteUpdate` | тіло `PATCH` | усі необов'язкові — тому **не** наслідує `NoteBase` |
| `Note(NoteBase)` | відповідь клієнту | + `id` |
| `NoteInDB(Note)` | у сховищі | + `owner_password_hash` — клієнт не має бачити |

```python
from pydantic import BaseModel

class NoteBase(BaseModel):
    title: str
    done: bool = False

class NoteCreate(NoteBase):
    pass

class NoteUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

class Note(NoteBase):
    id: int

class NoteInDB(Note):
    owner_password_hash: str

stored = NoteInDB(id=1, title="Хліб", owner_password_hash="x9f…")
print(repr(stored))
print(repr(Note.model_validate(stored.model_dump())))    # те, що зробить response_model=Note
```

Вивід:

```text
NoteInDB(title='Хліб', done=False, id=1, owner_password_hash='x9f…')
Note(title='Хліб', done=False, id=1)
```

Остання строчка — саме те, що робить `response_model=Note` у [кроці 7](step_07_response_model/README.md): зайве поле відкидається, бо в `Note` його немає.

## 15. Псевдоніми: `camelCase` у JSON, `snake_case` у Python

Фронтенд на JavaScript часто чекає `createdAt`, а в Python прийнято `created_at`. Псевдонім — інша назва поля в JSON. Офіційно: [Field aliases](https://docs.pydantic.dev/latest/concepts/fields/#field-aliases), [Aliases](https://docs.pydantic.dev/latest/concepts/alias/), [генератори псевдонімів](https://docs.pydantic.dev/latest/concepts/alias/#using-alias-generators).

```python
from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel

class Note(BaseModel):
    note_id: int = Field(alias="noteId")
    title: str

n = Note.model_validate({"noteId": 1, "title": "Хліб"})
print(n.note_id)                       # у Python — snake_case
print(n.model_dump())                  # за замовчуванням — імена Python
print(n.model_dump(by_alias=True))     # як у JSON

class NoteCamel(BaseModel):            # псевдоніми для всіх полів одразу
    model_config = ConfigDict(alias_generator=to_camel, validate_by_name=True)
    note_id: int
    created_at: str

print(NoteCamel.model_validate({"noteId": 1, "createdAt": "сьогодні"}).model_dump(by_alias=True))
print(repr(NoteCamel(note_id=2, created_at="вчора")))   # validate_by_name: можна і так
```

Вивід:

```text
1
{'note_id': 1, 'title': 'Хліб'}
{'noteId': 1, 'title': 'Хліб'}
{'noteId': 1, 'createdAt': 'сьогодні'}
NoteCamel(note_id=2, created_at='вчора')
```

FastAPI у відповіді сам віддає поля **за псевдонімами** (`noteId`), а в `/docs` показує псевдоніми.

## 16. Обчислювані поля і незмінні моделі

**Обчислюване поле** — значення, яке рахується з інших полів і потрапляє в JSON. Офіційно: [computed_field](https://docs.pydantic.dev/latest/concepts/fields/#the-computed_field-decorator).

**Незмінна модель** (`frozen=True`) — після створення поля не можна змінити. Офіційно: [Faux immutability](https://docs.pydantic.dev/latest/concepts/models/#faux-immutability).

```python
from pydantic import BaseModel, ConfigDict, ValidationError, computed_field

class Note(BaseModel):
    title: str
    text: str = ""

    @computed_field
    @property
    def words(self) -> int:
        return len(self.text.split())

print(Note(title="План", text="купити хліб і сир").model_dump())

class Settings(BaseModel):
    model_config = ConfigDict(frozen=True)
    page_size: int = 10

s = Settings()
try:
    s.page_size = 50
except ValidationError as e:
    print(e.errors()[0]["type"])
```

Вивід:

```text
{'title': 'План', 'text': 'купити хліб і сир', 'words': 4}
frozen_instance
```

## 17. Як усе це виглядає у FastAPI

Один застосунок, у якому зібрано найчастіше: модель з правилами і валідатором у тілі, модель відповіді, параметр запиту з правилом. Запити — через `TestClient`, як у тестах кроків.

```python
import json
from typing import Annotated
from fastapi import FastAPI, Query
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field, field_validator

class NoteCreate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=100)]
    done: bool = False

    @field_validator("title")
    @classmethod
    def not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("назва не може складатися з самих пробілів")
        return value.strip()

class Note(NoteCreate):
    id: int

app = FastAPI()

@app.post("/notes", status_code=201)
def create_note(note: NoteCreate) -> Note:
    return Note(id=1, **note.model_dump())

@app.get("/notes")
def list_notes(limit: Annotated[int, Query(ge=1, le=100)] = 10) -> list[Note]:
    return []

client = TestClient(app)

def call(method, url, **kw):
    r = client.request(method, url, **kw)
    print(f"{method} {url} {kw.get('json', kw.get('content', ''))} → {r.status_code}")
    print("   ", json.dumps(r.json(), ensure_ascii=False))

call("POST", "/notes", json={"title": "  Хліб "})
call("POST", "/notes", json={"title": "   "})
call("POST", "/notes", json={"done": "maybe"})
call("POST", "/notes", content="{не json", headers={"Content-Type": "application/json"})
call("GET", "/notes?limit=0")
```

Вивід:

```text
POST /notes {'title': '  Хліб '} → 201
    {"title": "Хліб", "done": false, "id": 1}
POST /notes {'title': '   '} → 422
    {"detail": [{"type": "value_error", "loc": ["body", "title"], "msg": "Value error, назва не може складатися з самих пробілів", "input": "   ", "ctx": {"error": {}}}]}
POST /notes {'done': 'maybe'} → 422
    {"detail": [{"type": "missing", "loc": ["body", "title"], "msg": "Field required", "input": {"done": "maybe"}}, {"type": "bool_parsing", "loc": ["body", "done"], "msg": "Input should be a valid boolean, unable to interpret input", "input": "maybe"}]}
POST /notes {не json → 422
    {"detail": [{"type": "json_invalid", "loc": ["body", 1], "msg": "JSON decode error", "input": {}, "ctx": {"error": "Expecting property name enclosed in double quotes"}}]}
GET /notes?limit=0  → 422
    {"detail": [{"type": "greater_than_equal", "loc": ["query", "limit"], "msg": "Input should be greater than or equal to 1", "input": "0", "ctx": {"ge": 1}}]}
```

Що видно:

- успіх: валідатор прибрав пробіли, відповідь — модель `Note` з `id`;
- `loc` у FastAPI починається з того, **звідки** прийшли дані: `"body"`, `"query"`, `"path"`, `"header"`;
- помилки всіх полів — в одній відповіді (третій запит: і `title`, і `done`);
- текст `ValueError` з валідатора дійшов до клієнта: `"Value error, назва не може…"`;
- зламаний JSON — `json_invalid`, функція навіть не викликалась.

Хочеш свій формат відповіді `422` — [Перевизначення виключень валідації запиту](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#override-request-validation-exceptions).

## 18. Старий Pydantic (v1) у чужому коді

У статтях і старих проєктах часто Pydantic 1. Код виглядає схоже, але назви інші. Офіційно: [Migration guide](https://docs.pydantic.dev/latest/migration/#migration-guide).

| Pydantic 1 (старе) | Pydantic 2 (у нас) |
|---|---|
| `note.dict()` | `note.model_dump()` |
| `note.json()` | `note.model_dump_json()` |
| `Note.parse_obj(data)` | `Note.model_validate(data)` |
| `Note.parse_raw(text)` | `Note.model_validate_json(text)` |
| `note.copy(update=...)` | `note.model_copy(update=...)` |
| `Note.schema()` | `Note.model_json_schema()` |
| `class Config: orm_mode = True` | `model_config = ConfigDict(from_attributes=True)` |
| `class Config: extra = "forbid"` | `model_config = ConfigDict(extra="forbid")` |
| `@validator("title")` | `@field_validator("title")` |
| `@root_validator` | `@model_validator(mode=...)` |
| `Field(regex=...)` | `Field(pattern=...)` |
| `Optional[str]` | `str \| None` (старе теж працює) |

Старі методи (`.dict()`, `.json()`…) у Pydantic 2 ще працюють, але з попередженням `PydanticDeprecatedSince20` — у новому коді їх не пиши.

## 19. Типові помилки

| Що написали | Що станеться | Як правильно |
|---|---|---|
| `comment: str \| None` | поле **обов'язкове**: без нього — `missing` | `comment: str \| None = None` |
| `PATCH` з `changes.model_dump()` | поля, яких не надсилали, стануть `None` і зітруть старі значення | `model_dump(exclude_unset=True)` ([розділ 13](#13-копія-і-часткове-оновлення-patch)) |
| `model_copy(update=сирий_словник)` | у моделі опиниться неперевірене значення | спершу провести дані через модель |
| поле в JSON `tittle` замість `title` | мовчки відкинуто → `missing` для `title` або тихе значення за замовчуванням | `extra="forbid"`, якщо важливо ([розділ 9](#9-зайві-поля-ігнорувати-заборонити-дозволити)) |
| `@field_validator` без `return` | поле стане `None` — навіть якщо тип `str` | завжди `return value` |
| `@model_validator(mode="after")` без `return self` | попередження `UserWarning` при кожному створенні моделі | `return self` |
| `raise HTTPException` у валідаторі | модель «знає» про HTTP; поза FastAPI не працює | `raise ValueError(...)` → FastAPI сам дасть `422` |
| одна модель на все (з `id` і `password_hash`) | клієнт може передати `id`, а у відповідь піде хеш | окремі моделі ([розділ 14](#14-кілька-моделей-для-однієї-сутності-наслідування)) |
| `.dict()`, `orm_mode`, `@validator` з чужої статті | попередження або помилка | назви Pydantic 2 ([розділ 18](#18-старий-pydantic-v1-у-чужому-коді)) |
| `Field(strict=True)` у параметрі запиту | завжди помилка: з адреси все приходить текстом | строгий режим — лише для JSON-тіла |

**У книзі:** [Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/).
