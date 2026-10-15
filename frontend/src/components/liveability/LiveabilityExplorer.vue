<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import RequirementsPanel from '@/components/liveability/RequirementsPanel.vue'
import LiveabilityMap from '@/components/liveability/LiveabilityMap.vue'
import TopRecommendedAreas from '@/components/liveability/TopRecommendedAreas.vue'
import SelectedAreaCard from '@/components/liveability/SelectedAreaCard.vue'
import LiveabilityGuide from '@/components/liveability/LiveabilityGuide.vue'
import ProjectionYear from '@/components/liveability/ProjectionYear.vue'
import CompareWorkspace from '@/components/liveability/CompareWorkspace.vue'
import AIAssistant from '@/components/liveability/AIAssistant.vue'

import {
  getLiveabilityConfig,
  getLiveabilityAreas,
  getLiveabilityPositions,
  getLiveabilityInfo,
} from '@/services/liveability'

import {
  applyHardFilters,
  applyLiveabilityScores,
  applyRecommendedRanking,
} from '@/utils/liveabilityScore'

import { useAIContext } from '@/services/composables/liveability/useAIContext'
import { useAIActions } from '@/services/composables/liveability/useAIActions'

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
const router = useRouter()

const isFuture = computed(() => props.mode === 'future')
const activeYear = ref(Number(props.year))

const aiOpen = ref(false)

const aiAssistantRef = ref(null)
const liveabilityMapRef = ref(null)
const topRecommendedAnchor = ref(null)

const mapResetKey = ref(0)
const searchInputRef = ref(null)

const findMyFitExpanded = ref(true)
const topRecommendedExpanded = ref(false)

watch(
  () => props.year,
  (value) => {
    const year = Number(value)

    if (
      Number.isFinite(year) &&
      year !== activeYear.value
    ) {
      activeYear.value = year
    }
  },
)

/* CONFIG */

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

/* AREA */

const selectedArea = ref(null)

/* COMPARE */

const compareMode = ref(false)
const compareAreaA = ref(null)
const compareAreaB = ref(null)
const activeCompareSlot = ref(null)

/*
 * Kept for AI action compatibility.
 * They no longer render the old comparison UI.
 */
const comparePanelOpen = ref(false)
const compareTrayExpanded = ref(false)

/* DATA */

const areaGeoJson = ref(null)

const rawAreaResults = ref([])
const allYearResults = ref({})
const areaResults = ref([])
const excludedAreaCodes = ref([])

/* SEARCH */

const searchQuery = ref('')
const searchOpen = ref(false)

/* GUIDE */

const guideOpen = ref(false)
const projectionYearOpen = ref(false)

const guideInfo = ref(null)
const guideInfoError = ref('')

/* LOADING */

const loadingConfig = ref(true)
const loadingAreas = ref(true)
const loadingPositions = ref(true)

const configError = ref('')
const areasError = ref('')
const positionsError = ref('')

const initialLoading = computed(
  () =>
    loadingConfig.value ||
    loadingAreas.value ||
    loadingPositions.value,
)

const blockingError = computed(
  () => configError.value || areasError.value,
)

const compareCount = computed(
  () =>
    Number(Boolean(compareAreaA.value)) +
    Number(Boolean(compareAreaB.value)),
)

/* API HELPERS */

function getApiErrorMessage(error, fallback) {
  return (
    error?.data?.error?.message ??
    error?.data?.message ??
    error?.message ??
    fallback
  )
}

function getApiData(response) {
  if (
    response &&
    typeof response === 'object' &&
    Object.prototype.hasOwnProperty.call(
      response,
      'success',
    )
  ) {
    if (response.success === false) {
      throw new Error(
        response?.error?.message ??
        'The request could not be completed.',
      )
    }

    return response.data
  }

  return response
}

function isValidNumber(value) {
  return (
    value !== null &&
    value !== undefined &&
    value !== '' &&
    Number.isFinite(Number(value))
  )
}

/* DEFAULT PREFERENCES */

function getDefaultOption(factor) {
  const options = Array.isArray(factor?.options)
    ? factor.options
    : []

  if (options.length === 0) {
    return null
  }

  const configuredDefault = options.find(
    (option) =>
      option.default_selected === true ||
      option.default === true,
  )

  if (configuredDefault) {
    return configuredDefault
  }

  if (factor.match_type === 'closest') {
    const neutralOption = options.find(
      (option) =>
        Number(option.target_position) === 50,
    )

    if (neutralOption) {
      return neutralOption
    }
  }

  return options[0]
}

