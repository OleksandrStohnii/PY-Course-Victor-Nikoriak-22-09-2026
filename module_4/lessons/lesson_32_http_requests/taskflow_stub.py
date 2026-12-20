"""TaskFlow stub — a small stand-in for the TaskFlow API for lesson 32 (HTTP clients).

Nobody reads this file during the lesson: we only start it. Today we write what calls it.

    python taskflow_stub.py                 # http://127.0.0.1:8029, docs on /docs
    TASKFLOW_HANDSHAKE_DELAY=0.02 python taskflow_stub.py          # macOS, Linux
    $env:TASKFLOW_HANDSHAKE_DELAY = "0.02"; python taskflow_stub.py  # Windows PowerShell

Environment:
    TASKFLOW_TOKEN            bearer token (default dev-token-change-me)
    TASKFLOW_PORT             port (default 8029)
    TASKFLOW_TASKS_DELAY      seconds GET /projects/{id}/tasks waits (default 0.2)
    TASKFLOW_HANDSHAKE_DELAY  extra seconds a NEW TCP connection costs (default 0)

TaskFlow contract (all need Authorization: Bearer <token>, except /auth/login):
    POST   /auth/login                        {"username": "user1", "password": "password1"}
    GET    /projects
    GET    /projects/{project_id}/tasks       ?status=&assignee_id=&page=&page_size=
    POST   /projects/{project_id}/tasks
    GET    /tasks/{task_id}
    PATCH  /tasks/{task_id}

/lab/ routes are NOT part of TaskFlow — each produces one failure on demand (no token needed):
    GET  /lab/hang         accepts the connection and stays silent
    GET  /lab/html-error   500 with an HTML body instead of JSON
    GET  /lab/flaky        503 (Retry-After: 1) twice, then 200
    GET  /lab/redirect     302 to /projects
    GET  /lab/stats        how many TCP connections and requests the server has seen
    POST /lab/reset        zero the counters and /lab/flaky

Data lives in memory: 20 projects x 25 tasks (ids 1..500); restart = fresh data.
"""
import asyncio
import json
import os
import threading
import time

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

TOKEN = os.environ.get("TASKFLOW_TOKEN", "dev-token-change-me")
PORT = int(os.environ.get("TASKFLOW_PORT", "8029"))
TASKS_DELAY = float(os.environ.get("TASKFLOW_TASKS_DELAY", "0.2"))
HANDSHAKE_DELAY = float(os.environ.get("TASKFLOW_HANDSHAKE_DELAY", "0"))

STATUSES = ("todo", "in_progress", "done", "cancelled")
PRIORITIES = ("low", "medium", "high")
PROJECTS_COUNT, TASKS_PER_PROJECT, USERS_COUNT = 20, 25, 3
DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE = 20, 100

USERS = [{"id": i, "username": f"user{i}", "email": f"user{i}@taskflow.local"}
         for i in range(1, USERS_COUNT + 1)]
PASSWORDS = {f"user{i}": f"password{i}" for i in range(1, USERS_COUNT + 1)}

_lock = threading.Lock()


def seed():
    projects = [{"id": p, "name": f"Project {p}", "slug": f"project-{p}", "owner_id": (p - 1) % USERS_COUNT + 1}
                for p in range(1, PROJECTS_COUNT + 1)]
    tasks = {}
    for project in projects:
        for i in range(TASKS_PER_PROJECT):
            task_id = (project["id"] - 1) * TASKS_PER_PROJECT + i + 1
            tasks[task_id] = {
                "id": task_id,
                "project_id": project["id"],
                "title": f"Task {task_id} of project {project['id']}",
                "description": "",
                "status": STATUSES[i % 4],                 # 7 todo tasks in every project
                "priority": PRIORITIES[i % 3],
                "assignee_id": i % USERS_COUNT + 1,
                "due_date": None,
                "created_at": "2026-01-01T09:00:00Z",
                "updated_at": "2026-01-01T09:00:00Z",
            }
    return projects, tasks


