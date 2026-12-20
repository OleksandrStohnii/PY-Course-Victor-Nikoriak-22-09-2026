# Урок 39. FastAPI і база даних: SQL, SQLAlchemy, Alembic

У папці чотири речі. **Починай з першої.**

| Що | Для чого |
|---|---|
| [`notes_db/`](notes_db/README.md) | **основа уроку.** API нотаток з уроку 38 переїжджає зі словника в базу SQLite: 4 кроки від сирого SQL до SQLAlchemy ORM і міграцій Alembic, з аналогіями з Django-проєктом нотаток. Роутер не змінюється — змінюється лише сховище |
| [`note_lesson_39_sqlalchemy.ipynb`](note_lesson_39_sqlalchemy.ipynb) | ноутбук уроку на `notes_db`: 9 вправ — SQL руками, ін'єкція, «перезапуск», `text()`, ORM, міграції |
| [`orm_compare/`](orm_compare/README.md) | **порівняння Django ORM і SQLAlchemy** на всіх таблицях Django-проєкту нотаток: п'ять підмов SQL (DDL, DML, DQL, TCL, DCL), класи → таблиці, міграції Django ↔ Alembic. Інфографіка: [`Django ORM і SQLAlchemy.html`](orm_compare/Django%20ORM%20і%20SQLAlchemy.html) |
| [`news_hub/`](news_hub/README.md) | **додатково**, складніше: новинний агрегатор на тих самих ідеях — async SQLAlchemy, PostgreSQL, `ON CONFLICT`, `409` |

Ще два ноутбуки — клієнти на `requests` до запущеного сервера:

- [`requests_notes.ipynb`](../lesson_38_fastapi_basics/fastapi_start/step_12_project/requests_notes.ipynb) (урок 38, крок 12) — `POST`, `PATCH`, `DELETE` і чому дані для `POST` не передати в `?query`;
- [`notes_db/requests_notes_db.ipynb`](notes_db/requests_notes_db.ipynb) — ті самі запити до бази: SQL у консолі сервера, рядки в таблиці, перезапуск.

## Шлях уроку

```text
урок 38: fastapi_start, крок 12      notes_db                                                   news_hub
нотатки в словнику              →    1 сирий SQL → 2 engine + text() → 3 ORM → 4 Alembic    →   те саме на async і PostgreSQL
забуває все після перезапуску        файл notes.db, роутер без змін                              (додатково)
```

Що обрати — Django чи FastAPI — і чим вони відрізняються саме в роботі з базою: [`notes_db/README.md` → «Django чи FastAPI: що обрати»](notes_db/README.md#django-чи-fastapi-що-обрати).

Презентація уроку: [`Як FastAPI працює з базою.html`](Як%20FastAPI%20працює%20з%20базою.html). Інфографіка порівняння ORM (п'ять підмов SQL з уроку 30 — на Django і на SQLAlchemy): [`orm_compare/Django ORM і SQLAlchemy.html`](orm_compare/Django%20ORM%20і%20SQLAlchemy.html).
