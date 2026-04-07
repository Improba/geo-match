<script setup lang="ts">
import { ref } from "vue";
import type { Viewer } from "cesium";
import type { GeoJSON, Stats } from "./types";
import CesiumMap from "./components/CesiumMap.vue";
import SidebarPanel from "./components/SidebarPanel.vue";

const viewer = ref<Viewer | null>(null);
const geojson = ref<GeoJSON | null>(null);
const stats = ref<Stats | null>(null);
const maxSchoolsPerVol = ref(5);

function onMapReady(v: Viewer) {
  viewer.value = v;
}

function onDataLoaded(data: { geojson: GeoJSON; stats: Stats }) {
  geojson.value = data.geojson;
  stats.value = data.stats;
}

function onThresholdChanged(val: number) {
  maxSchoolsPerVol.value = val;
}
</script>

<template>
  <CesiumMap
    :geojson="geojson"
    :max-schools-per-vol="maxSchoolsPerVol"
    @ready="onMapReady"
  />
  <SidebarPanel
    :stats="stats"
    :geojson="geojson"
    :max-schools-per-vol="maxSchoolsPerVol"
    @data-loaded="onDataLoaded"
    @threshold-changed="onThresholdChanged"
  />
</template>
