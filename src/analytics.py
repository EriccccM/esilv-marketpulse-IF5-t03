"""Comparaison des trois series (prix alignes : index = dates, colonnes = tickers)."""

import pandas as pd


def _check(prices: pd.DataFrame) -> None:
    if prices.empty:
        raise ValueError("Tableau de prix vide.")
    if prices.isna().any().any():
        raise ValueError("Valeurs manquantes : alignez les series d'abord.")


def filter_period(prices: pd.DataFrame, start=None, end=None) -> pd.DataFrame:
    """Restreint aux dates entre start et end (bornes incluses)."""
    if start is not None:
        prices = prices[prices.index >= pd.Timestamp(start)]
    if end is not None:
        prices = prices[prices.index <= pd.Timestamp(end)]
    return prices


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Rendements journaliers : P_t / P_{t-1} - 1."""
    _check(prices)
    return prices.pct_change().iloc[1:]


def rebase_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Base 100 a la premiere date : 100 * P_t / P_0."""
    _check(prices)
    return prices / prices.iloc[0] * 100


def cumulative_return(prices: pd.DataFrame) -> pd.Series:
    """Performance cumulee sur la periode : P_fin / P_debut - 1."""
    _check(prices)
    return prices.iloc[-1] / prices.iloc[0] - 1


def performance_gap(prices: pd.DataFrame, benchmark: str) -> pd.Series:
    """Ecart de performance cumulee de chaque instrument face a l'indice."""
    cum = cumulative_return(prices)
    return (cum - cum[benchmark]).drop(benchmark)
