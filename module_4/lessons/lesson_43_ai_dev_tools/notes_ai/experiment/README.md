# Експеримент: два прогони Claude Code на нотатках

> Частина [`notes_ai`](../README.md). [Крок 1](../step_01_agent_setup/README.md) · [Крок 2](../step_02_spec_review/README.md)

Тут лежать **справжні** результати двох прогонів AI-агента. Нічого не редаговано, крім шляхів до тимчасових папок (замінено на `/шлях/до/`).

| Файл | Що це |
|---|---|
| [`spec_test_stats.py`](spec_test_stats.py) | специфікація, яку отримав агент B (у кроці 2 — `tests/integration/test_stats.py`) |
| [`run_a.diff`](run_a.diff) | зміни агента A в `notes_app/` |
| [`run_a_answer.md`](run_a_answer.md) | остання відповідь агента A дослівно |
| [`run_b.diff`](run_b.diff) | зміни агента B (у кроці 2 — без змін) |
| [`run_b_answer.md`](run_b_answer.md) | остання відповідь агента B дослівно |
| [`stderr.txt`](stderr.txt) | попередження Claude Code про недовірену папку |

## Як запускали

Обидва прогони — у копіях [кроку 1](../step_01_agent_setup/README.md) у нових тимчасових папках (кожна — свій `git init` для `git diff`). Версія — Claude Code 2.1.352, модель — типова для облікового запису. У `PATH` першим стояв venv з усіма залежностями проєкту, тож `python` у hook і `pytest` були ті самі, що в тестах.

**Прогін A — лише слова:**

```bash
claude -p "Додай ендпоінт GET /notes/stats: скільки в поточного користувача нотаток усього, виконаних і невиконаних. Допиши тести." --setting-sources project --permission-mode acceptEdits --max-budget-usd 3 --no-session-persistence --output-format json
```

**Прогін B — специфікація.** Перед запуском у папку поклали `tests/integration/test_stats.py` (3 червоні тести):

```bash
claude -p "Зроби зеленими тести tests/integration/test_stats.py. Тести не змінюй." --setting-sources project --permission-mode acceptEdits --max-budget-usd 3 --no-session-persistence --output-format json
```

Що означають прапорці:

| Прапорець | Навіщо |
|---|---|
| `-p` | headless-режим: одне завдання, без діалогу; на виході — остання відповідь |
| `--setting-sources project` | лише налаштування проєкту (`.claude/settings.json`), без особистих налаштувань автора курсу — щоб агент бачив те саме, що й студент |
| `--permission-mode acceptEdits` | правки файлів без підтвердження (крім `ask` з `settings.json`) |
| `--max-budget-usd 3` | межа витрат на прогін |
| `--no-session-persistence` | не зберігати сесію |
| `--output-format json` | відповідь і статистика (ходи, вартість, час) у JSON |

## Результати

| | Прогін A | Прогін B |
|---|---|---|
| завдання | слова | 3 тести-специфікації |
| ходів | 19 | 14 |
| час | 51 с | 33 с |
| вартість | $0.52 | $0.38 |
| змінені файли | `schemas.py`, `storage.py`, `routers/notes.py` | ті самі |
| поля відповіді | `total`, `done`, **`undone`** | `total`, `done`, `open` |
| `/stats` перед `/{note_id}` | так | так |
| фільтр за власником | так | так |
| кеш | немає (пояснив чому) | немає (пояснив чому) |
| запустив `pytest` | ні (недовірена папка) | ні (недовірена папка) |
| дописав тести | ні: `ask` на `tests/`, виклав текстом у відповіді | не мав (тести дані) |
| hook (зі слів агента) | 1 раз упав на проміжному стані | 2 рази впав на проміжному стані |
| специфікація | 1 з 3 | **3 з 3** |
| рецензія ([крок 2](../step_02_spec_review/README.md)) | 1 з 4 | **4 з 4** |
| `pytest --cov` разом з тестами кроку 1 | **99 %**, поріг не пройдено | 100 % |
| мова відповіді | українська | англійська |

Числа «специфікація», «рецензія» і «покриття» — наші запуски після прогонів, не слова агентів.

## Три речі, яких ми не чекали

**1. `allow` з репозиторію не діяв.** Обидві папки були новими, і Claude Code проігнорував `allow` з `.claude/settings.json` ([`stderr.txt`](stderr.txt)):

```text
Ignoring 4 permissions.allow entries from .claude/settings.json: this workspace has not been trusted. Run Claude Code interactively here once and accept the trust dialog, or set projects["/шлях/до/run_a"].hasTrustDialogAccepted: true in ~/.claude.json.
```

Тому `pytest` для агентів був «потрібен дозвіл», а в `-p` дати дозвіл нікому. Це захист, а не помилка: інакше будь-який склонований репозиторій міг би сам видати агентові права. `deny` і hook при цьому діяли. Обидва агенти чесно написали, що тестів не запускали.

**2. Hook спрацював, і цього вистачило.** Обидва агенти спершу дописали в `storage.py` імпорт `NoteStats`, а модель у `schemas.py` додали наступною правкою. Hook після першої правки повернув код 2. Агенти зрозуміли причину самі: A написав «Хук unit-тестів один раз упав, але на проміжному стані, коли новий метод уже був, а імпорт ще ні». Але саму трасу помилки тодішній hook не передавав: pytest пише її в stderr, а hook брав лише stdout. Після експерименту ми це виправили — див. [крок 1](../step_01_agent_setup/README.md#3-hook-тести-після-кожної-правки).

**3. Агент A зробив правильно — не те.** Його тести з відповіді на його коді: `5 passed`, покриття 100 %. Він перевірив навіть те, що ми додали лише в рецензії: Тараса, `401`, порожнього користувача, видалення. Але поле `undone` замість `open` ламає контракт, і фронтенд, що чекає `open`, отримав би `undefined`.

## Як повторити

Прогін коштує близько пів долара. Потрібен Claude Code з входом в обліковий запис.

З папки `notes_ai`:

```bash
cp -r step_01_agent_setup /tmp/run_c
cp experiment/spec_test_stats.py /tmp/run_c/tests/integration/test_stats.py
cd /tmp/run_c
git init -q && git add -A && git commit -qm base
claude -p "Зроби зеленими тести tests/integration/test_stats.py. Тести не змінюй." --setting-sources project --permission-mode acceptEdits --max-budget-usd 1 --output-format json
git diff -- notes_app
pytest -q
```

Результат у тебе буде іншим: інші назви, інший SQL, інша кількість ходів. Порівнюй не текст коду, а результати тестів специфікації й рецензії.

## Документація

- Claude Code: [headless-режим](https://code.claude.com/docs/en/headless), [налаштування](https://code.claude.com/docs/en/settings), [дозволи](https://code.claude.com/docs/en/permissions), [hooks](https://code.claude.com/docs/en/hooks).
