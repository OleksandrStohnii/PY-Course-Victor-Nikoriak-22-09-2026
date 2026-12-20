# Крок 8. Кеш: чеки завантажуються один раз, а не на кожен клік
#     streamlit run step_08_cache.py   — і порівняй вивід у терміналі з кроком 2
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, load_orders, run_pipeline


@st.cache_data
def cached_orders():
    print("  cached_orders(): завантажую чеки")   # видно лише при першому виклику
    return load_orders()


print("▶ скрипт стартував")
st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")
orders = cached_orders()

with st.sidebar:
    st.header("Фільтри")
    days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
    if st.button("Оновити дані"):
        cached_orders.clear()          # наступний виклик завантажить чеки заново
        st.rerun()

data = run_pipeline(orders, days, list(TIME_UA), list(SMOKER_UA), (1, 6), (0.0, 55.0), list(SEX_UA))
kpis = data["kpis"]

st.title("🍽️ Bistro Analytics")
st.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
st.caption(f"{kpis['count']} з {len(orders)} чеків")
