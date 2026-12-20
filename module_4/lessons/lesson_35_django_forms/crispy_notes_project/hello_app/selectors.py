"""
selectors.py — шар читання: тільки SELECT, жодних змін у базі.

Selector відповідає на питання «ЩО ПОКАЗАТИ?».

Правила шару:
  1. Тільки читає. Ніяких .save(), .create(), .update(), .delete().
  2. Приймає прості аргументи (user, pk, фільтри) — не request.
  3. Повертає QuerySet, об'єкт моделі або None — не HttpResponse.
     Один об'єкт не знайдено або він чужий → None. Як відповісти (404) — вирішує view.
  4. Завжди фільтрує за власником (user=...) — чужих записів не віддає.
     Правило «хто бачить цей об'єкт» живе ТІЛЬКИ тут: views у базу самі не ходять.
  5. Сам дбає про кількість запитів: select_related / prefetch_related / annotate.

Хто викликає: views.py і context_processors.py.
Пояснення з прикладами: docs/SELECTORS_AND_SERVICES.md і презентація
«Селектори і сервіси.html» у папці уроку. Глибше — урок 45 і крок 3 Django-книги.
"""
from django.db.models import Count, Q, Prefetch
from django.utils import timezone

from .models import Note, Notebook, Tag, TodoList, TodoItem, ShoppingList, ShopItem, Reminder


