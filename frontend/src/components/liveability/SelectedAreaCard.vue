<script setup>
import { computed, ref, } from 'vue'

const props = defineProps({
  area: {
    type: Object,
    default: null,
  },

  factors: {
    type: Array,
    default: () => [],
  },

  year: {
    type: Number,
    required: true,
  },

  context: {
    type: String,
    default: 'selected',
    validator: (value) => ['selected', 'compare'].includes(value),
  },

  slotLabel: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['close', 'compare'])

const expanded = ref(true)

const DEFAULT_FACTORS = [
  {
    key: 'population',
    label: 'Population',
  },
  {
    key: 'housing',
    label: 'Housing',
  },
  {
    key: 'climate',
    label: 'Climate',
  },
  {
    key: 'healthcare',
    label: 'Healthcare',
  },
  {
    key: 'schools',
    label: 'Schools',
  },
  {
    key: 'green_space',
    label: 'Green Space',
  },
]

const displayFactors = computed(() => {
  return props.factors.length > 0 ? props.factors : DEFAULT_FACTORS
})

const areaName = computed(() =>
  props.area?.name ?? props.area?.properties?.name ?? 'Selected Area',
)


/* =========================================================
   DISPLAY CONTEXT
========================================================= */

const eyebrowLabel = computed(() => {
  if (props.context === 'compare' && props.slotLabel) {
    return `AREA ${props.slotLabel}`
  }
  return 'SELECTED AREA'
})


/* =========================================================
   OVERALL SCORE
========================================================= */

const score = computed(() => {
  const value = props.area?.liveability_score

  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return null
  }

  return Math.round(Number(value),)
})

const category = computed(() => {
  if (score.value === null) {
    return {
      key: 'no-data',
      label: 'No Data',
      colour: '#b7c1c7',
    }
  }

  if (score.value >= 76) {
    return {
      key: 'high',
      label: 'High',
      colour: '#4b9b82',
    }
  }

  if (score.value >= 46) {
    return {
      key: 'medium',
      label: 'Medium',
      colour: '#e1ad4f',
    }
  }

  return {
    key: 'low',
    label: 'Low',
    colour: '#d96b6b',
  }
})

const scoreRingStyle = computed(() => ({
  '--score-colour': category.value.colour,

  '--score-progress': score.value !== null ? `${Math.min(100, Math.max(0, score.value,),)}%` : '0%',
}))

//  AREA DETAILS

const distanceFromCbd = computed(() => {
  const value = props.area?.km_from_cbd

  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return null
  }

  return Number(value)
})

const rank = computed(() => {
  const value = props.area?.rank

  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return null
  }

  return Number(value)
})

//  FACTOR SCORES

function getFactorScore(key) {
  const value = props.area?.factor_scores?.[key]

  if (value === null || value === undefined || !Number.isFinite(Number(value))) {
    return null
  }

  return (Math.round(Number(value) * 10,) / 10)
}

function getFactorCategory(value) {
  if (value === null) {
    return 'no-data'
  }

  if (value >= 76) {
    return 'high'
  }

  if (value >= 46) {
    return 'medium'
  }

  return 'low'
}

function closeCard() { emit('close') }


function compareArea() {
  if (!props.area) {
    return
  }
  emit('compare', props.area)
}
</script>

