# Патерн: скінченний автомат та інкапсуляція — `SafeOrder`

> **Урок:** 22 — інкапсуляція · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** `order.status = "delivered"` одразу після створення — і замовлення «доставлено», хоча його навіть не готували. Будь-хто може записати будь-що.

**Рішення.** Дві речі разом:
- **скінченний автомат** — таблиця `TRANSITIONS`: з якого статусу в який можна перейти;
- **інкапсуляція** — статус лежить у `_status`, назовні лише `@property` для читання, а змінюють його тільки методи `cook`, `send`, `deliver`, `cancel`.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> new
    new --> cooking : cook()
    new --> cancelled : cancel()
    cooking --> on_the_way : send()
    cooking --> cancelled : cancel()
    on_the_way --> delivered : deliver()
    delivered --> returned : return_order() у ReturnableOrder
    delivered --> [*]
    cancelled --> [*]
```

```mermaid
classDiagram
    class SafeOrder {
        +TRANSITIONS: dict
        +MAX_DISCOUNT: int = 50
        +id: int
        -_bill: float
        -_status: str
        -_history: list
        +bill: float  «property, лише читання»
        +status: str  «property, лише читання»
        +history: tuple  «property, копія»
        +apply_discount(percent) None
        +cook() None
        +send() None
        +deliver() None
        +cancel() None
        -_move(new_status) None
    }
    class ReturnableOrder {
        +TRANSITIONS: dict  + delivered → returned
        -_return_reason: str
        +return_reason: str  «property»
        +return_order(reason) None
    }
    SafeOrder <|-- ReturnableOrder
```

```python
so = SafeOrder(7, 540)
so.cook(); so.send(); so.deliver()
print(so.status, so.history)
so.cancel()
so.status = "new"
```

```text
delivered ('new', 'cooking', 'on_the_way', 'delivered')
ValueError: замовлення №7: не можна delivered → cancelled
AttributeError: property 'status' of 'SafeOrder' object has no setter
```

**Чому `history` повертає `tuple`.** Якби властивість віддавала сам список `_history`, ззовні можна було б зробити `so.history.append("delivered")` в обхід автомата. Кортеж — незмінна копія.

**Розширення без поломки.** `ReturnableOrder` лише **додає** рядок у таблицю переходів. Метод `_move` не змінювався — автомат працює з будь-якою таблицею.

**Де ще зустрінеш:** статуси замовлень, оплат, заявок у будь-якому бекенді; у Django — бібліотека `django-fsm`.

---

← [UML «Титанік»](../lesson_21_inheritance_polymorphism/titanic_uml.md) · [зміст](../../class_diagrams_patterns.md) · [UML «Машини»](cars_uml.md) →
