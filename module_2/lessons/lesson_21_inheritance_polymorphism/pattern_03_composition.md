# Патерн: композиція замість успадкування — `ComposedDelivery`

> **Урок:** 21 — успадкування і поліморфізм · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Види доставки × нічна надбавка × промокод × експрес — підкласів стає `NightPromoExpressTaxi`. Кожна нова «добавка» подвоює кількість класів.

**Рішення.** Не успадковувати поведінку, а **передати її об'єктом**. `ComposedDelivery` не знає формули ціни: вона приходить ззовні функцією `pricing`.

```mermaid
classDiagram
    direction LR
    class ComposedDelivery {
        +order_id: int
        +district: str
        +kind: str
        +pricing: Callable
        +fare() int  pricing(district)
    }
    class Pricing {
        <<interface>>
        +#95;#95;call#95;#95;(district) int
    }
    class flat_price {
        <<function>>
    }
    class night_price {
        <<function>>
    }
    ComposedDelivery o-- Pricing : має
    Pricing <|.. flat_price
    Pricing <|.. night_price
```

```python
class ComposedDelivery:
    def __init__(self, order_id, district, pricing, kind):
        self.order_id, self.district, self.pricing, self.kind = order_id, district, pricing, kind

    def fare(self):
        return self.pricing(self.district)

flat = lambda district: 40
night = lambda district: round(60 * 1.3)
print(ComposedDelivery(5, "Поділ", flat, "Кур'єр").fare(),
      ComposedDelivery(6, "Поділ", night, "Таксі вночі").fare())
```

```text
40 78
```

**Навіщо.** Нова формула — нова функція, без нового класу. Формулу можна змінити **під час роботи** програми (`d.pricing = night`) — успадкування так не вміє.

**Коли що.** «Таксі — це різновид доставки» → успадкування. «Доставка має спосіб рахувати ціну» → композиція. Відома порада з книги «Design Patterns» (GoF): *віддавай перевагу композиції над успадкуванням*.

---

← [Патерн: міксин — `NightMixin`](pattern_02_mixin.md) · [зміст](../../class_diagrams_patterns.md) · [UML «Титанік»](titanic_uml.md) →