PROJECTS, TASKS = seed()
_state = {"next_task_id": len(TASKS) + 1, "connections": set(), "requests": 0, "flaky_calls": 0}


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


# ── Responses: pretty JSON, plain application/json, one error envelope ──────

def send(status, payload, headers=None):
    body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
    return Response(body, status_code=status, media_type="application/json", headers=headers)


def error(status, code, message, details=None, headers=None):
    return send(status, {"error": {"code": code, "message": message, "details": details or []}}, headers)


def unauthorized():
    return error(401, "unauthorized", "Send an Authorization: Bearer <token> header.",
                 headers={"WWW-Authenticate": "Bearer"})


def authorized(request):
    return request.headers.get("authorization") == f"Bearer {TOKEN}"


app = FastAPI(
    title="TaskFlow stub",
    version="1.0",
    description=(
        "Заглушка API TaskFlow, дані в пам'яті (20 проєктів × 25 задач). Урок 32: сьогодні ми — **клієнт**.\n\n"
        f"Натисни **Authorize** і встав токен `{TOKEN}` — тоді маршрути TaskFlow можна викликати звідси.\n\n"
        "Помилки — в одному форматі: `{\"error\": {\"code\", \"message\", \"details\"}}`. "
        "Маршрути `/lab/` — не TaskFlow: кожен на вимогу створює один збій. "
        "Їхні назви — дієслова навмисно: у справжньому API так не роблять."
    ),
    openapi_tags=[
        {"name": "auth", "description": "вхід: логін і пароль → токен"},
        {"name": "projects", "description": "проєкти (потрібен Bearer-токен)"},
        {"name": "tasks", "description": "задачі проєкту: фільтри, сторінки, створення, зміна (потрібен токен)"},
        {"name": "lab", "description": "не TaskFlow — збої на вимогу, без токена"},
    ],
)


@app.exception_handler(StarletteHTTPException)
def http_error(request, exc):
    if exc.status_code == 404:
        return error(404, "not_found", f"No route {request.method} {request.url.path}.")
    if exc.status_code == 405:
        return error(405, "method_not_allowed", f"{request.method} is not allowed on {request.url.path}.")
    return error(exc.status_code, "http_error", str(exc.detail))


@app.exception_handler(RequestValidationError)
def validation_error(request, exc):
    details = [f"{'.'.join(str(p) for p in e['loc'][1:])}: {e['msg']}" for e in exc.errors()]
    return error(400, "invalid_query", "The request is malformed.", details)


# ── Connection counting and the handshake price ─────────────────────────────
# A new TCP connection = a new (client host, client port) pair. The first request on it
# pays TASKFLOW_HANDSHAKE_DELAY — that models TCP + TLS to a server far away.

@app.middleware("http")
async def count_connections(request: Request, call_next):
    if not request.url.path.startswith("/lab/"):
        client = (request.client.host, request.client.port) if request.client else None
        with _lock:
            new = client not in _state["connections"]
            _state["connections"].add(client)
            _state["requests"] += 1
        if new and HANDSHAKE_DELAY:
            await asyncio.sleep(HANDSHAKE_DELAY)
    return await call_next(request)


# ── TaskFlow ────────────────────────────────────────────────────────────────

async def read_json(request):
    raw = await request.body()
    try:
        data = json.loads(raw or b"{}")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, error(400, "invalid_json", "The body is not valid JSON.")
    if not isinstance(data, dict):
        return None, error(400, "invalid_json", "The body must be a JSON object.")
    return data, None


@app.post("/auth/login", tags=["auth"], summary="Обміняти логін і пароль на токен",
          description="Тіло — JSON `{\"username\": \"user1\", \"password\": \"password1\"}` (є user1…user3). "
                      "Відповідь — `token` для заголовка `Authorization: Bearer <token>` і дані користувача.",
          responses={400: {"description": "тіло — не JSON або не JSON-об'єкт"},
                     401: {"description": "неправильний логін або пароль"}})
