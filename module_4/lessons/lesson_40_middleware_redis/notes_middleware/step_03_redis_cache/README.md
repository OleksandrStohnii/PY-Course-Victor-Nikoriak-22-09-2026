# Крок 3. Кеш у Redis: однаковий список удруге — без SQL

> Частина [`notes_middleware`](../README.md). [← Крок 2](../step_02_builtin/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_rate_limit/README.md)

**Що нового порівняно з [кроком 2](../step_02_builtin/README.md):** **Redis** — дуже швидке сховище «ключ → значення» в пам'яті. Список нотаток після першого запиту лежить у Redis 60 секунд; наступні такі самі запити віддаються звідти, без SQL. Будь-яка зміна нотаток (`POST`, `PATCH`, `DELETE`) скидає кеш.

**Що не змінилось:** `routers/notes.py`, `storage.py`, `middleware.py`. Кеш — **не** middleware (чому — нижче).

## Проблема: тисяча однакових запитів

Мобільний застосунок Тараса оновлює список нотаток при кожному відкритті екрана. Користувачів стало багато — і база щосекунди виконує той самий `SELECT ... LIMIT 10`, хоча нотатки змінюються кілька разів на день.

> **🔮 Подумай.** Що можна зробити, щоб не питати базу, якщо відповідь не змінилась? І яка тоді нова проблема з'являється?
>
> <details><summary>Відповідь</summary>
>
> Запам'ятати відповідь (закешувати) і віддавати збережену. Нова проблема — **застарілі дані**: нотатку змінили, а кеш віддає старий список. Тому до кешу завжди потрібна відповідь на питання «коли його забути».
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `notes_app/cache.py` | **новий**: `get_redis` (`scope="lifespan"`), `NoteCache`, `CachedNoteStorage` |
| `notes_app/dependencies.py` | `StorageDep` тепер дає `CachedNoteStorage` (залежність `get_cached_storage`) |
| `notes_app/main.py` | лише опис і команди запуску |
| `requirements.txt` | + `redis`, `fakeredis` |
| `tests/test_main.py` | + 3 тести кешу |

## Запуск

З папки `step_03_redis_cache`:

```bash
pip install -r requirements.txt
```

```bash
alembic upgrade head
```

**Варіант А — без Docker.** `REDIS_URL` не задано — Redis «у пам'яті процесу» (`fakeredis`): поводиться як Redis, але живе, доки живе сервер.

```bash
fastapi dev
```

**Варіант Б — справжній Redis у Docker:**

```bash
docker run -d --name notes-redis -p 6379:6379 redis:7-alpine
```

```bash
REDIS_URL=redis://localhost:6379/0 fastapi dev
```

PowerShell: `$env:REDIS_URL="redis://localhost:6379/0"`, потім `uvicorn ...`.

## 1. Redis за хвилину

Redis тримає дані в оперативній пам'яті: ключ — рядок, значення — рядок (є й списки, множини тощо). Команди, які тут потрібні:

| Команда | Що робить | Python (`redis-py`) |
|---|---|---|
| `SET key value EX 60` | записати; через 60 с ключ зникне сам | `redis.set(key, value, ex=60)` |
| `GET key` | прочитати; немає — `nil` | `redis.get(key)` → `None` |
| `INCR key` | +1 до числа; ключа не було — стане `1` | `redis.incr(key)` |
| `TTL key` | скільки секунд ключу лишилось жити | `redis.ttl(key)` |

Аналогія: Redis — дошка з магнітними стікерами біля дверей. Подивитись на дошку — мить; лізти в шафу (базу) — довше. Але стікер може бути вже неправдою — тому на ньому пишуть «до 18:00» (TTL).

## 2. Підключення: один клієнт на весь сервер

```python
# cache.py
def get_redis() -> Iterator[Redis]:
    url = os.environ.get("REDIS_URL")
    if url:
        client = Redis.from_url(url, decode_responses=True)    # decode_responses: str замість bytes
        client.ping()                                         # Redis не запущений → помилка одразу під час старту
    else:
        client = fakeredis.FakeRedis(server=fakeredis.FakeServer(), decode_responses=True)
    try:
        yield client
    finally:
        client.close()


RedisDep = Annotated[Redis, Depends(get_redis, scope="lifespan")]
```

Та сама схема, що з `get_engine` в уроці 39: дороге (підключення) — **один раз під час старту** (`scope="lifespan"`), закрити — під час зупинки.

## 3. Ключ, версія і «забути все»

```python
class NoteCache:
    VERSION_KEY = "notes:version"

    def key(self, **params) -> str:
        version = int(self.redis.get(self.VERSION_KEY) or 0)
        return f"notes:list:v{version}:" + urlencode(sorted(params.items()))

    def invalidate(self) -> None:
        self.redis.incr(self.VERSION_KEY)
```

Ключ складається з **версії** і **параметрів** запиту:

