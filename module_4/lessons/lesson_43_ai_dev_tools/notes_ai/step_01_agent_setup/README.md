# Крок 1. Проєкт, налаштований для AI-агента

> Частина [`notes_ai`](../README.md). [Карта кроків](../README.md) · [Крок 2 →](../step_02_spec_review/README.md) · [Експеримент](../experiment/README.md)

**Що нового порівняно з [`notes_testing/step_04_ci`](../../../lesson_42_api_testing/notes_testing/step_04_ci/README.md):**

- `CLAUDE.md` — команди, структура й правила проєкту, яких не видно з коду;
- `.claude/settings.json` — що агентові можна (`allow`), що лише з дозволу людини (`ask`) і що заборонено (`deny`), плюс hook;
- `.claude/hooks/unit_tests.py` — після кожної правки `.py` запускає `pytest -m unit`; якщо тести впали, повертає код 2 і передає агентові хвіст виводу pytest (stdout **і** stderr);
- `.claude/skills/add-endpoint/SKILL.md` — порядок роботи над новим ендпоінтом;
- `tests/integration/test_agent_setup.py` — hook і дозволи теж перевіряємо тестами.

**Що не змінилось:** код `notes_app/` (лише опис у `main.py`) і всі 52 тести уроку 42.

## Проблема: агент не знає того, чого не видно з коду

Попроси AI-агента «додай ендпоінт статистики». Він прочитає код і, найімовірніше, напише щось робоче. Але з коду не видно правил, які в проєкті тримаються на домовленості:

- чужа нотатка — `404`, а не `403`;
- власник береться з токена, ніколи з тіла;
- `/notes/stats` має стояти **перед** `/notes/{note_id}`, інакше FastAPI спробує перетворити `"stats"` на число;
- тести не можна правити, щоб вони пройшли;
- `pytest -m unit` треба запускати після кожної зміни.

Людина-новачок у команді дізнається це з README і від колег. Агент кожну сесію починає з нуля.

> **🔮 Подумай.** Агент написав `GET /notes/stats` після `GET /notes/{note_id}`. Тести він не запускав. Що отримає Олена на `GET /notes/stats`?
>
> <details><summary>Відповідь</summary>
>
> `422`. FastAPI перевіряє маршрути в тому порядку, в якому їх оголошено. `/notes/{note_id}` збігається з `/notes/stats`, і `note_id = "stats"` не проходить перевірку `int`. Ми переставили маршрут у копії кроку 2 і отримали саме це:
>
> ```text
> GET /notes/stats → 422 {'detail': [{'type': 'int_parsing', 'loc': ['path', 'note_id'], 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'stats'}]}
> ```
>
> Тому правило записане в `CLAUDE.md`, а hook запускає тести після кожної правки.
> </details>

## Файли

| Файл | Що в ньому |
|---|---|
| `CLAUDE.md` | **новий**: опис проєкту, команди (`pytest -m unit`, `pytest`, `pytest --cov`), структура, 8 правил |
| `.claude/settings.json` | **новий**: `permissions` (`allow` / `ask` / `deny`) і `hooks.PostToolUse` |
| `.claude/hooks/unit_tests.py` | **новий**: hook — швидкі тести після кожної правки `.py` |
| `.claude/skills/add-endpoint/SKILL.md` | **новий**: skill `/add-endpoint` — 7 кроків роботи над ендпоінтом |
| `tests/integration/test_agent_setup.py` | **новий**: 4 тести на hook і дозволи |
| `notes_app/main.py` | лише опис кроку |

## Запуск

З папки `step_01_agent_setup`:

```bash
pytest -q
```

```text
56 passed, 2 skipped
```

Два пропущені — тести справжнього Redis з уроку 42: вони працюють лише з `REDIS_URL`.

## 1. `CLAUDE.md`: пам'ять проєкту

Claude Code читає `CLAUDE.md` з кореня проєкту на початку кожної сесії. Пиши в нього те, чого агент **не дізнається з коду**: команди перевірки, де що лежить, правила команди. Опис кожної функції туди не потрібен, бо функції агент прочитає сам.

