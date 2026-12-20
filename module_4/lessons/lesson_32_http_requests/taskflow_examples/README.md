# taskflow_examples — клієнти до TaskFlow-заглушки (урок 32)

Короткі скрипти-клієнти, по одному на ідею уроку. Кожен ходить до `taskflow_stub.py` з папки уроку
(`http://127.0.0.1:8029`) і бере токен зі змінної `TASKFLOW_TOKEN`. Сервера тут немає — лише клієнти.
Повна інструкція (venv, встановлення, обидва сервери, Swagger) — у [README уроку](../README.md);
розбір — [урок 32 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_32/)
і [HTTP-клієнти](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/http_clients/) у книзі FastAPI.

## Карта коду

| Скрипт | Блок | Що показує |
|---|---|---|
| `b0_first_call.py` | 0 | Той самий запит, що `curl -i`, з Python: статус, `Content-Type`, JSON |
| `b1_statuses.py` | 1 | `requests` не кидає виняток на 4xx/5xx, доки не викличеш `raise_for_status()` (закінчується `HTTPError` на 404 — так задумано) |
| `b1_tasks.py` | 1 | Фільтри через `params=`, а не склеєні в URL |
| `b1_injection.py` | 1 | Значення ззовні ламає URL, зібраний вручну; `params=` — ні |
| `b1_create.py` | 1 | `POST` з `json=`: 201 + `Location`; 422 + `details` на неправильних полях |
| `b1_html_error.py` | 1 | `.json()` на HTML-сторінці 500 падає з `JSONDecodeError` (так задумано) |
| `b2_hang.py` | 2 | Без тайм-аута клієнт чекає вічно. Зупинка — Ctrl+C (Windows: Ctrl+Break) |
| `b2_hang_fixed.py` | 2 | Те саме з `timeout=2`: зрозумілий виняток через 2 секунди |
| `b3_retry.py` | 3 | Повтори лише для ідемпотентних запитів, з паузою; поважає `Retry-After` |
| `b3_reuse.py` | 3 | 200 запитів: 200 з'єднань проти одного через `Session` |
| `b4_sync_all.py` | 4 | 20 проєктів по черзі (~0.2 с кожен) — ~4 с |
| `b4_async_all.py` | 4 | `httpx.AsyncClient` + `asyncio.gather` — ті самі 20 запитів за ~0.4 с |
| `b4_aio_all.py` | 4 | Те саме на `aiohttp` — щоб читати чужий код |
| `b4_bounded.py` | 4 | `gather` за `Semaphore(5)` — повільніше навмисно, щоб API нас не заблокував |
| `b4_httpx_tasks.py` | 4 | Клієнт на `httpx.Client` з `base_url` і безпечним тайм-аутом |
| `b4_client.py` | 4 | Свій клієнт: збої мережі / 5xx → `TaskFlowUnavailable`, 4xx → `TaskFlowRejected` |

## Запуск

Спершу запусти заглушку в окремому терміналі (з папки уроку, з увімкненим `.venv`):

```bash
python taskflow_stub.py
```

У другому терміналі задай токен. Windows PowerShell:

```powershell
$env:TASKFLOW_TOKEN = "dev-token-change-me"
```

Linux / macOS:

```bash
export TASKFLOW_TOKEN=dev-token-change-me
```

Запускай скрипти з папки уроку, наприклад:

```bash
python taskflow_examples/b4_async_all.py
```

Для `b3_reuse.py` перезапусти заглушку з `TASKFLOW_HANDSHAKE_DELAY=0.02` — як це зробити в PowerShell і Linux,
показано в [README уроку](../README.md#запуск-крок-за-кроком).

## Що відкрити

- http://127.0.0.1:8029/docs — Swagger заглушки: опис кожного ендпоінта і його кодів помилок; порівняй з тим, що
  ловлять `b1_statuses.py` і `b4_client.py`.
- http://127.0.0.1:8029/lab/stats — до і після `b3_reuse.py`: скільки з'єднань відкрив кожен варіант.