```text
notes:version                                        → 1
notes:list:v1:done=None&limit=10&search=&skip=0      → [{"id": 1, ...}, ...]   (живе 60 с)
notes:list:v1:done=None&limit=20&search=&skip=0      → інший список — інший ключ
```

`sorted(...)` — щоб `?limit=10&search=` і `?search=&limit=10` дали **той самий** ключ.

**Як забути все одразу.** Списків у кеші може бути багато (кожна комбінація `search`, `done`, `skip`, `limit`). Шукати й видаляти їх усі — довго. Замість цього `INCR notes:version`: номер версії — частина кожного ключа, тому старі ключі просто **більше ніхто не прочитає**, а Redis сам видалить їх через 60 секунд.

## 4. Де живе кеш: обгортка над сховищем

```python
class CachedNoteStorage(NoteStorage):
    def list(self, search="", done=None, skip=0, limit=10) -> list[Note]:
        key = self.cache.key(search=search, done=done, skip=skip, limit=limit)
        cached = self.cache.get(key)
        if cached is not None:
            return [Note(**note) for note in cached]              # без SQL
        notes = super().list(search=search, done=done, skip=skip, limit=limit)
        self.cache.set(key, [note.model_dump() for note in notes])
        return notes

    def create(self, data: NoteCreate) -> Note:
        note = super().create(data)          # спершу база (commit усередині)
        self.cache.invalidate()              # потім — скинути кеш
        return note
    # update і delete — так само
```

`CachedNoteStorage` — **нащадок** `NoteStorage`: ті самі методи, тому ендпоінти навіть не знають, що з'явився кеш. Змінився лише один рядок у `dependencies.py`:

```python
StorageDep = Annotated[NoteStorage, Depends(get_cached_storage)]   # було: Depends(get_storage)
```

> **🔮 Подумай.** Чому кеш не зробили middleware, як `X-Process-Time`? Middleware теж бачить кожен запит і кожну відповідь.
>
> <details><summary>Відповідь</summary>
>
> Middleware бачить лише **HTTP**: адресу, заголовки, байти відповіді. Він не знає, що `POST /notes` змінив **ті самі** дані, які показує `GET /notes?done=true`, і що `GET /health` кешувати не треба. Сховище знає обидва факти: що читаємо і коли змінюємо. Кеш кладуть туди, де відомо, коли він застаріє.
>
> У Django є кеш і як middleware (весь сайт) — див. таблицю нижче. Він кешує цілі сторінки на час і не знає, коли змінились дані.
> </details>

## 5. Результат: справжній Redis

Справжній запуск з `REDIS_URL` (Redis 7 у Docker). Двічі той самий список:

```text
$ curl -s -o /dev/null -D - http://127.0.0.1:8000/notes | grep x-process-time      # 1-й раз
x-process-time: 44.8ms
$ curl -s -o /dev/null -D - http://127.0.0.1:8000/notes | grep x-process-time      # 2-й раз
x-process-time: 1.6ms
```

Консоль сервера:

```text
──► GET /notes
  ...
    ендпоінт list_notes(page=Pagination(skip=0, limit=10), search='', done=None)
    Redis  GET notes:list:v0:done=None&limit=10&search=&skip=0 → немає (MISS)
    SQL  SELECT notes.id, notes.title, notes.done, notes.content FROM notes WHERE (notes.title LIKE '%' || ? || '%') ORDER BY notes.id LIMIT ? OFFSET ?   параметри: ('', 10, 0)
    Redis  SET notes:list:v0:done=None&limit=10&search=&skip=0 EX 60
  ...
◄── 200 GET /notes · 45.2 мс

──► GET /notes
  ...
    ендпоінт list_notes(page=Pagination(skip=0, limit=10), search='', done=None)
    Redis  GET notes:list:v0:done=None&limit=10&search=&skip=0 → є (HIT)
  ...
◄── 200 GET /notes · 1.9 мс
```

Другого разу рядка `SQL` немає. (Рядок «відкрили сесію» лишився: сесія ORM створюється, але до бази не звертається, доки немає запиту.)

## 6. Застарілий кеш — побач його сам

Додамо нотатку **повз API**, прямо в базу:

```text
$ sqlite3 notes.db "INSERT INTO notes (title, done, content) VALUES ('Повз API', 0, '')"
$ curl -s http://127.0.0.1:8000/notes
[{"id":1,"title":"Купити молоко",...},{"id":2,"title":"Вивчити FastAPI",...},{"id":3,"title":"Подзвонити мамі",...}]
```

Нотатки «Повз API» **немає** — віддали старий список з Redis. Що в Redis:

```text
$ docker exec notes-redis redis-cli KEYS "*"
notes:list:v0:done=None&limit=10&search=&skip=0
$ docker exec notes-redis redis-cli TTL "notes:list:v0:done=None&limit=10&search=&skip=0"
60
```

