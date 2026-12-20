# Крок 8. Змінити і видалити (CRUD)

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 7](../step_07_response_model/README.md) · [Карта кроків](../README.md) · [Крок 9 →](../step_09_validation_docs/README.md)

**Що нового порівняно з [кроком 7](../step_07_response_model/README.md):** `PATCH`, `DELETE`, 204, спільна функція `find_note`.

Порівняй з попереднім кроком: у PyCharm виділи `../step_07_response_model/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes?search=&done=&limit=` | список | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити | 201, 422 |
| `PATCH` | `/notes/{note_id}` | змінити лише надіслані поля | 200, 404, 422 |
| `DELETE` | `/notes/{note_id}` | видалити | 204, 404 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_08_crud
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Ще дві операції, і CRUD повний:

| Операція | Метод і шлях | Успіх |
|---|---|---|
| Create | `POST /notes` | `201` + нотатка |
| Read | `GET /notes`, `GET /notes/{id}` | `200` |
| Update | `PATCH /notes/{id}` | `200` + нотатка |
| Delete | `DELETE /notes/{id}` | `204`, тіла немає |

Для `PATCH` окрема модель, де всі поля необов'язкові. `exclude_unset=True` віддає лише ті поля, які клієнт справді надіслав:

```python
class NoteUpdate(BaseModel):
    title: str | None = None
    done: bool | None = None

note.update(changes.model_dump(exclude_unset=True))   # {"done": true} → змінюється лише done
```

Перевірка «чи є така нотатка» тепер потрібна трьом ендпоінтам. Щоб не копіювати `if` тричі, вона винесена у функцію `find_note`.

**Що спробувати** в `/docs`:

1. **PATCH /notes/1**, тіло `{"done": true}` → змінилось лише `done`, `title` лишився.
2. **DELETE /notes/1** → `204`.
3. **GET /notes/1** → `404`.
4. **PATCH /notes/99** → `404` від `find_note`.

**Чому `exclude_unset`:** без нього `model_dump()` поверне `{"title": None, "done": True}`, і назва нотатки зітреться.

**У книзі:**

- [Часткове оновлення: `PATCH`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#patch)
- [Коди успіху: 201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes)
- [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/): чим `PATCH` відрізняється від `PUT`

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Тіло — оновлення](https://fastapi.tiangolo.com/uk/tutorial/body-updates/)

- [Оновлення з PUT](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#update-replacing-with-put) — **заміна** всього об'єкта. [Попередження](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#warning-about-replacing): поле, якого клієнт не надіслав, отримає значення за замовчуванням — і старе значення зітреться.
- [Часткові оновлення з PATCH](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#partial-updates-with-patch) — змінити лише надіслані поля. Тому модель для `PATCH` має всі поля необов'язкові.
- [exclude_unset](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#using-pydantics-exclude-unset-parameter): `changes.model_dump(exclude_unset=True)` — лише ті поля, які клієнт справді надіслав.
- [update у Pydantic](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#using-pydantics-update-parameter): `note.model_copy(update=changes)` — копія моделі зі зміненими полями. Так зроблено в кроці 12.
- [Підсумок](https://fastapi.tiangolo.com/uk/tutorial/body-updates/#partial-updates-recap): дістати збережене → взяти лише надіслані поля → злити → зберегти → повернути.

### [Код статусу відповіді](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/#about-http-status-codes)

- `204 No Content` — успіх без тіла відповіді. Підходить для `DELETE`.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [13. копія і `PATCH`](../PYDANTIC.md#13-копія-і-часткове-оновлення-patch), [11. модель → словник / JSON](../PYDANTIC.md#11-модель--словник--json).

- [Включення і виключення полів](https://docs.pydantic.dev/latest/concepts/serialization/#as-parameters-to-the-serialization-methods): `model_dump(exclude_unset=True)` — лише ті поля, які справді передали. Основа `PATCH`.
- [Копія моделі](https://docs.pydantic.dev/latest/concepts/models/#model-copy): `note.model_copy(update={...})` — нова модель зі зміненими полями.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 9](../step_09_validation_docs/README.md) — `Field`, `Query(ge=, le=)`, `summary`, `tags`, опис API. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
