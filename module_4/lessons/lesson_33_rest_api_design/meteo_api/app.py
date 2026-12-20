"""Meteo API v2 — REST-версія метео-API викладача (урок 33).

Було (legacy/main.py): /download_telegrams, POST /filter_telegrams/, /telegram/{collection}/{id}.
Стало: ресурси «станції» і «спостереження», методи HTTP за призначенням, чесні статус-коди.

    uvicorn meteo_api.app:app --port 8032          # Swagger: http://127.0.0.1:8032/docs

або з Python / Jupyter:

    from meteo_api.app import start_server
    BASE = start_server()                          # http://127.0.0.1:8032, сервер у фоновому потоці
"""
import threading
import time
import uuid
from datetime import datetime
from typing import Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from .storage import ConflictError, MeteoRepository, NotFoundError, format_time, parse_ogimet_csv, parse_time

OBSERVATION_FIELDS = ["station", "time", "temperature", "dew_point", "relative_humidity", "wind_dir",
                      "wind_speed", "pressure", "sea_level_pressure", "max_temperature",
                      "min_temperature", "telegram"]


class ObservationIn(BaseModel):
    """Тіло POST: нове спостереження (наприклад, з автоматичної станції)."""
    time: datetime
    temperature: float = Field(ge=-80, le=60)
    pressure: Optional[float] = Field(None, ge=850, le=1100)
    wind_speed: Optional[float] = Field(None, ge=0, le=75)


class ObservationPatch(BaseModel):
    """Тіло PATCH: лише поля, які змінюємо (виправлення помилки оператора)."""
    temperature: Optional[float] = Field(None, ge=-80, le=60)
    pressure: Optional[float] = Field(None, ge=850, le=1100)
    wind_speed: Optional[float] = Field(None, ge=0, le=75)


class ImportIn(BaseModel):
    """Тіло POST /imports: телеграми у форматі ogimet getsynop (CSV)."""
    csv: str


def to_json(obs, fields=None):
    data = {**obs, "time": format_time(obs["time"])}
    data = {key: data.get(key) for key in OBSERVATION_FIELDS}
    if fields:
        data = {key: data[key] for key in fields}
    return data


def page(items, limit, offset, request):
    """Конверт сторінки: елементи + загальна кількість + посилання на наступну."""
    chunk = items[offset:offset + limit]
    next_url = None
    if offset + limit < len(items):
        next_url = str(request.url.include_query_params(offset=offset + limit, limit=limit))
    return {"items": chunk, "total": len(items), "limit": limit, "offset": offset, "next": next_url}


