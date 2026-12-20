# Крок 10. Залежності: спільний код для ендпоінтів

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 9](../step_09_validation_docs/README.md) · [Карта кроків](../README.md) · [Крок 11 →](../step_11_depends_chain/README.md)

**Що нового порівняно з [кроком 9](../step_09_validation_docs/README.md):** **залежності** `Depends` (`get_note_or_404`) і **модель параметрів** `Pagination` — і чим вони відрізняються.

Порівняй з попереднім кроком: у PyCharm виділи `../step_09_validation_docs/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes?search=&skip=&limit=` | список; `skip`, `limit` — модель параметрів `Pagination` | 200, 422 |
| `GET` | `/done?skip=&limit=` | лише виконані, та сама пагінація | 200, 422 |
| `GET` | `/notes/{note_id}` | нотатка з `get_note_or_404` | 200, 404, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_10_depends
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Проблеми кроку 9.**

1. `find_note(note_id)` треба викликати вручну в кожному ендпоінті з `{note_id}`. Забув в одному місці — там замість `404` буде `500`.
2. Правила `limit` (від 1 до 100) треба переписувати в кожному списку. Додаси другий список `/done` — копіюєш `Query(...)` ще раз.

Це **дві різні** проблеми, і FastAPI має для них **два різні** інструменти:

| Що треба | Інструмент | У цьому кроці |
|---|---|---|
| перед ендпоінтом щось **зробити**: знайти, перевірити, відкрити | **залежність** `Depends(функція)` | `get_note_or_404` |
| лише **зібрати** кілька параметрів запиту з правилами | **модель параметрів** `Annotated[Модель, Query()]` | `Pagination` |

### Рішення 1 — залежність

Залежність — це звичайна функція. Ендпоінт каже FastAPI: «перш ніж викликати мене, виклич цю функцію і дай мені її результат».

```python
def get_note_or_404(note_id: int) -> dict:
    if note_id not in NOTES:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return NOTES[note_id]

NoteDep = Annotated[dict, Depends(get_note_or_404)]     # скорочення

@app.get("/notes/{note_id}")
def get_note(note: NoteDep):
    return note          # нотатка вже знайдена
```

Як читати `Annotated[dict, Depends(get_note_or_404)]`: тип результату — `dict`, а отримати його — викликавши `get_note_or_404`.

Що робить FastAPI на запит `GET /notes/99`:

```text
1. маршрут GET /notes/{note_id} → ендпоінт get_note
2. get_note потребує note ← Depends(get_note_or_404)
3. get_note_or_404 потребує note_id → бере зі шляху: 99
4. get_note_or_404(99) → raise HTTPException(404)
5. get_note не викликається → клієнт отримує 404
```

### Рішення 2 — модель параметрів

Параметри сторінки лише **збираються** і **перевіряються** — нічого не роблять. Для цього не потрібна функція: досить моделі Pydantic, поля якої FastAPI бере з рядка запиту.

```python
class Pagination(BaseModel):
    skip: int = Field(0, ge=0, description="скільки нотаток пропустити")
    limit: int = Field(10, ge=1, le=100, description="скільки нотаток віддати (1–100)")

PageParams = Annotated[Pagination, Query()]     # Query(): поля — з рядка запиту

@app.get("/notes")
def list_notes(page: PageParams, search: str = ""):
    ...
    return result[page.skip:page.skip + page.limit]
```

Клієнт надсилає так само `?skip=1&limit=2` — окремими параметрами, без жодного `page` в адресі. Функція отримує один об'єкт `page` з полями `page.skip` і `page.limit`, і редактор підказує ці назви.

**Без `Query()` не можна:** `page: Pagination` FastAPI прочитав би з **тіла** запиту (крок 6), а в GET тіла немає.

### Звідки що береться

