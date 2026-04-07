import type { GeoJSON, DeptProperties, SchoolProperties } from "../types";

function downloadCsv(filename: string, content: string) {
  const bom = "\uFEFF";
  const blob = new Blob([bom + content], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

function escapeCsv(val: string | number | null | undefined): string {
  if (val == null) return "";
  const s = String(val);
  return s.includes(",") || s.includes('"') || s.includes("\n")
    ? `"${s.replace(/"/g, '""')}"`
    : s;
}

const STATUS_LABELS: Record<string, string> = {
  covered: "Couvert",
  under_covered: "Sous-couvert",
  white_zone: "Zone blanche",
};

function statusOrder(status: string): number {
  if (status === "white_zone") return 0;
  if (status === "under_covered") return 1;
  return 2;
}

export interface Recommendation {
  code: string;
  name: string;
  schools: number;
  volunteers: number;
  status: string;
  reason: string;
}

export function useExport() {
  function extractDepartments(geojson: GeoJSON) {
    return geojson.features
      .filter((f): f is typeof f & { properties: DeptProperties } =>
        f.properties.kind === "department",
      )
      .map((f) => f.properties)
      .sort((a, b) => {
        const so = statusOrder(a.status) - statusOrder(b.status);
        if (so !== 0) return so;
        return b.schools - a.schools;
      });
  }

  function extractSchools(geojson: GeoJSON) {
    return geojson.features
      .filter((f): f is typeof f & { properties: SchoolProperties } =>
        f.properties.kind === "school",
      )
      .map((f) => f.properties)
      .sort((a, b) => {
        const so = statusOrder(a.status) - statusOrder(b.status);
        if (so !== 0) return so;
        return a.name.localeCompare(b.name);
      });
  }

  function exportDepartments(geojson: GeoJSON) {
    const depts = extractDepartments(geojson);
    const header = "Département,Nom,Statut,Écoles,Bénévoles,Ratio écoles/bénévole";
    const rows = depts.map((d) =>
      [
        escapeCsv(d.code),
        escapeCsv(d.name),
        escapeCsv(STATUS_LABELS[d.status] ?? d.status),
        d.schools,
        d.volunteers,
        d.density != null ? d.density : "",
      ].join(","),
    );
    downloadCsv("zonage_departements.csv", [header, ...rows].join("\n"));
  }

  function exportSchools(geojson: GeoJSON) {
    const schools = extractSchools(geojson);
    const header =
      "École,Ville,Département,Nom département,Statut,Bénévoles dept,Écoles dept,Ratio dept";
    const rows = schools.map((s) =>
      [
        escapeCsv(s.name),
        escapeCsv(s.city),
        escapeCsv(s.department),
        escapeCsv(s.department_name),
        escapeCsv(STATUS_LABELS[s.status] ?? s.status),
        s.dept_volunteers,
        s.dept_schools,
        s.dept_density != null ? s.dept_density : "",
      ].join(","),
    );
    downloadCsv("ecoles_analyse.csv", [header, ...rows].join("\n"));
  }

  function getRecommendations(geojson: GeoJSON): Recommendation[] {
    const depts = extractDepartments(geojson);
    const recs: Recommendation[] = [];

    const whiteWithSchools = depts
      .filter((d) => d.status === "white_zone" && d.schools > 0)
      .sort((a, b) => b.schools - a.schools);

    for (const d of whiteWithSchools) {
      recs.push({
        code: d.code,
        name: d.name,
        schools: d.schools,
        volunteers: 0,
        status: d.status,
        reason: `${d.schools} école${d.schools > 1 ? "s" : ""} sans aucun bénévole`,
      });
    }

    const underCovered = depts
      .filter((d) => d.status === "under_covered" && d.density != null)
      .sort((a, b) => (b.density ?? 0) - (a.density ?? 0));

    for (const d of underCovered) {
      const needed = Math.ceil(d.schools / 5) - d.volunteers;
      recs.push({
        code: d.code,
        name: d.name,
        schools: d.schools,
        volunteers: d.volunteers,
        status: d.status,
        reason: `Ratio ${d.density} — ${needed > 0 ? needed : 1} bénévole${needed > 1 ? "s" : ""} de plus nécessaire${needed > 1 ? "s" : ""}`,
      });
    }

    return recs;
  }

  return { exportDepartments, exportSchools, getRecommendations };
}