async def login(request: Request):
    data, problem = await read_json(request)
    if problem:
        return problem
    username = data.get("username")
    if not username or PASSWORDS.get(username) != data.get("password"):
        return error(401, "invalid_credentials", "Wrong username or password.")
    user = next(u for u in USERS if u["username"] == username)
    return send(200, {"token": TOKEN, "user": user})


@app.get("/projects", tags=["projects"], summary="Усі проєкти (простий список)",
         description="Повертає всі 20 проєктів одним списком, без сторінок.",
         responses={401: {"description": "немає заголовка `Authorization: Bearer <токен>` або токен невірний"}})
def list_projects(request: Request):
    if not authorized(request):
        return unauthorized()
    return send(200, PROJECTS)


def find_project(project_id):
    return next((p for p in PROJECTS if str(p["id"]) == project_id), None)


def positive_int(value, name, details):
    if value is None or value == "":
        return None
    if not value.isdigit() or int(value) < 1:
        details.append(f"{name} must be a positive integer")
        return None
    return int(value)


@app.get("/projects/{project_id}/tasks", tags=["tasks"], summary="Задачі проєкту з фільтрами і сторінками",
         description="Query: `status` (todo, in_progress, done, cancelled), `assignee_id`, `page` (з 1), "
                     "`page_size` (20 за замовчуванням, максимум 100). Відповідь — `{count, page, page_size, results}`. "
                     "Сервер відповідає через `TASKFLOW_TASKS_DELAY` секунд (0.2) — як справжня мережа.",
         responses={400: {"description": "неправильний параметр query (список у `error.details`)"},
                    401: {"description": "немає заголовка `Authorization: Bearer <токен>` або токен невірний"},
                    404: {"description": "проєкту з таким id немає"}})
def list_tasks(request: Request, project_id: str):
    if not authorized(request):
        return unauthorized()
    project = find_project(project_id)
    if project is None:
        return error(404, "not_found", f"Project {project_id} does not exist.")

    query = request.query_params
    details = []
    status = query.get("status")
    if status is not None and status not in STATUSES:
        details.append(f"status must be one of {', '.join(STATUSES)}")
    assignee_id = positive_int(query.get("assignee_id"), "assignee_id", details)
    page = positive_int(query.get("page"), "page", details) or 1
    page_size = positive_int(query.get("page_size"), "page_size", details) or DEFAULT_PAGE_SIZE
    if page_size > MAX_PAGE_SIZE:
        details.append(f"page_size must be at most {MAX_PAGE_SIZE}")
    if details:
        return error(400, "invalid_query", "Some query parameters are not valid.", details)

    time.sleep(TASKS_DELAY)
    with _lock:
        rows = [t for t in TASKS.values()
                if t["project_id"] == project["id"]
                and (status is None or t["status"] == status)
                and (assignee_id is None or t["assignee_id"] == assignee_id)]
    start = (page - 1) * page_size
    return send(200, {"count": len(rows), "page": page, "page_size": page_size,
                      "results": rows[start:start + page_size]})


def task_problems(data, partial):
    details = []
    if "title" in data or not partial:
        title = data.get("title")
        if not isinstance(title, str) or not title.strip():
            details.append("title is required")
        elif len(title) > 200:
            details.append("title must be at most 200 characters")
    if "description" in data and not isinstance(data["description"], str):
        details.append("description must be a string")
    if "status" in data and data["status"] not in STATUSES:
        details.append(f"status must be one of {', '.join(STATUSES)}")
    if "priority" in data and data["priority"] not in PRIORITIES:
        details.append(f"priority must be one of {', '.join(PRIORITIES)}")
    if "assignee_id" in data and data["assignee_id"] is not None \
            and not any(u["id"] == data["assignee_id"] for u in USERS):
        details.append("assignee_id must be the id of an existing user")
    if "due_date" in data and data["due_date"] is not None and not isinstance(data["due_date"], str):
        details.append("due_date must be a date string YYYY-MM-DD or null")
    return details


