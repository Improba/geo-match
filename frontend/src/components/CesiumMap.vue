<script setup lang="ts">
import { onMounted, ref, watch } from "vue";
import * as Cesium from "cesium";
import "cesium/Build/Cesium/Widgets/widgets.css";
import type { GeoJSON, GeoJSONFeature, DeptProperties, SchoolProperties, ProfessionalProperties } from "../types";

const props = defineProps<{
  geojson: GeoJSON | null;
  maxSchoolsPerVol: number;
}>();

const emit = defineEmits<{
  ready: [viewer: Cesium.Viewer];
}>();

const container = ref<HTMLDivElement>();
let viewer: Cesium.Viewer | null = null;

const COLORS = {
  covered: Cesium.Color.fromCssColorString("#22c55e"),
  underCovered: Cesium.Color.fromCssColorString("#f59e0b"),
  whiteZone: Cesium.Color.fromCssColorString("#ffffff"),
  school: Cesium.Color.fromCssColorString("#3b82f6"),
  professional: Cesium.Color.fromCssColorString("#22c55e"),
} as const;

onMounted(() => {
  if (!container.value) return;

  Cesium.Ion.defaultAccessToken = undefined as unknown as string;

  const creditContainer = document.createElement("div");
  viewer = new Cesium.Viewer(container.value, {
    baseLayer: false,
    baseLayerPicker: false,
    geocoder: false,
    homeButton: false,
    sceneModePicker: false,
    navigationHelpButton: false,
    animation: false,
    timeline: false,
    fullscreenButton: false,
    infoBox: true,
    selectionIndicator: true,
    creditContainer,
  });

  viewer.imageryLayers.addImageryProvider(
    new Cesium.OpenStreetMapImageryProvider({
      url: "https://tile.openstreetmap.org/",
    }),
  );

  const scene = viewer.scene;
  scene.backgroundColor = Cesium.Color.fromCssColorString("#0f172a");
  scene.globe.baseColor = Cesium.Color.fromCssColorString("#1e293b");
  scene.globe.showGroundAtmosphere = true;
  scene.skyAtmosphere.show = true;

  viewer.camera.flyTo({
    destination: Cesium.Cartesian3.fromDegrees(2.3, 46.6, 2_500_000),
    orientation: {
      heading: 0,
      pitch: Cesium.Math.toRadians(-90),
      roll: 0,
    },
    duration: 2.5,
  });

  emit("ready", viewer);
});

watch(
  () => props.geojson,
  (gj) => {
    if (!viewer || !gj) return;
    renderData(viewer, gj);
  },
);

function renderData(v: Cesium.Viewer, gj: GeoJSON) {
  v.entities.removeAll();

  const features = gj.features ?? [];

  const departments = features.filter(
    (f): f is GeoJSONFeature & { properties: DeptProperties } =>
      f.properties.kind === "department",
  );
  const schools = features.filter(
    (f): f is GeoJSONFeature & { properties: SchoolProperties } =>
      f.properties.kind === "school",
  );
  const pros = features.filter(
    (f): f is GeoJSONFeature & { properties: ProfessionalProperties } =>
      f.properties.kind === "professional",
  );

  // 1 — Department zone polygons (one per department, no duplicates)
  for (const dept of departments) {
    const p = dept.properties;
    let fillColor: Cesium.Color;
    if (p.status === "covered") {
      fillColor = COLORS.covered.withAlpha(0.30);
    } else if (p.status === "under_covered") {
      fillColor = COLORS.underCovered.withAlpha(0.30);
    } else {
      fillColor = COLORS.whiteZone.withAlpha(0.55);
    }

    let outlineColor: Cesium.Color;
    if (p.status === "covered") {
      outlineColor = COLORS.covered.withAlpha(0.7);
    } else if (p.status === "under_covered") {
      outlineColor = COLORS.underCovered.withAlpha(0.7);
    } else {
      outlineColor = COLORS.whiteZone.withAlpha(0.75);
    }

    addPolygon(v, dept.geometry, fillColor, outlineColor, {
      name: `${p.code} – ${p.name}`,
      description: deptPopup(p),
    });
  }

  // 2 — School markers
  for (const school of schools) {
    const [lon, lat] = school.geometry.coordinates as [number, number];
    v.entities.add({
      name: school.properties.name,
      position: Cesium.Cartesian3.fromDegrees(lon, lat),
      point: {
        pixelSize: 9,
        color: COLORS.school,
        outlineColor: Cesium.Color.WHITE,
        outlineWidth: 2,
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      },
      label: {
        text: school.properties.name,
        font: "600 13px Inter, system-ui, sans-serif",
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        outlineWidth: 3,
        outlineColor: Cesium.Color.BLACK,
        fillColor: Cesium.Color.WHITE,
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        pixelOffset: new Cesium.Cartesian2(0, -14),
        distanceDisplayCondition: new Cesium.DistanceDisplayCondition(0, 200_000),
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      },
      description: schoolPopup(school.properties),
    });
  }

  // 3 — Professional markers
  for (const pro of pros) {
    const [lon, lat] = pro.geometry.coordinates as [number, number];
    v.entities.add({
      name: pro.properties.name,
      position: Cesium.Cartesian3.fromDegrees(lon, lat),
      point: {
        pixelSize: 9,
        color: COLORS.professional,
        outlineColor: Cesium.Color.WHITE,
        outlineWidth: 2,
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      },
      label: {
        text: pro.properties.name,
        font: "500 13px Inter, system-ui, sans-serif",
        style: Cesium.LabelStyle.FILL_AND_OUTLINE,
        outlineWidth: 3,
        outlineColor: Cesium.Color.BLACK,
        fillColor: Cesium.Color.fromCssColorString("#bbf7d0"),
        verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
        pixelOffset: new Cesium.Cartesian2(0, -14),
        distanceDisplayCondition: new Cesium.DistanceDisplayCondition(0, 200_000),
        disableDepthTestDistance: Number.POSITIVE_INFINITY,
      },
      description: proPopup(pro.properties),
    });
  }

  if (features.length > 0) {
    v.flyTo(v.entities, { duration: 1.8 });
  }
}

