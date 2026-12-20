# Крок 3. Параметр шляху

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 2](../step_02_more_endpoints/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_not_found/README.md)

**Що нового порівняно з [кроком 2](../step_02_more_endpoints/README.md):** параметр шляху `/notes/{note_id}`, `int` → 422 на `abc`.

Порівняй з попереднім кроком: у PyCharm виділи `../step_02_more_endpoints/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes` | усі нотатки | 200 |
| `GET` | `/notes/{note_id}` | одна нотатка (немає → `null`) | 200, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_03_path_params
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Частина адреси в `{…}` стає параметром функції. Назви мають збігатися:

```python
@app.get("/notes/{note_id}")
def get_note(note_id: int):        # "2" з адреси → число 2
    return NOTES.get(note_id)
```

Анотація `int` — це правило. FastAPI перевіряє його **до** виклику функції.

**Що спробувати:**

- http://127.0.0.1:8000/notes/2 → нотатка 2
- http://127.0.0.1:8000/notes/abc → `422`: `note_id: int`, а `abc` — не число. Твоя функція навіть не викликалась.
- http://127.0.0.1:8000/notes/99 → `null`. Помилки немає, а мала б бути — наступний крок.

У консолі сервера — різниця між `2` і `abc`:

```text
──► GET /notes/2
    ендпоінт get_note(note_id=2)
◄── 200 GET /notes/2 · 4.7 мс

──► GET /notes/abc
◄── 422 GET /notes/abc · 0.3 мс   ← FastAPI відповів сам, наш код не викликався
```

`note_id=2` без лапок: функція отримала вже число. Для `abc` функцію не викликано зовсім.

Подивись тіло помилки 422: там є `loc` (де помилка: `["path", "note_id"]`), `msg` (що не так) і `input` (що прийшло). За ним клієнт розуміє, що виправити.

**У книзі:**

- [Параметр шляху](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path) і [обмеження для шляху `Path`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path-validation)
- [Підпис функції — це бланк](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#signature): чому анотація типу стає перевіркою

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Параметри шляху](https://fastapi.tiangolo.com/uk/tutorial/path-params/)

- [Параметр шляху з типом](https://fastapi.tiangolo.com/uk/tutorial/path-params/#path-parameters-with-types): `{note_id}` в адресі і `note_id: int` у функції — FastAPI передасть значення з адреси у функцію. Імена мають збігатися.
- [Перетворення даних](https://fastapi.tiangolo.com/uk/tutorial/path-params/#data-conversion): в адресі все — текст. Завдяки `int` функція отримає число `2`, а не рядок `"2"`.
- [Валідація даних](https://fastapi.tiangolo.com/uk/tutorial/path-params/#data-validation): `/notes/abc` → помилка `422` з поясненням, де і що не так. Перевірку робить [Pydantic](https://fastapi.tiangolo.com/uk/tutorial/path-params/#pydantic) — ти її не пишеш.
- [Порядок має значення](https://fastapi.tiangolo.com/uk/tutorial/path-params/#order-matters): якщо є `/notes/today` і `/notes/{note_id}`, фіксована адреса має йти **першою**, інакше `today` спробують перетворити на число.
- [Попередньо визначені значення](https://fastapi.tiangolo.com/uk/tutorial/path-params/#predefined-values): коли параметр може мати лише кілька значень, його тип — `Enum`. У `/docs` з'явиться випадний список.

### [Параметри шляху та валідація числових даних](https://fastapi.tiangolo.com/uk/tutorial/path-params-numeric-validations/)

- Окрім типу, можна задати межі: `note_id: Annotated[int, Path(ge=1)]` — id від 1. [Більше або дорівнює](https://fastapi.tiangolo.com/uk/tutorial/path-params-numeric-validations/#number-validations-greater-than-or-equal): `ge` (≥), `gt` (>), `le` (≤), `lt` (<). Цього в кроці немає — спробуй додати сам.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [5. перетворення](../PYDANTIC.md#5-перетворення-що-pydantic-приймає-а-що--ні), [8. як читати помилки](../PYDANTIC.md#8-помилки-перевірки-як-їх-читати).

- [Перетворення даних](https://docs.pydantic.dev/latest/concepts/models/#data-conversion): Pydantic перетворює текст `"2"` з адреси на число `2` — саме тому `note_id: int` працює.
- [Таблиця перетворень](https://docs.pydantic.dev/latest/concepts/conversion_table/): що в що Pydantic вміє перетворити (наприклад, `"2"` → `int` так, `"abc"` → ні).
- [Помилки перевірки](https://docs.pydantic.dev/latest/errors/validation_errors/): кожен `type` у відповіді `422` описаний тут. `/notes/abc` → [`int_parsing`](https://docs.pydantic.dev/latest/errors/validation_errors/#int_parsing).

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 4](../step_04_not_found/README.md) — `HTTPException` → 404. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
