<script setup lang="ts">
import { ref, computed, watch } from "vue";
import type { Stats, ApiResponse, GeoJSON } from "../types";
import { useApi } from "../composables/useApi";
import { useExport, type Recommendation } from "../composables/useExport";

const props = defineProps<{
  stats: Stats | null;
  geojson: GeoJSON | null;
  maxSchoolsPerVol: number;
}>();

const emit = defineEmits<{
  dataLoaded: [data: ApiResponse];
  thresholdChanged: [value: number];
}>();

const api = useApi();
const { exportDepartments, exportSchools, getRecommendations } = useExport();

const ecolesFile = ref<File | null>(null);
const prosFile = ref<File | null>(null);
const loading = ref(false);
const error = ref("");
const hasData = ref(false);
const threshold = ref(props.maxSchoolsPerVol);
const dragOver = ref(false);

let debounceTimer: ReturnType<typeof setTimeout> | null = null;

const canSubmit = computed(() => ecolesFile.value && prosFile.value && !loading.value);

const recommendations = computed<Recommendation[]>(() => {
  if (!props.geojson) return [];
  return getRecommendations(props.geojson);
});

function onFileChange(e: Event) {
  const input = e.target as HTMLInputElement;
  if (input.files) pickFiles(input.files);
}

function onDrop(e: DragEvent) {
  dragOver.value = false;
  if (e.dataTransfer?.files) pickFiles(e.dataTransfer.files);
}

function pickFiles(list: FileList) {
  for (const f of list) {
    const lower = f.name.toLowerCase();
    if (lower.includes("ecole") || lower.includes("école")) {
      ecolesFile.value = f;
    } else if (lower.includes("pro")) {
      prosFile.value = f;
    } else if (!ecolesFile.value) {
      ecolesFile.value = f;
    } else if (!prosFile.value) {
      prosFile.value = f;
    }
  }
}

async function runAnalysis() {
  if (!ecolesFile.value || !prosFile.value) return;
  loading.value = true;
  error.value = "";
  try {
    const result = await api.uploadFiles(
      ecolesFile.value,
      prosFile.value,
      threshold.value,
    );
    emit("dataLoaded", result);
    hasData.value = true;
  } catch (e) {
    error.value = e instanceof Error ? e.message : "Erreur inconnue";
  } finally {
    loading.value = false;
  }
}

async function runDemo() {
  loading.value = true;
  error.value = "";
  try {
    const result = await api.loadDemo(threshold.value);
    emit("dataLoaded", result);
    hasData.value = true;
  } catch (e) {
    error.value = e instanceof Error ? e.message : "Erreur inconnue";
  } finally {
    loading.value = false;
  }
}

function doExportDepartments() {
  if (props.geojson) exportDepartments(props.geojson);
}

function doExportSchools() {
  if (props.geojson) exportSchools(props.geojson);
}

watch(threshold, (val) => {
  emit("thresholdChanged", val);
  if (!hasData.value) return;
  if (debounceTimer) clearTimeout(debounceTimer);
  debounceTimer = setTimeout(async () => {
    try {
      const result = await api.recalculate(val);
      emit("dataLoaded", result);
    } catch (e) {
      console.error("Recalculate failed", e);
    }
  }, 300);
});
</script>