<template>
  <section v-if="area" class="selected-area-card"
    :class="{ 'selected-area-card--expanded': expanded, 'selected-area-card--compare': context === 'compare' }">
    <!-- HEADER -->

    <header class="area-header">
      <div class="area-heading">
        <span class="area-eyebrow">
          {{ eyebrowLabel }}
        </span>

        <strong class="area-name">
          {{ areaName }}
        </strong>

        <div class="area-badges">
          <span class="category-badge" :class="`category-badge--${category.key}`">
            {{ category.label }}
          </span>

          <span v-if="area.is_recommended" class="recommended-badge">
            ★ Recommended
          </span>
        </div>
      </div>

      <!-- OVERALL SCORE RING -->

      <div class="header-score" :style="scoreRingStyle" :aria-label="score !== null
        ? `Liveability Score ${score} out of 100, ${category.label}` : 'Liveability Score unavailable'">
        <div class="score-ring">
          <div class="score-ring-inner">
            <strong>
              {{ score !== null ? score : '—' }}
            </strong>

            <span>
              /100
            </span>
          </div>
        </div>
      </div>

      <!-- HEADER ACTIONS -->

      <div class="header-actions">
        <button type="button" class="header-action"
          :aria-label="expanded ? 'Collapse area details' : 'Expand area details'"
          :title="expanded ? 'Collapse' : 'Expand'" @click="expanded = !expanded">
          {{ expanded ? '⌄' : '⌃' }}
        </button>

        <button v-if="context !== 'compare'" type="button" class="header-action close-button"
          aria-label="Close selected area" title="Close" @click="closeCard">
          ×
        </button>
      </div>
    </header>

    <!-- EXPANDED CONTENT -->

    <div v-if="expanded" class="area-body">
      <!-- SUMMARY -->

      <div class="summary-grid">
        <div class="summary-item">
          <span>Year</span>

          <strong>
            {{ year }}
          </strong>
        </div>

        <div class="summary-item">
          <span>Overall Rank</span>

          <strong>
            {{ rank !== null ? `#${rank}` : '—' }}
          </strong>
        </div>

        <div class="summary-item">
          <span>
            Distance to CBD
          </span>

          <strong>
            {{ distanceFromCbd !== null ? `${distanceFromCbd} km` : '—' }}
          </strong>
        </div>
      </div>

      <!-- RECOMMENDED -->

      <div v-if="area.is_recommended" class="recommended-message">
        <span class="recommended-star" aria-hidden="true">
          ★
        </span>

        <div>
          <strong>
            Top 5 Recommended Area
          </strong>

          <p>
            This area is one of your five highest-ranked areas based on the factors and priorities you selected.
          </p>
        </div>
      </div>

      <!-- FACTOR SCORES -->

      <div class="factor-section">
        <div class="selected-factor-header">
          <div class="selected-factor-title">
            <span class="selected-factor-eyebrow">
              FACTOR SCORES
            </span>

            <span class="selected-factor-subtitle">
              Area conditions
            </span>
          </div>

          <span class="selected-factor-scale">
            Score /100
          </span>
        </div>

        <div class="factor-list">
          <div v-for="factor in displayFactors" :key="factor.key" class="factor-row">
            <span class="factor-name">
              {{ factor.label }}
            </span>

            <div class="factor-score-group">
              <div class="score-bar" aria-hidden="true">
                <div class="score-bar-fill" :class="`score-bar-fill--${getFactorCategory(getFactorScore(factor.key,),)}`
                  " :style="{
                    width:
                      getFactorScore(factor.key,) !== null ? `${Math.min(100, Math.max(0, getFactorScore(factor.key,),),)}%` : '0%',
                  }" />
              </div>

              <strong class="factor-value" :class="`factor-value--${getFactorCategory(getFactorScore(factor.key,),)}`">
                {{ getFactorScore(factor.key,) !== null ? getFactorScore(factor.key,) : 'No Data' }}
              </strong>
            </div>
          </div>
        </div>
      </div>

      <!-- NO DATA -->

      <div v-if="score === null" class="no-data-message">
        A Liveability Score cannot be calculated because one or more selected factors do not have sufficient data for
        this area.
      </div>

      <!-- COMPARE -->
      <div v-if="context !== 'compare'" class="compare-section">
        <button type="button" class="compare-button" :aria-label="`Compare ${areaName} with another area`"
          @click="compareArea">
          <span class="compare-icon" aria-hidden="true">
            ⇄
          </span>
          <span>
            Compare this area
          </span>
        </button>
      </div>


      <!-- FOOTER -->

      <p class="area-note">
        Factor scores describe the underlying area conditions.
        Your selected factors and priorities determine the personalised Liveability Score and overall rank.
      </p>
    </div>
  </section>
</template>

<style scoped>
.selected-area-card {
  width: 350px;

  max-width: calc(100vw - 40px);

  overflow: hidden;

  border: 1px solid rgba(26, 100, 89, 0.18);

  border-radius: 14px;

  background:
    rgba(255, 255, 255, 0.98);

  box-shadow: 0 10px 30px rgba(28, 67, 61, 0.15);

  backdrop-filter: blur(10px);
}

/* COMPARE CONTEXT */
.selected-area-card--compare {
  width: 100%;
  max-width: none;
}


/* HEADER */

.area-header {
  width: 100%;

  display: grid;

  grid-template-columns:
    minmax(0, 1fr) auto auto;

  align-items: center;

  gap: 10px;

  padding: 15px;

  background: transparent;
}

.area-heading {
  min-width: 0;
}

