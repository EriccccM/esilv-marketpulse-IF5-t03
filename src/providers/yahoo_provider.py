"""Acquisition des cours depuis Yahoo Finance (via la bibliotheque yfinance).

Choix : on demande des cours ajustes (auto_adjust=True). La colonne "Close" renvoyee
integre alors dividendes et divisions d'actions, ce qui rend les performances comparables
entre une action et un indice de prix.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd


class DataUnavailableError(RuntimeError):
    """Les donnees n'ont pas pu etre obtenues."""


Downloader = Callable[..., pd.DataFrame]


def _default_downloader(**kwargs) -> pd.DataFrame:
    # Import paresseux : les tests et le mode hors ligne n'ont pas besoin de yfinance.
    import yfinance as yf

    return yf.download(**kwargs)


def extract_close(raw: pd.DataFrame, tickers: Sequence[str]) -> pd.DataFrame:
    """Extrait les cours de cloture au format large (index = date, colonnes = tickers).

    yfinance renvoie des colonnes MultiIndex quand plusieurs tickers
    sont demandes, et parfois des colonnes simples pour un seul ticker.
    """
    if raw is None or raw.empty:
        raise DataUnavailableError("Aucune donnee renvoyee par la source.")

    if isinstance(raw.columns, pd.MultiIndex):
        if "Close" not in raw.columns.get_level_values(0):
            raise DataUnavailableError("Colonne 'Close' absente de la reponse.")
        close = raw["Close"].copy()
    else:
        if "Close" not in raw.columns:
            raise DataUnavailableError("Colonne 'Close' absente de la reponse.")
        close = raw[["Close"]].copy()
        close.columns = [tickers[0]]

    missing = [t for t in tickers if t not in close.columns or close[t].dropna().empty]
    if missing:
        raise DataUnavailableError(f"Aucune donnee pour : {', '.join(missing)}")

    close = close[list(tickers)]
    close.index = pd.to_datetime(close.index).tz_localize(None).normalize()
    close.index.name = "date"
    close.columns.name = None
    return close


def fetch_prices(
    tickers: Sequence[str],
    start: date,
    end: date,
    interval: str = "1d",
    downloader: Downloader | None = None,
) -> pd.DataFrame:
    """Telecharge les cours ajustes des tickers entre start et end.

    Le parametre `downloader` permet d'injecter une fausse source dans les tests :
    la CI ne sollicite jamais Yahoo Finance.
    """
    if not tickers:
        raise ValueError("La liste de tickers est vide.")
    downloader = downloader or _default_downloader

    try:
        raw = downloader(
            tickers=list(tickers),
            start=start.isoformat(),
            end=end.isoformat(),
            interval=interval,
            auto_adjust=True,
            progress=False,
            threads=False,
        )
    except Exception as exc:  # erreurs reseau ou de la bibliotheque
        raise DataUnavailableError(f"Echec du telechargement : {exc}") from exc

    return extract_close(raw, tickers)


def save_prices(prices: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(path, index_label="date")


def load_prices(path: str | Path) -> pd.DataFrame:
    return pd.read_csv(path, index_col="date", parse_dates=["date"])


def download_last_year(
    tickers: Sequence[str], lookback_days: int, interval: str, today: date | None = None
) -> pd.DataFrame:
    """Telecharge les `lookback_days` derniers jours."""
    today = today or datetime.now(ZoneInfo("Europe/Paris")).date()
    end = today + timedelta(days=1)
    start = end - timedelta(days=lookback_days + 1)
    return fetch_prices(tickers, start, end, interval)
