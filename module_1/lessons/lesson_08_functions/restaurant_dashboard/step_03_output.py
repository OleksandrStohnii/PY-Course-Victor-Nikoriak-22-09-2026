# Крок 3. Виведення: KPI з reducer calc_kpis() замість сирих даних
#     streamlit run step_03_output.py
import streamlit as st

from pipeline import calc_kpis, enrich_all, load_orders

st.title("🍽️ Bistro Analytics")

orders = load_orders()
kpis = calc_kpis(enrich_all(orders))      # transformer → reducer, як в уроці 8

st.caption(f"Аналітика ресторану · {kpis['count']} чеків")
st.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
st.metric("✨ Чайові", f"${kpis['tips']:,.0f}")
st.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
st.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")
