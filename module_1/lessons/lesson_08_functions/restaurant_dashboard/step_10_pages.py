# Крок 10. Кілька сторінок: st.navigation + st.Page із функцій
#     streamlit run step_10_pages.py
import plotly.graph_objects as go
import streamlit as st

from pipeline import DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, load_orders, run_pipeline


@st.cache_data
def cached_orders():
    return load_orders()


def overview_page():
    kpis = data["kpis"]
    st.title("📊 Огляд")
    k1, k2, k3 = st.columns(3)
    k1.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
    k2.metric("🧾 Середній чек", f"${kpis['avg_bill']:.2f}")
    k3.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")
    rows = data["by_day"]
    fig = go.Figure(go.Bar(x=[r["day_ua"] for r in rows], y=[r["revenue"] for r in rows], marker_color="#2a78d6"))
    fig.update_layout(height=300, margin={"t": 30, "b": 10}, yaxis_title="Виручка, $")
    st.plotly_chart(fig)


def orders_page():
    st.title("📋 Чеки")
    st.dataframe(
        [{"День": o.day_ua, "Зміна": o.time_ua, "Гостей": o.size,
          "Рахунок, $": o.total_bill, "Чайові, %": o.tip_pct} for o in data["enriched"]],
        hide_index=True,
    )
    st.page_link(OVERVIEW, label="← До огляду")


st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")

# Спільне для всіх сторінок: фільтри й один виклик pipeline
with st.sidebar:
    days = st.multiselect("День", list(DAY_UA), default=list(DAY_UA), format_func=DAY_UA.get)
data = run_pipeline(cached_orders(), days, list(TIME_UA), list(SMOKER_UA), (1, 6), (0.0, 55.0), list(SEX_UA))

OVERVIEW = st.Page(overview_page, title="Огляд", icon="📊", default=True)
ORDERS = st.Page(orders_page, title="Чеки", icon="📋")
page = st.navigation([OVERVIEW, ORDERS])
page.run()                       # виконати обрану сторінку
