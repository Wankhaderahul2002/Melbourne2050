<script setup>
import { computed, nextTick, ref, watch } from 'vue'

import SelectedAreaCard from '@/components/liveability/SelectedAreaCard.vue'

const props = defineProps({
  areaA: {
    type: Object,
    default: null,
  },
  areaB: {
    type: Object,
    default: null,
  },
  activeSlot: {
    type: String,
    default: 'A',
    validator: (value) =>
      value === null || ['A', 'B'].includes(value),
  },
  areas: {
    type: Array,
    default: () => [],
  },
  factors: {
    type: Array,
    default: () => [],
  },
  resultBands: {
    type: Array,
    default: () => [],
  },
  year: {
    type: Number,
    required: true,
  },
})

const emit = defineEmits([
  'close',
  'clear',
  'select-area',
  'remove-area',
  'active-slot',
  'swap',
])

const queryA = ref('')
const queryB = ref('')

const inputARef = ref(null)
const inputBRef = ref(null)

const openSearchSlot = ref(null)

const selectedCount = computed(
  () =>
    Number(Boolean(props.areaA)) +
    Number(Boolean(props.areaB)),
)

const comparisonReady = computed(() =>
  Boolean(props.areaA && props.areaB),
)

const hasSelection = computed(() =>
  Boolean(props.areaA || props.areaB),
)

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

function getAreaName(area) {
  return (
    area?.name ??
    area?.properties?.name ??
    area?.properties?.sa2_name ??
    'Greater Melbourne area'
  )
}

function isSameArea(areaOne, areaTwo) {
  const codeOne = getAreaCode(areaOne)
  const codeTwo = getAreaCode(areaTwo)

  return Boolean(
    codeOne &&
    codeTwo &&
    codeOne === codeTwo,
  )
}

function getSearchResults(query, otherArea) {
  const value = query.trim().toLowerCase()

  if (!value) {
    return []
  }

  return props.areas
    .filter((area) => {
      if (!area) {
        return false
      }

      if (
        otherArea &&
        isSameArea(area, otherArea)
      ) {
        return false
      }

      return getAreaName(area)
        .toLowerCase()
        .includes(value)
    })
    .slice(0, 6)
}

const searchResultsA = computed(() =>
  getSearchResults(
    queryA.value,
    props.areaB,
  ),
)

const searchResultsB = computed(() =>
  getSearchResults(
    queryB.value,
    props.areaA,
  ),
)

function activateSlot(slot) {
  if (!['A', 'B'].includes(slot)) {
    return
  }

  openSearchSlot.value = slot

  emit('active-slot', slot)
}

function focusSlot(slot) {
  nextTick(() => {
    if (slot === 'A') {
      inputARef.value?.focus()
      return
    }

    inputBRef.value?.focus()
  })
}

function handleInputFocus(slot) {
  activateSlot(slot)
}

function selectArea(slot, area) {
  if (!area) {
    return
  }

  emit('select-area', {
    slot,
    area,
  })

  if (slot === 'A') {
    queryA.value = ''
  } else {
    queryB.value = ''
  }

  openSearchSlot.value = null
}

function selectFirstResult(slot) {
  const results =
    slot === 'A'
      ? searchResultsA.value
      : searchResultsB.value

  if (results.length === 0) {
    return
  }

  selectArea(
    slot,
    results[0],
  )
}

function removeArea(slot) {
  emit('remove-area', slot)

  if (slot === 'A') {
    queryA.value = ''
  } else {
    queryB.value = ''
  }

  activateSlot(slot)
  focusSlot(slot)
}

function swapAreas() {
  if (!props.areaA && !props.areaB) {
    return
  }

  emit('swap')
}

function clearComparison() {
  if (!hasSelection.value) {
    return
  }

  queryA.value = ''
  queryB.value = ''

  openSearchSlot.value = 'A'

  emit('clear')

  focusSlot('A')
}

function closeCompare() {
  openSearchSlot.value = null

  emit('close')
}

function handleSelectedAreaClick(slot) {
  activateSlot(slot)
}

watch(
  () => props.activeSlot,
  (slot) => {
    if (!slot) {
      return
    }

    openSearchSlot.value = slot
    focusSlot(slot)
  },
  {
    immediate: true,
  },
)

watch(
  () => props.areaA,
  (area, previousArea) => {
    if (
      area &&
      !previousArea &&
      !props.areaB
    ) {
      emit('active-slot', 'B')
      focusSlot('B')
    }
  },
)

watch(
  () => props.areaB,
  (area) => {
    if (area) {
      openSearchSlot.value = null
    }
  },
)
</script>

