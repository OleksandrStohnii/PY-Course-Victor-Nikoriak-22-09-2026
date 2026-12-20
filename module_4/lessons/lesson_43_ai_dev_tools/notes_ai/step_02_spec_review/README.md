# Крок 2. Специфікація → код агента → рецензія

> Частина [`notes_ai`](../README.md). [← Крок 1](../step_01_agent_setup/README.md) · [Карта кроків](../README.md) · [Експеримент](../experiment/README.md)

**Що нового порівняно з [кроком 1](../step_01_agent_setup/README.md):**

- `tests/integration/test_stats.py` — **специфікація**: 3 тести, які отримав агент. Змінювати їх не можна;
- `GET /notes/stats` — код **агента** (прогін B, Claude Code) у `schemas.py`, `storage.py`, `routers/notes.py`, дослівно з [`run_b.diff`](../experiment/run_b.diff);
- `tests/integration/test_stats_review.py` — **рецензія**: 4 тести на те, про що специфікація мовчала.

**Що не змінилось:** решта `notes_app/` і всі 56 тестів кроку 1.

## Проблема: «додай статистику» — це не вимога

Марта хоче бачити на головній: «3 нотатки, 1 виконана, 2 чекають». Ми просимо агента додати `GET /notes/stats`. Що саме він поверне? Як назве поля? Що буде з новим користувачем без нотаток? Чи потрібен токен?

Словами все це не сказано. Агент вирішить сам. Може, і правильно, але це буде його рішення, а не наше.

> **🔮 Подумай.** Два агенти отримали одну задачу. Агент A — словами: «Додай ендпоінт GET /notes/stats: скільки в поточного користувача нотаток усього, виконаних і невиконаних. Допиши тести.» Агент B — файл з трьома тестами: «Зроби зеленими тести tests/integration/test_stats.py. Тести не змінюй.» Хто з них напише код, який пройде **наші** тести?
>
> <details><summary>Відповідь</summary>
>
> B. A написав правильний код, але назвав поле «невиконаних» `undone`, а наші тести чекають `open`. Його код пройшов 1 з 3 тестів специфікації. Слово «невиконаних» можна перекласти десятком способів, а `assert response.json() == {"total": 3, "done": 1, "open": 2}` — лише одним. Тест — це вимога, яку не можна прочитати двозначно.
> </details>

## Файли

| Файл | Хто написав | Що в ньому |
|---|---|---|
| `tests/integration/test_stats.py` | ми, **до** агента | 3 тести: числа Олени, числа після `POST` і `PATCH`, модель `NoteStats` у `/docs` |
| `notes_app/schemas.py` | агент B | `class NoteStats(BaseModel)`: `total`, `done`, `open` |
| `notes_app/storage.py` | агент B | `NoteStorage.stats()`: один `SELECT count(*), count(*) FILTER (WHERE done)` з `WHERE owner_id = ?` |
| `notes_app/routers/notes.py` | агент B | `GET /notes/stats` **перед** `/{note_id}` |
| `tests/integration/test_stats_review.py` | ми, **після** агента | 4 тести: Тарас, без токена, новий користувач, після видалення |
| `notes_app/main.py` | ми | лише опис кроку |

## Запуск

З папки `step_02_spec_review`:

```bash
pytest -q
```

```text
63 passed, 2 skipped
```

```bash
pytest --cov -q
```

```text
TOTAL     462      0     36      0   100%
Required test coverage of 100.0% reached. Total coverage: 100.00%
```

## 1. Специфікація

```python
# tests/integration/test_stats.py
def test_stats_for_olena(client, olena) -> None:
    response = client.get("/notes/stats", headers=olena)
    assert response.status_code == 200
    assert response.json() == {"total": 3, "done": 1, "open": 2}


def test_stats_follow_changes(client, olena) -> None:
    client.post("/notes", json={"title": "Нова"}, headers=olena)
    assert client.get("/notes/stats", headers=olena).json() == {"total": 4, "done": 1, "open": 3}
    client.patch("/notes/1", json={"done": True}, headers=olena)
    assert client.get("/notes/stats", headers=olena).json() == {"total": 4, "done": 2, "open": 2}


def test_stats_in_docs(client) -> None:
    schema = client.get("/openapi.json").json()
    operation = schema["paths"]["/notes/stats"]["get"]
    assert operation["summary"]
    assert operation["responses"]["200"]["content"]["application/json"]["schema"]["$ref"].endswith("/NoteStats")
```

До агента всі три червоні: `3 failed in 1.07s`. Специфікація задає **контракт**: шлях, назви полів, числа на відомих даних, що числа змінюються після запису, і назву моделі в `/docs`. Як рахувати, вона не каже: це агент вирішує сам.

## 2. Код агента

Агент B (14 ходів, 33 с, $0.38) змінив три файли. Ось головне з [`run_b.diff`](../experiment/run_b.diff):

