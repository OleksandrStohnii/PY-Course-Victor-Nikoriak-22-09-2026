# Форми поза нотатками

> CrispyNotes — лише приклад. Форма — це інструмент для будь-якого продукту: магазину, запису до лікаря, навчальної платформи.
> Інтерактивна версія — останній розділ презентації [`Як працює Crispy.html`](../../Як%20працює%20Crispy.html).

## 1. Ідея без домену

**Форма — це договір про дані, які надходять від людини.** У кожному продукті в ній ті самі п’ять частин:

| № | Частина | Питання | Де це в Django |
|---|---|---|---|
| 1 | Поля | що питаємо | поля форми, `Meta.fields` |
| 2 | Валідація | що приймаємо | `clean_<поле>()`, `clean()`, правила моделі |
| 3 | Перевірені дані | чому довіряємо | `form.cleaned_data` |
| 4 | Вигляд | як це виглядає | шаблон або `FormHelper` + `Layout` |
| 5 | Що далі | що відбувається після | сервіс (запис) або селектор (читання) |

Міняються лише іменники: «нотатка» → «замовлення» → «запис на прийом».

## 2. Галерея ситуацій

### Магазин: Оформлення замовлення

- **Хто заповнює.** Покупець
- **Поля.** ім’я, телефон, доставка, оплата, місто, адреса
- **Цікаве правило.** Правило між полями: післяплата — лише у відділення (`clean()`).
- **Сервіс після.** `place_order()`: створити замовлення, списати зі складу, надіслати лист — в одній транзакції.
- **Інструмент.** `forms.Form` + crispy `Fieldset`/`Row`/`Column`. Повний приклад — через два екрани.

### Магазин: Кількість у кошик

- **Хто заповнює.** Покупець
- **Поля.** кількість (і прихований id товару)
- **Цікаве правило.** Від 1 до залишку на складі. Залишок знає база, тому форма отримує товар у `__init__` — як `user` у NoteForm.
- **Сервіс після.** `add_to_cart()`: додати або збільшити рядок кошика.
- **Інструмент.** `IntegerField(min_value=1)` + `clean_quantity()`; `form_show_labels = False`, як у TodoItemForm.

### Магазин: Пошук і фільтр товарів

- **Хто заповнює.** Будь-хто, без входу
- **Поля.** текст пошуку, категорія, ціна від/до, сортування
- **Цікаве правило.** «Від» не більше за «до». Порожня форма — це нормально: показати все.
- **Сервіс після.** Нічого не змінює! Це **селектор**: `get_products(filters)`.
- **Інструмент.** **GET-форма**: `ProductFilterForm(request.GET)`, `form_method = 'get'` — без CSRF, адресу можна переслати другу.

### Магазин: Відгук з оцінкою

- **Хто заповнює.** Покупець, що купив товар
- **Поля.** оцінка 1–5, текст
- **Цікаве правило.** Один відгук на товар від користувача; тільки після покупки. Це правило знає база — його місце в сервісі.
- **Сервіс після.** `add_review()`: зберегти і перерахувати середню оцінку.
- **Інструмент.** `ModelForm`; оцінка — `InlineRadios`.

### Акаунти: Профіль з аватаром

- **Хто заповнює.** Користувач
- **Поля.** ім’я, про себе, фото
- **Цікаве правило.** Розмір і тип файлу. Файл приходить не в POST, а в `request.FILES`.
- **Сервіс після.** `update_profile()`: зберегти, стиснути фото, видалити старе.
- **Інструмент.** `ImageField`; форма: `ProfileForm(request.POST, request.FILES)`; тег форми з `enctype="multipart/form-data"` — crispy ставить його сам, коли у формі є файлове поле.

### Запис до лікаря: Запис на прийом

- **Хто заповнює.** Пацієнт
- **Поля.** лікар, дата, час, скарга
- **Цікаве правило.** Дата не в минулому (`clean_date`); слот ще вільний — перевірка в базі.
- **Сервіс після.** `book_appointment()`: ще раз перевірити слот **у транзакції** і зайняти його.
- **Інструмент.** `DateField` з `widget=DateInput(attrs={'type': 'date'})`. Двоє можуть натиснути одночасно — тому остаточна перевірка в сервісі.

### Навчання: Здати домашнє завдання

- **Хто заповнює.** Студент
- **Поля.** файл або посилання, коментар
- **Цікаве правило.** Хоча б одне з двох: файл **або** посилання (`clean()`); дедлайн не минув.
- **Сервіс після.** `submit_homework()`: зберегти спробу, сповістити викладача.
- **Інструмент.** `ModelForm` з `FileField`.

