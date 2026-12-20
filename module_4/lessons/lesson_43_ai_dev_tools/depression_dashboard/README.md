# Depression Analytics Platform — кейс уроку 43

> **Навчальний кейс, а не медичний інструмент.** Цей проєкт згенерував AI-асистент за
> промптами з [`prompts/`](prompts/) (IDEA → ROADMAP → Prompts_Roadmap). Тести рецензії — `tests/test_review.py`.
> Розбір — [урок 43 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_43/).

## Що це за проєкт і що в ньому в уроці 43

Аналітика студентського датасету про депресію: **Flask REST API** (`backend/`) рахує статистику, кореляції,
кластери й аномалії та передбачає ризик за анкетою; **Streamlit-дашборд** (`ui/`) малює все це в Plotly.
Увесь код написав AI-асистент за промптами з [`prompts/`](prompts/) — у курсі цей проєкт не продовжує попередній урок,
а є матеріалом для **рецензії коду, згенерованого AI**:

- `tests/test_review.py` — 17 тестів рецензії на синтетичних даних (датасет не потрібен): порядок ознак за важливістю,
  перевірка анкети `/api/predict` (422 без внутрішніх подробиць), `POST /api/train` лише з токеном адміністратора,
  модель читається з диска один раз, валідний JSON без `NaN`;
- `backend/schemas.py` — анкета `StudentProfile` (Pydantic): лише поля анкети в межах шкал датасету, зайве поле — 422;
- що саме знайшла рецензія і як працювати з AI-асистентом — на сторінці уроку в книзі.

[`V1.md`](V1.md) — структура проєкту, як її описав асистент; нижче — його оригінальний README.

## Карта коду

| Файл | Роль |
|---|---|
| `run_backend.py` | запуск Flask-бекенду; якщо моделі ще немає — спершу навчає її (`train_all`) |
| `backend/app.py` | `create_app()`: blueprints, `GET /health`, JSON-помилки 404/500, JSON без `NaN` (`StrictJSONProvider`) |
| `backend/config.py` | шляхи й порти зі змінних: `DATA_DIR`, `MODELS_DIR`, `FLASK_HOST`, `FLASK_PORT`, `FLASK_DEBUG`, `ADMIN_TOKEN`, `BACKEND_URL` |
| `backend/routes/analytics.py` | `/api/summary`, `/api/correlations`, `/api/groups`, `/api/burnout` |
| `backend/routes/ml.py` | `/api/predict`, `/api/clusters`, `/api/anomalies`, `/api/feature-importance`, `/api/train` |
| `backend/schemas.py` | `StudentProfile` — перевірка анкети для `/api/predict` |
| `backend/services/data_service.py` | читання CSV (кеш) і похідні ознаки (`Risk_Score`, `Sleep_deficit` …) |
| `backend/services/analytics_service.py` | статистика, кореляції, групи, розподіли PHQ-9 / GAD-7 |
| `backend/services/ml_service.py` | RandomForest, KMeans, IsolationForest, PCA; збереження моделі в `models/classifier.pkl` |
| `backend/utils/logger.py` | журнал |
| `ui/app.py` | Streamlit: вкладки дашборда |
| `ui/views/*.py` | вкладки: огляд, кореляції, кластери, аномалії, передбачення |
| `ui/charts/plotly_charts.py` | усі графіки Plotly |
| `ui/components/api_client.py` | запити до бекенду (`BACKEND_URL`) з кешем Streamlit |
| `tests/conftest.py`, `tests/test_review.py` | синтетичний датасет, клієнт Flask і 17 тестів рецензії |
| `prompts/` | промпти, за якими AI згенерував проєкт |
| `Dockerfile.backend`, `Dockerfile.streamlit`, `docker-compose.yml` | бекенд (порт 5050) і дашборд (порт 8501) у контейнерах |

## Книга

