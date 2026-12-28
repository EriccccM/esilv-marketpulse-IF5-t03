"""Dashboard Dash : LVMH et TotalEnergies face au CAC 40."""

import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
from dash import Dash, Input, Output, dash_table, dcc, html

from src.analytics.performance import (
    cumulative_return,
    filter_period,
    performance_gap,
    rebase_100,
)
from src.config import BENCHMARK, DATA_FILE, INSTRUMENTS, INTERVAL, LOOKBACK_DAYS
from src.data.cleaning import align_series
from src.data.fetch import (
    DataUnavailableError,
    download_last_year,
    load_prices,
    save_prices,
)

TICKERS = [inst.ticker for inst in INSTRUMENTS]
# Une couleur par série ; l'indice est en gris pointillé car il sert de repère.
STYLES = [
    {"color": "#7a4b94"},
    {"color": "#d1495b"},
    {"color": "#6b7280", "dash": "dot"},
]
COLUMNS = [
    "Série",
    "Premier cours",
    "Dernier cours",
    "Perf. cumulée",
    "Écart vs indice",
]


def load_data(path: str = DATA_FILE) -> pd.DataFrame:
    """Lit le CSV local ; le télécharge d'abord s'il n'existe pas."""
    if Path(path).exists():
        return load_prices(path)
    prices = download_last_year(TICKERS, LOOKBACK_DAYS, INTERVAL)
    save_prices(prices, path)
    return prices


def build_view(prices: pd.DataFrame, start=None, end=None):
    """Renvoie (message, graphique, lignes du tableau) pour la période choisie."""
    period = filter_period(prices, start, end)
    if len(period) < 2:
        return (
            "Période trop courte : choisissez au moins deux séances.",
            go.Figure(),
            [],
        )

    based = rebase_100(period)
    figure = go.Figure()
    for inst, style in zip(INSTRUMENTS, STYLES, strict=True):
        figure.add_scatter(
            x=based.index, y=based[inst.ticker], name=inst.label, line=style
        )
    figure.update_layout(
        template="plotly_white",
        yaxis_title="Base 100 au début de la période",
        hovermode="x unified",
        legend={"orientation": "h", "y": 1.1},
        margin={"l": 50, "r": 10, "t": 40, "b": 30},
    )

    performance = cumulative_return(period)
    gaps = performance_gap(period, BENCHMARK.ticker)
    rows = []
    for inst in INSTRUMENTS:
        ticker = inst.ticker
        gap = f"{gaps[ticker] * 100:+.2f} pts" if ticker in gaps else "Référence"
        values = [
            inst.label,
            f"{period[ticker].iloc[0]:.2f}",
            f"{period[ticker].iloc[-1]:.2f}",
            f"{performance[ticker]:+.2%}",
            gap,
        ]
        rows.append(dict(zip(COLUMNS, values, strict=True)))

    message = f"Du {period.index[0]:%d/%m/%Y} au {period.index[-1]:%d/%m/%Y}."
    return message, figure, rows


def create_app(prices: pd.DataFrame | None = None, error: str | None = None) -> Dash:
    app = Dash(__name__, title="MarketPulse")
    header = [
        html.H1("MarketPulse"),
        html.P("LVMH et TotalEnergies ont-elles fait mieux que le CAC 40 ?"),
        html.P(
            " / ".join(inst.label for inst in INSTRUMENTS) + ". Source : Yahoo Finance."
        ),
    ]
    page_style = {
        "maxWidth": "960px",
        "margin": "0 auto",
        "padding": "1rem",
        "fontFamily": "Georgia",
    }

    aligned, dropped = None, 0
    if error is None:
        aligned, dropped = align_series(prices[TICKERS])
        if aligned.empty:
            error = "Aucune date commune aux trois séries."
    if error:
        warning = html.P(f"Données indisponibles. {error}", role="alert")
        app.layout = html.Main([*header, warning], style=page_style)
        return app

    first, last = aligned.index[0].date(), aligned.index[-1].date()
    app.layout = html.Main(
        [
            *header,
            html.P(f"Dates écartées faute de cours pour les trois séries : {dropped}."),
            dcc.DatePickerRange(
                id="period",
                min_date_allowed=first,
                max_date_allowed=last,
                start_date=first,
                end_date=last,
                display_format="DD/MM/YYYY",
            ),
            html.P(id="message"),
            dcc.Graph(id="chart"),
            dash_table.DataTable(
                id="table",
                columns=[{"name": c, "id": c} for c in COLUMNS],
                style_table={"overflowX": "auto"},
                style_cell={"textAlign": "left", "padding": "0.5rem"},
            ),
        ],
        style=page_style,
    )

    @app.callback(
        Output("message", "children"),
        Output("chart", "figure"),
        Output("table", "data"),
        Input("period", "start_date"),
        Input("period", "end_date"),
    )
    def update(start, end):
        return build_view(aligned, start, end)

    return app


def main() -> None:
    try:
        app = create_app(load_data())
    except DataUnavailableError as exc:
        print(f"ERREUR : {exc}", file=sys.stderr)
        app = create_app(error=str(exc))
    app.run(host="127.0.0.1", port=8050)


if __name__ == "__main__":
    main()