.area-eyebrow {
  display: block;

  margin-bottom: 4px;

  color:
    var(--color-primary);

  font-size: 8px;
  font-weight: 800;

  line-height: 1.2;

  letter-spacing:
    0.14em;
}

.area-name {
  display: block;

  overflow: hidden;

  color:
    var(--color-text);

  font-size: 15px;
  font-weight: 750;

  line-height: 1.25;

  text-overflow: ellipsis;
  white-space: nowrap;
}

/* BADGES */

.area-badges {
  display: flex;
  align-items: center;
  flex-wrap: wrap;

  gap: 5px;

  margin-top: 7px;
}

.category-badge,
.recommended-badge {
  display: inline-flex;
  align-items: center;

  min-height: 20px;

  padding:
    3px 8px;

  border-radius:
    999px;

  font-size: 8px;
  font-weight: 750;
}

.category-badge--low {
  background: #fff0f0;
  color: #b85050;
}

.category-badge--medium {
  background: #fff7e7;
  color: #9a6818;
}

.category-badge--high {
  background: #eaf7f2;
  color: #25705c;
}

.category-badge--no-data {
  background: #edf1f3;
  color: #697980;
}

.recommended-badge {
  background: #f0ecff;
  color: #6b4bd1;
}


/* SCORE RING */

.header-score {
  flex-shrink: 0;

  display: grid;
  place-items: center;
}

