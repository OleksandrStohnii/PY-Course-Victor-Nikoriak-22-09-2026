# Крок 3. ORM: таблиця — це клас, рядок — це об'єкт

> Частина [`notes_db`](../README.md). [← Крок 2](../step_02_engine_text/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_alembic/README.md)

**Що нового порівняно з [кроком 2](../step_02_engine_text/README.md):** SQL більше не пишемо. Таблиця `notes` описана **класом** `NoteRow` (`tables.py`), запити — методами Python `select(...)`, рядки — **об'єктами**. Це **ORM** (Object-Relational Mapping) — те, що ти знаєш з Django: `models.py` і `Note.objects`.

**Що не змінилось:** `routers/notes.py` — ні символу. У `schemas.py` — один рядок: `from_attributes=True`.

## Проблема: рядки замість об'єктів

У кроках 1–2 кожен метод сховища — це текст SQL, а кожен результат — рядок, який треба руками перекласти в `Note`. Додай нове поле — і переписуй `CREATE TABLE`, кожен `SELECT`, кожен `INSERT`, `row_to_note`.

> **🔮 Подумай.** Ти вже бачив, як цю проблему розв'язує Django. Як там описують таблицю і як отримують нотатки?
>
> <details><summary>Відповідь</summary>
>
> Таблиця — клас у `models.py`: `class Note(models.Model): title = models.CharField(...)`. Нотатки — `Note.objects.filter(done=False)`, і повертаються не рядки, а **об'єкти** `Note` з атрибутами `note.title`. SQL Django складає сам.
>
> SQLAlchemy ORM — те саме для будь-якого Python-проєкту, не лише Django.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/tables.py` | **новий**: `Base` і `NoteRow` — таблиця `notes` як клас |
| `notes_app/db.py` | `create_all` замість `CREATE TABLE`; `get_session` (сесія ORM) замість `get_connection` |
| `notes_app/storage.py` | `select(NoteRow)`, `session.get/add/delete/commit` замість тексту SQL |
| `notes_app/schemas.py` | `Note`: `model_config = ConfigDict(from_attributes=True)` |
| `tests/test_main.py` | + тест `from_attributes` |

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `step_03_orm` (бібліотеки ті самі, що в кроці 2):


2. Перейти у WSL:  
```bash
cd /mnt/c/Users/victo/PycharmProjects/PY-Course-Victor-Nikoriak-22-09-2026/module_4/lessons/lesson_39_fastapi_sqlalchemy/notes_db/step_03_orm                                                    
python3 -m venv ~/.venvs/notes                                                                                                                                                                   
source ~/.venvs/notes/bin/activate                                                                                                                                                               
pip install -r requirements.txt                                                                                                                                                                  
fastapi dev --port 8001 
```
                                                                                                                                                                         

```bash
fastapi dev
```

## 1. Клас = таблиця

```python
# tables.py
class Base(DeclarativeBase):
    """Спільний предок усіх таблиць."""


