# Архітектура CrispyNotes — загальна картина

Один рисунок усього проєкту, потім чотири рівні деталей. Усі назви файлів, функцій, маршрутів і полів — справжні, з цього проєкту. Там, де проєкт відступає від власних правил, це сказано прямо.

## Вся картина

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

Легенда: суцільна стрілка — щось їде (запит, дані, відповідь); двобічна — виклик і повернення; пунктир — будова (наслідування шаблонів, `ModelForm`, окреме довантаження CSS).

Як читати: ліворуч вхід запиту, у центрі `views.py`, праворуч шари, до яких view звертається, внизу шаблони, якими відповідь повертається в браузер. **Кожна сторінка проєкту — той самий маршрут тими самими шарами.**

---

## Рівень 0 · Що продукт робить для людини

CrispyNotes — особистий записник у браузері: нотатки, списки справ і списки покупок. Кожен бачить тільки своє — і ті списки, якими з ним поділились.

Що справді є в коді:

- нотатки з пріоритетом 1–4, закріпленням, пошуком, фільтром за записником і тегом;
- записники (папки для нотаток) і теги, обидва з кольором;
- нагадування до нотатки (дата, текст, повторення) — зберігаються і показуються, але надсилати їх ще нікому;
- списки справ із пунктами і термінами;
- списки покупок із кількістю, одиницею, ціною та орієнтовною сумою;
- «Поділитись» списком справ чи покупок з іншим користувачем за його іменем;
- реєстрація (`/register/`), вхід і вихід (`/accounts/login/`, `/accounts/logout/`).

## Рівень 1 · Система

```mermaid
flowchart LR
    BR["Browser"]
    DJ["Django (runserver)<br>hello_project + hello_app"]
    DB[("SQLite<br>db.sqlite3")]
    CDN["CDN jsdelivr<br>Bootstrap CSS, JS, іконки"]
    STAT["/static/<br>hello_app/css/app.css"]

    BR -->|"запит: метод, адреса, cookie, дані форми"| DJ
    DJ -->|"відповідь: 200 HTML або 302, Set-Cookie"| BR
    DJ <-->|"SQL / рядки"| DB
    BR <-->|"bootstrap.min.css"| CDN
    BR <-->|"GET /static/.../app.css"| STAT
    DJ -.->|"віддає сам (DEBUG)"| STAT
```

| Стрілка | Що нею їде |
|---|---|
| Browser → Django | Текст запиту: метод (`GET`, `POST`), адреса, cookie `sessionid` і `csrftoken`, для POST — поля форми. Усі значення — рядки. |
| Django → Browser | `200` і HTML, або `302` і заголовок `Location`. Після входу — `Set-Cookie: sessionid=...`. |
| Cookie сесії | Django зберігає сесію в базі (таблиця `django_session`), браузер тримає лише ключ `sessionid`. За ним Middleware виставляє `request.user`. |
| CSRF-токен | Приховане поле `csrfmiddlewaretoken` у кожній POST-формі. `{% crispy form %}` додає його сам; там, де тег `<form>` написано в шаблоні вручну, стоїть `{% csrf_token %}`. Немає токена — `403`. |
| Django ⇄ SQLite | Код пише `Note.objects.filter(...)`, Django перекладає в SQL і повертає об'єкти. |
| Статика | Bootstrap браузер бере з CDN (потрібен інтернет). `app.css` підключено через `{% static 'hello_app/css/app.css' %}` у `templates/base.html`. |

## Рівень 2 · Шари всередині Django

```mermaid
flowchart TB
    HTTP["Вхід: Middleware + urls.py"]
    VIEWS["views.py — HTTP-шар"]
    FORMS["forms.py + crispy — перевірка і вигляд"]
    SVC["services.py — запис і правила"]
    SEL["selectors.py — читання"]
    MODELS["models.py + SQLite — дані"]
    TPL["Шаблони + context processor — показ"]
    STATIC["Статика — зовнішній вигляд"]

    HTTP --> VIEWS
    VIEWS --> FORMS
    VIEWS --> SVC
    VIEWS --> SEL
    FORMS --> MODELS
    SVC --> MODELS
    SEL --> MODELS
    VIEWS --> TPL
    TPL --> STATIC
```

