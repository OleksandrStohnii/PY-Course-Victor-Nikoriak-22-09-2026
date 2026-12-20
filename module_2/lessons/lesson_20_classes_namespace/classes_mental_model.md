# 🧠 Ментальна модель класів Python

> Довідник-схема класів для всього курсу (уроки 19–29). Основний урок — 20.
> Власні класи модуля як архітектурні патерни — окремий файл на кожен патерн у папці свого уроку (зміст: [`class_diagrams_patterns.md`](../../class_diagrams_patterns.md)), SOLID — [`solid_principles.md`](../../solid_principles.md).
> Читайте паралельно з `note_lesson_20_classes.ipynb`.
> Інтерактивна карта класів і методів: відкрийте `classes_object_map.html` у браузері.

---

## Як читати: два рівні

Цей довідник — ментальна модель класів **для всього курсу**, а не лише для уроку 20. Кожен розділ позначено рівнем:

| Рівень | Що в ньому | Розділи | Уроки |
|---|---|---|---|
| 🟢 **Beginner** | об'єкт → клас → метод; проєктування класу; `self`; простір імен; створення через `__new__` / `__init__`; змінні й незмінні типи; функції як об'єкти | 0, 1, 3–8, 10, 12, 15 | 19–21 |
| 🔴 **Advanced** | клас теж об'єкт: метаклас `type` і правило виклику `X(...)`; два зв'язки (`__class__` / `__bases__`); bound methods; MRO (C3); дескриптори; межі спрощень | 2, 9, 11, 13, 16, 17 | 21–24 |
| 🔴 **Advanced: карта** | усі вбудовані класи модуля 2 з методами і прикладами: числа, колекції, функції й методи, ітератори й генератори, контекстні менеджери, винятки, `dataclass` / `NamedTuple` / `TypedDict`, тести, потоки й корутини | 18 | 19–29 |

**Порядок:** спершу пройдіть усі 🟢. До 🔴 повертайтеся, коли 🟢 уже не викликає питань. У [інтерактивній карті](classes_object_map.html) той самий перемикач: 🟢 Beginner / 🔴 Advanced.

---

## 0. 🟢 Спершу проєктуємо: від ідеї до екземпляра

Клас починається **не з коду**. Спершу відповідаємо на п'ять запитань — це **картка класу**:

```
  ┌──────────────────────────────────────────────────────────────────┐
  │  КАРТКА КЛАСУ                                                    │
  │                                                                  │
  │  1. Що це за річ?        іменник        →  class Order:          │
  │  2. Що вона знає?        дані / стан    →  self.bill = bill      │
  │  3. Що вона вміє?        дієслова       →  def total(self): ...  │
  │  4. Які правила тримає?  «завжди так»   →  перевірка в __init__  │
  │  5. Чого НЕ робить?      межа           →  це робить інший клас  │
  └──────────────────────────────────────────────────────────────────┘
```

Повний шлях — від предмета в житті до виклику методу:

```mermaid
flowchart LR
    R["1. Предмет<br>замовлення за столиком:<br>540 грн, 2 гостей"] --> D["2. Картка класу<br>знає · вміє · правила ·<br>чого не робить"]
    D --> C["3. Клас = креслення<br>class Order:<br>#95;#95;init#95;#95;, total, per_guest"]
    C -- "Order(1, ..., 540.0, ..., 2)" --> E["4. Екземпляр<br>order: bill = 540.0, guests = 2"]
    E -- "order.total()" --> M["5. Метод працює з даними<br>саме цього екземпляра: 590.0"]

    subgraph design["ПРОЄКТУВАННЯ: коду ще немає"]
        R
        D
    end
    subgraph code["КОД: пишемо й запускаємо"]
        C
        E
        M
    end
```

**Картка для замовлення кафе:**

| Запитання | Відповідь | Що з'явиться в коді |
|---|---|---|
| Що це за річ? | замовлення; кожне окреме | `class Order:`; кожне замовлення — `Order(...)` |
| Що воно знає? | номер, час, чек, чайові, гостей | `self.id`, `self.time`, `self.bill`, `self.tip`, `self.guests` |
| Що воно вміє? | сума з чайовими, сума на гостя, показати себе | `total()`, `per_guest()`, `__repr__()` |
| Які правила тримає? | чек > 0, гостей ≥ 1 | `raise ValueError` в `__init__` |
| Чого НЕ робить? | не видає собі номер, не знає про доставку і `print` | номер видає `DeliveryService` |

**Вбудовані класи теж хтось так спроєктував** — тому вони поводяться по-різному:

| Клас | Знає | Вміє | Правило |
|---|---|---|---|
| `str` | символи | `upper()`, `split()`, `replace()` | незмінний → методи повертають **новий** рядок |
| `list` | елементи по порядку | `append()`, `sort()`, `pop()` | змінний → методи міняють **той самий** список |
| `tuple` | елементи по порядку | `count()`, `index()` | незмінний → `append` і `sort` **немає взагалі** |

**Три типові помилки проєктування:**

1. Почати з коду — методи з'являються «бо треба», клас стає смітником функцій.
2. Клас без жодного «вміє» — можливо, досить `NamedTuple` або `dict`.
3. Клас, що робить усе (читає файл, рахує, друкує) — у п'ятому запитанні має бути відповідь.

---

## 1. 🟢 Все є об'єктом — ієрархія типів

```
                    ┌──────────┐
                    │  object  │  ← прабатько ВСЬОГО в Python
                    └────┬─────┘
          ┌──────────────┼──────────────┐──────────┐
          ▼              ▼              ▼          ▼
       ┌─────┐        ┌─────┐       ┌──────┐   ┌──────┐
       │ int │        │ str │       │ list │   │ dict │  ...інші вбудовані класи
       └──┬──┘        └──┬──┘       └──┬───┘   └──────┘
          ▼              ▼             ▼
         5, 42         'hi'       [1, 2, 3]       ← екземпляри (конкретні об'єкти)
```

**Висновок:** Ваш власний клас `class Dog(Animal):` теж автоматично потрапляє в це дерево.

---

## 2. 🔴 Мета-рівень: type створює класи

```
                  ┌──────┐
                  │ type │ ← метаклас; стрілка на себе (type є екземпляром type)
                  └───┬──┘
        ┌─────────────┼────────────┐
        ▼             ▼            ▼
     ┌─────┐       ┌─────┐     ┌──────┐
     │ int │       │ str │     │  Dog │  ← усі класи є об'єктами класу `type`
     └──┬──┘       └──┬──┘     └──┬───┘
        ▼             ▼           ▼
       5, 42        'hi'        dog1      ← екземпляри класів
```

```python
type(5)     # → int    (5 є екземпляром int)
type(int)   # → type   (int є екземпляром type)
type(type)  # → type   (type є екземпляром самого себе)
```

---

## 3. 🟢 Клас як фабрика об'єктів

```
  ┌─────────────────────────────────┐
  │          class Dog:             │  ← КЛАС = "форма для печива" / фабрика
  │   species = 'Canis'             │    (зберігається в пам'яті як об'єкт)
  │   def __init__(self, name): ... │
  │   def speak(self): ...          │
  └────────────────┬────────────────┘
                   │  dog1 = Dog('Рекс')
        ┌──────────┼──────────┐
        ▼          ▼          ▼
   ┌─────────┐ ┌─────────┐ ┌─────────┐
   │  dog1   │ │  dog2   │ │  dog3   │  ← ЕКЗЕМПЛЯРИ (конкретні об'єкти)
   │name=Рекс│ │name=Лайка│ │name=Шарик│
   └─────────┘ └─────────┘ └─────────┘
```

---

## 4. 🟢 Ярлики vs Коробки — модель пам'яті

### Стара (неправильна) модель:
```
a ┌───────┐    b ┌───────┐
  │  [1,2]│      │  [1,2]│   ← неправильно: два окремих списки
  └───────┘      └───────┘
```

### Правильна модель Python:
```
      ┌─────────────────┐
      │  [1, 2, 3]      │  ← один об'єкт-список у пам'яті
      └────────┬────────┘
               │  (одна адреса пам'яті)
         ┌─────┴─────┐
         │           │
         a           b       ← два ярлики на один об'єкт
```

```python
a = [1, 2, 3]
b = a
b.append(4)
print(a)           # [1, 2, 3, 4] — змінився!
print(id(a) == id(b))  # True — один об'єкт
```

**Копія потрібна явно:** `b = a.copy()` або `b = list(a)`

---

## 5. 🟢 Простір імен: клас vs екземпляр

```
  ┌─────────────────────────┐
  │     Dog.__dict__        │  ← простір імен КЛАСУ
  │  species = 'Canis'      │     (спільний для всіх)
  │  speak = <function>     │
  └────────────┬────────────┘
               │  Python шукає тут, якщо не знайшов в екземплярі
       ┌───────┴───────┐
       ▼               ▼
  ┌─────────────┐  ┌──────────────┐
  │ dog1.__dict__│  │ dog2.__dict__ │  ← простір імен ЕКЗЕМПЛЯРІВ
  │ name = 'Рекс'│  │ name = 'Лайка'│    (особистий кожного)
  └─────────────┘  └──────────────┘
```

