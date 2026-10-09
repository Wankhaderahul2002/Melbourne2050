<script setup>
import { computed, onMounted, ref, watch, } from 'vue'

import RequirementsPanel from '@/components/liveability/RequirementsPanel.vue'
import LiveabilityMap from '@/components/liveability/LiveabilityMap.vue'
import TopRecommendedAreas from '@/components/liveability/TopRecommendedAreas.vue'
import SelectedAreaCard from '@/components/liveability/SelectedAreaCard.vue'
import LiveabilityGuide from '@/components/liveability/LiveabilityGuide.vue'
import ProjectionYear from '@/components/liveability/ProjectionYear.vue'
import CompareTray from '@/components/liveability/CompareTray.vue'
import ComparePanel from '@/components/liveability/ComparePanel.vue'

import { getLiveabilityConfig, getLiveabilityAreas, getLiveabilityPositions, getLiveabilityInfo, } from '@/services/liveability'
import { applyHardFilters, applyLiveabilityScores, applyRecommendedRanking, } from '@/utils/liveabilityScore'

const props = defineProps({
  mode: {
    type: String,
    required: true,
    validator: (value) => ['today', 'future'].includes(value),
  },

  year: {
    type: Number,
    required: true,
  },
})

const emit = defineEmits(['update:year'])


const isFuture = computed(() => props.mode === 'future')

const activeYear = ref(Number(props.year))

watch(
  () => props.year,
  (value) => {
    const year = Number(value)
    if (Number.isFinite(year) && year !== activeYear.value) {
      activeYear.value = year
    }
  },
)

const factors = ref([])
const activeFactors = ref([])
const preferences = ref({})
const priorities = ref({})
const filterConfig = ref([])
const appliedFilters = ref([])
const importanceLabels = ref({})
const resultBands = ref([])
const recommendedLimit = ref(5)

const supportedYears = ref([])
const projectionYears = ref([])

const selectedArea = ref(null)

const compareMode = ref(false)
const compareAreaA = ref(null)
const compareAreaB = ref(null)
const activeCompareSlot = ref(null)
const comparePanelOpen = ref(false)
const compareTrayExpanded = ref(false)

const areaGeoJson = ref(null)

const rawAreaResults = ref([])
const allYearResults = ref({})

const areaResults = ref([])
const excludedAreaCodes = ref([])

const searchQuery = ref('')
const searchOpen = ref(false)

const guideOpen = ref(false)
const projectionYearOpen = ref(false)

const guideInfo = ref(null)
const guideInfoError = ref('')

const loadingConfig = ref(true)
const loadingAreas = ref(true)
const loadingPositions = ref(true)

const configError = ref('')
const areasError = ref('')
const positionsError = ref('')

const initialLoading = computed(() =>
  loadingConfig.value || loadingAreas.value || loadingPositions.value,
)

const blockingError = computed(() =>
  configError.value || areasError.value,
)

function getApiErrorMessage(error, fallback) {
  return (
    error?.data?.error?.message
    ?? error?.data?.message
    ?? error?.message
    ?? fallback
  )
}

function getApiData(response,) {
  if (response && typeof response === 'object' && Object.prototype.hasOwnProperty.call(response, 'success')) {
    if (response.success === false) {
      throw new Error(
        response?.error?.message
        ?? 'The request could not be completed.',
      )
    }

    return response.data
  }

  return response
}

function isValidNumber(value,) {
  return (
    value !== null
    && value !== undefined
    && value !== ''
    && Number.isFinite(Number(value))
  )
}

function getDefaultOption(factor,) {
  const options = Array.isArray(factor?.options) ? factor.options : []

  if (options.length === 0) {
    return null
  }

  const configuredDefault = options.find(
    (option) => option.default_selected === true || option.default === true,
  )

  if (configuredDefault) {
    return configuredDefault
  }

  if (factor.match_type === 'closest') {
    const neutralOption = options.find(
      (option) => Number(option.target_position) === 50,
    )

    if (neutralOption) {
      return neutralOption
    }
  }

  return options[0]
}

function getDefaultPreference(factor,) {
  const option = getDefaultOption(factor,)

  if (factor.match_type === 'at_most') {
    const configuredValue = factor.user_input?.default
      ?? factor.default_user_value
      ?? option?.user_value
      ?? null

    return {
      match_type: 'at_most',
      option_key: option?.key ?? null,
      target_position: null,
      user_value: isValidNumber(configuredValue) ? Number(configuredValue) : null,
    }
  }

  return {
    match_type: factor.match_type ?? 'closest',
    option_key: option?.key ?? null,
    target_position: isValidNumber(option?.target_position) ? Number(option.target_position) : null,
    user_value: isValidNumber(option?.user_value) ? Number(option.user_value) : null,
  }
}

