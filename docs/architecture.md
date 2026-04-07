# Architecture

## Vue d'ensemble

Geo-Match est une application web composée de deux services orchestrés par Docker Compose :

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Compose                        │
│                                                          │
│  ┌──────────────┐         ┌──────────────────────────┐  │
│  │   Frontend    │  /api → │        Backend            │  │
│  │  Vue 3 + Vite │ proxy   │       FastAPI             │  │
│  │  CesiumJS     │─────────│  geocoder · matcher ·     │  │
│  │  :5173        │         │  zones                    │  │
│  └──────────────┘         │  :8000                    │  │
│                            └───────────┬──────────────┘  │
│                                        │                 │
│                              ┌─────────▼──────────┐     │
│                              │   /data (volume)    │     │
│                              │  CSV + GeoJSON      │     │
│                              └────────────────────┘     │
└─────────────────────────────────────────────────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │  Géoplateforme IGN   │
                          │  data.geopf.fr       │
                          └─────────────────────┘
```

## Stack technique

| Couche    | Technologie                                         |
| --------- | --------------------------------------------------- |
| Backend   | Python 3.12, FastAPI, Uvicorn, pandas, httpx, shapely |
| Frontend  | Vue 3, TypeScript, Vite 6, CesiumJS ~1.125          |
| Carte     | CesiumJS + tuiles OpenStreetMap (libre, sans token)  |
| Géocodage | Géoplateforme IGN (`data.geopf.fr`)                 |
| Infra     | Docker Compose, images Python 3.12-slim & Node 20 Alpine |

## Structure du projet

```
EPA/
├── scripts/start.sh           # Script de lancement (vérifie Docker)
├── docker/docker-compose.yml  # Orchestration des services
├── backend/                   # API FastAPI
│   ├── Dockerfile
│   ├── requirements.txt
│   └── app/
│       ├── main.py            # Endpoints REST
│       ├── geocoder.py        # Géocodage via Géoplateforme IGN
│       ├── matcher.py         # Classification zones & densité
│       ├── models.py          # Modèles Pydantic
│       └── zones.py           # Construction GeoJSON départements
├── frontend/                  # Interface Vue 3
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.ts
│   └── src/
│       ├── App.vue
│       ├── components/
│       │   ├── CesiumMap.vue      # Globe 3D, polygones, markers
│       │   └── SidebarPanel.vue   # Upload, stats, seuil, export
│       └── composables/
│           ├── useApi.ts          # Client REST
│           └── useExport.ts       # Export CSV
├── data/                      # Données de démonstration + contours
│   ├── ecoles_exemple.csv
│   ├── professionnels_exemple.csv
│   └── departements.geojson
└── docs/                      # Documentation
```

## Pipeline de traitement

Le traitement suit ce pipeline lorsqu'un utilisateur importe des CSV ou lance la démo :

```
CSV (écoles + professionnels)
  → Parsing (pandas)
  → Géocodage batch (Géoplateforme IGN, endpoint data.geopf.fr)
  → Extraction département depuis code postal
  → Comptage écoles et bénévoles par département
  → Classification par densité :
      • Couvert : ratio écoles/bénévole ≤ seuil
      • Sous-couvert : ratio > seuil
      • Zone blanche : 0 bénévole dans le département
  → Génération GeoJSON (polygones départements + points)
  → Réponse au frontend avec GeoJSON + statistiques
```

## Frontend — rendu cartographique

Le frontend utilise CesiumJS avec des tuiles OpenStreetMap (aucun token Cesium Ion requis).

Les entités affichées sur le globe :

| Élément              | Rendu                                                    |
| -------------------- | -------------------------------------------------------- |
| Départements         | Polygones colorés (vert = couvert, ambre = sous-couvert, blanc = zone blanche) |
| Écoles               | Points bleus avec label                                  |
| Bénévoles            | Points verts avec label                                  |
| Infobulles           | Clic sur un élément → popup avec détails                 |

La caméra s'anime automatiquement vers la France au chargement, puis se recentre sur les données après analyse.

## Stockage

Le backend utilise un stockage **en mémoire** (dictionnaire Python global). Les données ne sont pas persistées entre les redémarrages — c'est volontaire pour un démonstrateur.