class NoteRow(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    done: Mapped[bool] = mapped_column(default=False)
```

Поруч — те саме в Django:

```python
# Django: hello_app/models.py (спрощено)
class Note(models.Model):
    title = models.CharField(max_length=100)
    done = models.BooleanField(default=False)
```

| Що | Django | SQLAlchemy |
|---|---|---|
| предок | `models.Model` | свій `Base(DeclarativeBase)` |
| назва таблиці | автоматично: `hello_app_note` | явно: `__tablename__ = "notes"` |
| `id` | додається сам | пишемо явно: `primary_key=True` |
| рядок до 100 символів | `CharField(max_length=100)` | `Mapped[str]` + `String(100)` |
| bool з замовчуванням | `BooleanField(default=False)` | `Mapped[bool]` + `default=False` |
| може бути порожнім | `null=True` | `Mapped[str \| None]` — тип вирішує `NULL` / `NOT NULL` |

`Mapped[...]` — анотація типу, як у Pydantic: SQLAlchemy з неї бере тип колонки і чи може вона бути `NULL`. А редактор знає, що `row.title` — це `str`.

**`NoteRow` ≠ `Note`.** Це два різні класи з різною роботою:

| | `NoteRow` (`tables.py`) | `Note` (`schemas.py`) |
|---|---|---|
| бібліотека | SQLAlchemy | Pydantic |
| описує | як дані **лежать у базі** | що клієнт **отримує в JSON** |
| Django-аналог | модель `models.Model` | серіалізатор DRF |

Сьогодні поля однакові. Завтра в таблиці з'явиться `user_id` чи `password_hash`, якого клієнт бачити не повинен, — і саме тому класів два.

## 2. Таблиця з класу: `create_all`

```python
Base.metadata.create_all(engine)       # CREATE TABLE для кожного класу, якого ще немає в базі
```

У консолі видно, який SQL склав SQLAlchemy з класу (справжній лог):

```text
    SQL  PRAGMA main.table_info("notes")
    SQL  PRAGMA temp.table_info("notes")
    SQL  CREATE TABLE notes ( id INTEGER NOT NULL, title VARCHAR(100) NOT NULL, done BOOLEAN NOT NULL, PRIMARY KEY (id) )
    SQL  COMMIT
```

Спершу SQLAlchemy перевіряє, чи таблиця вже є (`PRAGMA table_info`), і лише тоді створює.

> **🔮 Подумай.** Таблиця вже є, а ти додав у `NoteRow` нове поле. Що зробить `create_all`?
>
> <details><summary>Відповідь</summary>
>
> **Нічого.** `create_all` створює лише таблиці, яких немає; змінювати існуючі він не вміє. Нова колонка в базі не з'явиться, і перший же `SELECT` впаде з помилкою «no such column». Для змін схеми потрібні **міграції** — [крок 4](../step_04_alembic/README.md). Як `makemigrations` / `migrate` у Django.
> </details>

## 3. Сесія: робоче місце з об'єктами

```python
def get_session(engine: EngineDep) -> Iterator[Session]:      # НА КОЖЕН запит
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(get_session)]
```

Так само це зроблено в [офіційному туторіалі FastAPI](https://fastapi.tiangolo.com/tutorial/sql-databases/#create-a-session-dependency): engine один, сесія — залежність з `yield` на кожен запит.

**Сесія** (`Session`) — «робоче місце»: ти кладеш у неї нові об'єкти (`add`), змінюєш атрибути завантажених, позначаєш на видалення (`delete`), а `commit()` перетворює все це на `INSERT`, `UPDATE`, `DELETE` і зберігає однією транзакцією. Закрив сесію без `commit()` — зміни відкотились.

### `sessionmaker`: фабрика сесій

Коли налаштувань сесії стає більше, їх задають один раз у фабриці ([`../engine_basics/05_sessionmaker.py`](../engine_basics/05_sessionmaker.py)):

```python
SessionLocal = sessionmaker(sync_engine, expire_on_commit=False)            # один раз
AsyncSessionLocal = async_sessionmaker(async_engine, expire_on_commit=False)

with SessionLocal() as session:
    res = session.execute(text("SELECT 1, 2, 3 UNION SELECT 4, 5, 6"))

async with AsyncSessionLocal() as session:
    res = await session.execute(text("SELECT 1, 2, 3 UNION SELECT 4, 5, 6"))
```

```text
Session(engine): Session | SessionLocal(): Session
expire_on_commit: True проти False
```

Пастка — одне ім'я для фабрики і сесії:

```python
session = sessionmaker(sync_engine)
with session() as session:          # тепер session — сесія, а не фабрика
    ...
