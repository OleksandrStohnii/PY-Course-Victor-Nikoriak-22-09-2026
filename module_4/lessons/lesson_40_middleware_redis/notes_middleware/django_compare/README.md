# django_compare — ті самі middleware і кеш у Django

> Частина [`notes_middleware`](../README.md). Для порівняння з [кроком 1](../step_01_middleware/README.md) (middleware) і [кроком 3](../step_03_redis_cache/README.md) (кеш).

Маленький Django-проєкт: нотатки в пам'яті (як у кроці 12 уроку 38), **три middleware-класи** з тими самими рядками в консолі, що у FastAPI, і **кеш списку** вбудованим кешем Django. Бази й адмінки немає — лише те, що порівнюємо.

## Файли

| Файл | Що в ньому | Поруч у FastAPI |
|---|---|---|
| `notes_site/settings.py` | `MIDDLEWARE`, `CACHES` (Redis або пам'ять) | `main.py` (підключення), `cache.py` (`get_redis`) |
| `notes/middleware.py` | `RequestLogMiddleware` (+ `process_view`), `RequestIdMiddleware`, `ProcessTimeMiddleware` | `request_log.py`, `middleware.py` |
| `notes/views.py` | `health`, `notes` (список з кешем + створення), `note_detail` | `routers/notes.py` + `CachedNoteStorage` |
| `notes/tests.py` | 4 тести: заголовки, свій `X-Request-ID`, кеш до запису, `422` | `tests/test_main.py` кроків 1 і 3 |

## Запуск

З папки `django_compare` (Django ≥ 5.2):

```bash
pip install -r requirements.txt
```

```bash
python manage.py runserver 8001
```

Порт `8001` — щоб поруч на `8000` працював FastAPI і можна було надсилати ті самі запити обом.

Кеш у справжньому Redis (той самий контейнер, що для кроку 3):

```bash
REDIS_URL=redis://localhost:6379/0 python manage.py runserver 8001
```

Тести:

```bash
python manage.py test notes
```

## 1. Порядок: перший у списку — зовнішній

```python
# settings.py
MIDDLEWARE = [
    "notes.middleware.RequestLogMiddleware",       # 1-й: найзовнішній — друкує ──► і ◄──
    "notes.middleware.RequestIdMiddleware",        # 2-й
    "notes.middleware.ProcessTimeMiddleware",      # 3-й: найближчий до view
    "django.middleware.common.CommonMiddleware",   # вбудований
]
```

У FastAPI ([`main.py` кроку 1](../step_01_middleware/notes_app/main.py)) той самий порядок записаний **знизу вгору**: останній підключений — зовнішній.

## 2. Middleware-клас

```python
class ProcessTimeMiddleware:
    def __init__(self, get_response):          # один раз під час старту
        self.get_response = get_response

    def __call__(self, request):                # на кожен запит
        start = time.perf_counter()             # ДО
        response = self.get_response(request)  # передати далі (як call_next)
        ms = (time.perf_counter() - start) * 1000
        response["X-Process-Time"] = f"{ms:.1f}ms"   # ПІСЛЯ
        return response
```

`__init__` справді викликається один раз: у консолі `runserver` рядок `RequestLogMiddleware: __init__ — один раз під час старту` з'являється до першого запиту, а не на кожен.

## 3. Консолі поруч

Справжні запуски. `GET /notes/1`:

```text
Django (runserver 8001)                                         FastAPI (step_01_middleware)
──► GET /notes/1                                                ──► GET /notes/1
  middleware RequestIdMiddleware: ДО — номер запиту fcd63bba      middleware add_request_id: ДО — номер запиту d2cfbc91
  middleware ProcessTimeMiddleware: ДО — запускаємо секундомір    middleware add_process_time: ДО — запускаємо секундомір
  middleware RequestLogMiddleware.process_view:                     залежність get_session: відкрили сесію
      далі буде view note_detail{'note_id': 1}                      залежність get_note_or_404(note_id=1)
    view note_detail(note_id=1)                                     SQL  SELECT ... WHERE notes.id = ?   параметри: (1,)
                                                                    ендпоінт get_note(note=Note(id=1, ...))
  middleware ProcessTimeMiddleware: ПІСЛЯ — 0.5 мс                middleware add_process_time: ПІСЛЯ — 18.6 мс
  middleware RequestIdMiddleware: ПІСЛЯ — дописали X-Request-ID   middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 200 GET /notes/1 · 0.6 мс                                   ◄── 200 GET /notes/1 · 19.2 мс
```

Та сама «цибуля». Різниця — рядок `process_view`.

## 4. `process_view` — чого у FastAPI немає

```python
def process_view(self, request, view_func, view_args, view_kwargs):
    """Викликається ПІСЛЯ всіх __call__-ДО, перед самою view. None — продовжити як звичайно."""
    log(f"  middleware RequestLogMiddleware.process_view: далі буде view {view_func.__name__}{view_kwargs or ''}")
    return None
```

Django спершу знаходить view за адресою, а потім викликає `process_view` у кожного middleware: middleware **знає**, яка функція обробить запит і з якими аргументами (`{'note_id': 1}`). Так працює `CsrfViewMiddleware`: пропускає view з `@csrf_exempt`.

У FastAPI маршрут шукають **усередині** `call_next` — middleware до виклику не знає, який ендпоінт спрацює. Що потрібно знати про ендпоінт — роблять залежністю ([крок 4](../step_04_rate_limit/README.md)).

Інші «гачки» Django-middleware: `process_exception` (view кинула виняток) і `process_template_response`. У FastAPI замість `process_exception` — обробники винятків `@app.exception_handler(...)`.

## 5. Кеш: той самий підхід — номер версії в ключі

```python
# views.py
def list_key(search: str, limit: int) -> str:
    version = cache.get_or_set("notes:version", 0)
    return f"notes:list:v{version}:" + urlencode(sorted({"limit": limit, "search": search}.items()))
```

```text
──► GET /notes
    view notes (GET): cache.get notes:list:v0:limit=10&search= → немає (MISS)
    view notes (GET): cache.set notes:list:v0:limit=10&search= timeout=60
◄── 200 GET /notes · 0.5 мс

──► GET /notes
    view notes (GET): cache.get notes:list:v0:limit=10&search= → є (HIT)
◄── 200 GET /notes · 0.3 мс

──► POST /notes   тіло: {"title": "Нова"}
    view notes (POST): створили 4; cache.incr notes:version → 1
◄── 201 POST /notes · 0.3 мс
```

З `REDIS_URL` ключі в Redis виглядають так (перевірено):

```text
:1:notes:version
:1:notes:list:v0:limit=10&search=
```

`:1:` — Django сам дописує префікс і **номер версії** кешу (`version=1` за замовчуванням). У FastAPI ключ — рівно той, що ми написали.

`cache.incr` у Django падає з `ValueError: Key ':1:notes:version' not found`, якщо ключа ще немає, — тому спершу `cache.get_or_set("notes:version", 0)`. Redis-команда `INCR` створює ключ сама.

## 6. Дрібниці, які видно поруч

| Що | Django | FastAPI |
|---|---|---|
| кирилиця в JSON | `JsonResponse` за замовчуванням пише `\u041a…`; тут `json_dumps_params={"ensure_ascii": False}` | одразу UTF-8: `"Купити молоко"` |
| перевірка тіла `POST` | руками: `json.loads`, `if not data.get("title")` → `422` | модель `NoteCreate`, `422` сам |
| `POST` без форми | у звичайному проєкті з `CsrfViewMiddleware` — `@csrf_exempt`, інакше `403` (перевірено). Тут цього middleware в списку немає, `@csrf_exempt` стоїть «як у справжньому проєкті» | CSRF-middleware немає |
| `404` на неіснуючу адресу (при `DEBUG = True`) | HTML-сторінка на 2560 байтів, `Content-Type: text/html` | `{"detail":"Not Found"}`, 22 байти |
| middleware і `404` | відпрацьовують: `X-Request-ID` і `X-Process-Time` є | так само |

Справжній `404` від Django:

```text
$ curl -s -D - http://127.0.0.1:8001/nope | head -12
HTTP/1.1 404 Not Found
Server: WSGIServer/0.2 CPython/3.12.3
Content-Type: text/html; charset=utf-8
Content-Length: 2560
X-Process-Time: 2.8ms
X-Request-ID: cdf6d966

<!DOCTYPE html>
<html lang="en">
<head>
  <meta http-equiv="content-type" content="text/html; charset=utf-8">
```

## Що спробувати

1. Запусти обидва сервери (FastAPI на 8000, Django на 8001) і надішли однакові `curl -i` — порівняй заголовки.
2. Поміняй порядок у `MIDDLEWARE` і подивись на консоль. Потім зроби те саме в `main.py` FastAPI. Де «перший — зовнішній», де «останній — зовнішній»?
3. Додай `"django.middleware.csrf.CsrfViewMiddleware"` у `MIDDLEWARE`, прибери `@csrf_exempt` з `notes` і надішли `POST`. Хто відповів `403`? А без цього middleware в списку?
4. Прибери `json_dumps_params=UTF8` в одній view і подивись на відповідь.
5. Поверни з `process_view` `JsonResponse({"detail": "зупинено"}, status=503)` — чи викличеться view?

## Документація

- Django: [middleware](https://docs.djangoproject.com/en/5.2/topics/http/middleware/) — [свій middleware](https://docs.djangoproject.com/en/5.2/topics/http/middleware/#writing-your-own-middleware), [`process_view`](https://docs.djangoproject.com/en/5.2/topics/http/middleware/#process-view), [`process_exception`](https://docs.djangoproject.com/en/5.2/topics/http/middleware/#process-exception); [кеш: Redis і низькорівневий API](https://docs.djangoproject.com/en/5.2/topics/cache/#the-low-level-cache-api); [`JsonResponse`](https://docs.djangoproject.com/en/5.2/ref/request-response/#jsonresponse-objects).
- FastAPI: [Middleware](https://fastapi.tiangolo.com/tutorial/middleware/).