**Порядок пошуку атрибута `dog1.x`:**
```
1. dog1.__dict__  →  знайдено? Стоп.
2. Dog.__dict__   →  знайдено? Стоп.
3. Батьківські класи (MRO)
4. AttributeError
```

> 🔴 Це спрощений порядок. Як `@property` змінює його — розділ 17.

---

## 6. 🟢 self — посилання на екземпляр

```python
dog1.speak()
# Python перетворює на:
Dog.speak(dog1)   # dog1 передається як self
```

```
  dog1.speak()
       │
       ▼
  Dog.speak(self=dog1)
                 │
                 └──► self.name  →  dog1.name  →  'Рекс'
```

---

## 7. 🟢 LEGB та класи

```
┌──────────────────────────────────────┐
│  G — Global: X = 'глобальна'         │
│                                      │
│  ┌────────────────────────────────┐  │
│  │  class MyClass:                │  │  ← НЕ є Enclosing (E)!
│  │      X = 'класова'             │  │    Методи не "бачать" X напряму
│  │                                │  │
│  │      def show(self):           │  │
│  │      ┌─────────────────────┐   │  │
│  │      │ L — Local:          │   │  │
│  │      │   X = 'локальна'    │   │  │
│  │      │   print(X)          │──►│──┘ знаходить 'локальна'
│  │      │   print(self.X)     │──►│    знаходить 'класова' через self
│  │      └─────────────────────┘   │
│  └────────────────────────────────┘
└──────────────────────────────────────┘
```

**Правило:**
- `print(X)` без `self` → шукає L → E → **G** (клас пропускається!)
- `print(self.X)` → шукає в екземплярі → потім у класі ✅

---

## 8. 🟢 isinstance vs type vs issubclass

```
  class Animal: pass
  class Bird(Animal): pass

  duck = Bird()

  ┌──────────────────────────────────────────────────────┐
  │ type(duck) is Bird     → True   (точний клас)        │
  │ type(duck) is Animal   → False  (не враховує ієрархію)│
  ├──────────────────────────────────────────────────────┤
  │ isinstance(duck, Bird)   → True  (прямий клас)       │
  │ isinstance(duck, Animal) → True  (батьківський клас) │  ← використовуйте це
  ├──────────────────────────────────────────────────────┤
  │ issubclass(Bird, Animal) → True  (між класами)       │
  │ issubclass(Bird, Fish)   → False                     │
  └──────────────────────────────────────────────────────┘
```

---

## 9. 🔴 Повна картина: від `type` до екземпляра

```
   type  ──────creates──────►  int  ──────creates──────►  5
   type  ──────creates──────►  str  ──────creates──────►  'hello'
   type  ──────creates──────►  Dog  ──────creates──────►  dog1
   type  ──────creates──────►  type  (сам себе!)

   Все ──is-instance-of──►  object
```

---

## 10. 🟢 Шпаргалка: дандер-методи початківця

| Метод | Коли викликається | Приклад |
|-------|-------------------|---------|
| `__init__(self, ...)` | `MyClass(args)` | Ініціалізація об'єкта |
| `__str__(self)` | `print(obj)`, `str(obj)` | Людиночитабельний вивід |
| `__repr__(self)` | `repr(obj)`, консоль | Технічний вивід для дебагу |
| `__len__(self)` | `len(obj)` | Довжина об'єкта |
| `__eq__(self, other)` | `obj1 == obj2` | Порівняння на рівність |
| `__add__(self, other)` | `obj1 + obj2` | Оператор `+` |

---

## 11. 🔴 Два різні зв'язки: «є екземпляром» і «успадковується від»

У Python між об'єктами є **два різні види стрілок**, і їх не можна плутати:

| Зв'язок | Як перевірити | Приклад |
|---|---|---|
| **є екземпляром** (instance of) | `x.__class__`, `type(x)`, `isinstance(x, X)` | `540.__class__ is int` |
| **успадковується від** (inherits from) | `X.__bases__`, `X.__mro__`, `issubclass(A, B)` | `int.__bases__ == (object,)` |

На схемі: **суцільна стрілка** = `__class__`, **пунктирна стрілка** = `__bases__`.

```mermaid
flowchart LR
    subgraph Instances["Екземпляри (значення)"]
        n1["540"]
        n2["'Поділ'"]
        n3["[540, 320]"]
        n4["(1, 2)"]
        n5["True"]
        rex["rex = Dog('Рекс')"]
    end

    subgraph Classes["Класи"]
        intCls["int"]
        boolCls["bool"]
        strCls["str"]
        listCls["list"]
        tupleCls["tuple"]
        AnimalCls["Animal"]
        DogCls["Dog"]
        objectCls["object"]
    end

    subgraph Meta["Метаклас"]
        typeCls["type"]
    end

    n1 -- "#95;#95;class#95;#95;" --> intCls
    n2 -- "#95;#95;class#95;#95;" --> strCls
    n3 -- "#95;#95;class#95;#95;" --> listCls
    n4 -- "#95;#95;class#95;#95;" --> tupleCls
    n5 -- "#95;#95;class#95;#95;" --> boolCls
    rex -- "#95;#95;class#95;#95;" --> DogCls

    intCls -- "#95;#95;class#95;#95;" --> typeCls
    strCls -- "#95;#95;class#95;#95;" --> typeCls
    listCls -- "#95;#95;class#95;#95;" --> typeCls
    DogCls -- "#95;#95;class#95;#95;" --> typeCls
    objectCls -- "#95;#95;class#95;#95;" --> typeCls
    typeCls -- "#95;#95;class#95;#95;" --> typeCls

    boolCls -. "#95;#95;bases#95;#95;" .-> intCls
    intCls -. "#95;#95;bases#95;#95;" .-> objectCls
    strCls -. "#95;#95;bases#95;#95;" .-> objectCls
    listCls -. "#95;#95;bases#95;#95;" .-> objectCls
    tupleCls -. "#95;#95;bases#95;#95;" .-> objectCls
    DogCls -. "#95;#95;bases#95;#95;" .-> AnimalCls
    AnimalCls -. "#95;#95;bases#95;#95;" .-> objectCls
    typeCls -. "#95;#95;bases#95;#95;" .-> objectCls
```

> Щоб схема не була перевантажена, стрілки `__class__ → type` показано не для всіх класів.
> Але **кожен** клас (`bool`, `tuple`, `Animal` теж) — це екземпляр `type`.

**Парадокс, який треба просто запам'ятати:**

```python
type(type) is type          # True — type є екземпляром самого себе
type(object) is type        # True — object є екземпляром type
type.__bases__ == (object,) # True — а type успадковується від object
object.__bases__ == ()      # True — у object батьків немає
```

---

## 12. 🟢 UML: класи та їхні методи

Як читати:
- `object <|-- int` — `int` **успадковується** від `object`;
- `+append(x) None` — метод `append` повертає `None`, бо **змінює сам список**;
- `+upper() str` — метод повертає **новий** рядок, старий не змінюється.

```mermaid
classDiagram
    direction BT

    class object {
        +#95;#95;new#95;#95;(cls) новий екземпляр
        +#95;#95;init#95;#95;(self) None
        +#95;#95;str#95;#95;(self) str
        +#95;#95;repr#95;#95;(self) str
        +#95;#95;eq#95;#95;(self, other) bool
        +#95;#95;hash#95;#95;(self) int
        +#95;#95;class#95;#95; клас об'єкта
        +#95;#95;dict#95;#95; атрибути екземпляра
    }

    class type {
        +#95;#95;call#95;#95;(cls, args) екземпляр
        +#95;#95;new#95;#95;(mcs, name, bases, ns) клас
        +#95;#95;mro#95;#95; порядок пошуку
        +#95;#95;bases#95;#95; батьки
        +mro() list
    }

    class int {
        +#95;#95;add#95;#95;(other) int
        +#95;#95;mul#95;#95;(other) int
        +#95;#95;repr#95;#95;() str
        +bit_length() int
        +to_bytes(n, order) bytes
    }

    class bool {
        +#95;#95;repr#95;#95;() str True або False
    }

    class str {
        +#95;#95;len#95;#95;() int
        +#95;#95;getitem#95;#95;(i) str
        +#95;#95;str#95;#95;() str
        +upper() новий str
        +replace(old, new) новий str
        +split(sep) list
        +join(items) новий str
    }

    class list {
        +#95;#95;init#95;#95;(iterable) None
        +#95;#95;len#95;#95;() int
        +#95;#95;getitem#95;#95;(i) елемент
        +#95;#95;repr#95;#95;() str
        +append(x) None ЗМІНЮЄ список
        +extend(items) None ЗМІНЮЄ список
        +pop(i) елемент ЗМІНЮЄ список
        +sort() None ЗМІНЮЄ список
        +#95;#95;hash#95;#95; None, тому не хешується
    }

    class tuple {
        +#95;#95;len#95;#95;() int
        +#95;#95;getitem#95;#95;(i) елемент
        +#95;#95;repr#95;#95;() str
        +count(x) int
        +index(x) int
    }

    class Animal {
        +name: str
        +#95;#95;init#95;#95;(self, name) None
        +speak(self) str
        +describe(self) str
    }

    class Dog {
        +speak(self) str  перевизначено
        +fetch(self) str  новий метод
    }

    object <|-- int
    int <|-- bool
    object <|-- str
    object <|-- list
    object <|-- tuple
    object <|-- type
    object <|-- Animal
    Animal <|-- Dog
```