```text
GET    /notes          ← page: Pagination          ← ?skip=&limit=  (модель параметрів)
GET    /done           ← page: Pagination          ← ?skip=&limit=  (модель параметрів)
GET    /notes/{id}     ← note ← get_note_or_404    ← note_id        (шлях)
PATCH  /notes/{id}     ← note ← get_note_or_404    ← note_id        (шлях)   + тіло NoteUpdate
DELETE /notes/{id}     ← note ← get_note_or_404    ← note_id        (шлях)
```

У консолі сервера видно різницю: залежність має **свій рядок** (вона викликалась), а модель — ні, вона просто приходить готовою в параметрі ендпоінта:

```text
──► GET /notes?skip=1&limit=1
    ендпоінт list_notes(page=Pagination(skip=1, limit=1), search='')
◄── 200 GET /notes?skip=1&limit=1 · 4.1 мс

──► GET /notes/99
    залежність get_note_or_404(note_id=99)
◄── 404 GET /notes/99 · 1.4 мс

──► PATCH /notes/1   тіло: {"done": true}
    залежність get_note_or_404(note_id=1)
    ендпоінт update_note(changes=NoteUpdate(title=None, done=True), note={'id': 1, 'title': 'Купити молоко', 'done': False})
◄── 200 PATCH /notes/1 · 1.5 мс

──► GET /done?limit=0
◄── 422 GET /done?limit=0 · 0.9 мс   ← FastAPI відповів сам, наш код не викликався
```

Для `/notes/99` залежність викликалась, кинула 404, а рядка «ендпоінт» немає.

**Що спробувати:**

- http://127.0.0.1:8000/done?limit=0 → `422`: правило з `Pagination` працює в обох списках, описане один раз.
- http://127.0.0.1:8000/notes?skip=1&limit=1 → друга нотатка.
- http://127.0.0.1:8000/notes/99 → `404` від `get_note_or_404`; сам ендпоінт навіть не викликався.
- **DELETE /notes/99** у `/docs` → `404`, а не `500`, як було б із забутою перевіркою.
- `/docs` → у `GET /notes` окремі параметри `skip` і `limit` з описами: FastAPI розгорнув модель `Pagination`. У `DELETE /notes/{note_id}` є `note_id`, хоча у функції `delete_note` його немає: його попросила залежність.

**Правило:** параметри залежності FastAPI заповнює так само, як параметри ендпоінта — зі шляху, з рядка запиту, з тіла.

**У книзі:**

