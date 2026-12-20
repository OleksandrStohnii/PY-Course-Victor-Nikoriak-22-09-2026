# fastapi_demo — async чи blocking: що витримає сервер

Навчальний сервер, на якому видно, **як** написаний ендпоінт впливає на весь сервер. Вісім ендпоінтів
роблять одне й те саме — чекають 2 с (або 1.5 с «бази») чи рахують, — але по-різному. Один запит усі
виконують однаково; різниця з'являється, коли запитів багато одночасно. Навантаження дають `load_test.py`
(консоль) і Streamlit-панель `streamlit_demo.py` (діаграма Ганта запитів).

Розбір — [урок 38 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_38/).

## Що нового в цьому уроці

Проєкт з'являється в уроці 38 і стоїть поруч із `news_hub` (основним проєктом FastAPI-гілки): `news_hub` показує,
як побудувати API, а `fastapi_demo` — чому `async def` не робить код швидким сам собою.

| До уроку 38 | Після |
|---|---|
| `async`/`await` — в окремих скриптах (урок 32: багато HTTP-запитів одночасно) | `async def` — у ендпоінтах сервера, де один блокуючий виклик зупиняє всіх клієнтів |
| «Швидко» = один запит швидко | «Швидко» = сервер відповідає 100 клієнтам одночасно; міряємо `load_test.py` |
| Swagger — лише довідка | У Swagger ендпоінти згруповані за поведінкою: ❌ Blocking, ⚠️ Safe but Limited, ✅ Correct Async |

## Ендпоінти

| Ендпоінт | Як написаний | Що з сервером (8–20 запитів одночасно) |
|---|---|---|
| `GET /health` | `async def`, миттєва відповідь | Відповідає за мілісекунди — якщо event loop вільний |
| `GET /sync-broken` | `async def` + `time.sleep(2)` | Event loop стоїть: 20 запитів ≈ 40 с, по одному |
| `GET /sync-safe` | `def` + `time.sleep(2)` | FastAPI виконує в пулі потоків (~40): 20 запитів ≈ 2 с |
| `GET /async-correct` | `async def` + `await asyncio.sleep(2)` | Усі запити чекають одночасно: ≈ 2 с |
| `GET /cpu-broken` | `async def` + цикл обчислень | Event loop стоїть на час обчислення |
| `GET /cpu-fixed` | `run_in_executor(ProcessPoolExecutor)` | Обчислення в іншому процесі, event loop вільний |
| `GET /db-sync-broken/{user_id}` | «синхронний драйвер БД» в `async def` | 8 запитів ≈ 12 с |
| `GET /db-async-correct/{user_id}` | той самий драйвер через `run_in_executor` | 8 запитів ≈ 1.5 с |

Числа — з реального запуску `load_test.py` на одному процесі uvicorn. Усі ендпоінти відповідають 200;
`user_id` не число — 422.

## Карта коду

| Файл | Роль |
|---|---|
| `app/main.py` | FastAPI-застосунок: 8 ендпоінтів, модель відповіді `ResponseModel` (час на сервері, PID, попередження) |
| `app/requirements.txt` | fastapi, uvicorn, pydantic, httpx — для сервера |
| `app/Dockerfile` | Образ сервера: **один** worker uvicorn, щоб блокування було видно |
| `load_test.py` | Консольний бенчмарк: 5 тестів, Enter між ними; адреса — `http://localhost:8021` |
| `streamlit_demo.py` | Streamlit-панель: надсилає N запитів і малює, коли кожен почався й закінчився |
| `streamlit/requirements.txt`, `streamlit/Dockerfile` | Залежності й образ панелі |
| `docker-compose.yml` | Сервер (порт 8021) + панель (порт 8534); панель чекає, доки `/health` сервера стане здоровим |

## Книга

Книга FastAPI News Hub, частина IV «Async»:

- [Три типи ендпоінтів: `async def`, `def` і блокуючий виклик](https://nikoriakviktor.github.io/news_hub/04_async/endpoint_types/)
- [Блокуючий код: каскадний ефект і як його знайти](https://nikoriakviktor.github.io/news_hub/04_async/blocking_code/)
- [ASGI і WSGI: цикл подій і процеси uvicorn](https://nikoriakviktor.github.io/news_hub/04_async/asgi_vs_wsgi/)
- [Чекати чи рахувати: потоки, GIL, процеси, asyncio](https://nikoriakviktor.github.io/news_hub/04_async/concurrency_basics/)
- Практика на проєкті книги: [вимірюємо async](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/async_measurements/)

## Запуск крок за кроком

Команди — з папки `fastapi_demo`.

**1. Перейди в папку проєкту** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_38_fastapi_basics/fastapi_demo
```

**2. Створи віртуальне середовище.** Windows PowerShell:

```powershell
py -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

Python 3.11+; macOS, WSL і типові помилки (`py` / `python3`, «running scripts is disabled», Windows блокує бібліотеку): [Запуск на Windows, Linux, macOS](../../RUNNING.md).

**4. Встанови залежності сервера:**

```bash
pip install -r app/requirements.txt
```

**5. Встанови клієнт для бенчмарка** (`load_test.py` використовує `aiohttp`):

```bash
pip install aiohttp
```

**6. Запусти сервер** — один процес, порт 8021 (саме його чекають `load_test.py` і панель):

```bash
uvicorn app.main:app --port 8021
```

**7. У другому терміналі** (теж з увімкненим `.venv`) — бенчмарк, Enter між тестами:

```bash
python load_test.py
```

**Панель Streamlit (необов'язково)** — у третьому терміналі. Залежності:

```bash
pip install -r streamlit/requirements.txt
```

Запуск:

```bash
streamlit run streamlit_demo.py
```

**Або все в Docker** — сервер і панель разом:

```bash
docker compose up --build
```

## Що відкрити

| Адреса | Що спробувати |
|---|---|
| http://localhost:8021/docs | Swagger UI: ендпоінти згруповані за поведінкою, у кожного — опис. Виконай `GET /sync-broken`, а поки він чекає — `GET /health` в іншій вкладці: `/health` теж чекатиме. Повтори з `/async-correct` — `/health` відповідає одразу |
| http://localhost:8021/redoc | Та сама документація як довідник |
| http://localhost:8534 | Streamlit-панель у Docker (локально — адреса, яку надрукує `streamlit run`, зазвичай http://localhost:8501): обери ендпоінт і кількість запитів — діаграма покаже, йдуть вони разом чи по черзі |

Сервер навмисно запущено **одним** процесом: з `--workers 4` блокування сховається за іншими процесами, але не зникне.
