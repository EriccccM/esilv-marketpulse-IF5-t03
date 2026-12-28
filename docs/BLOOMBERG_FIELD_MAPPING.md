# Provider Bloomberg

## Champs

| Champ Bloomberg | Colonne commune |
|---|---|
| security | ticker |
| date | date |
| PX_OPEN | open |
| PX_HIGH | high |
| PX_LOW | low |
| PX_LAST | close |
| PX_VOLUME | volume |

Symboles : `MC.PA` = MC FP Equity, `TTE.PA` = TTE FP Equity, `^FCHI` = CAC Index.

## Modes

- `APPROVED_SAMPLE` (par défaut) : lit un CSV dont l'usage est autorisé. Ce n'est pas du direct.
- `LIVE` : exige un client à fournir. **Aucune connexion réelle n'est implémentée ni testée.**

## Accès réel

Il faudrait un accès autorisé, par exemple un terminal Bloomberg ouvert et la bibliothèque
`blpapi` (Desktop API). La disponibilité pour l'équipe reste à confirmer.

## Conditions

Respecter la licence Bloomberg, ne publier aucune donnée sans autorisation et ne mettre
aucun identifiant dans le dépôt. Vérifier les réglages d'ajustement de `PX_LAST`.