- [Урок 43 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_43/) — рецензія цього проєкту, ризики AI-інструментів
- [Довідник: Claude Code](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/ai/claude_code/)
- Книга news_hub: [AI-інструменти розробника](https://nikoriakviktor.github.io/news_hub/09_integrations/ai_dev_tools/), [Claude Code — довідник](https://nikoriakviktor.github.io/news_hub/reference/claude_code/)
- Чому статус-коди саме такі (422, 403, 500): [коди статусу](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/status_codes/), [помилки API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/errors/)

## Запуск крок за кроком

### 1. Відкрий термінал у папці проєкту

```bash
cd module_4/lessons/lesson_43_ai_dev_tools/depression_dashboard
```

### 2. Створи віртуальне середовище

Windows (PowerShell):

```powershell
python -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

### 3. Активуй його

Windows (PowerShell):

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 4. Встанови залежності

```bash
python -m pip install -r requirements.txt
```

### 5. Запусти тести (датасет не потрібен)

```bash
python -m pytest
```

Очікувано: `17 passed`.

### 6. Поклади датасети

Датасети в репозиторій не входять. Завантаж із Kaggle і поклади в папку `data/` **поруч** із `depression_dashboard/`
(тобто `lesson_43_ai_dev_tools/data/`), або вкажи іншу папку змінною `DATA_DIR`:

- `Student Depression Dataset.csv` — основний датасет (усі ендпоінти, крім `/api/burnout`);
- `mental_health_burnout_tech_2026.csv` — лише для `/api/burnout` і вкладки PHQ-9 в огляді.

### 7. (За бажанням) токен адміністратора для `POST /api/train`

Без нього перенавчання через API вимкнене (403). Windows (PowerShell):

```powershell
$env:ADMIN_TOKEN = "придумай-довгий-токен"
```

Linux / macOS:

```bash
export ADMIN_TOKEN=придумай-довгий-токен
```

### 8. Запусти бекенд

Перший запуск навчає модель (~30 с) і зберігає її в `models/`.

```bash
python run_backend.py
```

API — <http://127.0.0.1:5050>. Зупинити — `Ctrl+C`.

### 9. Запусти дашборд (у другому терміналі, з активованим `.venv`, у тій самій папці)

```bash
streamlit run ui/app.py
```

### 10. Або все в Docker (замість кроків 2–9; датасети — у `../data`)

```bash
docker compose up --build
```

## Що відкрити

| Адреса | Що там | Що спробувати |
|---|---|---|
| `http://localhost:8501/` | Streamlit-дашборд | пройди вкладки; на «Prediction» зміни повзунки й подивись, як змінюється ризик |
| `http://127.0.0.1:5050/health` | бекенд живий | `{"status": "ok"}` |
| `http://127.0.0.1:5050/api/summary` | KPI датасету | без датасету — 500 `{"error": "internal server error"}`: подивись журнал бекенду |
| `http://127.0.0.1:5050/api/feature-importance` | важливість ознак | ознаки впорядковані за спаданням важливості |
| `POST http://127.0.0.1:5050/api/predict` | передбачення | надішли анкету (приклад нижче) з Postman або `curl`; потім зламай її: `age: -5`, зайве поле, пропущене поле — 422 з переліком полів |

Приклад тіла для `POST /api/predict` (`Content-Type: application/json`):

```json
{"age": 21, "gender": "Female", "sleep_duration": "5-6 hours", "academic_pressure": 4, "work_pressure": 0,
 "study_satisfaction": 2, "job_satisfaction": 0, "work_study_hours": 8, "financial_stress": 4,
 "dietary_habits": "Moderate", "family_history": false, "suicidal_thoughts": false}
```

## Ендпоінти API

Бекенд — Flask без генератора OpenAPI, тому Swagger UI (`/docs`) тут немає: додати його можна лише новою
залежністю (наприклад, `flask-smorest` або `flasgger`). Опис усіх ендпоінтів — у цій таблиці. Помилки — JSON
`{"error": "..."}`.

| Метод | Шлях | Параметри / тіло | Що робить | Відповіді |
|---|---|---|---|---|
| GET | `/health` | — | перевірка, що бекенд живий | 200 `{"status": "ok"}` |
| GET | `/api/summary` | — | KPI датасету: кількість, частка депресії, середні показники | 200; 500 — немає датасету |
| GET | `/api/correlations` | — | кореляції ознак із депресією, від найсильнішої | 200; 500 — немає датасету |
| GET | `/api/groups` | — | частка депресії за сном, харчуванням, стресом, статтю | 200; 500 — немає датасету |
| GET | `/api/burnout` | — | розподіли PHQ-9, GAD-7, burnout з другого датасету | 200; 500 — немає `mental_health_burnout_tech_2026.csv` |
| POST | `/api/predict` | JSON-анкета `StudentProfile` (12 полів, див. приклад; зайві поля заборонені) | імовірність депресії й рівень ризику `Low` / `Medium` / `High` | 200; 422 `{"error": "invalid input", "errors": [{"field", "message"}]}`; 500 — немає датасету для навчання |
| GET | `/api/clusters` | — | KMeans (4 кластери): назви, профілі, координати PCA | 200; 500 — немає датасету |
| GET | `/api/anomalies` | — | IsolationForest: аномальні профілі (до 200) і частка депресії серед них проти загальної | 200; 500 — немає датасету |
| GET | `/api/feature-importance` | — | важливість ознак RandomForest, за спаданням | 200; 500 — немає датасету |
| POST | `/api/train` | заголовок `X-Admin-Token` | перенавчити всі моделі, повертає метрики | 200 `{"status": "ok", "metrics": …}`; 403 — немає або неправильний токен, або `ADMIN_TOKEN` не задано; 500 `{"error": "training failed"}` |
| будь-який | невідомий шлях | — | — | 404 `{"error": "not found"}` |

---

## Оригінальний README (згенерований AI)

# Depression Analytics Platform

Original README (AI-generated), paths updated.

## Architecture

```
depression_dashboard/
├── backend/                  ← Flask REST API
│   ├── app.py                   app factory
│   ├── config.py                paths, ports, ML params
│   ├── routes/
│   │   ├── analytics.py         /api/summary, /api/correlations, /api/groups, /api/burnout
│   │   └── ml.py                /api/predict, /api/clusters, /api/anomalies, /api/train
│   ├── services/
│   │   ├── data_service.py      data loading + feature engineering (cached)
│   │   ├── analytics_service.py correlation, groupby, burnout stats
│   │   └── ml_service.py        RandomForest · KMeans · IsolationForest · PCA
│   └── utils/logger.py
│
├── ui/                       ← Streamlit dashboard
│   ├── app.py                   tab navigation
│   ├── views/
│   │   ├── overview.py          KPI cards, pie chart, burnout stats
│   │   ├── correlations.py      heatmap, correlation bars, group charts
│   │   ├── clustering.py        PCA scatter, radar chart, cluster profiles
│   │   ├── anomalies.py         isolation forest results, feature importance
│   │   └── prediction.py        interactive prediction form + gauge chart
│   ├── charts/plotly_charts.py  all Plotly figure factories
│   └── components/api_client.py requests wrapper + st.cache_data
│
├── data/                     ← CSV datasets (gitignored if large)
├── models/                   ← Saved pkl artifacts (auto-created)
├── requirements.txt
├── Dockerfile.backend
├── Dockerfile.streamlit
└── docker-compose.yml
```

## Datasets

| Dataset | Rows | Purpose |
|---------|------|---------|
| Student Depression Dataset | 27,901 | Primary ML target (binary depression label) |
| Mental Health Burnout Tech 2026 | 100,000 | PHQ-9 / GAD-7 burnout benchmarks |

## Feature Engineering

| Feature | Formula |
|---------|---------|
| `Risk_Score` | `0.3×academic_pressure + 0.3×financial_stress + 0.2×work_hours − 0.2×sleep_hours` |
| `Pressure_Sum` | `academic_pressure + work_pressure` |
| `Satisfaction_Sum` | `study_satisfaction + job_satisfaction` |
| `Sleep_deficit` | `max(0, 7 − sleep_hours)` |
| `Sleep_hours` | Mapped from text → float midpoints |

## ML Pipeline

| Model | Purpose |
|-------|---------|
| `RandomForestClassifier` | Depression prediction (binary) |
| `KMeans(k=4)` | Behavioral clustering |
| `IsolationForest` | High-risk anomaly detection |
| `PCA(n=2)` | Cluster visualization projection |

## Running Locally

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Start Flask backend (auto-trains models on first run)
python run_backend.py
# → http://localhost:5050

# 3. Start Streamlit (new terminal)
streamlit run ui/app.py
# → http://localhost:8501
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| GET | `/api/summary` | Dataset KPIs and stats |
| GET | `/api/correlations` | Correlation matrix + top predictors |
| GET | `/api/groups` | Depression rate by sleep / diet / stress / gender |
| GET | `/api/burnout` | PHQ-9 / GAD-7 distributions |
| POST | `/api/predict` | Depression probability for given profile |
| GET | `/api/clusters` | KMeans cluster assignments + PCA coords |
| GET | `/api/anomalies` | IsolationForest outliers |
| GET | `/api/feature-importance` | RandomForest feature importance |
| POST | `/api/train` | Re-train all models (header `X-Admin-Token`) |

## Docker

```bash
docker compose up --build
# backend → http://localhost:5050
# dashboard → http://localhost:8501
```

## Dashboard Tabs

| Tab | Content |
|-----|---------|
| 📊 Overview | KPI cards, depression pie, burnout PHQ-9, feature stats table |
| 📈 Correlations | Heatmap, correlation bar chart, group analysis charts |
| 🧠 Clustering | PCA scatter, radar chart, cluster profile table |
| ⚠️ Anomaly Detection | Isolation Forest scatter, high-risk profiles, feature importance |
| 🤖 Prediction | Interactive sliders → gauge chart → risk level |
