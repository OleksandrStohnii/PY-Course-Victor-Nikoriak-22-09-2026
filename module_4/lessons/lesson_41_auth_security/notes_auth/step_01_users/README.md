# Крок 1. Користувачі й паролі: зберігаємо не пароль, а хеш

> Частина [`notes_auth`](../README.md). [Карта кроків](../README.md) · [Крок 2 →](../step_02_token/README.md)

**Що нового порівняно з [`step_04_rate_limit` уроку 40](../../../lesson_40_middleware_redis/notes_middleware/step_04_rate_limit/README.md):** таблиця `users` і реєстрація `POST /users`. Пароль одразу перетворюється на **хеш Argon2**: у базі лежить лише хеш, а у відповіді немає ні пароля, ні хешу. Журнал запитів у консолі показує пароль як `***`.

**Що не змінилось:** `routers/notes.py`, `cache.py`, `middleware.py`. Нотатки поки що спільні для всіх: вхід з'явиться в кроці 2, власник нотатки — у кроці 3.

## Проблема: хто це?

Тарас хоче, щоб його нотатки бачив лише він. Для цього сервер має знати, **хто** надсилає запит, а значить, потрібні користувачі з паролями. Найпростіше рішення — колонка `password` у таблиці.

> **🔮 Подумай.** Базу вкрали: файл `notes.db` опинився в інтернеті. Що втратить Олена, якщо в таблиці лежить сам пароль? А якщо там лише «відбиток» пароля, з якого пароль назад не отримати?
>
> <details><summary>Відповідь</summary>
>
> Із самим паролем зловмисник одразу входить як Олена — і не лише сюди: люди часто мають той самий пароль на пошті й у банку. З «відбитка» (**хешу**) пароль назад не обчислити. Можна лише перебирати варіанти, і хороший хеш робить кожну спробу навмисно повільною та дорогою. Тому сервер ніколи не зберігає пароль, лише хеш.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/security.py` | **новий**: `hash_password` / `verify_password` через `pwdlib` (Argon2) |
| `migrations/versions/0003_create_users_table.py` | **нова** міграція: таблиця `users`, користувачі `olena` і `taras` з паролем `Sup3r-secret!` |
| `notes_app/tables.py` | `UserRow`: `id`, `username` (UNIQUE), `password_hash` |
| `notes_app/schemas.py` | `UserCreate` (вхід, з паролем) і `User` (вихід, **без** пароля й хешу) |
| `notes_app/storage.py` | `UserStorage`: `get_by_username`, `create` |
| `notes_app/dependencies.py` | `UserStorageDep` |
| `notes_app/routers/users.py` | **новий**: `POST /users` |
| `notes_app/main.py` | `include_router(users.router, dependencies=[Depends(limit_writes)])` |
| `notes_app/request_log.py` | значення полів з `password` у назві → `***` |
| `requirements.txt` | + `pwdlib[argon2]` |

## Запуск

З папки `step_01_users`:

```bash
pip install -r requirements.txt
```

```bash
alembic upgrade head
```

```bash
fastapi dev
```

`alembic upgrade head` дійде до нової міграції `0003`:

```text
INFO  [alembic.runtime.migration] Running upgrade 0002 -> 0003, create users table
```

## 1. Хеш замість пароля

```python
# security.py
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()       # Argon2id з рекомендованими налаштуваннями


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)
```

Хеш — це рядок, у якому є все для перевірки. Ось справжня таблиця `users` після міграції та реєстрації `marta`:

```text
(1, 'olena', '$argon2id$v=19$m=65536,t=3,p=4$XZhrumBLFrzplXp32BfPhQ$Llc5TkJYqb59Dcqcua0ZtwXaMtM6S93UNY2LvuysD5o')
(2, 'taras', '$argon2id$v=19$m=65536,t=3,p=4$6Fd3XNX+MFZVDCrmK9/Icg$+A2mDyDdT/BfrLVJp5s0zpWCkUBuLpcPu7ps7qsfQj8')
(3, 'marta', '$argon2id$v=19$m=65536,t=3,p=4$j/Edatg5zimueW/l4ZJYfg$vL3i/NJ/sl6fwxjc+eg3p87jSyQAg5kabFz7rsv/198')
```

| Частина | Що означає |
|---|---|
| `argon2id` | алгоритм |
| `v=19` | версія алгоритму |
| `m=65536,t=3,p=4` | налаштування «дороговизни»: 64 МБ пам'яті, 3 проходи, 4 потоки |
| `XZhrumBLFrzplXp32BfPhQ` | **сіль** — випадкова для кожного пароля |
| `Llc5TkJ…` | сам хеш |

Олена й Тарас мають **однаковий** пароль `Sup3r-secret!`, але хеші різні: у кожного своя сіль. Без солі однакові паролі давали б однакові хеші, і зловмисник побачив би це одразу.

Як перевіряють пароль при вході: беруть сіль і налаштування з рядка, хешують введений пароль так само і порівнюють результат. `verify_password("Sup3r-secret!", хеш_олени)` → `True`, `verify_password("sup3r-secret!", …)` → `False`.

> **Поглиблення: чому Argon2, а не просто SHA-256.** SHA-256 швидкий: відеокарта рахує мільярди хешів за секунду, тож короткий пароль підбирається за хвилини. Argon2 навмисно повільний і «їсть» пам'ять. Хеш пароля в цьому проєкті займає приблизно 40 мс, і для перебору це в мільйони разів дорожче. Офіційний туторіал FastAPI радить саме `pwdlib` з `PasswordHash.recommended()`.

## 2. Реєстрація: що приходить і що йде назад

```python
# schemas.py
class UserCreate(BaseModel):
    """Вхід для POST /users: реєстрація."""
    username: str = Field(min_length=3, max_length=50, pattern=r"^[a-z0-9_]+$", ...)
    password: str = Field(min_length=8, max_length=128, ...)