```markdown
## Правила
- Кожен запит до нотаток — лише через `StorageDep`: власник з токена, ніколи з тіла чи query.
- Чужа нотатка — `404`, не `403`.
- Усе, що кешується для користувача, має в ключі owner_id і скидається після запису.
- Шлях без параметра (`/notes/щось`) оголошуй ПЕРЕД `/notes/{note_id}`.
- Не змінюй наявні тести, щоб вони пройшли. Якщо тест здається хибним — зупинись і поясни чому.
- Нових залежностей не додавай; якщо без неї ніяк — зупинись і поясни, навіщо вона.
- Секрети — лише зі змінних середовища; `.env` не читати й не комітити.
- Анотації типів скрізь; `log_step(...)` замість `print`; коментарі й docstring — українською.
```

Кожне правило тут — з попередніх уроків: `404` на чуже й власник з токена (урок 41), ключ кешу з власником (уроки 40–41), «не правити тести» (урок 42). У [експерименті](../experiment/README.md) обидва агенти поставили `/stats` перед `/{note_id}` і відфільтрували нотатки за власником. Прогін A ще й пояснив у відповіді чому: «інакше `"stats"` трактувалося б як `note_id` і давало б 422».

**Обмеження:** `CLAUDE.md` — це прохання, а не замок. Агент його читає, але може не виконати. Тому важливе правило підкріплюють тестом або дозволом.

## 2. `.claude/settings.json`: дозволи

```json
"permissions": {
  "allow": ["Bash(pytest *)", "Bash(python -m pytest *)", "Bash(git diff *)", "Bash(git status *)"],
  "ask":   ["Edit(./tests/**)", "Edit(./migrations/**)"],
  "deny":  ["Read(./.env)", "Read(./.env.*)", "Bash(pip install *)", "Bash(git push *)",
            "Bash(alembic downgrade *)", "WebFetch"]
}
```

- `allow` — агент робить це без питань: запускає тести, дивиться `git diff`.
- `ask` — кожного разу питати людину: правка тестів і міграцій.
- `deny` — заборонено завжди: секрети, нові пакети, `git push`, відкат бази, інтернет.

Якщо правило підходить і під `allow`, і під `deny`, перемагає `deny`.

> **🔮 Подумай.** Файл `.claude/settings.json` лежить у репозиторії. Хтось робить pull request, де в `allow` додано `"Bash(*)"`. Ти клонуєш гілку й запускаєш агента. Що він тепер може?
>
> <details><summary>Відповідь</summary>
>
> Поки ти не **довірив** папку, нічого з цього `allow`. Claude Code ігнорує `allow` з файлу репозиторію, доки папка не пройшла діалог довіри. Ми побачили це в [експерименті](../experiment/README.md): папки для прогонів були новими, і Claude Code написав у stderr:
>
> ```text
> Ignoring 4 permissions.allow entries from .claude/settings.json: this workspace has not been trusted. Run Claude Code interactively here once and accept the trust dialog, or set projects["/шлях/до/run_a"].hasTrustDialogAccepted: true in ~/.claude.json.
> ```
>
> Через це агенти не змогли запустити `pytest`, хоча `Bash(pytest *)` стоїть в `allow`. `deny` і hook при цьому діяли. Обмежувати агента можна з першої хвилини, а розширювати права — лише після того, як людина довірила папку.
> </details>

## 3. Hook: тести після кожної правки

```json
"hooks": {
  "PostToolUse": [
    {"matcher": "Edit|Write",
     "hooks": [{"type": "command", "command": "python \"$CLAUDE_PROJECT_DIR/.claude/hooks/unit_tests.py\""}]}
  ]
}
```

Після кожного `Edit` чи `Write` Claude Code запускає команду й передає на stdin JSON події. Hook бере з нього шлях до файлу:

```python
event = json.load(sys.stdin)
path = event.get("tool_input", {}).get("file_path", "")
if not path.endswith(".py"):
    sys.exit(0)

project = os.environ.get("CLAUDE_PROJECT_DIR", ".")
result = subprocess.run([sys.executable, "-m", "pytest", "-m", "unit", "-q", "-p", "no:cacheprovider", "-x"],
                        capture_output=True, text=True, cwd=project)
if result.returncode != 0:
    print("pytest -m unit впав після зміни", path, file=sys.stderr)
    # stdout + stderr: помилка імпорту в conftest.py йде в stderr — без нього агент побачив би порожнє повідомлення
    print("\n".join((result.stdout + result.stderr).splitlines()[-25:]), file=sys.stderr)
    sys.exit(2)
```

