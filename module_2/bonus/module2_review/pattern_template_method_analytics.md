# Патерн: шаблонний метод в аналітиці — `DatasetAnalyzer`

> **Урок:** огляд модуля 2 · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../../lessons/lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** Звіти з продажів і з повернень по-різному рахують метрики, але однаково: кешують результат, міряють час, показують статус.

**Рішення.** Батько `DatasetAnalyzer` — «двигун»: `_compute`, `run_metrics`, `run_pipeline`, кеш, `__len__`, `__contains__`. Нащадки додають лише свої метрики. Завантаження й закриття даних — у контекстному менеджері `DataLoader`. Над усім — фасад `AnalyticsEngine` (у ноутбуці огляду).

```mermaid
classDiagram
    class DatasetAnalyzer {
        -_df: DataFrame
        -_cache: dict
        +name: str  «property»
        +row_count: int  «property»
        +delivered: DataFrame  «property»
        +returned: DataFrame  «property»
        +#95;#95;len#95;#95;() int
        +#95;#95;contains#95;#95;(user_id) bool
        #_compute(key, func) value  кеш + таймер
        +run_metrics(names) dict
        +run_pipeline(steps) list
    }
    class SalesAnalyzer {
        +revenue_by_category() Series
        +discount_impact() DataFrame
        +top_brands_by_revenue(n) Series
        +monthly_revenue_trend() Series
    }
    class ReturnAnalyzer {
        +return_rate_by_category() Series
        +shipping_vs_return() DataFrame
        +seller_reliability_score() DataFrame
    }
    class DataLoader {
        <<context manager>>
        +#95;#95;enter#95;#95;() tuple
        +#95;#95;exit#95;#95;(...) bool
    }
    class AnalyticsEngine {
        <<facade>>
        +full_report() dict
        +kpi_dict() dict
    }
    DatasetAnalyzer <|-- SalesAnalyzer
    DatasetAnalyzer <|-- ReturnAnalyzer
    DataLoader ..> SalesAnalyzer : створює
    DataLoader ..> ReturnAnalyzer : створює
    AnalyticsEngine o-- SalesAnalyzer
    AnalyticsEngine o-- ReturnAnalyzer
```

Цей проєкт збирає в одному місці **чотири** патерни модуля: шаблонний метод (цей файл), [контейнер](../../lessons/lesson_24_property_decorators_dunder/pattern_05_container.md), [контекстний менеджер](../context_managers/pattern_context_manager.md) і [фасад](../../lessons/lesson_29_practicum_data_structures/pattern_01_facade.md).

---

← [Патерн: контекстний менеджер — `ListTransaction` і `DataLoader`](../context_managers/pattern_context_manager.md) · [зміст](../../class_diagrams_patterns.md) · [SOLID на класах модуля 2](../../solid_principles.md) →
