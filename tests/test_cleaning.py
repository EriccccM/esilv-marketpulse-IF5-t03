import numpy as np
import pandas as pd

from src.data.cleaning import align_series, clean_prices


def test_three_series_aligned_on_common_dates(raw_prices):
    aligned, dropped = align_series(raw_prices)
    assert list(aligned.columns) == ["AAA", "BBB", "IDX"]
    assert [d.strftime("%m-%d") for d in aligned.index] == [
        "01-02",
        "01-06",
        "01-08",
        "01-12",
    ]
    assert not aligned.isna().any().any()
    assert dropped == 3


def test_clean_prices_sorts_dedups_and_rejects_non_positive():
    df = pd.DataFrame(
        {"X": [10.0, -1.0, 12.0, 11.0], "Y": [1.0, 1.0, 1.0, 1.0]},
        index=pd.to_datetime(["2026-01-03", "2026-01-02", "2026-01-04", "2026-01-04"]),
    )
    out = clean_prices(df)
    assert out.index.is_monotonic_increasing
    assert not out.index.has_duplicates
    assert out.loc["2026-01-04", "X"] == 11.0
    assert np.isnan(out.loc["2026-01-02", "X"])


def test_no_common_dates_gives_empty_result():
    df = pd.DataFrame(
        {"A": [1.0, np.nan], "B": [np.nan, 2.0]},
        index=pd.to_datetime(["2026-01-02", "2026-01-05"]),
    )
    aligned, dropped = align_series(df)
    assert aligned.empty
    assert dropped == 2
