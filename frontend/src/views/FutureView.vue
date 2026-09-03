<script setup>
import { onMounted, ref, watch } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import RequirementsPanel from '@/components/liveability/RequirementsPanel.vue'
import LiveabilityScore from '@/components/liveability/LiveabilityScore.vue'
import LiveabilityMap from '@/components/liveability/LiveabilityMap.vue'
import ProjectionYear from '@/components/future/ProjectionYear.vue'
import ProjectionSummary from '@/components/future/ProjectionSummary.vue'
import BasePanel from '@/components/BasePanel.vue'

import { getLiveabilityConfig, calculateLiveability, getLiveabilityAreas } from '@/services/liveability'
import { applyLiveabilityScores } from '@/utils/liveabilityScore'

const selectedYear = ref(2027)

const population = ref(3)
const housing = ref(3)
const climate = ref(3)

const selectedArea = ref(null)
const score = ref(0)

const areaResults = ref([])
const rawAreaResults = ref([])

const allYearResults = ref([])

const supportedYears = ref([])
const areaGeoJson = ref(null)

function handleAreaSelected(area) {
  selectedArea.value = area
  score.value = area?.score ?? 0
}

async function loadLiveabilityConfig() {
  try {
    const response = await getLiveabilityConfig()
    const config = response.data

    supportedYears.value = config.supported_years.filter(
        (year) => year > config.current_year,
      )

    if (supportedYears.value.length > 0) {
      selectedYear.value = supportedYears.value[0]
    }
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

async function loadLiveabilityResults() {
  try {
    const response = await calculateLiveability({
        year: selectedYear.value,
        population: population.value,
        housing: housing.value,
        climate: climate.value,
      })

    const data = response.data
    if (Array.isArray(data.years)) {
      allYearResults.value =
        data.years

      selectYearResults()

      return
    }
    allYearResults.value = []
    rawAreaResults.value = data.areas ?? []

    recalculateLiveabilityScores()
  } catch (error) {
    console.error('Failed to calculate liveability:', error)
  }
}

function selectYearResults() {
  const yearData = allYearResults.value.find((item) =>
        Number(item.year) ===
        Number(selectedYear.value),
    )

  rawAreaResults.value = yearData?.areas ?? []
  recalculateLiveabilityScores()
}

function hasCompleteFactorScores(area) {
  const factors = area?.factor_scores

  return (
    factors?.population !== null &&
    factors?.population !== undefined &&
    factors?.housing !== null &&
    factors?.housing !== undefined &&
    factors?.climate !== null &&
    factors?.climate !== undefined
  )
}

function recalculateLiveabilityScores() {
  const weights = {
    population: population.value,
    housing: housing.value,
    climate: climate.value,
  }

  areaResults.value = applyLiveabilityScores(rawAreaResults.value, weights)
  if (!selectedArea.value) {
    return
  }

  const selectedCode = String(
    selectedArea.value.areaCode ??
    selectedArea.value.sa2Code ??
    selectedArea.value.asgsCode ??
    '',
  )

  const updatedArea = areaResults.value.find((area) =>
        String(
          area.sa2_code ??
          area.asgs_code ??
          '',
        ) === selectedCode,
    )

  if (!updatedArea || !hasCompleteFactorScores(updatedArea)) {
    selectedArea.value = null
    score.value = 0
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
        updatedArea.factor_scores.population,

      housingScore:
        updatedArea.factor_scores.housing,

      climateScore:
        updatedArea.factor_scores.climate,
    },
  }

  score.value = updatedScore
}

async function loadLiveabilityAreas() {
  try {
    const response = await getLiveabilityAreas()
    areaGeoJson.value = response.data
  } catch (error) {
    console.error('Failed to load liveability areas:', error)
  }
}

watch(
  selectedYear,
  () => {
    if (allYearResults.value.length > 0) {
      selectYearResults()
    }
  },
)

watch(
  [population, housing, climate],
  () => {
    recalculateLiveabilityScores()
  },
)

onMounted(() => {
  loadLiveabilityConfig()
  loadLiveabilityAreas()
})

</script>

<template>
  <div class="future-page">
    <AppNavbar project-name="Melbourne Liveability" data-label="OPEN DATA" />

    <main class="future-layout">
      <div class="future-snapshot">
        <BasePanel>
          <p>FUTURE SCENARIO</p>

          <h1>Melbourne Over The Years</h1>

          <span>
            Explore how Melbourne’s liveability conditions are projected to
            change over time.
          </span>
        </BasePanel>
      </div>

      <div class="future-projection">
        <BasePanel>
          <ProjectionYear v-model="selectedYear" :years="supportedYears" />
          <ProjectionSummary population="—" housing="—" climate="—" />
        </BasePanel>
      </div>

      <section class="future-map">
        <LiveabilityMap :year="selectedYear" :areas="areaGeoJson" :scores="areaResults" :selected-area="selectedArea"
          @area-selected="handleAreaSelected" />
      </section>

      <div class="future-requirements">
        <BasePanel>
          <RequirementsPanel v-model:population="population" v-model:housing="housing" v-model:climate="climate" />
        </BasePanel>
      </div>
      <div class="future-score">
        <LiveabilityScore :score="score" :area-name="selectedArea?.name || ''" :year="selectedYear"
          :population-score="selectedArea?.properties?.populationScore ?? 0"
          :housing-score="selectedArea?.properties?.housingScore ?? 0"
          :climate-score="selectedArea?.properties?.climateScore ?? 0" />
      </div>
    </main>
  </div>
</template>

<style scoped>
.future-page {
  min-height: 100vh;
}

.future-layout {
  display: grid;

  grid-template-columns: minmax(290px, 360px) minmax(0, 1fr);

  grid-template-areas:
    "snapshot map"
    "projection map"
    "requirements map"
    "score map";

  align-items: start;

  column-gap: clamp(28px, 4vw, 60px);
  row-gap: 42px;

  width: min(calc(100% - 64px), var(--container-width));
  margin: 0 auto;

  padding: 42px 0 60px;
}

.future-snapshot {
  grid-area: snapshot;
}

.future-snapshot p {
  margin: 0 0 7px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.future-snapshot h1 {
  margin: 0 0 14px;

  font-family: var(--font-display);
  font-size: 34px;
  line-height: 1.1;
}

.future-snapshot span {
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

.future-projection {
  grid-area: projection;
}

.future-requirements {
  grid-area: requirements;
}

.future-score {
  grid-area: score;
}

.future-map {
  grid-area: map;
  min-width: 0;
  align-self: stretch;
}

@media (max-width: 900px) {
  .future-layout {
    grid-template-columns: 1fr;

    grid-template-areas:
      "snapshot"
      "projection"
      "map"
      "requirements"
      "score";

    row-gap: 42px;
  }
}

@media (max-width: 700px) {
  .future-layout {
    width: min(calc(100% - 40px), var(--container-width));
    padding-top: 30px;
  }
}
</style>
