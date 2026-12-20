# Патерн: контейнер — `Menu`

> **Урок:** 24 — property, дандери, дескриптори · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Меню — це словник «страва → ціна». Але якщо віддати сам `dict`, будь-хто може змінити ціну, а порядок страв — довільний.

**Рішення.** Свій клас, який реалізує **протокол контейнера**: `len()`, `in`, `[]`, `for`. Тоді `Menu` поводиться як вбудована колекція, але правила — наші.

```mermaid
classDiagram
    direction LR
    class Menu {
        -_prices: dict~str, int~
        +#95;#95;len#95;#95;() int  len(menu)
        +#95;#95;contains#95;#95;(dish) bool  dish in menu
        +#95;#95;getitem#95;#95;(dish) int  menu[dish]
        +#95;#95;iter#95;#95;() Iterator  for dish in menu, від дешевшої
        +#95;#95;repr#95;#95;() str
    }
    class Collection {
        <<protocol>>
        +#95;#95;len#95;#95;()
        +#95;#95;contains#95;#95;(x)
        +#95;#95;iter#95;#95;()
    }
    Collection <|.. Menu
```

```python
m = Menu({"борщ": 120, "чай": 30, "вареники": 95})
print(m, len(m), "чай" in m, m["борщ"], list(m))
```

```text
Menu(страв: 3) 3 True 120 ['чай', 'вареники', 'борщ']
```

**Чого немає — того не можна.** `__setitem__` не визначено, тому `m["борщ"] = 1` дасть `TypeError`. Меню лише для читання — і це видно з діаграми: у класі немає методу запису.

**Де ще зустрінеш:** `Cart`, `CarFleet` у лабораторних; `QuerySet` у Django теж має `__len__`, `__getitem__`, `__iter__`.

---

← [Патерн: об'єкт-функція — `Surge`](pattern_04_callable_object.md) · [зміст](../../class_diagrams_patterns.md) · [UML «Машини»](cars_uml.md) →