**Що видно з цієї схеми (перевірено в Python):**

| Факт | Перевірка | Наслідок |
|---|---|---|
| У `list`, `tuple`, `int` немає власного `__str__` | `'__str__' in list.__dict__` → `False` | `print([1, 2])` бере `object.__str__`, а той викликає `list.__repr__` |
| У `tuple` немає власного `__init__` | `'__init__' in tuple.__dict__` → `False` | кортеж повністю створюється в `__new__`, бо він незмінний |
| У `list` `__hash__ = None` | `list.__hash__ is None` → `True` | список не можна зробити ключем `dict` |
| У `Dog` є лише `speak` і `fetch` | `Dog.__dict__` | `__init__` і `describe` `Dog` **успадковує** від `Animal` |
| `bool` — підклас `int` | `bool.__mro__` → `(bool, int, object)` | `True + True == 2` |

**Методи за тим, що вони роблять з об'єктом:**

| Тип | Змінює сам об'єкт (повертає `None`) | Повертає новий об'єкт або значення |
|---|---|---|
| `list` | `append`, `extend`, `insert`, `pop`*, `remove`, `sort`, `reverse`, `clear` | `copy`, `count`, `index`, `+`, зріз `[a:b]` |
| `tuple` | — (незмінний) | `count`, `index`, `+`, зріз |
| `str` | — (незмінний) | `upper`, `lower`, `replace`, `strip`, `split`, `join` |
| `int` | — (незмінний) | `+`, `*`, `bit_length`, `to_bytes` |

\* `pop` змінює список **і** повертає вилучений елемент.

---

## 13. 🔴 Життєвий шлях об'єкта: від `Dog('Рекс')` до виклику методу

Що відбувається, коли ви пишете `rex = Dog('Рекс')`, а потім `rex.speak()` і `rex.describe()`:

```mermaid
sequenceDiagram
    autonumber
    participant Code as Ваш код
    participant T as type (метаклас)
    participant D as Dog
    participant A as Animal
    participant O as object
    participant R as rex (екземпляр)

    Code->>T: Dog('Рекс') = type.#95;#95;call#95;#95;(Dog, 'Рекс')
    T->>O: шукає #95;#95;new#95;#95; за MRO: Dog → Animal → object
    O-->>T: object.#95;#95;new#95;#95;(Dog) повертає порожній об'єкт
    T->>A: шукає #95;#95;init#95;#95;: у Dog немає, знайдено в Animal
    A->>R: Animal.#95;#95;init#95;#95;(rex, 'Рекс') записує self.name = 'Рекс'
    T-->>Code: повертає готовий rex

    Code->>R: rex.speak()
    R->>R: 1) rex.#95;#95;dict#95;#95; — немає speak
    R->>D: 2) Dog.#95;#95;dict#95;#95; — знайдено!
    D-->>Code: Dog.speak(rex) повертає 'Гав!'

    Code->>R: rex.describe()
    R->>D: 2) Dog.#95;#95;dict#95;#95; — немає describe
    D->>A: 3) Animal.#95;#95;dict#95;#95; — знайдено!
    A-->>Code: Animal.describe(rex) — метод успадковано
```

Код, яким можна перевірити кожен крок:

```python
class Animal:
    def __init__(self, name):
        print(f'  Animal.__init__: self.name = {name!r}')
        self.name = name

    def speak(self):
        return '...'

    def describe(self):
        return f'{self.name} каже {self.speak()}'


class Dog(Animal):
    def speak(self):            # перевизначаємо метод батька
        return 'Гав!'

    def fetch(self):            # новий метод, якого немає в Animal
        return f'{self.name} приносить палицю'


print('Створюємо rex:')
rex = Dog('Рекс')

print('rex.__dict__   =', rex.__dict__)                 # {'name': 'Рекс'}
print('Dog.__dict__   =', [k for k in Dog.__dict__ if not k.startswith('__')])  # ['speak', 'fetch']
print('Dog.__mro__    =', [c.__name__ for c in Dog.__mro__])  # ['Dog', 'Animal', 'object']
print('rex.speak()    =', rex.speak())                  # Гав!  — з Dog
print('rex.describe() =', rex.describe())               # Рекс каже Гав!  — з Animal, але speak з Dog
print('str(rex)       =', str(rex)[:25], '...')         # <__main__.Dog object ... — з object
```

**Той самий механізм працює і для вбудованих типів:**

```mermaid
flowchart LR
    call1["nums.append(4)"] --> s1{"list.#95;#95;dict#95;#95;?"}
    s1 -- "так" --> r1["list.append: змінює nums, повертає None"]

    call2["str(nums)"] --> s2{"list.#95;#95;dict#95;#95; має #95;#95;str#95;#95;?"}
    s2 -- "ні" --> s3{"object.#95;#95;dict#95;#95;?"}
    s3 -- "так" --> r2["object.#95;#95;str#95;#95; викликає list.#95;#95;repr#95;#95;"]

    call3["t.append(4) для tuple"] --> s4{"tuple.#95;#95;dict#95;#95;?"}
    s4 -- "ні" --> s5{"object.#95;#95;dict#95;#95;?"}
    s5 -- "ні" --> r3["AttributeError: кортеж незмінний"]
```

---

## 14. Інтерактивна карта

Файл `classes_object_map.html` (відкривається в будь-якому браузері, інтернет не потрібен):

- **Перемикач рівня** 🟢 Beginner / 🔴 Advanced — на Beginner приховано метаклас, bound methods і деталі пошуку; на Advanced видно все плюс блок «Межі моделі»;

- **Дерево класів** — клікніть клас, щоб побачити його **власні** та **успадковані** методи і що кожен робить з об'єктом;
- **Як створюються** — покроково: об'єкт класу (`Dog('Рекс')` → `__new__` → `__init__`), функції (`def`, `lambda`, замикання) і методи (метод у класі, bound method, `@classmethod` / `@staticmethod`);
- **Пошук методу** — оберіть об'єкт і метод, і карта покаже шлях пошуку за MRO та де саме метод знайдено.
- **Функції та bound methods** — об'єкти `apply_discount`, `next_id` (замикання) і `bark = rex.speak`;
- **Клас теж об'єкт** — для кожного класу два ланцюжки пошуку: для екземплярів і для самого класу (через `type`).

---

## 15. 🟢 Функції — теж об'єкти

Функція (урок 19) — такий самий об'єкт, як `540` чи `[1, 2]`. Її створює оператор `def`, а її клас — `function`:

```python
def apply_discount(bill, percent=10):
    """Знижка на чек."""
    return round(bill * (1 - percent / 100), 2)

print(type(apply_discount))          # <class 'function'>
print(type(apply_discount).__bases__) # (<class 'object'>,)
print(apply_discount.__name__)       # apply_discount
print(apply_discount.__defaults__)   # (10,)   — значення за замовчуванням живуть в об'єкті
print(apply_discount(540.0))         # 486.0   — виклик = function.__call__
apply_discount.calls = 0             # у функції є свій __dict__!
print(apply_discount.__dict__)       # {'calls': 0}
```

**Методи — це функції, що лежать у класі.** Коли пишете `rex.speak` **без дужок**, Python бере функцію з `Dog.__dict__` і загортає її разом з `rex` в об'єкт `method` (bound method):

```python
print(type(Dog.__dict__['speak']))   # <class 'function'>  — у класі лежить звичайна функція
bark = rex.speak                     # дужок немає: метод ще НЕ викликано
print(type(bark))                    # <class 'method'>
print(bark.__self__ is rex)          # True  — до кого прив'язано (майбутній self)
print(bark.__func__ is Dog.speak)    # True  — яка функція всередині
print(bark())                        # Гав!  — те саме, що Dog.speak(rex)
print(rex.speak is rex.speak)        # False — кожне звернення створює НОВИЙ method
```

```mermaid
flowchart LR
    def["def speak(self): ...<br>у тілі class Dog"] -- "створює" --> fn["функція speak<br>лежить у Dog.#95;#95;dict#95;#95;<br>type: function"]
    rex["rex"] -- "rex.speak" --> get{"function.#95;#95;get#95;#95;(rex)"}
    fn --> get
    get --> bm["bark: bound method<br>#95;#95;func#95;#95; = Dog.speak<br>#95;#95;self#95;#95; = rex"]
    bm -- "bark()" --> call["Dog.speak(rex)<br>→ 'Гав!'"]
```

Ось звідки береться `self`: bound method пам'ятає об'єкт (`__self__`) і підставляє його першим аргументом.

