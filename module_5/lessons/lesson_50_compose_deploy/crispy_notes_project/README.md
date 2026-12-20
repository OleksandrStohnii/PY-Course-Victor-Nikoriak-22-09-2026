# crispy_notes_project — урок 50. Docker Compose + деплой

Той самий менеджер нотаток з груповим чатом (урок 46), тепер готовий до сервера: образ Docker, стек Compose
`nginx → daphne → PostgreSQL + Redis`, окремий крок випуску (міграції + статика), перевірка `/health/`,
бекап бази. Код застосунку майже не змінився — змінилося те, як його запускають.

## Що змінилось порівняно з уроком 46

Порівняння з копією [`lesson_46_websocket_chat/crispy_notes_project`](../../../../module_4/lessons/lesson_46_websocket_chat/crispy_notes_project/):

| Файл | Що змінилось | Навіщо |
|---|---|---|
| `Dockerfile` (новий) | `python:3.12-slim`, спершу залежності (шар кешується), користувач `app` (UID 10001), `HEALTHCHECK` через Python, `CMD daphne --proxy-headers` | один образ для розробки, CI і сервера |
| `.dockerignore`, `.gitignore`, `.env.example` (нові) | в образ і git не потрапляють `.env`, база, `staticfiles/`; шаблон змінних | секрети — лише в `.env` |
| `docker-compose.yml` | замість «лише db + redis» — повний стек: `db`, `redis` (без портів назовні), `release` (один раз: `migrate` + `collectstatic`), `web` (daphne, healthcheck `/health/`), `nginx` (порт `HTTP_PORT`, за замовчуванням 80); томи `pgdata`, `staticfiles` | дві репліки `web` не запускають міграції одночасно |
| `docker-compose.dev.yml` (новий) | порти бази й Redis лише на `127.0.0.1` | розробка: Django на своєму комп'ютері, база й Redis — у контейнерах |
| `nginx/nginx.conf` (новий) | статика з тому, решта — у daphne; WebSocket (`Upgrade`), `Host` з портом (`$http_host`), `X-Forwarded-*`; `/nginx-health` | один вхід для HTTP і WebSocket |
| `hello_project/health.py` (новий), `hello_project/urls.py` | `GET /health/` — база й Redis: 200 `ok` або 503 з назвою винятку | Compose запускає nginx лише після здорового `web` |
| `hello_project/settings.py` | `STATIC_ROOT`; `DJANGO_DEBUG=0` без `DJANGO_SECRET_KEY` — помилка при старті; `DJANGO_HTTPS=1` — secure cookies, HSTS, `SECURE_PROXY_SSL_HEADER`; `DJANGO_CSRF_TRUSTED_ORIGINS`; кеш у Redis, коли є `REDIS_URL` | налаштування сервера змінними, а не правкою коду; ліміт входу спільний для всіх реплік |
| `scripts/backup.sh`, `scripts/restore.sh` (нові) | `pg_dump` з контейнера в `backups/*.sql.gz` і відновлення | бекап бази |
| `hello_app/tests_deploy.py` (новий) | тести `/health/`, налаштувань сервера, ключа | 81 тест замість 76 |

## Карта коду

| Файл | Роль |
|---|---|
| `manage.py` | команди Django: `runserver`, `migrate`, `test`, `createsuperuser` |
| `requirements.txt` | залежності: Django, crispy-forms, DRF, drf-spectacular, simplejwt, psycopg, channels, daphne, channels-redis |
| `hello_project/settings.py` | налаштування; з оточення — `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`, `DATABASE_URL`, `REDIS_URL` |
| `hello_project/database.py` | `DATABASE_URL` → налаштування бази (PostgreSQL); без змінної — SQLite |
| `hello_project/urls.py` | адмінка, `accounts/` (вхід, паролі), `api/token/`, `api/notes/`, `api/schema/`, `api/docs/`, `api/redoc/`, сторінки `hello_app` |
| `hello_project/asgi.py` | точка входу ASGI: HTTP → Django, WebSocket → `AllowedHostsOriginValidator` → `AuthMiddlewareStack` → `URLRouter` |
| `hello_project/routing.py` | WebSocket-маршрут `ws/groups/<pk>/chat/` → `GroupChatConsumer` |
| `hello_app/models.py` | `Note`, `Notebook`, `Tag`, списки справ і покупок, `Reminder`, `ChatMessage` |
| `hello_app/selectors.py` | **читання**: хто що бачить (`*_visible_to`, `*_owned_by`), `is_group_member`, `recent_chat_messages` |
| `hello_app/services.py` | **зміни**: створити/змінити/видалити, групи, `post_chat_message`, `notify_chat` |
| `hello_app/views.py`, `hello_app/urls.py` | HTML-сторінки (class-based views для нотаток, функції для списків і груп), `group_chat` |
| `hello_app/api.py` | DRF `NoteViewSet` + серіалізатори; `extend_schema` — опис кожного ендпоінта для Swagger |
| `hello_app/auth_api.py` | `POST /api/token/` з обмеженням 5 спроб/хв і `POST /api/token/refresh/` (з описом для Swagger) |
| `hello_app/consumers.py` | `GroupChatConsumer` — тонкий транспорт над selectors і services |
| `hello_app/forms.py` | форми з crispy-forms |
| `hello_app/static/hello_app/js/group_chat.js` | клієнт чату в браузері (не перепідключається після закриття 4xxx) |
| `hello_app/templates/`, `templates/` | шаблони: `base.html`, `layouts/dashboard.html`, `registration/`, сторінки застосунку |
| `hello_app/migrations/` | міграції, `0004_chatmessage.py` — таблиця чату |
| `hello_app/tests*.py` | тести: сторінки (`tests.py`), API (`tests_api.py`), вхід і безпека (`tests_auth.py`), архітектура (`tests_architecture.py`), чат (`tests_chat.py`, `tests_consumers.py`) |
| `hello_project/health.py` | `GET /health/` — готовність: база й Redis |
| `hello_app/tests_deploy.py` | тести налаштувань сервера й `/health/` |
| `Dockerfile`, `.dockerignore` | образ застосунку (daphne від користувача `app`) |
| `docker-compose.yml` | стек: `db`, `redis`, `release`, `web`, `nginx` |
| `docker-compose.dev.yml` | порти бази й Redis на `127.0.0.1` для розробки |
| `.env.example` | шаблон `.env`: `POSTGRES_PASSWORD`, `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_HTTPS`, `HTTP_PORT` |
| `nginx/nginx.conf` | nginx перед daphne: статика, проксі, WebSocket |
| `scripts/backup.sh`, `scripts/restore.sh` | бекап і відновлення PostgreSQL |

## Книга