session()
```

```text
TypeError: 'Session' object is not callable
```

Фабрику називають `SessionLocal` або `session_factory`.

### Варіанти колонок: `Enum`, час, `NULL`, `Annotated`

Скрипти [`../engine_basics/06_column_variants.py`](../engine_basics/06_column_variants.py) і [`07_annotated.py`](../engine_basics/07_annotated.py) запущено на PostgreSQL 16 і SQLite. Виводи лежать у `engine_basics/expected_output/`.

**`choices` → чотири варіанти** на `repeat_pattern` з Django-моделі `Reminder`:

| | Django `choices` | `String` + `CHECK` | `Mapped[Enum]` | `Enum` + `values_callable` | `Enum(native_enum=False, create_constraint=True)` |
|---|---|---|---|---|---|
| у базі після `DAILY` | `'daily'` | `'daily'` | **`'DAILY'`** (ім'я) | `'daily'` | `'daily'` |
| PostgreSQL не прийме `'yearly'` | ні | так | так (`CREATE TYPE … AS ENUM`) | так | так |
| SQLite не прийме `'yearly'` | ні | так | **ні** — падає читання: `LookupError` | **ні** | так |

Нове значення (`'monthly'`) Alembic autogenerate **не бачить** (`autogenerate бачить змін: 0 []`) ні в `Enum`, ні в `CHECK`. Міграцію пишуть руками: `op.execute("ALTER TYPE … ADD VALUE 'monthly'")`.

**`created_at` — п'ять варіантів**, PostgreSQL, пояс сесії `Europe/Kyiv`:

```text
T1 TIMEZONE('utc', now())                → datetime(2026, 12, 19, 5, 49, 10, 670830)              без поясу, UTC
T2 func.now()                            → datetime(2026, 12, 19, 7, 49, 10, 663433)              без поясу, Київ
T3 DateTime(timezone=True) + func.now()  → datetime(2026, 12, 19, 7, 49, 10, 663433, tzinfo=ZoneInfo('Europe/Kyiv'))
```

T3 — як Django з `USE_TZ = True`. На SQLite `TIMEZONE()` падає: `OperationalError: unknown function: TIMEZONE()`. А `now()` у PostgreSQL — час **початку транзакції**.

**`NULL`:** `Mapped[Optional[int]]`, `Mapped[int | None]` і `mapped_column(nullable=True)` дають однакову колонку `INTEGER`; без них — `INTEGER NOT NULL`.

**`Annotated` для колонок** — той самий, що в FastAPI:

```python
intpk = Annotated[int, mapped_column(primary_key=True)]
created_at = Annotated[datetime.datetime, mapped_column(server_default=func.now())]

class Note(Base):
    id: Mapped[intpk]
    created_at: Mapped[created_at]
```

`datetime.datetime.utcnow` у шаблонах на Python 3.12 дає `DeprecationWarning: datetime.datetime.utcnow() is deprecated…` і час без поясу. Замість нього пиши `datetime.datetime.now(datetime.UTC)` або `func.now()`.

Докладно, з питаннями «Подумай», — у [книзі, розділ 11+](https://nikoriakviktor.github.io/news_hub/notes_tutorial/11b_whole_project/#enum).

### `__table_args__`: індекси й обмеження

[`../engine_basics/17_table_args.py`](../engine_basics/17_table_args.py) — аналог Django `class Meta: indexes / constraints`:

```python
__table_args__ = (
    Index("ix_notes_title", "title"),
    CheckConstraint("priority > 0", name="ck_notes_priority_positive"),
    UniqueConstraint("notebook_id", "title", name="uq_notes_notebook_title"),
    {"comment": "нотатки користувача"},          # словник — лише останнім
)
```

| Вставка | SQLite | PostgreSQL |
|---|---|---|
| `priority=-1` | `CHECK constraint failed: ck_notes_priority_positive` | `violates check constraint "ck_notes_priority_positive"` |
| `priority=None` | записано | записано |
| дубль `title` у записнику | `UNIQUE constraint failed: notes.notebook_id, notes.title` | `violates unique constraint "uq_notes_notebook_title"` |

`EXPLAIN` показує, що індекс працює: `SEARCH notes USING COVERING INDEX ix_notes_title` (SQLite), `Index Scan using ix_notes_title` (PostgreSQL).

> 🔮 **Подумай:** чому `priority=None` пройшов `CHECK (priority > 0)`?
> <details><summary>Відповідь</summary>
> `NULL > 0` дає `NULL` («невідомо»), а `CHECK` відкидає лише `False`. Тому `compensation: Mapped[Optional[int]]` з `CHECK (compensation > 0)` пропускає резюме без зарплати. Заборонити: колонка без `| None` або `IS NOT NULL AND …`.
> </details>

## 4. Запити: методи замість тексту

| Дія | Крок 2: SQL | Крок 3: ORM | Django ORM |
|---|---|---|---|
| список з пошуком | `SELECT ... WHERE title LIKE :pattern` | `select(NoteRow).where(NoteRow.title.contains(search))` | `Note.objects.filter(title__contains=search)` |
| фільтр | `AND done = :done` | `.where(NoteRow.done == done)` | `.filter(done=done)` |
| порядок, сторінка | `ORDER BY id LIMIT :limit OFFSET :skip` | `.order_by(NoteRow.id).offset(skip).limit(limit)` | `.order_by("id")[skip:skip + limit]` |
| одна за id | `SELECT ... WHERE id = :id` | `session.get(NoteRow, note_id)` | `Note.objects.get(pk=note_id)` |
| створити | `INSERT ... RETURNING` | `session.add(NoteRow(...))` + `commit()` | `Note.objects.create(...)` |
| змінити | `UPDATE notes SET ...` | `row.done = True` + `commit()` | `note.done = True; note.save()` |
| видалити | `DELETE FROM notes WHERE id = :id` | `session.delete(row)` + `commit()` | `note.delete()` |

Метод `list` (`storage.py`) — той самий «запит по шматку», що в кроках 1–2:

```python
query = select(NoteRow).where(NoteRow.title.contains(search))
if done is not None:
    query = query.where(NoteRow.done == done)
