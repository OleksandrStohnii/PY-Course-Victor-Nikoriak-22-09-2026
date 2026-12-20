# Крок 3. Свої нотатки: чужа нотатка — `404`

> Частина [`notes_auth`](../README.md). [← Крок 2](../step_02_token/README.md) · [Карта кроків](../README.md) · [Крок 4 →](../step_04_login_limit/README.md)

**Що нового порівняно з [кроком 2](../step_02_token/README.md):** кожна нотатка має **власника** (`owner_id`). Ти бачиш, змінюєш і видаляєш лише свої нотатки. Чужа нотатка для тебе виглядає так, ніби її **немає**: `404`. Власника бере сервер із токена, а не з тіла запиту. Ключ кешу тепер містить id користувача.

**Що не змінилось:** `routers/notes.py` — жодного символу. Правило «лише свої» живе в одному місці, у сховищі.

## Проблема: Тарас видаляє нотатку Олени

Після кроку 2 сервер знає, хто надіслав запит, але таблиця `notes` не знає, **чия** нотатка. Тарас з власним, цілком справжнім токеном робить `DELETE /notes/1` — і нотатка Олени зникає. Це найпоширеніша вразливість вебзастосунків, [OWASP A01: Broken Access Control](https://owasp.org/Top10/A01_2021-Broken_Access_Control/). Окремий її вид — **IDOR**: підставив чужий id в адресу й отримав чужі дані.

> **🔮 Подумай.** Тарас просить `GET /notes/1`, а нотатка 1 належить Олені. Що чесніше відповісти — `403 Forbidden` («є, але не твоя») чи `404 Not Found` («немає»)? А що з цього корисніше зловмисникові?
>
> <details><summary>Відповідь</summary>
>
> `403` правдивіший, але він **підтверджує**, що нотатка з таким id існує. Перебираючи `GET /notes/1…1000` і дивлячись, де `403`, а де `404`, можна дізнатися, скільки нотаток у системі і які id зайняті. `404` для чужого нічого не видає: для Тараса нотатки Олени справді «немає». `403` доречний, коли користувач **має право бачити** об'єкт, але не має права змінювати. Саме так зроблено в Django-проєкті уроку для учасника групи.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `migrations/versions/0004_add_note_owner.py` | **нова**: `notes.owner_id` → `users.id`; наявні нотатки отримують власника `1` (olena), плюс нотатка Тараса «Купити корм коту» |
| `notes_app/tables.py` | `NoteRow.owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"))` |
| `notes_app/storage.py` | `NoteStorage(session, owner_id)`: кожен запит з `WHERE owner_id = ...`; `_own_row(note_id)` |
| `notes_app/cache.py` | `NoteCache(redis, owner_id)`: ключ `notes:<owner_id>:list:…`, своя версія `notes:<owner_id>:version` |
| `notes_app/dependencies.py` | `get_cached_storage` залежить від `CurrentUser` |
| `routers/notes.py` | **без змін** |
| `tests/test_main.py` | + 4 тести: кожен бачить своє, чуже → `404`, власник з токена, кеш не змішує користувачів |

## Запуск

З папки `step_03_owner`:

```bash
alembic upgrade head
```

```text
INFO  [alembic.runtime.migration] Running upgrade 0003 -> 0004, add note owner
```

```bash
fastapi dev
```

## 1. Міграція: у кожної нотатки — власник

```python
# migrations/versions/0004_add_note_owner.py
def upgrade() -> None:
    with op.batch_alter_table('notes', schema=None) as batch_op:
        batch_op.add_column(sa.Column('owner_id', sa.Integer(), server_default='1', nullable=False))
        batch_op.create_foreign_key('fk_notes_owner_id_users', 'users', ['owner_id'], ['id'])
    ...
    op.bulk_insert(notes, [{"title": "Купити корм коту", "done": False, "content": "", "owner_id": 2}])
```

- `server_default='1'` — нотатки, які **вже** є в таблиці, отримують власника 1 (Олену). Без цього `NOT NULL`-колонку до заповненої таблиці не додати (урок 39, крок 4).
- `ForeignKey` — у `owner_id` може лежати лише id, який є в `users`. За цим стежить база, а не Python.

## 2. Сховище бачить лише свої нотатки

```python
# storage.py
class NoteStorage:
    def __init__(self, session: Session, owner_id: int) -> None:
        self.session = session
        self.owner_id = owner_id

    def list(self, search: str = "", done: bool | None = None, skip: int = 0, limit: int = 10) -> list[Note]:
        query = select(NoteRow).where(NoteRow.owner_id == self.owner_id, NoteRow.title.contains(search))
        ...

    def create(self, data: NoteCreate) -> Note:
        row = NoteRow(**data.model_dump(), owner_id=self.owner_id)      # власник — з токена, не з тіла
        ...

    def _own_row(self, note_id: int) -> NoteRow | None:
        """Рядок за id, лише якщо він належить owner_id. session.get шукає лише за id — тому окремий select."""
        return self.session.scalar(select(NoteRow).where(NoteRow.id == note_id, NoteRow.owner_id == self.owner_id))
```

`get`, `update` і `delete` шукають рядок через `_own_row`. Чужий рядок для них — `None`, а `get_note_or_404` з уроку 38 перетворює `None` на `404`. Нової перевірки в ендпоінтах не з'явилось.

```python
# dependencies.py
def get_cached_storage(session: SessionDep, redis: RedisDep, user: CurrentUser) -> NoteStorage:
    """Сховище на один запит: сесія цього запиту + кеш у Redis + власник з токена."""
    return CachedNoteStorage(session, NoteCache(redis, user.id), owner_id=user.id)
```

```mermaid
flowchart LR
    tok["Authorization: Bearer ..."] --> cu["get_current_user<br>User(id=2, taras)"]
    cu --> st["get_cached_storage<br>NoteStorage(owner_id=2)"]
    st --> nf{"get_note_or_404:<br>WHERE id=1 AND owner_id=2"}
    nf -->|рядка немає| e404["404 Нотатку 1 не знайдено"]
    nf -->|є| ep["ендпоінт: get / patch / delete"]
    class tok,cu,st step;
    class nf decision;
    class ep success;
    class e404 error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

## 3. Кеш: користувач у ключі

```python
# cache.py
class NoteCache:
    def __init__(self, redis: Redis, owner_id: int) -> None:
        self.redis = redis
        self.owner_id = owner_id
        self.VERSION_KEY = f"notes:{owner_id}:version"

    def key(self, **params: object) -> str:
        version = int(self.redis.get(self.VERSION_KEY) or 0)
        return f"notes:{self.owner_id}:list:v{version}:" + urlencode(sorted(params.items()))
```

> **🔮 Подумай.** Що станеться, якщо лишити ключ з уроку 40 — `notes:list:v0:limit=10…` — без `owner_id`?
>
> <details><summary>Відповідь</summary>
>
> Олена робить `GET /notes`, і її список лягає в кеш. Тарас робить такий самий `GET /notes` і отримує **з кешу список Олени**: ключ той самий, а до бази запит навіть не доходить. Сховище фільтрує правильно, але кеш стоїть перед ним. Тест `test_cache_does_not_mix_users` ловить саме це. Якщо прибрати `owner_id` з ключа, тест падає (перевірено).
> </details>

## 4. Результат

Олена й Тарас входять кожен своїм паролем (`$O` і `$T` — їхні токени):

```bash
curl -H "Authorization: Bearer $O" localhost:8000/notes
```

```text
[{"id":1,"title":"Купити молоко",...},{"id":2,"title":"Вивчити FastAPI",...},{"id":3,"title":"Подзвонити мамі",...}]
```

```bash
curl -H "Authorization: Bearer $T" localhost:8000/notes
```

```text
[{"id":4,"title":"Купити корм коту","done":false,"content":""}]
```

Тарас пробує чужу нотатку 1 і неіснуючу 999. Відповіді однакові:

```text
GET    /notes/1   → 404 {"detail":"Нотатку 1 не знайдено"}
PATCH  /notes/1   → 404 {"detail":"Нотатку 1 не знайдено"}
DELETE /notes/1   → 404 {"detail":"Нотатку 1 не знайдено"}
GET    /notes/999 → 404 {"detail":"Нотатку 999 не знайдено"}
```

Консоль для `GET /notes/1` від Тараса: у SQL дві умови, і для чужого id рядка просто немає.

```text
──► GET /notes/1
  middleware add_request_id: ДО — номер запиту c6786bad
  middleware add_process_time: ДО — запускаємо секундомір
    залежність get_session: відкрили сесію
    SQL  SELECT users.id, users.username, users.password_hash FROM users WHERE users.username = ?   параметри: ('taras',)
    залежність get_current_user(username='taras')
    залежність get_note_or_404(note_id=1)
    SQL  SELECT notes.id, notes.title, notes.done, notes.content, notes.owner_id FROM notes WHERE notes.id = ? AND notes.owner_id = ?   параметри: (1, 2)
    залежність get_session: закриваємо сесію
  middleware add_process_time: ПІСЛЯ — 5.1 мс, дописали X-Process-Time
  middleware add_request_id: ПІСЛЯ — дописали X-Request-ID
◄── 404 GET /notes/1 · 5.4 мс
```

Тарас пробує записати нотатку на Олену, `{"title": "Моя", "owner_id": 1}`:

```text
──► POST /notes   тіло: {"title": "Моя", "owner_id": 1}
    ...
    ендпоінт create_note(note=NoteCreate(title='Моя', done=False, content=''))
    SQL  INSERT INTO notes (title, done, content, owner_id) VALUES (?, ?, ?, ?)   параметри: ('Моя', 0, '', 2)
    SQL  COMMIT
    Redis  INCR notes:2:version → 1   (старі списки більше не читаються)
```

`owner_id` з тіла Pydantic просто відкинув: в `NoteCreate` такого поля немає. Власник у `INSERT` — `2`, з токена. Таблиця після всього:

```text
(1, 'Купити молоко', 1)
(2, 'Вивчити FastAPI', 1)
(3, 'Подзвонити мамі', 1)
(4, 'Купити корм коту', 2)
(5, 'Моя', 2)
```

Ключі кешу в Redis різні для кожного користувача:

```text
Redis  GET notes:1:list:v0:done=None&limit=10&search=&skip=0 → немає (MISS)     ← Олена
Redis  GET notes:2:list:v0:done=None&limit=10&search=&skip=0 → немає (MISS)     ← Тарас
Redis  INCR notes:2:version → 1                                                 ← скинувся лише кеш Тараса
```

## Що спробувати

1. Додай у `Note` (`schemas.py`) поле `owner_id: int`. Що тепер бачить клієнт? Чи варто його показувати?
2. Заміни в `_own_row` запит на `self.session.get(NoteRow, note_id)` і запусти тести. Який тест упаде і чому?
3. Прибери `owner_id` з ключа в `cache.py` і запусти `pytest -k cache_does_not_mix`.
4. Зареєструй `marta`, увійди і зроби `GET /notes`. Скільки нотаток? Чому?
5. Подумай, як додати **спільні** нотатки, як групи в Django-проєкті уроку. Де зміниться правило — у роутері чи в сховищі?

## Django-проєкт уроку ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| власник у моделі | `Note.user = ForeignKey(User)` (`hello_app/models.py`) | `NoteRow.owner_id = mapped_column(ForeignKey("users.id"))` |
| «лише свої» | `selectors.get_user_notes(user)`: `Note.objects.filter(Q(user=user) \| Q(group__in=user_groups))` | `NoteStorage(session, owner_id)`: `WHERE owner_id = ...` |
| одна нотатка | `api.py` → `_get_note`: чужа → `NotFound("Нотатку не знайдено.")` → `404` | `_own_row` → `None` → `get_note_or_404` → `404` |
| змінювати — лише автор | `_get_own_note`: учасник групи бачить, але `PermissionDenied` → `403` | груп немає: не твоя — значить, і не бачиш → `404` |
| власник з тіла? | `NoteInputSerializer` без поля `user`; `services.create_note(user=request.user, ...)` | `NoteCreate` без `owner_id`; `owner_id=self.owner_id` у `create` |
| кеш і права | кешу на API нотаток немає | `owner_id` у ключі та у версії кешу |

Справжня відповідь Django-проєкту уроку, коли Тарас просить чужу нотатку:

```text
GET /api/notes/1/  (токен taras) → 404 {"detail":"Нотатку не знайдено."}
```

Правило і там, і тут однакове: **чуже — 404, видиме, але не твоє — 403**. У Django-проєкті є групи, тому з'являється другий випадок. Тут груп немає, і лишається тільки перший.

## Документація простими словами

- OWASP: [A01 Broken Access Control](https://owasp.org/Top10/A01_2021-Broken_Access_Control/) (IDOR — один з прикладів).
- SQLAlchemy: [зовнішні ключі (`ForeignKey`)](https://docs.sqlalchemy.org/en/20/core/constraints.html#defining-foreign-keys). Alembic: [batch-міграції для SQLite](https://alembic.sqlalchemy.org/en/latest/batch.html).
- FastAPI: [поточний користувач у залежностях](https://fastapi.tiangolo.com/uk/tutorial/security/get-current-user/).
- DRF: [401 чи 403](https://www.django-rest-framework.org/api-guide/authentication/#unauthorized-and-forbidden-responses).

## Тести

```bash
pytest -q
```

13 тестів: 9 з кроку 2 і 4 нові.

- Олена бачить нотатки `[1, 2, 3]`, Тарас — лише свою «Купити корм коту».
- Тарас на чужу нотатку отримує `404` для `GET`, `PATCH` і `DELETE`, а нотатка Олени лишається цілою.
- Поле `owner_id` у тілі запиту ігнорується: у таблиці власник `2`.
- Кеш не змішує користувачів, а запис Тараса не скидає кеш Олени.

## У книзі

[16. Свої нотатки](https://nikoriakviktor.github.io/news_hub/notes_tutorial/16_owner/) — цей крок як історія: проблема, ідея, повна теорія, питання «Подумай».

## Далі

[Крок 4: ліміт спроб входу](../step_04_login_limit/README.md). Нотатки захищені токеном, але `POST /token` можна перебирати паролями без обмежень.
