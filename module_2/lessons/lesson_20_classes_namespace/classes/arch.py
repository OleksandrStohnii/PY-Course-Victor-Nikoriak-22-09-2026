"""Вкладка «Архітектура»: SOLID і патерни — якими засобами Python їх реалізувати.
Кожен приклад виконує build_pages.py, і у вкладку потрапляє справжній вивід.

Поля:
    key, title, problem — назва і яку незручність прибирає
    tools   — [(текст, slug сторінки класу або None)] — чим це робиться в Python
    code    — короткий приклад (останній вираз друкується, як у консолі)
    why     — що сталося в прикладі і чому
    md      — шлях від кореня module_2 до детального файлу з UML (або None)
"""

STEPS = [
    ("Опиши речі", "Склади картку класу: що він знає, що вміє, які правила тримає і чого не робить."),
    ("Розріж відповідальності", "Одна причина змінюватися — один клас або функція (S). Розбір рядка, правила і вивід живуть окремо."),
    ("Познач місця змін", "Там, де завтра з'явиться новий варіант (оплата, доставка, звіт), постав «договір»: <code>Protocol</code> або <code>ABC</code> (O, L, I)."),
    ("Залежи від договору", "Високорівневий код отримує залежності параметром, а не створює їх сам (D). Тоді тест підставляє двійника."),
    ("Збери на краю", "Один «складальний» модуль (<code>main</code>) створює конкретні об'єкти і з'єднує їх. Решта коду не знає, що саме підставили."),
]