query = query.order_by(NoteRow.id).offset(skip).limit(limit)
return [Note.model_validate(row) for row in self.session.scalars(query)]
```

`NoteRow.title.contains(search)` — це **не** перевірка в Python, а шматок SQL. Ось що з нього склав SQLAlchemy (справжній лог):

```text
──► GET /notes?search=мол
    залежність get_session: відкрили сесію
    ендпоінт list_notes(page=Pagination(skip=0, limit=10), search='мол', done=None)
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE (notes.title LIKE '%' || ? || '%') ORDER BY notes.id LIMIT ? OFFSET ?   параметри: ('мол', 10, 0)
◄── 200 GET /notes?search=мол · 14.1 мс
    залежність get_session: закриваємо сесію
```

Значення `'мол'` знову пішло **параметром** — ORM захищає від ін'єкції сам, як і Django ORM.

`update` — змінюємо атрибути, а SQL складає SQLAlchemy, і **лише для змінених колонок**:

```python
row = self.session.get(NoteRow, note_id)
for field, value in changes.items():          # changes = {"done": True} — лише те, що надіслав клієнт
    setattr(row, field, value)                # row.done = True
self.session.commit()
```

```text
──► PATCH /notes/4   тіло: {"done": true}
    ...
    SQL  UPDATE notes SET done=? WHERE notes.id = ?   параметри: (1, 4)
    SQL  COMMIT
```

У кроках 1–2 ми переписували обидві колонки (`SET title = ?, done = ?`). Тепер — лише `done`.

### `execute` чи `scalars`

[`../engine_basics/08_results.py`](../engine_basics/08_results.py), три нотатки:

```text
execute(select(NoteRow)).all()      [(NoteRow(id=1, title='Купити молоко'),), (NoteRow(id=2, …),), (NoteRow(id=3, …),)]
scalars(select(NoteRow)).all()      [NoteRow(id=1, title='Купити молоко'), NoteRow(id=2, …), NoteRow(id=3, …)]
execute(select(NoteRow.id, NoteRow.title)).all()   [(1, 'Купити молоко'), (2, 'Вивчити FastAPI'), (3, 'Подзвонити мамі')]
scalars(select(NoteRow.id, NoteRow.title)).all()   [1, 2, 3]
```

`execute` завжди дає рядки `Row`, тобто кортежі, навіть з одним елементом. `scalars()` бере з кожного рядка **перший** елемент. Тому для одного класу чи однієї колонки — `scalars`, для кількох колонок — `execute` або `.mappings()`.

| Метод | Нуль рядків | Кілька рядків | Django |
|---|---|---|---|
| `.first()` | `None` | перший | `.first()` |
| `.one()` | `NoResultFound` | `MultipleResultsFound` | `.get()` → `DoesNotExist` / `MultipleObjectsReturned` |
| `.one_or_none()` | `None` | `MultipleResultsFound` | — |
| `session.get(NoteRow, id)` | `None` | — (за первинним ключем) | `.filter(pk=id).first()` |
| `session.scalar(select(func.count())…)` | — | — | `.count()` |

### N+1, `joinedload` і `selectinload`

[`../engine_basics/09_loading.py`](../engine_basics/09_loading.py): три записники, шість нотаток, `Notebook.notes` — колекція.

```text
--- 1. lazy (за замовчуванням): N+1: запитів 4
--- 2. joinedload на колекції БЕЗ .unique(): InvalidRequestError
    The unique() method must be invoked on this Result, as it contains results that include joined eager loads against collections
