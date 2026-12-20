# Урок 42. Тестування API

У папці три речі. **Починай з першої.**

| Що | Для чого |
|---|---|
| [`notes_testing/`](notes_testing/README.md) | **основа уроку.** Той самий API нотаток, що в уроках 38–41 (вхід, JWT, свої нотатки). Застосунок не змінюється, змінюються тести, у 4 кроки: шари unit та integration, підміна залежностей і `parametrize`, покриття, справжній Redis і CI на GitHub Actions. Кожен крок порівнює себе з тестами Django-проєкту [`crispy_notes_project`](../lesson_41_auth_security/crispy_notes_project/README.md) з уроку 41 |
| [`note_lesson_42_testing.ipynb`](note_lesson_42_testing.ipynb) | ноутбук уроку (версія для вправ: [`note_lesson_42_testing_student.ipynb`](note_lesson_42_testing_student.ipynb)) |
| [`news_hub/`](news_hub/README.md) | **додатково, складніше.** Ті самі ідеї на новинному агрегаторі: async-застосунок і `httpx.AsyncClient`, збережені HTML-сторінки замість рядків, мок мережі за правилом «patch where used», фейковий HTTP-сервер `aiohttp`, покриття гілок. Сюди — коли `notes_testing` зрозумілий |

## Шлях уроку

```text
урок 41: notes_auth             →   урок 42: notes_testing
один tests/test_main.py,             1 unit / integration, маркери, фікстури
кожен тест входить через /token      2 dependency_overrides (без входу), parametrize
                                     3 pytest --cov: 100 % гілок, знайдена помилка в migrations/env.py
                                     4 справжній Redis (REDIS_URL=…/15), GitHub Actions
                                          ↕ ті самі ідеї
урок 41: crispy_notes_project        python manage.py test: TestCase, Client / APIClient,
(Django)                             force_authenticate, override_settings, coverage
```

Чим тестування в Django відрізняється від FastAPI: готова тестова база й `TestCase` проти pytest-фікстур і `dependency_overrides`. Див. [`notes_testing/README.md` → «Django ↔ FastAPI: тестування»](notes_testing/README.md#django--fastapi-тестування).

Книга: [17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/) — `notes_testing` як історія.

Презентація уроку: [`Як тестують API.html`](Як%20тестують%20API.html).

Далі: [урок 43. AI-асистент у проєкті](../lesson_43_ai_dev_tools/README.md) — почни з [`notes_ai`](../lesson_43_ai_dev_tools/notes_ai/README.md).
