# Селектори і сервіси: хто читає базу, хто її змінює

> Довідник до [README проєкту](../README.md) і до презентації
> [«Селектори і сервіси»](../../Селектори%20і%20сервіси.html) у папці уроку.
> Загальна картина проєкту — [ARCHITECTURE.md](ARCHITECTURE.md).
>
> Увесь код — з реальних файлів `hello_app/selectors.py`, `hello_app/services.py`, `hello_app/views.py`, `hello_app/tests.py`.
> Глибше ця тема — в уроці 45 і в Django-книзі: [Services і selectors](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/services_selectors_full/).

## Зміст

1. [Проблема: view, яка робить усе](#1-проблема-view-яка-робить-усе)
2. [Рішення: кожному шару — одне питання](#2-рішення-кожному-шару--одне-питання)
3. [Картка селектора і картка сервісу](#3-картка-селектора-і-картка-сервісу)
4. [Як view їх викликає](#4-як-view-їх-викликає)
5. [Усі селектори](#5-усі-селектори)
6. [Усі сервіси](#6-усі-сервіси)
7. [Транзакції і тести без HTTP](#7-транзакції-і-тести-без-http)
8. [Так було → так стало: views не ходять у базу](#8-так-було--так-стало-views-не-ходять-у-базу)
9. [Коли це зайве](#9-коли-це-зайве)
10. [Перевір себе і вправа](#10-перевір-себе-і-вправа)

---

## 1. Проблема: view, яка робить усе

У `django_bootstrap_project` view створення нотатки коротка: `form.save()` — і готово. Там це правильно.
Але тут нотатка має власника, записник і теги, і до створення додаються правила.
Ось як виглядала б та сама view, якби все писати в ній:

```python
@login_required
def note_create(request):
    if request.method == 'POST':
        form = NoteForm(request.POST, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                note = Note.objects.create(
                    user=request.user,
                    title=form.cleaned_data['title'],
                    content=form.cleaned_data.get('content', ''),
                    priority=form.cleaned_data.get('priority', 1),
                    notebook=form.cleaned_data.get('notebook'),
                    is_pinned=form.cleaned_data.get('is_pinned', False),
                )
                tags = form.cleaned_data.get('tags')
                if tags:
                    own_tags = Tag.objects.filter(id__in=[t.id for t in tags], user=request.user)
                    note.tags.set(own_tags)
            messages.success(request, f'✅ Нотатку "{note.title}" створено!')
            return redirect('hello_app:note_detail', pk=note.pk)
    else:
        form = NoteForm(user=request.user)
    return render(request, 'hello_app/note_form.html', {'form': form, 'title': 'Нова нотатка', 'action': 'Створити'})
```

Вона працює. Що з нею не так:

| Вада | Як проявиться |
|---|---|
| Правило «теги тільки свої» написане у view | в уроці 36 з'явиться API — і правило доведеться **переписати** там ще раз. Забудеш — дірка |
| Щоб перевірити правило, треба HTTP | тест мусить логінитись, збирати POST, розбирати відповідь — заради трьох рядків логіки |
| У view змішано чотири справи | HTTP, перевірка даних, правила, запис у базу — читати важко, змінювати страшно |
| Запити розкидані по views | один список нотаток у трьох місцях фільтрується трохи по-різному; N+1 лікуєш у кожному окремо |

## 2. Рішення: кожному шару — одне питання

```mermaid
flowchart TD
    U["urls.py<br/>яка адреса → яка view"]
    V["views.py<br/>HTTP: request → response"]
    F["forms.py<br/>чи правильні дані?"]
    SEL["selectors.py<br/>ЩО ПОКАЗАТИ? тільки читання"]
    SVC["services.py<br/>ЩО ЗРОБИТИ? запис і правила"]
    M["models.py · ORM"]
    DB[("db.sqlite3")]
    T["шаблони<br/>як це виглядає"]
    U --> V
    V -- "request.POST" --> F
    F -- "cleaned_data" --> V
    V -- "user, фільтри" --> SEL
    V -- "прості аргументи" --> SVC
    SEL -- "QuerySet / об'єкт" --> V
    SVC -- "об'єкт / (ok, причина)" --> V
    SEL --> M
    SVC --> M
    M --> DB
    V -- "context" --> T
```

| Шар | Файл | Питання, на яке відповідає | Чого не робить |
|---|---|---|---|
| HTTP | `views.py` | що прийшло і що відповісти? | не пише запитів і правил |
| Перевірка | `forms.py` | чи можна довіряти цим даним? | не зберігає |
| Читання | `selectors.py` | що показати? | нічого не змінює |
| Запис | `services.py` | що зробити і за якими правилами? | не знає про HTTP |
| Дані | `models.py` | як це лежить у базі? | не знає, хто питає |

**Правило залежностей — стрілки тільки вниз.** View знає про selectors і services. Selectors і services **не знають** про view:
у них немає `request`, `redirect`, `messages`, `render`. Саме тому їх можна викликати звідки завгодно.

## 3. Картка селектора і картка сервісу

**Селектор**

| | |
|---|---|
| **Що це за річ** | функція, яка дістає дані з бази для показу |
| **Що знає** | які поля й зв'язки потрібні сторінці; як не зробити N+1 |
| **Що вміє** | фільтрувати за власником, сортувати, підтягувати пов'язане (`select_related`, `prefetch_related`), рахувати (`annotate`) |
| **Правила** | приймає прості аргументи (`user`, `pk`, фільтри), повертає QuerySet, об'єкт або `None`; завжди фільтрує за `user` |
| **Чого не робить** | не викликає `.save()`, `.create()`, `.update()`, `.delete()`; не бачить `request`; не повертає `HttpResponse` |

**Сервіс**

| | |
|---|---|
| **Що це за річ** | функція, яка змінює дані і стежить за бізнес-правилами |
| **Що знає** | правила предметної області: «теги тільки свої», «записник за замовчуванням один», «не можна поділитись із собою» |
| **Що вміє** | створити, змінити, видалити; кілька змін разом — у `transaction.atomic()` |
| **Правила** | приймає вже перевірені дані (`form.cleaned_data`) простими аргументами; повертає об'єкт або `(ok, причина)` |
| **Чого не робить** | не перевіряє формат (це форма); не робить `redirect`, не пише `messages`; не приймає `request` і форму |

Ці самі правила записані в коментарі вгорі кожного з двох файлів.

**Правило сортування «куди покласти рядок»:**

| Рядок | Куди |
|---|---|
| `request.method`, `request.GET.get('q')`, `redirect(...)`, `messages.success(...)`, `render(...)` | view |
| «заголовок обов'язковий», «назва тегу — малими літерами» | форма |
| `Note.objects.filter(user=user).select_related('notebook')` | selector |
| `Note.objects.create(...)`, `note.tags.set(...)`, «чужі теги відкинути» | service |

## 4. Як view їх викликає

### Читання: `GET /notes/`

`views.note_list` (скорочено) — бере з запиту рядки, викликає три селектори, віддає шаблону:

```python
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
    ...
})
```

Селектор `get_user_notes`:

```python
def get_user_notes(user, *, archived=False, notebook=None, tag=None, search=None):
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
```

Скільки запитів у базу: **2 на будь-яку кількість нотаток** — нотатки разом із записниками (JOIN) і всі теги одним запитом.
Це перевіряє тест `test_get_user_notes_has_no_n_plus_one` через `assertNumQueries(2)`.

### Запис: `POST /notes/new/`

`views.note_create` — реальний код:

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

Сервіс `create_note`:

```python
def create_note(*, user, title, content='', notebook=None, priority=1, is_pinned=False, tag_ids=None):
    with transaction.atomic():
        note = Note.objects.create(
            user=user, title=title, content=content, notebook=notebook, priority=priority,
            is_pinned=is_pinned,
        )
        if tag_ids:
            valid_tags = Tag.objects.filter(id__in=tag_ids, user=user)
            note.tags.set(valid_tags)
    return note
```

Що реально йде в базу, коли нотатку створюють із тегами (6 запитів, знято з SQLite):

```
BEGIN
INSERT INTO "hello_app_note" (...) VALUES (...) RETURNING "id"
SELECT ... FROM "hello_app_tag" WHERE ("id" IN (...) AND "user_id" = ...)
SELECT ... FROM "hello_app_note_tags" WHERE ...
INSERT OR IGNORE INTO "hello_app_note_tags" ("note_id", "tag_id") VALUES (...)
COMMIT
```

```mermaid
sequenceDiagram
    participant B as Браузер
    participant V as views.note_create
    participant F as NoteForm
    participant S as services.create_note
    participant DB as База
    B->>V: POST /notes/new/ (рядки)
    V->>F: NoteForm(request.POST, user=request.user)
    V->>F: is_valid()
    F-->>V: True + cleaned_data
    V->>S: create_note(user=…, title=…, tag_ids=…)
    S->>DB: BEGIN, INSERT note, INSERT теги, COMMIT
    S-->>V: note
    V-->>B: 302 → /notes/42/ + повідомлення
```

### Запис, у якому сервіс каже «ні»: `POST /todo/5/share/`

Форма перевірила лише формат (ім'я не порожнє). Чи **можна** ділитися — вирішує сервіс:

```python
def share_todo_list(todo_list, username):
    from django.contrib.auth.models import User
    try:
        user = User.objects.get(username=username)
    except User.DoesNotExist:
        return False, f'Користувача «{username}» не знайдено.'
    if user == todo_list.user:
        return False, 'Не можна поділитись із собою.'
    todo_list.shared_with.add(user)
    return True, ''
```

View лише переводить відповідь сервісу на мову HTTP:

```python
ok, msg = services.share_todo_list(todo, username)
if ok:
    messages.success(request, f'✅ Список поділено з «{username}».')
else:
    error = msg
```

Сервіс **повертає причину**, а не пише `messages.error(...)`: він не знає, хто його викликав — сторінка, API чи тест.

## 5. Усі селектори

`hello_app/selectors.py` — 23 функції і два помічники: `_pk(value)` (рядок з адреси → число, сміття → `None`)
і `_shared_or_own(user)` (умова «власник АБО з ним поділились»).

Правило для одного об'єкта однакове скрізь: **немає або чужий → `None`**. Як на це відповісти (404) — вирішує view.

| Функція | Що повертає |
|---|---|
| **Нотатки** | |
| `get_user_notes(user, *, archived=False, notebook=None, tag=None, search=None)` | нотатки для списку `/notes/`: закріплені → за пріоритетом → нові зверху; записник і теги — без N+1 |
| `get_note_detail(user, note_id)` | одна нотатка із записником, тегами і майбутніми нагадуваннями (`note.upcoming_reminders`); чужа або відсутня → `None` |
| `get_own_note(user, pk)` | нотатка користувача, щоб змінити, видалити чи додати нагадування; чужа → `None` |
| `get_pinned_notes(user, limit=5)` | закріплені неархівні нотатки. **Ніде не викликається** |
| **Записники і теги** | |
| `get_user_notebooks(user)` | записники з лічильником `note_count` (архівні не рахуються) |
| `get_own_notebook(user, pk)` | записник користувача (редагування, видалення, фільтр `?notebook=`); чужий або сміття в `pk` → `None` |
| `get_own_tag(user, pk)` | тег користувача для фільтра `?tag=`; чужий або сміття в `pk` → `None` |
| `get_user_tags(user)` | теги за алфавітом з `note_count` — для sidebar |
| **Списки справ** | |
| `get_user_todo_lists(user)` | власні списки з `total_items` і `done_items`; незавершені зверху |
| `get_shared_todo_lists(user)` | списки, якими з користувачем поділились |
| `get_todo_list_detail(user, pk)` | список з пунктами для власника або гостя; немає доступу → `None` |
| `get_own_todo_list(user, pk)` | список, яким користувач **володіє** (редагувати, видаляти, ділитися); гість → `None` |
| `get_accessible_todo_item(user, pk)` | пункт, який можна відмітити: список власний або поділений |
| `get_own_todo_item(user, pk)` | пункт з власного списку — видаляти може лише власник |
| **Списки покупок** | |
| `get_user_shopping_lists(user)` | власні списки з `total_items` і `pending_items` |
| `get_shared_shopping_lists(user)` | списки, якими поділились |
| `get_shopping_list_detail(user, pk)` | список з товарами для власника або гостя; немає доступу → `None` |
| `get_own_shopping_list(user, pk)` | список, яким користувач володіє |
| `get_accessible_shop_item(user, pk)` | товар, який можна відмітити купленим: список власний або поділений |
| `get_own_shop_item(user, pk)` | товар з власного списку — видаляти може лише власник |
| **Нагадування** | |
| `get_own_reminder(user, pk)` | нагадування до нотатки користувача |
| `get_pending_reminders()` | нагадування, час яких настав, а їх ще не надіслано — для майбутньої фонової задачі. **Ніде не викликається** |
| **Sidebar** | |
| `get_sidebar_counts(user)` | `{'todo': …, 'shopping': …}` — незавершені списки справ і всі списки покупок (власні + поділені) |

Хто викликає селектори: `views.py` і `context_processors.py`. Ні ті, ні інші самі в базу не ходять.

## 6. Усі сервіси

`hello_app/services.py` — 28 функцій. 🔒 — усередині `transaction.atomic()`.

| Функція | Що робить і яке правило тримає |
|---|---|
| **Нотатки** | |
| `create_note(*, user, title, content='', notebook=None, priority=1, is_pinned=False, tag_ids=None)` 🔒 | створює нотатку і прив'язує теги; **чужі теги мовчки відкидає** |
| `update_note(note, *, title=None, …, tag_ids=None)` | оновлює лише передані поля (`None` = «не чіпати»); `tag_ids` замінює набір тегів |
| `delete_note(note)` | видаляє нотатку (нагадування — каскадом) |
| `toggle_pin_note(note)` | перемикає «закріплено» одним UPDATE. **Ніде не викликається** |
| `archive_note(note)` | позначає архівною. Викликається лише в тесті |
| **Записники і теги** | |
| `create_notebook(*, user, title, description='', color='#4A90E2', is_default=False)` 🔒 | створює записник; **записник за замовчуванням — один**: з попереднього прапорець знімається |
| `update_notebook(notebook, *, title, description='', color, is_default)` 🔒 | оновлює; те саме правило |
| `delete_notebook(notebook)` | видаляє; нотатки лишаються без записника (`SET_NULL`) |
| `create_or_get_tag(*, user, name, color='#808080')` | повертає тег з такою назвою або створює новий |
| **Списки справ** | |
| `create_todo_list(*, user, title, description='')` | створює список |
| `update_todo_list(todo_list, *, title, description='')` | змінює назву й опис |
| `delete_todo_list(todo_list)` | видаляє список з пунктами |
| `complete_todo_list(todo_list)` 🔒 | усі пункти — виконані, список — завершений. **Ніде не викликається** |
| `share_todo_list(todo_list, username)` | дає доступ; **користувач має існувати, ділитися із собою не можна**; повертає `(True, '')` або `(False, причина)` |
| `unshare_todo_list(todo_list, username)` | забирає доступ |
| `add_todo_item(todo_list, *, text, due_date=None)` | додає пункт **у кінець** (`order_position` = найбільший + 1) |
| `toggle_todo_item(item)` | перемикає «виконано» одним UPDATE |
| `delete_todo_item(item)` | видаляє пункт |
| **Списки покупок** | |
| `create_shopping_list(*, user, title, store_name='')` | створює список |
| `update_shopping_list(shopping_list, *, title, store_name='')` | змінює назву й магазин |
| `delete_shopping_list(shopping_list)` | видаляє список з товарами |
| `share_shopping_list(shopping_list, username)` | як `share_todo_list` |
| `unshare_shopping_list(shopping_list, username)` | забирає доступ |
| `add_shop_item(shopping_list, *, name, quantity=1, unit='шт', estimated_price=None)` | додає товар |
| `toggle_shop_item_purchased(item)` | перемикає «куплено» |
| `delete_shop_item(item)` | видаляє товар |
| **Нагадування** | |
| `create_reminder(*, note, remind_at, message='', repeat_pattern='none')` | створює нагадування до нотатки |
| `delete_reminder(reminder)` | видаляє нагадування |

> Зірочка `*` у підписі означає «далі тільки іменовані аргументи»: `services.create_note(user=…, title=…)`.
> Так у виклику завжди видно, що є що, і неможливо переплутати порядок.

Хто викликає сервіси: тільки `views.py` (і тести).

## 7. Транзакції і тести без HTTP

### Транзакція: або все, або нічого

`create_notebook` робить дві зміни: знімає прапорець зі старого записника і створює новий.

```python
def create_notebook(*, user, title, description='', color='#4A90E2', is_default=False):
    with transaction.atomic():
        if is_default:
            Notebook.objects.filter(user=user, is_default=True).update(is_default=False)
        return Notebook.objects.create(
            user=user, title=title, description=description, color=color, is_default=is_default
        )
```

Без `transaction.atomic()` можливий збій посередині: прапорець зі старого вже зняли, а новий записник не створився —
у користувача **жодного** записника за замовчуванням. З транзакцією перша зміна скасується разом із другою.

Транзакції в проєкті: `create_note`, `create_notebook`, `update_notebook`, `complete_todo_list`.
Транзакція живе в сервісі, а не у view: тільки сервіс знає, які зміни мають статися разом.

### Тест без HTTP

Правило «чужі теги відкидаються» перевіряється викликом функції — без клієнта, URL, форми і шаблону:

```python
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
```

Запусти тільки тести шарів:

```
python manage.py test hello_app.tests.ServiceTests hello_app.tests.SelectorTests hello_app.tests.AccessRuleTests
```

Усі тести проєкту:

```
python manage.py test
```

Справжній вивід:

```
Found 19 test(s).
...................
----------------------------------------------------------------------
Ran 19 tests in 3.512s

OK
```

| Клас | Тестів | Як перевіряє |
|---|---|---|
| `LoginRequiredTests`, `CrispyFormTests`, `NoteCreateTests`, `SidebarContextTests` | 6 | через HTTP: тестовий клієнт відкриває сторінки |
| `ServiceTests` | 5 | прямий виклик сервісу |
| `SelectorTests` | 3 | прямий виклик селектора + `assertNumQueries` |
| `AccessRuleTests` | 5 | правило доступу: селектор повертає `None`, view відповідає 404; список, поділений з двома, відкривається; у `views.py` немає `.objects.` |

## 8. Так було → так стало: views не ходять у базу

Проєкт ріс поступово, і якийсь час шари «протікали»: 16 views брали об'єкт через `get_object_or_404`,
`note_list` сам робив `Tag.objects.get(...)`, а context processor рахував лічильники запитами до моделей. Це виправлено.

### Правило

**View у базу не ходить. Селектор повертає `None`, view відповідає 404 через `found()`.**

У `views.py` немає жодного `Model.objects` і жодного `get_object_or_404`. Правило «хто бачить цей об'єкт» живе в одному
місці — `selectors.py`, тому API в уроці 36 візьме ті самі функції й отримає ті самі правила доступу.

**Так було** (`views.py`):

```python
@login_required
def note_edit(request, pk):
    note = get_object_or_404(Note, pk=pk, user=request.user)
    ...
```

View сама знала модель, сама писала фільтр `user=request.user` — і так у 16 місцях. Забудеш `user=` в одному — чужа нотатка відкриється.

**Так стало** — селектор (`selectors.py`):

```python
def get_own_note(user, pk):
    """Нотатка користувача, щоб її змінити чи видалити, або додати нагадування. Чужа → None."""
    return Note.objects.filter(pk=_pk(pk), user=user).first()
```

і view (`views.py`):

```python
def found(obj):
    """None від селектора → сторінка 404. Інакше — сам об'єкт."""
    if obj is None:
        raise Http404
    return obj
```

```python
@login_required
def note_edit(request, pk):
    note = found(selectors.get_own_note(request.user, pk))
```

Чому селектор повертає `None`, а не кидає `Http404` сам? Бо 404 — це слово HTTP, а селектор про HTTP не знає.
API на той самий `None` відповість JSON-помилкою, команда — рядком у консолі.

### Що саме змінилось

| Де | Так було | Так стало |
|---|---|---|
| 16 views (`note_edit`, `note_delete`, `notebook_edit`, `todo_list_share`, `todo_item_toggle`, `reminder_delete` …) | `get_object_or_404(Модель, pk=pk, user=request.user)` | `found(selectors.get_own_…(request.user, pk))` |
| `views.note_list` | `Tag.objects.get(...)` і `Notebook.objects.get(...)` для фільтрів | `selectors.get_own_tag`, `selectors.get_own_notebook`; сміття в `?tag=abc` → `None`, фільтр просто не діє |
| `todo_item_toggle`, `shop_item_toggle` | перевірка «власник або гість» у view | `get_accessible_todo_item`, `get_accessible_shop_item` |
| `context_processors.sidebar_context` | `TodoList.objects…count()` і `ShoppingList.objects…count()` | `selectors.get_sidebar_counts(user)` |
| `views.notebook_create` | поле `description` view зберігала сама: сервіс не мав такого параметра | `services.create_notebook(..., description=...)` |
| «не знайдено» | `get_note_detail` кидав `Note.DoesNotExist`, а `get_todo_list_detail` повертав `None` | усі селектори одного об'єкта повертають `None` |
| `get_todo_list_detail`, `get_shopping_list_detail` | `.get(Q(user=user) \| Q(shared_with=user), pk=pk)` → 500 у власника списку, поділеного з двома | `.filter(...).distinct().first()` — див. нижче |

Тепер це тримає тест: `AccessRuleTests.test_views_never_query_the_database_directly` читає `views.py` і перевіряє,
що там немає `.objects.` і `get_object_or_404`.

### Чому тут `.distinct()`

```python
def get_todo_list_detail(user, pk):
    return TodoList.objects.prefetch_related(
        'items', 'shared_with'
    ).filter(_shared_or_own(user), pk=pk).distinct().first()
```

Умова `Q(user=user) | Q(shared_with=user)` змушує Django приєднати (`JOIN`) таблицю доступів `shared_with`.
Список, поділений із Бобом та Іваном, у результаті JOIN стає **двома рядками** — по рядку на кожного гостя, і обидва
проходять перевірку «власник — Олена».

| Список | рядок JOIN | `user = Олена`? |
|---|---|---|
| «Тиждень» | гість Боб | так |
| «Тиждень» | гість Іван | так |

Раніше селектор брав результат через `.get(...)`, а `.get()` вимагає **рівно один** рядок — тож власник отримував
`MultipleObjectsReturned` і сторінку 500, щойно поділився списком із двома людьми. `.distinct()` прибирає повтори.
Без нього ламаються й лічильники: `get_sidebar_counts` порахував би цей один список двічі.
Тест, який стереже це місце: `AccessRuleTests.test_list_shared_with_two_users_opens_for_owner`.

### Що ще лишилось

| Що | Деталі |
|---|---|
| `views.shopping_list_detail` | суму `total_price` рахує view — краще селектор або метод моделі |
| Невикористані функції | `get_pinned_notes`, `get_pending_reminders`, `toggle_pin_note`, `complete_todo_list` ніхто не викликає; `archive_note` — лише тест |
| **Записник не можна прибрати з нотатки** | відредагуй нотатку, вибери «Без записника», збережи — записник лишився: у `update_note` значення `notebook=None` означає «не чіпати» |
| **Пошук не знаходить «План» за запитом «пла»** | у SQLite `icontains` не вміє порівнювати кирилицю без урахування регістру. У PostgreSQL працює |
| Попередження при запуску | `RemovedInDjango60Warning` про `CheckConstraint(check=…)` — у Django 5.1+ параметр називається `condition=` |

## 9. Коли це зайве

Шари — не безкоштовні: більше файлів, більше стрибків при читанні коду.

| Залиш `form.save()` у view, якщо… | Виноси в selectors/services, якщо… |
|---|---|
| одна модель, без власника і правил | є правила, які легко забути («тільки свої», «лише один») |
| ту саму дію викликає одне місце | ту саму дію викликатимуть сторінка, API, команда, бот |
| CRUD «як є» | одна дія змінює кілька таблиць |
| прототип на вечір | проєкт ростиме |

`django_bootstrap_project` — приклад першого стовпчика: там `form.save()` у view, і це правильно.

**Куди це росте.** Той самий `services.create_note(...)` без змін викличуть:

```mermaid
flowchart LR
    W["views.py<br/>сторінка сайту"] --> S["services.create_note()"]
    A["API · урок 36<br/>DRF serializer"] --> S
    C["management command<br/>імпорт із файла"] --> S
    T["Telegram-бот"] --> S
    X["тест"] --> S
    S --> DB[("База")]
```

Правило «теги тільки свої» написане один раз — і діє для всіх п'яти.

## 10. Перевір себе і вправа

1. Чому сервіс не приймає `request`?
2. Де перевіряється «заголовок не порожній», а де — «не можна поділитись із собою»? Чому не в одному місці?
3. Скільки запитів зробить `get_user_notes` для 5 нотаток? А для 500?
4. Що станеться з базою, якщо `create_note` впаде на рядку `note.tags.set(...)`?
5. Чому `share_todo_list` повертає `(False, 'причина')`, а не викликає `messages.error`?
6. Чому `get_own_note` повертає `None`, а не кидає `Http404` сам?

<details>
<summary>Відповіді</summary>

1. Щоб його можна було викликати без HTTP: з тесту, API, команди. `request` є тільки у view.
2. Формат — у формі (`is_valid()`), бізнес-правило — у сервісі. Форма не знає, чий це список; сервіс знає.
3. Два і два: кількість запитів не залежить від кількості нотаток (`select_related` + `prefetch_related`).
4. Нічого: `transaction.atomic()` скасує і створення нотатки.
5. Сервіс не знає про HTTP. Причину він повертає, а як її показати — вирішує той, хто викликав.
6. 404 — це відповідь HTTP, а селектор про HTTP не знає. `None` view перетворює на 404 через `found()`, API — на JSON-помилку.

</details>

**Вправа: «спочатку тест» — навіщо `.distinct()` у лічильниках.**

1. У `hello_app/tests.py` в клас `SelectorTests` додай тест: Олена ділиться списком справ із Бобом **та** Іваном,
   а ти перевіряєш `self.assertEqual(selectors.get_sidebar_counts(self.olena)['todo'], 1)`.
2. Тимчасово прибери `.distinct()` у `get_sidebar_counts` (рядок `'todo': ...`) і запусти тести — побачиш `AssertionError: 2 != 1`.

```
python manage.py test hello_app.tests.SelectorTests
```

3. Поверни `.distinct()` і запусти тести знову — має бути `OK`.
4. Зверни увагу: ти побачив помилку JOIN, **жодного разу не відкривши браузер**.

**Ще дві вправи:** перенеси підрахунок `total_price` з `views.shopping_list_detail` у селектор; додай у `services.update_note`
спосіб прибрати записник (наприклад, окремий аргумент `clear_notebook=False`) і тест на нього.