| Об'єкт | `type(...)` | Звідки береться | Чи можна викликати `(...)` |
|---|---|---|---|
| `apply_discount` | `function` | `def` | ✅ у `function` є `__call__` |
| `lambda x: x` | `function` | `lambda` | ✅ |
| `len` | `builtin_function_or_method` | вбудована, написана на C | ✅ |
| `Dog.speak` | `function` | `def` у тілі класу | ✅ але `self` треба передати самому: `Dog.speak(rex)` |
| `rex.speak` | `method` | `function.__get__` при зверненні через об'єкт | ✅ `self` підставляється сам |

### 🟢 Як створюються функції і методи: шість прикладів

**1. `def` — створення функції.** Рядок `def` тіло **не виконує**, а лише створює об'єкт-функцію і вішає на нього ярлик:

```python
def apply_discount(bill, percent=10):   # тут тіло НЕ виконується
    """Знижка на чек."""
    return round(bill * (1 - percent / 100), 2)

print(type(apply_discount))   # <class 'function'>  — об'єкт уже є
print(apply_discount(540.0))  # 486.0  — тіло виконується лише при виклику
d = apply_discount            # ще один ярлик на той самий об'єкт
print(d is apply_discount)    # True
```

**2. `lambda` — функція одним виразом.** Створює такий самий `function`, тільки без імені:

```python
half = lambda bill: bill * 0.9
print(type(half), half.__name__)  # <class 'function'> <lambda>
print(half(540))                  # 486.0
```

**3. Замикання — функція, яку створює інша функція.** Кожен виклик фабрики створює **нову** функцію зі **своєю** пам'яттю:

```python
def make_counter():
    count = 0
    def next_id():          # створюється ЩОРАЗУ, коли викликають make_counter()
        nonlocal count
        count += 1
        return count
    return next_id

a = make_counter()
b = make_counter()
print(a(), a(), b())        # 1 2 1
print(a is b)               # False — дві різні функції
```

**4. Метод — функція, що лежить у класі.** Тіло класу виконується один раз, і `def` кладе функцію в `Dog.__dict__`:

```python
class Dog(Animal):
    def speak(self):            # звичайна функція…
        return 'Гав!'

print(type(Dog.__dict__['speak']))  # <class 'function'>  …що лежить у класі
rex = Dog('Рекс')
print(Dog.speak(rex))   # Гав! — через клас self передаємо самі
print(rex.speak())      # Гав! — через об'єкт self підставляється сам
```

**5. Bound method — метод, прив'язаний до об'єкта.** `rex.speak` без дужок — це метод, який уже пам'ятає `rex`:

```python
bark = rex.speak        # дужок немає — ще НЕ викликано
print(bark())           # Гав!  — self = rex
```

**6. `@classmethod` і `@staticmethod`** — інший перший аргумент:

| Вид | Перший аргумент | Приклад |
|---|---|---|
| звичайний метод | `self` — об'єкт | `order.total()` |
| `@classmethod` | `cls` — клас | `Order.from_line('7')` — альтернативний конструктор |
| `@staticmethod` | — нічого | `Order.meal_type(12)` — правило без даних об'єкта |

### 🔴 Що відбувається всередині

| Що пишемо | Що створюється | Деталі |
|---|---|---|
| `def f(x, k=10): ...` | `function` з `__code__` (рецепт), `__globals__`, `__defaults__`, `__name__`, `__dict__` | `__defaults__ = (10,)` обчислюється **один раз** при `def` — звідси пастка `def f(items=[])` |
| `lambda x: ...` | той самий `function`, `__name__ == '<lambda>'` | тіло читає змінні **в момент виклику** (пастка нижче) |
| `make_counter()` | новий `function` з тим самим `__code__`, але своїм `__closure__` | `a.__code__ is b.__code__` → `True`; `count` живе в комірці (cell) |
| `class Dog: def speak` | тіло класу → словник `ns` → `type('Dog', (Animal,), ns)` | `Dog.speak is Dog.__dict__['speak']` → `True` |
| `rex.speak` | `Dog.__dict__['speak'].__get__(rex, Dog)` → новий `method` | `__func__ is Dog.speak`, `__self__ is rex`; `rex.speak is rex.speak` → `False` |
| `@classmethod` / `@staticmethod` | обгортки-дескриптори в `__dict__` класу | `__get__` дає `method` з `__self__ = cls` / саму функцію |

```python
# Пастка пізнього зв'язування в lambda
fs = [lambda: i for i in range(3)]
print([f() for f in fs])          # [2, 2, 2] — i читається при виклику
fs = [lambda i=i: i for i in range(3)]
print([f() for f in fs])          # [0, 1, 2] — i=i фіксує значення при створенні

# Без nonlocal замикання ламається
def make_counter():
    count = 0
    def next_id():
        count += 1                # UnboundLocalError: count стала локальною
        return count
    return next_id

# Bound method вручну — саме це робить rex.speak
f = Dog.__dict__['speak']
bark = f.__get__(rex, Dog)
print(bark.__self__ is rex, bark.__func__ is f)   # True True

# classmethod прив'язується до класу навіть через об'єкт
print(type(Order.__dict__['from_line']))   # <class 'classmethod'>
print(Order.from_line.__self__)            # <class 'Order'>
print(type(Order.meal_type))               # <class 'function'>
```

У карті ці шість прикладів покроково є на вкладці **«2. Як створюються»**: група «Функції» та група «Методи», для кожного рівня окремі кроки.

---

## 16. 🔴 Методи `type` — це методи КЛАСУ, а не екземплярів

Чому `list((540, 320))` працює, а `nums()` дає помилку? Чому `list.mro()` працює, а `nums.mro()` — ні?

```python
nums = [540, 320]

print(list((540, 320)))     # [540, 320]
print(list.mro())           # [<class 'list'>, <class 'object'>]
print(list.__name__)        # list

nums()          # TypeError: 'list' object is not callable
nums.mro()      # AttributeError: 'list' object has no attribute 'mro'
nums.__name__   # AttributeError: 'list' object has no attribute '__name__'
```

### Головне: `list` НЕ успадковує від `type`

```python
print(list.__mro__)            # (<class 'list'>, <class 'object'>)   ← type тут НЕМАЄ
print(issubclass(list, type))  # False
print(type(list))              # <class 'type'>                       ← list — ЕКЗЕМПЛЯР type
print(isinstance(list, type))  # True
```

`list` отримує `__call__`, `mro` і `__name__` не через успадкування (пунктир `__bases__`), а тому, що **сам `list` — об'єкт класу `type`** (суцільна стрілка `__class__`). Для об'єкта Python шукає методи в **його класі**. А клас об'єкта `list` — це `type`.

Те саме правило, що й для `nums`, просто на поверх вище:

| Об'єкт | Його клас `type(об'єкт)` | Де шукаються методи об'єкта |
|---|---|---|
| `nums` | `list` | `list.__mro__` = `list → object` → є `append`, `sort`... |
| `list` | `type` | `type.__mro__` = `type → object` → є `__call__`, `mro`, `__name__`... |

### Два ланцюжки пошуку

```mermaid
flowchart TB
    subgraph L1["nums.append(4) / nums(...)"]
        direction LR
        n["nums"] -- "type(nums)" --> l1["list<br>append, sort, pop ✔<br>#95;#95;call#95;#95; ✘"] -- "#95;#95;bases#95;#95;" --> o1["object<br>#95;#95;call#95;#95; ✘"]
        o1 --> e1["nums(...) → TypeError:<br>'list' object is not callable"]
    end

    subgraph L2["list(...) / list.mro()"]
        direction LR
        cl["list"] -- "type(list)" --> t2["type<br>#95;#95;call#95;#95; ✔, mro ✔, #95;#95;name#95;#95; ✔"] -- "#95;#95;bases#95;#95;" --> o2["object"]
        t2 --> r2["type.#95;#95;call#95;#95;(list, (540, 320))<br>→ #95;#95;new#95;#95; → #95;#95;init#95;#95; → [540, 320]"]
    end
```

### Що саме відбувається при `list((540, 320))`

```python
# що ви пишете:
nums2 = list((540, 320))

# що робить Python — шукає __call__ у type(list), а не в list:
nums2 = type(list).__call__(list, (540, 320))   # type(list) is type
#   всередині type.__call__:
#     obj = list.__new__(list, (540, 320))      # порожній []
#     list.__init__(obj, (540, 320))            # заповнює → [540, 320]
#     return obj
```

### 📌 Правило виклику: Python питає не `X`, а клас `X`

Коли ви пишете `X(...)`, Python звертається не до самого `X`, а до **його класу**: «Ти вмієш викликати такі об'єкти?» Тобто він шукає `__call__` у `type(X)`.

**Три кроки, які Python робить для `X(...)`:**

1. Взяти клас об'єкта: `type(X)`.
2. Шукати `__call__` по ланцюжку `type(X).__mro__`. У `X.__dict__` він **не** дивиться.
3. Знайшов → виконати `type(X).__call__(X, ...)`. Не знайшов → `TypeError: '<клас>' object is not callable`.

Порівняймо клас `str` і рядок `city`:

```python
city = "Поділ"

