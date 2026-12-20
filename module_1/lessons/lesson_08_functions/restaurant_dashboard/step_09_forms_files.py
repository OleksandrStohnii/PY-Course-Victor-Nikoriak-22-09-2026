# Крок 9. Форми й файли: свій CSV з чеками, новий чек через форму, звіт для завантаження
#     streamlit run step_09_forms_files.py
import csv
import io

import streamlit as st

from pipeline import (
    DAY_UA, SEX_UA, SMOKER_UA, TIME_UA, Order, calc_kpis, enrich_all, load_orders, orders_from_rows,
)


@st.cache_data
def cached_orders():
    return load_orders()


def read_csv(uploaded_file):
    """UploadedFile → list[Order]: той самий transformer orders_from_rows(), що й для seaborn."""
    text = uploaded_file.getvalue().decode("utf-8")
    return orders_from_rows(csv.DictReader(io.StringIO(text)))


def to_csv(orders):
    """list[Order] → рядок CSV для st.download_button."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(Order._fields)
    writer.writerows(orders)
    return buffer.getvalue()


st.set_page_config(page_title="Bistro Analytics", page_icon="🍽️", layout="wide")
st.session_state.setdefault("added", [])     # чеки, додані через форму

with st.sidebar:
    st.header("Дані")
    uploaded = st.file_uploader("Свій CSV з чеками", type=["csv"],
                                help="Колонки: total_bill, tip, sex, smoker, day, time, size")

orders = read_csv(uploaded) if uploaded is not None else cached_orders()
orders = orders + st.session_state.added

st.title("🍽️ Bistro Analytics")
kpis = calc_kpis(enrich_all(orders))
k1, k2, k3 = st.columns(3)
k1.metric("🧾 Чеків", kpis["count"])
k2.metric("💰 Виручка", f"${kpis['revenue']:,.0f}")
k3.metric("📊 Середні чайові", f"{kpis['avg_tip_pct']:.1f}%")

with st.form("new_order", clear_on_submit=True):      # жодного перезапуску, поки не натиснуто «Додати»
    st.subheader("Новий чек")
    c1, c2, c3 = st.columns(3)
    bill = c1.number_input("Рахунок, $", 1.0, 500.0, 20.0)
    tip = c2.number_input("Чайові, $", 0.0, 100.0, 3.0)
    size = c3.number_input("Гостей", 1, 10, 2)
    day = c1.selectbox("День", list(DAY_UA), format_func=DAY_UA.get)
    time = c2.selectbox("Зміна", list(TIME_UA), format_func=TIME_UA.get)
    sex = c3.selectbox("Стать", list(SEX_UA), format_func=SEX_UA.get)
    smoker = c1.selectbox("Курці", list(SMOKER_UA), format_func=SMOKER_UA.get)
    if st.form_submit_button("Додати"):
        st.session_state.added.append(Order(bill, tip, sex, smoker, day, time, int(size)))
        st.rerun()                                     # перемалювати KPI з новим чеком

st.caption(f"Додано вручну: {len(st.session_state.added)}")
st.download_button("⬇️ Завантажити чеки (CSV)", data=to_csv(orders),
                   file_name="orders.csv", mime="text/csv")
