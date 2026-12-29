# MarketPulse

MarketPulse compare les performances de LVMH et TotalEnergies avec le CAC 40 sur une période
d'analyse choisie. Le dashboard Dash utilise des cours de clôture ajustés, récupérés depuis
Yahoo Finance.

- Indice : CAC 40 (`^FCHI`)
- Instrument A : LVMH (`MC.PA`)
- Instrument B : TotalEnergies (`TTE.PA`)
- Cahier des charges : [docs/PROJECT_SCOPE.md](docs/PROJECT_SCOPE.md)

## Prérequis

Python 3.12 est utilisé par la CI. Une connexion Internet est nécessaire au premier lancement si
`data/prices.csv` n'existe pas, car l'application récupère alors les cours auprès de Yahoo Finance.

## Installation et lancement sous Windows

Depuis PowerShell, à la racine du dépôt :

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.dashboard
```

Le dashboard est disponible sur <http://127.0.0.1:8050>. Pour récupérer le CSV avant de lancer
l'interface, exécuter :

```powershell
.\.venv\Scripts\python.exe -m scripts.fetch_data
```

## Installation et lancement sous Linux ou Codespaces

```bash
git clone https://github.com/EriccccM/esilv-marketpulse-IF5-t03.git
cd esilv-marketpulse-IF5-t03
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m scripts.fetch_data     # facultatif : le dashboard télécharge les cours si le CSV manque
./scripts/run.sh
```

Le script `scripts/run.sh` lance `python -m src.dashboard` sur <http://127.0.0.1:8050>.
`scripts/run_app.sh` reste disponible comme ancien nom de lancement.

## Tests et qualité

```bash
ruff check .
ruff format --check .
pytest -q
```

Les tests utilisent des données locales et ne contactent ni Yahoo Finance ni Bloomberg. La CI
exécute les contrôles Ruff et pytest sur les Pull Requests et les mises à jour de `main`.

## Données et calculs

Yahoo Finance fournit les cours de clôture ajustés quotidiennement sur un an glissant. Les séries
sont alignées sur les dates communes. Le dashboard affiche les trois courbes en base 100, les
premier et dernier cours ajustés, la performance cumulée et l'écart de performance face au CAC 40.
Le sélecteur de dates met à jour le graphique et le tableau.

Le module Bloomberg sous `src/providers/` est une extension isolée : son mode d'échantillon et
son client simulé sont testés, mais aucune connexion Bloomberg réelle n'est incluse ni utilisée
par le dashboard.

Limite connue : le CAC 40 (`^FCHI`) est un indice de prix sans dividendes réinvestis, tandis que
les cours des actions sont ajustés.

## Structure

```text
src/config.py                    univers et paramètres d'analyse
src/data/                        acquisition Yahoo Finance et nettoyage des séries
src/analytics/performance.py     rendements, base 100 et performances
src/app/dashboard.py             interface Dash et interaction de période
src/dashboard.py                 point d'entrée compatible pour lancer le dashboard
src/providers/bloomberg_provider.py  extension Bloomberg isolée, sans accès direct intégré
scripts/                         téléchargement et lancement (run.sh, run_app.sh)
tests/                           tests hors ligne et données de test
.github/workflows/               CI et workflow manuel de tag SemVer
```