SOLID = [
dict(key="S", title="S — Single Responsibility (одна відповідальність)",
 problem="Клас <code>Report</code> сам читає файл, рахує і друкує. Зміна формату файлу і зміна вигляду звіту ламають той самий клас.",
 tools=[("окремі функції і класи", "function"), ("@dataclass для даних", "dataclass"), ("модулі як шари", "module")],
 code="""from dataclasses import dataclass

@dataclass
class Order:                       # лише дані і їхні правила
    bill: float

def parse(line):                   # лише розбір рядка
    return Order(float(line.split(';')[1]))

def total(orders):                 # лише розрахунок
    return sum(o.bill for o in orders)

def render(value):                 # лише вигляд
    return f'Разом: {value:.2f} грн'

render(total([parse('18:30;540'), parse('19:10;320')]))""",
 why="Кожна функція має одну причину змінитися. Змінився формат рядка — правиш лише <code>parse</code>. Потрібен HTML замість тексту — лише <code>render</code>. <code>total</code> не знає ні про файл, ні про вигляд, тому його легко тестувати.",
 md="solid_principles.md"),

dict(key="O", title="O — Open/Closed (відкритий для розширення, закритий для змін)",
 problem="Кожен новий спосіб доставки — ще одна гілка <code>elif kind == ...</code> в одній функції. Додаєш варіант, а ризикуєш зламати старі.",
 tools=[("поліморфізм через підкласи", "ABC"), ("словник стратегій", "dict"), ("реєстр __init_subclass__", "metaclass")],
 code="""class Delivery:
    registry = {}
    def __init_subclass__(cls, kind, **kw):
        super().__init_subclass__(**kw)
        Delivery.registry[kind] = cls      # новий клас реєструється сам
    def fare(self, km): raise NotImplementedError

class Pickup(Delivery, kind='pickup'):
    def fare(self, km): return 0

class Taxi(Delivery, kind='taxi'):
    def fare(self, km): return 40 + 12 * km

# новий вид — новий клас; старий код не змінюється
class Drone(Delivery, kind='drone'):
    def fare(self, km): return 99

def quote(kind, km):
    return Delivery.registry[kind]().fare(km)

[quote(k, 5) for k in ('pickup', 'taxi', 'drone')]""",
 why="<code>quote</code> не має жодного <code>if</code>: вид доставки знаходиться в реєстрі. Щоб додати дрон, ми написали новий клас, і він сам зареєструвався через <code>__init_subclass__</code>. Код, який уже працював, не змінювали.",
 md="lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md"),

dict(key="L", title="L — Liskov Substitution (підстановка нащадка)",
 problem="<code>ElectricCar.__call__</code> повертає кВт·год, а <code>GasolineCar.__call__</code> — літри. Код, що складає витрати автопарку, мовчки додає різні одиниці.",
 tools=[("@abstractmethod фіксує договір", "ABC"), ("об'єкт-значення замість голого числа", "dataclass"), ("тести на базовий договір", "TestCase")],
 code="""from dataclasses import dataclass

@dataclass(frozen=True)
class Energy:
    kwh: float
    def __add__(self, other): return Energy(round(self.kwh + other.kwh, 2))

class Car:
    def consumption(self, km) -> Energy: raise NotImplementedError

class GasolineCar(Car):
    def consumption(self, km): return Energy(km * 0.07 * 8.9)   # л → кВт·год

class ElectricCar(Car):
    def consumption(self, km): return Energy(km * 0.17)

fleet = [GasolineCar(), ElectricCar()]
sum((c.consumption(100) for c in fleet), Energy(0))""",
 why="Обидва нащадки повертають той самий тип <code>Energy</code>, тому будь-яку машину можна підставити замість <code>Car</code>, і сума має зміст: 62.3 + 17 кВт·год. Якби один повертав літри, сума була б числом без змісту. Саме цю помилку розібрано у файлі SOLID.",
 md="solid_principles.md"),

dict(key="I", title="I — Interface Segregation (малі інтерфейси)",
 problem="Один великий інтерфейс <code>Worker</code> з <code>cook</code>, <code>deliver</code>, <code>pay</code> змушує кур'єра «реалізувати» готування.",
 tools=[("typing.Protocol — малий договір", None), ("качина типізація", "Iterable"), ("collections.abc", "Iterable")],
 code="""from typing import Protocol, runtime_checkable

@runtime_checkable
class CanDeliver(Protocol):
    def deliver(self, address: str) -> str: ...

@runtime_checkable
class CanCook(Protocol):
    def cook(self, dish: str) -> str: ...

class Courier:                         # не успадковує нічого
    def deliver(self, address): return f'доставлено на {address}'

class Chef:
    def cook(self, dish): return f'{dish} готовий'

c = Courier()
isinstance(c, CanDeliver), isinstance(c, CanCook), c.deliver('Поділ')""",
 why="<code>Protocol</code> описує лише один метод. <code>Courier</code> нічого не успадковує: Python визнає його <code>CanDeliver</code> лише тому, що в нього є <code>deliver</code> (качина типізація). Готувати кур'єра ніхто не змушує.",
 md="solid_principles.md"),

dict(key="D", title="D — Dependency Inversion (залежність від абстракції)",
 problem="<code>notify_client</code> сам створює SMS-клієнт і ходить у мережу. Протестувати без мережі неможливо, замінити SMS на Telegram — лише переписавши функцію.",
 tools=[("параметр замість створення всередині", "function"), ("Protocol як договір", None), ("Mock у тесті", "Mock")],
 code="""from typing import Protocol
from unittest.mock import Mock

class Gateway(Protocol):
    def send(self, phone: str, text: str) -> None: ...

def notify_client(phone, status, gateway: Gateway):
    gateway.send(phone, f'Ваше замовлення: {status}')

fake = Mock()                       # у тесті — двійник
notify_client('+380', 'доставлено', gateway=fake)
fake.send.call_args""",
 why="Функція залежить від договору <code>Gateway</code>, а конкретний шлюз отримує параметром. У тесті ми передали <code>Mock</code> і перевірили, з якими аргументами його викликали. У програмі туди піде справжній SMS чи Telegram, а <code>notify_client</code> не зміниться.",
 md="lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md"),
]

