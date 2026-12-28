from datetime import date

import pandas as pd
import pytest

from src.providers.bloomberg_provider import (
    COLUMNS,
    BloombergUnavailableError,
    fetch_prices,
    to_close,
)

TICKERS = ["MC.PA", "^FCHI"]
START, END = date(2026, 1, 1), date(2026, 1, 31)


def raw_data():
    return pd.DataFrame(
        {
            "security": ["MC FP Equity", "CAC Index"],
            "date": ["2026-01-02"] * 2,
            "PX_OPEN": [9, 19],
            "PX_HIGH": [11, 21],
            "PX_LOW": [8, 18],
            "PX_LAST": [10, 20],
            "PX_VOLUME": [100, 200],
        }
    )


def test_sample_uses_common_schema(tmp_path):
    path = tmp_path / "sample.csv"
    raw_data().to_csv(path, index=False)
    data = fetch_prices(TICKERS, START, END, sample_path=path)
    assert list(data.columns) == COLUMNS
    assert to_close(data)[TICKERS].iloc[0].tolist() == [10, 20]


def test_live_with_mock_client():
    data = fetch_prices(TICKERS, START, END, mode="LIVE", client=lambda *a: raw_data())
    assert set(data["ticker"]) == set(TICKERS)


@pytest.mark.parametrize("client", [None, lambda *a: pd.DataFrame()])
def test_live_errors_are_explicit(client):
    with pytest.raises(BloombergUnavailableError):
        fetch_prices(TICKERS, START, END, mode="LIVE", client=client)


def test_missing_ticker_fails():
    with pytest.raises(BloombergUnavailableError):
        fetch_prices(["TTE.PA"], START, END, mode="LIVE", client=lambda *a: raw_data())
