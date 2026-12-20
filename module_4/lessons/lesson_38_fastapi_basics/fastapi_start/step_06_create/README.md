# Крок 6. Створити нотатку (POST)

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 5](../step_05_query_params/README.md) · [Карта кроків](../README.md) · [Крок 7 →](../step_07_response_model/README.md)

**Що нового порівняно з [кроком 5](../step_05_query_params/README.md):** `POST`, тіло JSON, модель `NoteCreate`, статус 201.

Порівняй з попереднім кроком: у PyCharm виділи `../step_05_query_params/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes?search=&done=&limit=` | пошук, фільтр, кількість | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |
| `POST` | `/notes` | створити нотатку | 201, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_06_create
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Дані для створення приходять не в адресі, а в **тілі** запиту як JSON. Яким має бути тіло, описує модель Pydantic з уроку 37:

```python
class NoteCreate(BaseModel):
    title: str              # обов'язкове
    done: bool = False      # необов'язкове

@app.post("/notes", status_code=201)
def create_note(note: NoteCreate):            # модель → з тіла
    new_id = max(NOTES, default=0) + 1
    NOTES[new_id] = {"id": new_id, **note.model_dump()}
    return NOTES[new_id]
```

`id` клієнт не надсилає — його дає сервер. Тому в `NoteCreate` немає поля `id`.

**Що спробувати.** У `/docs` → **POST /notes → Try it out**, тіло:

```json
{"title": "Прочитати книгу"}
```

→ `201 {"id": 4, "title": "Прочитати книгу", "done": false}`. Далі:

- тіло `{}` → `422 Field required`
- тіло `{"title": "x", "done": "може"}` → `422`: `done` має бути `true` або `false`
- **GET /notes** → нотатка 4 вже в списку

У консолі — що прийшло в тілі і що з нього зробив FastAPI:

```text
──► POST /notes   тіло: {"title": "Прочитати книгу"}
    ендпоінт create_note(note=NoteCreate(title='Прочитати книгу', done=False))
◄── 201 POST /notes · 3.4 мс

──► POST /notes   тіло: {}
◄── 422 POST /notes · 0.4 мс   ← FastAPI відповів сам, наш код не викликався
```

Клієнт надіслав JSON без `done`, а функція отримала готовий об'єкт `NoteCreate` з `done=False`.

**Правило:** параметр-модель Pydantic (`note: NoteCreate`) → береться з тіла запиту.

**У книзі:**

- [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/): спершу тіло перевіряється вручну, потім [як це вирішує FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#solution) і [як працює всередині](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#inside)
- [Моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/)
- [Коди успіху: 201 і 204](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#status-codes)

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Тіло запиту](https://fastapi.tiangolo.com/uk/tutorial/body/)

- Тіло — дані, які клієнт надсилає в запиті (зазвичай JSON). Для `POST` — нормально, для `GET` — ні.
- [Створи модель даних](https://fastapi.tiangolo.com/uk/tutorial/body/#create-your-data-model): клас від `BaseModel`. Поле без значення за замовчуванням — обов'язкове (`title: str`), зі значенням — ні (`done: bool = False`).
- [Оголоси її як параметр](https://fastapi.tiangolo.com/uk/tutorial/body/#declare-it-as-a-parameter): `note: NoteCreate` — і FastAPI знає, що це тіло.
- [Що FastAPI робить сам](https://fastapi.tiangolo.com/uk/tutorial/body/#results): читає JSON → перетворює типи → перевіряє (помилка → `422` з поясненням) → дає функції готовий об'єкт → додає схему в `/docs`.
- [Використання моделі](https://fastapi.tiangolo.com/uk/tutorial/body/#use-the-model): у функції доступ до полів через крапку (`note.title`), `note.model_dump()` — словник.
- [Тіло + шлях + запит](https://fastapi.tiangolo.com/uk/tutorial/body/#request-body-path-query-parameters) — правило, звідки береться параметр:

| Параметр | Звідки |
|---|---|
| ім'я є в шляху | шлях |
| простий тип (`int`, `str`, `bool`…) | рядок запиту |
| модель Pydantic | тіло |

### [Код статусу відповіді](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/)

- `@app.post(..., status_code=201)` — успішне створення відповідає `201 Created`, а не `200`. Статус видно і в `/docs`.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [2. перша модель](../PYDANTIC.md#2-перша-модель), [3. обов'язкові й необов'язкові поля](../PYDANTIC.md#3-обовязкові-й-необовязкові-поля--усі-варіанти), [4. типи полів](../PYDANTIC.md#4-типи-полів--найчастіші), [6. вкладені моделі](../PYDANTIC.md#6-вкладені-моделі-і-списки-моделей), [8. як читати помилки](../PYDANTIC.md#8-помилки-перевірки-як-їх-читати), [17. як це у FastAPI](../PYDANTIC.md#17-як-усе-це-виглядає-у-fastapi), [19. типові помилки](../PYDANTIC.md#19-типові-помилки).

- [Моделі](https://docs.pydantic.dev/latest/concepts/models/): клас від `BaseModel` з полями-анотаціями. [Як користуватися моделлю](https://docs.pydantic.dev/latest/concepts/models/#basic-model-usage): створити, читати поля через крапку.
- [Методи моделі](https://docs.pydantic.dev/latest/concepts/models/#model-methods-and-properties): `model_dump()` — у словник, `model_validate()` — зі словника з перевіркою, `model_copy()` — копія.
- [Значення за замовчуванням](https://docs.pydantic.dev/latest/concepts/fields/#default-values): поле без значення — обов'язкове, зі значенням — ні.
- [Зайві дані](https://docs.pydantic.dev/latest/concepts/models/#extra-data): поле, якого немає в моделі (`{"title": "a", "color": "red"}`), за замовчуванням просто відкидається.
- [Помилки перевірки](https://docs.pydantic.dev/latest/errors/validation_errors/): немає `title` → [`missing`](https://docs.pydantic.dev/latest/errors/validation_errors/#missing).

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 7](../step_07_response_model/README.md) — `response_model`: що сервер обіцяє повернути. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
