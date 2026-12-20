# Патерн: фабричний метод — `Order.from_line`

> **Урок:** 20 — класи і простір імен · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Замовлення приходять рядками з каси: `"2024-07-19 18:30;540.00;50;2"`. Якщо розбирати рядок у кожному місці, де потрібен `Order`, розбір повториться десятки разів.

**Рішення.** Другий «вхід» у клас — `@classmethod`, який сам розбирає рядок і викликає звичайний конструктор `cls(...)`.

```mermaid
classDiagram
    class Order {
        +id: int
        +time: datetime
        +bill: float
        +tip: float
        +guests: int
        +#95;#95;init#95;#95;(order_id, time, bill, tip, guests)
        +from_line(line, order_id)$ Order
        +meal_type(hour)$ str
        +meal() str
    }
    note for Order "from_line — фабричний метод (classmethod)<br>meal_type — допоміжна функція (staticmethod)"
```

```python
class Order:
    def __init__(self, order_id, time, bill, tip, guests):
        if bill <= 0:
            raise ValueError(f"сума чека має бути більшою за 0, а маємо {bill}")
        ...

    @classmethod
    def from_line(cls, line, order_id):
        time_text, bill, tip, guests = line.split(";")
        return cls(order_id, datetime.strptime(time_text, "%Y-%m-%d %H:%M"),
                   float(bill), float(tip), int(guests))

    @staticmethod
    def meal_type(hour):
        return "обід" if 11 <= hour <= 15 else "вечеря" if 17 <= hour <= 23 else "інше"

    def meal(self):
        return self.meal_type(self.time.hour)

o = Order.from_line("2024-07-19 18:30;540.00;50;2", 1)
print(o, o.meal())
```

```text
Order(№1, 2024-07-19 18:30, 540.00 грн) вечеря
```

**Навіщо `cls`, а не `Order`.** Підклас `VipOrder.from_line(...)` поверне `VipOrder`, а не `Order`: `cls` — це той клас, через який викликали метод.

**Де ще зустрінеш:** `dict.fromkeys(...)`, `datetime.fromisoformat(...)`, `int.from_bytes(...)`, у Django — `Model.objects.create(...)`.

**Пастка:** перевірки — лише в `__init__`. Фабрика розбирає рядок і викликає `cls(...)`, тому правило «`bill > 0`» спрацює для **обох** входів.

---

[зміст](../../class_diagrams_patterns.md) · [Патерн: сервіс і агрегат — `DeliveryService`](pattern_02_service_aggregate.md) →