async function loadLiveabilityConfig() {
  loadingConfig.value = true
  configError.value = ''

  try {
    const response = await getLiveabilityConfig()

    const data = getApiData(response) ?? {}

    supportedYears.value = Array.isArray(data.supported_years) ? data.supported_years.map(Number) : []

    projectionYears.value = Array.isArray(data.projection_years) ? data.projection_years.map(Number) : []

    const incomingFactors = Array.isArray(data.factors) ? data.factors : []

    factors.value =
      incomingFactors.map((factor) => {
        const importance = factor.importance ?? factor.priority ?? factor.weight ?? {}

        const normalisedImportance = {
          min: Number(importance.min) || 1,
          max: Number(importance.max) || 5,
          step: Number(importance.step) || 1,
          default: Number(importance.default) || 3,
        }

        return {
          ...factor,

          default_selected: factor.default_selected ?? true,

          importance: normalisedImportance,
          priority: normalisedImportance,

          options: Array.isArray(factor.options) ? factor.options : [],

          user_input: factor.key === 'housing' ? {
            ...(factor.user_input ?? {}),
            default: 400,
            min: 100,
            step: 100,
          }
            : factor.user_input,
        }
      },
      )

    priorities.value =
      Object.fromEntries(
        factors.value.map(
          (factor) => [
            factor.key,
            factor.importance?.default ?? 3,
          ],
        ),
      )

    preferences.value =
      Object.fromEntries(
        factors.value.map(
          (factor) => [
            factor.key,
            getDefaultPreference(factor,),
          ],
        ),
      )

    activeFactors.value =
      factors.value
        .filter((factor) =>
          factor.default_selected !== false,
        )
        .map((factor) =>
          factor.key,
        )

    filterConfig.value = Array.isArray(data.filters) ? data.filters : []

    importanceLabels.value = data.importance_labels
      ?? data.priority_labels
      ?? {
      1: 'Very low',
      2: 'Low',
      3: 'Moderate',
      4: 'High',
      5: 'Very high',
    }

    resultBands.value =
      Array.isArray(data.result_bands)
        ? data.result_bands
        : Array.isArray(data.scoring?.categories)
          ? data.scoring.categories
          : [
            {
              key: 'low',
              label: 'Low',
              min: 0,
              max: 45,
            },
            {
              key: 'medium',
              label: 'Medium',
              min: 46,
              max: 75,
            },
            {
              key: 'high',
              label: 'High',
              min: 76,
              max: 100,
            },
          ]

    recommendedLimit.value = Number(data.recommendation?.top_n) || 5
    appliedFilters.value = []

    return true
  } catch (error) {
    configError.value =
      getApiErrorMessage(error, 'Unable to load liveability configuration.')

    return false
  } finally {
    loadingConfig.value = false
  }
}

async function loadLiveabilityAreas() {
  loadingAreas.value = true
  areasError.value = ''

  try {
    const response = await getLiveabilityAreas()

    const data = getApiData(response)

    if (!data || !Array.isArray(data.features)) {
      throw new Error('Invalid area data.')
    }

    areaGeoJson.value = data

    recalculateLiveabilityResults()
  } catch (error) {
    areasError.value = getApiErrorMessage(error, 'Unable to load Greater Melbourne area data.')
  } finally {
    loadingAreas.value = false
  }
}

async function loadLiveabilityPositions() {
  loadingPositions.value = true
  positionsError.value = ''

  try {
    const response = await getLiveabilityPositions()

    const data = getApiData(response) ?? {}

    const yearResults = {}

    const years = Array.isArray(data.years) ? data.years : []

    for (const yearData of years) {
      const year = Number(yearData?.year)

      if (!Number.isFinite(year)) {
        continue
      }

      yearResults[year] = Array.isArray(yearData?.areas) ? yearData.areas : []
    }

    allYearResults.value = yearResults

    applyActiveYearResults()
  } catch (error) {
    allYearResults.value = {}
    rawAreaResults.value = []
    areaResults.value = []
    excludedAreaCodes.value = []

    positionsError.value = getApiErrorMessage(error, 'Unable to load liveability position data.')
  } finally {
    loadingPositions.value = false
  }
}

async function loadLiveabilityInfo() {
  guideInfoError.value = ''

  try {
    const response = await getLiveabilityInfo()

    guideInfo.value = getApiData(response) ?? null

    if (!guideInfo.value) {
      guideInfoError.value = 'Map guide information is unavailable.'
    }
  } catch (error) {
    guideInfo.value = null

    guideInfoError.value = getApiErrorMessage(error, 'Unable to load map guide information.')
  }
}

function applyActiveYearResults() {
  const year = Number(activeYear.value)

  const results = allYearResults.value[year]

  rawAreaResults.value = Array.isArray(results) ? results : []

  if (rawAreaResults.value.length === 0) {
    positionsError.value = `No liveability data is available for ${year}.`
  } else {
    positionsError.value = ''
  }
  recalculateLiveabilityResults()
}

function getAreaCode(area) {
  return String(
    area?.sa2_code
    ?? area?.sa2Code
    ?? area?.areaCode
    ?? area?.properties?.sa2_code
    ?? area?.properties?.asgs_code
    ?? '')
}


function resolveArea(area) {
  if (!area) {
    return null
  }

  const code = getAreaCode(area)

  if (!code) {
    return area
  }

  return (areaResults.value.find((item) =>
    String(item.sa2_code) === code,) ?? area)
}


function getAreaMetadataMap() {
  const features = areaGeoJson.value?.features ?? []

  return new Map(
    features.map((feature) => {
      const properties = feature.properties ?? {}

      const code = String(properties.sa2_code ?? properties.asgs_code ?? feature.id ?? '')

      return [
        code,

        {
          sa2_code: code,
          name: properties.name ?? properties.sa2_name ?? 'Greater Melbourne area',
          region: properties.region ?? null,
          area_sqkm: properties.area_sqkm ?? null,
          km_from_cbd: properties.km_from_cbd ?? null,
        },
      ]
    },
    ),
  )
}

