# Крок 2. Той самий SQL через SQLAlchemy: `engine` і `text()`

> Частина [`notes_db`](../README.md). [← Крок 1](../step_01_sqlite_raw/README.md) · [Карта кроків](../README.md) · [Крок 3 →](../step_03_orm/README.md)

**Що нового порівняно з [кроком 1](../step_01_sqlite_raw/README.md):** з базою говоримо через бібліотеку **SQLAlchemy**: адреса бази — один рядок `DATABASE_URL`, з'єднання беруться з **пулу**, параметри — іменовані (`:title` замість `?`). Сам SQL — **той самий**.

**Що не змінилось:** `routers/notes.py`, `schemas.py` — ні символу; `dependencies.py` — лише коментарі.

## Проблема: SQL прив'язаний до однієї бази

Код кроку 1 працює лише з SQLite: `sqlite3.connect(...)`, знаки `?`, `cursor.lastrowid`. Справжній проєкт на сервері зазвичай працює з **PostgreSQL**. У нього інший драйвер (`psycopg`), інші знаки параметрів (`%s`), інший спосіб дізнатися новий id.

> **🔮 Подумай.** Що доведеться змінити в кроці 1, щоб перейти на PostgreSQL?
>
> <details><summary>Відповідь</summary>
>
> Майже весь `db.py` і `storage.py`: підключення, кожен знак `?` → `%s`, `lastrowid` → `RETURNING id`, `INTEGER PRIMARY KEY AUTOINCREMENT` → `SERIAL` чи `GENERATED ... AS IDENTITY`. Плюс відкривати з'єднання з сервером бази на **кожен** запит — повільно: це мережа, вхід, перевірка пароля.
> </details>

SQLAlchemy — шар між твоїм кодом і драйвером бази. Він бере на себе підключення, пул з'єднань і формат параметрів. Як `DATABASES` у Django: змінив налаштування — змінилась база.

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/db.py` | `get_engine` (`scope="lifespan"`) замість `init_db`; `get_connection` бере з'єднання з пулу |
| `notes_app/storage.py` | той самий SQL у `text(...)`; `:title` замість `?`; `INSERT ... RETURNING` |
| `notes_app/request_log.py` | `log_sql(engine)` — через події SQLAlchemy; параметри друкуються **окремо** |
| `requirements.txt` | + `sqlalchemy` |
| `tests/test_main.py` | ті самі тести; база — через `DATABASE_URL` |

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

Встанови нову бібліотеку (у те саме середовище) і запусти з папки `step_02_engine_text`:

```bash
pip install -r requirements.txt
```

```bash
fastapi dev
```

## 1. `engine`: одна адреса — і база будь-яка

```python
def get_engine() -> Iterator[Engine]:                      # ОДИН раз під час старту
    url = os.environ.get("DATABASE_URL", "sqlite:///notes.db")
    engine = create_engine(url)
    with engine.begin() as conn:                           # транзакція; COMMIT наприкінці блоку
        conn.execute(CREATE_TABLE)
        ...                                                # перші нотатки, якщо таблиця порожня
    try:
        yield engine
    finally:
        engine.dispose()                                   # під час зупинки: закрити всі з'єднання

EngineDep = Annotated[Engine, Depends(get_engine, scope="lifespan")]
```

Адреса бази складається з частин:

```text
sqlite:///notes.db                                    файл notes.db поруч
postgresql+psycopg://user:password@localhost:5432/notes   PostgreSQL на сервері
└──┬─────┘ └──┬──┘   └──────┬─────┘ └───┬───┘ └┬┘ └─┬─┘
   база    драйвер       вхід        хост   порт  назва бази
```

**`engine`** — це не з'єднання, а **фабрика з'єднань з пулом**. Перший запит відкриває з'єднання, а після відповіді воно не закривається, а повертається в пул. Наступний запит бере вже відкрите.

| | Крок 1 | Крок 2 |
|---|---|---|
| один раз під час старту | `init_db`: таблиця | `get_engine`: engine, таблиця |
| на кожен запит | `sqlite3.connect(...)` — **нове** з'єднання | `engine.connect()` — з'єднання **з пулу** |
| після відповіді | `conn.close()` — закрити | повернути в пул |
| під час зупинки | — | `engine.dispose()` — закрити всі |

Ось чому в кроці 12 сховище було `scope="lifespan"`: дорогий ресурс (тут — пул) створюють один раз, а дешевий (з'єднання з пулу) — на запит.

```python
def get_connection(engine: EngineDep) -> Iterator[Connection]:     # НА КОЖЕН запит
    with engine.connect() as conn:
        yield conn
