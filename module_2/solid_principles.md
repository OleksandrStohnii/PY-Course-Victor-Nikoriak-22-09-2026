# SOLID на класах модуля 2

> **Урок:** 20–29 · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](lessons/lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**SOLID** — п'ять принципів, які зібрав Роберт Мартін («дядько Боб»). Вони відповідають на одне питання: **як писати класи, щоб зміна в одному місці не ламала інші**. Кожен принцип нижче — на класі з наших уроків: де він виконаний і де порушений.

| Літера | Принцип | Одним реченням | Де в модулі 2 |
|---|---|---|---|
| **S** | Single Responsibility | у класу одна причина змінюватися | `TitanicAnalyzer` рахує **і** малює |
| **O** | Open/Closed | нове додаємо новим класом, а не правкою старого | `Delivery` → `DroneDelivery`; `Passenger` → `FairRescueSystem` |
| **L** | Liskov Substitution | підклас можна підставити замість батька | `ElectricCar.__call__` повертає кВт·год замість літрів |
| **I** | Interface Segregation | малі інтерфейси замість одного великого | `Gateway.send`, `PaymentMethod.pay`, `Menu` лише для читання |
| **D** | Dependency Inversion | залежати від абстракції, отримувати її ззовні | `notify_client(gateway)`, `RescueSystem(lifeboats)`, `Dispatcher(price_function)` |

## S — принцип єдиної відповідальності

**Порушення.** `TitanicAnalyzer` має дві причини змінюватися: зміниться формула статистики або зміниться бібліотека графіків (`seaborn` → `plotly`). Обидві зміни зачеплять один клас.

```mermaid
classDiagram
    direction LR
    class TitanicAnalyzer_before["TitanicAnalyzer (до)"] {
        +survival_rate() float
        +survival_by_class() dict
        +to_dataframe() DataFrame
        +plot_survival_hist() None
    }
    class TitanicStats {
        +survival_rate() float
        +survival_by_class() dict
    }
    class TitanicTable {
        +to_dataframe() DataFrame
    }
    class TitanicPlots {
        +plot_survival_hist(df) None
    }
    TitanicTable ..> TitanicStats : дані
    TitanicPlots ..> TitanicTable : DataFrame
```

**Виправлення.** Статистика окремо, таблиця окремо, графіки окремо. `TitanicStats` тепер можна тестувати без `matplotlib`:

```text
0.6 {1: 0.0, 2: 1.0, 3: 0.67}
```

**Як помітити.** Опиши клас одним реченням без «і». «Рахує статистику пасажирів **і** малює графіки» — два класи.

## O — принцип відкритості/закритості

**Виконано.** `RescueSystem.evacuate` сортує за `p.lifeboat_priority()`. Новий клас `CrewMember(Passenger)` зі своїм пріоритетом додається **без жодної правки** в `evacuate`. Так само `DroneDelivery(Delivery)` не змінює `describe`.

**Порушення виглядало б так:**

```python
def priority(p):                    # кожен новий клас пасажира → правка тут
    if p.pclass == 1: return 3
    elif p.pclass == 2: return 2
    elif p.pclass == 3: return 1
```

**Як помітити.** Ланцюжок `if/elif` за типом чи «видом» об'єкта, який росте з кожною новою вимогою. Ліки — поліморфізм ([патерн «шаблонний метод»](lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md)) або стратегія ([патерн «стратегія»](lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md)).

## L — принцип підстановки Лісков

**Порушення в лабораторній.** Обидві машини мають `__call__(km)`, але `GasolineCar` повертає **літри**, а `ElectricCar` — **кВт·год**. Код, що працює з «будь-якою `Car`», отримує безглуздий результат і **не падає**:

```python
print("сума «пального» на 100 км:", sum(c(100) for c in fleet))
```

```text
сума «пального» на 100 км: 35.91 ← літри + кВт·год
```

**Виправлення.** Однакова обіцянка для всіх підкласів: повертати величину **разом з одиницею**.

```python
@dataclass(frozen=True)
class Energy:
    amount: float
    unit: str

class GasolineCar2(GasolineCar):
    def __call__(self, km):
        return Energy(super().__call__(km), "л")

class ElectricCar2(ElectricCar):
    def __call__(self, km):
        return Energy(super().__call__(km), "кВт·год")
```

```text
ford Energy(amount=13.07, unit='л')
leaf Energy(amount=15.0, unit='кВт·год')
```

Тепер скласти літри з кВт·год «тихо» неможливо: `Energy` не підтримує `+`, і помилку видно одразу.

```mermaid
classDiagram
    direction LR
    class Car {
        +#95;#95;call#95;#95;(km) Energy
    }
    class GasolineCar2 {
        +#95;#95;call#95;#95;(km) Energy  unit = "л"
    }
    class ElectricCar2 {
        +#95;#95;call#95;#95;(km) Energy  unit = "кВт·год"
    }
    class Energy {
        <<value object>>
        +amount: float
        +unit: str
    }
    Car <|-- GasolineCar2
    Car <|-- ElectricCar2
    Car ..> Energy
```

**Як помітити.** Підклас повертає інший тип чи одиниці, кидає виняток, якого батько не кидав, або ігнорує параметр. Перевірка: «чи працюватиме код, написаний для батька, з цим підкласом **без `isinstance`**?»

## I — принцип розділення інтерфейсів

**Виконано.** У модулі 2 «інтерфейси» дуже маленькі, і саме тому їх легко реалізувати й підмінити:

| Інтерфейс | Методи | Хто реалізує |
|---|---|---|
| шлюз сповіщень | `send(phone, text)` | `SmsGateway`, `FakeGateway`, `Mock` |
| спосіб оплати | `pay(amount)` | `CardPayment`, `CashPayment` |
| знижка | `apply(amount)` | `StudentDiscount`, `NightDiscount` |
| меню | `len`, `in`, `[]`, `for` — без запису | `Menu` |

**Порушення виглядало б так:** один великий `class Notifier` з `send_sms`, `send_email`, `send_push`, `send_telegram`. `FakeGateway` у тесті мусив би реалізувати всі чотири, хоча `notify_client` користується одним.

**Ще одне місце — `Car`.** Поле `mpg` (милі на галон) для електромобіля не має сенсу, але `ElectricCar` мусить його мати, бо воно в батьківському класі. Чесніше: спільне `Car` без `mpg` і окремі «бензинова» та «електрична» частини.

## D — принцип інверсії залежностей

**Виконано в трьох місцях модуля:**

```mermaid
classDiagram
    direction LR
    class notify_client {
        <<function>>
    }
    class Gateway {
        <<interface>>
        +send(phone, text)
    }
    class RescueSystem {
        +lifeboats
    }
    class Lifeboat
    class Dispatcher {
        -_price_function
    }
    class PriceFunction {
        <<interface>>
        +#95;#95;call#95;#95;(a, b) int
    }
    notify_client ..> Gateway : параметр gateway
    RescueSystem o-- Lifeboat : передані в #95;#95;init#95;#95;
    Dispatcher o-- PriceFunction : price_function=estimate_price
    Gateway <|.. SmsGateway
    Gateway <|.. FakeGateway
```

- `notify_client(order_id, phone, minutes, gateway)` не створює `SmsGateway` сам — отримує будь-який об'єкт з `send`;
- `RescueSystem(lifeboats)` отримує шлюпки ззовні — у тесті можна дати одну шлюпку на 2 місця;
- `Dispatcher(price_function=estimate_price)` — повільний сервіс цін підміняється швидкою функцією.

**Порушення виглядало б так:**

```python
def notify_client(order_id, phone, minutes):
    gateway = SmsGateway()          # жорстко прив'язано: тест піде в мережу
    ...
```

**Як помітити.** Усередині методу є `SomeClient()`, `open(...)`, `requests.get(...)` чи глобальна змінна з ресурсом. Ліки — отримати це параметром ([патерн «впровадження залежності»](lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md)). У FastAPI для цього є `Depends`.

## SOLID — не правила, а питання

| Питання до класу | Принцип |
|---|---|
| Чи можу я описати клас одним реченням без «і»? | S |
| Новий варіант — це новий клас чи правка старого `if`? | O |
| Чи працює код батька з підкласом без `isinstance`? | L |
| Чи не змушую я реалізовувати методи, які нікому не потрібні? | I |
| Чи можу я підмінити ресурс у тесті, не чіпаючи код? | D |

> Принципи — інструмент огляду коду, а не обов'язкова архітектура. У 30-рядковому скрипті вони зайві; у класах, що живуть і змінюються місяцями, — економлять дні.

---

← [Патерн: шаблонний метод в аналітиці — `DatasetAnalyzer`](bonus/module2_review/pattern_template_method_analytics.md) · [зміст](class_diagrams_patterns.md)
