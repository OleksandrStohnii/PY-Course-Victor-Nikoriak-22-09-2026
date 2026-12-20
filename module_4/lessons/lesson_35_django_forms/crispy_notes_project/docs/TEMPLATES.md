# Шаблони проєкту: три рівні, dashboard, sidebar, компоненти

> Довідник до [README проєкту](../README.md). Тут усе про те, **як складається сторінка**:
> наслідування шаблонів, каркас кабінету, дані для sidebar і маленькі компоненти.
> Про форми — [CRISPY.md](CRISPY.md), про шари читання і запису — [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md),
> загальна картина — [ARCHITECTURE.md](ARCHITECTURE.md).
>
> Увесь код нижче взято з реальних файлів проєкту. Повні файли — у [README, кроки С12–С13](../README.md#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти).

## Зміст

1. [Проблема: той самий HTML у кожному файлі](#1-проблема-той-самий-html-у-кожному-файлі)
2. [Рішення: три рівні шаблонів](#2-рішення-три-рівні-шаблонів)
3. [Рівень 1 — `base.html`](#3-рівень-1--basehtml)
4. [Рівень 2 — `layouts/dashboard.html`](#4-рівень-2--layoutsdashboardhtml)
5. [Рівень 3 — сторінки](#5-рівень-3--сторінки)
6. [Sidebar і context processor](#6-sidebar-і-context-processor)
7. [Повідомлення Django → алерти Bootstrap](#7-повідомлення-django--алерти-bootstrap)
8. [Компоненти для `{% include %}`](#8-компоненти-для--include-)
9. [Де шукати, якщо…](#9-де-шукати-якщо)

---

## 1. Проблема: той самий HTML у кожному файлі

У кабінеті 20 сторінок. На кожній є `<head>` з Bootstrap, бічна панель, верхня панель, блок повідомлень.
Якщо писати це в кожному файлі, то:

| Що хочеш зробити | Що доведеться робити |
|---|---|
| Додати пункт у меню | правити 20 файлів |
| Оновити версію Bootstrap | правити 20 файлів |
| Створити нову сторінку | скопіювати 150 рядків і не помилитись |

Це називають **template soup** — «суп із шаблонів»: усе перемішано, і нічого не можна змінити в одному місці.

## 2. Рішення: три рівні шаблонів

Кожен рівень відповідає за своє і нічого не знає про рівень нижче.

```mermaid
flowchart TD
    B["Рівень 1 · templates/base.html<br/>HTML-оболонка: head, Bootstrap, app.css<br/>блок body"]
    D["Рівень 2 · templates/layouts/dashboard.html<br/>каркас кабінету: sidebar, topbar, messages<br/>блоки topbar_title і content"]
    P1["Рівень 3 · hello_app/note_list.html"]
    P2["Рівень 3 · hello_app/note_form.html"]
    P3["Рівень 3 · hello_app/todo_detail.html"]
    L["templates/registration/login.html<br/>register.html · hello_app/index.html"]
    B --> D
    D --> P1
    D --> P2
    D --> P3
    B --> L
```

| Рівень | Файл | Що знає | Чого не знає |
|---|---|---|---|
| 1 | `templates/base.html` | це HTML-документ з Bootstrap | що таке sidebar і нотатки |
| 2 | `templates/layouts/dashboard.html` | як виглядає кабінет | що саме на сторінці |
| 3 | `hello_app/templates/hello_app/*.html` | тільки свій вміст | як намальовано меню |

Сторінки входу, реєстрації і головна-вітрина розширюють одразу `base.html`: гість ще не увійшов, sidebar йому не потрібен.

**Як Django збирає сторінку** на запит `/notes/`:

```mermaid
sequenceDiagram
    participant V as views.note_list
    participant T as Шаблонізатор Django
    participant B as Браузер
    V->>T: render('hello_app/note_list.html', context)
    T->>T: note_list.html extends layouts/dashboard.html
    T->>T: dashboard.html extends base.html
    T->>T: base.html + блоки з dashboard + блоки з note_list
    T->>B: 200 OK, одна готова HTML-сторінка
```

Де Django шукає шаблони, визначає `settings.py`:

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        ...
    },
]
```

- `DIRS` — коренева папка `templates/`: там `base.html`, `layouts/`, `components/`, `registration/`.
- `APP_DIRS: True` — папка `templates/` усередині кожного застосунку: там `hello_app/templates/hello_app/*.html`.

## 3. Рівень 1 — `base.html`

**Місце:** `templates/base.html`. Реальний файл цілком:

```html
<!DOCTYPE html>
<html lang="uk" data-bs-theme="dark">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}Notes{% endblock %} — CrispyNotes</title>

  <!-- Bootstrap 5 CDN (educational project — no npm/Vite) -->
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
        rel="stylesheet"
        integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
        crossorigin="anonymous">
  <!-- Bootstrap Icons -->
  <link rel="stylesheet"
        href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css">

  {% load static %}
  <link rel="stylesheet" href="{% static 'hello_app/css/app.css' %}">

  {% block extra_css %}{% endblock %}
</head>
<body>

  {% block body %}
    {% block content %}{% endblock %}
  {% endblock %}

  <!-- Bootstrap JS -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>

  {% block extra_js %}{% endblock %}
</body>
</html>
```

| Рядок | Навіщо |
|---|---|
| `data-bs-theme="dark"` | темна тема Bootstrap для всього сайту |
| `{% block title %}` | сторінка може підставити свій заголовок вкладки |
| `<link … bootstrap.min.css>` | Bootstrap підключено **тут і тільки тут**. Crispy CSS не підключає — він лише додає класи |
| `app.css` після Bootstrap | наші стилі перекривають Bootstrap (див. [README «Стилі проєкту»](../README.md#стилі-проєкту)) |
| `{% block body %}` з `{% block content %}` усередині | `dashboard.html` замінює весь `body`; `login.html` заповнює лише `content` |
| `extra_css`, `extra_js` | запасні місця для стилів і скриптів окремої сторінки (зараз жоден шаблон їх не заповнює) |

> **Правило:** `base.html` нічого не знає про sidebar, меню чи нотатки. Його робота — «я правильний HTML-документ з Bootstrap».

## 4. Рівень 2 — `layouts/dashboard.html`

**Місце:** `templates/layouts/dashboard.html` (197 рядків; повний файл — у [README, С12](../README.md#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти)).

Як це виглядає на екрані:

```
┌──────────┬───────────────────────────────────────────────────┐
│          │  Topbar: заголовок / пошук / користувач           │
│ Sidebar  ├───────────────────────────────────────────────────┤
│          │  повідомлення (messages)                          │
│ Бренд    │                                                   │
│ НОТАТКИ  │  ← {% block content %} — сюди сторінка            │
│ ЗАДАЧІ   │     кладе свій вміст                              │
│ записники│                                                   │
│ ТЕГИ     │                                                   │
└──────────┴───────────────────────────────────────────────────┘
```

Скелет файла (скорочено, порядок і назви блоків — як у справжньому):

```html
{% extends 'base.html' %}
{% load static %}

{% block body %}
<div class="d-flex vh-100 overflow-hidden">

  <nav id="sidebar" class="sidebar d-flex flex-column p-3" style="width: 260px; min-height: 100vh;">
    ... бренд, меню «Нотатки», «Задачі», записники, теги ...
  </nav>

  <div class="d-flex flex-column flex-grow-1 overflow-auto">

    <header class="topbar d-flex align-items-center px-4 py-2">
      <h6 class="mb-0 me-auto fw-semibold" style="color: var(--text-primary);">
        {% block topbar_title %}Нотатки{% endblock %}
      </h6>
      ... форма пошуку (GET) і меню користувача з кнопкою «Вийти» (POST) ...
    </header>

    {% if messages %} ... алерти ... {% endif %}

    <main class="flex-grow-1 p-4 overflow-auto">
      {% block content %}{% endblock %}
    </main>

  </div>
</div>
{% endblock %}
```

Сторінці лишається два «слоти»: `topbar_title` (заголовок у верхній панелі) і `content` (усе інше).

### Як меню знає, яка сторінка відкрита

```html
<a href="{% url 'hello_app:note_list' %}"
   class="nav-link {% if request.resolver_match.url_name == 'note_list' %}active{% endif %}">
```

`request.resolver_match.url_name` — назва маршруту, який зараз спрацював (`name='note_list'` у `urls.py`).
View нічого для цього не передає: змінну `request` у шаблон кладе стандартний context processor Django.
Для груп сторінок перевірка ширша: `{% if 'todo' in request.resolver_match.url_name %}` спрацює і на `todo_list`, і на `todo_detail`.

### Дві форми у верхній панелі

| Форма | Метод | Чому так |
|---|---|---|
| Пошук нотаток | `method="get"`, `action` → `note_list` | пошук нічого не змінює; запит видно в адресі (`/notes/?q=план`), CSRF не потрібен |
| «Вийти» | `method="post"`, `action="{% url 'logout' %}"` + `{% csrf_token %}` | вихід змінює стан (сесію), тому тільки POST. З Django 5 вихід через GET не працює |

Обидві написані руками, без crispy: одне поле і кнопка — тут crispy нічого не спрощує.

## 5. Рівень 3 — сторінки

**Місце:** `hello_app/templates/hello_app/`.

Сторінка пише тільки своє. Ось уся `note_form.html` без коментаря (реальний файл):

```html
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row justify-content-center">
  <div class="col-xl-6 col-lg-8">
    <div class="card shadow-sm">
      <div class="card-header bg-primary text-white">
        <h6 class="mb-0"><i class="bi bi-journal-plus me-2"></i>{{ title }}</h6>
      </div>
      <div class="card-body p-4">
        {% crispy form %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

Початок `note_list.html` — заголовок залежить від фільтра:

```html
{% extends 'layouts/dashboard.html' %}
{% load static %}

{% block topbar_title %}
  {% if active_notebook %}{{ active_notebook.title }}
  {% elif active_tag %}#{{ active_tag.name }}
  {% elif search %}Пошук: "{{ search }}"
  {% else %}Всі нотатки{% endif %}
{% endblock %}

{% block content %}
...
{% endblock %}
```

| | Без наслідування | З трьома рівнями |
|---|---|---|
| Нова сторінка | скопіювати весь HTML | `{% extends %}` + два блоки |
| Зміна меню | правити всі файли | тільки `dashboard.html` |
| Bootstrap CDN | у кожному файлі | тільки `base.html` |

> `{% load … %}` **не успадковується**. Хоч `dashboard.html` і має `{% load static %}`, сторінка, якій потрібен
> тег `{% crispy %}`, сама пише `{% load crispy_forms_tags %}`. Інакше:
> `TemplateSyntaxError: Invalid block tag on line 1: 'crispy', expected 'endblock'. Did you forget to register or load this tag?`

## 6. Sidebar і context processor

### Проблема

Записники й теги в sidebar потрібні на **кожній** сторінці кабінету. Якби їх передавала кожна view, вийшло б так:

```python
def notebook_list(request):
    notebooks = selectors.get_user_notebooks(request.user)
    return render(request, 'hello_app/notebook_list.html', {
        'notebooks': notebooks,
        'sidebar_notebooks': selectors.get_user_notebooks(request.user),
        'sidebar_tags': selectors.get_user_tags(request.user),
    })
```

І так у кожній із 32 view проєкту. Забув в одній — sidebar на цій сторінці порожній.

### Рішення

**Context processor** — функція, яку Django викликає для кожного `render()` і чий словник додає до контексту будь-якого шаблону.

`hello_app/context_processors.py` (реальний код):

```python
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
```

Реєстрація в `settings.py` — останній рядок списку:

```python
"context_processors": [
    "django.template.context_processors.debug",
    "django.template.context_processors.request",
    "django.contrib.auth.context_processors.auth",
    "django.contrib.messages.context_processors.messages",
    "hello_app.context_processors.sidebar_context",
],
```

Використання в `dashboard.html` — змінні просто є, view їх не передавала:

```html
{% for nb in sidebar_notebooks %}
  <a href="{% url 'hello_app:note_list' %}?notebook={{ nb.pk }}" ...>
```

| Ключ | Звідки | Де видно |
|---|---|---|
| `sidebar_notebooks` | `selectors.get_user_notebooks(user)` — з лічильником `note_count` | список записників у sidebar |
| `sidebar_tags` | `selectors.get_user_tags(user)` | кольорові мітки тегів |
| `sidebar_todo_count` | `selectors.get_sidebar_counts(user)['todo']` | число біля «Список справ» |
| `sidebar_shopping_count` | `selectors.get_sidebar_counts(user)['shopping']` | число біля «Покупки» |

**Три речі, які варто помітити:**

1. **Гість отримує порожні значення**, а не помилку: для `AnonymousUser` запити не виконуються.
2. **`try/except OperationalError`.** Процесор працює на кожному запиті. Якщо таблиці ще немає
   (забув `migrate`), без цього захисту впала б **кожна** сторінка. З ним лічильники просто дорівнюють 0.
3. **Це коштує запитів на кожній сторінці.** Тому selectors тут рахують лічильники через `annotate`, а не циклом.

> **Так було → так стало.** Раніше процесор рахував два лічильники сам, запитами `TodoList.objects…` і
> `ShoppingList.objects…` — в обхід `selectors.py`. Це виправлено: тепер обидва числа дає один селектор
> `get_sidebar_counts(user)`, а процесор у базу сам не ходить. Детальніше — у
> [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md#8-так-було--так-стало-views-не-ходять-у-базу).

Тест, який це перевіряє, — `SidebarContextTests.test_sidebar_is_in_every_page` у `hello_app/tests.py`.

## 7. Повідомлення Django → алерти Bootstrap

View після успішної дії пише повідомлення і робить redirect:

```python
messages.success(request, f'✅ Нотатку "{note.title}" створено!')
return redirect('hello_app:note_detail', pk=note.pk)
```

`dashboard.html` показує його на **наступній** сторінці — один раз:

```html
{% if messages %}
<div class="px-4 pt-3">
  {% for message in messages %}
  <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
    {{ message }}
    <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
  </div>
  {% endfor %}
</div>
{% endif %}
```

Щоб `message.tags` збігався з назвами класів Bootstrap, у `settings.py` є словник:

```python
MESSAGE_TAGS = {
    messages_constants.DEBUG:   'secondary',
    messages_constants.INFO:    'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR:   'danger',
}
```

Без нього `messages.error(...)` дав би клас `alert-error`, якого в Bootstrap немає (там `alert-danger`).

## 8. Компоненти для `{% include %}`

**Місце:** `templates/components/`. Три маленькі шаблони, які можна вставити в будь-яку сторінку.

> **Стан у проєкті:** це **заготовки**. Жодна сторінка їх зараз не підключає: порожній стан і підтвердження
> видалення на сторінках написані прямо в шаблоні, а пагінації в view ще немає.
> Як підключити — написано в коментарі вгорі кожного файла. Повні файли — у [README, С12](../README.md#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти).

### `components/empty_state.html` — «тут поки нічого немає»

| Параметр | Що це | Якщо не передати |
|---|---|---|
| `icon` | назва іконки Bootstrap Icons **без** `bi-` | `inbox` |
| `title` | заголовок | «Нічого не знайдено» |
| `description` | пояснення | абзацу не буде |
| `cta_url`, `cta_label` | кнопка дії | кнопки не буде; текст кнопки — «Додати» |

```html
{% include 'components/empty_state.html' with icon="journal-text" title="Нотаток поки немає" description="Створи першу нотатку, щоб почати" cta_url=note_create_url cta_label="Створити нотатку" %}
```

Тіло компонента:

```html
<div class="text-center py-5">
  <i class="bi bi-{{ icon|default:'inbox' }} display-1 text-muted"></i>
  <h5 class="mt-3 text-muted">{{ title|default:"Нічого не знайдено" }}</h5>
  {% if description %}
  <p class="text-muted">{{ description }}</p>
  {% endif %}
  {% if cta_url %}
  <a href="{{ cta_url }}" class="btn btn-primary mt-2">
    <i class="bi bi-plus-lg me-1"></i>{{ cta_label|default:"Додати" }}
  </a>
  {% endif %}
</div>
```

> У `{% include … with … %}` не можна викликати `{% url %}`. Адресу готує view і кладе в контекст
> (`note_create_url`), або компонент підключають усередині `{% url '…' as note_create_url %}`.
> І сам тег `{% include %}` має бути в одному рядку: Django не дозволяє переносити теги.

### `components/pagination.html` — номери сторінок

Потребує `page_obj` — об'єкт сторінки з `Paginator.get_page()`:

```html
{% include 'components/pagination.html' with page_obj=page_obj %}
```

Що він уміє (на відміну від найпростішої пагінації):

- якщо сторінка одна — не малює нічого (`{% if page_obj.has_other_pages %}`);
- показує лише сусідні номери (поточна ± 2), а не всі 200;
- **зберігає фільтри**: до `?page=3` дописує решту параметрів запиту (`&q=план&tag=2`), щоб пошук не скидався:

```html
<a class="page-link" href="?page={{ num }}{% for key, value in request.GET.items %}{% if key != 'page' %}&{{ key }}={{ value }}{% endif %}{% endfor %}">{{ num }}</a>
```

### `components/confirm_modal.html` — «Точно видалити?»

| Параметр | Що це |
|---|---|
| `modal_id` | унікальна назва; вікно отримає `id="<modal_id>Modal"` |
| `title`, `body` | заголовок і текст (є типові значення) |
| `form_action` | адреса, куди піде POST на видалення |

```html
{% include 'components/confirm_modal.html' with modal_id="deleteNote" title="Видалити нотатку?" body="Цю дію неможливо скасувати." form_action=delete_url %}
```

Кнопка, що відкриває вікно:

```html
<button data-bs-toggle="modal" data-bs-target="#deleteNoteModal">Видалити</button>
```

Усередині вікна — справжня форма з `method="post"` і `{% csrf_token %}`: видалення змінює дані, тому тільки POST.

## 9. Де шукати, якщо…

| Хочу… | Файл |
|---|---|
| додати пункт у бічне меню | `templates/layouts/dashboard.html` |
| змінити версію Bootstrap або підключити свій CSS | `templates/base.html` |
| показати в sidebar ще одні дані | `hello_app/context_processors.py` (+ selector) |
| змінити кольори алертів | `MESSAGE_TAGS` у `hello_project/settings.py` |
| змінити вигляд сторінки входу | `templates/registration/login.html` |
| змінити вміст однієї сторінки | `hello_app/templates/hello_app/<сторінка>.html` |
| змінити кольори темної теми | `hello_app/static/hello_app/css/app.css`, блок `:root` |

## Що читати далі

- Django-книга: [наслідування шаблонів](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/template_inheritance/) · [dashboard](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/dashboard_architecture/) · [context processor](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/context_processor/) · [просунуті шаблони](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/)
- Презентація [«Карта проєкту CrispyNotes»](../../Карта%20проєкту%20CrispyNotes.html)
