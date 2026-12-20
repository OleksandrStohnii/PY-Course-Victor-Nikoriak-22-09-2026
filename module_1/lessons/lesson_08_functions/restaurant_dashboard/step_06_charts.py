# Крок 6. Дані й графіки: один виклик run_pipeline() → таблиця і графік
#     streamlit run step_06_charts.py
import plotly.graph_objects as go
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, load_orders, run_pipeline

st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")
orders = load_orders()

with st.sidebar:
    st.header("Фільтри")
    days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
    times = st.multiselect("Зміна", list(TIME_UA), default=list(TIME_UA), format_func=TIME_UA.get)
    size_range = st.slider("Гостей за столом", 1, 6, (1, 6))

data = run_pipeline(orders, days, times, list(SMOKER_UA), size_range, (0.0, 55.0), list(SEX_UA))
kpis = data["kpis"]

st.title("🍽️ Bistro Analytics")
if not data["enriched"]:
    st.warning("Немає чеків для вибраних фільтрів.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
k2.metric("✨ Чайові", f"${kpis['tips']:,.0f}")
k3.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
k4.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")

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
