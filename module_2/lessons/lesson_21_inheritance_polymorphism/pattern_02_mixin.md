# Патерн: міксин — `NightMixin`

> **Урок:** 21 — успадкування і поліморфізм · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Нічна надбавка 30 % потрібна і таксі, і дронам, і кур'єрам. Підкласи `NightTaxi`, `NightDrone`, `NightCourier`, кожен з копією формули, — це дублювання.

**Рішення.** Маленький клас лише з добавкою, який «підмішують» першим у список батьків. Сам по собі він не працює: він викликає `super()`, тобто **наступний клас у MRO**.

```mermaid
classDiagram
    class Delivery {
        +fare() int
        +describe() str
    }
    class TaxiDelivery {
        +fare() int
        +describe() str
    }
    class NightMixin {
        <<mixin>>
        +fare() int  super().fare() * 1.3
        +describe() str  super() + " (ніч)"
    }
    class NightTaxi
    Delivery <|-- TaxiDelivery
    TaxiDelivery <|-- NightTaxi
    NightMixin <|-- NightTaxi
    note for NightTaxi "class NightTaxi(NightMixin, TaxiDelivery)<br>MRO: NightTaxi → NightMixin → TaxiDelivery → Delivery → object"
```

```python
class NightMixin:
    def fare(self):
        return round(super().fare() * 1.3)

    def describe(self):
        return super().describe() + " (ніч)"

class NightTaxi(NightMixin, TaxiDelivery):
    pass

print(NightTaxi(3, "Оболонь", "Іра").describe())
print([c.__name__ for c in NightTaxi.__mro__])
```

```text
Таксі №3: Оболонь, 104 грн, ~25 хв, водій Іра (ніч)
['NightTaxi', 'NightMixin', 'TaxiDelivery', 'Delivery', 'object']
```

**Чому міксин першим.** Python шукає метод зліва направо за `__mro__`. `NightMixin.fare` знаходиться раніше, бере `super().fare()` у `TaxiDelivery` (80) і множить: `round(80 * 1.3) = 104`.

**Де ще зустрінеш:** у Django `LoginRequiredMixin`, `PermissionRequiredMixin` у класах-представленнях. Правило те саме: міксин — зліва, основний клас — справа.

**Пастка:** міксин без `super()` обриває ланцюжок, і батьківська логіка тихо зникає.

---

← [Патерн: шаблонний метод і поліморфізм — `Delivery`](pattern_01_template_method.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: композиція замість успадкування — `ComposedDelivery`](pattern_03_composition.md) →