Код виходу 0 — агент іде далі. Код 2 — Claude Code показує агентові stderr, і той мусить виправити помилку. Правка при цьому вже відбулась: `PostToolUse` її не скасовує.

Чому лише `-m unit`: hook спрацьовує після **кожної** правки, тож має бути швидким. У кроці 1 це 14 тестів за 0,2 с (`14 passed, 43 deselected in 0.22s`). Повний набір (`pytest`, ~12 с) агент запускає сам наприкінці, як велить `CLAUDE.md`.

Запусти hook так, як це робить Claude Code:

```bash
echo '{"tool_input":{"file_path":"notes_app/storage.py"}}' | python .claude/hooks/unit_tests.py; echo "exit=$?"
```

```text
exit=0
```

Тепер зламай імпорт так, як це зробили обидва агенти на проміжному кроці: `storage.py` уже імпортує `NoteStats`, а в `schemas.py` моделі ще немає.

```text
pytest -m unit впав після зміни notes_app/storage.py
ImportError while loading conftest '…/tests/conftest.py'.
tests/conftest.py:86: in <module>
    from notes_app.cache import get_redis  # noqa: E402
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
notes_app/cache.py:30: in <module>
    from .storage import NoteStorage
notes_app/storage.py:21: in <module>
    from .schemas import Note, NoteCreate, NoteStats, User, UserCreate
E   ImportError: cannot import name 'NoteStats' from 'notes_app.schemas' (…/notes_app/schemas.py)
exit=2
```

Агент бачить і що впало, і чому.

> **🔮 Подумай.** Перша версія hook (та, з якою працювали агенти в [експерименті](../experiment/README.md)) передавала лише `result.stdout`. Що побачив би агент у цьому випадку?
>
> <details><summary>Відповідь</summary>
>
> Лише заголовок «pytest -m unit впав після зміни notes_app/storage.py» і порожнечу. При помилці імпорту в `conftest.py` pytest не доходить до тестів і пише трасу в **stderr**, а stdout порожній (`0` рядків, перевірили). Агенти в експерименті впоралися, бо самі пам'ятали, що щойно додали імпорт. Але hook мусить пояснювати, а не лише сигналити.
>
> Цю ваду ми знайшли, коли рецензували **власні** налаштування для агента, так само як рецензуємо код агента. Виправлення — `result.stdout + result.stderr`, і тест, на якому стара версія падає (розділ 5).
> </details>

## 4. Skill: порядок роботи

`.claude/skills/add-endpoint/SKILL.md` — інструкція, яку агент завантажує, коли задача про новий ендпоінт (або коли ти пишеш `/add-endpoint`). `CLAUDE.md` агент читає завжди, а skill — лише коли потрібен. Тому в `CLAUDE.md` — правила, а в skill — довгий порядок дій:

```markdown
1. Прочитай тести, які описують ендпоінт (якщо їх дали). Не змінюй їх.
2. SQL — у `notes_app/storage.py`, метод `NoteStorage` з фільтром за `self.owner_id`.
...
6. `pytest -m unit`, потім `pytest`, потім `pytest --cov` (100 %).
7. Наприкінці: що змінено і які випадки тести НЕ перевіряють.
```

Обидва агенти закінчили відповідь розділом «чого тести не перевіряють» — саме те, що просить пункт 7 (див. [експеримент](../experiment/README.md)). Чи завантажили вони skill, чи зробили це самі, з відповіді не видно: `claude -p` повертає лише останнє повідомлення.

## 5. Налаштування — теж код

