# Crispy Forms у CrispyNotes — довідник

> Усе на цій сторінці відрендерено по-справжньому на цьому проєкті: Django 5.2, django-crispy-forms 2.7, crispy-bootstrap5 2026.9.
> Інтерактивна версія — презентація [`Як працює Crispy.html`](../../Як%20працює%20Crispy.html).

## Зміст

1. Головна ідея
2. Підключення
3. Що відбувається на `{% crispy form %}`
4. NoteForm рядок за рядком
5. FormHelper: усі атрибути
6. Об’єкти Layout, які є в проєкті
7. Layout → HTML: справжній вивід NoteForm
8. Тег `{% crispy %}` і фільтр `|crispy`
9. `form_tag = False` і CSRF
10. Помилки валідації
11. Об’єкти, яких у проєкті немає
12. Шпаргалка «хочу → пиши»
13. Типові помилки
14. Коли crispy не потрібен

## 1. Головна ідея

Ми перестаємо **писати** HTML форми і починаємо **описувати** її структуру Python-об’єктами. HTML стає результатом, який генерує crispy.

| | Було (рівень 2, Bootstrap вручну) | Стало (рівень 3, crispy) |
|---|---|---|
| `forms.py` | поля + `widgets` з класами + валідація (30 рядків) | поля + валідація + `FormHelper` + `Layout` (55 рядків) |
| шаблон | label + input + помилка + help для кожного поля (78 рядків) | `{% crispy form %}` (1 рядок) |
| де описано вигляд | у двох файлах одразу | в одному місці, Python-кодом |

Числа — для `NoteForm` на 6 полів, написаної обома способами. Валідація, `is_valid()`, `cleaned_data`, view і redirect після POST **не змінюються**: crispy стоїть лише між формою і HTML.

Знайома аналогія — ORM: ти описуєш модель, а SQL генерує Django. Тут ти описуєш форму, а HTML генерує crispy.

```mermaid
flowchart LR
  V["View<br>render(..., {'form': form})"] --> T["{% crispy form %}"]
  F["Django Form<br>поля, errors"] --> T
  H["FormHelper<br>тег form"] --> T
  L["Layout<br>дерево розмітки"] --> T
  T --> P["crispy-bootstrap5<br>шматки HTML"]
  P --> O["HTML з класами Bootstrap"]
  O --> B["Браузер + Bootstrap CSS"]
```

## 2. Підключення

Два пакети в `requirements.txt`:

```text
django-crispy-forms>=2.3
crispy-bootstrap5>=2024.2
```

Чотири рядки в `hello_project/settings.py`:

```python
INSTALLED_APPS = [
    ...
    "crispy_forms",
    "crispy_bootstrap5",
    "hello_app",
]

CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"
```

Один рядок угорі кожного шаблону з формою:

```django
{% load crispy_forms_tags %}
```

Bootstrap CSS crispy **не підключає**: він лишається тегом `<link>` у `templates/base.html`. Crispy додає лише класи.

## 3. Що відбувається на `{% crispy form %}`

1. View кладе об’єкт форми в контекст: `render(request, 'hello_app/note_form.html', {'form': form, ...})`.
2. Шаблон доходить до тега `{% crispy form %}`.
3. Тег бере `form` з контексту і шукає атрибут `form.helper`.
4. З helper-а читає налаштування тега `<form>` (`form_method`, `form_id`...) і дерево `helper.layout`.
5. Обходить дерево Layout зверху вниз. Контейнер (`Fieldset`, `Row`, `Column`, `Div`) спершу рендерить дітей, потім загортає їх.
6. Для кожного поля питає у Django-форми label, віджет, значення і помилки (`form['title']`).
7. Шматок HTML для поля складає шаблон `bootstrap5/field.html` з пакета `crispy-bootstrap5` — саме він дописує `form-control`.
8. Шаблон `whole_uni_form.html` загортає все в `<form>` і додає CSRF-токен.
9. Браузер отримує готовий HTML, а Bootstrap CSS перетворює класи на вигляд.

Після невдалого POST відбувається те саме, з тим самим Layout. Різниця одна: `form['title'].errors` тепер не порожній, і в `field.html` спрацьовує гілка `{% if field.errors %}`.

## 4. NoteForm рядок за рядком

Скорочено з `hello_app/forms.py`:

```python
from crispy_forms.helper import FormHelper
from crispy_forms.layout import Layout, Row, Column, Fieldset, Submit, Field

class NoteForm(forms.ModelForm):
    class Meta: …            # model, fields, labels, help_texts

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.helper = FormHelper()
        self.helper.form_method = 'post'
        self.helper.layout = Layout(
            Fieldset('Основна інформація',
                Field('title', placeholder='Назва нотатки...', autofocus=True),
                Row(
                    Column('priority', css_class='col-md-4'),
                    Column('notebook', css_class='col-md-8'),
                ),
            ),
            Fieldset('Зміст нотатки', Field('content', rows=4, …)),
            Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),
        )
```

| Рядок | Що він робить |
|---|---|
| `from crispy_forms.helper import FormHelper` | **FormHelper** — клас із ядра `django-crispy-forms`. Його об’єкт зберігає налаштування тега `` і Layout. |
| `from crispy_forms.layout import Layout, Row, Column, Fieldset, Submit, Field` | **Об’єкти розмітки.** Кожен — маленький клас, що вміє перетворити себе на шматок HTML. У проєкті є ще `Div` і `HTML` — з того самого модуля. |
| `class NoteForm(forms.ModelForm):` | Звичайна `ModelForm` з уроку про форми. Crispy не потребує особливого базового класу. |
| `class Meta: …            # model, fields, labels, help_texts` | `Meta` без змін: які поля, які підписи. Зверни увагу — блоку `widgets` з класами тут уже немає. |
| `def __init__(self, *args, user=None, **kwargs):` | **Чому `__init__`?** Helper потрібен **кожному екземпляру** форми, і йому вже мають бути доступні готові поля. `user=None` — наш власний іменований аргумент: view передає `NoteForm(request.POST, user=request.user)`. Він названий у підписі окремо, тому **не потрапляє** в `**kwargs`. |
| `super().__init__(*args, **kwargs)` | **Спершу — батьківський конструктор.** Саме він створює `self.fields`. Якби `user` лишився в `kwargs`, Django впав би: `TypeError: BaseModelForm.__init__() got an unexpected keyword argument 'user'`. Після цього рядка можна фільтрувати `self.fields['notebook'].queryset` за користувачем. |
| `self.helper = FormHelper()` | **Створюємо helper** і кладемо в атрибут з назвою саме `helper` — тег `{% crispy form %}` шукає `form.helper`. Інша назва — і crispy його не знайде. |
| `self.helper.form_method = 'post'` | Атрибут `method` тега форми. Для `post` crispy сам додає CSRF-токен. (Це і так значення за замовчуванням — рядок написано для ясності.) |
| `self.helper.layout = Layout(` | **Дерево розмітки.** Усе, що всередині дужок, — діти Layout у порядку показу на сторінці. |
| `Fieldset('Основна інформація',` | **Fieldset**: перший аргумент — текст заголовка секції, решта — діти. |
| `Field('title', placeholder='Назва нотатки...', autofocus=True),` | **Field**: назва поля форми + будь-які HTML-атрибути для ``. |
| `Row(` | **Row**: рядок сітки Bootstrap. |
| `Column('priority', css_class='col-md-4'),` | **Column**: колонка сітки; ширина — класом Bootstrap. |
| `Column('notebook', css_class='col-md-8'),` | Друга колонка: 4 + 8 = 12. |
| `Fieldset('Зміст нотатки', Field('content', rows=4, …)),` | Ще одна секція з одним полем. |
| `Submit('submit', 'Зберегти нотатку', css_class='btn btn-primary me-2'),` | **Submit**: кнопка. Перший аргумент — `name`, другий — текст на кнопці. |
| `)` | Кінець Layout. На цьому опис вигляду форми завершено — шаблону лишається `{% crispy form %}`. |

