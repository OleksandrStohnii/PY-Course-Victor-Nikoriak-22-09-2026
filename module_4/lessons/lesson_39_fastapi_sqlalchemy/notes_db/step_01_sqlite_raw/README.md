# Крок 1. Нотатки в базі: сирий SQL (`sqlite3`)

> Частина [`notes_db`](../README.md) — нотатки з бази даних за 4 кроки. [← Крок 12 `fastapi_start`](../../../lesson_38_fastapi_basics/fastapi_start/step_12_project/README.md) · [Карта кроків](../README.md) · [Крок 2 →](../step_02_engine_text/README.md)

**Що нового порівняно з [кроком 12 `fastapi_start`](../../../lesson_38_fastapi_basics/fastapi_start/step_12_project/README.md):** нотатки лежать не в словнику, а в **файлі бази даних** `notes.db`; сховище говорить з базою мовою **SQL**; з'єднання з базою відкривається на кожен запит.

**Що не змінилось:** `routers/notes.py` і `schemas.py` — **ні символу**. Ендпоінти ті самі, `/docs` той самий. Порівняй самі файли (PyCharm: виділи два файли → **Compare Files**, `Ctrl+D`).

## Проблема: записник, який забуває все

У кроці 12 створи нотатку, перезапусти сервер (`Ctrl+C`, знову `uvicorn ...`) і відкрий `GET /notes`. Нотатки немає — знову три стартові.

Словник `self._notes` живе в **пам'яті процесу**. Процес зупинився — пам'ять звільнилась. А ще `--reload` перезапускає сервер після кожного збереження файлу.

> **🔮 Подумай.** Де мають жити дані, щоб пережити перезапуск? Чому не підійде «просто записувати словник у JSON-файл»?
>
> <details><summary>Відповідь</summary>
>
> На диску, у файлі. JSON-файл працює, поки нотаток мало й користувач один: щоб змінити одну нотатку, треба прочитати й переписати **весь** файл; два запити одночасно можуть затерти зміни один одного; шукати «всі невиконані, з 10-ї по 20-ту» — знову читати все.
>
> База даних розв'язує саме це: зберігає таблиці на диску, змінює один рядок, а не весь файл, не дає двом записам зіпсувати один одного (транзакції), шукає за умовою (`WHERE`) без читання всього.
> </details>

