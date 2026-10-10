<script setup>
import { computed, ref, watch } from 'vue'

const props = defineProps({
  factors: {
    type: Array,
    required: true,
  },

  preferences: {
    type: Object,
    default: () => ({}),
  },

  priorities: {
    type: Object,
    required: true,
  },

  activeFactors: {
    type: Array,
    required: true,
  },

  filterConfig: {
    type: Array,
    default: () => [],
  },

  appliedFilters: {
    type: Array,
    default: () => [],
  },

  importanceLabels: {
    type: Object,
    default: () => ({
      1: 'Very low',
      2: 'Low',
      3: 'Moderate',
      4: 'High',
      5: 'Very high',
    }),
  },

  resultBands: {
    type: Array,
    default: () => [],
  },

  housingRange: {
    type: Object,
    default: () => ({
      min: 500,
      max: 2000,
      step: 50,
    }),
  },

  healthcareRange: {
    type: Object,
    default: () => ({
      min: 5,
      max: 25,
      step: 5,
    }),
  },

  cbdRange: {
    type: Object,
    default: () => ({
      min: 5,
      max: 70,
      step: 5,
    }),
  },
})

const emit = defineEmits([
  'update:preferences',
  'update:priorities',
  'apply-filters',
  'clear-filters',
])

const expanded = ref(true)
const advancedOpen = ref(false)

const housingStrict = ref(false)
const cbdStrict = ref(false)

const cbdDistance = ref(
  Number(props.cbdRange?.max) || 70,
)

/* =========================================================
   GENERAL
========================================================= */

function isValidNumber(value) {
  return (
    value !== null
    && value !== undefined
    && value !== ''
    && Number.isFinite(Number(value))
  )
}

function normaliseText(value) {
  return String(value ?? '')
    .trim()
    .toLowerCase()
}

const activeFactorSet = computed(
  () => new Set(props.activeFactors),
)

const activeFactorsList = computed(() =>
  props.factors.filter(
    (factor) =>
      activeFactorSet.value.has(factor.key),
  ),
)

function getFactor(key) {
  return props.factors.find(
    (factor) => factor.key === key,
  )
}


/* =========================================================
   FILTER CONFIG
========================================================= */

function isHousingFilter(filter) {
  const text =
    `${normaliseText(filter?.key)} ${normaliseText(filter?.label)}`

  return (
    text.includes('rent')
    || text.includes('housing')
  )
}

function isCbdFilter(filter) {
  const text =
    `${normaliseText(filter?.key)} ${normaliseText(filter?.label)}`

  return (
    text.includes('cbd')
    || text.includes('central business')
  )
}

const housingFilterConfig = computed(() =>
  props.filterConfig.find(isHousingFilter) ?? null,
)

const cbdFilterConfig = computed(() =>
  props.filterConfig.find(isCbdFilter) ?? null,
)

function getAppliedFilter(matcher) {
  return (
    props.appliedFilters.find(matcher)
    ?? null
  )
}

function syncStrictControls() {
  const housingApplied =
    getAppliedFilter(isHousingFilter)

  housingStrict.value =
    Boolean(housingApplied)

  const cbdApplied =
    getAppliedFilter(isCbdFilter)

  cbdStrict.value =
    Boolean(cbdApplied)

  if (
    cbdApplied
    && isValidNumber(cbdApplied.value)
  ) {
    cbdDistance.value =
      Number(cbdApplied.value)
  }
}

watch(
  () => props.appliedFilters,
  syncStrictControls,
  {
    immediate: true,
    deep: true,
  },
)

/* =========================================================
   PREFERENCES
========================================================= */

function getPreference(factor) {
  if (!factor) {
    return {}
  }

  return (
    props.preferences?.[factor.key]
    ?? {}
  )
}

function emitPreference(
  factor,
  preference,
) {
  if (!factor) {
    return
  }

  emit(
    'update:preferences',
    {
      ...props.preferences,

      [factor.key]: {
        ...getPreference(factor),
        ...preference,
      },
    },
  )
}

function getSliderTarget(
  factor,
  fallback = 50,
) {
  if (!factor) {
    return fallback
  }

  const value =
    getPreference(factor)
      ?.target_position

  return isValidNumber(value)
    ? Number(value)
    : fallback
}

