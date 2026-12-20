# Крок 4. Віджети: фільтри стають аргументами predicates
#     streamlit run step_04_widgets.py
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, apply_filters, calc_kpis, enrich_all, load_orders

st.title("🍽️ Bistro Analytics")
orders = load_orders()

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
st.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
st.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
st.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")
