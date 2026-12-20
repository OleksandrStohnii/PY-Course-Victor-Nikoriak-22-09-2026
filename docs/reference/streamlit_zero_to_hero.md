# Streamlit від нуля: будуємо Bistro Analytics крок за кроком

На цій сторінці ми з нуля збираємо дашборд ресторану з [уроку 8](../modules/m1/lesson_08.md) — **Bistro Analytics**. Логіка вже готова: чисті функції в `pipeline.py` (predicates, transformers, reducers). Ми додаємо лише інтерфейс — по одній темі Streamlit на крок.

Кожен крок — окремий робочий файл у папці [`restaurant_dashboard`](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/tree/main/module_1/lessons/lesson_08_functions/restaurant_dashboard). Запусти його, подивись результат, порівняй з попереднім кроком — і лише тоді читай пояснення.

```bash
pip install -r requirements.txt          # streamlit, plotly, seaborn
cd module_1/lessons/lesson_08_functions/restaurant_dashboard
streamlit run step_01_run.py
```

| Крок | Файл | Тема | Що з'являється в дашборді |
|---|---|---|---|
| 1 | `step_01_run.py` | запуск | заголовок і кількість чеків |
| 2 | `step_02_rerun.py` | **модель перезапуску** | кнопка «випадковий чек» і лог у терміналі |
| 3 | `step_03_output.py` | виведення | чотири KPI |
| 4 | `step_04_widgets.py` | віджети | фільтри дня, зміни, кількості гостей |
| 5 | `step_05_layout.py` | макет | бічна панель, KPI в рядок, вкладки |
| 6 | `step_06_charts.py` | дані й графіки | графік виручки, таблиця топ-5 |
| 7 | `step_07_state.py` | стан | кнопка «Скинути фільтри» |
| 8 | `step_08_cache.py` | кеш | дані завантажуються один раз |
| 9 | `step_09_forms_files.py` | форми й файли | свій CSV, новий чек через форму, завантаження звіту |
| 10 | `step_10_pages.py` | кілька сторінок | «Огляд» і «Чеки» в меню |
| 11 | `app.py` | архітектура | повний дашборд: 6 графіків, таблиці, пояснення |
| 12 | `test_app.py`, `Dockerfile` | продакшн | тести інтерфейсу, контейнер |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;

    subgraph A["основа: скрипт → сторінка"]
        direction LR
        S1["1 запуск"] --> S2["2 перезапуск"] --> S3["3 KPI"] --> S4["4 фільтри"]
    end
    subgraph B["дашборд"]
        direction LR
        S5["5 макет"] --> S6["6 графіки"] --> S7["7 стан"] --> S8["8 кеш"]
    end
    subgraph C["застосунок"]
        direction LR
        S9["9 форми й файли"] --> S10["10 сторінки"] --> S11["11 app.py"] --> S12["12 тести й Docker"]
    end
    A --> B --> C

    class S1,S3,S4,S5,S6,S9,S10 step
    class S2,S7,S8 warning
    class S11,S12 success
```

Помаранчеві кроки — **2, 7 і 8** — найважливіші. Хто зрозумів перезапуск скрипту, той розуміє, навіщо стан і кеш. Хто пропустив — бачить у Streamlit «магію» і дивні баги.

Повний опис кожної функції — у [довіднику Streamlit](streamlit.md). Тут — лише те, що потрібно для кроку.

---

## Крок 1. Перший запуск { #step-1 }

**Задача.** Показати дані з `pipeline.py` не в терміналі, а на веб-сторінці.

```python
# step_01_run.py
import streamlit as st

from pipeline import load_orders

st.title("🍽️ Bistro Analytics")

orders = load_orders()
st.write("Чеків у базі:", len(orders))
st.write("Перший чек:", orders[0]._asdict())
```

```bash
streamlit run step_01_run.py
```

**Результат:** у браузері на `http://localhost:8501`:

![Крок 1: заголовок, 244 чеки і перший чек як JSON](img/streamlit_steps/step_01_run.png)

