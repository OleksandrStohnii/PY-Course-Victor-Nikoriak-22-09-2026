# Довідник: Streamlit — веб-інтерфейс на Python

Streamlit перетворює звичайний Python-скрипт на веб-сторінку: фільтри, кнопки, таблиці, графіки. Без HTML, CSS і JavaScript. Ти пишеш `st.slider(...)`, а в браузері з'являється повзунок, і його значення одразу повертається у твою змінну.

У курсі на Streamlit зроблені інтерфейси кількох проєктів:

| Урок | Застосунок | Що там видно зі Streamlit |
|---|---|---|
| [8. Функції](../modules/m1/lesson_08.md) | `restaurant_dashboard` — Bistro Analytics | фільтри в бічній панелі, `session_state`, `cache_data`, KPI, графіки Plotly |
| [9](../modules/m1/lesson_09.md), [12](../modules/m1/lesson_12.md), [17](../modules/m1/lesson_17.md). Практикуми | `taxi_lab` | вкладки, прогрес довгих дослідів, порівняння алгоритмів |
| 13. Модулі | `calculator_project/streamlit_calculator.py` | той самий модуль-калькулятор з новим інтерфейсом |
| [33. REST API](../modules/m4/lesson_33_deep.md) | `weather_map` | інтерфейс — лише клієнт API, карта погоди |
| 38. FastAPI | `fastapi_demo/streamlit_demo.py` | Streamlit ходить у власний FastAPI |
| [43. AI-інструменти](../modules/m4/lesson_43.md) | `depression_dashboard` | багатосторінковий застосунок, тести через `AppTest` |

