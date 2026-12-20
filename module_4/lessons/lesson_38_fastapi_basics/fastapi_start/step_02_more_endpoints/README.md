# Крок 2. Кілька ендпоінтів

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 1](../step_01_hello/README.md) · [Карта кроків](../README.md) · [Крок 3 →](../step_03_path_params/README.md)

**Що нового порівняно з [кроком 1](../step_01_hello/README.md):** кілька ендпоінтів, дані в словнику, список → JSON.

Порівняй з попереднім кроком: у PyCharm виділи `../step_01_hello/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/about` | що це за застосунок | 200 |
| `GET` | `/notes` | усі нотатки | 200 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_02_more_endpoints
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Кілька функцій з декораторами в одному `app`. Дані лежать у словнику `NOTES`: ключ — id, значення — нотатка. Функція може повернути список: у JSON це масив `[...]`.

```python
@app.get("/notes")
def list_notes():
    return list(NOTES.values())     # список словників → JSON-масив
```

**Що спробувати:**

- http://127.0.0.1:8000/about → `notes_count: 3`
- http://127.0.0.1:8000/notes → масив із трьох нотаток
- http://127.0.0.1:8000/nothing → `404 {"detail": "Not Found"}` — такої адреси немає, FastAPI відповів сам. У консолі:

```text
──► GET /nothing
◄── 404 GET /nothing · 0.2 мс   ← FastAPI відповів сам, наш код не викликався
```

**Зверни увагу:** дані в пам'яті процесу. Зупинив сервер — зміни зникли. До бази даних дійдемо в уроці 39.

**У книзі:**

- [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/): навіщо `GET`, `POST`, `PATCH`, `DELETE`
- [Принципи REST](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/rest_principles/): чому адреса `/notes` — це іменник (колекція), а не дієслово

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Перші кроки: операція шляху](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-3-create-a-path-operation)

- Метод HTTP документація називає **операцією**: `POST` — створити, `GET` — прочитати, `PUT` — замінити, `DELETE` — видалити. Кожна операція — свій декоратор: `@app.get`, `@app.post`, `@app.put`, `@app.delete`.
- Застосунок може мати скільки завгодно операцій шляху: кожна — окрема функція з власним декоратором. Так у цьому кроці: `/`, `/about`, `/notes`.
- [Що можна повертати](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-5-return-the-content): `list` словників → масив JSON `[...]`.

### [Метадані API](https://fastapi.tiangolo.com/uk/tutorial/metadata/#metadata-for-api)

- `FastAPI(title="Нотатки")` — назва API вгорі `/docs`. Там само можна задати `description` і `version` — це буде в кроці 9.

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 3](../step_03_path_params/README.md) — параметр шляху `/notes/{note_id}`, `int` → 422 на `abc`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