- [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/): спершу простий Python («ресурс передають ззовні»), потім [спільні параметри двох ендпоінтів](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#first)
- [Інтеграція з OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#openapi): чому `skip` і `limit` з'явились у `/docs`
- [Клас як залежність](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#class) і [перевірка без значення: `dependencies=[...]`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#decorator), [чотири рівні](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#levels): докладно — у [розділі нижче](#6-чотири-способи-оголосити-залежність)
- [Типові помилки із залежностями](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#mistakes)

## Залежності докладно

Розділ іде від проблеми до рішення: що було не так у кроці 9 → як це вирішити простим Python → що робить FastAPI → правила й типові помилки. Усі приклади й результати перевірені на коді.

### 1. Проблема: однаковий код у кожному ендпоінті

У [кроці 9](../step_09_validation_docs/main.py) кожен ендпоінт сам себе готує:

```python
@app.get("/notes")
def list_notes(..., limit: Annotated[int, Query(ge=1, le=100, description="...")] = 10):   # правила limit — тут
    ...

@app.get("/notes/{note_id}")
def get_note(note_id: int):
    return find_note(note_id)          # перевірка «чи є така» — вручну

@app.patch("/notes/{note_id}")
def update_note(note_id: int, changes: NoteUpdate):
    note = find_note(note_id)          # і тут
    ...

@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    find_note(note_id)                 # і тут
    del NOTES[note_id]
```

Що з цим не так:

| Проблема | Що станеться |
|---|---|
| Правила `limit` записані в кожному списку | додаси другий список (`/done`) — треба скопіювати `Query(...)`; змінив межу в одному місці — в іншому лишилась стара. Це розв'язує **не** залежність, а модель параметрів — див. [розділ 7](#7-залежність-чи-модель-параметрів) |
| `find_note` треба не забути викликати | забув у `delete_note` → `del NOTES[99]` кидає `KeyError` → клієнт отримує **500 Internal Server Error** замість 404 (перевірено) |
| Ендпоінт робить дві роботи | і готує дані (знайти нотатку, перевірити), і виконує дію (видалити) |

### 2. Спершу — простий Python

Є два способи отримати те, що потрібно функції:

```python
# 1. Функція сама дістає, що їй треба
def delete_note(note_id):
    note = find_note(note_id)          # сама шукає
    del NOTES[note["id"]]

# 2. Функція отримує готове ззовні
def delete_note(note):                 # нотатку вже хтось знайшов
    del NOTES[note["id"]]

note = find_note(1)                    # знайшов той, хто викликає
delete_note(note)
```

Другий спосіб чистіший: `delete_note` робить лише одне — видаляє. Але хтось мусить знайти нотатку **перед** викликом. Ендпоінти викликаємо не ми, а FastAPI. Отже, треба сказати FastAPI: «перед викликом знайди нотатку і передай її». Саме це і є залежність.

### 3. Що таке залежність — три частини

```python
# 1. Функція-залежність: звичайна функція, нічого особливого
def get_note_or_404(note_id: int) -> dict:
    if note_id not in NOTES:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return NOTES[note_id]

# 2. Скорочення: «dict, який треба отримати від get_note_or_404»
NoteDep = Annotated[dict, Depends(get_note_or_404)]

# 3. Ендпоінт просить готовий результат
@app.delete("/notes/{note_id}")
def delete_note(note: NoteDep):
    del NOTES[note["id"]]
```

| Частина | Що означає |
|---|---|
| `get_note_or_404` | що зробити перед ендпоінтом. Повертає значення — його отримає ендпоінт |
| `Depends(get_note_or_404)` | примітка для FastAPI: «цей параметр не з адреси і не з тіла — виклич функцію» |
| `Annotated[dict, ...]` | тип результату (`dict`) + примітка. Для редактора й перевірки типів це просто `dict` |
| `NoteDep = ...` | лише скорочення, щоб не писати `Annotated[...]` у кожному ендпоінті. Назва з `Dep` у кінці — домовленість |
| `note: NoteDep` | ендпоінт отримує **результат** функції, а не саму функцію |

**Важливо:** у `Depends` передаємо функцію **без дужок**: `Depends(get_note_or_404)`. Викликає її FastAPI — під час кожного запиту.

### 4. Що робить FastAPI

**Один раз, під час старту.** FastAPI читає підпис кожного ендпоінта, бачить `Depends(...)`, читає підпис залежності і складає план: «для `DELETE /notes/{note_id}` спершу виклич `get_note_or_404`, їй потрібен `note_id` зі шляху».

**На кожен запит** `DELETE /notes/2`:

```text
1. маршрут: DELETE /notes/{note_id} → ендпоінт delete_note
2. параметри залежності get_note_or_404: note_id ← шлях → "2" → int → 2
3. виклик get_note_or_404(note_id=2)
     ├─ повернула нотатку → 4
     └─ кинула HTTPException(404) → відповідь 404, ендпоінт НЕ викликається
4. виклик delete_note(note={...})
5. відповідь 204
```

У консолі сервера ці кроки видно (див. [Логи запитів](../README.md#логи-запитів-що-бачить-сервер)):

```text
──► DELETE /notes/2
    залежність get_note_or_404(note_id=2)
    ендпоінт delete_note(note={'id': 2, 'title': 'Вивчити FastAPI', 'done': False})
◄── 204 DELETE /notes/2 · 1.4 мс
```

### 5. Звідки залежність бере свої параметри

Звідти ж, звідки ендпоінт, — за тими самими правилами (крок 3, 5, 6):

| Параметр залежності | Звідки | Приклад у коді |
|---|---|---|
| ім'я є в шляху ендпоінта | зі шляху | `get_note_or_404(note_id: int)` ← `/notes/{note_id}` |
| простий тип, у шляху немає | з рядка запиту | `def current_page(page: int = 1)` ← `?page=2` |
| модель Pydantic | з тіла | залежність може сама прочитати тіло |
| `Header()` | із заголовка | `x_token: Annotated[str, Header()]` ← заголовок `X-Token` (приклад нижче) |
| `Depends(інша)` | результат іншої залежності | ланцюжок — [крок 11](../step_11_depends_chain/README.md) |

Наслідок: параметри залежності — це **параметри ендпоінта**. Тому в `/docs` у `DELETE /notes/{note_id}` видно `note_id`, хоча у функції `delete_note` його немає: FastAPI склав параметри з усіх залежностей.

**Ім'я має збігатися.** Якщо в шляху `{note_id}`, а залежність просить `id: int`, FastAPI не знайде `id` у шляху і шукатиме в рядку запиту → `422` з `loc: ["query", "id"]` (перевірено).

### 6. Чотири способи оголосити залежність

| Спосіб | Запис | Ендпоінт отримує значення? | Коли |
|---|---|---|---|
| параметр | `note: Annotated[dict, Depends(get_note_or_404)]` | так | потрібен результат |
| скорочення | `NoteDep = Annotated[...]`, потім `note: NoteDep` | так | та сама залежність у кількох ендпоінтах (так у цьому кроці) |
| у декораторі | `@app.get("/admin", dependencies=[TokenDep])` | ні | лише перевірка: пропустити або кинути помилку |
| функція, що створює об'єкт | `repo: Annotated[NoteRepository, Depends(get_repository)]` | так, готовий об'єкт | ендпоінту потрібен об'єкт класу (репозиторій, клієнт) |

**Перевірка без значення** — перевірено на тестовому застосунку:

```python
def check_token(x_token: Annotated[str, Header()]):
    if x_token != "secret":
        raise HTTPException(status_code=401, detail="bad token")

TokenDep = Annotated[None, Depends(check_token)]     # той самий псевдонім — і для параметра, і для dependencies=[...]

@app.get("/guard", dependencies=[TokenDep])
def guard():
    return "ok"
```

| Запит | Відповідь | Чи викликався ендпоінт |
|---|---|---|
| без заголовка | `422`, `loc: ["header", "x-token"]` | ні, і залежність теж ні |
| `X-Token: nope` | `401 bad token` | ні |
| `X-Token: secret` | `200 "ok"` | так |

**Об'єкт класу як залежність.** Коли ендпоінту потрібен об'єкт (репозиторій, клієнт іншого API), офіційна рекомендація — явна функція, яка цей об'єкт створює. Вона може сама просити свої залежності:

```python
class NoteRepository:
    def __init__(self, notes: dict[int, dict]):
        self.notes = notes

def get_repository() -> NoteRepository:
    return NoteRepository(NOTES)

RepoDep = Annotated[NoteRepository, Depends(get_repository)]

@app.get("/count")
def count(repo: RepoDep):
    return len(repo.notes)
```

Чому функція, а не `Depends()` з самим класом: видно, **звідки** береться кожен аргумент конструктора, і в тестах підміняється одна функція `get_repository`. Ти ще зустрінеш запис `Annotated[NoteRepository, Depends()]` (FastAPI викликає сам клас) — він працює, але тоді аргументи конструктора FastAPI бере з HTTP-запиту (з адреси чи тіла), і клієнт випадково може їх задати.

### 7. Залежність чи модель параметрів

| | Залежність | Модель параметрів |
|---|---|---|
| Запис | `Annotated[dict, Depends(get_note_or_404)]` | `Annotated[Pagination, Query()]` |
| Що це | функція, яку FastAPI **викликає** | модель, яку FastAPI **заповнює** з адреси |
| Може робити роботу (шукати, перевіряти доступ, відкривати ресурс) | так | ні — лише правила полів |
| Може кинути 404 / 401 | так | ні — лише 422 за правилами полів |
| Видно в консолі | свій рядок «залежність …» | ні, приходить готовою в параметрі ендпоінта |
| Приклад | `get_note_or_404`, `get_storage`, `check_token` | `Pagination`, фільтри пошуку |

Правило з офіційних рекомендацій FastAPI: **якщо функція лише збирає і перевіряє параметри — це модель параметрів, а не залежність.** Залежність — коли є робота.

Так само модель збирає заголовки чи cookies: `Annotated[Модель, Header()]`, `Annotated[Модель, Cookie()]`. Докладно — [Багато параметрів — одна модель](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-model).

### 8. Правила, які варто знати

**Порядок — як у підписі.** `def f(y: Annotated[str, Depends(b)], x: Annotated[str, Depends(a)])` → викликається `b`, потім `a`, потім ендпоінт (перевірено).

**Однакове ім'я — одне значення.** Якщо і залежність, і ендпоінт мають параметр `limit`, у `/docs` буде **один** `limit`, і обидві функції отримають те саме значення: `?limit=3` → `page(limit=3)` і `endpoint(limit=3)` (перевірено).

**Кеш у межах запиту.** Якщо одна залежність потрібна двічі в одному запиті, FastAPI викликає її **один раз** і віддає той самий результат обом. Вимкнути: `Depends(f, use_cache=False)` — тоді два виклики (перевірено). Між різними запитами кешу немає: кожен запит викликає залежність заново.

**`def` чи `async def`.** Як і для ендпоінтів: звичайний `def` — для коду, який чекає (файли, бібліотеки без async); FastAPI запустить його в окремому потоці. `async def` — коли всередині є `await`.

**Помилка в залежності зупиняє все.** `raise HTTPException(...)` у залежності → клієнт отримує цю помилку, ендпоінт і решта залежностей після неї не викликаються.

### 9. Типові помилки

| Помилка | Що станеться (перевірено) | Як правильно |
|---|---|---|
| `Depends(get_note_or_404())` — з дужками | падає вже під час запуску: `TypeError: '…' is not a callable object` | `Depends(get_note_or_404)` — передати функцію, не результат |
| `note: dict = get_note_or_404` — без `Depends` | FastAPI вважає параметр звичайним, відповідь **200 `{}`** — помилки немає, але й нотатки теж | `note: Annotated[dict, Depends(get_note_or_404)]` |
| ім'я параметра залежності ≠ ім'я в шляху | `422`, `loc: ["query", ...]` — FastAPI шукає параметр у рядку запиту | `{note_id}` у шляху ↔ `note_id: int` у залежності |
| залежність, яка лише повертає свої параметри (`return {"skip": skip, "limit": limit}`) | працює, але це зайва функція: FastAPI радить модель параметрів | `Annotated[Pagination, Query()]` |
| викликати залежність вручну всередині ендпоінта | працює, але перевірка знову «не забудь викликати», і FastAPI не покаже її параметри в `/docs` | просити результат через параметр |
| залежність повертає `None` замість помилки | ендпоінт отримає `None` і впаде далі з `500` | у залежності `raise HTTPException(...)`, а не `return None` |

### 10. Навіщо це в справжньому проєкті

| Задача | Залежність |
|---|---|
| знайти об'єкт або 404 | `get_note_or_404` (цей крок) |
| спільна пагінація, сортування | **не залежність**, а модель параметрів `Pagination` (цей крок) |
| дістати сховище / сесію бази | `get_storage` ([крок 11](../step_11_depends_chain/README.md)), сесія БД — урок 39 |
| хто робить запит (вхід, токен) | `get_current_user` → 401 |
| чи можна йому це робити | `require_admin` у `dependencies=[...]` → 403 |
| підмінити щось у тестах | `app.dependency_overrides[залежність] = заміна` ([крок 11](../step_11_depends_chain/README.md)) |

**Коли залежність не потрібна:** якщо код потрібен лише одному ендпоінту і не бере нічого із запиту — це звичайна функція, яку ендпоінт викликає сам.

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Залежності](https://fastapi.tiangolo.com/uk/tutorial/dependencies/)

- [Що таке «впровадження залежностей»](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#what-is-dependency-injection): твій код (ендпоінт) **оголошує**, що йому потрібно, а FastAPI **готує** це і передає. Корисно для спільного коду, перевірок доступу, з'єднань з базою.
- [Створи залежність](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#create-a-dependency-or-dependable): звичайна функція з такими самими параметрами, як у ендпоінта.
- [Оголоси залежність](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#declare-the-dependency-in-the-dependant): `Depends(функція)` — передаєш **саму функцію**, не викликаєш її. На кожен запит FastAPI викликає залежність з потрібними параметрами і передає результат у ендпоінт.
- [Спільні залежності з Annotated](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#share-annotated-dependencies): `NoteDep = Annotated[dict, Depends(get_note_or_404)]` один раз — і `note: NoteDep` у кожному ендпоінті.
- [async чи не async](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#to-async-or-not-to-async): залежність може бути `def` або `async def` — незалежно від того, який ендпоінт.
- [Інтеграція з OpenAPI](https://fastapi.tiangolo.com/uk/tutorial/dependencies/#integrated-with-openapi): параметри залежностей потрапляють у `/docs`.

### [Моделі параметрів запиту](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/)

- [Параметри запиту з моделлю Pydantic](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/#query-parameters-with-a-pydantic-model): `page: Annotated[Pagination, Query()]` — поля моделі приходять із рядка запиту. Так зроблено `Pagination` у цьому кроці.
- [Перевір документацію](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/#check-the-docs): у `/docs` поля моделі показані як окремі параметри.
- [Заборона зайвих параметрів](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/#forbid-extra-query-parameters): `model_config = {"extra": "forbid"}` — невідомий параметр (`?serch=`) дасть помилку замість тиші.

### [Залежності в декораторах](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/)

- [dependencies у декораторі](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/#add-dependencies-to-the-path-operation-decorator): `@app.get(..., dependencies=[TokenDep])` — залежність виконається, але значення ендпоінт не отримає. Для перевірок.
- [Можуть кидати помилки](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/#raise-exceptions) (`401`, `403`), а [повернене значення ігнорується](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/#return-values).
- [Для групи ендпоінтів](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/#dependencies-for-a-group-of-path-operations) — у `APIRouter` (крок 12); [для всього застосунку](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/#global-dependencies) — `FastAPI(dependencies=[...])`.

### [Класи як залежності](https://fastapi.tiangolo.com/uk/tutorial/dependencies/classes-as-dependencies/)

- [Що робить об'єкт залежністю](https://fastapi.tiangolo.com/uk/tutorial/dependencies/classes-as-dependencies/#what-makes-a-dependency): усе, що можна викликати (функція, клас). Ми в README радимо функцію, яка створює об'єкт: так видно, звідки беруться аргументи.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [9. зайві поля](../PYDANTIC.md#9-зайві-поля-ігнорувати-заборонити-дозволити), [7. правила `Field`](../PYDANTIC.md#7-правила-полів-field).

- `Pagination` — звичайна модель: [обмеження полів](https://docs.pydantic.dev/latest/concepts/fields/#field-constraints) `ge`/`le` перевіряє Pydantic.
- [Налаштування моделі](https://docs.pydantic.dev/latest/concepts/config/#configuration-on-pydantic-models): `model_config = {"extra": "forbid"}` — заборонити невідомі поля; помилка буде [`extra_forbidden`](https://docs.pydantic.dev/latest/errors/validation_errors/#extra_forbidden).

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 11](../step_11_depends_chain/README.md) — **ланцюжок залежностей**: що від чого залежить, `yield`, кеш, підміна в тестах. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
