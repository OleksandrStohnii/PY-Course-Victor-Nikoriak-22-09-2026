# Крок 2. Вхід і JWT: хто надіслав запит

> Частина [`notes_auth`](../README.md). [← Крок 1](../step_01_users/README.md) · [Карта кроків](../README.md) · [Крок 3 →](../step_03_owner/README.md)

**Що нового порівняно з [кроком 1](../step_01_users/README.md):**

- `POST /token` — **вхід**. Ім'я й пароль приходять **формою**, у відповідь сервер видає **токен** (JWT).
- Залежність `get_current_user` читає токен із заголовка `Authorization: Bearer <токен>` і повертає користувача.
- `GET /users/me` повертає того, кому належить токен.
- Нотатки тепер доступні лише з токеном, без нього — `401`.

**Що не змінилось:** `routers/notes.py`. Нотатки поки **спільні** для всіх, хто увійшов: сервер уже знає, хто ти, але ще не знає, чия нотатка. Це крок 3.

## Проблема: пароль у кожному запиті?

Сервер уміє перевірити пароль. Але HTTP **не пам'ятає** попередніх запитів. Можна надсилати ім'я й пароль у кожному запиті, проте тоді пароль літає мережею сотні разів, лежить у пам'яті клієнта і кожен запит платить 40 мс за Argon2.

> **🔮 Подумай.** Як у кінотеатрі: квиток купують один раз на касі, а потім лише показують його контролеру. Що в нашому API буде «касою», що «квитком», і як контролер відрізнить справжній квиток від намальованого?
>
> <details><summary>Відповідь</summary>
>
> **Каса** — це `POST /token`: тут один раз перевіряють пароль. **Квиток** — токен, який клієнт далі надсилає в кожному запиті замість пароля. Справжній квиток від підробки відрізняє **підпис**: сервер підписує токен своїм секретним ключем. Хто ключа не має, не може зробити квиток з іншим ім'ям, тому що підпис не зійдеться.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/security.py` | `create_access_token` / `read_token` (PyJWT), `SECRET_KEY`, `ACCESS_TOKEN_MINUTES`, `DUMMY_HASH` |
| `notes_app/routers/auth.py` | **новий**: `POST /token` |
| `notes_app/dependencies.py` | `oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")`, `get_current_user`, `CurrentUser` |
| `notes_app/routers/users.py` | `GET /users/me` |
| `notes_app/schemas.py` | `Token` — відповідь входу |
| `notes_app/main.py` | роутер нотаток: `dependencies=[Depends(get_current_user), Depends(limit_writes)]`; `include_router(auth.router)` |
| `tests/conftest.py`, `tests/test_main.py` | `login(client, "olena")`; 9 тестів про вхід і токени |
| `requirements.txt` | + `pyjwt`, `python-multipart` (форма) |

## Запуск

З папки `step_02_token`:

```bash
pip install -r requirements.txt
```

```bash
alembic upgrade head
```

```bash
fastapi dev
```

У production ключ підпису — лише зі змінної середовища:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

```bash
SECRET_KEY=<те, що надрукувала попередня команда> fastapi run
```

## 1. Каса: `POST /token`

```python
# routers/auth.py
@router.post("/token", summary="Увійти: отримати токен",
             responses={401: {"description": "Невірне ім'я або пароль"}})
def login(form: Annotated[OAuth2PasswordRequestForm, Depends()], users: UserStorageDep) -> Token:
    log_step("ендпоінт login", username=form.username)
    row = users.get_by_username(form.username)
    # Немає користувача — все одно рахуємо хеш (DUMMY_HASH), щоб час відповіді не видав, що імені немає
    password_ok = verify_password(form.password, row.password_hash if row else DUMMY_HASH)
    if row is None or not password_ok:
        raise HTTPException(status_code=401, detail="Невірне ім'я або пароль",
                            headers={"WWW-Authenticate": "Bearer"})
    return Token(access_token=create_access_token(row.username))
```

Три речі, які легко пропустити:

