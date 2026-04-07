"""Build GeoJSON department zone features from boundary data."""

import json
from functools import lru_cache
from pathlib import Path


@lru_cache(maxsize=1)
def _load_dept_data() -> tuple[dict, dict]:
    """Load department polygons and names from the bundled GeoJSON."""
    geojson_path = Path("/data/departements.geojson")
    if not geojson_path.exists():
        return {}, {}

    with open(geojson_path) as f:
        data = json.load(f)

    polygons: dict[str, dict] = {}
    names: dict[str, str] = {}
    for feature in data.get("features", []):
        props = feature["properties"]
        code = props.get("code", "")
        polygons[code] = feature["geometry"]
        names[code] = props.get("nom", "")

    return polygons, names


def get_dept_names() -> dict[str, str]:
    """Return a mapping of department code to name."""
    _, names = _load_dept_data()
    return names


def build_zone_features(dept_info: dict[str, dict]) -> list[dict]:
    """Return GeoJSON features for all departments, colored by coverage status."""
    polygons, names = _load_dept_data()

    features: list[dict] = []
    for code, geometry in polygons.items():
        info = dept_info.get(
            code,
            {"status": "white_zone", "schools": 0, "volunteers": 0, "density": None},
        )
        features.append(
            {
                "type": "Feature",
                "geometry": geometry,
                "properties": {
                    "kind": "department",
                    "code": code,
                    "name": names.get(code, ""),
                    "status": info["status"],
                    "schools": info["schools"],
                    "volunteers": info["volunteers"],
                    "density": info["density"],
                },
            }
        )

    return features
