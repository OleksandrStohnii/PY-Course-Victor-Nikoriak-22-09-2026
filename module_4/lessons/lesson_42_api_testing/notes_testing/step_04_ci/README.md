# Крок 4. Справжній Redis і CI: тести, які запускаються самі

> Частина [`notes_testing`](../README.md). [← Крок 3](../step_03_coverage/README.md) · [Карта кроків](../README.md)

**Що нового порівняно з [кроком 3](../step_03_coverage/README.md):**

- з `REDIS_URL` ті самі тести йдуть на **справжній** Redis; фікстура `clean_real_redis` чистить базу `/15` перед кожним тестом і відмовляється чистити будь-яку іншу;
- `tests/integration/test_real_redis.py` — два тести лише для справжнього сервера; без `REDIS_URL` вони пропускаються (`s` у звіті);
- `tests/unit/test_redis_url.py` — + гілка «без `REDIS_URL`»: з адресою покриття впало до 99,38 %;
- `docker-compose.yml` — Redis 7 на порту 6390;
- `ci/tests.yml` — GitHub Actions: спершу швидкі тести, потім інтеграційні з Redis у контейнері.

**Що не змінилось:** `notes_app/` (лише опис у `main.py`).

## Проблема: fakeredis — це імітація

Усі тести досі йшли на `fakeredis`: Redis, написаний на Python у пам'яті процесу. Він швидкий і не потребує сервера. Але це **інша програма**. Якщо в ній помилка, або вона інакше рахує час життя ключа, тести будуть зелені, а сервер з справжнім Redis зламається.

Друга проблема — людина. Тести, які треба не забути запустити, одного дня не запустять.

> **🔮 Подумай.** Інтеграційний тест на справжньому Redis пише ключ `rate:write:testclient`. Наступний тест теж робить шість записів і чекає `429` на шостому. Що він отримає, якщо Redis між тестами не чистити? І чому чистити можна лише окрему базу?
>
> <details><summary>Відповідь</summary>
>
> Лічильник лишився від попереднього тесту, тож `429` прийде раніше, ніж на шостому записі. Тест упаде, але лише в цьому порядку. fakeredis цієї проблеми не мав: фікстура `client` щоразу створювала новий. Справжній Redis — **спільний**, тому перед кожним тестом `FLUSHDB`. А `FLUSHDB` стирає все в базі. Якщо `REDIS_URL` випадково вказує на базу з даними розробки (або, гірше, production), тест їх знищить. Тому тести працюють лише з окремою базою `/15`, і фікстура це перевіряє.
> </details>

## Файли

| Файл | Що змінилось |
|---|---|
| `tests/conftest.py` | + `clean_real_redis` (`autouse`): `FLUSHDB` бази `/15`, якщо `REDIS_URL` задано |
| `tests/integration/test_real_redis.py` | **новий**: застосунок пише в справжній сервер; вікно ліміту справді закінчується |
| `tests/unit/test_redis_url.py` | + `test_get_redis_without_url_is_fakeredis` |
| `docker-compose.yml` | **новий**: `redis:7-alpine`, порт `6390:6379` |
| `ci/tests.yml` | **новий**: робочий процес GitHub Actions (`unit` → `integration`) |

## Запуск

З папки `step_04_ci`. Без Redis — як раніше:

```bash
pytest -q -rs
```

```text
...........................ss.........................                   [100%]
=========================== short test summary info ============================
SKIPPED [1] tests/integration/test_real_redis.py:23: потрібен REDIS_URL — справжній Redis
SKIPPED [1] tests/integration/test_real_redis.py:29: потрібен REDIS_URL — справжній Redis
52 passed, 2 skipped in 20.01s
```

`-rs` друкує причину кожного пропуску. З справжнім Redis:

```bash
docker compose up -d redis
```

```bash
REDIS_URL=redis://localhost:6390/15 pytest --cov -q
```

У PowerShell змінна задається окремим рядком:

```powershell
$env:REDIS_URL = "redis://localhost:6390/15"
```

Після роботи:

```bash
docker compose down
```

## 1. Ті самі тести — справжній сервер

Застосунок вибирає Redis сам: `get_redis` з уроку 40 читає `REDIS_URL`. Тестам нічого міняти не треба, крім прибирання між ними:

