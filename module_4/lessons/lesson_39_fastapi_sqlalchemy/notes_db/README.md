# notes_db — нотатки в базі даних: від сирого SQL до SQLAlchemy

Продовження [`fastapi_start`](../../lesson_38_fastapi_basics/fastapi_start/README.md). Там API нотаток зберігав дані в словнику — і забував усе після перезапуску. Тут ті самі нотатки переїжджають у **базу даних**. За 4 кроки — від SQL, написаного руками, до ORM і міграцій, як у Django.

**Головне правило папки:** змінюється лише **сховище**. `routers/notes.py` у всіх чотирьох кроках — той самий файл, що в [кроці 12](../../lesson_38_fastapi_basics/fastapi_start/step_12_project/README.md), ні символу різниці. Ендпоінти, `/docs`, запити — ті самі.

Цей файл — **карта**: обираєш крок і переходиш у його README.

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — той самий шлях як історія, з поясненнями й питаннями «Подумай»: розділи [8. Сирий SQL](https://nikoriakviktor.github.io/news_hub/notes_tutorial/08_raw_sql/), [9. SQLAlchemy](https://nikoriakviktor.github.io/news_hub/notes_tutorial/09_engine/), [10. ORM](https://nikoriakviktor.github.io/news_hub/notes_tutorial/10_orm/), [11. Міграції](https://nikoriakviktor.github.io/news_hub/notes_tutorial/11_migrations/), [17. Django чи FastAPI](https://nikoriakviktor.github.io/news_hub/notes_tutorial/django_or_fastapi/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Підготовка](#підготовка) · [Якщо Windows блокує SQLAlchemy](#якщо-windows-блокує-sqlalchemy) · [Запуск через WSL](#запуск-через-wsl)
- [Клієнт з Python: ноутбук `requests`](#клієнт-з-python-ноутбук-requests)
- [Django ORM ↔ SQLAlchemy](#django-orm--sqlalchemy)
- [Django чи FastAPI: що обрати](#django-чи-fastapi-що-обрати)
- [Чому SQLAlchemy, а не SQLModel](#чому-sqlalchemy-а-не-sqlmodel)
- [Типові помилки](#типові-помилки)
- [Далі: `news_hub`](#далі-news_hub)

## Карта кроків

| Крок | Папка | Тема | Що нового | Аналогія в Django |
|---|---|---|---|---|
| 1 | [`step_01_sqlite_raw/`](step_01_sqlite_raw/README.md) | Сирий SQL | `sqlite3`, `CREATE TABLE`, `SELECT/INSERT/UPDATE/DELETE` з `?`, з'єднання на запит, SQL-ін'єкція | `db.sqlite3`, `connection.cursor()` |
| 2 | [`step_02_engine_text/`](step_02_engine_text/README.md) | SQLAlchemy: `engine` | `DATABASE_URL`, пул з'єднань (`scope="lifespan"`), `text()`, параметри `:name`, `RETURNING` | `DATABASES` у `settings.py` |
| 3 | [`step_03_orm/`](step_03_orm/README.md) | ORM | клас `NoteRow` = таблиця, `select()`, `Session`, `from_attributes`; сторінка `/` — нотатки і шлях кожного запиту | `models.py`, `Note.objects`, `ModelSerializer` |
| 4 | [`step_04_alembic/`](step_04_alembic/README.md) | Міграції | Alembic, нове поле `content`, `upgrade` / `downgrade` | `makemigrations`, `migrate` |

```text
крок 12 fastapi_start   крок 1             крок 2               крок 3                 крок 4
словник у пам'яті   →   SQL руками    →    той самий SQL    →   SQL пише ORM:      →   схему змінюють
забуває все             файл notes.db      через engine:        клас NoteRow,          міграції Alembic
                        з'єднання          адреса + пул         select(), сесія        + поле content
                        на запит
```

```text
notes_db/
├── README.md                  ← ти тут: карта
├── requests_notes_db.ipynb    клієнт: requests до запущеного сервера + погляд у таблицю
├── dto_pydantic.ipynb         об'єкт ORM → Pydantic DTO → JSON (без сервера)
├── dto_api/                   те саме живим FastAPI + сторінка / з JSON і лічильником SQL
├── step_01_sqlite_raw/        sqlite3, SQL руками, sql_injection_demo.py
├── step_02_engine_text/       SQLAlchemy engine + text()
├── step_03_orm/               ORM: tables.py, select(), Session
├── step_04_alembic/           Alembic: alembic.ini, migrations/, поле content
└── engine_basics/             без FastAPI: echo=True, шари Core, MetaData/Table, sync і async engine, sessionmaker, Enum, час, Annotated
```

## Що міняється від кроку до кроку

| Файл | Крок 12 | Крок 1 | Крок 2 | Крок 3 | Крок 4 |
|---|---|---|---|---|---|
| `routers/notes.py` | ендпоінти | = | = | = | = |
| `schemas.py` | моделі | = | = | + `from_attributes` | + `content` |
| `storage.py` | словник | SQL з `?` | SQL з `:name` у `text()` | `select()`, `session` | = |
| `db.py` | — | `init_db`, `get_connection` | `get_engine`, `get_connection` | `get_engine`, `get_session`, `create_all` | без `create_all` |
| `tables.py` | — | — | — | `NoteRow` | + `content` |
| `migrations/` | — | — | — | — | `0001`, `0002` |

Ланцюжок залежностей у кожному кроці — той, який обіцяв крок 12: **дороге — один раз, дешеве — на запит**.

| | Один раз під час старту (`scope="lifespan"`) | На кожен запит (`yield`) |
|---|---|---|
| крок 12 | `get_storage`: словник | — |
| крок 1 | `init_db`: таблиця | `get_connection`: `sqlite3.connect` |
| крок 2 | `get_engine`: engine + пул | `get_connection`: з'єднання з пулу |
| кроки 3–4 | `get_engine`: engine + пул | `get_session`: сесія ORM |

## Підготовка

Середовище — те саме, що для `fastapi_start` ([Підготовка](../../lesson_38_fastapi_basics/fastapi_start/README.md#підготовка-один-раз)). Нові бібліотеки — у `requirements.txt` кроків 2 і 4:

```bash
pip install -r step_04_alembic/requirements.txt
```

Кожен крок запускається з **його** папки:

```bash
cd step_01_sqlite_raw
```

```bash
fastapi dev
```

Python 3.11+. Команди для Windows, Linux і macOS — [Запуск на Windows, Linux, macOS](../../RUNNING.md); нижче — дві пастки, які трапляються саме в цьому уроці.

У кожному кроці з'являється свій файл `notes.db`. Видалив його — наступний старт (кроки 1–3) або `alembic upgrade head` (крок 4) створить базу заново з трьома нотатками.

У консолі сервера тепер видно не лише запити, а й **кожен SQL**, який пішов у базу (рядки `SQL  ...`).

### Якщо Windows блокує SQLAlchemy

На деяких Windows (Smart App Control або інша політика безпеки) `fastapi dev` падає вже на `from sqlalchemy import ...`:

```text
ImportError: DLL load failed while importing _cache_key_cy: An Application Control policy has blocked this file.
```

Код уроку тут ні до чого. SQLAlchemy має скомпільовані модулі (`.pyd`) для швидкості, і Windows не дає Python їх завантажити. Поруч лежать ті самі модулі на чистому Python, але Python бере `.pyd` першим. Рішення — один раз поставити офіційну збірку SQLAlchemy **на чистому Python**: на PyPI вона лежить поруч зі звичайною, файл `sqlalchemy-…-py3-none-any.whl`. PowerShell, у своєму `.venv`:

```powershell
pip download sqlalchemy --no-deps --only-binary :all: --platform any -d $env:TEMP\sa_wheel
pip install --force-reinstall --no-deps (Get-ChildItem $env:TEMP\sa_wheel\sqlalchemy-*-py3-none-any.whl).FullName
```

Перша команда лише завантажує файл (`--platform any` — збірку без `.pyd`), друга ставить його замість звичайної. Збирати SQLAlchemy з вихідного коду (`--no-binary sqlalchemy`) не допоможе: якщо на комп'ютері є компілятор, збірка знову створить ті самі `.pyd`.

Перевірка: має надрукувати `False` (скомпільованих модулів немає), і тоді `fastapi dev` запуститься.

```powershell
python -c "from sqlalchemy.util import has_compiled_ext; print(has_compiled_ext())"
```

Для навчального проєкту різниці в швидкості не помітиш. Smart App Control заради цього не вимикай: увімкнути його знову можна лише перевстановленням Windows.

Ще одна причина помилок імпорту — запуск не з тієї папки. `fastapi dev` запускай з папки кроку (там `pyproject.toml`), а не з `notes_app`.

### Запуск через WSL

Другий шлях, якщо Windows блокує SQLAlchemy: запускати кроки в WSL (Linux усередині Windows). Політика Windows там не діє, а браузер на Windows однаково відкриває сервер за адресою `127.0.0.1`.

Windows-середовище `.venv` у WSL не працює: там `.pyd` і `python.exe`, а WSL потрібні Linux-пакети. Тому в WSL — окреме середовище; створи його один раз:

```bash
python3 -m venv ~/.venvs/notes
```

Далі — три кроки.

**1.** Відкрий термінал WSL (Ubuntu) і перейди в папку кроку. Диск `C:` у WSL — це `/mnt/c`, тому шлях повний:

```bash
cd /mnt/c/Users/<твоє_ім'я>/PycharmProjects/PY-Course-Victor-Nikoriak-22-09-2026/module_4/lessons/lesson_39_fastapi_sqlalchemy/notes_db/step_03_orm
```

**2.** Увімкни середовище і постав бібліотеки кроку (`pip install` — один раз на крок):

```bash
source ~/.venvs/notes/bin/activate
```

```bash
pip install -r requirements.txt
```

**3.** Запусти сервер:

```bash
fastapi dev --port 8001
```

У браузері на Windows: http://127.0.0.1:8001/ — нотатки і шлях кожного запиту, http://127.0.0.1:8001/docs — API.

Чому так:

| Що | Навіщо |
|---|---|
| `cd /mnt/c/...` повним шляхом | після відкриття WSL ти в домашній папці `~`; відносний шлях `module_4/...` звідти не знайдеться |
| середовище в `~/.venvs`, а не в папці проєкту | файли на `/mnt/c` з WSL читаються повільно; встановлення туди займає в рази довше |
| запуск з папки кроку, а не з `notes_app` | там `pyproject.toml`, з якого `fastapi dev` бере застосунок |
| `--port 8001` | якщо 8000 уже зайнятий (наприклад, сервером з Windows), буде `Address already in use` |

Наступного разу — лише `cd` до потрібного кроку, `source ~/.venvs/notes/bin/activate` і `fastapi dev --port 8001`. Для кроку 4 (Alembic) спершу `pip install -r requirements.txt` у його папці.

## Клієнт з Python: ноутбук `requests`

[`requests_notes_db.ipynb`](requests_notes_db.ipynb) — запити до запущеного сервера з Python (`requests`): `POST`, `PATCH`, `DELETE`, а після кожного — погляд прямо в таблицю `notes`. Плюс «перезапусти сервер — нотатки на місці».

[`dto_pydantic.ipynb`](dto_pydantic.ipynb) — як вивести результат запиту в Pydantic і JSON: DTO з `from_attributes`, `model_dump` / `model_dump_json`, вкладені DTO для зв'язків (і чому не по колу), N+1 і `DetachedInstanceError` при перетворенні, DTO для рядка з агрегатом (`label`, `cast`), той самий результат через `response_model` у FastAPI. Самодостатній: SQLite в пам'яті, сервер не потрібен.

[`dto_api/`](dto_api/) — ті самі DTO у FastAPI-проєкті: `fastapi dev` і http://127.0.0.1:8000/ — сторінка з кнопками запитів (`/api/notebooks`, `/api/notes`, `/api/stats`, …), JSON деревом і кількістю SQL на кожну відповідь. У README — що там покращено порівняно з поширеним прикладом `index.html` + `/workers` і готові інструменти (`/docs`, SQLModel, SQLAdmin, fastapi-pagination).

Чому `POST` не можна передати як `GET` з `?title=...` — докладно в ноутбуці кроку 12: [`requests_notes.ipynb`](../../lesson_38_fastapi_basics/fastapi_start/step_12_project/requests_notes.ipynb).

## Django ORM ↔ SQLAlchemy

| Що | Django ORM | SQLAlchemy 2 | SQL |
|---|---|---|---|
| таблиця | `class Note(models.Model)` | `class NoteRow(Base)` | `CREATE TABLE notes` |
| поле | `title = models.CharField(max_length=100)` | `title: Mapped[str] = mapped_column(String(100))` | `title VARCHAR(100) NOT NULL` |
| усі | `Note.objects.all()` | `session.scalars(select(NoteRow)).all()` | `SELECT ... FROM notes` |
| фільтр | `.filter(done=False)` | `.where(NoteRow.done == False)` | `WHERE done = 0` |
| містить | `.filter(title__contains="мол")` | `.where(NoteRow.title.contains("мол"))` | `WHERE title LIKE '%мол%'` |
| без регістру | `.filter(title__icontains="мол")` | `.where(NoteRow.title.icontains("мол"))` | `lower(title) LIKE lower(...)` |
| порядок | `.order_by("-id")` | `.order_by(NoteRow.id.desc())` | `ORDER BY id DESC` |
| сторінка | `[20:30]` | `.offset(20).limit(10)` | `LIMIT 10 OFFSET 20` |
| одна за id | `Note.objects.get(pk=1)` | `session.get(NoteRow, 1)` | `WHERE id = 1` |
| кількість | `.count()` | `session.scalar(select(func.count()).select_from(NoteRow))` | `SELECT count(*)` |
| створити | `Note.objects.create(title="...")` | `session.add(NoteRow(title="...")); session.commit()` | `INSERT` |
| змінити | `note.title = "..."; note.save()` | `row.title = "..."; session.commit()` | `UPDATE` |
| видалити | `note.delete()` | `session.delete(row); session.commit()` | `DELETE` |
| побачити SQL | `print(qs.query)` | `print(select(...))` | — |
| міграції | `makemigrations` / `migrate` | `alembic revision --autogenerate` / `alembic upgrade head` | `ALTER TABLE` |

Головна різниця в характері: Django ORM **зберігає одразу** (`save()`), SQLAlchemy — **коли скажеш** (`commit()` для всієї сесії). Тому в SQLAlchemy кілька змін легко зробити однією транзакцією, але легко й забути `commit()`.

Як називаються ці два підходи:

| | Django ORM | SQLAlchemy |
|---|---|---|
| патерн | **Active Record**: об'єкт сам себе зберігає — `note.save()`, `note.delete()` | **Data Mapper + Unit of Work**: об'єкт лише дані, зберігає окрема `Session` — `session.add(row)`, `session.commit()` |
| коли SQL іде в базу | одразу, на кожен `save()` | на `commit()`, усі зміни сесії однією транзакцією |
| кілька змін «все або нічого» | `with transaction.atomic():` | так працює кожна сесія |

Це саме порівняння на **всіх** таблицях Django-проєкту нотаток (записники, теги, M:N, нагадування, списки), за п'ятьма підмовами SQL і з міграціями Django ↔ Alembic — у [`../orm_compare/`](../orm_compare/README.md) та інфографіці [`Django ORM і SQLAlchemy.html`](../orm_compare/Django%20ORM%20і%20SQLAlchemy.html).

## Django чи FastAPI: що обрати

Ти зробив той самий застосунок нотаток двічі. Ось що вийшло.

| Що потрібно | Django | FastAPI |
|---|---|---|
| HTML-сторінки, шаблони, форми | ✅ вбудовано: шаблони, `forms`, crispy | ⚠️ можна (Jinja2), але це не його сила |
| адмінка | ✅ `admin.site.register(Note)` — і готово | ❌ немає; сторонні бібліотеки |
| вхід, користувачі, сесії | ✅ `django.contrib.auth` | ⚠️ збираєш сам: OAuth2, JWT (урок 41) |
| база, ORM, міграції | ✅ вбудовано, одне рішення для всіх | ⚠️ вибираєш сам: `sqlite3`, SQLAlchemy, SQLModel + Alembic (ця папка) |
| JSON API | ⚠️ окрема бібліотека DRF: серіалізатори, ViewSet | ✅ це його головна робота |
| перевірка вхідних даних | форми / серіалізатори — окремий код | ✅ з анотацій типів (Pydantic), без окремого коду |
| документація API | ⚠️ DRF + `drf-spectacular`, описи — декораторами | ✅ `/docs` з типів автоматично |
| async (тисячі одночасних з'єднань, WebSocket) | ⚠️ є, але ORM здебільшого синхронний | ✅ `async def` від початку |
| скільки коду до першого CRUD API | модель + серіалізатор + ViewSet + router + urls | функції з анотаціями |
| структура проєкту | ✅ одна, однакова в усіх проєктах | ⚠️ вирішуєш сам (крок 12: `routers/`, `schemas.py`, `storage.py`) |

**Коротко:**

- **Django** — «усе включено»: сайт зі сторінками, адмінкою і користувачами, де рішення вже прийняті за тебе. Платиш тим, що API — окрема надбудова (DRF), а все працює так, як вирішив Django.
- **FastAPI** — «збери сам»: швидкий, типізований API, документація з коробки, async. Платиш тим, що базу, міграції, вхід і структуру вибираєш і підключаєш сам — саме це ти робив у кроках 1–4.

| Проєкт | Що обрати |
|---|---|
| сайт з адмінкою, формами, кабінетом користувача | Django |
| API для мобільного застосунку чи фронтенду (React, Vue) | FastAPI (або Django + DRF, якщо команда знає Django) |
| мікросервіс, бот, ML-модель за API, багато одночасних з'єднань | FastAPI |
| навчальний проєкт «зрозуміти, як усе працює всередині» | FastAPI: кожен шар видно |

## Чому SQLAlchemy, а не SQLModel

[Офіційний туторіал FastAPI](https://fastapi.tiangolo.com/tutorial/sql-databases/) показує базу на **SQLModel** — бібліотеці автора FastAPI. SQLModel — це SQLAlchemy і Pydantic в одному класі: одна модель і таблиця, і схема API.

Ми беремо SQLAlchemy напряму, бо:

1. SQLModel працює **поверх** SQLAlchemy: `select`, `Session`, `engine`, `commit` — ті самі. Знаючи SQLAlchemy, SQLModel прочитаєш одразу, навпаки — ні.
2. Два класи (`NoteRow` для бази, `Note` для API) явно показують межу, яку SQLModel ховає: що лежить у базі ≠ що бачить клієнт.
3. SQLAlchemy + Alembic — найпоширеніша пара в проєктах на FastAPI і не лише; на ній побудований `news_hub`.

## Типові помилки

| Симптом | Причина | Що зробити |
|---|---|---|
| `POST` відповів `201`, а нотатки в базі немає | немає `commit()` — з'єднання закрилось, транзакція відкотилась | `conn.commit()` / `session.commit()` після змін |
| `sqlite3.ProgrammingError: SQLite objects created in a thread can only be used in that same thread` | `def`-ендпоінти FastAPI виконує в різних потоках | `sqlite3.connect(..., check_same_thread=False)` (крок 1) |
| `no such table: notes` | таблицю не створили: крок 4 без міграцій | `alembic upgrade head` |
| `no such column: notes.content` | поле в класі є, а в базі — ні; `create_all` існуючу таблицю не змінює | міграція (крок 4) або, локально, видалити `notes.db` |
| пошук `Мол` не знаходить «молоко» | `LIKE` у SQLite без регістру лише для латиниці | шукати в нижньому регістрі; PostgreSQL — `ILIKE` |
| нотатка з лапкою в тексті ламає запит або видаляє зайве | SQL складено f-рядком — ін'єкція | лише параметри: `?`, `:name`, ORM |
| `alembic revision --autogenerate` створює порожню міграцію | `target_metadata` у `env.py` не вказує на `Base.metadata`, або класи не імпортовано | `from notes_app.tables import Base`; `target_metadata = Base.metadata` |
| `Cannot add a NOT NULL column with default value NULL` | нова колонка `NOT NULL` без `server_default` | `server_default=""` у `mapped_column` |
| `ImportError: DLL load failed while importing _cache_key_cy: An Application Control policy has blocked this file` | Windows блокує скомпільовані модулі SQLAlchemy | поставити збірку на чистому Python — [Якщо Windows блокує SQLAlchemy](#якщо-windows-блокує-sqlalchemy) |
| `Note` не читає `NoteRow`: `Input should be a valid dictionary or instance of Note` | у `Note` немає `from_attributes=True` | `model_config = ConfigDict(from_attributes=True)` |

## Наступний урок: middleware і Redis

Урок 40 продовжує ці самі нотатки (від `step_04_alembic`): власні middleware, CORS і GZip, кеш у Redis, rate limit — і ті самі middleware у Django для порівняння: [`lesson_40_middleware_redis/notes_middleware`](../../lesson_40_middleware_redis/notes_middleware/README.md).

## Далі: `news_hub`

[`news_hub`](../news_hub/README.md) — та сама будова на більшому проєкті: новинний агрегатор з тим самим шаром «сховище над базою». Читай його **після** нотаток — він складніший, бо додає одразу кілька речей:

| У нотатках | У `news_hub` | Що нового там |
|---|---|---|
| `storage.py`, `NoteStorage` | `repository.py`, `NewsRepository` | загальний `BaseRepository` для CRUD |
| `tables.py`, `NoteRow` | `tables.py`, `NewsRow` | `url` з `unique=True`, індекси |
| `db.py`: `get_engine`, `get_session` | `db.py`: `make_engine`, `get_db` | **async** SQLAlchemy (`AsyncSession`, `await`), `COMMIT` у залежності до відповіді |
| `def`-ендпоінти | `async def`-ендпоінти | асинхронний збір новин |
| SQLite | SQLite або PostgreSQL з `docker-compose.yml` | справжній сервер бази |
| `INSERT` по одній | `INSERT ... ON CONFLICT DO NOTHING` | дублікати відсікає база; `409 Conflict` |
| `0001`, `0002` | `0001_news_table.py` | — |

Ноутбук уроку: [`note_lesson_39_sqlalchemy.ipynb`](../note_lesson_39_sqlalchemy.ipynb).