function getDefaultPreference(factor) {
  const option = getDefaultOption(factor)

  if (factor.match_type === 'at_most') {
    const configuredValue =
      factor.user_input?.default ??
      factor.default_user_value ??
      option?.user_value ??
      null

    return {
      match_type: 'at_most',
      option_key: option?.key ?? null,
      target_position: null,
      user_value: isValidNumber(configuredValue)
        ? Number(configuredValue)
        : null,
    }
  }

  return {
    match_type: factor.match_type ?? 'closest',
    option_key: option?.key ?? null,
    target_position: isValidNumber(
      option?.target_position,
    )
      ? Number(option.target_position)
      : null,
    user_value: isValidNumber(option?.user_value)
      ? Number(option.user_value)
      : null,
  }
}

/* LOAD CONFIG */

async function loadLiveabilityConfig() {
  loadingConfig.value = true
  configError.value = ''

  try {
    const response = await getLiveabilityConfig()
    const data = getApiData(response) ?? {}

    supportedYears.value = Array.isArray(
      data.supported_years,
    )
      ? data.supported_years.map(Number)
      : []

    projectionYears.value = Array.isArray(
      data.projection_years,
    )
      ? data.projection_years.map(Number)
      : []

    const incomingFactors = Array.isArray(data.factors)
      ? data.factors
      : []

    factors.value = incomingFactors.map((factor) => {
      const importance =
        factor.importance ??
        factor.priority ??
        factor.weight ??
        {}

      const normalisedImportance = {
        min: Number(importance.min) || 1,
        max: Number(importance.max) || 5,
        step: Number(importance.step) || 1,
        default: Number(importance.default) || 3,
      }

      return {
        ...factor,

        default_selected:
          factor.default_selected ?? true,

        importance: normalisedImportance,
        priority: normalisedImportance,

        options: Array.isArray(factor.options)
          ? factor.options
          : [],

        user_input:
          factor.key === 'housing'
            ? {
              ...(factor.user_input ?? {}),
              default: 400,
              min: 100,
              step: 100,
            }
            : factor.user_input,
      }
    })

    priorities.value = Object.fromEntries(
      factors.value.map((factor) => [
        factor.key,
        factor.importance?.default ?? 3,
      ]),
    )

    preferences.value = Object.fromEntries(
      factors.value.map((factor) => [
        factor.key,
        getDefaultPreference(factor),
      ]),
    )

    activeFactors.value = factors.value
      .filter(
        (factor) =>
          factor.default_selected !== false,
      )
      .map((factor) => factor.key)

    filterConfig.value = Array.isArray(data.filters)
      ? data.filters
      : []

    importanceLabels.value =
      data.importance_labels ??
      data.priority_labels ?? {
        1: 'Very low',
        2: 'Low',
        3: 'Moderate',
        4: 'High',
        5: 'Very high',
      }

    resultBands.value = Array.isArray(
      data.result_bands,
    )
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

    recommendedLimit.value =
      Number(data.recommendation?.top_n) || 5

    appliedFilters.value = []

    return true
  } catch (error) {
    configError.value = getApiErrorMessage(
      error,
      'Unable to load liveability configuration.',
    )

    return false
  } finally {
    loadingConfig.value = false
  }
}

/* LOAD AREAS */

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
    areasError.value = getApiErrorMessage(
      error,
      'Unable to load Greater Melbourne area data.',
    )
  } finally {
    loadingAreas.value = false
  }
}

/* LOAD POSITIONS */

async function loadLiveabilityPositions() {
  loadingPositions.value = true
  positionsError.value = ''

  try {
    const response = await getLiveabilityPositions()
    const data = getApiData(response) ?? {}

    const yearResults = {}

    const years = Array.isArray(data.years)
      ? data.years
      : []

    for (const yearData of years) {
      const year = Number(yearData?.year)

      if (!Number.isFinite(year)) {
        continue
      }

      yearResults[year] = Array.isArray(
        yearData?.areas,
      )
        ? yearData.areas
        : []
    }

    allYearResults.value = yearResults

    applyActiveYearResults()
  } catch (error) {
    allYearResults.value = {}
    rawAreaResults.value = []
    areaResults.value = []
    excludedAreaCodes.value = []

    positionsError.value = getApiErrorMessage(
      error,
      'Unable to load liveability position data.',
    )
  } finally {
    loadingPositions.value = false
  }
}