```python
# tests/conftest.py
@pytest.fixture(autouse=True)
def clean_real_redis() -> None:
    url = os.environ.get("REDIS_URL")
    if url:
        assert url.rstrip("/").split("/")[-1] == "15", "для тестів — лише база Redis /15: FLUSHDB стирає все"
        from redis import Redis

        with Redis.from_url(url) as client:
            client.flushdb()
```

Справжні запуски (Redis 7.4 у Docker, порт 6394):

```text
$ REDIS_URL=redis://localhost:6394/15 pytest -v tests/integration/test_real_redis.py
tests/integration/test_real_redis.py::test_app_talks_to_real_server PASSED [ 50%]
tests/integration/test_real_redis.py::test_window_really_expires PASSED  [100%]
============================== 2 passed in 2.01s ===============================

$ REDIS_URL=redis://localhost:6394/15 pytest -q --cov
16 files skipped due to complete coverage.
Required test coverage of 100.0% reached. Total coverage: 100.00%
54 passed in 21.64s

$ REDIS_URL=redis://localhost:6394/0 pytest -q tests/unit/test_security.py
E           AssertionError: для тестів — лише база Redis /15: FLUSHDB стирає все
E           assert '0' == '15'
```

Останній запуск — запобіжник: з базою `/0` жоден тест навіть не почався.

Тести тільки для справжнього сервера:

```python
# tests/integration/test_real_redis.py
pytestmark = pytest.mark.skipif(not os.environ.get("REDIS_URL"), reason="потрібен REDIS_URL — справжній Redis")


def test_window_really_expires(real) -> None:
    limiter = RateLimiter(real, limit=1, window=1)
    assert limiter.hit("1.2.3.4", "write")[0] is True
    assert limiter.hit("1.2.3.4", "write")[0] is False
    time.sleep(1.1)                                                 # Redis сам видалив ключ після EXPIRE
    assert limiter.hit("1.2.3.4", "write")[0] is True
```

`pytestmark` на рівні модуля діє на всі тести файлу. `skipif` — не провал: у звіті буде `s` і причина.

## 2. Покриття залежить від середовища

Перший запуск з `REDIS_URL` (без тесту на гілку «без адреси») — справжній вивід:

```text
$ REDIS_URL=redis://localhost:6394/15 pytest -q --cov -k "not without_url"
notes_app/cache.py      67      2      4      1    96%   43-44
TOTAL                  450      2     36      1    99%
FAIL Required test coverage of 100.0% not reached. Total coverage: 99.38%
53 passed, 1 deselected in 20.55s
```

Без `REDIS_URL` жоден тест не йшов гілкою з адресою (крок 3 закрив її через `monkeypatch`). З `REDIS_URL` — навпаки: гілку з fakeredis (`cache.py:43-44`) не виконав ніхто. Ті самі тести, інше середовище — інше покриття. Тому гілку перевіряє окремий тест, незалежно від середовища:

```python
# tests/unit/test_redis_url.py
def test_get_redis_without_url_is_fakeredis(monkeypatch) -> None:
    monkeypatch.delenv("REDIS_URL", raising=False)
    dependency = cache.get_redis()
    assert isinstance(next(dependency), fakeredis.FakeRedis)
    dependency.close()
```

> **🔮 Подумай.** Покриття 100 % на ноутбуці й 99,38 % у CI. Котре правильне?
>
> <details><summary>Відповідь</summary>
>
> Обидва: кожне каже, які рядки виконались **у цьому середовищі**. Якщо гілку вибирає змінна оточення, перевір обидві гілки явно, через `monkeypatch.setenv` і `monkeypatch.delenv`. Тоді покриття однакове всюди, і CI не впаде через те, що там задано інші змінні.
> </details>

## 3. CI: тести на кожен push

`ci/tests.yml` — робочий процес GitHub Actions. Щоб він запрацював, файл кладуть у `.github/workflows/` репозиторію з проєктом. Тут він лежить у `ci/`, бо папка кроку — не корінь репозиторію.

```yaml
jobs:
  unit:                                   # швидкі: без Redis — помилка видна за хвилину
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -r requirements.txt
      - run: pytest -m unit -q

  integration:                            # застосунок цілком + справжній Redis у контейнері-сервісі
    needs: unit                           # лише якщо швидкі пройшли
    runs-on: ubuntu-latest
    services:
      redis:
        image: redis:7-alpine
        ports: ["6379:6379"]
        options: --health-cmd "redis-cli ping" --health-interval 2s --health-retries 10
    env:
      REDIS_URL: redis://localhost:6379/15
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.12", cache: pip }
      - run: pip install -r requirements.txt
      - run: pytest --cov -q              # усі тести + покриття; fail_under = 100 з .coveragerc
```

