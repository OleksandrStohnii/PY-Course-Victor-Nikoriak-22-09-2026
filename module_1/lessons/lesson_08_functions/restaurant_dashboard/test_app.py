"""Крок 12. Тести інтерфейсу: застосунок запускається без браузера через AppTest.

    pytest test_app.py

Логіку перевіряє test_pipeline.py (без Streamlit і без інтернету). Тут — лише те,
що сторінка запускається, а віджети правильно пов'язані з run_pipeline().
Першому запуску потрібен інтернет: seaborn завантажує набір tips.
"""
from streamlit.testing.v1 import AppTest

TIMEOUT = 60   # перший запуск завантажує дані


def run_app():
    return AppTest.from_file("app.py", default_timeout=TIMEOUT).run()


def test_app_starts_with_all_orders():
    at = run_app()
    assert not at.exception
    assert at.title[0].value == "🍽️ Bistro Analytics"
    assert "244 з 244 чеків" in at.caption[0].value
    assert len(at.metric) == 4


def test_day_filter_changes_kpis():
    at = run_app()
    revenue_all = at.metric[0].value

    at.multiselect(key="f_day").set_value(["Sat"]).run()

    assert "87 з 244 чеків" in at.caption[0].value
    assert at.metric[0].value != revenue_all


def test_empty_filter_shows_warning():
    at = run_app()
    at.multiselect(key="f_day").set_value([]).run()

    assert "Немає чеків" in at.warning[0].value
    assert len(at.metric) == 0          # st.stop(): KPI не намальовані


def test_reset_button_restores_defaults():
    at = run_app()
    at.multiselect(key="f_day").set_value(["Sun"]).run()

    at.button[0].click().run()          # «Скинути фільтри»

    assert at.multiselect(key="f_day").value == ["Thur", "Fri", "Sat", "Sun"]
    assert "244 з 244 чеків" in at.caption[0].value
