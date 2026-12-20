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