Тепер зміна **через API**:

```text
$ curl -s -X POST http://127.0.0.1:8000/notes -H "Content-Type: application/json" -d '{"title": "Через API"}'
{"id":5,"title":"Через API","done":false,"content":""}
$ curl -s http://127.0.0.1:8000/notes
[..., {"id":4,"title":"Повз API",...}, {"id":5,"title":"Через API",...}]
$ docker exec notes-redis redis-cli GET notes:version
1
$ docker exec notes-redis redis-cli KEYS "*"
notes:list:v1:done=None&limit=10&search=&skip=0
notes:version
notes:list:v0:done=None&limit=10&search=&skip=0
```

`POST` зробив `INCR notes:version → 1`, наступний `GET` шукав уже ключ `v1` — промах, SQL, свіжий список (обидві нові нотатки). Старий ключ `v0` ще лежить, але його ніхто не читає; через 60 секунд Redis його видалить.

**Висновок:** кеш правильний, доки **всі** зміни йдуть через код, який його скидає. Зміни повз API (адмінка іншого сервісу, ручний SQL) — і список буде застарілим до 60 секунд. Тому TTL потрібен завжди, навіть зі скиданням.

## Що спробувати

1. `curl` з `?limit=5` і `?limit=10` — скільки ключів `notes:list:...` стало в Redis?
2. `PATCH` нотатку і подивись `GET notes:version`.
3. Зупини Redis (`docker stop notes-redis`) і запусти сервер з `REDIS_URL` — що буде під час старту? (Підказка: `client.ping()`.)
4. Запусти без `REDIS_URL`, зроби `GET` двічі, перезапусти сервер, зроби `GET` знову — HIT чи MISS? Чому?
5. Зміни `CACHE_TTL` на 5 і повтори «Повз API»: через скільки секунд нотатка з'явиться в списку?

## Django ↔ FastAPI

| Що | Django | FastAPI (цей крок) |
|---|---|---|
| підключення до Redis | `settings.CACHES` з `BACKEND: django.core.cache.backends.redis.RedisCache` | `get_redis` з `scope="lifespan"`, `REDIS_URL` |
| без Redis | `LocMemCache` (пам'ять процесу) — за замовчуванням | `fakeredis` |
| прочитати / записати | `cache.get(key)` / `cache.set(key, value, timeout=60)` | `redis.get(key)` / `redis.set(key, value, ex=60)` |
| число +1 | `cache.incr(key)` — ключ мусить уже бути, інакше `ValueError` | `redis.incr(key)` — створить сам |
| значення | будь-який Python-об'єкт (Django сам серіалізує, pickle) | рядок; JSON робимо самі (`json.dumps`) |
| ключ у Redis | з префіксом версії: `:1:notes:version` (перевірено в `django_compare`) | як написали: `notes:version` |
| версії «з коробки» | `cache.set(key, v, version=2)`, `cache.incr_version(key)` | версія — частина ключа, робимо самі |
| кеш однієї view | декоратор `@cache_page(60)` | немає; кеш у сховищі |
| кеш усього сайту | middleware `UpdateCacheMiddleware` + `FetchFromCacheMiddleware` | немає вбудованого |

Той самий кеш списку у Django — [`django_compare/notes/views.py`](../django_compare/notes/views.py).

## Документація простими словами

- Redis: [`SET`](https://redis.io/docs/latest/commands/set/) (з `EX`), [`INCR`](https://redis.io/docs/latest/commands/incr/), [`TTL`](https://redis.io/docs/latest/commands/ttl/); [образ Redis у Docker Hub](https://hub.docker.com/_/redis).
- Python: [`redis-py`](https://redis.readthedocs.io/en/stable/), [`fakeredis`](https://fakeredis.readthedocs.io/en/latest/).
- Django: [кеш](https://docs.djangoproject.com/en/5.2/topics/cache/) — [Redis](https://docs.djangoproject.com/en/5.2/topics/cache/#redis), [низькорівневий API](https://docs.djangoproject.com/en/5.2/topics/cache/#the-low-level-cache-api), [версії](https://docs.djangoproject.com/en/5.2/topics/cache/#cache-versioning), [кеш view](https://docs.djangoproject.com/en/5.2/topics/cache/#the-per-view-cache), [кеш усього сайту](https://docs.djangoproject.com/en/5.2/topics/cache/#the-per-site-cache).

## Тести

```bash
pytest -q
```

10 тестів: 7 з кроків 1–2 + зміна повз API не видна, поки живе кеш, а запис через API скидає кеш; ключ не залежить від порядку параметрів і містить версію; збережений список має TTL 60 с.

## У книзі

[13. Кеш у Redis](https://nikoriakviktor.github.io/news_hub/notes_tutorial/13_cache/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 4](../step_04_rate_limit/README.md): один клієнт надсилає сотню `POST` за секунду — обмежуємо частоту змін тим самим Redis.
