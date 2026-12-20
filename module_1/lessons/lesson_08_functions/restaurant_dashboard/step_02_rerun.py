# Крок 2. Модель перезапуску: кожен клік виконує файл знову згори донизу
#     streamlit run step_02_rerun.py   — і дивись у термінал
import random

import streamlit as st

from pipeline import load_orders

print("▶ скрипт стартував")
orders = load_orders()
print(f"  load_orders(): {len(orders)} чеків")

st.title("🍽️ Bistro Analytics")
st.write("Чеків у базі:", len(orders))

if st.button("Показати випадковий чек"):
    order = random.choice(orders)
    print("  кнопка натиснута, обрано:", order)
    st.write(order._asdict())