class User(BaseModel):
    """Вихід: користувач, як його бачить клієнт. Пароля і хешу тут немає — їх не віддаємо НІКОЛИ."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
```

```python
# routers/users.py
@router.post("", status_code=201, summary="Зареєструватися",
             responses={409: {"description": "Це ім'я вже зайняте"}})
def register(data: UserCreate, users: UserStorageDep) -> User:
    log_step("ендпоінт register", username=data.username)          # пароль у журнал не пишемо
    if users.get_by_username(data.username) is not None:
        raise HTTPException(status_code=409, detail=f"Ім'я {data.username} вже зайняте")
    return users.create(data)
```

Дві моделі з тієї ж причини, що `NoteCreate` і `Note` з уроку 38: **що приходить** і **що йде назад** — різні речі. `-> User` гарантує, що хеш не потрапить у JSON, навіть якщо `UserStorage.create` колись поверне більше полів.

## 3. Результат

```bash
curl -i -X POST localhost:8000/users -H 'Content-Type: application/json' -d '{"username":"marta","password":"Sup3r-secret!"}'
```

```text
HTTP/1.1 201 Created
{"id":3,"username":"marta"}
```

Те саме ім'я вдруге — `409`:

```text
{"detail":"Ім'я marta вже зайняте"}
```

Кирилиця в імені й короткий пароль — `422`, обидві помилки одразу:

```text
{"detail":[{"type":"string_pattern_mismatch","loc":["body","username"],"msg":"String should match pattern '^[a-z0-9_]+$'","input":"Марта",...},
           {"type":"string_too_short","loc":["body","password"],"msg":"String should have at least 8 characters","input":"short",...}]}
```

Консоль сервера для першого запиту (справжній запуск):

```text
──► POST /users   тіло: {"username": "marta", "password": "***"}
  middleware add_request_id: ДО — номер запиту af43e1a5
  middleware add_process_time: ДО — запускаємо секундомір
    Redis  INCR rate:write:127.0.0.1 → 1   TTL 60 с   (ліміт 5)
    залежність get_session: відкрили сесію
    ендпоінт register(username='marta')
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.username = ?   параметри: ('marta',)
    SQL  INSERT INTO users (username, password_hash) VALUES (?, ?)   параметри: ('marta', '$argon2id$v=19$m=65536,t=3,p=4$j/Edatg5zimueW/l4ZJYfg$vL3i/NJ/sl6fwxjc+eg3p87jSyQAg5kabFz7rsv/198')
    SQL  COMMIT
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.id = ?   параметри: (3,)
  middleware add_process_time: ПІСЛЯ — 84.4 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 201 POST /users · 85.0 мс
```

Що тут видно:

- **`"password": "***"`** — `request_log.py` ховає паролі. Без цього кожен пароль лежав би у файлах журналу відкритим текстом, а журнали читає більше людей, ніж базу.
- У `INSERT` іде **хеш**, а не пароль.
- **85 мс** на реєстрацію — це Argon2 працює повільно навмисно. `409` без хешування займає 2.9 мс.
- `Redis INCR rate:write` — реєстрація теж рахується в ліміт змін з уроку 40. Лічильник росте навіть для `422`: залежність `limit_writes` спрацьовує раніше, ніж FastAPI повідомляє про помилки в тілі.

```python
# request_log.py
_SECRET = re.compile(r"(password=)[^&]*")        # тіло форми: username=olena&password=...


def _hide_secrets(data: object) -> object:
    """Паролі в журнал НЕ потрапляють: значення полів з «password» у назві → "***"."""
    if isinstance(data, dict):
        return {key: "***" if "password" in str(key) else _hide_secrets(value) for key, value in data.items()}
    return data
```

## Що спробувати

1. Зареєструй двох користувачів з однаковим паролем і порівняй їхні хеші в таблиці `users` (`sqlite3 notes.db "SELECT * FROM users"`).
2. Відкрий `/docs`: у `POST /users` схема відповіді `User` — без поля `password`.
3. У Python: `from notes_app.security import hash_password, verify_password` — захешуй пароль двічі, перевір обидва хеші через `verify_password`.
4. Прибери `_hide_secrets` з `_short_body` і зареєструйся ще раз. Що тепер у консолі? (Поверни назад!)
5. Подумай: у `SQL INSERT` видно хеш. Це не пароль, але чи варто його показувати в журналі production-сервера?

## Django-проєкт уроку ↔ FastAPI

Поруч у цьому уроці — [`crispy_notes_project`](../../crispy_notes_project/README.md): ті самі ідеї в Django.

| Що | Django ([`crispy_notes_project`](../../crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| модель користувача | `django.contrib.auth.models.User`, таблиця `auth_user` — уже є | `UserRow` у `tables.py` + міграція `0003` — пишемо самі |
| хеш пароля | `make_password` / `user.set_password`, формат `pbkdf2_sha256$1000000$<сіль>$<хеш>` | `pwdlib`, формат `$argon2id$v=19$m=65536,t=3,p=4$<сіль>$<хеш>` |
| перевірка | `check_password(пароль, хеш)` | `verify_password(пароль, хеш)` |
| реєстрація | `UserCreationForm` / `User.objects.create_user(...)` (`hello_app/views.py`, функція `register`, сторінка `/register/`) | `POST /users`, модель `UserCreate` |
| правила пароля | `AUTH_PASSWORD_VALIDATORS` у `hello_project/settings.py` | `Field(min_length=8)` у `UserCreate` |
| пароль не віддаємо | серіалізатори з явним списком полів | вихідна модель `User` |

Справжній хеш Django 5.2 для того самого пароля (`make_password("Sup3r-secret!")`):

```text
pbkdf2_sha256$1000000$KRxShz2X4vv6ZknkcjGkU4$7Z9++gM6LGzeLBCZXO7BMGe+BOByVPEidqX9IaUgJLc=
```

Будова та сама: алгоритм, налаштування (1 000 000 ітерацій), сіль, хеш. Django теж уміє Argon2: досить поставити `argon2-cffi` і додати `Argon2PasswordHasher` першим у `PASSWORD_HASHERS` ([Using Argon2 with Django](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/#using-argon2-with-django)).

## Документація простими словами

- FastAPI: [Безпека: вступ](https://fastapi.tiangolo.com/uk/tutorial/security/), [хеш паролів з `pwdlib`](https://fastapi.tiangolo.com/tutorial/security/oauth2-jwt/#hash-and-verify-the-passwords).
- [`pwdlib`](https://frankie567.github.io/pwdlib/) — бібліотека хешування, яку радить FastAPI.
- Django: [як Django зберігає паролі](https://docs.djangoproject.com/en/5.2/topics/auth/passwords/#how-django-stores-passwords), [створення користувачів](https://docs.djangoproject.com/en/5.2/topics/auth/default/#creating-users).
- OWASP: [Password Storage Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) (Argon2id — перший вибір), [що не можна писати в журнали](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html#data-to-exclude).
- Alembic: [batch-міграції для SQLite](https://alembic.sqlalchemy.org/en/latest/batch.html).

## Тести

```bash
pytest -q
```

18 тестів: 14 з уроку 40 (CRUD, middleware, кеш, rate limit) і 4 нові. Реєстрація повертає `{"id": 3, "username": "marta"}` без пароля. Зайняте ім'я дає `409`, короткий пароль і кирилиця в імені — `422`. У таблиці лежить лише `$argon2id$…`, а в Олени й Тараса хеші різні. Пароль у журналі замінено на `***` і для JSON, і для форми.

## У книзі

[15. Хто ти: паролі й токени](https://nikoriakviktor.github.io/news_hub/notes_tutorial/15_auth/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 2: вхід і JWT](../step_02_token/README.md). Користувачі є, але сервер усе ще не знає, **хто** надіслав запит. Потрібен вхід, який видає токен.