## 5. FormHelper: усі атрибути

`FormHelper` створюється в `__init__` форми і живе в `self.helper`. Стовпчик «У проєкті» показує, що справді є в `hello_app/forms.py` і `views.py`.

| Атрибут | Типово | У проєкті | Що змінює |
|---|---|---|---|
| `form_method` | 'post' | так | Метод форми. Для `post` crispy сам додає CSRF-токен; для `get` — ні. |
| `form_id` | — | так | Атрибут `id` тега форми. Тест `test_form_page_renders_layout` шукає саме його. |
| `form_action` | — (та сама адреса) | так | Куди відправити форму. У проєкті його задає **view**: адреса залежить від нотатки. Приймає і назву маршруту — тоді crispy сам робить `reverse`. |
| `form_tag` | True | так | Не малювати ``: його вже написано в шаблоні (`TodoItemForm`, `ShopItemForm`). CSRF-токен crispy однаково додає. |
| `form_show_labels` | True | так | Без `` у всіх полів — для компактного рядка «поле + кнопка». |
| `layout` | усі поля підряд | так | Дерево розмітки. Без нього crispy покаже всі поля підряд і **без кнопки**. |
| `form_class` | — | — | Класи тега ``. |
| `attrs` | {} | — | Будь-які інші атрибути тега форми. `novalidate` вимикає перевірку в браузері — зручно, щоб побачити помилки від Django. |
| `disable_csrf` | False | — | Не додавати CSRF-токен. Потрібно рідко — наприклад, коли токен уже стоїть у твоєму ``. |
| `label_class / field_class` | — | — | **Горизонтальна форма:** підпис ліворуч, поле праворуч. Кожне поле стає рядком сітки. |
| `form_show_errors` | True | — | Сховати **текст** помилок. Червона рамка `is-invalid` лишається — перевірено. |
| `error_text_inline` | True | — | Помилка абзацом `` замість ``, і стоїть після help_text. |
| `help_text_inline` | False | — | Підказка в `` замість `` — в один рядок з полем. |
| `render_unmentioned_fields` | False | — | Домалювати в кінці поля, яких немає в Layout. Страховка від «забув поле». |
| `include_media` | True | — | Чи вставляти JS/CSS віджетів (`form.media`) разом із формою. |
| `add_input(…)` | — | — | Кнопка **після** всіх полів, в окремій обгортці. Зручно, коли Layout немає. У проєкті кнопки стоять у Layout — так видно, де саме вони намалюються. |

### `form_method`

```python
self.helper.form_method = 'post'
```

Що виходить:

```html
<form method="post">
  <input type="hidden" name="csrfmiddlewaretoken" value="…">
```

### `form_id`

```python
self.helper.form_id = 'note-form'
```

Що виходить:

```html
<form id="note-form" method="post">
```

### `form_action`

```python
# views.py · note_detail
reminder_form = ReminderForm()
reminder_form.helper.form_action = reverse('hello_app:reminder_create', args=[pk])
```

Що виходить:

```html
<form action="/notes/1/reminders/add/" method="post">
```

### `form_tag`

```python
self.helper.form_tag = False
```

Що виходить:

```html
<input type="hidden" name="csrfmiddlewaretoken" value="…">
<div id="div_id_title" class="mb-3"> … </div>
(тега <form> немає)
```

### `form_show_labels`

```python
self.helper.form_show_labels = False
```

Що виходить:

```html
<div id="div_id_title" class="mb-3">
  <input type="text" name="title" … class="textinput form-control" …>
</div>
```

### `layout`

```python
self.helper.layout = Layout(…)
```

Що виходить:

```html
… поля в порядку й обгортках з Layout …
```

### `form_class`

```python
self.helper.form_class = 'border p-3'
```

Що виходить:

```html
<form class="border p-3" method="post">
```

### `attrs`

```python
self.helper.attrs = {'data-x': '1', 'novalidate': ''}
```

Що виходить:

```html
<form data-x="1" novalidate="" method="post">
```

### `disable_csrf`

```python
self.helper.disable_csrf = True
```

Що виходить:

```html
<form method="post">
  (токена немає)
```

### `label_class / field_class`

```python
self.helper.form_class = 'form-horizontal'
self.helper.label_class = 'col-lg-2'
self.helper.field_class = 'col-lg-8'
```

Що виходить:

```html
<div id="div_id_title" class="mb-3 row">
  <label for="id_title" class="col-form-label pt-0 col-lg-2 requiredField">Заголовок…</label>
  <div class="col-lg-8">
    <input … class="textinput form-control" …>
  </div>
</div>
```

### `form_show_errors`

```python
self.helper.form_show_errors = False
```

Що виходить:

```html
<input … class="textinput form-control is-invalid" aria-invalid="true" …>
(блоку invalid-feedback немає)
```

### `error_text_inline`

```python
self.helper.error_text_inline = False
```

Що виходить:

```html
<div id="id_title_error" class="invalid-feedback">
  <p id="error_1_id_title"><strong>Це поле обов&#x27;язкове.</strong></p>
</div>
```

### `help_text_inline`

```python
self.helper.help_text_inline = True
```

Що виходить:

```html
<span id="id_title_helptext" class="form-text">До 200 символів.</span>
```

### `render_unmentioned_fields`

```python
self.helper.render_unmentioned_fields = True
```

Що виходить:

```html
… поля з Layout …
<div id="div_id_content" class="mb-3"> … </div>   ← не було в Layout
<div id="div_id_price" class="mb-3"> … </div>     ← не було в Layout
```

### `include_media`

```python
self.helper.include_media = False
```

Що виходить:

```html
(теги <script>/<link> з form.media не додаються)
```

### `add_input(…)`

```python
self.helper.add_input(Submit('save', 'Зберегти'))
```

Що виходить:

```html
… усі поля …
<div class="mb-3">
  <div class="">
    <input type="submit" name="save" value="Зберегти" class="btn btn-primary" id="submit-id-save">
  </div>
</div>
```

## 6. Об’єкти Layout, які є в проєкті

Усі вісім імпортуються з `crispy_forms.layout`:

```python
from crispy_forms.helper import FormHelper
from crispy_forms.layout import (
    Layout, Submit, Row, Column, Fieldset, HTML, Div, Field
)
```

### Layout

