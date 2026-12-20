"""Каталог методів: partial, lru_cache, property, генератори, корутини, винятки, потоки."""

CATALOG = {
    "functools.partial": {
        "args": ("info", "Кортеж позиційних аргументів, які <code>partial</code> вже «запам'ятав» і підставить першими.",
                 """from functools import partial
def order(dish, qty): return f'{qty} × {dish}'
borshch = partial(order, 'борщ')
borshch.args"""),
        "func": ("info", "Оригінальна функція, яку обгорнув <code>partial</code>; її викличуть із запам'ятованими аргументами.",
                 """from functools import partial
def order(dish, qty): return f'{qty} × {dish}'
partial(order, 'борщ').func.__name__"""),
        "keywords": ("info", "Словник іменованих аргументів, які <code>partial</code> зафіксував заздалегідь.",
                     """from functools import partial
def order(dish, qty): return f'{qty} × {dish}'
double = partial(order, qty=2)
double.keywords, double('кава')"""),
    },
    "functools._lru_cache_wrapper": {
        "cache_clear": ("mut", "Повністю очищає кеш функції з <code>@lru_cache</code> і обнуляє лічильники; повертає <code>None</code>.",
                        """from functools import lru_cache
@lru_cache
def price(dish): return len(dish) * 10
price('кава'); price('кава')
price.cache_clear()
price.cache_info()"""),
        "cache_info": ("info", "Повертає статистику кешу: скільки влучань (<code>hits</code>), промахів (<code>misses</code>), розмір і ліміт.",
                       """from functools import lru_cache
@lru_cache
def price(dish): return len(dish) * 10
price('кава'); price('кава'); price('борщ')
price.cache_info()"""),
    },
    "property": {
        "deleter": ("new", "Декоратор: повертає нову властивість, у якій задано, що робити при <code>del obj.атрибут</code>.",
                    """class Order:
    _status = 'нове'
    status = property(lambda self: self._status)
    @status.deleter
    def status(self): self._status = 'скасовано'
o = Order(); del o.status; o.status"""),
        "fdel": ("info", "Функція-видаляч властивості або <code>None</code>, якщо <code>deleter</code> не задано.",
                 """class Order:
    total = property(lambda self: 100)
Order.total.fdel is None"""),
        "fget": ("info", "Функція-геттер, яку Python викликає при читанні властивості.",
                 """class Order:
    @property
    def total(self): return 100
Order.total.fget.__name__, Order.total.fget(Order())"""),
        "fset": ("info", "Функція-сеттер або <code>None</code>; якщо <code>None</code>, присвоєння дасть <code>AttributeError</code>.",
                 """class Order:
    @property
    def total(self): return 100
Order.total.fset is None"""),
        "getter": ("new", "Повертає копію властивості з іншим геттером; рідко потрібен, зазвичай пишуть просто <code>@property</code>.",
                   """class Order:
    total = property(lambda self: 0)
    @total.getter
    def total(self): return 150
Order().total"""),
        "setter": ("new", "Декоратор: повертає нову властивість із сеттером, де зручно перевіряти значення. Ім'я функції має збігатися з ім'ям властивості.",
                   """class Order:
    @property
    def qty(self): return self._qty
    @qty.setter
    def qty(self, v): self._qty = max(v, 1)
o = Order(); o.qty = -5; o.qty"""),
    },
    "generator": {
        "close": ("mut", "Зупиняє генератор назавжди; після цього він більше нічого не видає (наступний <code>next</code> дає <code>StopIteration</code>).",
                  """g = (dish for dish in ['кава', 'борщ', 'чай'])
next(g)
g.close()
list(g)"""),
        "gi_code": ("info", "Об'єкт коду функції-генератора; з нього можна дізнатися, напр., її ім'я.",
                    """def cook():
    yield 'борщ'
cook().gi_code.co_name"""),
        "gi_frame": ("info", "Кадр виконання генератора (його локальні змінні); після завершення стає <code>None</code>.",
                     """def cook():
    dish = 'борщ'
    yield dish
g = cook(); next(g)
before = g.gi_frame.f_locals['dish']; g.close()
before, g.gi_frame is None"""),
        "gi_running": ("info", "<code>True</code> лише поки код генератора виконується саме зараз; ззовні майже завжди <code>False</code>.",
                       """def cook():
    yield 'борщ'
g = cook(); next(g)
g.gi_running"""),
        "gi_suspended": ("info", "<code>True</code>, коли генератор призупинений на <code>yield</code> і чекає наступного <code>next</code> (Python 3.11+).",
                         """def cook():
    yield 'борщ'
g = cook()
before = g.gi_suspended; next(g)
before, g.gi_suspended"""),
        "gi_yieldfrom": ("info", "Внутрішній генератор, якому зараз передано роботу через <code>yield from</code>, або <code>None</code>.",
                         """def drinks(): yield 'кава'
def menu():
    yield from drinks()
g = menu(); next(g)
g.gi_yieldfrom.gi_code.co_name"""),
        "send": ("mut", "Передає значення всередину генератора (воно стане результатом <code>yield</code>) і повертає наступне видане значення. Перший виклик — лише <code>send(None)</code> або <code>next</code>.",
                 """def kitchen():
    dish = yield 'готова'
    yield f'готую {dish}'
k = kitchen(); next(k)
k.send('борщ')"""),
        "throw": ("mut", "Кидає виняток усередину генератора в точці <code>yield</code>; якщо генератор його зловив — повертає наступне значення.",
                  """def kitchen():
    try:
        yield 'готую'
    except ValueError:
        yield 'скасовано'
k = kitchen(); next(k); k.throw(ValueError('немає буряка'))"""),
    },
    "collections.abc.Generator": {
        "close": ("mut", "Готовий метод-домішка: кидає <code>GeneratorExit</code> через <code>throw</code>; свій клас має реалізувати лише <code>send</code> і <code>throw</code>.",
                  """from collections.abc import Generator
class Tickets(Generator):
    def send(self, value): return 'чек #1'
    def throw(self, typ, val=None, tb=None): raise typ
t = Tickets()
next(t), t.close()"""),
        "send": ("mut", "Абстрактний метод: його обов'язково треба написати в підкласі (разом із <code>throw</code>); <code>next()</code> викликає <code>send(None)</code>.",
                 """from collections.abc import Generator
sorted(Generator.__abstractmethods__)"""),
        "throw": ("mut", "Абстрактний метод: передає виняток у генератор. У звичайних генераторів він уже є, тому вони проходять перевірку <code>isinstance</code>.",
                  """from collections.abc import Generator
g = (dish for dish in ['кава'])
isinstance(g, Generator)"""),
    },
    "coroutine": {
        "close": ("mut", "Зупиняє корутину, не дочекавшись кінця; так прибирають корутину, яку не запускали (без попередження «never awaited»).",
                  """async def pay(): return 'оплачено'
c = pay()
c.close()
c.cr_frame is None"""),
        "cr_await": ("info", "Об'єкт, на якому корутина зараз чекає в <code>await</code>, або <code>None</code>, якщо вона не запущена чи завершена.",
                     """class Wait:
    def __await__(self): yield 'чекаю SMS'
async def sms(): await Wait()
async def pay(): await sms()
c = pay(); c.send(None); name = c.cr_await.cr_code.co_name; c.close()
name"""),
        "cr_code": ("info", "Об'єкт коду async-функції, з якої створено корутину.",
                    """async def pay(): return 'оплачено'
c = pay(); name = c.cr_code.co_name; c.close()
name"""),
        "cr_frame": ("info", "Кадр виконання корутини; після завершення або <code>close()</code> стає <code>None</code>.",
                     """async def pay(): return 'оплачено'
c = pay(); before = c.cr_frame is not None; c.close()
before, c.cr_frame is None"""),
        "cr_origin": ("info", "Де саме створили корутину (для налагодження). Зазвичай <code>None</code> — заповнюється лише після <code>sys.set_coroutine_origin_tracking_depth</code>.",
                      """import sys
async def pay(): return 'оплачено'
c = pay(); plain = c.cr_origin; c.close()
sys.set_coroutine_origin_tracking_depth(1); c = pay(); sys.set_coroutine_origin_tracking_depth(0)
where = c.cr_origin[0][2]; c.close()
plain, where"""),
        "cr_running": ("info", "<code>True</code> лише поки код корутини виконується саме зараз.",
                       """async def pay(): return 'оплачено'
c = pay(); r = c.cr_running; c.close()
r"""),
        "cr_suspended": ("info", "<code>True</code>, коли корутина призупинена на <code>await</code> (Python 3.12+).",
                         """class Wait:
    def __await__(self): yield 'чекаю SMS'
async def pay(): await Wait()
c = pay(); before = c.cr_suspended; c.send(None); after = c.cr_suspended; c.close()
before, after"""),
        "send": ("mut", "Запускає або продовжує корутину вручну; так працює цикл подій <code>asyncio</code>. Коли корутина закінчилась, результат лежить у <code>StopIteration.value</code>.",
                 """class Wait:
    def __await__(self): yield 'чекаю SMS'
async def pay(): await Wait(); return 'оплачено'
c = pay(); first = c.send(None)
try: c.send(None)
except StopIteration as e: result = e.value
first, result"""),
        "throw": ("mut", "Кидає виняток усередину корутини в місці <code>await</code>; корутина може його зловити й обробити.",
                  """class Wait:
    def __await__(self): yield 'чекаю SMS'
async def pay():
    try: await Wait()
    except TimeoutError: return 'SMS-шлюз мовчить'
c = pay(); c.send(None)
try: c.throw(TimeoutError())
except StopIteration as e: res = e.value
res"""),
    },
    "BaseException": {
        "add_note": ("mut", "Додає до винятку текстову примітку; вона з'явиться в traceback під повідомленням (Python 3.11+).",
                     """e = ValueError('порожнє замовлення')
e.add_note('замовлення #1')
e.__notes__"""),
        "args": ("info", "Кортеж аргументів, переданих при створенні винятку; <code>str(e)</code> будується з них.",
                 """e = ValueError('немає борщу', '#1')
e.args"""),
        "with_traceback": ("mut", "Встановлює винятку traceback і повертає той самий виняток — зручно у <code>raise e.with_traceback(tb)</code>.",
                           """e = ValueError('немає борщу')
e.with_traceback(None) is e"""),
    },
    "StopIteration": {
        "value": ("info", "Значення з <code>return</code> генератора; <code>for</code> його ігнорує, а <code>yield from</code> повертає.",
                  """def kitchen():
    yield 'борщ'
    return 'кухня закрита'
k = kitchen(); next(k)
try: next(k)
except StopIteration as e: v = e.value
v"""),
    },
    "AttributeError": {
        "name": ("info", "Ім'я атрибута, якого не знайшли (Python 3.10+).",
                 """try: 'кава'.size
except AttributeError as e: err = e
err.name"""),
        "obj": ("info", "Об'єкт, у якого шукали атрибут (Python 3.10+).",
                """try: 'кава'.size
except AttributeError as e: err = e
err.obj"""),
    },
    "threading.Thread": {
        "daemon": ("info", "Чи потік фоновий: програма не чекає фонові потоки при виході. Задавати треба до <code>start()</code>.",
                   """from threading import Thread
t = Thread(target=print, daemon=True)
t.daemon"""),
        "getName": ("info", "Застарілий аналог читання <code>t.name</code>; дає <code>DeprecationWarning</code>, пишіть <code>t.name</code>.",
                    """from threading import Thread
t = Thread(name='sms-1')
t.getName()"""),
        "ident": ("info", "Ідентифікатор потоку від Python: <code>None</code> до старту, ціле число після (число щоразу інше).",
                  """from threading import Thread
t = Thread(target=lambda: None)
before = t.ident; t.start(); t.join()
before, isinstance(t.ident, int)"""),
        "isDaemon": ("info", "Застарілий аналог <code>t.daemon</code>; дає <code>DeprecationWarning</code>.",
                     """from threading import Thread
Thread(daemon=True).isDaemon()"""),
        "is_alive": ("info", "<code>True</code>, поки потік працює: від <code>start()</code> до кінця <code>run()</code>.",
                     """from threading import Thread, Event
go = Event(); t = Thread(target=go.wait)
t.start(); during = t.is_alive()
go.set(); t.join()
during, t.is_alive()"""),
        "join": ("info", "Чекає, доки потік завершиться (можна дати <code>timeout</code>); повертає <code>None</code>, тож після таймауту перевіряйте <code>is_alive()</code>.",
                 """from threading import Thread
sent = []
t = Thread(target=sent.append, args=('SMS #1',))
t.start(); t.join()
sent"""),
        "name": ("info", "Ім'я потоку для логів; можна задати в конструкторі або присвоїти.",
                 """from threading import Thread
t = Thread(name='sms-1')
t.name = 'sms-gateway'
t.name"""),
        "native_id": ("info", "Ідентифікатор потоку від операційної системи: <code>None</code> до старту, після — ціле число.",
                      """from threading import Thread
t = Thread(target=lambda: None)
t.start(); t.join()
isinstance(t.native_id, int)"""),
        "run": ("mut", "Метод, у якому записана робота потоку (його перевизначають). Пастка: прямий виклик <code>t.run()</code> виконує код у поточному потоці, а не в новому.",
                """import threading
seen = []
t = threading.Thread(target=lambda: seen.append(threading.current_thread().name))
t.run()
seen"""),
        "setDaemon": ("mut", "Застарілий спосіб зробити потік фоновим; дає <code>DeprecationWarning</code>, пишіть <code>t.daemon = True</code>.",
                      """from threading import Thread
t = Thread()
t.setDaemon(True)
t.daemon"""),
        "setName": ("mut", "Застарілий спосіб змінити ім'я; дає <code>DeprecationWarning</code>, пишіть <code>t.name = ...</code>.",
                    """from threading import Thread
t = Thread()
t.setName('sms-1')
t.name"""),
        "start": ("mut", "Запускає потік (викликає <code>run()</code> у новому потоці). Повторний <code>start()</code> того ж потоку дає <code>RuntimeError</code>.",
                  """from threading import Thread
t = Thread(target=lambda: None)
t.start(); t.join()
try: t.start()
except RuntimeError as e: msg = str(e)
msg"""),
    },
    "_thread.lock": {
        "acquire": ("mut", "Захоплює замок і повертає <code>True</code>; якщо замок зайнятий — чекає. З <code>blocking=False</code> не чекає, а одразу повертає <code>False</code>.",
                    """from threading import Lock
lock = Lock()
lock.acquire(), lock.acquire(blocking=False)"""),
        "acquire_lock": ("mut", "Застарілий недокументований псевдонім <code>acquire()</code>; пишіть <code>acquire()</code> або <code>with lock:</code>.",
                         """from threading import Lock
lock = Lock()
lock.acquire_lock(), lock.locked()"""),
        "locked": ("info", "<code>True</code>, якщо замок зараз хтось тримає.",
                   """from threading import Lock
lock = Lock()
with lock:
    inside = lock.locked()
inside, lock.locked()"""),
        "locked_lock": ("info", "Застарілий псевдонім <code>locked()</code>; пишіть <code>locked()</code>.",
                        """from threading import Lock
Lock().locked_lock()"""),
        "release": ("mut", "Звільняє замок; повертає <code>None</code>. Звільнення вільного замка дає <code>RuntimeError</code>.",
                    """from threading import Lock
lock = Lock(); lock.acquire()
lock.release()
lock.locked()"""),
        "release_lock": ("mut", "Застарілий псевдонім <code>release()</code>; пишіть <code>release()</code> або <code>with lock:</code>.",
                         """from threading import Lock
lock = Lock(); lock.acquire()
lock.release_lock()
lock.locked()"""),
    },
    "concurrent.futures._base.Executor": {
        "map": ("new", "Як <code>map</code>, але виклики йдуть паралельно в пулі; повертає ітератор результатів у порядку вхідних даних. Виняток з'явиться, коли дійдете до його результату.",
                """from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as pool:
    res = list(pool.map(str.upper, ['кава', 'борщ']))
res"""),
    },
    "concurrent.futures.thread.ThreadPoolExecutor": {
        "shutdown": ("mut", "Закриває пул: нові задачі вже не приймаються (<code>RuntimeError</code>), а з <code>wait=True</code> чекає старі. <code>with</code> викликає його сам.",
                     """from concurrent.futures import ThreadPoolExecutor
pool = ThreadPoolExecutor(max_workers=2)
pool.shutdown(wait=True)
try: pool.submit(print, 'SMS #1')
except RuntimeError as e: msg = str(e)
msg"""),
        "submit": ("create", "Ставить одну задачу в пул і одразу повертає <code>Future</code>; результат беруть через <code>future.result()</code>.",
                   """from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(max_workers=2) as pool:
    fut = pool.submit(lambda order: f'SMS для {order} надіслано', '#1')
    res = fut.result()
res"""),
    },
}