function addPolygon(
  v: Cesium.Viewer,
  geometry: GeoJSONFeature["geometry"],
  fill: Cesium.Color,
  outline: Cesium.Color,
  meta: { name: string; description: string },
) {
  const coordSets =
    geometry.type === "MultiPolygon"
      ? (geometry.coordinates as number[][][][])
      : [geometry.coordinates as number[][][]];

  for (const rings of coordSets) {
    const outer = (rings[0] as number[][]).map(([lon, lat]) =>
      Cesium.Cartesian3.fromDegrees(lon, lat),
    );
    const holes = rings.slice(1).map(
      (ring) =>
        new Cesium.PolygonHierarchy(
          (ring as number[][]).map(([lon, lat]) =>
            Cesium.Cartesian3.fromDegrees(lon, lat),
          ),
        ),
    );

    v.entities.add({
      name: meta.name,
      description: meta.description,
      polygon: {
        hierarchy: new Cesium.PolygonHierarchy(outer, holes),
        material: fill,
        outline: true,
        outlineColor: outline,
        height: 0,
      },
    });
  }
}

/* ── InfoBox HTML builders ── */

function statusBadge(status: string): string {
  const map: Record<string, { bg: string; fg: string; label: string }> = {
    covered: { bg: "#052e16", fg: "#86efac", label: "Couvert" },
    under_covered: { bg: "#451a03", fg: "#fcd34d", label: "Sous-couvert" },
    white_zone: { bg: "#3f3f46", fg: "#fafafa", label: "Zone blanche" },
  };
  const s = map[status] ?? map.white_zone;
  return `<span style="background:${s.bg};color:${s.fg};padding:2px 8px;border-radius:4px;font-size:12px">${s.label}</span>`;
}

function deptPopup(p: DeptProperties): string {
  return `
    <div style="font-family:Inter,system-ui,sans-serif;line-height:1.6">
      ${statusBadge(p.status)}
      <table style="margin-top:8px;font-size:13px;border-collapse:collapse">
        <tr><td style="color:#94a3b8;padding-right:12px">Département</td><td>${p.code} – ${p.name}</td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Écoles</td><td><b>${p.schools}</b></td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Bénévoles</td><td><b>${p.volunteers}</b></td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Ratio écoles/bénévole</td><td><b>${p.density != null ? p.density : "—"}</b></td></tr>
      </table>
    </div>`;
}

function schoolPopup(p: SchoolProperties): string {
  return `
    <div style="font-family:Inter,system-ui,sans-serif;line-height:1.6">
      ${statusBadge(p.status)}
      <table style="margin-top:8px;font-size:13px;border-collapse:collapse">
        <tr><td style="color:#94a3b8;padding-right:12px">Ville</td><td>${p.city}</td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Département</td><td>${p.department} – ${p.department_name}</td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Bénévoles dans le dept.</td><td><b>${p.dept_volunteers}</b></td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Écoles dans le dept.</td><td><b>${p.dept_schools}</b></td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Ratio écoles/bénévole</td><td><b>${p.dept_density != null ? p.dept_density : "—"}</b></td></tr>
      </table>
    </div>`;
}

function proPopup(p: ProfessionalProperties): string {
  return `
    <div style="font-family:Inter,system-ui,sans-serif;line-height:1.6">
      <span style="background:#052e16;color:#86efac;padding:2px 8px;border-radius:4px;font-size:12px">Bénévole</span>
      <table style="margin-top:8px;font-size:13px;border-collapse:collapse">
        <tr><td style="color:#94a3b8;padding-right:12px">Entreprise</td><td>${p.company}</td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Ville</td><td>${p.city}</td></tr>
        <tr><td style="color:#94a3b8;padding-right:12px">Zones d'intervention</td><td>${p.zone_labels.join("<br/>")}</td></tr>
      </table>
    </div>`;
}
</script>

<template>
  <div ref="container" class="cesium-container" />
</template>

<style scoped>
.cesium-container {
  position: absolute;
  inset: 0;
}
</style>