<template>
  <section class="compare-workspace" @wheel.stop @mousedown.stop @pointerdown.stop @dblclick.stop @touchstart.stop>
    <!-- HEADER -->
    <div class="compare-toolbar">
      <div class="compare-toolbar-copy">
        <span>COMPARE</span>
        <strong>Compare areas</strong>
      </div>

      <div class="compare-toolbar-actions">
        <button type="button" class="compare-clear" :disabled="!hasSelection" aria-label="Clear comparison"
          title="Clear comparison" @click="clearComparison">
          Clear
        </button>

        <button type="button" class="compare-close" aria-label="Close comparison" title="Close comparison"
          @click="closeCompare">
          ×
        </button>
      </div>
    </div>

    <!-- A / B INPUTS -->
    <div class="compare-route">
      <div class="compare-route-markers">
        <span class="compare-marker compare-marker--a" aria-hidden="true">
          A
        </span>

        <span class="compare-route-line" aria-hidden="true" />

        <span class="compare-marker compare-marker--b" aria-hidden="true">
          B
        </span>
      </div>

      <div class="compare-fields">
        <!-- AREA A -->
        <div class="compare-field-group">
          <div class="compare-field" :class="{
            'compare-field--active':
              activeSlot === 'A',
            'compare-field--selected':
              areaA,
          }">
            <template v-if="areaA">
              <button type="button" class="compare-selected-area" :aria-label="`Edit Area A, ${getAreaName(areaA)}`"
                @click="handleSelectedAreaClick('A')">
                <span class="compare-selected-label">
                  {{ getAreaName(areaA) }}
                </span>
              </button>

              <button type="button" class="compare-remove" aria-label="Remove Area A" title="Remove Area A"
                @click="removeArea('A')">
                ×
              </button>
            </template>

            <template v-else>
              <input ref="inputARef" v-model="queryA" type="search" placeholder="Choose first area or click on the map"
                aria-label="Choose first area to compare" autocomplete="off" @focus="handleInputFocus('A')"
                @input="openSearchSlot = 'A'" @keydown.enter.prevent="selectFirstResult('A')"
                @keydown.esc="openSearchSlot = null" />

              <span class="compare-search-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24">
                  <circle cx="11" cy="11" r="6.5" />
                  <path d="m16 16 4.5 4.5" />
                </svg>
              </span>
            </template>
          </div>

          <div v-if="
            !areaA &&
            openSearchSlot === 'A' &&
            queryA.trim()
          " class="compare-search-results">
            <button v-for="area in searchResultsA" :key="getAreaCode(area)" type="button" class="compare-search-result"
              @mousedown.prevent @click="selectArea('A', area)">
              <strong>{{ getAreaName(area) }}</strong>
              <span>Greater Melbourne</span>
            </button>

            <div v-if="searchResultsA.length === 0" class="compare-no-results">
              No matching Greater Melbourne area found.
            </div>
          </div>
        </div>

        <!-- AREA B -->
        <div class="compare-field-group">
          <div class="compare-field" :class="{
            'compare-field--active':
              activeSlot === 'B',
            'compare-field--selected':
              areaB,
          }">
            <template v-if="areaB">
              <button type="button" class="compare-selected-area" :aria-label="`Edit Area B, ${getAreaName(areaB)}`"
                @click="handleSelectedAreaClick('B')">
                <span class="compare-selected-label">
                  {{ getAreaName(areaB) }}
                </span>
              </button>

              <button type="button" class="compare-remove" aria-label="Remove Area B" title="Remove Area B"
                @click="removeArea('B')">
                ×
              </button>
            </template>

            <template v-else>
              <input ref="inputBRef" v-model="queryB" type="search" placeholder="Choose second area or click on the map"
                aria-label="Choose second area to compare" autocomplete="off" @focus="handleInputFocus('B')"
                @input="openSearchSlot = 'B'" @keydown.enter.prevent="selectFirstResult('B')"
                @keydown.esc="openSearchSlot = null" />

              <span class="compare-search-icon" aria-hidden="true">
                <svg viewBox="0 0 24 24">
                  <circle cx="11" cy="11" r="6.5" />
                  <path d="m16 16 4.5 4.5" />
                </svg>
              </span>
            </template>
          </div>

          <div v-if="
            !areaB &&
            openSearchSlot === 'B' &&
            queryB.trim()
          " class="compare-search-results">
            <button v-for="area in searchResultsB" :key="getAreaCode(area)" type="button" class="compare-search-result"
              @mousedown.prevent @click="selectArea('B', area)">
              <strong>{{ getAreaName(area) }}</strong>
              <span>Greater Melbourne</span>
            </button>

            <div v-if="searchResultsB.length === 0" class="compare-no-results">
              No matching Greater Melbourne area found.
            </div>
          </div>
        </div>
      </div>

      <!-- SWAP -->
      <button type="button" class="compare-swap" :disabled="!areaA && !areaB" aria-label="Swap Area A and Area B"
        title="Swap areas" @click="swapAreas">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M8 4v14" />
          <path d="m5 7 3-3 3 3" />
          <path d="M16 20V6" />
          <path d="m13 17 3 3 3-3" />
        </svg>
      </button>
    </div>

    <!-- INSTRUCTION -->
    <div v-if="!comparisonReady" class="compare-instruction">
      <div class="compare-instruction-icon">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 21s6-5.1 6-11a6 6 0 1 0-12 0c0 5.9 6 11 6 11Z" />
          <circle cx="12" cy="10" r="2" />
        </svg>
      </div>

      <div>
        <strong>
          {{
            selectedCount === 0
              ? 'Choose two areas'
              : 'Choose one more area'
          }}
        </strong>

        <p>
          Search above or select an area directly on the map.
        </p>
      </div>
    </div>

    <!-- RESULTS -->
    <div v-if="areaA || areaB" class="compare-results">
      <div class="compare-results-heading">
        <span>{{ selectedCount }}/2 SELECTED</span>

        <strong>
          {{
            comparisonReady
              ? 'Side-by-side comparison'
              : 'Area selected'
          }}
        </strong>
      </div>

      <SelectedAreaCard v-if="areaA" :area="areaA" :factors="factors" :result-bands="resultBands" :year="year"
        context="compare" slot-label="A" />

      <div v-if="areaA && areaB" class="compare-vs" aria-hidden="true">
        <span />
        <strong>VS</strong>
        <span />
      </div>

      <SelectedAreaCard v-if="areaB" :area="areaB" :factors="factors" :result-bands="resultBands" :year="year"
        context="compare" slot-label="B" />
    </div>
  </section>