EDITABLE = ("title", "description", "status", "priority", "assignee_id", "due_date")


@app.post("/projects/{project_id}/tasks", tags=["tasks"], summary="Створити задачу", status_code=201,
          description="Тіло: `title` (обов'язково), `description`, `status`, `priority` (low, medium, high), "
                      "`assignee_id`, `due_date`. Відповідь — **201** із задачею і заголовком `Location: /tasks/<id>`.",
          responses={400: {"description": "тіло — не JSON або не JSON-об'єкт"},
                     401: {"description": "немає заголовка `Authorization: Bearer <токен>` або токен невірний"},
                     404: {"description": "проєкту з таким id немає"},
                     422: {"description": "поля задачі неправильні (список у `error.details`)"}})
async def create_task(request: Request, project_id: str):
    if not authorized(request):
        return unauthorized()
    project = find_project(project_id)
    if project is None:
        return error(404, "not_found", f"Project {project_id} does not exist.")
    data, problem = await read_json(request)
    if problem:
        return problem
    details = task_problems(data, partial=False)
    if details:
        return error(422, "validation_error", "The task is not valid.", details)
    with _lock:
        task_id = _state["next_task_id"]
        _state["next_task_id"] += 1
        task = {"id": task_id, "project_id": project["id"], "title": data["title"].strip(),
                "description": data.get("description", ""), "status": data.get("status", "todo"),
                "priority": data.get("priority", "medium"), "assignee_id": data.get("assignee_id"),
                "due_date": data.get("due_date"), "created_at": now(), "updated_at": now()}
        TASKS[task_id] = task
    return send(201, task, headers={"Location": f"/tasks/{task_id}"})


def find_task(task_id):
    return TASKS.get(int(task_id)) if task_id.isdigit() else None


@app.get("/tasks/{task_id}", tags=["tasks"], summary="Одна задача",
         description="Задача за `id` (1–500 після старту, далі — створені).",
         responses={401: {"description": "немає заголовка `Authorization: Bearer <токен>` або токен невірний"}, 404: {"description": "задачі з таким id немає"}})
def get_task(request: Request, task_id: str):
    if not authorized(request):
        return unauthorized()
    task = find_task(task_id)
    if task is None:
        return error(404, "not_found", f"Task {task_id} does not exist.")
    return send(200, task)


@app.patch("/tasks/{task_id}", tags=["tasks"], summary="Змінити частину полів задачі",
           description="Змінює лише надіслані поля з `title`, `description`, `status`, `priority`, "
                       "`assignee_id`, `due_date` і оновлює `updated_at`. Інші поля (`id`, `project_id`…) змінювати не можна.",
           responses={400: {"description": "тіло — не JSON або не JSON-об'єкт"},
                      401: {"description": "немає заголовка `Authorization: Bearer <токен>` або токен невірний"},
                      404: {"description": "задачі з таким id немає"},
                      422: {"description": "невідоме або неправильне поле (список у `error.details`)"}})
async def update_task(request: Request, task_id: str):
    if not authorized(request):
        return unauthorized()
    task = find_task(task_id)
    if task is None:
        return error(404, "not_found", f"Task {task_id} does not exist.")
    data, problem = await read_json(request)
    if problem:
        return problem
    unknown = sorted(set(data) - set(EDITABLE))
    details = [f"{name} cannot be changed" for name in unknown] + task_problems(data, partial=True)
    if details:
        return error(422, "validation_error", "The change is not valid.", details)
    with _lock:
        task.update({k: v for k, v in data.items() if k in EDITABLE}, updated_at=now())
    return send(200, task)


# ── /lab/: not TaskFlow, failures on demand ─────────────────────────────────

@app.get("/lab/hang", tags=["lab"], summary="Прийняти з'єднання і мовчати",
         description="Сервер приймає запит і не відповідає добу. Клієнт без `timeout` зависне — "
                     "так перевіряють, що тайм-аут задано. У Swagger не натискай Execute: вкладка чекатиме.")