### Навчання: Тест з питаннями

- **Хто заповнює.** Студент
- **Поля.** по одному полю вибору на кожне питання
- **Цікаве правило.** На кожне питання є відповідь. Полів заздалегідь не знаємо — їх створює `__init__` з питань у базі.
- **Сервіс після.** `grade_quiz()`: порахувати бали, зберегти результат.
- **Інструмент.** `forms.Form` з динамічними полями; Layout теж збирається в циклі.

### Зворотний зв’язок: Форма «Напишіть нам»

- **Хто заповнює.** Відвідувач сайту
- **Поля.** ім’я, email, повідомлення
- **Цікаве правило.** Email схожий на email (`EmailField`); захист від спаму.
- **Сервіс після.** `send_feedback()`: надіслати лист. У базу може нічого й не писати.
- **Інструмент.** `forms.Form` — моделі немає взагалі. Форма ≠ таблиця.

### Фінанси: Переказ коштів

- **Хто заповнює.** Клієнт банку
- **Поля.** рахунок отримувача, сума, призначення
- **Цікаве правило.** Сума > 0, не більша за залишок і денний ліміт; не собі.
- **Сервіс після.** `make_transfer()`: зняти й зарахувати **в одній транзакції**.
- **Інструмент.** Два кроки: форма → сторінка підтвердження → виконання. Дані між кроками — у сесії.

## 3. Види форм

| Вид | Назва в Django | Коли | Суть | Приклад з галереї |
|---|---|---|---|---|
| Форма без моделі | `forms.Form` | Дані не лягають в одну таблицю: пошук, «Напишіть нам», оформлення замовлення. | Поля описуєш сам. `save()` немає — `cleaned_data` передаєш у сервіс. | Напишіть нам · Оформлення замовлення |
| Форма з моделі | `forms.ModelForm` | Форма створює або редагує один запис. | Поля й частина правил беруться з моделі (`Meta.model`, `Meta.fields`). Так зроблено `NoteForm`. | Відгук · Профіль · Нотатка |
| GET-форма | `Form(request.GET)` | Пошук і фільтри: нічого не змінюємо, лише читаємо. | Дані в адресі сторінки, CSRF не потрібен, redirect після неї не роблять. Далі — селектор, а не сервіс. | Пошук і фільтр товарів |
| POST-форма | `Form(request.POST)` | Усе, що щось змінює: створити, оновити, видалити, оплатити. | CSRF-токен + redirect після успіху (PRG). Далі — сервіс. | Усі інші картки |
| Кілька форм на сторінці | `Form(prefix='…')` | Профіль і зміна пароля на одній сторінці. | `prefix` додає префікс до назв полів, щоб форми не плутались. У crispy — кожній `form_tag = False` або окремі теги форм. | Профіль · сторінка нотатки з формою нагадування |
| Набір однакових форм | `formset_factory · inlineformset_factory` | Замовлення з кількома позиціями; тест із багатьма питаннями. | Formset — список однакових форм з однією перевіркою. Inline formset — рядки, прив’язані до «батька» (замовлення → позиції). Crispy: `{% crispy formset helper %}`. | Замовлення з кількома товарами |
| Форма в кілька кроків | `сесія · django-formtools` | Довге оформлення: адреса → доставка → оплата → підтвердження. | Кожен крок — окрема форма; перевірені дані кроків лежать у сесії до останнього. | Переказ коштів · Оформлення в кроках |
| Завантаження файлів | `FileField · ImageField · request.FILES` | Аватар, домашнє завдання, імпорт CSV. | Форма створюється з двох джерел: `Form(request.POST, request.FILES)`; тегу форми потрібен `enctype="multipart/form-data"`. | Профіль з аватаром · Домашнє завдання |
| Форма в модальному вікні / через JS | `Form(json_data)` | Додати запис без перезавантаження сторінки. | Та сама форма перевіряє словник із JSON так само, як POST. Відповідь — не HTML, а JSON з `form.errors`. | Кількість у кошик |

**Місток далі.** В API немає HTML, але договір про дані лишається. У Django REST Framework він називається серіалізатор (`serializer.is_valid()`, `validated_data`) — це наступний урок. У FastAPI — модель Pydantic. Та сама ідея: поля, правила, перевірені дані.

## 4. Повний приклад: магазин, «Оформлення замовлення»

