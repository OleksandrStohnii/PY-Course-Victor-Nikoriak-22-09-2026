"""Навчальний HTTP API диспетчерської «Смачно + Таксі» для уроку 32.

Написаний на FastAPI: у браузері є жива документація — Swagger UI на /docs і ReDoc на /redoc.
Сервер працює локально, у Jupyter і в Colab без інтернету (fastapi і uvicorn у Colab уже є).
Як влаштовано сервер, розберемо в уроках 33–39; зараз він — «той бік» для клієнта.
Схеми й пояснення — «Як тече запит.html» поруч (відкрий у браузері).

Два способи запуску:

    # 1) з терміналу / PyCharm — сервер на передньому плані, Ctrl+C зупиняє
    python smachno_api.py              # відкрий http://127.0.0.1:8031/docs

    # 2) з ноутбука — сервер у фоновому потоці того самого ядра
    from smachno_api import start_server
    base_url = start_server()          # http://127.0.0.1:8031

Ендпоінти:
    GET  /                             «візитка» API: назва і посилання на /docs
    GET  /restaurants                  список ресторанів (?district=Поділ — фільтр)
    GET  /restaurants/{id}             один ресторан або 404
    GET  /restaurants/{id}/status      «відкрито?» з затримкою ?delay=0.5 (секунди)
    POST /orders                       створити замовлення: JSON {restaurant_id, customer, total};
                                       потрібен заголовок Authorization: Bearer smachno-token
    GET  /flaky                        перші 2 запити — 503, далі — 200 (для повторних спроб)
    GET  /slow                         відповідає через 3 секунди (для тайм-аутів)
    POST /reset                        скинути замовлення й лічильник /flaky
"""
import json
import threading
import time

import uvicorn
from fastapi import FastAPI, Header, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

TOKEN = "smachno-token"
DEFAULT_PORT = 8031
RESTAURANTS = [
    {"id": 1, "name": "Борщ і Ко", "district": "Поділ"},
    {"id": 2, "name": "Піца Поділ", "district": "Поділ"},
    {"id": 3, "name": "Суші Оболонь", "district": "Оболонь"},
    {"id": 4, "name": "Вареники 24/7", "district": "Центр"},
    {"id": 5, "name": "Шаурма Центр", "district": "Центр"},
]

_state = {"orders": [], "flaky_calls": 0}
_lock = threading.Lock()


class Json(JSONResponse):
    """JSON-відповідь з явним charset — ноутбук друкує цей Content-Type у прикладах 1.6 і 2.1."""
    media_type = "application/json; charset=utf-8"


def reply(status, payload):
    return Json(payload, status_code=status)


# ── Схеми — лише для документації /docs ─────────────────────────────────────
# POST /orders перевіряє тіло САМ (див. create_order), щоб повертати навчальні
# помилки 400/422 у форматі {"errors": [...]}. Моделі нижче підказують Swagger,
# що відправляти і що прийде у відповідь.

class Restaurant(BaseModel):
    id: int
    name: str
    district: str


class RestaurantStatus(BaseModel):
    id: int
    name: str
    open: bool


class OrderIn(BaseModel):
    restaurant_id: int
    customer: str
    total: float

    model_config = {"json_schema_extra": {"examples": [
        {"restaurant_id": 1, "customer": "Олена", "total": 350},
    ]}}


class Order(OrderIn):
    id: int
    status: str


class Error(BaseModel):
    error: str


class Errors(BaseModel):
    errors: list[str]


app = FastAPI(
    title="Smachno API",
    version="1.0",
    description=(
        "Навчальний API диспетчерської «Смачно + Таксі» (урок 32).\n\n"
        "Тут ми — **клієнт**: у ноутбуці робимо ці запити з `requests`, `httpx`, `aiohttp`. "
        "Кнопка **Try it out** → **Execute** відправляє справжній HTTP-запит: "
        "подивись на згенерований `curl`, статус-код і заголовки відповіді.\n\n"
        "Для `POST /orders` натисни **Authorize**, у поле **Value** введи `smachno-token` (без слова `Bearer`) → **Authorize** → **Close**."
    ),
    default_response_class=Json,
    openapi_tags=[
        {"name": "ресторани", "description": "читання: GET, параметри, 404"},
        {"name": "замовлення", "description": "запис: POST, JSON-тіло, токен, 401/400/422"},
        {"name": "навчальні збої", "description": "503 і повільні відповіді — для повторів і тайм-аутів"},
        {"name": "службове", "description": "візитка API і скидання стану між прикладами"},
    ],
)