.score-ring {
  position: relative;

  width: 62px;
  height: 62px;

  display: grid;
  place-items: center;

  border-radius: 50%;

  background:
    conic-gradient(var(--score-colour) var(--score-progress),
      #e9efed var(--score-progress));
}

.score-ring::before {
  content: '';

  position: absolute;

  inset: 5px;

  border-radius: 50%;

  background:
    rgba(255, 255, 255, 0.98);
}

.score-ring-inner {
  position: relative;

  z-index: 1;

  display: flex;
  align-items: center;
  flex-direction: column;

  line-height: 1;
}

.score-ring-inner strong {
  color:
    var(--score-colour);

  font-size: 20px;
  font-weight: 800;
}


.score-ring-inner span {
  margin-top: 3px;

  color:
    var(--color-text-secondary);

  font-size: 7px;
  font-weight: 700;
}

/* HEADER ACTIONS */

.header-actions {
  display: flex;
  align-items: center;

  gap: 3px;
}

.header-action {
  width: 28px;
  height: 28px;

  display: grid;
  place-items: center;

  padding: 0;

  border: 0;
  border-radius: 7px;

  background: transparent;

  color:
    var(--color-primary);

  font-size: 17px;
  font-weight: 700;

  cursor: pointer;
}

.header-action:hover,
.header-action:focus-visible {
  background:
    var(--color-primary-subtle,
      #edf7f4);

  outline: none;
}

.close-button {
  color:
    var(--color-text-secondary);

  font-size: 19px;
}

.close-button:hover,
.close-button:focus-visible {
  background: #fff0f0;

  color: #a33;
}

/* BODY */

.area-body {
  border-top:
    1px solid var(--color-border);
}

/* SUMMARY */

.summary-grid {
  display: grid;

  grid-template-columns:
    repeat(3,
      minmax(0, 1fr));

  border-bottom:
    1px solid var(--color-border);
}

.summary-item {
  min-width: 0;

  display: flex;
  align-items: center;
  flex-direction: column;

  gap: 5px;

  padding:
    13px 7px;

  border-right:
    1px solid var(--color-border);

  text-align: center;
}

.summary-item:last-child {
  border-right: 0;
}

.summary-item span {
  color:
    var(--color-text-secondary);

  font-size: 8px;
  line-height: 1.25;
}

.summary-item strong {
  color:
    var(--color-text);

  font-size: 11px;
  line-height: 1.25;
}

/* RECOMMENDED */

.recommended-message {
  display: flex;
  align-items: flex-start;

  gap: 10px;

  margin:
    12px 14px 0;

  padding: 11px;

  border:
    1px solid rgba(107, 75, 209, 0.15);

  border-radius: 9px;

  background:
    #f7f4ff;
}

.recommended-star {
  flex-shrink: 0;

  color:
    #6b4bd1;

  font-size: 14px;
}

.recommended-message strong {
  display: block;

  color:
    #5640a7;

  font-size: 10px;
}

.recommended-message p {
  margin:
    3px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 8px;
  line-height: 1.45;
}

/* FACTOR SCORES */

.factor-section {
  padding:
    15px 14px 16px;
}

.selected-factor-header {
  display: flex;
  align-items: flex-end;
  justify-content:
    space-between;

  gap: 16px;

  margin-bottom: 18px;
}

.selected-factor-title {
  min-width: 0;

  display: flex;
  flex-direction: column;

  gap: 4px;
}

.selected-factor-eyebrow {
  display: block;

  margin: 0;

  color:
    var(--color-primary);

  font-family: inherit;

  font-size: 8px;
  font-weight: 800;

  line-height: 1.2;

  letter-spacing: 0.12em;
}

.selected-factor-subtitle {
  display: block;

  margin: 0;

  color:
    var(--color-text);

  font-family: inherit;

  font-size: 12px;
  font-weight: 700;

  line-height: 1.3;
}

.selected-factor-scale {
  flex-shrink: 0;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-family: inherit;

  font-size: 8px;
  font-weight: 500;

  line-height: 1.2;
}

/* FACTOR LIST */

.factor-list {
  display: flex;
  flex-direction: column;

  gap: 12px;
}

.factor-row {
  display: grid;

  grid-template-columns:
    90px minmax(0, 1fr);

  align-items: center;

  gap: 12px;
}

.factor-name {
  overflow: hidden;

  color:
    var(--color-text);

  font-size: 9px;
  font-weight: 650;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.factor-score-group {
  min-width: 0;

  display: grid;

  grid-template-columns:
    minmax(0, 1fr) 48px;

  align-items: center;

  gap: 9px;
}

.score-bar {
  width: 100%;
  height: 7px;

  overflow: hidden;

  border-radius: 999px;

  background:
    #edf1f0;
}

.score-bar-fill {
  height: 100%;

  border-radius: inherit;
}

.score-bar-fill--low {
  background:
    #d96b6b;
}

.score-bar-fill--medium {
  background:
    #e1ad4f;
}

.score-bar-fill--high {
  background:
    #4b9b82;
}

.score-bar-fill--no-data {
  background:
    #d9e1e8;
}

.factor-value {
  min-width: 48px;

  text-align: right;

  font-size: 9px;
  font-weight: 750;
}

.factor-value--low {
  color:
    #b85050;
}

.factor-value--medium {
  color:
    #9a6818;
}

.factor-value--high {
  color:
    #287460;
}

.factor-value--no-data {
  color:
    var(--color-text-secondary);

  font-size: 7px;
}

/* NO DATA */

.no-data-message {
  margin:
    0 14px 14px;

  padding: 10px;

  border-radius: 8px;

  background:
    #f4f6f7;

  color:
    var(--color-text-secondary);

  font-size: 8px;
  line-height: 1.5;
}

/* COMPARE */

.compare-section {
  padding: 0 14px 14px;
}


.compare-button {
  width: 100%;
  display: flex;
  align-items: center;

  justify-content: center;
  gap: 8px;
  min-height: 38px;

  padding: 9px 14px;
  border: 1px solid rgba(26, 100, 89, 0.28);
  border-radius: 9px;

  background: #edf7f4;
  color: var(--color-primary);
  font-family: inherit;

  font-size: 10px;
  font-weight: 750;
  cursor: pointer;

  transition:
    background 0.15s ease,
    border-color 0.15s ease,
    transform 0.15s ease;
}


.compare-button:hover,
.compare-button:focus-visible {
  border-color: var(--color-primary);
  background: #e3f2ed;
  outline: none;
}


.compare-button:active {
  transform: translateY(1px);
}

.compare-icon {
  font-size: 15px;

  line-height: 1;
}


/* FOOTER */

.area-note {
  margin: 0;

  padding:
    11px 14px 13px;

  border-top:
    1px solid var(--color-border);

  color:
    var(--color-text-secondary);

  font-size: 8px;
  line-height: 1.5;
}

/* MOBILE */

@media (max-width: 700px) {
  .selected-area-card {
    width:
      min(340px,
        calc(100vw - 28px));
  }

  .selected-area-card--compare {
    width: 100%;
    max-width: none;
  }


  .area-header {
    gap: 7px;

    padding: 13px;
  }

  .score-ring {
    width: 56px;
    height: 56px;
  }

  .score-ring-inner strong {
    font-size: 18px;
  }

  .factor-row {
    grid-template-columns:
      82px minmax(0, 1fr);
  }
}
</style>
