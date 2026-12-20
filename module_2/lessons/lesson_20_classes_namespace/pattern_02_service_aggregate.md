# Патерн: сервіс і агрегат — `DeliveryService`

> **Урок:** 20 — класи і простір імен · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Є замовлення і доставки. Хто стежить, що доставка не створюється для неіснуючого замовлення і що в одного замовлення лише одна доставка? Якщо ці правила розкидані по коду, їх обов'язково хтось обійде.

**Рішення.** Один клас-**сервіс** володіє колекціями і є **єдиними дверима** для змін. Інші класи (`Order`, `Delivery`) лише знають свої дані.

```mermaid
classDiagram
    direction LR
    class DeliveryService {
        -orders: dict~int, Order~
        -deliveries: dict~int, Delivery~
        -next_id: int
        +add_order(line) Order
        +add_delivery(order_id, district, driver) Delivery
        +report() str
    }
    class Order {
        +id: int
        +bill: float
        +from_line(line, order_id)$ Order
    }
    class Delivery {
        +order_id: int
        +district: str
        +driver: str
        +FEES: dict
        +fare() int
    }
    class Customer {
        +name: str
        +orders: list~Order~
        +add(order) None
        +spent() float
    }
    DeliveryService "1" *-- "*" Order : створює і зберігає
    DeliveryService "1" *-- "0..*" Delivery : створює і зберігає
    Delivery ..> Order : order_id
    Customer "1" o-- "*" Order : тримає, але не створює
```

```python
s = DeliveryService()
s.add_order("2024-07-19 18:30;540.00;50;2")
s.add_order("2024-07-19 12:10;320.00;0;1")
s.add_delivery(1, "Оболонь", "Петро")
print(s.report())
s.add_delivery(9, "Поділ", "Іра")
```

```text
Замовлень: 2, з доставкою: 1; кафе 860.00 грн, таксі 80 грн
ValueError: замовлення №9 немає
```

**Композиція чи агрегація.** `DeliveryService` сам створює `Order` і `Delivery` — це композиція (ромб зафарбований). `Customer` отримує вже готові замовлення ззовні — агрегація (ромб порожній): видалиш клієнта, а замовлення лишаться в сервісі.

**Де ще зустрінеш:** у FastAPI і Django сервісний шар (`services.py`) робить саме це. У DDD такий «головний» об'єкт називають **агрегатом**, а його правила — **інваріантами**.

---

← [Патерн: фабричний метод — `Order.from_line`](pattern_01_factory_method.md) · [зміст](../../class_diagrams_patterns.md) · [UML «Титанік»](titanic_uml.md) →
