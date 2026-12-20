# Урок 41. Автентифікація та безпека

У папці три речі. **Починай з першої.**

| Що | Для чого |
|---|---|
| [`crispy_notes_project/`](crispy_notes_project/README.md) | **основа уроку.** Менеджер нотаток на Django з уроку 36 отримує групи, зміну й скидання пароля, налаштування безпеки і JWT для API (simplejwt). Правило уроку: нотатку групи бачать усі учасники, а змінює й видаляє лише автор. До нього — ноутбук [`note_lesson_41_auth.ipynb`](note_lesson_41_auth.ipynb) (версія для вправ: [`note_lesson_41_auth_student.ipynb`](note_lesson_41_auth_student.ipynb)) |
| [`notes_auth/`](notes_auth/README.md) | **ті самі ідеї у FastAPI, зібрані руками.** API нотаток з уроку 40 у 4 кроки: користувачі й хеш пароля, вхід і JWT, свої нотатки (чуже → `404`), ліміт спроб входу. Кожен крок порівнює себе з `crispy_notes_project`. Роутер нотаток не змінюється |
| [`notes_auth/requests_auth.ipynb`](notes_auth/requests_auth.ipynb) | клієнт на `requests` до обох серверів поруч: вхід, токен у заголовку, `401` / `404` / `429` |

## Шлях уроку

```text
урок 36: crispy_notes_project   →   урок 41: crispy_notes_project   групи, 403 / 404, JWT, throttle, безпечні налаштування
                                             (Django: батарейки в комплекті)
                                                  ↕ ті самі ідеї
урок 40: notes_middleware       →   урок 41: notes_auth             1 users + хеш → 2 POST /token, JWT → 3 свої нотатки → 4 ліміт входу
                                             (FastAPI: будуємо руками)
```

Чим вхід у Django відрізняється від FastAPI: сесія чи JWT, готовий `User` чи свій, `403` чи `404`. Див. [`notes_auth/README.md` → «Django ↔ FastAPI: автентифікація»](notes_auth/README.md#django--fastapi-автентифікація).

Презентація уроку: [`Як працює вхід і захист.html`](Як%20працює%20вхід%20і%20захист.html).

Далі: [урок 42. Тестування API](../lesson_42_api_testing/README.md).
