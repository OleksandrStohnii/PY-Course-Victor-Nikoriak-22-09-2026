# Крок 1. Claude у застосунку: текст → чернетки нотаток

> Частина [`notes_llm`](../README.md). [Карта кроків](../README.md) · [Крок 2 →](../step_02_prompt_variants/README.md) · [Довідник Claude API](../../CLAUDE_API.md)

**Що нового порівняно з [`notes_ai/step_02_spec_review`](../../../lesson_43_ai_dev_tools/notes_ai/step_02_spec_review/README.md):**

- `notes_app/llm.py` — модель за одним інтерфейсом `LLMClient`: `ClaudeClient` (справжня) і `FakeLLM` (тести, запуск без ключа); залежність `get_llm`;
- `notes_app/assistant.py` — промпт, моделі `NoteDraft` / `NoteDrafts`, перевірка відповіді `parse_drafts`;
- `notes_app/routers/assistant.py` — `POST /assistant/drafts`;
- `notes_app/rate_limit.py` — `limit_llm`: не більше 5 викликів моделі за 60 с;
- `.env.example`, `anthropic` у `requirements.txt`;
- тести: `tests/unit/test_llm.py`, `tests/unit/test_assistant.py`, `tests/integration/test_assistant_api.py`.

**Що не змінилось:** нотатки, користувачі, вхід, кеш, `/notes/stats` і всі 63 тести уроку 43.

## Проблема: людина не пише нотатки по одній

Олена ввечері пише в застосунок як думає: «Вже оплатив інтернет. Хліб купувати не треба, а сир купи. І в суботу подзвонити бабусі». Форма «назва + галочка» для цього незручна: треба самій розбити текст на три нотатки, відкинути хліб і поставити галочку інтернету.

Розібрати такий текст кодом важко: `split(".")` не знає, що «не треба» — це не справа, а «вже» — це виконане. А мовна модель це вміє. Значить, у застосунку з'являється новий «сервіс» — модель, до якої ходять по HTTP, як до бази чи Redis.

> **🔮 Подумай.** Модель повернула три нотатки. Зберегти їх одразу в базу?
>
> <details><summary>Відповідь</summary>
>
> Ні. Модель помиляється, і помиляється впевнено. Ендпоінт повертає **чернетки**: людина бачить їх і сама зберігає потрібні через звичайний `POST /notes`. Так помилка моделі коштує один клік, а не зіпсовані дані.
> </details>

## Файли

| Файл | Що в ньому | Аналогія |
|---|---|---|
| `notes_app/llm.py` | `LLMClient` (Protocol), `ClaudeClient`, `FakeLLM`, `get_llm`, `LLMDep` | як `storage.py`: ховає, **хто** відповідає |
| `notes_app/assistant.py` | `PROMPT`, `NoteDraft`, `NoteDrafts`, `parse_drafts`, `extract_notes` | бізнес-логіка, як сервіс у Django |
| `notes_app/routers/assistant.py` | `POST /assistant/drafts` | лише HTTP: вхід, виклик, `503` |
| `notes_app/rate_limit.py` | + `limit_llm` | той самий `RateLimiter`, що для входу (урок 40) |
| `notes_app/main.py` | роутер `assistant` з `get_current_user` і `limit_llm` | `permission_classes` + `throttle_classes` у DRF |

## Запуск

З папки `step_01_claude_client`:

```bash
pytest -q
```

```text
82 passed, 2 skipped
```

```bash
pytest --cov -q
```

```text
TOTAL     582      0     54      0   100%
Required test coverage of 100.0% reached. Total coverage: 100.00%
```