- [Урок 50 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m5/lesson_50/) — розбір змін цього уроку
- [Крок 9. Deployment](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/) — звідки стек: [Docker Compose](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/docker_compose/),
  [Nginx](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/nginx/), [Redis і Channel Layer](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/redis/),
  [Entrypoint](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/entrypoint/) (тут замість нього — окремий `release`), [Production Checklist](https://nikoriakviktor.github.io/notes_chat_app/tutorials/09_deployment/production_checklist/)
- [14. Docker: основи](https://nikoriakviktor.github.io/notes_chat_app/11_deployment/deploy_14_docker_basics_full/), [15. Docker Compose](https://nikoriakviktor.github.io/notes_chat_app/11_deployment/deploy_15_docker_compose_full/),
  [12. Nginx, Gunicorn і Uvicorn](https://nikoriakviktor.github.io/notes_chat_app/11_deployment/deploy_12_nginx_gunicorn_uvicorn_full/)
- [Крок 7. Async Django](https://nikoriakviktor.github.io/notes_chat_app/tutorials/07_async_django/) — звідки чат: [ASGI стек](https://nikoriakviktor.github.io/notes_chat_app/tutorials/07_async_django/7b_asgi_stack/),
  [Channel Layers і Daphne](https://nikoriakviktor.github.io/notes_chat_app/tutorials/07_async_django/7b_channels_settings/),
  [Consumer](https://nikoriakviktor.github.io/notes_chat_app/tutorials/07_async_django/7b_consumer/), [WebSocket JS клієнт](https://nikoriakviktor.github.io/notes_chat_app/tutorials/07_async_django/7b_websocket_client/)
- [test_consumers.py — WebSocket тести](https://nikoriakviktor.github.io/notes_chat_app/tutorials/06_testing/test_consumers/)
- [Services і Selectors](https://nikoriakviktor.github.io/notes_chat_app/tutorials/03_crud_and_architecture/services_and_selectors/) — правила доступу, якими користуються і сторінки, і API, і consumer
- [Django REST Framework — REST API на Django](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/drf_rest_api_full/) і [Що далі: JWT і кеш](https://nikoriakviktor.github.io/notes_chat_app/tutorials/10_rest_api/jwt_and_cache/) — API нотаток і токени
- FastAPI-гілка, той самий підхід: [Compose у книзі news_hub](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/compose/), [образ Docker](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/docker_image/), [сервер](https://nikoriakviktor.github.io/news_hub/10_docker_and_ci/production_server/)

## Запуск крок за кроком

Два способи: **А** — Django на своєму комп'ютері (розробка, тести); **Б** — увесь стек у Docker Compose, як на сервері.

## А. Локально, без Docker

### 1. Відкрий термінал у папці проєкту

```bash
cd module_5/lessons/lesson_50_compose_deploy/crispy_notes_project
```

### 2. Створи віртуальне середовище

Windows (PowerShell):

```powershell
python -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

### 3. Активуй його

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Встанови залежності

```bash
python -m pip install -r requirements.txt
```

### 5. Створи таблиці в базі (SQLite — файл `db.sqlite3` поруч)

```bash
python manage.py migrate
```

### 6. Створи адміністратора

```bash
python manage.py createsuperuser
```

### 7. Запусти сервер

`runserver` тут запускає **daphne** (він першим у `INSTALLED_APPS`) — сервер відповідає і на HTTP, і на WebSocket чату.

```bash
python manage.py runserver
```

Сайт — <http://127.0.0.1:8000/>. Зупинити — `Ctrl+C`.

### 8. Запусти тести (в іншому терміналі, з активованим `.venv`)

```bash
python manage.py test
```

Очікувано: `Ran 81 tests … OK (skipped=3)`. Три пропущені тести перевіряють `group_chat.js` і потребують
Node.js — якщо `node` встановлено, вони теж виконаються.

### 9. (За бажанням) PostgreSQL і Redis з Compose, Django — локально

Потрібен Docker і файл `.env` (див. крок Б1–Б2: Compose вимагає `POSTGRES_PASSWORD`). Підніми лише базу й Redis,
порти — тільки на `127.0.0.1`:

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db redis
```

Задай змінні (пароль — значення `POSTGRES_PASSWORD` з `.env`, без лапок).

Windows (PowerShell):

```powershell
$env:DATABASE_URL = "postgres://notes_user:<POSTGRES_PASSWORD>@localhost:5432/notes_db"
```

```powershell
$env:REDIS_URL = "redis://localhost:6379/0"
```

Linux / macOS:

```bash
export DATABASE_URL=postgres://notes_user:<POSTGRES_PASSWORD>@localhost:5432/notes_db
```

```bash
export REDIS_URL=redis://localhost:6379/0
```

Далі `migrate`, `runserver`, `test` — як у кроках 5–8.

## Б. Увесь стек у Docker Compose

### Б1. Створи `.env` з шаблону

Windows (PowerShell):

```powershell
Copy-Item .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

### Б2. Заповни `.env`

Згенеруй ключ Django (потрібен встановлений Django — активований `.venv` зі способу А):

```bash
python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"
```

Впиши в `.env`: `POSTGRES_PASSWORD=` — будь-який пароль без символів `@ : / ? #`; `DJANGO_SECRET_KEY='…'` — ключ **в одинарних
лапках** (у ньому бувають `$` і `#`). Якщо порт 80 зайнятий (часто на Windows) — `HTTP_PORT=8080`.

### Б3. Збери образ і підніми стек

Порядок старту: `db`, `redis` → `release` (міграції + статика) → `web` (здоровий) → `nginx`.

```bash
docker compose up -d --build --wait
```

### Б4. Створи адміністратора в контейнері

```bash
docker compose exec web python manage.py createsuperuser
```

### Б5. Перевір стан і журнали

```bash
docker compose ps
```

```bash
docker compose logs web --tail 50
```

### Б6. (За бажанням) друга репліка `web` і бекап

```bash
docker compose up -d --scale web=2
```

```bash
docker compose exec nginx nginx -s reload
```

Бекап (bash: Linux, macOS, WSL або Git Bash):

```bash
./scripts/backup.sh
```

### Б7. Зупинити стек (`-v` — ще й видалити томи з базою)

```bash
docker compose down
```

## Що відкрити

Локально (спосіб А) — `http://127.0.0.1:8000`; у Compose (спосіб Б) — `http://localhost` (або `http://localhost:8080`, якщо
`HTTP_PORT=8080`): усе йде через nginx.

| Адреса | Що там | Що спробувати |
|---|---|---|
| `/` | головна сторінка | зареєструйся на `/register/` або увійди адміністратором |
| `/accounts/login/` | вхід | після входу — список нотаток `/notes/` |
| `/notes/` | нотатки | створи нотатку, записник (`/notebooks/`), тег; закріпи нотатку |
| `/groups/` | групи | створи групу (`/groups/new/`), на сторінці групи додай другого користувача |
| `/groups/<pk>/chat/` | чат групи (WebSocket `ws://…/ws/groups/<pk>/chat/`) | відкрий чат у двох браузерах (один — у режимі інкогніто) під двома учасниками групи й пиши по черзі; вилучи учасника зі сторінки групи — його чат закриється |
| `/admin/` | адмін-панель | подивись моделі, зокрема «Повідомлення чату» |
| `/api/notes/` | DRF API нотаток (Browsable API) | після входу на сайті — список; `?search=` і `?notebook=<id>` |
| `/api/docs/` | **Swagger UI** | у кожного ендпоінта є опис, параметри й коди відповідей. Отримай токен: `POST /api/token/` → **Try it out** → `username` і `password` → **Execute** → скопіюй `access`; натисни **Authorize** і встав лише сам токен (без `Bearer`); тепер виконай `GET /api/notes/`, `POST /api/notes/`, `PATCH`, `DELETE`. Без токена — 401, чужа нотатка — 404, нотатка групи не твоя — 403 на зміну |
| `/api/redoc/` | ReDoc — та сама схема для читання | порівняй опис `POST /api/token/` (коди 400 / 401 / 429) |
| `/api/schema/` | OpenAPI-схема (YAML) | її імпортують у Postman: **Import → Link** |
| /health/ | готовність: `{"status": "ok", "checks": {"database": "ok", "redis": "ok"}}` | зупини Redis (`docker compose stop redis`) — 503 з назвою винятку |
| `/nginx-health` | лише у Compose: nginx живий | — |

Токен access живе 5 хвилин: коли API знову відповідає 401, візьми новий через `POST /api/token/refresh/`
з `refresh` або повтори `POST /api/token/`. Більше 5 спроб входу за хвилину — 429.

## Історія проєкту по уроках

Що додавав кожен урок — від найновішого до уроку 41. Команди тут короткі; повний порядок запуску — вище.

> **Урок 50 курсу — рефакторинг 7: Docker, Compose і деплой (кроки 8–9 Django-книги).** Це `crispy_notes_project`
> з уроку 46 плюс `Dockerfile`, `nginx/nginx.conf` і `docker-compose.yml` з `notes_chat_app` Django-книги. Урок 50 змінює:
>
> - міграції й `collectstatic` — окремий крок `release` (один раз), а не `entrypoint.sh` у кожному контейнері `web`:
>   дві репліки з міграціями при старті одночасно створюють ті самі таблиці й падають;
> - daphne без `--reload`, від користувача `app`; HEALTHCHECK і `/health/` (база + Redis);
> - `STATIC_ROOT` — статику віддає nginx зі спільного тому; `DEBUG=0` без `DJANGO_SECRET_KEY` не стартує;
> - nginx передає `Host` з портом (`$http_host`) — інакше форми на `localhost:8080` отримують 403 CSRF;
> - `DJANGO_HTTPS=1` за nginx з TLS — secure cookies, HSTS, `SECURE_PROXY_SSL_HEADER`;
> - `scripts/backup.sh` / `restore.sh` — `pg_dump` з контейнера.
> Розбір: [урок 50 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m5/lesson_50/).
>
> ```bash
> cp .env.example .env                          # заповнити POSTGRES_PASSWORD, DJANGO_SECRET_KEY (в одинарних лапках)
> docker compose up -d --build --wait           # db, redis → release → web → nginx
> docker compose exec web python manage.py createsuperuser
> docker compose up -d --scale web=2 && docker compose exec nginx nginx -s reload   # друга репліка; чат — через Redis
> ./scripts/backup.sh
> ```
>
> **Урок 46 курсу — рефакторинг 6: груповий чат на WebSocket (крок 7B Django-книги).** Це `crispy_notes_project`
> з уроку 45 плюс чат із прототипу `notes_chat_app`: модель `ChatMessage`,
> `hello_app/consumers.py` (`GroupChatConsumer`), `hello_project/routing.py` і `asgi.py`, сторінка
> `/groups/<pk>/chat/` з `static/hello_app/js/group_chat.js`. Урок 46 робить consumer ще одним транспортом над тими
> самими selectors і services (урок 45): право писати перевіряється на кожне повідомлення, вилученого з групи
> від'єднує, WebSocket приймається лише з наших сторінок (`AllowedHostsOriginValidator`).
> Channel layer — Redis за `REDIS_URL`, без нього — у пам'яті процесу.
> Розбір: [урок 46 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_46/).
>
> ```bash
> pip install -r requirements.txt
> python manage.py migrate && python manage.py createsuperuser
> python manage.py runserver        # daphne: сторінки + WebSocket; чат — Групи → група → «Чат»
> python manage.py test             # сторінки, API, безпека, архітектура (44) + чат (45)
>
> # PostgreSQL і Redis (кілька процесів сервера бачать одні групи чату); з уроку 50 — через .env і dev-файл:
> docker compose -f docker-compose.yml -f docker-compose.dev.yml up -d db redis
> export DATABASE_URL=postgres://notes_user:<POSTGRES_PASSWORD>@localhost:5432/notes_db REDIS_URL=redis://localhost:6379/0
> python manage.py migrate && python manage.py test
> ```
>
> **Урок 45 — рефакторинг 5: архітектура (крок 3 Django-книги).** Це `crispy_notes_project` з уроку 41
> (сторінки + DRF API + групи й JWT). Урок 45 змінює, **як** він влаштований, а не що він уміє:
>
> - нотатки, записники й теги — class-based views зі стартового `notes_project_cbv` (`LoginRequiredMixin`,
>   `OwnerRequiredMixin`, `SelectorQuerySetMixin`); списки справ, покупок і групи — тонкі функції;
> - «хто що бачить» і «хто що змінює» — функції `selectors.*_visible_to` / `*_owned_by`: одне правило для списку,
>   сторінки, редагування й API; у `views.py` і `api.py` немає `Model.objects` (перевіряє `tests_architecture.py`);
> - база — з `DATABASE_URL` (`hello_project/database.py`): PostgreSQL 16 у `docker-compose.yml`, без змінної — SQLite.
>
> Розбір змін і каталог патернів (разом з `news_hub` FastAPI-гілки):
> [урок 45 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_45/).
>
> ```bash
> pip install -r requirements.txt
> python manage.py migrate && python manage.py createsuperuser
> python manage.py runserver        # сайт: http://127.0.0.1:8000/  ·  API: /api/notes/  ·  JWT: POST /api/token/
> python manage.py test             # сторінки (34) + API (35) + безпека (40) + архітектура (44)
>
> # PostgreSQL замість SQLite:
> docker compose up -d db
> export DATABASE_URL=postgres://notes_user:notes_pass@localhost:5432/notes_db   # Windows: set DATABASE_URL=...
> python manage.py migrate && python manage.py test
> ```
>
> Нижче — стартовий туторіал автентифікації без змін (урок 41).

---

# CrispyNotes — Django Автентифікація та Безпека

> Цей туторіал проводить тебе через **повний стек безпеки Django-застосунку**:
> login/logout → password reset → захист об'єктів → групи для спільного доступу.
>
> Проєкт — **той самий менеджер нотаток** з попереднього уроку (crispy forms + SaaS Dashboard).
> У цьому уроці ми додаємо шари безпеки поверх готового застосунку.
> Ти побачиш як безпека "вплітається" в реальний код, а не існує окремо.

---

## Зміст

**Архітектурний фундамент** _(читати перед кодом)_
- [01 · AUTH BASICS — Автентифікація vs Авторизація](#01--auth-basics)
- [02 · SESSIONS — Як Django пам'ятає юзера](#02--sessions)
- [03 · PASSWORD SECURITY — Скидання і зміна пароля](#03--password-security)
- [04 · OBJECT-LEVEL PERMISSIONS — Захист від IDOR](#04--object-level-permissions)
- [05 · GROUP SHARING — Спільний доступ через Django Groups](#05--group-sharing)
- [06 · SECURITY SETTINGS — Що і навіщо](#06--security-settings)

**Покрокова реалізація**
1. [Крок 0 — Запуск проєкту](#крок-0--запуск)
2. [Крок 1 — Settings: auth + security](#крок-1--settings)
3. [Крок 2 — URLs: підключення вбудованих auth views](#крок-2--urls)
4. [Крок 3 — Login / Register templates](#крок-3--login--register)
5. [Крок 4 — Password Reset Flow (5 шаблонів)](#крок-4--password-reset)
6. [Крок 5 — Password Change](#крок-5--password-change)
7. [Крок 6 — Object-Level Permissions у views.py](#крок-6--object-level-permissions)
8. [Крок 7 — Models: Group FK](#крок-7--models-group-fk)
9. [Крок 8 — Selectors: Q-filter для групового доступу](#крок-8--selectors)
10. [Крок 9 — Services: Group CRUD](#крок-9--services)
11. [Крок 10 — Group Views + URLs](#крок-10--group-views)
12. [Крок 11 — Group Templates](#крок-11--group-templates)
13. [Структура файлів проєкту](#структура-файлів)

---

## 01 · AUTH BASICS

> **Головне питання:** Хто ти і що тобі можна?
>
> Ці два питання — основа будь-якої системи безпеки.
> Django відповідає на них через дві різні системи.

### Аналогія — паспорт і квиток на концерт

- **Паспорт** = **Аутентифікація (AuthN)**: "Хто ти?" — підтверджує особу.
  Охоронець перевіряє документ і переконується що він справжній.
- **Квиток** = **Авторизація (AuthZ)**: "Куди тобі можна?" — визначає права.
  Касир перевіряє квиток і вирішує де ти можеш сидіти (VIP чи партер).

У аеропорту: охорона перевіряє паспорт (AuthN), потім посадковий талон (AuthZ).
Паспорт без квитка — не пустять. Квиток без паспорта — теж.

### Таблиця: AuthN vs AuthZ

| | Аутентифікація (AuthN) | Авторизація (AuthZ) |
|--|------------------------|---------------------|
| **Питання** | Хто ти? | Що тобі можна? |
| **Відповідь** | Перевірка пароля | Перевірка прав |
| **Django інструмент** | `authenticate()`, `login()` | `@login_required`, `get_object_or_404` |
| **Де перевіряється** | `AuthenticationMiddleware` | У кожному view окремо |
| **Що якщо не пройшов** | Форма з помилкою | 302 Redirect або 404/403 |

### Компоненти Django Auth

```python
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required

# 1. Перевірити credentials (AuthN):
user = authenticate(request, username='alice', password='secret')
# → Django: шукає User з username='alice'
# → Перевіряє PBKDF2 хеш пароля в БД
# → Повертає User object якщо збігається, або None

# 2. Запустити сесію після успішного входу:
if user is not None:
    login(request, user)   # ← створює session_id у БД + cookie у браузері
    # Тепер request.user = alice у всіх наступних запитах

# 3. Завершити сесію:
logout(request)   # ← видаляє запис сесії з БД + примусово стирає cookie
```

### Middleware chain: хто встановлює `request.user`

```
Кожен запит проходить через ВЕСЬ ланцюг middleware:

1. SecurityMiddleware       — HTTPS редирект, HTTP заголовки безпеки
2. SessionMiddleware        — читає Cookie: sessionid=... → завантажує сесію з БД
3. CommonMiddleware         — trailing slash, Content-Type
4. CsrfViewMiddleware       — перевіряє csrfmiddlewaretoken у POST
5. AuthenticationMiddleware — читає session → встановлює request.user
   │                          Якщо session є → request.user = User(id=42)
   │                          Якщо немає    → request.user = AnonymousUser
6. MessageMiddleware        — Django messages flash framework
7. XFrameOptionsMiddleware  — X-Frame-Options: DENY заголовок
   │
   ▼
View функція (request.user вже встановлено!)
```

### `@login_required` — що робить і де живе

```python
# hello_app/views.py
from django.contrib.auth.decorators import login_required

@login_required   # ← декоратор, перевіряє request.user.is_authenticated
def note_list(request):
    # Якщо request.user = AnonymousUser:
    #   → redirect до LOGIN_URL (settings.py) + ?next=/notes/
    #   → 302 /accounts/login/?next=/notes/
    # Якщо request.user = User(id=42):
    #   → виконує view нормально
    notes = selectors.get_user_notes(request.user)
    return render(request, 'hello_app/note_list.html', {'notes': notes})
```

```python
# settings.py — куди перенаправляти незалогінених:
LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/notes/'         # куди ПІСЛЯ успішного входу
LOGOUT_REDIRECT_URL = '/accounts/login/'  # куди ПІСЛЯ виходу
```

> **Важливо:** `@login_required` — це тільки AuthN ("ти залогінений?").
> Він НЕ перевіряє чи ця конкретна нотатка належить тобі.
> Для цього потрібен окремий AuthZ крок у view.

---

## 02 · SESSIONS

> **Проблема:** HTTP — протокол без стану (stateless). Кожен запит ніби "перший".
> Сервер не знає хто ти, якщо ти не надіслав докази.

### Аналогія — клубна карта в кафе

Уяви кафе де за кожну каву нараховують бали. Без картки — офіціант забуває тебе
після кожного відвідування. З карткою — бали накопичуються.

**Session cookie = клубна картка**: браузер зберігає і автоматично пред'являє при кожному запиті.

### Покроковий flow: Login → Cookie → Наступний запит

```
КРОК 1: Аліса натискає "Увійти"
─────────────────────────────────────────────────────────────────
Браузер:  POST /accounts/login/  {username: 'alice', password: 'secret'}
Django:   authenticate('alice', 'secret') → User(id=42) ✓
          login(request, user)
            → INSERT INTO django_session (session_key='xK9mPq', user_id=42, expire=...)
          Відповідь: 302 /notes/
          Header:    Set-Cookie: sessionid=xK9mPq; HttpOnly; SameSite=Lax; Path=/

КРОК 2: Браузер зберігає cookie. Аліса бачить /notes/
─────────────────────────────────────────────────────────────────
Браузер зберігає: sessionid=xK9mPq (у захищеному сховищі)

КРОК 3: Наступний запит Аліси (/notes/)
─────────────────────────────────────────────────────────────────
Браузер:  GET /notes/
Header:   Cookie: sessionid=xK9mPq   ← автоматично!
          Django SessionMiddleware:
            SELECT * FROM django_session WHERE session_key='xK9mPq'
            → user_id = 42
          Django AuthenticationMiddleware:
            SELECT * FROM auth_user WHERE id=42
            → request.user = User(id=42, username='alice')
View:     request.user.is_authenticated → True ✓
          notes = Note.objects.filter(user=request.user)

КРОК 4: Вихід (Logout)
─────────────────────────────────────────────────────────────────
Браузер:  POST /accounts/logout/  (з CSRF токеном)
Django:   logout(request)
            → DELETE FROM django_session WHERE session_key='xK9mPq'
          Відповідь: 302 /accounts/login/
          Header:    Set-Cookie: sessionid=; expires=Thu, 01 Jan 1970...
Браузер:  Видаляє cookie. request.user → AnonymousUser.
```

### Cookie налаштування в settings.py

```python
# settings.py:

SESSION_COOKIE_HTTPONLY = True
# ↑ JS не може прочитати sessionid через document.cookie
#   Захист від XSS-атак що намагаються вкрасти cookie

SESSION_COOKIE_SAMESITE = "Lax"
# ↑ "Lax": cookie надсилається тільки з того самого сайту
#   Захист від CSRF (evil.com не може надіслати запит з твоїм cookie)
#   "Strict" — строгіше, але може ламати OAuth flows
#   "None" — небезпечно без Secure прапора

CSRF_COOKIE_HTTPONLY = False
# ↑ False: JS може читати csrftoken (потрібно для fetch/axios запитів)
#   Якщо не використовуєш JS для форм → True для строгого захисту

# Production HTTPS (розкоментуй коли є SSL-сертифікат):
# SESSION_COOKIE_SECURE = True   # cookie тільки по HTTPS
# CSRF_COOKIE_SECURE = True
```

---

## 03 · PASSWORD SECURITY

> Django надає **повну систему управління паролями "з коробки"** через `django.contrib.auth`.
> Не треба писати жодного view для login, logout, password reset або change.

### Що `include('django.contrib.auth.urls')` підключає

```python
# hello_project/urls.py:
path("accounts/", include("django.contrib.auth.urls")),
```

Це автоматично реєструє такі URL:

| URL | View | Назва | Шаблон (треба створити) |
|-----|------|-------|------------------------|
| `/accounts/login/` | `LoginView` | `login` | `registration/login.html` |
| `/accounts/logout/` | `LogoutView` | `logout` | (редирект) |
| `/accounts/password_change/` | `PasswordChangeView` | `password_change` | `registration/password_change_form.html` |
| `/accounts/password_change/done/` | `PasswordChangeDoneView` | `password_change_done` | `registration/password_change_done.html` |
| `/accounts/password_reset/` | `PasswordResetView` | `password_reset` | `registration/password_reset_form.html` |
| `/accounts/password_reset/done/` | `PasswordResetDoneView` | `password_reset_done` | `registration/password_reset_done.html` |
| `/accounts/reset/<uidb64>/<token>/` | `PasswordResetConfirmView` | `password_reset_confirm` | `registration/password_reset_confirm.html` |
| `/accounts/reset/done/` | `PasswordResetCompleteView` | `password_reset_complete` | `registration/password_reset_complete.html` |

**Висновок:** 8 URL + 7 views = написати тільки шаблони!

### Password Reset Flow — 5 кроків

```
Крок 1: /accounts/password_reset/
─────────────────────────────────────────────────────────────────
Аліса забула пароль → вводить email у форму
→ password_reset_form.html

Крок 2: Django обробляє POST
─────────────────────────────────────────────────────────────────
Django шукає User з таким email
Генерує унікальний токен: sha1(user_pk + timestamp + SECRET_KEY)
Надсилає email з посиланням:
  /accounts/reset/<uidb64>/<token>/

[DEV: email → консоль (EMAIL_BACKEND = console)]
[PROD: email → SMTP сервер]

Крок 3: /accounts/password_reset/done/
─────────────────────────────────────────────────────────────────
Django показує: "Перевірте пошту"
→ password_reset_done.html

Крок 4: /accounts/reset/<uidb64>/<token>/
─────────────────────────────────────────────────────────────────
Аліса переходить за посиланням з email
Django: перевіряє токен (дійсний? 72 год, одноразовий?)
Якщо OK → форма для нового пароля
→ password_reset_confirm.html

Крок 5: Успіх → /accounts/reset/done/
─────────────────────────────────────────────────────────────────
Пароль збережено (хешований PBKDF2) → сесії скинуто
→ password_reset_complete.html
```

### Password Validators — Django захищає від слабких паролів

```python
# settings.py — 4 вбудовані валідатори:
AUTH_PASSWORD_VALIDATORS = [
    # Пароль схожий на username / email / ім'я?
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    # Мінімум 8 символів (за замовчуванням):
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    # Є у списку 20 000 найпоширеніших паролів? ("password", "123456"...)
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    # Складається тільки з цифр?
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
```

---

## 04 · OBJECT-LEVEL PERMISSIONS

> **Найпоширеніша вразливість у вебзастосунках (OWASP A01):**
> Broken Access Control — юзер отримує доступ до чужих даних.

### Що таке IDOR (Insecure Direct Object Reference)

```
Аліса зареєстрована. Вона бачить URL своєї нотатки: /notes/42/edit/
Вона думає: "А що буде якщо змінити 42 на 43?"
Аліса переходить на: /notes/43/edit/
Якщо view не перевіряє власника → Аліса редагує нотатку БОБА!
```

Це атака **IDOR** — пряме звернення до об'єкта за ID без перевірки прав.

### Різниця між AuthN і AuthZ (на прикладі)

```python
# ПРОБЛЕМА: @login_required — тільки AuthN, не AuthZ!
@login_required
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk)   # ← IDOR вразливість!
    # Аліса залогінена → @login_required пропускає
    # Але note 43 належить Бобу → Аліса редагує чужі дані!

# РІШЕННЯ: додай user= до get_object_or_404
@login_required
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)   # ← AuthZ ✓
    # pk=43 + user=Alice → Django шукає Note WHERE pk=43 AND user_id=Alice.id
    # Такого запису немає (43 належить Бобу) → 404 для Аліси
```

**Золоте правило:**
```
@login_required        = "ти залогінений?"        (AuthN)
get_object_or_404(     = "цей об'єкт — твій?"     (AuthZ)
    Note, pk=pk,
    user=request.user
)
```

### Патерн для власних об'єктів

```python
# Застосовується до: note_edit, note_delete, note_detail,
# notebook_edit, notebook_delete, shopping_edit, shopping_delete, тощо

@login_required
def note_delete(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    #      ↑ Якщо note.user != request.user → 404 (не 403, щоб не розкривати факт існування)
    if request.method == 'POST':
        note.delete()
        messages.warning(request, 'Нотатку видалено.')
        return redirect('hello_app:note_list')
    return render(request, 'hello_app/note_confirm_delete.html', {'note': note})
```

### Патерн для спільних об'єктів (власник АБО член групи)

```python
# Для нотаток з групою — більш складна перевірка:
from django.core.exceptions import PermissionDenied
from django.db.models import Q

@login_required
def note_detail(request, pk):
    user_groups = request.user.groups.all()
    note = get_object_or_404(
        Note.objects.filter(
            Q(user=request.user) | Q(group__in=user_groups)
        ),
        pk=pk
    )
    # Аліса бачить нотатку якщо:
    #   note.user == Alice (особиста)
    #   АБО note.group in Alice.groups.all() (групова)
    return render(request, 'hello_app/note_detail.html', {'note': note})
```

### Таблиця захищених views у проєкті

| View | Захист | Як |
|------|--------|----|
| `note_list` | `@login_required` | Показує тільки свої + групові (selector) |
| `note_edit` | `@login_required` + owner check | `get_object_or_404(Note, pk=pk, user=request.user)` |
| `note_delete` | `@login_required` + owner check | Те саме |
| `group_detail` | `@login_required` + membership | `get_group_with_members(pk, request.user)` → None якщо не член |
| `group_delete` | `@login_required` + membership | `group.user_set.filter(pk=request.user.pk).exists()` |

---

## 05 · GROUP SHARING

> **Ідея:** Аліса хоче ділитись нотатками з родиною.
> Вона створює групу "Сімя" і додає туди Боба.
> Нотатки позначені цією групою бачать обидва.

### Django вбудована модель Group

Django вже має готову модель `Group` у `django.contrib.auth`:

```python
from django.contrib.auth.models import Group

# Кожна Group має:
#   id       — PK
#   name     — назва ('Сімя', 'Команда', 'Клас')
#   users    — M2N зв'язок з User (через django_auth_user_groups)
#   permissions — M2N зв'язок з Permission (для role-based access — НЕ наш випадок)

# У нашому проєкті ми використовуємо Group для ШЕРИНГУ ДАНИХ,
# а не для Django Permission System.
```

### ER-Діаграма: User, Group, Note

```
┌─────────────┐        ┌──────────────────┐        ┌─────────────┐
│    User     │        │auth_user_groups  │        │    Group    │
│─────────────│        │──────────────────│        │─────────────│
│ id (PK)     │◄──────►│ user_id (FK)     │◄──────►│ id (PK)     │
│ username    │  M:N   │ group_id (FK)    │  M:N   │ name        │
│ password    │        └──────────────────┘        └──────┬──────┘
│ email       │                                           │
└──────┬──────┘                                           │ 1:N
       │ 1:N                                              │
       ▼                                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                             Note                                 │
│─────────────────────────────────────────────────────────────────│
│ id (PK)                                                         │
│ title                                                           │
│ content                                                         │
│ user_id  (FK → User, CASCADE)    ← обов'язковий, власник        │
│ group_id (FK → Group, SET_NULL)  ← необов'язковий, шерінг       │
└─────────────────────────────────────────────────────────────────┘

Якщо group_id = NULL  → особиста нотатка (тільки user_id бачить)
Якщо group_id = 5     → групова нотатка (всі члени групи 5 бачать)
```

### Q-filter: "мої або групові"

```python
# selectors.py — хитрий запит:
from django.db.models import Q

def get_user_notes(user, *, archived=False, ...):
    user_groups = user.groups.all()   # всі групи Аліси
    qs = Note.objects.filter(
        Q(user=user) |               # власні нотатки АБО
        Q(group__in=user_groups),    # нотатки груп де Аліса є членом
        is_archived=archived,
    ).select_related('notebook', 'group').prefetch_related('tags')
    return qs.order_by('-is_pinned', '-priority', '-updated_at')
```

```
Аліса є в групах: [Сімя(id=1), Робота(id=3)]

SQL (спрощено):
  SELECT * FROM note
  WHERE (user_id = 42)                          -- особисті Аліси
     OR (group_id IN (1, 3))                    -- нотатки її груп
  AND is_archived = FALSE
  ORDER BY is_pinned DESC, priority DESC, updated_at DESC
```

### Порівняння підходів до шерингу

| | M2M `shared_with` (попередній урок) | Group FK (цей урок) |
|--|-------------------------------------|---------------------|
| **Де** | `TodoList.shared_with = ManyToManyField(User)` | `Note.group = ForeignKey(Group)` |
| **Кому шерити** | Конкретним юзерам (список осіб) | Всім членам групи |
| **Управління** | Через `/todo/<pk>/share/` | Через `/groups/<pk>/` |
| **Коли підходить** | "Поділитись з Бобом і Карою" | "Поділитись з усією родиною" |
| **Видалення** | ManyToMany join видаляється | `SET_NULL` → нотатка стає особистою |

---

## 06 · SECURITY SETTINGS

> Django має безліч security налаштувань. Більшість з них "вимкнені" за замовчуванням
> щоб не ламати localhost розробку. У production їх треба увімкнути.

### Таблиця: кожна настройка і що захищає

| Настройка | Значення | Від чого захищає |
|-----------|----------|-----------------|
| `SESSION_COOKIE_HTTPONLY = True` | JS не читає cookie | XSS-атаки на session hijacking |
| `SESSION_COOKIE_SAMESITE = "Lax"` | Cookie тільки з того ж сайту | CSRF через крос-сайтові форми |
| `CSRF_COOKIE_HTTPONLY = False` | JS читає csrftoken | (False = для fetch/axios) |
| `X_FRAME_OPTIONS = "DENY"` | Заборона `<iframe>` | Clickjacking атаки |
| `SECURE_CONTENT_TYPE_NOSNIFF = True` | Не "вгадувати" MIME | XSS через підроблені файли |
| `DEBUG = False` | Ховає stack traces | Витік SECRET_KEY та коду |
| `ALLOWED_HOSTS = ['mysite.com']` | Тільки цей домен | HTTP Host header attacks |

### Що витікає при `DEBUG = True` в production

```
Помилка сервера при DEBUG=True показує:
  ✗ Повний stack trace (шляхи до файлів, назви функцій)
  ✗ Значення ВСІХ локальних змінних у момент помилки
  ✗ SECRET_KEY (витік = будь-хто може підробити session cookies!)
  ✗ Всі SQL-запити зберігаються в пам'яті → memory leak
  ✗ INSTALLED_APPS, DATABASES, MIDDLEWARE — вся конфіга видима

Правило: DEBUG = False ЗАВЖДИ в production.
```

### Production HTTPS (розкоментувати на сервері)

```python
# settings.py — закоментовано у dev, увімкни у production:

# SESSION_COOKIE_SECURE = True
# ↑ Cookie надсилається ТІЛЬКИ по HTTPS (не по HTTP)
# Без цього атакер "в середині" може перехопити sessionid

# CSRF_COOKIE_SECURE = True
# ↑ Те саме для CSRF cookie

# SECURE_SSL_REDIRECT = True
# ↑ Будь-який HTTP запит → 301 Moved Permanently → HTTPS

# SECURE_HSTS_SECONDS = 31536000  # 1 рік
# ↑ Браузер запам'ятовує: цей сайт ТІЛЬКИ HTTPS, ніколи HTTP
# (Strict-Transport-Security заголовок)
```

---

## Крок 0 — Запуск

```bash
# 1. Перейти до папки проєкту
cd crispy_notes_project

# 2. Встановити залежності
pip install -r requirements.txt
# Django>=5.2, django-crispy-forms>=2.3, crispy-bootstrap5, django-debug-toolbar

# 3. Застосувати міграції (включаючи 0003 — Group FK)
python manage.py migrate

# 4. Створити суперюзера для /admin/
python manage.py createsuperuser

# 5. Запустити сервер
python manage.py runserver
```

### Що дивитись у браузері

| URL | Що показує |
|-----|-----------|
| `http://127.0.0.1:8000/accounts/login/` | Login форма з "Забули пароль?" |
| `http://127.0.0.1:8000/register/` | Реєстрація нового акаунту |
| `http://127.0.0.1:8000/accounts/password_reset/` | Форма відновлення пароля |
| `http://127.0.0.1:8000/accounts/password_change/` | Зміна пароля (після входу) |
| `http://127.0.0.1:8000/notes/` | Список нотаток (тільки залогінені) |
| `http://127.0.0.1:8000/groups/` | Мої групи |
| `http://127.0.0.1:8000/groups/new/` | Створити групу |
| `http://127.0.0.1:8000/admin/` | Django Admin |

---

## Крок 1 — Settings

**Місце:** `hello_project/settings.py`

```python
# ── Auth redirects ─────────────────────────────────────────────────────────────
LOGIN_URL = '/accounts/login/'           # куди перенаправляти @login_required
LOGIN_REDIRECT_URL = '/notes/'           # куди ПІСЛЯ успішного входу
LOGOUT_REDIRECT_URL = '/accounts/login/' # куди ПІСЛЯ виходу

# ── Password Validators ────────────────────────────────────────────────────────
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# ── Email (password reset) ─────────────────────────────────────────────────────
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
# ↑ DEV: email виводиться в термінал (runserver), не надсилається реально
# PROD: замінити на:
# EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
# EMAIL_HOST = "smtp.gmail.com"
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_HOST_USER = os.environ['EMAIL_HOST_USER']
# EMAIL_HOST_PASSWORD = os.environ['EMAIL_HOST_PASSWORD']

# ── Web Security ──────────────────────────────────────────────────────────────
SESSION_COOKIE_HTTPONLY = True     # JS не читає sessionid (XSS захист)
CSRF_COOKIE_HTTPONLY = False       # JS читає csrftoken (для fetch/axios)
SESSION_COOKIE_SAMESITE = "Lax"   # CSRF захист для cookies
X_FRAME_OPTIONS = "DENY"          # Clickjacking захист
SECURE_CONTENT_TYPE_NOSNIFF = True # MIME sniffing захист

# Production HTTPS (розкоментуй на сервері):
# SESSION_COOKIE_SECURE = True
# CSRF_COOKIE_SECURE = True
# SECURE_SSL_REDIRECT = True
# SECURE_HSTS_SECONDS = 31536000

# ── Messages → Bootstrap alert variants ────────────────────────────────────────
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG:   'secondary',
    messages_constants.INFO:    'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR:   'danger',
}
```

---

## Крок 2 — URLs

**Місце:** `hello_project/urls.py`

```python
from django.contrib import admin
from django.urls import path, include
from debug_toolbar.toolbar import debug_toolbar_urls

urlpatterns = [
    path("admin/", admin.site.urls),

    # Django built-in auth: login, logout, password change, password reset
    # Реєструє 8 URL одним рядком!
    path("accounts/", include("django.contrib.auth.urls")),

    # Наш застосунок: нотатки, групи, реєстрація
    path("", include("hello_app.urls", namespace="hello_app")),
] + debug_toolbar_urls()
```

`hello_app/urls.py` — кастомні URL (реєстрація і групи):

```python
urlpatterns = [
    # ... notes, notebooks, todo, shopping ...

    # Реєстрація (Django не надає — пишемо самі)
    path('register/', views.register, name='register'),

    # Groups — 4 URL для CRUD груп
    path('groups/',                  views.group_list,    name='group_list'),
    path('groups/new/',              views.group_create,  name='group_create'),
    path('groups/<int:pk>/',         views.group_detail,  name='group_detail'),
    path('groups/<int:pk>/delete/',  views.group_delete,  name='group_delete'),
]
```

---

## Крок 3 — Login / Register

**Місце:** `templates/registration/login.html`

Django шукає шаблон `registration/login.html` автоматично для `LoginView`.

```html
{% extends 'base.html' %}

{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 380px;">
    <div class="card-body p-4">

      <!-- Бренд -->
      <div class="text-center mb-4">
        <i class="bi bi-journal-text display-4 text-primary"></i>
        <h5 class="fw-bold mt-2 mb-0">CrispyNotes</h5>
        <p class="text-muted small">Увійди до свого акаунту</p>
      </div>

      <!-- Помилка входу -->
      {% if form.errors %}
      <div class="alert alert-danger py-2 small">
        Невірний логін або пароль.
      </div>
      {% endif %}

      <!-- Форма входу (CSRF токен обов'язковий!) -->
      <form method="post">
        {% csrf_token %}   {# ← ОБОВ'ЯЗКОВО! без нього Django відхилить POST #}
        <div class="mb-3">
          <label class="form-label fw-semibold">Логін</label>
          <input type="text" name="{{ form.username.html_name }}"
                 class="form-control" autofocus>
        </div>
        <div class="mb-4">
          <label class="form-label fw-semibold">Пароль</label>
          <input type="password" name="{{ form.password.html_name }}"
                 class="form-control">
        </div>
        <input type="hidden" name="next" value="{{ next }}">
        {# ↑ next: куди повернутись після входу (наприклад /notes/42/) #}
        <button type="submit" class="btn btn-primary w-100">Увійти</button>
      </form>

      <hr class="my-3">
      <p class="text-center text-muted small mb-1">
        Немає акаунту? <a href="{% url 'hello_app:register' %}">Зареєструватись</a>
      </p>
      <p class="text-center text-muted small mb-0">
        <a href="{% url 'password_reset' %}">Забули пароль?</a>
        {# ↑ 'password_reset' — вбудована URL з django.contrib.auth.urls #}
      </p>
    </div>
  </div>
</div>
{% endblock %}
```

---

## Крок 4 — Password Reset

Django надає 4 views для password reset. Треба написати тільки шаблони.

### password_reset_form.html — форма email

```html
{% extends 'base.html' %}

{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 420px;">
    <div class="card-body p-4">
      <h5 class="fw-bold mb-1">Відновлення паролю</h5>
      <p class="text-muted small mb-3">
        Введіть ваш email — надішлемо посилання для скидання пароля.
      </p>
      <form method="post">
        {% csrf_token %}
        <div class="mb-3">
          <label class="form-label fw-semibold">Email</label>
          <input type="email" name="email" class="form-control" autofocus>
        </div>
        <button type="submit" class="btn btn-primary w-100">
          Надіслати посилання
        </button>
      </form>
      <div class="text-center mt-3">
        <a href="{% url 'login' %}" class="text-muted small">← Назад до входу</a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### password_reset_done.html — "перевір пошту"

```html
{% extends 'base.html' %}
{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 420px;">
    <div class="card-body p-4 text-center">
      <i class="bi bi-envelope-check display-4 text-success mb-3"></i>
      <h5 class="fw-bold">Посилання надіслано!</h5>
      <p class="text-muted">Перевірте вашу пошту і перейдіть за посиланням.</p>
      <div class="alert alert-info text-start small mt-3">
        <strong>DEV режим:</strong> Лист не надсилається на пошту.
        Відкрийте термінал з <code>runserver</code> — там буде текст листа.
        Скопіюйте <code>/accounts/reset/...</code> URL і відкрийте у браузері.
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### password_reset_confirm.html — нова форма пароля

```html
{% extends 'base.html' %}
{% load crispy_forms_tags %}
{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 420px;">
    <div class="card-body p-4">

      {% if validlink %}
        <h5 class="fw-bold mb-3">Новий пароль</h5>
        <form method="post">
          {% csrf_token %}
          {{ form|crispy }}
          <button type="submit" class="btn btn-primary w-100 mt-2">
            Зберегти пароль
          </button>
        </form>
      {% else %}
        {# Токен недійсний (прострочений або вже використаний) #}
        <div class="text-center py-3">
          <i class="bi bi-exclamation-triangle display-4 text-danger mb-3"></i>
          <h5>Посилання недійсне</h5>
          <p class="text-muted small">Термін дії посилання вийшов або воно вже використано.</p>
          <a href="{% url 'password_reset' %}" class="btn btn-outline-primary">
            Запросити нове посилання
          </a>
        </div>
      {% endif %}

    </div>
  </div>
</div>
{% endblock %}
```

### password_reset_complete.html

```html
{% extends 'base.html' %}
{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 380px;">
    <div class="card-body p-4 text-center">
      <i class="bi bi-check-circle display-4 text-success mb-3"></i>
      <h5 class="fw-bold">Пароль змінено!</h5>
      <p class="text-muted">Тепер ви можете увійти з новим паролем.</p>
      <a href="{% url 'login' %}" class="btn btn-primary mt-2">Увійти</a>
    </div>
  </div>
</div>
{% endblock %}
```

### password_reset_email.html — текст листа

```html
{# Це текстовий email — без HTML тегів! #}
Привіт!

Ви запросили скидання пароля для акаунту на CrispyNotes.
Перейдіть за посиланням щоб встановити новий пароль:

{{ protocol }}://{{ domain }}{% url 'password_reset_confirm' uidb64=uid token=token %}

Посилання дійсне 72 години.

Якщо ви не запитували скидання пароля — просто проігноруйте цей лист.

— CrispyNotes
```

### Як знайти посилання в консолі (dev)

```bash
# Після надсилання форми password_reset — дивись в термінал:

Content-Type: text/plain; charset="utf-8"
MIME-Version: 1.0
Content-Transfer-Encoding: 7bit
Subject: ...
...

Привіт!

Ви запросили скидання пароля...
http://127.0.0.1:8000/accounts/reset/Mg/abc123token456/   ← скопіюй цей URL!
```

---

## Крок 5 — Password Change

Password change вимагає що юзер **вже залогінений** (на відміну від password reset).

### password_change_form.html

```html
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}Зміна пароля{% endblock %}

{% block content %}
<div class="row">
  <div class="col-md-6">
    <div class="card shadow-sm">
      <div class="card-header py-3">
        <h6 class="mb-0 fw-semibold">
          <i class="bi bi-key me-2"></i>Зміна пароля
        </h6>
      </div>
      <div class="card-body">
        <form method="post">
          {% csrf_token %}
          {{ form|crispy }}
          {# Форма автоматично містить: old_password, new_password1, new_password2 #}
          <hr>
          <button type="submit" class="btn btn-primary">Змінити пароль</button>
          <a href="{% url 'hello_app:note_list' %}" class="btn btn-outline-secondary ms-2">
            Скасувати
          </a>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### Посилання у dropdown (dashboard.html)

```html
{# templates/layouts/dashboard.html — dropdown юзера: #}
<ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end shadow">
  <li><a class="dropdown-item" href="{% url 'hello_app:group_list' %}">
    <i class="bi bi-people me-2"></i>Мої групи
  </a></li>
  <li><a class="dropdown-item" href="{% url 'password_change' %}">
    <i class="bi bi-key me-2"></i>Змінити пароль
  </a></li>
  <li><hr class="dropdown-divider"></li>
  <li>
    <form method="post" action="{% url 'logout' %}">
      {% csrf_token %}
      <button type="submit" class="dropdown-item text-danger">Вийти</button>
    </form>
  </li>
</ul>
```

---

## Крок 6 — Object-Level Permissions

Патерн застосовується **у кожному view** що приймає `pk` параметр.

```python
# hello_app/views.py — загальний патерн для ВЛАСНИХ об'єктів:

@login_required
def note_edit(request, pk):
    # get_object_or_404 з user=request.user:
    #   1. Шукає Note WHERE pk=<pk> AND user_id=<request.user.id>
    #   2. Якщо не знайдено → 404 (не 403! — не розкриваємо що об'єкт існує)
    note = get_object_or_404(Note, pk=pk, user=request.user)

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            services.update_note(note, **form.cleaned_data_for_service())
            messages.success(request, 'Нотатку оновлено.')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(instance=note, user=request.user)

    return render(request, 'hello_app/note_form.html', {
        'form': form, 'title': 'Редагування нотатки',
    })
```

```python
# До (вразливо до IDOR):
note = get_object_or_404(Note, pk=pk)   # ← будь-який pk!

# Після (захищено):
note = get_object_or_404(Note, pk=pk, user=request.user)  # ← тільки свій pk!
```

---

## Крок 7 — Models: Group FK

**Місце:** `hello_app/models.py`

```python
from django.contrib.auth.models import User, Group

class Note(models.Model):
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='notes'
    )
    # ── Group FK (новий у цьому уроці) ─────────────────────────────────────
    group = models.ForeignKey(
        Group,
        on_delete=models.SET_NULL,  # ← якщо групу видалено → нотатка стає особистою
        null=True,                   # ← NULL = особиста нотатка (за замовчуванням)
        blank=True,                  # ← у формі поле необов'язкове
        related_name='notes',
    )
    # ── решта полів ─────────────────────────────────────────────────────────
    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    priority = models.PositiveSmallIntegerField(default=1)
    # ...
```

### Чому `SET_NULL`, а не `CASCADE`?

```
CASCADE: видалення групи → видаляються ВСІ нотатки групи
         → Аліса видаляє групу → Боб втрачає всі спільні нотатки!

SET_NULL: видалення групи → нотатки залишаються, але стають особистими (group=NULL)
          → Аліса видаляє групу → нотатки переходять до особистого простору власника
          → Боб бачить що спільних нотаток більше немає, але оригінальні власники зберегли свої
```

### Міграція 0003

```python
# hello_app/migrations/0003_note_group_shoppinglist_group.py

from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),  # ← Group з auth
        ('hello_app', '0002_shoppinglist_shared_with_todolist_shared_with'),
    ]
    operations = [
        migrations.AddField(
            model_name='note',
            name='group',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='notes',
                to='auth.group',
            ),
        ),
        migrations.AddField(
            model_name='shoppinglist',
            name='group',
            field=models.ForeignKey(
                blank=True, null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='shopping_lists',
                to='auth.group',
            ),
        ),
    ]
```

---

## Крок 8 — Selectors

**Місце:** `hello_app/selectors.py`

```python
from django.db.models import Q, Count
from django.contrib.auth.models import Group


def get_user_notes(user, *, archived=False, notebook=None, tag=None, search=None):
    """Повертає нотатки юзера + нотатки груп де він є членом."""
    user_groups = user.groups.all()
    qs = Note.objects.filter(
        Q(user=user) | Q(group__in=user_groups),   # ← ключовий Q-фільтр
        is_archived=archived,
    ).select_related('notebook', 'group').prefetch_related('tags')

    if notebook is not None:
        qs = qs.filter(notebook=notebook)
    if tag is not None:
        qs = qs.filter(tags=tag)
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(content__icontains=search))

    return qs.order_by('-is_pinned', '-priority', '-updated_at')


def get_user_groups(user):
    """Групи юзера з кількістю учасників (для відображення на group_list)."""
    return user.groups.annotate(
        member_count=Count('user')   # ← annotate = додаємо поле member_count до queryset
    ).order_by('name')


def get_group_with_members(group_id, user):
    """Повертає групу з учасниками ТІЛЬКИ якщо юзер є її членом."""
    try:
        group = Group.objects.prefetch_related('user_set').get(pk=group_id)
        # Перевірка membership — якщо юзер не в групі → повертаємо None
        if not group.user_set.filter(pk=user.pk).exists():
            return None
        return group
    except Group.DoesNotExist:
        return None
```

---

## Крок 9 — Services

**Місце:** `hello_app/services.py`

```python
from django.contrib.auth.models import Group, User


def create_group(*, name, creator):
    """Створює групу і автоматично додає creator як першого учасника."""
    group = Group.objects.create(name=name)
    group.user_set.add(creator)   # ← creator стає першим членом
    return group


def add_user_to_group(group, username):
    """Додає юзера до групи за username. Повертає (True, '') або (False, 'повідомлення')."""
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return False, f'Користувача «{username}» не знайдено.'

    if group.user_set.filter(pk=user.pk).exists():
        return False, f'«{username}» вже є членом цієї групи.'

    group.user_set.add(user)
    return True, ''


def remove_user_from_group(group, user):
    """Видаляє юзера з групи."""
    group.user_set.remove(user)


def delete_group(group):
    """Видаляє групу. Нотатки групи стають особистими (group=NULL через SET_NULL)."""
    group.delete()
    # Django автоматично виконує SET_NULL для Note.group і ShoppingList.group
```

---

## Крок 10 — Group Views

**Місце:** `hello_app/views.py`

```python
from django.contrib.auth.models import Group
from django.core.exceptions import PermissionDenied
from . import selectors, services
from .forms import GroupCreateForm, GroupAddMemberForm


@login_required
def group_list(request):
    """Список груп до яких належить поточний юзер."""
    groups = selectors.get_user_groups(request.user)
    return render(request, 'hello_app/group_list.html', {'groups': groups})


@login_required
def group_create(request):
    """Створення нової групи. Creator автоматично стає першим учасником."""
    if request.method == 'POST':
        form = GroupCreateForm(request.POST)
        if form.is_valid():
            group = services.create_group(
                name=form.cleaned_data['name'],
                creator=request.user,       # ← request.user = перший учасник
            )
            messages.success(request, f'Групу «{group.name}» створено!')
            return redirect('hello_app:group_detail', pk=group.pk)
    else:
        form = GroupCreateForm()
    return render(request, 'hello_app/group_form.html', {
        'form': form, 'title': 'Нова група',
    })


@login_required
def group_detail(request, pk):
    """Перегляд групи: учасники, додати/видалити, покинути."""
    group = selectors.get_group_with_members(pk, request.user)
    if group is None:
        raise Http404('Групу не знайдено або у вас немає доступу.')
    # ↑ Якщо юзер не є членом → Http404 (не 403, щоб не розкривати існування групи)

    add_form = GroupAddMemberForm()
    error = None

    if request.method == 'POST':
        action = request.POST.get('action')   # 'add' / 'remove' / 'leave'

        if action == 'add':
            add_form = GroupAddMemberForm(request.POST)
            if add_form.is_valid():
                ok, msg = services.add_user_to_group(
                    group, add_form.cleaned_data['username']
                )
                if ok:
                    messages.success(request, 'Користувача додано до групи.')
                    return redirect('hello_app:group_detail', pk=pk)
                else:
                    error = msg   # ← "Не знайдено" або "вже є членом"

        elif action == 'remove':
            remove_pk = request.POST.get('user_pk')
            try:
                target = User.objects.get(pk=remove_pk)
                services.remove_user_from_group(group, target)
                messages.success(request, f'«{target.username}» видалено.')
            except User.DoesNotExist:
                pass
            return redirect('hello_app:group_detail', pk=pk)

        elif action == 'leave':
            services.remove_user_from_group(group, request.user)
            messages.info(request, f'Ви покинули групу «{group.name}».')
            return redirect('hello_app:group_list')

    return render(request, 'hello_app/group_detail.html', {
        'group': group,
        'members': group.user_set.all(),
        'add_form': add_form,
        'error': error,
    })


@login_required
def group_delete(request, pk):
    """Видалення групи (тільки якщо юзер є членом)."""
    group = get_object_or_404(Group, pk=pk)
    if not group.user_set.filter(pk=request.user.pk).exists():
        raise PermissionDenied   # ← 403 (знаємо що група існує, але юзер не член)
    if request.method == 'POST':
        name = group.name
        services.delete_group(group)
        messages.warning(request, f'Групу «{name}» видалено. Спільні нотатки стали особистими.')
        return redirect('hello_app:group_list')
    return render(request, 'hello_app/group_confirm_delete.html', {'group': group})
```

**Ключовий патерн у `group_detail`:**

```
Один view — три дії через один POST:

action = request.POST.get('action')

'add'    → додати учасника за username
'remove' → видалити конкретного учасника (по user_pk)
'leave'  → поточний юзер покидає групу

Навіщо один view? Вся логіка групи в одному місці — легше читати і підтримувати.
```

---

## Крок 11 — Group Templates

**Місце:** `hello_app/templates/hello_app/`

### group_list.html — картки груп

```html
{% extends 'layouts/dashboard.html' %}
{% block topbar_title %}Мої групи{% endblock %}
{% block content %}

<div class="d-flex justify-content-between align-items-center mb-4">
  <h5 class="fw-semibold mb-0">Мої групи</h5>
  <a href="{% url 'hello_app:group_create' %}" class="btn btn-primary btn-sm">
    <i class="bi bi-person-plus me-1"></i>Нова група
  </a>
</div>

{% if groups %}
<div class="row row-cols-1 row-cols-md-3 g-3">
  {% for group in groups %}
  <div class="col">
    <div class="card h-100 shadow-sm">
      <div class="card-body">
        <h6 class="fw-semibold">{{ group.name }}</h6>
        <p class="text-muted small">{{ group.member_count }} учасників</p>
        {# member_count — annotate з get_user_groups selector #}
      </div>
      <div class="card-footer">
        <a href="{% url 'hello_app:group_detail' group.pk %}"
           class="btn btn-outline-primary btn-sm">Відкрити</a>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
  {# Немає груп — empty state #}
  {% include 'components/empty_state.html' with icon="bi-people" message="Груп ще немає" %}
{% endif %}

{% endblock %}
```

### group_detail.html — учасники і дії

```html
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}
{% block topbar_title %}Група: {{ group.name }}{% endblock %}
{% block content %}

<div class="row g-4">
  <!-- Список учасників -->
  <div class="col-md-6">
    <div class="card shadow-sm">
      <div class="card-header">
        <h6 class="mb-0">Учасники ({{ members.count }})</h6>
      </div>
      <ul class="list-group list-group-flush">
        {% for member in members %}
        <li class="list-group-item d-flex justify-content-between align-items-center">
          <span>
            {{ member.username }}
            {% if member == request.user %}
              <span class="badge bg-success ms-1">Ти</span>
            {% endif %}
          </span>
          {% if member != request.user %}
          <!-- Видалити учасника (action=remove) -->
          <form method="post">
            {% csrf_token %}
            <input type="hidden" name="action" value="remove">
            <input type="hidden" name="user_pk" value="{{ member.pk }}">
            <button type="submit" class="btn btn-outline-danger btn-sm">
              <i class="bi bi-x"></i>
            </button>
          </form>
          {% endif %}
        </li>
        {% endfor %}
      </ul>
    </div>
  </div>

  <!-- Дії: додати учасника, покинути, видалити -->
  <div class="col-md-6">
    <!-- Додати учасника (action=add) -->
    <div class="card shadow-sm mb-3">
      <div class="card-header"><h6 class="mb-0">Додати учасника</h6></div>
      <div class="card-body">
        {% if error %}<div class="alert alert-danger small">{{ error }}</div>{% endif %}
        <form method="post">
          {% csrf_token %}
          <input type="hidden" name="action" value="add">
          {% crispy add_form %}
        </form>
      </div>
    </div>

    <!-- Небезпечна зона: покинути або видалити -->
    <div class="card border-danger shadow-sm">
      <div class="card-body">
        <h6 class="text-danger mb-3">Небезпечна зона</h6>
        <!-- Покинути групу (action=leave) -->
        <form method="post" class="d-inline">
          {% csrf_token %}
          <input type="hidden" name="action" value="leave">
          <button type="submit" class="btn btn-outline-danger btn-sm me-2"
                  onclick="return confirm('Покинути групу?')">
            Покинути групу
          </button>
        </form>
        <!-- Видалити групу (окремий URL) -->
        <a href="{% url 'hello_app:group_delete' group.pk %}"
           class="btn btn-danger btn-sm">
          Видалити групу
        </a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

### group_confirm_delete.html

```html
{% extends 'layouts/dashboard.html' %}
{% block content %}
<div class="card border-danger shadow-sm" style="max-width: 480px;">
  <div class="card-header bg-danger text-white">
    <h6 class="mb-0">Видалення групи «{{ group.name }}»</h6>
  </div>
  <div class="card-body">
    <div class="alert alert-warning">
      <strong>Увага!</strong> Після видалення:
      <ul class="mb-0 mt-2">
        <li>Група та список учасників видаляться назавжди.</li>
        <li>Нотатки і списки покупок <strong>НЕ видаляються</strong> —
            вони стають особистими (group = NULL через <code>SET_NULL</code>).</li>
      </ul>
    </div>
    <form method="post">
      {% csrf_token %}
      <button type="submit" class="btn btn-danger me-2">Так, видалити</button>
      <a href="{% url 'hello_app:group_detail' group.pk %}"
         class="btn btn-outline-secondary">Скасувати</a>
    </form>
  </div>
</div>
{% endblock %}
```

---

## Структура файлів

```
crispy_notes_project/
│
├── requirements.txt               ← Django>=5.2, crispy-forms, crispy-bootstrap5
│
├── hello_project/
│   ├── settings.py                ← ★ LOGIN_URL, EMAIL_BACKEND, security block
│   └── urls.py                    ← include('django.contrib.auth.urls') + hello_app
│
├── hello_app/
│   ├── models.py                  ← Note.group FK, ShoppingList.group FK  ★ НОВЕ
│   ├── forms.py                   ← GroupCreateForm, GroupAddMemberForm    ★ НОВЕ
│   ├── services.py                ← create_group, add_user_to_group,       ★ НОВЕ
│   │                                 remove_user_from_group, delete_group
│   ├── selectors.py               ← get_user_notes (Q filter), get_user_groups ★ НОВЕ
│   ├── views.py                   ← group_list, group_create,              ★ НОВЕ
│   │                                 group_detail, group_delete
│   ├── urls.py                    ← /groups/ URL patterns                  ★ НОВЕ
│   ├── context_processors.py      ← sidebar_context (без змін)
│   ├── admin.py                   ← реєстрація всіх моделей
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   ├── 0002_shoppinglist_shared_with_todolist_shared_with.py  ← M2M
│   │   └── 0003_note_group_shoppinglist_group.py                  ★ НОВЕ
│   └── templates/hello_app/
│       ├── note_list.html         ← без змін
│       ├── note_form.html         ← + group поле у формі   ★ НОВЕ
│       ├── group_list.html        ←                         ★ НОВЕ
│       ├── group_form.html        ← {% crispy form %}        ★ НОВЕ
│       ├── group_detail.html      ← учасники, action=add/remove/leave ★ НОВЕ
│       └── group_confirm_delete.html ← SET_NULL пояснення   ★ НОВЕ
│
└── templates/                     ← глобальні шаблони
    ├── base.html                      ← Bootstrap CDN (без змін)
    ├── layouts/
    │   └── dashboard.html             ← + "Групи" у sidebar, "Змінити пароль" dropdown ★
    ├── registration/
    │   ├── login.html                 ← + "Забули пароль?" посилання  ★ ОНОВЛЕНО
    │   ├── register.html              ← реєстрація (без змін)
    │   ├── password_reset_form.html   ← email форма             ★ НОВЕ
    │   ├── password_reset_done.html   ← "перевір пошту"         ★ НОВЕ
    │   ├── password_reset_confirm.html← нова форма пароля       ★ НОВЕ
    │   ├── password_reset_complete.html← успіх                  ★ НОВЕ
    │   ├── password_reset_email.html  ← текст листа             ★ НОВЕ
    │   ├── password_change_form.html  ← зміна пароля            ★ НОВЕ
    │   └── password_change_done.html  ← успіх                   ★ НОВЕ
    └── components/
        ├── empty_state.html       ← без змін
        ├── pagination.html        ← без змін
        └── confirm_modal.html     ← без змін
```

---

## Підсумок: що і де вчити

| Концепція | Де дивитись у коді |
|-----------|-------------------|
| **AuthN vs AuthZ** | `views.py` — `@login_required` + `get_object_or_404(Note, pk=pk, user=request.user)` |
| **Session flow** | `settings.py` — `SESSION_COOKIE_*` + `django.contrib.sessions` |
| **Login/Logout** | `templates/registration/login.html` + `urls.py` auth.urls include |
| **Password Reset** | `templates/registration/password_reset_*.html` (5 файлів) |
| **Password Change** | `templates/registration/password_change_*.html` + `dashboard.html` dropdown |
| **IDOR захист** | `views.py` — всі `get_object_or_404` з `user=request.user` |
| **Group model** | `models.py` — `Note.group FK(Group, SET_NULL)` |
| **Q-filter** | `selectors.py` — `get_user_notes` + `Q(user=user) | Q(group__in=user_groups)` |
| **Group CRUD** | `services.py` — `create_group`, `add_user_to_group`, `delete_group` |
| **Group views** | `views.py` — `group_list`, `group_create`, `group_detail`, `group_delete` |
| **3-action POST** | `views.py group_detail` — один view обробляє 'add'/'remove'/'leave' |
| **SET_NULL pattern** | `models.py` + `group_confirm_delete.html` — пояснення behavior |
| **Security settings** | `settings.py` — блок Web Security (HTTPONLY, SAMESITE, X_FRAME_OPTIONS) |
| **EMAIL_BACKEND** | `settings.py` — `console.EmailBackend` для dev |

---

## Документація уроку

| Сторінка Django-книги | Тема |
|------|------|
| [Автентифікація vs Авторизація — Основи](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/auth_basics_full/) | authenticate(), @login_required, middleware — детально |
| [Сесії, Login/Logout та Власність даних](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/sessions_flow_full/) | cookies, sessions, login/logout, password reset |
| [Дозволи та Групи](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/permissions_full/) | IDOR, object-level permissions, Q-filter для груп |
| [Основи безпеки вебзастосунків](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/security_foundations_full/) | CIA Triad, Trust Boundary, хешування паролів, CSRF |
| [Типові помилки безпеки](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/security_misconceptions_full/) | 6 типових помилок безпеки |
| [Django Admin — Адміністрування](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_full/) | is_staff, is_superuser, ModelAdmin |
| [Архітектура безпеки Django](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/django_security_architecture_full/) | middleware pipeline, ORM, CSRF/XSS |
| [OWASP Top 10](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/owasp_top_10_full/) | 10 вразливостей та Django захист |
| [Zero Trust Architecture](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/zero_trust_full/) | Zero Trust архітектура з Django кодом |
| [SIEM — системи управління подіями безпеки](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/siem_full/) | логування, rsyslog, ELK Stack |
| [Частина VII. Authentication і Security](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/) | навігація по всіх сторінках розділу |