| Шар | Відповідає за | Не робить | Файли | Де докладно |
|---|---|---|---|---|
| Вхід: Middleware + `urls.py` | Впізнати користувача за cookie, перевірити CSRF-токен, знайти view за адресою. Вхід і вихід — готові view Django (`accounts/`). | Не читає і не змінює дані застосунку. | `hello_project/settings.py` (`MIDDLEWARE`, `LOGIN_URL`), `hello_project/urls.py`, `hello_app/urls.py` (32 маршрути) | [Як працюють форми](../../Як%20працюють%20форми.html) |
| `views.py` — HTTP-шар | Прочитати `request`, викликати форму, selector або service, обрати шаблон чи redirect, залишити повідомлення. | Не пише запити до бази і не тримає бізнес-правил: жодного `Model.objects`, жодного `get_object_or_404`. Один об'єкт бере через селектор; `None` → 404 через `found()`. | `hello_app/views.py` (32 view-функції + помічник `found`) | [Селектори і сервіси](../../Селектори%20і%20сервіси.html), [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md) |
| `forms.py` + crispy | Описати поля, перевірити дані (`is_valid()` → `cleaned_data`), задати вигляд через `FormHelper` і `Layout`. | Не зберігає в базу. Не бачить `request` — користувача отримує аргументом `user=`. | `hello_app/forms.py` (9 форм), `CRISPY_TEMPLATE_PACK` у `settings.py` | [Як працюють форми](../../Як%20працюють%20форми.html), [Django Form Data Flow](../../Django%20Form%20Data%20Flow.html), [Як працює Crispy](../../Як%20працює%20Crispy.html), [CRISPY.md](CRISPY.md) |
| `services.py` — запис | Усе, що змінює базу. Бізнес-правила: теги тільки свої, записник за замовчуванням один, ділитися із собою не можна. `transaction.atomic()`. | Не знає про HTTP: не приймає `request` і форму, не робить redirect, не пише messages. | `hello_app/services.py` (28 функцій) | [Селектори і сервіси](../../Селектори%20і%20сервіси.html), [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md) |
| `selectors.py` — читання | Зібрати QuerySet, відфільтрувати за власником, додати лічильники (`annotate`), уникнути зайвих запитів. | Нічого не змінює. Не приймає `request`, не повертає `HttpResponse`. Один об'єкт: немає або чужий → `None`. | `hello_app/selectors.py` (23 функції) | ті самі |
| `models.py` + SQLite — дані | Таблиці, зв'язки, обмеження. | Не знає про запити, форми й шаблони. Методів, крім `__str__`, немає. | `hello_app/models.py` (9 моделей), `hello_app/migrations/`, `db.sqlite3` | Рівень 3 нижче |
| Шаблони + context processor | Перетворити context на HTML. Три рівні: `base.html` → `layouts/dashboard.html` → сторінка. `sidebar_context` додає дані бічної панелі. | Не рахує і не вирішує. Не ходить у базу сам: навіть лічильники `sidebar_context` бере в `selectors.get_sidebar_counts`. | `templates/`, `hello_app/templates/hello_app/` (18 сторінок), `hello_app/context_processors.py` | [TEMPLATES.md](TEMPLATES.md), [Як працює Crispy](../../Як%20працює%20Crispy.html) |
| Статика | Кольори, відступи, темна тема. | Не містить логіки. | `hello_app/static/hello_app/css/app.css`, `static/css/project.css` (не підключений) | [Як працює Bootstrap](../../Як%20працює%20Bootstrap.html) |

## Рівень 3 · Домен