function recalculateLiveabilityResults() {
  if (rawAreaResults.value.length === 0) {
    areaResults.value = []
    excludedAreaCodes.value = []
    return
  }

  const metadata = getAreaMetadataMap()

  const joinedAreas =
    rawAreaResults.value.map((area) => {
      const code = String(area.sa2_code ?? area.sa2Code ?? area.areaCode ?? '')
      const areaMetadata = metadata.get(code) ?? {}

      return {
        ...areaMetadata,
        ...area,

        sa2_code: code,

        name: area.name ?? areaMetadata.name ?? 'Greater Melbourne area',

        km_from_cbd: area.km_from_cbd ?? areaMetadata.km_from_cbd ?? null,

        region: area.region ?? areaMetadata.region ?? null,

        area_sqkm: area.area_sqkm ?? areaMetadata.area_sqkm ?? null,
      }
    },
    )

  const eligibleAreas = applyHardFilters(joinedAreas, appliedFilters.value)

  const eligibleCodes = new Set(eligibleAreas.map((area) => getAreaCode(area)))

  excludedAreaCodes.value = joinedAreas
    .filter((area) => !eligibleCodes.has(getAreaCode(area)))
    .map((area) => getAreaCode(area))

  const allScoredAreas = applyLiveabilityScores(joinedAreas, preferences.value, priorities.value, activeFactors.value, resultBands.value)

  const eligibleScoredAreas = allScoredAreas
    .filter((area) => eligibleCodes.has(getAreaCode(area)))

  const rankedEligibleAreas = applyRecommendedRanking(eligibleScoredAreas, recommendedLimit.value)

  const rankingByCode = new Map(rankedEligibleAreas.map(
    (area) => [
      getAreaCode(area),
      {
        rank: area.rank ?? null,
        is_recommended: Boolean(area.is_recommended),
      },
    ],
  ),
  )

  areaResults.value = allScoredAreas.map(
    (area) => {
      const code = getAreaCode(area)
      const isFilteredOut = !eligibleCodes.has(code)
      const ranking = rankingByCode.get(code)

      return {
        ...area,
        is_filtered_out: isFilteredOut,
        rank: isFilteredOut ? null : (ranking?.rank ?? null),
        is_recommended: isFilteredOut ? false : Boolean(ranking?.is_recommended),
      }
    },
  )

  refreshSelectedArea()
  refreshCompareAreas()
}

function isFactorActive(key) {
  return activeFactors.value.includes(key)
}

function toggleFactor(key) {
  if (isFactorActive(key)) {
    activeFactors.value = activeFactors.value.filter((factor) => factor !== key)
    return
  }

  activeFactors.value = [
    ...activeFactors.value,
    key,
  ]
}

function applyMustHaveFilters(filters,) {
  appliedFilters.value =
    Array.isArray(filters)
      ? filters
      : []
}

function clearMustHaveFilters() {
  appliedFilters.value = []
}

/* =========================================================
   COMPARE HELPERS
========================================================= */

function getNextEmptyCompareSlot() {
  if (!compareAreaA.value) {
    return 'A'
  }

  if (!compareAreaB.value) {
    return 'B'
  }

  return null
}


function updateActiveCompareSlot() {
  activeCompareSlot.value = getNextEmptyCompareSlot()
}


function isSameArea(areaOne, areaTwo,) {
  const codeOne = getAreaCode(areaOne)
  const codeTwo = getAreaCode(areaTwo)

  if (!codeOne || !codeTwo) {
    return false
  }

  return codeOne === codeTwo
}


function getCompareSlot(area) {
  if (!area) {
    return null
  }

  if (compareAreaA.value && isSameArea(area, compareAreaA.value,)) {
    return 'A'
  }

  if (compareAreaB.value && isSameArea(area, compareAreaB.value,)) {
    return 'B'
  }

  return null
}


function compareIsFull() {
  return Boolean(compareAreaA.value && compareAreaB.value,)
}


/* =========================================================
   COMPARE SLOT MANAGEMENT
========================================================= */

function setCompareArea(slot, area) {
  if (!['A', 'B'].includes(slot) || !area) {
    return false
  }

  const resolvedArea = resolveArea(area)

  if (!resolvedArea) {
    return false
  }

  if (slot === 'A' && compareAreaB.value && isSameArea(resolvedArea, compareAreaB.value,)) {
    return false
  }

  if (slot === 'B' && compareAreaA.value && isSameArea(resolvedArea, compareAreaA.value,)) {
    return false
  }

  compareMode.value = true

  if (slot === 'A') {
    compareAreaA.value = resolvedArea
  } else {
    compareAreaB.value = resolvedArea
  }

  comparePanelOpen.value = false
  compareTrayExpanded.value = true

  updateActiveCompareSlot()

  if (activeCompareSlot.value) {
    searchQuery.value = ''
  } else {
    searchQuery.value = resolvedArea?.name ?? ''
  }

  searchOpen.value = false
  guideOpen.value = false
  selectedArea.value = null

  return true
}