- **Що це.** Корінь дерева: список дітей у порядку показу.
- **Аргументи.** `Layout(*діти)`. Дитина — об’єкт розмітки або просто рядок з назвою поля.
- **Ідея Bootstrap.** Власного HTML не має. Це порядок і вкладеність.
- **Типова помилка.** Поле з `Meta.fields` не згадане в Layout → його **немає на сторінці**, помилок теж. Обов’язкове поле робить форму «вічно невалідною». Страховка: `helper.render_unmentioned_fields = True`.

```python
Layout(
    'title',
    Submit('save', 'Зберегти'),
)
```

```html
<div id="div_id_title" class="mb-3"> … </div>
<input type="submit" name="save" value="Зберегти" class="btn btn-primary" id="submit-id-save">
```

### Fieldset

- **Що це.** Секція форми із заголовком.
- **Аргументи.** `Fieldset(legend, *діти, css_class=…, css_id=…)`. **Перший аргумент — завжди заголовок**, а не поле. Заголовок — шаблон Django: `{{ змінні }}` працюють.
- **Ідея Bootstrap.** Звичайні теги HTML ``. Вигляд заголовка в проєкті задає правило `fieldset legend` з `app.css`.
- **Типова помилка.** Забув заголовок: `Fieldset('title', 'content')` — слово `title` стане **заголовком секції**, а поле заголовка зникне. Помилки не буде. Без заголовка: `Fieldset('', …)`.

```python
Fieldset('Основне', 'title', css_class='border p-2', css_id='fs1')
```

```html
<fieldset id="fs1" class="border p-2">
  <legend>Основне</legend>
  <div id="div_id_title" class="mb-3"> … </div>
</fieldset>
```

### Field

- **Що це.** Одне поле форми разом з усім навколо: обгортка, підпис, віджет, помилки, підказка.
- **Аргументи.** `Field(назва, css_class=…, wrapper_class=…, **атрибути)`. `css_class` — клас **на input**; `wrapper_class` — клас **на обгортку**; усе інше стає HTML-атрибутами віджета, а `_` у назві перетворюється на `-`.
- **Ідея Bootstrap.** Група поля Bootstrap: `mb-3` + `form-label` + `form-control` + `form-text`. Усі ці класи додає template pack.
- **Типова помилка.** Помилка в назві: `Field('titel')` → поля немає, сторінка відкривається; у консолі `Could not resolve form field 'titel'.` Ще дві дрібниці: `css_id` у Field **не** міняє `id` (виходить атрибут `css-id="…"`), а `autofocus=True` дає `autofocus="True"`, а не атрибут без значення — браузеру досить, що атрибут є.

**Про `placeholder`, `rows`, `autofocus`.** Це звичайні атрибути HTML, їх виконує браузер. `placeholder` — сіра підказка в порожньому полі. `rows` — висота `<textarea>` в рядках. `autofocus` — курсор одразу стоїть у полі після завантаження сторінки (на телефоні відкриє клавіатуру); на сторінці такий атрибут має бути один. Загальне правило: **невідомий іменований аргумент `Field` стає атрибутом HTML**, а `_` в назві перетворюється на `-` (`data_bs_toggle` → `data-bs-toggle`). `autofocus=True` crispy виводить як `autofocus="True"` — браузеру досить, що атрибут є.

```python
Field('title', placeholder='Назва', css_class='form-control-lg',
      wrapper_class='col-6', data_bs_toggle='tooltip', autofocus=True)
```

```html
<div id="div_id_title" class="mb-3 col-6">
  <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
  <input type="text" name="title" maxlength="200" class="form-control-lg textinput form-control"
         placeholder="Назва" data-bs-toggle="tooltip" autofocus="True" required id="id_title">
  <div id="id_title_helptext" class="form-text">До 200 символів.</div>
</div>
```

### Row

- **Що це.** Рядок сітки.
- **Аргументи.** `Row(*діти, css_class=…, css_id=…)`. Класи з `css_class` **додаються** до `row`.
- **Ідея Bootstrap.** Сітка з презентації «Як працює Bootstrap»: `row` — контейнер на 12 частин, усередині — `col-*`.
- **Типова помилка.** Поля прямо в `Row('priority', 'notebook')` без Column: вони опиняться всередині `div.row` без класу колонки — і стануть одне під одним на всю ширину.

```python
Row(Column(…), Column(…), css_class='g-2', css_id='r1')
```

```html
<div id="r1" class="row g-2">
  … колонки …
</div>
```

### Column

- **Що це.** Колонка сітки всередині Row.
- **Аргументи.** `Column(*діти, css_class=…, css_id=…)`. Якщо в `css_class` є клас `col-…` — береться він. Якщо немає — crispy сам ставить `col-md` (рівні частки) і дописує твої класи.
- **Ідея Bootstrap.** `col-md-4` = 4 частини з 12, починаючи з екрана `md` (≥ 768 px). На телефоні колонки самі стають одна під одною.
- **Типова помилка.** Column без Row: `Layout(Column('title', css_class='col-md-4'), Column(…))` дає два `div.col-md-4` без `div.row` — поля вузькі, але стоять **одне під одним**, а не поруч. Помилки немає. І сума ширин у рядку має бути ≤ 12.

```python
Column('priority', css_class='col-md-4')
Column('title', css_class='mb-2')        # без col-*
Column('price')                          # без css_class
```

```html
<div class="col-md-4"> … </div>
<div class="col-md mb-2"> … </div>
<div class="col-md "> … </div>
```

### Div

- **Що це.** Довільна обгортка  з твоїми класами.
- **Аргументи.** `Div(*діти, css_class=…, css_id=…, **атрибути)`.
- **Ідея Bootstrap.** Row і Column — це ті самі Div, тільки з готовим класом. Div — коли потрібен інший клас: `card`, `d-flex`, `form-check`…
- **Типова помилка.** Зайва обгортка: у `NoteForm` прапорець загорнуто в `Div(css_class='form-check mt-2')`, а pack і сам ставить `form-check` — у HTML він двічі. Працює, але відступ ліворуч подвійний.

```python
Div('title', css_class='p-2', css_id='d1', data_x='1')
```

```html
<div id="d1" class="p-2" data-x="1">
  <div id="div_id_title" class="mb-3"> … </div>
</div>
```

### HTML

- **Що це.** Шматок HTML, який вставляється як є.
- **Аргументи.** `HTML(рядок)`. Рядок — шаблон Django: має доступ до контексту сторінки (`{{ form }}`, `{% url %}`).
- **Ідея Bootstrap.** Для всього, чого немає серед об’єктів: лінія, підказка, посилання-кнопка «Скасувати».
- **Типова помилка.** Текст **не екранується**. Ніколи не підставляй у `HTML(…)` рядок, зібраний з даних користувача (f-рядком) — це дірка XSS. Дані — тільки через `{{ змінну }}` усередині рядка.

```python
HTML('<hr class="my-4">')
HTML('<p>Полів: {{ form.fields|length }}</p>')
```

```html
<hr class="my-4">
<p>Полів: 4</p>
```

### Submit

