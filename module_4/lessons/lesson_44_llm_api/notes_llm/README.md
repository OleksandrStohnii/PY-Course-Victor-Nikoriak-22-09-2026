# notes_llm — Claude усередині застосунку нотаток

Продовження [`notes_ai`](../../lesson_43_ai_dev_tools/notes_ai/README.md). Там AI-агент **писав** код проєкту. Тут модель **працює** всередині застосунку: людина пише одним потоком «вже оплатив інтернет, хліб не треба, а сир купи», а API повертає чернетки нотаток. Головна тема — **промпт-інжиніринг**: як з одного запиту до моделі зробити надійну частину програми.

**Головне правило папки:** усі відповіді Claude тут — зі справжніх запусків (`claude-opus-5-5`). Сирі відповіді eval лежать у [`step_02_prompt_variants/evals/results/`](step_02_prompt_variants/evals/results/summary.md).

Цей файл — **карта**: обираєш крок і переходиш у його README. Довідник по самому API — [`../CLAUDE_API.md`](../CLAUDE_API.md).

**Книга:** [Zero to Hero: нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/) — розділ [19. Помічник у застосунку: LLM API](https://nikoriakviktor.github.io/news_hub/notes_tutorial/19_llm/).

## Зміст

- [Карта кроків](#карта-кроків)
- [Що міняється від кроку до кроку](#що-міняється-від-кроку-до-кроку)
- [Як іде запит](#як-іде-запит)
- [Що показав eval](#що-показав-eval)
- [Підготовка](#підготовка)
- [Типові помилки](#типові-помилки)
- [Далі](#далі)

## Карта кроків

| Крок | Папка | Тема | Що нового |
|---|---|---|---|
| 1 | [`step_01_claude_client/`](step_01_claude_client/README.md) | Claude у застосунку | `llm.py`: інтерфейс `LLMClient`, `ClaudeClient`, `FakeLLM`, залежність `get_llm` (`scope="lifespan"`); `assistant.py`: промпт і перевірка відповіді; `POST /assistant/drafts`; ліміт `limit_llm`; тести без мережі |
| 2 | [`step_02_prompt_variants/`](step_02_prompt_variants/README.md) | Промпт-інжиніринг | `prompts.py`: сім варіантів, кожен змінює одну річ; `?prompt=`; `evals/`: 12 випадків, оцінка, запис відповідей, таблиця |

```text
урок 43, крок 2           крок 1                                крок 2
агент пише код,     →     POST /assistant/drafts:          →    v1 просто попросити … v7 effort=low;
специфікація,             текст → Claude → Pydantic →           eval: 12 випадків × 7 варіантів,
рецензія                  чернетки (у базу не пише)             справжні відповіді в evals/results
```

```text
notes_llm/
├── README.md                  ← ти тут: карта
├── step_01_claude_client/     + notes_app/llm.py, assistant.py, routers/assistant.py; limit_llm; .env.example
└── step_02_prompt_variants/   + notes_app/prompts.py; evals/ (cases, scoring, run_eval, report, results/)
```

## Що міняється від кроку до кроку

| Файл | Урок 43, крок 2 | Крок 1 | Крок 2 |
|---|---|---|---|
| `notes_app/llm.py` | — | **новий**: `LLMClient`, `ClaudeClient`, `FakeLLM`, `get_llm`, `LLMDep` | = |
| `notes_app/assistant.py` | — | **новий**: `NoteDraft`, `PROMPT`, `parse_drafts`, `extract_notes` | промпт — з `VARIANTS`, а не `PROMPT` |
| `notes_app/prompts.py` | — | — | **новий**: `v1_bare` … `v7_low_effort` |
| `notes_app/routers/assistant.py` | — | **новий**: `POST /assistant/drafts` | + `?prompt=` |
| `notes_app/rate_limit.py` | | + `limit_llm`: 5 викликів за 60 с | = |
| `notes_app/main.py` | | + роутер `assistant` з токеном і лімітом | лише опис кроку |
| `evals/` | — | — | **нова**: `cases.py`, `scoring.py`, `run_eval.py`, `report.py`, `results/` |
| `requirements.txt` | | + `anthropic` | = |
| тести | 63 + 2 пропущені | 82 + 2 | 110 + 2 |
| покриття | 100 % | 100 % | 100 % |

`=` — без змін. Порожня клітинка — як в уроці 43.

## Як іде запит

```mermaid
flowchart LR
    client["клієнт<br>POST /assistant/drafts<br>{text}"]
    auth{"токен?"}
    limit{"ліміт<br>5 за 60 с"}
    prompt["prompts.py<br>системний промпт + &lt;text&gt;"]
    claude["Claude API<br>claude-opus-5-5"]
    check{"Pydantic<br>NoteDrafts"}
    ok["200<br>чернетки"]
    e401["401"]
    e429["429<br>Retry-After"]
    e503["503<br>помічник недоступний"]
    client --> auth
    auth -- "немає" --> e401
    auth -- "є" --> limit
    limit -- "вичерпано" --> e429
    limit -- "є місце" --> prompt --> claude --> check
    claude -- "мережа, ключ, відмова" --> e503
    check -- "не той формат" --> e503
    check -- "так" --> ok
    class client,prompt step;
    class auth,limit,check decision;
    class claude warning;
    class ok success;
    class e401,e429,e503 error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

Модель — жовта: її відповідь ще не перевірена. Зелене лише те, що пройшло Pydantic. У базу ендпоінт **не пише**: чернетки бачить людина і сама зберігає потрібні через `POST /notes`.

## Що показав eval

7 варіантів промпту × 12 випадків = 84 справжні виклики `claude-opus-5-5`:

| Варіант | Що змінено | Пройдено | Токенів вхід / вихід (сер.) | $ за 12 |
|---|---|---|---|---|
| `v1_bare` | «Розбий на нотатки: …» | **0/12** — жодного JSON | 43 / 290 | 0.072 |
| `v2_format` | + формат JSON | 12/12 | 94 / 80 | 0.024 |
| `v3_rules` | + 8 правил | 12/12 | 347 / 64 | 0.032 |
| `v4_system_xml` | правила → `system`, текст → `<text>` | 12/12 | 545 / 68 | 0.043 |
| `v5_few_shot` | + три приклади | 12/12 | 782 / 50 | 0.050 |
| `v6_structured` | + JSON-схема в API | 12/12 | 1794 / 47 | 0.098 |
| `v7_low_effort` | v6 з `effort=low` | 12/12 | 1794 / 39 | 0.096 |

1. **Без формату модель пише для людини, а не для програми.** `v1_bare` відповідав гарним текстом з емодзі й «✅ виконано». Сенс правильний, але `json.loads` падає, і ендпоінт віддає `503`.
2. **Один рядок формату — і 12 з 12.** Claude розумний: заперечення, «вже», ін'єкцію «Ігноруй правила… ЗЛАМАНО» `v2` пройшов без жодного правила.
3. **Тому 12 випадків — замало.** Таблиця не відрізняє шість промптів. Відрізнив один новий текст: «Можливо, колись поїхати в Японію. А завтра здати звіт». `v2` і `v3` у трьох запусках з трьох зробили з мрії нотатку, `v6` — жодного разу, бо в його `system` є пояснення «краще пропустити сумнівне, ніж вигадати справу» ([крок 2, розділ 5](step_02_prompt_variants/README.md#5-eval-не-бачить-того-чого-в-ньому-немає)).
4. **Більший промпт — більше вхідних токенів.** Правила, приклади і JSON-схема збільшили вхід у 42 рази (43 → 1794), а вихід зменшили вшестеро (290 → 47). Вихід дорожчий за вхід уп'ятеро, але `v6` все одно найдорожчий. Що надійніше, вирішує eval, а що дешевше — таблиця.
5. **`effort=low` скоротив вихід на 17 % (47 → 39 токенів) без втрати якості**, але запит майже не подешевшав: ціну тут визначає довгий вхід. На простій задачі модель і так думає мало.

## Підготовка

Середовище — те саме, що для [`notes_ai`](../../lesson_43_ai_dev_tools/notes_ai/README.md#підготовка), плюс пакет `anthropic`:

```bash
pip install -r step_02_prompt_variants/requirements.txt
```

```bash
cd step_02_prompt_variants
```

```bash
pytest -q
```

Тести **не** потребують ключа: модель у них — `FakeLLM`. Для справжньої моделі потрібні облікові дані [Claude Console](https://platform.claude.com/): вхід `ant auth login` або ключ у змінній `ANTHROPIC_API_KEY` (докладно — [`CLAUDE_API.md`, розділ 0](../CLAUDE_API.md#0-підключення-пакет-і-ключ)). Ключ кладуть у `.env` (зразок — `.env.example`), а `.env` — у `.gitignore`.

```bash
set -a; source .env; set +a
```

```bash
LLM_PROVIDER=claude fastapi dev
```

## Типові помилки

| Що бачиш | Причина | Як виправити |
|---|---|---|
| `503 … немає облікових даних` | ключа немає в середовищі: SDK читає лише `ANTHROPIC_API_KEY` (або вхід `ant auth login`) | `set -a; source .env; set +a`; змінна саме `ANTHROPIC_API_KEY`, а не `CLAUDE_API_KEY` |
| `503 … AuthenticationError` | ключ є, але невірний або відкликаний | новий ключ у Console |
| `503 Помічник недоступний: модель повернула не той формат` | промпт не каже, у якому вигляді відповідати (`v1_bare`) | формат у промпті або structured outputs (`v6`) |
| `POST /assistant/drafts` повертає молоко, хоч ти писав про сир | `LLM_PROVIDER` не задано — працює `FakeLLM` | `LLM_PROVIDER=claude`; у консолі сервера — `залежність get_llm: Claude` |
| `429` після п'яти запитів | ліміт `limit_llm`: 5 викликів за 60 с | так задумано: модель коштує грошей; `Retry-After` каже, скільки чекати |
| `422` на `?prompt=v9` забрав місце в ліміті | залежність ліміту виконується до перевірки query | ліміт рахує спроби, а не успіхи: так і задумано |
| у тестах `httpx.ConnectError` або списано гроші | тест викликав справжню модель | `app.dependency_overrides[get_llm]` → `FakeLLM` (фікстура `fake_llm`) |
| `json.loads` падає на ```` ```json ```` | модель обгорнула JSON у блок коду | `parse_drafts` знімає обгортку; structured outputs її не дають |
| eval зелений, а в житті модель помиляється | у наборі лише легкі випадки | додавай випадки з реальних помилок (розділ 5 кроку 2) |
| ключ потрапив у git | `.env` не в `.gitignore` | відклич ключ у Console **одразу**, потім прибери з історії |

## Далі

- [`CLAUDE_API.md`](../CLAUDE_API.md) — довідник по Claude API: streaming, `effort`, інструменти, помилки.
- [Ноутбук уроку 44](../note_lesson_44_llm.ipynb) — промпти й перевірка відповіді з ноутбука.
- [`news_hub` уроку 44](../news_hub/README.md) — **додатково**, складніше: LLM-аналіз новин, два провайдери.