--- 3. joinedload на колекції з .unique(): запитів 1        ... LEFT OUTER JOIN notes ...
--- 5. selectinload на колекції — другий запит з IN (…): запитів 2
--- 6. joinedload на «один» (Note.notebook) — unique не потрібен: запитів 1
```

`joinedload` на колекції повторює батьківський рядок для кожного дочірнього, тому SQLAlchemy 2 вимагає `.unique()`:

```python
session.execute(select(Notebook).options(joinedload(Notebook.notes))).unique().scalars().all()
```

| | Запитів | Django |
|---|---|---|
| lazy | 1 + N | без `select_related` / `prefetch_related` |
| `joinedload` на «один» | 1 | `select_related("notebook")` |
| `selectinload` на колекції | 2 | `prefetch_related("notes")` |

Правило: `joinedload` — для зв'язку «до одного», `selectinload` — для колекцій. В `AsyncSession` lazy-завантаження не працює: `MissingGreenlet`.

#### `lazy=` у моделі і `contains_eager`

[`../engine_basics/15_lazy_contains_eager.py`](../engine_basics/15_lazy_contains_eager.py): два записники, просто `select(Notebook)` і звертання до `nb.notes`.

| `relationship(lazy=…)` | Запитів | Результат |
|---|---|---|
| `"select"` (за замовчуванням) | 3 | N+1 |
| `"selectin"` | 2 | `WHERE notes.notebook_id IN (?, ?)` без `options()` у запиті |
| `"joined"` | 1 | без `.unique()` → `InvalidRequestError` |
| `"raise"` | 0 | `'Notebook.notes' is not available due to lazy='raise'` — зручно для async |

`contains_eager` заповнює колекцію з **твого** `join` разом з фільтром:

```python
select(Notebook).join(Notebook.notes).where(Note.is_pinned).options(contains_eager(Notebook.notes))
```

```text
з contains_eager:   1 запит  → [('Робота', ['Звіт', 'План'])]
без нього:          2 запити → [('Робота', ['Звіт', 'Дзвінок', 'План'])]
```

> 🔮 **Подумай:** що буде, якщо `notes` цього записника вже завантажені в сесії?
> <details><summary>Відповідь</summary>
> Нічого не зміниться: колекція лишиться повною. Перезаписати її можна через `execution_options(populate_existing=True)`, але тоді в сесії лежить «обрізана» колекція. Тому `contains_eager` з фільтром — лише для читання.
> </details>

#### По 2 останні нотатки в кожному записнику

[`../engine_basics/16_eager_limit.py`](../engine_basics/16_eager_limit.py): `.limit(2)` у головному запиті обрізає записники, тому ліміт ставлять у корельований підзапит:

```python
subq = (select(Note.id).where(Note.notebook_id == Notebook.id)
        .order_by(Note.id.desc()).limit(2)
        .scalar_subquery().correlate(Notebook))
