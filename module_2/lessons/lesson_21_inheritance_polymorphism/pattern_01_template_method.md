# Патерн: шаблонний метод і поліморфізм — `Delivery`

> **Урок:** 21 — успадкування і поліморфізм · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Самовивіз, таксі, кур'єр описуються однаково: «вид №номер: район, ціна, час». Різняться лише ціна і час. Копіювати `describe` у кожен клас — отже тричі виправляти помилку.

**Рішення.** Батьківський клас пише **алгоритм** (`describe`) і залишає «дірки» (`fare`, `eta`). Підкласи заповнюють лише дірки. Це **шаблонний метод** (Template Method).

```mermaid
classDiagram
    class Delivery {
        <<abstract>>
        +kind: str = "Доставка"
        +order_id: int
        +district: str
        +fare()* int
        +eta() int
        +describe() str
    }
    class Pickup {
        +kind = "Самовивіз"
        +fare() int
        +eta() int
    }
    class TaxiDelivery {
        +kind = "Таксі"
        +driver: str
        +FEES: dict
        +fare() int
        +eta() int
        +describe() str
    }
    class CourierDelivery {
        +kind = "Кур'єр"
        +AREA: set
        +fare() int
        +eta() int
    }
    Delivery <|-- Pickup
    Delivery <|-- TaxiDelivery
    Delivery <|-- CourierDelivery
    note for Delivery "describe() — шаблон: викликає fare() і eta()<br>fare()* — абстрактний: кожен підклас мусить визначити"
```

```python
class Delivery:
    kind = "Доставка"

    def fare(self):
        raise NotImplementedError(f"{type(self).__name__} має визначити fare()")

    def eta(self):
        return 30

    def describe(self):           # шаблон
        return f"{self.kind} №{self.order_id}: {self.district}, {self.fare()} грн, ~{self.eta()} хв"

for d in [Pickup(1, "Поділ"), TaxiDelivery(2, "Оболонь", "Петро")]:
    print(d.describe())           # поліморфізм: один виклик — різна поведінка
```

```text
Самовивіз №1: Поділ, 0 грн, ~15 хв
Таксі №2: Оболонь, 80 грн, ~25 хв, водій Петро
NotImplementedError: Delivery має визначити fare()
```

**Поліморфізм** — це рядок `d.describe()`: код у циклі не знає, яка саме доставка перед ним. Новий вид (`DroneDelivery`) додається **без змін** у циклі — це принцип «відкрито для розширення, закрито для змін» (Open/Closed).

**`super().describe()`** у `TaxiDelivery` — не переписати, а **доповнити** батьківську поведінку («+ водій Петро»).

**Пастка:** якщо підклас змінює зміст методу (наприклад, `fare()` раптом повертає рядок), цикл зламається. Підклас має виконувати **ту саму обіцянку**, що й батько (принцип підстановки Лісков).

---

← [UML «Титанік»](../lesson_20_classes_namespace/titanic_uml.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: міксин — `NightMixin`](pattern_02_mixin.md) →
