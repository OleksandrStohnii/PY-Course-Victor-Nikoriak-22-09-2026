"""Міст з уроку 36: той самий вхід нотатки — серіалізатор DRF і модель Pydantic поруч.

В уроці 36 `NoteInputSerializer` (crispy_notes_project/hello_app/api.py) перевіряв тіло POST /api/notes/,
а у `fastapi_notes.py` ту саму роботу робив `NoteIn(BaseModel)`. Тут обидва — без сервера, на одних даних:
що спільне, що відрізняється.

Запуск (потрібні пакети з уроку 36: Django, djangorestframework; і pydantic з уроку 37):

    python bridge_serializer_vs_pydantic.py

Спершу ПЕРЕДБАЧ результат кожного прикладу, потім запусти.
"""
from pydantic import BaseModel, Field, ValidationError

# ── Pydantic: модель без Django, без бази, без HTTP ──────────────────────────────────────────

class NoteIn(BaseModel):
    """Як у fastapi_notes.py (урок 36)."""
    title: str = Field(min_length=1, max_length=200)
    content: str = ""
    priority: int = Field(1, ge=1, le=4)
    is_pinned: bool = False


# ── DRF: серіалізатор з уроку 36 (без поля notebook — воно потребує бази) ────────────────────

def make_drf_serializer():
    """DRF живе всередині Django: без налаштувань серіалізатор навіть не імпортується."""
    import django
    from django.conf import settings

    if not settings.configured:
        settings.configure(USE_I18N=True, LANGUAGE_CODE="uk", INSTALLED_APPS=["rest_framework"])
        django.setup()
    from rest_framework import serializers

    priority_choices = [(1, "🟢 Низький"), (2, "🟡 Середній"), (3, "🟠 Високий"), (4, "🔴 Терміново")]

    class NoteInputSerializer(serializers.Serializer):
        title = serializers.CharField(max_length=200)
        content = serializers.CharField(required=False, allow_blank=True, default="")
        priority = serializers.ChoiceField(choices=priority_choices, default=1)
        is_pinned = serializers.BooleanField(required=False, default=False)

    return NoteInputSerializer


CASES = {
    "добрі дані (як з HTML-форми чи JSON: числа приходять рядками)":
        {"title": "Купити молоко", "priority": "2", "is_pinned": "true"},
    "погані дані":
        {"title": "", "priority": 9},
    "зайве поле user (хтось підробив запит)":
        {"title": "Чужа нотатка", "user": 1},
}


def run_pydantic(data: dict) -> None:
    try:
        note = NoteIn.model_validate(data)
    except ValidationError as error:
        print("  Pydantic → ValidationError (FastAPI віддасть 422):")
        for item in error.errors():
            print(f"    {item['loc']}: {item['msg']}")
    else:
        print(f"  Pydantic → {note!r}")
        print(f"    note.priority = {note.priority!r} ({type(note.priority).__name__})  — об'єкт з атрибутами")


def run_drf(serializer_class, data: dict) -> None:
    serializer = serializer_class(data=data)
    if serializer.is_valid():
        print(f"  DRF      → validated_data = {dict(serializer.validated_data)!r}")
        print(f"    validated_data['priority'] = {serializer.validated_data['priority']!r}  — словник")
    else:
        print("  DRF      → serializer.errors (DRF віддасть 400):")
        for field, messages in serializer.errors.items():
            print(f"    {field}: {[str(m) for m in messages]}")


if __name__ == "__main__":
    try:
        drf_serializer = make_drf_serializer()
    except ImportError:
        drf_serializer = None
        print("DRF не встановлено — показую лише Pydantic. Встанови: pip install django djangorestframework\n")

    for title, data in CASES.items():
        print(f"▶ {title}: {data}")
        if drf_serializer is not None:
            run_drf(drf_serializer, data)
        run_pydantic(data)
        print()

    print("Спільне: описати поля → перевірити → чисті дані або помилки по полях.")
    print("Різне:   DRF — у Django, dict, 400, є save(); Pydantic — будь-де, об'єкт, 422 у FastAPI, save() немає.")
    print("Увага:   обидва мовчки відкинули поле user. Заборонити зайві поля в Pydantic:")
    print("         model_config = ConfigDict(extra='forbid')  → помилка 'Extra inputs are not permitted'.")
