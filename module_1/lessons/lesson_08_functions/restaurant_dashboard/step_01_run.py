# Крок 1. Перший запуск: дані з pipeline.py на веб-сторінці
#     streamlit run step_01_run.py
import streamlit as st

from pipeline import load_orders

st.title("🍽️ Bistro Analytics")

orders = load_orders()
st.write("Чеків у базі:", len(orders))
st.write("Перший чек:", orders[0]._asdict())
