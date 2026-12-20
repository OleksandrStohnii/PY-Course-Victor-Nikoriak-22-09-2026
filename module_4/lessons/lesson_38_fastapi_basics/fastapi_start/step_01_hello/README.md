# Крок 1. Привіт, FastAPI

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. ← початок · [Карта кроків](../README.md) · [Крок 2 →](../step_02_more_endpoints/README.md)

**Що тут:** `FastAPI()`, перший ендпоінт, `/docs`.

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
| `GET` | `/` | привітання | 200 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_01_hello
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Увесь застосунок займає три рядки суті:

```python
app = FastAPI()          # застосунок — його запускає uvicorn

@app.get("/")            # метод GET + адреса "/"
def hello():
    return {"message": "Привіт, FastAPI!"}   # словник → JSON
```

**Що спробувати:**

- http://127.0.0.1:8000/ → `{"message": "Привіт, FastAPI!"}`
- http://127.0.0.1:8000/docs → сторінка з одним ендпоінтом. **Try it out → Execute**.
- http://127.0.0.1:8000/openapi.json → опис API, який FastAPI склав сам. Docstring функції став описом ендпоінта.

**У консолі сервера** (докладно — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер)):

```text
──► GET /
    ендпоінт hello
◄── 200 GET / · 5.5 мс
```

**Головне:** функція + декоратор `@app.get("/")` = ендпоінт. Повернула словник — клієнт отримав JSON.

**Як це працює.** Декоратор не викликає функцію: він лише записує в таблицю маршрутів, що на `GET /` треба викликати `hello`. Функцію викличе FastAPI, коли прийде запит.

```text
браузер ──GET /──► uvicorn ──► FastAPI: шукає в таблиці маршрутів "GET /" ──► hello() ──► dict ──► JSON ──► браузер
```

**У книзі:**

- [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/): спершу той самий ендпоінт без фреймворку, потім [декоратор записує функцію на адресу](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/#decorator)
- [Перший API на 13 рядків](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/first_app/)
- [HTTP-запит і відповідь](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/): що насправді передає браузер

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Перші кроки](https://fastapi.tiangolo.com/uk/tutorial/first-steps/)

Сторінка розбирає найменший застосунок по кроках — той самий, що в `main.py`:

| Крок у документації | Що це означає | У нашому коді |
|---|---|---|
| [Крок 1: імпорт FastAPI](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-1-import-fastapi) | `FastAPI` — клас, який дає все потрібне для API | `from fastapi import FastAPI` |
| [Крок 2: екземпляр](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-2-create-a-fastapi-instance) | `app` — головний об'єкт: через нього описуєш усі адреси | `app = FastAPI()` |
| [Крок 3: операція шляху](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-3-create-a-path-operation) | «шлях» — частина адреси після домену (`/`); «операція» — метод HTTP (`GET`). Разом — **операція шляху** | `@app.get("/")` |
| [Крок 4: функція](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-4-define-the-path-operation-function) | функцію під декоратором FastAPI викликає, коли приходить запит. Може бути `def` або `async def` | `def hello():` |
| [Крок 5: повернути вміст](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-5-return-the-content) | можна повернути `dict`, `list`, рядок, число, модель Pydantic — FastAPI сам зробить JSON | `return {"message": ...}` |

Ще з цієї сторінки:

- [Інтерактивна документація](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#interactive-api-docs) `/docs` і [альтернативна](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#alternative-api-docs) `/redoc` з'являються самі — ти їх не пишеш.
- Обидві будуються з [OpenAPI](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#openapi): це опис усього API у форматі JSON на адресі `/openapi.json`. З нього ж Postman робить колекції.
- Чому всюди типи (`note_id: int`) — [Вступ до типів Python](https://fastapi.tiangolo.com/uk/python-types/): FastAPI за типами перевіряє і перетворює дані.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 2](../step_02_more_endpoints/README.md) — кілька ендпоінтів, дані в словнику, список → JSON. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
