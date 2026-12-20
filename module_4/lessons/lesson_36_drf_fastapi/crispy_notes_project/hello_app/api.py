"""REST API нотаток поверх тих самих selectors і services, що й HTML-views.

Код — з Django-книги (notes_chat_app/notes_app/api.py), доповнений до повного CRUD.
View не робить ORM-запитів сам: читання — selectors, зміни — services.
Кожен запит бачить лише нотатки поточного користувача (захист від IDOR).
Теорія: https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/drf_rest_api_full/
"""
from drf_spectacular.utils import OpenApiParameter, OpenApiResponse, extend_schema, extend_schema_view
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound
from rest_framework.response import Response

from . import selectors, services
from .models import Note, Notebook


class NoteOutputSerializer(serializers.ModelSerializer):
    """Що бачить клієнт: явний список полів, без user."""
    priority_label = serializers.CharField(source="get_priority_display", read_only=True)
    notebook = serializers.CharField(source="notebook.title", default=None, read_only=True)
    tags = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")

    class Meta:
        model = Note
        fields = ["id", "title", "content", "priority", "priority_label", "is_pinned",
                  "notebook", "tags", "updated_at"]


class NoteInputSerializer(serializers.Serializer):
    """Що клієнт може надіслати. Власника задає сервер, а не клієнт."""
    title = serializers.CharField(max_length=200)
    content = serializers.CharField(required=False, allow_blank=True, default="")
    priority = serializers.ChoiceField(choices=Note.PRIORITY_CHOICES, default=Note.PRIORITY_LOW)
    is_pinned = serializers.BooleanField(required=False, default=False)
    notebook = serializers.PrimaryKeyRelatedField(queryset=Notebook.objects.none(), required=False,
                                                  allow_null=True, default=None)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # як NoteForm(user=...): записник можна вибрати лише зі своїх
        request = self.context.get("request")
        if request is not None:
            self.fields["notebook"].queryset = Notebook.objects.filter(user=request.user)


# ViewSet не знає серіалізаторів сам — описуємо їх для OpenAPI-схеми явно.
# summary / description / responses — те, що бачить Swagger UI на /api/docs/.
_NOT_LOGGED_IN = OpenApiResponse(description="Не увійшли: немає сесії (cookie) чи Basic-заголовка; для POST/PATCH/"
                                             "DELETE через сесію — ще й без CSRF-токена. Тіло: {\"detail\": \"...\"}.")
_NOT_FOUND = OpenApiResponse(description="Нотатки з таким id немає серед ваших — чужа виглядає так само, "
                                         "ніби її немає (захист від IDOR).")
_INVALID = OpenApiResponse(description="Тіло не пройшло перевірку NoteInputSerializer: "
                                       "{\"поле\": [\"помилка\"]}.")


