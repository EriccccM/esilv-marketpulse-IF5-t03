"""Telecharge un an de cours ajustes Yahoo Finance : python -m scripts.fetch_data"""

import sys

from src.config import DATA_FILE, INSTRUMENTS, INTERVAL, LOOKBACK_DAYS
from src.data.fetch import DataUnavailableError, download_last_year, save_prices


def main() -> int:
    tickers = [inst.ticker for inst in INSTRUMENTS]
    try:
        prices = download_last_year(tickers, LOOKBACK_DAYS, INTERVAL)
    except DataUnavailableError as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        return 1
    save_prices(prices, DATA_FILE)
    print(f"{len(prices)} lignes enregistrees dans {DATA_FILE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
