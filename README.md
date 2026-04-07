# Geo-Match Bénévoles

Cartographie intelligente des **zones blanches** pour le matching établissements scolaires / bénévoles.

<p align="center">
  <img src="docs/images/02-demo-zones.png" alt="Vue d'ensemble — carte de zonage avec données de démonstration" width="100%">
</p>

<p align="center">
  <img src="docs/images/01-landing.png" alt="Page d'accueil — globe et interface d'import" width="48%">
  <img src="docs/images/03-sidebar-stats.png" alt="Panneau latéral — statistiques et recommandations" width="24%">
</p>

---

## Pourquoi cet outil ?

De nombreuses organisations éducatives coordonnent l'intervention de **professionnels bénévoles** dans des **établissements scolaires**. Le défi : identifier les zones géographiques non couvertes pour cibler les efforts de recrutement.

Geo-Match résout ce problème en une étape :

1. **Importez** deux fichiers CSV (écoles + bénévoles)
2. **Visualisez** instantanément une carte interactive de la France avec le zonage par département
3. **Identifiez** les zones blanches (aucun bénévole), sous-couvertes ou couvertes
4. **Exportez** les résultats en CSV pour votre CRM ou vos outils internes

L'outil géocode automatiquement les adresses via la [Géoplateforme IGN](https://geoservices.ign.fr/), classifie les départements selon le ratio écoles/bénévole, et affiche le tout sur un globe 3D interactif (CesiumJS + OpenStreetMap).

## Quickstart

**Prérequis :** [Docker](https://docs.docker.com/get-docker/) installé et lancé. C'est tout.

```bash
git clone <repo-url> && cd EPA
./scripts/start.sh
```

Ouvrez ensuite :

| Service   | URL                       |
| --------- | ------------------------- |
| Interface | http://localhost:5173     |
| API docs  | http://localhost:8000/docs|

Cliquez sur **"Charger la démo"** dans l'interface pour voir le résultat avec des données d'exemple.

Pour arrêter :

```bash
./scripts/start.sh down
```

## Documentation

| Document | Contenu |
| -------- | ------- |
| [Architecture](docs/architecture.md) | Stack technique, structure du projet, pipeline de traitement |
| [API](docs/api.md) | Endpoints REST, structure GeoJSON, exemples de réponses |
| [Format des données](docs/data-format.md) | Spécification des CSV d'entrée, colonne `zones`, cas particuliers |
| [Développement](docs/development.md) | Commandes, hot-reload, Docker Compose, variables d'environnement |

## Licence

[MIT](LICENSE) — [Improba](https://improba.fr)
