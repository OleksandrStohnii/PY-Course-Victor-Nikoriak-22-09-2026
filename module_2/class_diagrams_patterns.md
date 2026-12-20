# 🏛️ Класи модуля 2 як архітектурні патерни — зміст

> Кожен патерн — **окремий файл у папці свого уроку**, поруч з ноутбуком. Тут — як читати UML-діаграми і карта: який файл відкрити.

Цей файл — **загальний зміст** усіх матеріалів модуля 2 про класи. Звідси можна перейти до трьох видів матеріалів:

1. **Як влаштовані класи Python.** [Ментальна модель класів](lessons/lesson_20_classes_namespace/classes_mental_model.md) пояснює, що відбувається при `Order(...)`, де шукаються атрибути і що таке MRO. Розділ 18 там — розширена карта всіх вбудованих класів у Mermaid.
2. **Інтерактивна карта і сторінки класів.** [Інтерактивна карта](lessons/lesson_20_classes_namespace/classes_object_map.html) має три вкладки. «Схема» (Beginner / Advanced) — тут можна викликати методи самому; там є `module` і метаклас `ABCMeta`. «Групування» показує всі класи модуля за родинами. Кожен клас — посилання на свою сторінку: пояснення, ієрархія, протоколи, методи з прикладами і справжнім виводом Python. Усі сторінки разом зібрано в [списку класів](lessons/lesson_20_classes_namespace/classes/index.html).
3. **Як будувати архітектуру.** Вкладка [«Архітектура»](lessons/lesson_20_classes_namespace/classes_object_map.html#arch) інтерактивної карти описує п'ять кроків від картки класу до зібраної програми. Для кожного принципу SOLID і 13 патернів там є проблема, засоби Python, якими їх реалізують (`ABC`, `Protocol`, `@classmethod`, функції, `@dataclass`, `with`…), приклад зі справжнім виводом і пояснення.
4. **Наші класи як архітектурні патерни.** Це 21 файл, кожен поруч з ноутбуком свого уроку. Нижче є короткий опис кожного й таблиця «патерн → файл».

---

## Що де лежить: коротко про кожен файл

### Урок 20 — класи і простір імен
- [Фабричний метод](lessons/lesson_20_classes_namespace/pattern_01_factory_method.md): `Order.from_line` і `Promo.from_text` розбирають «сирий» рядок в одному місці замість десяти.
- [Сервіс і агрегат](lessons/lesson_20_classes_namespace/pattern_02_service_aggregate.md): `DeliveryService` володіє клієнтами й замовленнями і стежить за правилами між ними.
- [Титанік, урок 20](lessons/lesson_20_classes_namespace/titanic_uml.md): `Passenger.from_series` і `TitanicAnalyzer` перетворюють рядок таблиці на об'єкт з поведінкою.

### Урок 21 — успадкування і поліморфізм
- [Шаблонний метод](lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md): `Delivery.describe()` однаковий для всіх, а `fare()` у кожного підкласу свій.
- [Міксин](lessons/lesson_21_inheritance_polymorphism/pattern_02_mixin.md): `NightMixin` додає нічну надбавку будь-якій доставці. Тут же пояснено MRO і `super()`.
- [Композиція](lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md): `ComposedDelivery` складає доставку з частин, коли підкласів стає забагато.
- [Титанік, урок 21](lessons/lesson_21_inheritance_polymorphism/titanic_uml.md): ієрархія пасажирів за класами кают, `Lifeboat` і `RescueSystem` для евакуації за пріоритетом.

### Урок 22 — інкапсуляція
- [Скінченний автомат](lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md): `SafeOrder` змінює статус лише дозволеними переходами; `_status` закрито через `@property`.
- [Машини, урок 22](lessons/lesson_22_encapsulation_scope/cars_uml.md): `Car`, `GasolineCar`, `ElectricCar` і `CarFleet`, захищені поля пального й заряду.

### Урок 24 — property, декоратори, дандери
- [Дескриптор](lessons/lesson_24_property_decorators_dunder/pattern_01_descriptor.md): один клас `Positive` перевіряє всі три поля `Tariff`.
- [Об'єкт-значення](lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md): `Money` не дає скласти гривні з кілометрами.
- [Стратегія](lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md): способи оплати і знижки взаємозамінні, без ланцюжка `if kind == ...`.
- [Об'єкт-функція](lessons/lesson_24_property_decorators_dunder/pattern_04_callable_object.md): `Surge` має налаштування і викликається як функція (`__call__`).
- [Контейнер](lessons/lesson_24_property_decorators_dunder/pattern_05_container.md): `Menu` і `Cart` підтримують `len`, `in`, `[]` і `for`, як вбудовані колекції.
- [Машини, урок 24](lessons/lesson_24_property_decorators_dunder/cars_uml.md): дескриптори `PositiveNumber`, `RangedNumber`, `ValidatedChoice` і порівняння машин (`__lt__`, `__eq__`).

### Урок 25 — ітератори і генератори
- [Ітератор](lessons/lesson_25_iterators_advanced/pattern_01_iterator.md): `ShiftLog` можна обходити, не знаючи, як він зберігає записи. Ще тут `ShiftLogIterator` і `Peekable`.

### Урок 26 — тестування
- [Впровадження залежності](lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md): `notify_client` отримує шлюз ззовні, тому тест підставляє `FakeGateway` або `Mock`.

### Урок 29 — структури даних
- [Фасад](lessons/lesson_29_practicum_data_structures/pattern_01_facade.md): `Dispatcher` ховає п'ять структур за трьома простими діями.

### Бонуси
- [Контекстний менеджер](bonus/context_managers/pattern_context_manager.md): `ListTransaction` відкочує зміни при помилці, `DataLoader` гарантовано закривається.
- [Шаблонний метод в аналітиці](bonus/module2_review/pattern_template_method_analytics.md): `DatasetAnalyzer` — спільний «двигун» звітів для продажів і повернень.

### Принципи
- [SOLID](solid_principles.md): п'ять принципів на класах модуля. Тут же реальна помилка LSP: `ElectricCar` повертав кВт·год там, де всі чекали літри.

---

## Як читати UML-діаграму класу

Прямокутник — клас. У ньому три частини: **назва**, **атрибути** (що об'єкт знає), **методи** (що вміє).

```mermaid
classDiagram
    direction LR
    class Order {
        +id: int
        +bill: float
        -_status: str
        +from_line(line, order_id)$ Order
        +meal() str
        -_move(new_status) None
    }
    note for Order "+ публічне, - внутрішнє (_ на початку)<br>$ у кінці — classmethod / staticmethod"
```

Стрілки між класами — це **зв'язки**. Їх лише п'ять, і саме вони відрізняють архітектуру від купи класів:

| Стрілка | Як пишеться | Що означає | Приклад з модуля 2 |
|---|---|---|---|
| `A <\|-- B` | трикутник | **успадкування**: `B` є різновидом `A` | `Delivery <\|-- TaxiDelivery` |
| `A <\|.. B` | трикутник пунктиром | **реалізація інтерфейсу**: `B` вміє те, що обіцяє `A` | `PaymentMethod <\|.. CardPayment` |
| `A *-- B` | зафарбований ромб | **композиція**: `A` створює `B` і володіє ним; без `A` немає `B` | `Dispatcher *-- Queue` |
| `A o-- B` | порожній ромб | **агрегація**: `A` тримає `B`, але `B` живе й сам | `Customer o-- Order` |
| `A ..> B` | пунктирна стрілка | **залежність**: `A` лише користується `B` | `DeliveryService ..> Order` (викликає `from_line`) |

---

## Карта: патерн → урок → файл

| # | Патерн | Урок | Класи | Яку проблему вирішує | Файл |
|---|---|---|---|---|---|
| 1 | Фабричний метод | 20 | `Order.from_line`, `Promo.from_text` | об'єкт треба створити з «сирого» рядка | [`lessons/lesson_20_classes_namespace/pattern_01_factory_method.md`](lessons/lesson_20_classes_namespace/pattern_01_factory_method.md) |
| 2 | Сервіс + агрегат | 20 | `DeliveryService`, `Customer` | хтось має керувати багатьма об'єктами і правилами між ними | [`lessons/lesson_20_classes_namespace/pattern_02_service_aggregate.md`](lessons/lesson_20_classes_namespace/pattern_02_service_aggregate.md) |
| 3 | Шаблонний метод + поліморфізм | 21 | `Delivery` → `Pickup`, `TaxiDelivery`, `CourierDelivery` | однаковий алгоритм, різні кроки | [`lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md`](lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md) |
| 4 | Міксин | 21 | `NightMixin`, `NightTaxi` | одну добавку треба приєднати до різних класів | [`lessons/lesson_21_inheritance_polymorphism/pattern_02_mixin.md`](lessons/lesson_21_inheritance_polymorphism/pattern_02_mixin.md) |
| 5 | Композиція замість успадкування | 21 | `ComposedDelivery` | комбінацій стає забагато для підкласів | [`lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md`](lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md) |
| 6 | Скінченний автомат + інкапсуляція | 22 | `SafeOrder`, `ReturnableOrder` | статус не можна міняти як заманеться | [`lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md`](lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md) |
| 7 | Дескриптор | 24 | `Positive`, `Tariff` | однакова перевірка для багатьох полів | [`lessons/lesson_24_property_decorators_dunder/pattern_01_descriptor.md`](lessons/lesson_24_property_decorators_dunder/pattern_01_descriptor.md) |
| 8 | Об'єкт-значення | 24 | `Money` | гроші не можна плутати з числами | [`lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md`](lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md) |
| 9 | Стратегія | 24 | `CardPayment`, `CashPayment`, `StudentDiscount` | спосіб дії міняється, а код, що його викликає, — ні | [`lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md`](lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md) |
| 10 | Об'єкт-функція | 24 | `Surge` | функції потрібна пам'ять (налаштування) | [`lessons/lesson_24_property_decorators_dunder/pattern_04_callable_object.md`](lessons/lesson_24_property_decorators_dunder/pattern_04_callable_object.md) |
| 11 | Контейнер | 24 | `Menu`, `Cart` | свій клас має поводитися як `dict` чи `list` | [`lessons/lesson_24_property_decorators_dunder/pattern_05_container.md`](lessons/lesson_24_property_decorators_dunder/pattern_05_container.md) |
| 12 | Ітератор | 25 | `ShiftLog`, `ShiftLogIterator`, `Peekable` | обійти дані, не знаючи, як вони зберігаються | [`lessons/lesson_25_iterators_advanced/pattern_01_iterator.md`](lessons/lesson_25_iterators_advanced/pattern_01_iterator.md) |
| 13 | Контекстний менеджер (транзакція) | бонус | `ListTransaction`, `DataLoader` | ресурс треба гарантовано закрити або відкотити | [`bonus/context_managers/pattern_context_manager.md`](bonus/context_managers/pattern_context_manager.md) |
| 14 | Впровадження залежності + тестовий двійник | 26 | `SmsGateway`, `FakeGateway`, `Mock` | код ходить у мережу, а тест — не повинен | [`lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md`](lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md) |
| 15 | Фасад | 29 | `Dispatcher` над `Queue`, `MinHeap`, `Stack`, `Trie`, `LRUCache` | п'ять структур даних, а користувачу потрібні три дії | [`lessons/lesson_29_practicum_data_structures/pattern_01_facade.md`](lessons/lesson_29_practicum_data_structures/pattern_01_facade.md) |
| 16 | Шаблонний метод у аналітиці | огляд модуля | `DatasetAnalyzer` → `SalesAnalyzer`, `ReturnAnalyzer` | спільний «двигун» звітів, різні метрики | [`bonus/module2_review/pattern_template_method_analytics.md`](bonus/module2_review/pattern_template_method_analytics.md) |
| 17 | Титанік | 20–21 | `Passenger` → `FirstClassPassenger`…, `Lifeboat`, `RescueSystem`, `TitanicAnalyzer` | дані з таблиці стають поведінкою; евакуація за пріоритетом | [`lessons/lesson_20_classes_namespace/titanic_uml.md`](lessons/lesson_20_classes_namespace/titanic_uml.md) · [урок 21](lessons/lesson_21_inheritance_polymorphism/titanic_uml.md) |
| 18 | Машини | 22, 24 | `Car` → `GasolineCar`, `ElectricCar`, `CarFleet`, `PositiveNumber` | захист полів, порівняння, однакові перевірки | [`lessons/lesson_22_encapsulation_scope/cars_uml.md`](lessons/lesson_22_encapsulation_scope/cars_uml.md) · [урок 24](lessons/lesson_24_property_decorators_dunder/cars_uml.md) |
| 19 | SOLID | 20–29 | усі вище | як писати класи, щоб зміна не ламала інше | [`solid_principles.md`](solid_principles.md) |

---

## Підсумок: як обрати патерн

| Якщо ти бачиш у коді… | Спробуй | Файл |
|---|---|---|
| той самий розбір рядка в багатьох місцях | фабричний метод `@classmethod` | [1](lessons/lesson_20_classes_namespace/pattern_01_factory_method.md) |
| правила між об'єктами розкидані по коду | сервіс, що володіє колекціями | [2](lessons/lesson_20_classes_namespace/pattern_02_service_aggregate.md) |
| копії одного алгоритму з різними кроками | шаблонний метод | [3](lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md), [16](bonus/module2_review/pattern_template_method_analytics.md) |
| ту саму добавку в різних підкласах | міксин | [4](lessons/lesson_21_inheritance_polymorphism/pattern_02_mixin.md) |
| вибух кількості підкласів | композиція | [5](lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md) |
| `obj.status = ...` будь-де | автомат + `@property` | [6](lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md) |
| однакові `@property`-перевірки | дескриптор | [7](lessons/lesson_24_property_decorators_dunder/pattern_01_descriptor.md) |
| числа, які легко переплутати | об'єкт-значення | [8](lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md) |
| `if kind == ...: ... elif ...` | стратегія | [9](lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md) |
| функцію з налаштуваннями | об'єкт з `__call__` | [10](lessons/lesson_24_property_decorators_dunder/pattern_04_callable_object.md) |
| клас, який мав би поводитися як `dict` / `list` | протокол контейнера | [11](lessons/lesson_24_property_decorators_dunder/pattern_05_container.md) |
| обхід, що залежить від сховища | ітератор / генератор | [12](lessons/lesson_25_iterators_advanced/pattern_01_iterator.md) |
| `try/finally` для закриття ресурсу | контекстний менеджер | [13](bonus/context_managers/pattern_context_manager.md) |
| функцію, що сама створює мережевий клієнт | впровадження залежності | [14](lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md) |
| багато структур, а дій потрібно мало | фасад | [15](lessons/lesson_29_practicum_data_structures/pattern_01_facade.md) |

> Патерн — не мета, а відповідь на конкретну незручність. Якщо незручності немає, патерн лише додає класів.

