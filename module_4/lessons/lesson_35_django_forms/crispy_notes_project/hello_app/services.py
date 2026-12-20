"""
services.py — шар запису: INSERT / UPDATE / DELETE і бізнес-правила.

Service відповідає на питання «ЩО ЗРОБИТИ?».

Правила шару:
  1. Приймає прості аргументи (user, title, об'єкт моделі) — не request і не форму.
     Тому той самий сервіс можна викликати з view, тесту, API чи команди.
  2. Отримує вже перевірені дані (form.cleaned_data) — формат перевіряє форма.
  3. Тут живуть бізнес-правила: «теги тільки свої», «записник за замовчуванням — один»,
     «не можна поділитись із собою».
  4. Кілька змін, що мають статися разом, — у transaction.atomic(): або все, або нічого.
  5. Нічого не знає про HTTP: не робить redirect, не пише messages, не повертає HttpResponse.

Хто викликає: views.py.
Пояснення з прикладами: docs/SELECTORS_AND_SERVICES.md і презентація
«Селектори і сервіси.html» у папці уроку. Глибше — урок 45 і крок 3 Django-книги.
"""
from django.db import transaction
from django.db.models import F, Max

from .models import Note, Notebook, Tag, TodoList, TodoItem, ShoppingList, ShopItem, Reminder


def create_note(*, user, title, content='', notebook=None, priority=1, is_pinned=False, tag_ids=None):
    """Створює нотатку користувача і прив'язує теги.

    Правило: з tag_ids беруться лише теги цього ж користувача — чужі id мовчки відкидаються.
    Нотатка і її теги зберігаються в одній транзакції. Повертає створену Note.
    """
    with transaction.atomic():
        note = Note.objects.create(
            user=user, title=title, content=content, notebook=notebook, priority=priority,
            is_pinned=is_pinned,
        )
        if tag_ids:
            valid_tags = Tag.objects.filter(id__in=tag_ids, user=user)
            note.tags.set(valid_tags)
    return note


def update_note(note, *, title=None, content=None, priority=None,
                notebook=None, is_pinned=None, tag_ids=None):
    """Оновлює лише передані поля нотатки (None = «не чіпати»); tag_ids замінює набір тегів.

    Обмеження: notebook=None теж означає «не чіпати», тому прибрати записник цим сервісом не можна.
    """
    changed_fields = []
    if title is not None:
        note.title = title
        changed_fields.append('title')
    if content is not None:
        note.content = content
        changed_fields.append('content')
    if priority is not None:
        note.priority = priority
        changed_fields.append('priority')
    if is_pinned is not None:
        note.is_pinned = is_pinned
        changed_fields.append('is_pinned')
    if notebook is not None:
        note.notebook = notebook
        changed_fields.append('notebook')
    if changed_fields:
        note.save(update_fields=changed_fields)
    if tag_ids is not None:
        valid_tags = Tag.objects.filter(id__in=tag_ids, user=note.user)
        note.tags.set(valid_tags)
    return note


def delete_note(note):
    """Видаляє нотатку (разом з її нагадуваннями — CASCADE)."""
    note.delete()


def toggle_pin_note(note):
    """Перемикає «закріплено» одним UPDATE у базі й повертає оновлену нотатку."""
    Note.objects.filter(pk=note.pk).update(is_pinned=~F('is_pinned'))
    note.refresh_from_db(fields=['is_pinned'])
    return note


def archive_note(note):
    """Позначає нотатку архівною — вона зникає зі списку, але лишається в базі."""
    Note.objects.filter(pk=note.pk).update(is_archived=True)


def create_notebook(*, user, title, description='', color='#4A90E2', is_default=False):
    """Створює записник.

    Правило: записник за замовчуванням у користувача один — якщо is_default=True,
    з попереднього прапорець знімається в тій самій транзакції.
    """
    with transaction.atomic():
        if is_default:
            Notebook.objects.filter(user=user, is_default=True).update(is_default=False)
        return Notebook.objects.create(
            user=user, title=title, description=description, color=color, is_default=is_default
        )


def update_notebook(notebook, *, title, description='', color, is_default):
    """Оновлює записник; правило «записник за замовчуванням — один» те саме, що й у create_notebook."""
    with transaction.atomic():
        if is_default and not notebook.is_default:
            Notebook.objects.filter(
                user=notebook.user, is_default=True
            ).exclude(pk=notebook.pk).update(is_default=False)
        notebook.title = title
        notebook.description = description
        notebook.color = color
        notebook.is_default = is_default
        notebook.save(update_fields=['title', 'description', 'color', 'is_default'])
    return notebook


def delete_notebook(notebook):
    """Видаляє записник; його нотатки лишаються без записника (SET_NULL)."""
    notebook.delete()


def create_or_get_tag(*, user, name, color='#808080'):
    """Повертає тег користувача з такою назвою або створює новий.

    Назва нормалізується: нижній регістр, без пробілів по краях.
    Повертає пару (tag, created) — created=False, якщо тег уже був.
    """
    tag, created = Tag.objects.get_or_create(
        user=user,
        name=name.lower().strip(),
        defaults={'color': color}
    )
    return tag, created