def _pk(value):
    """Рядок з адреси (?tag=3) → число; сміття (?tag=abc) → None."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _shared_or_own(user):
    """Умова доступу до списку: користувач — власник АБО з ним поділились."""
    return Q(user=user) | Q(shared_with=user)


def get_user_notes(user, *, archived=False, notebook=None, tag=None, search=None):
    """Нотатки користувача для списку /notes/.

    Фільтри необов'язкові: archived, notebook (об'єкт Notebook), tag (об'єкт Tag),
    search (рядок — шукає в заголовку і тексті).
    Повертає QuerySet: закріплені → за пріоритетом → нові зверху.
    select_related + prefetch_related: записник і теги приходять разом зі списком (без N+1).
    """
    qs = Note.objects.filter(
        user=user, is_archived=archived
    ).select_related('notebook').prefetch_related('tags')

    if notebook is not None:
        qs = qs.filter(notebook=notebook)
    if tag is not None:
        qs = qs.filter(tags=tag)
    if search:
        qs = qs.filter(Q(title__icontains=search) | Q(content__icontains=search))

    return qs.order_by('-is_pinned', '-priority', '-updated_at')


def get_note_detail(user, note_id):
    """Одна нотатка користувача разом із записником, тегами і майбутніми нагадуваннями.

    Нагадування лежать у note.upcoming_reminders (лише ті, що ще попереду).
    Чужа або неіснуюча нотатка → None (view відповідає 404).
    """
    return Note.objects.select_related(
        'notebook', 'user'
    ).prefetch_related(
        'tags',
        Prefetch(
            'reminders',
            queryset=Reminder.objects.filter(
                remind_at__gte=timezone.now()
            ).order_by('remind_at'),
            to_attr='upcoming_reminders'
        )
    ).filter(id=note_id, user=user).first()


def get_own_note(user, pk):
    """Нотатка користувача, щоб її змінити чи видалити, або додати нагадування. Чужа → None."""
    return Note.objects.filter(pk=_pk(pk), user=user).first()


def get_pinned_notes(user, limit=5):
    """Закріплені неархівні нотатки користувача (не більше limit)."""
    return Note.objects.filter(
        user=user, is_pinned=True, is_archived=False
    ).select_related('notebook').prefetch_related('tags')[:limit]


def get_user_notebooks(user):
    """Записники користувача з лічильником note_count (архівні нотатки не рахуються).

    Записник за замовчуванням — перший. Використовується у списку записників і в sidebar.
    """
    return Notebook.objects.filter(user=user).annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('-is_default', 'title')


def get_own_notebook(user, pk):
    """Записник користувача (редагування, видалення, фільтр ?notebook=). Чужий або сміття в pk → None."""
    return Notebook.objects.filter(pk=_pk(pk), user=user).first()


def get_own_tag(user, pk):
    """Тег користувача для фільтра ?tag=. Чужий або сміття в pk → None."""
    return Tag.objects.filter(pk=_pk(pk), user=user).first()


def get_user_tags(user):
    """Теги користувача за алфавітом, з лічильником note_count для sidebar."""
    return Tag.objects.filter(user=user).annotate(
        note_count=Count('notes', filter=Q(notes__is_archived=False))
    ).order_by('name')


def get_user_todo_lists(user):
    """Власні списки справ з лічильниками total_items і done_items; незавершені — зверху."""
    return TodoList.objects.filter(user=user).annotate(
        total_items=Count('items'),
        done_items=Count('items', filter=Q(items__is_done=True))
    ).order_by('is_completed', '-created_at')


def get_shared_todo_lists(user):
    """Списки справ, якими з користувачем поділились інші (власник підтягується одним запитом)."""
    return TodoList.objects.filter(shared_with=user).annotate(
        total_items=Count('items'),
        done_items=Count('items', filter=Q(items__is_done=True))
    ).select_related('user').order_by('is_completed', '-created_at')


def get_todo_list_detail(user, pk):
    """Список справ з пунктами — якщо користувач власник або список з ним поділено.

    Немає доступу або списку не існує → None (view повертає 404).
    .distinct(): умова «АБО shared_with» з'єднує таблицю доступів, і список,
    поділений з двома людьми, без distinct прийшов би двічі.
    """
    return TodoList.objects.prefetch_related(
        'items', 'shared_with'
    ).filter(_shared_or_own(user), pk=pk).distinct().first()


def get_own_todo_list(user, pk):
    """Список справ, яким користувач ВОЛОДІЄ (редагувати, видаляти, ділитися). Гість → None."""
    return TodoList.objects.filter(pk=pk, user=user).first()


def get_accessible_todo_item(user, pk):
    """Пункт справи, який можна відмітити: список власний або поділений з користувачем."""
    return TodoItem.objects.select_related('todo_list').filter(
        Q(todo_list__user=user) | Q(todo_list__shared_with=user), pk=pk
    ).distinct().first()


def get_own_todo_item(user, pk):
    """Пункт справи з власного списку (видаляти може лише власник)."""
    return TodoItem.objects.filter(pk=pk, todo_list__user=user).first()


def get_user_shopping_lists(user):
    """Власні списки покупок з лічильниками total_items і pending_items (ще не куплено)."""
    return ShoppingList.objects.filter(user=user).annotate(
        total_items=Count('items'),
        pending_items=Count('items', filter=Q(items__is_purchased=False))
    ).order_by('-created_at')


def get_shared_shopping_lists(user):
    """Списки покупок, якими з користувачем поділились інші."""
    return ShoppingList.objects.filter(shared_with=user).annotate(
        total_items=Count('items'),
        pending_items=Count('items', filter=Q(items__is_purchased=False))
    ).select_related('user').order_by('-created_at')


def get_shopping_list_detail(user, pk):
    """Список покупок з товарами — для власника або того, з ким поділились.

    Немає доступу або списку не існує → None (view повертає 404).
    .distinct() — з тієї ж причини, що й у get_todo_list_detail.
    """
    return ShoppingList.objects.prefetch_related(
        'items', 'shared_with'
    ).filter(_shared_or_own(user), pk=pk).distinct().first()


def get_own_shopping_list(user, pk):
    """Список покупок, яким користувач ВОЛОДІЄ (редагувати, видаляти, ділитися)."""
    return ShoppingList.objects.filter(pk=pk, user=user).first()


def get_accessible_shop_item(user, pk):
    """Товар, який можна відмітити купленим: список власний або поділений з користувачем."""
    return ShopItem.objects.select_related('shopping_list').filter(
        Q(shopping_list__user=user) | Q(shopping_list__shared_with=user), pk=pk
    ).distinct().first()


def get_own_shop_item(user, pk):
    """Товар з власного списку (видаляти може лише власник)."""
    return ShopItem.objects.filter(pk=pk, shopping_list__user=user).first()


def get_own_reminder(user, pk):
    """Нагадування до нотатки користувача."""
    return Reminder.objects.filter(pk=pk, note__user=user).first()


def get_sidebar_counts(user):
    """Лічильники для sidebar: незавершені списки справ і всі списки покупок (власні + поділені)."""
    return {
        'todo': TodoList.objects.filter(_shared_or_own(user), is_completed=False).distinct().count(),
        'shopping': ShoppingList.objects.filter(_shared_or_own(user)).distinct().count(),
    }


def get_pending_reminders():
    """Нагадування, час яких уже настав, а їх ще не надіслано (для майбутньої фонової задачі)."""
    return Reminder.objects.filter(
        is_sent=False, remind_at__lte=timezone.now()
    ).select_related('note__user')
