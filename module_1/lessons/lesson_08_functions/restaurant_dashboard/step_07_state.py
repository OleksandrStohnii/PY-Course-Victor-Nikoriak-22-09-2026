# Крок 7. Стан: значення фільтрів у st.session_state і кнопка «Скинути»
#     streamlit run step_07_state.py
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, load_orders, run_pipeline

DEFAULTS = {                     # початкові значення — в одному місці
    "f_day": list(DAY_UA),
    "f_time": list(TIME_UA),
    "f_size": (1, 6),
}


def reset_filters():
    """Колбек: виконується ДО перезапуску, тому може змінювати значення віджетів."""
    for key, value in DEFAULTS.items():
        st.session_state[key] = value


st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")
for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)

orders = load_orders()

with st.sidebar:
    st.header("Фільтри")
    days = st.multiselect("День", list(DAY_UA), format_func=DAY_UA.get, key="f_day")
    times = st.multiselect("Зміна", list(TIME_UA), format_func=TIME_UA.get, key="f_time")
    size_range = st.slider("Гостей за столом", 1, 6, key="f_size")
    st.button("Скинути фільтри", on_click=reset_filters)

data = run_pipeline(orders, days, times, list(SMOKER_UA), size_range, (0.0, 55.0), list(SEX_UA))
kpis = data["kpis"]

st.title("🍽️ Bistro Analytics")
if not data["enriched"]:
    st.warning("Немає чеків для вибраних фільтрів. Натисни «Скинути фільтри».")
    st.stop()

k1, k2, k3 = st.columns(3)
k1.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
k2.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
k3.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")