def create_app(repo=None, with_api_types=True):
    repo = repo or MeteoRepository.default()
    imports = {}                                    # id → стан фонового імпорту
    app = FastAPI(title="Meteo API", version="2.0.0",
                  description="REST API метеостанцій України — навчальний приклад уроку 33.\n\n"
                              "Ресурси — **станції** (`/api/v1/stations`) і їхні **спостереження** "
                              "(`/api/v1/stations/{wmo}/observations/{moment}`), методи HTTP за призначенням, "
                              "чесні статус-коди: 201 + `Location`, 204 без тіла, 202 для довгого імпорту, "
                              "404 / 409 з `{\"detail\": \"...\"}`. Списки — сторінками: "
                              "`{items, total, limit, offset, next}`.\n\n"
                              "Розділ «інші типи API» — ті самі дані у стилях CSV, JSON-RPC, GraphQL, SOAP, SSE "
                              "і webhook (WebSocket `/ws/observations` у Swagger не показується).",
                  openapi_tags=[
                      {"name": "станції", "description": "довідник метеостанцій WMO"},
                      {"name": "спостереження", "description": "строкові спостереження станцій: читання, "
                                                               "створення, виправлення, видалення"},
                      {"name": "імпорт", "description": "довга операція: 202 Accepted і статус задачі"},
                      {"name": "інші типи API", "description": "ті самі дані — CSV, JSON-RPC, GraphQL, SOAP, "
                                                               "SSE, webhook"},
                  ])
    app.state.repo = repo

    @app.exception_handler(NotFoundError)
    def not_found(request, error):
        return JSONResponse(status_code=404, content={"detail": str(error)})

    @app.exception_handler(ConflictError)
    def conflict(request, error):
        return JSONResponse(status_code=409, content={"detail": str(error)})

    def parse_fields(fields):
        if not fields:
            return None
        names = [name.strip() for name in fields.split(",")]
        unknown = [name for name in names if name not in OBSERVATION_FIELDS]
        if unknown:
            raise HTTPException(400, f"невідомі поля: {', '.join(unknown)}")
        return names

    # ---------- станції ----------
    @app.get("/api/v1/stations", tags=["станції"], summary="Список станцій",
             description="Станції сторінками: `limit` (1–100, 10 за замовчуванням) і `offset`. "
                         "Відповідь — `{items, total, limit, offset, next}`; `next` — готове посилання "
                         "на наступну сторінку або `null`.")
    def list_stations(request: Request, limit: int = Query(10, ge=1, le=100), offset: int = Query(0, ge=0)):
        return page(repo.list_stations(), limit, offset, request)

    @app.get("/api/v1/stations/{wmo}", tags=["станції"], summary="Одна станція",
             description="Станція за WMO-номером (наприклад, `34504` — Дніпро): назва і координати.",
             responses={404: {"description": "станції з таким WMO-номером немає"}})
    def get_station(wmo: str):
        return repo.get_station(wmo)

    # ---------- спостереження ----------
    @app.get("/api/v1/stations/{wmo}/observations", tags=["спостереження"], summary="Спостереження станції",
             description="Спостереження станції за часом. Фільтри: `date_from`, `date_to` (ISO 8601), "
                         "`hour` (0–23 — лише цей строк). `fields=temperature,pressure` — лише ці поля. "
                         "Сторінки: `limit` (1–200, 20) і `offset`.",
             responses={400: {"description": "у `fields` невідоме поле"}, 404: {"description": "станції з таким WMO-номером немає"}})
    def list_observations(request: Request, wmo: str,
                          date_from: Optional[datetime] = None, date_to: Optional[datetime] = None,
                          hour: Optional[int] = Query(None, ge=0, le=23), fields: Optional[str] = None,
                          limit: int = Query(20, ge=1, le=200), offset: int = Query(0, ge=0)):
        names = parse_fields(fields)
        items = repo.list_observations(
            wmo,
            parse_time(date_from.isoformat()) if date_from else None,
            parse_time(date_to.isoformat()) if date_to else None,
            hour,
        )
        return page([to_json(obs, names) for obs in items], limit, offset, request)

    @app.get("/api/v1/stations/{wmo}/observations/{moment}", tags=["спостереження"],
             summary="Одне спостереження",
             description="Спостереження станції за строк `moment` у форматі `2026-12-01T12:00Z`.",
             responses={404: {"description": "немає станції або спостереження за цей строк"}})
    def get_observation(wmo: str, moment: str):
        return to_json(repo.get_observation(wmo, parse_time(moment)))

    @app.post("/api/v1/stations/{wmo}/observations", status_code=201, tags=["спостереження"],
              summary="Додати спостереження",
              description="Нове спостереження (наприклад, з автоматичної станції): `time`, `temperature` "
                          "(−80…60), необов'язкові `pressure` (850–1100) і `wind_speed` (0–75). "
                          "Відповідь — **201** і заголовок `Location` з адресою нового ресурсу.",
              responses={404: {"description": "станції з таким WMO-номером немає"},
                         409: {"description": "спостереження за цей строк уже є"}})
    def create_observation(wmo: str, body: ObservationIn, response: Response):
        obs = repo.add_observation({"station": wmo, "time": parse_time(body.time.isoformat()),
                                    **body.model_dump(exclude={"time"})})
        response.headers["Location"] = f"/api/v1/stations/{wmo}/observations/{format_time(obs['time'])}"
        return to_json(obs)

    @app.patch("/api/v1/stations/{wmo}/observations/{moment}", tags=["спостереження"],
               summary="Виправити спостереження",
               description="PATCH: змінює лише надіслані поля (`temperature`, `pressure`, `wind_speed`) — "
                           "виправлення помилки оператора. Повертає оновлене спостереження.",
               responses={404: {"description": "немає станції або спостереження за цей строк"}})
    def patch_observation(wmo: str, moment: str, body: ObservationPatch):
        changes = body.model_dump(exclude_unset=True)
        return to_json(repo.update_observation(wmo, parse_time(moment), changes))

    @app.delete("/api/v1/stations/{wmo}/observations/{moment}", status_code=204, tags=["спостереження"],
                summary="Видалити спостереження",
                description="Видаляє спостереження за строк. Відповідь — **204** без тіла.",
                responses={404: {"description": "немає станції або спостереження за цей строк"}})
    def delete_observation(wmo: str, moment: str):
        repo.delete_observation(wmo, parse_time(moment))

    @app.get("/api/v1/observations/latest", tags=["спостереження"], summary="Останні спостереження всіх станцій",
             description="Для кожної станції — останнє спостереження з назвою і координатами (`lat`, `lon`). "
                         "Саме цей ендпоінт малює карта погоди. `fields=` — лише вибрані поля спостереження.",
             responses={400: {"description": "у `fields` невідоме поле"}})
    def latest(fields: Optional[str] = None):
        names = parse_fields(fields)
        return {"items": [{**to_json(obs, names), "station_name": repo.get_station(obs["station"])["name"],
                           "lat": repo.get_station(obs["station"])["lat"],
                           "lon": repo.get_station(obs["station"])["lon"]}
                          for obs in repo.latest()]}

    # ---------- імпорт: довга операція → 202 Accepted ----------
    def run_import(job_id, csv_text):
        imports[job_id]["status"] = "running"
        time.sleep(0.2)                              # у справжньому сервісі тут хвилини завантаження з ogimet
        added, skipped = repo.import_records(parse_ogimet_csv(csv_text.splitlines()))
        imports[job_id].update(status="done", added=added, skipped=skipped)

    @app.post("/api/v1/imports", status_code=202, tags=["імпорт"], summary="Запустити імпорт телеграм",
              description="Тіло — `{\"csv\": \"...\"}` з рядками у форматі ogimet getsynop. Імпорт іде у фоні: "
                          "відповідь одразу — **202 Accepted** зі статусом `queued` і заголовком `Location` "
                          "на `/api/v1/imports/{job_id}`.")
    def create_import(body: ImportIn, response: Response, background: BackgroundTasks):
        job_id = uuid.uuid4().hex[:8]
        imports[job_id] = {"id": job_id, "status": "queued"}
        background.add_task(run_import, job_id, body.csv)
        response.headers["Location"] = f"/api/v1/imports/{job_id}"
        return imports[job_id]

    @app.get("/api/v1/imports/{job_id}", tags=["імпорт"], summary="Стан імпорту",
             description="Статус фонового імпорту: `queued` → `running` → `done` (з кількістю `added` і `skipped`).",
             responses={404: {"description": "імпорту з таким id немає"}})
    def get_import(job_id: str):
        if job_id not in imports:
            raise HTTPException(404, f"імпорт {job_id} не знайдено")
        return imports[job_id]

    if with_api_types:                               # RPC, GraphQL, SOAP, WebSocket, SSE, webhook
        from . import api_types
        api_types.install(app, repo)
    return app


app = create_app()
_server = None


def start_server(port=8032, application=None):
    """Запустити API у фоновому потоці (один раз) і повернути його адресу."""
    global _server
    import uvicorn

    if _server is None:
        config = uvicorn.Config(application or app, host="127.0.0.1", port=port, log_level="warning")
        _server = uvicorn.Server(config)
        threading.Thread(target=_server.run, daemon=True).start()
        while not _server.started:
            time.sleep(0.05)
    return f"http://127.0.0.1:{port}"