Що тут відбувається:

- `on: [push, pull_request]` — запуск на кожен push і кожен pull request;
- `services.redis` — GitHub піднімає контейнер Redis поруч з машиною тестів; `--health-cmd` чекає, поки Redis відповість на `PING`, інакше перші тести не змогли б підключитися;
- `needs: unit` — інтеграційні тести стартують, лише коли швидкі пройшли. Помилка в моделі видна за хвилину, без очікування Docker;
- `pytest --cov` з `fail_under = 100`: якщо хтось додасть код без тестів, хрестик буде червоний.

```mermaid
flowchart LR
    push["git push"] --> unit["job unit<br>pytest -m unit"]
    unit -- "пройшли" --> int["job integration<br>Redis-сервіс + pytest --cov"]
    unit -. "впали" .-> red1["❌ стоп за хвилину"]
    int -- "пройшли, 100 %" --> ok["✅ можна зливати"]
    int -. "впали або < 100 %" .-> red2["❌ pull request червоний"]
    class push,unit step;
    class int decision;
    class ok success;
    class red1,red2 error;
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;
```

## Що спробувати

1. Запусти Redis через `docker compose up -d redis` і порівняй час `pytest -q` з `REDIS_URL` і без нього.
2. Під час тестів відкрий `docker compose exec redis redis-cli -n 15 MONITOR`. Які команди надсилає застосунок для `GET /notes`?
3. Прибери `client.flushdb()` з `clean_real_redis` і запусти тести зі справжнім Redis двічі поспіль. Що впало в другому запуску?
4. Створи репозиторій на GitHub з цим кроком у корені, поклади `ci/tests.yml` у `.github/workflows/` і зроби push. Скільки триває кожен job?
5. Зламай одне правило в `schemas.py` і зроби push. Чи стартував job `integration`?

## Django-проєкт уроку 41 ↔ FastAPI

| Що | Django ([`crispy_notes_project`](../../../lesson_41_auth_security/crispy_notes_project/README.md)) | FastAPI (цей крок) |
|---|---|---|
| спільний стан між тестами | кеш з лічильниками throttle → `cache.clear()` у `setUp` (`hello_app/tests_auth.py`) | Redis → `clean_real_redis`, `FLUSHDB` бази `/15` |
| тестова база | Django сам створює окрему (`test_…`) і видаляє після тестів | фікстура `db_path`: тимчасовий файл SQLite |
| пропустити тест | `@unittest.skipIf(...)` | `pytest.mark.skipif(...)` |
| CI | той самий YAML: `python manage.py test` замість `pytest` | `ci/tests.yml` |
| покриття в CI | `coverage run manage.py test` + `coverage report --fail-under=…` | `pytest --cov` + `fail_under` у `.coveragerc` |

## Документація простими словами

- GitHub Actions: [Redis як контейнер-сервіс](https://docs.github.com/en/actions/tutorials/use-containerized-services/create-redis-service-containers), [синтаксис робочого процесу](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [збірка й тести Python](https://docs.github.com/en/actions/tutorials/build-and-test-code/python).
- pytest: [`skip` і `skipif`](https://docs.pytest.org/en/stable/how-to/skipping.html), [`-r` — короткий звіт](https://docs.pytest.org/en/stable/how-to/output.html#producing-a-detailed-summary-report).
- Redis: [`FLUSHDB`](https://redis.io/docs/latest/commands/flushdb/), [`MONITOR`](https://redis.io/docs/latest/commands/monitor/).
- FastAPI: [Тестування](https://fastapi.tiangolo.com/uk/tutorial/testing/).

## Тести

```bash
pytest -q
```

52 тести і 2 пропущені (без `REDIS_URL`); з `REDIS_URL` — 54, покриття 100 % в обох випадках.

## У книзі

[17. Перевірено: тести](https://nikoriakviktor.github.io/news_hub/notes_tutorial/17_testing/) — ті самі кроки як історія.

## Далі

[Урок 43: `notes_ai`](../../../lesson_43_ai_dev_tools/notes_ai/README.md) — у проєкт приходить AI-агент. Ті самі тести стають запобіжником: hook запускає `pytest -m unit` після кожної правки агента, а специфікація й рецензія перевіряють його код.

[Карта `notes_testing`](../README.md#далі): що лишилось поза кроками.
