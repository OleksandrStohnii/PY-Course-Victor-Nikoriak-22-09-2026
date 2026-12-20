# Крок 4. Ліміт спроб входу: пароль не перебрати

> Частина [`notes_auth`](../README.md). [← Крок 3](../step_03_owner/README.md) · [Карта кроків](../README.md)

**Що нового порівняно з [кроком 3](../step_03_owner/README.md):** `POST /token` приймає не більше **5 спроб за 60 секунд** з однієї адреси. Шоста отримує `429` і заголовок `Retry-After`. Це лічильник `RateLimiter` з [уроку 40](../../../lesson_40_middleware_redis/notes_middleware/step_04_rate_limit/README.md), лише з іншим префіксом і нижчим лімітом.

**Що не змінилось:** `routers/auth.py` і `routers/notes.py` — без змін. Ліміт підключено залежністю в `main.py`.

## Проблема: перебір паролів

Пароль Олени захищений хешем, а хеш — Argon2. Але ніщо не заважає скрипту стукати в `POST /token` знову і знову: `123456`, `password`, `qwerty`… Кожна спроба займає 45 мс, тож це понад 1000 паролів за хвилину з одного комп'ютера. Словники найпопулярніших паролів знаходять чимало справжніх акаунтів. Це [OWASP A07: Identification and Authentication Failures](https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/).

> **🔮 Подумай.** Ліміт можна рахувати **за адресою** клієнта, а можна **за іменем**, яке намагаються вгадати. Що з цього робить зловмисник з тисячею адрес (ботнет)? А що робить зловмисник, який знає, що 5 невдалих спроб для імені `olena` блокують її вхід?
>
> <details><summary>Відповідь</summary>
>
> Ліміт **за адресою** ботнет обходить: тисяча адрес — це тисяча вікон по 5 спроб. Ліміт **за іменем** ботнет не обійде, але ним можна зловживати: п'ять «неправильних» спроб щохвилини, і справжня Олена не може увійти. Це DoS одного користувача. Тому в реальних системах ліміти поєднують: за адресою, за іменем, плюс CAPTCHA або другий фактор після кількох невдач. Тут для навчання лише ліміт за адресою, як і в Django-проєкті уроку (`ScopedRateThrottle` теж рахує за IP).
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/rate_limit.py` | + `LOGIN_LIMIT`, `LOGIN_WINDOW` зі змінних середовища, залежність `limit_login` |
| `notes_app/main.py` | `include_router(auth.router, dependencies=[Depends(limit_login)], responses={429: ...})` |
| `tests/test_main.py` | + 2 тести: шоста спроба → `429`; ліміт входу окремий від ліміту змін |

## Запуск

З папки `step_04_login_limit`:

```bash
alembic upgrade head
```

```bash
fastapi dev
```

Інші числа для експериментів:

```bash
LOGIN_LIMIT=3 LOGIN_WINDOW=20 fastapi dev
```

## 1. Та сама залежність, інший префікс

```python
# rate_limit.py
LOGIN_LIMIT = int(os.environ.get("LOGIN_LIMIT", "5"))
LOGIN_WINDOW = int(os.environ.get("LOGIN_WINDOW", "60"))


def limit_login(request: Request, redis: RedisDep) -> None:
    """Залежність POST /token: понад LOGIN_LIMIT спроб за LOGIN_WINDOW с з однієї адреси → 429."""
    limiter = RateLimiter(redis, limit=LOGIN_LIMIT, window=LOGIN_WINDOW)
    client = request.client.host if request.client else "unknown"
    allowed, _, ttl = limiter.hit(client, "login")
    if not allowed:
        log_step(f"залежність limit_login: спроби входу для {client} вичерпано → 429")
        raise HTTPException(
            status_code=429,
            detail=f"Забагато спроб входу: не більше {limiter.limit} за {limiter.window} с. Спробуй через {ttl} с.",
            headers={"Retry-After": str(ttl)},
        )
