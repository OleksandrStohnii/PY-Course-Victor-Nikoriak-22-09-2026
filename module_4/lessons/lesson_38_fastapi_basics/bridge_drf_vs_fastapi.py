"""Міст з уроку 36: ті самі HTTP-запити — до DRF і до FastAPI.

В уроці 36 API нотаток було двічі: `NoteViewSet` у DRF і `fastapi_notes.py` на FastAPI.
Тут обидва — у пам'яті, без бази й без сервера: запити йдуть через тестові клієнти.
Порівнюємо, ХТО розбирає адресу, параметри й тіло — і які статуси виходять.

Запуск (пакети з уроку 36 і цього уроку: django, djangorestframework, fastapi, httpx):

    python bridge_drf_vs_fastapi.py

Спершу ПЕРЕДБАЧ статус кожного запиту в обох стовпцях, потім запусти.
"""
import json
import warnings

warnings.filterwarnings("ignore", message=".*httpx.*")   # шум нових версій starlette

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient
from pydantic import BaseModel, Field

NOTES_SEED = {
    1: {"id": 1, "title": "Купити молоко", "content": "", "priority": 2, "is_pinned": False},
    2: {"id": 2, "title": "Здати урок 38", "content": "", "priority": 4, "is_pinned": True},
}


# ── FastAPI: як fastapi_notes.py з уроку 36 ──────────────────────────────────────────────────

class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    priority: int = Field(1, ge=1, le=4)
    is_pinned: bool = False


class NoteOut(NoteIn):
    id: int


app = FastAPI(
    title="Notes API (FastAPI)",
    description="Скорочений `fastapi_notes.py` з уроку 36 для порівняння з DRF: три ендпоінти, дві нотатки в пам'яті. "
                "Скрипт викликає їх через TestClient, без сервера.",
    openapi_tags=[{"name": "notes", "description": "читання і створення нотаток"}],
)
FA_NOTES: dict[int, dict] = {k: dict(v) for k, v in NOTES_SEED.items()}


@app.get("/api/notes/", response_model=list[NoteOut], tags=["notes"], summary="Список нотаток",
         description="Усі нотатки; `?search=` — пошук у заголовку. Параметр стає аргументом функції.")
def list_notes(search: str = ""):                      # ?search=... → аргумент функції
    return [n for n in FA_NOTES.values() if search.lower() in n["title"].lower()]


@app.get("/api/notes/{note_id}/", response_model=NoteOut, tags=["notes"], summary="Одна нотатка",
         description="Нотатка за `id`. `id` не число — **422** від FastAPI ще до виклику функції.",
         responses={404: {"description": "нотатки з таким id немає"}})
def get_note(note_id: int):                             # /api/notes/<id>/ → int, інакше 422
    if note_id not in FA_NOTES:
        raise HTTPException(404, "Нотатку не знайдено.")
    return FA_NOTES[note_id]


@app.post("/api/notes/", status_code=201, response_model=NoteOut, tags=["notes"], summary="Створити нотатку",
          description="Тіло перевіряє `NoteIn`: `title` 1–200 символів, `priority` 1–4 (рядок \"3\" Pydantic "
                      "перетворить на число). Відповідь — **201**; погане тіло — **422**.")
def create_note(body: NoteIn):                          # тіло → NoteIn, інакше 422
    note_id = max(FA_NOTES, default=0) + 1
    FA_NOTES[note_id] = {"id": note_id, **body.model_dump()}
    return FA_NOTES[note_id]


# ── DRF: ViewSet як в уроці 36, але без моделей і входу — нотатки в словнику ─────────────────

