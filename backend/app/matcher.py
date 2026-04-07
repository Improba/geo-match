"""Zone-based matching: postal-code zones, department coverage, density check."""

from .models import Professional, School, Stats

CORSICA_SPLIT = 20190


def postcode_to_dept(postcode: str) -> str:
    """Map a 5-digit postal code to its 2-character department code."""
    code = postcode.strip()
    if code.startswith("97") and len(code) >= 3:
        return code[:3]
    if code.startswith("20") and len(code) == 5:
        try:
            return "2A" if int(code) <= CORSICA_SPLIT else "2B"
        except ValueError:
            return code[:2]
    return code[:2]


def parse_zones(raw: str) -> list[str]:
    """Parse a flexible zone string into a list of department codes.

    Accepted formats in the semicolon/comma-separated list:
      - "75"    → department 75
      - "2A"    → Corse-du-Sud
      - "95100" → resolved via postcode_to_dept → "95"
    """
    departments: list[str] = []
    for token in raw.replace(",", ";").split(";"):
        token = token.strip()
        if not token:
            continue
        if len(token) <= 3:
            departments.append(token.upper() if token[0].isalpha() else token)
        else:
            departments.append(postcode_to_dept(token))
    return sorted(set(departments))


def classify(
    schools: list[School],
    professionals: list[Professional],
    max_schools_per_vol: int,
) -> tuple[list[School], list[Professional], Stats, dict[str, dict]]:
    """Classify departments by volunteer coverage and density.

    Returns (schools, professionals, stats, dept_info) where dept_info maps
    department code → {status, schools, volunteers, density}.
    """
    dept_schools: dict[str, int] = {}
    for s in schools:
        if not s.postcode:
            continue
        s.department = postcode_to_dept(s.postcode)
        dept_schools[s.department] = dept_schools.get(s.department, 0) + 1

    dept_vols: dict[str, int] = {}
    for p in professionals:
        for dept in p.departments:
            dept_vols[dept] = dept_vols.get(dept, 0) + 1

    all_depts = set(dept_schools) | set(dept_vols)

    dept_info: dict[str, dict] = {}
    for dept in all_depts:
        sc = dept_schools.get(dept, 0)
        vo = dept_vols.get(dept, 0)
        if vo == 0:
            status = "white_zone"
            density = None
        else:
            density = round(sc / vo, 1)
            status = "under_covered" if density > max_schools_per_vol else "covered"
        dept_info[dept] = {
            "status": status,
            "schools": sc,
            "volunteers": vo,
            "density": density,
        }

    for s in schools:
        info = dept_info.get(s.department)
        s.status = info["status"] if info else "unknown"

    covered_schools = sum(
        1 for s in schools if s.status == "covered"
    )
    under_covered_schools = sum(
        1 for s in schools if s.status == "under_covered"
    )
    white_zone_schools = sum(
        1 for s in schools if s.status == "white_zone"
    )

    covered_depts = sum(1 for d in dept_info.values() if d["status"] == "covered")
    under_depts = sum(1 for d in dept_info.values() if d["status"] == "under_covered")
    white_depts = sum(1 for d in dept_info.values() if d["status"] == "white_zone")

    total_schools = covered_schools + under_covered_schools + white_zone_schools
    stats = Stats(
        total_schools=total_schools,
        total_professionals=len(professionals),
        covered_schools=covered_schools,
        under_covered_schools=under_covered_schools,
        white_zone_schools=white_zone_schools,
        covered_departments=covered_depts,
        under_covered_departments=under_depts,
        white_zone_departments=white_depts,
        total_departments=len(dept_info),
        max_schools_per_vol=max_schools_per_vol,
        coverage_rate=round(
            covered_schools / max(total_schools, 1) * 100, 1
        ),
    )

    return schools, professionals, stats, dept_info