# Помилки — у форматі {"error": "..."}, як у ноутбуці (а не FastAPI-шне {"detail": ...}).
@app.exception_handler(StarletteHTTPException)
def http_error(request: Request, exc: StarletteHTTPException):
    message = "невідомий шлях — список ендпоінтів на /docs" if exc.status_code == 404 else str(exc.detail)
    return reply(exc.status_code, {"error": message})


@app.exception_handler(RequestValidationError)
def query_error(request: Request, exc: RequestValidationError):
    errors = [f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()]
    return reply(422, {"errors": errors})


# ── Ендпоінти ───────────────────────────────────────────────────────────────
# Функції — звичайні `def`, не `async def`: FastAPI виконує їх у пулі потоків,
# тож time.sleep у /status і /slow не блокує інші запити (розділ 7 ноутбука).

@app.get("/", tags=["службове"], summary="Візитка API",
         description="Назва API, номер уроку, посилання на /docs і /redoc та список ендпоінтів. "
                     "Перший запит, яким перевіряють, що сервер живий.")
def index():
    return {
        "name": "Smachno API",
        "lesson": 32,
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": ["GET /restaurants", "GET /restaurants/{id}", "GET /restaurants/{id}/status",
                      "POST /orders", "GET /flaky", "GET /slow", "POST /reset"],
    }


def find_restaurant(restaurant_id):
    return next((r for r in RESTAURANTS if str(r["id"]) == restaurant_id), None)


@app.get("/restaurants", tags=["ресторани"], summary="Список ресторанів",
         description="Усі ресторани (5 штук). `?district=Поділ` — лише ресторани цього району; "
                     "невідомий район — порожній список, а не помилка.",
         response_model=list[Restaurant])
def list_restaurants(district: str | None = None):
    """`?district=Поділ` — лише ресторани цього району."""
    return [r for r in RESTAURANTS if district is None or r["district"] == district]


@app.get("/restaurants/{restaurant_id}", tags=["ресторани"], summary="Один ресторан",
         description="Ресторан за `id` (1–5). Немає такого — **404** з `{\"error\": \"...\"}`.",
         response_model=Restaurant,
         responses={404: {"model": Error, "description": "ресторану з таким id немає"}})
def get_restaurant(restaurant_id: str):
    restaurant = find_restaurant(restaurant_id)
    if restaurant is None:
        return reply(404, {"error": f"ресторан {restaurant_id} не знайдено"})
    return restaurant


@app.get("/restaurants/{restaurant_id}/status", tags=["ресторани"], summary="Чи відкрито (із затримкою)",
         description="Відповідає `open: true` після паузи `?delay=` секунд (0 за замовчуванням) — "
                     "для прикладів з одночасними запитами. Немає ресторану — **404**; "
                     "`delay` не число — **422** зі списком `errors`.",
         response_model=RestaurantStatus,
         responses={404: {"model": Error, "description": "ресторану з таким id немає"},
                    422: {"model": Errors, "description": "`delay` — не число"}})
def restaurant_status(restaurant_id: str, delay: float = 0):
    """`?delay=0.5` — сервер «думає» стільки секунд. Для прикладів з одночасними запитами."""
    restaurant = find_restaurant(restaurant_id)
    if restaurant is None:
        return reply(404, {"error": f"ресторан {restaurant_id} не знайдено"})
    time.sleep(delay)
    return {"id": restaurant["id"], "name": restaurant["name"], "open": True}


@app.post("/orders", tags=["замовлення"], summary="Створити замовлення", status_code=201,
          response_model=Order,
          description="Створює замовлення в пам'яті сервера й повертає його з `id` і `status: new`. "
                      "Тіло — JSON `{restaurant_id, customer, total}`; потрібен заголовок "
                      "`Authorization: Bearer smachno-token` (кнопка **Authorize**). "
                      "Сервер перевіряє тіло сам: **401** — немає або невірний токен, **400** — тіло не JSON, "
                      "**422** — JSON є, але поля неправильні (список у `errors`).",
          responses={400: {"model": Error, "description": "тіло — не JSON або не JSON-об'єкт"},
                     401: {"model": Error, "description": "немає заголовка Authorization або невірний токен"},
                     422: {"model": Errors, "description": "неправильні поля: немає ресторану, порожній customer, total ≤ 0"}})