- **Що це.** Кнопка надсилання форми.
- **Аргументи.** `Submit(name, value, css_class=…, css_id=…, **атрибути)`. `name` — ім’я в POST, `value` — текст на кнопці. Типові класи `btn btn-primary`; `css_class` **дописує**, а не замінює. `id` типово `submit-id-`.
- **Ідея Bootstrap.** Кнопка Bootstrap `btn btn-primary`. Це ``, а не ``: текст лежить в атрибуті `value`, тому іконку всередину не вставиш. Потрібен `` — є `StrictButton` з `crispy_forms.bootstrap`.
- **Типова помилка.** Хотів сіру кнопку: `css_class='btn-secondary'` дає `class="btn btn-primary btn-secondary"` — обидва кольори одразу, перемагає той, що пізніше в CSS Bootstrap. У проєкті так вийшло з `ReminderForm`: `btn btn-primary btn btn-outline-primary btn-sm`.

```python
Submit('save', 'Зберегти')
Submit('save', 'Зберегти', css_class='btn-success', css_id='go')
```

```html
<input type="submit" name="save" value="Зберегти" class="btn btn-primary" id="submit-id-save">
<input type="submit" name="save" value="Зберегти" class="btn btn-primary btn-success" id="go">
```

## 7. Layout → HTML: справжній вивід NoteForm

Сторінка `/notes/new/`, порожня форма. На місці одного тега `{% crispy form %}` з’являється 69 рядків:

```html
<form id="note-form" method="post">
  <input type="hidden" name="csrfmiddlewaretoken" value="…">
  <fieldset>
    <legend>Основна інформація</legend>
    <div id="div_id_title" class="mb-3">
      <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
      <input type="text" name="title" maxlength="200" placeholder="Назва нотатки..." autofocus="True" class="textinput form-control" required id="id_title">
    </div>
    <div class="row ">
      <div class="col-md-4">
        <div id="div_id_priority" class="mb-3">
          <label for="id_priority" class="form-label requiredField">Пріоритет<span class="asteriskField">*</span></label>
          <select name="priority" class="select form-select" id="id_priority">
            <option value="1" selected>🟢 Низький</option>
            <option value="2">🟡 Середній</option>
            <option value="3">🟠 Високий</option>
            <option value="4">🔴 Терміново</option>
          </select>
        </div>
      </div>
      <div class="col-md-8">
        <div id="div_id_notebook" class="mb-3">
          <label for="id_notebook" class="form-label">Записник</label>
          <select name="notebook" class="select form-select" aria-describedby="id_notebook_helptext" id="id_notebook">
            <option value="" selected>── Без записника ──</option>
            <option value="1">Робота</option>
          </select>
          <div id="id_notebook_helptext" class="form-text">
            Залиш порожнім — нотатка буде без записника.
          </div>
        </div>
      </div>
    </div>
  </fieldset>
  <fieldset>
    <legend>Зміст нотатки</legend>
    <div id="div_id_content" class="mb-3">
      <label for="id_content" class="form-label">Зміст</label>
      <textarea name="content" cols="40" rows="4" placeholder="Текст нотатки..." class="textarea form-control" id="id_content"></textarea>
    </div>
  </fieldset>
  <fieldset>
    <legend>Теги та параметри</legend>
    <div id="div_id_tags" class="mb-3">
      <label for="id_tags" class="form-label">Теги</label>
      <select name="tags" size="3" class="selectmultiple form-select" aria-describedby="id_tags_helptext" id="id_tags" multiple>
        <option value="1">#python</option>
        <option value="2">#дім</option>
      </select>
      <div id="id_tags_helptext" class="form-text">
        Можна обрати кілька тегів.
      </div>
    </div>
    <div class="form-check mt-2">
      <div class="mb-3">
        <div id="div_id_is_pinned" class="form-check">
          <input type="checkbox" name="is_pinned" class="checkboxinput form-check-input" aria-describedby="id_is_pinned_helptext" id="id_is_pinned">
          <label for="id_is_pinned" class="form-check-label">Закріпити нотатку</label>
          <div id="id_is_pinned_helptext" class="form-text">
            Закріплені нотатки відображаються першими.
          </div>
        </div>
      </div>
    </div>
  </fieldset>
  <hr class="my-4">
  <input type="submit" name="submit" value="Зберегти нотатку" class="btn btn-primary btn btn-primary me-2" id="submit-id-submit">
  <a href="javascript:history.back()" class="btn btn-outline-secondary">Скасувати</a>
</form>
```

| Вузол Layout | Рядки HTML | Що дав |
|---|---|---|
| `FormHelper` | 1 і 69 | тег `<form id="note-form" method="post">` |
| (CSRF) | 2 | токен; у Layout його немає, crispy додає сам |
| `Fieldset('Основна інформація', …)` | 3–34 | `<fieldset>` + `<legend>` |
| `Field('title', …)` | 5–8 | блок поля: `div.mb-3`, `label`, `input` |
| `Row(…)` | 9–33 | `<div class="row">` |
| `Column('priority', css_class='col-md-4')` | 10–20 | `<div class="col-md-4">` з полем |
| `Column('notebook', css_class='col-md-8')` | 21–32 | `<div class="col-md-8">` з полем і підказкою |
| `Fieldset('Зміст нотатки', …)` | 35–41 | друга секція |
| `Field('content', rows=4, …)` | 37–40 | `<textarea rows="4">` |
| `Fieldset('Теги та параметри', …)` | 42–65 | третя секція |
| `Field('tags', size=3)` | 44–53 | `<select multiple>` з класом `form-select` |
| `Div(Field('is_pinned'), css_class='form-check mt-2')` | 54–64 | обгортка + прапорець |
| `HTML('<hr class="my-4">')` | 66 | лінія |
| `Submit('submit', 'Зберегти нотатку', …)` | 67 | `<input type="submit">` |
| `HTML('<a …>Скасувати</a>')` | 68 | посилання |

## 8. Тег `{% crispy %}` і фільтр `|crispy`

| | `{% crispy form %}` | `{{ form\|crispy }}` |
|---|---|---|
| Тег `<form>` | crispy | ти |
| CSRF-токен | crispy | ти |
| Кнопка | `Submit` у Layout | ти |
| Layout, FormHelper | читає | ігнорує |
| Класи Bootstrap у полів | так | так |

Тег — основний спосіб у проєкті (`note_form.html`, `notebook_form.html`, `tag_form.html`, `todo_form.html`, `shopping_form.html`, `share_form.html`). Фільтр ужито один раз — у `templates/registration/register.html`, бо там форма з Django (`UserCreationForm`), у якої немає helper:

```django
<form method="post">
  {% csrf_token %}
  {{ form|crispy }}
  <button type="submit" class="btn btn-primary w-100 mt-2">Зареєструватись</button>
</form>
```

Є ще фільтр для одного поля — `{{ form.title|as_crispy_field }}`; у проєкті його немає.

## 9. `form_tag = False` і CSRF

Правило: тег `<form>` на сторінці має бути **один**. Або його пише crispy, або ти.

Окрема сторінка (`note_form.html`) — тег і токен ставить crispy:

```django
<div class="card-body p-4">
  {% crispy form %}
</div>
```

Вбудована форма (`todo_detail.html`) — адресу `action` знає шаблон, тому тег пише він, а у формі стоїть `self.helper.form_tag = False`:

```django
<form method="post" action="{% url 'hello_app:todo_item_add' todo.pk %}">
  {% csrf_token %}
  {% crispy item_form %}
</form>
```

Перевірено: з `form_tag = False` crispy однаково виводить CSRF-токен, тож у HTML цієї сторінки їх два. Це не шкодить. Якщо ж `form_tag = False` забути, вийде форма у формі — Django помилки не покаже, а браузер поводитиметься непередбачувано.

## 10. Помилки валідації

Помилку знаходить Django Form (`is_valid()`), crispy її лише малює. Для цього в Layout не написано нічого. Поле «Заголовок» після POST з порожнім значенням:

```html
<div id="div_id_title" class="mb-3">
  <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
  <input type="text" name="title" maxlength="200" placeholder="Назва нотатки..." autofocus="True" class="textinput form-control is-invalid" required aria-invalid="true" aria-describedby="id_title_error" id="id_title">
  <div id="id_title_error" class="invalid-feedback">
    <span id="error_1_id_title"><strong>Це поле обов&#x27;язкове.</strong></span>
  </div>
</div>
```

Стан помилки — це два доповнення: клас `is-invalid` (червона рамка від Bootstrap) і блок `invalid-feedback` з текстом. Текст дає Django (українською — через `LANGUAGE_CODE = "uk"`).

## 11. Об’єкти, яких у проєкті немає

У `hello_app/forms.py` цих об’єктів **немає**, але в чужому коді вони трапляються. Кожен відрендерено на маленькій демо-формі (Django 5.2, django-crispy-forms 2.7, crispy-bootstrap5 2026.9).

Що експортують встановлені версії:

- `crispy_forms.layout`: `Layout`, `Fieldset`, `Field`, `Row`, `Column`, `Div`, `HTML`, `Submit`, `Button`, `Reset`, `Hidden`, `ButtonHolder`, `MultiField`, `MultiWidgetField`;
- `crispy_forms.bootstrap`: `FormActions`, `StrictButton`, `PrependedText`, `AppendedText`, `PrependedAppendedText`, `FieldWithButtons`, `InlineCheckboxes`, `InlineRadios`, `InlineField`, `UneditableField`, `Alert`, `TabHolder`/`Tab`, `Accordion`/`AccordionGroup`, `Modal`, `Container`/`ContainerHolder`;
- `crispy_bootstrap5.bootstrap5`: `FloatingField`, `BS5Accordion`, `Switch`.

Усі перелічені нижче об’єкти відрендерились із pack `bootstrap5` без помилок.

### Групування

#### MultiField — у проєкті немає

- **Що це.** Кілька полів в один гнучкий рядок.
- **Імпорт.** `from crispy_forms.layout import MultiField`
- **Аргументи.** `MultiField(label, *поля)`.
- **Коли знадобиться.** Рідко: Row + Column дають більше контролю.
- **Типова помилка.** У pack bootstrap5 перший аргумент (підпис) **не виводиться** — у HTML його немає. Перевірено.

```python
MultiField('Адреса', 'title', 'code')
```

```html
<div class="d-flex gap-2">
  <div>
    <div id="div_id_title" class="mb-3">
      <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
      <input type="text" name="title" maxlength="200" class="textinput form-control" required id="id_title">
    </div>
  </div>
  <div>
    <div id="div_id_code" class="mb-3">
      <label for="id_code" class="form-label">Промокод</label>
      <input type="text" name="code" class="textinput form-control" id="id_code">
    </div>
  </div>
</div>
```

#### FloatingField — у проєкті немає

- **Що це.** Поле з «плаваючим» підписом усередині.
- **Імпорт.** `from crispy_bootstrap5.bootstrap5 import FloatingField`
- **Аргументи.** `FloatingField(назва, **атрибути)`.
- **Коли знадобиться.** Компактні форми входу й реєстрації.
- **Типова помилка.** Підпис стоїть **після** input і працює лише з CSS Bootstrap 5; з `form_show_labels = False` не поєднуй.

```python
FloatingField('title')
```

```html
<div id="div_id_title" class="form-floating mb-3">
  <input type="text" name="title" maxlength="200" class="textinput form-control" placeholder="title" required id="id_title">
  <label for="id_title">Заголовок<span class="asteriskField">*</span></label>
</div>
```

#### InlineField — у проєкті немає

- **Що це.** Поле без видимого підпису: підпис стає placeholder.
- **Імпорт.** `from crispy_forms.bootstrap import InlineField`
- **Аргументи.** `InlineField(назва)`.
- **Коли знадобиться.** Рядок пошуку або фільтр в одну лінію.
- **Типова помилка.** Обгортка без `mb-3` — відступи між полями задаєш сам.

```python
InlineField('title')
```

```html
<div id="div_id_title">
  <label for="id_title" class="visually-hidden">Заголовок</label>
  <input type="text" name="title" maxlength="200" class="textinput form-control" placeholder="Заголовок" required id="id_title">
</div>
```

#### UneditableField — у проєкті немає

- **Що це.** Поле, яке видно, але не можна змінити.
- **Імпорт.** `from crispy_forms.bootstrap import UneditableField`
- **Аргументи.** `UneditableField(назва)`.
- **Коли знадобиться.** Показати значення «лише для читання».
- **Типова помилка.** `disabled`-поле браузер **не надсилає**: у POST його не буде, і обов’язкове поле дасть помилку.

```python
UneditableField('title')
```

```html
<div id="div_id_title" class="mb-3">
  <label class=" requiredField">Заголовок<span class="asteriskField">*</span></label>
  <div class="">
    <input type="text" name="title" maxlength="200" class="uneditable-input textinput" disabled="disabled" required id="id_title">
  </div>
</div>
```

### Кнопки

#### Button — у проєкті немає

- **Що це.** Кнопка, яка нічого не надсилає.
- **Імпорт.** `from crispy_forms.layout import Button`
- **Аргументи.** `Button(name, value, css_class=…)`.
- **Коли знадобиться.** Кнопка для JavaScript: «Попередній перегляд».
- **Типова помилка.** Типовий клас лише `btn` — колір додай сам (`btn-secondary`). Без JS кнопка не робить нічого.

```python
Button('preview', 'Попередній перегляд', css_class='btn-secondary')
```

```html
<input type="button" name="preview" value="Попередній перегляд" class="btn btn-secondary" id="button-id-preview">
```

#### Reset — у проєкті немає

- **Що це.** Кнопка «очистити форму».
- **Імпорт.** `from crispy_forms.layout import Reset`
- **Аргументи.** `Reset(name, value)`.
- **Коли знадобиться.** Довгі форми фільтрів.
- **Типова помилка.** Типовий клас `btn btn-inverse` — у Bootstrap 5 такого немає, кнопка буде без кольору.

```python
Reset('reset', 'Очистити')
```

```html
<input type="reset" name="reset" value="Очистити" class="btn btn-inverse" id="reset-id-reset">
```

#### Hidden — у проєкті немає

- **Що це.** Приховане поле з готовим значенням.
- **Імпорт.** `from crispy_forms.layout import Hidden`
- **Аргументи.** `Hidden(name, value)`.
- **Коли знадобиться.** Передати `next` — куди повернутись після збереження.
- **Типова помилка.** Значення видно в коді сторінки й легко підмінити. Нічого секретного і нічого, чому довіряєш без перевірки.