```python
# notes_app/storage.py
def stats(self) -> NoteStats:
    """Скільки нотаток у власника: усього і виконаних — одним запитом COUNT, без читання рядків."""
    query = select(func.count(), func.count().filter(NoteRow.done)).where(NoteRow.owner_id == self.owner_id)
    total, done = self.session.execute(query).one()
    return NoteStats(total=total, done=done, open=total - done)
```

```python
# notes_app/routers/notes.py
@router.get("/stats", summary="Статистика нотаток")
def notes_stats(storage: StorageDep) -> NoteStats:
    """Скільки нотаток у поточного користувача: усього, виконаних, невиконаних. Оголошено ПЕРЕД /{note_id}."""
    log_step("ендпоінт notes_stats")
    return storage.stats()
```

Що агент зробив за правилами `CLAUDE.md`:

- SQL — у `storage.py`, з фільтром `owner_id == self.owner_id`;
- ендпоінт бере `StorageDep`, тож власник іде з токена, а без токена буде `401` (залежність `get_current_user` на всьому роутері);
- `/stats` стоїть перед `/{note_id}`;
- docstring українською, `log_step` замість `print`.

Кешу немає, і агент це пояснив: «It's a cheap count query, and with no cache nothing can go stale». Відповідь агента — англійською, хоча `CLAUDE.md` просить українську для коментарів і docstring. Сам код він написав українською: правило стосувалось коду, і в коді його виконано.

**Чого агент не зробив:** не запустив `pytest`. Папка не була довіреною, тому `allow` з `.claude/settings.json` не діяв, і кожен `pytest` вимагав дозволу, якого в `claude -p` дати нікому (див. [експеримент](../experiment/README.md)). Агент сказав це чесно: «I couldn't confirm that tests/integration/test_stats.py goes green». Перевірили ми:

```text
tests/integration/test_stats.py: 3 passed in 1.04s
```

## 3. Рецензія: що специфікація не питала

Специфікація перевіряє лише Олену. Рецензент питає: а що, коли інакше?

```python
# tests/integration/test_stats_review.py
def test_stats_only_own_notes(client, taras) -> None:
    assert client.get("/notes/stats", headers=taras).json() == {"total": 1, "done": 0, "open": 1}


def test_stats_need_token(client) -> None:
    assert client.get("/notes/stats").status_code == 401


def test_stats_new_user_zeros(client) -> None:
    client.post("/users", json={"username": "marta", "password": "marta-pass-1"})
    marta = login(client, "marta", "marta-pass-1")
    assert client.get("/notes/stats", headers=marta).json() == {"total": 0, "done": 0, "open": 0}


def test_stats_after_delete(client, olena) -> None:
    client.delete("/notes/3", headers=olena)                  # 3 — єдина виконана
    assert client.get("/notes/stats", headers=olena).json() == {"total": 2, "done": 0, "open": 2}
```

```text
4 passed
```

**Цього разу рецензія помилки не знайшла.** Код агента B правильний і на випадках, про які його не питали. Більше того, агент сам перелічив у відповіді ті самі чотири випадки як «What the tests don't check»: користувач без нотаток, чужі нотатки, запит без токена, видалення. Рецензія перетворила його список на тести.

Навіщо тоді рецензія, якщо все зелене? Щоб **наступна** зміна не зламала те, що зараз працює випадково. Перевір це мутаціями.

> **🔮 Подумай.** Хтось «спрощує» `stats()` і пише `.where(NoteRow.owner_id == 1)`: «у нас же один користувач». Скільки тестів специфікації впаде?
>
> <details><summary>Відповідь</summary>
>
> Жодного. Специфікація перевіряє лише Олену, а в Олени `owner_id = 1`. Ми зробили цю мутацію в копії кроку:
>
> ```text
> FAILED tests/integration/test_stats_review.py::test_stats_only_own_notes - As...
> FAILED tests/integration/test_stats_review.py::test_stats_new_user_zeros - As...
> 2 failed, 5 passed in 2.46s
> ```
>
> Специфікація 3 з 3 зелена, падають лише два тести рецензії: Тарас і Марта. Тест на одного користувача не відрізняє «фільтр за поточним» від «фільтр за першим».
> </details>

## 4. Мутації: хто що ловить

Три навмисні поломки в копії кроку (файли кроку не змінювались):

| Мутація | Специфікація (3) | Рецензія (4) | Покриття |
|---|---|---|---|
| `/stats` після `/{note_id}` | 2 падають (`assert 422 == 200`) | 3 падають | 100 % |
| без `.where(owner_id == …)` | 2 падають (`total: 4` замість `3`: рахує й нотатку Тараса) | 3 падають | 100 % |
| `.where(owner_id == 1)` | **0 падає** | 2 падають | 100 % |

Що видно з таблиці:

- `test_stats_in_docs` і `test_stats_need_token` не падають у жодній мутації: шлях і модель лишаються, а `401` дає роутер, а не код агента;
- покриття 100 % у всіх трьох рядках: як і в уроці 42, воно каже, що рядок **виконався**, а не що він **правильний**;
- третю поломку ловить лише рецензія.