</template>

<style scoped>
.compare-workspace {
  width: 100%;
  height: 100%;
  min-height: 0;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.18);
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.98);
  box-shadow: 0 10px 30px rgba(28, 67, 61, 0.14);
  backdrop-filter: blur(10px);
  pointer-events: auto;
  overscroll-behavior: contain;
}

/* HEADER */

.compare-toolbar {
  min-height: 60px;
  flex-shrink: 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 12px 10px 16px;
  border-bottom: 1px solid var(--color-border);
}

.compare-toolbar-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.compare-toolbar-copy span {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.13em;
}

.compare-toolbar-copy strong {
  color: var(--color-text);
  font-size: 14px;
  font-weight: 750;
}

.compare-toolbar-actions {
  flex-shrink: 0;
  display: flex;
  align-items: center;
  gap: 5px;
}

.compare-clear {
  min-height: 32px;
  padding: 0 9px;
  border: 0;
  border-radius: 7px;
  background: transparent;
  color: var(--color-primary);
  font-family: inherit;
  font-size: 9px;
  font-weight: 700;
  cursor: pointer;
}

.compare-clear:hover:not(:disabled),
.compare-clear:focus-visible:not(:disabled) {
  background: #edf7f4;
  outline: none;
}

.compare-clear:disabled {
  color: #aeb8b5;
  cursor: default;
}

.compare-close {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-radius: 50%;
  background: #f0f2f1;
  color: var(--color-text);
  font-family: inherit;
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
}

.compare-close:hover,
.compare-close:focus-visible {
  background: #e5e9e7;
  outline: none;
}

/* ROUTE / INPUTS */

.compare-route {
  position: relative;
  flex-shrink: 0;
  display: grid;
  grid-template-columns: 26px minmax(0, 1fr) 34px;
  gap: 10px;
  padding: 14px 14px 16px;
  border-bottom: 1px solid var(--color-border);
}

.compare-route-markers {
  display: grid;
  grid-template-rows: 44px 14px 44px;
  justify-items: center;
  align-items: center;
}

.compare-marker {
  width: 22px;
  height: 22px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  color: #ffffff;
  font-size: 8px;
  font-weight: 800;
}

.compare-marker--a {
  background: var(--color-primary);
}

.compare-marker--b {
  background: #55778c;
}

.compare-route-line {
  width: 2px;
  height: 14px;
  border-left: 2px dotted #aeb9b5;
}

