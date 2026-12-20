# Bistro Analytics — дашборд ресторану

Міні-проєкт до [уроку 8 «Функції»](../../../../docs/modules/m1/lesson_08.md). Той самий підхід, що в уроці: логіка — окремими чистими функціями, а інтерфейс лише викликає їх.

Дашборд показує 244 реальні чеки ресторану (набір `tips` з seaborn). Фільтри на бічній панелі: день, зміна, курці, стать, кількість гостей, сума рахунку. Після кожної зміни перераховуються KPI, шість графіків і таблиці.

## Запуск

```bash
pip install -r requirements.txt          # streamlit, plotly, seaborn
cd module_1/lessons/lesson_08_functions/restaurant_dashboard
streamlit run app.py
```

Браузер відкриє `http://localhost:8501`. Під час першого запуску seaborn завантажує набір `tips` з інтернету.

Як влаштований Streamlit (перезапуск скрипту, віджети, `session_state`, `cache_data`) — [довідник Streamlit](../../../../docs/reference/streamlit.md).

## Від нуля: 12 кроків

Той самий дашборд можна зібрати з нуля, по одній темі Streamlit на крок. Пояснення до кожного кроку — на сторінці [Streamlit від нуля: будуємо Bistro Analytics](../../../../docs/reference/streamlit_zero_to_hero.md).

| Крок | Файл | Тема |
|---|---|---|
| 1 | `step_01_run.py` | запуск |
| 2 | `step_02_rerun.py` | модель перезапуску (дивись у термінал) |
| 3 | `step_03_output.py` | виведення: KPI |
| 4 | `step_04_widgets.py` | віджети: фільтри |
| 5 | `step_05_layout.py` | макет: бічна панель, колонки, вкладки |
| 6 | `step_06_charts.py` | дані й графіки |
| 7 | `step_07_state.py` | стан: «Скинути фільтри» |
| 8 | `step_08_cache.py` | кеш |
| 9 | `step_09_forms_files.py` | форми й файли |
| 10 | `step_10_pages.py` | кілька сторінок |
| 11 | `app.py` | повний дашборд |
| 12 | `test_app.py`, `Dockerfile` | тести інтерфейсу, контейнер |

```bash
streamlit run step_01_run.py
```

## Файли

| Файл | Що всередині |
|---|---|
| `pipeline.py` | дані й чисті функції: predicates `pred_*` і `apply_filters`, transformers `enrich_order` / `enrich_all`, reducers `calc_kpis`, `group_by_*`, `top_by_tip_pct`, оркестратор `run_pipeline` |
| `app.py` | інтерфейс на Streamlit: фільтри → `run_pipeline(...)` → KPI, графіки, таблиці |
| `test_pipeline.py` | перевірки функцій на маленькому наборі чеків: `python test_pipeline.py` |
| `test_app.py` | тести інтерфейсу без браузера (`AppTest`): `pytest test_app.py` |
| `step_01_run.py` … `step_10_pages.py` | дашборд з нуля, по кроку на тему Streamlit |
| `requirements.txt`, `Dockerfile` | залежності й контейнер: `docker build -t bistro .` |

Докладний розбір алгоритму зі схемами — [`restaurant_dashboard_alg.md`](../restaurant_dashboard_alg.md).

## Як це пов'язано з уроком 8

```text
filtered = apply_filters(orders, days, times, ...)   # predicates: хто входить?
enriched = enrich_all(filtered)                      # transformer: яка форма?
kpis     = calc_kpis(enriched)                       # reducer: яка відповідь?
```

Streamlit після кожної зміни фільтра перезапускає `app.py` згори донизу. Тому весь інтерфейс — це одна «рамка» навколо виклику `run_pipeline(...)`. Функції в `pipeline.py` нічого не малюють і не друкують: їх можна перевірити окремо (`test_pipeline.py`) і підключити до іншого інтерфейсу — ноутбука, вебсторінки чи Telegram-бота.

## Спробуй сам

1. Додай фільтр «лише чеки, де чайові більше за N %»: новий predicate у `pipeline.py`, параметр у `apply_filters`, слайдер у `app.py`.
2. Додай KPI «середня кількість гостей» — значення вже є в `calc_kpis`.
3. Напиши тест для свого predicate в `test_pipeline.py`.