```

```python
# main.py
app.include_router(
    auth.router,
    dependencies=[Depends(limit_login)],                    # кожна спроба входу рахується
    responses={429: {"description": "Забагато спроб входу: зачекай Retry-After секунд"}},
)
```

`RateLimiter.hit` — той самий фіксований інтервал з уроку 40: `INCR` + `EXPIRE NX` + `TTL` в одному `MULTI/EXEC`. Ключі різні, тому ліміти не заважають один одному:

| Ліміт | Ключ у Redis | Скільки |
|---|---|---|
| зміни (`POST/PATCH/DELETE /notes`, `POST /users`) | `rate:write:<адреса>` | 5 за 60 с |
| входи (`POST /token`) | `rate:login:<адреса>` | 5 за 60 с |

> **🔮 Подумай.** Ліміт рахує **кожну** спробу входу, навіть вдалу. Чому б не рахувати лише невдалі?
>
> <details><summary>Відповідь</summary>
>
> Щоб рахувати лише невдалі, лічильник треба збільшувати **після** перевірки пароля, тобто вже після 45 мс роботи Argon2. Тоді тисяча паралельних запитів пройде перевірку раніше, ніж лічильник дійде до 5, і сервер витратить процесор на кожен. Лічильник **до** перевірки дешевий (1–2 мс) і відсікає зайве одразу. Нормальна людина не входить 5 разів за хвилину, тож рахувати все — чесний компроміс. Так само робить `ScopedRateThrottle` у Django: він спрацьовує до view.
> </details>

## 2. Результат

Шість спроб з неправильним паролем:

```bash
curl -i -X POST localhost:8000/token -d username=olena -d 'password=guess-1'
```

```text
спроба 1: HTTP/1.1 401 Unauthorized   {"detail":"Невірне ім'я або пароль"}
спроба 2: HTTP/1.1 401 Unauthorized   {"detail":"Невірне ім'я або пароль"}
спроба 3: HTTP/1.1 401 Unauthorized   {"detail":"Невірне ім'я або пароль"}
спроба 4: HTTP/1.1 401 Unauthorized   {"detail":"Невірне ім'я або пароль"}
спроба 5: HTTP/1.1 401 Unauthorized   {"detail":"Невірне ім'я або пароль"}
спроба 6: HTTP/1.1 429 Too Many Requests   retry-after: 60
          {"detail":"Забагато спроб входу: не більше 5 за 60 с. Спробуй через 60 с."}
```

Сьома спроба вже з **правильним** паролем теж отримує `429`: у вікні спроб більше немає.

```text
HTTP/1.1 429 Too Many Requests
retry-after: 60
{"detail":"Забагато спроб входу: не більше 5 за 60 с. Спробуй через 60 с."}
```

Консоль для п'ятої і шостої спроби:

```text
──► POST /token   тіло: username=olena&password=***
  middleware add_request_id: ДО — номер запиту 04b9a972
  middleware add_process_time: ДО — запускаємо секундомір
    Redis  INCR rate:login:127.0.0.1 → 5   TTL 60 с   (ліміт 5)
    залежність get_session: відкрили сесію
    ендпоінт login(username='olena')
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.username = ?   параметри: ('olena',)
    залежність get_session: закриваємо сесію
  middleware add_process_time: ПІСЛЯ — 45.9 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 401 POST /token · 46.2 мс

──► POST /token   тіло: username=olena&password=***
  middleware add_request_id: ДО — номер запиту 0a533eb4
  middleware add_process_time: ДО — запускаємо секундомір
    Redis  INCR rate:login:127.0.0.1 → 6   TTL 60 с   (ліміт 5)
    залежність limit_login: спроби входу для 127.0.0.1 вичерпано → 429
  middleware add_process_time: ПІСЛЯ — 1.4 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 429 POST /token · 1.8 мс