<template>
  <aside class="sidebar">
    <div class="sidebar-inner">
      <header class="sidebar-header">
        <h1 class="sidebar-title">Geo-Match</h1>
        <p class="sidebar-subtitle">Bénévoles &times; Écoles</p>
      </header>

      <!-- Upload -->
      <section class="section">
        <h2 class="section-title">Importer les données</h2>
        <div
          class="upload-zone"
          :class="{ 'drag-over': dragOver }"
          @click="($refs.fileInput as HTMLInputElement).click()"
          @dragover.prevent="dragOver = true"
          @dragleave="dragOver = false"
          @drop.prevent="onDrop"
        >
          <svg
            class="upload-icon"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="1.5"
            stroke-linecap="round"
            stroke-linejoin="round"
          >
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
            <polyline points="17 8 12 3 7 8" />
            <line x1="12" y1="3" x2="12" y2="15" />
          </svg>
          <p class="upload-text">Glissez vos fichiers CSV</p>
          <p class="upload-hint">ecoles.csv + professionnels.csv</p>
          <input
            ref="fileInput"
            type="file"
            multiple
            accept=".csv"
            hidden
            @change="onFileChange"
          />
        </div>
        <div v-if="ecolesFile || prosFile" class="file-list">
          <p v-if="ecolesFile" class="file-item">&#10003; Écoles : {{ ecolesFile.name }}</p>
          <p v-if="prosFile" class="file-item">&#10003; Pros : {{ prosFile.name }}</p>
        </div>
        <button
          class="submit-btn"
          :disabled="!canSubmit"
          @click="runAnalysis"
        >
          {{ loading ? "Analyse en cours\u2026" : "Analyser" }}
        </button>
        <div class="demo-divider"><span>ou</span></div>
        <button
          class="demo-btn"
          :disabled="loading"
          @click="runDemo"
        >
          {{ loading ? "Chargement\u2026" : "Charger la démo" }}
        </button>
        <p v-if="error" class="error-text">{{ error }}</p>
      </section>

      <!-- Stats -->
      <section v-if="stats" class="section">
        <h2 class="section-title">Résultats</h2>
        <div class="stats-grid">
          <div class="stat-card stat-blue">
            <span class="stat-value">{{ stats.total_schools }}</span>
            <span class="stat-label">Écoles</span>
          </div>
          <div class="stat-card stat-green">
            <span class="stat-value">{{ stats.total_professionals }}</span>
            <span class="stat-label">Bénévoles</span>
          </div>
        </div>
        <div class="stats-grid stats-grid-3">
          <div class="stat-card stat-green">
            <span class="stat-value">{{ stats.covered_departments }}</span>
            <span class="stat-label">Depts couverts</span>
          </div>
          <div class="stat-card stat-amber">
            <span class="stat-value">{{ stats.under_covered_departments }}</span>
            <span class="stat-label">Sous-couverts</span>
          </div>
          <div class="stat-card stat-neutral">
            <span class="stat-value">{{ stats.white_zone_departments }}</span>
            <span class="stat-label">Zones blanches</span>
          </div>
        </div>
        <p class="coverage-line">
          Taux de couverture : <strong>{{ stats.coverage_rate }}%</strong>
        </p>
      </section>

      <!-- Recommendations -->
      <section v-if="recommendations.length > 0" class="section">
        <h2 class="section-title">Priorités recrutement</h2>
        <div class="reco-list">
          <div
            v-for="rec in recommendations"
            :key="rec.code"
            class="reco-card"
            :class="{ 'reco-white': rec.status === 'white_zone', 'reco-under': rec.status === 'under_covered' }"
          >
            <div class="reco-header">
              <span class="reco-dept">{{ rec.code }}</span>
              <span class="reco-name">{{ rec.name }}</span>
            </div>
            <p class="reco-reason">{{ rec.reason }}</p>
          </div>
        </div>
      </section>

      <!-- Export -->
      <section v-if="geojson" class="section">
        <h2 class="section-title">Exporter</h2>
        <div class="export-buttons">
          <button class="export-btn" @click="doExportDepartments">
            <svg class="export-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
            Zonage départements
          </button>
          <button class="export-btn" @click="doExportSchools">
            <svg class="export-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
            Liste des écoles
          </button>
        </div>
      </section>

      <!-- Threshold -->
      <section class="section">
        <h2 class="section-title">Écoles max par bénévole</h2>
        <div class="slider-row">
          <input
            v-model.number="threshold"
            type="range"
            min="1"
            max="20"
            step="1"
            class="slider"
          />
          <span class="slider-value">{{ threshold }}</span>
        </div>
      </section>

      <!-- Legend -->
      <section class="section">
        <h2 class="section-title">Légende</h2>
        <div class="legend-item"><span class="swatch swatch-covered" /> Département couvert</div>
        <div class="legend-item"><span class="swatch swatch-undercovered" /> Sous-couvert</div>
        <div class="legend-item"><span class="swatch swatch-white" /> Zone blanche</div>
        <div class="legend-item"><span class="dot blue" /> École</div>
        <div class="legend-item"><span class="dot green" /> Bénévole</div>
      </section>

      <footer class="sidebar-footer">
        Propulsé par <strong>Improba</strong>
      </footer>
    </div>
  </aside>
</template>

<style scoped>
.sidebar {
  position: absolute;
  top: 0;
  left: 0;
  bottom: 0;
  width: 340px;
  background: rgba(15, 23, 42, 0.92);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border-right: 1px solid rgba(148, 163, 184, 0.08);
  z-index: 10;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: rgba(148, 163, 184, 0.15) transparent;
}

.error-text {
  margin-top: 8px;
  font-size: 12px;
  color: #f87171;
}

.file-list {
  margin-top: 8px;
}

/* ── Recommendations ── */
.reco-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.reco-card {
  background: rgba(30, 41, 59, 0.6);
  border: 1px solid rgba(148, 163, 184, 0.08);
  border-radius: 10px;
  padding: 10px 12px;
  border-left: 3px solid;
}

.reco-white {
  border-left-color: #d4d4d8;
}

.reco-under {
  border-left-color: #f59e0b;
}

.reco-header {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 3px;
}

.reco-dept {
  font-size: 13px;
  font-weight: 700;
  color: #e2e8f0;
}

.reco-name {
  font-size: 12px;
  color: #94a3b8;
}

.reco-reason {
  font-size: 12px;
  color: #cbd5e1;
  line-height: 1.4;
}

/* ── Export buttons ── */
.export-buttons {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.export-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  padding: 10px 14px;
  background: rgba(59, 130, 246, 0.08);
  color: #93c5fd;
  border: 1px solid rgba(59, 130, 246, 0.2);
  border-radius: 9px;
  font-size: 13px;
  font-weight: 600;
  font-family: inherit;
  cursor: pointer;
  transition: background 0.15s, border-color 0.15s;
}

.export-btn:hover {
  background: rgba(59, 130, 246, 0.18);
  border-color: rgba(59, 130, 246, 0.4);
}

.export-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}
</style>
