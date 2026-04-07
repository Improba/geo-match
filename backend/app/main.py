import io
from pathlib import Path

import pandas as pd
from fastapi import FastAPI, File, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from .geocoder import geocode_batch
from .matcher import classify, parse_zones, postcode_to_dept
from .models import Professional, School
from .zones import build_zone_features, get_dept_names

app = FastAPI(title="EPA Geo-Match Bénévoles", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_state: dict = {
    "geojson": None,
    "stats": None,
    "raw_schools": [],
    "raw_pros": [],
}


def _parse_schools_df(df: pd.DataFrame, coords: list) -> list[School]:
    schools: list[School] = []
    for i, (_, row) in enumerate(df.iterrows()):
        s = School(
            name=row["nom"],
            address=row.get("adresse", ""),
            postcode=str(row["code_postal"]),
            city=row["ville"],
        )
        if coords[i]:
            s.lon, s.lat = coords[i]
        schools.append(s)
    return schools


def _parse_pros_df(df: pd.DataFrame, coords: list) -> list[Professional]:
    professionals: list[Professional] = []
    for i, (_, row) in enumerate(df.iterrows()):
        if "zones" in df.columns and pd.notna(row.get("zones")):
            raw_zones = str(row["zones"])
        else:
            raw_zones = str(row["code_postal"])
        departments = parse_zones(raw_zones)

        p = Professional(
            name=row["nom"],
            company=row["entreprise"],
            postcode=str(row["code_postal"]),
            city=row["ville"],
            zones=[t.strip() for t in raw_zones.split(";") if t.strip()],
            departments=departments,
        )
        if coords[i]:
            p.lon, p.lat = coords[i]
        professionals.append(p)
    return professionals


def _geocode_entries(df: pd.DataFrame) -> list[dict]:
    return [
        {
            "address": row.get("adresse", ""),
            "postcode": str(row["code_postal"]),
            "city": row["ville"],
        }
        for _, row in df.iterrows()
    ]


def _build_geojson(
    schools: list[School],
    professionals: list[Professional],
    dept_info: dict[str, dict],
) -> dict:
    dept_names = get_dept_names()
    features: list[dict] = []

    for s in schools:
        if s.lon is None:
            continue
        info = dept_info.get(s.department, {})
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [s.lon, s.lat]},
                "properties": {
                    "kind": "school",
                    "name": s.name,
                    "city": s.city,
                    "department": s.department,
                    "department_name": dept_names.get(s.department, ""),
                    "status": s.status,
                    "dept_volunteers": info.get("volunteers", 0),
                    "dept_schools": info.get("schools", 0),
                    "dept_density": info.get("density"),
                },
            }
        )

    for p in professionals:
        if p.lon is None:
            continue
        zone_labels = [
            f"{d} \u2013 {dept_names.get(d, '')}" for d in p.departments
        ]
        features.append(
            {
                "type": "Feature",
                "geometry": {"type": "Point", "coordinates": [p.lon, p.lat]},
                "properties": {
                    "kind": "professional",
                    "name": p.name,
                    "company": p.company,
                    "city": p.city,
                    "departments": p.departments,
                    "zone_labels": zone_labels,
                },
            }
        )

    zone_features = build_zone_features(dept_info)

    return {"type": "FeatureCollection", "features": zone_features + features}


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.post("/api/upload")
async def upload(
    ecoles: UploadFile = File(...),
    professionnels: UploadFile = File(...),
    max_schools_per_vol: int = Query(5, ge=1, le=50),
):
    schools_df = pd.read_csv(
        io.StringIO((await ecoles.read()).decode("utf-8")),
        dtype={"code_postal": str},
    )
    pros_df = pd.read_csv(
        io.StringIO((await professionnels.read()).decode("utf-8")),
        dtype={"code_postal": str},
    )

    school_coords = await geocode_batch(_geocode_entries(schools_df))
    pro_coords = await geocode_batch(_geocode_entries(pros_df))

    schools = _parse_schools_df(schools_df, school_coords)
    professionals = _parse_pros_df(pros_df, pro_coords)

    schools, professionals, stats, dept_info = classify(
        schools, professionals, max_schools_per_vol
    )
    geojson = _build_geojson(schools, professionals, dept_info)

    _state["geojson"] = geojson
    _state["stats"] = stats.model_dump()
    _state["raw_schools"] = [s.model_dump() for s in schools]
    _state["raw_pros"] = [p.model_dump() for p in professionals]

    return {"geojson": geojson, "stats": stats.model_dump()}


@app.get("/api/recalculate")
async def recalculate(max_schools_per_vol: int = Query(5, ge=1, le=50)):
    """Re-run classification with a new threshold without re-geocoding."""
    if not _state["raw_schools"]:
        return {"error": "No data uploaded yet"}

    schools = [School(**s) for s in _state["raw_schools"]]
    professionals = [Professional(**p) for p in _state["raw_pros"]]

    for s in schools:
        s.status = "unknown"

    schools, professionals, stats, dept_info = classify(
        schools, professionals, max_schools_per_vol
    )
    geojson = _build_geojson(schools, professionals, dept_info)

    _state["geojson"] = geojson
    _state["stats"] = stats.model_dump()

    return {"geojson": geojson, "stats": stats.model_dump()}


@app.get("/api/demo")
async def demo(max_schools_per_vol: int = Query(5, ge=1, le=50)):
    """Load the bundled sample CSV files and run the full pipeline."""
    data_dir = Path("/data")
    ecoles_path = data_dir / "ecoles_exemple.csv"
    pros_path = data_dir / "professionnels_exemple.csv"

    if not ecoles_path.exists() or not pros_path.exists():
        return {"error": "Sample data files not found in /data"}

    schools_df = pd.read_csv(ecoles_path, dtype={"code_postal": str})
    pros_df = pd.read_csv(pros_path, dtype={"code_postal": str})

    school_coords = await geocode_batch(_geocode_entries(schools_df))
    pro_coords = await geocode_batch(_geocode_entries(pros_df))

    schools = _parse_schools_df(schools_df, school_coords)
    professionals = _parse_pros_df(pros_df, pro_coords)

    schools, professionals, stats, dept_info = classify(
        schools, professionals, max_schools_per_vol
    )
    geojson = _build_geojson(schools, professionals, dept_info)

    _state["geojson"] = geojson
    _state["stats"] = stats.model_dump()
    _state["raw_schools"] = [s.model_dump() for s in schools]
    _state["raw_pros"] = [p.model_dump() for p in professionals]

    return {"geojson": geojson, "stats": stats.model_dump()}


@app.get("/api/geojson")
def get_geojson():
    if _state["geojson"] is None:
        return {"type": "FeatureCollection", "features": []}
    return _state["geojson"]


@app.get("/api/stats")
def get_stats():
    if _state["stats"] is None:
        return {"message": "Aucune donnée importée"}
    return _state["stats"]