/* LOAD INFO */

async function loadLiveabilityInfo() {
  guideInfoError.value = ''

  try {
    const response = await getLiveabilityInfo()

    guideInfo.value =
      getApiData(response) ?? null

    if (!guideInfo.value) {
      guideInfoError.value =
        'Map guide information is unavailable.'
    }
  } catch (error) {
    guideInfo.value = null

    guideInfoError.value = getApiErrorMessage(
      error,
      'Unable to load map guide information.',
    )
  }
}

/* YEAR RESULTS */

function applyActiveYearResults() {
  const year = Number(activeYear.value)
  const results = allYearResults.value[year]

  rawAreaResults.value = Array.isArray(results)
    ? results
    : []

  if (rawAreaResults.value.length === 0) {
    positionsError.value =
      `No liveability data is available for ${year}.`
  } else {
    positionsError.value = ''
  }

  recalculateLiveabilityResults()
}

/* AREA HELPERS */

function getAreaCode(area) {
  return String(
    area?.sa2_code ??
    area?.sa2Code ??
    area?.areaCode ??
    area?.properties?.sa2_code ??
    area?.properties?.asgs_code ??
    '',
  )
}

function resolveArea(area) {
  if (!area) {
    return null
  }

  const code = getAreaCode(area)

  if (!code) {
    return area
  }

  return (
    areaResults.value.find(
      (item) =>
        String(item.sa2_code) === code,
    ) ?? area
  )
}

function getAreaMetadataMap() {
  const features =
    areaGeoJson.value?.features ?? []

  return new Map(
    features.map((feature) => {
      const properties =
        feature.properties ?? {}

      const code = String(
        properties.sa2_code ??
        properties.asgs_code ??
        feature.id ??
        '',
      )

      return [
        code,
        {
          sa2_code: code,

          name:
            properties.name ??
            properties.sa2_name ??
            'Greater Melbourne area',

          region:
            properties.region ?? null,

          area_sqkm:
            properties.area_sqkm ?? null,

          km_from_cbd:
            properties.km_from_cbd ?? null,
        },
      ]
    }),
  )
}

/* SCORING */

function recalculateLiveabilityResults() {
  if (rawAreaResults.value.length === 0) {
    areaResults.value = []
    excludedAreaCodes.value = []
    return
  }

  const metadata = getAreaMetadataMap()

  const joinedAreas = rawAreaResults.value.map(
    (area) => {
      const code = String(
        area.sa2_code ??
        area.sa2Code ??
        area.areaCode ??
        '',
      )

      const areaMetadata =
        metadata.get(code) ?? {}

      return {
        ...areaMetadata,
        ...area,

        sa2_code: code,

        name:
          area.name ??
          areaMetadata.name ??
          'Greater Melbourne area',

        km_from_cbd:
          area.km_from_cbd ??
          areaMetadata.km_from_cbd ??
          null,

        region:
          area.region ??
          areaMetadata.region ??
          null,

        area_sqkm:
          area.area_sqkm ??
          areaMetadata.area_sqkm ??
          null,
      }
    },
  )

  const eligibleAreas = applyHardFilters(
    joinedAreas,
    appliedFilters.value,
  )

  const eligibleCodes = new Set(
    eligibleAreas.map((area) =>
      getAreaCode(area),
    ),
  )

  excludedAreaCodes.value = joinedAreas
    .filter(
      (area) =>
        !eligibleCodes.has(getAreaCode(area)),
    )
    .map((area) => getAreaCode(area))

  const allScoredAreas = applyLiveabilityScores(
    joinedAreas,
    preferences.value,
    priorities.value,
    activeFactors.value,
    resultBands.value,
  )

  const eligibleScoredAreas =
    allScoredAreas.filter((area) =>
      eligibleCodes.has(getAreaCode(area)),
    )

  const rankedEligibleAreas =
    applyRecommendedRanking(
      eligibleScoredAreas,
      recommendedLimit.value,
    )

  const rankingByCode = new Map(
    rankedEligibleAreas.map((area) => [
      getAreaCode(area),
      {
        rank: area.rank ?? null,
        is_recommended: Boolean(
          area.is_recommended,
        ),
      },
    ]),
  )

  areaResults.value = allScoredAreas.map(
    (area) => {
      const code = getAreaCode(area)

      const isFilteredOut =
        !eligibleCodes.has(code)

      const ranking = rankingByCode.get(code)

      return {
        ...area,

        is_filtered_out: isFilteredOut,

        rank: isFilteredOut
          ? null
          : (ranking?.rank ?? null),

        is_recommended: isFilteredOut
          ? false
          : Boolean(ranking?.is_recommended),
      }
    },
  )

  refreshSelectedArea()
  refreshCompareAreas()
}