def make_drf_client():
    import django
    from django.conf import settings

    if not settings.configured:
        settings.configure(
            DEBUG=True, USE_I18N=True, LANGUAGE_CODE="uk", ROOT_URLCONF=__name__,
            ALLOWED_HOSTS=["testserver"], INSTALLED_APPS=["rest_framework"],
            LOGGING={"version": 1, "loggers": {"django.request": {"level": "CRITICAL"}}},  # без «Not Found: ...»
            REST_FRAMEWORK={"UNAUTHENTICATED_USER": None, "DEFAULT_AUTHENTICATION_CLASSES": [],
                            "DEFAULT_PERMISSION_CLASSES": []},
        )
        django.setup()
    from rest_framework import serializers, status, viewsets
    from rest_framework.exceptions import NotFound
    from rest_framework.response import Response
    from rest_framework.routers import DefaultRouter
    from rest_framework.test import APIClient

    drf_notes = {k: dict(v) for k, v in NOTES_SEED.items()}

    class NoteInputSerializer(serializers.Serializer):
        title = serializers.CharField(max_length=200)
        content = serializers.CharField(required=False, allow_blank=True, default="")
        priority = serializers.ChoiceField(choices=[1, 2, 3, 4], default=1)
        is_pinned = serializers.BooleanField(required=False, default=False)

    class NoteViewSet(viewsets.ViewSet):
        def list(self, request):
            search = request.query_params.get("search", "")       # параметри дістаєш сам
            return Response([n for n in drf_notes.values() if search.lower() in n["title"].lower()])

        def retrieve(self, request, pk=None):                       # pk приходить РЯДКОМ
            if not str(pk).isdigit() or int(pk) not in drf_notes:
                raise NotFound("Нотатку не знайдено.")
            return Response(drf_notes[int(pk)])

        def create(self, request):
            data = NoteInputSerializer(data=request.data)
            data.is_valid(raise_exception=True)                      # перевірку запускаєш сам
            note_id = max(drf_notes, default=0) + 1
            drf_notes[note_id] = {"id": note_id, **data.validated_data}
            return Response(drf_notes[note_id], status=status.HTTP_201_CREATED)

    router = DefaultRouter()
    router.register("api/notes", NoteViewSet, basename="note")
    globals()["urlpatterns"] = router.urls
    return APIClient()


REQUESTS = [
    ("GET", "/api/notes/?search=молоко", None, "пошук: query-параметр"),
    ("GET", "/api/notes/abc/", None, "id не число: path-параметр"),
    ("GET", "/api/notes/99/", None, "нотатки немає"),
    ("POST", "/api/notes/", {"title": "", "priority": 9}, "погане тіло"),
    ("POST", "/api/notes/", {"title": "Новий урок", "priority": "3"}, "добре тіло (priority рядком)"),
]


def short(payload) -> str:
    text = json.dumps(payload, ensure_ascii=False)
    return text if len(text) <= 220 else text[:217] + "..."


if __name__ == "__main__":
    fastapi_client = TestClient(app)
    try:
        drf_client = make_drf_client()
    except ImportError:
        drf_client = None
        print("DRF не встановлено — показую лише FastAPI. Встанови: pip install django djangorestframework\n")

    for method, url, body, title in REQUESTS:
        print(f"▶ {title}: {method} {url}" + (f"  {json.dumps(body, ensure_ascii=False)}" if body else ""))
        if drf_client is not None:
            r = drf_client.generic(method, url, json.dumps(body) if body else "", content_type="application/json")
            print(f"  DRF     → {r.status_code}  {short(r.json())}")
        r = fastapi_client.request(method, url, json=body)
        detail = r.json()
        if r.status_code == 422:      # у FastAPI помилка докладна: показуємо лише шлях і текст
            detail = [{"loc": e["loc"], "msg": e["msg"]} for e in detail["detail"]]
        print(f"  FastAPI → {r.status_code}  {short(detail)}")
        print()

    print("Спільне: маршрут → обробник → перевірка → відповідь зі статусом.")
    print("Різне:   у DRF параметри й перевірку дістаєш сам (query_params, pk-рядок, is_valid);")
    print("         у FastAPI їх розбирає фреймворк за анотаціями — до виклику функції, помилка → 422.")
