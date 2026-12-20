# Урок 32. HTTP: requests, httpx, aiohttp — навчальні сервери і клієнти

У цьому уроці ми — **клієнт**: пишемо код, який ходить до чужого API. Щоб було куди ходити без інтернету,
у папці лежать два маленькі навчальні сервери на FastAPI і набір готових клієнтських скриптів.

- **Smachno API** (`smachno_api.py`) — диспетчерська «Смачно + Таксі»: ресторани, замовлення, навчальні збої.
  На ньому побудований ноутбук уроку.
- **TaskFlow-заглушка** (`taskflow_stub.py`) — менеджер задач: вхід, проєкти, задачі зі сторінками, а також
  маршрути `/lab/`, що на вимогу створюють збої (зависання, HTML замість JSON, 503, редирект).
- **`taskflow_examples/`** — 16 коротких клієнтів до TaskFlow: від першого `requests.get` до
  `httpx.AsyncClient` + `asyncio.gather` з обмеженням паралельності.

Розбір уроку — [урок 32 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_32/).

## Зміст

- [Що нового в цьому уроці](#що-нового-в-цьому-уроці)
- [Карта коду](#карта-коду)
- [Книга](#книга)
- [Запуск крок за кроком](#запуск-крок-за-кроком)
- [Що відкрити](#що-відкрити)
- [Ендпоінти](#ендпоінти)

## Що нового в цьому уроці

Це перший урок модуля про HTTP, попередньої версії цих проєктів немає. Що з'являється вперше:

| Було до уроку | Стає після уроку |
|---|---|
| Дані — у файлах, списках, базі на своєму комп'ютері | Дані — на іншому боці мережі, до них ходимо HTTP-запитом |
| Помилка — виняток у своєму коді | Помилка — статус-код (4xx/5xx), тайм-аут, обрив з'єднання, HTML замість JSON |
| Один виклик функції — одна відповідь | Багато запитів одночасно: `httpx.AsyncClient` / `aiohttp` + `asyncio.gather` |

Обидва сервери мають живу документацію Swagger: кожен ендпоінт описаний (що робить, параметри, які коди
помилок повертає) — це те, що ми читаємо, перш ніж писати клієнт.

## Карта коду

| Файл | Роль |
|---|---|
| [`smachno_api.py`](smachno_api.py) | Сервер Smachno API (порт 8031). Ресторани (`GET`, параметри, 404), замовлення (`POST`, JSON-тіло, Bearer-токен, 400/401/422), навчальні збої (`/flaky` — 503, `/slow` — 3 с). Функція `start_server()` запускає його у фоновому потоці для ноутбука |
| [`taskflow_stub.py`](taskflow_stub.py) | Сервер-заглушка TaskFlow (порт 8029). Дані в пам'яті: 20 проєктів × 25 задач; маршрути `/lab/` — збої на вимогу; налаштування — змінними оточення `TASKFLOW_*` |
| [`taskflow_examples/`](taskflow_examples/) | Клієнти до TaskFlow по блоках уроку: `b0` — перший запит, `b1` — статуси, параметри, POST, `b2` — тайм-аут, `b3` — повтори і одне з'єднання, `b4` — паралельні запити і свій клієнт. Опис кожного — у [`taskflow_examples/README.md`](taskflow_examples/README.md) |
| `note_lesson_32_http.ipynb` | Ноутбук уроку (майстер-версія з розв'язками) |
| `note_lesson_32_http_student.ipynb` | Те саме без розв'язків — для роботи на занятті |
| `Як тече запит.html` | Презентація: шлях запиту від URL до відповіді — відкрий у браузері |

## Книга

Курс:

- [Урок 32 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_32/) — повний розбір з прикладами виводу.

Книга FastAPI [News Hub](https://nikoriakviktor.github.io/news_hub/), частина I «HTTP і дизайн REST API» і частина IV «Async»:

| Тема | Де читати |
|---|---|
| З чого складається запит і відповідь | [HTTP-запит і відповідь](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/) |
| GET, POST, PATCH, DELETE | [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/) |
| 2xx / 3xx / 4xx / 5xx | [Коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) |
| requests vs httpx, тайм-аути, повтори, свій клієнт | [HTTP-клієнти](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_clients/) |
| Коли async пришвидшує | [Чекати чи рахувати](https://nikoriakviktor.github.io/news_hub/04_async/concurrency_basics/) |
| `asyncio.gather`, обмеження паралельності | [Паралельні запити](https://nikoriakviktor.github.io/news_hub/04_async/concurrency_patterns/) |

## Запуск крок за кроком

Потрібен Python 3.10+. Усі команди — з папки уроку.

**1. Перейди в папку уроку** (шлях — до твоєї копії репозиторію):

```bash
cd module_4/lessons/lesson_32_http_requests
```

**2. Створи віртуальне середовище:**

```bash
python -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

**4. Встанови бібліотеки** (сервери — `fastapi`, `uvicorn`; клієнти — `requests`, `httpx`, `aiohttp`):

```bash
pip install fastapi uvicorn requests httpx aiohttp
```

**5. Запусти Smachno API** (термінал зайнятий сервером, Ctrl+C — зупинити):

```bash
python smachno_api.py
```

Сервер відповідає на `http://127.0.0.1:8031`. У ноутбуці сервер запускати окремо не треба: перша клітинка
викликає `start_server()` і піднімає його у фоновому потоці.

**6. Запусти TaskFlow-заглушку** — у другому терміналі (теж з увімкненим `.venv`):

```bash
python taskflow_stub.py
```

Сервер відповідає на `http://127.0.0.1:8029` і друкує токен (`dev-token-change-me`).

**7. Задай токен для клієнтів** — у третьому терміналі. Windows PowerShell:

```powershell
$env:TASKFLOW_TOKEN = "dev-token-change-me"
```

Linux / macOS:

```bash
export TASKFLOW_TOKEN=dev-token-change-me
```

**8. Запусти перший клієнт:**

```bash
python taskflow_examples/b0_first_call.py
```

Очікуваний вивід — `200 OK`, `application/json`, `20 projects` і перший проєкт.

**Додатково: дорогий «рукостиск».** Щоб побачити, скільки коштує нове TCP-з'єднання (приклад `b3_reuse.py`),
перезапусти заглушку з затримкою. Windows PowerShell:

```powershell
$env:TASKFLOW_HANDSHAKE_DELAY = "0.02"
```

Linux / macOS:

```bash
export TASKFLOW_HANDSHAKE_DELAY=0.02
```

Потім знову:

```bash
python taskflow_stub.py
```

Змінні заглушки: `TASKFLOW_TOKEN` (токен, за замовчуванням `dev-token-change-me`), `TASKFLOW_PORT` (8029),
`TASKFLOW_TASKS_DELAY` (скільки секунд відповідає `GET /projects/{id}/tasks`, 0.2),
`TASKFLOW_HANDSHAKE_DELAY` (ціна нового з'єднання, 0). Якщо змінюєш токен — задай той самий у терміналі клієнтів.

## Що відкрити

| Адреса | Що там спробувати |
|---|---|
| http://127.0.0.1:8031/docs | Swagger UI Smachno API. `GET /restaurants` → **Try it out** → `district` = `Поділ` → **Execute**: подивись згенерований `curl`, статус і заголовки. `GET /restaurants/{restaurant_id}` з `9` — 404. Для `POST /orders` натисни **Authorize**, введи `smachno-token` (без `Bearer`) і надішли тіло з прикладу — 201; без токена — 401; з `"total": 0` — 422 |
| http://127.0.0.1:8031/redoc | Та сама документація у вигляді довідника: зручно читати опис кожного коду відповіді |
| http://127.0.0.1:8031/flaky | Онови сторінку тричі: двічі 503, потім 200. `POST /reset` у Swagger повертає лічильник |
| http://127.0.0.1:8029/docs | Swagger UI TaskFlow. `POST /auth/login` з `{"username": "user1", "password": "password1"}` → скопіюй `token` → **Authorize**. Потім `GET /projects/{project_id}/tasks` з `status=todo`, `page_size=5`; з `page=0` — 400 і список у `error.details` |
| http://127.0.0.1:8029/lab/stats | Скільки з'єднань і запитів бачив сервер — порівняй до і після `b3_reuse.py` |
| http://127.0.0.1:8029/lab/html-error | Що бачить клієнт, коли замість JSON приходить HTML-сторінка помилки |

`/lab/hang` у браузері не відкривай: вкладка чекатиме добу — саме це й показує `b2_hang.py`.

## Ендпоінти

**Smachno API** (8 ендпоінтів, порт 8031):

| Метод і шлях | Що робить | Коди помилок |
|---|---|---|
| `GET /` | Візитка: назва, посилання на /docs, список ендпоінтів | — |
| `GET /restaurants` | Список ресторанів, `?district=` — фільтр | — |
| `GET /restaurants/{id}` | Один ресторан | 404 |
| `GET /restaurants/{id}/status` | «Відкрито?» після паузи `?delay=` секунд | 404, 422 |
| `POST /orders` | Створити замовлення (`Authorization: Bearer smachno-token`) | 400, 401, 422 |
| `GET /flaky` | Двічі 503, потім 200 | 503 |
| `GET /slow` | Відповідь через 3 секунди | — |
| `POST /reset` | Скинути замовлення і лічильник `/flaky` | — |

**TaskFlow-заглушка** (12 ендпоінтів, порт 8029; усі, крім `/auth/login` і `/lab/`, потребують Bearer-токен):

| Метод і шлях | Що робить | Коди помилок |
|---|---|---|
| `POST /auth/login` | Логін і пароль → токен | 400, 401 |
| `GET /projects` | Усі 20 проєктів | 401 |
| `GET /projects/{id}/tasks` | Задачі проєкту: `status`, `assignee_id`, `page`, `page_size` | 400, 401, 404 |
| `POST /projects/{id}/tasks` | Створити задачу → 201 + `Location` | 400, 401, 404, 422 |
| `GET /tasks/{id}` | Одна задача | 401, 404 |
| `PATCH /tasks/{id}` | Змінити частину полів | 400, 401, 404, 422 |
| `GET /lab/hang` | Прийняти з'єднання і мовчати | — |
| `GET /lab/html-error` | 500 з HTML-сторінкою | 500 |
| `GET /lab/flaky` | Двічі 503 з `Retry-After: 1`, потім 200 | 503 |
| `GET /lab/redirect` | 302 на `/projects` | 302 |
| `GET /lab/stats` | Скільки з'єднань і запитів бачив сервер | — |
| `POST /lab/reset` | Обнулити лічильники і `/lab/flaky` | — |

Помилки Smachno — `{"error": "..."}` або `{"errors": [...]}`; TaskFlow — `{"error": {"code", "message", "details"}}`.