**Що сталося.** `load_orders()` — та сама функція з уроку 8, що повертає `list[Order]`. Streamlit її не змінює: ми лише замінили `print` на `st.write`. `._asdict()` перетворює `NamedTuple` на словник, а `st.write` показує словник як JSON-дерево.

**Правило.** Запуск — `streamlit run файл.py`, не `python файл.py`. Детальніше й про типову помилку — [довідник, розділ 1](streamlit.md#run).

---

## Крок 2. Модель перезапуску { #step-2 }

**Задача.** Кнопка «Показати випадковий чек». І подивитись, що відбувається в терміналі після кожного кліку.

```python
# step_02_rerun.py — нове порівняно з кроком 1
print("▶ скрипт стартував")
orders = load_orders()
print(f"  load_orders(): {len(orders)} чеків")

# ...
if st.button("Показати випадковий чек"):
    order = random.choice(orders)
    print("  кнопка натиснута, обрано:", order)
    st.write(order._asdict())
```

**Результат.** Відкрили сторінку і двічі натиснули кнопку. У терміналі (випадкові чеки в тебе будуть інші):

```text
▶ скрипт стартував
  load_orders(): 244 чеків
▶ скрипт стартував
  load_orders(): 244 чеків
  кнопка натиснута, обрано: Order(total_bill=13.13, tip=2.0, sex='Male', smoker='No', day='Sun', time='Dinner', size=2)
▶ скрипт стартував
  load_orders(): 244 чеків
  кнопка натиснута, обрано: Order(total_bill=11.17, tip=1.5, sex='Female', smoker='No', day='Thur', time='Lunch', size=2)
```

![Крок 2: кнопка і випадковий чек](img/streamlit_steps/step_02_rerun.png)

**Що сталося.** Кожен клік **виконує весь файл знову, від першого рядка до останнього**. Тому `▶ скрипт стартував` друкується тричі, а `load_orders()` тричі читає дані. `st.button` повертає `True` лише в тому запуску, що стався через клік.

**Правило.** Streamlit-застосунок — це скрипт, який перезапускається після кожної дії користувача. З цього випливає все інше: звичайні змінні живуть один запуск ([крок 7](#step-7)), а дорогі операції треба кешувати ([крок 8](#step-8)). Детальніше — [довідник, розділ 2](streamlit.md#rerun).

??? question "Перевір себе"

    Скільки разів виконається `load_orders()`, якщо відкрити сторінку і натиснути кнопку п'ять разів?

??? success "Відповідь"

    Шість: один раз при відкритті і по разу на кожен клік. Саме це виправить кеш у кроці 8.

---

## Крок 3. Виведення: KPI { #step-3 }

**Задача.** Замість сирих чеків показати чотири ключові показники: виручку, чайові, середній чек, середній відсоток чайових.

```python
# step_03_output.py
from pipeline import calc_kpis, enrich_all, load_orders

orders = load_orders()
kpis = calc_kpis(enrich_all(orders))      # transformer → reducer, як в уроці 8

st.caption(f"Аналітика ресторану · {kpis['count']} чеків")
st.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
st.metric("✨ Чайові", f"${kpis['tips']:,.0f}")
st.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
st.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")
```

![Крок 3: чотири KPI одне під одним](img/streamlit_steps/step_03_output.png)

**Що сталося.** `calc_kpis()` — reducer: багато чеків → один словник чисел. `st.metric` показує число великим шрифтом з підписом. Форматування — звичайні f-рядки: `:,.0f` додає розділювач тисяч, `.2f` — два знаки після коми.

**Правило.** Інтерфейс не рахує сам — він викликає функцію і показує результат. KPI стоять одне під одним, бо елементи з'являються в порядку виконання коду. Як поставити їх у рядок — у [кроці 5](#step-5). Інші елементи виведення — [довідник, розділ 3](streamlit.md#output).

---

## Крок 4. Віджети: фільтри { #step-4 }

**Задача.** Користувач обирає дні, зміну й кількість гостей — і KPI перераховуються лише для цих чеків.

```python
# step_04_widgets.py
days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
times = st.multiselect("Зміна", list(TIME_UA), default=list(TIME_UA), format_func=TIME_UA.get)
size_range = st.slider("Гостей за столом", 1, 6, (1, 6))

filtered = apply_filters(
    orders, days, times,
    smoker=list(SMOKER_UA), size_range=size_range, bill_range=(0.0, 55.0), sexes=list(SEX_UA),
)
if not filtered:
    st.warning("Немає чеків для вибраних фільтрів.")
    st.stop()

kpis = calc_kpis(enrich_all(filtered))
st.caption(f"{kpis['count']} з {len(orders)} чеків")
```

![Крок 4: фільтри над KPI](img/streamlit_steps/step_04_widgets.png)

**Результат.** Залишили лише суботу — `87 з 244 чеків`, виручка `$1,778`. Прибрали всі дні — жовте попередження, а KPI зникли.

**Що сталося.** Віджет — це функція, що **повертає** поточне значення: `st.multiselect` — список обраних кодів (`['Sat']`), `st.slider` з кортежем `(1, 6)` — пару чисел. Ці значення йдуть просто в аргументи `apply_filters()` — predicates з уроку 8. `format_func=DAY_UA.get` показує «Субота», але повертає код `"Sat"`, з яким працює логіка. `st.stop()` зупиняє скрипт: решта сторінки не малюється.

**Правило.** Змінив фільтр → скрипт перезапустився → віджет повернув нове значення → функція отримала новий аргумент. Таблиця всіх віджетів і що вони повертають — [довідник, розділ 4](streamlit.md#widgets).

---

## Крок 5. Макет: бічна панель, колонки, вкладки { #step-5 }

**Задача.** Фільтри заважають — сховати їх у бічну панель. KPI поставити в рядок. Підготувати вкладки під графік і таблицю.

```python
# step_05_layout.py — нове порівняно з кроком 4
st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")

with st.sidebar:                                  # усе всередині — у бічній панелі
    st.header("Фільтри")
    days = st.multiselect(...)
    times = st.multiselect(...)
    size_range = st.slider(...)

k1, k2, k3, k4 = st.columns(4)                    # чотири колонки
k1.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
k2.metric("✨ Чайові", f"${kpis['tips']:,.0f}")
# ...

tab_summary, tab_orders = st.tabs(["📊 Підсумок", "📋 Чеки"])
with tab_summary:
    st.write(f"Середній стіл — {kpis['avg_size']} гостя.")
```

![Крок 5: фільтри в бічній панелі, KPI в рядок, вкладки](img/streamlit_steps/step_05_layout.png)

**Що сталося.** Код фільтрів не змінився — змінилось лише **куди** він малює. `with st.sidebar:` кладе елементи в бічну панель, `st.columns(4)` повертає чотири контейнери, і `k1.metric(...)` малює в першому з них. `layout="wide"` розтягує сторінку на всю ширину вікна.

**Правило.** Контейнер обирають двома способами: блоком `with контейнер:` (для кількох елементів) або методом `контейнер.елемент(...)` (для одного). Усі контейнери — [довідник, розділ 5](streamlit.md#layout).

---

## Крок 6. Дані й графіки { #step-6 }

**Задача.** Графік виручки по днях і таблиця п'яти чеків з найбільшими чайовими.

Тепер замість окремих `apply_filters` → `enrich_all` → `calc_kpis` викликаємо одну функцію з уроку 8 — `run_pipeline()`. Вона повертає словник з усім потрібним: `kpis`, `by_day`, `top_tips`…

```python
# step_06_charts.py
data = run_pipeline(orders, days, times, list(SMOKER_UA), size_range, (0.0, 55.0), list(SEX_UA))

tab_chart, tab_orders = st.tabs(["📊 Виручка по днях", "📋 Топ-5 за чайовими"])
with tab_chart:
    rows = data["by_day"]
    fig = go.Figure(go.Bar(
        x=[r["day_ua"] for r in rows], y=[r["revenue"] for r in rows], marker_color="#2a78d6",
        text=[f"${r['revenue']:,.0f}" for r in rows], textposition="outside", cliponaxis=False,
    ))
    fig.update_layout(height=320, margin={"t": 30, "b": 10}, yaxis_title="Виручка, $")
    st.plotly_chart(fig)
with tab_orders:
    st.dataframe(
        [{"День": o.day_ua, "Зміна": o.time_ua, "Гостей": o.size,
          "Рахунок": o.total_bill, "Чайові": o.tip, "Чайові, %": o.tip_pct}
         for o in data["top_tips"]],
        hide_index=True,
        column_config={
            "Рахунок": st.column_config.NumberColumn("Рахунок, $", format="$%.2f"),
            "Чайові": st.column_config.NumberColumn("Чайові, $", format="$%.2f"),
        },
    )
```

![Крок 6: графік виручки по днях у вкладці](img/streamlit_steps/step_06_charts.png)

**Що сталося.** Графік будує Plotly — Streamlit лише показує готову фігуру через `st.plotly_chart(fig)`. `st.dataframe` приймає звичайний список словників, pandas не потрібен; `column_config` задає формат колонок (`$19.79` замість `19.79`).

**Правило.** Дані для графіків готує логіка (`group_by_day()` — reducer), а інтерфейс лише перекладає їх у фігуру. Вбудовані графіки, формати колонок, редагована таблиця — [довідник, розділ 6](streamlit.md#data).

---

## Крок 7. Стан: кнопка «Скинути фільтри» { #step-7 }

**Задача.** Користувач наклацав фільтрів і хоче повернути все як було — однією кнопкою.

Наївна спроба — `if st.button("Скинути"): days = list(DAY_UA)` — не працює: віджети вже створені вище в цьому запуску, і в наступному запуску вони знову покажуть те, що обрав користувач. Значення віджета треба змінювати **через `st.session_state` і до того, як віджет створено**.

```python
# step_07_state.py
DEFAULTS = {                     # початкові значення — в одному місці
    "f_day": list(DAY_UA),
    "f_time": list(TIME_UA),
    "f_size": (1, 6),
}


def reset_filters():
    """Колбек: виконується ДО перезапуску, тому може змінювати значення віджетів."""
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

with st.sidebar:
    days = st.multiselect("День", list(DAY_UA), format_func=DAY_UA.get, key="f_day")
    times = st.multiselect("Зміна", list(TIME_UA), format_func=TIME_UA.get, key="f_time")
    size_range = st.slider("Гостей за столом", 1, 6, key="f_size")
    st.button("Скинути фільтри", on_click=reset_filters)
```

![Крок 7: кнопка «Скинути фільтри» в бічній панелі](img/streamlit_steps/step_07_state.png)

**Результат.** Обрали лише неділю — виручка `$1,627`. Натиснули «Скинути фільтри» — знову всі чотири дні й `$4,828`.

**Що сталося.**

1. `key="f_day"` — віджет зберігає своє значення в `st.session_state["f_day"]`. Цей словник **переживає перезапуски**, на відміну від звичайних змінних.
2. `setdefault` кладе початкове значення лише в першому запуску. Тому у віджетів немає `default=`: одне джерело правди — `DEFAULTS`.
3. `on_click=reset_filters` — колбек. Streamlit викликає його після кліку, але **перед** перезапуском. На момент колбека віджетів ще немає, тож змінювати їхні значення можна.

```mermaid
sequenceDiagram
    participant U as Користувач
    participant S as Streamlit
    participant C as reset_filters()
    participant A as step_07_state.py

    U->>S: клік «Скинути фільтри»
    S->>C: спершу колбек
    C->>S: session_state[f_day] = усі дні
    S->>A: перезапуск згори донизу
    A->>S: multiselect(key="f_day") → усі дні
    S->>U: сторінка зі скинутими фільтрами
```

**Правило.** Значення, що має жити довше за один клік, — у `st.session_state`. Змінювати значення віджета — у колбеку або до створення віджета; після — `StreamlitWidgetAlreadyInstantiatedError`. Детальніше — [довідник, розділ 7](streamlit.md#state).

---

## Крок 8. Кеш: дані один раз { #step-8 }

**Задача.** Із кроку 2 ми знаємо: кожен клік знову читає 244 чеки. Поки це маленький файл, різниці не видно. Але з базою даних чи API кожен клік гальмував би сторінку.

```python
# step_08_cache.py
@st.cache_data
def cached_orders():
    print("  cached_orders(): завантажую чеки")   # видно лише при першому виклику
    return load_orders()


print("▶ скрипт стартував")
orders = cached_orders()

with st.sidebar:
    days = st.multiselect(...)
    if st.button("Оновити дані"):
        cached_orders.clear()          # наступний виклик завантажить чеки заново
        st.rerun()
```

**Результат.** Відкрили сторінку і двічі змінили фільтр. Порівняй з кроком 2:

```text
▶ скрипт стартував
  cached_orders(): завантажую чеки
▶ скрипт стартував
▶ скрипт стартував
```

![Крок 8: виручка і кнопка «Оновити дані»](img/streamlit_steps/step_08_cache.png)

**Що сталося.** Скрипт так само перезапускається на кожну зміну, але `cached_orders()` виконалась лише в першому запуску. Далі `@st.cache_data` повертає збережений результат (копію, тож випадково зіпсувати кеш не вийде). `cached_orders.clear()` скидає кеш — так працює кнопка «Оновити дані».

**Правило.** Дані (файл, запит до API) — `@st.cache_data`; ресурси, які не можна копіювати (з'єднання з БД, модель), — `@st.cache_resource`. Функція під кешем має залежати лише від своїх аргументів — як чиста функція з уроку 8. Параметри `ttl`, `max_entries` — [довідник, розділ 8](streamlit.md#cache).

---

## Крок 9. Форми й файли { #step-9 }

**Задача.** Три нові можливості: завантажити свій CSV з чеками замість демо-даних, додати чек вручну, завантажити чеки собі у файл.

```python
# step_09_forms_files.py — головне
def read_csv(uploaded_file):
    """UploadedFile → list[Order]: той самий transformer orders_from_rows(), що й для seaborn."""
    text = uploaded_file.getvalue().decode("utf-8")
    return orders_from_rows(csv.DictReader(io.StringIO(text)))


st.session_state.setdefault("added", [])     # чеки, додані через форму

with st.sidebar:
    uploaded = st.file_uploader("Свій CSV з чеками", type=["csv"])

orders = read_csv(uploaded) if uploaded is not None else cached_orders()
orders = orders + st.session_state.added

with st.form("new_order", clear_on_submit=True):      # жодного перезапуску, поки не натиснуто «Додати»
    bill = c1.number_input("Рахунок, $", 1.0, 500.0, 20.0)
    # ... ще 6 полів
    if st.form_submit_button("Додати"):
        st.session_state.added.append(Order(bill, tip, sex, smoker, day, time, int(size)))
        st.rerun()                                     # перемалювати KPI з новим чеком

st.download_button("⬇️ Завантажити чеки (CSV)", data=to_csv(orders),
                   file_name="orders.csv", mime="text/csv")
```

![Крок 9: завантаження CSV, форма нового чека, кнопка завантаження](img/streamlit_steps/step_09_forms_files.png)

**Результат.** Ввели рахунок $100 і натиснули «Додати» — `🧾 Чеків: 245`, виручка `$4,928`, «Додано вручну: 1».

**Що сталося.**

- **Файл.** `st.file_uploader` повертає `None` або `UploadedFile` — об'єкт, схожий на відкритий файл. Далі — **той самий** transformer `orders_from_rows()`, що перетворює рядки seaborn на `Order`. Логіку не довелось змінювати: вона приймає будь-які рядки з потрібними ключами.
- **Форма.** Поки користувач заповнює сім полів, скрипт не перезапускається жодного разу. Перезапуск — лише після «Додати». Без форми кожне поле перераховувало б сторінку.
- **Стан.** Додані чеки живуть у `st.session_state.added` — інакше зникли б на наступному кліку.
- **Звіт.** `st.download_button` віддає рядок CSV як файл.

**Правило.** Кілька полів, які мають сенс лише разом, — у `st.form`. Деталі й обмеження форм — [довідник, розділ 10](streamlit.md#forms); файли — [розділ 15](streamlit.md#files).

---

## Крок 10. Кілька сторінок { #step-10 }

**Задача.** Розвести дашборд на дві сторінки: «Огляд» (KPI і графік) і «Чеки» (уся таблиця). Фільтр — спільний.

```python
# step_10_pages.py
def overview_page():
    st.title("📊 Огляд")
    # KPI і графік з data


def orders_page():
    st.title("📋 Чеки")
    st.dataframe(...)
    st.page_link(OVERVIEW, label="← До огляду")


# Спільне для всіх сторінок: фільтри й один виклик pipeline
with st.sidebar:
    days = st.multiselect(...)
data = run_pipeline(cached_orders(), days, ...)

OVERVIEW = st.Page(overview_page, title="Огляд", icon="📊", default=True)
ORDERS = st.Page(orders_page, title="Чеки", icon="📋")
page = st.navigation([OVERVIEW, ORDERS])
page.run()                       # виконати обрану сторінку
```

=== "Огляд"

    ![Крок 10: сторінка «Огляд»](img/streamlit_steps/step_10_pages.png)

=== "Чеки"

    ![Крок 10: сторінка «Чеки» з таблицею](img/streamlit_steps/step_10_pages_orders.png)

**Що сталося.** `st.Page` робить сторінку з функції (або з окремого файлу), `st.navigation` — меню в бічній панелі. Код до `page.run()` виконується на кожній сторінці — тому фільтр і `run_pipeline()` спільні. `page.run()` викликає функцію обраної сторінки.

**Правило.** Спільне — до `page.run()`, своє — у функції сторінки. Сторінки з окремих файлів, розділи меню, `st.switch_page` — [довідник, розділ 14](streamlit.md#pages).

---

## Крок 11. Повний дашборд: `app.py` { #step-11 }

**Задача.** Зібрати все разом: усі шість фільтрів, чотири KPI, шість графіків, таблиці, кнопка скидання, пояснення «як це працює».

```bash
streamlit run app.py
```

![Крок 11: повний дашборд Bistro Analytics](img/streamlit_steps/app.png)

Відкрий [`app.py`](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_1/lessons/lesson_08_functions/restaurant_dashboard/app.py) і знайди в ньому кожен із кроків 1–8. Нового там майже немає — лише більше графіків тим самим способом.

**Архітектура.** Подивись, на чому тримається весь дашборд:

```python
data = run_pipeline(ALL_ORDERS, days, times, smoker, size_range, bill_range, sexes)
```

Один виклик на кожен перезапуск. `app.py` читає фільтри, викликає логіку і малює результат — і жодного обчислення сам. `pipeline.py` не імпортує `streamlit` взагалі.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;

    W["app.py: фільтри<br>st.multiselect, st.slider"]
    P["pipeline.py: run_pipeline(...)<br>без import streamlit"]
    V["app.py: KPI, графіки,<br>таблиці"]
    T1["test_pipeline.py<br>логіка без браузера"]
    T2["test_app.py<br>інтерфейс без браузера"]

    W -->|"аргументи"| P
    P -->|"словник результатів"| V
    T1 --> P
    T2 --> W

    class W,V step
    class P success
    class T1,T2 decision
```

Що це дає:

- **Логіку можна перевірити без Streamlit і без інтернету**: `python test_pipeline.py`.
- **Інтерфейс можна замінити**: той самий `run_pipeline()` працює в ноутбуці, Telegram-боті чи FastAPI ([урок 38](../modules/m4/lesson_38.md)). Так зроблено й у [уроці 33](../modules/m4/lesson_33_deep.md): Streamlit-карта — лише один із клієнтів Meteo API.
- **Нове джерело даних не ламає логіку**: у кроці 9 CSV від користувача пройшов через той самий `orders_from_rows()`.

Детальніше — [довідник, розділ 18](streamlit.md#architecture).

---

## Крок 12. Продакшн: тести й Docker { #step-12 }

**Задача.** Переконатися, що дашборд не зламається після наступної зміни, і запакувати його так, щоб запустити на будь-якому сервері.

### Тести інтерфейсу

`AppTest` запускає `app.py` без браузера: можна змінювати фільтри з коду й перевіряти, що показано.

```python
# test_app.py
from streamlit.testing.v1 import AppTest

TIMEOUT = 60   # перший запуск завантажує дані


def run_app():
    return AppTest.from_file("app.py", default_timeout=TIMEOUT).run()


def test_app_starts_with_all_orders():
    at = run_app()
    assert not at.exception
    assert at.title[0].value == "🍽️ Bistro Analytics"
    assert "244 з 244 чеків" in at.caption[0].value
    assert len(at.metric) == 4


def test_day_filter_changes_kpis():
    at = run_app()
    revenue_all = at.metric[0].value

    at.multiselect(key="f_day").set_value(["Sat"]).run()

    assert "87 з 244 чеків" in at.caption[0].value
    assert at.metric[0].value != revenue_all


def test_empty_filter_shows_warning():
    at = run_app()
    at.multiselect(key="f_day").set_value([]).run()

    assert "Немає чеків" in at.warning[0].value
    assert len(at.metric) == 0          # st.stop(): KPI не намальовані


def test_reset_button_restores_defaults():
    at = run_app()
    at.multiselect(key="f_day").set_value(["Sun"]).run()

    at.button[0].click().run()          # «Скинути фільтри»

    assert at.multiselect(key="f_day").value == ["Thur", "Fri", "Sat", "Sun"]
    assert "244 з 244 чеків" in at.caption[0].value
```

```bash
pytest test_app.py test_pipeline.py
```

```text
.........                                                                [100%]
9 passed
```

Чотири тести інтерфейсу і п'ять тестів логіки. Більшість перевірок — на логіку (`test_pipeline.py`): вони швидкі й не потребують інтернету. Тести інтерфейсу лише переконуються, що віджети правильно пов'язані з `run_pipeline()`.

### Docker

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pipeline.py app.py ./

EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
```

```bash
docker build -t bistro .
docker run -p 8501:8501 bistro      # → http://localhost:8501
```

- `--server.address=0.0.0.0` — інакше застосунок у контейнері не видно ззовні.
- `HEALTHCHECK` звертається до `/_stcore/health`: Docker бачить, чи сервер живий.
- У контейнер потрапляють лише `pipeline.py` і `app.py` — кроки й тести там не потрібні.

Секрети, `config.toml`, Streamlit Community Cloud і nginx — [довідник, розділи 17 і 20](streamlit.md#config).

---

## Що далі: зроби сам

Кожна задача — новий крок до того самого дашборда. Логіку додавай у `pipeline.py` (з тестом у `test_pipeline.py`), інтерфейс — в `app.py`.

1. **Новий фільтр.** «Лише чеки, де чайові більше за N %»: новий predicate `pred_tip_pct`, параметр в `apply_filters`, слайдер у бічній панелі, значення в `DEFAULTS`.
2. **Новий KPI.** «Середня кількість гостей» — значення вже є в `calc_kpis()`, додай п'яту колонку.
3. **Посилання з фільтром.** Збережи обрані дні в адресі сторінки через `st.query_params`, щоб посиланням можна було поділитися ([довідник, розділ 14](streamlit.md#pages)).
4. **Свій звіт.** Кнопка «Завантажити звіт по днях» з `group_by_day()` у CSV.
5. **Тест.** Напиши `AppTest`, що перевіряє твій новий фільтр.
