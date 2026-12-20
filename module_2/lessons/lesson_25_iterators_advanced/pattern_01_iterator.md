# Патерн: ітератор — `ShiftLog` і `Peekable`

> **Урок:** 25 — ітератори і генератори · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Журнал зміни може лежати у списку, у файлі чи приходити з мережі. Код, що читає записи, не має про це знати.

**Рішення.** **Ітератор** відділяє «як обійти» від «де лежить». Є два класи-ролі:
- **ітерабельний** (`Iterable`) — те, по чому можна пройти: має `__iter__`;
- **ітератор** (`Iterator`) — «закладка», що пам'ятає позицію: має `__next__` і `__iter__`, який повертає сам себе.

```mermaid
classDiagram
    direction LR
    class Iterable {
        <<protocol>>
        +#95;#95;iter#95;#95;() Iterator
    }
    class Iterator {
        <<protocol>>
        +#95;#95;next#95;#95;() item  або StopIteration
        +#95;#95;iter#95;#95;() self
    }
    class ShiftLog {
        +lines: list
        +#95;#95;iter#95;#95;() generator  через yield
    }
    class ShiftLogIterator {
        -_lines: list
        -_position: int
        +#95;#95;iter#95;#95;() self
        +#95;#95;next#95;#95;() str
    }
    class Peekable {
        -_it: Iterator
        -_buffer: list
        +#95;#95;iter#95;#95;() self
        +#95;#95;next#95;#95;() item
        +peek(default) item  подивитись, не забираючи
    }
    Iterable <|-- Iterator
    Iterable <|.. ShiftLog
    Iterator <|.. ShiftLogIterator
    Iterator <|.. Peekable
    Peekable o-- Iterator : обгортає будь-який
```

```python
lines = ["08:00 відкрили", "12:30 обід", "22:00 закрили"]

log = ShiftLog(lines)
print(list(log), list(log))            # ітерабельний: щоразу новий генератор

it = ShiftLogIterator(lines)
print(list(it), list(it))              # ітератор: одноразовий

p = Peekable(lines)
print(p.peek(), next(p), next(p), p.peek(), next(p), p.peek("кінець"))
```

```text
['08:00 відкрили', '12:30 обід', '22:00 закрили'] ['08:00 відкрили', '12:30 обід', '22:00 закрили']
['08:00 відкрили', '12:30 обід', '22:00 закрили'] []
08:00 відкрили 08:00 відкрили 12:30 обід 22:00 закрили 22:00 закрили кінець
```

**Головна різниця.** `ShiftLog` можна обійти скільки завгодно разів: кожен `for` викликає `__iter__` і отримує **новий** генератор. `ShiftLogIterator` — сам собі закладка: після першого проходу він порожній.

**`Peekable` — обгортка** (у GoF це патерн «Декоратор»): бере будь-який ітератор і **додає** вміння `peek`, не змінюючи його.

**Де ще зустрінеш:** `for line in open(...)`, курсор бази даних, `QuerySet.iterator()` у Django, потокове читання відповіді HTTP.

---

← [UML «Машини»](../lesson_24_property_decorators_dunder/cars_uml.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: впровадження залежності і тестовий двійник — `SmsGateway`](../lesson_26_pytest_testing/pattern_01_dependency_injection.md) →
