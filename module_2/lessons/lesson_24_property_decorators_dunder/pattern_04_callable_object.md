# Патерн: об'єкт-функція — `Surge`

> **Урок:** 24 — property, дандери, дескриптори · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Коефіцієнт попиту в дощ — 1.5, у свято — 2.0. Функція `surge(fare, factor)` змушує передавати `factor` у кожен виклик, а `map(surge, fares)` уже не спрацює.

**Рішення.** Клас з `__call__`: налаштування зберігаються в `self`, а сам об'єкт викликається, як функція.

```mermaid
classDiagram
    class Surge {
        <<callable>>
        +factor: float
        +#95;#95;init#95;#95;(factor)
        +#95;#95;call#95;#95;(fare) int
    }
    note for Surge "rain = Surge(1.5)<br>rain(80) → Surge.\_\_call\_\_(rain, 80) → 120"
```

```python
class Surge:
    def __init__(self, factor):
        self.factor = factor

    def __call__(self, fare):
        return round(fare * self.factor)

rain = Surge(1.5)
print(rain(80), callable(rain), list(map(rain, [40, 60])))
```

```text
120 True [60, 90]
```

**Те саме — замиканням чи `partial`.** Урок 19 робив це функцією всередині функції; `functools.partial` — третій варіант. Клас вигідний, коли налаштувань багато або їх треба змінювати й показувати (`__repr__`).

---

← [Патерн: стратегія — способи оплати і знижки](pattern_03_strategy.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: контейнер — `Menu`](pattern_05_container.md) →
