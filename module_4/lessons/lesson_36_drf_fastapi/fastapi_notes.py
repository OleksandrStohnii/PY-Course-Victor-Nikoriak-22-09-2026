"""Той самий API нотаток на FastAPI — для порівняння з DRF (урок 36).

Дані — у словнику в пам'яті: база для FastAPI — урок 39, вхід — урок 41.
FastAPI-гілка курсу (уроки 37–40) далі будує новинний агрегатор.

    uvicorn fastapi_notes:app --reload   →  http://127.0.0.1:8000/docs
"""
from typing import Optional

from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(
    title="Notes API (FastAPI)",
    description="Той самий API нотаток, що `NoteViewSet` у DRF (`crispy_notes_project`), — на FastAPI, "
                "для порівняння. Дані — у словнику в пам'яті: перезапуск сервера = порожній список. "
                "Входу немає. Помилки — `{\"detail\": ...}`: **404** — немає нотатки, **422** — тіло, id чи "
                "параметр не пройшли перевірку Pydantic.",
    openapi_tags=[{"name": "notes", "description": "CRUD нотаток і закріплення"}],
)
NOTES: dict[int, dict] = {}


class NoteIn(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    priority: int = Field(1, ge=1, le=4)
    is_pinned: bool = False


class NotePatch(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = None
    priority: Optional[int] = Field(None, ge=1, le=4)
    is_pinned: Optional[bool] = None


class NoteOut(NoteIn):
    id: int


@app.get("/api/notes/", response_model=list[NoteOut], tags=["notes"], summary="Список нотаток",
         description="Усі нотатки: спершу закріплені, далі за спаданням пріоритету. "
                     "`?search=` — пошук у заголовку без урахування регістру.")
def list_notes(search: str = ""):
    notes = [note for note in NOTES.values() if search.lower() in note["title"].lower()]
    return sorted(notes, key=lambda note: (not note["is_pinned"], -note["priority"]))


@app.post("/api/notes/", status_code=201, response_model=NoteOut, tags=["notes"], summary="Створити нотатку",
          description="Тіло — `NoteIn`: `title` (1–200 символів, обов'язково), `content`, `priority` (1–4), "
                      "`is_pinned`. Відповідь — **201** і нотатка з новим `id`. Неправильне тіло — **422**.")
def create_note(body: NoteIn):
    note_id = max(NOTES, default=0) + 1
    NOTES[note_id] = {"id": note_id, **body.model_dump()}
    return NOTES[note_id]


@app.get("/api/notes/{note_id}/", response_model=NoteOut, tags=["notes"], summary="Одна нотатка",
         description="Нотатка за `id`. `id` не число — **422** (перевіряє FastAPI до виклику функції).",
         responses={404: {"description": "нотатки з таким id немає"}})
def get_note(note_id: int):
    if note_id not in NOTES:
        raise HTTPException(404, "Нотатку не знайдено.")
    return NOTES[note_id]


@app.patch("/api/notes/{note_id}/", response_model=NoteOut, tags=["notes"], summary="Змінити частину полів",
           description="PATCH: змінює лише надіслані поля (`NotePatch`, усі необов'язкові) і повертає нотатку.",
           responses={404: {"description": "нотатки з таким id немає"}})
def patch_note(note_id: int, body: NotePatch):
    note = get_note(note_id)
    note.update(body.model_dump(exclude_unset=True))
    return note


@app.delete("/api/notes/{note_id}/", status_code=204, tags=["notes"], summary="Видалити нотатку",
            description="Видаляє нотатку. Відповідь — **204** без тіла.",
            responses={404: {"description": "нотатки з таким id немає"}})
def delete_note(note_id: int):
    get_note(note_id)
    del NOTES[note_id]
    return Response(status_code=204)


@app.post("/api/notes/{note_id}/pin/", response_model=NoteOut, tags=["notes"], summary="Закріпити / відкріпити",
          description="Перемикає `is_pinned` і повертає нотатку. Тіло запиту не потрібне.",
          responses={404: {"description": "нотатки з таким id немає"}})
def pin_note(note_id: int):
    note = get_note(note_id)
    note["is_pinned"] = not note["is_pinned"]
    return note
