# MarketPulse

Application Python qui compare deux instruments financiers à un indice de référence sur un an,
avec un dashboard Dash.

- Indice : CAC 40 (`^FCHI`) — Instrument A : LVMH (`MC.PA`) — Instrument B : TotalEnergies (`TTE.PA`)
- Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)

## Installation (terminal Linux / Codespaces)

```bash
git clone <url-du-depot>
cd <nom-du-depot>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancement

```bash
python -m scripts.fetch_data     # télécharge 1 an de cours dans data/prices.csv
./scripts/run_app.sh             # ouvre le dashboard sur http://127.0.0.1:8050
```

Si `data/prices.csv` n'existe pas, le dashboard le télécharge au démarrage.
Aucun identifiant ni clé n'est nécessaire.

## Tests

```bash
ruff check .
ruff format --check .
pytest -q
```

Les tests utilisent des données locales (`tests/fixtures/`) et ne se connectent pas à Yahoo Finance.
Ces contrôles sont rejoués par GitHub Actions à chaque Pull Request.

## Source des données

Yahoo Finance, via la bibliothèque `yfinance` : cours de clôture **ajustés** (dividendes et
divisions d'actions), fréquence quotidienne, un an glissant.

## Hypothèses

- Seules les dates où les trois séries ont un cours sont conservées (pas de recopie de la veille).
- Rendement journalier : `P_t / P_{t-1} − 1`. Base 100 : `100 × P_t / P_0`.
- Performance cumulée : `P_fin / P_début − 1`. Écart vs indice : perf. instrument − perf. indice.

## Limites connues

- Yahoo Finance n'est pas une source officielle ; sans connexion, le dashboard affiche un message
  d'erreur.
- `^FCHI` est un indice de prix (dividendes non réinvestis), alors que les cours des actions sont
  ajustés.

## Structure

```
src/config.py           univers (indice, instruments, période)
src/data/               téléchargement, sauvegarde, alignement des séries
src/analytics/          rendements, base 100, performances, écarts
src/app/dashboard.py    dashboard Dash
scripts/                téléchargement des données, lancement
tests/                  tests pytest
.github/workflows/      CI (lint, tests) et tag de version
```