function selectCompareSlot(slot) {
  if (!['A', 'B'].includes(slot)) {
    return
  }

  if (!compareMode.value) {
    compareMode.value = true
  }

  activeCompareSlot.value = slot
  comparePanelOpen.value = false
  compareTrayExpanded.value = true
  selectedArea.value = null
  searchQuery.value = ''
  searchOpen.value = false
  guideOpen.value = false
}


function removeCompareArea(slot) {
  if (!['A', 'B'].includes(slot)) {
    return
  }

  let removedArea

  if (slot === 'A') {
    removedArea = compareAreaA.value
    compareAreaA.value = null
  } else {
    removedArea = compareAreaB.value
    compareAreaB.value = null
  }

  compareMode.value = true
  comparePanelOpen.value = false
  compareTrayExpanded.value = true
  activeCompareSlot.value = slot

  if (selectedArea.value && removedArea && isSameArea(selectedArea.value, removedArea,)) {
    selectedArea.value = null
  }

  searchQuery.value = ''
  searchOpen.value = false
  guideOpen.value = false
}


function startCompare(area) {
  if (!area) {
    return
  }

  const resolvedArea = resolveArea(area)

  if (!resolvedArea) {
    return
  }

  const existingSlot = getCompareSlot(resolvedArea,)

  if (existingSlot) {
    compareTrayExpanded.value = true
    return
  }

  if (!compareMode.value) {
    compareMode.value = true
    compareAreaA.value = resolvedArea
    compareAreaB.value = null
    activeCompareSlot.value = 'B'
    comparePanelOpen.value = false
    compareTrayExpanded.value = true
    selectedArea.value = null
    searchQuery.value = ''
    searchOpen.value = false
    guideOpen.value = false

    return
  }

  if (activeCompareSlot.value) {
    setCompareArea(activeCompareSlot.value, resolvedArea)
    return
  }

  const emptySlot = getNextEmptyCompareSlot()

  if (emptySlot) {
    setCompareArea(emptySlot, resolvedArea)
  }
}


function openComparePanel() {
  if (!compareAreaA.value || !compareAreaB.value) {
    return
  }

  comparePanelOpen.value = true
  compareTrayExpanded.value = false
  activeCompareSlot.value = null
  selectedArea.value = null
  searchOpen.value = false
  guideOpen.value = false
}


function closeCompare() {
  compareMode.value = false
  comparePanelOpen.value = false
  compareAreaA.value = null
  compareAreaB.value = null
  activeCompareSlot.value = null
  compareTrayExpanded.value = false
  selectedArea.value = null
  searchQuery.value = ''
  searchOpen.value = false
}

const searchResults = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()

  if (!query) {
    return []
  }

  const features = areaGeoJson.value?.features ?? []

  return features
    .filter(
      (feature) => {
        const name = String(feature.properties?.name ?? feature.properties?.sa2_name ?? '').toLowerCase()
        return name.includes(query)
      },
    ).slice(0, 6)
})

const showSearchNoResults =
  computed(() =>
    searchOpen.value && searchQuery.value.trim().length > 0 && searchResults.value.length === 0,
  )


const searchPlaceholder = computed(() => {
  if (compareMode.value && activeCompareSlot.value) {
    return `Search for Area ${activeCompareSlot.value}`
  }
  return 'Search a Greater Melbourne area'
})

function resolveSearchFeature(feature) {
  const properties = feature?.properties ?? {}

  const code = String(properties.sa2_code ?? properties.asgs_code ?? feature?.id ?? '')

  if (!code) {
    return null
  }

  const calculatedArea = areaResults.value.find(
    (area) => String(area.sa2_code) === code,
  )

  return (calculatedArea ?? {
    sa2_code: code,
    name: properties.name ?? properties.sa2_name ?? 'Selected area',
    km_from_cbd: properties.km_from_cbd ?? null,
    properties,
  }
  )
}

function getSearchFeatureCompareSlot(feature) {
  const area = resolveSearchFeature(feature)

  return getCompareSlot(area)
}


function searchFeatureCompareDisabled(feature) {
  const area = resolveSearchFeature(feature)

  if (!area) {
    return true
  }

  if (getCompareSlot(area)) {
    return true
  }

  if (!compareMode.value) {
    return false
  }

  if (activeCompareSlot.value || getNextEmptyCompareSlot()) {
    return false
  }

  return compareIsFull()
}


function getSearchCompareLabel(feature) {
  const area = resolveSearchFeature(feature)

  const name = area?.name ?? 'this area'

  const existingSlot = getCompareSlot(area)

  if (existingSlot) {
    return (`${name} is already Area ${existingSlot}`)
  }

  if (compareMode.value && compareIsFull()) {
    return (`Remove Area A or Area B before adding ${name}`)
  }

  if (compareMode.value && activeCompareSlot.value) {
    return (`Add ${name} as Area ${activeCompareSlot.value}`)
  }

  return (`Compare ${name} with another area`)
}


function selectSearchFeature(feature) {
  const resolvedArea = resolveSearchFeature(feature,)

  if (!resolvedArea) {
    return
  }

  if (compareMode.value && activeCompareSlot.value) {
    setCompareArea(activeCompareSlot.value, resolvedArea)
    return
  }

  selectedArea.value = resolvedArea

  searchQuery.value = selectedArea.value.name

  searchOpen.value = false
  guideOpen.value = false
}


function compareSearchFeature(feature) {
  const resolvedArea = resolveSearchFeature(feature)

  if (!resolvedArea) {
    return
  }

  startCompare(resolvedArea)
  searchOpen.value = false
}

