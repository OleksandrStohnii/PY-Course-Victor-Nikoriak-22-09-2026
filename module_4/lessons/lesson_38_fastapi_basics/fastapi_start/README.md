# fastapi_start — FastAPI з нуля, крок за кроком

Найпростіший вхід у FastAPI: API нотаток без бази даних і без скрапінгу. Починаємо з одного рядка «Привіт» і на кожному кроці додаємо **одну** нову річ. Після кроку 12 у тебе вийде маленький, але справжній проєкт — з тією самою будовою, що й [`news_hub`](../news_hub/README.md).

**Кожен крок — окремий проєкт у своїй папці:** свій `main.py`, свій README, свої тести. Цей файл — **карта**: звідси обираєш крок і переходиш у його README. Там усе про крок: що нового, ендпоінти, запуск, що спробувати, що видно в консолі сервера, розділи книги.

**Книга:** [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/). Головна для цієї папки — [Частина III. Ядро FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/): її розділи йдуть у тому самому порядку, що й кроки (як в [офіційному туторіалі FastAPI](https://fastapi.tiangolo.com/uk/tutorial/)).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що в папці кожного кроку](#що-в-папці-кожного-кроку)
- [Як працювати з кроком](#як-працювати-з-кроком)
- [Підготовка (один раз)](#підготовка-один-раз)
- [Як запустити крок](#як-запустити-крок)
- [Логи запитів: що бачить сервер](#логи-запитів-що-бачить-сервер)
- [Тести](#тести)
- [Типові помилки](#типові-помилки)
- [Офіційна документація FastAPI](#офіційна-документація-fastapi)
- [Pydantic докладно (довідник)](PYDANTIC.md)
- [Книга: усі посилання](#книга-усі-посилання)
- [Далі](#далі)

## Карта кроків

| Крок | Папка | Тема | Що нового | Нові ендпоінти | Книга |
|---|---|---|---|---|---|
| 1 | [`step_01_hello/`](step_01_hello/README.md) | Привіт, FastAPI | `FastAPI()`, перший ендпоінт, `/docs` | `GET /` | [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/) |
| 2 | [`step_02_more_endpoints/`](step_02_more_endpoints/README.md) | Кілька ендпоінтів | кілька ендпоінтів, дані в словнику, список → JSON | `GET /about`, `GET /notes` | [Методи HTTP](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/) |
| 3 | [`step_03_path_params/`](step_03_path_params/README.md) | Параметр шляху | `/notes/{note_id}`, `int` → 422 на `abc` | `GET /notes/{note_id}` | [Параметр шляху](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#path) |
| 4 | [`step_04_not_found/`](step_04_not_found/README.md) | 404 — не знайдено | `HTTPException` → 404 | ті самі | [Помилка — це `raise`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#http-exception) |
| 5 | [`step_05_query_params/`](step_05_query_params/README.md) | Параметри запиту | `?search=&done=&limit=` | `GET /notes?…` | [Параметри рядка запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query) |
| 6 | [`step_06_create/`](step_06_create/README.md) | Створити (POST) | тіло JSON, модель `NoteCreate`, 201 | `POST /notes` | [Тіло запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) |
| 7 | [`step_07_response_model/`](step_07_response_model/README.md) | Модель відповіді | `response_model`: що сервер обіцяє повернути | ті самі | [Модель відповіді](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/#response-model) |
| 8 | [`step_08_crud/`](step_08_crud/README.md) | CRUD | `PATCH`, `DELETE`, 204, `find_note` | `PATCH`, `DELETE /notes/{id}` | [`PATCH`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/#patch) |
| 9 | [`step_09_validation_docs/`](step_09_validation_docs/README.md) | Правила і документація | `Field`, `Annotated[int, Query(ge=, le=)]`, `summary`, `tags` | `GET /health` | [`Query`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#query-validation), [OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) |
| 10 | [`step_10_depends/`](step_10_depends/README.md) | Залежності | залежність `get_note_or_404` (`Depends`) і модель параметрів `Pagination` — чим відрізняються | `GET /done` | [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/) |
| 11 | [`step_11_depends_chain/`](step_11_depends_chain/README.md) | Ланцюжок залежностей | залежність від залежності, `yield`, кеш, підміна в тестах | `GET /events` | [Підзалежності](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#sub-dependencies), [`yield`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/#yield) |
| 12 | [`step_12_project/`](step_12_project/README.md) | Проєкт з файлів | файли + `APIRouter`, сховище `scope="lifespan"`, `-> Note` | ті самі | [Більший застосунок](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/), [lifespan](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/#lifespan-deps) |

```text
step 1      step 2-5           step 6-8               step 9           step 10-11          step 12
GET /   →   читати дані   →   створити, змінити,  →  правила і   →   залежності:     →   окремі файли:
            (шлях, ?query)    видалити (CRUD)        документація     що від чого         main / schemas /
                                                                      залежить            storage / dependencies
```

```text
fastapi_start/
├── README.md                  ← ти тут: карта
├── PYDANTIC.md                Довідник «Pydantic докладно»: усі найчастіші варіанти з прикладами
├── step_01_hello/             Привіт, FastAPI
├── step_02_more_endpoints/    Кілька ендпоінтів
├── step_03_path_params/       Параметр шляху
├── step_04_not_found/         404 — не знайдено
├── step_05_query_params/      Параметри запиту
├── step_06_create/            Створити (POST)
├── step_07_response_model/    Модель відповіді
├── step_08_crud/              CRUD
├── step_09_validation_docs/   Правила і документація
├── step_10_depends/           Залежності
├── step_11_depends_chain/     Ланцюжок залежностей
└── step_12_project/           Проєкт з файлів: notes_app/ з роутером; requests_notes.ipynb — клієнт на requests
```

Звідки FastAPI бере кожен параметр функції — головне правило всієї папки. Ти зустрінеш його в кроках 3, 5, 6 і 10:

| Як оголошено параметр | Звідки береться значення | Крок |
|---|---|---|
| ім'я є в шляху: `/notes/{note_id}` і `note_id: int` | зі шляху | [3](step_03_path_params/README.md) |
| простий тип (`int`, `str`, `bool`), у шляху немає | з рядка запиту після `?` | [5](step_05_query_params/README.md) |
| модель Pydantic: `note: NoteCreate` | з тіла запиту (JSON) | [6](step_06_create/README.md) |
| `Annotated[Модель, Query()]` | поля моделі — з рядка запиту (модель параметрів) | [10](step_10_depends/README.md) |
| `Annotated[..., Depends(функція)]` | результат іншої функції — залежності | [10](step_10_depends/README.md) |

Докладно: [Як FastAPI вирішує, звідки взяти параметр](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/#where-from).

Як зібрати рядок запиту `?search=…&done=…&limit=…` — покроково, з перевіреними прикладами, у [кроці 5](step_05_query_params/README.md#як-побудувати-рядок-запиту). Як додати до параметра запиту правила через `Query(...)` — у [кроці 9](step_09_validation_docs/README.md#як-будувати-параметр-запиту-з-правилами-query).

Залежності (`Depends`) докладно — від проблеми до типових помилок, і чим залежність відрізняється від моделі параметрів — у [кроці 10](step_10_depends/README.md#залежності-докладно); ланцюжок залежностей, `yield` і підміна в тестах — у [кроці 11](step_11_depends_chain/README.md#ланцюжок-і-yield-докладно); `APIRouter`, сховище на весь час роботи сервера (`scope="lifespan"`) і тип відповіді `-> Note` — у [кроці 12](step_12_project/README.md).

## Що в папці кожного кроку

```text
step_03_path_params/
├── README.md          усе про крок: що нового, ендпоінти, запуск, що спробувати, консоль, книга
├── main.py            застосунок: app і ендпоінти; угорі docstring — коротко те саме, що в README
├── request_log.py     логи запитів у консоль (однаковий у всіх кроках)
├── pyproject.toml     [tool.fastapi] entrypoint — що запускає `fastapi dev`
├── requirements.txt   fastapi[standard], httpx2, pytest
├── pytest.ini         тести шукати в tests/, main імпортувати з цієї папки
└── tests/
    └── test_main.py   тести: перевіряють те, що обіцяє крок
```

Крок 12 замість `main.py` має пакет `notes_app/`: `main.py`, `routers/notes.py`, `schemas.py`, `storage.py`, `dependencies.py` — див. [його README](step_12_project/README.md).

## Як працювати з кроком

1. **Відкрий README кроку** з [карти](#карта-кроків).
2. **Порівняй з попереднім кроком.** Міняється одна річ, решта коду та сама. У PyCharm: виділи `main.py` двох кроків → правий клік → **Compare Files** (`Ctrl+D`).
3. **Запусти** і відкрий адреси з розділу «Що спробувати».
4. **Дивись у консоль сервера:** що прийшло, які функції викликались, що пішло назад.
5. **Зламай навмисно:** надішли не те число, порожнє поле, неіснуючий id. Подивись, яку помилку дасть FastAPI і чи дійшов запит до твого коду.
6. **Прочитай розділ книги** з посилання «У книзі».

## Підготовка (один раз)

Потрібен Python 3.11 або новіший: FastAPI 0.162.6+ на 3.10 не встановлюється (`Requires-Python >=3.11`). Залежності в усіх кроках однакові, тому **одне віртуальне середовище на всі 12 кроків** — у папці `fastapi_start`.

**1. Перейди в папку** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_38_fastapi_basics/fastapi_start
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

На початку рядка терміналу з'явиться `(.venv)`. Якщо PowerShell пише «running scripts is disabled» — дивись [Типові помилки](#типові-помилки).

**4. Встанови залежності** (файл будь-якого кроку — вони однакові):

```bash
pip install -r step_01_hello/requirements.txt
```

| Пакет | Навіщо |
|---|---|
| `fastapi[standard]` | сам фреймворк (маршрути, перевірка даних, `/docs`) + команда `fastapi dev` + сервер uvicorn, який приймає HTTP-запити і передає їх застосунку |
| `httpx2` | потрібен `TestClient` у тестах |
| `pytest` | запуск тестів |

Хочеш узяти один крок як окремий проєкт — скопіюй його папку: у ній є все, щоб створити своє середовище з її `requirements.txt` і запустити.

Налаштування середовища для всієї книги: [Налаштування](https://nikoriakviktor.github.io/news_hub/00_getting_started/local_setup/).

## Як запустити крок

Перейди в папку кроку і запусти `main.py`:

```bash
cd step_01_hello
```

```bash
fastapi dev
```

Звідки `fastapi dev` знає, що запускати? З файлу `pyproject.toml` у папці кроку:

```toml
[tool.fastapi]
entrypoint = "main:app"
```

`main:app` читається так: «у файлі `main.py` візьми змінну `app`» (у кроці 12 — `notes_app.main:app`). Тому команду запускаємо з папки кроку. У консолі видно, що він знайшов: `🐍 Using import string: main:app`.

Зупинити сервер — `Ctrl+C`. Наступний крок:

```bash
cd ..\step_02_more_endpoints
```

(Linux / macOS: `cd ../step_02_more_endpoints`.)

`fastapi dev` перезапускає сервер, коли ти зберігаєш файл: змінюй код і одразу дивись результат. Для production є `fastapi run` — без перезапуску.

| Адреса | Що там |
|---|---|
| http://127.0.0.1:8000/… | сам ендпоінт: відповідь JSON |
| http://127.0.0.1:8000/docs | Swagger UI: усі ендпоінти, кнопка **Try it out** → **Execute** надсилає справжній запит |
| http://127.0.0.1:8000/redoc | та сама документація в іншому вигляді, лише для читання |
| http://127.0.0.1:8000/openapi.json | опис API у форматі OpenAPI, з нього будуються `/docs` і Postman-колекції |

GET-запити можна відкривати прямо в браузері. Для `POST`, `PATCH` і `DELETE` користуйся `/docs` або Postman.

> **Під капотом — uvicorn.** `fastapi dev` — це `uvicorn main:app --reload`, тільки адресу застосунку він бере з `pyproject.toml`, і команда однакова в кожному кроці. Так радить офіційна документація: [FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/). Команда `uvicorn main:app --reload` теж працює. Детальніше — [Перший API на 13 рядків](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/first_app/).

## Логи запитів: що бачить сервер

Кожен крок друкує в консоль uvicorn, як запит проходить через застосунок. Запусти крок, відкрий адресу в браузері або в `/docs` і подивись у термінал, де працює сервер:

```text
──► GET /notes/2                                   1. запит прийшов на сервер
    ендпоінт get_note(note_id=2)                   2. FastAPI викликав НАШУ функцію — ось з якими значеннями
◄── 200 GET /notes/2 · 1.2 мс                      3. сервер відповів: статус і час
INFO:     127.0.0.1:50908 - "GET /notes/2 HTTP/1.1" 200 OK      ← власний рядок uvicorn
```

| Рядок | Що означає |
|---|---|
| `──► МЕТОД адреса   тіло: {...}` | що прийшло: метод, шлях, рядок запиту, тіло JSON (якщо є) |
| `    ендпоінт …(…)` / `    залежність …(…)` | яку нашу функцію викликав FastAPI і **вже перетворені** значення: `note_id=2` — число, а не рядок `"2"` |
| `◄── статус МЕТОД адреса · час` | що пішло назад клієнту |
| `◄── … ← FastAPI відповів сам, наш код не викликався` | між `──►` і `◄──` немає жодного нашого рядка: адреси немає (404) або дані не пройшли перевірку (422) |
| `INFO: … "GET /notes/2 HTTP/1.1" 200 OK` | рядок самого uvicorn (access log) — він був і раніше |

Найкорисніше для показу — порівняти два запити поруч:

```text
──► GET /notes/2
    ендпоінт get_note(note_id=2)
◄── 200 GET /notes/2 · 4.7 мс

──► GET /notes/abc
◄── 422 GET /notes/abc · 0.3 мс   ← FastAPI відповів сам, наш код не викликався
```

Перевірку типу `note_id: int` FastAPI робить **до** виклику функції — у лозі це видно: для `abc` рядка «ендпоінт» немає.

**Як це підключено.** Код логів лежить у `request_log.py` у папці кожного кроку (у кроці 12 — `notes_app/request_log.py`). Його не треба розбирати на початку. У `main.py` з ним пов'язано лише два місця:

```python
from request_log import log_requests, log_step

app = FastAPI()
log_requests(app)                  # друкує ──► і ◄── для кожного запиту


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    log_step("ендпоінт get_note", note_id=note_id)   # друкує рядок «ендпоінт …»
    ...
```

`log_requests` — це middleware: функція, яку FastAPI викликає для кожного запиту до ендпоінта і після нього. Докладно — [Middleware](https://nikoriakviktor.github.io/news_hub/06_middleware_cache_jobs/middleware/) у книзі та [Middleware](https://fastapi.tiangolo.com/uk/tutorial/middleware/) в офіційній документації ([до і після відповіді](https://fastapi.tiangolo.com/uk/tutorial/middleware/#before-and-after-the-response)). Сторінки `/docs`, `/redoc` і `/openapi.json` не логуються, щоб не заважали.

## Тести

У кожного кроку свої тести. З папки кроку:

```bash
pytest -q
```

Сервер для тестів не потрібен: `TestClient` викликає застосунок напряму. Тести перевіряють саме те, що обіцяє крок. У кроках 11–12 тест підставляє своє сховище через `app.dependency_overrides`, а в кроці 3 окремий тест перевіряє логи запитів.

Прогнати тести всіх 12 кроків з папки `fastapi_start`. Windows PowerShell:

```powershell
Get-ChildItem -Directory step_* | ForEach-Object { Push-Location $_; pytest -q; Pop-Location }
```

Linux / macOS:

```bash
for d in step_*/; do (cd "$d" && pytest -q); done
```

Разом — 23 тести. **У книзі:** [Тестування FastAPI](https://nikoriakviktor.github.io/news_hub/07_testing/testing_fastapi/), [Основи pytest](https://nikoriakviktor.github.io/news_hub/07_testing/pytest_basics/).

## Типові помилки

| Що бачиш | Причина | Що зробити |
|---|---|---|
| `Could not find a default file to run, please provide an explicit path` | `fastapi dev` запущено не з папки кроку: поруч немає `pyproject.toml` з `entrypoint` | `cd step_NN_…` — туди, де лежать `pyproject.toml` і `main.py` |
| `[Errno 10048]` / `address already in use` | порт 8000 зайнятий іншим запущеним кроком | зупини той сервер (`Ctrl+C`) або додай `--port 8001` |
| `running scripts is disabled on this system` (PowerShell) | заборонені скрипти, `Activate.ps1` не запускається | один раз: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `ModuleNotFoundError: No module named 'fastapi'` | `.venv` не увімкнено або залежності не встановлено | кроки 3 і 4 з [Підготовки](#підготовка-один-раз) |
| Змінив код, а відповідь стара | сервер запущено без `--reload` або запущено інший крок | перезапусти з `--reload` з потрібної папки |
| Нотатки, створені раніше, зникли | дані в пам'яті, сервер перезапустився (`--reload` теж перезапускає) | так задумано: база даних — урок 39 |
| `422` замість очікуваної відповіді | запит не пройшов перевірку | читай `detail`: `loc` — де, `msg` — що не так |
| `ModuleNotFoundError: No module named 'request_log'` | крок запущено не з його папки | `cd step_NN_…`: `request_log.py` лежить поруч із `main.py` |
| У консолі немає рядків `──►` / `◄──` | дивишся не в той термінал або відкриваєш лише `/docs` (його не логуємо) | лог друкує термінал, де запущено `uvicorn`; надішли запит через **Try it out** |

Більше — [Типові помилки](https://nikoriakviktor.github.io/news_hub/reference/troubleshooting/) у довіднику книги.

## Офіційна документація FastAPI

Офіційна документація FastAPI — [fastapi.tiangolo.com/uk](https://fastapi.tiangolo.com/uk/) — є українською. Головна частина для початківця — [Навчальний посібник](https://fastapi.tiangolo.com/uk/tutorial/): кроки цієї папки йдуть у тому самому порядку.

У README кожного кроку є розділ **«Документація FastAPI простими словами»**: що сказано на потрібних сторінках, коротко, з посиланнями просто на потрібний розділ. Зведено:

| Крок | Сторінки офіційної документації |
|---|---|
| [1](step_01_hello/README.md#документація-fastapi-простими-словами) | [Перші кроки](https://fastapi.tiangolo.com/uk/tutorial/first-steps/), [Вступ до типів Python](https://fastapi.tiangolo.com/uk/python-types/) |
| [2](step_02_more_endpoints/README.md#документація-fastapi-простими-словами) | [Перші кроки: операція шляху](https://fastapi.tiangolo.com/uk/tutorial/first-steps/#step-3-create-a-path-operation), [Метадані](https://fastapi.tiangolo.com/uk/tutorial/metadata/) |
| [3](step_03_path_params/README.md#документація-fastapi-простими-словами) | [Параметри шляху](https://fastapi.tiangolo.com/uk/tutorial/path-params/), [Валідація числових даних](https://fastapi.tiangolo.com/uk/tutorial/path-params-numeric-validations/) |
| [4](step_04_not_found/README.md#документація-fastapi-простими-словами) | [Обробка помилок](https://fastapi.tiangolo.com/uk/tutorial/handling-errors/), [Код статусу](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/) |
| [5](step_05_query_params/README.md#документація-fastapi-простими-словами) | [Параметри запиту](https://fastapi.tiangolo.com/uk/tutorial/query-params/) |
| [6](step_06_create/README.md#документація-fastapi-простими-словами) | [Тіло запиту](https://fastapi.tiangolo.com/uk/tutorial/body/), [Код статусу](https://fastapi.tiangolo.com/uk/tutorial/response-status-code/) |
| [7](step_07_response_model/README.md#документація-fastapi-простими-словами) | [Модель відповіді](https://fastapi.tiangolo.com/uk/tutorial/response-model/) |
| [8](step_08_crud/README.md#документація-fastapi-простими-словами) | [Тіло — оновлення](https://fastapi.tiangolo.com/uk/tutorial/body-updates/) |
| [9](step_09_validation_docs/README.md#документація-fastapi-простими-словами) | [Валідація рядків і Query](https://fastapi.tiangolo.com/uk/tutorial/query-params-str-validations/), [Тіло — поля](https://fastapi.tiangolo.com/uk/tutorial/body-fields/), [Налаштування операції шляху](https://fastapi.tiangolo.com/uk/tutorial/path-operation-configuration/), [Метадані](https://fastapi.tiangolo.com/uk/tutorial/metadata/) |
| [10](step_10_depends/README.md#документація-fastapi-простими-словами) | [Залежності](https://fastapi.tiangolo.com/uk/tutorial/dependencies/), [Моделі параметрів запиту](https://fastapi.tiangolo.com/uk/tutorial/query-param-models/), [Залежності в декораторах](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-in-path-operation-decorators/) |
| [11](step_11_depends_chain/README.md#документація-fastapi-простими-словами) | [Підзалежності](https://fastapi.tiangolo.com/uk/tutorial/dependencies/sub-dependencies/), [Залежності з yield](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-with-yield/), [Тестування залежностей](https://fastapi.tiangolo.com/uk/advanced/testing-dependencies/) |
| [12](step_12_project/README.md#документація-fastapi-простими-словами) | [Більші застосунки](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/), [Залежності тривалості життя](https://fastapi.tiangolo.com/uk/advanced/lifespan/), [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/) |

### Довідник «Pydantic докладно»

**[PYDANTIC.md](PYDANTIC.md)** — усе про моделі, що трапляється найчастіше: поля, типи, перетворення, `Field`, помилки, валідатори, `model_dump`, `PATCH`, кілька моделей, псевдоніми, старий Pydantic 1 і типові помилки. Кожен приклад запущено, під ним — справжній вивід.

| Розділ |
|---|
| [1. де Pydantic у FastAPI](PYDANTIC.md#1-де-pydantic-у-fastapi) |
| [2. перша модель](PYDANTIC.md#2-перша-модель) |
| [3. обов'язкові й необов'язкові поля](PYDANTIC.md#3-обовязкові-й-необовязкові-поля--усі-варіанти) |
| [4. типи полів](PYDANTIC.md#4-типи-полів--найчастіші) |
| [5. перетворення](PYDANTIC.md#5-перетворення-що-pydantic-приймає-а-що--ні) |
| [6. вкладені моделі](PYDANTIC.md#6-вкладені-моделі-і-списки-моделей) |
| [7. правила `Field`](PYDANTIC.md#7-правила-полів-field) |
| [8. як читати помилки](PYDANTIC.md#8-помилки-перевірки-як-їх-читати) |
| [9. зайві поля](PYDANTIC.md#9-зайві-поля-ігнорувати-заборонити-дозволити) |
| [10. валідатори](PYDANTIC.md#10-власні-перевірки-валідатори) |
| [11. модель → словник / JSON](PYDANTIC.md#11-модель--словник--json) |
| [12. словник / об'єкт → модель](PYDANTIC.md#12-словник--json--обєкт--модель) |
| [13. копія і `PATCH`](PYDANTIC.md#13-копія-і-часткове-оновлення-patch) |
| [14. кілька моделей і наслідування](PYDANTIC.md#14-кілька-моделей-для-однієї-сутності-наслідування) |
| [15. псевдоніми](PYDANTIC.md#15-псевдоніми-camelcase-у-json-snake_case-у-python) |
| [16. обчислювані поля](PYDANTIC.md#16-обчислювані-поля-і-незмінні-моделі) |
| [17. як це у FastAPI](PYDANTIC.md#17-як-усе-це-виглядає-у-fastapi) |
| [18. старий Pydantic v1](PYDANTIC.md#18-старий-pydantic-v1-у-чужому-коді) |
| [19. типові помилки](PYDANTIC.md#19-типові-помилки) |

Дані перевіряє не FastAPI, а бібліотека **Pydantic**. Її офіційна документація — [docs.pydantic.dev](https://docs.pydantic.dev/latest/) (лише англійською). У README кроків, де вона потрібна, є підрозділ **«Pydantic: офіційна документація»**:

| Крок | Що з Pydantic |
|---|---|
| [3](step_03_path_params/README.md#pydantic-офіційна-документація) | перетворення даних, помилки `422` |
| [5](step_05_query_params/README.md#pydantic-офіційна-документація) | таблиця перетворень (`bool`) |
| [6](step_06_create/README.md#pydantic-офіційна-документація) | моделі, `model_dump`, значення за замовчуванням |
| [7](step_07_response_model/README.md#pydantic-офіційна-документація) | серіалізація, зайві поля |
| [8](step_08_crud/README.md#pydantic-офіційна-документація) | `exclude_unset`, `model_copy` |
| [9](step_09_validation_docs/README.md#pydantic-офіційна-документація) | `Field`: обмеження полів, тексти помилок |
| [10](step_10_depends/README.md#pydantic-офіційна-документація) | налаштування моделі (`extra="forbid"`) |
| [12](step_12_project/README.md#pydantic-офіційна-документація) | моделі й серіалізація в проєкті |

Корисна сторінка на весь урок — [список помилок перевірки](https://docs.pydantic.dev/latest/errors/validation_errors/): кожен `type` з відповіді `422` (`missing`, `int_parsing`, `string_too_long`…) пояснений там.

Як читати офіційну документацію разом із цією папкою:

- спершу запусти крок і подивись у консоль — потім читай сторінку: приклади там короткі, а в нас ті самі ідеї на нотатках;
- запуск у нас такий самий, як в офіційних прикладах, — `fastapi dev` ([FastAPI CLI](https://fastapi.tiangolo.com/uk/fastapi-cli/)), адреса застосунку — у `pyproject.toml`;
- англійська версія — та сама адреса без `/uk`, або перемикач мови вгорі сторінки.

## Книга: усі посилання

Книга [FastAPI News Hub](https://nikoriakviktor.github.io/news_hub/). Розділи в порядку кроків цієї папки:

| Розділ книги | Кроки |
|---|---|
| [Частина I. HTTP і дизайн REST API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/): [запит і відповідь](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_anatomy/), [методи](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_methods/), [коди відповідей](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/) | 1–4, 8 |
| [Частина II. Типи і Pydantic](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/): [моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/) | 6–9 |
| [Що таке FastAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/what_is_fastapi/) | 1–5, 9 |
| [Параметри шляху і запиту](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/path_and_query/) | 3, 5, 9 |
| [Тіло запиту і валідація](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/request_body/) | 6, 8 |
| [Відповідь і помилки](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/responses_and_errors/) | 4, 6–8 |
| [OpenAPI](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/openapi/) | 1, 9 |
| [Залежності: `Depends`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies/) | 10, 11 |
| [Залежності: час життя і ліміти](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/dependencies_lifecycle/) | 11 |
| [Більший застосунок: `APIRouter`](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/routers/) | 12 |
| [Тестування FastAPI](https://nikoriakviktor.github.io/news_hub/07_testing/testing_fastapi/) | тести |

Під рукою: [Шпаргалка FastAPI](https://nikoriakviktor.github.io/news_hub/reference/fastapi_cheatsheet/), [Коди відповідей](https://nikoriakviktor.github.io/news_hub/reference/http_status_codes/), [Глосарій](https://nikoriakviktor.github.io/news_hub/reference/glossary/).

Якщо знаєш Django: [FastAPI, Flask і Django](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_flask_django/), [FastAPI і DRF](https://nikoriakviktor.github.io/news_hub/03_fastapi_core/fastapi_vs_drf/), [Від Django до FastAPI](https://nikoriakviktor.github.io/news_hub/reference/django_to_fastapi/).

## Далі

Пройшов усі 12 кроків:

1. **Запити з Python.** Ноутбук [`step_12_project/requests_notes.ipynb`](step_12_project/requests_notes.ipynb): `POST`, `PATCH`, `DELETE` бібліотекою `requests` і чому дані для `POST` не передати в `?query`, як для `GET`.
2. **База даних — урок 39.** [`notes_db`](../../lesson_39_fastapi_sqlalchemy/notes_db/README.md): ті самі нотатки в SQLite — сирий SQL, SQLAlchemy, ORM, міграції Alembic, з аналогіями з Django.
3. **Додатково — [`news_hub`](../news_hub/README.md):** ті самі ідеї (ендпоінти, моделі, `Depends`, `response_model`) на справжніх новинах з rbc.ua — складніший проєкт. У книзі це [Крок 2. Перший API на FastAPI](https://nikoriakviktor.github.io/news_hub/tutorials/02_fastapi_basics/).