function updateSliderTarget(
  factor,
  value,
) {
  emitPreference(
    factor,
    {
      match_type: 'closest',
      option_key: null,
      target_position:
        Number(value),
      user_value: null,
    },
  )
}

/* =========================================================
   POPULATION
========================================================= */

function getPopulationValue() {
  return getSliderTarget(
    getFactor('population'),
    50,
  )
}

function updatePopulation(value) {
  updateSliderTarget(
    getFactor('population'),
    value,
  )
}

function getPopulationDescription(value) {
  const number =
    Number(value)

  if (number <= 25) {
    return 'Less dense'
  }

  if (number < 75) {
    return 'Moderately dense'
  }

  return 'Highly dense'
}

/* =========================================================
   HOUSING
========================================================= */

const housingMin = computed(() => {
  const value =
    Number(props.housingRange?.min)

  return Number.isFinite(value)
    ? Math.max(
      500,
      Math.floor(value / 100) * 100,
    )
    : 500
})

const housingMax = computed(() => {
  const value =
    Number(props.housingRange?.max)

  return Number.isFinite(value)
    ? Math.max(
      housingMin.value,
      Math.ceil(value / 100) * 100,
    )
    : 1900
})

const housingStep = computed(() =>
  Number(props.housingRange?.step)
  || 100,
)

function getHousingBudget() {
  const factor =
    getFactor('housing')

  const preference =
    getPreference(factor)

  if (
    isValidNumber(
      preference.user_value,
    )
  ) {
    return Math.max(
      housingMin.value,
      Math.min(
        housingMax.value,
        Number(
          preference.user_value,
        ),
      ),
    )
  }

  return housingMin.value
}

function updateHousingBudget(value) {
  const budget =
    Number(value)

  if (
    !Number.isFinite(budget)
  ) {
    return
  }

  emitPreference(
    getFactor('housing'),
    {
      match_type: 'at_most',
      option_key: null,
      target_position: null,
      user_value: budget,
    },
  )

  if (housingStrict.value) {
    emitStrictFilters({
      housingBudget: budget,
    })
  }
}

/* =========================================================
   BEACH
========================================================= */

/*
Backend:
100 = closest to beach.

UI:
Closest on left.
Furthest on right.

Therefore the visual slider direction is reversed.
*/

function getBeachValue() {
  return (
    100
    - getSliderTarget(
      getFactor('environment'),
      100,
    )
  )
}

function updateBeach(value) {
  updateSliderTarget(
    getFactor('environment'),
    100 - Number(value),
  )
}

function getBeachDescription(value) {
  const number =
    Number(value)

  if (number <= 25) {
    return 'Very close'
  }

  if (number < 75) {
    return 'Moderate distance'
  }

  return 'Further away'
}

/* =========================================================
   GREEN SPACE
========================================================= */

function getGreenSpaceValue() {
  return getSliderTarget(
    getFactor('green_space'),
    50,
  )
}

function updateGreenSpace(value) {
  updateSliderTarget(
    getFactor('green_space'),
    value,
  )
}

function getGreenSpaceDescription(value) {
  const number =
    Number(value)

  if (number <= 25) {
    return 'Less green space'
  }

  if (number < 75) {
    return 'Moderate green space'
  }

  return 'More green space'
}

/* =========================================================
   EDUCATION
========================================================= */

function getEducationValue() {
  return getSliderTarget(
    getFactor('education'),
    50,
  )
}

function updateEducation(value) {
  updateSliderTarget(
    getFactor('education'),
    value,
  )
}

function getEducationDescription(value) {
  const number =
    Number(value)

  if (number <= 25) {
    return 'Fewer schools nearby'
  }

  if (number < 75) {
    return 'Moderate school access'
  }

  return 'More schools nearby'
}

/* =========================================================
   HEALTHCARE
========================================================= */

const healthcareMin = computed(() =>
  Number(props.healthcareRange?.min)
  || 5,
)

const healthcareMax = computed(() =>
  Number(props.healthcareRange?.max)
  || 25,
)

const healthcareStep = computed(() =>
  Number(props.healthcareRange?.step)
  || 5,
)