```

## 2. `text()` і іменовані параметри

SQL той самий, змінилось лише оформлення:

```python
# крок 1
self.conn.execute("SELECT id, title, done FROM notes WHERE id = ?", (note_id,))
# крок 2
self.conn.execute(text("SELECT id, title, done FROM notes WHERE id = :id"), {"id": note_id})
```

| Крок 1 (`sqlite3`) | Крок 2 (SQLAlchemy) | Що дає |
|---|---|---|
| `"... WHERE id = ?"` | `text("... WHERE id = :id")` | параметр має **ім'я** — не треба рахувати знаки `?` |
| `(note_id,)` — кортеж | `{"id": note_id}` — словник | можна передати `model.model_dump()` одразу |
| `row["title"]` | `.mappings()` → `row["title"]` | рядок як словник |
| `.fetchone()` | `.first()`, `.one()`, `.scalar_one()` | `.one()` кине помилку, якщо рядків не рівно один |
| `cursor.lastrowid` | `INSERT ... RETURNING id, title, done` | база віддає новий рядок одразу; працює і в PostgreSQL |
| `conn.commit()` | `conn.commit()` | так само |

Зручність словника — в `update`: модель `Note` вже має поля `id`, `title`, `done`, тож їх можна передати цілим словником:

```python
note = self.get(note_id).model_copy(update=changes)
self.conn.execute(text("UPDATE notes SET title = :title, done = :done WHERE id = :id"), note.model_dump())
```

## 3. Що видно в консолі: параметри — окремо

Тепер лог друкує SQL **так, як його отримує база**: знаки `?` і окремо параметри. Справжній лог:

```text
    залежність get_engine: створюємо engine під час старту сервера
    адреса бази(url='sqlite:///notes.db')
    SQL  CREATE TABLE IF NOT EXISTS notes ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 )
    SQL  SELECT COUNT(*) FROM notes
    SQL  INSERT INTO notes (title, done) VALUES (?, ?)   параметри: [('Купити молоко', False), ('Вивчити FastAPI', False), ('Подзвонити мамі', True)]
    SQL  COMMIT
INFO:     Application startup complete.

──► GET /notes?search=мол
    залежність get_connection: взяли з'єднання з пулу
    ендпоінт list_notes(page=Pagination(skip=0, limit=10), search='мол', done=None)
    SQL  SELECT id, title, done FROM notes WHERE title LIKE ? ORDER BY id LIMIT ? OFFSET ?   параметри: ('%мол%', 10, 0)
◄── 200 GET /notes?search=мол · 19.5 мс
    залежність get_connection: повертаємо з'єднання в пул

──► POST /notes   тіло: {"title": "Купити хліб"}
    залежність get_connection: взяли з'єднання з пулу
    ендпоінт create_note(note=NoteCreate(title='Купити хліб', done=False))
    SQL  INSERT INTO notes (title, done) VALUES (?, ?) RETURNING id, title, done   параметри: ('Купити хліб', False)
    SQL  COMMIT
◄── 201 POST /notes · 26.0 мс
    залежність get_connection: повертаємо з'єднання в пул
...
INFO:     Waiting for application shutdown.
    залежність get_engine: закрили з'єднання пулу (зупинка сервера)
```

> **🔮 Подумай.** У коді ми писали `:title`, а в лозі — `?`. Хто їх замінив і навіщо?
>
> <details><summary>Відповідь</summary>
>
> SQLAlchemy. Він знає, який формат параметрів чекає драйвер конкретної бази: `sqlite3` — `?`, `psycopg` для PostgreSQL — `%(title)s`. Ти пишеш `:title` один раз, а SQLAlchemy перекладає для бази з `DATABASE_URL`.
> </details>

Офіційний спосіб побачити SQL — `create_engine(url, echo=True)`: SQLAlchemy друкує те саме, але довше (розділ 4 нижче). У `request_log.py` ми підписались на подію `before_cursor_execute`, щоб вивід був коротким і поруч з логами запитів.

## 4. Що всередині engine: шари, `echo=True`, `MetaData`, sync і async

Скрипти без FastAPI — лише engine і SQL: [`../engine_basics/`](../engine_basics/README.md). Кожен працює на SQLite одразу, а з `DATABASE_URL` — на PostgreSQL. Усі виводи нижче — з реального запуску (`engine_basics/expected_output/`).

### Шари SQLAlchemy

```text
SQLAlchemy ORM        Session, класи-моделі                 ← крок 3
─────────────────────────────────────────────────────────────────────
SQLAlchemy Core       Schema/Types       Table, Column, String
                      SQL Expression     select(), text()
                      Engine             create_engine(url)
                        ├─ Pool          QueuePool: тримає з'єднання
                        └─ Dialect       sqlite / postgresql: як писати SQL
