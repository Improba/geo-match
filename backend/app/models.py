from pydantic import BaseModel


class School(BaseModel):
    name: str
    address: str = ""
    postcode: str
    city: str
    lon: float | None = None
    lat: float | None = None
    department: str = ""
    status: str = "unknown"


class Professional(BaseModel):
    name: str
    company: str
    postcode: str
    city: str
    lon: float | None = None
    lat: float | None = None
    zones: list[str] = []
    departments: list[str] = []


class Stats(BaseModel):
    total_schools: int
    total_professionals: int
    covered_schools: int
    under_covered_schools: int
    white_zone_schools: int
    covered_departments: int
    under_covered_departments: int
    white_zone_departments: int
    total_departments: int
    max_schools_per_vol: int
    coverage_rate: float