1. **Форма, а не JSON.** `OAuth2PasswordRequestForm` читає `username=…&password=…`. Так велить стандарт OAuth2, і саме так надсилає кнопка **Authorize** у `/docs`. У `requests` це `data={...}`, а не `json={...}`.
2. **Однакова відповідь** для «немає такого імені» і «не той пароль». Інакше за текстом помилки можна з'ясувати, які імена є в базі.
3. **`DUMMY_HASH`**: якщо імені немає, пароль усе одно хешується. Інакше «немає імені» відповідало б за 3 мс, а «не той пароль» — за 45 мс, і різницю видно просто з часу відповіді.

## 2. Квиток: JWT

```python
# security.py
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-only-not-for-production-change-me")   # ≥ 32 байти для HS256
ALGORITHM = "HS256"
ACCESS_TOKEN_MINUTES = int(os.environ.get("ACCESS_TOKEN_MINUTES", "30"))


def create_access_token(username: str) -> str:
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_MINUTES)
    return jwt.encode({"sub": username, "exp": expire}, SECRET_KEY, algorithm=ALGORITHM)


def read_token(token: str) -> str | None:
    """Ім'я з токена, якщо підпис правильний і час не вийшов; інакше None."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])   # перевіряє і підпис, і exp
    except jwt.InvalidTokenError:
        return None
    return payload.get("sub")
```

Справжній токен (одним рядком, тут розбитий на три частини):

```text
eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9          header:    {"alg":"HS256","typ":"JWT"}
.eyJzdWIiOiJvbGVuYSIsImV4cCI6MTc5NzU5Mjk3OX0   payload:   {"sub":"olena","exp":1797592979}
.xIKx5epEmWSXCep4a_elJZ7vFgI69vqfn3DixsSekfo   signature: підпис header і payload ключем SECRET_KEY
```

