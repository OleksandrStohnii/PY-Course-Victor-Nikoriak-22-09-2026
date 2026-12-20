# hello_project — урок 34. Мій перший Django-проєкт

Покрокова інструкція для абсолютних початківців: від порожньої папки до сайту з нотатками й адмін-панеллю.

- Урок курсу: [урок 34 «Django intro: MVT, ORM, admin»](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_34/)
- Django-книга викладача: маршрут [**Zero to Hero**](https://nikoriakviktor.github.io/notes_chat_app/tutorials/) — цей проєкт = кроки [1 «Hello Django»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/) і [2 «Перша модель»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/). Далі той самий застосунок росте до повного [Notes Chat App](https://github.com/NikoriakViktor/notes_chat_app).
- Загальна картина Django (презентація): [`../Як працює Django.html`](../Як%20працює%20Django.html) — відкрий у браузері, гортай стрілками ← →.

> **Сумісність Python і Django:**
>
> | Python | Django |
> |--------|--------|
> | 3.10 – 3.13 | 5.1.x або 5.2.x |
> | **3.14** | **тільки 5.2+** (5.1 не підтримує Python 3.14) |
>
> Перевір версію: `python --version`.
> `requirements.txt` вже налаштований правильно (`Django>=5.2,<6`).

---

## Зміст

- [Велика картина: навіщо ми це будуємо](#велика-картина-навіщо-ми-це-будуємо) (що будуємо, які проблеми розв'яжемо, як)
- [Швидкий старт: запустити готовий проєкт](#швидкий-старт-запустити-готовий-проєкт)
- [Що відкрити після запуску](#що-відкрити-після-запуску)
- [Кінцева структура проєкту](#кінцева-структура-проєкту) (карта коду: файл → роль)
- [Книга: де почитати глибше](#книга-де-почитати-глибше)
- [Частина 1. Покроково з нуля: Hello, Django!](#частина-1-покроково-з-нуля-hello-django) (кроки 1–14)
- [Адмін-панель Django — повне пояснення](#адмін-панель-django--повне-пояснення)
- [Частина 2. Перша модель Note](#частина-2-перша-модель-note) (кроки Б1–Б5, ORM у shell)
- [Частина 3. Нотатки на сторінці сайту](#частина-3-нотатки-на-сторінці-сайту) (кроки В1–В5, шлях запиту, MVT)
- [Частина 4. Практика уроку: is_pinned і priority](#частина-4-практика-уроку-is_pinned-і-priority)
- [Частина 5. Зв'язки між моделями — карта даних проєкту](#частина-5-звязки-між-моделями--карта-даних-проєкту) (`ForeignKey`, `ManyToManyField`, `OneToOneField`, самостійно — записники)
- [Бонус. Django Debug Toolbar](#бонус-django-debug-toolbar)
- [Часті помилки початківців](#часті-помилки-початківців)
- [Що далі](#що-далі)

---

## Велика картина: навіщо ми це будуємо

### Що ми будуємо

Увесь Django-модуль ми будуємо **один** застосунок — нотатки. Він росте з уроку в урок, і кожен урок додає йому нову можливість:

| Урок | Що з'являється в проєкті | Чого вчимось |
|---|---|---|
| **34** (цей) | модель `Note`, сторінка `/notes/`, адмінка; самостійно — записники | проєкт і застосунок, MVT, URL, view, шаблон, модель, міграції, ORM, зв'язки |
| 35 | форми, CRUD, dashboard, вхід, записники, теги, нагадування, списки справ і покупок, спільний доступ | `ModelForm`, валідація, PRG, наслідування шаблонів, crispy, `User`, `@login_required` |
| 36 | JSON API до тих самих нотаток | Django REST Framework, серіалізатори |
| 41 | безпечний вхід, групи («Сім'я», «Команда») | хешування паролів, JWT, OWASP, права доступу |
| 45 | той самий функціонал — але чистий код | services/selectors, патерни архітектури |
| 46 | чат групи | WebSocket, ASGI, Channels |
| 51 | тести запускаються самі на кожну зміну | CI, GitHub Actions |

Паралельно в уроках 37–50 росте другий проєкт — агрегатор новин `news_hub` на FastAPI (Redis, тести, LLM, Telegram-бот, Docker). Нотатки — Django-гілка курсу. Повна версія нотаток — [Notes Chat App](https://github.com/NikoriakViktor/notes_chat_app).

Чому саме нотатки? Тема проста — кожен розуміє, що таке нотатка. Тож уся увага йде на **Django**, а не на предметну область.

### Які проблеми ми зустрінемо — і як розв'яжемо

Ми не вчимо інструменти «про запас». Спершу проєкт **впирається в проблему** — потім беремо інструмент, який її розв'язує:

| Проблема | Рішення | Інструмент | Урок |
|---|---|---|---|
| Дані треба зберігати й редагувати | модель → таблиця, адмінка | `models.Model`, `migrate`, `admin.site.register` | 34 |
| Нотатки треба показати на сайті | URL → view → шаблон | `path()`, `render()`, `{% for %}` | 34 |
| Нотаток багато — треба групувати | зв'язки між таблицями | `ForeignKey`, `ManyToManyField` | 34 → 35 |
| Сторінка робить 101 запит до БД | завантажити зв'язане одним запитом | `select_related`, Debug Toolbar | 34 |
| Користувач не має доступу до адмінки | форми на сайті + перевірка даних | `ModelForm`, `is_valid()`, PRG | 35 |
| Той самий HTML на кожній сторінці | наслідування шаблонів | `{% extends %}`, crispy, context processor | 35 |
| Нотатки бачать усі | власник у кожного запису | `User`, `@login_required`, `filter(user=…)` | 35 |
| Список хочеться показати другу | «багато до багатьох» з користувачами | `shared_with = ManyToManyField(User)` | 35 |
| Програмам потрібен JSON, а не HTML | REST API | Django REST Framework | 36 |
| Паролі, токени, чужі дані | безпека, групи | хешування, JWT, OWASP | 41 |
| View розрослись, з'явились баги | шари | services/selectors | 45 |
| Повідомлення мають приходити миттєво | постійне з'єднання | WebSocket | 46 |
| Тести забувають запускати | автоматична перевірка | GitHub Actions | 51 |

### Як ми це робимо

Кожен урок іде одним шляхом:

1. **Проблема** — чого проєкту бракує.
2. **Ідея** — урок і презентація [`../Як працює Django.html`](../Як%20працює%20Django.html).
3. **Код** — цей README: кожен крок і кожна команда окремо.
4. **Перевірка** — браузер, адмінка, `python manage.py test`.
5. **Глибше** — книга [Zero to Hero](https://nikoriakviktor.github.io/notes_chat_app/tutorials/).

Наприкінці модуля в тебе буде власний робочий застосунок у портфоліо і розуміння, як влаштований типовий бекенд на Python.

---

## Швидкий старт: запустити готовий проєкт

У цій папці вже лежить **готовий** проєкт (стан після уроку 34). Щоб просто запустити його:

**1. Перейди в папку проєкту** (з кореня репозиторію курсу):

```
cd module_4\lessons\lesson_34_django_intro\hello_project
```

**2. Створи virtual environment:**

```
python -m venv venv
```

**3. Активуй його** — обери свою систему:

Windows (PowerShell):
```
venv\Scripts\Activate.ps1
```

Windows (Command Prompt):
```
venv\Scripts\activate
```

Linux / Mac:
```
source venv/bin/activate
```

**4. Онови pip:**

```
python -m pip install --upgrade pip
```

**5. Встанови залежності:**

```
pip install -r requirements.txt
```

**6. Створи таблиці в базі даних:**

```
python manage.py migrate
```

**7. Створи адміністратора:**

```
python manage.py createsuperuser
```

**8. Запусти сервер** і відкрий http://127.0.0.1:8000/notes/ та http://127.0.0.1:8000/admin/ :

```
python manage.py runserver
```

**9. Запусти тести** (у другому терміналі або після `Ctrl + C`):

```
python manage.py test
```

> `SECRET_KEY` у `settings.py` — навчальний (`django-insecure-…`, так його генерує `startproject`).
> Для справжнього сайту ключ беруть зі змінної середовища (урок 50).

Якщо хочеш **збудувати проєкт сам** (рекомендовано!) — створи порожню папку, наприклад `my_hello/`, і йди кроками нижче. Готовий код у цій папці — еталон для звірки.

---

## Що відкрити після запуску

Це перший Django-проєкт курсу: до нього в модулі були лише HTTP-клієнти й FastAPI-сервер уроку 33.
Тут уперше з'являються **проєкт Django**, **застосунок** `hello_app`, **модель** `Note` у SQLite і **адмін-панель**.

| Адреса | Що там | Що спробувати |
|---|---|---|
| http://127.0.0.1:8000/ | «Hello, Django!» — view `index` | Зміни текст у `hello_app/views.py`, онови сторінку: сервер перезапуститься сам |
| http://127.0.0.1:8000/about/ | «Це моя перша сторінка на Django!» — view `about` | Відкрий http://127.0.0.1:8000/abou/ — подивись сторінку 404 з переліком маршрутів (так видно, лише коли `DEBUG = True`) |
| http://127.0.0.1:8000/notes/ | список нотаток із бази через шаблон `note_list.html` | Додай нотатку в адмінці й онови сторінку; познач її `is_pinned` — вона стане першою |
| http://127.0.0.1:8000/admin/ | адмін-панель (логін — superuser з `createsuperuser`) | Notes → Add: створи 3 нотатки; спробуй пошук і фільтр `is_pinned` праворуч |
| http://127.0.0.1:8000/admin/auth/user/ | користувачі | Знайди свого superuser і подивись, що пароль зберігається як хеш |

API і Swagger у цьому проєкті немає: сторінки віддають HTML. JSON API до тих самих нотаток з'явиться в уроці 36.

---

## Кінцева структура проєкту

```
hello_project/                ← ти зараз тут (корінь проєкту)
├── venv/                     ← virtual environment (не чіпай цю папку, не коміть)
├── db.sqlite3                ← база даних SQLite (з'явиться після migrate)
├── manage.py                 ← CLI-оркестратор проєкту
├── requirements.txt          ← залежності (Django)
├── hello_project/            ← пакет налаштувань Django
│   ├── __init__.py
│   ├── settings.py           ← налаштування (INSTALLED_APPS, DATABASES, …)
│   ├── urls.py               ← головні маршрути
│   ├── asgi.py
│   └── wsgi.py
└── hello_app/                ← наш додаток
    ├── models.py             ← модель Note
    ├── views.py              ← index, about, note_list
    ├── urls.py               ← /, /about/, /notes/
    ├── admin.py              ← NoteAdmin
    ├── tests.py              ← тести
    ├── migrations/
    │   ├── 0001_initial.py
    │   ├── 0002_alter_note_options_note_is_pinned.py
    │   └── 0003_note_priority.py
    └── templates/
        └── hello_app/
            └── note_list.html
```

---

## Книга: де почитати глибше

| Тема | Django-книга |
|---|---|
| Проєкт і застосунок, `manage.py`, `settings.py` | [Структура проєкту](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/project_structure_full/) |
| URL → view | [Маршрутизація URL](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/url_routing_full/) · [Views](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/views_full/) · [Шлях запиту](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/request_lifecycle/) |
| Модель, міграції, ORM | [Моделі](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_models/) · [Міграції](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_migrations_full/) · [ORM](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_orm_full/) |
| Шаблони | [Django templates](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_full/) |
| Адмін-панель | [Django admin](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_full/) |
| N+1 і `select_related` | [Оптимізація запитів](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/query_optimization/) |
| Той самий шлях покроково | [Крок 1 «Hello Django»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/) · [Крок 2 «Перша модель»](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/) |

Урок у книзі курсу: [урок 34 «Django intro: MVT, ORM, admin»](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_34/).

---

## Частина 1. Покроково з нуля: Hello, Django!

> **Усі команди виконуються з кореня проєкту** (папки, де лежить / буде лежати `manage.py`).
>
> Перевір, де ти знаходишся: `pwd` (Linux/Mac, PowerShell) або `cd` (Command Prompt).
>
> 📖 Поглиблено: [Крок 1 «Hello Django» у книзі](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/)

---

### Крок 1 — Відкрий термінал у папці проєкту

**PyCharm:**
`View → Tool Windows → Terminal` — відкриє термінал вже в папці проєкту.

**Звичайний термінал** (з кореня репозиторію курсу):

```
cd module_4\lessons\lesson_34_django_intro\hello_project
```

Будуєш з нуля — створи свою папку і перейди в неї:

```
mkdir my_hello
cd my_hello
```

---

### Крок 2 — Створи virtual environment

Virtual environment — ізольоване Python-середовище.
Пакети, які ти встановлюєш сюди, не впливають на інші проєкти.

```bash
python -m venv venv
```

Після цього з'явиться папка `venv/`.

---

### Крок 3 — Активуй virtual environment

> Активувати потрібно **кожного разу**, коли відкриваєш новий термінал!

**Windows (Command Prompt):**
```
venv\Scripts\activate
```

**Windows (PowerShell):**
```
venv\Scripts\Activate.ps1
```

> Якщо PowerShell пише «running scripts is disabled on this system» — один раз виконай:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

**Linux / Mac:**
```bash
source venv/bin/activate
```

Після активації в рядку терміналу з'явиться `(venv)`:
```
(venv) C:\...\hello_project>
```

---

### Крок 4 — Встанови Django

Онови pip:
```bash
python -m pip install --upgrade pip
```

Встанови залежності:
```bash
pip install -r requirements.txt
```

Будуєш з нуля і `requirements.txt` ще немає — створи його з одним рядком `Django>=5.2,<6` або встанови напряму:
```bash
pip install "Django>=5.2,<6"
```

Перевір, що Django встановився:
```bash
python -m django --version
```
Має показати `5.2.x`.

Якщо Django вже встановлений і потрібно **оновити** до 5.2:
```bash
pip install -r requirements.txt --upgrade
```

📖 Поглиблено: [Середовище та запуск](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/environment/)

---

### Крок 5 — Створи Django-проєкт

> Цей крок — **тільки якщо будуєш з нуля**. У готовій папці `hello_project/` проєкт уже створений.

```bash
django-admin startproject hello_project .
```

> **Крапка `.` наприкінці — обов'язкова!**
> Вона означає «створити в поточній папці».
> Без крапки Django створить зайву вкладену директорію.

Після цієї команди з'являться:
```
my_hello/
├── hello_project/    ← новий пакет налаштувань
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
└── manage.py         ← новий файл
```

📖 Поглиблено: [Структура проєкту](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/project_structure_full/), [Команди manage.py](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/management_commands_full/)

### Крок 5.1 — Перевір, що сервер запускається

```bash
python manage.py runserver
```

Відкрий http://127.0.0.1:8000/ — побачиш стартову сторінку Django (ракета). Зупини сервер: `Ctrl + C`.

---

### Крок 6 — Застосуй міграції (створи таблиці в БД)

```bash
python manage.py migrate
```

> **Що це робить?**
> Django включає вбудовані додатки (`django.contrib.auth`, `django.contrib.admin` тощо).
> Кожен з них має свої таблиці в базі даних.
> `migrate` створює ці таблиці у файлі `db.sqlite3`.
>
> **БЕЗ цього кроку адмін-панель впаде з помилкою:**
> `OperationalError: no such table: auth_user`

Після виконання з'явиться файл `db.sqlite3`, а в терміналі побачиш:
```
Applying auth.0001_initial... OK
Applying admin.0001_initial... OK
...
```

---

### Крок 7 — Створи облікові дані адміністратора

```bash
python manage.py createsuperuser
```

Django запитає:
```
Username: admin
Email address: (можна залишити порожнім, натисни Enter)
Password: ****
Password (again): ****
Superuser created successfully.
```

> Пароль під час введення **не відображається** — це нормально, просто друкуй.
> Цей логін/пароль використовується для входу в адмін-панель на http://127.0.0.1:8000/admin/

---

### Крок 8 — Перевір, що сервер і адмінка запускаються

```bash
python manage.py runserver
```

Відкрий браузер:
- **http://127.0.0.1:8000/** → стартова сторінка Django (ракета)
- **http://127.0.0.1:8000/admin/** → адмін-панель, введи логін з Кроку 7

Якщо є проблеми — перевір, чи не зайнятий порт 8000 іншою програмою. Можна запустити на іншому: `python manage.py runserver 8001`.

Зупини сервер: `Ctrl + C`

---

### Крок 9 — Створи додаток

Django-проєкт складається з одного або кількох **додатків** (apps).
Кожен додаток відповідає за певну частину функціональності.

```bash
python manage.py startapp hello_app
```

З'явиться папка `hello_app/` з автоматично згенерованими файлами.

---

### Крок 10 — Зареєструй додаток у settings.py

Відкрий файл `hello_project/settings.py`.

Знайди список `INSTALLED_APPS` і додай `"hello_app"` в кінець:

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "hello_app",    # ← ДОДАЙ ЦЕЙ РЯДОК
]
```

Заодно в тому самому файлі встанови українську мову (адмінка стане українською) і київський час:

```python
LANGUAGE_CODE = "uk"

TIME_ZONE = "Europe/Kyiv"
```

> **Чому це важливо?**
> Django знає про додаток тільки якщо він є в `INSTALLED_APPS`.
> Без цього Django не буде шукати моделі, міграції, шаблони і команди в `hello_app/`.

---

### Крок 11 — Напиши перші view-функції

Відкрий файл `hello_app/views.py`.

Замість вмісту, який там є, напиши:

```python
from django.http import HttpResponse


def index(request):
    """Головна сторінка — повертає просте текстове повідомлення."""
    return HttpResponse("Hello, Django!")


def about(request):
    """Сторінка 'Про нас'."""
    return HttpResponse("Це моя перша сторінка на Django!")
```

> **Що таке view-функція?**
> - Приймає `request` (HTTP-запит від браузера)
> - Виконує якусь логіку
> - Повертає `HttpResponse` (відповідь браузеру)
>
> `HttpResponse("текст")` — найпростіша відповідь: просто текст.

---

### Крок 12 — Створи URL-маршрути для додатку

Створи **новий файл** `hello_app/urls.py` і напиши в нього:

```python
from django.urls import path

from . import views

# app_name — простір імен (namespace) додатку.
# Дозволяє звертатись до маршрутів як 'hello_app:index', 'hello_app:about'
app_name = "hello_app"

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
]
```

> **Що тут відбувається?**
> - `app_name = "hello_app"` — ім'я простору імен цього додатку
> - `path("", views.index)` — запит на `/` → виклик `views.index`
> - `path("about/", views.about)` — запит на `/about/` → виклик `views.about`
> - `name="index"` — ім'я маршруту всередині namespace (для `{% url 'hello_app:index' %}` і `reverse()`)

---

### Крок 13 — Підключи маршрути до головного urls.py

Відкрий `hello_project/urls.py`.

Зараз він виглядає так:
```python
from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
```

Заміни на:
```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("hello_app.urls")),  # ← ДОДАЙ ЦЕЙ РЯДОК
]
```

> **Що таке `include()`?**
> `include("hello_app.urls")` говорить Django:
> «для цього URL-префіксу читай маршрути з файлу `hello_app/urls.py`».
>
> Namespace береться з `app_name = "hello_app"` у `hello_app/urls.py`.
> Можна вказати його й явно: `include("hello_app.urls", namespace="hello_app")` — але тоді
> `app_name` у `hello_app/urls.py` **обов'язковий**, інакше Django падає з `ImproperlyConfigured`.

---

### Крок 14 — Запусти сервер і перевір результат

```bash
python manage.py runserver
```

Відкрий браузер:

| URL | Результат |
|-----|-----------|
| http://127.0.0.1:8000/ | `Hello, Django!` |
| http://127.0.0.1:8000/about/ | `Це моя перша сторінка на Django!` |
| http://127.0.0.1:8000/admin/ | Адмін-панель — введи логін з Кроку 7 |

**Вітаємо! Твій перший Django-сайт з адмін-панеллю працює!** 🎉

📖 Поглиблено: [URLs та Views](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/urls_and_views/), [URL routing](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/url_routing_full/), [Views](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/views_full/), [Життєвий цикл запиту](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/request_lifecycle/)

### Підсумок частини 1: всі команди по порядку

1. Перейти в папку проєкту

```
cd my_hello
```

2. Створити venv

```
python -m venv venv
```

3. Активувати venv (Windows PowerShell; Linux/Mac — `source venv/bin/activate`)

```
venv\Scripts\Activate.ps1
```

4. Встановити Django

```
pip install "Django>=5.2,<6"
```

5. Створити проєкт

```
django-admin startproject hello_project .
```

6. Застосувати міграції (створює db.sqlite3 з таблицями)

```
python manage.py migrate
```

7. Створити адміністратора

```
python manage.py createsuperuser
```

8. Перевірити адмін-панель → http://127.0.0.1:8000/admin/

```
python manage.py runserver
```

9. Створити додаток (далі редагуємо файли вручну — кроки 10–13)

```
python manage.py startapp hello_app
```

10. Фінальний запуск

```
python manage.py runserver
```

| Файл | Що ти зробив |
|------|-------------|
| `hello_project/settings.py` | Додав `"hello_app"` в `INSTALLED_APPS` |
| `hello_app/views.py` | Написав функції `index()` і `about()` |
| `hello_app/urls.py` | Створив файл з `app_name` і маршрутами |
| `hello_project/urls.py` | Підключив маршрути через `include()` |

---

## Адмін-панель Django — повне пояснення

📖 Поглиблено: [Django Admin (крок 1)](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/admin/), [Django Admin детально](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_admin_full/)

### Що це таке

Django Admin — це **автоматично згенерований веб-інтерфейс** для керування даними в базі даних.
Він вбудований у Django і доступний одразу після `migrate` + `createsuperuser`.

Це не «окремий проєкт» — це звичайний Django-додаток `django.contrib.admin`
зі своїми моделями, views і шаблонами. Він підключений у `INSTALLED_APPS` у `settings.py`.

```
http://127.0.0.1:8000/admin/               ← головна сторінка (список розділів)
http://127.0.0.1:8000/admin/auth/user/     ← список користувачів
http://127.0.0.1:8000/admin/auth/user/add/ ← створити нового користувача
http://127.0.0.1:8000/admin/auth/group/    ← список груп (ролей)
```

---

### Де зберігаються дані

Без налаштування PostgreSQL дані зберігаються у файлі **`db.sqlite3`**.

```
hello_project/
└── db.sqlite3    ← це і є вся база даних (один файл!)
```

SQLite — вбудована база даних, не потребує окремого сервера.
Файл створюється автоматично командою `python manage.py migrate`.

**Таблиці, які Django створює в db.sqlite3:**

| Таблиця | Що зберігає |
|---------|-------------|
| `auth_user` | Користувачі: username, password (хеш), email, is_staff, is_superuser |
| `auth_group` | Групи/ролі: назва групи |
| `auth_permission` | Дозволи: назва + до якої моделі відноситься |
| `auth_user_groups` | Зв'язок: який користувач у якій групі |
| `auth_user_user_permissions` | Зв'язок: індивідуальні дозволи користувача |
| `django_session` | Сесії: хто залогінений (cookie → запис у БД) |
| `django_admin_log` | Журнал дій в адмін-панелі (хто що змінив) |
| `django_content_type` | Реєстр типів контенту (для системи дозволів) |
| `django_migrations` | Які міграції вже застосовані |

Переглянути сирі дані можна будь-яким SQLite-оглядачем (наприклад, DB Browser for SQLite) або в PyCharm Professional (Database tool window).

---

### Розділ Users — http://127.0.0.1:8000/admin/auth/user/

Список усіх користувачів системи. Кожен користувач має:

| Поле | Що означає |
|------|------------|
| **Username** | Логін для входу |
| **Email** | Email-адреса (необов'язкова) |
| **Password** | Зберігається як хеш (PBKDF2+SHA256) — ніколи не зберігається у відкритому вигляді |
| **First/Last name** | Ім'я та прізвище |
| **Active** | Чи може логінитись (False = заблокований) |
| **Staff status** | Чи має доступ до `/admin/` |
| **Superuser status** | Чи має ВСІ права (обходить перевірку дозволів) |
| **Groups** | Які групи (ролі) призначено |
| **User permissions** | Індивідуальні дозволи (понад групові) |

**Типи користувачів:**

```
Superuser  → is_superuser=True → всі права, без обмежень
Staff user → is_staff=True     → вхід в /admin/, але тільки ті права, що призначені
Regular    → обидва False      → немає доступу до /admin/
```

Ти створив superuser командою `python manage.py createsuperuser` — він має всі права.

---

### Розділ Groups — http://127.0.0.1:8000/admin/auth/group/

**Група = набір дозволів з назвою (роль).**

Замість того щоб призначати дозволи кожному користувачу окремо —
створюєш групу «Редактори» з потрібними правами і додаєш туди людей.

**Приклад для нашого застосунку нотаток:**

```
Група "Редактори нотаток"
    ✅ hello_app.add_note     ← може створювати нотатки
    ✅ hello_app.change_note  ← може редагувати нотатки
    ❌ hello_app.delete_note  ← НЕ може видаляти
    ❌ auth.view_user         ← НЕ бачить користувачів

Група "Модератори"
    ✅ hello_app.delete_note  ← може видаляти
    ✅ auth.view_user         ← бачить список користувачів
```

Коли додаєш користувача в групу — він автоматично отримує всі її дозволи.

**Формат дозволів Django:** `<app>.<action>_<model>`

```
hello_app.add_note      ← додавати нотатки
hello_app.change_note   ← редагувати нотатки
hello_app.delete_note   ← видаляти нотатки
hello_app.view_note     ← переглядати нотатки
auth.add_user           ← додавати користувачів
```

Django автоматично генерує 4 дозволи для **кожної** моделі (`add`, `change`, `delete`, `view`).
Вхід, права і групи у власному коді — урок 41.

---

### Журнал дій (django_admin_log)

Кожна дія в адмін-панелі автоматично логується:

```
http://127.0.0.1:8000/admin/ → Recent actions (права колонка)
```

Зберігається в таблиці `django_admin_log`:
- хто зробив дію (user)
- що зробив (added / changed / deleted)
- який об'єкт (content_type + object_id)
- коли (action_time)

---

### SQLite vs PostgreSQL

| | SQLite (за замовчуванням) | PostgreSQL |
|-|--------------------------|-----------|
| **Запуск** | Нічого не потрібно, файл | Окремий сервер |
| **Де дані** | `db.sqlite3` в папці проєкту | На сервері БД |
| **Підходить для** | Розробка, навчання, прототипи | Продакшн |
| **Одночасні записи** | Блокує файл | Повна конкурентність |
| **Налаштування в settings.py** | `'ENGINE': 'django.db.backends.sqlite3'` | `'ENGINE': 'django.db.backends.postgresql'` |

PostgreSQL через Docker підключаємо в уроках 49–50.

---

## Частина 2. Перша модель Note

Додамо модель `Note` (нотатки) — щоб зрозуміти, як Django ORM пов'язує
Python-клас з таблицею в базі даних.

📖 Поглиблено: [Крок 2 «Перша модель» у книзі](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/), [Моделі і міграції](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/models_and_migrations/), [Django models](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_models/), [Міграції детально](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_migrations_full/)

### Що отримаємо

```
http://127.0.0.1:8000/admin/hello_app/note/     ← список нотаток
http://127.0.0.1:8000/admin/hello_app/note/add/ ← створити нотатку
```

---

### Крок Б1 — Опиши модель у models.py

Відкрий `hello_app/models.py` і напиши:

```python
from django.db import models


class Note(models.Model):
    """
    Модель = Python-клас, що описує таблицю в базі даних.

    Django ORM автоматично:
        - створює таблицю 'hello_app_note' в db.sqlite3
        - генерує поле id (PRIMARY KEY AUTOINCREMENT)
        - дає API: Note.objects.all(), Note.objects.create(...) тощо
    """

    # CharField → VARCHAR в SQL, обмежена довжина рядка.
    # Перший аргумент — verbose_name: назва поля в адмін-панелі
    title = models.CharField("Заголовок", max_length=200)

    # TextField → TEXT в SQL, необмежений текст.
    # blank=True — поле необов'язкове у формі
    content = models.TextField("Текст", blank=True)

    # DateTimeField з auto_now_add=True — автоматично записує час створення
    created_at = models.DateTimeField("Створено", auto_now_add=True)

    class Meta:
        verbose_name = "нотатка"
        verbose_name_plural = "нотатки"
        ordering = ["-created_at"]  # нові нотатки — першими

    def __str__(self):
        # Рядкове представлення об'єкта.
        # Відображається в адмін-панелі замість "Note object (1)"
        return self.title
```

> Це стартова версія моделі (міграція `0001_initial`). У практиці уроку (частина 4)
> до неї додаються `is_pinned` і `priority` — так виглядає `models.py` у цій папці.

---

### Крок Б2 — Зареєструй модель в адмін-панелі

Відкрий `hello_app/admin.py` і напиши:

```python
from django.contrib import admin

from .models import Note


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    # Які колонки показувати в таблиці списку
    list_display = ("title", "created_at")

    # Поля для рядка пошуку
    search_fields = ("title", "content")
```

> Найпростіший варіант — одним рядком: `admin.site.register(Note)`.
> `@admin.register` + `ModelAdmin` дає налаштування списку: колонки, пошук, фільтри.

📖 Поглиблено: [Кастомний ModelAdmin (крок 2)](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/django_admin/)

---

### Крок Б3 — Згенеруй міграцію

```bash
python manage.py makemigrations
```

Django порівнює `models.py` з попередніми міграціями і генерує файл зі змінами:

```
Migrations for 'hello_app':
  hello_app/migrations/0001_initial.py
    + Create model Note
```

> **Що створилось?**
> Файл `hello_app/migrations/0001_initial.py` — Python-скрипт,
> який описує, які зміни внести в схему БД.
> Він згенерований автоматично і не потребує редагування.

Подивитися SQL, який виконає міграція (нічого не змінює в БД):

```bash
python manage.py sqlmigrate hello_app 0001
```

---

### Крок Б4 — Застосуй міграцію до бази даних

```bash
python manage.py migrate
```

```
Applying hello_app.0001_initial... OK
```

Тепер у `db.sqlite3` з'явилась таблиця `hello_app_note`:

```sql
-- Що Django виконав за тебе:
CREATE TABLE "hello_app_note" (
    "id"         INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
    "title"      VARCHAR(200) NOT NULL,
    "content"    TEXT NOT NULL,
    "created_at" DATETIME NOT NULL
);
```

---

### Крок Б5 — Перевір у браузері

```bash
python manage.py runserver
```

Відкрий http://127.0.0.1:8000/admin/ — з'явився новий розділ **«Нотатки»**.

1. Натисни **«Додати нотатка»** / **«Add note»**
2. Введи заголовок і текст
3. Натисни **Save**
4. Нотатка збережена в `db.sqlite3` → таблиця `hello_app_note`

---

### Що відбулось під капотом

```
models.py (Python-клас)
    ↓  python manage.py makemigrations
hello_app/migrations/0001_initial.py  (план змін)
    ↓  python manage.py migrate
db.sqlite3 → таблиця hello_app_note   (реальна БД)
    ↓  @admin.register(Note)
http://127.0.0.1:8000/admin/hello_app/note/  (веб-інтерфейс)
```

**Правило:** після будь-якої зміни `models.py` — завжди два кроки:
Зафіксувати план:

```
python manage.py makemigrations
```

Застосувати до БД:

```
python manage.py migrate
```

---

### Django ORM — базові запити до моделі

Після створення моделі Django дає повний API для роботи з даними.
Спробуй у Django shell:

```bash
python manage.py shell
```

```python
from hello_app.models import Note

# Створити нотатку
Note.objects.create(title="Перша нотатка", content="Привіт, Django!")

# Отримати всі нотатки
Note.objects.all()
# → <QuerySet [<Note: Перша нотатка>]>

# Фільтрувати
Note.objects.filter(title="Перша нотатка")
Note.objects.filter(title__icontains="перша")   # lookup: містить, без регістру

# Кількість
Note.objects.count()
# → 1

# Отримати одну
note = Note.objects.get(id=1)
note.title
# → 'Перша нотатка'

# Подивитися SQL, який згенерує QuerySet
print(Note.objects.filter(title__icontains="перша").query)

# Змінити
note.title = "Оновлена нотатка"
note.save()

# Видалити
note.delete()

# Вийти з shell
exit()
```

> Django shell — це звичайний Python-інтерпретатор, але з завантаженим Django.
> Дуже зручно для швидкого тестування запитів до БД.

📖 Поглиблено: [Django ORM](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_orm_full/), [ORM у схемах](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/orm_mermaid_full/), [Оптимізація запитів](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/query_optimization/)

---

## Частина 3. Нотатки на сторінці сайту

Адмінка — тільки для персоналу. Тепер зробимо публічну сторінку,
де відвідувачі бачать список нотаток.

**Маршрут:** http://127.0.0.1:8000/notes/ → список усіх нотаток

```
Браузер GET /notes/
    ↓ urls.py знаходить маршрут
    ↓ views.py отримує дані з БД через ORM
    ↓ templates/hello_app/note_list.html рендерить HTML
    ↓ HttpResponse → браузер
```

📖 Поглиблено: [Шаблони](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/templates/), [Django templates](https://nikoriakviktor.github.io/notes_chat_app/05_frontend_and_templates/django_templates_full/)

---

### Крок В1 — Створи папку для шаблонів

Django шукає шаблони в папці `<app>/templates/<app>/`.
Таке подвоєння (`hello_app/templates/hello_app/`) потрібне, щоб уникнути
конфліктів назв між різними додатками.

```
hello_app/
└── templates/
    └── hello_app/
        └── note_list.html    ← цей файл створимо нижче
```

**Команда для створення папок:**

Windows PowerShell:
```
mkdir hello_app\templates\hello_app
```

Linux / Mac:
```
mkdir -p hello_app/templates/hello_app
```

---

### Крок В2 — Створи шаблон note_list.html

Створи файл `hello_app/templates/hello_app/note_list.html`:

```html
<!doctype html>
<html lang="uk">
<head><meta charset="utf-8"><title>Нотатки</title></head>
<body>
  {# notes — змінна, яку передає view (context["notes"]) #}
  {# |length — фільтр: кількість елементів #}
  <h1>Нотатки ({{ notes|length }})</h1>
  <ul>
    {# for — цикл по кожній нотатці; блок рендериться для кожного об'єкта #}
    {% for note in notes %}
      {# {{ note.title }} — значення поля title; |default — запасне значення, якщо поле порожнє #}
      <li><strong>{{ note.title }}</strong> — {{ note.content|default:"без тексту" }}</li>
    {% empty %}
      {# empty — показується, якщо notes порожній #}
      <li>Нотаток ще немає.</li>
    {% endfor %}
  </ul>
</body>
</html>
```

> Хочеш показати дату? Додай у `<li>`: `{{ note.created_at|date:"d.m.Y H:i" }}` — фільтр `date` форматує дату.
> Base-шаблон, Bootstrap і форми — урок 35.

---

### Крок В3 — Додай view-функцію у views.py

Відкрий `hello_app/views.py` і **додай** нову функцію (не замінюй існуючі):

```python
from django.http import HttpResponse
from django.shortcuts import render   # ← додай render

from .models import Note              # ← імпортуй модель


def index(request):
    return HttpResponse("Hello, Django!")


def about(request):
    return HttpResponse("Це моя перша сторінка на Django!")


def note_list(request):
    # ORM-запит: отримати всі нотатки з БД.
    # Результат — QuerySet: лінивий список об'єктів Note
    # (SQL виконається, коли шаблон почне його перебирати).
    # Порядок задає class Meta: ordering
    notes = Note.objects.all()

    # render(request, "шлях/до/шаблону", context)
    # context — словник: ключ "notes" → у шаблоні {{ notes }}, {% for note in notes %}
    return render(request, "hello_app/note_list.html", {"notes": notes})
```

---

### Крок В4 — Додай URL-маршрут у hello_app/urls.py

```python
from django.urls import path

from . import views

app_name = "hello_app"

urlpatterns = [
    path("", views.index, name="index"),
    path("about/", views.about, name="about"),
    path("notes/", views.note_list, name="note_list"),   # ← ДОДАЙ ЦЕЙ РЯДОК
]
```

> `path("notes/", views.note_list)` — запит на `/notes/` → виклик `views.note_list`

---

### Крок В5 — Перевір у браузері

```bash
python manage.py runserver
```

| URL | Результат |
|-----|-----------|
| http://127.0.0.1:8000/notes/ | Список нотаток |
| http://127.0.0.1:8000/admin/hello_app/note/add/ | Додати нотатку через адмінку |

**Додай кілька нотаток через адмінку → онови `/notes/` — вони з'являться на сторінці.**

---

### Повний шлях запиту GET /notes/ крок за кроком

```
1. Браузер: GET http://127.0.0.1:8000/notes/

2. Django: читає ROOT_URLCONF = "hello_project.urls"
           hello_project/urls.py → include("hello_app.urls")
           hello_app/urls.py     → path("notes/", views.note_list)

3. Викликається views.note_list(request):
           Note.objects.all()
           → QuerySet (поки без SQL — він лінивий)

4. render(request, "hello_app/note_list.html", {"notes": queryset})
           Django знаходить шаблон hello_app/templates/hello_app/note_list.html
           {% for note in notes %} → тут виконується SQL:
           SELECT ... FROM hello_app_note ORDER BY ...

5. HttpResponse(HTML) → браузер рендерить сторінку
```

Це і є **MVT-архітектура** Django:
- **M** (Model) — `Note` у `models.py` — зберігає дані
- **V** (View) — `note_list` у `views.py` — отримує дані, вирішує, що показати
- **T** (Template) — `note_list.html` — рендерить HTML

📖 Поглиблено: [Архітектура Django](https://nikoriakviktor.github.io/notes_chat_app/02_django_core/django_architecture_full/)

---

## Частина 4. Практика уроку: is_pinned і priority

Готовий проєкт у цій папці — стан **після практики** уроку 34. Повний розбір — у розділі [«Практика» уроку](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_34/#practice).

**Розібраний приклад — закріплені нотатки (`is_pinned`, міграція `0002`).**
Нове поле + закріплені нотатки першими + перемикач прямо в списку адмінки:

```python
# models.py
is_pinned = models.BooleanField("Закріплена", default=False)

class Meta:
    ordering = ["-is_pinned", "-created_at"]   # спершу закріплені, потім нові
```

```python
# admin.py
list_display = ("title", "is_pinned", "created_at")
list_filter = ("is_pinned",)
list_editable = ("is_pinned",)
```

**Пріоритет (`priority`, міграція `0003`).** Поле з варіантами вибору:

```python
PRIORITY_CHOICES = [(1, "Низький"), (2, "Звичайний"), (3, "Високий"), (4, "Терміновий")]
priority = models.PositiveSmallIntegerField("Пріоритет", choices=PRIORITY_CHOICES, default=2)
```

Після кожної зміни моделі:

Зафіксувати план:

```
python manage.py makemigrations
```

Застосувати до БД:

```
python manage.py migrate
```

> `default=...` у нового поля потрібен, щоб Django знав, що записати в уже наявні рядки таблиці.
> Без нього `makemigrations` спитає про значення інтерактивно.

**Спробуй самостійно — блокноти:** модель `Notebook` і зв'язок `ForeignKey` від `Note` — див. урок.

Тести проєкту:

```bash
python manage.py test
```

📖 Книга: контрольні точки [кроку 1](https://nikoriakviktor.github.io/notes_chat_app/tutorials/01_hello_django/checkpoint/) і [кроку 2](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/checkpoint/) — чеклисти й типові помилки.

---

## Частина 5. Зв'язки між моделями — карта даних проєкту

Поки в нас одна таблиця `hello_app_note`. Але щойно з'являються записники, теги й користувачі, таблиці треба **зв'язати**. Це ті самі ключі, що в SQL з уроку 30, лише описані Python-полем.

📖 Поглиблено: [Django ORM](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_orm_full/), [ORM у схемах](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/orm_mermaid_full/).

### Три види зв'язків

| Зв'язок | Приклад | Поле Django | Що в базі |
|---|---|---|---|
| **1 : N** | один записник — багато нотаток | `ForeignKey` | колонка `notebook_id` у таблиці нотаток |
| **M : N** | нотатка — багато тегів, тег — багато нотаток | `ManyToManyField` | окрема проміжна таблиця `note_tags (note_id, tag_id)` |
| **1 : 1** | один користувач — один профіль | `OneToOneField` | колонка `user_id` з `UNIQUE` |

**1 : N — `ForeignKey`.** Поле ставлять у модель з боку «багато»:

```python
class Notebook(models.Model):
    title = models.CharField(max_length=100)


class Note(models.Model):
    notebook = models.ForeignKey(
        Notebook,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="notes",
    )
```

```python
note.notebook.title
notebook.notes.all()
Note.objects.filter(notebook__title="Робота")
```

- `note.notebook` — вперед: нотатка → її записник;
- `notebook.notes.all()` — назад: записник → його нотатки (ім'я `notes` дав `related_name`; без нього було б `note_set`);
- `notebook__title` — подвійне підкреслення йде «крізь» зв'язок, Django робить `JOIN`.

**`on_delete`** — що робити з нотатками, коли видалили записник:

| Значення | Що станеться |
|---|---|
| `CASCADE` | нотатки видаляться разом із записником |
| `SET_NULL` | нотатки лишаться, `notebook` стане `None` (потрібно `null=True`) |
| `PROTECT` | Django не дасть видалити записник, поки в ньому є нотатки |

**M : N — `ManyToManyField`.** Колонки в `Note` не з'являється — Django сам створює третю таблицю:

```python
class Tag(models.Model):
    name = models.CharField(max_length=50)


class Note(models.Model):
    tags = models.ManyToManyField(Tag, blank=True, related_name="notes")
```

```python
note.tags.add(python_tag, django_tag)
note.tags.all()
tag.notes.all()
Note.objects.filter(tags__name="python")
```

**1 : 1 — `OneToOneField`.** Вбудовану модель `User` (логін, хеш пароля, email) не змінюють — свої поля кладуть у профіль:

```python
from django.contrib.auth.models import User


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    timezone = models.CharField(max_length=50, default="Europe/Kyiv")
```

```python
request.user.profile.timezone
```

### Куди ростуть наші моделі

Ось уся карта даних наперед — так виглядатиме проєкт уроку 35 (`crispy_notes_project`). Сьогодні з неї є лише `Note`.

```mermaid
erDiagram
    User ||--|| UserProfile : "profile (1:1)"
    User ||--o{ Notebook : "notebooks"
    User ||--o{ Tag : "tags"
    User ||--o{ Note : "notes"
    Notebook |o--o{ Note : "notes (SET_NULL)"
    Note }o--o{ Tag : "tags (M:N)"
    Note ||--o{ Reminder : "reminders"
    User ||--o{ TodoList : "todo_lists"
    TodoList ||--o{ TodoItem : "items"
    TodoList }o--o{ User : "shared_with (M:N)"
    User ||--o{ ShoppingList : "shopping_lists"
    ShoppingList ||--o{ ShopItem : "items"
    ShoppingList }o--o{ User : "shared_with (M:N)"
```

| Модель | Що це | Зв'язки |
|---|---|---|
| `User` | вбудований користувач Django | власник усіх записів |
| `UserProfile` | профіль: ім'я, часовий пояс | 1:1 з `User` |
| `Notebook` | записник | N:1 до `User`; 1:N до `Note` |
| `Note` | нотатка — центр проєкту | N:1 до `User` і `Notebook`; M:N з `Tag`; 1:N до `Reminder` |
| `Tag` | тег | M:N з `Note` |
| `Reminder` | нагадування до нотатки | N:1 до `Note` (`CASCADE`) |
| `TodoList` / `TodoItem` | список справ і пункти | власник (FK) + `shared_with` (M:N до `User`) |
| `ShoppingList` / `ShopItem` | список покупок і товари | так само, як список справ |

Звідки правило «кожен бачить лише своє»: у кожній моделі є `user = ForeignKey(User)`, а view завжди фільтрує `Note.objects.filter(user=request.user)`. Спільний доступ — це другий зв'язок з тим самим `User`: `TodoList.objects.filter(Q(user=u) | Q(shared_with=u))`.

### Самостійно: записники

Перший зв'язок можна зробити вже сьогодні — це самостійне завдання уроку (розділ «Спробуй самостійно: блокноти» на сторінці уроку):

1. Створи модель `Notebook` (`title`, `description`) **вище** за `Note` у `models.py`.
2. Додай у `Note` поле `notebook` — `ForeignKey` з `on_delete=models.SET_NULL`, `null=True`, `blank=True`, `related_name="notes"`.
3. Створи й застосуй міграцію:

```
python manage.py makemigrations
```

```
python manage.py migrate
```

4. Зареєструй `Notebook` в адмінці, створи два записники, розклади нотатки.
5. Перевір у shell:

```
python manage.py shell
```

```python
from hello_app.models import Note, Notebook
nb = Notebook.objects.first()
nb.notes.all()
Note.objects.filter(notebook__title=nb.title)
```

6. Видали записник в адмінці — нотатки мають лишитись із порожнім записником.

---

## Бонус. Django Debug Toolbar

> Необов'язково. Пакет **не входить** у `requirements.txt` цього проєкту — встановлюєш сам, якщо хочеш побачити SQL, який генерує ORM.

### Що таке Django Debug Toolbar

`django-debug-toolbar` — middleware-based debugging system для Django,
який показує прямо в браузері (плаваюча панель праворуч):

- SQL-запити й час їх виконання
- рендеринг шаблонів і контекст
- middleware, headers, signals, cache
- profiling і timings

### Архітектурна ідея — Runtime Introspection Layer

```text
Browser Request
    ↓
Django Middleware Stack
    ↓
DebugToolbarMiddleware
    ↓
Intercept: SQL · Templates · Cache · Signals · Headers · Timings
    ↓
Browser Debug Panel
```

### Чому це важливо: ORM лінивий

```python
notes = Note.objects.all()   # SQL ще НЕ виконується
```

SQL виконується тільки коли дані справді потрібні:

```python
list(notes)
for n in notes: ...
notes[0]
```

Без toolbar ORM виглядає як «магія». З toolbar ти бачиш реальний SQL, кількість запитів і де виникає **N+1 problem**:

```python
for note in notes:
    print(note.notebook.name)   # окремий SELECT для кожної нотатки → 101 queries
```

Рішення — `Note.objects.select_related("notebook")` (один JOIN). Toolbar фактично навчає
`select_related()`, `prefetch_related()`, `annotate()`, lazy evaluation і query planning.

### Встановлення — фінальний стан файлів

**1. Встанови пакет**

```bash
pip install django-debug-toolbar
```

**2. `hello_project/settings.py` — три зміни**

```python
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "hello_app",
    "debug_toolbar",       # ← 1. ДОДАЙ
]

MIDDLEWARE = [
    "debug_toolbar.middleware.DebugToolbarMiddleware",  # ← 2. ДОДАЙ ПЕРШИМ
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

INTERNAL_IPS = [           # ← 3. ДОДАЙ НОВИЙ БЛОК (в кінці файлу)
    "127.0.0.1",
]
```

> Порядок middleware: toolbar ставлять якомога раніше, але **після** middleware, що змінюють
> кодування відповіді (наприклад, `GZipMiddleware`).

**3. `hello_project/urls.py`**

```python
from debug_toolbar.toolbar import debug_toolbar_urls  # ← ДОДАЙ ІМПОРТ
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("hello_app.urls")),
] + debug_toolbar_urls()  # ← ДОДАЙ В КІНЦІ (маршрути /__debug__/)
```

**4. Запусти сервер**

```bash
python manage.py runserver
```

Відкрий http://127.0.0.1:8000/notes/ — справа з'явиться панель **DJDT**. Найважливіша панель — **SQL**: саме вона робить ORM «видимим».

> **Важливо:** toolbar показується лише на сторінках з повним HTML (тег `<body>`).
> `/` і `/about/` повертають `HttpResponse("текст")` без `<body>` — там toolbar НЕ з'явиться. Перевіряй на `/notes/`.

### Чеклист — чому toolbar не підключається

| # | Перевірка | Що перевірити |
|---|-----------|--------------|
| 1 | Пакет встановлений? | `pip show django-debug-toolbar` — має показати версію |
| 2 | `"debug_toolbar"` в `INSTALLED_APPS`? | settings.py |
| 3 | `DebugToolbarMiddleware` в `MIDDLEWARE`? | settings.py |
| 4 | `INTERNAL_IPS = ["127.0.0.1"]` є? | settings.py |
| 5 | `debug_toolbar_urls()` в urls.py? | hello_project/urls.py |
| 6 | Сторінка має `<body>`? | `HttpResponse("текст")` не підходить, потрібен шаблон |
| 7 | `DEBUG = True`? | settings.py — toolbar працює лише в debug-режимі |
| 8 | Windows: помилка MIME для `.js`? | У settings.py: `import mimetypes` + `mimetypes.add_type("application/javascript", ".js", True)` |

> **Production warning:** Debug Toolbar — DEV-інструмент, у production його **не вмикають**.
> Там використовують logging, metrics, tracing і APM: Sentry, Prometheus, Grafana, Jaeger.
> Альтернатива для профілювання — `django-silk` (історія запитів, profiling, SQL-аналіз).

Головна думка: **ORM ≠ магія**, а `Python → ORM → SQL → Query Planner → Database Cost`.

---

## Часті помилки початківців

| Помилка | Причина | Рішення |
|---------|---------|---------|
| `AttributeError: 'super' object has no attribute 'dicts'` | Python 3.14 несумісний з Django 5.1 | `pip install -r requirements.txt --upgrade` (встановить Django 5.2+) |
| `OperationalError: no such table: auth_user` | Міграції не запускались | `python manage.py migrate` |
| `OperationalError: no such table: hello_app_note` / `no such column` | Модель змінена, міграцію не створено/не застосовано | `python manage.py makemigrations` → `python manage.py migrate` |
| `ModuleNotFoundError: No module named 'django'` | venv не активований або Django не встановлений | Активуй venv → `pip install -r requirements.txt` |
| PowerShell: `running scripts is disabled` | Політика виконання скриптів | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `Page not found (404)` | Маршрут не зареєстрований | Перевір `urls.py` в обох файлах |
| `ImproperlyConfigured: Specifying a namespace...` | `namespace=` є в `include()`, але `app_name` відсутній у `hello_app/urls.py` | Додай `app_name = "hello_app"` у `hello_app/urls.py` |
| `TemplateDoesNotExist: hello_app/note_list.html` | Шаблон не в `hello_app/templates/hello_app/` або додаток не в `INSTALLED_APPS` | Перевір шлях до файлу і `INSTALLED_APPS` |
| `NameError: name 'Note' is not defined` | `views.py` не імпортує модель | Додай `from .models import Note` у `views.py` |
| `ImportError` в urls.py | Помилка в `from . import views` | Перевір, що `views.py` існує в `hello_app/` |
| Django не бачить `hello_app` | Не додано в `INSTALLED_APPS` | Додай `"hello_app"` у `settings.py` |
| `Error: That port is already in use.` | Порт 8000 зайнятий | Зупини інший сервер або `python manage.py runserver 8001` |
| Не зупиняється сервер | — | Натисни `Ctrl + C` у терміналі |

---

## Що далі

- **Урок 35** — форми, CRUD, base-шаблон і Bootstrap: [крок 2 книги — ModelForm і CRUD](https://nikoriakviktor.github.io/notes_chat_app/tutorials/02_first_model/modelform_and_crud/), [крок 4 — шаблони і форми](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/).
- Замість `HttpResponse("текст")` реальні сторінки рендерять шаблони:
  ```python
  return render(request, "hello_app/index.html", {"name": "Дмитро"})
  ```
- Увесь маршрут від цього проєкту до готового застосунку з чатом — [**Zero to Hero**](https://nikoriakviktor.github.io/notes_chat_app/tutorials/) у Django-книзі; [головна сторінка книги](https://nikoriakviktor.github.io/notes_chat_app/), репозиторій [`NikoriakViktor/notes_chat_app`](https://github.com/NikoriakViktor/notes_chat_app).