PATTERNS = [
dict(key="singleton", title="Одинак (Singleton)",
 problem="Потрібен рівно один об'єкт на всю програму: налаштування, пул з'єднань.",
 tools=[("None, True, False — вбудовані одинаки", "NoneType"), ("модуль — природний одинак", "module"), ("метаклас з __call__", "metaclass")],
 code="""import types, sys
settings = types.ModuleType('settings')   # як файл settings.py
settings.RATE = 12
sys.modules['settings'] = settings

import settings as a
import settings as b
a is b, None is type(None)()""",
 why="У Python «одинака» зазвичай не пишуть класом: модуль після першого <code>import</code> лежить у <code>sys.modules</code>, і всі отримують той самий об'єкт. Так само влаштовані <code>None</code>, <code>True</code>, <code>False</code>. Метаклас з <code>__call__</code> потрібен лише тоді, коли одинаком має бути саме клас.",
 md=None),

dict(key="factory", title="Фабричний метод",
 problem="Той самий розбір «сирого» рядка в об'єкт повторюється по всьому коду.",
 tools=[("@classmethod повертає cls(...)", "classmethod")],
 code="""class Promo:
    def __init__(self, code, percent):
        self.code, self.percent = code, percent
    @classmethod
    def from_text(cls, text):
        code, percent = text.split(':')
        return cls(code, int(percent))

class VipPromo(Promo): pass

p = VipPromo.from_text('VIP:30')
type(p).__name__, p.percent""",
 why="Розбір рядка живе в одному місці. Метод отримує <code>cls</code>, тому підклас <code>VipPromo</code> одразу отримує об'єкт свого класу без жодного рядка коду.",
 md="lessons/lesson_20_classes_namespace/pattern_01_factory_method.md"),

dict(key="strategy", title="Стратегія",
 problem="<code>if method == 'card': ... elif method == 'cash': ...</code> росте з кожним способом оплати.",
 tools=[("функція як значення", "function"), ("об'єкт з __call__", "method"), ("Protocol / ABC для класів-стратегій", "ABC"), ("partial для налаштування", "partial")],
 code="""from functools import partial

def no_discount(bill): return bill
def percent_off(bill, p): return bill * (100 - p) / 100

def checkout(bill, discount=no_discount):
    return round(discount(bill), 2)

student = partial(percent_off, p=15)
checkout(540), checkout(540, student)""",
 why="Стратегія в Python — найчастіше просто функція: її передають параметром і викликають. <code>partial</code> «налаштував» знижку на 15 %. <code>checkout</code> не знає, яку стратегію отримав, і не має жодного <code>if</code>.",
 md="lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md"),

dict(key="template", title="Шаблонний метод",
 problem="Алгоритм однаковий (рахуємо ціну, додаємо час, формуємо опис), а один крок у кожного свій.",
 tools=[("ABC + @abstractmethod", "ABC"), ("перевизначення в підкласі", "method")],
 code="""from abc import ABC, abstractmethod

class Delivery(ABC):
    def describe(self, km):                 # шаблон: однаковий для всіх
        return f'{type(self).__name__}: {self.fare(km)} грн'
    @abstractmethod
    def fare(self, km): ...                 # крок, який визначає нащадок

class Pickup(Delivery):
    def fare(self, km): return 0

class Taxi(Delivery):
    def fare(self, km): return 40 + 12 * km

[d.describe(5) for d in (Pickup(), Taxi())]""",
 why="<code>describe</code> написаний один раз у батька й викликає <code>self.fare</code>. Python шукає <code>fare</code>, починаючи з класу об'єкта, тому кожен нащадок підставляє свій крок. <code>@abstractmethod</code> не дасть створити доставку, яка забула визначити <code>fare</code>.",
 md="lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md"),

dict(key="decorator", title="Декоратор",
 problem="Потрібно додати логування, кеш чи перевірку доступу до багатьох функцій, не змінюючи їхній код.",
 tools=[("функція, що повертає функцію", "function"), ("functools.wraps", "partial"), ("готові: @lru_cache, @property", "lru_cache")],
 code="""from functools import wraps

def logged(func):
    @wraps(func)
    def wrapper(*args):
        result = func(*args)
        print(f'  {func.__name__}{args} → {result}')
        return result
    return wrapper

@logged
def fare(km):
    return 40 + 12 * km

fare(5), fare.__name__""",
 why="<code>@logged</code> — те саме, що <code>fare = logged(fare)</code>. Тепер <code>fare</code> — обгортка, яка викликає оригінал і друкує журнал. <code>@wraps</code> зберіг ім'я <code>fare</code>, щоб обгортка не «загубила» його. Сама функція <code>fare</code> не змінилась.",
 md=None),

dict(key="iterator", title="Ітератор",
 problem="Код, що обходить дані, не має залежати від того, як вони зберігаються.",
 tools=[("__iter__ з yield", "generator"), ("протокол Iterator", "Iterator"), ("itertools", "itertools")],
 code="""class ShiftLog:
    def __init__(self):
        self._by_hour = {9: ['#1'], 13: ['#2', '#3']}
    def __iter__(self):                     # як саме зберігаємо — секрет класу
        for hour in sorted(self._by_hour):
            yield from self._by_hour[hour]

log = ShiftLog()
list(log), '#2' in log""",
 why="Клієнт пише звичайний <code>for</code> чи <code>in</code> і не знає, що всередині словник за годинами. <code>__iter__</code> з <code>yield</code> щоразу повертає новий генератор, тому обходити можна багато разів. <code>in</code> теж працює: Python сам скористався <code>__iter__</code>.",
 md="lessons/lesson_25_iterators_advanced/pattern_01_iterator.md"),

dict(key="context", title="Контекстний менеджер (гарантоване прибирання)",
 problem="Ресурс (файл, транзакцію, замок) треба закрити навіть тоді, коли посередині сталася помилка.",
 tools=[("with + __enter__/__exit__", "TextIOWrapper"), ("@contextmanager", "contextmanager"), ("Lock як менеджер", "Lock")],
 code="""from contextlib import contextmanager

@contextmanager
def transaction(items):
    backup = list(items)
    try:
        yield items
    except ValueError:
        items[:] = backup                    # відкат
        print('  відкат')

cart = ['борщ']
with transaction(cart) as c:
    c.append('чай')
    raise ValueError('немає оплати')
cart""",
 why="Усередині <code>with</code> кошик змінили, потім сталася помилка. Блок <code>except</code> навколо <code>yield</code> зловив її і повернув кошик до стану «до». Виняток оброблено всередині менеджера, тому <code>with</code> його поглинув і програма пішла далі. У справжньому коді після відкату пишуть <code>raise</code>, щоб помилку побачили. Головне: <code>with</code> гарантує, що прибирання виконається за будь-якого виходу з блоку.",
 md="bonus/context_managers/pattern_context_manager.md"),

dict(key="value", title="Об'єкт-значення",
 problem="Гроші, кілометри і хвилини — усі просто <code>float</code>, і їх легко скласти між собою.",
 tools=[("@dataclass(frozen=True)", "dataclass"), ("NamedTuple", "NamedTuple"), ("__add__ з NotImplemented", "TypeError")],
 code="""from dataclasses import dataclass

@dataclass(frozen=True)
class Money:
    kop: int
    def __add__(self, other):
        if not isinstance(other, Money):
            return NotImplemented
        return Money(self.kop + other.kop)

print(Money(54000) + Money(6000))
Money(54000) + 60""",
 why="Гроші з грошима складаються, а гроші з голим числом — ні: <code>__add__</code> повернув <code>NotImplemented</code>, і Python сам кинув <code>TypeError</code>. <code>frozen=True</code> робить значення незмінним, як <code>int</code>, і дає хеш.",
 md="lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md"),

dict(key="state", title="Скінченний автомат (стан)",
 problem="Статус замовлення змінюють будь-де і будь-як: «нове» стрибає одразу в «доставлене».",
 tools=[("@property без сеттера", "property"), ("словник переходів", "dict"), ("ValueError на заборонений крок", "ValueError")],
 code="""class SafeOrder:
    _next = {'new': {'cooking'}, 'cooking': {'delivering'}, 'delivering': {'done'}}
    def __init__(self): self._status = 'new'
    @property
    def status(self): return self._status
    def move(self, new):
        if new not in self._next.get(self._status, set()):
            raise ValueError(f'{self._status} → {new} заборонено')
        self._status = new

o = SafeOrder(); o.move('cooking')
try:
    o.move('done')
except ValueError as e:
    print(' ', e)
o.status""",
 why="Записати <code>o.status</code> напряму не можна: є лише геттер. Змінити статус можна тільки методом <code>move</code>, а він дозволяє лише переходи зі словника. Тому стрибок «cooking → done» відхилено, і статус лишився правильним.",
 md="lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md"),

dict(key="composition", title="Композиція замість успадкування",
 problem="Нічне таксі, нічний кур'єр, експрес-таксі… — кількість підкласів росте як добуток варіантів.",
 tools=[("об'єкт тримає інші об'єкти", "object"), ("функції-частини", "function")],
 code="""class ComposedDelivery:
    def __init__(self, base, *extras):
        self.base, self.extras = base, extras
    def fare(self, km):
        price = self.base(km)
        for extra in self.extras:
            price = extra(price)
        return price

taxi = lambda km: 40 + 12 * km
night = lambda p: p * 1.3
express = lambda p: p + 50

round(ComposedDelivery(taxi, night, express).fare(5))""",
 why="Замість класу на кожну комбінацію маємо деталі, які складаємо в конструкторі: таксі + нічна надбавка + експрес = 100 × 1.3 + 50 = 180. Нова надбавка — одна функція, а не ще кілька підкласів.",
 md="lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md"),

dict(key="facade", title="Фасад",
 problem="Щоб видати замовлення, треба знати про чергу, купу, стек і кеш. Користувачу потрібні лише три дії.",
 tools=[("клас-обгортка над кількома об'єктами", "object"), ("deque, heapq, dict усередині", "deque")],
 code="""from collections import deque
import heapq

class Dispatcher:
    def __init__(self):
        self._queue, self._urgent = deque(), []
    def add(self, order, urgent=False):
        if urgent: heapq.heappush(self._urgent, order)
        else: self._queue.append(order)
    def next(self):
        return heapq.heappop(self._urgent) if self._urgent else self._queue.popleft()

d = Dispatcher()
d.add('#1'); d.add('#2'); d.add('#0', urgent=True)
[d.next() for _ in range(3)]""",
 why="Клієнт знає лише <code>add</code> і <code>next</code>. Що термінові лежать у купі, а звичайні в черзі, — внутрішня справа фасаду. Тому термінове <code>#0</code> пішло першим, хоча додали його останнім.",
 md="lessons/lesson_29_practicum_data_structures/pattern_01_facade.md"),

dict(key="observer", title="Спостерігач (підписка на події)",
 problem="Коли замовлення доставлено, треба надіслати SMS, оновити статистику і записати в журнал. Замовлення не має знати про всіх.",
 tools=[("список функцій-підписників", "list"), ("функції як об'єкти", "function")],
 code="""class Events:
    def __init__(self): self._subs = {}
    def on(self, name, handler):
        self._subs.setdefault(name, []).append(handler)
    def emit(self, name, **data):
        return [h(**data) for h in self._subs.get(name, [])]

bus = Events()
bus.on('delivered', lambda order: f'SMS про {order}')
bus.on('delivered', lambda order: f'статистика +1 ({order})')
bus.emit('delivered', order='#7')""",
 why="Той, хто кидає подію, викликає лише <code>emit</code> і не знає, хто підписаний. Нового підписника додають одним <code>on</code>, без змін у коді замовлення. Підписники — звичайні функції, бо функції в Python — об'єкти.",
 md=None),

dict(key="adapter", title="Адаптер",
 problem="Старий шлюз має метод <code>send_sms(number, msg)</code>, а наш код чекає <code>send(phone, text)</code>.",
 tools=[("клас-обгортка", "object"), ("делегування через атрибут", "method")],
 code="""class OldSmsApi:
    def send_sms(self, number, msg):
        return f'OLD → {number}: {msg}'

class SmsAdapter:
    def __init__(self, api): self._api = api
    def send(self, phone, text):            # той інтерфейс, якого чекає наш код
        return self._api.send_sms(number=phone, msg=text)

def notify(gateway): return gateway.send('+380', 'готово')

notify(SmsAdapter(OldSmsApi()))""",
 why="<code>notify</code> працює з будь-чим, що має <code>send</code>. Адаптер перекладає цей виклик на старий метод <code>send_sms</code>. Ні старий API, ні <code>notify</code> не змінювались.",
 md=None),
]