/* FACTORS / FILTERS */

function isFactorActive(key) {
  return activeFactors.value.includes(key)
}

function toggleFactor(key) {
  if (isFactorActive(key)) {
    activeFactors.value =
      activeFactors.value.filter(
        (factor) => factor !== key,
      )

    return
  }

  activeFactors.value = [
    ...activeFactors.value,
    key,
  ]
}

function applyMustHaveFilters(filters) {
  appliedFilters.value = Array.isArray(filters)
    ? filters
    : []
}

function clearMustHaveFilters() {
  appliedFilters.value = []
}

/* COMPARE HELPERS */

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
  activeCompareSlot.value =
    getNextEmptyCompareSlot()
}

function isSameArea(areaOne, areaTwo) {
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

  if (
    compareAreaA.value &&
    isSameArea(area, compareAreaA.value)
  ) {
    return 'A'
  }

  if (
    compareAreaB.value &&
    isSameArea(area, compareAreaB.value)
  ) {
    return 'B'
  }

  return null
}

/* ENTER / EXIT COMPARE */

function enterCompareMode() {
  compareMode.value = true

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  guideOpen.value = false

  searchOpen.value = false
  searchQuery.value = ''

  if (
    !compareAreaA.value &&
    !compareAreaB.value &&
    selectedArea.value
  ) {
    compareAreaA.value = resolveArea(
      selectedArea.value,
    )

    selectedArea.value = null
  }

  updateActiveCompareSlot()
}

function exitCompareMode() {
  compareMode.value = false

  activeCompareSlot.value = null

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  searchQuery.value = ''
  searchOpen.value = false
}

function toggleCompareMode() {
  if (compareMode.value) {
    exitCompareMode()
    return
  }

  enterCompareMode()
}

/* COMPARE SLOT MANAGEMENT */

function setCompareArea(slot, area) {
  if (
    !['A', 'B'].includes(slot) ||
    !area
  ) {
    return false
  }

  const resolvedArea = resolveArea(area)

  if (!resolvedArea) {
    return false
  }

  if (
    slot === 'A' &&
    compareAreaB.value &&
    isSameArea(
      resolvedArea,
      compareAreaB.value,
    )
  ) {
    return false
  }

  if (
    slot === 'B' &&
    compareAreaA.value &&
    isSameArea(
      resolvedArea,
      compareAreaA.value,
    )
  ) {
    return false
  }

  compareMode.value = true

  if (slot === 'A') {
    compareAreaA.value = resolvedArea
  } else {
    compareAreaB.value = resolvedArea
  }

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  selectedArea.value = null

  searchQuery.value = ''
  searchOpen.value = false
  guideOpen.value = false

  updateActiveCompareSlot()

  return true
}

function selectCompareSlot(slot) {
  if (!['A', 'B'].includes(slot)) {
    return
  }

  compareMode.value = true
  activeCompareSlot.value = slot

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  selectedArea.value = null

  searchQuery.value = ''
  searchOpen.value = false
  guideOpen.value = false
}

function removeCompareArea(slot) {
  if (!['A', 'B'].includes(slot)) {
    return
  }

  if (slot === 'A') {
    compareAreaA.value = null
  } else {
    compareAreaB.value = null
  }

  compareMode.value = true
  activeCompareSlot.value = slot

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  searchQuery.value = ''
  searchOpen.value = false
}

function swapCompareAreas() {
  const areaA = compareAreaA.value

  compareAreaA.value = compareAreaB.value
  compareAreaB.value = areaA

  updateActiveCompareSlot()
}

function clearCompareAreas() {
  compareAreaA.value = null
  compareAreaB.value = null

  activeCompareSlot.value = 'A'

  compareMode.value = true

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  selectedArea.value = null

  searchQuery.value = ''
  searchOpen.value = false

  guideOpen.value = false

  /*
   * Recreate the map so it returns to the
   * initial Melbourne camera / bounds.
   */
  mapResetKey.value += 1
}

