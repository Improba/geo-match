export interface Stats {
  total_schools: number;
  total_professionals: number;
  covered_schools: number;
  under_covered_schools: number;
  white_zone_schools: number;
  covered_departments: number;
  under_covered_departments: number;
  white_zone_departments: number;
  total_departments: number;
  max_schools_per_vol: number;
  coverage_rate: number;
}

export interface DeptProperties {
  kind: "department";
  code: string;
  name: string;
  status: "covered" | "under_covered" | "white_zone";
  schools: number;
  volunteers: number;
  density: number | null;
}

export interface SchoolProperties {
  kind: "school";
  name: string;
  city: string;
  department: string;
  department_name: string;
  status: string;
  dept_volunteers: number;
  dept_schools: number;
  dept_density: number | null;
}

export interface ProfessionalProperties {
  kind: "professional";
  name: string;
  company: string;
  city: string;
  departments: string[];
  zone_labels: string[];
}

export type FeatureProperties =
  | DeptProperties
  | SchoolProperties
  | ProfessionalProperties;

export interface GeoJSONFeature {
  type: "Feature";
  geometry: {
    type: string;
    coordinates: number[] | number[][] | number[][][] | number[][][][];
  };
  properties: FeatureProperties;
}

export interface GeoJSON {
  type: "FeatureCollection";
  features: GeoJSONFeature[];
}

export interface ApiResponse {
  geojson: GeoJSON;
  stats: Stats;
}