str("Київ")   # ✅ 'Київ'
city()        # ❌ TypeError: 'str' object is not callable
```

| | `str` | `city` |
|---|---|---|
| Що це? | клас | рядок — екземпляр `str` |
| `type(...)` | `type` | `str` |
| Де Python шукає `__call__`? | `type → object` | `str → object` |
| Чи є там `__call__`? | ✅ так, `type.__call__` | ❌ ні |
| Можна викликати `(...)`? | ✅ `str("Київ")` | ❌ `city()` → `TypeError` |
| `callable(...)` | `True` | `False` |

Не важливо, що таке `X`: клас, функція чи звичайний об'єкт. Важливо, чи вміє викликати **його клас**:

| `X` | `type(X)` | `__call__` у `type(X)`? | `X(...)` |
|---|---|---|---|
| `str`, `list`, `Dog` | `type` | ✅ `type.__call__` | ✅ створює екземпляр |
| `apply_discount` | `function` | ✅ `function.__call__` | ✅ виконує тіло функції |
| `rex.speak` | `method` | ✅ `method.__call__` | ✅ викликає `Dog.speak(rex)` |
| `city`, `nums`, `540` | `str`, `list`, `int` | ❌ | ❌ `TypeError` |
| `rex` | `Dog` | ❌ поки в `Dog` немає `def __call__` | ❌ `TypeError` |

**Перевірити без виклику** можна функцією `callable()`:

```python
print(callable(str))       # True  — у type є __call__
print(callable("Поділ"))   # False — у str немає __call__
print(callable(len))       # True
print(callable(rex))       # False — поки в Dog немає __call__
```

`callable(X)` відповідає лише на питання «чи має клас `X` метод `__call__`». Сам виклик усе одно може впасти, наприклад через неправильні аргументи.

**Перевір себе.**

```python
class River:
    pass

river = River()
river()        # спрацює?
```

1. Так, адже `River` — клас.
2. Ні, бо в `River` (і в `object`) немає `__call__`.
3. Так, адже `type(River)` — це `type`.

<details>
<summary>Відповідь</summary>

**2.** Викликаємо `river`, тож Python дивиться в `type(river)` = `River` → `object`. `__call__` там немає, тому буде `TypeError: 'River' object is not callable`.

Варіанти 1 і 3 описують виклик **класу** `River()`: його клас — `type`, і в нього `__call__` є. Тому `River()` працює, а `river()` — ні. `callable(River)` → `True`, `callable(river)` → `False`.

</details>

### Перевірка: додамо `__call__` у свій клас

```python
class Dog(Animal):
    def __call__(self):              # тепер ЕКЗЕМПЛЯРИ Dog можна викликати
        return f'{self.name}: Гав!'

rex = Dog('Рекс')
print(rex())                # Рекс: Гав!   — працює Dog.__call__, бо type(rex) is Dog
print(Dog('Бобік').name)    # Бобік        — Dog(...) і далі йде через type.__call__
```

`Dog.__call__` впливає на `rex()`, але **не** на `Dog(...)`. Створення об'єкта керується класом класу, тобто `type`.

Ще одна деталь: для `(...)` Python бере `__call__` **з класу**, а в `__dict__` самого об'єкта не дивиться:

```python
cat = Animal('Мурка')
cat.__call__ = lambda: 'мяу'   # кладемо в cat.__dict__
cat.__call__()                 # 'мяу' — звичайний пошук атрибута знаходить
cat()                          # TypeError: 'Animal' object is not callable
```

### Підсумок у трьох рядках

```text
nums.append(4)   →  шукаємо в type(nums) = list  → list → object
list(...)        →  шукаємо в type(list) = type  → type → object     (не успадкування, а «є екземпляром»)
rex()            →  шукаємо в type(rex)  = Dog   → Dog → Animal → object
```

В інтерактивній карті клікніть будь-який клас: блок «Клас теж об'єкт» показує обидва ланцюжки для нього.

---

## 17. 🔴 Точніша картина: де спрощують схеми вище

Схеми 🟢 навмисно спрощені. Ось що відбувається насправді (усе перевірено в Python):

| Спрощення | Як насправді | Перевірка |
|---|---|---|
| «Атрибут шукається: `obj.__dict__` → клас → MRO» | спершу **дескриптори даних** у класі (`@property`), потім `obj.__dict__`, потім решта атрибутів класу | `property` перемагає запис у `obj.__dict__` (див. нижче) |
| «`Клас(...)` = `__new__`, потім `__init__`» | `__init__` викликається, **лише** якщо `__new__` повернув екземпляр цього класу | `__new__` повертає `42` → `__init__` пропущено |
| «`copy()` створює новий список» | копія **поверхнева**: новий лише зовнішній список, вкладені об'єкти спільні | `c[0] is nums[0]` → `True` |
| «Кортеж незмінний — отже хешується» | хешується, лише якщо **всі елементи** хешовані | `hash(([1, 2], 540))` → `TypeError` |
| «`object.__eq__` порівнює `is`» | для різних об'єктів повертає `NotImplemented`; тоді `==` пробує `other.__eq__` і в підсумку дає `False` | `object.__eq__(x, y)` → `NotImplemented` |
| «MRO — це ланцюжок батьків» | для множинного успадкування Python будує MRO **алгоритмом C3** | `class S(Q, R)`, де `Q` і `R` успадковують `P` → `S, Q, R, P, object` |

```python
# 1. Дескриптор даних (property) сильніший за __dict__ екземпляра
class B:
    @property
    def name(self):
        return 'з property'

b = B()
b.__dict__['name'] = 'з __dict__'
print(b.name)          # з property

# 2. __init__ не викликається, якщо __new__ повернув «чужий» об'єкт
class C:
    def __new__(cls):
        return 42
    def __init__(self):
        print('INIT')  # не надрукується

print(C())             # 42

# 3. Поверхнева копія
nums = [[1, 2], 540]
c = nums.copy()
c[0].append(3)
print(nums)                       # [[1, 2, 3], 540] — вкладений список спільний
print(c is nums, c[0] is nums[0]) # False True

# 4. Хеш кортежу
print(hash((540, 320)) is not None)  # True
# hash(([1, 2], 540))                # TypeError: unhashable type: 'list'

# 5. object.__eq__ і NotImplemented
class A:
    pass

x, y = A(), A()
print(object.__eq__(x, y), x == y)   # NotImplemented False

# 6. C3: множинне успадкування (урок 21)
class P: pass
class Q(P): pass
class R(P): pass
class S(Q, R): pass

print([k.__name__ for k in S.__mro__])  # ['S', 'Q', 'R', 'P', 'object']
```

**Чому тоді схеми 🟢 не «неправильні»?** Для класів без `property`, без множинного успадкування й без незвичного `__new__` вони дають той самий результат, що й Python. Точна картина потрібна, коли з'являються ці інструменти: уроки 21 (множинне успадкування, `super`) і 24 (`@property`, дескриптори, dunder-методи).

---

## 18. 🔴 Розширена карта: усі класи Python, які ми використовуємо в модулі 2

Розділи 1–17 показали **механізм**: об'єкт, клас, `type`, методи, MRO. Тут — **карта конкретних класів**, з якими студент працює в уроках 19–29: числа, колекції, функції, ітератори й генератори, контекстні менеджери, винятки, класи для опису даних, тести і паралельність. Для кожного класу — головні методи і простий приклад зі справжнім виводом (Python 3.12).

Власні класи модуля (`Order`, `Delivery`, `Passenger`, `Car`, `Dispatcher`…) як архітектурні патерни — у файлах `pattern_*.md` у папках уроків, зміст і пояснення UML — [`class_diagrams_patterns.md`](../../class_diagrams_patterns.md), SOLID — [`solid_principles.md`](../../solid_principles.md).

Як читати діаграми цього розділу:
- `<<protocol>>` / `<<abc>>` — не конкретний клас, а **обіцянка**: «вміє ці методи». У Python вона живе в `collections.abc`;
- `<|..` — клас **виконує** обіцянку (перевірка: `issubclass(list, Sequence)` → `True`);
- `<|--` — справжнє успадкування (є в `__mro__`).

### 18.0 Огляд: дев'ять родин класів

```mermaid
classDiagram
    direction TB
    class object
    class Numbers["Числа"] {
        int, bool, float, Decimal
    }
    class Collections["Колекції"] {
        str, list, tuple, range
        dict, set, frozenset
        Counter, defaultdict, deque
    }
    class Callables["Усе, що викликається"] {
        function, method, partial
        property, classmethod, staticmethod
    }
    class Iteration["Ітерація"] {
        Iterable, Iterator, Generator
        map, zip, enumerate, itertools
    }
    class Context["Контекстні менеджери"] {
        файл, contextmanager, Lock
    }
    class Errors["Винятки"] {
        BaseException → Exception → ...
    }
    class DataClasses["Опис даних"] {
        dataclass, NamedTuple, TypedDict
    }
    class Testing["Тести"] {
        TestCase, Mock
    }
    class Concurrency["Паралельність"] {
        Thread, Lock, Future, coroutine, Task
    }
    object <|-- Numbers
    object <|-- Collections
    object <|-- Callables
    object <|-- Iteration
    object <|-- Context
    object <|-- Errors
    object <|-- DataClasses
    object <|-- Testing
    object <|-- Concurrency
