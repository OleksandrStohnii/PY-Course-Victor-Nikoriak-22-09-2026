# meteo_api — метеосервіс уроку 33 (поглиблення)

Повний метеосервіс над телеграмами SYNOP українських станцій: **REST API v2** (`/api/v1/...`) і ті самі дані
через інші типи API — CSV у стилі ogimet, JSON-RPC, GraphQL, SOAP, WebSocket, SSE, webhook і gRPC.
Це REST-версія API, що в першій версії мав адреси `/download_telegrams` і `POST /filter_telegrams/` (папка
[`legacy/`](legacy/README.md)). Основний урок працює з простішим `stations_api.py`; цей пакет — для поглиблення.
Загальна інструкція до уроку — у [README уроку](../README.md).

## Що змінилось порівняно з першою версією (`legacy/`)

| `legacy/main.py` (v1) | `app.py` (v2) |
|---|---|
| Дієслова в адресах: `/download_telegrams`, `/filter_telegrams/` | Ресурси: `/api/v1/stations/{wmo}/observations/{moment}` |
| Фільтр — `POST` з тілом | Фільтр — `GET` з query: `date_from`, `date_to`, `hour`, `fields` |
| «Не знайдено» — 200 з `{"message": ...}` | 404 / 409 з `{"detail": ...}` |
| Довге завантаження блокує запит | `POST /api/v1/imports` → 202 Accepted + статус задачі |
| Усе одразу без сторінок | Сторінки: `{items, total, limit, offset, next}` |
| MongoDB і ogimet.com обов'язкові | Сховище в пам'яті зі знімка CSV (`data/`), працює без інтернету |

## Карта коду

| Файл | Роль |
|---|---|
| `app.py` | FastAPI-застосунок `create_app()`: REST-ресурси станцій і спостережень, сторінки, 202-імпорт у фоні, обробники 404/409; `start_server()` — запуск у фоновому потоці для ноутбука |
| `api_types.py` | `install_*`: ті самі дані як CSV (`/cgi-bin/getsynop`), JSON-RPC (`/rpc`), GraphQL (`/graphql`), SOAP (`/soap`), WebSocket (`/ws/observations`), SSE (`/events/observations`), webhook (`/webhooks`) |
| `storage.py` | `MeteoRepository` — сховище в пам'яті; `NotFoundError`, `ConflictError`; розбір рядків ogimet і часу |
| `decoder.py` | Розкодування телеграм SYNOP (бібліотека `pymetdecoder`) |
| `grpc_meteo.py`, `meteo.proto` | gRPC-сервер (порт 50051): `GetLatest` і потік `StreamObservations`; код з `.proto` генерується в `_generated/` при першому імпорті |
| `fetch_snapshot.py` | Завантажити свіжі телеграми з ogimet.com → `data/synop_ua.csv` |
| `prepare_lesson_data.py` | Знімок → база SQLite `../meteo_snapshot/meteo.db` для основного уроку |
| [`data/`](data/README.md) | CSV-знімки станцій і телеграм |
| [`legacy/`](legacy/README.md) | Перша версія API (FastAPI + MongoDB) — лише для порівняння, не запускається |

## Книга

- Курс: [урок 33](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_33/), [поглиблення «Як проєктувати API»](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_33_deep/).
- News Hub: [Кейс: API v1 → v2](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/legacy_case/),
  [Які бувають API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/api_styles/),
  [Колекції і пагінація](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/collections/),
  [Версіонування](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/versioning/),
  [Архітектура: API, клієнт і карта](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/meteo_architecture/).

## Запуск

Команди — з папки уроку `lesson_33_rest_api_design` (не з `meteo_api/`), з увімкненим `.venv`
(як створити й увімкнути — у [README уроку](../README.md#запуск-на-своєму-компютері)).

**1. Бібліотеки** (FastAPI, strawberry-graphql, grpcio, pymetdecoder, streamlit…):

```bash
pip install -r requirements.txt
```

**2. Сервер:**

```bash
uvicorn meteo_api.app:app --port 8032
```

**Або все разом у Docker** — API і карта погоди:

```bash
docker compose up --build
```

**Оновити дані** свіжими телеграмами (потрібен інтернет):

```bash
python -m meteo_api.fetch_snapshot --days 3
```

## Що відкрити

| Адреса | Що спробувати |
|---|---|
| http://127.0.0.1:8032/docs | Swagger: 18 операцій у групах «станції», «спостереження», «імпорт», «інші типи API», у кожної — опис і коди помилок. `GET /api/v1/stations/{wmo}/observations` з `wmo=34504`, `fields=temperature` — потім `fields=bad` (400); `POST` спостереження двічі з тим самим `time` — 201, потім 409 |
| http://127.0.0.1:8032/redoc | Та сама документація як довідник |
| http://127.0.0.1:8032/graphql | GraphiQL: `{ station(wmo: "34504") { name observations(last: 2) { time temperature } } }` |
| http://127.0.0.1:8032/events/observations?station=34504 | SSE-потік у браузері |
| http://127.0.0.1:8032/cgi-bin/getsynop?block=34504&begin=202409020000&end=202409030000 | CSV у стилі ogimet |

WebSocket `/ws/observations` у Swagger не видно: клієнт підключається, надсилає `{"subscribe": "34504"}` і отримує
спостереження по одному, наприкінці — `{"done": true}`. Приклад клієнта — у ноутбуці поглиблення.

Тести пакета (з папки уроку):

```bash
pytest tests/test_api.py -q
```
