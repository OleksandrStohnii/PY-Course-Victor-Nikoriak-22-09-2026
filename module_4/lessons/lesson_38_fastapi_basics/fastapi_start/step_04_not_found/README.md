# Крок 4. 404 — «не знайдено»

> Частина [`fastapi_start`](../README.md) — FastAPI з нуля за 12 кроків. [← Крок 3](../step_03_path_params/README.md) · [Карта кроків](../README.md) · [Крок 5 →](../step_05_query_params/README.md)

**Що нового порівняно з [кроком 3](../step_03_path_params/README.md):** `HTTPException` → 404.

Порівняй з попереднім кроком: у PyCharm виділи `../step_03_path_params/main.py` і `main.py` → правий клік → **Compare Files** (`Ctrl+D`). Різниця — саме те, що описано нижче.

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
| `GET` | `/notes/{note_id}` | одна нотатка | 200, 404, 422 |

Усі вони є в `/docs` — там їх можна викликати кнопкою **Try it out → Execute**.

## Запуск

Команди для Windows, Linux і macOS (середовище, змінні, типові помилки) — [Запуск на Windows, Linux, macOS](../../../RUNNING.md).

З папки `fastapi_start` (середовище `.venv` створене один раз — [Підготовка](../README.md#підготовка-один-раз)):

```bash
cd step_04_not_found
```

```bash
fastapi dev
```

Відкрий http://127.0.0.1:8000/docs. Зупинити сервер — `Ctrl+C`. Повернутись до карти — `cd ..`.

`fastapi dev` бере адресу застосунку з `pyproject.toml` цього кроку: `entrypoint = "main:app"` — «у файлі `main.py` візьми змінну `app`». Тому запускаємо з папки кроку.

У терміналі сервера з'являться логи кожного запиту: що прийшло, які наші функції викликались, що пішло назад. Як їх читати — [Логи запитів](../README.md#логи-запитів-що-бачить-сервер).

## Що нового і що спробувати

**Що нового.** Помилку не повертають, а **кидають**:

```python
if note_id not in NOTES:
    raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
return NOTES[note_id]
```

`raise` зупиняє функцію. FastAPI ловить виняток і сам робить з нього відповідь `404` з JSON `{"detail": ...}`.

**Що спробувати:**

- http://127.0.0.1:8000/notes/2 → `200`
- http://127.0.0.1:8000/notes/99 → `404 {"detail": "Нотатку 99 не знайдено"}`

| Код | Значення |
|---|---|
| 200 | усе добре |
| 201 | створено (крок 6) |
| 204 | успіх, тіла немає (крок 8) |
| 404 | такого немає |
| 422 | запит неправильний: не той тип, немає поля, порушене правило |

**Чому не `return {"error": ...}`:** тоді статус лишиться `200`, і клієнт вирішить, що все добре.

**У книзі:**

- [Помилка — це `raise`, а не `return`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#http-exception)
- [Коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) і [Формат помилок](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/errors/)

## Документація FastAPI простими словами

Офіційна документація FastAPI є українською: [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/). Нижче — сторінки, які стосуються цього кроку, і що на них сказано, коротко і простою мовою. Посилання ведуть просто на потрібний розділ сторінки.

> В офіційних прикладах сервер запускають командою `fastapi dev`. У нас — `fastapi dev`: це те саме, лише видно, що саме запускається ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)).

### [Обробка помилок](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/)

- [HTTPException](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#use-httpexception) — спосіб сказати клієнту «помилка»: статус (`404`) і пояснення (`detail`).
- [Підіймай, а не повертай](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#raise-an-httpexception-in-your-code): `raise HTTPException(...)` одразу зупиняє функцію. Це спрацює навіть усередині іншої функції, яку викликає ендпоінт (так буде з `find_note` у кроці 8 і залежностями в кроці 10).
- [Що отримає клієнт](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#the-resulting-response): JSON `{"detail": "..."}`. У `detail` можна покласти не лише рядок, а й словник чи список.
- [Власні заголовки](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#add-custom-headers) і [власні обробники помилок](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/#install-custom-exception-handlers) — коли стандартної відповіді мало. Для цього кроку не потрібно.

### [Код статусу відповіді](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/#about-http-status-codes)

- Коди за першою цифрою: `2xx` — усе добре, `4xx` — помилка клієнта (не той запит), `5xx` — помилка сервера. `404` і `422` — це «клієнт попросив не те».

## Тести

З папки цього кроку:

```bash
pytest -q
```

Тести в [`tests/test_main.py`](tests/test_main.py) перевіряють те, що обіцяє крок. Сервер для них не потрібен: `TestClient` викликає застосунок напряму.

Офіційно про тести: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) — [TestClient](https://fastapi.tiangolo.com/uk/tutorial/testing/#using-testclient), [тести в окремому файлі](https://fastapi.tiangolo.com/uk/tutorial/testing/#separating-tests).

## Далі

[Крок 5](../step_05_query_params/README.md) — параметри запиту `?search=&done=&limit=`. Карта всіх кроків — [`fastapi_start/README.md`](../README.md).