function handleSearchEnter() {
  if (searchResults.value.length === 0) {
    return
  }

  selectSearchFeature(searchResults.value[0])
}

function handleSearchFocus() {
  searchOpen.value = true
}

function handleAreaSelected(area) {
  searchOpen.value = false

  if (!area) {
    if (!compareMode.value) {
      selectedArea.value = null
    }
    return
  }

  const resolvedArea = resolveArea(area)

  if (compareMode.value && activeCompareSlot.value) {
    setCompareArea(activeCompareSlot.value, resolvedArea)
    return
  }

  selectedArea.value = resolvedArea

  guideOpen.value = false
}

function refreshSelectedArea() {
  if (!selectedArea.value) {
    return
  }

  const selectedCode = getAreaCode(selectedArea.value)

  if (!selectedCode) {
    return
  }

  const updated =
    areaResults.value.find((area) => String(area.sa2_code) === selectedCode)

  if (updated) {
    selectedArea.value = updated
  }
}

/* =========================================================
   REFRESH COMPARE AREAS
========================================================= */

function refreshCompareAreas() {
  if (compareAreaA.value) {
    const codeA = getAreaCode(compareAreaA.value)

    const updatedA = areaResults.value.find((area) => String(area.sa2_code) === codeA)

    if (updatedA) {
      compareAreaA.value = updatedA
    }
  }

  if (compareAreaB.value) {
    const codeB = getAreaCode(compareAreaB.value)

    const updatedB = areaResults.value.find((area) => String(area.sa2_code) === codeB)

    if (updatedB) {
      compareAreaB.value = updatedB
    }
  }
}

async function retryInitialLoad() {
  const configLoaded = await loadLiveabilityConfig()

  if (!configLoaded) {
    return
  }

  await Promise.all([
    loadLiveabilityAreas(),
    loadLiveabilityPositions(),
    loadLiveabilityInfo(),
  ])
}

watch(
  preferences,
  () => { recalculateLiveabilityResults() },
  { deep: true },
)

watch(
  priorities,

  () => { recalculateLiveabilityResults() },
  { deep: true },
)

watch(
  activeFactors,

  () => { recalculateLiveabilityResults() },

  { deep: true },
)

watch(
  appliedFilters,
  () => { recalculateLiveabilityResults() },
  { deep: true },
)

watch(
  activeYear,

  (newYear, oldYear) => {
    if (Number(newYear) === Number(oldYear)) {
      return
    }

    emit('update:year', Number(newYear))
    applyActiveYearResults()
  },
)

onMounted(async () => {
  const configLoaded = await loadLiveabilityConfig()

  if (!configLoaded) {
    loadingAreas.value = false
    loadingPositions.value = false
    return
  }

  await Promise.all([
    loadLiveabilityAreas(),
    loadLiveabilityPositions(),
    loadLiveabilityInfo(),
  ])
})
</script>

