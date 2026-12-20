# Крок 12. Справжній проєкт з кількох файлів

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 11](../step_11_depends_chain/README.md) · [Карта кроків](../README.md) · [news_hub →](../../news_hub/README.md)

**Що нового порівняно з [кроком 11](../step_11_depends_chain/README.md):** ті самі ендпоінти, розкладені на файли; ендпоінти нотаток — в `APIRouter`; сховище — одне на весь час роботи сервера (`scope="lifespan"`); тип відповіді — в анотації функції (`-> Note`).

Порівняй `notes_app/routers/notes.py` з `../step_09_validation_docs/main.py`: ендпоінти ті самі, змінилось, де лежить код і як він записаний.

## Файли

| Файл | Що в ньому |
|---|---|
| `notes_app/main.py` | застосунок: `app`, `/health`, `include_router` |
| `notes_app/routers/notes.py` | ендпоінти `/notes` — `APIRouter(prefix="/notes", tags=["notes"])` |
| `notes_app/schemas.py` | моделі: `NoteCreate`, `NoteUpdate`, `Note`, модель параметрів `Pagination` |
| `notes_app/storage.py` | зберігання: `NoteStorage` + залежність `get_storage` |
| `notes_app/dependencies.py` | залежності: `StorageDep` (`scope="lifespan"`), `get_note_or_404`, `NoteDep` |
| `notes_app/request_log.py` | логи запитів у консоль uvicorn |
| `requirements.txt`, `pytest.ini` | залежності й налаштування тестів |
| `tests/test_main.py` | тести: CRUD, «сховище створюється один раз», роутер і типи відповіді в `/openapi.json` |

## Ендпоінти

| Метод | Шлях | Що робить | Відповіді |
|---|---|---|---|
| `GET` | `/health` | сервер працює | 200 |
| `GET` | `/notes?search=&done=&skip=&limit=` | список | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити | 201, 422 |
| `PATCH` | `/notes/{note_id}` | змінити | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_12_project
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

`notes_app.main:app` читається так: «пакет `notes_app`, файл `main.py`, змінна `app`». Тому запускати треба з `step_12_project`, де лежить папка `notes_app`.

```text
step_12_project/
└── notes_app/
    ├── __init__.py
    ├── main.py           застосунок: app, /health, include_router
    ├── routers/
    │   ├── __init__.py
    │   └── notes.py      ендпоінти /notes: APIRouter
    ├── schemas.py        моделі: NoteCreate, NoteUpdate, Note, Pagination
    ├── storage.py        зберігання: NoteStorage + get_storage
    ├── dependencies.py   залежності: StorageDep (lifespan), get_note_or_404, NoteDep
    └── request_log.py    логи запитів у консоль
```

| Файл | Відповідає за | Звідки взявся |
|---|---|---|
| `main.py` | збирає застосунок: створює `app`, підключає роутери | `app = FastAPI(...)` кроку 9 |
| `routers/notes.py` | HTTP: адреси, методи, статуси, `summary` | ендпоінти кроку 9 |
| `schemas.py` | які дані приходять і йдуть | моделі кроку 9 + `Pagination` кроку 10 |
| `storage.py` | де і як лежать нотатки: клас `NoteStorage` з методами `list`, `get`, `create`, `update`, `delete` | словник `NOTES` + код з ендпоінтів |
| `dependencies.py` | що FastAPI робить перед ендпоінтом | залежності кроків 10–11 |

Хто кого імпортує:

```mermaid
flowchart LR
    main["main.py<br/>app, /health"] --> router["routers/notes.py<br/>ендпоінти /notes"]
    router --> deps["dependencies.py<br/>StorageDep, NoteDep"]
    router --> schemas["schemas.py<br/>моделі, Pagination"]
    deps --> storage["storage.py<br/>NoteStorage, get_storage"]
    storage --> schemas
```

Звідки що береться під час запиту:

