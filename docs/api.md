# API Backend

Le backend expose une API REST documentée automatiquement via Swagger UI à l'adresse `http://localhost:8000/docs`.

## Endpoints

### `GET /api/health`

Healthcheck. Retourne `{"status": "ok"}` si le service est opérationnel.

### `POST /api/upload`

Upload et analyse de deux fichiers CSV.

**Paramètres :**

| Paramètre            | Type       | Description                                  |
| -------------------- | ---------- | -------------------------------------------- |
| `ecoles`             | File (CSV) | Fichier des établissements scolaires         |
| `professionnels`     | File (CSV) | Fichier des professionnels bénévoles         |
| `max_schools_per_vol`| int (query)| Seuil écoles/bénévole (défaut: 5, min: 1, max: 50) |

**Réponse :** `{ "geojson": {...}, "stats": {...} }`

### `GET /api/recalculate`

Recalcule la classification avec un nouveau seuil, sans relancer le géocodage.

**Paramètres :**

| Paramètre            | Type       | Description                                  |
| -------------------- | ---------- | -------------------------------------------- |
| `max_schools_per_vol`| int (query)| Nouveau seuil (défaut: 5, min: 1, max: 50)  |

**Réponse :** `{ "geojson": {...}, "stats": {...} }`

### `GET /api/demo`

Charge les fichiers CSV de démonstration inclus dans le projet et lance l'analyse complète.

**Paramètres :**

| Paramètre            | Type       | Description                                  |
| -------------------- | ---------- | -------------------------------------------- |
| `max_schools_per_vol`| int (query)| Seuil (défaut: 5)                            |

**Réponse :** `{ "geojson": {...}, "stats": {...} }`

### `GET /api/geojson`

Retourne le dernier GeoJSON calculé, ou une FeatureCollection vide si aucune analyse n'a été lancée.

### `GET /api/stats`

Retourne les dernières statistiques calculées.

**Exemple de réponse stats :**

```json
{
  "total_schools": 18,
  "total_professionals": 9,
  "covered_schools": 8,
  "under_covered_schools": 6,
  "white_zone_schools": 4,
  "covered_departments": 14,
  "under_covered_departments": 1,
  "white_zone_departments": 4,
  "total_departments": 19,
  "max_schools_per_vol": 5,
  "coverage_rate": 44.4
}
```

## Structure GeoJSON

Le GeoJSON retourné contient trois types de features identifiées par `properties.kind` :

### `department` — polygones de zonage

```json
{
  "type": "Feature",
  "geometry": { "type": "Polygon", "coordinates": [...] },
  "properties": {
    "kind": "department",
    "code": "75",
    "name": "Paris",
    "status": "covered",
    "schools": 3,
    "volunteers": 2,
    "density": 1.5
  }
}
```

Statuts possibles : `covered`, `under_covered`, `white_zone`.

### `school` — marqueurs écoles

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.35, 48.86] },
  "properties": {
    "kind": "school",
    "name": "Collège Jean Moulin",
    "city": "Paris",
    "department": "75",
    "department_name": "Paris",
    "status": "covered",
    "dept_volunteers": 2,
    "dept_schools": 3,
    "dept_density": 1.5
  }
}
```

### `professional` — marqueurs bénévoles

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.38, 48.85] },
  "properties": {
    "kind": "professional",
    "name": "Marie Dupont",
    "company": "Acme Corp",
    "city": "Paris",
    "departments": ["75", "92"],
    "zone_labels": ["75 – Paris", "92 – Hauts-de-Seine"]
  }
}
```