**SQLite** — база даних в одному файлі. Окремий сервер бази не потрібен: модуль [`sqlite3`](https://docs.python.org/3/library/sqlite3.html) вже є в стандартній бібліотеці Python. У Django-проєкті нотаток ти вже працював з нею: `db.sqlite3` — це файл SQLite.

## Файли

| Файл | Що в ньому | Порівняно з кроком 12 |
|---|---|---|
| `notes_app/db.py` | `init_db` — таблиця і перші нотатки під час старту; `get_connection` — з'єднання на запит | **новий** |
| `notes_app/storage.py` | `NoteStorage` з тими самими методами `list`, `get`, `create`, `update`, `delete` — всередині SQL | словник → SQL |
| `notes_app/dependencies.py` | `StorageDep` — сховище на кожен запит | `scope="lifespan"` → на запит |
| `notes_app/request_log.py` | + `log_sql`: друкує в консоль кожен SQL | + 1 функція |
| `notes_app/routers/notes.py`, `schemas.py`, `main.py` | ендпоінти, моделі, застосунок | без змін (у `main.py` — лише опис) |
| `sql_injection_demo.py` | SQL-ін'єкція: f-рядок проти `?` | **новий** |
| `tests/test_main.py` | CRUD, «дані пережили перезапуск», рядки в таблиці, лапки в тексті | + 3 тести |

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

Середовище — те саме, що для `fastapi_start` ([Підготовка](../../../lesson_38_fastapi_basics/fastapi_start/README.md#підготовка-один-раз)); для цього кроку нових бібліотек не потрібно. З папки `notes_db`:

```bash
cd step_01_sqlite_raw
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Поруч з `notes_app/` з'явиться файл `notes.db` — це і є база.

## 1. Таблиця: як дані лежать у базі

База зберігає дані в **таблицях**: стовпці (колонки) задають, що зберігаємо, рядки — самі записи. Нотатка з кроку 12 `Note(id=1, title="Купити молоко", done=False)` стає рядком таблиці `notes`:

| id | title | done |
|---|---|---|
| 1 | Купити молоко | 0 |
| 2 | Вивчити FastAPI | 0 |
| 3 | Подзвонити мамі | 1 |

Таблицю описує команда `CREATE TABLE` (`db.py`):

```sql
CREATE TABLE IF NOT EXISTS notes (
    id    INTEGER PRIMARY KEY AUTOINCREMENT,   -- номер; дає база, не повторюється
    title TEXT    NOT NULL,                    -- текст, обов'язковий
    done  INTEGER NOT NULL DEFAULT 0           -- 0 або 1: окремого типу bool у SQLite немає
)
```

| Що в SQL | Що означає | Як було в кроці 12 |
|---|---|---|
| `PRIMARY KEY AUTOINCREMENT` | база сама дає наступний номер | `max(self._notes) + 1` |
| `NOT NULL` | порожнім (NULL) бути не може | поле без `None` у моделі |
| `DEFAULT 0` | якщо не передали — 0 | `done: bool = False` |
| `IF NOT EXISTS` | якщо таблиця вже є — нічого не робити | — |

**Django:** таку саму таблицю (`hello_app_note`) створює `python manage.py migrate` з класу в `models.py`. Тут ми пишемо `CREATE TABLE` самі. Подивитись SQL, який генерує Django: `python manage.py sqlmigrate hello_app 0001`.

## 2. Чотири команди SQL — чотири методи сховища

| Дія | SQL | Метод `NoteStorage` | Django ORM |
|---|---|---|---|
| прочитати | `SELECT id, title, done FROM notes WHERE id = ?` | `get` | `Note.objects.get(pk=...)` |
| створити | `INSERT INTO notes (title, done) VALUES (?, ?)` | `create` | `Note.objects.create(...)` |
| змінити | `UPDATE notes SET title = ?, done = ? WHERE id = ?` | `update` | `note.save()` |
| видалити | `DELETE FROM notes WHERE id = ?` | `delete` | `note.delete()` |

Ось `get` і `create` (`storage.py`):

```python
def get(self, note_id: int) -> Note | None:
    row = self.conn.execute("SELECT id, title, done FROM notes WHERE id = ?", (note_id,)).fetchone()
    return row_to_note(row) if row else None

def create(self, data: NoteCreate) -> Note:
    cursor = self.conn.execute("INSERT INTO notes (title, done) VALUES (?, ?)", (data.title, data.done))
    self.conn.commit()
    return Note(id=cursor.lastrowid, **data.model_dump())
```

| Що | Що робить |
|---|---|
| `conn.execute(sql, (значення,))` | надсилає команду і **окремо** значення для знаків `?` |
| `.fetchone()` | перший рядок результату або `None` |
| `conn.row_factory = sqlite3.Row` (у `db.py`) | рядок можна читати як словник: `row["title"]` |
| `row_to_note(row)` | рядок → модель `Note`; `done` 0/1 Pydantic перетворить на `False`/`True` |
| `cursor.lastrowid` | id, який база щойно видала |
| `conn.commit()` | **зберегти**. Без нього запис зникне, коли з'єднання закриється |

> **🔮 Подумай.** Сховище й далі віддає моделі `Note`, а не рядки таблиці. Чому це важливо для роутера?
>
> <details><summary>Відповідь</summary>
>
> Роутер працює лише з `Note`, `NoteCreate` і методами `storage.list/get/create/...`. Він не знає, що всередині — словник чи база. Тому ми переписали **лише** сховище, а роутер не змінився жодним символом. Саме для цього в кроці 12 зберігання винесли в окремий клас.
> </details>

## 3. З'єднання: одне на запит

`db.py` має дві залежності — так, як обіцяв крок 12:

```python
def init_db() -> Iterator[str]:                 # ОДИН раз під час старту сервера
    path = os.environ.get("NOTES_DB", "notes.db")
    ...  # CREATE TABLE IF NOT EXISTS, перші три нотатки, якщо таблиця порожня
    yield path

DbPathDep = Annotated[str, Depends(init_db, scope="lifespan")]


def get_connection(path: DbPathDep) -> Iterator[sqlite3.Connection]:   # НА КОЖЕН запит
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()
```

```mermaid
flowchart LR
    init["init_db<br/>scope=lifespan<br/>старт сервера"] --> conn["get_connection<br/>на кожен запит"]
    conn --> storage["get_storage<br/>NoteStorage(conn)"]
    storage --> dep["get_note_or_404"]
    storage --> ep["ендпоінти<br/>routers/notes.py"]
    dep --> ep
```

| Залежність | Коли працює | Навіщо |
|---|---|---|
| `init_db` | один раз під час старту (`scope="lifespan"`, [крок 12](../../../lesson_38_fastapi_basics/fastapi_start/step_12_project/README.md#2-сховище-на-весь-час-роботи-сервера-scopelifespan)) | таблиця має з'явитись до першого запиту |
| `get_connection` | на кожен запит, закривається після відповіді ([крок 11, `yield`](../../../lesson_38_fastapi_basics/fastapi_start/step_11_depends_chain/README.md)) | кожен запит працює зі своїм з'єднанням |
| `get_storage` | на кожен запит | `NoteStorage` над з'єднанням цього запиту |

`check_same_thread=False`: звичайні `def`-ендпоінти FastAPI виконує в окремих потоках, і з'єднання може бути відкрите в одному потоці, а використане в іншому. Без цього прапорця `sqlite3` кидає `ProgrammingError`. Те саме робить [офіційний туторіал FastAPI](https://fastapi.tiangolo.com/tutorial/sql-databases/#create-an-engine).

## 4. Що видно в консолі сервера

`log_sql(conn)` підписує з'єднання на кожну команду (`set_trace_callback`) — і в консолі видно **кожен SQL**. Ось справжній лог (свіжа база, потім `POST`, `PATCH`, `GET` неіснуючої):

```text
INFO:     Waiting for application startup.
    залежність init_db: готуємо базу під час старту сервера
    файл бази(path='notes.db')
    SQL  CREATE TABLE IF NOT EXISTS notes ( id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0 )
    SQL  SELECT COUNT(*) FROM notes
    SQL  BEGIN
    SQL  INSERT INTO notes (title, done) VALUES ('Купити молоко', 0)
    SQL  INSERT INTO notes (title, done) VALUES ('Вивчити FastAPI', 0)
    SQL  INSERT INTO notes (title, done) VALUES ('Подзвонити мамі', 1)
    SQL  COMMIT
INFO:     Application startup complete.

──► POST /notes   тіло: {"title": "Купити хліб"}
    залежність get_connection: відкрили з'єднання
    ендпоінт create_note(note=NoteCreate(title='Купити хліб', done=False))
    SQL  BEGIN
    SQL  INSERT INTO notes (title, done) VALUES ('Купити хліб', 0)
    SQL  COMMIT
◄── 201 POST /notes · 49.1 мс
    залежність get_connection: закрили з'єднання

──► PATCH /notes/4   тіло: {"done": true}
    залежність get_connection: відкрили з'єднання
    залежність get_note_or_404(note_id=4)
    SQL  SELECT id, title, done FROM notes WHERE id = 4
    ендпоінт update_note(changes=NoteUpdate(title=None, done=True), note=Note(id=4, title='Купити хліб', done=False))
    SQL  SELECT id, title, done FROM notes WHERE id = 4
    SQL  BEGIN
    SQL  UPDATE notes SET title = 'Купити хліб', done = 1 WHERE id = 4
    SQL  COMMIT
◄── 200 PATCH /notes/4 · 15.5 мс
    залежність get_connection: закрили з'єднання

──► GET /notes/7
    залежність get_connection: відкрили з'єднання
    залежність get_note_or_404(note_id=7)
    SQL  SELECT id, title, done FROM notes WHERE id = 7
    залежність get_connection: закрили з'єднання
◄── 404 GET /notes/7 · 1.7 мс
```

Що тут видно:

1. `BEGIN … COMMIT` — **транзакція**: усе між ними або збережеться разом, або не збережеться нічого. `sqlite3` відкриває її сам перед `INSERT`/`UPDATE`/`DELETE`, а `conn.commit()` закриває.
2. З'єднання відкривається перед ендпоінтом і закривається **після** відповіді (`◄──` вище за «закрили»).
3. У лозі значення підставлені в SQL (`'Купити хліб'`) — так `sqlite3` друкує для зручності. Насправді команда і значення пішли в базу **окремо** — про це наступний розділ.

## 5. Чому `?`, а не f-рядок: SQL-ін'єкція

Спокусливо скласти SQL як звичайний рядок: `f"DELETE FROM notes WHERE title = '{title}'"`. Запусти:

```bash
python sql_injection_demo.py
```

```text
1. Звичайний текст: 'Купити молоко'
   SQL: DELETE FROM notes WHERE title = 'Купити молоко'
   delete_by_title_bad: залишилось нотаток 2 з 3
   SQL: DELETE FROM notes WHERE title = ?  значення: ('Купити молоко',)
   delete_by_title_good: залишилось нотаток 2 з 3

2. Хитрий текст: "x' OR '1'='1"
   SQL: DELETE FROM notes WHERE title = 'x' OR '1'='1'
   delete_by_title_bad: залишилось нотаток 0 з 3
   SQL: DELETE FROM notes WHERE title = ?  значення: ("x' OR '1'='1",)
   delete_by_title_good: залишилось нотаток 3 з 3
```

> **🔮 Подумай.** Чому в другому випадку f-рядок видалив усе?
>
> <details><summary>Відповідь</summary>
>
> Лапка в тексті користувача **закрила** рядок у SQL, і решта тексту стала частиною команди: `WHERE title = 'x' OR '1'='1'`. Умова `'1'='1'` правдива для кожного рядка — видалилось усе. Це **SQL-ін'єкція**: дані користувача стали кодом.
>
> Зі знаком `?` база отримує команду й значення окремо. Що б не було в значенні — лапки, `OR`, `DROP TABLE` — це лише текст, який порівнюють з `title`.
> </details>

**Правило:** значення в SQL — **лише** через параметри (`?` у `sqlite3`, `:name` у SQLAlchemy). Ніколи через f-рядок, `+` чи `.format()`. Тест `test_quote_in_title_is_just_text` перевіряє, що нотатка з текстом `x'); DROP TABLE notes; --` просто зберігається як текст.

**Django:** ORM складає SQL з параметрами сам, тому `Note.objects.filter(title=title)` захищений. Небезпечно лише там, де SQL пишеш руками: `Note.objects.raw(...)` і `cursor.execute(...)` — там теж параметри ([документація Django](https://docs.djangoproject.com/en/5.2/topics/db/sql/#passing-parameters-into-raw)).

## 6. Пошук: SQL складаємо по шматку

Пошук, фільтр і сторінка (`list`) — умови додаються лише ті, що задані. Значення й далі тільки через `?`:

```python
sql = "SELECT id, title, done FROM notes WHERE title LIKE ?"
params: list[object] = [f"%{search}%"]          # % — «будь-які символи» у LIKE
if done is not None:
    sql += " AND done = ?"
    params.append(done)
sql += " ORDER BY id LIMIT ? OFFSET ?"
params += [limit, skip]
```

`f"%{search}%"` тут безпечний: f-рядок складає **значення** параметра, а не текст команди.

| Python у кроці 12 | SQL тут |
|---|---|
| `search.lower() in n.title.lower()` | `title LIKE '%мол%'` |
| `n.done == done` | `done = 1` |
| `result[skip:skip + limit]` | `LIMIT 10 OFFSET 0` |
| порядок вставки словника | `ORDER BY id` — без нього база не обіцяє порядку |

**⚠️ Пастка: регістр кирилиці.** `LIKE` у SQLite не розрізняє великі й малі літери **лише для латиниці** (перевірено):

```text
'мол'  → [('Купити молоко',)]
'Мол'  → []
'fast' → [('Learn FastAPI',)]
'FAST' → [('Learn FastAPI',)]
```

У кроці 12 `.lower()` знаходив «Мол». Тут — ні. PostgreSQL має `ILIKE`, який працює й з кирилицею; у SQLite — лише обхідні шляхи. Так база показує свої обмеження: перехід зі словника на базу — це не лише «те саме, але на диску».

## Що спробувати

1. Створи нотатку в `/docs`, зупини сервер (`Ctrl+C`), запусти знову — нотатка на місці. Порівняй з кроком 12.
2. Дивись у консоль сервера на кожен запит: який SQL пішов у базу? Де `BEGIN` і `COMMIT`?
3. Відкрий `notes.db` у PyCharm (**Database** → `+` → **Data Source from Path**) або в [DB Browser for SQLite](https://sqlitebrowser.org/) і подивись таблицю. Зміни рядок там — і прочитай його через `GET /notes/{id}`.
4. Закоментуй `self.conn.commit()` у `create`, створи нотатку (відповідь `201`!), потім `GET /notes`. Куди вона поділась?
5. `python sql_injection_demo.py` — і спробуй свій «хитрий» текст.
6. Пошук `?search=Мол` і `?search=мол` — порівняй.
7. Видали файл `notes.db` і перезапусти сервер — `init_db` створить таблицю заново.
8. Клієнт з Python: ноутбук [`requests_notes_db.ipynb`](../requests_notes_db.ipynb).

## Django ↔ FastAPI

| Що | Django-проєкт нотаток | Тут |
|---|---|---|
| файл бази | `db.sqlite3` | `notes.db` |
| де вказано базу | `DATABASES` у `settings.py` | `NOTES_DB` або `notes.db` у `db.py` |
| хто створює таблицю | `python manage.py migrate` з `models.py` | `init_db`: `CREATE TABLE` руками |
| хто пише SQL | ORM: `Note.objects.filter(...)` | ми: `conn.execute("SELECT ...", (...))` |
| хто відкриває/закриває з'єднання | Django сам, на кожен запит | залежність `get_connection` з `yield` |
| хто робить `COMMIT` | Django сам (autocommit) | ми: `conn.commit()` |
| сирий SQL, якщо дуже треба | `connection.cursor()`, `Note.objects.raw()` | так виглядає весь цей крок |

Django дає все це «з коробки». FastAPI не має своєї бази — ти **вибираєш** сам: `sqlite3`, SQLAlchemy, SQLModel, будь-що інше. Ціна свободи — більше коду. Наступні кроки показують, як бібліотеки забирають цю рутину.

## Документація простими словами

- [`sqlite3` — DB-API для SQLite](https://docs.python.org/3/library/sqlite3.html): [туторіал](https://docs.python.org/3/library/sqlite3.html#sqlite3-tutorial) — таблиця, `INSERT`, `SELECT`, `commit()`; [параметри `?` і чому не f-рядок](https://docs.python.org/3/library/sqlite3.html#sqlite3-placeholders); [`row_factory`](https://docs.python.org/3/library/sqlite3.html#sqlite3-howto-row-factory); [транзакції](https://docs.python.org/3/library/sqlite3.html#sqlite3-controlling-transactions).
- FastAPI: [SQL (реляційні) бази даних](https://fastapi.tiangolo.com/tutorial/sql-databases/) — офіційний туторіал (на SQLModel, про нього — на [карті](../README.md#чому-sqlalchemy-а-не-sqlmodel)); [залежності з `yield`](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-with-yield/) — `get_connection`; [lifespan-залежності](https://fastapi.tiangolo.com/uk/advanced/lifespan/) — `init_db`.
- Django: [сирий SQL](https://docs.djangoproject.com/en/5.2/topics/db/sql/) — для порівняння.

## Тести

```bash
pytest -q
```

Кожен тест отримує свій порожній файл бази (`monkeypatch.setenv("NOTES_DB", ...)`), тож тести не чіпають твій `notes.db`. `test_data_survives_restart` двічі запускає застосунок (`with TestClient(app)`) на тому самому файлі — це «перезапуск сервера».

## У книзі

[8. Записник забуває все: сирий SQL](https://nikoriakviktor.github.io/news_hub/notes_tutorial/08_raw_sql/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 2](../step_02_engine_text/README.md): той самий SQL, але через SQLAlchemy — адреса бази одним рядком, пул з'єднань, іменовані параметри. Карта — [`notes_db/README.md`](../README.md).