| Ендпоінт | Залежності | Без залежностей |
|---|---|---|
| `GET /health` | — | — |
| `GET /notes` | `get_storage` | `page: Pagination` (модель параметрів), `search`, `done` |
| `GET /notes/{id}` | `get_note_or_404` ← `get_storage` | — |
| `POST /notes` | `get_storage` | тіло `NoteCreate` |
| `PATCH /notes/{id}` | `get_note_or_404` ← `get_storage` | тіло `NoteUpdate` |
| `DELETE /notes/{id}` | `get_note_or_404` ← `get_storage` | — |

### 1. `APIRouter`: ендпоінти однієї теми — в одному файлі

```python
# routers/notes.py
router = APIRouter(prefix="/notes", tags=["notes"])

@router.get("")                     # → GET /notes
def list_notes(...) -> list[Note]: ...

@router.get("/{note_id}")           # → GET /notes/{note_id}
def get_note(note: NoteDep) -> Note: ...
```

```python
# main.py
app = FastAPI(...)
app.include_router(notes.router)    # усі ендпоінти роутера — у застосунку
```

| Що | Де записано | Раніше (крок 9) |
|---|---|---|
| спільний початок адреси `/notes` | **один раз** у `APIRouter(prefix="/notes")` | у кожному декораторі |
| група в `/docs` | **один раз** у `APIRouter(tags=["notes"])` | `tags=["notes"]` у кожному декораторі |
| спільні залежності (наприклад, перевірка входу) | можна **один раз**: `APIRouter(dependencies=[TokenDep])` | — |

Додаси тему «користувачі» — новий файл `routers/users.py` і ще один рядок `app.include_router(users.router)`. `main.py` не росте.

### 2. Сховище на весь час роботи сервера: `scope="lifespan"`

У кроці 11 `get_storage` відкривалась і закривалась на **кожен** запит. Для словника в пам'яті це було лише для показу. Справжнє сховище (пул з'єднань з базою, HTTP-клієнт) створюють **один раз** — під час старту сервера:

```python
# storage.py
def get_storage():
    storage = NoteStorage()          # ① під час старту сервера
    try:
        yield storage                # ② той самий об'єкт — для всіх запитів
    finally:
        ...                          # ③ під час зупинки сервера

# dependencies.py
StorageDep = Annotated[NoteStorage, Depends(get_storage, scope="lifespan")]
```

| `scope` | Коли відкривається | Коли закривається | Де в курсі |
|---|---|---|---|
| (за замовчуванням) `"request"` | на кожен запит | після відповіді | крок 11 |
| `"function"` | на кожен запит | після ендпоінта, до відповіді | крок 11, таблиця |
| `"lifespan"` | **один раз** під час старту сервера | під час зупинки | цей крок |

У консолі uvicorn це видно (перевірено):

```text
INFO:     Waiting for application startup.
    залежність get_storage: створили сховище (старт сервера)
INFO:     Application startup complete.
...
──► GET /notes?skip=1&limit=1
    ендпоінт list_notes(page=Pagination(skip=1, limit=1), search='', done=None)
◄── 200 GET /notes?skip=1&limit=1 · 17.9 мс

──► DELETE /notes/99
    залежність get_note_or_404(note_id=99)
◄── 404 DELETE /notes/99 · 3.5 мс
...
INFO:     Waiting for application shutdown.
    залежність get_storage: закрили сховище (зупинка сервера)
```

Рядка `get_storage` біля запитів більше немає: сховище вже готове.

**У тестах** застосунок треба запустити так, як його запускає сервер: `with TestClient(app) as c:`. Без `with` lifespan-залежність не створиться. Підміну `app.dependency_overrides[get_storage] = ...` ставлять **до** `with` — тоді під час старту створиться тестове сховище (див. `test_step_12_storage_created_once`).

### 3. Тип відповіді — в анотації функції

Сховище тепер віддає моделі `Note`, а не словники. Тому ендпоінт пише тип відповіді звичайною анотацією Python:

```python
@router.get("/{note_id}", summary="Одна нотатка")
def get_note(note: NoteDep) -> Note:          # замість response_model=Note
    return note
```

FastAPI за анотацією `-> Note` так само перевіряє, фільтрує, документує (`/docs` → схема `Note`) і серіалізує відповідь. А редактор і перевірка типів тепер знають, що повертає функція.