Перша частина сторінки — **основа**, без якої не працює жоден застосунок: запуск, модель перезапуску, віджети, макет, стан і кеш. Друга — **поглиблення**: форми, фрагменти, діалоги, кілька сторінок, файли, чат, секрети, тести, деплой і [як Streamlit влаштований усередині](#internals). Читай друге, коли воно знадобиться. Якщо вчиш Streamlit з нуля — почни з [покрокового маршруту на прикладі Bistro Analytics](streamlit_zero_to_hero.md).

!!! info "Версія"
    Приклади перевірено на Streamlit **1.67**. Встановлену версію покаже `streamlit version`.

---

## Основа

### 1. Перший застосунок і запуск { #run }

```bash
pip install streamlit
```

Файл `hello.py`:

```python
import streamlit as st

st.title("Привіт, Streamlit")
name = st.text_input("Як тебе звати?")
if name:
    st.write(f"Радий бачити, {name}!")
```

Запуск — **не** `python hello.py`, а:

```bash
streamlit run hello.py
# якщо команда streamlit не знайдена (часто в Windows PowerShell):
python -m streamlit run hello.py
```

Streamlit запускає локальний вебсервер і відкриває браузер на `http://localhost:8501`. Зупинити сервер — `Ctrl+C` у терміналі.

| Команда | Навіщо |
|---|---|
| `streamlit run app.py` | запустити застосунок |
| `streamlit run app.py --server.port 8502` | інший порт, якщо 8501 зайнятий |
| `streamlit run app.py --server.headless true` | не відкривати браузер (сервер, Docker) |
| `streamlit hello` | вбудована демонстрація можливостей |
| `streamlit version` | версія |
| `streamlit cache clear` | очистити кеш на диску |

**Зберіг файл — сторінка оновилась.** Після збереження `app.py` у правому верхньому куті з'являється *Rerun* / *Always rerun*. «Always rerun» перезапускає застосунок після кожного збереження — зручно, поки пишеш код.

#### Типова помилка: `python app.py`

Якщо запустити файл звичайним Python, сервер не стартує, сторінки немає, а термінал заповнюють попередження:

```text
WARNING streamlit.runtime.scriptrunner_utils.script_run_context: Thread 'MainThread': missing ScriptRunContext! This warning can be ignored when running in bare mode.
WARNING streamlit.runtime.state.session_state_proxy: Session state does not function when running a script without `streamlit run`
```

Нічого не зламано, просто скрипт виконано без Streamlit-сервера («bare mode»). Щоб `python app.py` теж працював, на початку файлу (до решти коду) можна додати перезапуск через `streamlit run`. Так зроблено в `restaurant_dashboard/app.py`:

```python
import sys

import streamlit as st
from streamlit import runtime

if __name__ == "__main__" and not runtime.exists():
    from streamlit.web import cli as stcli

    sys.argv = ["streamlit", "run", __file__, *sys.argv[1:]]
    sys.exit(stcli.main())
```

`runtime.exists()` дає `True`, коли файл уже виконує Streamlit-сервер, тож при `streamlit run` цей блок нічого не робить.

---

### 2. Головна ідея: скрипт перезапускається згори донизу { #rerun }

Це найважливіше на сторінці. Більшість дивних помилок у Streamlit — від того, що цю ідею пропустили.

**Задача.** Лічильник: кнопка `+1` і число під нею.

```python
import streamlit as st

count = 0
if st.button("+1"):
    count += 1
st.write("Лічильник:", count)
print("скрипт виконано, count =", count)
```

**Результат** після трьох натискань: на сторінці `Лічильник: 1`, а в терміналі:

```text
скрипт виконано, count = 0
скрипт виконано, count = 1
скрипт виконано, count = 1
скрипт виконано, count = 1
```

**Чому.** Кожна дія користувача (клік, зміна фільтра, введений текст) **перезапускає весь файл від першого рядка до останнього**. Кожен запуск починається з `count = 0`. Кнопка повертає `True` лише в тому запуску, що стався через клік, тож `count` щоразу стає 1 і не більше.

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;

    subgraph R0["запуск 1: сторінка відкрилась"]
        direction LR
        A0["count = 0"] --> B0{"button → False"} --> C0["Лічильник: 0"]
    end
    subgraph R1["запуск 2: клік"]
        direction LR
        A1["count = 0"] --> B1{"button → True"} --> C1["count = 1<br>Лічильник: 1"]
    end
    subgraph R2["запуск 3: ще клік"]
        direction LR
        A2["count = 0 знову"] --> B2{"button → True"} --> C2["count = 1<br>Лічильник: 1"]
    end
    R0 --> R1 --> R2

    class A0,A1,A2 warning
    class B0,B1,B2 decision
    class C0 step
    class C1 success
    class C2 error
```

**Правило.**

- Звичайні змінні живуть **один запуск**. Щоб значення пережило перезапуск — [`st.session_state`](#state).
- Віджет повертає **поточне** значення: `st.slider(...)` — число на повзунку зараз, `st.button(...)` — `True` лише в запуску після кліку.
- Через це дорогі операції (читання файлу, запит до API) виконувались би на кожен клік. Від цього рятує [кеш](#cache).

Модель перезапуску — водночас і найсильніша сторона Streamlit: інтерфейс описано як звичайний скрипт згори донизу, без обробників подій. В уроці 8 саме тому весь дашборд — одна «рамка» навколо одного виклику:

```python
data = run_pipeline(ALL_ORDERS, days, times, smoker, size_range, bill_range, sexes)
```

Змінив фільтр → файл перезапустився → `run_pipeline` отримав нові аргументи → сторінку намальовано з новим результатом.

??? question "Перевір себе"

    У файлі `print("старт")` на першому рядку і `st.slider("Гостей", 1, 6)`. Скільки разів надрукується `старт`, якщо відкрити сторінку і тричі посунути повзунок?

??? success "Відповідь"

    Чотири: один раз при відкритті та по разу на кожну зміну повзунка.

---

### 3. Виведення: текст, числа, повідомлення { #output }

#### Текст

```python
import streamlit as st

st.title("Bistro Analytics")              # найбільший заголовок, один на сторінку
st.header("Виручка")                      # розділ
st.subheader("По днях")                   # підрозділ
st.markdown("**Жирний**, *курсив*, `код`, [посилання](https://streamlit.io)")
st.caption("Дрібний сірий підпис: джерело даних, пояснення")
st.code("total = sum(bills)", language="python")
st.latex(r"\bar{x} = \frac{1}{n}\sum x_i")
st.divider()                              # горизонтальна лінія
st.text("Моноширинний текст без форматування")
```

#### `st.write` — «покажи як зумієш»

`st.write` приймає будь-що і сам обирає вигляд: рядок → Markdown, словник/список → JSON-дерево, `DataFrame` → таблиця, фігура Plotly → графік. Кілька аргументів — через кому:

```python
st.write("Чеків:", 244, {"пт": 2, "сб": 2})
```

Коли потрібен конкретний вигляд, краще явний елемент (`st.markdown`, `st.dataframe`, `st.json`). Так легше читати код.

**«Магія».** Вираз, що стоїть окремим рядком, Streamlit показує сам, ніби обгорнутий у `st.write`:

```python
import streamlit as st

total = 860.0
total            # з'явиться на сторінці
"Рядок теж"      # і цей
```

Зручно для швидкої перевірки, але в коді для інших людей пиши `st.write` явно.

#### Метрики (KPI)

```python
import streamlit as st

k1, k2, k3 = st.columns(3)
k1.metric("💰 Виручка", "$4 827", delta="+12%")
k2.metric("🧾 Середній чек", "$19.79", delta="-0.4", delta_color="inverse")
k3.metric("📊 Чайові", "16.1%", border=True)
```

`delta` малює стрілку зі зміною: додатна — зелена ↑, від'ємна — червона ↓. `delta_color="inverse"` міняє кольори (коли зменшення — це добре, як у витрат), `"off"` — сірий.

#### Повідомлення

```python
import streamlit as st

st.success("Дані завантажено")
st.info("Фільтри — у бічній панелі")
st.warning("Немає чеків для вибраних фільтрів")
st.error("Не вдалося підключитись до API")

try:
    1 / 0
except ZeroDivisionError as e:
    st.exception(e)        # повідомлення + traceback на сторінці
```

---

### 4. Віджети вводу { #widgets }

Віджет — це **виклик функції, що повертає значення**. Перший аргумент — підпис (label), він же з'являється над полем.

```python
import streamlit as st

day = st.selectbox("День", ["пт", "сб", "нд"])
st.write("Обрано:", day)
```

#### Що повертає кожен віджет

| Віджет | Повертає | Приклад |
|---|---|---|
| `st.button` | `True` лише в запуску після кліку | `if st.button("Порахувати"): ...` |
| `st.checkbox`, `st.toggle` | `bool` | `st.toggle("Лише курці")` |
| `st.radio`, `st.selectbox` | один елемент зі списку (`None`, якщо `index=None` і нічого не обрано) | `st.selectbox("Зміна", ["обід", "вечеря"])` |
| `st.multiselect`, `st.pills(..., selection_mode="multi")` | `list` обраних | `st.multiselect("День", days, default=days)` |
| `st.segmented_control`, `st.pills` | обраний варіант або `None` | `st.segmented_control("Вигляд", ["графік", "таблиця"])` |
| `st.slider` | число; **кортеж**, якщо `value` — кортеж | `st.slider("Гостей", 1, 6, (1, 6))` → `(1, 6)` |
| `st.select_slider` | елемент (або пара) з упорядкованого списку | `st.select_slider("Розмір", ["S", "M", "L"])` |
| `st.number_input` | `int` або `float` | `st.number_input("Кількість", 1, 10, 1)` |
| `st.text_input`, `st.text_area` | `str` | `st.text_input("Пароль", type="password")` |
| `st.date_input`, `st.time_input` | `datetime.date` / `datetime.time` | `st.date_input("Дата")` |
| `st.color_picker` | рядок `"#rrggbb"` | `st.color_picker("Колір")` |
| `st.file_uploader` | `UploadedFile` або `None` | див. [Файли](#files) |
| `st.feedback` | номер обраного варіанта або `None` | `st.feedback("stars")` |

Корисні параметри майже всіх віджетів:

| Параметр | Що робить |
|---|---|
| `key="f_day"` | ім'я віджета в `st.session_state`; потрібне, щоб читати чи змінювати значення з коду |
| `help="..."` | підказка-знак питання біля підпису |
| `disabled=True` | віджет видно, але змінити не можна |
| `label_visibility="collapsed"` | сховати підпис (сам підпис усе одно потрібно передати — для доступності) |
| `format_func=DAY_UA.get` | як показувати варіант; повертається все одно сам варіант |
| `on_change=func` / `on_click=func` | колбек, див. [Стан](#callbacks) |

`format_func` з уроку 8: у списку внутрішні коди `"Thur"`, `"Fri"`, а користувач бачить «Чт», «Пт»:

```python
import streamlit as st

DAY_UA = {"Thur": "Чт", "Fri": "Пт", "Sat": "Сб", "Sun": "Нд"}
days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
st.write(days)      # ['Thur', 'Fri', 'Sat', 'Sun'] — коди, не підписи
```

#### Пастки віджетів

**Два однакові віджети.** Streamlit розрізняє віджети за типом і параметрами. Дві кнопки `st.button("OK")` в одному застосунку дадуть помилку:

```text
There are multiple `button` elements with the same auto-generated ID.
```

Рішення — різні `key`: `st.button("OK", key="save")` і `st.button("OK", key="delete")`.

**`int` і `float` разом.** У `number_input` та `slider` усі числа мають бути одного типу:

```python
st.number_input("Ціна", 0, 10, 0.5)      # помилка
st.number_input("Ціна", 0.0, 10.0, 0.5)  # так
```

```text
All numerical arguments must be of the same type.
`value` has float type.
`min_value` has int type.
`max_value` has int type.
```

---

### 5. Макет: бічна панель, колонки, вкладки { #layout }

Елементи з'являються на сторінці в тому порядку, у якому виконується код. Контейнери дозволяють розставити їх інакше.

```python
import streamlit as st

st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")

with st.sidebar:                          # бічна панель зліва
    st.header("Фільтри")
    days = st.multiselect("День", ["пт", "сб", "нд"], default=["пт", "сб", "нд"])

left, right = st.columns([7, 5])          # дві колонки, ширини 7 : 5
with left:
    st.subheader("Виручка по днях")
with right:
    st.subheader("Обід чи вечеря")

tab_chart, tab_table = st.tabs(["📈 Графік", "📋 Таблиця"])
with tab_chart:
    st.write("тут графік")
with tab_table:
    st.write("тут таблиця")

with st.expander("Як це працює"):         # згорнутий блок
    st.write("Пояснення, яке потрібне не всім")
```

Два рівноцінні способи покласти елемент у контейнер:

```python
with st.sidebar:            # 1) блок with — для кількох елементів
    st.header("Фільтри")

st.sidebar.header("Фільтри")   # 2) метод контейнера — для одного елемента
k1, k2 = st.columns(2)
k1.metric("Виручка", "$4 827") # так зроблено KPI в уроці 8
```

| Контейнер | Що це |
|---|---|
| `st.set_page_config(layout="wide")` | сторінка на всю ширину вікна (за замовчуванням вузька колонка по центру) |
| `st.sidebar` | бічна панель, яку можна згорнути |
| `st.columns(3)` / `st.columns([2, 1])` | колонки: кількість або пропорції ширини; `gap`, `border=True`, `vertical_alignment` |
| `st.tabs([...])` | вкладки; код **усіх** вкладок виконується щоразу, видно лише одну |
| `st.expander("...")` | згорнутий блок, `expanded=True` — відкритий одразу |
| `st.popover("...")` | кнопка, що відкриває маленьке вікно поверх сторінки |
| `st.container(border=True)` | група елементів, рамка; `height=300` — з прокруткою |
| `st.empty()` | місце для **одного** елемента, який можна замінювати ([приклад](#progress)) |

Колонки можна вкладати одна в одну, але сітку легше читати як кілька рядів `st.columns` один під одним. Так зроблено три ряди графіків в уроці 8.

---

### 6. Дані й графіки { #data }

#### Таблиці

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({
    "День": ["пт", "сб", "нд"],
    "Виручка": [860.0, 1740.0, 450.0],
    "Чеків": [2, 2, 1],
})

st.dataframe(df, hide_index=True)       # інтерактивна: сортування, пошук, прокрутка
st.table(df)                            # статична, вся одразу
```

`st.dataframe` приймає не лише `DataFrame`, а й список словників (так зроблено в уроці 8, без pandas), словник списків, NumPy-масив.

**Формат колонок** — `column_config`:

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({"День": ["пт", "сб", "нд"], "Виручка": [860.0, 1740.0, 450.0], "Частка": [0.28, 0.57, 0.15]})

st.dataframe(
    df,
    hide_index=True,
    column_config={
        "Виручка": st.column_config.NumberColumn("Виручка, $", format="$%.2f"),
        "Частка": st.column_config.ProgressColumn("Частка", min_value=0, max_value=1, format="percent"),
    },
)
```

Інші типи колонок: `TextColumn`, `CheckboxColumn`, `SelectboxColumn`, `DateColumn`, `LinkColumn`, `ImageColumn`, `LineChartColumn` (міні-графік у клітинці).

**Таблиця, яку можна редагувати** — `st.data_editor` повертає змінену копію:

```python
import pandas as pd
import streamlit as st

menu = pd.DataFrame({"Страва": ["борщ", "вареники"], "Ціна": [120, 95]})
edited = st.data_editor(menu, num_rows="dynamic", hide_index=True)   # dynamic — можна додавати рядки
st.write("Середня ціна:", edited["Ціна"].mean())
```

#### Вбудовані графіки

Найшвидший шлях — одним рядком, з `DataFrame`:

```python
import pandas as pd
import streamlit as st

df = pd.DataFrame({"день": ["пт", "сб", "нд"], "виручка": [860, 1740, 450], "чайові": [80, 190, 0]})

st.bar_chart(df, x="день", y="виручка")
st.line_chart(df, x="день", y=["виручка", "чайові"])
st.area_chart(df, x="день", y="чайові")
st.scatter_chart(df, x="виручка", y="чайові")
```

Карта з точками — колонки `lat` / `lon` (або назви через `latitude=`, `longitude=`):

```python
import pandas as pd
import streamlit as st

stations = pd.DataFrame({"lat": [50.45, 49.84, 46.48], "lon": [30.52, 24.03, 30.73], "city": ["Київ", "Львів", "Одеса"]})
st.map(stations, size=5000)
```

#### Plotly, Matplotlib, Altair

Коли вбудованих графіків мало (підписи, свої кольори, підказки при наведенні), будуй фігуру бібліотекою і віддай її Streamlit:

```python
import plotly.graph_objects as go
import streamlit as st

fig = go.Figure(go.Bar(x=["пт", "сб", "нд"], y=[860, 1740, 450], marker_color="#2a78d6"))
fig.update_layout(height=300, yaxis_title="Виручка, $")
st.plotly_chart(fig)
```

| Бібліотека | Функція |
|---|---|
| Plotly | `st.plotly_chart(fig)` |
| Matplotlib / seaborn | `st.pyplot(fig)` — передавай саму фігуру `fig`, а не модуль `plt` |
| Altair / Vega-Lite | `st.altair_chart(chart)` / `st.vega_lite_chart(...)` |
| PyDeck (3D-карти) | `st.pydeck_chart(deck)` |

!!! warning "`use_container_width` застарів"
    У старому коді (і поки що в уроці 8) трапляється `st.plotly_chart(fig, use_container_width=True)`. Streamlit 1.67 друкує:

    ```text
    Please replace `use_container_width` with `width`.
    For `use_container_width=True`, use `width='stretch'`. For `use_container_width=False`, use `width='content'`.
    ```

    `width="stretch"` (на всю ширину) тепер значення за замовчуванням для графіків і таблиць, тож параметр можна просто прибрати.

**Клік по графіку.** `st.plotly_chart(fig, on_select="rerun")` перезапускає скрипт після виділення точок і повертає, які точки обрано. Так фільтром стає сам графік.

---

### 7. Стан: `st.session_state` { #state }

`st.session_state` — словник, що **переживає перезапуски**. Він свій для кожної вкладки браузера (сесії): два користувачі бачать кожен свій стан.

**Задача з розділу 2, виправлена:**

```python
import streamlit as st

if "count" not in st.session_state:   # створити лише в першому запуску
    st.session_state.count = 0

if st.button("+1"):
    st.session_state.count += 1

st.write("Лічильник:", st.session_state.count)
```

**Результат** після трьох натискань: `Лічильник: 3`.

Звертатись можна і як до атрибута, і як до ключа словника: `st.session_state.count` == `st.session_state["count"]`. Працюють `in`, `.get()`, `.setdefault()`, `del`.

```python
st.session_state.setdefault("count", 0)       # коротше, ніж if ... not in
st.session_state.get("user", "гість")          # значення або запасне
del st.session_state["count"]                  # видалити
```

!!! note "Оновлення сторінки (F5) — нова сесія"
    `session_state` живе, поки відкрита вкладка. Перезавантаження сторінки чи перезапуск сервера починає з порожнього стану. Для даних, що мають жити довше, потрібен файл або база даних.

#### Віджет з `key` живе в `session_state`

Якщо дати віджету `key`, його значення лежить у `st.session_state[key]`. Так у коді можна прочитати чи **заздалегідь задати** значення віджета:

```python
import streamlit as st

st.session_state.setdefault("f_size", (1, 6))     # початкове значення — ДО створення віджета
size = st.slider("Гостей", 1, 6, key="f_size")
st.write(size, st.session_state.f_size)           # те саме значення
```

Два правила, що випливають з моделі перезапуску:

**1. Не змінюй значення віджета після того, як він створений** у цьому запуску:

```python
name = st.text_input("Ім'я", key="name")
st.session_state.name = "Олена"        # помилка
```

```text
StreamlitWidgetAlreadyInstantiatedError: `st.session_state['name']` cannot be modified after the widget with that key is instantiated. Assign `st.session_state['name']` before creating the widget, or update it from an `on_change` or `on_click` callback, which runs before the widget is instantiated.
```

Змінювати можна до створення віджета або в колбеку.

**2. Початкове значення задавай в одному місці.** Якщо значення є і в `session_state`, і в `default=` / `value=`, перемагає `session_state`, а в терміналі з'являється попередження:

```text
The widget with key "days" was created with a default value but also had its value set via the Session State API.
```

Тому в уроці 8 усі початкові значення зібрано в словнику `DEFAULTS`, а віджети створюються без `default=`.

#### Колбеки: `on_click` і `on_change` { #callbacks }

Колбек — функція, яку Streamlit викликає **перед** наступним перезапуском скрипту. Тому в колбеку можна змінювати значення віджетів. Кнопка «Скинути фільтри» з уроку 8:

```python
import streamlit as st

DEFAULTS = {"f_day": ["Fri", "Sat"], "f_size": (1, 6)}


def reset_filters():
    print("  колбек reset_filters")
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

days = st.multiselect("День", ["Thur", "Fri", "Sat", "Sun"], key="f_day")
size = st.slider("Гостей", 1, 6, key="f_size")
st.button("Скинути", on_click=reset_filters)
print("  скрипт: days =", days, "size =", size)
```

**Результат** у терміналі: відкрили сторінку, обрали «Sun» і 2–3 гостей, натиснули «Скинути»:

```text
  скрипт: days = ['Fri', 'Sat'] size = (1, 6)
  скрипт: days = ['Sun'] size = (2, 3)
  колбек reset_filters
  скрипт: days = ['Fri', 'Sat'] size = (1, 6)
```

Колбек спрацював **до** перезапуску, тому новий запуск одразу створив віджети зі скинутими значеннями. Аргументи для колбека — через `args=(...)` і `kwargs={...}`: `st.button("Видалити", on_click=delete_item, args=(item_id,))`.

```mermaid
sequenceDiagram
    participant U as Користувач
    participant S as Streamlit
    participant C as reset_filters()
    participant A as app.py

    U->>S: клік «Скинути»
    S->>C: спершу колбек
    C->>S: session_state[f_day] = DEFAULTS
    S->>A: перезапуск згори донизу
    A->>S: multiselect читає f_day → ['Fri', 'Sat']
    S->>U: сторінка зі скинутими фільтрами
```

??? question "Перевір себе"

    Чому `reset_filters` не можна викликати просто так: `if st.button("Скинути"): reset_filters()` — після рядків, де створено віджети?

??? success "Відповідь"

    `if st.button(...)` виконується **після** того, як `multiselect` і `slider` уже створені в цьому запуску. Зміна `st.session_state["f_day"]` у цей момент дасть `StreamlitWidgetAlreadyInstantiatedError`. Колбек виконується до перезапуску, коли віджетів ще немає.

---

### 8. Кешування: `st.cache_data` і `st.cache_resource` { #cache }

Скрипт перезапускається на кожен клік. Без кешу кожен клік знову читав би файл, ходив у API чи підключався до бази.

```python
import streamlit as st


@st.cache_data
def load_data():
    print("  load_data: читаю дані")
    return [1, 2, 3]


@st.cache_resource
def get_conn():
    print("  get_conn: відкриваю з'єднання")
    return {"opened": True}


a = load_data()
a.append(99)                 # змінюємо отриманий список
b = load_data()
st.write("cache_data другий виклик:", b)

c1 = get_conn()
c2 = get_conn()
st.write("cache_resource той самий об'єкт:", c1 is c2)
```

**Результат.** Перший запуск друкує в терміналі обидва рядки, наступні запуски — нічого: функції більше не виконуються, результат береться з кешу. На сторінці:

```text
cache_data другий виклик: [1, 2, 3]
cache_resource той самий об'єкт: True
```

`a.append(99)` не зіпсував кеш: `cache_data` щоразу повертає **копію**. `cache_resource` повертає **той самий об'єкт** — один на всіх користувачів.

| | `st.cache_data` | `st.cache_resource` |
|---|---|---|
| Для чого | **дані**: результат читання CSV, запиту до API, обчислень | **ресурси**: з'єднання з БД, клієнт API, ML-модель |
| Що повертає | копію (результат серіалізується через pickle) | той самий об'єкт |
| Змінив результат | кеш не постраждав | змінив для **всіх** користувачів |
| Приклад у курсі | `cached_orders()` в уроці 8 | клієнт API, модель у `depression_dashboard` |

Кеш прив'язаний до **аргументів**: `load_city("Київ")` і `load_city("Львів")` — два різні записи. Тому функція під кешем має залежати лише від своїх аргументів, як чиста функція з уроку 8.

```python
import streamlit as st


@st.cache_data(ttl="10m", max_entries=50, show_spinner="Завантажую погоду…")
def fetch_weather(city: str) -> dict:
    ...                                  # запит до API


@st.cache_data
def query(_conn, sql: str):              # аргумент з _ не входить у ключ кешу
    ...


fetch_weather.clear()                    # очистити кеш однієї функції
st.cache_data.clear()                    # очистити весь cache_data
```

| Параметр | Що робить |
|---|---|
| `ttl="10m"` / `ttl=3600` | скільки живе запис; для даних, що змінюються (погода, курси) |
| `max_entries=50` | скільки різних аргументів пам'ятати |
| `show_spinner="..."` | текст під час першого обчислення; `False` — без спінера |
| `persist="disk"` | (`cache_data`) зберігати між перезапусками сервера |
| `_аргумент` | не хешувати: з'єднання, клієнти, великі об'єкти, які не можна хешувати |

```mermaid
flowchart TD
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;

    Q{"Що зберегти<br>між перезапусками?"}
    Q -->|"вибір цього користувача:<br>лічильник, кошик, історія чату"| SS["st.session_state"]
    Q -->|"результат функції<br>за аргументами"| D{"можна<br>скопіювати?"}
    D -->|"так: таблиця, список,<br>відповідь API"| CD["@st.cache_data"]
    D -->|"ні: з'єднання,<br>клієнт, модель"| CR["@st.cache_resource"]
    CR --> W["спільний для всіх:<br>не змінюй його"]

    class Q,D decision
    class SS,CD,CR success
    class W warning
```

---

### 9. Керування виконанням: `st.stop` і `st.rerun` { #flow }

`st.stop()` — зупинити скрипт тут. Решта сторінки не малюється. Так в уроці 8 обробляється порожній результат фільтрів:

```python
import streamlit as st

days = st.multiselect("День", ["Fri", "Sat"], default=[])
if not days:
    st.warning("Обери хоча б один день")
    st.stop()

st.write("Обрано:", days)      # не виконується, поки нічого не обрано
```

`st.rerun()` — негайно перезапустити скрипт. Потрібен рідко: коли код змінив `session_state` і сторінку треба одразу перемалювати з новими значеннями, наприклад закрити [діалог](#dialog). Без умови навколо `st.rerun()` вийде нескінченний цикл.

---

## Поглиблення

### 10. Форми: одна відправка замість багатьох перезапусків { #forms }

Кожна зміна віджета — перезапуск. Коли полів кілька і результат потрібен лише після «Надіслати» (замовлення, реєстрація, запит до API), поклади їх у форму:

```python
import streamlit as st

st.session_state.setdefault("runs", 0)
st.session_state.runs += 1

with st.form("order"):
    dish = st.text_input("Страва")
    qty = st.number_input("Кількість", 1, 10, 1)
    sent = st.form_submit_button("Замовити")

st.write("перезапусків:", st.session_state.runs)
if sent:
    st.success(f"{qty} × {dish}")
```

**Результат:** ввели «борщ» і 2, натиснули «Замовити» — `перезапусків: 2` (відкриття + відправка) і `2 × борщ`. Введення в поля форми перезапусків не викликало.

| Правило форми | Деталі |
|---|---|
| потрібна `st.form_submit_button` | без неї форму не відправити |
| `st.button` всередині форми — помилка | `` `st.button()` can't be used in an `st.form()`. Use `st.form_submit_button()` instead `` |
| `on_change` — лише в кнопки відправки | у полів форми колбеків немає |
| `clear_on_submit=True` | очистити поля після відправки |
| `enter_to_submit=False` | Enter не відправляє форму |

---

### 11. Фрагменти: перезапуск лише частини сторінки { #fragment }

`@st.fragment` позначає функцію, яка при взаємодії з віджетами **всередині** неї перезапускає тільки себе, а не весь файл. Корисно, коли сторінка важка (багато графіків), а змінюється маленький шматок.

```python
import streamlit as st


@st.fragment
def tip_calculator():
    bill = st.number_input("Рахунок, $", 0.0, 500.0, 50.0)
    pct = st.slider("Чайові, %", 0, 30, 15)
    st.metric("Чайові", f"${bill * pct / 100:.2f}")


st.title("Дашборд")         # важка частина сторінки не перераховується,
tip_calculator()            # коли рухаєш повзунок у калькуляторі
```

`@st.fragment(run_every="30s")` — фрагмент сам перезапускається кожні 30 секунд. Так можна оновлювати свіжі дані (погода, черга задач) без кліків.

Якщо фрагмент має змінити щось поза собою, викличи `st.rerun()` — це перезапустить увесь застосунок. `st.rerun(scope="fragment")` — лише фрагмент.

---

### 12. Діалоги { #dialog }

`@st.dialog` перетворює функцію на модальне вікно поверх сторінки. Вікно відкривається, коли функцію викликають:

```python
import streamlit as st


@st.dialog("Видалити чек?")
def confirm_delete(order_id):
    st.write(f"Чек №{order_id} буде видалено.")
    if st.button("Так, видалити", type="primary"):
        st.session_state.deleted = order_id
        st.rerun()                     # закриває діалог


if st.button("Видалити чек №7"):
    confirm_delete(7)

if "deleted" in st.session_state:
    st.success(f"Видалено чек №{st.session_state.deleted}")
```

Діалог поводиться як фрагмент: клік усередині перезапускає лише його. Одночасно відкритий лише один діалог.

---

### 13. Довгі операції: спінер, прогрес, статус { #progress }

```python
import time

import streamlit as st

with st.spinner("Рахую…", show_time=True):     # крутилка, поки виконується блок
    time.sleep(1)

bar = st.progress(0, text="Дослід подвоєння")
for i, n in enumerate([500, 1000, 2000, 4000], start=1):
    time.sleep(0.2)                             # тут справжня робота
    bar.progress(i / 4, text=f"n = {n}")

with st.status("Завантаження даних…", expanded=True) as status:
    st.write("Читаю CSV…")
    st.write("Чищу дані…")
    status.update(label="Готово", state="complete", expanded=False)

st.toast("Звіт збережено", icon="✅")           # спливає в кутку на кілька секунд
```

`st.empty()` — місце, вміст якого можна **замінювати**: кожен новий виклик на ньому стирає попередній.

```python
import time

import streamlit as st

slot = st.empty()
for sec in range(3, 0, -1):
    slot.metric("Старт через", f"{sec} с")
    time.sleep(1)
slot.success("Поїхали!")
```

Прогрес, статус і спінер видно лише поки скрипт працює. Якщо операція триває хвилини, подумай про кеш, фоновий процес чи чергу задач, а не про довший спінер.

---

### 14. Кілька сторінок { #pages }

Сучасний спосіб — `st.navigation` + `st.Page` в головному файлі:

```text
my_app/
├── app.py              ← точка входу: навігація + спільні елементи
└── views/
    ├── overview.py
    └── orders.py
```

```python
# app.py
import streamlit as st

pg = st.navigation([
    st.Page("views/overview.py", title="Огляд", icon="📊", default=True),
    st.Page("views/orders.py", title="Чеки", icon="🧾"),
])
st.sidebar.caption("спільне для всіх сторінок")   # виконується на кожній сторінці
pg.run()                                          # виконати обрану сторінку
```

```python
# views/orders.py
import streamlit as st

st.title("Чеки")
if st.button("До огляду"):
    st.switch_page("views/overview.py")
```

Запуск — як завжди, головного файлу: `streamlit run app.py`.

| Інструмент | Що робить |
|---|---|
| `st.Page("file.py")` або `st.Page(функція)` | сторінка з файлу або з функції |
| `st.navigation({"Аналітика": [...], "Адмін": [...]})` | меню з розділами |
| `st.navigation(pages, position="top")` | меню вгорі замість бічної панелі |
| `st.switch_page("views/orders.py")` | перейти з коду |
| `st.page_link("views/orders.py", label="Чеки", icon="🧾")` | посилання на сторінку всередині тексту |

`session_state` спільний для всіх сторінок однієї сесії: кошик, обраний на одній сторінці, видно на іншій.

!!! warning "Стара схема: папка `pages/`"
    Без `st.navigation` Streamlit сам робить меню з файлів у папці `pages/` поруч із головним файлом (`pages/1_catalog.py`, `pages/2_analyzer.py` — так у бонусі М2 `ecommerce_analytics`). Пастка з [уроку 43](../modules/m4/lesson_43.md): будь-яка папка з назвою `pages/` поруч із точкою входу стає меню, навіть якщо там допоміжні модулі. Тому допоміжний код клади в `views/` чи `components/`, а сторінки описуй явно через `st.navigation`.

#### Параметри в адресі: `st.query_params`

`http://localhost:8501/?day=Sun` → `st.query_params["day"] == "Sun"`. Так можна поділитися посиланням на сторінку з уже обраним фільтром:

```python
import streamlit as st

day = st.query_params.get("day", "Sat")      # прочитати з адреси
st.write("день з адреси:", day)
st.query_params["day"] = day                 # записати в адресу
```

---

### 15. Файли: завантажити й віддати { #files }

```python
import pandas as pd
import streamlit as st

uploaded = st.file_uploader("CSV з чеками", type=["csv"])
if uploaded is None:
    st.info("Завантаж файл, щоб побачити аналіз")
    st.stop()

df = pd.read_csv(uploaded)           # UploadedFile поводиться як відкритий файл
st.dataframe(df.head())

st.download_button(
    "⬇️ Завантажити звіт",
    data=df.describe().to_csv(),
    file_name="report.csv",
    mime="text/csv",
)
```

| | |
|---|---|
| `accept_multiple_files=True` | повертає список файлів |
| `uploaded.name`, `uploaded.size`, `uploaded.getvalue()` | ім'я, розмір у байтах, вміст як `bytes` |
| ліміт розміру | 200 МБ за замовчуванням; змінюється `server.maxUploadSize` у [config.toml](#config) |
| `st.download_button(data=...)` | рядок, `bytes` або відкритий файл |

Завантажений файл живе в пам'яті лише поки він обраний у віджеті. Щоб зберегти його, запиши на диск чи в базу.

---

### 16. Чат: інтерфейс для бота { #chat }

```python
import streamlit as st

st.session_state.setdefault("messages", [])

for msg in st.session_state.messages:              # історія — у session_state
    with st.chat_message(msg["role"]):
        st.write(msg["content"])

if prompt := st.chat_input("Напиши повідомлення"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    answer = f"Ти написав: {prompt}"              # тут виклик моделі чи API
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()
```

`st.chat_input` прикріплений до низу сторінки й повертає текст лише в запуску після відправки (інакше `None`). Без `session_state` історія зникала б на кожному перезапуску. Для потокової відповіді моделі є `st.write_stream(генератор)`: текст з'являється частинами.

---

### 17. Налаштування й секрети { #config }

#### `set_page_config`

```python
st.set_page_config(
    page_title="Bistro Analytics",     # назва вкладки браузера
    page_icon="🍽️",
    layout="wide",                     # "centered" за замовчуванням
    initial_sidebar_state="expanded",  # "collapsed" — бічна панель згорнута
)
```

#### `.streamlit/config.toml`

Налаштування сервера й теми — у файлі `.streamlit/config.toml` поруч із застосунком (або в домашній теці для всіх застосунків):

```toml
[server]
port = 8501
headless = true          # не відкривати браузер
runOnSave = true         # перезапуск після збереження файлу
maxUploadSize = 50       # МБ

[theme]
base = "light"
primaryColor = "#2a78d6"
```

Ті самі параметри — з командного рядка (`--server.port 8502`) або змінними оточення (`STREAMLIT_SERVER_PORT=8502`).

#### Секрети: `.streamlit/secrets.toml`

Ключі API, паролі БД — не в коді, а в `.streamlit/secrets.toml`:

```toml
WEATHER_API_KEY = "abc123"

[db]
host = "localhost"
user = "student"
```

```python
import streamlit as st

api_key = st.secrets["WEATHER_API_KEY"]
db_host = st.secrets.db.host
```

!!! danger "`secrets.toml` — у `.gitignore`"
    Файл із секретами ніколи не потрапляє в Git. У репозиторій кладуть приклад `secrets.toml.example` з порожніми значеннями. На Streamlit Community Cloud секрети вводять у налаштуваннях застосунку, у Docker — змінними оточення.

---

### 18. Архітектура: інтерфейс окремо від логіки { #architecture }

Головне правило всіх Streamlit-проєктів курсу: **файл зі `st.` лише читає ввід, викликає функції й показує результат**. Логіка лежить в окремих модулях без `import streamlit`.

```mermaid
flowchart LR
    classDef step     fill:#eceff1,stroke:#546e7a,stroke-width:1px;
    classDef decision fill:#e3f2fd,stroke:#1565c0,stroke-width:2px;
    classDef success  fill:#e8f5e9,stroke:#2e7d32,stroke-width:2px;
    classDef error    fill:#ffebee,stroke:#c62828,stroke-width:3px;
    classDef warning  fill:#fff8e1,stroke:#e65100,stroke-width:2px;

    W["app.py: віджети<br>st.multiselect, st.slider"]
    P["pipeline.py: run_pipeline(...)<br>логіка без import streamlit"]
    V["app.py: вивід<br>st.metric, st.plotly_chart"]
    T["test_pipeline.py<br>перевіряє без браузера"]

    W -->|"аргументи"| P
    P -->|"словник результатів"| V
    T --> P

    class W,V step
    class P success
    class T decision
```

Що це дає:

- **Тести без браузера.** `pipeline.py` перевіряється звичайним `python test_pipeline.py` чи pytest.
- **Інший інтерфейс без переписування.** Та сама логіка працює в ноутбуці, Telegram-боті, FastAPI. В уроці 33 Streamlit-карта — лише один із клієнтів Meteo API.
- **Кеш на межі.** `@st.cache_data` обгортає виклик логіки в `app.py` (`cached_orders()` → `load_orders()`), а сама логіка про Streamlit не знає.

---

### 19. Тести: `AppTest` { #testing }

`streamlit.testing.v1.AppTest` запускає застосунок **без браузера**: можна клікати віджети з коду й перевіряти, що з'явилось на сторінці.

Нехай лічильник з [розділу 7](#state) лежить у `counter.py`, а фільтри з кнопкою «Скинути» з [розділу про колбеки](#callbacks) — у `filters.py`. Тест для pytest:

```python
# test_app.py
from streamlit.testing.v1 import AppTest


def test_counter_survives_reruns():
    at = AppTest.from_file("counter.py").run()
    assert not at.exception                  # застосунок запустився без помилок

    for _ in range(3):
        at.button[0].click().run()           # клік = новий перезапуск

    assert at.session_state.count == 3
    assert "3" in at.markdown[0].value


def test_reset_filters():
    at = AppTest.from_file("filters.py").run()
    at.multiselect(key="f_day").set_value(["Sun"]).run()   # віджет можна знайти за key
    assert at.multiselect(key="f_day").value == ["Sun"]

    at.button[0].click().run()               # «Скинути»
    assert at.multiselect(key="f_day").value == ["Fri", "Sat"]
    assert at.slider(key="f_size").value == (1, 6)
```

```bash
pytest test_app.py
```

```text
test_app.py ..                                                     [100%]
2 passed
```

| | |
|---|---|
| `AppTest.from_file("app.py")` / `.from_string(код)` / `.from_function(f)` | створити тест застосунку |
| `.run()` | виконати скрипт (і після кожної дії — ще раз) |
| `at.button[0]`, `at.slider(key="f_size")` | знайти віджет за порядком або `key` |
| `.click()`, `.set_value(...)`, `.input("текст")`, `.select(...)` | дія користувача |
| `at.markdown`, `at.metric`, `at.warning`, `at.exception`, `at.session_state` | що показано на сторінці / що в стані |
| `at.query_params["day"] = "Sun"` | параметри адреси перед запуском |
| `at.switch_page("views/orders.py")` | перейти на іншу сторінку |

Тест інтерфейсу доповнює, а не замінює тести логіки: найбільше перевірок — на функції в `pipeline.py`, а `AppTest` — щоб упевнитись, що сторінка запускається і віджети пов'язані з логікою правильно.

---

### 20. Деплой { #deploy }

#### Streamlit Community Cloud

Безкоштовний хостинг застосунків з репозиторію GitHub:

1. Застосунок лежить у репозиторії разом з `requirements.txt` (`streamlit`, `plotly`, …).
2. На [share.streamlit.io](https://share.streamlit.io) — *Create app* → репозиторій, гілка, шлях до файлу (`module_1/lessons/lesson_08_functions/restaurant_dashboard/app.py`).
3. Секрети — у *Settings → Secrets* (той самий формат TOML, що й `secrets.toml`).
4. Кожен `git push` у гілку оновлює застосунок.

#### Docker

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8501
HEALTHCHECK CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0", "--server.headless=true"]
```

- `--server.address=0.0.0.0` — слухати всі інтерфейси, інакше застосунок у контейнері не видно ззовні.
- `/_stcore/health` відповідає `ok`, коли сервер живий: для `HEALTHCHECK`, Docker Compose, балансувальника.
- За nginx потрібна підтримка WebSocket (`proxy_set_header Upgrade $http_upgrade; proxy_set_header Connection "upgrade";`): браузер і сервер Streamlit спілкуються через WebSocket ([як саме](#internals)).

---

### 21. Як Streamlit працює всередині { #internals }

Ти пишеш лише Python, але в браузері з'являються справжні кнопки й таблиці. Хто їх малює?

```python
import streamlit as st

st.title("Dashboard")
st.button("Save")
```

Python **не генерує HTML**, як шаблони Django в уроках 34–35 (`render(request, "notes.html", context)`). Відбувається інше:

1. Сервер виконує твій скрипт. Кожен виклик `st.title`, `st.button` додає до сторінки опис елемента: тип, текст, параметри.
2. Опис кодується у **Protocol Buffers** — компактний двійковий формат повідомлень — і летить у браузер через **WebSocket**, постійне з'єднання за адресою `/_stcore/stream`.
3. У браузері працює застосунок на **React**. Він отримує опис і малює відповідний компонент: заголовок, кнопку.
4. Користувач клікає кнопку. React відправляє подію тим самим WebSocket назад на сервер.
5. Сервер записує нове значення віджета і [перезапускає скрипт](#rerun) — і все повторюється з кроку 1.

```mermaid
sequenceDiagram
    participant B as Браузер (React)
    participant S as Сервер Streamlit (Starlette + Uvicorn)
    participant A as app.py

    B->>S: відкрити сторінку, WebSocket /_stcore/stream
    S->>A: виконати скрипт
    A-->>S: st.title, st.button — опис елементів
    S-->>B: повідомлення Protocol Buffers
    B->>B: React малює заголовок і кнопку
    B->>S: клік «Save» (нове значення віджета)
    S->>A: перезапуск згори донизу, button → True
    A-->>S: оновлений опис
    S-->>B: оновлений опис сторінки
```

| Рівень | Технологія |
|---|---|
| твій код | Python-скрипт |
| вебсервер | [Starlette](https://www.starlette.io/) + [Uvicorn](https://www.uvicorn.org/) (ASGI) — з версії 1.57 (квітень 2026); раніше — Tornado |
| з'єднання з браузером | WebSocket `/_stcore/stream`; `/_stcore/health` — перевірка, що сервер живий |
| формат повідомлень | Protocol Buffers |
| інтерфейс у браузері | React + TypeScript; вже зібраний і лежить у пакеті `streamlit`, Node.js не потрібен |

Starlette — та сама основа, на якій побудований [FastAPI](../modules/m4/lesson_38.md). Але Streamlit **не** побудований на FastAPI: це окремий застосунок на спільному фундаменті.

**Що з цього випливає на практиці:**

- **Стан живе на сервері.** Кожна вкладка браузера — окреме WebSocket-з'єднання й окрема сесія зі своїм `session_state`. Оновив сторінку — нове з'єднання, нова сесія. Сто відкритих вкладок — сто сесій у пам'яті сервера.
- **Код і секрети не потрапляють у браузер.** Туди йдуть лише описи елементів і дані, які ти сам показав. Тому `st.secrets` безпечні, а важкі обчислення навантажують сервер, не комп'ютер користувача.
- **Проксі має пропускати WebSocket.** Звичайний HTTP-проксі без `Upgrade`-заголовків дасть сторінку, що вічно «підключається».
- **Обрив з'єднання видно одразу**: Streamlit показує «Connecting…», поки WebSocket не відновиться.

#### Порівняння з іншими способами зробити вебінтерфейс

| | Де будується HTML | Зв'язок з сервером | Що виконується при дії користувача | У курсі |
|---|---|---|---|---|
| Django + шаблони | на сервері (SSR) | HTTP-запит на кожну сторінку / форму | одна view-функція | [уроки 34–35](../modules/m4/lesson_34.md) |
| FastAPI + окремий фронтенд | у браузері (CSR) | REST / WebSocket | один ендпоінт | [урок 38](../modules/m4/lesson_38.md) і далі |
| Dash (Plotly) | у браузері, React | HTTP | конкретний callback, прив'язаний до віджета | [бонус М3: pandas і Dash](../modules/m3/bonus_pandas.md) |
| **Streamlit** | у браузері, React | WebSocket | **весь скрипт** згори донизу (`@st.fragment` — лише частина) | ця сторінка |

Головна відмінність від Dash: у Dash ти явно пишеш, який callback оновлює який графік, а Streamlit просто виконує скрипт знову. Код Streamlit простіший і читається згори донизу, але без [кешу](#cache) й [фрагментів](#fragment) великий застосунок перераховує зайве.

---

## Типові помилки

| Симптом | Причина | Рішення |
|---|---|---|
| `missing ScriptRunContext!`, сторінка не відкрилась | запуск `python app.py` | `streamlit run app.py` або [перезапуск у файлі](#run) |
| `streamlit: command not found` / «не розпізнано» | папка зі скриптами Python не в `PATH` | `python -m streamlit run app.py` |
| лічильник / список «скидається» після кліку | звичайна змінна живе один запуск | [`st.session_state`](#state) |
| сторінка гальмує на кожен клік | файл / API / модель завантажуються щоразу | [`@st.cache_data` / `@st.cache_resource`](#cache) |
| `multiple ... elements with the same auto-generated ID` | два однакові віджети | різні `key=` |
| `StreamlitWidgetAlreadyInstantiatedError` | змінюєш `session_state[key]` після створення віджета | у [колбеку](#callbacks) або до створення віджета |
| попередження `created with a default value but also had its value set via the Session State API` | значення і в `default=`, і в `session_state` | одне джерело: [`DEFAULTS` + `setdefault`](#state) |
| `All numerical arguments must be of the same type` | `int` і `float` в одному віджеті | `0.0, 10.0, 0.5` |
| `` `st.button()` can't be used in an `st.form()` `` | кнопка у формі | `st.form_submit_button` |
| зміна закешованого об'єкта видна всім користувачам | змінили результат `cache_resource` | не змінюй ресурс; для даних — `cache_data` |
| `Please replace use_container_width with width` | застарілий параметр | прибрати параметр (`width="stretch"` за замовчуванням) |
| у меню з'явились зайві сторінки | папка `pages/` поруч із головним файлом | перейменуй у `views/`, сторінки — через [`st.navigation`](#pages) |
| у Docker сторінка не відкривається | сервер слухає лише `localhost` | `--server.address=0.0.0.0` |

## Шпаргалка

```python
import streamlit as st

st.set_page_config(page_title="App", layout="wide")   # налаштування сторінки

# вивід
st.title("…"); st.header("…"); st.markdown("**…**"); st.caption("…")
st.write(будь_що); st.metric("KPI", "42", delta="+3")
st.success("…"); st.warning("…"); st.error("…")

# ввід: віджет = функція, що повертає значення
x = st.slider("Число", 0, 10, 5, key="x")
days = st.multiselect("День", options, default=options)
if st.button("Порахувати", on_click=callback): ...

# макет
with st.sidebar: ...
left, right = st.columns([2, 1])
tab1, tab2 = st.tabs(["A", "B"])
with st.expander("Деталі"): ...

# дані й графіки
st.dataframe(df, hide_index=True); st.bar_chart(df, x="a", y="b"); st.plotly_chart(fig)

# стан і кеш
st.session_state.setdefault("count", 0)
@st.cache_data(ttl="10m")       # дані — копія для кожного
@st.cache_resource              # ресурс — один на всіх

# потік виконання
st.stop(); st.rerun()
with st.form("f"): ...; st.form_submit_button("OK")
@st.fragment                    # перезапуск лише функції
@st.dialog("Заголовок")         # модальне вікно

# кілька сторінок
pg = st.navigation([st.Page("views/a.py"), st.Page("views/b.py")]); pg.run()
```

```text
streamlit run app.py                       python -m streamlit run app.py
streamlit run app.py --server.port 8502    streamlit cache clear
```

## Маршрут: від першого скрипта до вебзастосунку { #roadmap }

Вчити Streamlit з нуля найкраще не по розділах цієї сторінки, а на одному проєкті. Сторінка [Streamlit від нуля: будуємо Bistro Analytics](streamlit_zero_to_hero.md) веде через 12 кроків: від `streamlit run` з одним заголовком до дашборда з фільтрами, графіками, кількома сторінками, тестами й Docker. Кожен крок — окремий робочий файл у `restaurant_dashboard/` і одна тема звідси:

| Крок | Тема | Розділ довідника |
|---|---|---|
| 1 | запуск | [1](#run) |
| 2 | **модель перезапуску** | [2](#rerun), [21](#internals) |
| 3 | виведення: KPI | [3](#output) |
| 4 | віджети: фільтри | [4](#widgets) |
| 5 | макет | [5](#layout) |
| 6 | дані й графіки | [6](#data) |
| 7 | **стан**: «Скинути фільтри» | [7](#state) |
| 8 | **кеш** | [8](#cache) |
| 9 | форми й файли | [10](#forms), [15](#files) |
| 10 | кілька сторінок | [14](#pages) |
| 11 | архітектура: повний `app.py` | [18](#architecture) |
| 12 | тести й Docker | [19](#testing), [20](#deploy) |

## Документація й ресурси

**Обов'язково прочитати:** [як виконується застосунок](https://docs.streamlit.io/develop/concepts/architecture), [Session State](https://docs.streamlit.io/develop/concepts/architecture/session-state), [кешування](https://docs.streamlit.io/develop/concepts/architecture/caching).

| Ресурс | Що там |
|---|---|
| [Документація Streamlit](https://docs.streamlit.io/) | уся офіційна документація |
| [Get started](https://docs.streamlit.io/get-started) | встановлення й [основні поняття](https://docs.streamlit.io/get-started/fundamentals/main-concepts) |
| [30 Days of Streamlit](https://github.com/streamlit/30days) | безкоштовний практичний курс: задача на кожен день |
| [Tutorials](https://docs.streamlit.io/develop/tutorials) | покрокове створення застосунків |
| [API Reference](https://docs.streamlit.io/develop/api-reference) | усі функції з параметрами |
| [Cheat sheet](https://docs.streamlit.io/develop/quick-reference/cheat-sheet) | усі основні команди на одній сторінці |
| [Gallery](https://streamlit.io/gallery) | готові застосунки з кодом |
| [Components](https://streamlit.io/components) | додаткові компоненти від спільноти |
| [Community Cloud](https://streamlit.io/cloud) | безкоштовне розгортання з GitHub |
| [GitHub: streamlit/streamlit](https://github.com/streamlit/streamlit) | вихідний код: [Python-частина](https://github.com/streamlit/streamlit/tree/develop/lib/streamlit), [React-фронтенд](https://github.com/streamlit/streamlit/tree/develop/frontend) |

**Окремі теми:**

- [Клієнт-серверна архітектура](https://docs.streamlit.io/develop/concepts/architecture/architecture), [запуск застосунку](https://docs.streamlit.io/develop/concepts/architecture/run-your-app), [поведінка віджетів](https://docs.streamlit.io/develop/concepts/architecture/widget-behavior)
- [Форми](https://docs.streamlit.io/develop/concepts/architecture/forms), [фрагменти](https://docs.streamlit.io/develop/concepts/architecture/fragments), [багатосторінкові застосунки](https://docs.streamlit.io/develop/concepts/multipage-apps)
- [Тестування застосунків (`AppTest`)](https://docs.streamlit.io/develop/concepts/app-testing), [конфігурація](https://docs.streamlit.io/develop/concepts/configuration), [секрети](https://docs.streamlit.io/develop/concepts/connections/secrets-management)
- [Деплой на Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud), [Docker](https://docs.streamlit.io/deploy/tutorials/docker)