```python
Hidden('next', '/notes/')
```

```html
<input type="hidden" name="next" value="/notes/">
```

#### ButtonHolder — у проєкті немає

- **Що це.** Обгортка для кількох кнопок.
- **Імпорт.** `from crispy_forms.layout import ButtonHolder`
- **Аргументи.** `ButtonHolder(*кнопки)`.
- **Коли знадобиться.** Тримати кнопки разом в одному блоці.
- **Типова помилка.** Клас `buttonHolder` у Bootstrap нічого не означає — стилів не додасть.

```python
ButtonHolder(Submit('save', 'Зберегти'), HTML('<a class="btn btn-link" href="/">Скасувати</a>'))
```

```html
<div class="buttonHolder">
  <input type="submit" name="save" value="Зберегти" class="btn btn-primary" id="submit-id-save">
  <a class="btn btn-link" href="/">Скасувати</a>
</div>
```

#### FormActions — у проєкті немає

- **Що це.** Блок кнопок унизу форми з відступом.
- **Імпорт.** `from crispy_forms.bootstrap import FormActions`
- **Аргументи.** `FormActions(*кнопки)`.
- **Коли знадобиться.** Останній рядок форми: «Зберегти» + «Скасувати».
- **Типова помилка.** Це та сама обгортка, яку дає `helper.add_input()`.

```python
FormActions(Submit('save', 'Зберегти'), Button('cancel', 'Скасувати'))
```

```html
<div class="mb-3  ">
  <div class="">
    <input type="submit" name="save" value="Зберегти" class="btn btn-primary" id="submit-id-save">
    <input type="button" name="cancel" value="Скасувати" class="btn" id="button-id-cancel">
  </div>
</div>
```

#### StrictButton — у проєкті немає

- **Що це.** Справжній тег button — усередину можна іконку.
- **Імпорт.** `from crispy_forms.bootstrap import StrictButton`
- **Аргументи.** `StrictButton(вміст, type=…, css_class=…)`.
- **Коли знадобиться.** Кнопка з іконкою Bootstrap Icons.
- **Типова помилка.** Типово `type="button"` — форму не надішле. Пиши `type='submit'`.

```python
StrictButton('<i class="bi bi-check"></i> Зберегти', type='submit', css_class='btn-success')
```

```html
<button class="btn btn-success" type="submit">
  <i class="bi bi-check"></i>
  Зберегти
</button>
```

### Додатки до поля

#### PrependedText — у проєкті немає

- **Що це.** Текст-приставка перед полем.
- **Імпорт.** `from crispy_forms.bootstrap import PrependedText`
- **Аргументи.** `PrependedText(назва, текст)`.
- **Коли знадобиться.** Знак валюти, «@», «https://».
- **Типова помилка.** Приставка — лише вигляд. У `cleaned_data` її немає.

```python
PrependedText('price', '₴')
```

```html
<div id="div_id_price" class="mb-3">
  <label for="id_price" class="form-label">Ціна</label>
  <div>
    <div class="input-group">
      <span class="input-group-text">₴</span>
      <input type="number" name="price" step="any" class="numberinput form-control" id="id_price">
    </div>
  </div>
</div>
```

#### AppendedText — у проєкті немає

- **Що це.** Текст після поля.
- **Імпорт.** `from crispy_forms.bootstrap import AppendedText`
- **Аргументи.** `AppendedText(назва, текст)`.
- **Коли знадобиться.** Одиниці: «грн», «кг», «шт».
- **Типова помилка.** Те саме: одиниця не потрапляє в дані.

```python
AppendedText('price', 'грн')
```

```html
<div id="div_id_price" class="mb-3">
  <label for="id_price" class="form-label">Ціна</label>
  <div>
    <div class="input-group">
      <input type="number" name="price" step="any" class="numberinput form-control" id="id_price">
      <span class="input-group-text">грн</span>
    </div>
  </div>
</div>
```

#### PrependedAppendedText — у проєкті немає

- **Що це.** Текст з обох боків поля.
- **Імпорт.** `from crispy_forms.bootstrap import PrependedAppendedText`
- **Аргументи.** `PrependedAppendedText(назва, перед, після)`.
- **Коли знадобиться.** Сума: «₴ … .00».
- **Типова помилка.** Три позиційні аргументи — легко переплутати порядок.

```python
PrependedAppendedText('price', '₴', '.00')
```

```html
<div id="div_id_price" class="mb-3">
  <label for="id_price" class="form-label">Ціна</label>
  <div>
    <div class="input-group">
      <span class="input-group-text">₴</span>
      <input type="number" name="price" step="any" class="numberinput form-control" id="id_price">
      <span class="input-group-text">.00</span>
    </div>
  </div>
</div>
```

#### FieldWithButtons — у проєкті немає

- **Що це.** Поле з кнопкою в одному рядку.
- **Імпорт.** `from crispy_forms.bootstrap import FieldWithButtons`
- **Аргументи.** `FieldWithButtons(назва, *кнопки)`.
- **Коли знадобиться.** Промокод + «Застосувати», пошук + «Знайти».
- **Типова помилка.** Кнопка `submit` надсилає **всю** форму, а не одне поле.

```python
FieldWithButtons('code', StrictButton('Застосувати', type='submit', css_class='btn-outline-secondary'))
```

```html
<div class="mb-3">
  <label for="id_code" class="form-label ">Промокод</label>
  <div>
    <div class="input-group">
      <input type="text" name="code" class="textinput form-control" id="id_code">
      <button class="btn btn-outline-secondary" type="submit">
        Застосувати
      </button>
    </div>
  </div>
</div>
```

### Вибір

#### InlineCheckboxes — у проєкті немає

- **Що це.** Прапорці в один рядок.
- **Імпорт.** `from crispy_forms.bootstrap import InlineCheckboxes`
- **Аргументи.** `InlineCheckboxes(назва)` — поле з віджетом `CheckboxSelectMultiple`.
- **Коли знадобиться.** Кілька коротких варіантів.
- **Типова помилка.** Зі звичайним `SelectMultiple` не працює: потрібен віджет прапорців у полі форми.

```python
InlineCheckboxes('kind')
```

```html
<div id="div_id_kind" class="mb-3">
  <fieldset>
    <legend for="" class=" fs-6 form-label">Вид</legend>
    <div>
      <div class="form-check form-check-inline">
        <input type="checkbox" class="form-check-input" name="kind" value="a" id="id_kind_0">
        <label for="id_kind_0" class="form-check-label">Кур’єр</label>
      </div>
      <div class="form-check form-check-inline">
        <input type="checkbox" class="form-check-input" name="kind" value="b" id="id_kind_1">
        <label for="id_kind_1" class="form-check-label">Відділення</label>
      </div>
    </div>
  </fieldset>
</div>
```

#### InlineRadios — у проєкті немає

- **Що це.** Перемикачі в один рядок.
- **Імпорт.** `from crispy_forms.bootstrap import InlineRadios`
- **Аргументи.** `InlineRadios(назва)` — поле з віджетом `RadioSelect`.
- **Коли знадобиться.** Вибір одного з 2–4 варіантів: спосіб оплати.
- **Типова помилка.** Потрібен `widget=forms.RadioSelect` у полі.

