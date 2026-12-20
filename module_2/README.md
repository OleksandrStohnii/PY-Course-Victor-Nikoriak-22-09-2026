# Модуль 2 — функції, класи і ООП (уроки 19–29)

У цьому модулі ми переходимо від функцій як об'єктів до власних класів, успадкування, інкапсуляції, ітераторів, тестів і паралельності. Наскрізний приклад — служба доставки їжі: замовлення, кур'єри, способи оплати. Окремі лабораторні працюють з даними «Титаніка» і автопарком.

## 🧭 Інтерактивна карта класів

**[Відкрити карту → `classes_object_map.html`](lessons/lesson_20_classes_namespace/classes_object_map.html)**

Файл відкривається в браузері, сервер не потрібен. У карти три вкладки:

| Вкладка | Що там | Пряме посилання |
|---|---|---|
| 🧭 **Схема** (Beginner / Advanced) | Класи і об'єкти на одній схемі: `int`, `list`, `dict`, функції, методи, модуль `math`, ваші `Animal` / `Dog`, на Advanced ще `type` і `ABCMeta`. Клікніть об'єкт — можна викликати його методи і побачити, де Python їх знаходить. | [схема](lessons/lesson_20_classes_namespace/classes_object_map.html) |
| 📚 **Групування** | Усі 58 класів Python, які трапляються в модулі, за родинами: числа, послідовності, словники, ітерація, винятки, тести, паралельність… Кожен клас веде на свою сторінку. | [групування](lessons/lesson_20_classes_namespace/classes_object_map.html#groups) |
| 🏗️ **Архітектура** | П'ять кроків побудови архітектури, принципи SOLID і 13 патернів засобами Python: проблема → інструмент → приклад → пояснення. | [архітектура](lessons/lesson_20_classes_namespace/classes_object_map.html#arch) |

На **сторінці класу** (наприклад, [`list`](lessons/lesson_20_classes_namespace/classes/list.html), [`generator`](lessons/lesson_20_classes_namespace/classes/generator.html), [`ABC`](lessons/lesson_20_classes_namespace/classes/ABC.html)) є:
- пояснення і головна пастка;
- місце класу в ієрархії (`__mro__`) і протоколи `collections.abc`, які він підтримує;
- методи з прикладами і справжнім виводом Python;
- під кожним прикладом — блок «Що сталося і чому».

Усі сторінки одним списком — [`classes/index.html`](lessons/lesson_20_classes_namespace/classes/index.html).

## 📐 Класи модуля як патерни

Кожен файл нижче має HTML-версію з тією самою назвою (`.html`) поруч: вона відкривається в будь-якому браузері, діаграми вже намальовані — [зміст у браузері](class_diagrams_patterns.html).

- [**Зміст: UML і патерни**](class_diagrams_patterns.md) — як читати UML-діаграму і опис кожного з 21 файлу патернів (вони лежать поруч з ноутбуками уроків).
- [**SOLID**](solid_principles.md) — п'ять принципів на класах модуля.
- [**Ментальна модель класів**](lessons/lesson_20_classes_namespace/classes_mental_model.md) — що відбувається при `Order(...)`, як шукаються атрибути; розділ 18 — розширена карта вбудованих класів у Mermaid.

## Уроки

| Урок | Тема | Ноутбуки |
|---|---|---|
| 19 | Функції як об'єкти, функціональний дизайн | [`lesson_19_functions_first_class`](lessons/lesson_19_functions_first_class/) |
| 20 | Класи і простір імен | [`lesson_20_classes_namespace`](lessons/lesson_20_classes_namespace/) |
| 21 | Успадкування і поліморфізм | [`lesson_21_inheritance_polymorphism`](lessons/lesson_21_inheritance_polymorphism/) |
| 22 | Інкапсуляція і область видимості | [`lesson_22_encapsulation_scope`](lessons/lesson_22_encapsulation_scope/) |
| 23 | Практикум: рекурсія | [`lesson_23_practicum_recursion`](lessons/lesson_23_practicum_recursion/) |
| 24 | `property`, декоратори, дандер-методи | [`lesson_24_property_decorators_dunder`](lessons/lesson_24_property_decorators_dunder/) |
| 25 | Ітератори і генератори | [`lesson_25_iterators_advanced`](lessons/lesson_25_iterators_advanced/) |
| 26 | Тестування з pytest | [`lesson_26_pytest_testing`](lessons/lesson_26_pytest_testing/) |
| 27 | Практикум: динамічне програмування і жадібні алгоритми | [`lesson_27_practicum_dp_greedy`](lessons/lesson_27_practicum_dp_greedy/) |
| 28 | Вступ до паралельності | [`lesson_28_concurrency_intro`](lessons/lesson_28_concurrency_intro/) |
| 29 | Практикум: структури даних | [`lesson_29_practicum_data_structures`](lessons/lesson_29_practicum_data_structures/) |

**Бонуси:** [контекстні менеджери](bonus/context_managers/) · [патерни: чиста архітектура, UML 2 і GoF](bonus/design_patterns/design_patterns.md) · [огляд модуля 2](bonus/module2_review/)

У кожній папці уроку: `note_…ipynb` — конспект з розв'язками, `note_…_student.ipynb` — версія для самостійної роботи, `lab_…ipynb` — лабораторна.
