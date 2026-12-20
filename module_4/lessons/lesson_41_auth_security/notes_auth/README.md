# notes_auth — хто ти і що тобі можна: паролі, JWT, свої нотатки

Продовження [`notes_middleware`](../../lesson_40_middleware_redis/notes_middleware/README.md). Там API нотаток отримав middleware, кеш у Redis і rate limit. Але будь-хто міг читати, змінювати й видаляти **будь-яку** нотатку. Тут API дізнається, **хто** надсилає запит (паролі й токени), і дає кожному лише **його** нотатки.

**Головне правило папки:** `routers/notes.py` у всіх чотирьох кроках той самий, що в уроках 38–40, без жодної зміни. Вхід підключається залежністю в `main.py`, правило «лише свої» живе в сховищі.

**Поруч — Django:** [`crispy_notes_project`](../crispy_notes_project/README.md), головний проєкт уроку, де те саме робить Django з DRF і simplejwt. У Django багато чого вже є готовим. Тут ти **будуєш те саме руками**, щоб побачити, що всередині.

Цей файл — **карта**: обираєш крок і переходиш у його README.

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — той самий шлях як історія: розділи [15. Хто ти: паролі й токени](https://nikoriakviktor.github.io/news_hub/notes_tutorial/15_auth/) і [16. Свої нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/16_owner/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Ланцюжок залежностей](#ланцюжок-залежностей)
- [Підготовка](#підготовка)
- [Клієнт з Python: ноутбук `requests`](#клієнт-з-python-ноутбук-requests)
- [Django ↔ FastAPI: автентифікація](#django--fastapi-автентифікація)
- [Типові помилки](#типові-помилки)
- [Далі](#далі)

## Карта кроків

| Крок | Папка | Тема | Що нового | Аналогія в Django |
|---|---|---|---|---|
| 1 | [`step_01_users/`](step_01_users/README.md) | Користувачі й паролі | таблиця `users`, хеш Argon2 (`pwdlib`), `POST /users`, пароль у журналі → `***` | `auth.User`, `make_password`, `UserCreationForm` |
| 2 | [`step_02_token/`](step_02_token/README.md) | Вхід і JWT | `POST /token` (форма), PyJWT, `OAuth2PasswordBearer`, `get_current_user`, `401` + `WWW-Authenticate` | simplejwt, `JWTAuthentication`, `IsAuthenticated` |
| 3 | [`step_03_owner/`](step_03_owner/README.md) | Свої нотатки | `notes.owner_id`, сховище з `WHERE owner_id`, чуже → `404`, користувач у ключі кешу | `Note.user`, `selectors.get_user_notes`, `_get_note` |
| 4 | [`step_04_login_limit/`](step_04_login_limit/README.md) | Ліміт входу | 5 спроб на хвилину на `POST /token` → `429` + `Retry-After` | `ScopedRateThrottle`, `"login": "5/min"` |

```text
урок 40, крок 4         крок 1                крок 2                 крок 3                    крок 4
rate limit на зміни →   хто є: users,     →   вхід: POST /token  →   свої нотатки:         →   5 спроб входу
нотатки спільні         хеш пароля            JWT, 401 без токена    чужа → 404                на хвилину → 429
```

```text
notes_auth/
├── README.md               ← ти тут: карта
├── requests_auth.ipynb     клієнт: requests до FastAPI і Django поруч — вхід, токен, 401/404/429
├── step_01_users/          + security.py (хеш), UserRow, POST /users, міграція 0003
├── step_02_token/          + JWT, routers/auth.py (POST /token), get_current_user, GET /users/me
├── step_03_owner/          + notes.owner_id (міграція 0004), NoteStorage(owner_id), кеш на користувача
└── step_04_login_limit/    + limit_login на POST /token
```

## Що міняється від кроку до кроку

| Файл | Урок 40, крок 4 | Крок 1 | Крок 2 | Крок 3 | Крок 4 |
|---|---|---|---|---|---|
| `routers/notes.py` | ендпоінти | = | = | = | = |
| `security.py` | — | `hash_password`, `verify_password` | + `create_access_token`, `read_token`, `DUMMY_HASH` | = | = |
| `tables.py` | `NoteRow` | + `UserRow` | = | + `NoteRow.owner_id` | = |
| `storage.py` | `NoteStorage(session)` | + `UserStorage` | = | `NoteStorage(session, owner_id)` | = |
| `cache.py` | ключ `notes:list:…` | = | = | ключ `notes:<owner_id>:list:…` | = |
| `dependencies.py` | сесія, Redis, сховище | + `UserStorageDep` | + `oauth2_scheme`, `get_current_user`, `CurrentUser` | `get_cached_storage` залежить від `CurrentUser` | = |
| `routers/users.py` | — | `POST /users` | + `GET /users/me` | = | = |
| `routers/auth.py` | — | — | `POST /token` | = | = |
| `rate_limit.py` | `RateLimiter`, `limit_writes` | = | = | = | + `limit_login` |
| `main.py` | `dependencies=[limit_writes]` | + роутер `users` | + `get_current_user` на нотатки, роутер `auth` | = | + `limit_login` на `auth` |
| `request_log.py` | журнал запитів | паролі → `***` | = | = | = |
| міграції | `0001`, `0002` | + `0003` users | = | + `0004` owner_id | = |
| тести | 14 | 18 | 9 | 13 | 15 |

`=` — без змін. З кроку 2 тести переписано під вхід: кожен тест спершу отримує токен (`login(client, "olena")`), тож старі тести уроку 40 у кроках 2–4 замінено новими.

## Ланцюжок залежностей

Запит `GET /notes/1` з кроку 3 проходить чотири залежності. Кожна отримує результат попередньої, і FastAPI сам будує цей ланцюжок з підписів функцій:

```mermaid
flowchart LR
    hdr["Authorization:<br>Bearer eyJ..."] --> tok["oauth2_scheme<br>токен з заголовка"]
    tok --> cu["get_current_user<br>User(id=2, taras)"]
    cu --> st["get_cached_storage<br>CachedNoteStorage(owner_id=2)"]
    st --> nf["get_note_or_404<br>WHERE id=1 AND owner_id=2"]
    nf --> ep["ендпоінт get_note"]
    tok -. "немає заголовка" .-> e401a["401 Not authenticated"]
    cu -. "підпис / exp / користувач" .-> e401b["401 Потрібен дійсний токен"]
    nf -. "чужа або немає" .-> e404["404 Нотатку 1 не знайдено"]
    class hdr,tok,st step;
    class cu decision;
    class nf warning;
    class ep success;
    class e401a,e401b,e404 error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

Справжня консоль кроку 3 для цього запиту: залежності друкуються в тому самому порядку.

```text
──► GET /notes/1
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.username = ?   параметри: ('taras',)
    залежність get_current_user(username='taras')
    залежність get_note_or_404(note_id=1)
    SQL  SELECT notes.id, notes.title, notes.done, notes.content, notes.owner_id FROM notes WHERE notes.id = ? AND notes.owner_id = ?   параметри: (1, 2)
◄── 404 GET /notes/1 · 5.4 мс
```

`get_current_user` у запиті викликається **один раз**, хоча його потребують і `include_router(dependencies=[...])`, і `get_cached_storage`. FastAPI кешує результат залежності в межах одного запиту.

## Підготовка

Середовище — те саме, що для `notes_middleware` ([Підготовка](../../lesson_40_middleware_redis/notes_middleware/README.md#підготовка)). Нові бібліотеки (`pwdlib[argon2]`, `pyjwt`, `python-multipart`) — у `requirements.txt` кроків:

```bash
pip install -r step_04_login_limit/requirements.txt
```

Кожен крок запускається з **його** папки, спершу міграції:

```bash
cd step_01_users
```

```bash
alembic upgrade head
```

```bash
fastapi dev
```

Користувачі після міграцій: `olena` і `taras`, обидва з паролем `Sup3r-secret!`. З кроку 3 у Олени нотатки 1–3, у Тараса — нотатка 4.

**Ключ підпису.** Без змінної `SECRET_KEY` сервер бере навчальний ключ з коду. Для production — лише змінна середовища:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Redis.** Як і в уроці 40: без `REDIS_URL` працює `fakeredis` у пам'яті процесу. Справжній Redis — [Підготовка уроку 40](../../lesson_40_middleware_redis/notes_middleware/README.md#підготовка).

**Django для порівняння** — з папки [`crispy_notes_project`](../crispy_notes_project/README.md): `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py runserver`.

## Клієнт з Python: ноутбук `requests`

[`requests_auth.ipynb`](requests_auth.ipynb) — запити з Python до кроку 4 і до Django-проєкту уроку одночасно:

- вхід: форма для FastAPI, JSON для Django;
- заголовок `Authorization: Bearer`;
- `401` без токена;
- чужа нотатка → `404`;
- payload токена;
- цикл входів до `429`.

## Django ↔ FastAPI: автентифікація

| Що | Django + DRF ([`crispy_notes_project`](../crispy_notes_project/README.md)) | FastAPI (`notes_auth`) |
|---|---|---|
| користувачі | вбудований `django.contrib.auth`: модель `User`, таблиця `auth_user`, адмінка, `createsuperuser` | **будуєш сам**: `UserRow`, міграція `0003`, `UserStorage`, `POST /users` |
| хеш пароля | `pbkdf2_sha256` (1 000 000 ітерацій), список `PASSWORD_HASHERS`, Argon2 — за бажанням | Argon2id через `pwdlib` (`PasswordHash.recommended()`) |
| правила пароля | `AUTH_PASSWORD_VALIDATORS`: схожість з ім'ям, популярні паролі, лише цифри | `Field(min_length=8)` у `UserCreate` — решту пишеш сам |
| браузер | **сесія**: cookie `sessionid`, стан на сервері, `request.user` від `AuthenticationMiddleware` | сесій немає; сторінок теж — це API |
| API | **JWT** через simplejwt: `POST /api/token/` (JSON) | **JWT** через PyJWT: `POST /token` (форма OAuth2) |
| токени | `access` (5 хв) + `refresh` (1 день, ротація) | лише `access` (30 хв); refresh — у «Поглибленні» [кроку 2](step_02_token/README.md#django-проєкт-уроку--fastapi) |
| хто користувач | `JWTAuthentication` першим у `DEFAULT_AUTHENTICATION_CLASSES` → `request.user` | залежність `get_current_user` → параметр `user: CurrentUser` |
| «лише з входом» | `DEFAULT_PERMISSION_CLASSES = [IsAuthenticated]` | `include_router(..., dependencies=[Depends(get_current_user)])` |
| без входу | `401` + `WWW-Authenticate: Bearer realm="api"` | `401` + `WWW-Authenticate: Bearer` |
| чуже | `_get_note`: не бачиш — `404`; `_get_own_note`: бачиш (група), але не автор — `403` | не бачиш — `404`; груп немає, тож `403` не потрібен |
| перебір паролів | `ScopedRateThrottle`, `"login": "5/min"`, лічильник у кеші Django | `limit_login`: `RateLimiter` на Redis, 5 за 60 с |
| CSRF | `CsrfViewMiddleware` захищає форми й сесію; запити з JWT у заголовку його не потребують | не потрібен: токен у заголовку, браузер сам його не додає |
| Swagger | drf-spectacular: кнопка Authorize, вставляєш токен | `OAuth2PasswordBearer(tokenUrl="token")`: Authorize питає ім'я й пароль і сам отримує токен |
| скидання пароля | вбудовані сторінки `/accounts/password_reset/`, лист | немає — окрема задача (лист, одноразовий токен) |

**Правило 403 чи 404** однакове в обох проєктах. Якщо користувач **не повинен знати**, що об'єкт існує, відповідь `404`. Якщо він **бачить** об'єкт, але не має права на дію, відповідь `403`.

**Коротко:** Django — це «батарейки в комплекті»: користувачі, хеші, сесії, CSRF, скидання пароля, адмінка вже є, і ти їх налаштовуєш. У FastAPI нічого з цього немає. Зате кожна деталь видна, і її можна пояснити одним файлом: хеш — `security.py`, токен — 20 рядків, «хто ти» — одна залежність. Зрозумівши FastAPI-версію, легше читати й налаштовувати Django-версію.

## Типові помилки

| Що бачиш | Причина | Як виправити |
|---|---|---|
| у журналі `"password": "Sup3r-secret!"` | тіло запиту пишуть у журнал як є | ховати поля з `password` (`request_log._hide_secrets`, `_SECRET` для форми) |
| Тарас створює нотатку «від імені» Олени | `owner_id` береться з тіла запиту | власник — лише з токена: `NoteStorage(owner_id=user.id)`, у `NoteCreate` поля немає |
| Тарас бачить список Олени | ключ кешу без користувача: `notes:list:…` | `notes:<owner_id>:list:…`, а версія — своя для кожного |
| «Користувача не існує» і «Невірний пароль» — різні відповіді | можна дізнатися, які імена є в базі | одна відповідь `401 Невірне ім'я або пароль` і `DUMMY_HASH`, щоб час відповіді теж був однаковий |
| `InsecureKeyLengthWarning: The HMAC key is 9 bytes long…` | ключ HS256 коротший за 32 байти | `secrets.token_hex(32)` у змінну `SECRET_KEY` |
| `SECRET_KEY` у git | ключ у коді або в закоміченому `.env` | змінна середовища; `.env` — у `.gitignore`, у git лише `.env.example` з порожніми значеннями |
| вхід з `requests` дає `422` | `json={...}` замість форми | `requests.post(url, data={"username": …, "password": …})` |
| `403` на чужу нотатку | перевірка «чи моя» **після** пошуку за id | шукати одразу з `owner_id` — `404` |
| сервер не стартує: `RuntimeError: Form data requires "python-multipart" to be installed.` | не встановлено `python-multipart`, а `POST /token` читає форму | `pip install -r requirements.txt` |

## Далі

- [Урок 42: `notes_testing`](../../lesson_42_api_testing/notes_testing/README.md) — той самий API, але тепер про **тести**: шари unit та integration, `dependency_overrides` замість входу в кожному тесті, покриття 100 %, справжній Redis і GitHub Actions.
- [Книга `news_hub`, частина VIII: безпека](https://nikoriakviktor.github.io/news_hub/08_security/) — **додатково**, складніше: ті самі ідеї в новинному агрегаторі — ролі, refresh-токени, async.
- Що лишилось поза кроками: refresh-токени, ролі (`admin` / звичайний користувач), HTTPS (без нього токен читається в мережі), CORS з `allow_credentials` для фронтенду.
