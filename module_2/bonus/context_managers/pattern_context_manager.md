# Патерн: контекстний менеджер — `ListTransaction` і `DataLoader`

> **Урок:** бонус — контекстні менеджери · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../../lessons/lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Відкрили файл чи транзакцію — і посередині стався виняток. Хто закриє файл? Хто відкотить половинчасті зміни?

**Рішення.** Клас з `__enter__` і `__exit__`. Python **гарантує** виклик `__exit__` після блоку `with` — і після успіху, і після винятку.

```mermaid
classDiagram
    direction LR
    class ContextManager {
        <<protocol>>
        +#95;#95;enter#95;#95;() resource
        +#95;#95;exit#95;#95;(exc_type, exc_val, exc_tb) bool
    }
    class ListTransaction {
        +thelist: list
        +workingcopy: list
        +#95;#95;enter#95;#95;() list  робоча копія
        +#95;#95;exit#95;#95;(...) False  COMMIT або ROLLBACK
    }
    class DataLoader {
        +path: Path
        +#95;#95;enter#95;#95;() tuple~SalesAnalyzer, ReturnAnalyzer~
        +#95;#95;exit#95;#95;(...) bool
    }
    ContextManager <|.. ListTransaction
    ContextManager <|.. DataLoader
```

```mermaid
sequenceDiagram
    participant C as Код
    participant T as ListTransaction
    C->>T: with ListTransaction(items) as w
    T-->>C: #95;#95;enter#95;#95; → копія списку
    C->>C: w.append(...)
    alt без винятку
        C->>T: #95;#95;exit#95;#95;(None, None, None)
        T->>T: items[:] = копія — COMMIT
    else виняток
        C->>T: #95;#95;exit#95;#95;(ValueError, ...)
        T->>T: копію викидаємо — ROLLBACK
    end
```

```python
items = [1, 2]
with ListTransaction(items) as w:
    w.append(3)
with ListTransaction(items) as w:
    w.append(4)
    raise ValueError("збій")
print(items)
```

```text
COMMIT
ROLLBACK: ValueError
[1, 2, 3]
```

**Що повертає `__exit__`.** `False` (або `None`) — виняток летить далі. `True` — виняток «з'їдено». Повертати `True` можна лише свідомо, як `contextlib.suppress`.

**Де ще зустрінеш:** `with open(...)`, `with lock:`, `with session.begin():` у SQLAlchemy, `transaction.atomic()` у Django.

---

← [Патерн: фасад — `Dispatcher`](../../lessons/lesson_29_practicum_data_structures/pattern_01_facade.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: шаблонний метод в аналітиці — `DatasetAnalyzer`](../module2_review/pattern_template_method_analytics.md) →
