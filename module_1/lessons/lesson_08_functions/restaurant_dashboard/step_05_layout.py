# Крок 5. Макет: фільтри в бічній панелі, KPI в рядок, вкладки
#     streamlit run step_05_layout.py
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, apply_filters, calc_kpis, enrich_all, load_orders

st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")
orders = load_orders()

with st.sidebar:
    st.header("Фільтри")
    days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
    times = st.multiselect("Зміна", list(TIME_UA), default=list(TIME_UA), format_func=TIME_UA.get)
    size_range = st.slider("Гостей за столом", 1, 6, (1, 6))

filtered = apply_filters(
    orders, days, times,
    smoker=list(SMOKER_UA), size_range=size_range, bill_range=(0.0, 55.0), sexes=list(SEX_UA),
)
st.title("🍽️ Bistro Analytics")
if not filtered:
    st.warning("Немає чеків для вибраних фільтрів.")
    st.stop()

enriched = enrich_all(filtered)
kpis = calc_kpis(enriched)
st.caption(f"{kpis['count']} з {len(orders)} чеків")

k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
k2.metric("✨ Чайові", f"${kpis['tips']:,.0f}")
k3.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
k4.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")

tab_summary, tab_orders = st.tabs(["📊 Підсумок", "📋 Чеки"])
with tab_summary:
    st.write(f"Середній стіл — {kpis['avg_size']} гостя.")
with tab_orders:
    st.write(f"Тут буде таблиця з {kpis['count']} чеків — крок 6.")