Тести модель не викликають. Справжню модель вмикає змінна `LLM_PROVIDER=claude` (ключ — у `.env`, див. [підготовку](../README.md#підготовка)):

```bash
LLM_PROVIDER=claude fastapi dev
```

## 1. Модель за інтерфейсом

Ендпоінтові байдуже, хто відповідає: Claude, інша модель чи заготовка в тесті. Йому потрібен один метод:

```python
# notes_app/llm.py
class LLMClient(Protocol):
    """Усе, що потрібно застосунку від моделі. ClaudeClient і FakeLLM мають саме цей метод."""

    def complete(self, *, messages: list[dict], system: str | None = None,
                 schema: type[BaseModel] | None = None, effort: str | None = None) -> LLMReply: ...
```

`ClaudeClient` робить справжній запит через офіційний пакет `anthropic`:

```python
self._client = anthropic.Anthropic(timeout=timeout, max_retries=2)
...
response = self._client.beta.messages.create(
    model=self.model, max_tokens=self.max_tokens, messages=messages,
    betas=["server-side-fallback-2026-07-01"], fallbacks="default", **extra,
)
```

- `max_retries=2` — пакет сам повторить запит при `429` і `5xx`, свій цикл повторів не потрібен;
- `fallbacks="default"` — якщо модель відмовиться відповідати, API сам спробує запасну модель;
- `output_config={"effort": ...}` — **завжди явно** (`LLM_EFFORT`, за замовчуванням `medium`): типове значення в різних моделях різне, тож на нього не покладаються;
- після відповіді перевіряємо `stop_reason`: `refusal` і `max_tokens` — це `LLMError`, а не «порожня відповідь»;
- будь-який збій (мережа, ключ, ліміт) стає `LLMError`, а ендпоінт перетворює його на `503`.

Який клієнт дати застосунку, вирішує залежність. Клієнт один на весь час роботи сервера, як engine бази:

```python
def get_llm() -> Iterator[LLMClient]:
    provider = os.environ.get("LLM_PROVIDER", "fake")
    if provider == "claude":
        client = ClaudeClient(model=os.environ.get("ANTHROPIC_MODEL", DEFAULT_MODEL))
        try:
            yield client
        finally:
            client.close()
    elif provider == "fake":
        yield FakeLLM()
    ...

LLMDep = Annotated[LLMClient, Depends(get_llm, scope="lifespan")]
```

За замовчуванням — `fake`: застосунок запускається і тести проходять без ключа й без грошей.

## 2. Промпт і перевірка відповіді

```python
# notes_app/assistant.py
PROMPT = """Розбий текст користувача на окремі нотатки-справи.
Відповідь — лише JSON без пояснень: {{"notes": [{{"title": "…", "done": false}}]}}

Текст: {text}"""


def parse_drafts(text: str) -> list[NoteDraft]:
    """JSON з відповіді моделі → перевірені чернетки. Модель іноді обгортає JSON у ```json … ``` — знімаємо."""
    cleaned = text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        return NoteDrafts.model_validate(json.loads(cleaned)).notes
    except (json.JSONDecodeError, ValidationError) as error:
        raise LLMError(f"модель повернула не той формат: {error}") from error
```

Модель повертає **текст**. Для програми це такий самий вхід від чужого, як тіло запиту від клієнта, тому його перевіряє та сама Pydantic-модель з тими самими правилами (`title` 1–200 символів).

Справжній запуск цього промпту з Claude:

```text
Вже оплатив інтернет. Хліб купувати не треба, а сир купи. І в суботу подзвонити бабусі
    Claude claude-opus-5-5: 115 → 121 токенів, 1.64 с
→ [NoteDraft(title='Оплатити інтернет', done=True), NoteDraft(title='Купити сир', done=False), NoteDraft(title='Подзвонити бабусі в суботу', done=False)]

Можливо, колись поїхати в Японію. А завтра здати звіт
    Claude claude-opus-5-5: 97 → 59 токенів, 1.03 с
→ [NoteDraft(title='Поїхати в Японію (колись, можливо)', done=False), NoteDraft(title='Здати звіт завтра', done=False)]
```

Перший текст — бездоганно: «вже» стало `done=True`, хліб відкинуто. А в другому мрія про Японію стала справою поруч зі звітом. Промпт не каже, що таке «справа», тож модель вирішила сама. Це тема [кроку 2](../step_02_prompt_variants/README.md).

## 3. Ендпоінт: токен, ліміт, 503

```python
# notes_app/routers/assistant.py
@router.post("/drafts", summary="Текст → чернетки нотаток (LLM)")
def make_drafts(body: DraftRequest, llm: LLMDep) -> list[NoteDraft]:
    """Модель розбиває текст на справи. Модель недоступна або відповіла не за форматом → 503."""
    try:
        return extract_notes(body.text, llm)
    except LLMError as error:
        raise HTTPException(status_code=503, detail=f"Помічник недоступний: {error}") from error
```

```python
# notes_app/main.py
app.include_router(assistant.router, dependencies=[Depends(get_current_user), Depends(limit_llm)], ...)
```

Кожен виклик моделі коштує грошей і триває секунди. Тому ендпоінт — лише з токеном і з окремим лімітом: 5 викликів за хвилину. Порядок залежностей важливий: спершу токен, потім ліміт. Запит без токена отримує `401` і місця в ліміті не забирає.

> **🔮 Подумай.** `def make_drafts`, а не `async def`. Чому, якщо запит до Claude триває 1–2 секунди?
>
> <details><summary>Відповідь</summary>
>
> Клієнт `anthropic.Anthropic` — синхронний, він блокує потік, поки чекає відповіді. FastAPI запускає `def`-ендпоінти в окремому пулі потоків, тож інші запити в цей час обробляються. Якби ендпоінт був `async def` з синхронним викликом усередині, він заблокував би весь сервер на ці 2 секунди. Для `async def` потрібен `anthropic.AsyncAnthropic` і `await`.
> </details>

## 4. Тести без моделі

Тести не ходять у мережу: `FakeLLM` віддає заготовлену відповідь і запам'ятовує, що в нього питали.

```python
# tests/integration/test_assistant_api.py
@pytest.fixture
def fake_llm(app) -> FakeLLM:
    fake = FakeLLM(['{"notes": [{"title": "Купити молоко", "done": false}, {"title": "Подзвонити мамі", "done": false}]}'])
    app.dependency_overrides[get_llm] = lambda: fake
    return fake


def test_drafts_need_token(fake_llm, client) -> None:
    assert client.post("/assistant/drafts", json={"text": "x"}).status_code == 401
    assert fake_llm.calls == []                                                # модель навіть не викликали


def test_bad_model_reply_503(fake_llm, client, olena) -> None:
    fake_llm.replies = ["Звісно! Ось ваші нотатки: молоко, мама."]
    r = client.post("/assistant/drafts", json={"text": "x"}, headers=olena)
    assert r.status_code == 503


def test_llm_limit(fake_llm, client, olena) -> None:
    codes = [client.post("/assistant/drafts", json={"text": "x"}, headers=olena).status_code for _ in range(6)]
    assert codes == [200] * 5 + [429]
    assert len(fake_llm.calls) == 5                                            # шостий запит до моделі не дійшов
```

`ClaudeClient` теж тестується без мережі: тест підміняє `messages.create` і перевіряє, **що** пішло б у Claude (модель, `max_tokens`, `fallbacks`, `output_config`) і як оброблено `refusal`, `max_tokens`, помилку з'єднання.

**Знайдена помилка.** Справжній запуск сервера без ключа дав `500 Internal Server Error`, а не `503`. Без облікових даних пакет `anthropic` кидає не `APIError`, а `TypeError` ще до запиту:

```text
TypeError "Could not resolve authentication method. Expected one of api_key, auth_token, or credentials to be set. ..."
```

`ClaudeClient` тепер перетворює саме цю помилку на `LLMError("немає облікових даних …")`, а будь-який інший `TypeError` (помилку в нашому коді) не ховає. Обидва випадки — тести `test_no_credentials_is_llm_error` і `test_other_type_error_is_not_hidden`. Після виправлення:

```text
503 {'detail': 'Помічник недоступний: Claude: немає облікових даних (ANTHROPIC_API_KEY або `ant auth login`)'}
```

## Що спробувати

1. Запусти сервер з `LLM_PROVIDER=claude` і відкрий `/docs`. Напиши в `POST /assistant/drafts` свій список справ. Що модель робить з «можливо», «колись», «не забудь»?
2. Без `LLM_PROVIDER` той самий запит поверне «Купити молоко» на будь-який текст. Чому? Де це видно в консолі сервера?
3. Зміни `PROMPT`: прибери рядок про JSON. Що тепер повертає ендпоінт? (Відповідь — у кроці 2, варіант `v1_bare`.)
4. Зроби 6 запитів за хвилину. Що в заголовку `Retry-After` шостої відповіді?

## Django ↔ FastAPI

| Що | Django + DRF | FastAPI (цей крок) |
|---|---|---|
| клієнт моделі | один на процес: модуль `services/llm.py` або `AppConfig.ready()` | `Depends(get_llm, scope="lifespan")` |
| підміна в тестах | `unittest.mock.patch("notes.services.llm.client")` | `app.dependency_overrides[get_llm] = lambda: fake` |
| перевірка відповіді моделі | `Serializer(data=json.loads(text)).is_valid()` | `NoteDrafts.model_validate(json.loads(text))` |
| лише з входом | `permission_classes = [IsAuthenticated]` | `Depends(get_current_user)` на роутері |
| ліміт | `throttle_classes` + `ScopedRateThrottle` | `Depends(limit_llm)` |
| ключ | `settings.ANTHROPIC_API_KEY` з `os.environ` | `os.environ`; пакет читає `ANTHROPIC_API_KEY` сам |

Пакет `anthropic` від фреймворку не залежить: код `llm.py` і `assistant.py` працює в Django без змін.

## Документація

- Claude API: [Messages API](https://platform.claude.com/docs/en/api/messages), [Python SDK](https://github.com/anthropics/anthropic-sdk-python), [помилки](https://platform.claude.com/docs/en/api/errors).
- FastAPI: [залежності з `yield`](https://fastapi.tiangolo.com/uk/tutorial/dependencies/dependencies-with-yield/), [тестування залежностей](https://fastapi.tiangolo.com/uk/advanced/testing-dependencies/), [`async` чи ні](https://fastapi.tiangolo.com/uk/async/).
- Довідник уроку: [`CLAUDE_API.md`](../../CLAUDE_API.md).

## Тести

```bash
pytest -q
```

82 тести (+2 пропущені): 63 з уроку 43 і 19 нових — клієнт, промпт і розбір відповіді, ендпоінт. Покриття — 100 %.

## У книзі

[19. Помічник у застосунку: LLM API](https://nikoriakviktor.github.io/news_hub/notes_tutorial/19_llm/) — той самий крок як історія.

## Далі

[Крок 2. Промпт-інжиніринг: сім варіантів і eval →](../step_02_prompt_variants/README.md)