select(Notebook).join(Note, Note.id.in_(subq)).options(contains_eager(Notebook.notes))
```

```text
→ [('Робота', [(2, 'Дзвінок'), (3, 'План')]), ('Дім', [(6, 'Сир'), (7, 'Ремонт')])]   1 запит, SQLite і PostgreSQL
```

> 🔮 **Подумай:** а якщо в підзапиті написати `order_by(Notebook.id.desc())`?
> <details><summary>Відповідь</summary>
> У межах одного записника `Notebook.id` однаковий, тож нотатки не відсортовано. PostgreSQL повернув перші: `[(1, 'Звіт'), (2, 'Дзвінок')]`, а SQLite відповів `no such column: notebooks.id`. Сортуй те, що обмежуєш: `Note.id.desc()`.
> </details>

Там само: `joinedload(Notebook.notes).joinedload(Note.tags)` завантажує три рівні одним запитом (Django: `prefetch_related("notes__tags")`), а `select_from(Notebook, Note)` без умови дає 14 рядків замість 7 і `SAWarning: … cartesian product`.

### Чотири види зв'язків і SELECT до кожного

[`../engine_basics/10_relationships.py`](../engine_basics/10_relationships.py) — як оголосити, [`11_relationship_selects.py`](../engine_basics/11_relationship_selects.py) — як запитувати. Усі результати — справжній вивід.

| Вид | Django | SQLAlchemy |
|---|---|---|
| один до одного (`User` ── `UserProfile`) | `OneToOneField` | `ForeignKey(..., unique=True)` + `Mapped["UserProfile \| None"]` |
| багато до одного (`Note` → `Notebook`) | `ForeignKey` | `ForeignKey(...)` + `Mapped[Notebook \| None]` |
| один до багатьох (`Notebook` → `notes`) | `related_name` | та сама FK, `Mapped[list["Note"]]` |
| багато до багатьох (`Note` ── `Tag`) | `ManyToManyField` | `Table("note_tags", …)` + `relationship(secondary=note_tags)` |

Без `unique=True` «один до одного» є лише в Python: база прийме два профілі, а SQLAlchemy попередить `SAWarning: Multiple rows returned with uselist=False`.

`back_populates` пов'язує два боки одного зв'язку ([`../engine_basics/13_back_populates.py`](../engine_basics/13_back_populates.py)). Після `work.notes.append(draft)`:

```text
back_populates з обох боків   до commit: draft.notebook → Робота
без back_populates            до commit: draft.notebook → None   + SAWarning: … conflicts with relationship(s): 'Notebook.notes'
backref="notebook"            до commit: draft.notebook → Робота  (Note.notebook створено автоматично, у класі його не видно)
```

У Django обидва боки дає один `ForeignKey(related_name="notes")`.

Фільтрований зв'язок «лише закріплені нотатки» через `primaryjoin` ([`../engine_basics/14_primaryjoin.py`](../engine_basics/14_primaryjoin.py)):

| Варіант | Результат запуску |
|---|---|
| `primaryjoin` + `back_populates="notebook"` | читання працює, але `append` → `ValueError: Bidirectional attribute conflict detected` + `SAWarning` |
| `primaryjoin` + `viewonly=True` + `order_by` | `['План', 'Звіт']`; `append` мовчки не записується — пиши через `notes` |
| `selectinload(Notebook.notes.and_(Note.is_pinned))` | фільтр лише в цьому запиті; Django: `Prefetch("notes", queryset=Note.objects.filter(is_pinned=True))` |

| Запит | Django | SQLAlchemy | Результат |
|---|---|---|---|
| нотатки з тегом «дім» | `filter(tags__name="дім")` | `select(Note).join(Note.tags).where(Tag.name == "дім")` | `['Купити молоко', 'Полити квіти', 'Звіт']` |
| те саме без повторів | — | `select(Note).where(Note.tags.any(Tag.name == "дім"))` | `EXISTS (SELECT 1 …)` |
| з обома тегами | `.filter(tags__name="дім").filter(tags__name="покупки")` | `.where(Tag.name.in_([...])).group_by(Note.id).having(func.count(Tag.id) == 2)` | `['Купити молоко']` |
| без тегів | `filter(tags__isnull=True)` | `.where(~Note.tags.any())` | `['Чернетка', 'Біг']` |
| нотатки Олени | `filter(notebook__user__username="olena")` | `.join(Note.notebook).join(Notebook.user).where(User.username == "olena")` | 4 нотатки |
| нотаток у записнику | `annotate(n=Count("notes"))` | `func.count(Note.id)` + `outerjoin(Notebook.notes)` + `group_by` | `[('Ідеї', 0), ('Спорт', 1), ('Робота', 3), ('Дім', 1)]` |
| прибрати / додати тег | `milk.tags.remove(buy)`, `.add(buy)` | `milk.tags.remove(buy)`, `.append(buy)` | `DELETE FROM note_tags …`, `INSERT INTO note_tags …` |

Правило завантаження: `joinedload` — для «один до одного» й «багато до одного», `selectinload` — для «один до багатьох» і «багато до багатьох». `.unique()` потрібен лише `joinedload` на колекції.

### `__repr__` в `Base`

[`../engine_basics/12_repr.py`](../engine_basics/12_repr.py): `__repr__` пишуть один раз у `Base`, і його отримують усі моделі. Це аналог `__str__` у Django-моделях.

```python
class Base(DeclarativeBase):
    repr_cols_num = 3
    repr_cols: tuple[str, ...] = ()

    def __repr__(self) -> str:
        cols = [f"{col}={getattr(self, col)!r}"
                for idx, col in enumerate(self.__table__.columns.keys())
                if col in self.repr_cols or idx < self.repr_cols_num]
        return f"<{self.__class__.__name__} {', '.join(cols)}>"