```

Порівняй час: `401` займає **46 мс**, бо працює Argon2, а `429` — **1.8 мс**, бо до бази й хешу запит навіть не дійшов. Пароль у журналі прихований в обох випадках.

У `/docs` для `POST /token` тепер чотири відповіді: `200`, `401`, `422`, `429`.

## Що спробувати

1. Вичерпай ліміт входу, потім створи нотатку (з токеном, отриманим раніше). Чи заблокований `POST /notes`? Чому?
2. Запусти сервер з `LOGIN_LIMIT=3 LOGIN_WINDOW=20`, вичерпай ліміт і дочекайся `Retry-After`. Що відповідає сервер після паузи?
3. Подивись у Redis (`redis-cli`, якщо задано `REDIS_URL`): `GET rate:login:127.0.0.1` і `TTL rate:login:127.0.0.1`.
4. Подумай, як змінити `limit_login`, щоб рахувати ще й за іменем (`form.username`). Що для цього треба прочитати в залежності?
5. Сервер за nginx: усі запити приходять з адреси `127.0.0.1` проксі. Що станеться з лімітом? (Підказка: заголовок `X-Forwarded-For` і `uvicorn --proxy-headers`.)

## Django-проєкт уроку ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| де ліміт | `hello_app/auth_api.py`: `ThrottledTokenObtainPairView`, `throttle_classes = [ScopedRateThrottle]`, `throttle_scope = "login"` | `rate_limit.py`: залежність `limit_login` |
| скільки | `settings.py`: `DEFAULT_THROTTLE_RATES = {"login": "5/min", ...}` | `LOGIN_LIMIT=5`, `LOGIN_WINDOW=60` |
| де лічильник | кеш Django (`CACHES`), за замовчуванням — у пам'яті процесу | Redis: `rate:login:<адреса>` |
| алгоритм | ковзне вікно: список часів запитів у кеші | фіксоване вікно: `INCR` + `EXPIRE NX` |
| відповідь | `429` + `Retry-After` | `429` + `Retry-After` |
| підключення | атрибут класу view | `dependencies=[Depends(limit_login)]` у `include_router` |

Справжній запуск Django-проєкту уроку: Олена й Тарас уже входили, тож ліміт вичерпався раніше.

```text
POST /api/token/ → 401 Unauthorized
POST /api/token/ → 429 Too Many Requests   Retry-After: 60
POST /api/token/ → 429 Too Many Requests   Retry-After: 60
{"detail":"Запит було проігноровано. Expected available in 59 seconds."}
```

Ідея та сама: ліміт стоїть **перед** перевіркою пароля, і `429` з `Retry-After` каже клієнту, скільки чекати.

## Документація простими словами

- DRF: [`ScopedRateThrottle`](https://www.django-rest-framework.org/api-guide/throttling/#scopedratethrottle).
- OWASP: [A07 Identification and Authentication Failures](https://owasp.org/Top10/A07_2021-Identification_and_Authentication_Failures/), [Authentication Cheat Sheet: повідомлення про помилки входу](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html#authentication-and-error-messages).
- Ліміт змін і `RateLimiter`: [урок 40, крок 4](../../../lesson_40_middleware_redis/notes_middleware/step_04_rate_limit/README.md).
- FastAPI: [залежності на рівні роутера](https://fastapi.tiangolo.com/uk/tutorial/bigger-applications/).

## Тести

```bash
pytest -q
```

15 тестів: 13 з кроку 3 і 2 нові. Шість невдалих входів дають `[401, 401, 401, 401, 401, 429]`, а `Retry-After` присутній. Сьома спроба з правильним паролем — теж `429`. Вичерпаний ліміт входу не заважає створювати нотатки, бо ключі різні.

## У книзі

[16. Свої нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/16_owner/) — кроки 3 і 4 як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Урок 42: `notes_testing`](../../../lesson_42_api_testing/notes_testing/README.md). Тести цього кроку — один файл, і кожен тест входить через `POST /token`. Далі ті самі тести стають шарами, отримують підміну залежностей, покриття і CI.

Що лишилось поза кроками уроку 41 (refresh-токени, ролі, HTTPS) — у [карті `notes_auth`](../README.md#далі).
