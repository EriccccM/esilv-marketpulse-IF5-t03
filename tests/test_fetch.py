from datetime import date

import pandas as pd
import pytest

from src.data.fetch import DataUnavailableError, fetch_prices, load_prices, save_prices


def fake_yahoo(**kwargs):
    """Imite la reponse de yfinance (colonnes MultiIndex), sans reseau."""
    tickers = kwargs["tickers"]
    idx = pd.DatetimeIndex(["2026-01-02", "2026-01-05"], tz="Europe/Paris")
    cols = pd.MultiIndex.from_product([["Close", "Volume"], tickers])
    return pd.DataFrame([[1.0] * len(cols), [2.0] * len(cols)], index=idx, columns=cols)


def test_fetch_prices_returns_one_column_per_ticker():
    out = fetch_prices(
        ["A", "B", "I"], date(2026, 1, 1), date(2026, 1, 6), downloader=fake_yahoo
    )
    assert list(out.columns) == ["A", "B", "I"]
    assert out.index.tz is None


def test_empty_response_raises():
    with pytest.raises(DataUnavailableError):
        fetch_prices(
            ["A"], date(2026, 1, 1), date(2026, 1, 6), downloader=lambda **k: None
        )


def test_missing_ticker_raises():
    def partial(**kwargs):
        return fake_yahoo(tickers=["A"])

    with pytest.raises(DataUnavailableError):
        fetch_prices(["A", "B"], date(2026, 1, 1), date(2026, 1, 6), downloader=partial)


def test_save_and_load(tmp_path):
    prices = pd.DataFrame(
        {"A": [1.5, 2.5]},
        index=pd.DatetimeIndex(["2026-01-02", "2026-01-05"], name="date"),
    )
    path = tmp_path / "prices.csv"
    save_prices(prices, path)
    pd.testing.assert_frame_equal(load_prices(path), prices, check_freq=False)
