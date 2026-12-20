# UML лабораторної «Титанік»

> **Урок:** 21 — успадкування і поліморфізм · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

## Урок 21: класи пасажирів і рятувальна система

**Проблема.** Пріоритет у шлюпку залежить від класу квитка. Варіант з `if p.pclass == 1: ... elif ...` у функції евакуації змушує правити евакуацію при кожній зміні правил.

**Рішення.** Кожен клас пасажира **сам** знає свій пріоритет (`lifeboat_priority`). `RescueSystem` лише сортує за ним — і не знає, які класи пасажирів існують.

```mermaid
classDiagram
    class Passenger {
        +passenger_id: int
        +sex: str
        +age: float
        +fare: float
        +survived: int
        +pclass: int
        +who: str  man / woman / child
        +alone: bool
        +is_child() bool
        +survival_label() str
        +lifeboat_priority() int  базово 0
        +from_series(row)$ Passenger
    }
    class FirstClassPassenger {
        +lifeboat_priority() int  3, +2 жінка, +3 дитина
    }
    class SecondClassPassenger {
        +lifeboat_priority() int  2, +1 жінка, +2 дитина
    }
    class ThirdClassPassenger {
        +lifeboat_priority() int  1, +1 жінка, +2 дитина
    }
    class Lifeboat {
        +boat_id: int
        +capacity: int = 20
        +passengers: list
        +has_space() bool
        +add_passenger(p) bool
    }
    class RescueSystem {
        +lifeboats: list~Lifeboat~
        +saved: list
        +not_saved: list
        +evacuate(passengers) tuple
        +report() None
    }
    class FairRescueSystem {
        +evacuate(passengers) tuple  спершу жінки й діти
        +report_by_class() None
    }
    Passenger <|-- FirstClassPassenger
    Passenger <|-- SecondClassPassenger
    Passenger <|-- ThirdClassPassenger
    RescueSystem "1" *-- "*" Lifeboat : має шлюпки
    FairRescueSystem "1" *-- "*" Lifeboat
    Lifeboat "1" o-- "0..capacity" Passenger : садить
    RescueSystem ..> Passenger : sorted(key=lifeboat_priority)
```

```python
CLASSES = {1: FirstClassPassenger, 2: SecondClassPassenger, 3: ThirdClassPassenger}

def make_passenger(row):                       # фабрика: клас обирається за pclass
    return CLASSES[row["pclass"]].from_series(row)

people = [make_passenger(r) for r in rows]     # 5 пасажирів
rs = RescueSystem([Lifeboat(1, 2), Lifeboat(2, 1)])   # лише 3 місця
saved, lost = rs.evacuate(people)
```

```text
[First#1(man, p=3), Third#2(woman, p=2), Third#3(child, p=3), Secon#4(woman, p=3), Third#5(man, p=1)]
врятовані: [First#1(man, p=3), Third#3(child, p=3), Secon#4(woman, p=3)]
ні: [Third#2(woman, p=2), Third#5(man, p=1)]
[Lifeboat#1 [2/2], Lifeboat#2 [1/1]]
```

**Що показав запуск.** Чоловік з першого класу (пріоритет 3) потрапив у шлюпку, а жінка з третього (пріоритет 2) — ні. Правило «спершу жінки й діти» в такій формулі не виконується. Тому в лабораторній є `FairRescueSystem` — і завдяки поліморфізму її можна написати, **не змінюючи** жодного класу пасажира.

**Композиція, а не успадкування.** `RescueSystem` не є шлюпкою і не є пасажиром — вона **має** шлюпки. Перевірка «є чи має» з [пояснення UML](../../class_diagrams_patterns.md#як-читати-uml-діаграму-класу) тут дає однозначну відповідь.

**MRO і ромб (кінець лабораторної).** Класи `A`, `B(A)`, `C(A)`, `D(B, C)` показують, що `super()` іде не до «батька», а до **наступного в `D.__mro__`**: `D → B → C → A → object`. Через це кожен `save()` у ланцюжку викликається рівно один раз.

```mermaid
classDiagram
    direction BT
    class A {
        +save()
    }
    class B {
        +save()  super().save()
    }
    class C {
        +save()  super().save()
    }
    class D {
        +save()  super().save()
    }
    A <|-- B
    A <|-- C
    B <|-- D
    C <|-- D
    note for D "D.\_\_mro\_\_ = D → B → C → A → object<br>super() у B веде до C, а не до A"
```

---

← [Патерн: композиція замість успадкування — `ComposedDelivery`](pattern_03_composition.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: скінченний автомат та інкапсуляція — `SafeOrder`](../lesson_22_encapsulation_scope/pattern_01_state_machine.md) →