```python
InlineRadios('pay')
```

```html
<div id="div_id_pay" class="mb-3">
  <fieldset>
    <legend for="" class=" fs-6 form-label">Оплата</legend>
    <div>
      <div class="form-check form-check-inline">
        <input type="radio" class="form-check-input" name="pay" value="card" id="id_pay_0">
        <label for="id_pay_0" class="form-check-label">Картка</label>
      </div>
      <div class="form-check form-check-inline">
        <input type="radio" class="form-check-input" name="pay" value="cod" id="id_pay_1">
        <label for="id_pay_1" class="form-check-label">Післяплата</label>
      </div>
    </div>
  </fieldset>
</div>
```

#### Switch — у проєкті немає

- **Що це.** Прапорець у вигляді перемикача.
- **Імпорт.** `from crispy_bootstrap5.bootstrap5 import Switch`
- **Аргументи.** `Switch(назва)` — для `BooleanField`.
- **Коли знадобиться.** «Увімкнути сповіщення», «Закріпити».
- **Типова помилка.** Це той самий checkbox: вимкнений перемикач у POST **не приходить** взагалі.

```python
Switch('agree')
```

```html
<div id="div_id_agree" class="mb-3 form-check form-switch">
  <div class="">
    <input type="checkbox" name="agree" class="checkboxinput form-check-input" role="checkbox" id="id_agree">
    <label for="id_agree" class="form-check-label">Погоджуюсь</label>
  </div>
</div>
```

### Контейнери

#### TabHolder — у проєкті немає

- **Що це.** Вкладки: частини форми на окремих табах.
- **Імпорт.** `from crispy_forms.bootstrap import TabHolder, Tab`
- **Аргументи.** `TabHolder(Tab(назва, *поля), Tab(…))`.
- **Коли знадобиться.** Довга форма профілю.
- **Типова помилка.** Вкладки перемикає **JavaScript Bootstrap**. І помилка на прихованій вкладці користувачу не видна.

```python
TabHolder(Tab('Основне', 'title'), Tab('Деталі', 'content'))
```

```html
<ul class="nav nav-tabs">
  <li class="nav-item">
    <a class="nav-link active" href="#основне" data-bs-toggle="tab">Основне</a>
  </li>
  <li class="nav-item">
    <a class="nav-link" href="#деталі" data-bs-toggle="tab">Деталі</a>
  </li>
</ul>
<div class="tab-content card-body">
  <div id="основне" class="tab-pane active">
    <div id="div_id_title" class="mb-3">
      <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
      <input type="text" name="title" maxlength="200" class="textinput form-control" required id="id_title">
    </div>
  </div>
  <div id="деталі" class="tab-pane">
    <div id="div_id_content" class="mb-3">
      <label for="id_content" class="form-label">Зміст</label>
      <textarea name="content" cols="40" rows="10" class="textarea form-control" id="id_content"></textarea>
    </div>
  </div>
</div>
```

#### Accordion — у проєкті немає

- **Що це.** Секції, що згортаються.
- **Імпорт.** `from crispy_forms.bootstrap import Accordion, AccordionGroup`
- **Аргументи.** `Accordion(AccordionGroup(назва, *поля), …)`.
- **Коли знадобиться.** «Додаткові параметри» під основними.
- **Типова помилка.** Теж потребує JS Bootstrap. `id` секції робиться з назви — однакові назви зламають розгортання.

```python
Accordion(AccordionGroup('Основне', 'title'), AccordionGroup('Деталі', 'content'))
```

```html
<div class="accordion" id="accordion-6267">
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#основне" aria-expanded="true" aria-controls="основне">
        Основне
      </button>
    </h2>
    <div id="основне" class="accordion-collapse collapse show" aria-labelledby="основне" data-bs-parent="#accordion-6267">
      <div class="accordion-body">
        <div id="div_id_title" class="mb-3">
          <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
          <input type="text" name="title" maxlength="200" class="textinput form-control" required id="id_title">
        </div>
      </div>
    </div>
  </div>
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#деталі" aria-expanded="true" aria-controls="деталі">
        Деталі
      </button>
    </h2>
    <div id="деталі" class="accordion-collapse collapse" aria-labelledby="деталі" data-bs-parent="#accordion-6267">
      <div class="accordion-body">
        <div id="div_id_content" class="mb-3">
          <label for="id_content" class="form-label">Зміст</label>
          <textarea name="content" cols="40" rows="10" class="textarea form-control" id="id_content"></textarea>
        </div>
      </div>
    </div>
  </div>
</div>
```

#### BS5Accordion — у проєкті немає

- **Що це.** Акордеон з параметрами Bootstrap 5.
- **Імпорт.** `from crispy_bootstrap5.bootstrap5 import BS5Accordion`
- **Аргументи.** `BS5Accordion(*групи, flush=…, always_open=…)`.
- **Коли знадобиться.** Коли кілька секцій мають бути відкриті одразу.
- **Типова помилка.** Імпорт з іншого модуля: `crispy_bootstrap5.bootstrap5`.

```python
BS5Accordion(AccordionGroup('Основне', 'title'), AccordionGroup('Деталі', 'content'), flush=True, always_open=True)
```

```html
<div class="accordion accordion-flush" id="accordion-2758">
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#основне" aria-expanded="true" aria-controls="основне">
        Основне
      </button>
    </h2>
    <div id="основне" class="accordion-collapse collapse show" aria-labelledby="основне">
      <div class="accordion-body">
        <div id="div_id_title" class="mb-3">
          <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
          <input type="text" name="title" maxlength="200" class="textinput form-control" required id="id_title">
        </div>
      </div>
    </div>
  </div>
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#деталі" aria-expanded="true" aria-controls="деталі">
        Деталі
      </button>
    </h2>
    <div id="деталі" class="accordion-collapse collapse" aria-labelledby="деталі">
      <div class="accordion-body">
        <div id="div_id_content" class="mb-3">
          <label for="id_content" class="form-label">Зміст</label>
          <textarea name="content" cols="40" rows="10" class="textarea form-control" id="id_content"></textarea>
        </div>
      </div>
    </div>
  </div>
</div>
```

#### Modal — у проєкті немає

- **Що це.** Поля всередині модального вікна.
- **Імпорт.** `from crispy_forms.bootstrap import Modal`
- **Аргументи.** `Modal(*поля, css_id=…, title=…)`.
- **Коли знадобиться.** Коротка форма «поверх» сторінки.
- **Типова помилка.** Вікно сховане, доки його не відкриє кнопка з `data-bs-target="#id"`. Після помилки сервер поверне сторінку із закритим вікном.

```python
Modal('title', css_id='m1', title='Нова нотатка')
```

