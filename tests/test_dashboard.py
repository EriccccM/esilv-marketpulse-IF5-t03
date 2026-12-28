import pandas as pd

from src.app.dashboard import TICKERS, build_view, create_app


def sample_prices():
    index = pd.to_datetime(["2026-01-02", "2026-01-05", "2026-01-06"])
    values = [[100, 50, 200], [110, 50, 200], [120, 45, 210]]
    return pd.DataFrame(values, index=index, columns=TICKERS)


def test_view_shows_three_series_and_gaps():
    message, figure, rows = build_view(sample_prices())
    assert "02/01/2026" in message
    assert len(figure.data) == 3
    assert rows[0]["Perf. cumulée"] == "+20.00%"
    assert rows[0]["Écart vs indice"] == "+15.00 pts"
    assert rows[2]["Écart vs indice"] == "Référence"


def test_short_period_shows_message():
    message, _, rows = build_view(sample_prices(), "2026-01-06", "2026-01-06")
    assert "trop courte" in message
    assert rows == []


def test_unavailable_data_is_reported():
    app = create_app(error="Réseau coupé.")
    assert "Données indisponibles" in str(app.layout)


def test_app_builds_with_prices():
    assert "period" in str(create_app(sample_prices()).layout)