function handleCompareWorkspaceSelect({
  slot,
  area,
}) {
  setCompareArea(slot, area)
}

function startCompare(area) {
  const resolvedArea = resolveArea(area)

  if (!resolvedArea) {
    enterCompareMode()
    return
  }

  const existingSlot =
    getCompareSlot(resolvedArea)

  if (existingSlot) {
    enterCompareMode()
    return
  }

  compareMode.value = true

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  guideOpen.value = false
  selectedArea.value = null

  const emptySlot = getNextEmptyCompareSlot()

  if (!emptySlot) {
    activeCompareSlot.value = null
    return
  }

  setCompareArea(
    emptySlot,
    resolvedArea,
  )
}

/*
 * Full reset used by AI / global reset.
 */

function closeCompare() {
  compareMode.value = false

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  compareAreaA.value = null
  compareAreaB.value = null

  activeCompareSlot.value = null

  selectedArea.value = null

  searchQuery.value = ''
  searchOpen.value = false
}

/* SEARCH */

const searchResults = computed(() => {
  const query = searchQuery.value
    .trim()
    .toLowerCase()

  if (!query) {
    return []
  }

  const features =
    areaGeoJson.value?.features ?? []

  return features
    .filter((feature) => {
      const name = String(
        feature.properties?.name ??
        feature.properties?.sa2_name ??
        '',
      ).toLowerCase()

      return name.includes(query)
    })
    .slice(0, 6)
})

const showSearchNoResults = computed(
  () =>
    searchOpen.value &&
    searchQuery.value.trim().length > 0 &&
    searchResults.value.length === 0,
)