```mermaid
erDiagram
    User ||--o| UserProfile : "user 1:1 CASCADE"
    User ||--o{ Notebook : "user CASCADE"
    User ||--o{ Note : "user CASCADE"
    User ||--o{ Tag : "user CASCADE"
    User ||--o{ TodoList : "user CASCADE"
    User ||--o{ ShoppingList : "user CASCADE"
    User }o--o{ TodoList : "shared_with M2M"
    User }o--o{ ShoppingList : "shared_with M2M"
    Notebook |o--o{ Note : "notebook SET_NULL"
    Note }o--o{ Tag : "tags M2M"
    Note ||--o{ Reminder : "note CASCADE"
    TodoList ||--o{ TodoItem : "todo_list CASCADE"
    ShoppingList ||--o{ ShopItem : "shopping_list CASCADE"

    Notebook {
        string title
        string description
        string color
        bool is_default
        datetime created_at
    }
    Note {
        string title
        string content
        int priority
        bool is_pinned
        bool is_archived
        datetime created_at
        datetime updated_at
    }
    Tag {
        string name
        string color
    }
    Reminder {
        datetime remind_at
        string message
        bool is_sent
        string repeat_pattern
    }
    TodoList {
        string title
        string description
        bool is_completed
        datetime created_at
    }
    TodoItem {
        string text
        bool is_done
        int order_position
        date due_date
    }
    ShoppingList {
        string title
        string store_name
        datetime created_at
    }
    ShopItem {
        string name
        decimal quantity
        string unit
        bool is_purchased
        decimal estimated_price
    }
    UserProfile {
        string display_name
        string avatar_url
        string timezone
        string bio
    }
```

`User` — готова модель Django (`django.contrib.auth`). Видалили користувача — зникає все його (`CASCADE`). Видалили записник — нотатки лишаються без записника (`SET_NULL`).

### Картка: Note — нотатка

| | |
|---|---|
| **Що це за річ** | Один запис людини: заголовок і текст. |
| **Що знає** | `title` (до 200), `content`, `priority` 1–4, `is_pinned`, `is_archived`, `created_at`, `updated_at`; власника `user`, записник `notebook` (може бути порожнім), теги `tags`. |
| **Що вміє** | Сама — лише `__str__`. Дії над нею — у `services.py`: `create_note`, `update_note`, `delete_note`. Ще є `toggle_pin_note` і `archive_note`, але view їх не викликають. |
| **Правила** | Завжди має власника. `priority` лише 1–4 (валідатори і `CheckConstraint cnote_priority_valid_range`). Теги — тільки свої (`create_note`). Порядок: закріплені → вищий пріоритет → новіші. |
| **Чого не робить** | Не знає про запит, шаблон і повідомлення. Не вирішує, хто її бачить, — це `selectors.get_user_notes` і view. |

### Картка: Notebook — записник

| | |
|---|---|
| **Що це за річ** | Папка для нотаток однієї людини. |
| **Що знає** | `title` (до 100), `description`, `color` (типово `#4A90E2`), `is_default`, `created_at`, власника `user`. |
| **Що вміє** | Сама — `__str__` (додає `[Default]`). Дії — у `services.py`: `create_notebook`, `update_notebook`, `delete_notebook`. |
| **Правила** | Записник за замовчуванням у людини один — попередній знімається в тій самій транзакції. Видалили записник — нотатки лишаються (`SET_NULL`). |
| **Чого не робить** | Не рахує свої нотатки: `note_count` додає `selectors.get_user_notebooks` через `annotate`. |

### Картка: TodoList — список справ

| | |
|---|---|
| **Що це за річ** | Список із пунктами (`TodoItem`), яким можна поділитись. |
| **Що знає** | `title` (до 200), `description`, `is_completed`, `created_at`, власника `user` і тих, кому відкрито, — `shared_with`. |
| **Що вміє** | Сама — `__str__`. Дії — у `services.py`: `create_todo_list`, `update_todo_list`, `delete_todo_list`, `share_todo_list`, `unshare_todo_list`, `add_todo_item`, `toggle_todo_item`, `delete_todo_item`. |
| **Правила** | Ділитися із собою не можна; користувач має існувати. Гість бачить список, додає й відмічає пункти. Редагувати, видаляти і ділитися може тільки власник. |
| **Чого не робить** | Не знає, скільки пунктів виконано: `total_items` і `done_items` рахує selector. `complete_todo_list` написано, але не підключено. |

---

## Чотири подорожі

Усі чотири — той самий маршрут; різниться лише те, до якого шару звертається view.

### А. Вхід і список нотаток `/notes/`