`response_model=` потрібен, коли функція повертає **не те**, що бачить клієнт: як у [кроці 7](../step_07_response_model/README.md), де функція повертала словник з полем `secret`.

### 4. Пагінація — модель параметрів

`Pagination` з кроку 10 лежить у `schemas.py` поруч з іншими моделями: це модель, а не залежність (див. [крок 10, розділ 7](../step_10_depends/README.md#7-залежність-чи-модель-параметрів)).

```python
PageParams = Annotated[Pagination, Query()]

def list_notes(storage: StorageDep, page: PageParams, search: str = "", done: bool | None = None) -> list[Note]:
    return storage.list(search=search, done=done, skip=page.skip, limit=page.limit)
```

**Що спробувати:**

1. Пройди в `/docs` увесь CRUD з кроку 8 (`POST` → `GET` → `PATCH` → `DELETE` → `GET` = 404). Результат той самий, що в кроці 9.
2. Створи нотатку, потім `GET /notes` — вона там: сховище одне для всіх запитів.
3. Зупини сервер (`Ctrl+C`) і подивись на останні рядки консолі: «закрили сховище (зупинка сервера)».
4. `/docs`: усі ендпоінти `/notes` у групі `notes` — з роутера; у відповіді `GET /notes/{note_id}` схема `Note` — з анотації `-> Note`.

Логи підключені так само, як у кроках 1–11, лише модуль лежить усередині пакета: `notes_app/request_log.py`, імпорт `from .request_log import ...`.

Та сама будова — у [`news_hub`](../../news_hub/README.md): `api.py` ↔ `routers/notes.py`, `schemas.py` ↔ `schemas.py`, `store.py` ↔ `storage.py`; там залежності `get_store` і `get_scrapers` теж підмінюються в тестах.

У уроці 39 сховище в пам'яті заміниться на базу даних: `get_engine` з `scope="lifespan"` триматиме пул з'єднань, а окрема залежність на кожен запит (як у кроці 11) відкриватиме сесію. Роутер не зміниться — ні символу. Як саме — у [`notes_db`](../../../lesson_39_fastapi_sqlalchemy/notes_db/README.md): 4 кроки від сирого SQL до SQLAlchemy і Alembic.

**У книзі:**

- [Більший застосунок: `APIRouter`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/): історія «файл на тисячу рядків» і як його розділити
- [Лаба 8. APIRouter](https://nikoriakviktor.github.io/news_hub/labs/lab_08_api_routers/): практика
- [Архітектура News Hub](https://nikoriakviktor.github.io/news_hub/deep_dive/architecture/): та сама будова на більшому проєкті
- [Lifespan-залежності: `Depends(scope="lifespan")`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#lifespan-deps)
- [Модель відповіді](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-model): анотація `-> Модель` і `response_model`

### 5. Клієнт з Python: ноутбук `requests`

[`requests_notes.ipynb`](requests_notes.ipynb) — ті самі запити, що в `/docs`, але з програми на Python (бібліотека `requests`), до сервера, запущеного в терміналі:

| Аргумент `requests` | Куди кладе дані | Приклад |
|---|---|---|
| `params={...}` | в адресу: `?search=мол&limit=5` | `requests.get(url, params={"search": "мол"})` |
| `json={...}` | у тіло, JSON | `requests.post(url, json={"title": "Купити хліб"})` |

І чому «створити нотатку GET-запитом з `?title=`» не вийде (перевірено в ноутбуці):

| Спроба | Статус | Чому |
|---|---|---|
| `GET /notes?title=...` | `200`, нічого не створено | `GET` веде до `list_notes`, яка лише читає |
| `POST /notes?title=...` (`params=`) | `422`, `loc: ['body']`, `missing` | модель `NoteCreate` береться **з тіла** |
| `POST` з `data=` (форма) | `422`, `model_attributes_type` | чекали JSON, прийшла форма |
| `PUT /notes/1` | `405` | для `PUT` функції немає |
| `POST` з `json=` | `201` | так і задумано |

Там само — `PATCH` одного поля, `DELETE` з порожньою відповіддю `204`, `raise_for_status()` і таблиця «Django `request.GET` / `request.POST` ↔ FastAPI».

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Більші застосунки — кілька файлів](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/)

- [Приклад структури файлів](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#an-example-file-structure): пакет (папка з `__init__.py`), у ньому `main.py`, `dependencies.py`, папка `routers/`. Наш `notes_app` побудований так само.
- [APIRouter](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#apirouter) — «міні-`FastAPI`» для однієї теми: [операції шляху з APIRouter](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#path-operations-with-apirouter) пишуться так само, лише `@router.get` замість `@app.get`.
- [prefix, tags, dependencies](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#add-some-custom-tags-responses-and-dependencies) записують **один раз** у `APIRouter(...)` — вони діють на всі його ендпоінти.
- [Як працює імпорт](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#how-the-importing-works): `from .schemas import ...` — з того самого пакета, `from ..dependencies import ...` — з батьківського. Тому запускаємо `fastapi run` з папки над пакетом.
- [Підключи роутери](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#include-the-apirouters-for-users-and-items): `app.include_router(notes.router)` у `main.py`.
- [Перевір документацію](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/#check-the-automatic-api-docs): у `/docs` ендпоінти з усіх роутерів, згруповані за `tags`.

### [Залежності тривалості життя](https://fastapi.tiangolo.com/uk/advanced/lifespan/)

- [Спільний клієнт для всіх запитів](https://fastapi.tiangolo.com/uk/advanced/lifespan/#share-an-http-client-across-requests): ресурс, який дорого створювати (HTTP-клієнт, пул з'єднань з базою), створюють **один раз** — `Depends(..., scope="lifespan")`: код до `yield` — під час старту сервера, після — під час зупинки. Так зроблено `get_storage`.
- [Залежність для всього застосунку](https://fastapi.tiangolo.com/uk/advanced/lifespan/#run-a-dependency-for-the-whole-application): `FastAPI(dependencies=[Depends(init, scope="lifespan")])` — щось виконати під час старту, навіть якщо ніхто не просить результат.
- Про `scope` докладно — [Залежності з yield і scope](https://fastapi.tiangolo.com/uk/advanced/advanced-dependencies/#dependencies-with-yield-and-scope).

### [Модель відповіді — тип, що повертається](https://fastapi.tiangolo.com/uk/tutorial/response-model/#return-type-and-data-filtering)

- Коли функція повертає саму модель, тип відповіді пишуть анотацією: `def get_note(...) -> Note`. FastAPI за нею перевіряє, документує і перетворює відповідь, а редактор знає тип.

### [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/)

- [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient): викликає застосунок без сервера. [Розділення тестів](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests): тести — в окремому файлі, застосунок імпортують (`from notes_app.main import app`).
- Lifespan-залежності створюються лише коли застосунок «запущено»: `with TestClient(app) as client:`.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [14. кілька моделей і наслідування](../PYDANTIC.md#14-кілька-моделей-для-однієї-сутності-наслідування), [13. копія і `PATCH`](../PYDANTIC.md#13-копія-і-часткове-оновлення-patch), [12. словник / об'єкт → модель](../PYDANTIC.md#12-словник--json--обєкт--модель), [11. модель → словник / JSON](../PYDANTIC.md#11-модель--словник--json).

- [Моделі](https://docs.pydantic.dev/latest/concepts/models/) — `schemas.py`; [копія з оновленням](https://docs.pydantic.dev/latest/concepts/models/#model-copy) — `NoteStorage.update`; [exclude_unset](https://docs.pydantic.dev/latest/concepts/serialization/#as-parameters-to-the-serialization-methods) — `PATCH`.
- [Серіалізація](https://docs.pydantic.dev/latest/concepts/serialization/#serializing-data): сховище віддає моделі `Note`, а в JSON їх перетворює Pydantic за анотацією `-> Note`.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[`notes_db`](../../../lesson_39_fastapi_sqlalchemy/notes_db/README.md) (урок 39) — ті самі нотатки в базі даних: від сирого SQL до SQLAlchemy. Потім, як додатковий складніший проєкт, — [`news_hub`](../../news_hub/README.md). Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