─────────────────────────────────────────────────────────────────────
DBAPI (драйвер)       sqlite3 · psycopg · aiosqlite · asyncpg
```

`python 03_layers.py` — шари в живому engine і той самий `select().ilike()` для двох баз:

```text
Dialect           sqlite
DBAPI (драйвер)   pysqlite → модуль sqlite3.dbapi2
Connection Pool   QueuePool

SQLite:     ... WHERE lower(notes.title) LIKE lower(?)
PostgreSQL: ... WHERE notes.title ILIKE %(title_1)s::VARCHAR
```

> **🔮 Подумай.** Чому для SQLite вийшло `lower(...) LIKE lower(?)`?
>
> <details><summary>Відповідь</summary>
>
> У SQLite немає `ILIKE`. Діалект знає, що вміє конкретна база, і перекладає `.ilike()` відповідно.
> </details>

### `echo=True`

```python
engine = create_engine(
    url,
    echo=True,           # друкувати SQL; у продакшні — False
    # pool_size=5,       # скільки з'єднань пул тримає відкритими
    # max_overflow=10,   # скільки ще можна відкрити понад pool_size у пік
)

with engine.connect() as conn:
    res = conn.execute(text("SELECT 1, 2, 3 UNION SELECT 4, 5, 6"))
    print(f"{res.all()=}")
```

`python 01_sync_echo.py` (дату й час на початку рядків прибрано):

```text
INFO sqlalchemy.engine.Engine BEGIN (implicit)
INFO sqlalchemy.engine.Engine SELECT 1, 2, 3 UNION SELECT 4, 5, 6
INFO sqlalchemy.engine.Engine [generated in 0.00017s] ()
res.all()=[(1, 2, 3), (4, 5, 6)]
INFO sqlalchemy.engine.Engine ROLLBACK
...
INFO sqlalchemy.engine.Engine INSERT INTO demo_notes (title) VALUES (?)
INFO sqlalchemy.engine.Engine [generated in 0.00006s] ('Купити молоко',)
```

На PostgreSQL той самий `INSERT` — `VALUES (%(title)s)` з `{'title': 'Купити молоко'}`, а на першому з'єднанні ще три службові запити (`select pg_catalog.version()` …); на наступних їх немає.

> **🔮 Подумай.** Ми лише читали. Звідки `ROLLBACK`?
>
> <details><summary>Відповідь</summary>
>
> З'єднання завжди в транзакції (`BEGIN (implicit)`). Блок закінчився без `conn.commit()` — engine відкотив транзакцію. Записане без `commit()` теж пропало б.
> </details>

У кроці `echo` не ввімкнено: `log_sql` у `request_log.py` друкує той самий SQL одним рядком поруч з логами запиту (розділ 3 вище).

### `MetaData` і `Table`: таблиця як об'єкт

У `db.py` таблиця — рядок `CREATE TABLE` у `text()`. Core вміє описати її об'єктом (`python 04_metadata.py`):

```python
metadata_obj = MetaData()                 # каталог таблиць

notes_table = Table(
    "notes",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("title", String(200), nullable=False),
    Column("done", Boolean, nullable=False, default=False),
)

metadata_obj.create_all(engine)           # CREATE TABLE для кожної таблиці каталогу, якої ще немає
```

```text
INFO sqlalchemy.engine.Engine PRAGMA main.table_info("notes")
INFO sqlalchemy.engine.Engine 
CREATE TABLE notes (
	id INTEGER NOT NULL, 
	title VARCHAR(200) NOT NULL, 
	done BOOLEAN NOT NULL, 
	PRIMARY KEY (id)
)
INFO sqlalchemy.engine.Engine COMMIT
```

Пастка, яку показав запуск: у `insert(notes_table)` зі списком словників колонки беруться з **першого** словника. `[{"a": "x"}, {"a": "y", "b": True}]` записує `b = False` для обох рядків. Тому в кожному словнику — однакові ключі.

| | `text()` (цей крок) | `MetaData` + `Table` | ORM (крок 3) |
|---|---|---|---|
| таблиця | рядок `CREATE TABLE` | `Table("notes", metadata_obj, Column(...))` | `class NoteRow(Base)` |
| каталог | — | `metadata_obj` | `Base.metadata` — той самий `MetaData` |
| створити | `conn.execute(text("CREATE …"))` | `metadata_obj.create_all(engine)` | `Base.metadata.create_all(engine)` |

### Синхронний і асинхронний engine

```python
async_engine = create_async_engine("postgresql+asyncpg://…", echo=True)


