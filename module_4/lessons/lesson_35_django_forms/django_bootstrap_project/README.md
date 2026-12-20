# Bootstrap Notes — Красиві нотатки на Django + Bootstrap 5

Покрокова інструкція для студентів.
Ми перетворимо простий Django-проєкт (із голим HTML) на повноцінний Bootstrap 5-додаток
із **Navbar, картками, формами, алертами і адмін-панеллю**.

> **Попередні знання:**
> Цей проєкт — продовження `hello_project` з уроку 34 (`module_4/lessons/lesson_34_django_intro/hello_project`).
> Django-книга: маршрут [Zero to Hero](https://nikoriakviktor.github.io/notes_chat_app/tutorials/), цей проєкт — [крок 2: ModelForm і CRUD](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/modelform_and_crud/).
> Ти вже маєш розуміти: що таке View, URL, Model, Template.
> Якщо ні — спочатку пройди урок 34 курсу: `module_4/lessons/lesson_34_django_intro/hello_project`.

---

## Коротко про проєкт

Урок 35, рефакторинг 1 з 2: сайт нотаток з уроку 34 отримує вигляд і форми. Другий рефакторинг —
[`crispy_notes_project`](../crispy_notes_project/) (той самий урок). Розбір уроку в книзі курсу:
[урок 35 «Django: forms, HTML practice»](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_35/).

- [Що змінилось порівняно з hello_project (урок 34)](#що-змінилось-порівняно-з-hello_project-урок-34)
- [Карта коду](#карта-коду)
- [Запуск крок за кроком](#покрокові-інструкції) — кроки 1–7 нижче
- [Що відкрити](#що-відкрити)

### Що змінилось порівняно з hello_project (урок 34)

| Що | Урок 34 (`hello_project`) | Урок 35 (`django_bootstrap_project`) | Навіщо |
|---|---|---|---|
| Нотатки на сайті | лише список `/notes/` | повний CRUD: список, деталь, створення, редагування, видалення | користувачу не потрібна адмінка, щоб працювати з нотатками |
| Форма | немає | `hello_app/forms.py` — `NoteForm(ModelForm)` з Bootstrap-класами у `widgets` | Django сам перевіряє дані (`is_valid()`) і показує помилки біля полів |
| Після POST | — | redirect + flash-повідомлення (`messages`) — патерн PRG | F5 після збереження не створює дублікат |
| Шаблони | один `note_list.html` з голим HTML | `base.html` (Bootstrap 5 з CDN, navbar, алерти) + 4 сторінки через `{% extends %}` | спільний каркас пишемо один раз |
| Адмінка | стандартна | `django-unfold` (Tailwind), `NoteAdmin` з пошуком і фільтром за датою | зручніша адмінка без власного HTML |
| Налагодження | — | `django-debug-toolbar` (панель SQL праворуч) | видно, скільки запитів до бази робить сторінка |
| Модель `Note` | `title`, `content`, `is_pinned`, `priority`, `created_at` | `title`, `content`, `created_at` — фокус уроку на формах і шаблонах | `is_pinned` і `priority` повертаються в `crispy_notes_project` |
| Тести | 3 | 8: валідація форми, PRG, 404, видалення лише POST, CSRF | форма — новий вхід даних, його треба перевіряти |

### Карта коду

| Файл | Роль |
|---|---|
| `hello_project/settings.py` | `unfold` перед `django.contrib.admin`, `django_bootstrap5`, `debug_toolbar`, `MESSAGE_TAGS` → класи Bootstrap-алертів |
| `hello_project/urls.py` | `admin/`, застосунок `hello_app` (namespace `hello_app`), маршрути Debug Toolbar |
| `hello_app/models.py` | модель `Note` |
| `hello_app/forms.py` | `NoteForm` — поля `title`, `content`, Bootstrap-класи у віджетах |
| `hello_app/views.py` | `index`, `note_list`, `note_detail`, `note_create`, `note_edit`, `note_delete` (GET — підтвердження, POST — видалення) |
| `hello_app/urls.py` | `/`, `/notes/`, `/notes/new/`, `/notes/<pk>/`, `/notes/<pk>/edit/`, `/notes/<pk>/delete/` |
| `hello_app/admin.py` | Unfold-адмінка: `NoteAdmin`, перереєстровані `User` і `Group` |
| `hello_app/templates/hello_app/base.html` | каркас сторінки: Bootstrap CDN, navbar, flash-повідомлення, footer |
| `hello_app/templates/hello_app/note_*.html` | список (картки), деталь, форма, підтвердження видалення |
| `hello_app/tests.py` | 8 тестів форм і views |
| `requirements.txt` | Django 5.2, django-debug-toolbar, django-bootstrap5, django-unfold |

### Що відкрити

Після кроків 1–7 (`python manage.py runserver`):

| Адреса | Що там | Що спробувати |
|---|---|---|
| http://127.0.0.1:8000/notes/ | список нотаток — Bootstrap-картки | Звузь вікно браузера: картки перестроюються 3 → 2 → 1 в ряд |
| http://127.0.0.1:8000/notes/new/ | форма створення | Надішли порожній заголовок — помилка під полем, введене не зникає; потім збережи — зелений алерт і redirect |
| http://127.0.0.1:8000/notes/1/ | деталь нотатки | Відкрий неіснуючий id (наприклад `/notes/999/`) — 404 |
| http://127.0.0.1:8000/notes/1/edit/ | редагування | Зміни заголовок — після збереження потрапиш на деталь з алертом «оновлено» |
| http://127.0.0.1:8000/notes/1/delete/ | підтвердження видалення | GET лише питає; видаляє тільки кнопка (POST) |
| http://127.0.0.1:8000/admin/ | адмінка Unfold | Пошук за початком заголовка, фільтр за датою |
| http://127.0.0.1:8000/ | «Hello, Django!» з уроку 34 | — |

Праворуч на кожній сторінці — Django Debug Toolbar: вкладка SQL показує запити до бази.
API і Swagger тут немає — JSON API з'явиться в уроці 36.

---

## Спершу: від HTML і CSS до Bootstrap (25 хвилин)

Перед фазами А–З відкрий у браузері презентацію **`../Як працює Bootstrap.html`** (папка уроку 35, працює офлайн, ← → для навігації).
Вона йде від основ до Bootstrap: **дизайн** (що головне, ескіз коробками) → **HTML** (дерево, правильні теги, block/inline, `class`) → **CSS** (правило, box model, flexbox, media query — сторінку нотаток пишемо руками) → **Bootstrap** як той самий CSS, тільки готовий. Основи в книзі: [HTML](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/html_basics_full/), [CSS](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/css_basics_full/), [дизайн](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/design_foundations_full/).

Інші презентації уроку — для наступного проєкту, [`crispy_notes_project`](../crispy_notes_project/):

- **`../Карта проєкту CrispyNotes.html`** — увесь наступний проєкт на одному малюнку: частини і що між ними передається.
- **`../Як працює Crispy.html`** — як ручна Bootstrap-розмітка форми з цього проєкту стає одним тегом `{% crispy form %}`.
- **`../Селектори і сервіси.html`** — куди йдуть дані після форми: хто читає базу, хто її змінює.

Далі — те, без чого класи в цьому проєкті виглядають магією:

| Ідея | Що побачиш у презентації | Де в коді проєкту |
|---|---|---|
| Сторінка — коробки в коробках | клікаєш коробку — бачиш її клас | `base.html`: `navbar`, `container`; `note_list.html`: `row`, `col`, `card` |
| 12 колонок — лінійка | `col-4 + col-4 + col-4 = 12`, `7 + 7` → перенос | `note_form.html`: `col-12 col-md-8 col-lg-6` |
| `container → row → col → вміст` | червона лінія: що буде, якщо пропустити `col` | `note_list.html`, `note_form.html` |
| `md` = «від 768px і ширше» | тягнеш ширину — картки 1 → 2 → 3 в ряд | `row-cols-1 row-cols-md-2 row-cols-lg-3` |
| Хто що робить | крок за кроком: view → context → шаблон → HTML → CSS у браузері → пікселі | `views.note_list` не знає про колонки |
| Розбір шаблону | клік на рядок `note_list.html` ↔ коробка на екрані | `hello_app/templates/hello_app/note_list.html` |

Теорія з живими прикладами (справжній Bootstrap, повзунок ширини, редагований HTML): [книга, розділ Bootstrap 5, §1–6](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#designer).

## Навчальна карта

На кожному кроці ти читатимеш відповідний теоретичний файл.
Ось зв'язок кроків з документацією:

| Крок | Що робимо | Читай теорію |
|------|-----------|--------------|
| А | HTML-структура, `<!DOCTYPE>`, семантика | [HTML_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/html_basics_full/) §0–5 |
| Б | Підключення Bootstrap CDN | [BOOTSTRAP_5.md §0](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#what) — що таке Bootstrap, [BOOTSTRAP_5.md §7](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#setup) — підключення |
| В | `base.html` — Template Inheritance, Sticky Footer | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §3–5, CSS_BASICS.md §9 |
| Г | Navbar + Grid | [BOOTSTRAP_5.md §1](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#designer) коробки, [BOOTSTRAP_5.md §2](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#grid) сітка, [BOOTSTRAP_5.md §9](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#components) Navbar |
| Д | Card Grid для нотаток | [BOOTSTRAP_5.md §3](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#breakpoints) breakpoints, [BOOTSTRAP_5.md §6](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#project-map) розбір `note_list.html` |
| Е | Форми + django-bootstrap5 | [BOOTSTRAP_5.md §6](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#project-map) розбір `note_form.html`, §11 Форми, [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §7 |
| Ж | Django Messages → Bootstrap Alerts | [BOOTSTRAP_5.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/) §12 Alerts |
| З | Modal — підтвердження видалення | [BOOTSTRAP_5.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/) §13 Modal |
| И | Django Debug Toolbar | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §9 |
| І | Unfold Admin — Tailwind-стилізований адмін | [DJANGO_ADMIN_UNFOLD.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_unfold_full/) §2, §7 |

---

## Що ти отримаєш в результаті

```
http://localhost:8000/             →  Hello, Django! (з уроку 34)
http://localhost:8000/notes/       →  Список нотаток — Bootstrap Cards
http://localhost:8000/notes/new/   →  Форма створення — Bootstrap Form
http://localhost:8000/notes/1/     →  Деталь нотатки
http://localhost:8000/notes/1/edit/ →  Форма редагування
http://localhost:8000/notes/1/delete/ →  Видалення з Modal
http://localhost:8000/admin/       →  Django Admin з кастомним ModelAdmin
```

---

## Кінцева структура проєкту

```
django_bootstrap_project/        ← ти зараз тут
├── venv/                        ← virtual environment (не чіпай)
├── db.sqlite3                   ← SQLite БД (з'явиться після migrate)
├── manage.py
├── requirements.txt             ← Django + Bootstrap + Debug Toolbar
├── hello_project/               ← пакет налаштувань
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── hello_app/                   ← наш додаток
    ├── admin.py                 ← NoteAdmin з list_display, search
    ├── models.py                ← Note модель (вже є)
    ├── views.py                 ← CRUD views
    ├── urls.py                  ← маршрути
    ├── forms.py                 ← NoteForm (створимо)
    ├── migrations/
    └── templates/
        ├── base.html            ← Bootstrap CDN, Navbar (створимо)
        └── hello_app/
            ├── note_list.html   ← Cards Grid (вже є — покращимо)
            ├── note_detail.html ← Деталь нотатки (створимо)
            ├── note_form.html   ← Форма створення/редагування (створимо)
            └── note_confirm_delete.html  ← Видалення (створимо)
```

---

## Покрокові інструкції

> **Усі команди виконуються з папки `django_bootstrap_project/`**
>
> Перевір де ти знаходишся: `pwd` (Linux/Mac) або `cd` (Windows)

---

### Крок 1 — Відкрий термінал у цій папці

**PyCharm:**
`View → Tool Windows → Terminal` — відкриє термінал вже в папці проєкту.

**Звичайний термінал** (з кореня репозиторію):
```
cd module_4\lessons\lesson_35_django_forms\django_bootstrap_project
```

---

### Крок 2 — Створи virtual environment

```bash
python -m venv venv
```

---

### Крок 3 — Активуй virtual environment

> Активувати потрібно **кожного разу** коли відкриваєш новий термінал!

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
venv\Scripts\Activate.ps1
```

**Linux / Mac:**
```bash
source venv/bin/activate
```

Після активації в рядку терміналу з'явиться `(venv)`.

---

### Крок 4 — Встанови залежності

Онови pip:

```
python -m pip install --upgrade pip
```

Встанови залежності:

```
pip install -r requirements.txt
```

Що встановиться (з `requirements.txt`):

| Пакет | Навіщо |
|-------|--------|
| `Django>=5.2,<6` | Веб-фреймворк |
| `django-debug-toolbar>=4.0` | SQL-панель для дебагу |
| `django-bootstrap5>=24.0` | Bootstrap 5 для Django Forms |
| `django-unfold>=0.40` | Tailwind-стилізований Django Admin |

Перевір:
```
python -m django --version
```

Має показати `5.2.x`.

---

### Крок 5 — Застосуй міграції

```bash
python manage.py migrate
```

У базі `db.sqlite3` створиться таблиця `hello_app_note` (вже описана в `models.py`)
та всі стандартні Django-таблиці (`auth_user`, `django_session` тощо).

> **Теорія:** [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §0 —
> Django SSR lifecycle і де знаходиться модель у MVT.

---

### Крок 6 — Створи адміністратора

```bash
python manage.py createsuperuser

```

```
Username: admin
Email: (Enter — пропустити)
Password: ****
```

---

### Крок 7 — Перевір що базовий проєкт працює

```bash
python manage.py runserver
```

| URL | Результат |
|-----|-----------|
| http://localhost:8000/notes/ | Список нотаток (голий HTML, без Bootstrap) |
| http://localhost:8000/admin/ | Адмін-панель |

Додай кілька нотаток через адмін — вони з'являться на `/notes/`.

**Зупини сервер:** `Ctrl + C`

> Сторінка `/notes/` поки виглядає просто. Наша мета — зробити її красивою.
> Ось що ми зробимо далі.

---

## Фаза А — Розуміємо наявний код

> **Теорія перед початком:**
> Прочитай [HTML_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/html_basics_full/) §0–3 —
> як браузер читає HTML, DOM pipeline, базова структура документа.

### Що вже є у проєкті

**`hello_app/models.py`** — модель `Note`:

```python
class Note(models.Model):
    title = models.CharField(max_length=200, verbose_name='Заголовок')
    content = models.TextField(blank=True, verbose_name='Текст')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Створено')

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = 'Нотатка'
        verbose_name_plural = 'Нотатки'
        ordering = ['-created_at']
```

**`hello_app/views.py`** — view для списку:
```python
def note_list(request):
    notes = Note.objects.all()
    return render(request, 'hello_app/note_list.html', {'notes': notes})
```

**`hello_app/templates/hello_app/note_list.html`** — простий HTML без Bootstrap:
```html
<!DOCTYPE html>
<html lang="uk">
...
{% for note in notes %}
<div class="note">
    <h2>{{ note.title }}</h2>
    ...
</div>
{% endfor %}
```

Ми повністю перепишемо шаблони і додамо нові. Код `models.py` і `views.py` розширимо.

---

## Фаза Б — Підключення Bootstrap 5

> **Теорія:**
> Прочитай [BOOTSTRAP_5.md §0](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#what) і [BOOTSTRAP_5.md §7](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#setup) —
> навіщо Bootstrap, Mobile First філософія, як підключати через CDN.
> Прочитай [CSS_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/css_basics_full/) §0 —
> CSS Rendering Pipeline, щоб розуміти чому Bootstrap CSS підключається в `<head>`.

### Крок Б1 — Оновлення settings.py

Відкрий `hello_project/settings.py` і внеси ці зміни:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django_bootstrap5',         # ← ДОДАЙ (Bootstrap 5 для форм)
    'debug_toolbar',             # ← ДОДАЙ (SQL debugger)
    'hello_app',
]

MIDDLEWARE = [
    'debug_toolbar.middleware.DebugToolbarMiddleware',  # ← ДОДАЙ ПЕРШИМ
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# В кінці файлу додай:
INTERNAL_IPS = ['127.0.0.1']

# Bootstrap 5 messages integration
from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG:   'secondary',
    messages.INFO:    'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR:   'danger',
}
```

> **Що таке `MESSAGE_TAGS`?**
> Django Messages (флеш-повідомлення після POST) мають свої рівні: `success`, `error`, тощо.
> Bootstrap Alert використовує `alert-success`, `alert-danger`.
> `MESSAGE_TAGS` робить маппінг між ними.
> Докладніше: [BOOTSTRAP_5.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/) §12 — Bootstrap Alerts.

### Крок Б2 — Оновлення urls.py

Відкрий `hello_project/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include
from debug_toolbar.toolbar import debug_toolbar_urls

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('hello_app.urls', namespace='hello_app')),
] + debug_toolbar_urls()
```

---

## Фаза В — Створення base.html

> **Теорія:**
> Прочитай [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §3–5 —
> Template Inheritance, `{% extends %}`, `{% block %}`.
> Прочитай [BOOTSTRAP_5.md §9](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#components) — Navbar компонент.

Django шукає шаблони в `<app>/templates/`.
Створимо `base.html` **за межами** `hello_app/templates/hello_app/` —
в `hello_app/templates/` напряму, щоб він був доступний глобально.

### Крок В1 — Структура папок шаблонів

```
hello_app/templates/
├── base.html                    ← НОВИЙ — Bootstrap shell для всіх сторінок
└── hello_app/
    ├── note_list.html           ← вже є — будемо переписувати
    ├── note_detail.html         ← НОВИЙ
    ├── note_form.html           ← НОВИЙ
    └── note_confirm_delete.html ← НОВИЙ
```

### Крок В2 — Створи `hello_app/templates/base.html`

```html
<!DOCTYPE html>
<html lang="uk">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Bootstrap Notes{% endblock %}</title>

    <!--
        Bootstrap 5 CSS — підключаємо в <head>.
        Чому: браузер читає CSS перед рендерингом тіла сторінки.
        Якщо підключити в кінці — буде "flash of unstyled content".
        Теорія: CSS_BASICS.md §0 — Rendering Pipeline.
    -->
    <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css"
          integrity="sha384-QWTKZyjpPEjISv5WaRU9OFeRpok6YctnYmDr5pNlyT2bRjXh0JMhjY6hW+ALEwIH"
          crossorigin="anonymous">

    <!-- Bootstrap Icons — окрема бібліотека іконок -->
    <link rel="stylesheet"
          href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css">

    <!-- Слот для додаткового CSS на конкретних сторінках -->
    {% block extra_css %}{% endblock %}
</head>
<body class="bg-light d-flex flex-column min-vh-100">
<!--
    Sticky Footer — три Bootstrap класи вирішують проблему «підвисання» футера.
    d-flex flex-column — body стає вертикальним flex-контейнером.
    min-vh-100 — body завжди займає мінімум 100% висоти вікна.
    flex-grow-1 на <main> нижче — main забирає весь вільний простір між nav і footer.
    Теорія: CSS_BASICS.md §9 — Flexbox, Bootstrap §3 — Utility Classes.
-->

    <!--
        NAVBAR — компонент навігації Bootstrap.
        navbar-expand-lg: на великих екранах горизонтальний, на малих — гамбургер.
        Теорія: BOOTSTRAP_5.md §5 — Navbar, Responsive collapse.
    -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark shadow-sm">
        <div class="container">

            <!-- Brand — назва сайту / логотип -->
            <a class="navbar-brand fw-bold" href="{% url 'hello_app:note_list' %}">
                <i class="bi bi-journal-text me-2"></i>Bootstrap Notes
            </a>

            <!-- Кнопка гамбургер для мобільних (xs/sm/md) -->
            <button class="navbar-toggler" type="button"
                    data-bs-toggle="collapse"
                    data-bs-target="#navbarNav"
                    aria-controls="navbarNav"
                    aria-expanded="false"
                    aria-label="Відкрити меню">
                <span class="navbar-toggler-icon"></span>
            </button>

            <!-- Навігаційні посилання (ховаються на мобільних) -->
            <div class="collapse navbar-collapse" id="navbarNav">
                <ul class="navbar-nav me-auto">
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'hello_app:note_list' %}">
                            <i class="bi bi-list-ul me-1"></i>Всі нотатки
                        </a>
                    </li>
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'hello_app:note_create' %}">
                            <i class="bi bi-plus-circle me-1"></i>Нова нотатка
                        </a>
                    </li>
                </ul>
                <ul class="navbar-nav">
                    <li class="nav-item">
                        <a class="nav-link" href="{% url 'admin:index' %}">
                            <i class="bi bi-gear me-1"></i>Адмін
                        </a>
                    </li>
                </ul>
            </div>

        </div>
    </nav>

    <!-- Основний вміст — flex-grow-1 розтягує main між navbar і footer -->
    <main class="container my-4 flex-grow-1">

        <!--
            Django Messages → Bootstrap Alerts.
            messages — Context Processor що автоматично доступний у всіх шаблонах.
            message.tags → 'success'/'danger'/'warning' (маппінг з MESSAGE_TAGS у settings.py).
            Теорія: BOOTSTRAP_5.md §4 — Alert, DJANGO_TEMPLATES_BOOTSTRAP.md §8 — Bootstrap Forms.
        -->
        {% if messages %}
            {% for message in messages %}
            <div class="alert alert-{{ message.tags }} alert-dismissible fade show" role="alert">
                <i class="bi bi-{% if message.tags == 'success' %}check-circle{% elif message.tags == 'danger' %}exclamation-triangle{% else %}info-circle{% endif %} me-2"></i>
                {{ message }}
                <button type="button" class="btn-close" data-bs-dismiss="alert"
                        aria-label="Закрити"></button>
            </div>
            {% endfor %}
        {% endif %}

        <!--
    Слот для вмісту конкретної сторінки.
    Кожна дочірня сторінка вставляє сюди свій контент.
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §4 — Template Inheritance.
         -->
        {% block content %}{% endblock %}

    </main>

    <!-- Footer -->
    <footer class="bg-dark text-center text-white-50 py-3 mt-5">
        <small>Bootstrap Notes &copy; 2026 — навчальний проєкт</small>
    </footer>

    <!--
        Bootstrap JS Bundle (включає Popper.js).
        defer — завантажується після HTML.
        Навіщо: Modal, Navbar collapse, Toast потребують JS.
        Теорія: BOOTSTRAP_5.md §8 — Bootstrap JS Architecture.
    -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"
            integrity="sha384-YvpcrYf0tY3lHB60NNkmXc5s9fDVZLESaAA55NDzOxhy9GkcIdslK1eN7N6jIeHz"
            crossorigin="anonymous" defer></script>

    <!-- Слот для JS конкретних сторінок -->
    {% block extra_js %}{% endblock %}

</body>
</html>
```

> **Ключова ідея `base.html`:**
> Один файл містить Bootstrap CDN, Navbar, Footer, Messages.
> Всі інші шаблони пишуть лише `{% extends 'base.html' %}` і заповнюють `{% block content %}`.
> Зміна Navbar або Footer в **одному місці** — автоматично скрізь.

### Крок В3 — Sticky Footer (футер завжди внизу)

**Проблема:** якщо на сторінці мало контенту (наприклад, 1–2 нотатки або порожній список),
футер «зависає» посередині сторінки, а нижче нього — порожній фон.

**Причина:** за замовчуванням `<body>` має висоту рівно стільки, скільки займає його вміст.
Коли вміст менший за висоту вікна — тіло закінчується, футер іде після нього, а решта вікна — пустий фон.

**Рішення — Sticky Footer через Bootstrap Flexbox:**

```html
<!-- БУЛО: -->
<body class="bg-light">
    ...
    <main class="container my-4">

<!-- СТАЛО: -->
<body class="bg-light d-flex flex-column min-vh-100">
    ...
    <main class="container my-4 flex-grow-1">
```

**Що роблять ці класи:**

| Клас | Де | Що робить |
|------|----|-----------|
| `d-flex` | `<body>` | Перетворює body на flex-контейнер |
| `flex-column` | `<body>` | Flex-напрямок: вертикально (navbar → main → footer) |
| `min-vh-100` | `<body>` | Body займає мінімум 100% висоти вікна (`100vh`) |
| `flex-grow-1` | `<main>` | Main розтягується на весь вільний простір між navbar і footer |

**Візуальна схема:**

```
┌────────────────────── body (min-vh-100) ──────────────────────┐
│  <nav>        — фіксована висота                              │
│  <main>       — flex-grow-1: займає все що залишилось  ↕↕↕   │
│  <footer>     — фіксована висота, завжди внизу                │
└───────────────────────────────────────────────────────────────┘
```

> **Теорія:** CSS_BASICS.md §9 — Flexbox: `flex-direction`, `flex-grow`, `min-height`.
> Це стандартний патерн для будь-якого сайту де футер має бути внизу сторінки.

---

## Фаза Г — Список нотаток з Bootstrap Cards

> **Теорія:**
> Прочитай [BOOTSTRAP_5.md §2](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#grid)–3 — сітка і breakpoints, [BOOTSTRAP_5.md §6](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#project-map) — розбір цього шаблону: `row-cols-*`, `h-100`.
> Прочитай [CSS_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/css_basics_full/) §9–10 — Flexbox та Grid (Bootstrap побудований на них).

### Крок Г1 — Перепиши `hello_app/templates/hello_app/note_list.html`

```html
{% extends 'hello_app/base.html' %}
{% load django_bootstrap5 %}

{% block title %}Мої нотатки — Bootstrap Notes{% endblock %}

{% block content %}

<!--
    Page Header.
    Тут показуємо заголовок сторінки, кількість нотаток
    і кнопку створення нової нотатки.
-->
<div class="d-flex justify-content-between align-items-center mb-4">
    <div>
        <h1 class="h2 mb-1">
            <i class="bi bi-journal-text me-2 text-primary"></i>
            Мої нотатки
        </h1>

        <!--
            Фільтр length рахує кількість елементів у списку notes.
            Не пишемо тут Django-синтаксис у фігурних дужках, бо HTML-коментарі
            все одно обробляються Django template engine.
        -->
        <p class="text-muted mb-0">
            {{ notes|length }} нотаток
        </p>
    </div>

    <a href="{% url 'hello_app:note_create' %}" class="btn btn-primary">
        <i class="bi bi-plus-lg me-1"></i>
        Нова нотатка
    </a>
</div>

<!--
    Умова: якщо список notes не порожній, показуємо сітку карток.
    Якщо список порожній, нижче буде показано Empty State.
-->
{% if notes %}

    <!--
        Bootstrap Grid:
        row-cols-1 — одна колонка на малих екранах;
        row-cols-md-2 — дві колонки на середніх екранах;
        row-cols-lg-3 — три колонки на великих екранах;
        g-4 — відступи між картками.
    -->
    <div class="row row-cols-1 row-cols-md-2 row-cols-lg-3 g-4">

        <!--
            Нижче починається цикл по нотатках.
            Кожна нотатка рендериться як окрема Bootstrap Card.
            ВАЖЛИВО: не писати Django for-тег у цьому коментарі.
        -->
        {% for note in notes %}
        <div class="col">

            <!--
                Card — компонент Bootstrap для окремої нотатки.
                h-100 робить картки однакової висоти в межах рядка.
                shadow-sm додає легку тінь.
            -->
            <div class="card h-100 shadow-sm">

                <div class="card-body">

                    <!--
                        Назва нотатки є посиланням на сторінку деталей.
                    -->
                    <h5 class="card-title">
                        <a href="{% url 'hello_app:note_detail' pk=note.pk %}"
                           class="text-decoration-none text-dark">
                            {{ note.title }}
                        </a>
                    </h5>

                    <!--
                        Якщо в нотатки є content, показуємо короткий preview.
                        truncatechars обрізає довгий текст до заданої кількості символів.
                    -->
                    {% if note.content %}
                    <p class="card-text text-muted small">
                        {{ note.content|truncatechars:100 }}
                    </p>
                    {% else %}
                    <p class="card-text text-muted small fst-italic">
                        Зміст відсутній.
                    </p>
                    {% endif %}

                </div>

                <!--
                    Footer картки: дата створення і кнопки дій.
                    timesince показує, скільки часу минуло від створення.
                -->
                <div class="card-footer bg-transparent d-flex justify-content-between align-items-center">
                    <small class="text-muted">
                        <i class="bi bi-clock me-1"></i>
                        {{ note.created_at|timesince }} тому
                    </small>

                    <!--
                        Група маленьких кнопок: редагувати і видалити.
                    -->
                    <div class="btn-group btn-group-sm">
                        <a href="{% url 'hello_app:note_edit' pk=note.pk %}"
                           class="btn btn-outline-secondary"
                           title="Редагувати">
                            <i class="bi bi-pencil"></i>
                        </a>

                        <a href="{% url 'hello_app:note_delete' pk=note.pk %}"
                           class="btn btn-outline-danger"
                           title="Видалити">
                            <i class="bi bi-trash"></i>
                        </a>
                    </div>
                </div>

            </div>
        </div>
        {% endfor %}

    </div>

{% else %}

    <!--
        Empty State.
        Показується тоді, коли в базі ще немає жодної нотатки.
    -->
    <div class="text-center py-5">
        <i class="bi bi-journal-x display-1 text-muted d-block mb-3"></i>

        <h4 class="text-muted">
            Ще немає нотаток
        </h4>

        <p class="text-muted">
            Створіть першу нотатку і вона з'явиться тут.
        </p>

        <a href="{% url 'hello_app:note_create' %}" class="btn btn-primary mt-2">
            <i class="bi bi-plus-lg me-1"></i>
            Створити нотатку
        </a>
    </div>

{% endif %}

{% endblock %}
```

---

## Фаза Д — Форма нотатки з Bootstrap

> **Теорія:**
> Прочитай [BOOTSTRAP_5.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/) §11 — Bootstrap Forms.
> Прочитай [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §7 — Bootstrap Forms in Django.
> Прочитай [HTML_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/html_basics_full/) §5 — HTML Forms, input types.

### Крок Д1 — Створи `hello_app/forms.py`

Створи **новий файл** `hello_app/forms.py`:

```python
from django import forms
from .models import Note


class NoteForm(forms.ModelForm):
    """
    ModelForm — автоматично генерує поля форми з моделі Note.
    Django бере field types з моделі і генерує відповідні HTML inputs.
    CharField(max_length=200) → <input type="text" maxlength="200">
    TextField → <textarea>

    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §7 — ModelForm internals.
    """

    class Meta:
        model = Note
        fields = ['title', 'content']  # які поля включати у форму
        widgets = {
            # Додаємо Bootstrap class='form-control' до кожного поля
            # Без цього Django рендерить bare HTML без Bootstrap стилів
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Введіть назву нотатки...',
                'autofocus': True,
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 6,
                'placeholder': 'Текст нотатки...',
            }),
        }
        labels = {
            'title': 'Заголовок',
            'content': 'Зміст',
        }
```

### Крок Д2 — Оновлення views.py

Відкрий `hello_app/views.py` і додай нові view-функції:

```python
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.contrib import messages   # ← Django Messages

from .models import Note
from .forms import NoteForm           # ← наша форма


def index(request):
    """Редирект з / на /notes/."""
    return redirect('hello_app:note_list')


def note_list(request):
    """Список всіх нотаток."""
    notes = Note.objects.all()
    return render(request, 'hello_app/note_list.html', {'notes': notes})


def note_detail(request, pk):
    """
    Деталь нотатки.
    get_object_or_404: якщо note з цим pk не існує → повертає 404 (не 500).
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §6 — HttpRequest/Response.
    """
    note = get_object_or_404(Note, pk=pk)
    return render(request, 'hello_app/note_detail.html', {'note': note})


def note_create(request):
    """
    PRG (Post/Redirect/Get) паттерн:
    GET  → показати порожню форму
    POST → обробити, зберегти → redirect на список (щоб F5 не дублював)
    Без redirect: F5 після POST повторить збереження → дублікат нотатки.
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — PRG Pattern.
    """
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            # Django Message — flash-повідомлення відображається після redirect
            messages.success(request, f'Нотатку "{note.title}" успішно створено!')
            return redirect('hello_app:note_list')
    else:
        form = NoteForm()

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'action': 'Створити',
        'title': 'Нова нотатка',
    })


def note_edit(request, pk):
    """Редагування нотатки — та само PRG, але форма ініціалізована instance=note."""
    note = get_object_or_404(Note, pk=pk)

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, f'Нотатку "{note.title}" оновлено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(instance=note)  # instance заповнює форму поточними даними

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'note': note,
        'action': 'Зберегти зміни',
        'title': f'Редагувати: {note.title}',
    })


def note_delete(request, pk):
    """
    Видалення через POST (не GET!).
    GET → сторінка підтвердження.
    POST → видалити → redirect.
    Ніколи не видаляти через GET — це небезпечно (CSRF, prefetch).
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — Security, CSRF.
    """
    note = get_object_or_404(Note, pk=pk)

    if request.method == 'POST':
        title = note.title
        note.delete()
        messages.warning(request, f'Нотатку "{title}" видалено.')
        return redirect('hello_app:note_list')

    return render(request, 'hello_app/note_confirm_delete.html', {'note': note})
```

### Крок Д3 — Оновлення urls.py

Відкрий `hello_app/urls.py` і замінити вміст:

```python
from django.urls import path
from . import views

app_name = 'hello_app'

urlpatterns = [
    path('', views.index, name='index'),
    path('notes/', views.note_list, name='note_list'),
    path('notes/new/', views.note_create, name='note_create'),
    path('notes/<int:pk>/', views.note_detail, name='note_detail'),
    path('notes/<int:pk>/edit/', views.note_edit, name='note_edit'),
    path('notes/<int:pk>/delete/', views.note_delete, name='note_delete'),
]
```

> **Що таке `<int:pk>`?**
> Path converter — захоплює ціле число з URL і передає у view як аргумент `pk`.
> `/notes/42/` → `pk=42` → `Note.objects.get(pk=42)`.

---

## Фаза Е — Шаблони для деталей, форми і видалення

> **Теорія:**
> Прочитай [BOOTSTRAP_5.md §6](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#project-map) — форма по центру, `form-control`, `invalid-feedback`; §11 — Bootstrap Forms.
> Прочитай [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §7 — django-bootstrap5 тег.

### Крок Е1 — `hello_app/templates/hello_app/note_detail.html`

```html
{% extends 'hello_app/base.html' %}

{% block title %}{{ note.title }} — Bootstrap Notes{% endblock %}

{% block content %}

<!-- Breadcrumb — навігаційні хлібні крихти -->
<nav aria-label="breadcrumb" class="mb-3">
    <ol class="breadcrumb">
        <li class="breadcrumb-item">
            <a href="{% url 'hello_app:note_list' %}">Нотатки</a>
        </li>
        <!--
            truncatechars:30 — скорочуємо довгу назву в breadcrumb
            Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §3 — Filters.
        -->
        <li class="breadcrumb-item active" aria-current="page">
            {{ note.title|truncatechars:30 }}
        </li>
    </ol>
</nav>

<div class="card shadow-sm">
    <div class="card-header d-flex justify-content-between align-items-center">
        <h1 class="h4 mb-0">{{ note.title }}</h1>
        <div class="btn-group">
            <a href="{% url 'hello_app:note_edit' pk=note.pk %}"
               class="btn btn-sm btn-outline-secondary">
                <i class="bi bi-pencil me-1"></i>Редагувати
            </a>
            <a href="{% url 'hello_app:note_delete' pk=note.pk %}"
               class="btn btn-sm btn-outline-danger">
                <i class="bi bi-trash me-1"></i>Видалити
            </a>
        </div>
    </div>

    <div class="card-body">
        {% if note.content %}
            <!--
                linebreaks — конвертує \n у <p> теги.
                Без нього весь текст буде в один рядок.
                Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §3 — linebreaks filter.
            -->
            <p class="card-text">{{ note.content|linebreaks }}</p>
        {% else %}
            <p class="text-muted fst-italic">Зміст відсутній.</p>
        {% endif %}
    </div>

    <div class="card-footer text-muted small">
        <i class="bi bi-clock me-1"></i>
        Створено {{ note.created_at|date:"d.m.Y" }} о {{ note.created_at|date:"H:i" }}
        ({{ note.created_at|timesince }} тому)
    </div>
</div>

<a href="{% url 'hello_app:note_list' %}" class="btn btn-link mt-3">
    <i class="bi bi-arrow-left me-1"></i>Назад до списку
</a>

{% endblock %}
```

### Крок Е2 — `hello_app/templates/hello_app/note_form.html`

```html
{% extends 'hello_app/base.html' %}

{% load django_bootstrap5 %}

{% block title %}{{ title }} — Bootstrap Notes{% endblock %}

{% block content %}

<div class="row justify-content-center">
    <div class="col-12 col-md-8 col-lg-6">

        <div class="card shadow-sm">
            <div class="card-header">
                <h1 class="h4 mb-0">
                    <i class="bi bi-{% if note %}pencil{% else %}plus-circle{% endif %} me-2"></i>
                    {{ title }}
                </h1>
            </div>

            <div class="card-body">
                <!--
                    {% csrf_token %} — ОБОВ'ЯЗКОВО в кожній POST формі!
                    Без нього Django поверне 403 Forbidden.
                    CSRF: Cross-Site Request Forgery protection.
                    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — CSRF.
                -->
                <form method="post" novalidate>
                    {% csrf_token %}

                    <!--
                        Варіант 1 — ручний рендеринг форми (Bootstrap класи явно).
                        Кожне поле: label → input → помилки.
                        Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §7 — Manual Form.
                    -->
                    {% for field in form %}
                    <div class="mb-3">
                        <label for="{{ field.id_for_label }}" class="form-label fw-semibold">
                            {{ field.label }}
                            {% if field.field.required %}
                                <span class="text-danger" title="Обов'язкове поле">*</span>
                            {% endif %}
                        </label>

                        <!--
                            field — це Django BoundField.
                            При рендерингу використовує widget з forms.py.
                            Ми вже додали class='form-control' у NoteForm.
                            Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §7 — Widget attrs.
                        -->
                        {{ field }}

                        {% if field.help_text %}
                            <div class="form-text text-muted">{{ field.help_text }}</div>
                        {% endif %}

                        <!--
                            Помилки валідації — Bootstrap is-invalid клас.
                            field.errors — список рядків з помилками.
                        -->
                        {% for error in field.errors %}
                            <div class="invalid-feedback d-block">
                                <i class="bi bi-exclamation-circle me-1"></i>{{ error }}
                            </div>
                        {% endfor %}
                    </div>
                    {% endfor %}

                    <!-- Кнопки форми -->
                    <div class="d-flex justify-content-between align-items-center pt-2">
                        <a href="{% if note %}{% url 'hello_app:note_detail' pk=note.pk %}{% else %}{% url 'hello_app:note_list' %}{% endif %}"
                           class="btn btn-outline-secondary">
                            <i class="bi bi-x-lg me-1"></i>Скасувати
                        </a>
                        <button type="submit" class="btn btn-primary">
                            <i class="bi bi-check-lg me-1"></i>{{ action }}
                        </button>
                    </div>
                </form>
            </div>
        </div>

    </div>
</div>

{% endblock %}
```

> **Варіант 2 — автоматичний рендеринг через `django-bootstrap5`:**
>
> Замість ручного циклу `{% for field in form %}` можна написати одним рядком:
> ```html
> {% load django_bootstrap5 %}
> {% bootstrap_form form %}
> ```
> Пакет `django-bootstrap5` автоматично додає всі Bootstrap класи, label, помилки.
> Теорія: [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §7 — django-bootstrap5.

### Крок Е3 — `hello_app/templates/hello_app/note_confirm_delete.html`

```html
{{% extends 'hello_app/base.html' %}

{% block title %}Видалити нотатку — Bootstrap Notes{% endblock %}

{% block content %}

<div class="row justify-content-center">
    <div class="col-12 col-md-6">

        <!--
            Bootstrap Alert з danger класом — попередження.
            Теорія: BOOTSTRAP_5.md §4 — Alerts.
        -->
        <div class="card border-danger shadow-sm">
            <div class="card-header bg-danger text-white">
                <h4 class="mb-0">
                    <i class="bi bi-exclamation-triangle me-2"></i>
                    Підтвердіть видалення
                </h4>
            </div>
            <div class="card-body">
                <p class="mb-3">
                    Ви справді хочете видалити нотатку
                    <strong>"{{ note.title }}"</strong>?
                </p>
                <p class="text-danger small">
                    <i class="bi bi-info-circle me-1"></i>
                    Цю дію не можна скасувати.
                </p>

                <!--
                    Видалення через POST — ніколи не через GET.
                    GET може бути виконаний автоматично (prefetch, боти).
                    POST вимагає навмисної дії користувача + CSRF захист.
                    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — HTTP Methods.
                -->
                <form method="post">
                    {% csrf_token %}
                    <div class="d-flex gap-2">
                        <a href="{% url 'hello_app:note_detail' pk=note.pk %}"
                           class="btn btn-outline-secondary flex-fill">
                            <i class="bi bi-x-lg me-1"></i>Скасувати
                        </a>
                        <button type="submit" class="btn btn-danger flex-fill">
                            <i class="bi bi-trash me-1"></i>Видалити
                        </button>
                    </div>
                </form>
            </div>
        </div>

    </div>
</div>

{% endblock %}
```

---

## Фаза Ж — Unfold Admin

> **Що таке django-unfold?**
> Бібліотека, що замінює стандартний Django Admin на Tailwind-CSS-стилізований інтерфейс.
> Не потребує змін у логіці — тільки змінює успадкування та додає `UNFOLD` словник у `settings.py`.
>
> **Теорія:**
> Прочитай [DJANGO_ADMIN_UNFOLD.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_unfold_full/) §2 — ModelAdmin,
> §7 — `UNFOLD` config, sidebar navigation.

### Крок Ж1 — Оновлення `hello_project/settings.py`

Додай `UNFOLD` словник після `MESSAGE_TAGS`:

```python
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

UNFOLD = {
    "SITE_TITLE": "Bootstrap Notes",       # заголовок у <title>
    "SITE_HEADER": "Bootstrap Notes",      # великий заголовок у сайдбарі
    "SITE_SUBHEADER": "Управління нотатками",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": False,
    "SHOW_BACK_BUTTON": True,
    "SIDEBAR": {
        "show_search": False,
        "show_all_applications": False,
        "navigation": [
            {
                "title": _("Контент"),
                "separator": False,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Нотатки"),
                        "icon": "description",  # Material Symbol icon
                        "link": reverse_lazy("admin:hello_app_note_changelist"),
                    },
                ],
            },
            {
                "title": _("Доступ"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Користувачі"),
                        "icon": "people",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": _("Групи"),
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
        ],
    },
}
```

> **`icon`** — назва іконки з [Google Material Symbols](https://fonts.google.com/icons).
> Пиши назву в lowercase через underscore: `description`, `people`, `add_circle`.

### Крок Ж2 — Оновлення `hello_app/admin.py`

```python
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html

# unfold.admin.ModelAdmin замінює django.contrib.admin.ModelAdmin
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import Note


# Django реєструє User і Group без Unfold — знімаємо і додаємо знову
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


@admin.register(Note)
class NoteAdmin(ModelAdmin):
    list_display = ['title', 'short_content', 'created_at']
    search_fields = ['^title', 'content']
    list_filter = ['created_at']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    list_per_page = 20

    @admin.display(description='Зміст (preview)')
    def short_content(self, obj):
        if not obj.content:
            return '—'
        preview = obj.content[:80] + ('...' if len(obj.content) > 80 else '')
        return format_html('<span style="color:#6b7280">{}</span>', preview)
```

> **Ключова різниця від стандартного Django Admin:**
>
> | До (Django Admin) | Після (Unfold Admin) |
> |---|---|
> | `class NoteAdmin(admin.ModelAdmin)` | `class NoteAdmin(ModelAdmin)` |
> | Немає User/Group re-registration | `unregister` + `register` з Unfold формами |
> | Брендинг: `admin.site.site_header = ...` | Брендинг: `UNFOLD["SITE_HEADER"]` у settings.py |
> | Немає сайдбар-навігації | `UNFOLD["SIDEBAR"]["navigation"]` |

---

## Крок 8 — Перевір міграції (якщо змінювали models.py)

Якщо ти **не змінював** `models.py` — цей крок пропусти.
Якщо додав поля — виконай:

Зафіксувати план:

```
python manage.py makemigrations
```

Застосувати до БД:

```
python manage.py migrate
```

---

## Крок 9 — Запусти і перевір

```bash
python manage.py runserver
```

| URL | Що перевірити |
|-----|---------------|
| http://localhost:8000/ | Редирект на /notes/ |
| http://localhost:8000/notes/ | Список з Bootstrap Cards |
| http://localhost:8000/notes/new/ | Форма створення з Bootstrap стилями |
| http://localhost:8000/notes/1/ | Деталь нотатки |
| http://localhost:8000/notes/1/edit/ | Форма редагування (заповнена даними) |
| http://localhost:8000/notes/1/delete/ | Сторінка підтвердження видалення |
| http://localhost:8000/admin/ | Адмін-панель з кастомним NoteAdmin |

> **Що перевірити в браузері:**
> 1. Список: Cards рівні по висоті (`h-100`)
> 2. Мобільний (DevTools → Toggle Device, Ctrl+Shift+M): 1 колонка, Navbar гамбургер
> 3. Планшет: 2 колонки, горизонтальний Navbar
> 4. Десктоп: 3 колонки
> 5. Форма: при пустому title — з'явиться Bootstrap validation error
> 6. Після створення → flash-повідомлення success

---

## Фаза З — Django Debug Toolbar (SQL-панель)

> **Теорія:**
> Прочитай [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §9 — DjDT.
> Прочитай [DJANGO_ADMIN_UNFOLD.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_unfold_full/) §5 — Query Architecture, N+1.

Toolbar вже підключений (ми додали в Settings і URLs).
Зайди на **http://localhost:8000/notes/** — справа з'явиться чорна панель DJDT.

**Що досліджувати:**

| Панель | Що шукати |
|--------|-----------|
| **SQL** | Скільки запитів для /notes/? Має бути 1–2 |
| **Templates** | Які шаблони використовувались (base.html + note_list.html) |
| **Headers** | Request/Response заголовки |
| **Time** | Час рендерингу шаблону |

> **Якщо toolbar не з'являється:**
> 1. `DEBUG = True` у settings.py?
> 2. `INTERNAL_IPS = ['127.0.0.1']` є у settings.py?
> 3. `'debug_toolbar'` в `INSTALLED_APPS`?
> 4. `debug_toolbar_urls()` в urls.py?
> 5. Сторінка має тег `<body>`? (Потрібен для вставки панелі)

---

## Підсумок: всі команди по порядку

**1. Перейди в папку проєкту (з кореня репозиторію курсу):**

```
cd module_4\lessons\lesson_35_django_forms\django_bootstrap_project
```

**2. Створи virtual environment:**

```
python -m venv venv
```

**3. Активуй його — Windows (PowerShell):**

```
venv\Scripts\Activate.ps1
```

**4. …або Linux / Mac:**

```
source venv/bin/activate
```

**5. Онови pip:**

```
python -m pip install --upgrade pip
```

**6. Встанови залежності:**

```
pip install -r requirements.txt
```

**7. Створи таблиці в базі даних:**

```
python manage.py migrate
```

**8. Створи адміністратора:**

```
python manage.py createsuperuser
```

**9. Запусти сервер і відкрий http://127.0.0.1:8000/notes/ :**

```
python manage.py runserver
```

**10. Запусти тести (у другому терміналі або після `Ctrl + C`):**

```
python manage.py test
```

---

<!-- FULL-BUILD:START -->
## Повний код проєкту — фінальний стан файлів

> У фазах вище файли змінювались частинами. Тут — **фінальний** вигляд кожного файлу, де змін було кілька, повністю. Звіряй свій код саме з ним.
> Шаблони (`base.html`, `note_list.html`, `note_detail.html`, `note_form.html`, `note_confirm_delete.html`) і `forms.py` уже наведені повністю у фазах В–Е.

**`hello_project/settings.py`** — усі зміни разом: Unfold першим в `INSTALLED_APPS`, `django_bootstrap5`, Debug Toolbar, `MESSAGE_TAGS`, налаштування Unfold.

```python title="hello_project/settings.py"
"""
Django settings for hello_project project.

Generated by 'django-admin startproject' using Django 5.2.14.

For more information on this file, see
https://docs.djangoproject.com/en/5.2/topics/settings/

For the full list of settings and their values, see
https://docs.djangoproject.com/en/5.2/ref/settings/
"""

from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-wmk-@@192v7w+@r0fwb*(mocct+9g44hx4+(iumzell%mv)!#_"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []


# Application definition

INSTALLED_APPS = [
    "unfold",                  # before django.contrib.admin — обов'язково першим
    "unfold.contrib.filters",  # розширені фільтри в адмін-панелі
    "unfold.contrib.forms",    # стилізовані form elements
    "unfold.contrib.inlines",  # стилізовані inlines
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    'django_bootstrap5',
    'hello_app',
    "debug_toolbar",
]

MIDDLEWARE = [
    "debug_toolbar.middleware.DebugToolbarMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

INTERNAL_IPS = [
    "127.0.0.1",
]

ROOT_URLCONF = "hello_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "hello_project.wsgi.application"

from django.contrib.messages import constants as messages
MESSAGE_TAGS = {
    messages.DEBUG:   'secondary',
    messages.INFO:    'info',
    messages.SUCCESS: 'success',
    messages.WARNING: 'warning',
    messages.ERROR:   'danger',
}

# Django Unfold Admin — налаштування зовнішнього вигляду адмін-панелі
# Документація: https://unfoldadmin.com/docs/configuration/
from django.urls import reverse_lazy
from django.utils.translation import gettext_lazy as _

UNFOLD = {
    # Заголовок у тегу <title> браузера
    "SITE_TITLE": "Bootstrap Notes",
    # Великий заголовок у лівому сайдбарі
    "SITE_HEADER": "Bootstrap Notes",
    # Підзаголовок під SITE_HEADER
    "SITE_SUBHEADER": "Управління нотатками",
    # Показувати кнопку "History" на сторінці редагування
    "SHOW_HISTORY": True,
    # Показувати кнопку "View on site" (якщо є get_absolute_url)
    "SHOW_VIEW_ON_SITE": False,
    # Кнопка "← Назад" у хедері форми редагування
    "SHOW_BACK_BUTTON": True,
    # Сайдбар — структура навігаційного меню
    "SIDEBAR": {
        "show_search": False,        # пошук по назвах додатків
        "show_all_applications": False,  # посилання "всі додатки"
        "navigation": [
            {
                "title": _("Контент"),
                "separator": False,   # горизонтальна лінія над секцією
                "collapsible": False, # можна згортати/розгортати
                "items": [
                    {
                        "title": _("Нотатки"),
                        # Іконки — Material Symbols: https://fonts.google.com/icons
                        "icon": "description",
                        "link": reverse_lazy("admin:hello_app_note_changelist"),
                    },
                ],
            },
            {
                "title": _("Доступ"),
                "separator": True,
                "collapsible": False,
                "items": [
                    {
                        "title": _("Користувачі"),
                        "icon": "people",
                        "link": reverse_lazy("admin:auth_user_changelist"),
                    },
                    {
                        "title": _("Групи"),
                        "icon": "group",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
        ],
    },
}

# Database
# https://docs.djangoproject.com/en/5.2/ref/settings/#databases

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}


# Password validation
# https://docs.djangoproject.com/en/5.2/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/5.2/topics/i18n/

LANGUAGE_CODE = "uk"

TIME_ZONE = "UTC"

USE_I18N = True

USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.2/howto/static-files/

STATIC_URL = "static/"

# Default primary key field type
# https://docs.djangoproject.com/en/5.2/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
```

**`hello_project/urls.py`**

```python title="hello_project/urls.py"
"""
URL configuration for hello_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from debug_toolbar.toolbar import debug_toolbar_urls

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('hello_app.urls', namespace='hello_app')),
] + debug_toolbar_urls()
```

**`hello_app/models.py`** — модель не змінювалась (лише коментарі пояснюють кожне поле):

```python title="hello_app/models.py"
from django.db import models


class Note(models.Model):
    """
    Модель = Python-клас що описує таблицю в базі даних.

    Django ORM автоматично:
        - створює таблицю 'hello_app_note' в db.sqlite3
        - генерує поле id (PRIMARY KEY AUTOINCREMENT) автоматично
        - дає API: Note.objects.all(), Note.objects.create(...) тощо
    """

    # CharField → VARCHAR в SQL, обмежена довжина рядка
    title = models.CharField(
        max_length=200,          # максимум 200 символів
        verbose_name='Заголовок' # назва поля в адмін-панелі
    )

    # TextField → TEXT в SQL, необмежений текст
    content = models.TextField(
        blank=True,              # поле необов'язкове у формі
        verbose_name='Текст'
    )

    # DateTimeField з auto_now_add=True → TIMESTAMP
    # автоматично записує час створення запису
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name='Створено'
    )

    def __str__(self):
        # Це рядкове представлення об'єкта.
        # Відображається в адмін-панелі замість "Note object (1)"
        return self.title

    class Meta:
        verbose_name = 'Нотатка'
        verbose_name_plural = 'Нотатки'
        ordering = ['-created_at']  # нові нотатки — першими
```

**`hello_app/urls.py`**

```python title="hello_app/urls.py"
from django.urls import path
from . import views

# app_name — обов'язково якщо в головному urls.py вказано namespace=
# Дозволяє звертатись до маршрутів як: 'hello_app:index', 'hello_app:about'
app_name = "hello_app"

urlpatterns = [
    path('', views.index, name='index'),
    path('notes/', views.note_list, name='note_list'),
    path('notes/new/', views.note_create, name='note_create'),
    path('notes/<int:pk>/', views.note_detail, name='note_detail'),
    path('notes/<int:pk>/edit/', views.note_edit, name='note_edit'),
    path('notes/<int:pk>/delete/', views.note_delete, name='note_delete'),
]
```

**`hello_app/views.py`** — `index`/`about` з уроку 34 і п'ять CRUD-view за шаблоном PRG:

```python title="hello_app/views.py"
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages   # ← Django Messages

# Create your views here.
from django.http import HttpResponse

from .models import Note              # ← імпортуємо модель
from .forms import NoteForm           # ← наша форма


def index(request):
    """Головна сторінка — повертає просте текстове повідомлення."""
    return HttpResponse("Hello, Django!")


def about(request):
    """Сторінка 'Про нас'."""
    return HttpResponse("Це моя перша сторінка на Django!")

def note_list(request):
    """
    Сторінка зі списком нотаток.

    Що відбувається:
    1. Note.objects.all() — робить SELECT * FROM hello_app_note ORDER BY created_at DESC
       (порядок DESC заданий в class Meta: ordering = ['-created_at'])
    2. render() — бере шаблон, підставляє дані (context) і повертає HTML
    """

    # ORM запит: отримати всі нотатки з БД
    # Результат — QuerySet: лінивий список об'єктів Note
    notes = Note.objects.all()

    # context — словник даних які передаємо в шаблон
    # Ключ 'notes' → в шаблоні: {{ notes }}, {% for note in notes %}
    context = {
        'notes': notes,
    }

    # render(request, 'шлях/до/шаблону', context)
    # Django шукає шаблон в hello_app/templates/hello_app/note_list.html
    return render(request, 'hello_app/note_list.html', context)

def note_detail(request, pk):
    """
    Деталь нотатки.
    get_object_or_404: якщо note з цим pk не існує → повертає 404 (не 500).
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §6 — HttpRequest/Response.
    """
    note = get_object_or_404(Note, pk=pk)
    return render(request, 'hello_app/note_detail.html', {'note': note})


def note_create(request):
    """
    PRG (Post/Redirect/Get) паттерн:
    GET  → показати порожню форму
    POST → обробити, зберегти → redirect на список (щоб F5 не дублював)
    Без redirect: F5 після POST повторить збереження → дублікат нотатки.
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — PRG Pattern.
    """
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            # Django Message — flash-повідомлення відображається після redirect
            messages.success(request, f'Нотатку "{note.title}" успішно створено!')
            return redirect('hello_app:note_list')
    else:
        form = NoteForm()

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'action': 'Створити',
        'title': 'Нова нотатка',
    })


def note_edit(request, pk):
    """Редагування нотатки — та само PRG, але форма ініціалізована instance=note."""
    note = get_object_or_404(Note, pk=pk)

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, f'Нотатку "{note.title}" оновлено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(instance=note)  # instance заповнює форму поточними даними

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'note': note,
        'action': 'Зберегти зміни',
        'title': f'Редагувати: {note.title}',
    })


def note_delete(request, pk):
    """
    Видалення через POST (не GET!).
    GET → сторінка підтвердження.
    POST → видалити → redirect.
    Ніколи не видаляти через GET — це небезпечно (CSRF, prefetch).
    Теорія: DJANGO_TEMPLATES_BOOTSTRAP.md §8 — Security, CSRF.
    """
    note = get_object_or_404(Note, pk=pk)

    if request.method == 'POST':
        title = note.title
        note.delete()
        messages.warning(request, f'Нотатку "{title}" видалено.')
        return redirect('hello_app:note_list')

    return render(request, 'hello_app/note_confirm_delete.html', {'note': note})
```

**`hello_app/admin.py`** — Unfold `ModelAdmin`:

```python title="hello_app/admin.py"
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import User, Group
from django.utils.html import format_html

# unfold.admin.ModelAdmin замінює стандартний django.contrib.admin.ModelAdmin.
# Дає Tailwind-стилізований інтерфейс замість базового Django Admin.
# Теорія: DJANGO_ADMIN_UNFOLD.md §2 — ModelAdmin.
from unfold.admin import ModelAdmin
from unfold.forms import AdminPasswordChangeForm, UserChangeForm, UserCreationForm

from .models import Note


# ── User і Group ─────────────────────────────────────────────────────────────
# Django реєструє User і Group через власні AdminClass без Unfold.
# Знімаємо стандартну реєстрацію і додаємо з Unfold-стилем.
admin.site.unregister(User)
admin.site.unregister(Group)


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    # Перевизначаємо стандартні форми на Unfold-версії (інакше форма без стилів)
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm


@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


# ── Note ──────────────────────────────────────────────────────────────────────
@admin.register(Note)
class NoteAdmin(ModelAdmin):
    """
    Кастомний ModelAdmin для Note з Unfold-стилізацією.
    Теорія: DJANGO_ADMIN_UNFOLD.md §2 — ModelAdmin attributes.
    """

    list_display = ['title', 'short_content', 'created_at']
    search_fields = ['^title', 'content']  # ^ = startswith, використовує індекс
    list_filter = ['created_at']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    list_per_page = 20

    @admin.display(description='Зміст (preview)')
    def short_content(self, obj):
        if not obj.content:
            return '—'
        preview = obj.content[:80] + ('...' if len(obj.content) > 80 else '')
        # format_html екранує значення — безпечно для user-content
        return format_html('<span style="color:#6b7280">{}</span>', preview)
```

### Тести: `hello_app/tests.py`

Вісім перевірок: заголовок обов'язковий і не довший за 200 символів; створення перенаправляє на список із повідомленням (PRG); некоректні дані повертають форму з помилками; редагування відкриває саме цю нотатку; видалення — лише через `POST`; неіснуюча нотатка дає 404; без CSRF-токена `POST` відхиляється.

```python title="hello_app/tests.py"
"""Тести CRUD на формах: PRG, повідомлення, видалення лише через POST, CSRF.

    python manage.py test
"""
from django.test import Client, TestCase
from django.urls import reverse

from .forms import NoteForm
from .models import Note


class NoteFormTests(TestCase):
    def test_title_is_required(self):
        form = NoteForm(data={"title": "", "content": "текст"})
        self.assertFalse(form.is_valid())
        self.assertEqual(list(form.errors), ["title"])

    def test_title_max_length(self):
        self.assertFalse(NoteForm(data={"title": "x" * 201}).is_valid())
        self.assertTrue(NoteForm(data={"title": "x" * 200}).is_valid())


class NoteCrudTests(TestCase):
    def test_create_redirects_to_list_with_message(self):
        # follow=True — пройти за перенаправленням, як браузер; повідомлення — на тій сторінці
        response = self.client.post(reverse("hello_app:note_create"), {"title": "Нова нотатка"}, follow=True)
        self.assertEqual(response.redirect_chain, [(reverse("hello_app:note_list"), 302)])
        self.assertContains(response, "Нотатку &quot;Нова нотатка&quot; успішно створено!")
        self.assertEqual(Note.objects.count(), 1)

    def test_invalid_data_rerenders_form(self):
        response = self.client.post(reverse("hello_app:note_create"), {"title": ""})
        self.assertEqual(response.status_code, 200)
        self.assertIn("title", response.context["form"].errors)
        self.assertEqual(Note.objects.count(), 0)

    def test_edit_uses_instance(self):
        note = Note.objects.create(title="Стара назва")
        url = reverse("hello_app:note_edit", args=[note.pk])
        self.assertEqual(self.client.get(url).context["form"].initial["title"], "Стара назва")
        self.assertRedirects(self.client.post(url, {"title": "Нова назва"}),
                             reverse("hello_app:note_detail", args=[note.pk]))
        note.refresh_from_db()
        self.assertEqual(note.title, "Нова назва")

    def test_delete_only_on_post(self):
        note = Note.objects.create(title="Видали мене")
        url = reverse("hello_app:note_delete", args=[note.pk])
        self.assertEqual(self.client.get(url).status_code, 200)
        self.assertTrue(Note.objects.filter(pk=note.pk).exists())
        self.assertRedirects(self.client.post(url), reverse("hello_app:note_list"))
        self.assertFalse(Note.objects.filter(pk=note.pk).exists())

    def test_missing_note_is_404(self):
        self.assertEqual(self.client.get(reverse("hello_app:note_detail", args=[99])).status_code, 404)

    def test_csrf_is_enforced(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(reverse("hello_app:note_create"), {"title": "Без токена"})
        self.assertEqual(response.status_code, 403)
```

Запусти:

```
python manage.py test
```

Має закінчитись `OK` (8 тестів).

---


<!-- FULL-BUILD:END -->

## Що ти зробив — зміни у файлах

| Файл | Що зроблено |
|------|-------------|
| `hello_project/settings.py` | `django_bootstrap5`, `debug_toolbar`, `MESSAGE_TAGS`, `UNFOLD` config |
| `hello_project/urls.py` | Підключено `debug_toolbar_urls()` |
| `hello_app/admin.py` | `NoteAdmin(ModelAdmin)` з Unfold, ре-реєстрація User/Group |
| `hello_app/forms.py` | `NoteForm` з Bootstrap widgets (новий файл) |
| `hello_app/views.py` | CRUD views: `note_list`, `note_detail`, `note_create`, `note_edit`, `note_delete` |
| `hello_app/urls.py` | 6 URL маршрутів для CRUD |
| `hello_app/templates/base.html` | Bootstrap CDN, Navbar, Messages, Footer, Sticky Footer (новий файл) |
| `hello_app/templates/hello_app/note_list.html` | Bootstrap Card Grid, Empty State |
| `hello_app/templates/hello_app/note_detail.html` | Деталь з Breadcrumb (новий файл) |
| `hello_app/templates/hello_app/note_form.html` | Bootstrap Form з валідацією (новий файл) |
| `hello_app/templates/hello_app/note_confirm_delete.html` | Підтвердження видалення (новий файл) |

---

## Часті помилки

| Помилка | Причина | Рішення |
|---------|---------|---------|
| `TemplateDoesNotExist: base.html` | `base.html` не там де Django шукає | Файл має бути в `hello_app/templates/base.html` (не в `hello_app/templates/hello_app/`) |
| `NoReverseMatch: 'note_create'` | URL name не зареєстровано або не той namespace | Перевір `hello_app/urls.py` і `app_name = 'hello_app'` |
| `403 Forbidden` після POST | Відсутній `{% csrf_token %}` у формі | Додай `{% csrf_token %}` всередину `<form>` |
| Bootstrap стилі не застосовуються | `class='form-control'` не додано до widget | Перевір `NoteForm.Meta.widgets` у `forms.py` |
| Debug Toolbar не з'являється | Не виконано всі умови | Перевір чеклист у Фазі З |
| `IntegrityError` при збереженні | `title` не може бути порожнім | Перевір валідацію форми: `form.is_valid()` |
| `ImproperlyConfigured: namespace` | `app_name` відсутній у `urls.py` | Додай `app_name = 'hello_app'` |
| Cards різної висоти | Немає `h-100` на `.card` | Додай клас `h-100` до `<div class="card">` |
| Футер посередині сторінки | `<body>` має висоту контенту, а не вікна | Додай `d-flex flex-column min-vh-100` на `<body>` і `flex-grow-1` на `<main>` |

---

## Наступні кроки

Ти збудував повноцінний Bootstrap-додаток. Що далі:

### Рівень 1 — Розширення моделі
Додай поля до `Note`: `is_public`, `category`, `tags`.
Читай: [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §2 — Context, Dot-Lookup.

### Рівень 2 — Пошук і фільтрація
Додай рядок пошуку у `note_list` view (`request.GET.get('q')`).
Читай: [ADVANCED_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) §5 — SaaS Dashboard, filter form.

### Рівень 3 — Pagination
Розбий список на сторінки через Django `Paginator`.
Читай: [ADVANCED_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) §5 — `components/pagination.html`.

### Рівень 4 — Modal для видалення
Замість окремої сторінки видалення — Bootstrap Modal прямо зі списку.
Читай: [BOOTSTRAP_5.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/) §13–14 — Modal, JS Event Lifecycle.

### Рівень 5 — Django Ninja API
Додай REST endpoint `/api/notes/` через Django Ninja.
Читай: [DJANGO_NINJA_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/django_ninja_templates_full/) §1–4.

### Рівень 6 — Unfold Admin ✓ (вже реалізовано)
`django-unfold` підключено. Наступний крок — розширити `UNFOLD` конфіг:
кастомний дашборд (`DASHBOARD_CALLBACK`), кольори (`COLORS`), логотип (`SITE_LOGO`).
Читай: [DJANGO_ADMIN_UNFOLD.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_unfold_full/) §7–12.

### Рівень 7 — HTMX живий пошук
Замінити перезавантаження сторінки на HTMX partial renders.
Читай: [ADVANCED_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) §7 — HTMX Architecture.

---

## Де читати теорію — швидкий довідник

| Питання | Файл |
|---------|------|
| Як браузер читає HTML? | [HTML_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/html_basics_full/) §0 |
| Що таке Box Model? | [CSS_BASICS.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/css_basics_full/) §6 |
| Як працює Bootstrap Grid? | [BOOTSTRAP_5.md §2](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/bootstrap_5_full/#grid)–5 і презентація `Як працює Bootstrap.html` |
| Що таке Template Inheritance? | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §4 |
| Як Django генерує HTML? | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §0 |
| Що таке CSRF? | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §8 |
| Як підключити django-bootstrap5? | [DJANGO_TEMPLATES_BOOTSTRAP.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_bootstrap_full/) §7 |
| Що таке N+1 query? | [DJANGO_ADMIN_UNFOLD.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_unfold_full/) §5 |
| Що таке Context Processor? | [ADVANCED_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) §1 |
| Як зробити HTMX пошук? | [ADVANCED_TEMPLATES.md](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) §7 |