**Payload не зашифрований**, лише закодований base64url. Прочитати його може будь-хто (спробуй на [jwt.io](https://jwt.io/introduction)), тому в токен **не кладуть** нічого секретного. Захищений він від **зміни**: Тарас бере токен Олени, міняє `"sub":"olena"` на `"taras"` і лишає Оленин підпис. Справжній результат:

```text
HTTP/1.1 401 Unauthorized
{"detail":"Потрібен дійсний токен: POST /token"}
```

## 3. Контролер: `get_current_user`

```python
# dependencies.py
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], users: UserStorageDep) -> User:
    """Користувач з токена. Підпис не той, час вийшов, користувача вже немає → 401."""
    username = read_token(token)
    row = users.get_by_username(username) if username else None
    if row is None:
        raise HTTPException(
            status_code=401,
            detail="Потрібен дійсний токен: POST /token",
            headers={"WWW-Authenticate": "Bearer"},          # стандарт: каже клієнту, ЯК увійти
        )
    log_step("залежність get_current_user", username=row.username)
    return User.model_validate(row)


CurrentUser = Annotated[User, Depends(get_current_user)]
```

```python
# main.py — для ВСІХ ендпоінтів нотаток, роутер не змінюється
app.include_router(
    notes.router,
    dependencies=[Depends(get_current_user), Depends(limit_writes)],     # спершу «хто ти», потім ліміт
    ...
)
```

```mermaid
flowchart LR
    req["GET /notes<br>Authorization: Bearer eyJ..."] --> bearer{"OAuth2PasswordBearer:<br>є заголовок?"}
    bearer -->|ні| e1["401 Not authenticated"]
    bearer -->|так| read{"read_token:<br>підпис і exp у порядку?"}
    read -->|ні| e2["401 Потрібен дійсний токен"]
    read -->|так| user{"користувач є в users?"}
    user -->|ні| e2
    user -->|так| ok["ендпоінт отримує User"]
    class req step;
    class bearer,read,user decision;
    class ok success;
    class e1,e2 error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

## 4. Результат

Без токена `401` відповідає сам `OAuth2PasswordBearer`, і наш код не викликається:

```text
HTTP/1.1 401 Unauthorized
www-authenticate: Bearer
{"detail":"Not authenticated"}
```

```text
──► GET /notes
  middleware add_request_id: ДО — номер запиту b081e0cf
  middleware add_process_time: ДО — запускаємо секундомір
  middleware add_process_time: ПІСЛЯ — 45.2 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 401 GET /notes · 45.8 мс   ← FastAPI відповів сам, наш код не викликався
```

Вхід JSON-ом замість форми — `422`, полів `username` і `password` у формі немає:

```bash
curl -X POST localhost:8000/token -H 'Content-Type: application/json' -d '{"username":"olena","password":"Sup3r-secret!"}'
```

```text
{"detail":[{"type":"missing","loc":["body","username"],"msg":"Field required","input":null},{"type":"missing","loc":["body","password"],"msg":"Field required","input":null}]}
```

Вхід формою (`-d` у `curl` — це саме форма):

```bash
curl -X POST localhost:8000/token -d username=olena -d 'password=Sup3r-secret!'
```

```text
{"access_token":"eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJvbGVuYSIsImV4cCI6MTc5NzU5Mjk3OX0.xIKx5epEmWSXCep4a_elJZ7vFgI69vqfn3DixsSekfo","token_type":"bearer"}
```

Не той пароль і неіснуюче ім'я дають однакову відповідь і однаковий час (`DUMMY_HASH`):

```text
olena  (не той пароль) → 401 {"detail":"Невірне ім'я або пароль"}   0.045 с
nobody (немає імені)   → 401 {"detail":"Невірне ім'я або пароль"}   0.044 с
```

З токеном (`$T` — значення `access_token`):

```bash
curl -H "Authorization: Bearer $T" localhost:8000/users/me
```

```text
{"id":1,"username":"olena"}
```

Консоль для `GET /users/me`: спершу залежність `get_current_user`, потім ендпоінт.

```text
──► GET /users/me
  middleware add_request_id: ДО — номер запиту 8eb2756d
  middleware add_process_time: ДО — запускаємо секундомір
    залежність get_session: відкрили сесію
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.username = ?   параметри: ('olena',)
    залежність get_current_user(username='olena')
    ендпоінт read_me(user=User(id=1, username='olena'))
  middleware add_process_time: ПІСЛЯ — 12.2 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 200 GET /users/me · 12.5 мс
```

У журналі пароль форми теж прихований: `──► POST /token   тіло: username=olena&password=***`.

## Що спробувати

1. Відкрий `/docs`, натисни **Authorize**, введи `olena` / `Sup3r-secret!`. Тепер `GET /notes` у Swagger працює з токеном. Подивись у DevTools (F12 → Network), який заголовок додається до запиту.
2. Скопіюй payload токена (друга частина між крапками) і розкодуй: `echo <payload> | base64 -d`. Що там видно? (Якщо `base64` скаржиться, допиши в кінець `=` або `==`.)
3. `ACCESS_TOKEN_MINUTES=1 fastapi run` — увійди, зачекай хвилину, спробуй `GET /users/me`.
4. Запусти сервер з `SECRET_KEY=short-key`. Що пише PyJWT у консоль під час входу?
5. Перезапусти сервер з іншим `SECRET_KEY`. Чи працюють старі токени? Чому?

## Django-проєкт уроку ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| бібліотека | `djangorestframework-simplejwt` (`hello_app/auth_api.py`) | PyJWT + 30 рядків у `security.py` |
| вхід | `POST /api/token/`, **JSON** `{"username", "password"}` | `POST /token`, **форма** `username=…&password=…` |
| що видають | `{"refresh": …, "access": …}` — два токени | `{"access_token": …, "token_type": "bearer"}` — один |
| час життя access | 5 хв (`SIMPLE_JWT` у `settings.py`) | 30 хв (`ACCESS_TOKEN_MINUTES`) |
| що в payload | `{"token_type":"access","exp":…,"iat":…,"jti":"6ace…","user_id":"1"}` | `{"sub":"olena","exp":…}` |
| хто перевіряє | `JWTAuthentication` у `DEFAULT_AUTHENTICATION_CLASSES` | залежність `get_current_user` |
| «лише з входом» | `DEFAULT_PERMISSION_CLASSES = [IsAuthenticated]` | `include_router(..., dependencies=[Depends(get_current_user)])` |
| без токена | `401`, `WWW-Authenticate: Bearer realm="api"` | `401`, `WWW-Authenticate: Bearer` |
| не той пароль | `401 {"detail":"No active account found with the given credentials"}` — те саме для неіснуючого імені | `401 {"detail":"Невірне ім'я або пароль"}` — те саме для неіснуючого імені |
| браузер | ще й сесія (cookie + CSRF) — `SessionAuthentication` | лише токен |

Справжні відповіді Django-проєкту уроку (запущений локально):

```text
GET /api/notes/ без токена → 401  WWW-Authenticate: Bearer realm="api"
                                  {"detail":"Реквізити перевірки достовірності не надані."}
POST /api/token/ (не той пароль) → 401 {"detail":"No active account found with the given credentials"}
```

> **Поглиблення: refresh-токен.** Django-проєкт видає **два** токени. Короткий `access` (5 хв) іде в кожен запит; якщо його вкрадуть, він швидко «згорить». Довгий `refresh` (1 день) потрібен лише для `POST /api/token/refresh/`, щоб отримати новий `access` без пароля. Тут для простоти лише `access` на 30 хвилин. Щоб додати refresh у FastAPI, потрібні другий токен з полем `"type": "refresh"` і довшим `exp` та ендпоінт `POST /token/refresh`, який приймає лише такі токени. А щоб уміти «відкликати» токени, ще й список виданих `jti` у Redis або базі.

## Документація простими словами

- FastAPI: [Безпека — перші кроки (`OAuth2PasswordBearer`)](https://fastapi.tiangolo.com/tutorial/security/first-steps/#fastapis-oauth2passwordbearer), [поточний користувач](https://fastapi.tiangolo.com/uk/tutorial/security/get-current-user/), [форма `username` / `password`](https://fastapi.tiangolo.com/tutorial/security/simple-oauth2/#get-the-username-and-password), [OAuth2 з JWT](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#handle-jwt-tokens).
- PyJWT: [поле `exp` і прострочені токени](https://pyjwt.readthedocs.io/en/stable/usage.html#expiration-time-claim-exp). JWT простими словами: [jwt.io](https://jwt.io/introduction).
- HTTP: [`401`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/401), [`WWW-Authenticate`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/WWW-Authenticate), [Bearer-токени, RFC 6750](https://www.rfc-editor.org/rfc/rfc6750#section-3).
- Django: [simplejwt — налаштування](https://django-rest-framework-simplejwt.readthedocs.io/en/latest/settings.html), [DRF: 401 чи 403](https://www.django-rest-framework.org/api-guide/authentication/#unauthorized-and-forbidden-responses).
- OWASP: [однакові повідомлення про помилку входу](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#authentication-and-error-messages).

## Тести

```bash
pytest -q
```

9 тестів:

- нотатки без токена дають `401` з `WWW-Authenticate: Bearer`;
- вхід, `/users/me` і CRUD працюють з токеном;
- не той пароль і неіснуюче ім'я дають однакові `401`;
- вхід JSON-ом дає `422`;
- змінений payload з чужим підписом дає `401`;
- прострочений токен, токен з чужим ключем і `abc` дають `401`;
- після реєстрації можна увійти;
- пароль форми прихований у журналі;
- кнопка Authorize є в `/docs` (`tokenUrl == "token"`).

## У книзі

[15. Хто ти: паролі й токени](https://nikoriakviktor.github.io/news_hub/notes_tutorial/15_auth/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 3: свої нотатки](../step_03_owner/README.md). Сервер знає, хто ти, але Тарас усе ще бачить, змінює й видаляє нотатки Олени.