```

| Родина | Урок | Головне питання |
|---|---|---|
| Числа | 19–20 | чому `0.1 + 0.2 != 0.3` і що з цим робити |
| Колекції | 19–20, 25, 29 | що змінюється на місці, а що повертає нове |
| Усе, що викликається | 19, 20, 24 | чим функція відрізняється від методу і від `partial` |
| Ітерація | 25 | чому `map` можна пройти лише раз, а `list` — скільки завгодно |
| Контекстні менеджери | бонус, 28 | хто гарантує закриття ресурсу |
| Винятки | 20–26 | який виняток ловити і чому не `Exception` |
| Опис даних | 19, 24, 27 | коли `dataclass`, коли `NamedTuple`, коли `TypedDict` |
| Тести | 26 | як перевірити код, що ходить у мережу |
| Паралельність | 28 | потік, пул, корутина — хто що робить |

---

### 18.1 Числа: `int`, `bool`, `float`, `Decimal`

```mermaid
classDiagram
    direction BT
    class object
    class int {
        +bit_length() int
        +to_bytes(n, order) bytes
        +#95;#95;add#95;#95;(other) int
        +#95;#95;floordiv#95;#95;(other) int
        +#95;#95;mod#95;#95;(other) int
    }
    class bool {
        True == 1, False == 0
    }
    class float {
        +is_integer() bool
        +as_integer_ratio() tuple
        +#95;#95;round#95;#95;(n) float
    }
    class Decimal {
        <<decimal>>
        точна десяткова арифметика
        +quantize(exp) Decimal
    }
    object <|-- int
    int <|-- bool
    object <|-- float
    object <|-- Decimal
```

| Що | Приклад | Результат | Пояснення |
|---|---|---|---|
| `bool` — підклас `int` | `type(True).__mro__` | `(bool, int, object)` | тому `True + True == 2` |
| похибка `float` | `0.1 + 0.2` | `0.30000000000000004` | двійковий дріб не вміє точно записати `0.1` |
| точні гроші | `Decimal("0.1") + Decimal("0.2")` | `0.3` | `Decimal` рахує в десятковій системі; створюй **з рядка** |
| кількість бітів | `(7).bit_length()` | `3` | `7 = 0b111` |
| ціле чи ні | `3.7.is_integer()` | `False` | |
| дріб | `(2.5).as_integer_ratio()` | `(5, 2)` | |
| банківське округлення | `round(2.5), round(3.5)` | `2 4` | `.5` округлюється до **парного** |

**Усі числа незмінні.** `x += 1` не змінює число, а прив'язує ім'я `x` до **нового** об'єкта (розділ 4).

---

### 18.2 Послідовності: `str`, `list`, `tuple`, `range`

```mermaid
classDiagram
    direction BT
    class Sequence {
        <<abc>>
        +#95;#95;getitem#95;#95;(i)
        +#95;#95;len#95;#95;()
        +#95;#95;contains#95;#95;(x)
        +#95;#95;iter#95;#95;()
        +index(x) int
        +count(x) int
    }
    class MutableSequence {
        <<abc>>
        +#95;#95;setitem#95;#95;(i, x)
        +append(x)
        +insert(i, x)
        +pop(i)
    }
    class str {
        незмінний
        +split(sep) list
        +join(items) str
        +strip() str
        +startswith(p) bool
        +find(s) int
        +format(...) str
    }
    class tuple {
        незмінний
        +count(x) int
        +index(x) int
    }
    class range {
        незмінний, лінивий
        +start, stop, step
    }
    class list {
        змінний
        +append(x) None
        +extend(items) None
        +sort(key) None
        +copy() list
    }
    Sequence <|-- MutableSequence
    Sequence <|.. str
    Sequence <|.. tuple
    Sequence <|.. range
    MutableSequence <|.. list
```

| Клас | Приклад | Результат | Пояснення |
|---|---|---|---|
| `str` | `"a,b".split(",")`, `"-".join(["a", "b"])` | `['a', 'b'] a-b` | `split` і `join` — взаємно обернені |
| `str` | `"Поділ".startswith("По")`, `"борщ".find("щ")` | `True 3` | `find` повертає `-1`, якщо нема (на відміну від `index`) |
| `list` | `[3, 1, 2].sort()` | `None` | **змінює** список на місці і нічого не повертає |
| `list` | `sorted([3, 1, 2])` | `[1, 2, 3]` | повертає **новий** список |
| `tuple` | `(1, 2, 2).count(2)` | `2` | у кортежу лише два методи: `count`, `index` |
| `range` | `r = range(0, 10, 3)`; `list(r), len(r), 6 in r, r[1]` | `[0, 3, 6, 9] 4 True 3` | числа не зберігаються — обчислюються; `in` працює миттєво |

**`range` — послідовність, а не ітератор.** `isinstance(range(3), Sequence)` → `True`, `isinstance(range(3), Iterator)` → `False`. Тому `range` можна обійти скільки завгодно разів (див. 18.5).

---

### 18.3 Відображення і множини: `dict`, `set`, `frozenset`, `collections`

```mermaid
classDiagram
    direction BT
    class Mapping {
        <<abc>>
        +#95;#95;getitem#95;#95;(k)
        +keys() KeysView
        +items() ItemsView
        +get(k, default)
    }
    class dict {
        +setdefault(k, v)
        +pop(k)
        +update(other)
        +#95;#95;or#95;#95;(other) dict
    }
    class Counter {
        <<collections>>
        +most_common(n) list
        +#95;#95;add#95;#95;(other) Counter
    }
    class defaultdict {
        <<collections>>
        +default_factory
        +#95;#95;missing#95;#95;(k)
    }
    class OrderedDict {
        <<collections>>
        +move_to_end(k)
        +popitem(last)
    }
    class Set {
        <<abc>>
        +#95;#95;or#95;#95; об'єднання
        +#95;#95;and#95;#95; перетин
        +#95;#95;sub#95;#95; різниця
    }
    class set {
        змінна, не хешується
        +add(x)
        +discard(x)
    }
    class frozenset {
        незмінна, хешується
    }
    class deque {
        <<collections>>
        +append(x) / appendleft(x)
        +pop() / popleft()
        +rotate(n)
        +maxlen
    }
    Mapping <|.. dict
    dict <|-- Counter
    dict <|-- defaultdict
    dict <|-- OrderedDict
    Set <|.. set
    Set <|.. frozenset
```

| Клас | Приклад | Результат | Пояснення |
|---|---|---|---|
| `dict` | `d.get("Ірпінь", 0)` | `0` | без `KeyError`, якщо ключа немає |
| `dict` | `d.setdefault("Ірпінь", 120)` | `120` | повертає значення і **додає**, якщо ключа не було |
| `dict` | `d \| {"Лісовий": 70}` | новий словник | `\|` (Python 3.9+) — злиття без зміни `d` |
| `dict_keys` | `ks = d.keys(); d["Оболонь"] = 80; ks` | `dict_keys(['Поділ', 'Оболонь'])` | це **живе вікно** в словник, а не копія |
| `set` | `{1, 2} \| {2, 3}`, `{1, 2} & {2, 3}`, `{1, 2} - {2, 3}` | `{1, 2, 3} {2} {1}` | об'єднання, перетин, різниця |
| `set` / `frozenset` | `set.__hash__`, `hash(frozenset({1}))` | `None`, число | `set` змінний — не ключ словника; `frozenset` — можна |
| `Counter` | `Counter("борщ борщ чай".split()).most_common(1)` | `[('борщ', 2)]` | частоти за один рядок (урок 29) |
| `defaultdict` | `dd = defaultdict(list); dd["Оля"].append("#1")` | `{'Оля': ['#1']}` | `__missing__` створює `[]` для нового ключа |
| `defaultdict` | `dd["нема"]` | `[]` — і ключ **з'явився** | пастка: навіть читання створює ключ |
| `OrderedDict` | `od.move_to_end("a")` | порядок `['b', 'a']` | основа LRU-кешу (урок 29) |
| `deque` | `deque([1, 2, 3], maxlen=3).append(4)` | `deque([2, 3, 4])` | з обмеженням `maxlen` старі елементи випадають з іншого кінця |
| `deque` | потім `.appendleft(0)`, `.popleft()`, `.rotate(1)` | `[0, 2, 3]` → `0` → `[3, 2]` | обидва кінці за O(1) — черга (урок 29) |

**`heapq` і `bisect` — не класи, а функції над звичайним `list`.** `heapq.heappush(h, x)` тримає список як купу (мінімум на `h[0]`), `bisect.bisect(sorted_list, x)` шукає місце двійковим пошуком. У `Dispatcher` (урок 29) з них зроблено класи `MinHeap` і т. д. — див. [фасад](../lesson_29_practicum_data_structures/pattern_01_facade.md).

---

### 18.4 Усе, що можна викликати: функції, методи, `partial`, дескриптори

```mermaid
classDiagram
    direction BT
    class Callable {
        <<abc>>
        +#95;#95;call#95;#95;(*args)
    }
    class function {
        +#95;#95;name#95;#95;
        +#95;#95;defaults#95;#95;
        +#95;#95;closure#95;#95;
        +#95;#95;get#95;#95;(obj) method
    }
    class method {
        bound method
        +#95;#95;self#95;#95; об'єкт
        +#95;#95;func#95;#95; функція
    }
    class builtin_function_or_method {
        len, print, sorted
    }
    class partial {
        <<functools>>
        +func
        +args
        +keywords
    }
    class _lru_cache_wrapper {
        <<functools>>
        +cache_info()
        +cache_clear()
    }
    class property {
        <<descriptor>>
        +fget / fset
        +setter(f)
    }
    class classmethod {
        <<descriptor>>
        прив'язує cls
    }
    class staticmethod {
        <<descriptor>>
        нічого не прив'язує
    }
    class cached_property {
        <<functools descriptor>>
        рахує один раз
    }
    Callable <|.. function
    Callable <|.. method
    Callable <|.. builtin_function_or_method
    Callable <|.. partial
    Callable <|.. _lru_cache_wrapper
    function ..> method : obj.f створює