async def get_123():
    async with async_engine.connect() as conn:
        res = await conn.execute(text("SELECT 1, 2, 3 UNION SELECT 4, 5, 6"))
        print(f"{res.all()=}")


asyncio.run(get_123())
```

`python 02_async_engine.py` — журнал той самий, що в синхронного. А без `await`:

```text
без await: <coroutine object AsyncConnection.execute at 0x…>
AttributeError: 'coroutine' object has no attribute 'first'
```

| | Синхронний | Асинхронний |
|---|---|---|
| створити | `create_engine(url)` | `create_async_engine(url)` |
| драйвер в адресі | `sqlite://`, `postgresql+psycopg://` | `sqlite+aiosqlite://`, `postgresql+asyncpg://` |
| з'єднання | `with engine.connect()` | `async with engine.connect()` |
| SQL | `conn.execute(...)` | `await conn.execute(...)` |
| закрити пул | `engine.dispose()` | `await engine.dispose()` |
| ендпоінт FastAPI | `def` — FastAPI запускає в окремому потоці | `async def` |

Нотатки лишаються синхронними: асинхронним мав би бути весь ланцюжок (ендпоінт, драйвер, `await` на кожному кроці). Async — у `news_hub`.

## Що спробувати

1. Порівняй `storage.py` кроків 1 і 2 (`Ctrl+D`): SQL однаковий, змінились лише знаки й виклики.
2. Подивись у консоль на `?` і `параметри:` — команда і значення йдуть окремо.
3. Запусти з іншою базою (PowerShell: `$env:DATABASE_URL="sqlite:///other.db"`, bash: `DATABASE_URL=sqlite:///other.db uvicorn ...`) — з'явиться новий файл з трьома нотатками.
4. Створи кілька нотаток підряд і подивись: «взяли з'єднання з пулу» — нового підключення до файлу немає.
5. Зупини сервер (`Ctrl+C`) — останній рядок: «закрили з'єднання пулу».
6. У `create_engine(url)` у `db.py` додай `echo=True` і створи нотатку: що показує `echo`, чого немає в `log_sql`?
7. Запусти `../engine_basics/02_async_engine.py`, прибери `await` перед `conn.execute` — подивись на помилку.

## Django ↔ FastAPI

| Що | Django | Тут |
|---|---|---|
| адреса бази | `DATABASES = {"default": {"ENGINE": ..., "NAME": ...}}` | `DATABASE_URL = "sqlite:///notes.db"` |
| змінити базу на PostgreSQL | змінити `DATABASES` | змінити `DATABASE_URL` (+ драйвер `psycopg`) |
| з'єднання на запит | Django відкриває сам; `CONN_MAX_AGE` — тримати відкритим | `get_connection` з пулу `engine` |
| сирий SQL | `with connection.cursor() as c: c.execute("... %s", [x])` | `conn.execute(text("... :x"), {"x": x})` |

## Документація простими словами

- SQLAlchemy (англійською): [створення engine](https://docs.sqlalchemy.org/en/20/tutorial/engine.html) — `create_engine`, адреса бази; [з'єднання, `text()`, `commit()`](https://docs.sqlalchemy.org/en/20/tutorial/dbapi_transactions.html) — «commit as you go» і `engine.begin()`; [параметри `:name`](https://docs.sqlalchemy.org/en/20/tutorial/dbapi_transactions.html#sending-parameters); [формат адреси бази](https://docs.sqlalchemy.org/en/20/core/engines.html#database-urls); [пул з'єднань](https://docs.sqlalchemy.org/en/20/core/pooling.html).
- FastAPI: [lifespan-залежності](https://fastapi.tiangolo.com/uk/advanced/lifespan/) — `get_engine` створюється один раз, як «спільний клієнт для всіх запитів».
- Django: [налаштування `DATABASES`](https://docs.djangoproject.com/en/5.2/ref/settings/#databases), [`connection.cursor()`](https://docs.djangoproject.com/en/5.2/topics/db/sql/#executing-custom-sql-directly).

## Тести

```bash
pytest -q
```

Тести ті самі, що в кроці 1; база для кожного — `DATABASE_URL=sqlite:///<тимчасова папка>/test_notes.db`.

## У книзі

[9. SQLAlchemy: перекладач](https://nikoriakviktor.github.io/news_hub/notes_tutorial/09_engine/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 3](../step_03_orm/README.md): SQL пише вже не людина — таблиця стає класом `NoteRow`, запити — методами `select()`. Як `models.py` і `Note.objects` у Django.
