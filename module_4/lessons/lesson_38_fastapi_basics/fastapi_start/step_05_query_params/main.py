"""Крок 5. Параметри запиту: пошук і фільтр.

Що нового (порівняно з кроком 4):
    - параметри після `?` в адресі: `/notes?search=молоко&done=false`;
    - параметр функції, якого НЕМАЄ в шляху, FastAPI бере з рядка запиту;
    - значення за замовчуванням робить параметр необов'язковим;
    - `bool | None = None` — «не задано» відрізняється від False.

Як будується рядок запиту (докладно — README.md цього кроку, «Як побудувати рядок запиту»):
    /notes ? search=молоко & done=false & limit=2
           │ └ ім'я=значення └ & — наступний параметр
           └ ? — початок, один раз

Запуск:
    fastapi dev

Що відкрити:
    http://127.0.0.1:8000/notes                   → усі 3
    http://127.0.0.1:8000/notes?search=молоко     → 1 нотатка
    http://127.0.0.1:8000/notes?done=true         → лише виконані
    http://127.0.0.1:8000/notes?limit=2           → перші 2
    http://127.0.0.1:8000/notes?limit=abc         → 422: limit має бути числом
"""
from fastapi import FastAPI, HTTPException

from request_log import log_requests, log_step

app = FastAPI(title="Нотатки")
log_requests(app)                    # друкує кожен запит у консоль uvicorn (див. request_log.py)

NOTES = {
    1: {"id": 1, "title": "Купити молоко", "done": False},
    2: {"id": 2, "title": "Вивчити FastAPI", "done": False},
    3: {"id": 3, "title": "Подзвонити мамі", "done": True},
    4: {"id": 4, "title": "Прочитати книгу", "done": False},
    5: {"id": 5, "title": "Приготувати вечерю", "done": True},
    6: {"id": 6, "title": "Вивчити SQLAlchemy", "done": False},
    7: {"id": 7, "title": "Оплатити інтернет", "done": True},
    8: {"id": 8, "title": "Зробити домашнє завдання", "done": False},
    9: {"id": 9, "title": "Написати REST API", "done": False},
    10: {"id": 10, "title": "Прибрати кімнату", "done": True},
    11: {"id": 11, "title": "Повторити Python", "done": False},
    12: {"id": 12, "title": "Створити Git-репозиторій", "done": True},
    13: {"id": 13, "title": "Вивчити PostgreSQL", "done": False},
    14: {"id": 14, "title": "Купити продукти", "done": True},
    15: {"id": 15, "title": "Написати тести", "done": False},
    16: {"id": 16, "title": "Оновити документацію", "done": False},
    17: {"id": 17, "title": "Перевірити електронну пошту", "done": True},
    18: {"id": 18, "title": "Вивчити Docker", "done": False},
    19: {"id": 19, "title": "Зустрітися з друзями", "done": False},
    20: {"id": 20, "title": "Запланувати наступний тиждень", "done": True},
}

@app.get("/notes")
def list_notes(search: str = "", done: bool | None = None, limit: int = 10):
    """Нотатки з пошуком за текстом, фільтром «виконано» і обмеженням кількості."""
    log_step("ендпоінт list_notes", search=search, done=done, limit=limit)
    result = list(NOTES.values())
    if search:                                            # порожній рядок → не шукаємо
        result = [n for n in result if search.lower() in n["title"].lower()]
    if done is not None:                                  # None → фільтр не задано
        result = [n for n in result if n["done"] == done]
    return result[:limit]


@app.get("/notes/{note_id}")
def get_note(note_id: int):
    """Одна нотатка за її id. Немає такої — 404."""
    log_step("ендпоінт get_note", note_id=note_id)
    if note_id not in NOTES:
        raise HTTPException(status_code=404, detail=f"Нотатку {note_id} не знайдено")
    return NOTES[note_id]