```

| Що | Приклад | Результат | Пояснення |
|---|---|---|---|
| функція і вбудована функція | `type(fare).__name__`, `type(len).__name__` | `function`, `builtin_function_or_method` | `len` написано на C |
| метод — прив'язана функція | `type(c.m)`, `type(C.m)` | `method`, `function` | через **клас** — функція, через **об'єкт** — метод |
| що всередині методу | `c.m.__self__ is c`, `c.m.__func__ is C.m` | `True True` | метод = функція + об'єкт |
| що лежить у класі | `type(C.__dict__["cm"])`, `["sm"]`, `["p"]` | `classmethod`, `staticmethod`, `property` | декоратори кладуть у клас **дескриптори** |
| `classmethod` | `C.cm()`, `c.cm()` | `'C' 'C'` | першим отримує клас — і через клас, і через об'єкт |
| `cached_property` | `c.heavy` двічі | «рахую heavy» друкується **раз** | результат кладеться в `c.__dict__` |
| `partial` | `night = partial(fare, per_km=18)`; `night(5)` | `130` | «заготовка» функції з частиною аргументів |
| `lru_cache` | `slow(2); slow(2); slow(3)`; `slow.cache_info()` | `hits=1, misses=2` | другий виклик з тим самим аргументом — з кешу |
| `functools.wraps` | `price.__name__`, `price.__wrapped__` | `price`, оригінал | декоратор зберігає ім'я і документацію |

> **Головне:** `@property`, `@classmethod`, `@staticmethod`, `@cached_property` — **дескриптори** (розділ 17, `Positive` у довіднику патернів). Тому вони поводяться по-різному через клас і через об'єкт.

---

### 18.5 Ітерація: `Iterable`, `Iterator`, генератори, `itertools`

Це головна тема уроку 25. Два протоколи:

- **ітерабельний** (`Iterable`) — по ньому можна пройти: є `__iter__`, що повертає **новий** ітератор;
- **ітератор** (`Iterator`) — «закладка»: є `__next__` і `__iter__`, що повертає **себе**. Пройти можна **один раз**.

```mermaid
classDiagram
    direction BT
    class Iterable {
        <<abc>>
        +#95;#95;iter#95;#95;() Iterator
    }
    class Iterator {
        <<abc>>
        +#95;#95;next#95;#95;() item
        +#95;#95;iter#95;#95;() self
    }
    class Generator {
        <<abc>>
        +send(value) item
        +throw(exc) item
        +close() None
    }
    class Collection {
        <<abc>>
        +#95;#95;len#95;#95;()
        +#95;#95;contains#95;#95;(x)
    }
    class list
    class range
    class dict
    class list_iterator
    class enumerate
    class zip
    class map
    class filter
    class list_reverseiterator
    class generator {
        def ... yield
        або генераторний вираз
    }
    class TextIOWrapper {
        файл: рядок за рядком
    }
    Iterable <|-- Iterator
    Iterator <|-- Generator
    Iterable <|-- Collection
    Collection <|.. list
    Collection <|.. range
    Collection <|.. dict
    Iterator <|.. list_iterator
    Iterator <|.. enumerate
    Iterator <|.. zip
    Iterator <|.. map
    Iterator <|.. filter
    Iterator <|.. list_reverseiterator
    Iterator <|.. TextIOWrapper
    Generator <|.. generator
    list ..> list_iterator : iter(list)
```

**Хто ітератор, а хто ні** (перевірено `isinstance(obj, Iterator)`):

| Об'єкт | Ітератор? | Що це значить |
|---|---|---|
| `[]`, `range(3)`, `{}.items()` | ні | можна обходити багато разів |
| `iter([])`, `enumerate(...)`, `zip(...)`, `map(...)`, `filter(...)`, `reversed(...)` | так | **одноразові** |
| `(x for x in ...)`, функція з `yield` | так | одноразові, і ще вміють `send`/`throw`/`close` |
| відкритий файл | так | другий `for` по файлу нічого не дасть без `seek(0)` |

```python
it = iter([1, 2])
print(next(it), next(it), next(it, "кінець"))   # 1 2 кінець

m = map(str, [1, 2])
print(list(m), list(m))                          # ['1', '2'] []  ← вичерпано
```

**Генератор — ітератор зі станом.** Функція з `yield` не виконується одразу: виклик повертає об'єкт `generator`, який проходить чотири стани.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> GEN_CREATED : g = counter()
    GEN_CREATED --> GEN_SUSPENDED : next(g)
    GEN_SUSPENDED --> GEN_RUNNING : next(g) / g.send(x)
    GEN_RUNNING --> GEN_SUSPENDED : yield
    GEN_RUNNING --> GEN_CLOSED : return → StopIteration
    GEN_SUSPENDED --> GEN_CLOSED : g.close() / g.throw(exc)
```

```python
def counter():
    total = 0
    while True:
        got = yield total            # yield віддає total і чекає send(...)
        if got is None:
            break
        total += got
    return f"підсумок {total}"

g = counter()
print(getgeneratorstate(g), next(g), g.send(10), g.send(5), getgeneratorstate(g))
g.send(None)                         # break → return → StopIteration
```

```text
GEN_CREATED 0 10 15 GEN_SUSPENDED
StopIteration.value = підсумок 15 GEN_CLOSED
```

| Метод генератора | Що робить | Приклад |
|---|---|---|
| `next(g)` | виконує до наступного `yield` | перший `next` — завжди «завести» генератор |
| `g.send(x)` | передає `x` у генератор: `got = yield ...` отримує `x` | `g.send(10)` → `10` |
| `g.throw(exc)` | кидає виняток **усередині** генератора на місці `yield` | `g.throw(ValueError("стоп"))` → `ValueError` назовні, `finally` спрацював |
| `g.close()` | закриває: усередині виникає `GeneratorExit`, спрацьовує `finally` | після `close()` стан `GEN_CLOSED` |
| `yield from it` | віддає всі елементи `it` по черзі | `list(chain2([1], (2, 3)))` → `[1, 2, 3]` |
| `return value` | завершує; значення — у `StopIteration.value` | `"підсумок 15"` |

**`itertools` — набір готових ітераторів** (урок 25):

| Функція | Приклад | Результат |
|---|---|---|
| `count(start, step)` + `islice` | `list(islice(count(10, 5), 3))` | `[10, 15, 20]` — нескінченний, тому обрізаємо |
| `chain(a, b)` | `list(chain([1], [2]))` | `[1, 2]` |
| `accumulate` | `list(accumulate([100, 50, 20]))` | `[100, 150, 170]` — накопичена сума |
| `pairwise` | `list(pairwise("абв"))` | `[('а', 'б'), ('б', 'в')]` |
| `groupby` | `groupby(["Поділ", "Поділ", "Оболонь", "Поділ"])` | `Поділ×2, Оболонь×1, Поділ×1` — групує лише **сусідні**; спершу сортуй |
| `takewhile` / `dropwhile` | `[1, 2, 5, 1]`, умова `x < 3` | `[1, 2]` / `[5, 1]` |
| `combinations` | `list(combinations("абв", 2))` | `[('а', 'б'), ('а', 'в'), ('б', 'в')]` |
| `zip_longest` | `zip_longest([1, 2], "а", fillvalue="-")` | `[(1, 'а'), (2, '-')]` — `zip` обрізав би до коротшого |

---

### 18.6 Контекстні менеджери: файл, `contextmanager`, `suppress`, `Lock`

```mermaid
classDiagram
    direction BT
    class AbstractContextManager {
        <<abc>>
        +#95;#95;enter#95;#95;() resource
        +#95;#95;exit#95;#95;(exc_type, exc, tb) bool
    }
    class TextIOWrapper {
        файл з open()
        +read() / readline()
        +write(s)
        +closed: bool
    }
    class StringIO {
        «файл» у пам'яті
        +getvalue() str
    }
    class _GeneratorContextManager {
        з @contextmanager
        код до yield = enter
        код після = exit
    }
    class suppress {
        ковтає вказані винятки
    }
    class redirect_stdout {
        print → в інший файл
    }
    class Lock {
        <<threading>>
        +acquire() / release()
    }
    AbstractContextManager <|.. TextIOWrapper
    AbstractContextManager <|.. StringIO
    AbstractContextManager <|.. _GeneratorContextManager
    AbstractContextManager <|.. suppress
    AbstractContextManager <|.. redirect_stdout
    AbstractContextManager <|.. Lock
```

