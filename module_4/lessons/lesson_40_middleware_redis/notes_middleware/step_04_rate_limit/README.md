# Крок 4. Rate limit: не більше 5 змін за хвилину

> Частина [`notes_middleware`](../README.md). [← Крок 3](../step_03_redis_cache/README.md) · [Карта кроків](../README.md) · [Далі: `news_hub` →](../../news_hub/README.md)

**Що нового порівняно з [кроком 3](../step_03_redis_cache/README.md):** обмеження частоти (**rate limit**). З однієї адреси — не більше `RATE_LIMIT` змін (`POST`, `PATCH`, `DELETE`) за `RATE_WINDOW` секунд (за замовчуванням 5 за 60). Далі — `429 Too Many Requests` і заголовок `Retry-After`: через скільки секунд можна знову. Лічильник — у тому самому Redis.

**Що не змінилось:** `routers/notes.py`, `storage.py`, `cache.py`, `middleware.py`. Rate limit — **залежність**, підключена в `main.py` до всього роутера.

## Проблема: клієнт, який не зупиняється

У Тарасовому застосунку баг: кнопка «Зберегти» в циклі надсилає `POST /notes` сотню разів за секунду. База забита копіями, кеш скидається щоразу — і всі інші користувачі отримують повільні відповіді.

> **🔮 Подумай.** Як сервер може відрізнити «нормального» клієнта від того, що зациклився, якщо обидва надсилають правильні запити?
>
> <details><summary>Відповідь</summary>
>
> Лише за **частотою**: рахувати, скільки запитів прийшло від одного клієнта за останній проміжок часу, і понад межу — відмовляти. Лічильник має бути спільним для всіх процесів сервера (їх може бути кілька) і сам «обнулятись» з часом — саме для цього Redis з `INCR` і TTL.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/rate_limit.py` | **новий**: `RateLimiter` (лічильник у Redis), залежність `limit_writes` |
| `notes_app/main.py` | `include_router(..., dependencies=[Depends(limit_writes)], responses={429: ...})` |
| `tests/test_main.py` | + 4 тести rate limit |

## Запуск

З папки `step_04_rate_limit`:

```bash
alembic upgrade head
```

```bash
fastapi dev
```

Інший ліміт — змінними оточення:

```bash
RATE_LIMIT=3 RATE_WINDOW=30 fastapi dev
```

## 1. Алгоритм: фіксоване вікно

```text
rate:write:127.0.0.1  → 1, 2, 3 …   живе 60 с; ключ зник — нове вікно, лічба з нуля
```

```python
# rate_limit.py
def hit(self, client: str, action: str) -> tuple[bool, int, int]:
    key = f"rate:{action}:{client}"
    with self.redis.pipeline(transaction=True) as pipe:        # MULTI … EXEC
        pipe.incr(key)                                          # +1; ключа не було — стане 1
        pipe.expire(key, self.window, nx=True)                  # TTL лише новому ключу
        pipe.ttl(key)                                           # скільки секунд до нового вікна
        count, _, ttl = pipe.execute()
    return count <= self.limit, count, ttl
```

| Команда | Навіщо |
|---|---|
| `INCR key` | порахувати цей запит |
| `EXPIRE key 60 NX` | поставити «таймер» вікна, **лише якщо його ще немає** (`NX`). Без `NX` кожен запит відсував би кінець вікна — і клієнт, що надсилає раз на 50 секунд, після ліміту не розблокувався б ніколи |
| `TTL key` | значення для `Retry-After` |
| `pipeline(transaction=True)` | три команди однією транзакцією `MULTI … EXEC`: або всі, або жодна |

**Чому транзакція.** Якби `INCR` і `EXPIRE` йшли окремо, а сервер упав між ними, ключ лишився б **без TTL** — і цей клієнт був би заблокований назавжди. Тест `test_window_key_always_has_ttl` перевіряє, що TTL є завжди. (`EXPIRE ... NX` є в Redis з версії 7.0.)

> **🔮 Подумай.** Ліміт 5 за 60 с. Клієнт надіслав 5 змін на 59-й секунді вікна і ще 5 — на 1-й секунді наступного. Скільки змін пройшло за 2 секунди?
>
> <details><summary>Відповідь</summary>
>
> 10 — удвічі більше за ліміт. Це слабке місце фіксованого вікна: на межі вікон воно пропускає до 2× запитів. «Ковзне вікно» (рахувати запити за останні 60 с від **зараз**) цього не має — порівняння обох алгоритмів у книзі: [Rate limit у новинному агрегаторі](https://nikoriakviktor.github.io/news_hub/tutorials/04_middleware_redis/rate_limit/). Для захисту від зацикленої кнопки фіксованого вікна досить.
> </details>

## 2. Залежність для всього роутера

```python
# rate_limit.py
def limit_writes(request: Request, response: Response, redis: RedisDep) -> None:
    if request.method == "GET":
        return                                                   # читати можна скільки завгодно
    limiter = RateLimiter(redis)
    client = request.client.host if request.client else "unknown"
    allowed, count, ttl = limiter.hit(client, "write")
    if not allowed:
        raise HTTPException(
            status_code=429,
            detail=f"Забагато змін: не більше {limiter.limit} за {limiter.window} с. Спробуй через {ttl} с.",
            headers={"Retry-After": str(ttl), "X-RateLimit-Limit": str(limiter.limit), "X-RateLimit-Remaining": "0"},
        )
    response.headers["X-RateLimit-Limit"] = str(limiter.limit)
    response.headers["X-RateLimit-Remaining"] = str(max(limiter.limit - count, 0))