.compare-fields {
  min-width: 0;
  display: grid;
  grid-template-rows: auto auto;
  gap: 14px;
}

.compare-field-group {
  position: relative;
  min-width: 0;
}

.compare-field {
  width: 100%;
  height: 44px;
  display: flex;
  align-items: center;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.2);
  border-radius: 9px;
  background: #ffffff;
  transition:
    border-color 130ms ease,
    box-shadow 130ms ease;
}

.compare-field--active {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 2px rgba(26, 100, 89, 0.08);
}

.compare-field input {
  min-width: 0;
  width: 100%;
  height: 100%;
  flex: 1;
  padding: 0 7px 0 11px;
  border: 0;
  outline: none;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  font-size: 10px;
}

.compare-field input::placeholder {
  color: var(--color-text-secondary);
}

.compare-search-icon {
  width: 38px;
  height: 100%;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  color: var(--color-primary);
}

.compare-search-icon svg {
  width: 18px;
  height: 18px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
}

.compare-selected-area {
  min-width: 0;
  height: 100%;
  flex: 1;
  padding: 0 5px 0 11px;
  display: flex;
  align-items: center;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.compare-selected-label {
  overflow: hidden;
  font-size: 10px;
  font-weight: 700;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.compare-remove {
  width: 36px;
  height: 100%;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: 17px;
  cursor: pointer;
}

.compare-remove:hover,
.compare-remove:focus-visible {
  background: #f7f9f8;
  color: #a33;
  outline: none;
}

/* SWAP */

.compare-swap {
  width: 34px;
  height: 34px;
  align-self: center;
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--color-primary);
  cursor: pointer;
}

.compare-swap:hover:not(:disabled),
.compare-swap:focus-visible:not(:disabled) {
  background: #edf7f4;
  outline: none;
}

.compare-swap:disabled {
  color: #b8c0bd;
  cursor: default;
}

.compare-swap svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

/* SEARCH RESULTS */

.compare-search-results {
  position: absolute;
  top: calc(100% + 4px);
  right: 0;
  left: 0;
  z-index: 30;
  overflow: hidden;
  border: 1px solid rgba(26, 100, 89, 0.16);
  border-radius: 9px;
  background: #ffffff;
  box-shadow: 0 9px 24px rgba(28, 67, 61, 0.14);
}

.compare-search-result {
  width: 100%;
  padding: 9px 11px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  border: 0;
  border-bottom: 1px solid var(--color-border);
  background: #ffffff;
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.compare-search-result:last-child {
  border-bottom: 0;
}

.compare-search-result:hover,
.compare-search-result:focus-visible {
  background: #f4f9f7;
  outline: none;
}

.compare-search-result strong {
  overflow: hidden;
  color: var(--color-text);
  font-size: 9px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.compare-search-result span {
  color: var(--color-text-secondary);
  font-size: 7px;
}

.compare-no-results {
  padding: 10px 11px;
  color: var(--color-text-secondary);
  font-size: 8px;
}

/* INSTRUCTION */

.compare-instruction {
  flex-shrink: 0;
  margin: 12px;
  padding: 11px;
  display: flex;
  align-items: flex-start;
  gap: 9px;
  border-radius: 9px;
  background: #f4f9f7;
}

.compare-instruction-icon {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #e4f2ee;
  color: var(--color-primary);
}

.compare-instruction-icon svg {
  width: 16px;
  height: 16px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.8;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.compare-instruction strong {
  display: block;
  color: var(--color-text);
  font-size: 9px;
}

.compare-instruction p {
  margin: 2px 0 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

/* RESULTS */

.compare-results {
  min-height: 0;
  flex: 1;
  padding: 0 12px 14px;
  overflow-x: hidden;
  overflow-y: auto;
  scrollbar-width: thin;
  scrollbar-color: rgba(26, 100, 89, 0.28) transparent;
  overscroll-behavior: contain;
  touch-action: pan-y;
  pointer-events: auto;
}

.compare-results-heading {
  padding: 10px 2px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.compare-results-heading span {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

.compare-results-heading strong {
  color: var(--color-text);
  font-size: 11px;
}

.compare-vs {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 8px;
  padding: 11px 4px;
}

.compare-vs span {
  height: 1px;
  background: var(--color-border);
}

.compare-vs strong {
  color: var(--color-text-secondary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

/* MOBILE */

@media (max-width: 700px) {
  .compare-workspace {
    border-radius: 12px;
  }

  .compare-route {
    grid-template-columns: 24px minmax(0, 1fr) 32px;
    gap: 7px;
    padding-right: 10px;
    padding-left: 10px;
  }
}
</style>