```python
@contextmanager
def timer(name):
    print(f"старт {name}")
    try:
        yield name.upper()          # значення для `as`
    finally:
        print(f"стоп {name}")       # виконається завжди

with timer("звіт") as v:
    print("всередині", v)

with suppress(KeyError):
    {}["нема"]
print("після suppress")
```

```text
старт звіт
всередині ЗВІТ
стоп звіт
після suppress
```

| Клас | Що робить `__exit__` | Де в курсі |
|---|---|---|
| файл (`open`) | закриває файл; після `with` — `f.closed` → `True` | уроки 19–20 |
| `@contextmanager` | виконує код після `yield` (у `finally`) | бонус «Контекстні менеджери» |
| `suppress(KeyError)` | повертає `True` для `KeyError` — виняток проковтнуто | бонус |
| `redirect_stdout(buf)` | повертає `print` назад у консоль | бонус: `buf.getvalue()` → `'в буфер\n'` |
| `Lock` | відпускає замок навіть після винятку | урок 28 |

---

### 18.7 Винятки: ієрархія

```mermaid
classDiagram
    direction BT
    class BaseException {
        +args
        +#95;#95;cause#95;#95;
        +add_note(s)
    }
    class Exception
    class KeyboardInterrupt
    class GeneratorExit
    class SystemExit
    class ValueError
    class TypeError
    class LookupError
    class KeyError
    class IndexError
    class ArithmeticError
    class ZeroDivisionError
    class StopIteration {
        +value
    }
    class AttributeError
    class NotImplementedError
    class RuntimeError
    class OSError
    class ConnectionError
    class FileNotFoundError
    class EmptyError {
        урок 29
    }
    BaseException <|-- Exception
    BaseException <|-- KeyboardInterrupt
    BaseException <|-- GeneratorExit
    BaseException <|-- SystemExit
    Exception <|-- ValueError
    Exception <|-- TypeError
    Exception <|-- LookupError
    LookupError <|-- KeyError
    LookupError <|-- IndexError
    LookupError <|-- EmptyError
    Exception <|-- ArithmeticError
    ArithmeticError <|-- ZeroDivisionError
    Exception <|-- StopIteration
    Exception <|-- AttributeError
    Exception <|-- RuntimeError
    RuntimeError <|-- NotImplementedError
    Exception <|-- OSError
    OSError <|-- ConnectionError
    OSError <|-- FileNotFoundError
```

| Факт | Перевірка | Наслідок |
|---|---|---|
| `KeyError` — це `LookupError` | `KeyError.__mro__` → `KeyError, LookupError, Exception, BaseException, object` | `except LookupError` ловить і `KeyError`, і `IndexError`, і наш `EmptyError` |
| `KeyboardInterrupt`, `GeneratorExit` — **не** `Exception` | `KeyboardInterrupt.__mro__` → `KeyboardInterrupt, BaseException, object` | `except Exception` не заважає зупинити програму Ctrl+C і закрити генератор |
| ланцюжок причин | `raise ValueError("немає району") from e` | `e.__cause__` → `KeyError('x')`; у трасі видно **обидві** помилки |

**Правило:** лови найвужчий виняток, який умієш обробити. `except Exception:` — лише на межі програми (лог + відповідь користувачу).

---

### 18.8 Класи для опису даних: `NamedTuple`, `TypedDict`, `dataclass`

```mermaid
classDiagram
    direction BT
    class tuple
    class dict
    class Delivery_nt["Delivery(NamedTuple)"] {
        +district: str
        +fare: int = 60
        +_replace(**kw) Delivery
        +_asdict() dict
    }
    class Ride_td["Ride(TypedDict)"] {
        district: str
        km: float
        під час роботи — звичайний dict
    }
    class Item_dc["@dataclass Item"] {
        +price: int
        +dish: str
        +tags: list = field(default_factory=list)
        +#95;#95;init#95;#95; / #95;#95;repr#95;#95; / #95;#95;eq#95;#95; генеруються
        +#95;#95;post_init#95;#95;() перевірки
    }
    tuple <|-- Delivery_nt
    dict <.. Ride_td : лише підказка типів
```

| | `NamedTuple` | `TypedDict` | `@dataclass` |
|---|---|---|---|
| що це під час роботи | **кортеж** (`__mro__[1]` → `tuple`) | **звичайний `dict`** (`type(ride)` → `dict`) | звичайний клас |
| змінюється? | ні | так | так; `frozen=True` — ні |
| перевіряє типи? | ні | ні — лише для mypy | ні; перевірки пиши в `__post_init__` |
| доступ | `d.fare`, `d[0]` | `ride["km"]` | `item.price` |
| коли брати | маленький незмінний запис | JSON-подібні словники (урок 19) | модель предметної області з поведінкою (урок 24) |

```text
Delivery(district='Поділ', fare=60) 60 Поділ Delivery(district='Поділ', fare=80) {'district': 'Поділ', 'fare': 60}
Item(price=95, dish='вареники', tags=[]) True чай
```

**Деталі, що ламають код, якщо їх не знати:**
- `field(default_factory=list)` — **кожному** об'єкту свій список. `tags: list = []` у dataclass Python заборонить: спільний список для всіх — класична помилка.
- `@dataclass(order=True)` + `field(compare=False)`: `Item(95, "a") == Item(95, "b")` → `True`, порівнюється лише ціна.
- `@functools.total_ordering`: досить `__eq__` і `__lt__`, решту (`<=`, `>`, `>=`) Python допише.
- `__slots__ = ("x",)`: об'єкт без `__dict__` — менше пам'яті, але `s.y = 2` → `AttributeError: 'Slot' object has no attribute 'y'`.

---

### 18.9 Тести і паралельність: `TestCase`, `Mock`, `Thread`, `Future`, корутини

```mermaid
classDiagram
    direction BT
    class TestCase {
        <<unittest>>
        +setUp() / tearDown()
        +setUpClass()$
        +assertEqual(a, b)
        +assertRaises(exc)
    }
    class Mock {
        <<unittest.mock>>
        +return_value
        +side_effect
        +call_count
        +assert_called_once_with(...)
    }
    class Thread {
        <<threading>>
        +start()
        +join()
    }
    class Lock {
        <<threading>>
        +acquire() / release()
        with lock
    }
    class ThreadPoolExecutor {
        <<concurrent.futures>>
        +submit(fn, *args) Future
        +map(fn, items)
    }
    class Future {
        +result() value
        +done() bool
    }
    class coroutine {
        async def ...
        +send() / close()
    }
    class Task {
        <<asyncio>>
        обгортка корутини в циклі подій
    }
    ThreadPoolExecutor ..> Future : submit повертає
    Task o-- coroutine : виконує
    Thread ..> Lock : спільні дані
```

| Клас | Приклад | Результат | Пояснення |
|---|---|---|---|
| `Mock` | `mk.send("+380", "текст")`; `mk.send.assert_called_once_with("+380", "текст")` | без помилки; `call_count == 1` | будь-який атрибут `Mock` — теж `Mock`; він записує виклики |
| `Thread` + `Lock` | 4 потоки × 10 000 разів `with lock: total += 1` | `40000` | без `Lock` частина додавань може загубитися |
| `ThreadPoolExecutor` | `ex.submit(pow, 2, 10).result()`; `list(ex.map(abs, [-1, -2]))` | `1024 [1, 2]` | `submit` одразу повертає `Future` — «квитанцію» на майбутній результат |
| корутина | `type(cook("чай", 0))` | `coroutine` | виклик `async def` **не** запускає код — лише створює об'єкт |
| `Task` | `asyncio.create_task(cook("борщ", 0.01))`; `gather(...)` | `['борщ', 'чай']` | `Task` ставить корутину в цикл подій, і та виконується конкурентно |

**Корутина схожа на генератор:** обидві призупиняються (`yield` / `await`) і мають `send`/`close`. Різниця — хто їх «крутить»: генератор — твій `for`, корутину — цикл подій `asyncio`.

---

### 18.10 Підсумок: одне питання до кожного класу

| Питання | Як перевірити | Що це дає |
|---|---|---|
| Хто мій клас? | `type(x)` | яку схему з цього розділу читати |
| Від кого успадковує? | `type(x).__mro__` | де шукатимуться методи |
| Яку обіцянку виконує? | `isinstance(x, collections.abc.Iterator)` тощо | чи можна пройти двічі, чи є `len`, чи можна змінювати |
| Змінний чи ні? | чи є методи, що повертають `None` (`append`, `sort`, `add`) | чи можна класти в `set` / ключем у `dict` |
| Що лежить у класі, а що в об'єкті? | `vars(type(x))`, `vars(x)` | де дескриптори, а де дані |