Файл [`examples/checkout_example.py`](examples/checkout_example.py) — самодостатній: не є частиною застосунку, запускається однією командою і нічого не пише в базу.

```bash
python docs/examples/checkout_example.py
```

Справжній вивід:

```text
1) Валідні дані
   is_valid(): True
   замовлення: {'customer': 'Олена Коваль', 'phone': '+380671234567', 'to': 'Львів, Відділення №12', 'payment': 'cod', 'items': 2, 'total': 455}
2) Післяплата + кур'єр
   is_valid(): False
   errors: {'payment': ['Післяплата доступна лише для доставки у відділення.']}
3) Поганий телефон і порожнє місто
   errors: {'phone': ['Телефон має бути у форматі +380XXXXXXXXX.'], 'city': ["Це поле обов'язкове."]}
4) Що дає {% crispy form %} для порожньої форми
   символів HTML: 2975
   <form            × 1
   <fieldset        × 2
   class="row       × 3
   class="col-md-   × 6
   form-control     × 5
   type="submit"    × 1
```

### Той самий скелет, інші іменники

| Частина | Нотатки — `NoteForm` | Магазин — `CheckoutForm` |
|---|---|---|
| 1. Поля | `ModelForm`: `Meta.model = Note`, `Meta.fields` | `forms.Form`: поля описано вручну, бо замовлення — не одна таблиця |
| 2. Правила | з моделі + `queryset` записників лише цього користувача | `clean_phone()` + правило між полями в `clean()` |
| 3. Перевірені дані | `form.cleaned_data['title']` … | `**form.cleaned_data` |
| 4. Вигляд | `FormHelper` + `Layout(Fieldset, Row, Column, Submit)` | те саме, слово в слово |
| 5. Що далі | `services.create_note(user=…, title=…)` | `place_order(cart=…, **cleaned_data)` |

Повний код прикладу:

```python
"""
checkout_example.py — та сама ідея форми на іншому домені: магазин, «Оформлення замовлення».

Це НЕ частина застосунку CrispyNotes. Файл самодостатній: запускається однією командою
і показує, що скелет NoteForm (поля → правила → FormHelper + Layout → сервіс) переноситься
на будь-який продукт.

Запуск (з теки crispy_notes_project, у тому самому віртуальному середовищі):

    python docs/examples/checkout_example.py
"""
import django
from django.conf import settings

settings.configure(
    INSTALLED_APPS=["crispy_forms", "crispy_bootstrap5"],
    TEMPLATES=[{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True}],
    CRISPY_ALLOWED_TEMPLATE_PACKS="bootstrap5",
    CRISPY_TEMPLATE_PACK="bootstrap5",
    LANGUAGE_CODE="uk",
    USE_I18N=True,
    ROOT_URLCONF=__name__,
)
django.setup()

urlpatterns = []  # приклад не має сторінок; рядок потрібен лише, щоб Django не шукав urls.py

from crispy_forms.helper import FormHelper
from crispy_forms.layout import Column, Field, Fieldset, Layout, Row, Submit
from django import forms
from django.template import Context, Template


# ── 1. Форма: що питаємо і що приймаємо ─────────────────────────────────────
class CheckoutForm(forms.Form):
    """Оформлення замовлення. Звичайна forms.Form: дані йдуть не в одну модель, а в сервіс."""

    DELIVERY = [("branch", "У відділення"), ("courier", "Кур'єром")]
    PAYMENT = [("card", "Карткою онлайн"), ("cod", "Післяплата")]

    full_name = forms.CharField(label="Ім'я та прізвище", max_length=100)
    phone = forms.CharField(label="Телефон", max_length=20, help_text="У форматі +380XXXXXXXXX.")
    delivery = forms.ChoiceField(label="Доставка", choices=DELIVERY)
    payment = forms.ChoiceField(label="Оплата", choices=PAYMENT)
    city = forms.CharField(label="Місто", max_length=60)
    address = forms.CharField(label="Відділення або адреса", max_length=200)
    comment = forms.CharField(label="Коментар", widget=forms.Textarea, required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Вигляд — так само, як у NoteForm: FormHelper + Layout.
        self.helper = FormHelper()
        self.helper.form_method = "post"
        self.helper.form_id = "checkout-form"
        self.helper.layout = Layout(
            Fieldset(
                "Отримувач",
                Row(
                    Column("full_name", css_class="col-md-7"),
                    Column("phone", css_class="col-md-5"),
                ),
            ),
            Fieldset(
                "Доставка та оплата",
                Row(
                    Column("delivery", css_class="col-md-6"),
                    Column("payment", css_class="col-md-6"),
                ),
                Row(
                    Column("city", css_class="col-md-4"),
                    Column("address", css_class="col-md-8"),
                ),
            ),
            Field("comment", rows=2, placeholder="Наприклад: подзвонити за годину"),
            Submit("submit", "Підтвердити замовлення"),
        )

    def clean_phone(self):
        """Правило одного поля: телефон у форматі +380 і 9 цифр."""
        phone = self.cleaned_data["phone"].replace(" ", "")
        if not (phone.startswith("+380") and len(phone) == 13 and phone[1:].isdigit()):
            raise forms.ValidationError("Телефон має бути у форматі +380XXXXXXXXX.")
        return phone

    def clean(self):
        """Правило між полями: післяплата можлива лише у відділення."""
        cleaned = super().clean()
        if cleaned.get("payment") == "cod" and cleaned.get("delivery") == "courier":
            self.add_error("payment", "Післяплата доступна лише для доставки у відділення.")
        return cleaned


# ── 2. Сервіс: що відбувається після форми ──────────────────────────────────
def place_order(*, cart: list[dict], full_name: str, phone: str, delivery: str,
                payment: str, city: str, address: str, comment: str = "") -> dict:
    """
    Створити замовлення з кошика. Про request і форми сервіс нічого не знає.

    У справжньому магазині тут були б transaction.atomic(), Order.objects.create(...),
    списання залишків зі складу і лист покупцю. Тут — лише підрахунок, щоб приклад запускався без бази.
    """
    if not cart:
        raise ValueError("Кошик порожній.")
    total = sum(item["price"] * item["qty"] for item in cart)
    shipping = 0 if delivery == "branch" else 80
    return {
        "customer": full_name,
        "phone": phone,
        "to": f"{city}, {address}",
        "payment": payment,
        "items": len(cart),
        "total": total + shipping,
    }


# ── 3. Те, що у справжньому проєкті робила б view ───────────────────────────
def checkout(post_data: dict, cart: list[dict]):
    """Мініатюра view: форма → is_valid() → сервіс. Повертає (замовлення, форма)."""
    form = CheckoutForm(post_data)
    if form.is_valid():
        return place_order(cart=cart, **form.cleaned_data), form
    return None, form


if __name__ == "__main__":
    cart = [{"name": "Чашка", "price": 180, "qty": 2}, {"name": "Чай", "price": 95, "qty": 1}]
    good = {
        "full_name": "Олена Коваль", "phone": "+380 67 123 45 67",
        "delivery": "branch", "payment": "cod",
        "city": "Львів", "address": "Відділення №12",
    }

    print("1) Валідні дані")
    order, form = checkout(good, cart)
    print("   is_valid():", form.is_valid())
    print("   замовлення:", order)

    print("2) Післяплата + кур'єр")
    order, form = checkout({**good, "delivery": "courier", "address": "вул. Зелена, 5"}, cart)
    print("   is_valid():", form.is_valid())
    print("   errors:", dict(form.errors))

    print("3) Поганий телефон і порожнє місто")
    order, form = checkout({**good, "phone": "0671234567", "city": ""}, cart)
    print("   errors:", dict(form.errors))

    print("4) Що дає {% crispy form %} для порожньої форми")
    html = Template("{% load crispy_forms_tags %}{% crispy form %}").render(Context({"form": CheckoutForm()}))
    print("   символів HTML:", len(html))
    for needle in ('<form', '<fieldset', 'class="row', 'class="col-md-', 'form-control', 'type="submit"'):
        print(f"   {needle:<16} × {html.count(needle)}")
```

## 5. Вправа: візьми свій продукт

Придумай застосунок, який тобі цікавий, і одну форму в ньому. Заповни картку. Порада: почни з останнього рядка — коли знаєш, що має статися, ясно, які дані потрібні.

| Питання | Моя відповідь |
|---|---|
| Мій продукт і ситуація | |
| Хто заповнює форму | |
| 1. Поля (3–6) | |
| 2. Правило одного поля (`clean_<поле>`) | |
| 2. Правило між полями (`clean`) | |
| 4. Ескіз Layout (`Fieldset`, `Row`, `Column`, `Submit`) | |
| 5. Сервіс після: назва функції і що вона робить | |
| Вид форми: `Form` чи `ModelForm`, GET чи POST, файли? | |

Потім перепиши `checkout_example.py` під свою картку: зміни поля, одне правило в `clean()`, Layout і функцію-сервіс.

