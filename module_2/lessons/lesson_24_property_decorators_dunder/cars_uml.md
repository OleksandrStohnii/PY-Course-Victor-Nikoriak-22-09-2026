# UML лабораторної «Машини»

> **Урок:** 24 — property, дандери, дескриптори · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

## Урок 24: дескриптори замість однакових перевірок

**Проблема.** Після уроку 22 у `Car` три поля потребують однакової перевірки «число > 0»: `mpg`, `weight`, `horsepower`. Три `@property` з сеттерами — це три копії одного коду.

**Рішення.** Дескриптор `PositiveNumber` (той самий механізм, що `Positive` у [розділі 7](pattern_01_descriptor.md)). У лабораторній ще два: `RangedNumber(min, max)` і `ValidatedChoice(choices)`. А `MyProperty` показує, що сам `@property` — це просто дескриптор, який можна написати руками.

```mermaid
classDiagram
    direction LR
    class Descriptor {
        <<protocol>>
        +#95;#95;set_name#95;#95;(owner, name)
        +#95;#95;get#95;#95;(instance, owner)
        +#95;#95;set#95;#95;(instance, value)
    }
    class PositiveNumber {
        +name: str
        +storage: str  "_" + name
        +#95;#95;set#95;#95;() TypeError / ValueError
    }
    class RangedNumber {
        +min_val
        +max_val
    }
    class ValidatedChoice {
        +choices
    }
    class MyProperty {
        +fget
        +fset
        +setter(fset) MyProperty
    }
    class Car {
        +mpg: PositiveNumber
        +weight: PositiveNumber
        +horsepower: PositiveNumber
        +name: str
        +origin: str
        +efficiency() float
        +power_to_weight() float
        +#95;#95;lt#95;#95;(other) bool
        +#95;#95;eq#95;#95;(other) bool
    }
    class CarWithAcceleration {
        +acceleration: property  0 < a ≤ 30
    }
    Descriptor <|.. PositiveNumber
    Descriptor <|.. RangedNumber
    Descriptor <|.. ValidatedChoice
    Descriptor <|.. MyProperty
    Car *-- "3" PositiveNumber : атрибути класу
    Car <|-- CarWithAcceleration
```

```python
fleet = CarFleet([GasolineCar("ford", 18, 3500, 130, "usa"),
                  ElectricCar("leaf", 40, 3300, 110, "japan"),
                  GasolineCar("vw", 30, 2200, 70, "europe")])
print(len(fleet), fleet[0], fleet.most_efficient(), fleet.sorted_by_efficiency())
print([(c.name, c.efficiency()) for c in fleet])
Car("x", -5, 3000, 100, "usa")
Car("x", "20", 3000, 100, "usa")
```

```text
3 GasolineCar('ford', mpg=18) ElectricCar('leaf', mpg=40) [GasolineCar('ford', mpg=18), GasolineCar('vw', mpg=30), ElectricCar('leaf', mpg=40)]
[('ford', 18), ('leaf', 100.0), ('vw', 30)]
ValueError mpg має бути > 0, отримано -5
TypeError mpg має бути числом, отримано str
```

**Помітив?** `most_efficient()` повертає `leaf`, хоча `max` дивиться на `mpg` (40), а не на `efficiency()` (100). `__lt__` порівнює одне, а метод називається про інше. Такі розбіжності між назвою і поведінкою — перше, що ловить SOLID-огляд.

---

← [Патерн: контейнер — `Menu`](pattern_05_container.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: ітератор — `ShiftLog` і `Peekable`](../lesson_25_iterators_advanced/pattern_01_iterator.md) →
