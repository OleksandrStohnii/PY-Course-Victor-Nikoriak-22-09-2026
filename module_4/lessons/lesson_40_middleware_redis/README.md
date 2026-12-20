# Урок 40. Middleware, кеш і Redis

У папці три речі. **Починай з першої.**

| Що | Для чого |
|---|---|
| [`notes_middleware/`](notes_middleware/README.md) | **основа уроку.** API нотаток з уроку 39 отримує те, що працює **навколо** кожного запиту: 4 кроки — свої middleware, готові CORS і GZip, кеш у Redis, rate limit. Поруч [`django_compare/`](notes_middleware/django_compare/README.md) — ті самі middleware і кеш у Django. Роутер не змінюється |
| [`note_lesson_40_redis.ipynb`](note_lesson_40_redis.ipynb) | ноутбук уроку з вправами |
| [`news_hub/`](news_hub/README.md) | **додатково**, складніше: новинний агрегатор на тих самих ідеях — async Redis, rate limit як middleware, `X-Cache`, фоновий збір |

Клієнт на `requests` до запущених серверів FastAPI і Django поруч: [`notes_middleware/requests_middleware.ipynb`](notes_middleware/requests_middleware.ipynb).

## Шлях уроку

```text
урок 39: notes_db, крок 4     notes_middleware                                                        news_hub
нотатки в базі SQLite    →    1 свої middleware → 2 CORS, GZip → 3 кеш у Redis → 4 rate limit    →    те саме на async
                              роутер без змін;  django_compare — те саме в Django                     (додатково)
```

Чим middleware у Django відрізняється від FastAPI і що куди класти — middleware чи залежність: [`notes_middleware/README.md` → «Django ↔ FastAPI: middleware»](notes_middleware/README.md#django--fastapi-middleware).

Презентація уроку: [`Як працюють middleware і кеш.html`](Як%20працюють%20middleware%20і%20кеш.html).