```

```python
# main.py
app.include_router(
    notes.router,
    dependencies=[Depends(limit_writes)],
    responses={429: {"description": "Забагато змін: зачекай стільки секунд, скільки в заголовку Retry-After"}},
)
```

| Що | Навіщо |
|---|---|
| `dependencies=[Depends(limit_writes)]` у `include_router` | залежність виконується перед **кожним** ендпоінтом роутера; значення не потрібне — лише перевірка. Сам `routers/notes.py` не змінився |
| `response: Response` у залежності | «чернетка» відповіді: заголовки, дописані тут, FastAPI перенесе у справжню відповідь ендпоінта |
| `HTTPException(..., headers=...)` | `429` з потрібними заголовками; ендпоінт не викликається |
| `responses={429: ...}` | `429` з'являється в `/docs` біля кожного ендпоінта `/notes` |

## 3. Чому залежність, а не middleware

Rate limit **можна** зробити middleware (так зроблено в `news_hub`). Тут обрали залежність:

| | Middleware | Залежність (цей крок) |
|---|---|---|
| для яких адрес | для **всіх**, зокрема `/docs`, `/health`; фільтр по шляху — руками | лише для ендпоінтів роутера `/notes` |
| інші залежності | недоступні — `RedisDep` не отримаєш, Redis брати з `request.app.state` | `redis: RedisDep` — як скрізь |
| видно в `/docs` | ні | так: `responses={429: ...}` |
| синхронний Redis | middleware — `async`; синхронний `redis.incr` заблокував би **весь** сервер, потрібен `redis.asyncio` | `def`-залежність FastAPI запускає в окремому потоці — синхронний клієнт підходить |

Правило: **для всіх відповідей без винятку** (заголовки, журнал, CORS) — middleware. **Для конкретних ендпоінтів з доступом до інших залежностей** — залежність.

## 4. Результат: справжній Redis

Запуск з `REDIS_URL` (Redis 7 у Docker) і `RATE_LIMIT=3`:

```text
$ curl -i -X POST http://127.0.0.1:8000/notes -H 'Content-Type: application/json' -d '{"title": "№1"}'
HTTP/1.1 201 Created
x-ratelimit-limit: 3
x-ratelimit-remaining: 2
x-process-time: 30.5ms
x-request-id: 8f27ca18

{"id":4,"title":"№1","done":false,"content":""}

... №2 → x-ratelimit-remaining: 1, №3 → x-ratelimit-remaining: 0 ...

$ curl -i -X POST http://127.0.0.1:8000/notes -H 'Content-Type: application/json' -d '{"title": "№4"}'
HTTP/1.1 429 Too Many Requests
retry-after: 60
x-ratelimit-limit: 3
x-ratelimit-remaining: 0
content-length: 104
content-type: application/json
x-process-time: 1.0ms
x-request-id: 33745962

{"detail":"Забагато змін: не більше 3 за 60 с. Спробуй через 60 с."}

$ curl -s -o /dev/null -w "%{http_code}\n" http://127.0.0.1:8000/notes
200
$ docker exec notes-redis redis-cli GET rate:write:127.0.0.1
4
$ docker exec notes-redis redis-cli TTL rate:write:127.0.0.1
60
```

Консоль сервера для четвертого `POST`:

```text
──► POST /notes   тіло: {"title": "№4"}
  middleware add_request_id: ДО — номер запиту 33745962
  middleware add_process_time: ДО — запускаємо секундомір
    Redis  INCR rate:write:127.0.0.1 → 4   TTL 60 с   (ліміт 3)
    залежність limit_writes: ліміт для 127.0.0.1 вичерпано → 429
  middleware add_process_time: ПІСЛЯ — 1.0 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 429 POST /notes · 1.3 мс
