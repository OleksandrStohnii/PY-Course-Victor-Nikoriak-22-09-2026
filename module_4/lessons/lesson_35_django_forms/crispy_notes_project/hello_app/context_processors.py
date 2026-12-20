"""
context_processors.py — глобальні змінні шаблону

Sidebar data (notebooks + tags) available in every template.
Без цього треба передавати в кожному view — порушення DRY.

Детальна документація: ADVANCED_TEMPLATES.md §1
"""
from django.db import OperationalError
from .selectors import get_user_notebooks, get_user_tags, get_sidebar_counts


def sidebar_context(request):
    """Notebooks, tags, todo/shopping counts — injected into every template context."""
    if not request.user.is_authenticated:
        return {
            'sidebar_notebooks': [],
            'sidebar_tags': [],
            'sidebar_todo_count': 0,
            'sidebar_shopping_count': 0,
        }

    user = request.user
    try:
        counts = get_sidebar_counts(user)
        todo_count, shopping_count = counts['todo'], counts['shopping']
    except OperationalError:
        todo_count = 0
        shopping_count = 0

    return {
        'sidebar_notebooks': get_user_notebooks(user),
        'sidebar_tags': get_user_tags(user),
        'sidebar_todo_count': todo_count,
        'sidebar_shopping_count': shopping_count,
    }