async def lab_hang():
    await asyncio.sleep(24 * 3600)


@app.get("/lab/html-error", tags=["lab"], summary="500 з HTML, як від балансувальника",
         description="Відповідає **500** з HTML-сторінкою «502 Bad Gateway» замість JSON — "
                     "клієнт, що одразу викликає `.json()`, впаде. Перевір статус і Content-Type.",
         responses={500: {"description": "HTML-сторінка помилки nginx (text/html)"}})
def lab_html_error():
    html = ("<html><head><title>502 Bad Gateway</title></head>"
            "<body><h1>502 Bad Gateway</h1><hr><center>nginx</center></body></html>")
    return HTMLResponse(html, status_code=500)


@app.get("/lab/flaky", tags=["lab"], summary="Двічі 503 (Retry-After: 1), потім 200",
         description="Перші 2 запити після старту або `POST /lab/reset` — **503** із заголовком `Retry-After: 1`, "
                     "далі — 200. Для повторних спроб із паузою.",
         responses={503: {"description": "спроба 1 і 2: «Try again later», заголовок Retry-After: 1"}})
def lab_flaky():
    with _lock:
        _state["flaky_calls"] += 1
        attempt = _state["flaky_calls"]
    if attempt <= 2:
        return send(503, {"error": {"code": "unavailable", "message": "Try again later.", "details": []},
                          "attempt": attempt}, headers={"Retry-After": "1"})
    return send(200, {"ok": True, "attempt": attempt})


@app.get("/lab/redirect", tags=["lab"], summary="302 на /projects",
         description="Відповідає **302** з `Location: /projects`. `requests` і браузер ідуть за редиректом самі "
                     "`httpx` — лише з `follow_redirects=True`.",
         responses={302: {"description": "перенаправлення на /projects"}})
def lab_redirect():
    return Response(status_code=302, headers={"Location": "/projects"})


@app.get("/lab/stats", tags=["lab"], summary="Скільки TCP-з'єднань і запитів бачив сервер",
         description="`{connections, requests}` без урахування `/lab/`. Порівняй: 10 запитів через `requests.get` "
                     "і через одну `Session` — у другому випадку з'єднання одне.")
def lab_stats():
    with _lock:
        return send(200, {"connections": len(_state["connections"]), "requests": _state["requests"]})


@app.post("/lab/reset", tags=["lab"], summary="Обнулити лічильники і /lab/flaky",
          description="Скидає лічильники `/lab/stats` і `/lab/flaky`. Дані TaskFlow (проєкти, задачі) не змінюються.")
def lab_reset():
    with _lock:
        _state["connections"].clear()
        _state["requests"] = 0
        _state["flaky_calls"] = 0
    return send(200, {"ok": True})


# Swagger: the Authorize button for the bearer token (the check itself is in the routes).
def openapi_schema():
    if app.openapi_schema is None:
        schema = FastAPI.openapi(app)
        schema.setdefault("components", {})["securitySchemes"] = {
            "bearer": {"type": "http", "scheme": "bearer", "description": f"Paste into Value: {TOKEN} (without the word Bearer) → Authorize → Close"}}
        for path, methods in schema["paths"].items():
            if not path.startswith(("/lab/", "/auth/")):
                for operation in methods.values():
                    operation["security"] = [{"bearer": []}]
        app.openapi_schema = schema
    return app.openapi_schema


app.openapi = openapi_schema


if __name__ == "__main__":
    print(f"TaskFlow stub on http://127.0.0.1:{PORT}")
    print(f"token: {TOKEN}   (export TASKFLOW_TOKEN to change it on both sides)")
    print(f"GET /projects/<id>/tasks answers after {TASKS_DELAY:.2f}s")
    print(f"opening a connection costs {HANDSHAKE_DELAY:.3f}s")
    print(f"docs: http://127.0.0.1:{PORT}/docs", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