<template>
  <main class="liveability-explorer">
    <!-- MAP -->

    <LiveabilityMap class="exploration-map" :year="activeYear" :areas="areaGeoJson" :scores="areaResults"
      :result-bands="resultBands" :excluded-area-codes="excludedAreaCodes" :selected-area="selectedArea"
      :compare-area-a="compareAreaA" :compare-area-b="compareAreaB" @area-selected="handleAreaSelected" />

    <!-- INITIAL LOADING -->

    <div v-if="initialLoading" class="page-state-overlay">
      <div class="state-card">
        <strong>
          Loading Melbourne Liveability...
        </strong>

        <span>
          Preparing area data and liveability information.
        </span>
      </div>
    </div>

    <!-- BLOCKING ERROR -->

    <div v-else-if="blockingError" class="page-state-overlay">
      <div class="state-card">
        <strong>
          Unable to load the Liveability Explorer
        </strong>

        <span>
          {{ blockingError }}
        </span>

        <button type="button" @click="retryInitialLoad">
          Try again
        </button>
      </div>
    </div>

    <div v-if="!initialLoading && !blockingError" class="exploration-overlay">

      <aside class="overlay-left">
        <!-- SEARCH -->

        <div class="overlay-search">
          <div class="search-box">
            <span class="search-icon" aria-hidden="true">
              ⌕
            </span>

            <input v-model="searchQuery" type="search" :placeholder="searchPlaceholder" :aria-label="searchPlaceholder"
              autocomplete="off" @focus="handleSearchFocus" @input="searchOpen = true"
              @keydown.enter.prevent="handleSearchEnter" @keydown.esc="searchOpen = false">
          </div>

          <div v-if="searchOpen && searchResults.length > 0" class="search-results">
            <div v-for="feature in searchResults" :key="feature.properties?.sa2_code ?? feature.id"
              class="search-result-row">
              <button type="button" class="search-result-main" @click="selectSearchFeature(feature)">
                <strong>
                  {{ feature.properties?.name ?? feature.properties?.sa2_name ?? 'Greater Melbourne area' }}
                </strong>

                <span>
                  Greater Melbourne
                </span>
              </button>

              <button type="button" class="search-result-compare"
                :class="{ 'search-result-compare--assigned': getSearchFeatureCompareSlot(feature) }"
                :disabled="searchFeatureCompareDisabled(feature)" :aria-label="getSearchCompareLabel(feature)"
                :title="getSearchCompareLabel(feature)" @click.stop="compareSearchFeature(feature)">
                <span v-if="getSearchFeatureCompareSlot(feature)" class="search-compare-slot"
                  :class="`search-compare-slot--${getSearchFeatureCompareSlot(feature).toLowerCase()}`">
                  {{ getSearchFeatureCompareSlot(feature) }}
                </span>

                <span v-else class="search-compare-icon" aria-hidden="true">
                  ⇄
                </span>
              </button>
            </div>
          </div>

          <div v-else-if="showSearchNoResults" class="search-results search-no-results">
            No matching Greater Melbourne area found.
          </div>
        </div>

        <div class="left-scroll-content">
          <RequirementsPanel :factors="factors" :preferences="preferences" :priorities="priorities"
            :active-factors="activeFactors" :filter-config="filterConfig" :applied-filters="appliedFilters"
            :importance-labels="importanceLabels" :result-bands="resultBands" @update:preferences="preferences = $event"
            @update:priorities="priorities = $event" @apply-filters="applyMustHaveFilters"
            @clear-filters="clearMustHaveFilters" />

          <section v-if="isFuture" class="projection-year-card"
            :class="{ 'projection-year-card--open': projectionYearOpen }">
            <button type="button" class="projection-year-header" :aria-expanded="projectionYearOpen"
              @click=" projectionYearOpen = !projectionYearOpen">
              <span class="projection-summary-title">
                <span class="projection-clock" aria-hidden="true">
                  ◷
                </span>
                Projection year · {{ activeYear }}
              </span>

              <span class="projection-chevron" aria-hidden="true">
                {{ projectionYearOpen ? '⌃' : '⌄' }}
              </span>
            </button>

            <div v-if="projectionYearOpen" class="projection-year-body">
              <ProjectionYear v-model="activeYear" :years="projectionYears" />

              <div class="projection-live-note">
                <strong>
                  Drag across the available years.
                </strong>

                <span>
                  Map colours, personalised results, rankings and your Top 5 update immediately.
                </span>
              </div>

              <div class="projection-warning">
                Future-year results are projections based on available data and assumptions.
                They should not be interpreted as guaranteed outcomes.
              </div>
            </div>
          </section>

          <TopRecommendedAreas :areas="areaResults" :year="activeYear" :selected-area="selectedArea"
            :compare-area-a="compareAreaA" :compare-area-b="compareAreaB" :compare-mode="compareMode"
            :active-compare-slot="activeCompareSlot" @area-selected="handleAreaSelected" @compare-area="startCompare" />

          <CompareTray v-model:expanded="compareTrayExpanded" :area-a="compareAreaA" :area-b="compareAreaB"
            :active-slot="activeCompareSlot" :compare-mode="compareMode" @close="closeCompare"
            @compare="openComparePanel" @remove-a="removeCompareArea('A')" @remove-b="removeCompareArea('B')"
            @select-slot="selectCompareSlot" />
        </div>
      </aside>

      <div class="overlay-factors">
        <button v-for="factor in factors" :key="factor.key" type="button" class="factor-toggle"
          :class="{ 'factor-toggle--active': isFactorActive(factor.key), }" :aria-pressed="isFactorActive(factor.key)"
          @click="toggleFactor(factor.key)">
          <span>
            {{ factor.label }}
          </span>

          <span class="factor-checkbox" aria-hidden="true">
            {{ isFactorActive(factor.key) ? '✓' : '' }}
          </span>
        </button>
      </div>

      <div v-if="!guideOpen" class="overlay-guide">
        <button type="button" class="guide-trigger" aria-label="Open Liveability map guide" title="Map Guide"
          @click=" guideOpen = true">
          i
        </button>
      </div>

      <div v-if="guideOpen" class="overlay-guide-panel">
        <LiveabilityGuide :info="guideInfo" :result-bands="resultBands" :is-projection="isFuture"
          :error="guideInfoError" @close="guideOpen = false" />
      </div>

      <div v-if="selectedArea && !compareMode" class="overlay-selected-area">
        <SelectedAreaCard :area="selectedArea" :factors="factors" :result-bands="resultBands" :year="activeYear"
          @close="selectedArea = null" @compare="startCompare" />
      </div>

      <!-- COMPARE PANEL -->
      <div v-if="comparePanelOpen && compareAreaA && compareAreaB" class="overlay-compare-panel">
        <ComparePanel :area-a="compareAreaA" :area-b="compareAreaB" :factors="factors" :result-bands="resultBands"
          :year="activeYear" @close="closeCompare" @change-area="removeCompareArea" />
      </div>


      <div class="overlay-year">
        {{ activeYear }}

        <span>
          {{ isFuture ? '· PROJECTION' : '· CURRENT' }}
        </span>
      </div>
    </div>

    <!-- SCORE ERROR -->

    <div v-if="!initialLoading && !blockingError && positionsError" class="score-warning">
      <span>
        {{ positionsError }}
      </span>

      <button type="button" @click="loadLiveabilityPositions">
        Retry
      </button>
    </div>
  </main>
</template>

<style scoped>
.liveability-explorer {
  position: relative;
  flex: 1;
  min-height: 0;
  width: 100%;
  overflow: hidden;
  background: var(--color-bg);
}

.exploration-map {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
}

/* OVERLAY ROOT */

