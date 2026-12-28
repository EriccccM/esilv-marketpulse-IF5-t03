"""Normalisation et alignement des trois series sur les dates communes.

Choix : on ne garde que les dates ou les trois series ont un cours. On ne recopie pas
le cours de la veille (forward-fill), ce qui creerait des rendements nuls artificiels
les jours non cotes.
"""

import pandas as pd


def clean_prices(prices: pd.DataFrame) -> pd.DataFrame:
    """Trie les dates, supprime les doublons et les prix non numeriques ou <= 0."""
    df = prices.copy()
    df.index = pd.to_datetime(df.index)
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)
    df.index = df.index.normalize()
    df.index.name = "date"
    df = df.sort_index()
    df = df[~df.index.duplicated(keep="last")]
    df = df.apply(pd.to_numeric, errors="coerce")
    df = df.where(df > 0)
    return df.dropna(how="all")


def align_series(prices: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Renvoie les prix sur les dates communes et le nombre de dates ecartees."""
    df = clean_prices(prices)
    aligned = df.dropna(how="any")
    return aligned, len(df) - len(aligned)
