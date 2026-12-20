# CrispyNotes — Django Templates + Crispy Forms

> Цей туторіал проводить тебе через **еволюцію Django-форм**:
> HTML вручну → widget attrs → FormHelper + Layout.
>
> Проєкт — **менеджер нотаток з SaaS Dashboard**: модель `Note` з уроків 34 і 35 (з `is_pinned` і `priority`), розширена записниками, тегами й власником,
> а рендеринг форм переведений на `django-crispy-forms`.
> Django-книга: [крок 4 «Шаблони і форми»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/) маршруту [Zero to Hero](https://nikoriakviktor.github.io/notes_chat_app/tutorials/).
> Три рівні рендерингу форм — від `{{ form.as_p }}` до `{% crispy form %}` — показують **чому** crispy.

---

## Загальна картина

Увесь проєкт на одному малюнку: які є частини і що між ними передається.

```mermaid
flowchart LR
    BR["Browser<br>адреса, форма, cookie"]
    ST["Статика CSS<br>Bootstrap (CDN), app.css"]
    MW["Middleware<br>сесія, CSRF, request.user"]
    URLS["urls.py<br>адреса → view"]
    AUTH["accounts/<br>готовий вхід Django"]
    VIEWS["views.py<br>@login_required"]
    FORMS["forms.py + crispy<br>поля, перевірка, вигляд"]
    SVC["services.py<br>запис у базу + правила"]
    SEL["selectors.py<br>читання"]
    MODELS["models.py"]
    DB[("SQLite<br>db.sqlite3")]
    MSG["messages<br>разовий alert"]
    CTX["sidebar_context<br>context processor"]
    subgraph TPL["Шаблони: 3 рівні"]
        PAGES["hello_app/*.html<br>crispy form"]
        DASH["layouts/dashboard.html"]
        BASE["base.html"]
        COMP["components/<br>ще не підключені"]
    end

    BR -->|"HTTP-запит"| MW
    MW -->|"request"| URLS
    URLS -->|"view(request, pk)"| VIEWS
    URLS -->|"accounts/..."| AUTH
    AUTH -->|"форма входу, 302 + cookie"| BR
    VIEWS -->|"302 redirect"| BR
    VIEWS <-->|"request.POST / cleaned_data"| FORMS
    VIEWS <-->|"перевірені дані / об'єкт, (ok, msg)"| SVC
    VIEWS <-->|"user, фільтри / QuerySet"| SEL
    FORMS -.->|"ModelForm"| MODELS
    SVC <-->|"пише"| MODELS
    SEL <-->|"читає"| MODELS
    MODELS <-->|"SQL / рядки"| DB
    VIEWS -->|"render(..., context)"| PAGES
    PAGES -.->|"extends"| DASH
    DASH -.->|"extends"| BASE
    BASE -->|"200 HTML"| BR
    CTX <-->|"get_user_notebooks()"| SEL
    CTX -->|"sidebar_*"| DASH
    VIEWS -->|"messages.success()"| MSG
    MSG -->|"alert"| DASH
    ST -.->|"CSS"| BR
```

Той самий малюнок, але живий — із запитом, що йде по блоках туди й назад: презентація
[**«Карта проєкту CrispyNotes»**](../Карта%20проєкту%20CrispyNotes.html) у папці уроку (відкривається в браузері, працює офлайн).
Те саме текстом, з таблицями «файл → роль» і «де шукати, якщо…» — [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Порядок матеріалів

Іди згори вниз: спершу велика картина, потім деталі, наприкінці — код руками.

| № | Що | Навіщо |
|---|---|---|
| 1 | [`../Карта проєкту CrispyNotes.html`](../Карта%20проєкту%20CrispyNotes.html) | **велика картина**: з чого складається проєкт і як частини працюють разом |
| 2 | [`../Як працюють форми.html`](../Як%20працюють%20форми.html) і [`../Django Form Data Flow.html`](../Django%20Form%20Data%20Flow.html) | шлях даних форми: GET → POST → перевірка → redirect |
| 3 | [`../Як працює Crispy.html`](../Як%20працює%20Crispy.html) | чому 80 рядків HTML стають одним тегом і що crispy робить усередині |
| 4 | [`../Селектори і сервіси.html`](../Селектори%20і%20сервіси.html) | що відбувається **за** формою: хто читає базу, хто її змінює |
| 5 | цей README | запуск готового проєкту і покрокова збірка з нуля |

Довідники до проєкту (папка [`docs/`](docs/)):

| Файл | Про що |
|---|---|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | рівні проєкту, залежності між файлами, «де шукати, якщо…» |
| [docs/CRISPY.md](docs/CRISPY.md) | crispy: FormHelper, усі об'єкти Layout зі справжнім HTML, шпаргалка, типові помилки |
| [docs/FORMS_BEYOND_NOTES.md](docs/FORMS_BEYOND_NOTES.md) | форми поза нотатками: магазин, бронювання, анкети — та сама ідея в інших продуктах |
| [docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md) | шари читання і запису: правила, усі функції, тести без HTTP |
| [docs/TEMPLATES.md](docs/TEMPLATES.md) | три рівні шаблонів, dashboard, sidebar, компоненти |

---

## Коротко про проєкт

Урок 35, рефакторинг 2 з 2: [`django_bootstrap_project`](../django_bootstrap_project/) (рефакторинг 1) стає
менеджером нотаток з dashboard, входом і crispy-формами. Цей самий проєкт ростиме далі: REST API (урок 36),
безпека (41), архітектура (45), чат (46), Docker (50), CI (51).
Розбір уроку: [урок 35 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_35/).
Запуск — [Крок 0](#крок-0--запуск), що відкрити — [таблиця під ним](#що-дивитись-у-браузері),
усі файли — [Структура файлів](#структура-файлів).

### Що змінилось порівняно з django_bootstrap_project

| Що | `django_bootstrap_project` | `crispy_notes_project` | Навіщо |
|---|---|---|---|
| Рендер форм | Bootstrap-класи у `widgets`, поля в шаблоні вручну | `FormHelper` + `Layout` у `forms.py`, у шаблоні — `{% crispy form %}` | розмітка форми — в одному місці, Python-кодом |
| Шаблони | `base.html` + сторінки | 3 рівні: `templates/base.html` → `layouts/dashboard.html` (sidebar, topbar) → сторінки; `components/` (пагінація, порожній стан, модальне вікно) | спільне пишемо один раз, сторінка містить лише своє |
| Sidebar | — | `context_processors.sidebar_context` — записники, теги й лічильники списків у кожному шаблоні | не дублювати той самий запит у кожному view |
| Користувачі | лише адмін | `/register/`, вхід `/accounts/login/`, `@login_required` на всіх сторінках, кожен бачить лише свої записи | нотатки приватні |
| Модель | `Note` (`title`, `content`) | `Note` з `user`, `notebook`, `tags`, `priority`, `is_pinned`; `Notebook`, `Tag`, `Reminder`, `TodoList`/`TodoItem`, `ShoppingList`/`ShopItem`, `UserProfile` | дані реального застосунку |
| Спільний доступ | — | `shared_with` у списків справ і покупок, форма `ShareForm` | показати список іншому користувачу |
| Шари | ORM у views | `selectors.py` (читання) і `services.py` (зміни), views — тонкі | одне правило доступу для всіх сторінок; на цих шарах у уроці 36 стане API |
| Адмінка | Unfold | стандартна Django admin | фокус уроку — форми сайту |
| Залежності | django-bootstrap5, django-unfold | django-crispy-forms, crispy-bootstrap5 | crispy замість ручного Bootstrap |

### Карта коду

| Файл | Роль |
|---|---|
| `hello_project/settings.py` | `crispy_forms`, `crispy_bootstrap5`, `TEMPLATES.DIRS = templates/`, context processor `sidebar_context`, `LOGIN_URL` / `LOGIN_REDIRECT_URL` |
| `hello_project/urls.py` | `admin/`, `accounts/` (вбудований вхід Django), `hello_app` |
| `hello_app/models.py` | усі моделі застосунку |
| `hello_app/forms.py` | форми з `FormHelper` + `Layout` (`NoteForm`, `NotebookForm`, `TagForm`, `TodoListForm`, `ShoppingListForm`, `ReminderForm`, `ShareForm` …) |
| `hello_app/selectors.py` | читання: `get_user_notes`, `get_note_detail`, `get_own_note`, `get_user_notebooks` … — і правило «хто бачить об'єкт» |
| `hello_app/services.py` | зміни: `create_note`, `update_note`, `create_notebook`, `share_todo_list` … |
| `hello_app/views.py` | сторінки (усі — з `@login_required`, крім головної й реєстрації); у базу самі не ходять |
| `hello_app/context_processors.py` | дані sidebar для кожного шаблону |
| `templates/base.html`, `templates/layouts/dashboard.html`, `templates/components/*` | рівні 1–2 шаблонів і компоненти |
| `templates/registration/login.html`, `register.html` | вхід і реєстрація |
| `hello_app/templates/hello_app/*.html` | сторінки (рівень 3) |
| `hello_app/static/hello_app/css/app.css`, `static/css/project.css` | стилі: темна тема поверх Bootstrap |
| `hello_app/tests.py` | 19 тестів: 6 через HTTP (вхід, crispy-розмітка, фільтр записників за власником, створення, sidebar), 8 напряму на `services` / `selectors` і 5 на правило доступу (`AccessRuleTests`) |
| `docs/*.md` | довідники: архітектура, crispy, шари, шаблони |

### Книга

| Тема | Де читати |
|---|---|
| Урок цілком | [урок 35 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_35/) |
| Той самий шлях покроково | Django-книга, [крок 4 «Шаблони і форми»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/): [наслідування шаблонів](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/template_inheritance/), [еволюція форм](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/forms_evolution/), [crispy forms](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/crispy_forms/), [dashboard](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/dashboard_architecture/), [context processor](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/context_processor/) |
| Форми | [Django forms](https://nikoriakviktor.github.io/notes_chat_app/04_forms_and_validation/django_forms_full/) · [Crispy forms](https://nikoriakviktor.github.io/notes_chat_app/04_forms_and_validation/crispy_forms_full/) |
| Шаблони | [Просунуті шаблони](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) |
| Services і selectors | [Services і selectors](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/services_selectors_full/) |
| Вхід і `@login_required` | [Основи автентифікації](https://nikoriakviktor.github.io/notes_chat_app/07_auth_and_security/auth_basics_full/) |

---

## Зміст

**Почни тут**
- [Загальна картина](#загальна-картина) і [порядок матеріалів](#порядок-матеріалів)
- [Крок 0 — Запуск готового проєкту](#крок-0--запуск), [що дивитись у браузері](#що-дивитись-у-браузері), [тести](#тести)
- [Архітектура коротко](#архітектура-коротко)
- [Селектори і сервіси коротко](#селектори-і-сервіси-коротко)
- [Crispy коротко](#crispy-коротко)
- [Стилі проєкту](#стилі-проєкту)
- [Якщо щось не працює](#якщо-щось-не-працює)

**Частина 1 — ідеї** _(читати перед кодом)_
- [01 · TEMPLATE SOUP — проблема дублювання HTML](#01--template-soup)
- [02 · TEMPLATE INHERITANCE — 3-рівнева ієрархія](#02--template-inheritance)
- [03 · FORMS EVOLUTION — 3 рівні рендерингу](#03--forms-evolution)
- [04 · FORMHELPER + LAYOUT — архітектура crispy](#04--formhelper--layout)
- [05 · DASHBOARD ARCHITECTURE — sidebar, topbar, context](#05--dashboard-architecture)

**Як це зроблено в проєкті**
1. [Крок 1 — Settings: підключення crispy](#крок-1--settings)
2. [Крок 2 — Рівень 1: base.html (HTML-оболонка)](#крок-2--basehtml)
3. [Крок 3 — Рівень 2: layouts/dashboard.html (Sidebar + Topbar)](#крок-3--layoutsdashboardhtml)
4. [Крок 4 — Рівень 3: Сторінки (note_list, note_form...)](#крок-4--сторінки)
5. [Крок 5 — Forms Tier 1: form.as_p (Raw Django)](#крок-5--tier-1-raw)
6. [Крок 6 — Forms Tier 2: Manual Bootstrap HTML](#крок-6--tier-2-manual)
7. [Крок 7 — Forms Tier 3: FormHelper + Layout (Crispy)](#крок-7--tier-3-crispy)
8. [Крок 8 — Sidebar Context Processor](#крок-8--context-processor)
9. [Крок 9 — Components (pagination, empty_state, modal)](#крок-9--components)

**Частина 2 — повна збірка з нуля (увесь код, коміт після кожного кроку)**
- [С1–С2 — папка, venv, пакети, проєкт](#с1--нова-папка-venv-пакети)
- [С3–С4 — settings.py і urls.py](#с3--hello_projectsettingspy)
- [С5–С7 — моделі, адмінка, selectors і services](#с5--моделі-hello_appmodelspy)
- [С8 — forms.py (ядро уроку)](#с8--форми-hello_appformspy-ядро-уроку)
- [С9–С11 — context processor, views, urls, міграції](#с9--context-processor-hello_appcontext_processorspy)
- [С12–С13 — усі шаблони](#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти)
- [С14–С16 — CSS, тести, запуск](#с14--статика-css)

[Структура файлів проєкту](#структура-файлів) · [Підсумок](#підсумок-що-і-де-вчити) · [Документація](#документація)

---

## Крок 0 — Запуск

**1. Перейди в папку проєкту (з кореня репозиторію курсу):**

```
cd module_4\lessons\lesson_35_django_forms\crispy_notes_project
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

**9. Запусти сервер:**

```
python manage.py runserver
```

**10. Відкрий у браузері http://127.0.0.1:8000/ і зареєструй користувача.**

### Що дивитись у браузері

| URL | Що показує | Що спробувати |
|-----|-----------|---------------|
| `http://127.0.0.1:8000/register/` | Реєстрація нового користувача | Створи двох користувачів — далі перевіриш, що кожен бачить лише своє |
| `http://127.0.0.1:8000/accounts/login/` | Вхід | Відкрий `/notes/` без входу — потрапиш сюди з `?next=/notes/` |
| `http://127.0.0.1:8000/notes/` | Dashboard: список нотаток + sidebar | Познач у формі «Закріпити нотатку» — нотатка стане першою; пошук у topbar (`?q=`), клік на записник чи тег у sidebar — фільтр |
| `http://127.0.0.1:8000/notes/new/` | **Tier 3**: `{% crispy form %}` — Bootstrap форма з Layout | Надішли порожню форму — помилка під заголовком; у списку записників — лише твої. Натисни `Ctrl+U` і знайди `<fieldset>`, `row`, `col-md-4` |
| `http://127.0.0.1:8000/notebooks/` | Список записників | Створи записник і вибери його у формі нотатки |
| `http://127.0.0.1:8000/todo/` | Списки справ (ЗАДАЧІ секція) | Поділись списком з другим користувачем (кнопка «Поділитись») і увійди ним. Спробуй поділитись із собою — побачиш відмову сервісу |
| `http://127.0.0.1:8000/shopping/` | Списки покупок | Додай товари, відміть куплені |
| `http://127.0.0.1:8000/admin/` | Django Admin | Подивись, що в кожної нотатки є власник (`user`) |

> **Tier 1 і Tier 2 як код для порівняння** (не як живі URL):
> - Tier 1 (`form.as_p`): [Крок 5](#крок-5--tier-1-raw) цього README
> - Tier 2 (manual Bootstrap): [`django_bootstrap_project/`](../django_bootstrap_project/)

### Тести

Зупини сервер (`Ctrl + C`) або відкрий другий термінал і запусти:

```
python manage.py test
```

Має бути так:

```
Found 19 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...................
----------------------------------------------------------------------
Ran 19 tests in 3.512s

OK
Destroying test database for alias 'default'...
```

| Клас тестів | Скільки | Що перевіряє |
|---|---|---|
| `LoginRequiredTests` | 1 | гостя з `/notes/` перекидає на вхід |
| `CrispyFormTests` | 2 | форма нотатки намальована crispy (`id="note-form"`, три `<fieldset>`); у списку записників — лише свої |
| `NoteCreateTests` | 2 | POST створює нотатку і робить redirect; `is_pinned` зберігається |
| `SidebarContextTests` | 1 | у контексті сторінки `/notes/` є `sidebar_notebooks`, хоча view їх не передавала (context processor) |
| `ServiceTests` | 5 | бізнес-правила **без HTTP**: чужі теги відкидаються, записник за замовчуванням один, не можна поділитись із собою… |
| `SelectorTests` | 3 | читання **без HTTP**: тільки свої нотатки, 2 запити замість N+1, доступ до спільного списку |
| `AccessRuleTests` | 5 | правило доступу: список, поділений з двома, відкривається (раніше — 500); чужа нотатка → 404; гість відмічає пункт, але не видаляє; сміття в `?tag=` ігнорується; у `views.py` немає `.objects.` і `get_object_or_404` |

Лише тести шарів:

```
python manage.py test hello_app.tests.ServiceTests hello_app.tests.SelectorTests hello_app.tests.AccessRuleTests
```

> Під час запуску Django може показати `RemovedInDjango60Warning` про `CheckConstraint.check` —
> це попередження про майбутню версію, а не помилка: тести однаково проходять.

---

## Архітектура коротко

Запит проходить шари згори вниз, відповідь повертається назад. Кожен шар знає тільки про той, що під ним.

```mermaid
flowchart TD
    B["Браузер"]
    U["hello_project/urls.py → hello_app/urls.py<br/>яка адреса → яка view"]
    V["hello_app/views.py<br/>HTTP: request → response"]
    F["hello_app/forms.py<br/>перевірка даних + вигляд форми (crispy)"]
    SEL["hello_app/selectors.py<br/>читання"]
    SVC["hello_app/services.py<br/>запис і правила"]
    M["hello_app/models.py · ORM"]
    DB[("db.sqlite3")]
    T["шаблони: base → dashboard → сторінка<br/>+ context_processors.sidebar_context"]
    B -- "request" --> U
    U --> V
    V -- "request.POST" --> F
    F -- "cleaned_data" --> V
    V -- "user, фільтри" --> SEL
    V -- "прості аргументи" --> SVC
    SEL -- "QuerySet" --> V
    SVC -- "об'єкт" --> V
    SEL --> M
    SVC --> M
    M -- "SQL" --> DB
    V -- "context" --> T
    T -- "HTML" --> B
```

| Питання | Хто відповідає | Файл |
|---|---|---|
| Яка адреса — яка функція? | маршрути | `hello_app/urls.py` |
| Що прийшло і що відповісти? | view | `hello_app/views.py` |
| Чи правильні дані? Як виглядає форма? | форма | `hello_app/forms.py` |
| Що показати? | selector | `hello_app/selectors.py` |
| Що зробити і за якими правилами? | service | `hello_app/services.py` |
| Як це лежить у базі? | модель | `hello_app/models.py` |
| Як виглядає сторінка? | шаблони | `templates/`, `hello_app/templates/` |

Докладно, з рівнями і таблицею «де шукати, якщо…» — [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) і презентація
[«Карта проєкту CrispyNotes»](../Карта%20проєкту%20CrispyNotes.html).

## Селектори і сервіси коротко

**Проблема.** Якщо view сама пише запити і правила, то правило «теги тільки свої» доведеться повторити в API (урок 36),
а щоб його перевірити — підіймати HTTP.

**Рішення.** View лишає собі тільки HTTP, а роботу з базою віддає двом файлам:

| | `selectors.py` | `services.py` |
|---|---|---|
| Питання | **що показати?** | **що зробити?** |
| SQL | тільки `SELECT` | `INSERT` / `UPDATE` / `DELETE` |
| Приймає | `user`, `pk`, фільтри | прості значення з `form.cleaned_data` |
| Повертає | QuerySet, об'єкт або `None` | об'єкт або `(ok, причина)` |
| Ніколи | не змінює базу | не бачить `request`, не робить `redirect` |

View у базу не ходить взагалі — навіть щоб знайти один об'єкт. Селектор повертає `None`, коли об'єкта немає
або він чужий, а view перетворює `None` на 404 через маленький помічник `found()`:

```python
def found(obj):
    """None від селектора → сторінка 404. Інакше — сам об'єкт."""
    if obj is None:
        raise Http404
    return obj
```

```python
note = found(selectors.get_own_note(request.user, pk))
```

Як це виглядає у view (`hello_app/views.py`, `note_create`):

```python
form = NoteForm(request.POST, user=request.user)
if form.is_valid():
    tags = form.cleaned_data.get('tags')
    tag_ids = [t.id for t in tags] if tags else None
    note = services.create_note(
        user=request.user,
        title=form.cleaned_data['title'],
        content=form.cleaned_data.get('content', ''),
        priority=form.cleaned_data.get('priority', 1),
        notebook=form.cleaned_data.get('notebook'),
        is_pinned=form.cleaned_data.get('is_pinned', False),
        tag_ids=tag_ids,
    )
```

Вигода, яку видно одразу: правило перевіряється тестом **без браузера і без URL** (`hello_app/tests.py`):

```python
def test_create_note_ignores_foreign_tags(self):
    own = Tag.objects.create(user=self.olena, name="робота")
    foreign = Tag.objects.create(user=self.bob, name="чужий")
    note = services.create_note(user=self.olena, title="План", tag_ids=[own.id, foreign.id])
    self.assertEqual([tag.name for tag in note.tags.all()], ["робота"])
```

Усі 23 селектори і 28 сервісів, транзакції, «так було → так стало» (як views перестали ходити в базу) і вправи —
[docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md). Презентація — [«Селектори і сервіси»](../Селектори%20і%20сервіси.html).

## Crispy коротко

**Ментальний зсув.** Ми перестаємо **писати** HTML форми і починаємо **описувати** її структуру Python-об'єктами.
HTML стає результатом, який генерує crispy.

| Хто | Що робить | Де |
|---|---|---|
| Django Form | поля, перевірка, помилки | `class NoteForm(forms.ModelForm)` |
| `FormHelper` | тег `<form>`: method, id, action | `self.helper = FormHelper()` |
| `Layout` | дерево розмітки: секції, рядки, колонки, кнопки | `self.helper.layout = Layout(...)` |
| тег `{% crispy form %}` | обходить дерево і збирає HTML | шаблон сторінки |
| template pack `crispy-bootstrap5` | знає, який HTML потрібен саме для Bootstrap 5 | пакет + `CRISPY_TEMPLATE_PACK` |

Що **не** змінюється від crispy: поля, `is_valid()`, `cleaned_data`, view, redirect, сервіс. Він міняє лише те, хто пише HTML полів.

У проєкті використано 8 об'єктів розмітки: `Layout`, `Fieldset`, `Field`, `Row`, `Column`, `Div`, `HTML`, `Submit` —
і 6 налаштувань helper-а: `form_method`, `form_id`, `form_action`, `form_tag`, `form_show_labels`, `layout`.

- Усі об'єкти (і ті, яких у проєкті немає) зі справжнім HTML, таблиця атрибутів `FormHelper`, шпаргалка «хочу… → пиши…» — [docs/CRISPY.md](docs/CRISPY.md).
- Де ще знадобляться форми — магазин, бронювання, анкети — [docs/FORMS_BEYOND_NOTES.md](docs/FORMS_BEYOND_NOTES.md).
- Презентація — [«Як працює Crispy»](../Як%20працює%20Crispy.html).
- У цьому README: [03 · еволюція форм](#03--forms-evolution), [04 · FormHelper + Layout](#04--formhelper--layout), [Крок 7](#крок-7--tier-3-crispy).

## Стилі проєкту

У проєкті два файли стилів: `hello_app/static/hello_app/css/app.css` (стилі застосунку) і `static/css/project.css` (змінні рівня проєкту). У `templates/base.html` стилі підключено в такому порядку: Bootstrap 5.3.3 з CDN → Bootstrap Icons з CDN → `app.css` → порожній блок `extra_css`. `app.css` іде після Bootstrap, тому при однаковій «силі» правил перемагає він; свої кольори він задає власними CSS-змінними (`--main-bg`, `--accent` …) і перекриває Bootstrap через `!important`, а змінні Bootstrap (`--bs-…`) не чіпає. `project.css` зараз **не підключений у жодному шаблоні** (тегу `<link>` для нього немає), тому на сторінках діє тільки `app.css`; якщо додати `<link>` на `project.css` після `app.css`, перемагатиме `project.css`. У жодному з файлів немає `@media` — адаптивність дають класи сітки Bootstrap у шаблонах.

| Клас / селектор | Файл | Де використано (шаблон → елемент) | Навіщо |
|---|---|---|---|
| `:root` (15 змінних: `--sidebar-*`, `--topbar-bg`, `--main-bg`, `--card-*`, `--text-*`, `--accent`, `--focus-ring`) | `app.css` | Правила `app.css`; ще `templates/layouts/dashboard.html` → `style="color: var(--text-primary)"`, `var(--accent)` (бренд, заголовок topbar, меню користувача). Змінна `--sidebar-accent` ніде не читається | Темна палітра в одному місці: змінив значення — змінилось усюди |
| `body` | `app.css` | `templates/base.html` → `<body>` (усі сторінки, зокрема `login.html`, `register.html`, `index.html`) | Фон сторінки, колір і розмір тексту, висота рядка |
| `:focus-visible` | `app.css` | Будь-який елемент у фокусі з клавіатури на всіх сторінках | Помітне фіолетове кільце фокуса замість рамки браузера (доступність) |
| `.topbar` | `app.css` | `templates/layouts/dashboard.html` → `<header class="topbar …">` | Верхня панель: мінімальна висота 56px, темний фон, лінія знизу |
| `.sidebar` | `app.css` | `templates/layouts/dashboard.html` → `<nav id="sidebar" class="sidebar …">` | Фон бічної панелі, лінія справа, заборона стискати панель |
| `.sidebar-label` | `app.css` | `templates/layouts/dashboard.html` → `<p class="sidebar-label …">` («Нотатки», «Задачі», «Записники», «Теги») | Дрібний приглушений підпис групи меню |
| `.sidebar .nav-link` | `app.css` | `templates/layouts/dashboard.html` → `<a class="nav-link …">` у списках `nav nav-pills` | Кольори, відступи і плавний перехід пунктів меню |
| `.sidebar .nav-link:hover` | `app.css` | Ті самі посилання, під мишкою | Світла підкладка під пунктом меню (колір тексту фактично не змінюється: його тримає `!important` у попередньому правилі) |
| `.sidebar .nav-link.active` | `app.css` | Ті самі посилання; клас `active` ставить шаблон за `request.resolver_match.url_name` | Позначка поточної сторінки: фіолетовий фон, текст і смужка зліва замість синьої «пігулки» Bootstrap |
| `.sidebar hr` | `app.css` | `templates/layouts/dashboard.html` → два `<hr>` у панелі | Тонкий роздільник груп меню в кольорах панелі |
| `.page-title` | `app.css` | `hello_app/templates/hello_app/note_list.html` → `<h5 class="page-title mb-0">` | Заголовок сторінки над списком нотаток |
| `.note-card` | `app.css` | `hello_app/templates/hello_app/note_list.html` → `<div class="card h-100 note-card …">` | Фон, рамка і заокруглення картки нотатки; перекриває `border-warning` закріпленої нотатки |
| `.note-card:hover` | `app.css` | Та сама картка, під мишкою | Картка піднімається на 2px, рамка і тінь стають фіолетовими |
| `.note-card .card-title a` | `app.css` | **Зараз у шаблонах не використовується**: у `note_list.html` `<a>` обгортає `<h6 class="card-title">`, а не лежить усередині нього | Задумано: біла назва нотатки без підкреслення |
| `.note-card .card-title a:hover` | `app.css` | **Зараз у шаблонах не використовується** (та сама причина) | Задумано: назва фіолетова під мишкою |
| `.note-card .card-text` | `app.css` | `hello_app/templates/hello_app/note_list.html` → `<p class="card-text small">` | Приглушений дрібніший текст прев'ю нотатки |
| `.note-card .card-footer` | `app.css` | `hello_app/templates/hello_app/note_list.html` → `<div class="card-footer bg-transparent …">` | Ледь світліша нижня смужка з лінією зверху; перекриває `bg-transparent` |
| `fieldset legend` | `app.css` | У шаблонах тегів немає; їх генерує crispy з `Fieldset(...)` у `NoteForm` (`hello_app/forms.py`) → видно в `hello_app/templates/hello_app/note_form.html` через `{% crispy form %}` | Заголовок секції форми: дрібний, великими літерами, з лінією під ним |
| `::-webkit-scrollbar` | `app.css` | Усі смуги прокрутки (Chrome, Edge, Safari) | Тонка смуга 6px |
| `::-webkit-scrollbar-track` | `app.css` | Те саме | Прозора доріжка смуги |
| `::-webkit-scrollbar-thumb` | `app.css` | Те саме | Напівпрозорий заокруглений повзунок |
| `::-webkit-scrollbar-thumb:hover` | `app.css` | Те саме, під мишкою | Яскравіший повзунок |
| `pre code` | `app.css` | **Зараз у шаблонах не використовується**: тегу `<pre>` немає в жодному шаблоні | Задумано: менший шрифт у блоках коду |
| `:root` (`--sidebar-width`, `--topbar-height`) | `project.css` | **Зараз у шаблонах не використовується**: файл не підключений, змінні ніхто не читає; ті самі числа записані напряму (`style="width: 260px"` у `dashboard.html`, `min-height: 56px` у `.topbar`) | Задумано: спільні розміри панелей для всього проєкту |

**Класи з `forms.py`.** Усі значення `css_class=` у crispy Layout у `hello_app/forms.py` — це тільки класи Bootstrap: `col-md-2 … col-md-9`, `form-check mt-2`, `form-check my-2`, `btn btn-primary me-2`, `btn btn-primary w-100`, `btn btn-outline-primary btn-sm`. Жодного класу з `app.css` чи `project.css` там немає. Єдиний зв'язок форм із нашими стилями — правило `fieldset legend`: воно спрацьовує за тегами, які crispy генерує з `Fieldset(...)` у `NoteForm`.

## Якщо щось не працює

Усі тексти помилок нижче — справжні: кожну відтворено на цьому проєкті (Django 5.2, django-crispy-forms 2.7, crispy-bootstrap5 2026.9).

### Помилки, які Django показує

| Що бачиш | Причина | Що зробити |
|---|---|---|
| `TemplateSyntaxError: Invalid block tag on line 1: 'crispy', expected 'endblock'. Did you forget to register or load this tag?` | у шаблоні немає `{% load crispy_forms_tags %}` | додай цей рядок угорі **цього** шаблону; від батьківського шаблону `load` не успадковується |
| `TemplateSyntaxError: Invalid filter: 'crispy'` | те саме, але для фільтра `{{ form\|crispy }}` | `{% load crispy_forms_tags %}` |
| `TemplateSyntaxError: 'crispy_forms_tags' is not a registered tag library. Must be one of: …` | `"crispy_forms"` немає в `INSTALLED_APPS` | додай у `hello_project/settings.py` |
| `TemplateDoesNotExist: bootstrap5/field.html` | `"crispy_bootstrap5"` немає в `INSTALLED_APPS` (пакет встановлено, але Django не шукає в ньому шаблони) | додай у `INSTALLED_APPS` |
| `AttributeError: 'Settings' object has no attribute 'CRISPY_TEMPLATE_PACK'` | у settings немає `CRISPY_TEMPLATE_PACK` | `CRISPY_TEMPLATE_PACK = "bootstrap5"` |
| `TemplateSyntaxError: crispy tag's template_pack argument should be in ('uni_form', 'bootstrap3', 'bootstrap4')` | немає `CRISPY_ALLOWED_TEMPLATE_PACKS`: типовий список не містить `bootstrap5` | `CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"` |
| `ModuleNotFoundError: No module named 'hello_app.urls'` під час `makemigrations` чи `runserver` | `hello_project/urls.py` уже підключає `hello_app.urls`, а файла ще немає (збірка з нуля, до кроку С11) | створи `hello_app/urls.py` ([С11](#с11--маршрути-hello_appurlspy)) і повтори команду |
| `TypeError: BaseModelForm.__init__() got an unexpected keyword argument 'user'` | у формі, якій передають `user=…`, `__init__` не забирає цей аргумент | `def __init__(self, *args, user=None, **kwargs)` — як у `NoteForm` |
| `OperationalError: no such table: hello_app_note` | не застосовано міграції | `python manage.py migrate` |
| Сторінка `403 Forbidden` з текстом «Помилка перевірки CSRF. Запит відхилений.» після надсилання форми | у власному `<form method="post">` немає `{% csrf_token %}` (з фільтром `\|crispy` і з `form_tag = False` його пишеш ти) | додай `{% csrf_token %}` одразу після `<form …>` |

### Помилки, які мовчать

Сторінка відкривається, червоного тексту немає — але працює не так. Вони найпідступніші.

| Що бачиш | Причина | Що зробити |
|---|---|---|
| Поля немає на сторінці; у консолі сервера `Could not resolve form field 'titel'.` | помилка в назві поля в `Layout` | виправ назву. Щоб crispy падав голосно, додай у settings `CRISPY_FAIL_SILENTLY = False` |
| Форма не зберігається і не показує жодної помилки | обов'язкове поле є в `Meta.fields`, але його забули в `Layout`: поля не видно, помилку `Це поле обов'язкове.` показати ніде | кожне поле з `Meta.fields` має бути в `Layout` (або `self.helper.render_unmentioned_fields = True`) |
| У консолі `A field should only be rendered once: title` | те саме поле згадане в `Layout` двічі | прибери повтор |
| Форма поводиться дивно; у HTML (`Ctrl+U`) два теги `<form>` один в одному | `{% crispy form %}` стоїть усередині власного `<form>`, а у формі немає `form_tag = False` | або прибери свій `<form>`, або додай `self.helper.form_tag = False` |
| Поля є, а секцій, колонок і кнопки немає | у шаблоні `{{ form\|crispy }}` замість `{% crispy form %}`: фільтр не читає `Layout` | заміни на тег |
| Форма без стилів, хоча класи `form-control` у HTML є | не підключено Bootstrap CSS: crispy додає класи, а не CSS | перевір `<link … bootstrap.min.css>` у `templates/base.html` і доступ до інтернету (CDN) |
| Кнопка має два кольори одразу: `class="btn btn-primary btn btn-outline-primary btn-sm"` | `css_class` у `Submit` **дописує** класи до типових `btn btn-primary`, а не замінює їх | так працює `Submit`; потрібна інша кнопка — `StrictButton` (див. [docs/CRISPY.md](docs/CRISPY.md)) |
| Пошук `пла` не знаходить нотатку «План» | SQLite не вміє порівнювати кирилицю без урахування регістру (`icontains`) | шукай з тим самим регістром; у PostgreSQL працює |

---

## 01 · TEMPLATE SOUP

> **"Template Soup"** — коли шаблони містять повторювані блоки HTML:
> `<nav>`, `<header>`, Bootstrap CDN — скопійовані в кожному файлі.
> При зміні навігації → правиш 20 файлів.

### Проблема: дублювання на рівні шаблонів

Те саме дублювання є і всередині форми. Ось **одне** поле, написане руками з Bootstrap:

```html
<div class="mb-3">
  <label for="{{ form.title.id_for_label }}" class="form-label">
    {{ form.title.label }}
    <span class="text-danger">*</span>
  </label>
  {{ form.title }}
  {% for error in form.title.errors %}
  <div class="invalid-feedback d-block">{{ error }}</div>
  {% endfor %}
</div>

<!-- ... повторити для кожного поля ... -->
```

Це **Tier 2** — ручний Bootstrap HTML. Проблеми:

| Проблема | Приклад |
|----------|---------|
| Дублювання | 9–14 рядків на поле × 6 полів `NoteForm` ≈ 80 рядків тільки для форми |
| Зміна класу | Хочеш `form-control-lg` → правиш кожне поле у кожному шаблоні |
| Синхронізація | Додав поле у `models.py` → не забудь оновити і `forms.py`, і шаблон |
| Немає системи | Кожен розробник пише "трошки по-своєму" |

### Рішення: розподіл відповідальності

```
БУЛО (Tier 2):
  forms.py:    поля + widget attrs + validation
  template:    label + input + error + help_text   ← 80 рядків HTML

СТАЛО (Tier 3):
  forms.py:    поля + FormHelper + Layout           ← опис структури Python-кодом
  template:    {% crispy form %}                    ← 1 рядок
```

> **Ключова ідея:** Форма — це **Python об'єкт**. Її структура описується Python-кодом (Layout),
> а не HTML у шаблоні. Шаблон стає тонким — тільки вказує де рендерити.

Як саме відповідальності «переїжджають» із шаблону в Python, крок за кроком, — у презентації
[«Як працює Crispy»](../Як%20працює%20Crispy.html) (екран «Відповідальності переїжджають із шаблону в Python»).

---

## 02 · TEMPLATE INHERITANCE

> **"Не повторюй HTML — успадковуй."**
> Django дозволяє будувати шаблони як дерево: батько визначає структуру, дитина — контент.

```
templates/base.html                  ← Рівень 1: HTML-оболонка
│  Bootstrap CDN, app.css, <body>
│  {% block body %}
│
└── templates/layouts/dashboard.html ← Рівень 2: макет кабінету
       Sidebar + Topbar + Django Messages
       {% block topbar_title %}
       {% block content %}
       │
       ├── hello_app/note_list.html       ← Рівень 3: контент сторінки
       ├── hello_app/note_form.html
       ├── hello_app/notebook_list.html
       └── hello_app/tag_form.html
```

| | Без наслідування | З 3-рівневою ієрархією |
|--|-----------------|----------------------|
| Нова сторінка | Скопіювати весь HTML | `{% extends %}` + два блоки |
| Зміна навігації | Правити всі файли | Тільки `dashboard.html` |
| Bootstrap CDN | Кожен файл | Тільки `base.html` |
| Sidebar | Копіювати у кожен файл | Один раз у `dashboard.html` |

Реальний код усіх трьох рівнів, схема «як Django збирає сторінку» і пояснення кожного блока —
[docs/TEMPLATES.md](docs/TEMPLATES.md#2-рішення-три-рівні-шаблонів).

---

## 03 · FORMS EVOLUTION

> Три рівні еволюції форм — від "просто працює" до "красиво і без дублювання".

### Таблиця порівняння

| Tier | Де дивитись | Метод | Шаблон | `forms.py` | Де Bootstrap-класи |
|------|-------------|-------|--------|-----------|--------------------|
| **1 — Raw** | [Крок 5](#крок-5--tier-1-raw) цього README | `{{ form.as_p }}` | 5 рядків | 27 рядків | Ніде (немає стилів) |
| **2 — Manual** | [`django_bootstrap_project/`](../django_bootstrap_project/) | Ручний HTML | 78 рядків | 30 рядків | У `widgets` **і** в шаблоні |
| **3 — Crispy** | **цей проєкт** `/notes/new/` | `{% crispy form %}` | **1 рядок** | 55 рядків | Ніде руками — їх додає crispy |

> Числа — для тієї самої `NoteForm` на 6 полів, написаної трьома способами і перевіреної запуском.
> У самому `django_bootstrap_project` форма має лише 2 поля, тому там вистачило циклу `{% for field in form %}`.

Всі три підходи використовують **ту саму** форму і ту саму view. Різниця — тільки спосіб рендерингу.

**Що де живе на кожному рівні:**

| Відповідальність | Tier 1 | Tier 2 | Tier 3 |
|---|---|---|---|
| Поля, перевірка, підписи | `forms.py` | `forms.py` | `forms.py` |
| Розмітка поля (label + input + помилка + help) | Django сам: `<p><label><input>` | **шаблон, руками** | crispy (template pack) |
| Bootstrap-класи | немає | `widgets` у `forms.py` + шаблон | crispy (template pack) |
| Структура: секції, рядки, колонки | немає | **шаблон, руками** | `Layout` у `forms.py` |
| Тег `<form>`, CSRF, кнопка | шаблон | шаблон | `FormHelper` і `Submit` у `forms.py` |

---

### Tier 1: Raw Django — `{{ form.as_p }}`

```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit">Зберегти</button>
</form>
```

**Що генерується** (справжній вивід для поля `title`):

```html
<p>
  <label for="id_title">Заголовок:</label>
  <input type="text" name="title" maxlength="200" required id="id_title">
</p>
```

Жодного `class="form-control"`, жодних Bootstrap-стилів.
Валідація **працює**, але виглядає погано.

> **Коли використовувати:** швидко перевірити, що форма взагалі працює. Не для готового сайту.

---

### Tier 2: Manual Bootstrap HTML

Класи для самих полів задають у `forms.py` — так зроблено в `django_bootstrap_project`:

```python
class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']
        widgets = {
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
```

А все навколо поля — підпис, зірочку, помилки, підказку — пишуть у шаблоні для кожного поля:

```html
<form method="post">
  {% csrf_token %}

  <div class="mb-3">
    <label for="{{ form.title.id_for_label }}" class="form-label">
      {{ form.title.label }}
      {% if form.title.field.required %}<span class="text-danger">*</span>{% endif %}
    </label>
    {{ form.title }}
    {% for error in form.title.errors %}
    <div class="invalid-feedback d-block">{{ error }}</div>
    {% endfor %}
  </div>

  <!-- ... те саме для priority, notebook, content, tags, is_pinned ... -->

  <button type="submit" class="btn btn-primary">Зберегти</button>
</form>
```

**Проблеми Tier 2:**
- вигляд форми **розірваний між двома файлами**: класи — у `widgets`, розмітка — в шаблоні;
- близько 80 рядків HTML на форму з 6 полів;
- додав поле в `models.py` → правиш і `forms.py`, і шаблон;
- 10 форм у застосунку — сотні рядків схожого HTML.

> **Де цей підхід:** у [`django_bootstrap_project/`](../django_bootstrap_project/) (рефакторинг 1 цього уроку) — саме так там написані форми.
> Це нормальний підхід для невеликих проєктів. У цьому проєкті так написано `templates/registration/login.html`.

---

### Tier 3: Crispy Forms — `{% crispy form %}`

Скорочено з `hello_app/forms.py` (повний код — [Крок 7](#крок-7--tier-3-crispy)):

```python
from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Submit, Row, Column, Fieldset, HTML, Div, Field
)

class NoteForm(forms.ModelForm):
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'note-form'
        self.helper.layout = Layout(
            Fieldset(
                'Основна інформація',
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                Row(
                    Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8'),
                ),
            ),
            Fieldset(
                'Зміст нотатки',
                Field('content', rows=4, placeholder='Текст нотатки...'),
            ),
            Fieldset(
                'Теги та параметри',
                Field('tags', size=3),
                Div(
                    Field('is_pinned'),
                    css_class='form-check mt-2',
                ),
            ),
            HTML('<hr class="my-4">'),
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )
```

```html
{% load crispy_forms_tags %}
{% crispy form %}
```

**Що генерується автоматично:**
- `<form id="note-form" method="post">` + CSRF-токен
- `<div id="div_id_title" class="mb-3">` для кожного поля
- `<label class="form-label requiredField">` із зірочкою `<span class="asteriskField">*</span>` для обов'язкових
- `<input class="textinput form-control">` або `<select class="select form-select">`
- після невдалого POST — клас `is-invalid` на полі і `<div id="id_title_error" class="invalid-feedback">` з текстом помилки
- `<div class="form-text">` для help_text
- `<fieldset>` з `<legend>` для Fieldset
- `<div class="row ">` для Row, `<div class="col-md-4">` для Column

---

## 04 · FORMHELPER + LAYOUT

> **FormHelper** — об'єкт, прикріплений до форми, що описує:
> - Атрибути `<form>` тегу (method, action, id, class)
> - Поведінку рендерингу
> - Layout — структуру та порядок полів

### Архітектура FormHelper

```
NoteForm
│
├── fields (Django стандарт)
│   ├── title     CharField
│   ├── content   CharField (Textarea)
│   └── ...
│
└── helper = FormHelper()          ← crispy додає сюди
    ├── form_method = 'post'       ← <form method="post">
    ├── form_id = 'note-form'      ← <form id="note-form">
    ├── form_tag = True            ← рендерити <form>...</form> (значення за замовчуванням)
    └── layout = Layout(...)       ← структура полів
        ├── Fieldset(...)          ← <fieldset><legend>
        │   ├── Field('title')     ← блок поля: label + input + помилки + help
        │   └── Row(...)           ← <div class="row ">
        │       ├── Column(...)    ← <div class="col-md-4">
        │       └── Column(...)    ← <div class="col-md-8">
        ├── HTML('<hr ...>')       ← довільний HTML
        └── Submit(...)            ← <input type="submit" class="btn btn-primary …">
```

### Конвеєр рендерингу

```
{% crispy form %}
     │
     ▼
тег шаблону (crispy_forms_tags.py)
     │  бере form з контексту
     │  читає form.helper і form.helper.layout
     ▼
обхід дерева Layout
     │
     ├── Fieldset            → bootstrap5/layout/fieldset.html
     │   ├── Field('title')  → bootstrap5/field.html  (дані поля дає Django Form)
     │   └── Row             → bootstrap5/layout/row.html
     │       └── Column      → bootstrap5/layout/column.html
     ├── HTML                → рядок як є
     └── Submit              → bootstrap5/layout/baseinput.html
     │
     ▼
bootstrap5/whole_uni_form.html  → <form> + CSRF навколо
     │
     ▼
Bootstrap 5 HTML
(form-control, mb-3, row, col-md-4, invalid-feedback...)
```

Шаблони `bootstrap5/…` лежать у пакеті `crispy-bootstrap5` — це і є **template pack**.
Покроково, з реальним HTML кожного вузла, — презентація [«Як працює Crispy»](../Як%20працює%20Crispy.html).

### Атрибути Layout об'єктів

Правило: **невідомі іменовані аргументи `Field` стають HTML-атрибутами** поля.

| Пишеш | Отримуєш у HTML |
|---|---|
| `Field('title', placeholder='Підказка')` | `placeholder="Підказка"` на `<input>` |
| `Field('content', rows=4)` | `rows="4"` на `<textarea>` |
| `Field('title', autofocus=True)` | `autofocus="True"` — курсор одразу стоїть у полі, коли сторінка відкрилась |
| `Field('title', data_bs_toggle='tooltip')` | `data-bs-toggle="tooltip"` (підкреслення → дефіс) |
| `Field('title', css_class='form-control-lg')` | клас **на полі**: `class="form-control-lg textinput form-control"` |
| `Field('title', wrapper_class='col-6')` | клас **на обгортці**: `<div id="div_id_title" class="mb-3 col-6">` |

Повний словник об'єктів — [docs/CRISPY.md](docs/CRISPY.md).

### Де crispy vs де ручний HTML — правило

| Ситуація | Підхід | Приклад у проєкті |
|----------|--------|---|
| Форма займає цілу сторінку | `{% crispy form %}` — повний контроль через Layout | `note_form.html`, `notebook_form.html`, `tag_form.html` |
| Форма вбудована в чужий `<form>` | `{% crispy form %}` + `form_tag = False` | `todo_detail.html`, `shopping_detail.html` |
| Чужа форма без helper, просто Bootstrap-стилі | `{{ form\|crispy }}` — тільки поля; `<form>`, CSRF і кнопку пишеш сам | `registration/register.html` |
| Одне поле вбудоване в свою розмітку | `{{ form.title\|as_crispy_field }}` | у проєкті немає |
| Одне-два поля і кнопка | руками, без crispy | пошук у `dashboard.html`, `registration/login.html` |

---

## 05 · DASHBOARD ARCHITECTURE

> **SaaS Dashboard** — UI-паттерн для застосунків:
> фіксований sidebar зліва, topbar зверху, scrollable контент по центру.
> Gmail, Notion, Linear — всі побудовані на цьому паттерні.

```
┌──────────┬───────────────────────────────────────────────────┐
│          │  Topbar: заголовок / пошук / юзер-dropdown        │
│ Sidebar  ├───────────────────────────────────────────────────┤
│          │                                                   │
│ Бренд    │  ← {% block content %}                            │
│ ─────    │                                                   │
│ НОТАТКИ  │  Нотатки / Форма / Записники / Задачі...         │
│  Записн. │                                                   │
│  Всі     │                                                   │
│  + Нова  │                                                   │
│ ЗАДАЧІ   │                                                   │
│  Справи  │                                                   │
│  Покупки │                                                   │
│ ─────    │                                                   │
│ [Запис.] │  (якщо є)                                         │
│ ТЕГИ     │                                                   │
│  + Новий │                                                   │
└──────────┴───────────────────────────────────────────────────┘
```

Три ідеї, на яких тримається dashboard:

| Ідея | Що це дає | Де в коді |
|---|---|---|
| **Context processor** | записники, теги й лічильники є в **кожному** шаблоні — view їх не передає | `hello_app/context_processors.py` + `TEMPLATES` у `settings.py` |
| **Active state** | меню саме підсвічує поточну сторінку через `request.resolver_match.url_name` | `templates/layouts/dashboard.html` |
| **Messages → alerts** | повідомлення після redirect показуються як алерти Bootstrap | `dashboard.html` + `MESSAGE_TAGS` у `settings.py` |

Реальний код context processor, пояснення `try/except OperationalError`, форми пошуку і виходу у topbar —
[docs/TEMPLATES.md](docs/TEMPLATES.md#6-sidebar-і-context-processor).

---

## Крок 1 — Settings

Фрагменти `hello_project/settings.py` (повний файл — [С3](#с3--hello_projectsettingspy)):

```python
INSTALLED_APPS = [
    ...
    "crispy_forms",       # core: FormHelper, Layout objects
    "crispy_bootstrap5",  # Bootstrap5 template pack
    "debug_toolbar",
    "hello_app",
]

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
```

| Рядок | Навіщо | Що буде без нього |
|---|---|---|
| `"crispy_forms"` | ядро: `FormHelper`, `Layout`, теги шаблону | `'crispy_forms_tags' is not a registered tag library` |
| `"crispy_bootstrap5"` | template pack: шаблони шматків HTML для Bootstrap 5 | `TemplateDoesNotExist: bootstrap5/field.html` |
| `CRISPY_ALLOWED_TEMPLATE_PACKS` | які pack-и дозволено | `crispy tag's template_pack argument should be in ('uni_form', 'bootstrap3', 'bootstrap4')` |
| `CRISPY_TEMPLATE_PACK` | який pack брати за замовчуванням | `'Settings' object has no attribute 'CRISPY_TEMPLATE_PACK'` |

```python
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "hello_app.context_processors.sidebar_context",
            ],
        },
    },
]
```

```python
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG:   'secondary',
    messages_constants.INFO:    'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR:   'danger',
}
```

```python
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/notes/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
```

> **Чому `"DIRS": [BASE_DIR / "templates"]`?**
> `base.html` і `layouts/dashboard.html` — глобальні шаблони, не прив'язані до app.
> Django шукає шаблони у двох місцях: `DIRS` (глобальні) і `APP_DIRS` (у кожному app).
>
> **Чому `ERROR: 'danger'`?** У Bootstrap клас називається `alert-danger`, а не `alert-error`.

---

## Крок 2 — base.html

**Місце:** `templates/base.html`

`base.html` — HTML-скелет. Тут ТІЛЬКИ:
- DOCTYPE, `<head>`, `<body>`, темна тема `data-bs-theme="dark"`
- Bootstrap 5 і Bootstrap Icons з CDN
- наш `hello_app/css/app.css`
- блоки `title`, `extra_css`, `body` (з `content` усередині), `extra_js`

> **Правило:** base.html не знає нічого про sidebar, навігацію або контент.
> Він відповідає тільки за: "я правильний HTML5 документ з Bootstrap".

Реальний файл із поясненням кожного рядка — [docs/TEMPLATES.md](docs/TEMPLATES.md#3-рівень-1--basehtml); повний файл — [С12](#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти).

---

## Крок 3 — layouts/dashboard.html

**Місце:** `templates/layouts/dashboard.html`

Рівень 2 ієрархії. Він:
- Extends `base.html`
- Заповнює `{% block body %}` повною Dashboard-розміткою: sidebar, topbar, Django messages
- Надає два слоти для дочірніх шаблонів:
  - `{% block topbar_title %}` — заголовок у topbar
  - `{% block content %}` — основний контент сторінки

Скелет, підсвічування активного пункту меню, дві форми у topbar (пошук — GET, вихід — POST) —
[docs/TEMPLATES.md](docs/TEMPLATES.md#4-рівень-2--layoutsdashboardhtml); повний файл (197 рядків) — [С12](#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти).

---

## Крок 4 — Сторінки

**Місце:** `hello_app/templates/hello_app/`

Дочірні шаблони (рівень 3) пишуть **тільки контент**. Sidebar, topbar, Bootstrap — безкоштовно.

Початок `note_list.html`:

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

Докладніше — [docs/TEMPLATES.md](docs/TEMPLATES.md#5-рівень-3--сторінки); усі сторінки повністю — [С13](#с13--сторінки-застосунку-рівень-3).

---

## Крок 5 — Tier 1: Raw

**Мета:** показати що є у Django "з коробки", без жодних стилів.

> Окремої сторінки з Tier 1 у проєкті немає — це те, що Django дає «з коробки».
> Щоб побачити його наживо, тимчасово заміни в `note_form.html` рядок `{% crispy form %}` на блок нижче.

```html
<form method="post">
  {% csrf_token %}
  {{ form.as_p }}
  <button type="submit" class="btn btn-warning">Зберегти</button>
</form>
```

View при цьому **не змінюється** — це та сама `note_create` (див. [Крок 7](#порівняння-views-для-tier-3)).

**Що `as_p` генерує для `title`** (справжній вивід):

```html
<p>
  <label for="id_title">Заголовок:</label>
  <input type="text" name="title" maxlength="200" required id="id_title">
</p>
```

Немає `class="form-control"`. Немає Bootstrap. Виглядає погано, але **функціонує коректно**.

---

## Крок 6 — Tier 2: Manual

**Мета:** показати повний Bootstrap HTML — щоб зрозуміти від чого рятує Tier 3.

> Tier 2 реалізовано у [`django_bootstrap_project`](../django_bootstrap_project/) — там форми з ручним Bootstrap HTML.
> Код нижче — те саме для одного поля `NoteForm`.

```html
<form method="post">
  {% csrf_token %}

  <div class="mb-3">
    <label for="{{ form.title.id_for_label }}" class="form-label">
      {{ form.title.label }}
      {% if form.title.field.required %}<span class="text-danger">*</span>{% endif %}
    </label>
    {{ form.title }}
    {% for error in form.title.errors %}
    <div class="invalid-feedback d-block">{{ error }}</div>
    {% endfor %}
    {% if form.title.help_text %}
    <div class="form-text">{{ form.title.help_text }}</div>
    {% endif %}
  </div>

  <!-- ... те саме для priority, notebook, content, tags, is_pinned ... -->

  <button type="submit" class="btn btn-secondary">Зберегти</button>
</form>
```

**Підрахунок** для `NoteForm` на 6 полів (ми написали цей шаблон повністю і запустили):

```
шаблон:    78 рядків HTML
forms.py:  30 рядків (поля + widgets з класами form-control / form-select)
```

> Помнож на 9 форм цього проєкту → сотні рядків схожого HTML.
> Змінив Bootstrap-версію → правиш їх усі.

---

## Крок 7 — Tier 3: Crispy

**Мета:** замінити 78 рядків HTML у шаблоні на опис структури в Python.

### forms.py — повний код `NoteForm`

Реальний клас із `hello_app/forms.py` (без довгих коментарів; файл цілком — [С8](#с8--форми-hello_appformspy-ядро-уроку)):

```python
from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Submit, Row, Column, Fieldset, HTML, Div, Field
)
from .models import Note, Notebook, Tag, TodoList, ShoppingList, Reminder


class NoteForm(forms.ModelForm):

    class Meta:
        model = Note
        fields = ['title', 'content', 'priority', 'notebook', 'tags', 'is_pinned']
        labels = {
            'title': 'Заголовок',
            'content': 'Зміст',
            'priority': 'Пріоритет',
            'notebook': 'Записник',
            'tags': 'Теги',
            'is_pinned': 'Закріпити нотатку',
        }
        help_texts = {
            'notebook': 'Залиш порожнім — нотатка буде без записника.',
            'tags': 'Можна обрати кілька тегів.',
            'is_pinned': 'Закріплені нотатки відображаються першими.',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        if user is not None:
            self.fields['notebook'].queryset = Notebook.objects.filter(user=user)
            self.fields['tags'].queryset = Tag.objects.filter(user=user)
        else:
            self.fields['notebook'].queryset = Notebook.objects.none()
            self.fields['tags'].queryset = Tag.objects.none()

        self.fields['notebook'].empty_label = '── Без записника ──'
        self.fields['notebook'].required = False

        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'note-form'

        self.helper.layout = Layout(
            Fieldset(
                'Основна інформація',
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                Row(
                    Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8'),
                ),
            ),
            Fieldset(
                'Зміст нотатки',
                Field('content', rows=4, placeholder='Текст нотатки...'),
            ),
            Fieldset(
                'Теги та параметри',
                Field('tags', size=3),
                Div(
                    Field('is_pinned'),
                    css_class='form-check mt-2',
                ),
            ),
            HTML('<hr class="my-4">'),
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )
```

**Рядок за рядком:**

| Рядок | Що робить | Чому саме так |
|---|---|---|
| `class Meta` без `widgets` | поля, підписи, підказки | класи Bootstrap більше не пишемо — їх додає crispy |
| `def __init__(self, *args, user=None, **kwargs)` | приймає власний аргумент `user` | view передає `NoteForm(request.POST, user=request.user)`; `user` названо окремо, тож він **не потрапляє** в `**kwargs` |
| `super().__init__(*args, **kwargs)` | створює `self.fields` | якби `user` лишився в `kwargs`, Django впав би: `TypeError: BaseModelForm.__init__() got an unexpected keyword argument 'user'` |
| `self.fields['notebook'].queryset = …filter(user=user)` | у списку — лише свої записники | безпека: Олена не побачить і не вибере записник Боба |
| `else: … .none()` | без `user` списки порожні | безпечне значення за замовчуванням: забув передати `user` — не побачиш нічого, а не все |
| `self.helper = FormHelper()` | створює helper | назва атрибута саме `helper`: тег `{% crispy form %}` шукає `form.helper` |
| `self.helper.form_method = 'post'` | `<form method="post">` + CSRF | |
| `self.helper.form_id = 'note-form'` | `<form id="note-form">` | за цим `id` форму знаходить тест |
| `self.helper.layout = Layout(…)` | дерево розмітки | діти — у порядку показу на сторінці |

> Helper створюється в `__init__`, а не на рівні класу, бо він потрібен **кожному екземпляру** форми
> і йому вже мають бути доступні готові поля (`self.fields` з'являється після `super().__init__`).

### note_form.html — весь шаблон

Реальний файл (без коментаря вгорі):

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

Від форми тут один рядок: `{% crispy form %}`. Ні `<form>`, ні `{% csrf_token %}`, ні кнопки — усе це намалює crispy.

### Що робить `{% crispy form %}` покроково

```
1. {% load crispy_forms_tags %} — підключає тег у цьому шаблоні

2. {% crispy form %} — тег бере змінну form з контексту

3. Знаходить form.helper — наш FormHelper з Layout

4. Обходить form.helper.layout зверху вниз:
   ├── Fieldset('Основна інформація', ...) →
   │     <fieldset>
   │       <legend>Основна інформація</legend>
   │       ...діти...
   │     </fieldset>
   │
   ├── Field('title', placeholder='...', autofocus=True) →
   │     <div id="div_id_title" class="mb-3">
   │       <label for="id_title" class="form-label requiredField">
   │         Заголовок<span class="asteriskField">*</span>
   │       </label>
   │       <input type="text" name="title" maxlength="200"
   │              placeholder="Назва нотатки..." autofocus="True"
   │              class="textinput form-control" required id="id_title">
   │     </div>
   │
   ├── Row(Column('priority', css_class='col-md-4'), ...) →
   │     <div class="row ">
   │       <div class="col-md-4">...поле priority...</div>
   │       <div class="col-md-8">...поле notebook...</div>
   │     </div>
   │
   └── Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2') →
         <input type="submit" name="submit" value="Зберегти нотатку"
                class="btn btn-primary btn btn-primary me-2" id="submit-id-submit">

5. Загортає все в <form id="note-form" method="post"> і додає CSRF-токен
```

HTML у цьому блоці — справжній вивід crispy для цієї форми. Дві дрібниці, які видно тільки в ньому:

- кнопка — це `<input type="submit">`, а не `<button>`;
- класи `btn btn-primary` повторюються: `Submit` має їх за замовчуванням, а `css_class` **дописує** свої.

**Після невдалого POST** (порожній заголовок) той самий Layout малює поле вже з помилкою — у Layout для цього нічого писати не треба:

```html
<input type="text" name="title" maxlength="200" placeholder="Назва нотатки..." autofocus="True"
       class="textinput form-control is-invalid" required aria-invalid="true"
       aria-describedby="id_title_error" id="id_title">
<div id="id_title_error" class="invalid-feedback">
  <span id="error_1_id_title"><strong>Це поле обов&#x27;язкове.</strong></span>
</div>
```

Текст помилки дає Django Form (`form.errors`), crispy лише додає клас `is-invalid` і блок `invalid-feedback`.

### Порівняння views для Tier 3

Реальна `note_create` з `hello_app/views.py`. У ній **немає жодного слова про crispy**:

```python
@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            tags = form.cleaned_data.get('tags')
            tag_ids = [t.id for t in tags] if tags else None
            note = services.create_note(
                user=request.user,
                title=form.cleaned_data['title'],
                content=form.cleaned_data.get('content', ''),
                priority=form.cleaned_data.get('priority', 1),
                notebook=form.cleaned_data.get('notebook'),
                is_pinned=form.cleaned_data.get('is_pinned', False),
                tag_ids=tag_ids,
            )
            messages.success(request, f'✅ Нотатку "{note.title}" створено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(user=request.user)

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'title': 'Нова нотатка',
        'action': 'Створити',
    })
```

> **Висновок:** view викликає ту саму `services.create_note()` для всіх трьох рівнів.
> Crispy не змінює бізнес-логіку. Він змінює тільки те як форма **виглядає**.
> Куди йдуть `cleaned_data` далі — [docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md).

### Патерн: `form_tag = False` — вбудовані форми

Іноді форма є **частиною більшої сторінки**, а не окремою сторінкою.
Наприклад: список завдань + inline-форма для додавання нового завдання на тій самій сторінці.

**Проблема:** якщо у шаблоні вже є `<form action="/todo/5/items/add/">`, а crispy теж рендерить
`<form>` — виходить `<form>` у `<form>` — **невалідний HTML**, браузери ігнорують внутрішній тег.
Помилки Django при цьому не покаже.

**Рішення:** `self.helper.form_tag = False` — crispy не малює обгортку `<form>...</form>`.
Тег форми з потрібним `action` пише шаблон.

Реальна `TodoItemForm` з `hello_app/forms.py`:

```python
class TodoItemForm(forms.Form):
    text = forms.CharField(
        max_length=500,
        label='Завдання',
        widget=forms.TextInput(attrs={'placeholder': 'Нове завдання...', 'autofocus': True}),
    )
    due_date = forms.DateField(
        required=False,
        label='Термін',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.form_show_labels = False
        self.helper.layout = Layout(
            Row(
                Column(Field('text', placeholder='Нове завдання...'),
                       css_class='col-md-7'),
                Column(Field('due_date'), css_class='col-md-3'),
                Column(
                    HTML('<label class="form-label">&nbsp;</label>'),
                    Submit('submit', '+ Додати', css_class='btn btn-primary w-100'),
                    css_class='col-md-2',
                ),
            ),
        )
```

Реальний фрагмент `todo_detail.html`:

```html
<form method="post" action="{% url 'hello_app:todo_item_add' todo.pk %}">
  {% csrf_token %}
  {% crispy item_form %}
</form>
```

| Сценарій | `form_tag` |
|----------|-----------|
| Форма займає окрему сторінку (note_create, note_edit) | `True` (за замовчуванням) |
| Форма вбудована у сторінку (inline add item) | `False` |

> **Точність.** Навіть із `form_tag = False` crispy однаково виводить прихований CSRF-токен
> (бо `form_method` — `post`). Тому в HTML сторінки списку справ у цій формі токенів два: один від
> `{% csrf_token %}`, другий від crispy. Це не шкодить. А от із фільтром `{{ form|crispy }}`
> токена немає зовсім — там `{% csrf_token %}` обов'язково пишеш ти (як у `register.html`).

Третій варіант у проєкті — `ReminderForm` на сторінці нотатки: тег `<form>` малює crispy, а адресу
`action` задає view, бо вона залежить від нотатки:

```python
reminder_form = ReminderForm()
reminder_form.helper.form_action = reverse('hello_app:reminder_create', args=[pk])
```

---

## Крок 8 — Context Processor

**Місце:** `hello_app/context_processors.py`

Функція `sidebar_context(request)` викликається для **кожного** `render()` і додає в контекст чотири ключі:
`sidebar_notebooks`, `sidebar_tags`, `sidebar_todo_count`, `sidebar_shopping_count`.

Імпорти у файлі — саме такі:

```python
from django.db import OperationalError
from .selectors import get_user_notebooks, get_user_tags, get_sidebar_counts
```

У базу context processor сам не ходить: записники, теги й лічильники дають селектори.

Використання у будь-якому шаблоні (без передачі з View):

```html
{% for nb in sidebar_notebooks %}
  <a href="{% url 'hello_app:note_list' %}?notebook={{ nb.pk }}" ...>
```

> **Навіщо `try/except OperationalError`?**
> Context processor виконується при **кожному** запиті. Якщо міграція для нової таблиці
> ще не застосована (наприклад, під час розробки після `git pull`), QuerySet впаде з
> `OperationalError: no such table`. Guard дозволяє серверу продовжити роботу — лічильники
> просто повернуть 0 замість 500 помилки.
>
> **Важливо:** це коштує запитів на кожній сторінці.
> Тому selector повинен бути ефективним — `select_related`, `annotate`, не N+1.

Реальний код функції цілком і розбір — [docs/TEMPLATES.md](docs/TEMPLATES.md#6-sidebar-і-context-processor); файл — [С9](#с9--context-processor-hello_appcontext_processorspy).

---

## Крок 9 — Components

**Місце:** `templates/components/`

Компоненти — повторювані блоки UI, що використовуються через `{% include %}`.

> У поточних сторінках компоненти **ще не підключені** — це заготовки.
> Як підключити, написано в коментарі вгорі кожного файла.

| Компонент | Параметри | Що робить |
|---|---|---|
| `components/empty_state.html` | `icon` (без `bi-`), `title`, `description`, `cta_url`, `cta_label` | «тут поки нічого немає» з кнопкою дії |
| `components/pagination.html` | `page_obj` | номери сторінок; зберігає фільтри з адреси (`&q=…&tag=…`) |
| `components/confirm_modal.html` | `modal_id`, `title`, `body`, `form_action` | модальне вікно «Точно видалити?» з POST-формою |

```html
{% include 'components/empty_state.html' with icon="journal-text" title="Нотаток поки немає" description="Створи першу нотатку, щоб почати" cta_url=note_create_url cta_label="Створити нотатку" %}
```

```html
{% include 'components/pagination.html' with page_obj=page_obj %}
```

```html
{% include 'components/confirm_modal.html' with modal_id="deleteNote" title="Видалити нотатку?" body="Цю дію неможливо скасувати." form_action=delete_url %}
```

Розбір кожного компонента — [docs/TEMPLATES.md](docs/TEMPLATES.md#8-компоненти-для--include-); повні файли — [С12](#с12--шаблони-рівнів-1-і-2-вхід-і-компоненти).

---

<!-- FULL-BUILD:START -->
---

## Частина 2 — Повна збірка проєкту з нуля (увесь код)

> Розділи вище пояснюють **ідеї**: три рівні шаблонів, crispy, context processor.
> Тут — **увесь** проєкт файл за файлом, у тому порядку, в якому його збирають.
> Кожен файл наведено повністю, саме так, як він лежить у папці `crispy_notes_project/`.
> Якщо хочеш просто запустити готовий проєкт — дивись [Крок 0](#крок-0--запуск).
>
> **Кожен крок закінчується комітом**: один блок `git add …` і один блок `git commit -m "…"`.
> Так у тебе вийде історія з 15 зрозумілих кроків, і до будь-якого можна повернутись.
>
> **Чесно про порядок.** Після кроку С4 проєкт тимчасово **не запускається**: `hello_project/urls.py`
> уже підключає `hello_app.urls`, а цей файл з'явиться лише в С11. Будь-яка команда `manage.py` між С4 і С11
> закінчиться помилкою `ModuleNotFoundError: No module named 'hello_app.urls'`. Це нормально:
> ми пишемо файли в порядку «від даних до сторінок», а перевіряємо все разом у С11.

**Що отримаєш у кінці:**

| Адреса | Що там |
|---|---|
| `/` | головна-вітрина (для гостя), авторизованого перекидає на `/notes/` |
| `/accounts/login/`, `/register/` | вхід і реєстрація |
| `/notes/` … `/notes/<id>/delete/` | нотатки: список з пошуком і фільтрами, створення, перегляд, редагування, видалення |
| `/notebooks/`, `/tags/new/` | записники й теги |
| `/todo/…`, `/shopping/…` | списки справ і покупок, зі спільним доступом |
| `/notes/<id>/reminders/add/` | нагадування до нотатки |
| `/admin/` | адмінка |

> **Ядро уроку 35** — кроки С3 (settings), С8 (forms з FormHelper), С9 (context processor) і С12–С13 (три рівні шаблонів).
> Моделі, services/selectors, вхід і спільний доступ тут дано готовими, щоб dashboard мав що показувати; детально їх розбирають уроки 41 (вхід, права) і 45 (services/selectors).

### С1 — Нова папка, venv, пакети

Створи папку проєкту і перейди в неї:

```
mkdir crispy_notes_project
```

```
cd crispy_notes_project
```

Створи і активуй virtual environment (Windows PowerShell; Linux/Mac — `source venv/bin/activate`):

```
python -m venv venv
```

```
venv\Scripts\Activate.ps1
```

Створи файл `requirements.txt`:

```text title="requirements.txt"
Django>=5.2,<6.0
django-crispy-forms>=2.3
crispy-bootstrap5>=2024.2
django-debug-toolbar>=4.0
```

| Пакет | Навіщо |
|---|---|
| `Django` | фреймворк |
| `django-crispy-forms` | `FormHelper`, `Layout`, тег `{% crispy %}` |
| `crispy-bootstrap5` | «template pack»: як саме crispy малює поля в Bootstrap 5 |
| `django-debug-toolbar` | SQL-панель для розробки |

Встанови пакети:

```
pip install -r requirements.txt
```

Створи репозиторій Git:

```
git init
```

Створи файл `.gitignore` — щоб у коміти не потрапили віртуальне середовище, кеш Python і база:

```text
venv/
__pycache__/
db.sqlite3
```

> У репозиторії курсу окремого `.gitignore` в цій папці немає: ті самі правила вже є в кореневому `.gitignore`.

**Коміт кроку С1:**

```
git add requirements.txt .gitignore
```

```
git commit -m "Початок проєкту: залежності і .gitignore"
```

### С2 — Проєкт і застосунок

```
django-admin startproject hello_project .
```

```
python manage.py startapp hello_app
```

Створи папки для спільних шаблонів і статики (поза застосунком). PowerShell:

```
mkdir templates\layouts, templates\components, templates\registration, static\css
```

Linux / Mac:

```
mkdir -p templates/layouts templates/components templates/registration static/css
```

І папки застосунку для його шаблонів і CSS. PowerShell:

```
mkdir hello_app\templates\hello_app, hello_app\static\hello_app\css
```

Linux / Mac:

```
mkdir -p hello_app/templates/hello_app hello_app/static/hello_app/css
```

**Коміт кроку С2:**

```
git add manage.py hello_project hello_app
```

```
git commit -m "Створити Django-проєкт hello_project і застосунок hello_app"
```

### С3 — `hello_project/settings.py`

Заміни весь файл. Що тут нового порівняно з `django_bootstrap_project`:

- `crispy_forms` і `crispy_bootstrap5` в `INSTALLED_APPS` + `CRISPY_TEMPLATE_PACK = "bootstrap5"`;
- `TEMPLATES["DIRS"] = [BASE_DIR / "templates"]` — Django шукатиме шаблони ще й у кореневій `templates/` (там `base.html`, `layouts/`, `components/`, `registration/`);
- наш context processor `hello_app.context_processors.sidebar_context` — дані sidebar для кожної сторінки;
- `MESSAGE_TAGS` — рівні Django messages → кольори Bootstrap-алертів (`error` → `danger`);
- `STATICFILES_DIRS` — коренева папка `static/`;
- `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` — куди вести на вхід і після нього.

```python title="hello_project/settings.py"
"""
Django settings for crispy_notes_project.

Що нового порівняно з django_bootstrap_project:
  + crispy_forms      → FormHelper + Layout замість raw widget attrs
  + crispy_bootstrap5 → Bootstrap5 template pack для crispy
  - unfold            → прибрано (акцент цього проєкту — фронтенд, не адмін)
  - django_bootstrap5 → прибрано (crispy заміняє його для форм)

TEMPLATES → DIRS: [BASE_DIR / "templates"]
  → дозволяє шаблонам в templates/ (layouts/, components/) знаходитись поза apps
  → APP_DIRS: True → hello_app/templates/ теж шукається автоматично
"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = "django-insecure-crispy-notes-dev-key-change-in-production"

DEBUG = True

ALLOWED_HOSTS = []

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # ── Crispy Forms ────────────────────────────────────────────────────────────
    "crispy_forms",       # core: FormHelper, Layout objects
    "crispy_bootstrap5",  # Bootstrap5 template pack
    # ── Debug ────────────────────────────────────────────────────────────────────
    "debug_toolbar",
    # ── Our app ──────────────────────────────────────────────────────────────────
    "hello_app",
]

# ── Crispy Forms Config ──────────────────────────────────────────────────────────
# Tells crispy-forms which HTML/CSS to generate
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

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

INTERNAL_IPS = ["127.0.0.1"]

ROOT_URLCONF = "hello_project.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # ── DIRS: project-level templates (base.html, layouts/, components/) ──
        # Without this, {% extends 'layouts/dashboard.html' %} would fail!
        # APP_DIRS only searches <app>/templates/, not project root templates/
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,   # also searches hello_app/templates/hello_app/
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                # Sidebar: notebooks + tags available in every template
                "hello_app.context_processors.sidebar_context",
            ],
        },
    },
]

WSGI_APPLICATION = "hello_project.wsgi.application"

# ── Messages → Bootstrap alert variants ─────────────────────────────────────────
from django.contrib.messages import constants as messages_constants
MESSAGE_TAGS = {
    messages_constants.DEBUG:   'secondary',
    messages_constants.INFO:    'info',
    messages_constants.SUCCESS: 'success',
    messages_constants.WARNING: 'warning',
    messages_constants.ERROR:   'danger',
}

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "uk"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

# ── Static files ─────────────────────────────────────────────────────────────────
STATIC_URL = "/static/"
# STATICFILES_DIRS: project-level static/ (custom CSS overrides)
# hello_app/static/ is found automatically via APP_DIRS
STATICFILES_DIRS = [BASE_DIR / "static"]

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Auth redirects
LOGIN_URL = "/accounts/login/"
LOGIN_REDIRECT_URL = "/notes/"
LOGOUT_REDIRECT_URL = "/accounts/login/"
```

> `SECRET_KEY` тут навчальний. Для справжнього сайту ключ беруть зі змінної середовища (урок 50).

**Коміт кроку С3:**

```
git add hello_project/settings.py
```

```
git commit -m "Налаштування: crispy, шаблони, context processor, вхід"
```

### С4 — `hello_project/urls.py`

`accounts/` підключає вбудовані view Django для входу й виходу (`/accounts/login/`, `/accounts/logout/`). Шаблон входу вони шукають у `registration/login.html` — його створимо в кроці С12.

```python title="hello_project/urls.py"
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import path, include
from debug_toolbar.toolbar import debug_toolbar_urls

urlpatterns = [
    path("admin/", admin.site.urls),
    # Django built-in auth: login, logout, password change
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("hello_app.urls", namespace="hello_app")),
] + debug_toolbar_urls()
```

> Останній рядок підключає `hello_app.urls` — файл, якого **ще немає**. Він з'явиться в [С11](#с11--маршрути-hello_appurlspy).
> До того часу `python manage.py …` падатиме з `ModuleNotFoundError: No module named 'hello_app.urls'`.

**Коміт кроку С4:**

```
git add hello_project/urls.py
```

```
git commit -m "Маршрути проєкту: admin, accounts, hello_app"
```

### С5 — Моделі: `hello_app/models.py`

Дев'ять моделей. Кожен запис належить користувачу (`user = ForeignKey(User)`), тому кожен бачить лише своє.

| Модель | Що це | Зв'язки |
|---|---|---|
| `UserProfile` | профіль користувача | 1:1 з `User` |
| `Tag` | тег `#робота` | належить `User`; M:N з `Note` |
| `Notebook` | записник | належить `User`; 1:N з `Note` |
| `Note` | нотатка: `priority`, `is_pinned`, `is_archived` | записник (`SET_NULL`), теги (M:N) |
| `Reminder` | нагадування до нотатки | належить `Note` (`CASCADE`) |
| `TodoList` / `TodoItem` | список справ і його пункти | `shared_with` — з ким поділились |
| `ShoppingList` / `ShopItem` | список покупок і товари | `shared_with` — з ким поділились |

Нове порівняно з уроком 34: `ManyToManyField` (теги), `indexes` (прискорюють типові запити) і `CheckConstraint` (база сама не дасть записати пріоритет 7).

```python title="hello_app/models.py"
"""
models.py — Персональний менеджер записів

Модель Note з уроку 34, розширена записниками, тегами й власником.
У цьому проєкті акцент на Templates + Crispy Forms, а не на ORM.
Основи моделей і ORM — урок 34 (hello_project).

Архітектура (зв'язки між моделями):
    User ──1:1──► UserProfile
    User ──1:N──► Notebook, Note, Tag, TodoList, ShoppingList
    Notebook ──1:N──► Note        (SET_NULL)
    Note ──M:N──► Tag             (auto junction table)
    Note ──1:N──► Reminder        (CASCADE)
    TodoList ──1:N──► TodoItem    (CASCADE)
    ShoppingList ──1:N──► ShopItem (CASCADE)
"""

from django.conf import settings
from django.contrib.auth.models import User
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    display_name = models.CharField(max_length=100, blank=True)
    avatar_url = models.URLField(blank=True)
    timezone = models.CharField(max_length=50, default='UTC')
    bio = models.TextField(blank=True)

    def __str__(self):
        return f"Profile({self.user.username})"

    class Meta:
        verbose_name = 'Профіль користувача'
        verbose_name_plural = 'Профілі користувачів'


class Tag(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='tags')
    name = models.CharField(max_length=50)
    color = models.CharField(max_length=7, default='#808080')

    def __str__(self):
        return f"#{self.name}"

    class Meta:
        unique_together = [('user', 'name')]
        ordering = ['name']
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'


class Notebook(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notebooks')
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    color = models.CharField(max_length=7, default='#4A90E2')
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        marker = " [Default]" if self.is_default else ""
        return f"{self.title}{marker}"

    class Meta:
        ordering = ['-is_default', 'title']
        verbose_name = 'Записник'
        verbose_name_plural = 'Записники'


class Note(models.Model):
    PRIORITY_LOW = 1
    PRIORITY_MEDIUM = 2
    PRIORITY_HIGH = 3
    PRIORITY_URGENT = 4

    PRIORITY_CHOICES = [
        (PRIORITY_LOW, '🟢 Низький'),
        (PRIORITY_MEDIUM, '🟡 Середній'),
        (PRIORITY_HIGH, '🟠 Високий'),
        (PRIORITY_URGENT, '🔴 Терміново'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notes')
    notebook = models.ForeignKey(
        Notebook, on_delete=models.SET_NULL, null=True, blank=True, related_name='notes'
    )
    tags = models.ManyToManyField(Tag, blank=True, related_name='notes')

    title = models.CharField(max_length=200)
    content = models.TextField(blank=True)
    priority = models.PositiveSmallIntegerField(
        choices=PRIORITY_CHOICES,
        default=PRIORITY_LOW,
        validators=[MinValueValidator(1), MaxValueValidator(4)]
    )
    is_pinned = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        pin = "📌 " if self.is_pinned else ""
        return f"{pin}{self.title}"

    class Meta:
        ordering = ['-is_pinned', '-priority', '-updated_at']
        verbose_name = 'Нотатка'
        verbose_name_plural = 'Нотатки'
        indexes = [
            models.Index(fields=['user', '-updated_at'], name='cnote_user_updated_idx'),
            models.Index(fields=['user', 'is_pinned'], name='cnote_user_pinned_idx'),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(priority__gte=1) & models.Q(priority__lte=4),
                name='cnote_priority_valid_range'
            ),
        ]


class Reminder(models.Model):
    REPEAT_CHOICES = [
        ('none', 'Без повторення'),
        ('daily', 'Щодня'),
        ('weekly', 'Щотижня'),
        ('monthly', 'Щомісяця'),
    ]

    note = models.ForeignKey(Note, on_delete=models.CASCADE, related_name='reminders')
    remind_at = models.DateTimeField()
    message = models.CharField(max_length=500, blank=True)
    is_sent = models.BooleanField(default=False)
    repeat_pattern = models.CharField(max_length=20, choices=REPEAT_CHOICES, default='none')

    def __str__(self):
        return f"Нагадування для '{self.note.title}' о {self.remind_at:%d.%m %H:%M}"

    class Meta:
        ordering = ['remind_at']
        verbose_name = 'Нагадування'
        verbose_name_plural = 'Нагадування'


class TodoList(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='todo_lists')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    shared_with = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='shared_todo_lists',
        blank=True,
        verbose_name='Поділитись з',
    )

    def __str__(self):
        return f"{'✅' if self.is_completed else '📋'} {self.title}"

    class Meta:
        ordering = ['is_completed', '-created_at']
        verbose_name = 'Список справ'
        verbose_name_plural = 'Списки справ'


class TodoItem(models.Model):
    todo_list = models.ForeignKey(TodoList, on_delete=models.CASCADE, related_name='items')
    text = models.CharField(max_length=500)
    is_done = models.BooleanField(default=False)
    order_position = models.PositiveIntegerField(default=0)
    due_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{'☑' if self.is_done else '☐'} {self.text}"

    class Meta:
        ordering = ['order_position', 'id']


class ShoppingList(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='shopping_lists')
    title = models.CharField(max_length=200)
    store_name = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    shared_with = models.ManyToManyField(
        settings.AUTH_USER_MODEL,
        related_name='shared_shopping_lists',
        blank=True,
        verbose_name='Поділитись з',
    )

    def __str__(self):
        return f"🛒 {self.title}"

    class Meta:
        ordering = ['-created_at']


class ShopItem(models.Model):
    UNIT_CHOICES = [('шт', 'Штуки'), ('кг', 'Кілограми'), ('л', 'Літри'), ('г', 'Грами')]

    shopping_list = models.ForeignKey(ShoppingList, on_delete=models.CASCADE, related_name='items')
    name = models.CharField(max_length=200)
    quantity = models.DecimalField(max_digits=8, decimal_places=2, default=1,
                                   validators=[MinValueValidator(0)])
    unit = models.CharField(max_length=5, choices=UNIT_CHOICES, default='шт')
    is_purchased = models.BooleanField(default=False)
    estimated_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

    def __str__(self):
        return f"{'✓' if self.is_purchased else '○'} {self.name} ({self.quantity} {self.unit})"

    class Meta:
        ordering = ['is_purchased', 'name']
        constraints = [
            models.CheckConstraint(check=models.Q(quantity__gt=0), name='cshop_item_positive_qty'),
        ]
```

Міграції створимо в [С11](#с11--маршрути-hello_appurlspy), коли з'являться маршрути застосунку.
Якщо запустити `makemigrations` зараз, Django не дійде до моделей:

```
ModuleNotFoundError: No module named 'hello_app.urls'. Did you mean: 'hello_app.apps'?
```

**Коміт кроку С5:**

```
git add hello_app/models.py
```

```
git commit -m "Моделі: нотатки, записники, теги, списки, нагадування"
```

### С6 — Адмінка: `hello_app/admin.py`

Найпростіша реєстрація — щоб усі моделі було видно в `/admin/`.

```python title="hello_app/admin.py"
from django.contrib import admin
from .models import Note, Notebook, Tag, Reminder, TodoList, TodoItem, ShoppingList, ShopItem

admin.site.register(Note)
admin.site.register(Notebook)
admin.site.register(Tag)
admin.site.register(Reminder)
admin.site.register(TodoList)
admin.site.register(TodoItem)
admin.site.register(ShoppingList)
admin.site.register(ShopItem)
```

**Коміт кроку С6:**

```
git add hello_app/admin.py
```

```
git commit -m "Адмінка: реєстрація моделей"
```

### С7 — Шари читання і запису: `selectors.py` і `services.py`

View не пише ORM-запити сама — жодного `Model.objects` і жодного `get_object_or_404` у `views.py`:

- **`selectors.py`** — тільки читання (`SELECT`): `select_related`/`prefetch_related` проти N+1, `annotate(Count(...))` для лічильників у sidebar. Тут же правило «хто бачить об'єкт»: `get_own_note`, `get_own_notebook`, `get_todo_list_detail` … повертають `None`, якщо об'єкта немає або він чужий.
- **`services.py`** — тільки зміни (`INSERT`/`UPDATE`/`DELETE`): `transaction.atomic()`, перевірка, що теги належать саме цьому користувачу.

Так ту саму логіку можна викликати з view, тесту чи (пізніше) API. Детально — урок 45.

| | `selectors.py` | `services.py` |
|---|---|---|
| Питання | що показати? | що зробити? |
| Приймає | `user`, `pk`, фільтри | прості значення з `form.cleaned_data` |
| Повертає | QuerySet, об'єкт або `None` | об'єкт або `(ok, причина)` |
| Ніколи | не змінює базу | не бачить `request`, не робить `redirect` |

Правила кожного шару записані в коментарі вгорі файла, а кожна функція має короткий опис: що робить і яке правило тримає.
Розбір з прикладами, усі функції таблицею і вправи — [docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md),
презентація — [«Селектори і сервіси»](../Селектори%20і%20сервіси.html).

```python title="hello_app/selectors.py"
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
```

```python title="hello_app/services.py"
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
```

**Коміт кроку С7:**

```
git add hello_app/selectors.py hello_app/services.py
```

```
git commit -m "Шари selectors (читання) і services (запис і правила)"
```

### С8 — Форми: `hello_app/forms.py` (ядро уроку)

Кожна форма описує свій вигляд у `self.helper = FormHelper()` + `Layout(...)`. Шаблон потім робить лише `{% crispy form %}`.

- `NoteForm` — три `Fieldset`, `Row`/`Column` для пріоритету й записника; `__init__(user=...)` фільтрує записники й теги лише цього користувача.
- `NotebookForm`, `TagForm` (з `clean_name` — назва тегу в нижньому регістрі), `TodoListForm`, `ShoppingListForm`, `ReminderForm`, `ShareForm`.
- `TodoItemForm` і `ShopItemForm` мають `form_tag = False` — crispy не малює власний `<form>`, бо форма вбудована в сторінку деталей.

Що робить кожен об'єкт (`Layout`, `Fieldset`, `Field`, `Row`, `Column`, `Div`, `HTML`, `Submit`) і який HTML він дає —
[docs/CRISPY.md](docs/CRISPY.md) і презентація [«Як працює Crispy»](../Як%20працює%20Crispy.html).

```python title="hello_app/forms.py"
"""
forms.py — Django Forms з Crispy Bootstrap5

════════════════════════════════════════════════════════════════════
ПІДХІД ЦЬОГО ПРОЄКТУ: Crispy Forms (Рівень 3)
════════════════════════════════════════════════════════════════════

  forms.py:   FormHelper + Layout (Python tree) ← ЦЕЙ ФАЙЛ
  Template:   {% crispy form %} — 1 рядок!
  Результат:  Bootstrap5 styled + custom layout + автоматичні errors

  Порівняння Рівень 1/2/3 — дивись note_form.html коментарі та README.md §03.

════════════════════════════════════════════════════════════════════
ЩО ТАКЕ FormHelper?
════════════════════════════════════════════════════════════════════

FormHelper — об'єкт що описує:
  1. Атрибути <form> тегу (method, id, class, action)
  2. Layout форми (структуру полів у Bootstrap Grid)
  3. Поведінку рендерингу (form_tag=True, include_media=True)

FormHelper НЕ впливає на:
  - Валідацію (is_valid() працює так само)
  - cleaned_data (не змінюється)
  - Бізнес-логіку

Layout — Python-дерево що описує візуальну структуру:
  Layout(
      Fieldset('заголовок секції',
          Row(Column('поле1', col), Column('поле2', col)),
          Field('поле3', placeholder='...'),
      ),
      Submit('submit', 'Зберегти'),
  )
  → crispy рендерить відповідний Bootstrap5 HTML автоматично
"""

from django import forms
from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Submit, Row, Column, Fieldset, HTML, Div, Field
)
from .models import Note, Notebook, Tag, TodoList, ShoppingList, Reminder


# ─────────────────────────────────────────────────────────────────────────────
# NOTE FORM — Crispy Bootstrap5 Version
# ─────────────────────────────────────────────────────────────────────────────

class NoteForm(forms.ModelForm):
    """
    NoteForm з FormHelper та Layout.

    Використовується в: note_create, note_edit.
    FormHelper + Layout описує структуру форми у Python — шаблон містить лише {% crispy form %}.

    BEFORE (django_bootstrap_project, Tier 2): виглядало так:
      class Meta:
          widgets = {
              'title': forms.TextInput(attrs={'class': 'form-control', ...}),
              'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
              'priority': forms.Select(attrs={'class': 'form-select'}),
              ...  # кожне поле вручну!
          }
      # Шаблон: 60+ рядків Bootstrap HTML

    AFTER (цей файл): FormHelper + Layout
      self.helper.layout = Layout(...)  # Python, не HTML
      # Шаблон: {% crispy form %}  → 1 рядок!
    """

    class Meta:
        model = Note
        # user, created_at, updated_at, is_archived — НЕ тут (security!)
        fields = ['title', 'content', 'priority', 'notebook', 'tags', 'is_pinned']
        labels = {
            'title': 'Заголовок',
            'content': 'Зміст',
            'priority': 'Пріоритет',
            'notebook': 'Записник',
            'tags': 'Теги',
            'is_pinned': 'Закріпити нотатку',
        }
        help_texts = {
            'notebook': 'Залиш порожнім — нотатка буде без записника.',
            'tags': 'Можна обрати кілька тегів.',
            'is_pinned': 'Закріплені нотатки відображаються першими.',
        }
        # NOTE: No widgets.attrs here!
        # crispy handles Bootstrap classes automatically via CRISPY_TEMPLATE_PACK = "bootstrap5"

    def __init__(self, *args, user=None, **kwargs):
        """
        Security + crispy FormHelper setup.

        user= parameter filters notebook/tags queryset to THIS user only.
        Alice не побачить записники Bob'а у своєму dropdown.
        """
        super().__init__(*args, **kwargs)

        # ── Security: filter FK/M:N by user ─────────────────────────────────
        if user is not None:
            self.fields['notebook'].queryset = Notebook.objects.filter(user=user)
            self.fields['tags'].queryset = Tag.objects.filter(user=user)
        else:
            self.fields['notebook'].queryset = Notebook.objects.none()
            self.fields['tags'].queryset = Tag.objects.none()

        self.fields['notebook'].empty_label = '── Без записника ──'
        self.fields['notebook'].required = False

        # ── Crispy FormHelper ────────────────────────────────────────────────
        # This replaces ALL widget attrs AND all Bootstrap HTML in the template
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.form_id = 'note-form'

        # Layout = Python tree → crispy renders Bootstrap5 HTML
        self.helper.layout = Layout(
            # Fieldset → <fieldset><legend>Основна інформація</legend>...</fieldset>
            Fieldset(
                'Основна інформація',
                # Field with extra HTML attrs (replaces widget attrs)
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                # Row + Column → Bootstrap .row .col-md-4 .col-md-8
                Row(
                    Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8'),
                ),
            ),
            Fieldset(
                'Зміст нотатки',
                Field('content', rows=4, placeholder='Текст нотатки...'),
            ),
            Fieldset(
                'Теги та параметри',
                Field('tags', size=3),  # size=3 обмежує висоту multi-select
                Div(
                    Field('is_pinned'),
                    css_class='form-check mt-2',
                ),
            ),
            # HTML — вставляє довільний HTML (без escaping!)
            HTML('<hr class="my-4">'),
            # Submit → <input type="submit" value="Зберегти нотатку" class="btn btn-primary btn btn-primary me-2">
            # (це <input>, не <button>; css_class дописується до типових btn btn-primary)
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )


# ─────────────────────────────────────────────────────────────────────────────
# NOTEBOOK FORM — Crispy Bootstrap5 Version
# ─────────────────────────────────────────────────────────────────────────────

class NotebookForm(forms.ModelForm):
    """
    NotebookForm з FormHelper.

    Демонструє color picker та is_default checkbox з crispy layout.
    """

    class Meta:
        model = Notebook
        fields = ['title', 'description', 'color', 'is_default']
        labels = {
            'title': 'Назва записника',
            'description': 'Опис',
            'color': 'Колір записника',
            'is_default': 'Записник за замовчуванням',
        }
        help_texts = {
            'is_default': 'Нові нотатки автоматично потраплятимуть у цей записник.',
            'color': 'Виберіть колір для візуальної ідентифікації записника.',
        }
        widgets = {
            # HTML5 color picker — crispy respects widget type but adds Bootstrap classes
            'color': forms.TextInput(attrs={'type': 'color'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('title', placeholder='Назва записника...', autofocus=True),
            Row(
                Column(Field('color'), css_class='col-md-3'),
                Column('description', css_class='col-md-9'),
            ),
            Div(
                Field('is_default'),
                css_class='form-check my-2',
            ),
            HTML('<hr class="my-4">'),
            Submit('submit', 'Зберегти', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )


# ─────────────────────────────────────────────────────────────────────────────
# TAG FORM — Crispy Bootstrap5 Version
# ─────────────────────────────────────────────────────────────────────────────

class TagForm(forms.ModelForm):
    """
    TagForm з FormHelper та кастомною валідацією clean_name().
    """

    class Meta:
        model = Tag
        fields = ['name', 'color']
        labels = {'name': 'Назва тегу', 'color': 'Колір'}
        help_texts = {
            'name': 'Маленькі літери без пробілів. Наприклад: python, важливе, робота',
        }
        widgets = {
            'color': forms.TextInput(attrs={'type': 'color'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column(Field('name', placeholder='python, django, work...', autofocus=True),
                       css_class='col-md-9'),
                Column(Field('color'), css_class='col-md-3'),
            ),
            HTML('<hr class="my-4">'),
            Submit('submit', 'Створити тег', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )

    def clean_name(self):
        """Normalize: '  Python  ' → 'python'"""
        name = self.cleaned_data['name']
        normalized = name.lower().strip()
        if not normalized:
            raise forms.ValidationError("Назва тегу не може бути порожньою.")
        return normalized




class TodoListForm(forms.ModelForm):
    class Meta:
        model = TodoList
        fields = ['title', 'description']
        labels = {'title': 'Назва списку', 'description': 'Опис'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('title', placeholder='Список справ на тиждень...', autofocus=True),
            Field('description', rows=2, placeholder="Необов'язковий опис..."),
            HTML('<hr class="my-3">'),
            Submit('submit', 'Зберегти', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )


class TodoItemForm(forms.Form):
    text = forms.CharField(
        max_length=500,
        label='Завдання',
        widget=forms.TextInput(attrs={'placeholder': 'Нове завдання...', 'autofocus': True}),
    )
    due_date = forms.DateField(
        required=False,
        label='Термін',
        widget=forms.DateInput(attrs={'type': 'date'}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.form_show_labels = False
        self.helper.layout = Layout(
            Row(
                Column(Field('text', placeholder='Нове завдання...'),
                       css_class='col-md-7'),
                Column(Field('due_date'), css_class='col-md-3'),
                Column(
                    HTML('<label class="form-label">&nbsp;</label>'),
                    Submit('submit', '+ Додати', css_class='btn btn-primary w-100'),
                    css_class='col-md-2',
                ),
            ),
        )


# ─────────────────────────────────────────────────────────────────────────────
# SHOPPING FORMS
# ─────────────────────────────────────────────────────────────────────────────

class ShoppingListForm(forms.ModelForm):
    class Meta:
        model = ShoppingList
        fields = ['title', 'store_name']
        labels = {'title': 'Назва списку', 'store_name': 'Магазин'}
        help_texts = {'store_name': "Наприклад: АТБ, Сільпо (необов'язково)"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Field('title', placeholder='Список на вихідні...', autofocus=True),
            Field('store_name', placeholder='АТБ, Сільпо...'),
            HTML('<hr class="my-3">'),
            Submit('submit', 'Зберегти', css_class='btn btn-primary me-2'),
            HTML('<a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>'),
        )


class ShopItemForm(forms.Form):
    name = forms.CharField(max_length=200, label='Товар')
    quantity = forms.DecimalField(
        max_digits=8, decimal_places=2, initial=1, min_value=0.01,
        label='Кількість',
    )
    unit = forms.ChoiceField(
        choices=[('шт', 'шт'), ('кг', 'кг'), ('л', 'л'), ('г', 'г')],
        initial='шт', label='Од.',
    )
    estimated_price = forms.DecimalField(
        max_digits=10, decimal_places=2, required=False,
        label='Ціна ₴',
        min_value=0,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_tag = False
        self.helper.form_show_labels = False
        self.helper.layout = Layout(
            Row(
                Column(Field('name', placeholder='Молоко...'), css_class='col-md-4'),
                Column(Field('quantity'), css_class='col-md-2'),
                Column(Field('unit'), css_class='col-md-2'),
                Column(Field('estimated_price', placeholder='₴'), css_class='col-md-2'),
                Column(
                    HTML('<label class="form-label">&nbsp;</label>'),
                    Submit('submit', '+ Додати', css_class='btn btn-primary w-100'),
                    css_class='col-md-2',
                ),
            ),
        )


# ─────────────────────────────────────────────────────────────────────────────
# REMINDER FORM
# ─────────────────────────────────────────────────────────────────────────────

class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ['remind_at', 'message', 'repeat_pattern']
        labels = {
            'remind_at': 'Дата і час',
            'message': 'Повідомлення',
            'repeat_pattern': 'Повторення',
        }
        widgets = {
            'remind_at': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column(Field('remind_at'), css_class='col-md-4'),
                Column(Field('repeat_pattern'), css_class='col-md-3'),
                Column(Field('message', placeholder='Текст нагадування...'),
                       css_class='col-md-5'),
            ),
            Submit('submit', '+ Додати нагадування', css_class='btn btn-outline-primary btn-sm'),
        )


# ─────────────────────────────────────────────────────────────────────────────
# SHARE FORM
# ─────────────────────────────────────────────────────────────────────────────

class ShareForm(forms.Form):
    username = forms.CharField(
        max_length=150,
        label="Ім'я користувача",
        widget=forms.TextInput(attrs={'placeholder': 'username...', 'autofocus': True}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Row(
                Column(Field('username'), css_class='col-md-8'),
                Column(
                    HTML('<label class="form-label">&nbsp;</label>'),
                    Submit('submit', 'Поділитись', css_class='btn btn-primary w-100'),
                    css_class='col-md-4',
                ),
            ),
        )
```

**Коміт кроку С8:**

```
git add hello_app/forms.py
```

```
git commit -m "Форми з FormHelper і Layout (crispy)"
```

### С9 — Context processor: `hello_app/context_processors.py`

Функція, яку Django викликає для **кожного** `render()`. Її словник додається до контексту будь-якого шаблону — так sidebar отримує записники, теги й лічильники без жодного рядка у view. Зареєстрована в `settings.py` (крок С3).

```python title="hello_app/context_processors.py"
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
```

**Коміт кроку С9:**

```
git add hello_app/context_processors.py
```

```
git commit -m "Context processor для sidebar"
```

### С10 — View: `hello_app/views.py`

Тонкі view: прочитати запит → викликати selector/service → `render` або `redirect`. Один об'єкт view бере тільки через селектор і помічник `found()`: селектор повернув `None` → `Http404`. Усі сторінки, крім головної й реєстрації, під `@login_required`. Шаблон PRG (POST → redirect → GET) і `messages` — як у `django_bootstrap_project`.

```python title="hello_app/views.py"
"""
views.py — HTTP шар (тільки request/response).

Тонкі view функції — вся логіка делегована selectors/services.
View сам у базу не ходить: прочитати — selectors, змінити — services.
Селектор повертає None, коли об'єкта немає або він чужий; view перетворює це на 404 (found).
Деталі архітектурних патернів — урок 45 і крок 3 Django-книги.
"""
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm

from .forms import (
    NoteForm, NotebookForm, TagForm,
    TodoListForm, TodoItemForm, ShoppingListForm, ShopItemForm,
    ReminderForm, ShareForm,
)
from . import selectors, services


def found(obj):
    """None від селектора → сторінка 404. Інакше — сам об'єкт."""
    if obj is None:
        raise Http404
    return obj


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC VIEWS
# ─────────────────────────────────────────────────────────────────────────────

def index(request):
    if request.user.is_authenticated:
        return redirect('hello_app:note_list')
    return render(request, 'hello_app/index.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('hello_app:note_list')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'✅ Акаунт «{user.username}» створено!')
            return redirect('hello_app:note_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})


# ─────────────────────────────────────────────────────────────────────────────
# NOTE VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def note_list(request):
    search = request.GET.get('q', '').strip()
    tag_id = request.GET.get('tag')
    notebook_id = request.GET.get('notebook')

    # чужий або зіпсований ?tag= / ?notebook= → None, тобто фільтр просто не діє
    tag = selectors.get_own_tag(request.user, tag_id) if tag_id else None
    notebook = selectors.get_own_notebook(request.user, notebook_id) if notebook_id else None

    notes = selectors.get_user_notes(
        request.user,
        search=search or None,
        tag=tag,
        notebook=notebook,
    )
    notebooks = selectors.get_user_notebooks(request.user)
    tags = selectors.get_user_tags(request.user)

    return render(request, 'hello_app/note_list.html', {
        'notes': notes,
        'notebooks': notebooks,
        'tags': tags,
        'search': search,
        'active_tag': tag,
        'active_notebook': notebook,
    })


@login_required
def note_detail(request, pk):
    note = found(selectors.get_note_detail(request.user, pk))

    from django.urls import reverse
    reminder_form = ReminderForm()
    reminder_form.helper.form_action = reverse('hello_app:reminder_create', args=[pk])

    return render(request, 'hello_app/note_detail.html', {
        'note': note,
        'reminder_form': reminder_form,
    })


@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            tags = form.cleaned_data.get('tags')
            tag_ids = [t.id for t in tags] if tags else None
            note = services.create_note(
                user=request.user,
                title=form.cleaned_data['title'],
                content=form.cleaned_data.get('content', ''),
                priority=form.cleaned_data.get('priority', 1),
                notebook=form.cleaned_data.get('notebook'),
                is_pinned=form.cleaned_data.get('is_pinned', False),
                tag_ids=tag_ids,
            )
            messages.success(request, f'✅ Нотатку "{note.title}" створено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(user=request.user)

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'title': 'Нова нотатка',
        'action': 'Створити',
    })


@login_required
def note_edit(request, pk):
    note = found(selectors.get_own_note(request.user, pk))

    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note, user=request.user)
        if form.is_valid():
            tags = form.cleaned_data.get('tags')
            tag_ids = [t.id for t in tags] if tags else []
            services.update_note(
                note,
                title=form.cleaned_data['title'],
                content=form.cleaned_data.get('content', ''),
                priority=form.cleaned_data.get('priority', note.priority),
                notebook=form.cleaned_data.get('notebook'),
                is_pinned=form.cleaned_data.get('is_pinned', note.is_pinned),
                tag_ids=tag_ids,
            )
            messages.success(request, f'✅ Нотатку "{note.title}" оновлено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(instance=note, user=request.user)

    return render(request, 'hello_app/note_form.html', {
        'form': form,
        'note': note,
        'title': f'Редагувати: {note.title}',
        'action': 'Зберегти зміни',
    })


@login_required
def note_delete(request, pk):
    note = found(selectors.get_own_note(request.user, pk))

    if request.method == 'POST':
        title = note.title
        services.delete_note(note)
        messages.warning(request, f'🗑️ Нотатку "{title}" видалено.')
        return redirect('hello_app:note_list')

    return render(request, 'hello_app/note_confirm_delete.html', {'note': note})


# ─────────────────────────────────────────────────────────────────────────────
# NOTEBOOK VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def notebook_list(request):
    notebooks = selectors.get_user_notebooks(request.user)
    return render(request, 'hello_app/notebook_list.html', {'notebooks': notebooks})


@login_required
def notebook_create(request):
    if request.method == 'POST':
        form = NotebookForm(request.POST)
        if form.is_valid():
            notebook = services.create_notebook(
                user=request.user,
                title=form.cleaned_data['title'],
                color=form.cleaned_data.get('color', '#4A90E2'),
                is_default=form.cleaned_data.get('is_default', False),
                description=form.cleaned_data.get('description', ''),
            )
            messages.success(request, f'Записник "{notebook.title}" створено!')
            return redirect('hello_app:notebook_list')
    else:
        form = NotebookForm()

    return render(request, 'hello_app/notebook_form.html', {
        'form': form, 'title': 'Новий записник', 'action': 'Створити'
    })


@login_required
def notebook_edit(request, pk):
    notebook = found(selectors.get_own_notebook(request.user, pk))

    if request.method == 'POST':
        form = NotebookForm(request.POST, instance=notebook)
        if form.is_valid():
            services.update_notebook(
                notebook,
                title=form.cleaned_data['title'],
                description=form.cleaned_data.get('description', ''),
                color=form.cleaned_data.get('color', '#4A90E2'),
                is_default=form.cleaned_data.get('is_default', False),
            )
            messages.success(request, f'Записник "{notebook.title}" оновлено!')
            return redirect('hello_app:notebook_list')
    else:
        form = NotebookForm(instance=notebook)

    return render(request, 'hello_app/notebook_form.html', {
        'form': form, 'notebook': notebook,
        'title': f'Редагувати: {notebook.title}', 'action': 'Зберегти'
    })


@login_required
def notebook_delete(request, pk):
    notebook = found(selectors.get_own_notebook(request.user, pk))

    if request.method == 'POST':
        title = notebook.title
        note_count = notebook.notes.count()
        services.delete_notebook(notebook)
        messages.warning(
            request,
            f'Записник "{title}" видалено. {note_count} нотаток стали без записника.'
        )
        return redirect('hello_app:notebook_list')

    return render(request, 'hello_app/notebook_confirm_delete.html', {
        'notebook': notebook, 'note_count': notebook.notes.count()
    })


# ─────────────────────────────────────────────────────────────────────────────
# TAG VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def tag_create(request):
    next_url = request.GET.get('next') or request.POST.get('next') or 'hello_app:note_create'

    if request.method == 'POST':
        form = TagForm(request.POST)
        if form.is_valid():
            tag, created = services.create_or_get_tag(
                user=request.user,
                name=form.cleaned_data['name'],
                color=form.cleaned_data.get('color', '#808080'),
            )
            if created:
                messages.success(request, f'✅ Тег "#{tag.name}" створено!')
            else:
                messages.info(request, f'ℹ️ Тег "#{tag.name}" вже існує.')
            return redirect(next_url)
    else:
        initial = {}
        if request.GET.get('name'):
            initial['name'] = request.GET.get('name')
        form = TagForm(initial=initial)

    return render(request, 'hello_app/tag_form.html', {
        'form': form, 'title': 'Новий тег', 'action': 'Створити', 'next': next_url
    })


# ─────────────────────────────────────────────────────────────────────────────
# TODO VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def todo_list_list(request):
    todo_lists = selectors.get_user_todo_lists(request.user)
    shared_lists = selectors.get_shared_todo_lists(request.user)
    return render(request, 'hello_app/todo_list.html', {
        'todo_lists': todo_lists,
        'shared_lists': shared_lists,
    })


@login_required
def todo_list_create(request):
    if request.method == 'POST':
        form = TodoListForm(request.POST)
        if form.is_valid():
            todo = services.create_todo_list(
                user=request.user,
                title=form.cleaned_data['title'],
                description=form.cleaned_data.get('description', ''),
            )
            messages.success(request, f'✅ Список «{todo.title}» створено!')
            return redirect('hello_app:todo_detail', pk=todo.pk)
    else:
        form = TodoListForm()
    return render(request, 'hello_app/todo_form.html', {
        'form': form, 'title': 'Новий список справ', 'action': 'Створити',
    })


@login_required
def todo_list_detail(request, pk):
    todo = found(selectors.get_todo_list_detail(request.user, pk))
    item_form = TodoItemForm()
    return render(request, 'hello_app/todo_detail.html', {
        'todo': todo,
        'item_form': item_form,
        'is_owner': todo.user == request.user,
    })


@login_required
def todo_list_edit(request, pk):
    todo = found(selectors.get_own_todo_list(request.user, pk))
    if request.method == 'POST':
        form = TodoListForm(request.POST, instance=todo)
        if form.is_valid():
            services.update_todo_list(
                todo,
                title=form.cleaned_data['title'],
                description=form.cleaned_data.get('description', ''),
            )
            messages.success(request, f'✅ Список «{todo.title}» оновлено!')
            return redirect('hello_app:todo_detail', pk=todo.pk)
    else:
        form = TodoListForm(instance=todo)
    return render(request, 'hello_app/todo_form.html', {
        'form': form, 'todo': todo, 'title': f'Редагувати: {todo.title}', 'action': 'Зберегти',
    })


@login_required
def todo_list_delete(request, pk):
    todo = found(selectors.get_own_todo_list(request.user, pk))
    if request.method == 'POST':
        title = todo.title
        services.delete_todo_list(todo)
        messages.warning(request, f'🗑️ Список «{title}» видалено.')
        return redirect('hello_app:todo_list')
    return render(request, 'hello_app/todo_confirm_delete.html', {'todo': todo})


@login_required
def todo_item_add(request, list_pk):
    todo = found(selectors.get_todo_list_detail(request.user, list_pk))
    if request.method == 'POST':
        form = TodoItemForm(request.POST)
        if form.is_valid():
            services.add_todo_item(
                todo,
                text=form.cleaned_data['text'],
                due_date=form.cleaned_data.get('due_date'),
            )
    return redirect('hello_app:todo_detail', pk=list_pk)


@login_required
def todo_item_toggle(request, pk):
    item = found(selectors.get_accessible_todo_item(request.user, pk))
    todo = item.todo_list
    if request.method == 'POST':
        services.toggle_todo_item(item)
    return redirect('hello_app:todo_detail', pk=todo.pk)


@login_required
def todo_item_delete(request, pk):
    item = found(selectors.get_own_todo_item(request.user, pk))
    list_pk = item.todo_list_id
    if request.method == 'POST':
        services.delete_todo_item(item)
    return redirect('hello_app:todo_detail', pk=list_pk)


@login_required
def todo_list_share(request, pk):
    todo = found(selectors.get_own_todo_list(request.user, pk))
    error = None
    if request.method == 'POST':
        form = ShareForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            if request.POST.get('action') == 'remove':
                services.unshare_todo_list(todo, username)
                messages.success(request, f'Доступ для «{username}» скасовано.')
            else:
                ok, msg = services.share_todo_list(todo, username)
                if ok:
                    messages.success(request, f'✅ Список поділено з «{username}».')
                else:
                    error = msg
    else:
        form = ShareForm()
    return render(request, 'hello_app/share_form.html', {
        'form': form, 'obj': todo, 'obj_type': 'todo',
        'shared_with': todo.shared_with.all(), 'error': error,
    })


# ─────────────────────────────────────────────────────────────────────────────
# SHOPPING VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def shopping_list_list(request):
    shopping_lists = selectors.get_user_shopping_lists(request.user)
    shared_lists = selectors.get_shared_shopping_lists(request.user)
    return render(request, 'hello_app/shopping_list.html', {
        'shopping_lists': shopping_lists,
        'shared_lists': shared_lists,
    })


@login_required
def shopping_list_create(request):
    if request.method == 'POST':
        form = ShoppingListForm(request.POST)
        if form.is_valid():
            sl = services.create_shopping_list(
                user=request.user,
                title=form.cleaned_data['title'],
                store_name=form.cleaned_data.get('store_name', ''),
            )
            messages.success(request, f'✅ Список покупок «{sl.title}» створено!')
            return redirect('hello_app:shopping_detail', pk=sl.pk)
    else:
        form = ShoppingListForm()
    return render(request, 'hello_app/shopping_form.html', {
        'form': form, 'title': 'Новий список покупок', 'action': 'Створити',
    })


@login_required
def shopping_list_detail(request, pk):
    sl = found(selectors.get_shopping_list_detail(request.user, pk))
    item_form = ShopItemForm()
    total_price = sum(
        (i.estimated_price or 0) * i.quantity
        for i in sl.items.all()
        if not i.is_purchased
    )
    return render(request, 'hello_app/shopping_detail.html', {
        'sl': sl,
        'item_form': item_form,
        'total_price': total_price,
        'is_owner': sl.user == request.user,
    })


@login_required
def shopping_list_edit(request, pk):
    sl = found(selectors.get_own_shopping_list(request.user, pk))
    if request.method == 'POST':
        form = ShoppingListForm(request.POST, instance=sl)
        if form.is_valid():
            services.update_shopping_list(
                sl,
                title=form.cleaned_data['title'],
                store_name=form.cleaned_data.get('store_name', ''),
            )
            messages.success(request, f'✅ Список «{sl.title}» оновлено!')
            return redirect('hello_app:shopping_detail', pk=sl.pk)
    else:
        form = ShoppingListForm(instance=sl)
    return render(request, 'hello_app/shopping_form.html', {
        'form': form, 'sl': sl, 'title': f'Редагувати: {sl.title}', 'action': 'Зберегти',
    })


@login_required
def shopping_list_delete(request, pk):
    sl = found(selectors.get_own_shopping_list(request.user, pk))
    if request.method == 'POST':
        title = sl.title
        services.delete_shopping_list(sl)
        messages.warning(request, f'🗑️ Список «{title}» видалено.')
        return redirect('hello_app:shopping_list')
    return render(request, 'hello_app/shopping_confirm_delete.html', {'sl': sl})


@login_required
def shop_item_add(request, list_pk):
    sl = found(selectors.get_shopping_list_detail(request.user, list_pk))
    if request.method == 'POST':
        form = ShopItemForm(request.POST)
        if form.is_valid():
            services.add_shop_item(
                sl,
                name=form.cleaned_data['name'],
                quantity=form.cleaned_data.get('quantity', 1),
                unit=form.cleaned_data.get('unit', 'шт'),
                estimated_price=form.cleaned_data.get('estimated_price'),
            )
    return redirect('hello_app:shopping_detail', pk=list_pk)


@login_required
def shop_item_toggle(request, pk):
    item = found(selectors.get_accessible_shop_item(request.user, pk))
    sl = item.shopping_list
    if request.method == 'POST':
        services.toggle_shop_item_purchased(item)
    return redirect('hello_app:shopping_detail', pk=sl.pk)


@login_required
def shop_item_delete(request, pk):
    item = found(selectors.get_own_shop_item(request.user, pk))
    list_pk = item.shopping_list_id
    if request.method == 'POST':
        services.delete_shop_item(item)
    return redirect('hello_app:shopping_detail', pk=list_pk)


@login_required
def shopping_list_share(request, pk):
    sl = found(selectors.get_own_shopping_list(request.user, pk))
    error = None
    if request.method == 'POST':
        form = ShareForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            if request.POST.get('action') == 'remove':
                services.unshare_shopping_list(sl, username)
                messages.success(request, f'Доступ для «{username}» скасовано.')
            else:
                ok, msg = services.share_shopping_list(sl, username)
                if ok:
                    messages.success(request, f'✅ Список поділено з «{username}».')
                else:
                    error = msg
    else:
        form = ShareForm()
    return render(request, 'hello_app/share_form.html', {
        'form': form, 'obj': sl, 'obj_type': 'shopping',
        'shared_with': sl.shared_with.all(), 'error': error,
    })


# ─────────────────────────────────────────────────────────────────────────────
# REMINDER VIEWS
# ─────────────────────────────────────────────────────────────────────────────

@login_required
def reminder_create(request, note_pk):
    note = found(selectors.get_own_note(request.user, note_pk))
    if request.method == 'POST':
        form = ReminderForm(request.POST)
        if form.is_valid():
            services.create_reminder(
                note=note,
                remind_at=form.cleaned_data['remind_at'],
                message=form.cleaned_data.get('message', ''),
                repeat_pattern=form.cleaned_data.get('repeat_pattern', 'none'),
            )
            messages.success(request, '✅ Нагадування додано!')
    return redirect('hello_app:note_detail', pk=note_pk)


@login_required
def reminder_delete(request, pk):
    reminder = found(selectors.get_own_reminder(request.user, pk))
    note_pk = reminder.note_id
    if request.method == 'POST':
        services.delete_reminder(reminder)
        messages.warning(request, '🗑️ Нагадування видалено.')
    return redirect('hello_app:note_detail', pk=note_pk)
```

**Коміт кроку С10:**

```
git add hello_app/views.py
```

```
git commit -m "Тонкі views: нотатки, записники, списки, нагадування"
```

### С11 — Маршрути: `hello_app/urls.py`

```python title="hello_app/urls.py"
from django.urls import path
from . import views

app_name = "hello_app"

urlpatterns = [
    path('', views.index, name='index'),

    # ── Notes (main CRUD) ──────────────────────────────────────────────────────
    path('notes/', views.note_list, name='note_list'),
    path('notes/new/', views.note_create, name='note_create'),
    path('notes/<int:pk>/', views.note_detail, name='note_detail'),
    path('notes/<int:pk>/edit/', views.note_edit, name='note_edit'),
    path('notes/<int:pk>/delete/', views.note_delete, name='note_delete'),

    # ── Notebooks ──────────────────────────────────────────────────────────────
    path('notebooks/', views.notebook_list, name='notebook_list'),
    path('notebooks/new/', views.notebook_create, name='notebook_create'),
    path('notebooks/<int:pk>/edit/', views.notebook_edit, name='notebook_edit'),
    path('notebooks/<int:pk>/delete/', views.notebook_delete, name='notebook_delete'),

    # ── Tags ───────────────────────────────────────────────────────────────────
    path('tags/new/', views.tag_create, name='tag_create'),

    # ── Registration ───────────────────────────────────────────────────────────
    path('register/', views.register, name='register'),

    # ── TodoList ───────────────────────────────────────────────────────────────
    path('todo/',                             views.todo_list_list,    name='todo_list'),
    path('todo/new/',                         views.todo_list_create,  name='todo_create'),
    path('todo/<int:pk>/',                    views.todo_list_detail,  name='todo_detail'),
    path('todo/<int:pk>/edit/',               views.todo_list_edit,    name='todo_edit'),
    path('todo/<int:pk>/delete/',             views.todo_list_delete,  name='todo_delete'),
    path('todo/<int:pk>/share/',              views.todo_list_share,   name='todo_share'),
    path('todo/<int:list_pk>/items/add/',     views.todo_item_add,     name='todo_item_add'),
    path('todo/items/<int:pk>/toggle/',       views.todo_item_toggle,  name='todo_item_toggle'),
    path('todo/items/<int:pk>/delete/',       views.todo_item_delete,  name='todo_item_delete'),

    # ── ShoppingList ────────────────────────────────────────────────────────────
    path('shopping/',                              views.shopping_list_list,    name='shopping_list'),
    path('shopping/new/',                          views.shopping_list_create,  name='shopping_create'),
    path('shopping/<int:pk>/',                     views.shopping_list_detail,  name='shopping_detail'),
    path('shopping/<int:pk>/edit/',                views.shopping_list_edit,    name='shopping_edit'),
    path('shopping/<int:pk>/delete/',              views.shopping_list_delete,  name='shopping_delete'),
    path('shopping/<int:pk>/share/',               views.shopping_list_share,   name='shopping_share'),
    path('shopping/<int:list_pk>/items/add/',      views.shop_item_add,         name='shop_item_add'),
    path('shopping/items/<int:pk>/toggle/',        views.shop_item_toggle,      name='shop_item_toggle'),
    path('shopping/items/<int:pk>/delete/',        views.shop_item_delete,      name='shop_item_delete'),

    # ── Reminders ──────────────────────────────────────────────────────────────
    path('notes/<int:note_pk>/reminders/add/', views.reminder_create, name='reminder_create'),
    path('reminders/<int:pk>/delete/',         views.reminder_delete,  name='reminder_delete'),
]
```

Тепер усі файли Python на місці — проєкт знову запускається. Перевір:

```
python manage.py check
```

```
System check identified no issues (0 silenced).
```

Створи міграцію за моделями з С5:

```
python manage.py makemigrations
```

```
Migrations for 'hello_app':
  hello_app/migrations/0001_initial.py
    + Create model Notebook
    + Create model Note
    + Create model Reminder
    + Create model ShoppingList
    + Create model Tag
    + Add field tags to note
    + Create model TodoList
    + Create model TodoItem
    + Create model UserProfile
    + Create model ShopItem
    + Create index cnote_user_updated_idx on field(s) user, -updated_at of model note
    + Create index cnote_user_pinned_idx on field(s) user, is_pinned of model note
    + Create constraint cnote_priority_valid_range on model note
```

Застосуй міграції — створи таблиці:

```
python manage.py migrate
```

Останні рядки мають бути такі:

```
  Applying hello_app.0001_initial... OK
  Applying sessions.0001_initial... OK
```

> Django може показати `RemovedInDjango60Warning` про `CheckConstraint.check` — це попередження, не помилка.
> Сторінки ще не відкриються: шаблонів немає. Їх пишемо в С12–С13.

**Коміт кроку С11:**

```
git add hello_app/urls.py hello_app/migrations
```

```
git commit -m "Маршрути застосунку і початкова міграція"
```

### С12 — Шаблони рівнів 1 і 2, вхід і компоненти

**Рівень 1 — `templates/base.html`**: HTML-оболонка, Bootstrap 5.3 і Bootstrap Icons з CDN, наші CSS.

```html title="templates/base.html"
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

**Рівень 2 — `templates/layouts/dashboard.html`**: каркас кабінету — sidebar (дані з context processor), topbar, Django messages як Bootstrap-алерти, блок `content` для сторінки.

```html title="templates/layouts/dashboard.html"
{% extends 'base.html' %}
{% load static %}

{#
  layouts/dashboard.html — SaaS Dashboard Layout
  ════════════════════════════════════════════════
  Рівень 2 ієрархії шаблонів:
    base.html → layouts/dashboard.html → hello_app/note_list.html

  Цей шаблон надає:
    - Sidebar з навігацією та sidebar_context (notebooks, tags)
    - Topbar з пошуком та аватаром
    - Систему Django Messages → Bootstrap alerts
    - Слоти: [block content], [block topbar_title]
#}

{% block body %}
<div class="d-flex vh-100 overflow-hidden">

  <!-- ════════════════════════════════════════════════════════
       SIDEBAR
       sidebar_context (notebooks, tags) надходить з
       hello_app/context_processors.py → автоматично у всіх вью
  ════════════════════════════════════════════════════════ -->
  <nav id="sidebar" class="sidebar d-flex flex-column p-3" style="width: 260px; min-height: 100vh;">

    <!-- Бренд -->
    <a href="{% url 'hello_app:note_list' %}"
       class="d-flex align-items-center mb-3 text-decoration-none"
       style="color: var(--text-primary);">
      <i class="bi bi-journal-text fs-4 me-2" style="color: var(--accent);"></i>
      <span class="fs-5 fw-semibold">CrispyNotes</span>
    </a>

    <hr>

    <!-- Нотатки -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Нотатки</p>
    <ul class="nav nav-pills flex-column mb-3">
      <li class="nav-item">
        <a href="{% url 'hello_app:notebook_list' %}"
           class="nav-link {% if 'notebook' in request.resolver_match.url_name %}active{% endif %}">
          <i class="bi bi-collection me-2"></i>Записники
        </a>
      </li>
      <li class="nav-item">
        <a href="{% url 'hello_app:note_list' %}"
           class="nav-link {% if request.resolver_match.url_name == 'note_list' %}active{% endif %}">
          <i class="bi bi-journal-text me-2"></i>Всі нотатки
        </a>
      </li>
      <li class="nav-item">
        <a href="{% url 'hello_app:note_create' %}"
           class="nav-link {% if request.resolver_match.url_name == 'note_create' %}active{% endif %}">
          <i class="bi bi-plus-circle me-2"></i>Нова нотатка
        </a>
      </li>
    </ul>

    <!-- Задачі -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Задачі</p>
    <ul class="nav nav-pills flex-column mb-3">
      <li>
        <a href="{% url 'hello_app:todo_list' %}"
           class="nav-link {% if 'todo' in request.resolver_match.url_name %}active{% endif %} d-flex align-items-center justify-content-between">
          <span><i class="bi bi-check2-square me-2"></i>Список справ</span>
          {% if sidebar_todo_count %}
          <span class="badge bg-primary rounded-pill">{{ sidebar_todo_count }}</span>
          {% endif %}
        </a>
      </li>
      <li>
        <a href="{% url 'hello_app:shopping_list' %}"
           class="nav-link {% if 'shopping' in request.resolver_match.url_name %}active{% endif %} d-flex align-items-center justify-content-between">
          <span><i class="bi bi-cart me-2"></i>Покупки</span>
          {% if sidebar_shopping_count %}
          <span class="badge bg-secondary rounded-pill">{{ sidebar_shopping_count }}</span>
          {% endif %}
        </a>
      </li>
    </ul>

    <hr>

    <!-- Записники (з sidebar_context) -->
    {% if sidebar_notebooks %}
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Записники</p>
    <ul class="nav nav-pills flex-column mb-3">
      {% for nb in sidebar_notebooks %}
      <li>
        <a href="{% url 'hello_app:note_list' %}?notebook={{ nb.pk }}"
           class="nav-link py-1 d-flex align-items-center justify-content-between">
          <span>
            <span class="me-1" style="color: {{ nb.color }};">●</span>
            {{ nb.title|truncatechars:18 }}
          </span>
          <span class="badge bg-secondary rounded-pill">{{ nb.note_count }}</span>
        </a>
      </li>
      {% endfor %}
    </ul>
    {% endif %}

    <!-- Теги -->
    <p class="sidebar-label text-uppercase fw-semibold mb-1 px-2">Теги</p>
    {% if sidebar_tags %}
    <div class="px-2 mb-2 d-flex flex-wrap gap-1">
      {% for tag in sidebar_tags %}
      <a href="{% url 'hello_app:note_list' %}?tag={{ tag.pk }}"
         class="badge text-decoration-none"
         style="background-color: {{ tag.color }}; color: white;">
        #{{ tag.name }}
      </a>
      {% endfor %}
    </div>
    {% endif %}
    <ul class="nav nav-pills flex-column mb-3">
      <li>
        <a href="{% url 'hello_app:tag_create' %}" class="nav-link">
          <i class="bi bi-tags me-2"></i>Новий тег
        </a>
      </li>
    </ul>


  </nav>
  <!-- /SIDEBAR -->

  <!-- ════════════════════════════════════════════════════════
       MAIN: Topbar + Content
  ════════════════════════════════════════════════════════ -->
  <div class="d-flex flex-column flex-grow-1 overflow-auto">

    <!-- TOPBAR -->
    <header class="topbar d-flex align-items-center px-4 py-2">
      <h6 class="mb-0 me-auto fw-semibold" style="color: var(--text-primary);">
        {% block topbar_title %}Нотатки{% endblock %}
      </h6>

      <!-- Пошук -->
      <form class="d-flex me-3" method="get" action="{% url 'hello_app:note_list' %}">
        <div class="input-group input-group-sm">
          <input type="search" name="q" value="{{ request.GET.q|default:'' }}"
                 class="form-control" placeholder="Пошук нотаток...">
          <button class="btn btn-outline-secondary" type="submit">
            <i class="bi bi-search"></i>
          </button>
        </div>
      </form>

      <!-- Профіль / Вихід -->
      <div class="dropdown">
        <a href="#" class="d-flex align-items-center text-decoration-none dropdown-toggle"
           style="color: var(--text-primary);"
           data-bs-toggle="dropdown">
          <i class="bi bi-person-circle fs-5 me-1"></i>
          <span class="small fw-semibold">{{ request.user.username }}</span>
        </a>
        <ul class="dropdown-menu dropdown-menu-dark dropdown-menu-end text-small shadow">
          <li><a class="dropdown-item" href="{% url 'hello_app:notebook_list' %}">Мої записники</a></li>
          <li><hr class="dropdown-divider"></li>
          <li>
            <form method="post" action="{% url 'logout' %}">
              {% csrf_token %}
              <button type="submit" class="dropdown-item text-danger">
                <i class="bi bi-box-arrow-right me-1"></i>Вийти
              </button>
            </form>
          </li>
        </ul>
      </div>
    </header>
    <!-- /TOPBAR -->

    <!-- DJANGO MESSAGES → Bootstrap Alerts -->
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

    <!-- PAGE CONTENT -->
    <main class="flex-grow-1 p-4 overflow-auto">
      {% block content %}{% endblock %}
    </main>
    <!-- /PAGE CONTENT -->

  </div>
  <!-- /MAIN -->

</div>
{% endblock %}
```

**Вхід і реєстрація** — розширюють одразу `base.html` (без sidebar: гість ще не увійшов).

```html title="templates/registration/login.html"
{% extends 'base.html' %}
{% load crispy_forms_tags %}

{% block title %}Вхід — CrispyNotes{% endblock %}

{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 380px;">
    <div class="card-body p-4">

      <div class="text-center mb-4">
        <i class="bi bi-journal-text display-4 text-primary"></i>
        <h5 class="fw-bold mt-2 mb-0">CrispyNotes</h5>
        <p class="text-muted small">Увійди до свого акаунту</p>
      </div>

      {% if form.errors %}
      <div class="alert alert-danger py-2 small">
        <i class="bi bi-exclamation-circle me-1"></i>
        Невірний логін або пароль.
      </div>
      {% endif %}

      <form method="post">
        {% csrf_token %}
        <div class="mb-3">
          <label for="{{ form.username.id_for_label }}" class="form-label fw-semibold">
            Логін
          </label>
          <input type="text"
                 name="{{ form.username.html_name }}"
                 id="{{ form.username.id_for_label }}"
                 class="form-control {% if form.username.errors %}is-invalid{% endif %}"
                 autofocus>
        </div>
        <div class="mb-4">
          <label for="{{ form.password.id_for_label }}" class="form-label fw-semibold">
            Пароль
          </label>
          <input type="password"
                 name="{{ form.password.html_name }}"
                 id="{{ form.password.id_for_label }}"
                 class="form-control {% if form.password.errors %}is-invalid{% endif %}">
        </div>
        <input type="hidden" name="next" value="{{ next }}">
        <button type="submit" class="btn btn-primary w-100">
          <i class="bi bi-box-arrow-in-right me-1"></i>Увійти
        </button>
      </form>

      <hr class="my-3">
      <p class="text-center text-muted small mb-0">
        Немає акаунту?
        <a href="{% url 'hello_app:register' %}">Зареєструватись</a>
      </p>
    </div>
  </div>
</div>
{% endblock %}
```

```html title="templates/registration/register.html"
{% extends 'base.html' %}
{% load crispy_forms_tags %}

{% block title %}Реєстрація — CrispyNotes{% endblock %}

{% block body %}
<div class="min-vh-100 d-flex align-items-center justify-content-center">
  <div class="card shadow-sm" style="width: 420px;">
    <div class="card-body p-4">

      <div class="text-center mb-4">
        <i class="bi bi-journal-text display-4 text-primary"></i>
        <h5 class="fw-bold mt-2 mb-0">CrispyNotes</h5>
        <p class="text-muted small">Створити акаунт</p>
      </div>

      {% if form.errors %}
      <div class="alert alert-danger py-2 small">
        <i class="bi bi-exclamation-circle me-1"></i>
        Перевір заповнені поля.
      </div>
      {% endif %}

      <form method="post">
        {% csrf_token %}
        {{ form|crispy }}
        <button type="submit" class="btn btn-primary w-100 mt-2">
          <i class="bi bi-person-check me-1"></i>Зареєструватись
        </button>
      </form>

      <hr class="my-3">
      <p class="text-center text-muted small mb-0">
        Вже є акаунт? <a href="{% url 'login' %}">Увійти</a>
      </p>
    </div>
  </div>
</div>
{% endblock %}
```

**Компоненти** — маленькі шаблони для `{% include %}`. У поточних сторінках вони ще не підключені — це заготовки: як підключити, показано в коментарі на початку кожного файлу (і в [Кроці 9](#крок-9--components)).

```html title="templates/components/empty_state.html"
{#
  components/empty_state.html
  Використання:
    {% include 'components/empty_state.html' with
        icon="journal-text"
        title="Нотаток поки немає"
        description="Створи першу нотатку, щоб почати"
        cta_url=note_create_url
        cta_label="Створити нотатку"
    %}
#}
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

```html title="templates/components/pagination.html"
{#
  components/pagination.html
  Використання:
    {% include 'components/pagination.html' with page_obj=page_obj %}
  Вимагає: page_obj — Django Page object (Paginator.get_page())
#}
{% if page_obj.has_other_pages %}
<nav aria-label="Пагінація" class="mt-4">
  <ul class="pagination justify-content-center">

    {% if page_obj.has_previous %}
    <li class="page-item">
      <a class="page-link" href="?page={{ page_obj.previous_page_number }}{% for key, value in request.GET.items %}{% if key != 'page' %}&{{ key }}={{ value }}{% endif %}{% endfor %}">
        <span aria-hidden="true">&laquo;</span>
      </a>
    </li>
    {% else %}
    <li class="page-item disabled"><span class="page-link">&laquo;</span></li>
    {% endif %}

    {% for num in page_obj.paginator.page_range %}
      {% if page_obj.number == num %}
      <li class="page-item active"><span class="page-link">{{ num }}</span></li>
      {% elif num > page_obj.number|add:'-3' and num < page_obj.number|add:'3' %}
      <li class="page-item">
        <a class="page-link" href="?page={{ num }}{% for key, value in request.GET.items %}{% if key != 'page' %}&{{ key }}={{ value }}{% endif %}{% endfor %}">{{ num }}</a>
      </li>
      {% endif %}
    {% endfor %}

    {% if page_obj.has_next %}
    <li class="page-item">
      <a class="page-link" href="?page={{ page_obj.next_page_number }}{% for key, value in request.GET.items %}{% if key != 'page' %}&{{ key }}={{ value }}{% endif %}{% endfor %}">
        <span aria-hidden="true">&raquo;</span>
      </a>
    </li>
    {% else %}
    <li class="page-item disabled"><span class="page-link">&raquo;</span></li>
    {% endif %}

  </ul>
</nav>
{% endif %}
```

```html title="templates/components/confirm_modal.html"
{#
  components/confirm_modal.html — Модальне вікно підтвердження видалення
  Використання:
    {% include 'components/confirm_modal.html' with
        modal_id="deleteNote"
        title="Видалити нотатку?"
        body="Цю дію неможливо скасувати."
        form_action=delete_url
    %}
  Тригер: <button data-bs-toggle="modal" data-bs-target="#{{ modal_id }}Modal">Видалити</button>
#}
<div class="modal fade" id="{{ modal_id }}Modal" tabindex="-1" aria-labelledby="{{ modal_id }}Label" aria-hidden="true">
  <div class="modal-dialog modal-dialog-centered">
    <div class="modal-content">
      <div class="modal-header border-0">
        <h5 class="modal-title text-danger" id="{{ modal_id }}Label">
          <i class="bi bi-exclamation-triangle me-2"></i>{{ title|default:"Підтвердження" }}
        </h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
      </div>
      <div class="modal-body">
        <p class="text-muted mb-0">{{ body|default:"Ви впевнені, що хочете видалити цей елемент?" }}</p>
      </div>
      <div class="modal-footer border-0">
        <button type="button" class="btn btn-outline-secondary" data-bs-dismiss="modal">Скасувати</button>
        <form method="post" action="{{ form_action }}" class="d-inline">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash me-1"></i>Видалити
          </button>
        </form>
      </div>
    </div>
  </div>
</div>
```

**Коміт кроку С12:**

```
git add templates
```

```
git commit -m "Шаблони: base, dashboard, вхід, реєстрація, компоненти"
```

### С13 — Сторінки застосунку (рівень 3)

Усі сторінки, крім `index.html`, починаються з `{% extends 'layouts/dashboard.html' %}` і заповнюють лише `{% block content %}`.

**Головна** — вітрина для гостя:

```html title="hello_app/templates/hello_app/index.html"
{% extends 'base.html' %}
{% load static %}

{% block title %}CrispyNotes — Навчальний Проєкт{% endblock %}

{% block body %}
<div class="min-vh-100 d-flex flex-column justify-content-center align-items-center bg-light">
  <div class="text-center px-4" style="max-width: 600px;">
    <i class="bi bi-journal-text display-1 text-primary mb-3"></i>
    <h1 class="display-5 fw-bold mb-3">CrispyNotes</h1>
    <p class="lead text-muted mb-4">
      Навчальний Django-проєкт, що демонструє
      <strong>django-crispy-forms</strong> + Bootstrap5 +
      SaaS Dashboard Template Architecture.
    </p>

    <div class="d-flex gap-3 justify-content-center flex-wrap mb-5">
      <a href="{% url 'login' %}" class="btn btn-primary btn-lg px-5">
        <i class="bi bi-box-arrow-in-right me-2"></i>Увійти
      </a>
    </div>

    <div class="row g-3 text-start">
      <div class="col-md-4">
        <div class="card h-100 border-0 shadow-sm">
          <div class="card-body">
            <i class="bi bi-1-circle text-primary fs-4 mb-2 d-block"></i>
            <h6 class="fw-semibold">Raw Django</h6>
            <p class="small text-muted mb-0">
              <code>{{ form.as_p }}</code> — без стилів, тільки HTML
            </p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card h-100 border-0 shadow-sm">
          <div class="card-body">
            <i class="bi bi-2-circle text-secondary fs-4 mb-2 d-block"></i>
            <h6 class="fw-semibold">Manual Bootstrap</h6>
            <p class="small text-muted mb-0">
              Ручне написання Bootstrap HTML для кожного поля — 60+ рядків
            </p>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card h-100 border-0 bg-primary text-white shadow-sm">
          <div class="card-body">
            <i class="bi bi-3-circle fs-4 mb-2 d-block"></i>
            <h6 class="fw-semibold">Crispy Forms</h6>
            <p class="small mb-0">
              <code>{% verbatim %}{% crispy form %}{% endverbatim %}</code> — один тег,
              Python Layout, нуль HTML у шаблоні
            </p>
          </div>
        </div>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**Нотатки** — список з пошуком (`?q=`) і фільтрами за записником і тегом, перегляд із формою нагадування, форма, підтвердження видалення:

```html title="hello_app/templates/hello_app/note_list.html"
{% extends 'layouts/dashboard.html' %}
{% load static %}

{% block topbar_title %}
  {% if active_notebook %}{{ active_notebook.title }}
  {% elif active_tag %}#{{ active_tag.name }}
  {% elif search %}Пошук: "{{ search }}"
  {% else %}Всі нотатки{% endif %}
{% endblock %}

{% block content %}

{# §1 §7 Заголовок сторінки + KPI-лічильник #}
<div class="d-flex justify-content-between align-items-center mb-3">
  <div class="d-flex align-items-center gap-2">
    <h5 class="page-title mb-0">
      <i class="bi bi-journal-text me-2 text-primary"></i>
      {% if active_notebook %}{{ active_notebook.title }}
      {% elif active_tag %}#{{ active_tag.name }}
      {% elif search %}Пошук: "{{ search }}"
      {% else %}Нотатки{% endif %}
    </h5>
    {# §7 KPI: кількість нотаток — видно тільки якщо є результати #}
    {% if notes %}
    <span class="badge rounded-pill bg-primary bg-opacity-10 text-primary"
          style="font-size:0.72rem;">{{ notes|length }}</span>
    {% endif %}
  </div>
  <a href="{% url 'hello_app:note_create' %}" class="btn btn-primary btn-sm">
    <i class="bi bi-plus-lg me-1"></i>Нова нотатка
  </a>
</div>

{# Активні фільтри #}
{% if active_tag or active_notebook or search %}
<div class="d-flex align-items-center mb-3 gap-2 flex-wrap">
  <span class="text-muted small">Фільтри:</span>
  {% if active_notebook %}
  <span class="badge bg-primary">
    <i class="bi bi-collection me-1"></i>{{ active_notebook.title }}
    <a href="{% url 'hello_app:note_list' %}" class="text-white ms-1">×</a>
  </span>
  {% endif %}
  {% if active_tag %}
  <span class="badge" style="background-color: {{ active_tag.color }};">
    #{{ active_tag.name }}
    <a href="{% url 'hello_app:note_list' %}" class="text-white ms-1">×</a>
  </span>
  {% endif %}
  {% if search %}
  <span class="badge bg-secondary">
    <i class="bi bi-search me-1"></i>"{{ search }}"
    <a href="{% url 'hello_app:note_list' %}" class="text-white ms-1">×</a>
  </span>
  {% endif %}
</div>
{% endif %}

{# Список нотаток #}
{% if notes %}
<div class="row g-3">
  {% for note in notes %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 note-card {% if note.is_pinned %}border-warning{% endif %} shadow-sm">
      {% if note.is_pinned %}
      <div class="card-header py-1 bg-warning bg-opacity-10 border-warning">
        <small class="text-warning"><i class="bi bi-pin-fill me-1"></i>Закріплено</small>
      </div>
      {% endif %}
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <a href="{% url 'hello_app:note_detail' note.pk %}" class="text-decoration-none">
            <h6 class="card-title mb-0">{{ note.title }}</h6>
          </a>
          {% if note.priority >= 4 %}
          <span class="badge bg-danger ms-1">{{ note.get_priority_display }}</span>
          {% elif note.priority == 3 %}
          <span class="badge bg-warning text-dark ms-1">{{ note.get_priority_display }}</span>
          {% elif note.priority == 2 %}
          <span class="badge bg-info ms-1">{{ note.get_priority_display }}</span>
          {% endif %}
        </div>

        {% if note.content %}
        <p class="card-text small">{{ note.content|truncatechars:120 }}</p>
        {% endif %}

        {% if note.tags.all %}
        <div class="d-flex flex-wrap gap-1 mb-1">
          {% for tag in note.tags.all %}
          <a href="{% url 'hello_app:note_list' %}?tag={{ tag.pk }}"
             class="badge text-decoration-none"
             style="background-color: {{ tag.color }}; color: white;">#{{ tag.name }}</a>
          {% endfor %}
        </div>
        {% endif %}
      </div>

      <div class="card-footer bg-transparent d-flex justify-content-between align-items-center py-2">
        <small class="text-muted">
          {% if note.notebook %}
          <i class="bi bi-collection me-1" style="color: {{ note.notebook.color }};"></i>
          {{ note.notebook.title|truncatechars:15 }}
          {% else %}
          <i class="bi bi-journal me-1"></i>Без записника
          {% endif %}
          <span class="opacity-50 mx-1">·</span>
          {{ note.updated_at|date:"d.m.Y" }}
        </small>
        <div class="btn-group btn-group-sm">
          <a href="{% url 'hello_app:note_edit' note.pk %}" class="btn btn-outline-secondary btn-sm py-0"
             title="Редагувати"><i class="bi bi-pencil"></i></a>
          <a href="{% url 'hello_app:note_delete' note.pk %}" class="btn btn-outline-danger btn-sm py-0"
             title="Видалити"><i class="bi bi-trash"></i></a>
        </div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>

{% else %}
{# §7 Empty State: контекстна іконка + чіткий CTA #}
<div class="text-center py-5 my-2">
  <div class="display-1 text-muted opacity-25">
    {% if search %}<i class="bi bi-search"></i>
    {% else %}<i class="bi bi-journal-plus"></i>
    {% endif %}
  </div>
  <p class="mt-3 mb-1 fw-semibold text-muted">
    {% if search %}За запитом «{{ search }}» нічого не знайдено
    {% elif active_tag %}Немає нотаток з тегом #{{ active_tag.name }}
    {% elif active_notebook %}Записник «{{ active_notebook.title }}» порожній
    {% else %}Ще немає жодної нотатки
    {% endif %}
  </p>
  {# §1 Один .btn-primary як заклик до дії у пустому стані #}
  {% if search %}
  <a href="{% url 'hello_app:note_list' %}" class="btn btn-outline-secondary btn-sm mt-2">
    <i class="bi bi-x me-1"></i>Очистити пошук
  </a>
  {% else %}
  <a href="{% url 'hello_app:note_create' %}" class="btn btn-primary mt-2">
    <i class="bi bi-plus-circle me-1"></i>Створити першу нотатку
  </a>
  {% endif %}
</div>
{% endif %}

{% endblock %}
```

```html title="hello_app/templates/hello_app/note_detail.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ note.title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-8">
    <div class="card shadow-sm">
      <div class="card-header d-flex justify-content-between align-items-center">
        <div>
          {% if note.priority >= 4 %}
          <span class="badge bg-danger me-2">{{ note.get_priority_display }}</span>
          {% elif note.priority == 3 %}
          <span class="badge bg-warning text-dark me-2">{{ note.get_priority_display }}</span>
          {% endif %}
          {% if note.is_pinned %}
          <span class="badge bg-warning text-dark"><i class="bi bi-pin-fill me-1"></i>Закріплено</span>
          {% endif %}
        </div>
        <div class="btn-group btn-group-sm">
          <a href="{% url 'hello_app:note_edit' note.pk %}" class="btn btn-outline-primary">
            <i class="bi bi-pencil me-1"></i>Редагувати
          </a>
          <a href="{% url 'hello_app:note_delete' note.pk %}" class="btn btn-outline-danger">
            <i class="bi bi-trash me-1"></i>Видалити
          </a>
        </div>
      </div>

      <div class="card-body">
        <h4>{{ note.title }}</h4>

        {% if note.content %}
        <p class="text-muted" style="white-space: pre-wrap;">{{ note.content }}</p>
        {% else %}
        <p class="text-muted fst-italic">Нотатка без змісту</p>
        {% endif %}
      </div>

      <div class="card-footer text-muted small d-flex flex-wrap gap-3">
        <span><i class="bi bi-calendar me-1"></i>Створено: {{ note.created_at|date:"d.m.Y H:i" }}</span>
        <span><i class="bi bi-clock me-1"></i>Оновлено: {{ note.updated_at|date:"d.m.Y H:i" }}</span>
        {% if note.notebook %}
        <span>
          <i class="bi bi-collection me-1" style="color: {{ note.notebook.color }};"></i>
          {{ note.notebook.title }}
        </span>
        {% endif %}
      </div>
    </div>

    <!-- Теги -->
    {% if note.tags.all %}
    <div class="mt-3 d-flex flex-wrap gap-2 align-items-center">
      <span class="text-muted small">Теги:</span>
      {% for tag in note.tags.all %}
      <a href="{% url 'hello_app:note_list' %}?tag={{ tag.pk }}"
         class="badge text-decoration-none"
         style="background-color: {{ tag.color }}; color: white; font-size: 0.85rem;">
        #{{ tag.name }}
      </a>
      {% endfor %}
    </div>
    {% endif %}

    <!-- Нагадування -->
    <div class="card mt-3 border-info">
      <div class="card-header bg-info bg-opacity-10 text-info py-2">
        <i class="bi bi-bell me-2"></i>Нагадування
      </div>

      {% if note.upcoming_reminders %}
      <ul class="list-group list-group-flush">
        {% for reminder in note.upcoming_reminders %}
        <li class="list-group-item d-flex justify-content-between align-items-center">
          <span>
            <i class="bi bi-clock me-2 text-info"></i>
            {{ reminder.remind_at|date:"d.m.Y H:i" }}
            {% if reminder.message %} — {{ reminder.message }}{% endif %}
            {% if reminder.repeat_pattern != 'none' %}
            <span class="badge bg-secondary ms-1">{{ reminder.get_repeat_pattern_display }}</span>
            {% endif %}
          </span>
          <form method="post" action="{% url 'hello_app:reminder_delete' reminder.pk %}" class="ms-2">
            {% csrf_token %}
            <button type="submit" class="btn btn-sm btn-outline-danger py-0 px-1"
                    onclick="return confirm('Видалити нагадування?')">
              <i class="bi bi-trash"></i>
            </button>
          </form>
        </li>
        {% endfor %}
      </ul>
      {% else %}
      <div class="card-body text-muted small py-2">
        <i class="bi bi-bell-slash me-1"></i>Немає нагадувань
      </div>
      {% endif %}

      <div class="card-footer bg-transparent">
        {% crispy reminder_form %}
      </div>
    </div>

  </div>

  <div class="col-lg-4">
    <a href="{% url 'hello_app:note_list' %}" class="btn btn-outline-secondary w-100 mb-3">
      <i class="bi bi-arrow-left me-1"></i>Всі нотатки
    </a>
    <a href="{% url 'hello_app:note_create' %}" class="btn btn-primary w-100">
      <i class="bi bi-plus-lg me-1"></i>Нова нотатка
    </a>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/note_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{#
  note_form.html — TIER 3: Crispy Forms
  ════════════════════════════════════════════════════════
  Детальне порівняння TIER 1/2/3 — у README.md §03 «Еволюція форм».

  TIER 1 ({{ form.as_p }}): <p><label><input></p> — без Bootstrap-класів.
  TIER 2 (~80 рядків): кожне поле вручну з form-control, is-invalid тощо.
  TIER 3 (цей файл): Layout у forms.py → {% crispy form %} — один тег.
#}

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

```html title="hello_app/templates/hello_app/note_confirm_delete.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Видалення нотатки{% endblock %}

{% block content %}
<div class="row">
  <div class="col-md-6 offset-md-3">
    <div class="card shadow-sm border-danger">
      <div class="card-header bg-danger text-white">
        <h6 class="mb-0"><i class="bi bi-exclamation-triangle me-2"></i>Підтвердити видалення</h6>
      </div>
      <div class="card-body">
        <p>Ти збираєшся видалити нотатку:</p>
        <blockquote class="blockquote bg-secondary bg-opacity-25 p-3 rounded">
          <p class="mb-0 fw-semibold">{{ note.title }}</p>
          {% if note.content %}
          <footer class="blockquote-footer mt-1">{{ note.content|truncatechars:100 }}</footer>
          {% endif %}
        </blockquote>
        <p class="text-danger small mt-3 mb-0">
          <i class="bi bi-exclamation-circle me-1"></i>
          Цю дію неможливо скасувати.
        </p>
      </div>
      <div class="card-footer d-flex gap-2">
        <form method="post">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash me-1"></i>Видалити
          </button>
        </form>
        <a href="{% url 'hello_app:note_detail' note.pk %}" class="btn btn-outline-secondary">
          Скасувати
        </a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**Записники й теги:**

```html title="hello_app/templates/hello_app/notebook_list.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Записники{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <h5 class="mb-0">Мої записники</h5>
  <a href="{% url 'hello_app:notebook_create' %}" class="btn btn-primary btn-sm">
    <i class="bi bi-plus-lg me-1"></i>Новий записник
  </a>
</div>

{% if notebooks %}
<div class="row g-3">
  {% for nb in notebooks %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 shadow-sm" style="border-left: 4px solid {{ nb.color }};">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-center mb-2">
          <h6 class="card-title mb-0">
            <span style="color: {{ nb.color }};">●</span>
            {{ nb.title }}
            {% if nb.is_default %}
            <span class="badge bg-success ms-1 small">За замовчуванням</span>
            {% endif %}
          </h6>
          <span class="badge bg-secondary">{{ nb.note_count }} нотаток</span>
        </div>
        {% if nb.description %}
        <p class="card-text text-muted small">{{ nb.description|truncatechars:80 }}</p>
        {% endif %}
      </div>
      <div class="card-footer bg-transparent d-flex justify-content-between align-items-center">
        <a href="{% url 'hello_app:note_list' %}?notebook={{ nb.pk }}"
           class="btn btn-sm btn-outline-primary">
          <i class="bi bi-journal-text me-1"></i>Нотатки
        </a>
        <div class="btn-group btn-group-sm">
          <a href="{% url 'hello_app:notebook_edit' nb.pk %}" class="btn btn-outline-secondary">
            <i class="bi bi-pencil"></i>
          </a>
          <a href="{% url 'hello_app:notebook_delete' nb.pk %}" class="btn btn-outline-danger">
            <i class="bi bi-trash"></i>
          </a>
        </div>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="text-center py-5">
  <i class="bi bi-collection display-1 text-muted"></i>
  <h5 class="mt-3 text-muted">Записників поки немає</h5>
  <p class="text-muted">Записники допомагають організувати нотатки по темах</p>
  <a href="{% url 'hello_app:notebook_create' %}" class="btn btn-primary">
    <i class="bi bi-plus-lg me-1"></i>Новий записник
  </a>
</div>
{% endif %}

{% endblock %}
```

```html title="hello_app/templates/hello_app/notebook_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-6">
    <div class="card shadow-sm">
      <div class="card-header">
        <h6 class="mb-0"><i class="bi bi-collection me-2"></i>{{ title }}</h6>
      </div>
      <div class="card-body">
        {% crispy form %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/notebook_confirm_delete.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Видалення записника{% endblock %}

{% block content %}
<div class="row">
  <div class="col-md-6 offset-md-3">
    <div class="card shadow-sm border-danger">
      <div class="card-header bg-danger text-white">
        <h6 class="mb-0"><i class="bi bi-exclamation-triangle me-2"></i>Видалити записник</h6>
      </div>
      <div class="card-body">
        <p>Ти збираєшся видалити записник <strong>«{{ notebook.title }}»</strong>.</p>
        {% if note_count %}
        <div class="alert alert-warning">
          <i class="bi bi-info-circle me-2"></i>
          <strong>{{ note_count }} нотаток</strong> у цьому записнику стануть «без записника».
          Нотатки не будуть видалені.
        </div>
        {% endif %}
      </div>
      <div class="card-footer d-flex gap-2">
        <form method="post">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash me-1"></i>Видалити
          </button>
        </form>
        <a href="{% url 'hello_app:notebook_list' %}" class="btn btn-outline-secondary">Скасувати</a>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/tag_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-5">
    <div class="card shadow-sm">
      <div class="card-header">
        <h6 class="mb-0"><i class="bi bi-tags me-2"></i>{{ title }}</h6>
      </div>
      <div class="card-body">
        {% crispy form %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**Списки справ** — на сторінці деталей форма нового пункту вбудована через `{% crispy item_form %}` (`form_tag = False`):

```html title="hello_app/templates/hello_app/todo_list.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Список справ{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <h5 class="fw-semibold mb-0">Мої списки справ</h5>
  <a href="{% url 'hello_app:todo_create' %}" class="btn btn-primary btn-sm">
    <i class="bi bi-plus-lg me-1"></i>Новий список
  </a>
</div>

{% if todo_lists %}
<div class="row g-3 mb-4">
  {% for todo in todo_lists %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 shadow-sm {% if todo.is_completed %}opacity-75{% endif %}">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <h6 class="card-title mb-0">
            {% if todo.is_completed %}<s class="text-muted">{% endif %}
            {{ todo.title }}
            {% if todo.is_completed %}</s>{% endif %}
          </h6>
          {% if todo.is_completed %}
          <span class="badge bg-success ms-2">Виконано</span>
          {% endif %}
        </div>
        {% if todo.description %}
        <p class="card-text text-muted small">{{ todo.description|truncatechars:80 }}</p>
        {% endif %}
        <div class="d-flex align-items-center gap-2 mt-2">
          <span class="badge bg-primary">{{ todo.done_items }}/{{ todo.total_items }} виконано</span>
          {% if todo.total_items > 0 %}
          <div class="progress flex-grow-1" style="height: 6px;">
            <div class="progress-bar"
                 style="width: {% widthratio todo.done_items todo.total_items 100 %}%;"></div>
          </div>
          {% endif %}
        </div>
      </div>
      <div class="card-footer d-flex gap-2 bg-transparent">
        <a href="{% url 'hello_app:todo_detail' todo.pk %}" class="btn btn-sm btn-outline-primary flex-grow-1">
          <i class="bi bi-list-check me-1"></i>Відкрити
        </a>
        <a href="{% url 'hello_app:todo_edit' todo.pk %}" class="btn btn-sm btn-outline-secondary">
          <i class="bi bi-pencil"></i>
        </a>
        <a href="{% url 'hello_app:todo_delete' todo.pk %}" class="btn btn-sm btn-outline-danger">
          <i class="bi bi-trash"></i>
        </a>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="text-center text-muted py-5">
  <i class="bi bi-check2-square display-4 opacity-50"></i>
  <p class="mt-2">Немає списків справ.</p>
  <a href="{% url 'hello_app:todo_create' %}" class="btn btn-primary">
    <i class="bi bi-plus-lg me-1"></i>Створити перший
  </a>
</div>
{% endif %}

{% if shared_lists %}
<h6 class="fw-semibold text-muted mb-3 mt-2">
  <i class="bi bi-people me-2"></i>Поділились зі мною
</h6>
<div class="row g-3">
  {% for todo in shared_lists %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 shadow-sm border-info">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <h6 class="card-title mb-0">{{ todo.title }}</h6>
          <span class="badge bg-info text-dark ms-2">від {{ todo.user.username }}</span>
        </div>
        <div class="d-flex align-items-center gap-2 mt-2">
          <span class="badge bg-secondary">{{ todo.done_items }}/{{ todo.total_items }}</span>
          {% if todo.total_items > 0 %}
          <div class="progress flex-grow-1" style="height: 6px;">
            <div class="progress-bar bg-info"
                 style="width: {% widthratio todo.done_items todo.total_items 100 %}%;"></div>
          </div>
          {% endif %}
        </div>
      </div>
      <div class="card-footer bg-transparent">
        <a href="{% url 'hello_app:todo_detail' todo.pk %}" class="btn btn-sm btn-outline-info w-100">
          <i class="bi bi-list-check me-1"></i>Відкрити
        </a>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% endif %}
{% endblock %}
```

```html title="hello_app/templates/hello_app/todo_detail.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ todo.title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-8">

    <div class="card shadow-sm mb-3">
      <div class="card-header d-flex justify-content-between align-items-center">
        <div>
          <h5 class="mb-0 fw-semibold">{{ todo.title }}</h5>
          {% if todo.description %}
          <small class="text-muted">{{ todo.description }}</small>
          {% endif %}
        </div>
        {% if is_owner %}
        <div class="btn-group btn-group-sm">
          <a href="{% url 'hello_app:todo_share' todo.pk %}" class="btn btn-outline-info">
            <i class="bi bi-share me-1"></i>Поділитись
          </a>
          <a href="{% url 'hello_app:todo_edit' todo.pk %}" class="btn btn-outline-primary">
            <i class="bi bi-pencil"></i>
          </a>
          <a href="{% url 'hello_app:todo_delete' todo.pk %}" class="btn btn-outline-danger">
            <i class="bi bi-trash"></i>
          </a>
        </div>
        {% endif %}
      </div>

      <!-- Inline add item form -->
      <div class="card-body border-bottom pb-3">
        <form method="post" action="{% url 'hello_app:todo_item_add' todo.pk %}">
          {% csrf_token %}
          {% crispy item_form %}
        </form>
      </div>

      <!-- Items list -->
      {% if todo.items.all %}
      <ul class="list-group list-group-flush">
        {% for item in todo.items.all %}
        <li class="list-group-item d-flex align-items-center gap-2
                   {% if item.is_done %}text-muted{% endif %}">
          <form method="post" action="{% url 'hello_app:todo_item_toggle' item.pk %}" class="mb-0">
            {% csrf_token %}
            <button type="submit" class="btn btn-sm p-0 border-0 bg-transparent"
                    style="font-size: 1.2rem; line-height: 1;">
              {% if item.is_done %}
              <i class="bi bi-check-square-fill text-success"></i>
              {% else %}
              <i class="bi bi-square text-secondary"></i>
              {% endif %}
            </button>
          </form>
          <span class="flex-grow-1 {% if item.is_done %}text-decoration-line-through{% endif %}">
            {{ item.text }}
          </span>
          {% if item.due_date %}
          <small class="text-muted me-2">
            <i class="bi bi-calendar me-1"></i>{{ item.due_date|date:"d.m" }}
          </small>
          {% endif %}
          {% if is_owner %}
          <form method="post" action="{% url 'hello_app:todo_item_delete' item.pk %}" class="mb-0">
            {% csrf_token %}
            <button type="submit" class="btn btn-sm btn-outline-danger py-0 px-1">
              <i class="bi bi-x"></i>
            </button>
          </form>
          {% endif %}
        </li>
        {% endfor %}
      </ul>
      {% else %}
      <div class="card-body text-muted small">
        <i class="bi bi-inbox me-1"></i>Список порожній — додай перше завдання
      </div>
      {% endif %}

    </div>

    <!-- Shared with -->
    {% if todo.shared_with.all %}
    <div class="card shadow-sm border-info">
      <div class="card-body py-2">
        <small class="text-info">
          <i class="bi bi-people me-1"></i>
          Поділено з:
          {% for u in todo.shared_with.all %}
          <span class="badge bg-info text-dark me-1">{{ u.username }}</span>
          {% endfor %}
        </small>
      </div>
    </div>
    {% endif %}

  </div>

  <div class="col-lg-4">
    <a href="{% url 'hello_app:todo_list' %}" class="btn btn-outline-secondary w-100 mb-2">
      <i class="bi bi-arrow-left me-1"></i>Всі списки
    </a>
    <a href="{% url 'hello_app:todo_create' %}" class="btn btn-primary w-100">
      <i class="bi bi-plus-lg me-1"></i>Новий список
    </a>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/todo_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-xl-6 col-lg-8">
    <div class="card shadow-sm">
      <div class="card-header">
        <h5 class="mb-0">{{ title }}</h5>
      </div>
      <div class="card-body">
        {% crispy form %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/todo_confirm_delete.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Видалити список{% endblock %}

{% block content %}
<div class="row">
  <div class="col-md-6">
    <div class="card shadow-sm border-danger">
      <div class="card-header bg-danger bg-opacity-10 text-danger">
        <h5 class="mb-0"><i class="bi bi-exclamation-triangle me-2"></i>Видалення списку</h5>
      </div>
      <div class="card-body">
        <p>Видалити список <strong>«{{ todo.title }}»</strong> разом із усіма завданнями?</p>
        <p class="text-muted small">Цю дію неможливо скасувати.</p>
        <form method="post" class="d-flex gap-2 mt-3">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash me-1"></i>Так, видалити
          </button>
          <a href="{% url 'hello_app:todo_detail' todo.pk %}" class="btn btn-outline-secondary">
            Скасувати
          </a>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**Списки покупок:**

```html title="hello_app/templates/hello_app/shopping_list.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Покупки{% endblock %}

{% block content %}
<div class="d-flex justify-content-between align-items-center mb-4">
  <h5 class="fw-semibold mb-0">Мої списки покупок</h5>
  <a href="{% url 'hello_app:shopping_create' %}" class="btn btn-primary btn-sm">
    <i class="bi bi-plus-lg me-1"></i>Новий список
  </a>
</div>

{% if shopping_lists %}
<div class="row g-3 mb-4">
  {% for sl in shopping_lists %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 shadow-sm">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-1">
          <h6 class="card-title mb-0">{{ sl.title }}</h6>
          {% if sl.store_name %}
          <span class="badge bg-secondary ms-2">{{ sl.store_name }}</span>
          {% endif %}
        </div>
        <div class="mt-2">
          <span class="badge bg-warning text-dark">{{ sl.pending_items }} ще купити</span>
          <span class="text-muted small ms-2">з {{ sl.total_items }}</span>
        </div>
      </div>
      <div class="card-footer d-flex gap-2 bg-transparent">
        <a href="{% url 'hello_app:shopping_detail' sl.pk %}" class="btn btn-sm btn-outline-primary flex-grow-1">
          <i class="bi bi-cart me-1"></i>Відкрити
        </a>
        <a href="{% url 'hello_app:shopping_edit' sl.pk %}" class="btn btn-sm btn-outline-secondary">
          <i class="bi bi-pencil"></i>
        </a>
        <a href="{% url 'hello_app:shopping_delete' sl.pk %}" class="btn btn-sm btn-outline-danger">
          <i class="bi bi-trash"></i>
        </a>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% else %}
<div class="text-center text-muted py-5">
  <i class="bi bi-cart display-4 opacity-50"></i>
  <p class="mt-2">Немає списків покупок.</p>
  <a href="{% url 'hello_app:shopping_create' %}" class="btn btn-primary">
    <i class="bi bi-plus-lg me-1"></i>Створити перший
  </a>
</div>
{% endif %}

{% if shared_lists %}
<h6 class="fw-semibold text-muted mb-3 mt-2">
  <i class="bi bi-people me-2"></i>Поділились зі мною
</h6>
<div class="row g-3">
  {% for sl in shared_lists %}
  <div class="col-md-6 col-xl-4">
    <div class="card h-100 shadow-sm border-info">
      <div class="card-body">
        <div class="d-flex justify-content-between align-items-start mb-1">
          <h6 class="card-title mb-0">{{ sl.title }}</h6>
          <span class="badge bg-info text-dark ms-2">від {{ sl.user.username }}</span>
        </div>
        {% if sl.store_name %}
        <small class="text-muted">{{ sl.store_name }}</small>
        {% endif %}
        <div class="mt-2">
          <span class="badge bg-warning text-dark">{{ sl.pending_items }} ще купити</span>
        </div>
      </div>
      <div class="card-footer bg-transparent">
        <a href="{% url 'hello_app:shopping_detail' sl.pk %}" class="btn btn-sm btn-outline-info w-100">
          <i class="bi bi-cart me-1"></i>Відкрити
        </a>
      </div>
    </div>
  </div>
  {% endfor %}
</div>
{% endif %}
{% endblock %}
```

```html title="hello_app/templates/hello_app/shopping_detail.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ sl.title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-9">

    <div class="card shadow-sm mb-3">
      <div class="card-header d-flex justify-content-between align-items-center">
        <div>
          <h5 class="mb-0 fw-semibold">
            {{ sl.title }}
            {% if sl.store_name %}
            <span class="badge bg-secondary ms-2 fw-normal fs-6">{{ sl.store_name }}</span>
            {% endif %}
          </h5>
          {% if total_price %}
          <small class="text-muted">
            <i class="bi bi-currency-dollar me-1"></i>Орієнтовна сума: <strong>{{ total_price|floatformat:2 }} ₴</strong>
          </small>
          {% endif %}
        </div>
        {% if is_owner %}
        <div class="btn-group btn-group-sm">
          <a href="{% url 'hello_app:shopping_share' sl.pk %}" class="btn btn-outline-info">
            <i class="bi bi-share me-1"></i>Поділитись
          </a>
          <a href="{% url 'hello_app:shopping_edit' sl.pk %}" class="btn btn-outline-primary">
            <i class="bi bi-pencil"></i>
          </a>
          <a href="{% url 'hello_app:shopping_delete' sl.pk %}" class="btn btn-outline-danger">
            <i class="bi bi-trash"></i>
          </a>
        </div>
        {% endif %}
      </div>

      <!-- Inline add item form -->
      <div class="card-body border-bottom pb-3">
        <form method="post" action="{% url 'hello_app:shop_item_add' sl.pk %}">
          {% csrf_token %}
          {% crispy item_form %}
        </form>
      </div>

      <!-- Items list -->
      {% if sl.items.all %}
      <ul class="list-group list-group-flush">
        {% for item in sl.items.all %}
        <li class="list-group-item d-flex align-items-center gap-2
                   {% if item.is_purchased %}text-muted{% endif %}">
          <form method="post" action="{% url 'hello_app:shop_item_toggle' item.pk %}" class="mb-0">
            {% csrf_token %}
            <button type="submit" class="btn btn-sm p-0 border-0 bg-transparent"
                    style="font-size: 1.2rem; line-height: 1;">
              {% if item.is_purchased %}
              <i class="bi bi-check-circle-fill text-success"></i>
              {% else %}
              <i class="bi bi-circle text-secondary"></i>
              {% endif %}
            </button>
          </form>
          <span class="flex-grow-1 {% if item.is_purchased %}text-decoration-line-through{% endif %}">
            {{ item.name }}
          </span>
          <small class="text-muted me-1">
            {{ item.quantity }} {{ item.unit }}
          </small>
          {% if item.estimated_price %}
          <small class="text-muted me-2">{{ item.estimated_price }} ₴</small>
          {% endif %}
          {% if is_owner %}
          <form method="post" action="{% url 'hello_app:shop_item_delete' item.pk %}" class="mb-0">
            {% csrf_token %}
            <button type="submit" class="btn btn-sm btn-outline-danger py-0 px-1">
              <i class="bi bi-x"></i>
            </button>
          </form>
          {% endif %}
        </li>
        {% endfor %}
      </ul>
      {% else %}
      <div class="card-body text-muted small">
        <i class="bi bi-inbox me-1"></i>Список порожній — додай перший товар
      </div>
      {% endif %}
    </div>

    {% if sl.shared_with.all %}
    <div class="card shadow-sm border-info">
      <div class="card-body py-2">
        <small class="text-info">
          <i class="bi bi-people me-1"></i>
          Поділено з:
          {% for u in sl.shared_with.all %}
          <span class="badge bg-info text-dark me-1">{{ u.username }}</span>
          {% endfor %}
        </small>
      </div>
    </div>
    {% endif %}

  </div>

  <div class="col-lg-3">
    <a href="{% url 'hello_app:shopping_list' %}" class="btn btn-outline-secondary w-100 mb-2">
      <i class="bi bi-arrow-left me-1"></i>Всі списки
    </a>
    <a href="{% url 'hello_app:shopping_create' %}" class="btn btn-primary w-100">
      <i class="bi bi-plus-lg me-1"></i>Новий список
    </a>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/shopping_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}{{ title }}{% endblock %}

{% block content %}
<div class="row">
  <div class="col-xl-6 col-lg-8">
    <div class="card shadow-sm">
      <div class="card-header">
        <h5 class="mb-0">{{ title }}</h5>
      </div>
      <div class="card-body">
        {% crispy form %}
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

```html title="hello_app/templates/hello_app/shopping_confirm_delete.html"
{% extends 'layouts/dashboard.html' %}

{% block topbar_title %}Видалити список{% endblock %}

{% block content %}
<div class="row">
  <div class="col-md-6">
    <div class="card shadow-sm border-danger">
      <div class="card-header bg-danger bg-opacity-10 text-danger">
        <h5 class="mb-0"><i class="bi bi-exclamation-triangle me-2"></i>Видалення списку</h5>
      </div>
      <div class="card-body">
        <p>Видалити список <strong>«{{ sl.title }}»</strong> разом із усіма товарами?</p>
        <p class="text-muted small">Цю дію неможливо скасувати.</p>
        <form method="post" class="d-flex gap-2 mt-3">
          {% csrf_token %}
          <button type="submit" class="btn btn-danger">
            <i class="bi bi-trash me-1"></i>Так, видалити
          </button>
          <a href="{% url 'hello_app:shopping_detail' sl.pk %}" class="btn btn-outline-secondary">
            Скасувати
          </a>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}
```

**Спільний доступ** — одна форма для списків справ і покупок:

```html title="hello_app/templates/hello_app/share_form.html"
{% extends 'layouts/dashboard.html' %}
{% load crispy_forms_tags %}

{% block topbar_title %}Поділитись списком{% endblock %}

{% block content %}
<div class="row">
  <div class="col-lg-7">

    <div class="card shadow-sm mb-3">
      <div class="card-header">
        <h5 class="mb-0">
          <i class="bi bi-share me-2"></i>Поділитись: <strong>{{ obj.title }}</strong>
        </h5>
      </div>
      <div class="card-body">
        {% if error %}
        <div class="alert alert-danger py-2 small">
          <i class="bi bi-exclamation-circle me-1"></i>{{ error }}
        </div>
        {% endif %}

        <p class="text-muted small mb-3">
          Введи ім'я користувача — він отримає доступ до цього списку.
        </p>

        {% crispy form %}
      </div>
    </div>

    {% if shared_with %}
    <div class="card shadow-sm">
      <div class="card-header">
        <h6 class="mb-0"><i class="bi bi-people me-2"></i>Хто має доступ</h6>
      </div>
      <ul class="list-group list-group-flush">
        {% for user in shared_with %}
        <li class="list-group-item d-flex justify-content-between align-items-center">
          <span><i class="bi bi-person me-2"></i>{{ user.username }}</span>
          <form method="post" class="mb-0">
            {% csrf_token %}
            <input type="hidden" name="username" value="{{ user.username }}">
            <input type="hidden" name="action" value="remove">
            <button type="submit" class="btn btn-sm btn-outline-danger">
              <i class="bi bi-person-dash me-1"></i>Забрати доступ
            </button>
          </form>
        </li>
        {% endfor %}
      </ul>
    </div>
    {% else %}
    <p class="text-muted small">Ще ніхто не має доступу до цього списку.</p>
    {% endif %}

  </div>

  <div class="col-lg-5">
    {% if obj_type == 'todo' %}
    <a href="{% url 'hello_app:todo_detail' obj.pk %}" class="btn btn-outline-secondary w-100">
      <i class="bi bi-arrow-left me-1"></i>Назад до списку
    </a>
    {% else %}
    <a href="{% url 'hello_app:shopping_detail' obj.pk %}" class="btn btn-outline-secondary w-100">
      <i class="bi bi-arrow-left me-1"></i>Назад до списку
    </a>
    {% endif %}
  </div>
</div>
{% endblock %}
```

**Коміт кроку С13:**

```
git add hello_app/templates
```

```
git commit -m "Сторінки застосунку (рівень 3)"
```

### С14 — Статика: CSS

Обидва файли докладно прокоментовані: що робить кожне правило і де воно використане.
Таблиця «клас → де використано → навіщо» — у розділі [Стилі проєкту](#стилі-проєкту).

Коренева статика проєкту (`STATICFILES_DIRS`). Зараз цей файл **не підключений** у жодному шаблоні — це заготовка:

```css title="static/css/project.css"
/*
 * project.css — глобальні CSS-змінні проєкту CrispyNotes
 * ══════════════════════════════════════════════════════════
 *
 * ДЛЯ ЧОГО ЦЕЙ ФАЙЛ
 *   Це статика рівня ПРОЄКТУ, а не окремого застосунку.
 *   Задум: тримати тут розміри, спільні для всього сайту
 *   (ширина бічної панелі, висота верхньої панелі).
 *
 * ЯК DJANGO ЗНАХОДИТЬ ЦЕЙ ФАЙЛ
 *   Папка static/ лежить у корені проєкту, поруч із manage.py.
 *   Сам Django туди не заглядає. Її треба назвати в налаштуваннях.
 *   У hello_project/settings.py для цього є рядок:
 *       STATICFILES_DIRS = [BASE_DIR / "static"]
 *   Шлях у шаблоні був би таким: {% static 'css/project.css' %}.
 *
 * ЧИМ ВІН ВІДРІЗНЯЄТЬСЯ ВІД app.css
 *   Стилі застосунку лежать в іншому місці:
 *       hello_app/static/hello_app/css/app.css
 *   Ту папку Django знаходить сам, бо hello_app є в INSTALLED_APPS.
 *   У app.css — кольори і вигляд блоків. Тут — тільки два розміри.
 *
 * УВАГА: ФАЙЛ ЗАРАЗ НЕ ПІДКЛЮЧЕНИЙ
 *   У templates/base.html є <link> тільки на Bootstrap, Bootstrap Icons
 *   і app.css. Тегу <link> на project.css немає в жодному шаблоні.
 *   Тому браузер цей файл не завантажує, і змінні нижче не діють.
 *   Щоб підключити, у base.html треба додати рядок:
 *       <link rel="stylesheet" href="{% static 'css/project.css' %}">
 *   Якщо поставити його ПІСЛЯ app.css — при збігу правил перемагатиме
 *   project.css. Якщо ДО app.css — перемагатиме app.css.
 *   Зараз збігів немає: у двох файлах різні назви змінних.
 */

/* :root — це тег <html>. Змінні звідси видно на всій сторінці.
   Читати змінну треба так: width: var(--sidebar-width);
   Зараз у шаблонах не використовується: ні app.css, ні шаблони
   ці дві змінні не читають. Ті самі числа записано напряму в інших місцях. */
:root {
  --sidebar-width: 260px;   /* ширина бічної панелі. Зараз те саме число стоїть у templates/layouts/dashboard.html:
                               <nav id="sidebar" ... style="width: 260px; ..."> */
  --topbar-height: 56px;    /* висота верхньої панелі. Зараз те саме число стоїть в app.css: .topbar { min-height: 56px; } */
}
```

Статика застосунку — темна тема поверх Bootstrap:

```css title="hello_app/static/hello_app/css/app.css"
/*
 * app.css — головний файл стилів застосунку CrispyNotes (темна тема)
 * ══════════════════════════════════════════════════════════════════
 *
 * ДЛЯ ЧОГО ЦЕЙ ФАЙЛ
 *   Майже весь вигляд сторінок дає Bootstrap 5.3 (сітка, кнопки, картки,
 *   поля форм). Тут лежить тільки те, чого Bootstrap не дає "з коробки":
 *   власна темна палітра, бічна панель (sidebar), верхня панель (topbar),
 *   картка нотатки, заголовки секцій форми, тонка смуга прокрутки.
 *
 * ЯК ЦЕЙ ФАЙЛ ПОВ'ЯЗАНИЙ З BOOTSTRAP
 *   - Темний режим Bootstrap вмикає атрибут data-bs-theme="dark" на тегу
 *     <html> у templates/base.html. Це робить Bootstrap, не цей файл.
 *   - Ми НЕ змінюємо змінні Bootstrap (--bs-...). Ми оголошуємо свої
 *     змінні (--main-bg, --accent ...) у блоці :root і пишемо свої правила.
 *   - Там, де Bootstrap уже задав колір чи рамку, ми перекриваємо його
 *     значення через !important. Тому в файлі так багато !important.
 *   - Класи Bootstrap (card, nav-link, card-footer ...) ми не переписуємо
 *     глобально. Ми уточнюємо їх тільки всередині своїх блоків:
 *     ".sidebar .nav-link", ".note-card .card-text".
 *
 * ЯК ФАЙЛ ПОТРАПЛЯЄ НА СТОРІНКУ
 *   У templates/base.html, у <head>, стилі підключено в такому порядку:
 *     1) bootstrap.min.css        — з CDN (jsdelivr), версія 5.3.3
 *     2) bootstrap-icons.min.css  — з CDN, іконки "bi bi-..."
 *     3) {% load static %}
 *        <link rel="stylesheet" href="{% static 'hello_app/css/app.css' %}">
 *     4) {% block extra_css %}{% endblock %} — порожній слот для сторінок
 *   Наш файл іде ПІСЛЯ Bootstrap. Коли два правила однаково "сильні",
 *   перемагає те, що написане пізніше. Тому перемагає app.css.
 *
 * ЯК DJANGO ЗНАХОДИТЬ ЦЕЙ ФАЙЛ
 *   Django шукає статику у двох місцях (hello_project/settings.py):
 *     а) у папці static/ кожного застосунку з INSTALLED_APPS. Це працює
 *        автоматично, так само як APP_DIRS для шаблонів.
 *        Наш шлях: hello_app/static/hello_app/css/app.css
 *        Друга папка hello_app усередині static/ — це "простір імен".
 *        Вона потрібна, щоб файли різних застосунків не збігалися за
 *        іменем. У шаблоні пишемо шлях уже від неї: 'hello_app/css/app.css'.
 *     б) у папках зі списку STATICFILES_DIRS = [BASE_DIR / "static"].
 *        Це статика рівня проєкту. Там лежить static/css/project.css.
 *        У шаблоні шлях до нього був би 'css/project.css'.
 *
 * ДВА ФАЙЛИ СТИЛІВ: ЯК ВОНИ ПОДІЛЕНІ
 *   - app.css (цей файл)       — стилі застосунку hello_app. Він підключений.
 *   - static/css/project.css   — задуманий для загальних змінних проєкту
 *                                (ширина sidebar, висота topbar).
 *   УВАГА: зараз project.css НЕ підключений у жодному шаблоні. У base.html
 *   немає для нього тегу <link>. Отже на сторінках працює тільки app.css,
 *   і питання "хто перемагає" між двома файлами поки не виникає.
 *   Якщо додати <link> на project.css ПІСЛЯ app.css — перемагатиме
 *   project.css. Якщо ДО app.css — перемагатиме app.css.
 *
 * АДАПТИВНІСТЬ
 *   У цьому файлі немає жодного @media. Зміну розкладки на різних екранах
 *   роблять класи Bootstrap у шаблонах (наприклад col-md-6 col-xl-4:
 *   md — від 768px, xl — від 1200px).
 *
 * ПОЗНАЧКИ §1, §8 У КОМЕНТАРЯХ
 *   Це номери розділів чек-листа з дизайну, за яким робили інтерфейс:
 *   §1 — типографіка і контраст, §8 — фокус і плавність.
 *   Такі самі позначки є в шаблонах (наприклад у note_list.html).
 *
 * СТРУКТУРА ФАЙЛУ (у тому порядку, як ідуть правила)
 *   1. Змінні CSS (темна палітра)
 *   2. Розкладка: body, кільце фокуса, topbar
 *   3. Бічна панель (sidebar)
 *   4. Основний вміст (заголовок сторінки)
 *   5. Картки нотаток
 *   6. Правки для Crispy Forms
 *   7. Смуга прокрутки
 *   8. Дрібниці (код у блоці pre)
 */

/* ══════════════════════════════════════════════════════════
   1. ЗМІННІ CSS (темна палітра)
   ──────────────────────────────────────────────────────────
   :root — це тег <html>. Змінні, оголошені тут, видно на всій сторінці.
   Змінна починається з двох дефісів: --name. Читаємо її так: var(--name).
   Навіщо: колір записано в одному місці. Змінив тут — змінилось усюди.
   Де використано: у правилах нижче і ще в templates/layouts/dashboard.html
   (там є style="color: var(--text-primary);" та var(--accent)).
   ══════════════════════════════════════════════════════════ */
:root {
    /* --- Бічна панель --- */
    --sidebar-bg:          #16161e;                /* фон панелі: найтемніший синьо-чорний */
    --sidebar-hover:       rgba(255,255,255,0.06); /* фон пункту меню під мишкою: білий, 6% видимості */
    --sidebar-border:      rgba(255,255,255,0.07); /* тонкі лінії: край панелі, низ topbar, <hr> */
    --sidebar-label:       #6060a0;                /* приглушений колір підписів груп меню */
    --sidebar-accent:      #7c6efa;                /* фіолетовий акцент панелі. Зараз ніде не використовується: правила беруть --accent */
    --sidebar-active-bg:   rgba(124,110,250,0.15); /* фон активного пункту: той самий фіолетовий, 15% видимості */

    /* --- Поверхні сторінки --- */
    --topbar-bg:           #0f0f18;                /* фон верхньої панелі: темніший за сторінку, щоб відділити */
    --main-bg:             #1a1a27;                /* фон усієї сторінки (body) */
    --card-bg:             #1e1e2e;                /* фон картки нотатки: трохи світліший за сторінку */
    --card-border:         rgba(255,255,255,0.08); /* ледь помітна рамка картки і лінії всередині неї */
    --card-hover-border:   rgba(124,110,250,0.55); /* рамка картки під мишкою: фіолетова, 55% видимості */

    /* --- Текст і акцент --- */
    --text-primary:        #e2e8f0;  /* основний текст: майже білий, не ріже око на темному фоні */
    --text-secondary:      #9a9ac0;  /* другорядний текст. Контраст 4.5:1 на фоні #1e1e2e (вимога WCAG) */
    --accent:              #7c6efa;  /* головний акцентний колір: активне меню, hover посилань, іконка бренду */
    --focus-ring:          0 0 0 3px rgba(124,110,250,0.35); /* готове значення для box-shadow: кільце 3px навколо елемента у фокусі */
}

/* ══════════════════════════════════════════════════════════
   2. РОЗКЛАДКА: body, кільце фокуса, topbar
   ══════════════════════════════════════════════════════════ */

/* body — уся сторінка.
   Де: тег <body> у templates/base.html, тобто КОЖНА сторінка проєкту:
   і ті, що з панеллю (layouts/dashboard.html), і login.html,
   register.html, index.html.
   Навіщо: задати наш фон, колір і розмір тексту для всього сайту. */
body {
    background: var(--main-bg) !important; /* наш фон замість фону Bootstrap; !important — бо Bootstrap теж задає фон body */
    color: var(--text-primary);            /* колір тексту за замовчуванням */
    /* §1 Типографіка: базовий розмір 16px, висота рядка 1.6 */
    font-size: 1rem;                       /* 1rem = розмір шрифту браузера, зазвичай 16px */
    line-height: 1.6;                      /* рядок у 1.6 раза вищий за літеру: довгий текст легше читати */
    -webkit-font-smoothing: antialiased;   /* Chrome/Safari на macOS: тонше згладжування світлих літер на темному фоні */
    -moz-osx-font-smoothing: grayscale;    /* те саме для Firefox на macOS; інші системи ці два рядки ігнорують */
}

/* §8 Кільце фокуса — доступність за WCAG 2.1.
   :focus-visible спрацьовує, коли елемент у фокусі і користувач працює
   з клавіатури (Tab). Від кліку мишкою по кнопці кільце не з'являється.
   Де: будь-який елемент на будь-якій сторінці — посилання, кнопки, поля.
   Навіщо: людина без мишки має бачити, де вона зараз на сторінці. */
:focus-visible {
    outline: none;                  /* прибираємо стандартну рамку браузера */
    box-shadow: var(--focus-ring);  /* замість неї — м'яке фіолетове кільце з блоку :root */
    border-radius: 4px;             /* заокруглюємо кути, щоб кільце не було гострим */
}

/* .topbar — верхня панель: назва сторінки, пошук, меню користувача.
   Де: templates/layouts/dashboard.html → <header class="topbar ...">.
   Навіщо: у Bootstrap такого готового блока немає, це наш клас. */
.topbar {
    min-height: 56px;                                           /* панель не нижча за 56px, навіть коли в ній мало вмісту */
    background: var(--topbar-bg) !important;                    /* темніший фон, щоб панель відрізнялась від сторінки */
    border-bottom: 1px solid var(--sidebar-border) !important;  /* тонка лінія знизу відділяє панель від вмісту */
}

/* ══════════════════════════════════════════════════════════
   3. БІЧНА ПАНЕЛЬ (sidebar)
   ──────────────────────────────────────────────────────────
   Уся панель живе в templates/layouts/dashboard.html.
   Її бачать усі сторінки, що наслідують цей шаблон.
   ══════════════════════════════════════════════════════════ */

/* .sidebar — сама панель зліва.
   Де: dashboard.html → <nav id="sidebar" class="sidebar d-flex flex-column p-3">.
   Ширину 260px задано не тут, а в атрибуті style цього тегу.
   Навіщо: власний фон і лінія, що відділяє меню від вмісту. */
.sidebar {
    background: var(--sidebar-bg) !important;       /* найтемніший фон на сторінці */
    border-right: 1px solid var(--sidebar-border);  /* лінія між панеллю і вмістом */
    flex-shrink: 0;                                 /* панель стоїть у flex-рядку; 0 = не стискати її, коли вмісту багато */
}

/* .sidebar-label — маленький підпис групи меню: "Нотатки", "Задачі",
   "Записники", "Теги".
   Де: dashboard.html → <p class="sidebar-label text-uppercase ...">.
   Навіщо: поділити меню на групи. Підпис тихий, щоб не відвертав уваги. */
.sidebar-label {
    /* §1 Типографіка: для підписів секцій — не менше 0.7rem */
    font-size: 0.7rem;                        /* приблизно 11px: дрібно, але ще читається */
    font-weight: 700;                         /* жирний, щоб дрібний текст не губився */
    letter-spacing: 0.08em;                   /* трохи розсуваємо літери: великі літери так читати легше */
    color: var(--sidebar-label) !important;   /* приглушений колір; !important — щоб його не перебили інші правила */
}

/* .sidebar .nav-link — пункт меню в панелі.
   nav-link — клас Bootstrap. Ми змінюємо його тільки всередині .sidebar,
   тому інші nav-link на сайті лишаються стандартними.
   Де: dashboard.html → <a class="nav-link ..."> у списках
   <ul class="nav nav-pills flex-column">.
   Навіщо: свої кольори, відступи і плавна зміна під мишкою. */
.sidebar .nav-link {
    color: #9898c8 !important;                   /* спокійний сіро-фіолетовий замість синього кольору посилань Bootstrap */
    padding: 0.42rem 1rem;                       /* відступи всередині: зверху/знизу і зліва/справа */
    border-radius: 5px;                          /* трохи заокруглені кути */
    margin: 1px 6px;                             /* проміжок між пунктами і від країв панелі */
    /* §8 Під мишкою нічого не "стрибає": міняємо лише кольори */
    transition: background 0.12s, color 0.12s;   /* фон і колір змінюються плавно, за 0.12 секунди */
    font-size: 0.875rem;                         /* 14px: трохи менше за основний текст */
}

/* Пункт меню під мишкою.
   Де: ті самі посилання в dashboard.html.
   Навіщо: показати, що по пункту можна клацнути. */
.sidebar .nav-link:hover {
    background: var(--sidebar-hover);  /* ледь помітна світла підкладка */
    color: #d8d8f8;                    /* текст мав би світлішати. Але тут немає !important, а в правилі вище він є.
                                          Тому колір тексту під мишкою не змінюється — видно лише підкладку */
}

/* Активний пункт меню — сторінка, на якій ми зараз.
   Клас active додає шаблон: dashboard.html порівнює
   request.resolver_match.url_name з назвою маршруту.
   Навіщо: користувач бачить, де він. Bootstrap фарбує активну
   "пігулку" (nav-pills) у суцільний синій — ми це перекриваємо. */
.sidebar .nav-link.active {
    background: var(--sidebar-active-bg) !important;  /* напівпрозорий фіолетовий замість синього від Bootstrap */
    color: var(--accent) !important;                  /* фіолетовий текст */
    border-left: 3px solid var(--accent);             /* кольорова смужка зліва — позначка "ви тут" */
    padding-left: calc(1rem - 3px);  /* смужка додала 3px ширини; забираємо 3px відступу, щоб текст не зсунувся */
}

/* Лінія-роздільник у панелі.
   Де: два теги <hr> у dashboard.html — після бренду і після блоку "Задачі".
   Навіщо: відділити групи меню тонкою лінією в кольорах панелі. */
.sidebar hr {
    border-color: var(--sidebar-border);  /* колір лінії як у решти ліній панелі */
    margin: 0.4rem 0;                     /* менші відступи зверху і знизу, ніж дає Bootstrap (1rem) */
}

/* ══════════════════════════════════════════════════════════
   4. ОСНОВНИЙ ВМІСТ
   ══════════════════════════════════════════════════════════ */

/* §1 Візуальна ієрархія: заголовок сторінки.
   .page-title — заголовок над списком.
   Де: hello_app/templates/hello_app/note_list.html →
   <h5 class="page-title mb-0"> (назва записника, тегу або "Пошук: ...").
   В інших шаблонах цей клас зараз не використовується.
   Навіщо: заголовок має бути помітнішим за текст карток, але не величезним. */
.page-title {
    font-size: 1.2rem;            /* трохи більше за основний текст (1rem) */
    font-weight: 600;             /* напівжирний */
    line-height: 1.3;             /* щільніше, ніж у тексті (1.6): заголовки короткі */
    color: var(--text-primary);   /* основний колір тексту */
}

/* ══════════════════════════════════════════════════════════
   5. КАРТКИ НОТАТОК
   ──────────────────────────────────────────────────────────
   Усі правила цієї секції працюють лише всередині .note-card.
   Де: hello_app/templates/hello_app/note_list.html →
   <div class="card h-100 note-card ... shadow-sm">.
   Картки на інших сторінках (записники, справи, покупки) мають
   тільки клас card від Bootstrap і цих стилів не отримують.
   ══════════════════════════════════════════════════════════ */

/* .note-card — сама картка нотатки.
   Навіщо: власний фон, рамка і підготовка до руху під мишкою. */
.note-card {
    background: var(--card-bg) !important;               /* фон картки замість фону Bootstrap */
    border: 1px solid var(--card-border) !important;     /* ледь помітна рамка. Вона сильніша за клас border-warning,
                                                            який шаблон додає закріпленій нотатці: жовтої рамки навколо картки не буде */
    border-radius: 10px;                                 /* кути кругліші, ніж у стандартної картки Bootstrap */
    transition: transform 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease; /* рух, рамка і тінь змінюються плавно, за 0.18 с */
}

/* Картка під мишкою.
   Навіщо: картка "піднімається" — видно, що з нею можна працювати. */
.note-card:hover {
    transform: translateY(-2px);                                  /* зсув на 2px угору. transform не штовхає сусідні картки */
    border-color: var(--card-hover-border) !important;            /* рамка стає фіолетовою */
    box-shadow: 0 6px 24px rgba(124,110,250,0.15) !important;     /* м'яка фіолетова тінь знизу; перекриває shadow-sm від Bootstrap */
}

/* §1 Типографіка: заголовок картки.
   Селектор шукає посилання <a> ВСЕРЕДИНІ елемента .card-title.
   Зараз у шаблонах не використовується: у note_list.html навпаки —
   <a> стоїть зовні, а <h6 class="card-title"> лежить усередині нього.
   Тому це правило поки не спрацьовує ні на одному елементі.
   Навіщо задумано: назва нотатки — біла, без підкреслення. */
.note-card .card-title a {
    font-size: 0.95rem;           /* трохи менше за основний текст */
    font-weight: 600;             /* напівжирний */
    letter-spacing: -0.01em;      /* літери трохи щільніше: заголовок виглядає зібранішим */
    color: var(--text-primary);   /* білий замість синього кольору посилань */
    text-decoration: none;        /* без підкреслення */
}

/* Заголовок картки під мишкою.
   Зараз у шаблонах не використовується — з тієї ж причини, що й правило вище.
   Навіщо задумано: назва стає фіолетовою — видно, що це посилання. */
.note-card .card-title a:hover {
    color: var(--accent);
}

/* §1 Контраст: текст прев'ю нотатки.
   Де: note_list.html → <p class="card-text small"> (перші 120 символів нотатки).
   Навіщо: прев'ю тихіше за заголовок, але його все ще можна прочитати. */
.note-card .card-text {
    color: var(--text-secondary) !important;  /* другорядний колір із перевіреним контрастом */
    font-size: 0.85rem;                       /* дрібніше за заголовок картки */
    line-height: 1.55;                        /* трохи щільніше, ніж на сторінці (1.6) */
}

/* Нижня смужка картки: записник, дата, кнопки.
   Де: note_list.html → <div class="card-footer bg-transparent ...">.
   Навіщо: ледь відділити низ картки від тексту. */
.note-card .card-footer {
    background: rgba(255,255,255,0.03) !important;        /* білий, 3% видимості. Це правило сильніше за клас bg-transparent
                                                             із шаблону: у селекторі два класи проти одного */
    border-top: 1px solid var(--card-border) !important;  /* тонка лінія над смужкою */
}

/* ══════════════════════════════════════════════════════════
   6. ПРАВКИ ДЛЯ CRISPY FORMS
   ══════════════════════════════════════════════════════════ */

/* fieldset legend — заголовок секції форми.
   Цих тегів немає в жодному файлі шаблонів. Їх створює crispy-forms.
   У hello_app/forms.py, у NoteForm, Layout містить три Fieldset(...):
   "Основна інформація", "Зміст нотатки", "Теги та параметри".
   Кожен Fieldset стає в HTML таким: <fieldset><legend>Назва</legend>...</fieldset>.
   Де видно: hello_app/templates/hello_app/note_form.html → {% crispy form %}.
   Інші форми проєкту Fieldset не мають.
   Селектор написано за тегами, а не за класом. Тому він спрацює
   на будь-якому <legend> всередині <fieldset> на сайті.
   Навіщо: стандартний legend у Bootstrap великий (близько 1.5rem).
   Ми робимо з нього тихий підпис секції з лінією під ним. */
fieldset legend {
    font-size: 0.9rem;                            /* менше за основний текст — це підпис, а не заголовок */
    font-weight: 600;                             /* напівжирний */
    color: var(--text-secondary);                 /* другорядний колір */
    text-transform: uppercase;                    /* показує текст ВЕЛИКИМИ літерами; у forms.py текст лишається звичайним */
    letter-spacing: 0.03em;                       /* трохи розсуваємо великі літери */
    padding-bottom: 0.4rem;                       /* проміжок між текстом і лінією */
    border-bottom: 1px solid var(--card-border);  /* лінія під підписом на всю ширину секції */
    margin-bottom: 1rem;                          /* відступ від лінії до першого поля */
}

/* ══════════════════════════════════════════════════════════
   7. СМУГА ПРОКРУТКИ (WebKit)
   ──────────────────────────────────────────────────────────
   Селектори ::-webkit-scrollbar розуміють Chrome, Edge і Safari.
   Firefox їх пропускає і показує свою звичайну смугу.
   Де: усі смуги прокрутки на всіх сторінках. Найпомітніша — у колонці
   вмісту в dashboard.html (блок із класом overflow-auto).
   Навіщо: стандартна світла смуга погано виглядає на темній темі.
   ══════════════════════════════════════════════════════════ */
::-webkit-scrollbar { width: 6px; }                       /* сама смуга: тонка, 6px. Це ширина вертикальної смуги */
::-webkit-scrollbar-track { background: transparent; }    /* доріжка, по якій їздить повзунок: прозора */
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.12); border-radius: 3px; } /* повзунок: білий, 12% видимості; радіус 3px = половина ширини, тому краї круглі */
::-webkit-scrollbar-thumb:hover { background: rgba(255,255,255,0.2); }  /* повзунок під мишкою: трохи яскравіший */

/* ══════════════════════════════════════════════════════════
   8. ДРІБНИЦІ
   ══════════════════════════════════════════════════════════ */

/* pre code — код усередині блоку <pre> (багаторядковий приклад коду).
   Зараз у шаблонах не використовується: тегу <pre> немає в жодному шаблоні.
   У hello_app/templates/hello_app/index.html є <code>, але без <pre>,
   тому це правило його не зачіпає.
   Навіщо задумано: трохи зменшити шрифт у блоках коду,
   щоб довгі рядки краще вміщались. */
pre code {
    font-size: 0.82rem;  /* близько 13px */
}
```

**Коміт кроку С14:**

```
git add static hello_app/static
```

```
git commit -m "Стилі: app.css і project.css"
```

### С15 — Тести: `hello_app/tests.py`

Дві групи тестів:

- **через HTTP** (тестовий клієнт відкриває сторінки): гостя перекидає на вхід, crispy-форма малює три `fieldset`, записники у формі — лише свої, нотатка створюється, sidebar є в контексті;
- **без HTTP** (`ServiceTests`, `SelectorTests`): функції з `services.py` і `selectors.py` викликаються напряму, як звичайний Python. Це і є вигода шарів із С7;
- **правило доступу** (`AccessRuleTests`): селектор повертає `None` для чужого, view відповідає 404; список, поділений з двома людьми, відкривається; у `views.py` немає `.objects.` і `get_object_or_404`.

```python title="hello_app/tests.py"
"""Тести проєкту: форми і шаблони (через HTTP) та шари selectors / services (без HTTP).

- LoginRequiredTests … SidebarContextTests — ходять на сторінки тестовим клієнтом.
- ServiceTests і SelectorTests — викликають функції напряму, як звичайний Python:
  ні URL, ні форми, ні шаблону. Це і є вигода шарів (docs/SELECTORS_AND_SERVICES.md).

Повне тестування проєкту (Selenium, покриття) — урок 42.

    python manage.py test
"""
import pathlib

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from . import selectors, services
from .forms import NoteForm
from .models import Note, Notebook, Tag


class NotesTestCase(TestCase):
    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")
        self.client.login(username="olena", password="pass-12345")


class LoginRequiredTests(TestCase):
    def test_anonymous_is_redirected_to_login(self):
        response = self.client.get(reverse("hello_app:note_list"))
        self.assertRedirects(response, "/accounts/login/?next=/notes/", fetch_redirect_response=False)


class CrispyFormTests(NotesTestCase):
    def test_form_page_renders_layout(self):
        html = self.client.get(reverse("hello_app:note_create")).content.decode()
        self.assertIn('id="note-form"', html)
        self.assertEqual(html.count("<fieldset"), 3)
        self.assertIn("Зберегти нотатку", html)

    def test_notebook_choices_are_filtered_by_user(self):
        Notebook.objects.create(user=self.olena, title="Робота")
        Notebook.objects.create(user=self.bob, title="Чуже")
        form = NoteForm(user=self.olena)
        self.assertEqual([nb.title for nb in form.fields["notebook"].queryset], ["Робота"])


class NoteCreateTests(NotesTestCase):
    def test_create_redirects_to_detail(self):
        response = self.client.post(reverse("hello_app:note_create"), {"title": "План", "priority": "2"})
        note = Note.objects.get(title="План")
        self.assertRedirects(response, reverse("hello_app:note_detail", args=[note.pk]))
        self.assertEqual(note.user, self.olena)

    def test_is_pinned_is_saved_on_create(self):
        self.client.post(reverse("hello_app:note_create"), {"title": "Важливе", "priority": "2", "is_pinned": "on"})
        self.assertTrue(Note.objects.get(title="Важливе").is_pinned)


class SidebarContextTests(NotesTestCase):
    def test_sidebar_is_in_every_page(self):
        Notebook.objects.create(user=self.olena, title="Робота")
        response = self.client.get(reverse("hello_app:note_list"))
        self.assertEqual([nb.title for nb in response.context["sidebar_notebooks"]], ["Робота"])


class ServiceTests(TestCase):
    """Бізнес-правила перевіряємо без HTTP: немає self.client, немає URL — лише виклик функції."""

    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")

    def test_create_note_ignores_foreign_tags(self):
        own = Tag.objects.create(user=self.olena, name="робота")
        foreign = Tag.objects.create(user=self.bob, name="чужий")
        note = services.create_note(user=self.olena, title="План", tag_ids=[own.id, foreign.id])
        self.assertEqual([tag.name for tag in note.tags.all()], ["робота"])

    def test_only_one_default_notebook(self):
        first = services.create_notebook(user=self.olena, title="Робота", is_default=True)
        second = services.create_notebook(user=self.olena, title="Дім", is_default=True)
        first.refresh_from_db()
        self.assertFalse(first.is_default)
        self.assertTrue(second.is_default)

    def test_cannot_share_todo_list_with_yourself(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ok, message = services.share_todo_list(todo, "olena")
        self.assertFalse(ok)
        self.assertEqual(message, "Не можна поділитись із собою.")
        self.assertEqual(todo.shared_with.count(), 0)

    def test_share_todo_list_with_unknown_user(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ok, message = services.share_todo_list(todo, "nobody")
        self.assertFalse(ok)
        self.assertEqual(message, "Користувача «nobody» не знайдено.")

    def test_todo_items_are_added_to_the_end(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        first = services.add_todo_item(todo, text="Купити молоко")
        second = services.add_todo_item(todo, text="Полити квіти")
        self.assertEqual([first.order_position, second.order_position], [1, 2])


class SelectorTests(TestCase):
    """Selectors теж тестуються напряму: що повернули і скількома запитами."""

    def setUp(self):
        self.olena = User.objects.create_user("olena", password="pass-12345")
        self.bob = User.objects.create_user("bob", password="pass-12345")

    def test_get_user_notes_returns_only_own_not_archived(self):
        services.create_note(user=self.olena, title="Моя")
        services.create_note(user=self.bob, title="Чужа")
        archived = services.create_note(user=self.olena, title="Стара")
        services.archive_note(archived)
        notes = selectors.get_user_notes(self.olena)
        self.assertEqual([note.title for note in notes], ["Моя"])

    def test_get_user_notes_has_no_n_plus_one(self):
        work = services.create_notebook(user=self.olena, title="Робота")
        tag = Tag.objects.create(user=self.olena, name="python")
        for number in range(5):
            services.create_note(user=self.olena, title=f"Нотатка {number}", notebook=work, tag_ids=[tag.id])
        # 2 запити на будь-яку кількість нотаток: нотатки + записники (JOIN) і всі теги одним запитом
        with self.assertNumQueries(2):
            for note in selectors.get_user_notes(self.olena):
                str(note.notebook)
                list(note.tags.all())

    def test_shared_todo_list_is_visible_to_guest_only(self):
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        ivan = User.objects.create_user("ivan", password="pass-12345")
        services.share_todo_list(todo, "bob")
        self.assertEqual(selectors.get_todo_list_detail(self.bob, todo.pk), todo)
        self.assertIsNone(selectors.get_todo_list_detail(ivan, todo.pk))


class AccessRuleTests(NotesTestCase):
    """Правило «хто бачить об'єкт» живе в selectors, а views лише відповідають 404."""

    def test_list_shared_with_two_users_opens_for_owner(self):
        # раніше: .get() з умовою «власник АБО shared_with» повертав список двічі → 500
        todo = services.create_todo_list(user=self.olena, title="Тиждень")
        User.objects.create_user("ivan", password="pass-12345")
        services.share_todo_list(todo, "bob")
        services.share_todo_list(todo, "ivan")
        self.assertEqual(selectors.get_todo_list_detail(self.olena, todo.pk), todo)
        response = self.client.get(reverse("hello_app:todo_detail", args=[todo.pk]))
        self.assertEqual(response.status_code, 200)

    def test_foreign_note_edit_is_404(self):
        note = services.create_note(user=self.bob, title="Чужа")
        self.assertIsNone(selectors.get_own_note(self.olena, note.pk))
        response = self.client.get(reverse("hello_app:note_edit", args=[note.pk]))
        self.assertEqual(response.status_code, 404)

    def test_guest_can_toggle_item_but_not_delete_it(self):
        todo = services.create_todo_list(user=self.bob, title="Покупки на дачу")
        item = services.add_todo_item(todo, text="Купити цвяхи")
        services.share_todo_list(todo, "olena")
        self.client.post(reverse("hello_app:todo_item_toggle", args=[item.pk]))
        item.refresh_from_db()
        self.assertTrue(item.is_done)
        response = self.client.post(reverse("hello_app:todo_item_delete", args=[item.pk]))
        self.assertEqual(response.status_code, 404)

    def test_bad_filter_in_address_is_ignored(self):
        response = self.client.get(reverse("hello_app:note_list") + "?tag=abc&notebook=999")
        self.assertEqual(response.status_code, 200)

    def test_views_never_query_the_database_directly(self):
        source = (pathlib.Path(__file__).parent / "views.py").read_text(encoding="utf-8")
        self.assertNotIn(".objects.", source)
        self.assertNotIn("get_object_or_404", source)
```

```
python manage.py test
```

Має закінчитись так:

```
Found 19 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...................
----------------------------------------------------------------------
Ran 19 tests in 3.512s

OK
Destroying test database for alias 'default'...
```

**Коміт кроку С15:**

```
git add hello_app/tests.py
```

```
git commit -m "Тести: сторінки, services і selectors"
```

### С16 — Запуск і перевірка

```
python manage.py createsuperuser
```

```
python manage.py runserver
```

1. Відкрий http://127.0.0.1:8000/ → «Увійти» → на сторінці входу «Зареєструватись», створи користувача.
2. Створи записник і тег — вони з'являться в sidebar на **кожній** сторінці (це context processor).
3. Створи нотатку: форма з трьома блоками — це `Layout` з `forms.py`, а в шаблоні лише `{% crispy form %}`.
4. Відправ форму з порожнім заголовком — crispy сам покаже помилку під полем.
5. Створи список справ, додай пункти, відміть виконані; поділись списком з іншим користувачем.
6. Зайди в `/admin/` під суперкористувачем — там усі моделі.

Наостанок перевір, що все закомічено (база `db.sqlite3` і папка `venv/` у списку бути не повинні):

```
git status
```

Подивись історію — 15 комітів, по одному на крок:

```
git log --oneline
```

<!-- FULL-BUILD:END -->

## Структура файлів

```
crispy_notes_project/
│
├── README.md                     ← цей файл
├── requirements.txt              ← Django, django-crispy-forms, crispy-bootstrap5, debug-toolbar
├── manage.py
│
├── docs/                         ← довідники
│   ├── ARCHITECTURE.md              ← рівні проєкту, залежності, «де шукати, якщо…»
│   ├── CRISPY.md                    ← FormHelper, об'єкти Layout, шпаргалка
│   ├── FORMS_BEYOND_NOTES.md        ← форми в інших продуктах
│   ├── SELECTORS_AND_SERVICES.md    ← шари читання і запису
│   ├── TEMPLATES.md                 ← три рівні шаблонів, sidebar, компоненти
│   └── examples/
│       └── checkout_example.py      ← приклад до FORMS_BEYOND_NOTES.md
│
├── hello_project/
│   ├── settings.py               ← CRISPY_TEMPLATE_PACK, context_processors, MESSAGE_TAGS
│   └── urls.py                   ← admin/ + accounts/ (login/logout) + hello_app + debug_toolbar
│
├── hello_app/
│   ├── models.py                 ← UserProfile, Tag, Notebook, Note, Reminder,
│   │                                TodoList, TodoItem, ShoppingList, ShopItem
│   ├── admin.py                  ← реєстрація моделей в адмінці
│   ├── selectors.py              ← читання: get_user_notes, get_user_notebooks, get_user_tags,
│   │                                get_todo_list_detail, get_shopping_list_detail...
│   ├── services.py               ← зміни і правила: create/update/delete, share_…, add_…, toggle_…
│   ├── context_processors.py     ← sidebar_context → notebooks, tags,
│   │                                todo_count, shopping_count (+ OperationalError guard)
│   ├── forms.py                  ← ★ NoteForm, NotebookForm, TagForm,
│   │                                TodoListForm, TodoItemForm (form_tag=False),
│   │                                ShoppingListForm, ShopItemForm (form_tag=False),
│   │                                ReminderForm, ShareForm
│   ├── views.py                  ← note CRUD + todo CRUD + shopping CRUD + reminders + register
│   ├── urls.py
│   ├── tests.py                  ← 19 тестів: сторінки (HTTP) + services і selectors (без HTTP) + правило доступу
│   ├── migrations/
│   │   ├── 0001_initial.py
│   │   └── 0002_shoppinglist_shared_with_todolist_shared_with.py  ← M2M shared_with
│   ├── static/hello_app/css/
│   │   └── app.css                   ← темна тема поверх Bootstrap
│   └── templates/hello_app/
│       ├── index.html                ← головна-вітрина для гостя (extends base.html)
│       ├── note_list.html            ← extends layouts/dashboard.html
│       ├── note_detail.html          ← з ReminderForm (form_action задає view)
│       ├── note_form.html            ← Tier 3: {% crispy form %}  ★
│       ├── note_confirm_delete.html
│       ├── notebook_list.html
│       ├── notebook_form.html        ← {% crispy form %}
│       ├── notebook_confirm_delete.html
│       ├── tag_form.html             ← {% crispy form %}
│       ├── todo_list.html            ← мої + спільні списки справ
│       ├── todo_detail.html          ← inline TodoItemForm (form_tag=False)
│       ├── todo_form.html            ← {% crispy form %}
│       ├── todo_confirm_delete.html
│       ├── shopping_list.html
│       ├── shopping_detail.html      ← inline ShopItemForm (form_tag=False)
│       ├── shopping_form.html        ← {% crispy form %}
│       ├── shopping_confirm_delete.html
│       └── share_form.html           ← ShareForm (додати користувача до shared_with)
│
├── static/css/
│   └── project.css               ← змінні рівня проєкту (зараз не підключений у шаблонах)
│
└── templates/                    ← ГЛОБАЛЬНІ шаблони (DIRS в settings)
    ├── base.html                      ← Рівень 1: HTML5 + Bootstrap CDN + app.css
    ├── layouts/
    │   └── dashboard.html             ← Рівень 2: Sidebar (НОТАТКИ/ЗАДАЧІ/ТЕГИ) + Topbar
    ├── registration/
    │   ├── login.html                 ← вхід: форма руками (Tier 2)
    │   └── register.html              ← реєстрація: {{ form|crispy }}
    └── components/
        ├── pagination.html            ← Bootstrap pagination (заготовка)
        ├── empty_state.html           ← "немає даних" (заготовка)
        └── confirm_modal.html         ← Bootstrap modal для delete (заготовка)
```

> Якщо збирати проєкт з нуля за Частиною 2, `makemigrations` створить **один** файл `0001_initial.py`.
> У готовому проєкті їх два, бо спільний доступ (`shared_with`) додали пізніше — окремою міграцією.

---

## Підсумок: що і де вчити

| Концепція | Де дивитись у коді | Де читати |
|-----------|-------------------|---|
| **Загальна картина** | усі файли разом | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [«Карта проєкту CrispyNotes»](../Карта%20проєкту%20CrispyNotes.html) |
| **Template Inheritance** | `base.html` → `layouts/dashboard.html` → `note_list.html` | [docs/TEMPLATES.md](docs/TEMPLATES.md) |
| **FormHelper + Layout** | `hello_app/forms.py` — `NoteForm.__init__` | [Крок 7](#крок-7--tier-3-crispy), [docs/CRISPY.md](docs/CRISPY.md), [«Як працює Crispy»](../Як%20працює%20Crispy.html) |
| **3 рівні форм** | Крок 5 (Tier 1) · `django_bootstrap_project` (Tier 2) · `/notes/new/` (Tier 3) | [03 · FORMS EVOLUTION](#03--forms-evolution) |
| **form_tag = False** | `forms.py` — `TodoItemForm`, `ShopItemForm` (inline forms) | [Крок 7](#патерн-form_tag--false--вбудовані-форми) |
| **`{{ form\|crispy }}`** | `templates/registration/register.html` | [04 · правило](#де-crispy-vs-де-ручний-html--правило) |
| **Context Processor** | `hello_app/context_processors.py` + `settings.py TEMPLATES` | [docs/TEMPLATES.md](docs/TEMPLATES.md#6-sidebar-і-context-processor) |
| **OperationalError guard** | `context_processors.py` — `try/except` для нових таблиць | [Крок 8](#крок-8--context-processor) |
| **Active nav state** | `dashboard.html` — `request.resolver_match.url_name` | [docs/TEMPLATES.md](docs/TEMPLATES.md#4-рівень-2--layoutsdashboardhtml) |
| **M2M shared_with** | `models.py` `TodoList.shared_with` + міграція 0002 | [С5](#с5--моделі-hello_appmodelspy) |
| **Django Messages** | `dashboard.html` блок `{% if messages %}` + `settings.py MESSAGE_TAGS` | [docs/TEMPLATES.md](docs/TEMPLATES.md#7-повідомлення-django--алерти-bootstrap) |
| **Components** | `templates/components/` (заготовки для `{% include %}`) | [Крок 9](#крок-9--components) |
| **Services/Selectors** | `services.py` / `selectors.py`, тести `ServiceTests`, `SelectorTests` | [docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md), [«Селектори і сервіси»](../Селектори%20і%20сервіси.html); детально — урок 45 і [крок 3 книги](https://nikoriakviktor.github.io/notes_chat_app/tutorials/03_crud_and_architecture/) |
| **Стилі** | `hello_app/static/hello_app/css/app.css` | [Стилі проєкту](#стилі-проєкту) |
| **Форми в інших продуктах** | — | [docs/FORMS_BEYOND_NOTES.md](docs/FORMS_BEYOND_NOTES.md) |

---

## Документація

**У цьому проєкті**

| Файл | Опис |
|------|------|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Велика картина: рівні, залежності, «де шукати, якщо…» |
| [docs/CRISPY.md](docs/CRISPY.md) | Crispy: FormHelper, об'єкти Layout зі справжнім HTML, шпаргалка |
| [docs/FORMS_BEYOND_NOTES.md](docs/FORMS_BEYOND_NOTES.md) | Форми поза нотатками: інші продукти, види форм |
| [docs/SELECTORS_AND_SERVICES.md](docs/SELECTORS_AND_SERVICES.md) | Шари читання і запису, тести без HTTP, вправи |
| [docs/TEMPLATES.md](docs/TEMPLATES.md) | Три рівні шаблонів, dashboard, context processor, компоненти |

**Презентації уроку** (папка `lesson_35_django_forms/`, відкриваються в браузері)

| Файл | Опис |
|------|------|
| [`../Карта проєкту CrispyNotes.html`](../Карта%20проєкту%20CrispyNotes.html) | Увесь проєкт на одному малюнку, запит іде по блоках |
| [`../Як працюють форми.html`](../Як%20працюють%20форми.html) · [`../Django Form Data Flow.html`](../Django%20Form%20Data%20Flow.html) | Шлях даних форми |
| [`../Як працює Crispy.html`](../Як%20працює%20Crispy.html) | Від HTML руками до `{% crispy form %}` |
| [`../Селектори і сервіси.html`](../Селектори%20і%20сервіси.html) | Шари за формою |
| [`../Як працює Bootstrap.html`](../Як%20працює%20Bootstrap.html) | Сітка і класи, на які спирається crispy |

**Django-книга**

| Розділ | Опис |
|------|------|
| [Основи дизайну](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/design_foundations_full/) | UX, CRAP, Bootstrap, ієрархія шаблонів, Crispy — теорія |
| [Crispy Forms](https://nikoriakviktor.github.io/notes_chat_app/04_forms_and_validation/crispy_forms_full/) | Повний довідник: FormHelper, Layout, Bootstrap компоненти, Dynamic API |
| [Просунуті шаблони](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/advanced_templates_full/) | FormHelper + Layout — деталі; SaaS Dashboard Architecture |
| [Services і selectors](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/services_selectors_full/) | Шари читання і запису |

**Попередній урок**

| Файл | Опис |
|------|------|
| [`hello_project/README.md`](../../lesson_34_django_intro/hello_project/README.md) уроку 34 | проєкт, модель, міграції, ORM — фундамент цього проєкту |