@extend_schema_view(
    list=extend_schema(
        summary="Мої нотатки",
        description="Повертає неархівні нотатки поточного користувача: спершу закріплені, "
                    "далі за пріоритетом і датою зміни. "
                    "`?search=` шукає в заголовку й тексті, `?notebook=<id>` — лише нотатки "
                    "одного свого записника. Дані — `selectors.get_user_notes`.",
        parameters=[
            OpenApiParameter("search", str, description="пошук у заголовку й тексті"),
            OpenApiParameter("notebook", int, description="id свого записника"),
        ],
        responses={200: NoteOutputSerializer(many=True), 403: _NOT_LOGGED_IN,
                   404: OpenApiResponse(description="`?notebook=` — не ваш записник або не число.")},
    ),
    retrieve=extend_schema(
        summary="Одна нотатка",
        description="Повертає одну свою нотатку за `id` разом із назвою записника й тегами.",
        responses={200: NoteOutputSerializer, 403: _NOT_LOGGED_IN, 404: _NOT_FOUND},
    ),
    create=extend_schema(
        summary="Створити нотатку",
        description="Створює нотатку від імені поточного користувача (`services.create_note`). "
                    "Власника задає сервер, а не клієнт; `notebook` — лише id свого записника. "
                    "Обов'язкове поле — `title`; `priority` 1–4.",
        request=NoteInputSerializer,
        responses={201: NoteOutputSerializer, 400: _INVALID, 403: _NOT_LOGGED_IN},
    ),
    partial_update=extend_schema(
        summary="Змінити частину полів",
        description="PATCH: змінює лише надіслані поля своєї нотатки (`services.update_note`). "
                    "`\"notebook\": null` прибирає нотатку із записника. PUT не підтримується.",
        request=NoteInputSerializer,
        responses={200: NoteOutputSerializer, 400: _INVALID, 403: _NOT_LOGGED_IN, 404: _NOT_FOUND},
    ),
    destroy=extend_schema(
        summary="Видалити нотатку",
        description="Видаляє свою нотатку (`services.delete_note`). Відповідь — 204 без тіла.",
        responses={204: None, 403: _NOT_LOGGED_IN, 404: _NOT_FOUND},
    ),
    pin=extend_schema(
        summary="Закріпити / відкріпити",
        description="Перемикає `is_pinned` своєї нотатки (`services.toggle_pin_note`) і повертає її. "
                    "Тіло запиту не потрібне.",
        request=None,
        responses={200: NoteOutputSerializer, 403: _NOT_LOGGED_IN, 404: _NOT_FOUND},
    ),
)
class NoteViewSet(viewsets.ViewSet):
    """Нотатки через REST: один клас — шість ендпоїнтів.

    Роутер (hello_project/urls.py) сам будує URL з назв методів:

        метод ViewSet     HTTP-запит                    що робить
        ───────────────   ───────────────────────────   ─────────────────────────
        list              GET    /api/notes/            список моїх нотаток
        create            POST   /api/notes/            нова нотатка
        retrieve          GET    /api/notes/{id}/       одна нотатка
        partial_update    PATCH  /api/notes/{id}/       змінити частину полів
        destroy           DELETE /api/notes/{id}/       видалити
        pin (@action)     POST   /api/notes/{id}/pin/   закріпити / відкріпити

    Шлях кожного запиту однаковий:
        запит → permission (увійшов?) → метод ViewSet → selectors / services → серіалізатор → JSON

    Подивитися й «потикати» всі ендпоїнти: /api/docs/ (Swagger UI).
    """
    permission_classes = [permissions.IsAuthenticated]   # без входу → 403 ще ДО виклику методу
    queryset = Note.objects.none()   # лише для схеми: тип {id} у шляху; дані беруть selectors
    lookup_value_regex = r"\d+"      # /api/notes/abc/ → 404 від роутера, а не ValueError в ORM → 500

    # ── Допоміжні методи (не ендпоїнти: роутер не робить URL для імен з «_») ──

    def _get_note(self, request, pk):
        """Знайти СВОЮ нотатку за id або відповісти 404.

        selectors.get_note_detail фільтрує і за id, і за user. Тому чужа нотатка
        для ORM — «не існує», і ми віддаємо 404, а не 403: клієнт навіть не дізнається,
        що нотатка з таким id є (захист від IDOR — перебору чужих id).
        """
        try:
            return selectors.get_note_detail(request.user, pk)
        except Note.DoesNotExist:
            raise NotFound("Нотатку не знайдено.")   # DRF сам перетворить на 404 {"detail": "..."}

    def _input(self, request, **kwargs):
        """Перевірити тіло запиту через NoteInputSerializer і повернути чисті дані.

        context={"request": request} — щоб серіалізатор дозволив лише свої записники.
        raise_exception=True — при помилці DRF сам поверне 400 {"поле": ["помилка"]},
        тож далі в методі можна не писати if serializer.is_valid().
        partial=True (передає PATCH) — обов'язкові поля стають необов'язковими.
        """
        data = NoteInputSerializer(data=request.data, context={"request": request}, **kwargs)
        data.is_valid(raise_exception=True)
        return data.validated_data   # dict лише з перевіреними полями → прямо в services

    # ── Ендпоїнти ────────────────────────────────────────────────────────────

    def list(self, request):
        """GET /api/notes/ — список моїх нотаток.

        Query-параметри (необов'язкові):
            ?search=django   — шукає в title і content (без регістру)
            ?notebook=3      — лише нотатки записника 3, якщо він мій

        Кроки:
            1. Якщо є ?notebook= — шукаємо записник СЕРЕД СВОЇХ (user=request.user).
               Не число або чужий записник → 404 (як і з нотатками: чуже = «немає»).
            2. selectors.get_user_notes — усі фільтри й сортування там, а не у view.
            3. many=True — серіалізатор перетворює QuerySet на список dict → JSON-масив.

        Відповідь: 200 [ {...нотатка...}, ... ]  (порожній список — теж 200, не 404).

        Спробувати:  curl -u user:pass "http://127.0.0.1:8000/api/notes/?search=django"
        """
        params = request.query_params                  # те саме, що request.GET у Django-view
        notebook = None
        if "notebook" in params:                       # ?notebook=<id> — лише свій записник
            if params["notebook"].isdigit():
                notebook = Notebook.objects.filter(user=request.user, pk=params["notebook"]).first()
            if notebook is None:
                raise NotFound("Записник не знайдено.")
        notes = selectors.get_user_notes(request.user, notebook=notebook, search=params.get("search"))
        return Response(NoteOutputSerializer(notes, many=True).data)

    def retrieve(self, request, pk=None):
        """GET /api/notes/{id}/ — одна моя нотатка.

        pk — це {id} з URL; роутер передає його сюди сам.
        Нотатку дістає _get_note → чужа чи неіснуюча дає 404.

        Відповідь: 200 {"id": 5, "title": "...", "notebook": "Робота", "tags": ["django"], ...}

        Спробувати:  curl -u user:pass http://127.0.0.1:8000/api/notes/5/
        """
        return Response(NoteOutputSerializer(self._get_note(request, pk)).data)

    def create(self, request):
        """POST /api/notes/ — створити нотатку.

        Тіло (JSON): {"title": "Купити каву", "priority": 2, "notebook": 3}
            title — обов'язкове; решта має значення за замовчуванням.
            Поля user у тілі немає: власник — завжди request.user (клієнт не може
            створити нотатку «від імені» іншого).

        Кроки:  _input перевіряє тіло (400 при помилці)
                → services.create_note(user=..., **дані) пише в БД
                → NoteOutputSerializer віддає створену нотатку.

        Відповідь: 201 Created + нотатка (вже з id, який присвоїла БД).

        Спробувати:
            curl -u user:pass -X POST http://127.0.0.1:8000/api/notes/ \\
                 -H "Content-Type: application/json" -d '{"title": "Купити каву"}'
        """
        note = services.create_note(user=request.user, **self._input(request))
        return Response(NoteOutputSerializer(note).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request, pk=None):
        """PATCH /api/notes/{id}/ — змінити лише надіслані поля.

        Тіло (JSON): {"priority": 4}  — title та інші поля лишаються як були.
                     {"notebook": null} — прибрати нотатку із записника.
        PUT (заміна всієї нотатки) тут свідомо не реалізовано → 405 Method Not Allowed.

        Кроки:  _get_note (своя? інакше 404)
                → _input(partial=True) перевіряє лише те, що прийшло (400 при помилці)
                → services.update_note записує зміни.

        Відповідь: 200 + оновлена нотатка.

        Спробувати:
            curl -u user:pass -X PATCH http://127.0.0.1:8000/api/notes/5/ \\
                 -H "Content-Type: application/json" -d '{"priority": 4}'
        """
        note = self._get_note(request, pk)
        note = services.update_note(note, **self._input(request, partial=True))
        return Response(NoteOutputSerializer(note).data)

    def destroy(self, request, pk=None):
        """DELETE /api/notes/{id}/ — видалити мою нотатку.

        Спершу _get_note: видалити можна лише свою (чужа → 404).
        Відповідь: 204 No Content — успіх, але тіла немає (видаляти нічого показувати).

        Спробувати:  curl -u user:pass -X DELETE http://127.0.0.1:8000/api/notes/5/
        """
        services.delete_note(self._get_note(request, pk))
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"])
    def pin(self, request, pk=None):
        """POST /api/notes/{id}/pin/ — перемкнути «закріплено».

        @action — свій ендпоїнт поверх стандартних CRUD:
            detail=True   → URL з {id}: /api/notes/{id}/pin/  (False дав би /api/notes/pin/)
            methods=post  → дія змінює дані, тому POST, а не GET.
        Тіло не потрібне: було is_pinned=false → стане true, і навпаки.

        Відповідь: 200 + нотатка з новим is_pinned.

        Спробувати:  curl -u user:pass -X POST http://127.0.0.1:8000/api/notes/5/pin/
        """
        note = services.toggle_pin_note(self._get_note(request, pk))
        return Response(NoteOutputSerializer(note).data)