.exploration-overlay {
  position: absolute;
  inset: 0;
  z-index: 10;
  pointer-events: none;
}

/* LEFT COLUMN */

.overlay-left {
  position: absolute;
  top: 20px;
  left: 20px;
  bottom: 20px;
  width: 394px;
  max-width: calc(100vw - 40px);
  display: flex;
  flex-direction: column;
  gap: 12px;
  pointer-events: none;
  z-index: 40;
}

/* SEARCH */

.overlay-search {
  position: relative;
  width: 100%;
  flex-shrink: 0;
  pointer-events: auto;
  z-index: 50;
}

.search-box {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 0 14px;
  border: 1px solid rgba(26, 100, 89, 0.18);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 7px 24px rgba(28, 67, 61, 0.12);
  backdrop-filter: blur(10px);
}

.search-icon {
  flex-shrink: 0;
  color: var(--color-primary);
  font-size: 20px;
}

.search-box input {
  width: 100%;
  padding: 13px 0;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  font-size: 12px;
  outline: none;
}

.search-box input::placeholder {
  color: var(--color-text-secondary);
}

.search-results {
  position: absolute;
  top: calc(100% + 6px);
  left: 0;
  right: 0;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.15);
  border-radius: 11px;
  background: #ffffff;
  box-shadow: 0 10px 26px rgba(28, 67, 61, 0.14);
}

.search-result-row {
  width: 100%;
  display: grid;
  grid-template-columns: minmax(0, 1fr) 44px;
  align-items: stretch;
  border-bottom: 1px solid var(--color-border);
}

.search-result-row:last-child {
  border-bottom: 0;
}

.search-result-row:hover {
  background: #f4f9f7;
}

.search-result-main {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 10px 13px;
  border: 0;
  background: transparent;
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.search-result-main:hover,
.search-result-main:focus-visible {
  background: #f4f9f7;
  outline: none;
}

.search-result-main strong {
  overflow: hidden;
  color: var(--color-text);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.search-result-main span {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.search-result-compare {
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-left: 1px solid var(--color-border);
  background: transparent;
  color: var(--color-primary);
  font-family: inherit;
  cursor: pointer;
}

.search-result-compare:hover:not(:disabled),
.search-result-compare:focus-visible:not(:disabled) {
  background: #eaf5f2;
  outline: none;
}

.search-result-compare:disabled {
  cursor: default;
  opacity: 1;
}

.search-compare-icon {
  font-size: 16px;
  font-weight: 750;
  line-height: 1;
}

.search-compare-slot {
  width: 25px;
  height: 25px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #ffffff;
  font-size: 9px;
  font-weight: 800;
}

.search-compare-slot--a {
  background: #1a6459;
}

.search-compare-slot--b {
  background: #55778c;
}

.search-no-results {
  padding: 12px;
  color: var(--color-text-secondary);
  font-size: 9px;
}

/* LEFT SCROLL */

.left-scroll-content {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  overflow-y: auto;
  overflow-x: hidden;
  padding-right: 5px;
  padding-bottom: 4px;
  pointer-events: none;
  scrollbar-width: thin;
  scrollbar-color: rgba(26, 100, 89, 0.32) transparent;
  overscroll-behavior: contain;
}

.left-scroll-content>* {
  width: 100%;
  flex-shrink: 0;
  pointer-events: auto;
}

/* FUTURE YEAR CARD */

.projection-year-card {
  width: 100%;
  flex-shrink: 0;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.18);
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 6px 20px rgba(28, 67, 61, 0.10);
}

.projection-year-card--open {
  border-color: rgba(26, 100, 89, 0.5);
}

.projection-year-header {
  width: 100%;
  min-height: 44px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0 15px;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  font-size: 12px;
  font-weight: 700;
  text-align: left;
  cursor: pointer;
}

.projection-year-card--open .projection-year-header {
  background: #edf7f4;
}

.projection-summary-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.projection-clock {
  color: var(--color-primary);
  font-size: 14px;
}

.projection-chevron {
  color: var(--color-primary);
  font-size: 12px;
  font-weight: 800;
}

.projection-year-body {
  padding: 16px;
  border-top: 1px solid var(--color-border);
  background: rgba(255, 255, 255, 0.99);
}

.projection-live-note {
  display: flex;
  flex-direction: column;
  gap: 3px;
  margin-top: 13px;
  padding: 10px;
  border-radius: 8px;
  background: #edf6f3;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.45;
}

.projection-live-note strong {
  color: var(--color-text);
  font-size: 8px;
}

.projection-warning {
  margin-top: 9px;
  padding: 10px;
  border-radius: 8px;
  background: #faf5e9;
  color: #766342;
  font-size: 8px;
  line-height: 1.45;
}

/* FACTOR TOGGLES */

.overlay-factors {
  position: absolute;
  top: 20px;
  left: 430px;
  right: 80px;
  display: grid;
  grid-template-columns: repeat(7, minmax(95px, 1fr));
  overflow-x: auto;
  padding-bottom: 3px;
  gap: 7px;
  pointer-events: auto;
  z-index: 30;
}

.factor-toggle {
  min-width: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 9px 10px;
  border: 1px solid rgba(26, 100, 89, 0.15);
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.94);
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: 9px;
  font-weight: 650;
  box-shadow: 0 5px 18px rgba(28, 67, 61, 0.09);
  backdrop-filter: blur(8px);
  cursor: pointer;
}

.factor-toggle:hover {
  background: #f5faf8;
}

.factor-toggle--active {
  border-color: rgba(26, 100, 89, 0.3);
  background: rgba(240, 249, 246, 0.97);
  color: var(--color-primary);
}

.factor-checkbox {
  width: 17px;
  height: 17px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 1px solid rgba(26, 100, 89, 0.32);
  border-radius: 4px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
}

.factor-toggle--active .factor-checkbox {
  background: var(--color-primary);
  color: #ffffff;
}

/* GUIDE */

.overlay-guide {
  position: absolute;
  top: 20px;
  right: 20px;
  pointer-events: auto;
  z-index: 50;
}

.guide-trigger {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  padding: 0;
  border: 1px solid rgba(26, 100, 89, 0.18);
  border-radius: 10px;
  background: rgba(255, 255, 255, 0.98);
  color: var(--color-primary);
  font-family: Georgia, serif;
  font-size: 17px;
  font-weight: 700;
  box-shadow: 0 5px 18px rgba(28, 67, 61, 0.12);
  cursor: pointer;
}

.guide-trigger:hover,
.guide-trigger:focus-visible {
  border-color: rgba(26, 100, 89, 0.35);
  background: #edf7f4;
  outline: none;
}

.overlay-guide-panel {
  position: absolute;
  inset: 0;
  pointer-events: auto;
  z-index: 100;
}

/* SELECTED AREA */

.overlay-selected-area {
  position: absolute;
  right: 78px;
  bottom: 20px;
  pointer-events: auto;
  z-index: 30;
}

/* COMPARE PANEL */

.overlay-compare-panel {
  position: absolute;
  top: 76px;
  right: 20px;
  bottom: 20px;
  pointer-events: auto;
  z-index: 55;
}

/* YEAR */

.overlay-year {
  position: absolute;
  left: 50%;
  bottom: 16px;
  transform: translateX(-50%);
  padding: 7px 11px;
  border: 1px solid rgba(26, 100, 89, 0.15);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.95);
  color: var(--color-text);
  font-size: 9px;
  font-weight: 750;
  box-shadow: 0 4px 16px rgba(28, 67, 61, 0.1);
  pointer-events: auto;
  z-index: 20;
}