```html
<div id="m1" class="modal fade " aria-labelledby="modal_title_id-label" role="dialog" tabindex="-1">
  <div class="modal-dialog" role="document">
    <div class="modal-content">
      <div class="modal-header">
        <h5 class="modal-title " id="modal_title_id-label">
          Нова нотатка
        </h5>
        <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Close">
        </button>
      </div>
      <div class="modal-body">
        <div id="div_id_title" class="mb-3">
          <label for="id_title" class="form-label requiredField">Заголовок<span class="asteriskField">*</span></label>
          <input type="text" name="title" maxlength="200" class="textinput form-control" required id="id_title">
        </div>
      </div>
    </div>
  </div>
</div>
```

#### Alert — у проєкті немає

- **Що це.** Повідомлення-плашка всередині форми.
- **Імпорт.** `from crispy_forms.bootstrap import Alert`
- **Аргументи.** `Alert(content=…, css_class=…)`.
- **Коли знадобиться.** Попередження перед небезпечною дією.
- **Типова помилка.** Це статичний текст, а не помилка валідації. Помилки форми показує сам crispy.

```python
Alert(content='<b>Увага!</b> Перевір адресу.', css_class='alert-warning')
```

```html
<div class="alert alert-warning alert-dismissible fade show" role="alert">
  <b>Увага!</b>
  Перевір адресу.
  <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close">
  </button>
</div>
```

Ще два службові: `MultiWidgetField(назва)` — для полів із кількох віджетів (дата трьома списками); `Container` — базовий клас для `Tab` і `AccordionGroup`, сам по собі дає лише `<div id="…">`.

## 12. Шпаргалка «хочу → пиши»

**Два поля в один рядок**

```python
Row(
    Column('priority', css_class='col-md-4'),
    Column('notebook', css_class='col-md-8'),
)
```

Сума ширин у рядку — 12. Column завжди всередині Row.

**Група полів із заголовком**

```python
Fieldset('Основна інформація',
    'title',
    'priority',
)
```

Перший аргумент — заголовок, далі поля.

**placeholder, rows, autofocus**

```python
Field('content', rows=4, placeholder='Текст нотатки...')
Field('title', autofocus=True)
```

Іменовані аргументи Field стають атрибутами `` чи ``.

**Клас на саме поле (input)**

```python
Field('title', css_class='form-control-lg')
```

Дає `class="form-control-lg textinput form-control"`.

**Клас на обгортку поля**

```python
Field('title', wrapper_class='col-6')
```

Дає ``.

**Атрибут з дефісом (data-…)**

```python
Field('title', data_bs_toggle='tooltip')
```

Підкреслення в назві стає дефісом: `data-bs-toggle="tooltip"`.

**Друга кнопка «Скасувати» — посиланням**

```python
Submit('submit', 'Зберегти', css_class='me-2'),
HTML('<a href="{% url \'hello_app:note_list\' %}" class="btn btn-outline-secondary">Скасувати</a>'),
```

Скасування — це перехід, а не надсилання форми, тому ``, а не кнопка.

**Сховати підпис**

```python
self.helper.form_show_labels = False     # усі підписи
self.fields['text'].label = False        # один підпис
```

Перший рядок — налаштування helper-а, другий — звичайний Django.

**Свій HTML між полями**

```python
HTML('<hr class="my-4">')
HTML('<p class="text-muted">Далі — необов’язкове</p>')
```

Рядок вставляється як є, без екранування.

**Форма всередині свого <form>**

```python
self.helper.form_tag = False
```

У шаблоні: `{% csrf_token %}{% crispy form %}`.

**Побачити всі поля, навіть забуті**

```python
self.helper.render_unmentioned_fields = True
```

Поля, яких немає в Layout, домалюються в кінці.

**Щоб crispy не мовчав про помилки**

```python
# settings.py
CRISPY_FAIL_SILENTLY = False
```

Помилка в назві поля стане винятком, а не тихим зникненням.

## 13. Типові помилки

Усі тексти відтворено на цьому проєкті. Перші чотири Django показує сам, решта мовчать.

| Що зробив | Що побачиш | Як виправити |
|---|---|---|
| Забув {% load crispy_forms_tags %} | `TemplateSyntaxError: Invalid block tag on line 1: 'crispy', expected 'endblock'. Did you forget to register or load this tag?` | Додай `{% load crispy_forms_tags %}` угорі **цього** шаблону. Від батьківського шаблону `load` не успадковується. |
| Немає "crispy_bootstrap5" в INSTALLED_APPS | `TemplateDoesNotExist: bootstrap5/field.html` | Пакет встановлено, але Django не шукає в ньому шаблони. Додай застосунок у `INSTALLED_APPS`. |
| Немає CRISPY_TEMPLATE_PACK | `AttributeError: 'Settings' object has no attribute 'CRISPY_TEMPLATE_PACK'` | Додай у `settings.py`: `CRISPY_TEMPLATE_PACK = "bootstrap5"`. |
| Немає CRISPY_ALLOWED_TEMPLATE_PACKS | `TemplateSyntaxError: crispy tag's template_pack argument should be in ('uni_form', 'bootstrap3', 'bootstrap4')` | Типовий список не містить `bootstrap5`. Додай `CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"`. |
| Помилка в назві поля в Layout | `(сторінка відкривається; у консолі сервера) Could not resolve form field 'titel'.` | Найпідступніше: **помилки на сторінці немає**, поле просто зникло. Щоб crispy падав голосно, додай у settings `CRISPY_FAIL_SILENTLY = False` — тоді буде `Exception: Could not resolve form field 'titel'.` |
| Обов’язкове поле не згадане в Layout | `(форма не зберігається, на сторінці жодної помилки) form.errors == {'title': ["Це поле обов'язкове."]}` | Поле є у формі, але його не намальовано — і помилку теж ніде показати. Кожне поле з `Meta.fields` має бути в Layout. |
| {% crispy form %} всередині свого  | `(помилки немає) у HTML два теги <form>, один в одному` | Або прибери свій ``, або постав `self.helper.form_tag = False`. |
| {{ form\|crispy }} замість {% crispy form %} | `(помилки немає) поля є, а Layout, кнопка й CSRF зникли` | Фільтр малює лише поля. Потрібен Layout — бери тег. |

## 14. Коли crispy не потрібен

| Бери рівень 2 (ручний HTML), якщо… | Бери crispy, якщо… |
|---|---|
| форм одна-дві і вони маленькі | форм багато і вони мають виглядати однаково |
| дизайн форми унікальний | вистачає стандартної сітки Bootstrap |
| розмітку править верстальник, який не пише Python | форми править той, хто пише `forms.py` |
| ти ще вчиш, як працює HTML форми | HTML форми ти вже розумієш |

У проєкті живуть усі три способи: `login.html` написано руками, `register.html` — фільтром `|crispy`, решта форм — тегом `{% crispy %}`.

## Де читати далі

- Django-книга: [Еволюція форм](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/forms_evolution/), [Crispy Forms: крок за кроком](https://nikoriakviktor.github.io/notes_chat_app/tutorials/04_templates_and_forms/crispy_forms/), [Crispy Forms: довідник](https://nikoriakviktor.github.io/notes_chat_app/04_forms_and_validation/crispy_forms_full/).
- Та сама ідея на іншому домені: [FORMS_BEYOND_NOTES.md](FORMS_BEYOND_NOTES.md).
- Що відбувається після форми: [SELECTORS_AND_SERVICES.md](SELECTORS_AND_SERVICES.md).

