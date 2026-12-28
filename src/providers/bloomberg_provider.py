"""Fournisseur Bloomberg : modes LIVE et APPROVED_SAMPLE."""

from collections.abc import Callable, Sequence
from datetime import date
from pathlib import Path

import pandas as pd

from src.data.fetch import DataUnavailableError

SYMBOLS = {"MC.PA": "MC FP Equity", "TTE.PA": "TTE FP Equity", "^FCHI": "CAC Index"}
FIELDS = {
    "security": "ticker",
    "date": "date",
    "PX_OPEN": "open",
    "PX_HIGH": "high",
    "PX_LOW": "low",
    "PX_LAST": "close",
    "PX_VOLUME": "volume",
}
COLUMNS = ["date", "ticker", "open", "high", "low", "close", "volume"]


class BloombergUnavailableError(DataUnavailableError):
    """Accès ou données Bloomberg indisponibles."""


def normalize(raw: pd.DataFrame, tickers: Sequence[str]) -> pd.DataFrame:
    """Convertit les champs Bloomberg au schéma commun (une ligne par date et titre)."""
    if raw is None or raw.empty:
        raise BloombergUnavailableError("Réponse Bloomberg vide.")
    missing = [field for field in FIELDS if field not in raw.columns]
    if missing:
        raise BloombergUnavailableError(f"Champs absents : {missing}")

    data = raw.rename(columns=FIELDS)[COLUMNS].copy()
    data["ticker"] = data["ticker"].replace({v: k for k, v in SYMBOLS.items()})
    data = data[data["ticker"].isin(tickers)]
    data["date"] = pd.to_datetime(data["date"])
    for column in COLUMNS[2:]:
        data[column] = pd.to_numeric(data[column], errors="coerce")

    absent = [t for t in tickers if data.loc[data["ticker"] == t, "close"].isna().all()]
    if absent:
        raise BloombergUnavailableError(f"Aucune donnée pour : {absent}")
    data = data.drop_duplicates(["date", "ticker"], keep="last")
    return data.sort_values(["date", "ticker"]).reset_index(drop=True)


def fetch_prices(
    tickers: Sequence[str],
    start: date,
    end: date,
    mode: str = "APPROVED_SAMPLE",
    sample_path: str | Path | None = None,
    client: Callable[..., pd.DataFrame] | None = None,
) -> pd.DataFrame:
    """Renvoie les cours entre start et end, bornes incluses.

    En mode LIVE, `client(securities, fields, start, end)` doit être fourni par une
    personne disposant d'un accès Bloomberg autorisé.
    """
    if mode == "LIVE":
        if client is None:
            raise BloombergUnavailableError("Aucun accès Bloomberg configuré.")
        securities = [SYMBOLS.get(t, t) for t in tickers]
        try:
            raw = client(securities, list(FIELDS)[2:], start, end)
        except Exception as exc:
            raise BloombergUnavailableError(f"Échec Bloomberg : {exc}") from exc
    elif mode == "APPROVED_SAMPLE":
        if sample_path is None or not Path(sample_path).exists():
            raise BloombergUnavailableError("Échantillon introuvable.")
        raw = pd.read_csv(sample_path)
    else:
        raise ValueError(f"Mode inconnu : {mode}")

    data = normalize(raw, tickers)
    data = data[data["date"].between(pd.Timestamp(start), pd.Timestamp(end))]
    if set(data["ticker"]) != set(tickers):
        raise BloombergUnavailableError("Données manquantes sur la période.")
    return data.reset_index(drop=True)


def to_close(data: pd.DataFrame) -> pd.DataFrame:
    """Tableau date x titre des clôtures, attendu par le nettoyage et les calculs."""
    close = data.pivot(index="date", columns="ticker", values="close")
    close.columns.name = None
    return close