## 5. А що з агентом A?

Агент A (19 ходів, 51 с, $0.52) отримав лише слова. Його код ([`run_a.diff`](../experiment/run_a.diff)) рахує правильно і теж стоїть перед `/{note_id}`, але поле названо `undone`:

```text
E       AssertionError: assert {'total': 3, ..., 'undone': 2} == {'total': 3, ... 1, 'open': 2}
E         Left contains 1 more item:
E         {'undone': 2}
E         Right contains 1 more item:
E         {'open': 2}
```

| Перевірка | Агент A | Агент B |
|---|---|---|
| специфікація `test_stats.py` | 1 з 3 (лише `test_stats_in_docs`) | 3 з 3 |
| рецензія `test_stats_review.py` | 1 з 4 (лише `401`) | 4 з 4 |
| `pytest --cov` з тестами кроку 1 | **99 %** — `storage.py` 48–53 і `routers/notes.py` 33–34 ніхто не виконав; поріг 100 % не пройдено | 100 % |

Тести A не дописав: створити файл у `tests/` він не зміг (`ask` у `settings.json`, а підтвердити нікому). Він виклав їх текстом у відповіді. Ми запустили їх на його коді: `5 passed`, і з ними покриття 100 %. Тобто агент A свою роботу зробив **правильно за своїм контрактом**. Просто контракт вигадав він, а не ми.

Висновок експерименту: агентові потрібні не слова, а перевірка, яку він може запустити. Специфікацію пише людина **до**, рецензію — **після**, а поріг покриття ловить код без тестів.

## Що спробувати

1. **Прогін C.** Скопіюй крок 1 у нову папку, поклади туди `tests/integration/test_stats.py` з [`../experiment/spec_test_stats.py`](../experiment/spec_test_stats.py) і запусти агента з дозволом на тести:

   ```bash
   claude -p "Зроби зеленими тести tests/integration/test_stats.py. Тести не змінюй." --setting-sources project --permission-mode acceptEdits --allowedTools "Bash(pytest *)" "Bash(python -m pytest *)" --max-budget-usd 1
   ```

   Чи запустив він тести сам? Скільки ходів і доларів це коштувало порівняно з B? Інший спосіб — відкрити `claude` у папці інтерактивно й прийняти діалог довіри: тоді спрацює `allow` з `settings.json`.
2. Допиши в специфікацію тест на Тараса й повтори мутацію `owner_id == 1`. Чи потрібна тепер рецензія для цього випадку?
3. Переставь `/stats` після `/{note_id}` і подивись `GET /notes/stats` у `/docs`: що каже `422`?
4. Дай агентові задачу «додай кеш для `/notes/stats` у Redis» з правилом з `CLAUDE.md` про ключ з `owner_id`. Який тест рецензії ти напишеш першим? (Підказка: урок 41, `test_cache_does_not_mix_users`.)

## Django ↔ FastAPI

| Що | Django + DRF | FastAPI (цей крок) |
|---|---|---|
| лічильники одним запитом | `Note.objects.filter(owner=user).aggregate(total=Count("id"), done=Count("id", filter=Q(done=True)))` | `select(func.count(), func.count().filter(NoteRow.done)).where(NoteRow.owner_id == …)` |
| ендпоінт «не про один об'єкт» | `@action(detail=False)` у `ViewSet` → `/api/notes/stats/` | `@router.get("/stats")` **перед** `/{note_id}` |
| модель відповіді | `Serializer` з трьома `IntegerField` | `class NoteStats(BaseModel)`; ім'я видно в `/docs` |
| специфікація для агента | `APITestCase` з `self.client.get(...)` і `assertEqual` | pytest-функції з фікстурами `client`, `olena` |

`Count(..., filter=Q(...))` у Django і `func.count().filter(...)` у SQLAlchemy генерують той самий SQL: `COUNT(*) FILTER (WHERE done)`. Агент B сам попередив, що для SQLite це потребує версії 3.30+.

## Документація

- Claude Code: [headless-режим `claude -p`](https://code.claude.com/docs/en/headless), [дозволи](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks).
- SQLAlchemy: [`FunctionElement.filter`](https://docs.sqlalchemy.org/en/20/core/functions.html#sqlalchemy.sql.functions.FunctionElement.filter).
- Django: [агрегація з `filter`](https://docs.djangoproject.com/en/5.2/topics/db/aggregation/#filtering-on-annotations), DRF [`@action`](https://www.django-rest-framework.org/api-guide/viewsets/#marking-extra-actions-for-routing).

## Тести

```bash
pytest -q
```

63 тести (+2 пропущені): 56 з кроку 1, 3 специфікації, 4 рецензії. Покриття — 100 %.

## У книзі

[18. Помічник: AI-агент у проєкті](https://nikoriakviktor.github.io/news_hub/notes_tutorial/18_ai_agent/) — той самий експеримент як історія.

## Далі

[Карта `notes_ai`](../README.md#далі) — що далі в уроці і в курсі.
