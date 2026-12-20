# Крок 7. Модель відповіді

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 6](../step_06_create/README.md) · [Карта кроків](../README.md) · [Крок 8 →](../step_08_crud/README.md)

**Що нового порівняно з [кроком 6](../step_06_create/README.md):** `response_model`: що сервер обіцяє повернути.

Порівняй з попереднім кроком: у PyCharm виділи `../step_06_create/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes?search=&done=&limit=` | список без поля `secret` | 200, 422 |
| `GET` | `/notes/{note_id}` | одна нотатка без `secret` | 200, 404, 422 |
| `POST` | `/notes` | створити нотатку | 201, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_07_response_model
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Дві моделі — для входу і для виходу:

| Модель | Напрям | Поля |
|---|---|---|
| `NoteCreate` | клієнт → сервер | `title`, `done` |
| `Note` | сервер → клієнт | `id`, `title`, `done` |

```python
@app.get("/notes/{note_id}", response_model=Note)
def get_note(note_id: int):
    return NOTES[note_id]        # у словнику є "secret" → у відповідь не потрапить
```

`response_model` — це обіцянка сервера: «повертаю саме такі поля». FastAPI перевіряє відповідь і відкидає все зайве.

**Що спробувати:**

- http://127.0.0.1:8000/notes/1 → без поля `secret`, хоча у словнику воно є: `response_model=Note` віддає лише поля моделі.
- `/docs` → унизу розділ **Schemas**: `Note`, `NoteCreate`. Клієнт ще до запиту знає, які поля прийдуть.
- Прибери `response_model=Note` у `get_note`, збережи файл і знову відкрий `/notes/1`: `secret` з'явиться у відповіді. Поверни як було.

**Навіщо:** у справжньому проєкті так ховають хеш пароля, внутрішні поля бази тощо.

**`response_model=` чи анотація `-> Note`.** Тут функція повертає **словник з зайвим полем**, а клієнт має бачити модель `Note` — тому `response_model=Note`. Коли функція повертає саму модель (`Note(...)`), тип відповіді пишуть звичайною анотацією Python:

```python
@app.get("/notes/{note_id}")
def get_note(note_id: int) -> Note:      # FastAPI бере тип відповіді з анотації
    return Note(id=1, title="Купити молоко", done=False)
```

| Функція повертає | Як записати |
|---|---|
| ту саму модель, яку бачить клієнт | `def f(...) -> Note:` |
| щось інше (словник, внутрішню модель із секретами) | `response_model=Note` у декораторі |

Так зроблено в [кроці 12](../step_12_project/README.md): там сховище віддає моделі `Note`, і ендпоінти пишуть `-> Note`.

**У книзі:**

- [Модель відповіді](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-model): історія [«зайве поле у відповіді»](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#story) і [що буде, коли функція повернула не те](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-validation)

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Модель відповіді — тип, що повертається](https://fastapi.tiangolo.com/uk/tutorial/response-model/)

- Документація пропонує два способи сказати, що поверне ендпоінт: [тип повернення](https://fastapi.tiangolo.com/uk/tutorial/response-model/#return-type-and-data-filtering) в анотації (`def f() -> Note`) або [параметр response_model](https://fastapi.tiangolo.com/uk/tutorial/response-model/#response-model-parameter) у декораторі.
- За цим типом FastAPI **перевіряє** відповідь, **відкидає** зайві поля, **документує** схему в `/docs` і **перетворює** в JSON.
- [response_model або тип повернення](https://fastapi.tiangolo.com/uk/tutorial/response-model/#response-model-or-return-type): якщо функція повертає не те, що має бачити клієнт (як тут — словник з `secret`), пиши `response_model=Note`. Він [важливіший](https://fastapi.tiangolo.com/uk/tutorial/response-model/#response-model-priority) за анотацію.
- [Фільтрація даних](https://fastapi.tiangolo.com/uk/tutorial/response-model/#fastapi-data-filtering): ти повертаєш «більше», клієнт отримує лише поля моделі. Так ховають паролі й службові поля.
- [Подивитися в документації](https://fastapi.tiangolo.com/uk/tutorial/response-model/#see-it-in-the-docs): схема відповіді — у `/docs`, розділ **Schemas**.
- [response_model_exclude_unset](https://fastapi.tiangolo.com/uk/tutorial/response-model/#use-the-response-model-exclude-unset-parameter): не віддавати поля, яких не задавали. Знадобиться рідко.

### Pydantic: офіційна документація

FastAPI сам не перевіряє дані — це робить бібліотека **Pydantic**: [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). Що з неї потрібно в цьому кроці:

**Докладно, з прикладами і всіма найчастішими варіантами — довідник [Pydantic докладно](../PYDANTIC.md):** [11. модель → словник / JSON](../PYDANTIC.md#11-модель--словник--json), [14. кілька моделей і наслідування](../PYDANTIC.md#14-кілька-моделей-для-однієї-сутності-наслідування), [9. зайві поля](../PYDANTIC.md#9-зайві-поля-ігнорувати-заборонити-дозволити).

- [Серіалізація](https://docs.pydantic.dev/latest/concepts/serialization/#serializing-data): як модель перетворюється на словник чи JSON (`model_dump()`, `model_dump_json()`). Саме це FastAPI робить з відповіддю.
- [Зайві дані](https://docs.pydantic.dev/latest/concepts/models/#extra-data): коли зі словника з полем `secret` будується модель `Note`, поле `secret` відкидається — так працює фільтрація відповіді.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 8](../step_08_crud/README.md) — `PATCH`, `DELETE`, 204, спільна функція `find_note`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