```

```text
без __repr__:  <__main__.NoReprNote object at 0x…>
з Base:        [<Note id=1, title='Звіт', done=False>, <Note id=2, title='Дзвінок', done=True>]
```

Тільки колонки, без `relationship`: `note.notebook` у `repr` дає зайвий `SELECT`, а після закриття сесії — `DetachedInstanceError: … lazy load operation of attribute 'notebook' cannot proceed`.

Там само показано `str_256 = Annotated[str, 256]` + `type_annotation_map = {str_256: String(256)}` → `title VARCHAR(256) NOT NULL`.

## 5. Об'єкт ORM → модель Pydantic: `from_attributes`

Сховище, як і раніше, віддає `Note`, а з бази тепер приходить `NoteRow`. Pydantic за замовчуванням читає поля зі **словника** (`data["title"]`). Щоб він читав їх з **атрибутів об'єкта** (`row.title`), у моделі вмикаємо `from_attributes`:

```python
class Note(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    done: bool

Note.model_validate(row)        # row — об'єкт NoteRow → модель Note
```

Детально — у довіднику [Pydantic докладно, §12](../../../lesson_38_fastapi_basics/fastapi_start/PYDANTIC.md#12-словник--json--обєкт--модель). **DRF:** це робить `ModelSerializer` — читає поля з об'єкта моделі Django.

Увесь шлях «об'єкт ORM → DTO → JSON» з виводами, вкладеними DTO, DTO для агрегатів і пастками — у ноутбуці [`../dto_pydantic.ipynb`](../dto_pydantic.ipynb).

## 6. Сторінка `/`: нотатки і шлях кожного запиту

`fastapi dev` → http://127.0.0.1:8000/. Ліворуч — звичайний застосунок нотаток: додати, знайти, відфільтрувати, позначити виконаною (галочка), перейменувати (подвійний клік), видалити. Кожна дія — запит до того самого API, що в `/docs`. Праворуч — **шлях цього запиту**:

```text
1 HTTP-запит → 2 FastAPI: маршрут → 3 Pydantic: вхід → 4 Залежності → 5 Ендпоінт → 6 Сховище → SQLAlchemy → 7 База → 8 Pydantic: вихід → JSON
```

Шари, які запит пройшов, зелені. Шар, де він зупинився, червоний. Під смужкою три панелі: ① запит (метод, адреса, тіло), ② що виконав сервер (залежності, ендпоінт, кожен SQL з параметрами), ③ відповідь (статус, час, JSON). Блок «А що буде, якщо…» надсилає хибні запити.

Справжні кроки з консолі (сторінка показує те саме):

```text
201 POST /notes  тіло: {"title": "Купити хліб"}
    залежність get_session: відкрили сесію
    ендпоінт create_note(note=NoteCreate(title='Купити хліб', done=False))
    SQL  INSERT INTO notes (title, done) VALUES (?, ?)   параметри: ('Купити хліб', 0)
    SQL  COMMIT
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE notes.id = ?   параметри: (4,)
    залежність get_session: закриваємо сесію

422 POST /notes  тіло: {"title": ""}
    залежність get_session: відкрили сесію
    залежність get_session: закриваємо сесію

404 GET /notes/999
    залежність get_session: відкрили сесію
    залежність get_note_or_404(note_id=999)
    SQL  SELECT notes.id, notes.title, notes.done FROM notes WHERE notes.id = ?   параметри: (999,)
    залежність get_session: закриваємо сесію

404 GET /nothing
    (жодного кроку: FastAPI відповів сам)
```

Що з цього видно:

| Запит | Де зупинився | SQL |
|---|---|---|
| `POST {"title": "Купити хліб"}` | дійшов до кінця | 3: `INSERT`, `COMMIT`, `SELECT` (це `session.refresh(row)`) |
| `POST {"title": ""}` | Pydantic: `min_length=1` | 0: сесію вже відкрили, але ендпоінт не викликався |
| `GET /notes/999` | залежність `get_note_or_404` | 1: шукала в базі, не знайшла → 404 |
| `GET /nothing` | маршрут | 0: наш код не викликався взагалі |

> 🔮 **Подумай:** обидва запити повернули 404. Як клієнт відрізнить «немає адреси» від «немає нотатки»?
> <details><summary>Відповідь</summary>
> За статусом — ніяк. Різниця в тілі: `{"detail": "Not Found"}` дає сам FastAPI, а `{"detail": "Нотатку 999 не знайдено"}` — наша залежність `get_note_or_404`. На сторінці це видно ще й за кроками: у першому випадку їх немає зовсім, у другому є `SELECT`.
> </details>

Як це зроблено: `routers/notes.py` не змінився. `request_log.py` і так збирав кроки запиту для консолі, тепер він ще й запам'ятовує останні 50 і ставить заголовок `X-Trace-Id`. `debug_page.py` віддає сторінку `/` і кроки за номером (`/debug/traces/{id}`). У `/docs` їх не видно: це не частина API нотаток.

## Що спробувати

1. Порівняй `storage.py` кроків 2 і 3: де зник SQL? Що стало замість `row_to_note`?
2. Дивись у консоль: SQL тепер пише SQLAlchemy (`notes.id, notes.title, ...`). Порівняй з SQL кроку 2.
3. `PATCH` лише `title` — у консолі `UPDATE notes SET title=?`.
4. Додай у `NoteRow` поле `content: Mapped[str] = mapped_column(default="")`, перезапусти сервер з **тим самим** `notes.db` і відкрий `GET /notes`. Прочитай помилку — і поверни як було. Це проблема кроку 4.
5. У Python-консолі з папки кроку:

   ```python
   from sqlalchemy import select
   from notes_app.tables import NoteRow
   print(select(NoteRow).where(NoteRow.done == False).order_by(NoteRow.id))
   ```

   `print` запиту показує SQL, який він дасть, — як `print(queryset.query)` у Django.

## Django ↔ FastAPI

| Що | Django | Тут |
|---|---|---|
| опис таблиці | `models.py`, `class Note(models.Model)` | `tables.py`, `class NoteRow(Base)` |
| хто відкриває сесію | Django сам | `get_session` з `yield` |
| вибірка | `Note.objects.filter(...)` — ледача, `QuerySet` | `select(NoteRow).where(...)` — запит; виконує `session.scalars(...)` |
| зберегти | `note.save()` — одразу в базу | `session.add(row)` + `session.commit()` — коли скажеш |
| модель → JSON | `ModelSerializer` (DRF) | `Note.model_validate(row)` (`from_attributes`) |
| створити таблиці | `migrate` | `create_all` (лише нові таблиці) → міграції в кроці 4 |

## Документація простими словами

- SQLAlchemy ORM (англійською): [швидкий старт ORM](https://docs.sqlalchemy.org/en/20/orm/quickstart.html) — клас-таблиця, `Session`, `select`, `add`, `commit`; [опис таблиць класами](https://docs.sqlalchemy.org/en/20/tutorial/metadata.html#declaring-mapped-classes) — `DeclarativeBase`, `Mapped`, `mapped_column`; [`select`, `where`, `order_by`](https://docs.sqlalchemy.org/en/20/tutorial/data_select.html); [зміна і видалення через ORM](https://docs.sqlalchemy.org/en/20/tutorial/orm_data_manipulation.html).
- FastAPI: [SQL (реляційні) бази даних](https://fastapi.tiangolo.com/tutorial/sql-databases/) — та сама будова: engine, `SessionDep`, `session.add/commit/refresh/get/delete` (на SQLModel).
- Pydantic: [`from_attributes`](https://docs.pydantic.dev/latest/concepts/models/#arbitrary-class-instances).
- Django: [моделі](https://docs.djangoproject.com/en/5.2/topics/db/models/), [запити](https://docs.djangoproject.com/en/5.2/topics/db/queries/) — для порівняння.

## Тести

```bash
pytest -q
```

Ті самі тести + `test_note_from_orm_object`: `Note.model_validate(NoteRow(...))` дає ту саму модель.

## У книзі

[10. ORM: клас = таблиця](https://nikoriakviktor.github.io/news_hub/notes_tutorial/10_orm/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 4](../step_04_alembic/README.md): нове поле `content` — і міграції Alembic, які змінюють таблицю, не втрачаючи нотаток.
