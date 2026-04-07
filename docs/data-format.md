# Format des données

## Fichiers CSV d'entrée

L'application attend deux fichiers CSV encodés en UTF-8.

### ecoles.csv

Liste des établissements scolaires.

| Colonne       | Obligatoire | Description                     |
| ------------- | ----------- | ------------------------------- |
| `nom`         | oui         | Nom de l'établissement          |
| `adresse`     | non         | Adresse postale (améliore le géocodage) |
| `code_postal` | oui         | Code postal (5 chiffres)        |
| `ville`       | oui         | Nom de la ville                 |

**Exemple :**

```csv
nom,adresse,code_postal,ville
Collège Jean Moulin,12 rue de la République,69001,Lyon
Lycée Victor Hugo,5 avenue des Champs,75008,Paris
École Primaire Pasteur,,23000,Guéret
```

### professionnels.csv

Liste des professionnels bénévoles.

| Colonne       | Obligatoire | Description                                      |
| ------------- | ----------- | ------------------------------------------------ |
| `nom`         | oui         | Nom du bénévole                                  |
| `entreprise`  | oui         | Nom de l'entreprise                              |
| `code_postal` | oui         | Code postal du bénévole                          |
| `ville`       | oui         | Ville du bénévole                                |
| `zones`       | non         | Départements d'intervention (voir ci-dessous)    |

**Exemple :**

```csv
nom,entreprise,code_postal,ville,zones
Marie Dupont,Acme Corp,69003,Lyon,69;01;42
Pierre Martin,Tech SA,75012,Paris,75;92;93;94
Jean Durand,BTP Plus,13001,Marseille,
```

### Colonne `zones` — format flexible

La colonne `zones` définit les départements dans lesquels le bénévole peut intervenir.

- Séparateurs acceptés : `;` `,` espace ou `|`
- Formats acceptés pour chaque valeur :
  - Code département : `69`, `2A`, `971`
  - Code postal : `69003` → résolu automatiquement vers le département `69`
- Si la colonne est absente ou vide, le département est déduit du `code_postal` du bénévole

**Exemples de valeurs valides :**

```
69;01;42        → départements 69, 01, 42
75,92,93        → départements 75, 92, 93
2A;2B           → Corse-du-Sud et Haute-Corse
69003;01000     → départements 69 et 01
```

## Cas particuliers géographiques

| Cas              | Règle appliquée                                    |
| ---------------- | -------------------------------------------------- |
| DOM-TOM (97xxx)  | Code département = 3 premiers chiffres (971, 972…) |
| Corse (20xxx)    | ≤ 20190 → 2A, > 20190 → 2B                        |
| Métropole        | Code département = 2 premiers chiffres             |

## Données de démonstration

Le dossier `data/` contient des fichiers prêts à l'emploi :

- `ecoles_exemple.csv` — ~18 écoles réparties sur la France
- `professionnels_exemple.csv` — ~9 bénévoles (Île-de-France, Rhône-Alpes, PACA)
- `departements.geojson` — contours des départements français (utilisé pour le rendu cartographique)

Ces données sont automatiquement utilisées par le bouton "Charger la démo" de l'interface, ou via l'endpoint `GET /api/demo`.