async def create_order(request: Request, authorization: str | None = Header(None, include_in_schema=False)):
    """Тіло — JSON `{restaurant_id, customer, total}`; заголовок `Authorization: Bearer smachno-token`.

    **201** — створено · **401** — немає або невірний токен · **400** — тіло не JSON ·
    **422** — JSON є, але поля неправильні (список у `errors`).
    """
    raw_body = await request.body()
    if authorization != f"Bearer {TOKEN}":
        return reply(401, {"error": "потрібен заголовок Authorization: Bearer <токен>"})
    try:
        data = json.loads(raw_body or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return reply(400, {"error": "тіло запиту — не JSON"})
    if not isinstance(data, dict):
        return reply(400, {"error": "тіло запиту — має бути JSON-об'єкт"})

    errors = []
    if not any(r["id"] == data.get("restaurant_id") for r in RESTAURANTS):
        errors.append("restaurant_id: такого ресторану немає")
    if not data.get("customer"):
        errors.append("customer: обов'язкове поле")
    if not isinstance(data.get("total"), (int, float)) or data["total"] <= 0:
        errors.append("total: число більше за 0")
    if errors:
        return reply(422, {"errors": errors})

    with _lock:
        order = {"id": 100 + len(_state["orders"]) + 1, "status": "new", **data}
        _state["orders"].append(order)
    return reply(201, order)


@app.get("/flaky", tags=["навчальні збої"], summary="Двічі 503, потім 200",
         description="Перші 2 запити після старту (або після `POST /reset`) — **503**, далі — 200. "
                     "Для прикладів з повторними спробами (retry).",
         responses={503: {"model": Error, "description": "перша і друга спроба: сервіс «тимчасово недоступний»"}})
def flaky():
    """Перші 2 запити після старту (або після `POST /reset`) — 503, далі — 200."""
    with _lock:
        _state["flaky_calls"] += 1
        calls = _state["flaky_calls"]
    if calls <= 2:
        return reply(503, {"error": "сервіс тимчасово недоступний", "attempt": calls})
    return {"ok": True, "attempt": calls}


@app.get("/slow", tags=["навчальні збої"], summary="Відповідь через 3 секунди",
         description="Чекає 3 секунди й повертає `{\"ok\": true}`. Клієнт з `timeout=1` отримає тайм-аут — "
                     "так перевіряють, що він не зависає назавжди.")
def slow():
    time.sleep(3)
    return {"ok": True}


@app.post("/reset", tags=["службове"], summary="Скинути замовлення і /flaky",
         description="Очищає список замовлень і лічильник `/flaky` — наступний `/flaky` знову двічі дасть 503. "
                     "Викликай між прикладами, щоб вони не впливали один на одного.")
def reset():
    with _lock:
        _state["orders"].clear()
        _state["flaky_calls"] = 0
    return {"ok": True}


# Swagger: тіло POST /orders і кнопка Authorize для Bearer-токена (перевірка — у create_order).
def openapi_schema():
    if app.openapi_schema is None:
        schema = FastAPI.openapi(app)
        schema["components"]["schemas"]["OrderIn"] = OrderIn.model_json_schema()
        schema["components"]["securitySchemes"] = {
            "bearer": {"type": "http", "scheme": "bearer",
                       "description": "У поле Value введи: smachno-token (без слова Bearer) → Authorize → Close"}}
        post = schema["paths"]["/orders"]["post"]
        post["security"] = [{"bearer": []}]
        post["requestBody"] = {"required": True, "content": {"application/json": {
            "schema": {"$ref": "#/components/schemas/OrderIn"}}}}
        app.openapi_schema = schema
    return app.openapi_schema


app.openapi = openapi_schema


# ── Запуск у фоновому потоці (для ноутбука) ─────────────────────────────────

class BackgroundServer:
    """uvicorn у фоновому потоці з інтерфейсом, яким користується ноутбук:
    server_address, shutdown(), server_close()."""

    def __init__(self, port):
        config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning")
        self._uvicorn = uvicorn.Server(config)
        self._thread = threading.Thread(target=self._uvicorn.run, daemon=True)
        self.server_address = ("127.0.0.1", port)

    def start(self):
        self._thread.start()
        deadline = time.monotonic() + 10
        while not self._uvicorn.started:          # чекаємо, поки сервер почне слухати порт
            if not self._thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError(f"сервер не стартував на порту {self.server_address[1]} — порт зайнятий?")
            time.sleep(0.05)

    def shutdown(self):
        self._uvicorn.should_exit = True
        self._thread.join(timeout=5)

    def server_close(self):                       # порт закриває вже shutdown(); метод — для сумісності
        pass


_server = None


def start_server(port=DEFAULT_PORT):
    """Запустити сервер у фоновому потоці (один раз) і повернути його адресу."""
    global _server
    if _server is None:
        server = BackgroundServer(port)
        server.start()
        _server = server
    return f"http://127.0.0.1:{_server.server_address[1]}"


if __name__ == "__main__":
    print(f"Smachno API:  http://127.0.0.1:{DEFAULT_PORT}")
    print(f"Документація: http://127.0.0.1:{DEFAULT_PORT}/docs   (ReDoc: /redoc) — Ctrl+C, щоб зупинити")
    uvicorn.run(app, host="127.0.0.1", port=DEFAULT_PORT, log_level="info")