1. Анонім відкриває `GET /notes/`. Cookie сесії немає — `request.user` анонімний.
2. `hello_app/urls.py`: `path('notes/', views.note_list, name='note_list')`.
3. `@login_required` не запускає `note_list` і відповідає `302` на `LOGIN_URL`: `/accounts/login/?next=/notes/`.
4. `hello_project/urls.py`: `path("accounts/", include("django.contrib.auth.urls"))` → готова `LoginView` Django (ім'я маршруту `login`) рендерить `templates/registration/login.html`. Поля там написані вручну, є `{% csrf_token %}` і приховане `next`.
5. `POST /accounts/login/`: Middleware звіряє CSRF-токен, Django перевіряє пароль, створює сесію і відповідає `302 → /notes/` з cookie `sessionid`.
6. `GET /notes/` з cookie: Middleware знаходить користувача, `note_list` читає фільтри `q`, `tag`, `notebook` з `request.GET` і перетворює `tag`/`notebook` на об'єкти через `selectors.get_own_tag` / `get_own_notebook` (чужий чи зіпсований id → `None`, фільтр не діє).
7. `selectors.get_user_notes(request.user, search=..., tag=..., notebook=...)` → `Note.objects.filter(user=user, is_archived=False).select_related('notebook').prefetch_related('tags')`. Так само `get_user_notebooks` і `get_user_tags`.
8. `render(request, 'hello_app/note_list.html', {...})`.
9. Під час рендеру Django викликає `sidebar_context(request)` — у context з'являються `sidebar_notebooks`, `sidebar_tags`, `sidebar_todo_count`, `sidebar_shopping_count`.
10. `note_list.html` розширює `layouts/dashboard.html`, той — `base.html`. Браузер отримує `200 HTML` і довантажує Bootstrap із CDN та `app.css`.

### Б. Нова нотатка з тегами

1. `POST /notes/new/` → маршрут `note_create` → view `note_create`.
2. `form = NoteForm(request.POST, user=request.user)` — у списках лише записники й теги цього користувача.
3. `form.is_valid()` → `True`; view бере `form.cleaned_data` і збирає `tag_ids`.
4. `services.create_note(user=request.user, title=..., content=..., priority=..., notebook=..., is_pinned=..., tag_ids=tag_ids)`.
5. Сервіс у `transaction.atomic()` робить `Note.objects.create(...)` і `note.tags.set(valid_tags)`, де `valid_tags` — лише теги цього користувача.
6. View: `messages.success(request, ...)` і `redirect('hello_app:note_detail', pk=note.pk)` — це PRG.
7. Другий запит `GET /notes/<pk>/` → `note_detail` → `selectors.get_note_detail(request.user, pk)` → `hello_app/note_detail.html`.
8. `layouts/dashboard.html` показує повідомлення як alert (`{% for message in messages %}`).

### В. Форма з помилкою

1. `POST /notes/new/` з порожнім або задовгим (понад 200 символів) заголовком. Порожнє поле зупинить ще браузер (`required`), але сервер перевіряє завжди.
2. Той самий вхід: Middleware → `urls.py` → `note_create`.
3. `NoteForm(request.POST, user=request.user).is_valid()` → `False`, помилки лежать у `form.errors`.
4. Гілка `if form.is_valid():` пропущена: `services.create_note` не викликано, у базу нічого не записано.
5. View рендерить той самий `hello_app/note_form.html` з тією самою формою — без redirect.
6. `{% crispy form %}` малює поля знову: введене збережено, під полем — текст помилки.

### Г. Поділитись списком справ

1. Власниця надсилає `POST /todo/<pk>/share/` з `username` → маршрут `todo_share` → view `todo_list_share`.
2. View бере список: `found(selectors.get_own_todo_list(request.user, pk))` — лише власник; гість чи чужий отримує 404.
3. `ShareForm(request.POST).is_valid()` — перевіряє тільки формат імені.
4. `ok, msg = services.share_todo_list(todo, username)`. Сервіс: `User.objects.get(username=username)`; немає такого — `(False, 'Користувача «...» не знайдено.')`; це сам власник — `(False, 'Не можна поділитись із собою.')`; інакше `todo_list.shared_with.add(user)` і `(True, '')`.
5. View: якщо `ok` — `messages.success(...)`, інакше `error = msg`. Далі одразу `render(request, 'hello_app/share_form.html', {...})` — redirect-у після POST тут немає.
6. Другий користувач відкриває `GET /todo/` → маршрут `todo_list` → view `todo_list_list`.
7. `selectors.get_shared_todo_lists(request.user)` → `TodoList.objects.filter(shared_with=user)`; разом із власними списками (`get_user_todo_lists`) це йде в `hello_app/todo_list.html`.
8. Гість може відкрити список (`get_todo_list_detail`: `Q(user=user) | Q(shared_with=user)` + `.distinct()`), додати і відмітити пункт (`get_accessible_todo_item`). Редагувати чи видалити список або пункт — ні (`get_own_todo_list`, `get_own_todo_item` → `None` → 404).

---

## Файл → роль

| Файл | Що це | Шар | Коли відкриваєш |
|---|---|---|---|
| `manage.py` | Команди Django | запуск | `runserver`, `migrate`, `makemigrations`, `test` |
| `requirements.txt` | Django, django-crispy-forms, crispy-bootstrap5, django-debug-toolbar | запуск | Ставиш проєкт |
| `README.md` | Покрокова побудова проєкту | — | Збираєш проєкт своїми руками |
| `hello_project/settings.py` | Застосунки, `MIDDLEWARE`, шаблони, база, crispy, статика, адреси входу | налаштування | Додаєш застосунок чи context processor, міняєш `LOGIN_URL`, `MESSAGE_TAGS` |
| `hello_project/urls.py` | `admin/`, `accounts/`, решта → `hello_app.urls` | вхід | Підключаєш застосунок або готові маршрути |
| `hello_project/wsgi.py`, `asgi.py` | Точка входу для сервера | запуск | На уроках — ніколи |
| `hello_app/urls.py` | 32 маршрути з іменами, `app_name = "hello_app"` | вхід | Додаєш сторінку, міняєш адресу |
| `hello_app/views.py` | 32 view-функції і помічник `found()` (`None` → 404) | views | Міняєш, що відбувається на сторінці |
| `hello_app/forms.py` | `NoteForm`, `NotebookForm`, `TagForm`, `TodoListForm`, `TodoItemForm`, `ShoppingListForm`, `ShopItemForm`, `ReminderForm`, `ShareForm` | forms | Міняєш поля, підписи, перевірку, розкладку |
| `hello_app/selectors.py` | 23 функції читання; правило «хто бачить об'єкт» | selectors | Міняєш, що і в якому порядку показується, хто що бачить |
| `hello_app/services.py` | 28 функцій запису і бізнес-правила | services | Міняєш, як щось створюється чи видаляється; додаєш правило |
| `hello_app/models.py` | `UserProfile`, `Tag`, `Notebook`, `Note`, `Reminder`, `TodoList`, `TodoItem`, `ShoppingList`, `ShopItem` | дані | Додаєш поле, зв'язок, обмеження |
| `hello_app/migrations/` | `0001_initial.py`, `0002_shoppinglist_shared_with_todolist_shared_with.py` | дані | Руками не редагуєш |
| `hello_app/context_processors.py` | `sidebar_context` — дані бічної панелі | шаблони | Міняєш, що видно в sidebar |
| `hello_app/admin.py` | Реєструє 8 моделей (без `UserProfile`) | дані | Хочеш бачити модель у `/admin/` |
| `hello_app/apps.py` | Назва застосунку | запуск | Майже ніколи |
| `hello_app/tests.py` | 19 тестів: сторінки, форми, сервіси, селектори, правило доступу | — | `python manage.py test` |
| `templates/base.html` | Рівень 1: head, Bootstrap із CDN, `app.css`, блоки | шаблони | Підключаєш CSS чи JS для всього сайту |
| `templates/layouts/dashboard.html` | Рівень 2: sidebar, topbar, пошук, повідомлення | шаблони | Міняєш меню, верхню панель, alert |
| `templates/registration/login.html` | Сторінка входу для `LoginView`; поля вручну | шаблони | Міняєш вигляд входу |
| `templates/registration/register.html` | Реєстрація: `{{ form\|crispy }}` для `UserCreationForm` | шаблони | Міняєш вигляд реєстрації |
| `templates/components/confirm_modal.html`, `empty_state.html`, `pagination.html` | Готові шматки для `{% include %}` — не підключені | шаблони | Коли захочеш їх застосувати |
| `hello_app/templates/hello_app/index.html` | Перша сторінка для аноніма | шаблони | Міняєш лендинг |
| `.../note_list.html`, `note_detail.html`, `note_form.html`, `note_confirm_delete.html` | Нотатки: список, сторінка, форма, підтвердження | шаблони | Працюєш із нотатками |
| `.../notebook_list.html`, `notebook_form.html`, `notebook_confirm_delete.html` | Записники | шаблони | Працюєш із записниками |
| `.../tag_form.html` | Новий тег | шаблони | Міняєш сторінку тегу |
| `.../todo_list.html`, `todo_detail.html`, `todo_form.html`, `todo_confirm_delete.html` | Списки справ: власні і спільні, пункти | шаблони | Працюєш зі списками справ |
| `.../shopping_list.html`, `shopping_detail.html`, `shopping_form.html`, `shopping_confirm_delete.html` | Списки покупок | шаблони | Працюєш зі списками покупок |
| `.../share_form.html` | Поділитись списком (одна сторінка для справ і покупок) | шаблони | Міняєш сторінку доступу |
| `hello_app/static/hello_app/css/app.css` | Власні стилі: темна палітра, sidebar, картки, форми | статика | Міняєш кольори й відступи |
| `static/css/project.css` | Дві CSS-змінні; жоден шаблон не підключає | статика | Поки що ніколи |

## Де шукати, якщо хочеш…

| Хочу… | Файл і місце | Що ще знати |
|---|---|---|
| додати або змінити поле нотатки | `hello_app/models.py` → `class Note` | Потім `makemigrations` і `migrate`. Далі провести поле шарами: `forms.py` (`Meta.fields`, `Layout`), `services.py` (`create_note`, `update_note`), виклик у `views.py`, шаблон. |
| змінити вигляд форми | `hello_app/forms.py` → `self.helper.layout` | `Layout`, `Fieldset`, `Row`, `Column`, `Field`. У шаблоні лишається `{% crispy form %}`. |
| змінити підпис або підказку поля | `hello_app/forms.py` → `class Meta`: `labels`, `help_texts` | Текст власної перевірки — у `clean_...`, наприклад `TagForm.clean_name`. |
| змінити, хто бачить нотатку | `hello_app/selectors.py` → `get_user_notes`, `get_note_detail` | Редагування і видалення: `selectors.get_own_note`; view лише робить `found(...)`. Вхід — `@login_required`. |
| змінити, хто бачить спільний список | `hello_app/selectors.py` → `get_todo_list_detail`, `get_shared_todo_lists` | Хто може відмічати пункти — `selectors.get_accessible_todo_item`, хто видаляти — `get_own_todo_item`. |
| змінити правило «кому можна ділитися» | `hello_app/services.py` → `share_todo_list`, `share_shopping_list` | Там же тексти відмови. |
| змінити лічильники в sidebar | `hello_app/context_processors.py` → `sidebar_context` | `note_count` — у `selectors.get_user_notebooks` і `get_user_tags`. Показ — `templates/layouts/dashboard.html`. |
| змінити адресу сторінки | `hello_app/urls.py` → `path(..., name=...)` | Посилання `{% url %}` і `redirect` працюють через `name` — їх чіпати не треба. |
| змінити, куди веде вхід і вихід | `hello_project/settings.py` → `LOGIN_URL`, `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL` | Сторінка входу — `templates/registration/login.html`. |
| змінити текст повідомлення | `hello_app/views.py` → `messages.success(...)` у потрібній view | Колір alert — `MESSAGE_TAGS` у `settings.py`. |
| змінити кольори | `hello_app/static/hello_app/css/app.css` → `:root` | Темну тему вмикає `data-bs-theme="dark"` у `templates/base.html`. |
| змінити меню або верхню панель | `templates/layouts/dashboard.html` | Зміниться на всіх 17 сторінках, що його розширюють. |
| змінити порядок нотаток | `hello_app/selectors.py` → `get_user_notes` → `order_by` | Типовий порядок — `Note.Meta.ordering`. |
| змінити бізнес-правило | `hello_app/services.py` | «Записник за замовчуванням один» — `create_notebook`, `update_notebook`. «Теги тільки свої» — `create_note`, `update_note`. |

---

## Правило залежностей

Стрілка = рядок `import`. Верхній шар знає про нижній, нижній про верхній — ніколи.

```mermaid
flowchart LR
    PU["hello_project/urls.py"] --> AU["hello_app/urls.py"]
    AU --> V["views.py"]
    V --> F["forms.py"]
    V --> SV["services.py"]
    V --> SE["selectors.py"]
    F --> M["models.py"]
    SV --> M
    SE --> M
    CP["context_processors.py"] --> SE
    V -.->|"через шар"| M
    CP -.->|"через шар"| M
```

Справжні рядки `import`:

```python
# hello_project/urls.py
path("", include("hello_app.urls", namespace="hello_app"))
# hello_app/urls.py
from . import views
# hello_app/views.py — моделей не імпортує
from .forms import (
    NoteForm, NotebookForm, TagForm,
    TodoListForm, TodoItemForm, ShoppingListForm, ShopItemForm,
    ReminderForm, ShareForm,
)
from . import selectors, services
# hello_app/forms.py
from .models import Note, Notebook, Tag, TodoList, ShoppingList, Reminder
# hello_app/selectors.py
from .models import Note, Notebook, Tag, TodoList, TodoItem, ShoppingList, ShopItem, Reminder
# hello_app/services.py
from .models import Note, Notebook, Tag, TodoList, TodoItem, ShoppingList, ShopItem, Reminder
# hello_app/context_processors.py
from .selectors import get_user_notebooks, get_user_tags, get_sidebar_counts
# hello_app/models.py — жодного імпорту з проєкту
```

### Так було → так стало

Раніше views ходили в базу самі: 16 view брали об'єкт через `get_object_or_404(Модель, ..., user=request.user)`,
`note_list` робив `Tag.objects.get(...)` і `Notebook.objects.get(...)`, `sidebar_context` рахував лічильники запитами
до моделей, а `notebook_create` сама зберігала `description`. Це виправлено: тепер **view у базу не ходить** —
селектор повертає `None`, view відповідає 404 через `found()`. Пояснення з прикладом «до / після» і чому в
`get_todo_list_detail` стоїть `.distinct()` — [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md#8-так-було--так-стало-views-не-ходять-у-базу).
Стереже це тест `AccessRuleTests.test_views_never_query_the_database_directly`.

### Що ще лишилось

Це чесний стан навчального проєкту; кожен рядок — готова вправа.

- `views.notebook_delete` — `notebook.notes.count()`; `todo_list_share` і `shopping_list_share` — `.shared_with.all()`: читання через зв'язок уже отриманого об'єкта.
- `forms.NoteForm.__init__` — `Notebook.objects.filter(user=user)` і `Tag.objects.filter(user=user)` для списків вибору.
- `views.register` — `form.save()` для `UserCreationForm`: користувача створює форма, сервісу немає.
- `views.shopping_list_detail` — `total_price` рахується у view.
- `views.todo_list_share`, `views.shopping_list_share` — після вдалого POST немає redirect.

**Написано, але не підключено**

- `services.toggle_pin_note`, `services.complete_todo_list` — ніхто не викликає; `services.archive_note` — лише `tests.py`.
- `selectors.get_pinned_notes`, `selectors.get_pending_reminders` — ніхто не викликає.
- `templates/components/` — три файли, жодного `{% include %}`.
- `static/css/project.css` — жоден шаблон не підключає.
- Модель `UserProfile` — ніде не використана, в `admin.py` не зареєстрована.

---

## Куди далі

Презентації (у папці уроку, відкриваються в браузері):

1. [Карта проєкту CrispyNotes](../../Карта%20проєкту%20CrispyNotes.html) — ця сама картина, інтерактивно.
2. [Як працюють форми](../../Як%20працюють%20форми.html) — GET, POST, перевірка, PRG. Велика схема — [Django Form Data Flow](../../Django%20Form%20Data%20Flow.html).
3. [Як працює Crispy](../../Як%20працює%20Crispy.html) — `FormHelper`, `Layout`, `{% crispy form %}`. Про класи CSS — [Як працює Bootstrap](../../Як%20працює%20Bootstrap.html).
4. [Селектори і сервіси](../../Селектори%20і%20сервіси.html) — хто що робить у шарах.
5. [README.md](../README.md) — покрокова побудова проєкту.

Документи поруч: [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md), [CRISPY.md](CRISPY.md), [TEMPLATES.md](TEMPLATES.md).
