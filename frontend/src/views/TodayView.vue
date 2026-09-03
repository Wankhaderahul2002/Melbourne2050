<script setup>
import { onMounted, ref, watch } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import RequirementsPanel from '@/components/liveability/RequirementsPanel.vue'
import LiveabilityScore from '@/components/liveability/LiveabilityScore.vue'
import LiveabilityMap from '@/components/liveability/LiveabilityMap.vue'
import BasePanel from '@/components/BasePanel.vue'
import { getLiveabilityConfig, calculateLiveability, getLiveabilityAreas } from '@/services/liveability'
import { applyLiveabilityScores } from '@/utils/liveabilityScore'

const population = ref(3)
const housing = ref(3)
const climate = ref(3)

const selectedArea = ref(null)

const score = ref(0)
const currentYear = ref(2026)
const areaResults = ref([])
const rawAreaResults = ref([])
const areaGeoJson = ref(null)

function handleAreaSelected(area) {
  selectedArea.value = area
  score.value = area?.score ?? 0
}

async function loadLiveabilityConfig() {
  try {
    const response = await getLiveabilityConfig()
    const config = response.data

    currentYear.value = config.current_year

    const factorDefaults = Object.fromEntries(
      config.factors.map((factor) => [
        factor.key,
        factor.weight.default,
      ]),
    )

    population.value = factorDefaults.population
    housing.value = factorDefaults.housing
    climate.value = factorDefaults.climate

    await loadLiveabilityResults()
  } catch (error) {
    console.error('Failed to load liveability config:', error)
  }
}

async function loadLiveabilityAreas() {
  try {
    const response = await getLiveabilityAreas()
    areaGeoJson.value = response.data
  } catch (error) {
    console.error('Failed to load liveability areas:', error)
  }
}

async function loadLiveabilityResults() {
  try {
    const response = await calculateLiveability({
      year: currentYear.value,
      population: population.value,
      housing: housing.value,
      climate: climate.value,
    })

    const data = response.data

    if (Array.isArray(data.years)) {
      const currentYearData = data.years.find(
        (item) => item.year === currentYear.value,
      )

      rawAreaResults.value = currentYearData?.areas ?? []
    } else {
      // Temporary support for current backend response
      rawAreaResults.value = data.areas ?? []
    }

    recalculateLiveabilityScores()
  } catch (error) {
    console.error('Failed to calculate liveability:', error)
  }
}

function recalculateLiveabilityScores() {
  const weights = {
    population: population.value,
    housing: housing.value,
    climate: climate.value,
  }
  areaResults.value = applyLiveabilityScores(
    rawAreaResults.value,
    weights,
  )
  if (!selectedArea.value) {
    return
  }

  const selectedCode = String(
    selectedArea.value.areaCode ??
    selectedArea.value.sa2Code ??
    selectedArea.value.asgsCode ??
    '',
  )

  const updatedArea = areaResults.value.find(
    (area) =>
      String(
        area.sa2_code ??
        area.asgs_code ??
        '',
      ) === selectedCode,
  )

  if (!updatedArea) {
    return
  }

  const updatedScore = Number(updatedArea.liveability_score ?? 0)

  selectedArea.value = {
    ...selectedArea.value,

    score: updatedScore,

    properties: {
      ...selectedArea.value.properties,

      score: updatedScore,

      populationScore:
        updatedArea.factor_scores?.population ?? null,

      housingScore:
        updatedArea.factor_scores?.housing ?? null,

      climateScore:
        updatedArea.factor_scores?.climate ?? null,
    },
  }

  score.value = updatedScore
}

onMounted(() => {
  loadLiveabilityConfig()
  loadLiveabilityAreas()
})

watch(
  [population, housing, climate],
  () => {
    recalculateLiveabilityScores()
  },
)
</script>

<template>
  <div class="today-page">
    <AppNavbar project-name="Melbourne Liveability" data-label="OPEN DATA" />

    <main class="today-layout">
      <div class="snapshot">
        <BasePanel>
          <div class="snapshot-top">
            <div>
              <p>CURRENT SNAPSHOT</p>
              <h1>Melbourne Today</h1>
            </div>

            <span class="snapshot-year">{{ currentYear }}</span>
          </div>

          <span class="snapshot-description">
            Adjust what matters to you and explore Greater Melbourne.
          </span>
        </BasePanel>
      </div>

      <div class="today-requirements">
        <BasePanel>
          <RequirementsPanel v-model:population="population" v-model:housing="housing" v-model:climate="climate" />
        </BasePanel>
      </div>

      <section class="today-map">
        <LiveabilityMap :year="currentYear" :areas="areaGeoJson" :scores="areaResults" :selected-area="selectedArea"
          @area-selected="handleAreaSelected" />
      </section>

      <div class="today-score">
        <LiveabilityScore :score="score" :area-name="selectedArea?.name || ''" :year="currentYear"
          :population-score="selectedArea?.properties?.populationScore ?? 0"
          :housing-score="selectedArea?.properties?.housingScore ?? 0"
          :climate-score="selectedArea?.properties?.climateScore ?? 0" />
      </div>
    </main>
  </div>
</template>

<style scoped>
.today-page {
  min-height: 100vh;
}

.today-layout {
  display: grid;

  grid-template-columns: minmax(290px, 360px) minmax(0, 1fr);

  grid-template-areas:
    "snapshot map"
    "requirements map"
    "score map";

  align-items: start;

  column-gap: clamp(28px, 4vw, 60px);
  row-gap: 42px;

  width: min(calc(100% - 64px), var(--container-width));
  margin: 0 auto;

  padding: 42px 0 60px;
}

.snapshot {
  grid-area: snapshot;
}

.today-requirements {
  grid-area: requirements;
}

.today-map {
  grid-area: map;
  min-width: 0;
  align-self: stretch;
}

.today-score {
  grid-area: score;
}

.snapshot-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.snapshot p {
  margin: 0 0 7px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.snapshot h1 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 34px;
  line-height: 1.1;
}

.snapshot-year {
  padding: 8px 11px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);

  color: var(--color-primary);
  font-size: 11px;
  font-weight: 700;
}

.snapshot-description {
  display: block;
  margin-top: 18px;

  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

@media (max-width: 900px) {
  .today-layout {
    grid-template-columns: 1fr;

    grid-template-areas:
      "snapshot"
      "map"
      "requirements"
      "score";

    row-gap: 42px;
  }
}

@media (max-width: 700px) {
  .today-layout {
    width: min(calc(100% - 40px), var(--container-width));
    padding-top: 30px;
  }
}
</style>
