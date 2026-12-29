# Cahier des charges initial — MarketPulse

## Équipe

| | |
|---|---|
| Dépôt GitHub | `https://github.com/<compte>/esilv-marketpulse-<groupe>-t<numero>` |
| Référent | Hok Meng |
| Date | `30/12/2026` |
| Statut de validation | `<en attente / validé le ... par ...>` |

| Membre | Compte GitHub | Rôle |
|---|---|---|
| Hok Meng | `@khemhokmeng-spec ` | Référent, cadrage, alignement des données |
| Eric | `@EriccccM` | Structure du projet, analytics |
| Paul | `@Paul8756` | Acquisition des données, dashboard |
| Maxence | `@Napmax` | CI, version de remise |

## Question financière et public

Sur un an, LVMH (luxe) et TotalEnergies (énergie), deux grandes pondérations du CAC 40 aux
moteurs économiques différents, ont-elles fait mieux ou moins bien que leur indice ?
Public : étudiants et investisseurs particuliers.

## Instruments

| Rôle | Nom | Ticker | Place de cotation | Lien avec l'indice | Source |
|---|---|---|---|---|---|
| Indice | CAC 40 | `^FCHI` | Euronext Paris | Référence | Yahoo Finance |
| Instrument A | LVMH | `MC.PA` | Euronext Paris | Composant du CAC 40 | Yahoo Finance |
| Instrument B | TotalEnergies | `TTE.PA` | Euronext Paris | Composant du CAC 40 | Yahoo Finance |

Les trois séries sont disponibles en historique quotidien sur Yahoo Finance.

## Données

- Période : un an glissant ; fréquence : quotidienne.
- Champ de prix : clôture ajustée (dividendes et divisions).
- Jours non cotés et dates manquantes : seules les dates communes aux trois séries sont gardées.
- Prix non numériques ou ≤ 0 : considérés comme manquants.

## KPI, graphique et page Dash

- Graphique : les trois courbes en base 100.
- Indicateurs par série : premier et dernier cours ajusté, performance cumulée, écart de
  performance face à l'indice.
- Interaction : sélection de la période.
- Messages : données indisponibles, dates écartées, période trop courte.

```
MarketPulse
Indice, instrument A, instrument B, source
[message données]
Période : [début -> fin]
[graphique base 100 : 3 courbes]
Indicateurs : série | premier cours | dernier cours | perf. cumulée | écart vs indice
```

## Backlog

Chaque ligne est une GitHub Issue : <`url-du-depot/issues`>.
Le développeur et le reviewer sont deux personnes différentes.

| # | Objectif | Critères d'acceptation | Fichiers | Dev | Reviewer | Résultat vérifiable |
|---|---|---|---|---|---|---|
| 1 | Cahier des charges | Document complet et validé par l'intervenant | `docs/PROJECT_SCOPE.md`, `README.md` | Hok Meng | Eric | Document lisible sur GitHub |
| 2 | Structure du projet et univers | Dépendances, `.gitignore`, dossiers, univers défini | `requirements.txt`, `.gitignore`, `src/config.py`, `__init__.py` | Eric | Paul | `pip install -r requirements.txt` fonctionne |
| 3 | Acquisition Yahoo Finance | Cours ajustés des 3 séries, erreur claire si indisponible, tests sans réseau | `src/data/fetch.py`, `scripts/fetch_data.py`, `tests/test_fetch.py` | Paul | Maxence | `python -m scripts.fetch_data` crée `data/prices.csv` |
| 4 | Intégration continue | Jobs Ruff et pytest sur chaque PR, sans secret ni accès réseau aux données | `.github/workflows/ci.yml` | Maxence | Hok Meng | Checks verts sur la PR |
| 5 | Alignement des trois séries | Dates communes, dates non alignées et manquantes gérées, tests déterministes | `src/data/cleaning.py`, `tests/conftest.py`, `tests/fixtures/`, `tests/test_cleaning.py` | Hok Meng | Eric | `pytest tests/test_cleaning.py` |
| 6 | Comparaison des séries | Rendements, base 100 démarrant à 100, perf. cumulée, écarts A/indice et B/indice | `src/analytics/performance.py`, `tests/test_performance.py` | Eric | Paul | `pytest tests/test_performance.py` |
| 7 | Dashboard Dash | Identification des 3 séries, graphique, indicateurs, sélection de période, messages d'erreur | `src/app/dashboard.py`, `scripts/run_app.sh`, `tests/test_dashboard.py` | Paul | Maxence | `./scripts/run_app.sh` |
| 8 | Version de remise | Tag SemVer sur `main` après revue, README de reproduction | `.github/workflows/release.yml`, `README.md` | Maxence | Hok Meng | Tag `v1.0.0` visible |

## Lancement et tests

Voir le [README](../README.md) : installation, `python -m scripts.fetch_data`,
`./scripts/run_app.sh`, `ruff check .`, `ruff format --check .`, `pytest -q`.

## Risques, dépendances, exclusions

- Risque : Yahoo Finance indisponible → message d'erreur dans le dashboard ; tests hors ligne.
- Dépendances externes : pandas, numpy, dash, plotly, yfinance, pytest, ruff.
- Exclus : Bloomberg, déploiement en ligne, conteneurs, indicateurs facultatifs
  (volatilité, drawdown, corrélation, Sharpe).
