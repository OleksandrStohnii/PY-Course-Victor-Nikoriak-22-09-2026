# notes_ai — AI-агент у проєкті нотаток

Продовження [`notes_testing`](../../lesson_42_api_testing/notes_testing/README.md). Там API нотаток отримав тести в шарах, підміну залежностей, покриття 100 % і CI. Тут у проєкт приходить AI-агент — Claude Code. Ми налаштовуємо проєкт так, щоб агент знав правила й не міг тихо їх порушити, а потім даємо йому справжню задачу двома способами і перевіряємо, що він написав.

**Головне правило папки:** усе, що тут сказано про агента, — зі **справжніх** прогонів Claude Code. Їхні diff і відповіді лежать дослівно в [`experiment/`](experiment/README.md).

Цей файл — **карта**: обираєш крок і переходиш у його README.

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — той самий шлях як історія: розділ [18. Помічник: AI-агент у проєкті](https://nikoriakviktor.github.io/news_hub/notes_tutorial/18_ai_agent/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Як працює агент з hook](#як-працює-агент-з-hook)
- [Що показав експеримент](#що-показав-експеримент)
- [Підготовка](#підготовка)
- [Типові помилки](#типові-помилки)
- [Далі](#далі)

## Карта кроків

| Крок | Папка | Тема | Що нового |
|---|---|---|---|
| 1 | [`step_01_agent_setup/`](step_01_agent_setup/README.md) | Проєкт для агента | `CLAUDE.md` (правила), `.claude/settings.json` (`allow` / `ask` / `deny`), hook `pytest -m unit` після кожної правки, skill `/add-endpoint`, тести на hook і дозволи |
| 2 | [`step_02_spec_review/`](step_02_spec_review/README.md) | Специфікація → агент → рецензія | `GET /notes/stats`: 3 тести-специфікації **до** агента, код агента дослівно, 4 тести рецензії **після**; мутації — хто що ловить |
| — | [`experiment/`](experiment/README.md) | Справжні прогони | команди `claude -p`, diff і відповіді агентів A (слова) і B (тести), вартість, час |

```text
урок 42, крок 4            крок 1                          крок 2
тести, покриття, CI   →   CLAUDE.md, дозволи, hook,   →   специфікація → агент B → рецензія
                          skill; тести на налаштування     (агент A — лише слова: інший контракт)
```

```text
notes_ai/
├── README.md               ← ти тут: карта
├── step_01_agent_setup/    + CLAUDE.md, .claude/ (settings.json, hooks/, skills/), test_agent_setup.py
├── step_02_spec_review/    + test_stats.py (специфікація), код агента B, test_stats_review.py (рецензія)
└── experiment/             run_a.diff, run_a_answer.md, run_b.diff, run_b_answer.md, spec_test_stats.py, stderr.txt
```

## Що міняється від кроку до кроку

| Файл | Урок 42, крок 4 | Крок 1 | Крок 2 |
|---|---|---|---|
| `CLAUDE.md` | — | **новий**: команди, структура, 8 правил | = |
| `.claude/settings.json` | — | **новий**: дозволи + hook `PostToolUse` | = |
| `.claude/hooks/unit_tests.py` | — | **новий** (stdout + stderr pytest) | = |
| `.claude/skills/add-endpoint/SKILL.md` | — | **новий** | = |
| `notes_app/schemas.py` | | = | + `NoteStats` (агент) |
| `notes_app/storage.py` | | = | + `NoteStorage.stats()` (агент) |
| `notes_app/routers/notes.py` | | = | + `GET /notes/stats` (агент) |
| `tests/integration/` | | + `test_agent_setup.py` (4 тести) | + `test_stats.py` (специфікація), `test_stats_review.py` (рецензія) |
| тести | 52 + 2 пропущені | 56 + 2 | 63 + 2 |
| покриття | 100 % | 100 % | 100 % |

`=` — без змін. Порожня клітинка — як в уроці 42.

## Як працює агент з hook

```mermaid
flowchart TB
    prompt["завдання<br>слова або тести-специфікація"]
    read["агент читає CLAUDE.md,<br>код і тести"]
    edit["правка .py<br>Edit / Write"]
    hook{"hook PostToolUse:<br>pytest -m unit"}
    fix["код 2: stderr → агентові,<br>виправити"]
    done["агент: «готово»<br>+ чого тести не перевіряють"]
    spec["ми: специфікація<br>pytest tests/.../test_stats.py"]
    review["ми: рецензія<br>test_stats_review.py, --cov, мутації"]
    prompt --> read --> edit --> hook
    hook -- "код 0" --> edit
    hook -- "код 2" --> fix --> edit
    edit -. "задачу виконано" .-> done --> spec --> review
    class prompt,read step;
    class edit step;
    class hook decision;
    class fix error;
    class done warning;
    class spec,review success;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

«Готово» агента — жовте, а не зелене: це його слова. Зелене — те, що перевірили ми.

## Що показав експеримент

| | Агент A: слова | Агент B: тести |
|---|---|---|
| ходів / час / вартість | 19 / 51 с / $0.52 | 14 / 33 с / $0.38 |
| поля відповіді | `total`, `done`, **`undone`** | `total`, `done`, `open` |
| специфікація (3) | 1 | **3** |
| рецензія (4) | 1 | **4** |
| покриття з тестами кроку 1 | 99 % — поріг не пройдено | 100 % |

1. **Тест — однозначна вимога, слова — ні.** Код A рахує правильно (його власні тести з відповіді: `5 passed`), але поле названо `undone`. Контракт вигадав агент.
2. **`allow` з репозиторію не діє в недовіреній папці.** Агенти не змогли запустити `pytest`, A не зміг створити файл тестів (`ask`). `deny` і hook працювали. Обидва агенти чесно сказали, що не перевіряли.
3. **Hook зловив проміжну помилку імпорту** в обох прогонах. Але трасу помилки агентові не передав: pytest пише її в stderr, а hook брав лише stdout. Ваду знайшла рецензія наших **власних** налаштувань: виправлено на stdout + stderr, додано тест, на якому стара версія падає ([крок 1, розділ 3](step_01_agent_setup/README.md#3-hook-тести-після-кожної-правки)).
4. **Рецензія цього разу помилки не знайшла**, а агент B сам перелічив ті самі неперевірені випадки. Цінність рецензії видно в мутації `.where(owner_id == 1)`: специфікація 3 з 3 зелена, падають лише тести рецензії.
5. **Правила `CLAUDE.md` виконано:** `/stats` перед `/{note_id}` (інакше `422`), фільтр за власником, українські docstring. Відповідь B — англійською: правило стосувалось коду, не відповіді.

## Підготовка

Середовище — те саме, що для [`notes_testing`](../../lesson_42_api_testing/notes_testing/README.md#підготовка):

```bash
pip install -r step_02_spec_review/requirements.txt
```

```bash
cd step_02_spec_review
```

```bash
pytest -q
```

Тести **не** потребують Claude Code. Agent-частину (прогін C, повтор експерименту) — з Claude Code: [встановлення](https://code.claude.com/docs/en/quickstart). Прогін коштує близько пів долара.

## Типові помилки

| Що бачиш | Причина | Як виправити |
|---|---|---|
| агент пише «тести потребують дозволу», хоча `Bash(pytest *)` в `allow` | папку не довірено: `allow` з репозиторію ігнорується | відкрий `claude` у папці інтерактивно й прийми діалог довіри, або `--allowedTools "Bash(pytest *)"` |
| `claude -p` не створює файли в `tests/` | `Edit(./tests/**)` в `ask`, а в `-p` підтвердити нікому | так задумано; дай тести сам або дозволь явно |
| `GET /notes/stats` → `422`, `int_parsing`, `'input': 'stats'` | маршрут оголошено після `/{note_id}` | шлях без параметра — перед `/{note_id}` |
| hook пише «pytest -m unit впав», але без причини | помилка імпорту: траса в stderr pytest, а hook бере лише stdout (так було в першій версії) | передавай `stdout + stderr`; тест `test_hook_shows_import_error` |
| hook не запускається взагалі | `python` у `PATH` — не той, де стоїть pytest; або `matcher` не `Edit\|Write` | `which python`; тест `test_hook_green_for_py_and_silent_for_md` |
| агент «виправив» тест, щоб той пройшов | немає правила або `ask` на `tests/` | правило в `CLAUDE.md` **і** `Edit(./tests/**)` в `ask` |
| агент каже «готово», а `pytest` червоний | «готово» — його слова | завжди запускай специфікацію й рецензію сам |
| специфікація зелена, а для іншого користувача неправильно | тести лише на одного користувача | рецензія: другий користувач, новий користувач, без токена |
| покриття 100 %, а код неправильний | покриття — про виконання, не про правильність | мутації, як у кроці 2 |

## Далі

- [Урок 43, ноутбук](../note_lesson_43_ai_review.ipynb) — hook, дозволи й рецензія з ноутбука.
- [`news_hub` уроку 43](../news_hub/README.md) — **додатково**, складніше: той самий підхід на новинному агрегаторі; агент пише RSS-парсер «Української правди» за 18 тестами-специфікаціями, а рецензія знаходить помилку, яку специфікація не ловила.
- [`depression_dashboard`](../depression_dashboard/README.md) — проєкт, який **цілком** згенерував AI: рецензія коду, що виглядає правильно.
- [Урок 44 — `notes_llm`](../../lesson_44_llm_api/notes_llm/README.md): тепер AI не пише код, а працює **всередині** застосунку; промпт-інжиніринг і eval.