# ─── TodoList ────────────────────────────────────────────────────────────────

def create_todo_list(*, user, title, description=''):
    """Створює список справ користувача."""
    return TodoList.objects.create(user=user, title=title, description=description)


def update_todo_list(todo_list, *, title, description=''):
    """Змінює назву й опис списку справ."""
    todo_list.title = title
    todo_list.description = description
    todo_list.save(update_fields=['title', 'description'])
    return todo_list


def delete_todo_list(todo_list):
    """Видаляє список справ разом з пунктами (CASCADE)."""
    todo_list.delete()


def complete_todo_list(todo_list):
    """Завершує список: усі пункти — виконані, сам список — is_completed. Одна транзакція."""
    with transaction.atomic():
        todo_list.items.filter(is_done=False).update(is_done=True)
        todo_list.is_completed = True
        todo_list.save(update_fields=['is_completed'])


def share_todo_list(todo_list, username):
    """Дає користувачу username доступ до списку справ.

    Правила: користувач має існувати; ділитися із собою не можна.
    Повертає (True, '') або (False, 'текст причини') — view показує причину на сторінці.
    """
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return False, f'Користувача «{username}» не знайдено.'
    if user == todo_list.user:
        return False, 'Не можна поділитись із собою.'
    todo_list.shared_with.add(user)
    return True, ''


def unshare_todo_list(todo_list, username):
    """Забирає доступ до списку справ; невідомий username — нічого не робить."""
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(username=username)
        todo_list.shared_with.remove(user)
    except User.DoesNotExist:
        pass


# ─── TodoItem ────────────────────────────────────────────────────────────────

def add_todo_item(todo_list, *, text, due_date=None):
    """Додає пункт у кінець списку справ (order_position = найбільший + 1)."""
    max_pos = todo_list.items.aggregate(m=Max('order_position'))['m'] or 0
    return TodoItem.objects.create(
        todo_list=todo_list,
        text=text,
        due_date=due_date,
        order_position=max_pos + 1,
    )


def toggle_todo_item(item):
    """Перемикає «виконано» у пункта одним UPDATE і повертає оновлений пункт."""
    TodoItem.objects.filter(pk=item.pk).update(is_done=~F('is_done'))
    item.refresh_from_db(fields=['is_done'])
    return item


def delete_todo_item(item):
    """Видаляє пункт списку справ."""
    item.delete()


# ─── ShoppingList ─────────────────────────────────────────────────────────────

def create_shopping_list(*, user, title, store_name=''):
    """Створює список покупок користувача."""
    return ShoppingList.objects.create(user=user, title=title, store_name=store_name)


def update_shopping_list(shopping_list, *, title, store_name=''):
    """Змінює назву й магазин списку покупок."""
    shopping_list.title = title
    shopping_list.store_name = store_name
    shopping_list.save(update_fields=['title', 'store_name'])
    return shopping_list


def delete_shopping_list(shopping_list):
    """Видаляє список покупок разом з товарами (CASCADE)."""
    shopping_list.delete()


def share_shopping_list(shopping_list, username):
    """Дає користувачу username доступ до списку покупок; правила й результат — як у share_todo_list."""
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return False, f'Користувача «{username}» не знайдено.'
    if user == shopping_list.user:
        return False, 'Не можна поділитись із собою.'
    shopping_list.shared_with.add(user)
    return True, ''


def unshare_shopping_list(shopping_list, username):
    """Забирає доступ до списку покупок; невідомий username — нічого не робить."""
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(username=username)
        shopping_list.shared_with.remove(user)
    except User.DoesNotExist:
        pass


# ─── ShopItem ────────────────────────────────────────────────────────────────

def add_shop_item(shopping_list, *, name, quantity=1, unit='шт', estimated_price=None):
    """Додає товар у список покупок."""
    return ShopItem.objects.create(
        shopping_list=shopping_list,
        name=name,
        quantity=quantity,
        unit=unit,
        estimated_price=estimated_price,
    )


def toggle_shop_item_purchased(item):
    """Перемикає «куплено» у товару одним UPDATE і повертає оновлений товар."""
    ShopItem.objects.filter(pk=item.pk).update(is_purchased=~F('is_purchased'))
    item.refresh_from_db(fields=['is_purchased'])
    return item


def delete_shop_item(item):
    """Видаляє товар зі списку покупок."""
    item.delete()


# ─── Reminder ────────────────────────────────────────────────────────────────

def create_reminder(*, note, remind_at, message='', repeat_pattern='none'):
    """Створює нагадування до нотатки."""
    return Reminder.objects.create(
        note=note,
        remind_at=remind_at,
        message=message,
        repeat_pattern=repeat_pattern,
    )


def delete_reminder(reminder):
    """Видаляє нагадування."""
    reminder.delete()