function getHealthcareDistance() {
  const factor =
    getFactor('healthcare')

  const preference =
    getPreference(factor)

  if (
    preference.match_type === 'at_most'
    && isValidNumber(
      preference.user_value,
    )
  ) {
    return Math.max(
      healthcareMin.value,
      Math.min(
        healthcareMax.value,
        Number(
          preference.user_value,
        ),
      ),
    )
  }

  return healthcareMin.value
}

function updateHealthcareDistance(value) {
  const distance =
    Number(value)

  if (
    !Number.isFinite(distance)
  ) {
    return
  }

  emitPreference(
    getFactor('healthcare'),
    {
      match_type: 'at_most',
      option_key: null,
      target_position: null,
      user_value: distance,
    },
  )
}

/* =========================================================
   TRANSPORT
========================================================= */

function getTransportValue() {
  return getSliderTarget(
    getFactor('transport'),
    50,
  )
}

function updateTransport(value) {
  updateSliderTarget(
    getFactor('transport'),
    value,
  )
}

function getTransportDescription(value) {
  const number =
    Number(value)

  if (number <= 25) {
    return 'Low connectivity'
  }

  if (number < 75) {
    return 'Moderate connectivity'
  }

  return 'High connectivity'
}

/* =========================================================
   STRICT REQUIREMENTS
========================================================= */

function emitStrictFilters(
  overrides = {},
) {
  const remainingFilters =
    props.appliedFilters.filter(
      (filter) =>
        !isHousingFilter(filter)
        && !isCbdFilter(filter),
    )

  const nextFilters = [
    ...remainingFilters,
  ]

  const housingBudget =
    overrides.housingBudget
    ?? getHousingBudget()

  if (
    housingStrict.value
    && housingFilterConfig.value
    && isValidNumber(
      housingBudget,
    )
  ) {
    nextFilters.push({
      ...housingFilterConfig.value,
      value:
        Number(housingBudget),
    })
  }

  const nextCbdDistance =
    overrides.cbdDistance
    ?? cbdDistance.value

  if (
    cbdStrict.value
    && cbdFilterConfig.value
    && isValidNumber(
      nextCbdDistance,
    )
  ) {
    nextFilters.push({
      ...cbdFilterConfig.value,
      value:
        Number(nextCbdDistance),
    })
  }

  if (
    nextFilters.length === 0
  ) {
    emit('clear-filters')
    return
  }

  emit(
    'apply-filters',
    nextFilters,
  )
}

function toggleHousingStrict(
  enabled,
) {
  housingStrict.value =
    enabled

  emitStrictFilters()
}

function toggleCbdStrict(
  enabled,
) {
  cbdStrict.value =
    enabled

  emitStrictFilters()
}

function updateCbdDistance(value) {
  cbdDistance.value =
    Number(value)

  if (cbdStrict.value) {
    emitStrictFilters({
      cbdDistance:
        cbdDistance.value,
    })
  }
}

/* =========================================================
   IMPORTANCE
========================================================= */

function getImportanceConfig(factor) {
  return (
    factor.importance
    ?? factor.priority
    ?? factor.weight
    ?? {}
  )
}

function getPriority(factor) {
  return (
    props.priorities?.[
    factor.key
    ]
    ?? getImportanceConfig(
      factor,
    ).default
    ?? 3
  )
}

function getPriorityLabel(factor) {
  const value =
    getPriority(factor)

  return (
    props.importanceLabels?.[
    value
    ]
    ?? String(value)
  )
}

function updatePriority(
  factor,
  value,
) {
  emit(
    'update:priorities',
    {
      ...props.priorities,

      [factor.key]:
        Number(value),
    },
  )
}

function resetPriorities() {
  const next = {
    ...props.priorities,
  }

  for (
    const factor
    of props.factors
  ) {
    next[factor.key] =
      Number(
        getImportanceConfig(
          factor,
        ).default
        ?? 3,
      )
  }

  emit(
    'update:priorities',
    next,
  )
}
</script>

