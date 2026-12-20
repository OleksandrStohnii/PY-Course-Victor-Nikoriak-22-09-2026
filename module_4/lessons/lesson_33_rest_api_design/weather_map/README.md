# weather_map — карта погоди (урок 33, поглиблення)

Streamlit-застосунок, що показує останні спостереження всіх станцій на карті. Це **клієнт** метеосервісу
[`meteo_api`](../meteo_api/README.md): з API він говорить лише через клас `MeteoClient` — той самий шаблон
«свій клієнт до чужого API», що й в уроці 32. Загальна інструкція — у [README уроку](../README.md).

## Карта коду

| Файл | Роль |
|---|---|
| `app.py` | Streamlit: вкладки «Карта» (температура на станціях), «Станція» (графік спостережень), «HTTP-інспектор» (який запит пішов і що прийшло) |
| `client.py` | `MeteoClient`: адреса API, тайм-аут, пагінація, помилки → `MeteoError` / `StationNotFound` |

Адреса API — змінна `METEO_API_URL` (за замовчуванням `http://127.0.0.1:8032`; у Docker Compose — `http://api:8032`).

## Книга

[Архітектура: API, клієнт і карта](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/meteo_architecture/) у книзі News Hub ·
[поглиблення уроку 33](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_33_deep/) у книзі курсу.

## Запуск

З папки уроку, з увімкненим `.venv` і встановленим `requirements.txt` (див. [README уроку](../README.md#запуск-на-своєму-компютері)).

**1. Термінал 1 — API:**

```bash
uvicorn meteo_api.app:app --port 8032
```

**2. Термінал 2 — карта:**

```bash
streamlit run weather_map/app.py
```

**API на іншій адресі?** Задай її перед запуском карти. Windows PowerShell:

```powershell
$env:METEO_API_URL = "http://127.0.0.1:8032"
```

Linux / macOS:

```bash
export METEO_API_URL=http://127.0.0.1:8032
```

## Що відкрити

- http://localhost:8501 — карта. На вкладці «HTTP-інспектор» видно, який саме GET пішов до API і що він повернув.
- Зупини API (Ctrl+C у терміналі 1) і онови карту — `MeteoClient` перетворює обрив з'єднання на зрозуміле повідомлення, а не трасування.
