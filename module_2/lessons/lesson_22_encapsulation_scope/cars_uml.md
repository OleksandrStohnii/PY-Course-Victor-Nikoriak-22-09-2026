# UML лабораторної «Машини»

> **Урок:** 22 — інкапсуляція · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

## Урок 22: інкапсуляція і порівняння

**Проблема.** `car.mpg = -5` — і вся статистика парку зламана. А `sorted(cars)` для своїх класів просто падає: Python не знає, яка машина «менша».

**Рішення.**
- `_mpg` — «не чіпай ззовні» за домовленістю, `__weight` — ім'я спотворюється в `_Car__weight`. Змінювати лише через методи `set_mpg`, `get_weight`.
- `__lt__` і `__eq__` — тепер працюють `sorted`, `max`, `==`.
- `__call__` — машина «рахує пальне», як функція.
- `CarFleet` — контейнер (`__len__`, `__getitem__`) над списком машин.

```mermaid
classDiagram
    class Car {
        +name: str
        #_mpg: float  «захищене за домовленістю»
        -__weight: float  «стає _Car__weight»
        +origin: str
        +set_mpg(value) None  перевіряє > 0
        +get_weight() float
        +info() str
        +#95;#95;str#95;#95;() str
        +#95;#95;repr#95;#95;() str
        +#95;#95;eq#95;#95;(other) bool
        +#95;#95;lt#95;#95;(other) bool
        +#95;#95;len#95;#95;() int
    }
    class GasolineCar {
        +efficiency() float  mpg × 1.0
        +#95;#95;call#95;#95;(km) float  літри
    }
    class DieselCar {
        +efficiency() float
        +#95;#95;call#95;#95;(km) float  літри
    }
    class ElectricCar {
        +efficiency() float  mpg × 2.5
        +#95;#95;call#95;#95;(km) float  кВт·год ⚠
    }
    class CarFleet {
        +cars: list~Car~
        +#95;#95;len#95;#95;() int
        +#95;#95;getitem#95;#95;(i) Car
        +most_efficient() Car  max(cars)
        +sorted_by_efficiency() list  sorted(cars)
    }
    Car <|-- GasolineCar
    Car <|-- DieselCar
    Car <|-- ElectricCar
    CarFleet o-- "*" Car
    note for CarFleet "max() і sorted() працюють,<br>бо в Car є \_\_lt\_\_"
```

---

← [Патерн: скінченний автомат та інкапсуляція — `SafeOrder`](pattern_01_state_machine.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: дескриптор — `Positive` у `Tariff`](../lesson_24_property_decorators_dunder/pattern_01_descriptor.md) →