function resolveSearchFeature(feature) {
  const properties =
    feature?.properties ?? {}

  const code = String(
    properties.sa2_code ??
    properties.asgs_code ??
    feature?.id ??
    '',
  )

  if (!code) {
    return null
  }

  const calculatedArea =
    areaResults.value.find(
      (area) =>
        String(area.sa2_code) === code,
    )

  return (
    calculatedArea ?? {
      sa2_code: code,

      name:
        properties.name ??
        properties.sa2_name ??
        'Selected area',

      km_from_cbd:
        properties.km_from_cbd ?? null,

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

  return Boolean(getCompareSlot(area))
}

function getSearchCompareLabel(feature) {
  const area = resolveSearchFeature(feature)

  const name =
    area?.name ?? 'this area'

  const existingSlot =
    getCompareSlot(area)

  if (existingSlot) {
    return `${name} is already Area ${existingSlot}`
  }

  return `Compare ${name} with another area`
}

function selectSearchFeature(feature) {
  const resolvedArea =
    resolveSearchFeature(feature)

  if (!resolvedArea) {
    return
  }

  selectedArea.value = resolvedArea

  searchQuery.value =
    selectedArea.value.name

  searchOpen.value = false
  guideOpen.value = false
}

function compareSearchFeature(feature) {
  const resolvedArea =
    resolveSearchFeature(feature)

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

  selectSearchFeature(
    searchResults.value[0],
  )
}

function handleSearchFocus() {
  searchOpen.value = true
}

function handleSearchButton() {
  const query = searchQuery.value.trim()

  if (!query) {
    searchInputRef.value?.focus()
    searchOpen.value = true
    return
  }

  if (searchResults.value.length > 0) {
    selectSearchFeature(
      searchResults.value[0],
    )

    return
  }

  searchInputRef.value?.focus()
  searchOpen.value = true
}

/* MAP AREA SELECTION */

function handleAreaSelected(area) {
  searchOpen.value = false

  if (!area) {
    if (!compareMode.value) {
      selectedArea.value = null
    }

    return
  }

  const resolvedArea = resolveArea(area)

  if (compareMode.value) {
    if (activeCompareSlot.value) {
      setCompareArea(
        activeCompareSlot.value,
        resolvedArea,
      )
    }

    return
  }

  selectedArea.value = resolvedArea

  guideOpen.value = false
}

function refreshSelectedArea() {
  if (!selectedArea.value) {
    return
  }

  const selectedCode = getAreaCode(
    selectedArea.value,
  )

  if (!selectedCode) {
    return
  }

  const updated = areaResults.value.find(
    (area) =>
      String(area.sa2_code) === selectedCode,
  )

  if (updated) {
    selectedArea.value = updated
  }
}

/* REFRESH COMPARE */

function refreshCompareAreas() {
  if (compareAreaA.value) {
    const codeA = getAreaCode(
      compareAreaA.value,
    )

    const updatedA = areaResults.value.find(
      (area) =>
        String(area.sa2_code) === codeA,
    )

    if (updatedA) {
      compareAreaA.value = updatedA
    }
  }

  if (compareAreaB.value) {
    const codeB = getAreaCode(
      compareAreaB.value,
    )

    const updatedB = areaResults.value.find(
      (area) =>
        String(area.sa2_code) === codeB,
    )

    if (updatedB) {
      compareAreaB.value = updatedB
    }
  }
}

/* RETRY */

async function retryInitialLoad() {
  const configLoaded =
    await loadLiveabilityConfig()

  if (!configLoaded) {
    return
  }

  await Promise.all([
    loadLiveabilityAreas(),
    loadLiveabilityPositions(),
    loadLiveabilityInfo(),
  ])
}

/* RESET */

function resetViewToDefaults() {
  priorities.value = Object.fromEntries(
    factors.value.map((factor) => [
      factor.key,
      factor.importance?.default ?? 3,
    ]),
  )

  preferences.value = Object.fromEntries(
    factors.value.map((factor) => [
      factor.key,
      getDefaultPreference(factor),
    ]),
  )

  activeFactors.value = factors.value
    .filter(
      (factor) =>
        factor.default_selected !== false,
    )
    .map((factor) => factor.key)

  appliedFilters.value = []

  selectedArea.value = null

  compareMode.value = false

  compareAreaA.value = null
  compareAreaB.value = null

  activeCompareSlot.value = null

  comparePanelOpen.value = false
  compareTrayExpanded.value = false

  searchQuery.value = ''
  searchOpen.value = false

  guideOpen.value = false

  findMyFitExpanded.value = true
  projectionYearOpen.value = false
  topRecommendedExpanded.value = false

  recalculateLiveabilityResults()

  mapResetKey.value += 1
}

/* AI CONTEXT */

const { aiContext } = useAIContext({
  activeYear,

  selectedArea,

  compareAreaA,
  compareAreaB,

  activeFactors,

  preferences,
  priorities,

  appliedFilters,

  areaResults,

  recommendedLimit,
})

/* AI ACTIONS */

const {
  handleAIActions,
  restoreAIAfterLoad,
  clearAIActionSessionState,
} = useAIActions({
  mode: computed(() => props.mode),

  router,

  activeYear,

  supportedYears,
  projectionYears,

  factors,
  activeFactors,

  preferences,
  priorities,
  appliedFilters,

  areaResults,

  selectedArea,

  compareMode,
  compareAreaA,
  compareAreaB,
  activeCompareSlot,

  comparePanelOpen,
  compareTrayExpanded,

  searchQuery,
  searchOpen,

  guideOpen,
  projectionYearOpen,

  findMyFitExpanded,
  topRecommendedExpanded,

  aiAssistantRef,
  liveabilityMapRef,
  topRecommendedAnchor,

  getAreaCode,

  getDefaultPreference,

  recalculateLiveabilityResults,
  applyActiveYearResults,

  closeCompare,

  resetViewToDefaults,
})

/* WATCHERS */

watch(
  preferences,
  () => {
    recalculateLiveabilityResults()
  },
  {
    deep: true,
  },
)

watch(
  priorities,
  () => {
    recalculateLiveabilityResults()
  },
  {
    deep: true,
  },
)

watch(
  activeFactors,
  () => {
    recalculateLiveabilityResults()
  },
  {
    deep: true,
  },
)

watch(
  appliedFilters,
  () => {
    recalculateLiveabilityResults()
  },
  {
    deep: true,
  },
)

watch(
  activeYear,
  (newYear, oldYear) => {
    if (
      Number(newYear) === Number(oldYear)
    ) {
      return
    }

    emit(
      'update:year',
      Number(newYear),
    )

    applyActiveYearResults()
  },
)

/* INITIAL LOAD */

onMounted(async () => {
  const configLoaded =
    await loadLiveabilityConfig()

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

  await restoreAIAfterLoad()
})
</script>

<template>
  <main class="liveability-explorer" :class="{
    'liveability-explorer--ai-open': aiOpen,
    'liveability-explorer--compare-mode':
      compareMode,
  }">
    <!-- MAP -->
    <LiveabilityMap :key="mapResetKey" ref="liveabilityMapRef" class="exploration-map" :year="activeYear"
      :areas="areaGeoJson" :scores="areaResults" :result-bands="resultBands" :excluded-area-codes="excludedAreaCodes"
      :selected-area="compareMode ? null : selectedArea
        " :compare-area-a="compareMode ? compareAreaA : null
        " :compare-area-b="compareMode ? compareAreaB : null
        " @area-selected="handleAreaSelected" />

    <!-- LOADING -->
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

    <!-- ERROR -->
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

    <!-- MAIN OVERLAY -->
    <div v-if="!initialLoading && !blockingError" class="exploration-overlay">
      <aside class="overlay-left">
        <!-- NORMAL EXPLORER -->
        <template v-if="!compareMode">
          <!-- SEARCH -->
          <div class="overlay-search">
            <div class="search-box">
              <input ref="searchInputRef" v-model="searchQuery" type="search"
                placeholder="Search a Greater Melbourne area" aria-label="Search a Greater Melbourne area"
                autocomplete="off" @focus="handleSearchFocus" @input="searchOpen = true"
                @keydown.enter.prevent="handleSearchEnter" @keydown.esc="searchOpen = false" />

              <div class="search-box-actions">
                <button type="button" class="search-box-action search-box-action--search" aria-label="Search"
                  title="Search" @click="handleSearchButton">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <circle cx="11" cy="11" r="6.5" />
                    <path d="m16 16 4.5 4.5" />
                  </svg>
                </button>

                <button type="button" class="search-box-action search-box-action--compare" aria-label="Compare areas"
                  data-tooltip="Compare" @click="toggleCompareMode">
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="M5 8h12" />
                    <path d="m14 5 3 3-3 3" />
                    <path d="M19 16H7" />
                    <path d="m10 13-3 3 3 3" />
                  </svg>

                  <span v-if="compareCount > 0" class="compare-count">
                    {{ compareCount }}/2
                  </span>
                </button>
              </div>
            </div>

            <!-- RESULTS -->
            <div v-if="
              searchOpen &&
              searchResults.length > 0
            " class="search-results">
              <div v-for="feature in searchResults" :key="feature.properties?.sa2_code ??
                feature.id
                " class="search-result-row">
                <button type="button" class="search-result-main" @click="selectSearchFeature(feature)">
                  <strong>
                    {{
                      feature.properties?.name ??
                      feature.properties?.sa2_name ??
                      'Greater Melbourne area'
                    }}
                  </strong>

                  <span>
                    Greater Melbourne
                  </span>
                </button>

                <button type="button" class="search-result-compare" :class="{
                  'search-result-compare--assigned':
                    getSearchFeatureCompareSlot(
                      feature,
                    ),
                }" :disabled="searchFeatureCompareDisabled(
                    feature,
                  )
                    " :aria-label="getSearchCompareLabel(feature)
                    " :title="getSearchCompareLabel(feature)
                    " @click.stop="
                    compareSearchFeature(feature)
                    ">
                  <span v-if="
                    getSearchFeatureCompareSlot(
                      feature,
                    )
                  " class="search-compare-slot" :class="`search-compare-slot--${getSearchFeatureCompareSlot(
                      feature,
                    ).toLowerCase()}`">
                    {{
                      getSearchFeatureCompareSlot(
                        feature,
                      )
                    }}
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

          <!-- LEFT CONTENT -->
          <div class="left-scroll-content">
            <RequirementsPanel v-model:expanded="findMyFitExpanded" :factors="factors" :preferences="preferences"
              :priorities="priorities" :active-factors="activeFactors" :filter-config="filterConfig"
              :applied-filters="appliedFilters" :importance-labels="importanceLabels" :result-bands="resultBands"
              @update:preferences="
                preferences = $event
                " @update:priorities="
                priorities = $event
                " @apply-filters="applyMustHaveFilters" @clear-filters="clearMustHaveFilters" />

            <!-- PROJECTION -->
            <section v-if="isFuture" class="projection-year-card" :class="{
              'projection-year-card--open':
                projectionYearOpen,
            }">
              <button type="button" class="projection-year-header" :aria-expanded="projectionYearOpen" @click="
                projectionYearOpen =
                !projectionYearOpen
                ">
                <span class="projection-summary-title">
                  <span class="projection-clock" aria-hidden="true">
                    ◷
                  </span>

                  Projection year · {{ activeYear }}
                </span>

                <span class="projection-chevron" aria-hidden="true">
                  {{
                    projectionYearOpen
                      ? '⌃'
                      : '⌄'
                  }}
                </span>
              </button>

              <div v-if="projectionYearOpen" class="projection-year-body">
                <ProjectionYear v-model="activeYear" :years="projectionYears" />

                <div class="projection-live-note">
                  <strong>
                    Drag across the available years.
                  </strong>

                  <span>
                    Map colours, personalised results,
                    rankings and your Top 5 update
                    immediately.
                  </span>
                </div>

                <div class="projection-warning">
                  Future-year results are projections
                  based on available data and assumptions.
                  They should not be interpreted as
                  guaranteed outcomes.
                </div>
              </div>
            </section>

            <!-- TOP 5 -->
            <div ref="topRecommendedAnchor">
              <TopRecommendedAreas v-model:expanded="topRecommendedExpanded" :areas="areaResults" :year="activeYear"
                :selected-area="selectedArea" :compare-area-a="compareAreaA" :compare-area-b="compareAreaB"
                :compare-mode="compareMode" :active-compare-slot="activeCompareSlot" @area-selected="handleAreaSelected"
                @compare-area="startCompare" />
            </div>
          </div>
        </template>

        <!-- COMPARE -->
        <CompareWorkspace v-else class="compare-workspace-host" :area-a="compareAreaA" :area-b="compareAreaB"
          :active-slot="activeCompareSlot" :areas="areaResults" :factors="factors" :result-bands="resultBands"
          :year="activeYear" @close="exitCompareMode" @clear="clearCompareAreas"
          @select-area="handleCompareWorkspaceSelect" @remove-area="removeCompareArea" @active-slot="selectCompareSlot"
          @swap="swapCompareAreas" />
      </aside>

      <!-- FACTORS -->
      <div class="overlay-factors">
        <button v-for="factor in factors" :key="factor.key" type="button" class="factor-toggle" :class="{
          'factor-toggle--active':
            isFactorActive(factor.key),
        }" :aria-pressed="isFactorActive(factor.key)
            " @click="toggleFactor(factor.key)">
          <span>
            {{ factor.label }}
          </span>

          <span class="factor-checkbox" aria-hidden="true">
            {{
              isFactorActive(factor.key)
                ? '✓'
                : ''
            }}
          </span>
        </button>
      </div>

      <!-- GUIDE -->
      <div v-if="!guideOpen" class="overlay-guide">
        <button type="button" class="guide-trigger" aria-label="Open Liveability map guide" title="Map Guide"
          @click="guideOpen = true">
          i
        </button>
      </div>

      <div v-if="guideOpen" class="overlay-guide-panel">
        <LiveabilityGuide :info="guideInfo" :result-bands="resultBands" :is-projection="isFuture"
          :error="guideInfoError" @close="guideOpen = false" />
      </div>

      <!-- SELECTED AREA -->
      <div v-if="selectedArea && !compareMode" class="overlay-selected-area">
        <SelectedAreaCard :area="selectedArea" :factors="factors" :result-bands="resultBands" :year="activeYear"
          @close="selectedArea = null" @compare="startCompare" />
      </div>

      <!-- YEAR -->
      <div class="overlay-year">
        {{ activeYear }}

        <span>
          {{
            isFuture
              ? '· PROJECTION'
              : '· CURRENT'
          }}
        </span>
      </div>
    </div>

    <!-- AI -->
    <div v-if="!initialLoading && !blockingError" class="ai-assistant-container" :class="{
      'ai-assistant-container--open': aiOpen,
    }">
      <AIAssistant ref="aiAssistantRef" :year="activeYear" :factor-count="activeFactors.length" :context="aiContext"
        @open-change="aiOpen = $event" @ui-actions="handleAIActions" @new-chat="clearAIActionSessionState" />
    </div>

    <!-- SCORE ERROR -->
    <div v-if="
      !initialLoading &&
      !blockingError &&
      positionsError
    " class="score-warning">
      <span>
        {{ positionsError }}
      </span>

      <button type="button" @click="loadLiveabilityPositions">
        Retry
      </button>
    </div>
  </main>
</template>

<style scoped src="../../styles/LiveabilityExplorer.css"></style>
