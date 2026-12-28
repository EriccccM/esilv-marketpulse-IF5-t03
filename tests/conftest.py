"""Donnees de test locales et deterministes (aucun appel a Yahoo Finance)."""

from pathlib import Path

import pandas as pd
import pytest

from src.config import Instrument
from src.data.cleaning import align_series

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def raw_prices():
    """3 series sur 7 dates, chacune avec une date manquante differente."""
    return pd.read_csv(
        FIXTURES / "prices_misaligned.csv", index_col="date", parse_dates=["date"]
    )


@pytest.fixture
def aligned_prices(raw_prices):
    """Dates communes 02/01, 06/01, 08/01, 12/01.
    AAA 100 -> 121 -> 133.1 -> 110 ; BBB 50 -> 55 -> 60.5 -> 50 ; IDX 1000 -> 1020 -> 1040 -> 1000
    """
    return align_series(raw_prices)[0]


@pytest.fixture
def instruments():
    return [
        Instrument("Action A", "AAA", "Test"),
        Instrument("Action B", "BBB", "Test"),
        Instrument("Indice", "IDX", "Test"),
    ]
