import pytest

from src.analytics.performance import (
    cumulative_return,
    daily_returns,
    filter_period,
    performance_gap,
    rebase_100,
)


def test_base_100_starts_at_100(aligned_prices):
    base = rebase_100(aligned_prices)
    assert (base.iloc[0] == 100).all()
    assert base["AAA"].tolist() == pytest.approx([100, 121, 133.1, 110])


def test_daily_returns(aligned_prices):
    rets = daily_returns(aligned_prices)
    assert len(rets) == 3
    assert rets["AAA"].tolist() == pytest.approx([0.21, 0.10, 110 / 133.1 - 1])


def test_returns_compound_to_cumulative_return(aligned_prices):
    compounded = (1 + daily_returns(aligned_prices)).prod() - 1
    assert compounded.tolist() == pytest.approx(
        cumulative_return(aligned_prices).tolist()
    )


def test_gap_vs_benchmark(aligned_prices):
    gap = performance_gap(aligned_prices, "IDX")
    assert list(gap.index) == ["AAA", "BBB"]
    assert gap["AAA"] == pytest.approx(0.10)
    assert gap["BBB"] == pytest.approx(0.0)


def test_missing_values_are_rejected(raw_prices):
    with pytest.raises(ValueError):
        rebase_100(raw_prices)


def test_filter_period(aligned_prices):
    assert len(filter_period(aligned_prices, "2026-01-06", "2026-01-08")) == 2