.overlay-year span {
  color: var(--color-primary);
  font-size: 7px;
}

/* PAGE STATES */

.page-state-overlay {
  position: absolute;
  inset: 0;
  display: grid;
  place-items: center;
  padding: 20px;
  z-index: 110;
  background: rgba(238, 243, 240, 0.72);
  backdrop-filter: blur(3px);
}

.state-card {
  width: min(390px, calc(100vw - 40px));
  display: flex;
  align-items: center;
  flex-direction: column;
  gap: 9px;
  padding: 22px;
  border: 1px solid var(--color-border);
  border-radius: 14px;
  background: #ffffff;
  text-align: center;
  box-shadow: 0 12px 30px rgba(28, 67, 61, 0.14);
}

.state-card strong {
  color: var(--color-text);
  font-size: 14px;
}

.state-card span {
  color: var(--color-text-secondary);
  font-size: 10px;
  line-height: 1.5;
}

.state-card button {
  margin-top: 5px;
  padding: 8px 13px;
  border: 0;
  border-radius: 7px;
  background: var(--color-primary);
  color: #ffffff;
  font-family: inherit;
  font-size: 9px;
  font-weight: 700;
  cursor: pointer;
}

/* SCORE WARNING */

.score-warning {
  position: absolute;
  top: 78px;
  left: 50%;
  transform: translateX(-50%);
  width: min(460px, calc(100% - 40px));
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 9px 12px;
  border: 1px solid rgba(183, 121, 31, 0.22);
  border-radius: 9px;
  background: rgba(255, 248, 231, 0.97);
  color: #8b621f;
  font-size: 9px;
  box-shadow: 0 5px 18px rgba(28, 67, 61, 0.09);
  z-index: 70;
}

.score-warning button {
  flex-shrink: 0;
  padding: 5px 9px;
  border: 1px solid rgba(183, 121, 31, 0.25);
  border-radius: 6px;
  background: #ffffff;
  color: #8b621f;
  font-family: inherit;
  font-size: 8px;
  font-weight: 700;
  cursor: pointer;
}

/* MOBILE */

@media (max-width: 800px) {
  .overlay-left {
    top: 12px;
    left: 12px;
    bottom: 12px;
    width: calc(100% - 74px);
    max-width: none;
  }

  .overlay-factors {
    top: 76px;
    left: 12px;
    right: 12px;
    grid-template-columns: repeat(7, 128px);
    overflow-x: auto;
    padding-bottom: 3px;
  }

  .left-scroll-content {
    margin-top: 62px;
  }

  .overlay-guide {
    top: 12px;
    right: 12px;
  }

  .overlay-selected-area {
    right: 62px;
    bottom: 56px;
  }

  .overlay-compare-panel {
    top: 72px;
    right: 12px;
    bottom: 12px;
    left: 12px;
    display: flex;
    justify-content: flex-end;
  }

  .overlay-year {
    bottom: 12px;
  }

  .score-warning {
    top: 138px;
    width: min(420px, calc(100% - 28px));
  }
}
</style>
