# Патерн: впровадження залежності і тестовий двійник — `SmsGateway`

> **Урок:** 26 — тестування · **Модуль:** 2 — Python Intermediate
> **Як читати UML і всі патерни модуля:** [зміст](../../class_diagrams_patterns.md) · ментальна модель класів — [`classes_mental_model.md`](../lesson_20_classes_namespace/classes_mental_model.md)
> Усі приклади запущено на Python 3.12; вивід під кодом — справжній.

---

**Проблема.** `notify_client` надсилає SMS. Якщо функція сама створює `SmsGateway()`, тест щоразу піде в мережу і витратить гроші.

**Рішення.** Функція **отримує** шлюз параметром (впровадження залежності, Dependency Injection). У програмі передають справжній `SmsGateway`, у тесті — **двійника**: `FakeGateway` або `Mock`.

```mermaid
classDiagram
    direction LR
    class Gateway {
        <<interface>>
        +send(phone, text) None
    }
    class SmsGateway {
        +send(phone, text) None  мережа, гроші
    }
    class FakeGateway {
        +sent: list
        +send(phone, text) None  записує в список
    }
    class Mock {
        <<unittest.mock>>
        +send.assert_called_once_with(...)
        +send.side_effect
    }
    class notify_client {
        <<function>>
        +notify_client(order_id, phone, minutes, gateway) bool
    }
    Gateway <|.. SmsGateway
    Gateway <|.. FakeGateway
    Gateway <|.. Mock
    notify_client ..> Gateway : отримує параметром
```

```python
def notify_client(order_id, phone, minutes, gateway):
    try:
        gateway.send(phone, f"Замовлення №{order_id} буде за {minutes} хв")
    except ConnectionError:
        return False
    return True

fake = FakeGateway()
print(notify_client(7, "+380670000000", 40, fake), fake.sent,
      notify_client(7, "+380670000000", 40, SmsGateway()))
```

```text
True [('+380670000000', 'Замовлення №7 буде за 40 хв')] False
```

**Де ще зустрінеш:** `Depends(...)` у FastAPI — той самий принцип, тільки залежності передає фреймворк. У тестах FastAPI підміняють їх через `app.dependency_overrides`.

---

← [Патерн: ітератор — `ShiftLog` і `Peekable`](../lesson_25_iterators_advanced/pattern_01_iterator.md) · [зміст](../../class_diagrams_patterns.md) · [Патерн: фасад — `Dispatcher`](../lesson_29_practicum_data_structures/pattern_01_facade.md) →