<template>
  <section class="fit-panel">
    <!-- HEADER -->

    <div class="fit-header">
      <button type="button" class="fit-header__toggle" :aria-expanded="expanded" @click="expanded = !expanded">
        <div class="fit-header__copy">
          <strong>
            Find My Fit
          </strong>

          <span>
            Tell us what suits you
          </span>
        </div>

        <span class="fit-chevron" aria-hidden="true">
          {{ expanded ? '⌃' : '⌄' }}
        </span>
      </button>

      <div v-if="resultBands.length > 0" class="fit-header__legend">
        <span v-for="band in resultBands" :key="band.key" class="fit-header__legend-item">
          <i class="fit-legend-dot" :class="`fit-legend-dot--${band.key}`" />

          {{ band.label }}

          <small>
            {{ band.min }}–{{ band.max }}
          </small>
        </span>

        <span class="fit-header__legend-item">
          <i class="fit-legend-dot fit-legend-dot--no-data" />

          No Data
        </span>
      </div>
    </div>

    <!-- BODY -->

    <div v-if="expanded" class="fit-body">
      <div v-if="
        activeFactorsList.length === 0
      " class="fit-empty">
        Select at least one factor using the buttons above.
      </div>

      <p v-else class="fit-preferences__intro">
        Adjust the sliders to personalise your results.
      </p>

      <div v-if="
        activeFactorsList.length > 0
      " class="fit-preferences">
        <!-- POPULATION -->

        <section v-if="
          activeFactorSet.has(
            'population',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Population density
              </strong>

              <span>
                Preferred level of population density
              </span>
            </div>

            <b>
              {{
                getPopulationDescription(
                  getPopulationValue(),
                )
              }}
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" min="0" max="100" step="5" :value="getPopulationValue()"
              aria-label="Preferred population density" @input="
                updatePopulation(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                Less dense
              </span>

              <span>
                Highly dense
              </span>
            </div>
          </div>
        </section>

        <!-- HOUSING -->

        <section v-if="
          activeFactorSet.has(
            'housing',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Weekly housing budget
              </strong>

              <span>
                Preferred maximum weekly rent
              </span>
            </div>

            <b>
              ${{ getHousingBudget() }}/wk
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" :min="housingMin" :max="housingMax" :step="housingStep" :value="getHousingBudget()"
              aria-label="Preferred weekly housing budget" @input="
                updateHousingBudget(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                ${{ housingMin }}
              </span>

              <span>
                ${{ housingMax }}
              </span>
            </div>
          </div>

          <label class="fit-strict">
            <input type="checkbox" :checked="housingStrict" :disabled="!housingFilterConfig
              " @change="
                toggleHousingStrict(
                  $event.target.checked,
                )
                ">

            <span>
              Do not show areas above this budget
            </span>
          </label>
        </section>

        <!-- BEACH -->

        <section v-if="
          activeFactorSet.has(
            'environment',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Beach access
              </strong>

              <span>
                Preferred proximity to the beach
              </span>
            </div>

            <b>
              {{
                getBeachDescription(
                  getBeachValue(),
                )
              }}
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" min="0" max="100" step="5" :value="getBeachValue()"
              aria-label="Preferred beach proximity" @input="
                updateBeach(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                Closest
              </span>

              <span>
                Furthest
              </span>
            </div>
          </div>
        </section>

        <!-- GREEN SPACE -->

        <section v-if="
          activeFactorSet.has(
            'green_space',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Green space
              </strong>

              <span>
                Preferred amount of nearby green space
              </span>
            </div>

            <b>
              {{
                getGreenSpaceDescription(
                  getGreenSpaceValue(),
                )
              }}
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" min="0" max="100" step="5" :value="getGreenSpaceValue()"
              aria-label="Preferred green space" @input="
                updateGreenSpace(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                Less
              </span>

              <span>
                More
              </span>
            </div>
          </div>
        </section>

        <!-- EDUCATION -->

        <section v-if="
          activeFactorSet.has(
            'education',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Schools nearby
              </strong>

              <span>
                Preferred access to nearby schools
              </span>
            </div>

            <b>
              {{
                getEducationDescription(
                  getEducationValue(),
                )
              }}
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" min="0" max="100" step="5" :value="getEducationValue()"
              aria-label="Preferred school availability" @input="
                updateEducation(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                Fewer schools
              </span>

              <span>
                More schools
              </span>
            </div>
          </div>
        </section>

        <!-- HEALTHCARE -->

        <section v-if="
          activeFactorSet.has(
            'healthcare',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Hospital distance
              </strong>

              <span>
                Preferred maximum distance to the nearest hospital
              </span>
            </div>

            <b>
              Within {{ getHealthcareDistance() }} km
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" :min="healthcareMin" :max="healthcareMax" :step="healthcareStep"
              :value="getHealthcareDistance()" aria-label="Preferred hospital distance" @input="
                updateHealthcareDistance(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                {{ healthcareMin }} km
              </span>

              <span>
                {{ healthcareMax }} km
              </span>
            </div>
          </div>
        </section>

        <!-- TRANSPORT -->

        <section v-if="
          activeFactorSet.has(
            'transport',
          )
        " class="fit-row">
          <div class="fit-row__top">
            <div>
              <strong>
                Public transport connectivity
              </strong>

              <span>
                Preferred access to trains, trams and buses
              </span>
            </div>

            <b>
              {{
                getTransportDescription(
                  getTransportValue(),
                )
              }}
            </b>
          </div>

          <div class="fit-slider">
            <input type="range" min="0" max="100" step="5" :value="getTransportValue()"
              aria-label="Preferred public transport connectivity" @input="
                updateTransport(
                  $event.target.value,
                )
                ">

            <div class="fit-slider__labels">
              <span>
                Low connectivity
              </span>

              <span>
                High connectivity
              </span>
            </div>
          </div>
        </section>
      </div>

      <!-- CBD -->

      <section class="fit-location">
        <div class="fit-location__heading">
          <div>
            <strong>
              Distance from Melbourne CBD
            </strong>

            <span>
              Optionally limit results by distance from the CBD
            </span>
          </div>

          <div class="fit-location__controls">
            <b>
              {{
                cbdStrict
                  ? `Within ${cbdDistance} km`
                  : 'Off'
              }}
            </b>

            <label class="fit-switch">
              <input type="checkbox" :checked="cbdStrict" :disabled="!cbdFilterConfig
                " @change="
                  toggleCbdStrict(
                    $event.target.checked,
                  )
                  ">

              <span aria-hidden="true" />
            </label>
          </div>
        </div>

        <div class="fit-slider" :class="{
          'fit-slider--disabled':
            !cbdStrict,
        }">
          <input type="range" :min="cbdRange.min
            ?? 5
            " :max="cbdRange.max
              ?? 70
              " :step="cbdRange.step
                ?? 5
                " :value="cbdDistance" :disabled="!cbdStrict" aria-label="Maximum distance from Melbourne CBD" @input="
                  updateCbdDistance(
                    $event.target.value,
                  )
                  ">

          <div class="fit-slider__labels">
            <span>
              {{ cbdRange.min ?? 5 }} km
            </span>

            <span>
              {{ cbdRange.max ?? 70 }} km
            </span>
          </div>
        </div>

        <p v-if="
          cbdStrict
          && cbdFilterConfig
        " class="fit-location__note">
          Areas outside this distance are greyed out and excluded from your ranking.
        </p>
      </section>

      <!-- IMPORTANCE -->

      <section class="fit-importance">
        <button type="button" class="fit-importance__header" :aria-expanded="advancedOpen" @click="
          advancedOpen =
          !advancedOpen
          ">
          <div>
            <div class="fit-importance__title">
              <strong>
                Importance
              </strong>

              <span>
                ADVANCED
              </span>
            </div>

            <p>
              Fine-tune how strongly each preference affects your result.
            </p>
          </div>

          <span class="fit-chevron" aria-hidden="true">
            {{ advancedOpen ? '⌃' : '⌄' }}
          </span>
        </button>

        <div v-if="advancedOpen" class="fit-importance__body">
          <div class="fit-importance__top">
            <p>
              Higher importance gives that factor more influence over your final fit score.
            </p>

            <button type="button" @click="resetPriorities">
              Reset
            </button>
          </div>

          <div class="fit-importance-list">
            <div v-for="
factor in
  activeFactorsList
              " :key="factor.key" class="fit-importance-row">
              <div class="fit-importance-row__header">
                <strong>
                  {{
                    factor.key === 'transport'
                      ? 'Public transport'
                      : factor.label
                  }}
                </strong>

                <span>
                  {{ getPriorityLabel(factor) }}
                  ·
                  {{ getPriority(factor) }}/5
                </span>
              </div>

              <input type="range" :min="getImportanceConfig(
                factor,
              ).min
                ?? 1
                " :max="getImportanceConfig(
                  factor,
                ).max
                  ?? 5
                  " :step="getImportanceConfig(
                    factor,
                  ).step
                    ?? 1
                    " :value="getPriority(factor)
                      " :aria-label="`${factor.label} importance`
                      " @input="
                      updatePriority(
                        factor,
                        $event.target.value,
                      )
                      ">
            </div>
          </div>
        </div>
      </section>
    </div>
  </section>
</template>

<style scoped>
.fit-panel {
  width: 394px;
  max-width: calc(100vw - 48px);
  overflow: hidden;
  border: 1px solid rgba(24, 91, 82, 0.18);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 10px 30px rgba(28, 67, 61, 0.14);
  backdrop-filter: blur(10px);
}

/* =========================================================
   HEADER
========================================================= */

.fit-header {
  border-bottom: 1px solid var(--color-border);
  background: rgba(255, 255, 255, 0.98);
}

.fit-header__toggle {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 15px 8px;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.fit-header__toggle:hover,
.fit-header__toggle:focus-visible {
  background: #f8fbfa;
  outline: none;
}

.fit-header__copy {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.fit-header__copy strong {
  color: var(--color-text);
  font-size: 14px;
  font-weight: 750;
  line-height: 1.3;
}

.fit-header__copy span {
  color: var(--color-text-secondary);
  font-size: 10px;
  line-height: 1.4;
}

.fit-chevron {
  flex-shrink: 0;
  color: var(--color-primary);
  font-size: 15px;
  font-weight: 800;
}

/* =========================================================
   FIT LEGEND
========================================================= */

.fit-header__legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px 11px;
  padding: 0 15px 11px;
}

.fit-header__legend-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 650;
  line-height: 1.2;
}

.fit-header__legend-item small {
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 500;
}

.fit-legend-dot {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 3px;
}

.fit-legend-dot--low {
  background: #d96b6b;
}

.fit-legend-dot--medium {
  background: #e1ad4f;
}

.fit-legend-dot--high {
  background: #4b9b82;
}

.fit-legend-dot--no-data {
  background: #d9e1e8;
}

/* =========================================================
   BODY
========================================================= */

.fit-body {
  max-height: min(76vh, 760px);
  overflow-y: auto;
  padding-bottom: 2px;
  background: #ffffff;
  scrollbar-width: thin;
}

.fit-preferences__intro {
  margin: 0;
  padding: 10px 12px 2px;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.4;
}

/* =========================================================
   PREFERENCE CARDS
========================================================= */

.fit-preferences {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 8px 12px 12px;
}

.fit-row {
  padding: 10px;
  border: 0;
  border-radius: 8px;
  background: #f7faf9;
}

.fit-row__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 7px;
}

.fit-row__top>div {
  min-width: 0;
}

.fit-row__top strong {
  display: block;
  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
  line-height: 1.3;
}

.fit-row__top span {
  display: block;
  margin-top: 2px;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

.fit-row__top>b {
  flex-shrink: 0;
  max-width: 135px;
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 600;
  line-height: 1.3;
  text-align: right;
}

/* =========================================================
   SLIDERS
========================================================= */

.fit-slider {
  width: 100%;
}

.fit-slider input[type='range'] {
  width: 100%;
  height: 16px;
  margin: 0;
  accent-color: var(--color-primary);
  cursor: pointer;
}

.fit-slider__labels {
  min-width: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 2px;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.3;
}

/* =========================================================
   HOUSING STRICT FILTER
========================================================= */

.fit-strict {
  display: flex;
  align-items: center;
  gap: 7px;
  margin-top: 8px;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
  cursor: pointer;
}

.fit-strict input {
  width: 14px;
  height: 14px;
  flex-shrink: 0;
  accent-color: var(--color-primary);
}

.fit-strict input:disabled {
  cursor: not-allowed;
}

/* =========================================================
   CBD CARD
========================================================= */

.fit-location {
  margin: 0 12px 10px;
  padding: 10px;
  border: 0;
  border-radius: 8px;
  background: #f7faf9;
}

.fit-location__heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 7px;
}

.fit-location__heading>div:first-child {
  min-width: 0;
}

.fit-location__heading strong {
  display: block;
  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
  line-height: 1.3;
}

.fit-location__heading span:not(.fit-switch span) {
  display: block;
  margin-top: 2px;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

.fit-location__controls {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 7px;
}

.fit-location__controls>b {
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 600;
  line-height: 1.3;
  white-space: nowrap;
}

/* =========================================================
   CBD SWITCH
========================================================= */

.fit-switch {
  position: relative;
  width: 32px;
  height: 18px;
  flex-shrink: 0;
}

.fit-switch input {
  position: absolute;
  opacity: 0;
  pointer-events: none;
}

.fit-switch span {
  position: absolute;
  inset: 0;
  border-radius: 999px;
  background: #d9e2df;
  cursor: pointer;
  transition: 0.18s ease;
}

.fit-switch span::after {
  content: '';
  position: absolute;
  top: 3px;
  left: 3px;
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #ffffff;
  transition: 0.18s ease;
}

.fit-switch input:checked+span {
  background: var(--color-primary);
}

.fit-switch input:checked+span::after {
  transform: translateX(14px);
}

.fit-switch input:disabled+span {
  opacity: 0.45;
  cursor: not-allowed;
}

.fit-slider--disabled {
  opacity: 0.42;
}

.fit-slider--disabled input {
  cursor: not-allowed;
}

.fit-location__note {
  margin: 7px 0 0;
  color: var(--color-primary);
  font-size: 8px;
  line-height: 1.4;
}

/* =========================================================
   IMPORTANCE
========================================================= */

.fit-importance {
  margin: 0 12px 12px;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.15);
  border-radius: 10px;
  background: #ffffff;
}

.fit-importance__header {
  width: 100%;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 11px 12px;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.fit-importance__header:hover,
.fit-importance__header:focus-visible {
  background: #f8fbfa;
  outline: none;
}

.fit-importance__header p {
  margin: 3px 0 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

.fit-importance__title {
  display: flex;
  align-items: center;
  gap: 7px;
}

.fit-importance__title strong {
  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
}

.fit-importance__title span {
  padding: 2px 6px;
  border-radius: 999px;
  background: #edf1ef;
  color: var(--color-text-secondary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.05em;
}

.fit-importance__body {
  padding: 10px 11px 11px;
  border-top: 1px solid var(--color-border);
}

.fit-importance__top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 9px;
}

.fit-importance__top p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

.fit-importance__top button {
  flex-shrink: 0;
  padding: 5px 8px;
  border: 1px solid var(--color-border);
  border-radius: 6px;
  background: #ffffff;
  color: var(--color-primary);
  font-family: inherit;
  font-size: 8px;
  font-weight: 700;
  cursor: pointer;
}

.fit-importance-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.fit-importance-row {
  padding: 10px;
  border-radius: 8px;
  background: #f7faf9;
}

.fit-importance-row__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}

.fit-importance-row__header strong {
  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
}

.fit-importance-row__header span {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.fit-importance-row input {
  width: 100%;
  accent-color: var(--color-primary);
}

/* =========================================================
   EMPTY
========================================================= */

.fit-empty {
  margin: 12px;
  padding: 10px;
  border-radius: 8px;
  background: #f2f5f4;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.5;
}

/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 700px) {
  .fit-panel {
    width: min(360px, calc(100vw - 28px));
  }

  .fit-body {
    max-height: 65vh;
  }

  .fit-row__top {
    gap: 8px;
  }

  .fit-row__top>b {
    max-width: 115px;
  }

  .fit-location__heading {
    gap: 8px;
  }

  .fit-location__controls {
    gap: 5px;
  }

  .fit-header__legend {
    gap: 6px 9px;
  }
}
</style>