```

Сесія бази не відкривалась, SQL немає, кеш не скинуто: запит зупинився на залежності. А middleware — відпрацювали: `429` теж має `x-request-id`.

## Що спробувати

1. `RATE_LIMIT=2 RATE_WINDOW=10` — надішли 3 `POST`, зачекай 10 с, надішли ще. Що в `Retry-After`?
2. `GET /notes` 20 разів поспіль — чи з'явиться `429`? Чому?
3. Прибери `nx=True` і надсилай `POST` раз на 5 секунд при `RATE_WINDOW=10`, `RATE_LIMIT=1`. Що відбувається з `TTL`?
4. Відкрий `/docs` — біля `POST /notes` є відповідь `429`.
5. Подумай: за nginx усі запити приходять з адреси `127.0.0.1` nginx. Що станеться з лімітом? (Підказка: заголовок `X-Forwarded-For`, урок про деплой.)

## Django ↔ FastAPI

| Що | Django / DRF | FastAPI (цей крок) |
|---|---|---|
| вбудований rate limit | у Django — немає | немає; пишемо `RateLimiter` на Redis |
| де перевіряють | DRF: **throttling** перед тілом view — `throttle_classes = [AnonRateThrottle]` | залежність `limit_writes` перед ендпоінтом |
| для всього API | `REST_FRAMEWORK = {"DEFAULT_THROTTLE_CLASSES": [...], "DEFAULT_THROTTLE_RATES": {"anon": "5/min"}}` | `include_router(..., dependencies=[...])` |
| де лічильник | кеш Django (`CACHES`) — той самий, що для кешу | Redis — той самий, що для кешу |
| відповідь | `429` і `Retry-After` | `429`, `Retry-After`, `X-RateLimit-*` |
| middleware? | ні — throttling у DRF не middleware | ні — свідомо залежність (див. таблицю вище) |

Тобто і DRF, і FastAPI вирішують однаково: обмеження частоти — справа **конкретних ендпоінтів**, не middleware.

## Документація простими словами

- FastAPI: [залежності для групи ендпоінтів у `include_router`](https://fastapi.tiangolo.com/tutorial/bigger-applications/#include-an-apirouter-with-a-custom-prefix-tags-responses-and-dependencies), [залежності в декораторі (без значення)](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-in-path-operation-decorators/), [`Response` як параметр — дописати заголовки](https://fastapi.tiangolo.com/advanced/response-headers/#use-a-response-parameter), [заголовки в `HTTPException`](https://fastapi.tiangolo.com/tutorial/handling-errors/#add-custom-headers), [додаткові відповіді в `/docs`](https://fastapi.tiangolo.com/advanced/additional-responses/).
- Redis: [`INCR` і шаблон «rate limiter»](https://redis.io/docs/latest/commands/incr/#pattern-rate-limiter), [`EXPIRE` (опція `NX`)](https://redis.io/docs/latest/commands/expire/), [транзакції `MULTI`/`EXEC`](https://redis.io/docs/latest/develop/interact/transactions/), [pipeline у `redis-py`](https://redis.readthedocs.io/en/stable/advanced_features.html#default-pipelines).
- HTTP: [`429 Too Many Requests`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status/429), [`Retry-After`](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Retry-After).
- DRF: [Throttling](https://www.django-rest-framework.org/api-guide/throttling/) — [налаштування для всього API](https://www.django-rest-framework.org/api-guide/throttling/#setting-the-throttling-policy).

## Тести

```bash
pytest -q
```

14 тестів: 10 з кроків 1–3 + шостий `POST` дає `429` з `Retry-After`, `GET` проходить, middleware працюють і для `429`; `X-RateLimit-Remaining` рахує вниз (4, 3) і немає в `GET`; ключ вікна завжди має TTL; `429` описаний у `/docs`.

## У книзі

[14. Rate limit](https://nikoriakviktor.github.io/news_hub/notes_tutorial/14_rate_limit/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

- [Урок 41: `notes_auth`](../../../lesson_41_auth_security/notes_auth/README.md) — **наступний крок**: хто надсилає запит (паролі, JWT), лише свої нотатки, і той самий `RateLimiter` на `POST /token` проти перебору паролів.
- [`django_compare/`](../django_compare/README.md) — ті самі middleware і кеш у Django, поруч.
- [`news_hub`](../../news_hub/README.md) — **додатково**: ті самі ідеї в новинному агрегаторі — rate limit як middleware на `redis.asyncio`, кеш стрічки, фонові задачі.
