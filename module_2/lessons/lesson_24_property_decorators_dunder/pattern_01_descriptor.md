# Патерн: дескриптор — `Positive` у `Tariff`

> **Урок:** 24 — property, дандери, дескриптори · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** У тарифу три поля (`base`, `per_km`, `min_fare`), і всі мають бути додатними. Три `@property` з однаковим сеттером — це три копії одного `if`.

**Рішення.** Перевірку виносять в окремий клас-**дескриптор** з методами `__get__` / `__set__`. Його екземпляр кладуть **атрибутом класу** — і Python сам викликає ці методи при кожному читанні й записі поля.

```mermaid
classDiagram
    direction LR
    class Positive {
        <<descriptor>>
        -name: str  "_" + ім'я поля
        +#95;#95;set_name#95;#95;(owner, name) None
        +#95;#95;get#95;#95;(obj, objtype) value
        +#95;#95;set#95;#95;(obj, value) None  перевіряє > 0
    }
    class Tariff {
        +base: Positive
        +per_km: Positive
        +min_fare: Positive
        +fare(km) int
    }
    Tariff *-- "3" Positive : атрибути класу
    note for Tariff "t.per_km = -1 → Positive.\_\_set\_\_(t, -1) → ValueError<br>самі значення лежать у t._base, t._per_km, t._min_fare"
```

```python
class Positive:
    def __set_name__(self, owner, name):
        self.name = "_" + name

    def __get__(self, obj, objtype=None):
        return self if obj is None else getattr(obj, self.name)

    def __set__(self, obj, value):
        if value <= 0:
            raise ValueError(f"{self.name[1:]} має бути більшим за 0, а маємо {value}")
        setattr(obj, self.name, value)

class Tariff:
    base = Positive()
    per_km = Positive()
    min_fare = Positive()

    def __init__(self, base, per_km, min_fare):
        self.base, self.per_km, self.min_fare = base, per_km, min_fare

    def fare(self, km):
        return max(self.min_fare, self.base + self.per_km * km)

t = Tariff(40, 12, 70)
print(t.fare(1), t.fare(5), vars(t))
Tariff(40, -1, 70)
```

```text
70 100 {'_base': 40, '_per_km': 12, '_min_fare': 70}
ValueError: per_km має бути більшим за 0, а маємо -1
```

**`__set_name__`** Python викликає один раз, коли створює клас `Tariff`: дескриптор дізнається, як його назвали (`"per_km"`), і зберігає значення під `_per_km`.

**Де ще зустрінеш:** `@property`, `@classmethod`, `@staticmethod` — це теж дескриптори. Поля моделей Django (`models.CharField`) і SQLAlchemy (`mapped_column`) працюють на тому самому механізмі.

---

← [UML «Машини»](../lesson_22_encapsulation_scope/cars_uml.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: об'єкт-значення — `Money`](pattern_02_value_object.md) →
