"""Univers d'analyse : un indice de reference et deux instruments distincts."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Instrument:
    name: str
    ticker: str
    exchange: str

    @property
    def label(self) -> str:
        return f"{self.name} ({self.ticker})"


BENCHMARK = Instrument("CAC 40", "^FCHI", "Euronext Paris")
INSTRUMENT_A = Instrument("LVMH", "MC.PA", "Euronext Paris")
INSTRUMENT_B = Instrument("TotalEnergies", "TTE.PA", "Euronext Paris")
INSTRUMENTS = [INSTRUMENT_A, INSTRUMENT_B, BENCHMARK]  # le dernier est l'indice

LOOKBACK_DAYS = 365  # historique cible : un an
INTERVAL = "1d"  # frequence quotidienne
DATA_FILE = "data/prices.csv"