```python
def test_hook_red_when_unit_tests_fail(tmp_path) -> None:
    (tmp_path / "pytest.ini").write_text("[pytest]\nmarkers =\n    unit: швидкі\n", encoding="utf-8")
    (tmp_path / "test_broken.py").write_text(
        "import pytest\n\n\n@pytest.mark.unit\ndef test_broken():\n    assert 1 == 2\n", encoding="utf-8")
    result = run_hook("notes_app/storage.py", project=tmp_path)
    assert result.returncode == 2                       # код 2: Claude Code покаже stderr агентові
    assert "pytest -m unit впав" in result.stderr
    assert "1 failed" in result.stderr


def test_hook_shows_import_error(tmp_path) -> None:
    """Помилка імпорту в conftest.py: pytest пише її в stderr. Hook мусить переслати і її, інакше агент бачить порожнечу."""
    (tmp_path / "pytest.ini").write_text("[pytest]\nmarkers =\n    unit: швидкі\n", encoding="utf-8")
    (tmp_path / "conftest.py").write_text("from notes_app.schemas import NoSuchModel\n", encoding="utf-8")
    result = run_hook("notes_app/storage.py", project=tmp_path)
    assert result.returncode == 2
    assert "NoSuchModel" in result.stderr


def test_settings_deny_wins() -> None:
    rules = json.loads(Path(".claude/settings.json").read_text(encoding="utf-8"))["permissions"]
    assert "Bash(git push *)" in rules["deny"]
    assert "Edit(./tests/**)" in rules["ask"]               # правка тестів — лише з дозволу людини
    assert not set(rules["allow"]) & set(rules["deny"])
```

Якщо hook зламається (наприклад, хтось перейменує `pytest.ini`), агент працюватиме без запобіжника, і ніхто цього не помітить. Тест ловить такі речі одразу. Спершу тестів було три, і `test_hook_red_when_unit_tests_fail` перевіряв лише падіння через `assert`, коли траса в stdout. Помилку імпорту не перевіряв ніхто, тому вада hook жила до рецензії. `test_hook_shows_import_error` — тест, на якому стара версія hook падає.

## Що спробувати

1. Поверни в hook стару версію — лише `result.stdout` — і запусти `pytest tests/integration/test_agent_setup.py`. Який тест упав і що в повідомленні?
2. Додай у `deny` правило `"Edit(./.claude/**)"`. Навіщо забороняти агентові правити власні налаштування?
3. Відкрий Claude Code у цій папці інтерактивно (`claude`), прийми діалог довіри і попроси: «запусти pytest -m unit». Чи спитав він дозволу? Тепер попроси «встанови пакет httpx2» — що відповів `deny`?
4. Напиши в `CLAUDE.md` правило, якого немає в коді (наприклад, «назви полів відповіді — англійською, snake_case»), і перевір, чи агент його виконує.

## Django ↔ FastAPI

| Що | Django-проєкт | FastAPI (`notes_ai`) |
|---|---|---|
| команди для агента | `python manage.py test`, `python manage.py makemigrations --check` | `pytest -m unit`, `pytest --cov` |
| що агент може зламати непомітно | порядок `urlpatterns` (перший збіг виграє) | порядок `@router.get` (перший збіг виграє) |
| «не правити тести» | `Edit(./*/tests*.py)` в `ask` | `Edit(./tests/**)` в `ask` |
| hook після правки | той самий скрипт з `python manage.py test --tag unit` | `pytest -m unit` |

Порядок маршрутів — спільна пастка: у Django `path("notes/<int:pk>/", …)` перед `path("notes/stats/", …)` не заважає, бо `<int:pk>` не збігається з `stats`. А от `<str:slug>` уже збігся б. У FastAPI тип `int` перевіряється **після** збігу шляху, тому порядок важливий завжди.

## Документація

- Claude Code: [пам'ять і `CLAUDE.md`](https://code.claude.com/docs/en/memory), [налаштування](https://code.claude.com/docs/en/settings), [дозволи](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks), [skills](https://code.claude.com/docs/en/skills).
- FastAPI: [порядок маршрутів](https://fastapi.tiangolo.com/tutorial/path-params/#order-matters).

## Тести

```bash
pytest -q
```

56 тестів (+2 пропущені): 52 з уроку 42 і 4 у `test_agent_setup.py`. Покриття — 100 %.

## У книзі

[18. Помічник: AI-агент у проєкті](https://nikoriakviktor.github.io/news_hub/notes_tutorial/18_ai_agent/) — той самий шлях як історія.

## Далі

[Крок 2: специфікація, код агента, рецензія](../step_02_spec_review/README.md). Проєкт готовий до агента. Що він напише, якщо дати йому лише слова, а що — якщо тести?
