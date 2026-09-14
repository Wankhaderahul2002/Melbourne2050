<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  factors: {
    type: Array,
    required: true,
  },

  priorities: {
    type: Object,
    required: true,
  },

  activeFactors: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['update:priorities',])

const expanded = ref(false)

const priorityLabels = {
  1: 'Very low',
  2: 'Low',
  3: 'Moderate',
  4: 'High',
  5: 'Very high',
}

const activeFactorSet = computed(() => new Set(props.activeFactors),)

function isActive(key) {
  return activeFactorSet.value.has(key)
}

function getPriority(factor) {
  return (props.priorities?.[factor.key] ?? factor.priority?.default ?? 3)
}

function updatePriority(factor, value,) {
  if (!isActive(factor.key)) {
    return
  }

  emit('update:priorities', {
    ...props.priorities,
    [factor.key]: Number(value),
  })
}

function resetPriorities() {
  const reset = {}

  for (const factor of props.factors) {
    reset[factor.key] = factor.priority?.default ?? 3
  }

  emit('update:priorities', reset,)
}
</script>

<template>
  <section class="calculator" :class="{ 'calculator--expanded': expanded, }">
    <!-- Header -->
    <button type="button" class="calculator-header" :aria-expanded="expanded" @click="expanded = !expanded">
      <div class="calculator-header-main">
        <strong>
          Liveability Calculator
        </strong>

        <div class="score-legend">
          <span class="legend-item">
            <i class="legend-dot low" />
            Low
            <small>0–45</small>
          </span>

          <span class="legend-item">
            <i class="legend-dot medium" />
            Medium
            <small>46–75</small>
          </span>

          <span class="legend-item">
            <i class="legend-dot high" />
            High
            <small>76–100</small>
          </span>

          <span class="legend-item">
            <i class="legend-dot no-data" />
            No Data
          </span>
        </div>
      </div>

      <span class="chevron" aria-hidden="true">
        {{ expanded ? '⌃' : '⌄' }}
      </span>
    </button>

    <!-- Expanded calculator -->
    <div v-if="expanded" class="calculator-body">
      <div class="calculator-intro">
        <div>
          <p class="eyebrow">
            YOUR PRIORITIES
          </p>

          <h3>
            Adjust selected factors
          </h3>
        </div>

        <button type="button" class="reset-button" @click="resetPriorities">
          Reset all
        </button>
      </div>

      <p class="description">
        Use the factor cards above to include or exclude factors.
        Set every selected factor from 1 (Very low) to 5 (Very high).
        The map and Top 5 update immediately.
      </p>

      <div class="factor-list">
        <article v-for="(factor, index) in factors" :key="factor.key" class="factor-row"
          :class="{ 'factor-row--inactive': !isActive(factor.key), }">
          <div class="factor-row-top">
            <div class="factor-name">
              <span class="factor-number">
                {{ index + 1 }}.
              </span>

              <strong>
                {{ factor.label }}
              </strong>
            </div>

            <div v-if="isActive(factor.key)" class="priority-status">
              <strong>
                {{ getPriority(factor) }}/5
              </strong>

              <span>
                {{ priorityLabels[getPriority(factor)] }}
              </span>
            </div>

            <span v-else class="not-selected">
              Not selected
            </span>
          </div>

          <p v-if="!isActive(factor.key)" class="excluded-text">
            Excluded from calculation
          </p>

          <div class="slider-row" :class="{ 'slider-row--disabled': !isActive(factor.key), }">
            <input type="range" :min="factor.priority?.min ?? 1" :max="factor.priority?.max ?? 5" step="1"
              :value="getPriority(factor)" :disabled="!isActive(factor.key)" :aria-label="`${factor.label} priority`"
              :aria-valuetext="priorityLabels[getPriority(factor)]"
              @input=" updatePriority(factor, $event.target.value,)" />

            <div v-if="isActive(factor.key)" class="slider-scale" aria-hidden="true">
              <span>1</span>
              <span>2</span>
              <span>3</span>
              <span>4</span>
              <span>5</span>
            </div>
          </div>
        </article>
      </div>

      <div class="calculator-note">
        Priority changes influence your Liveability Score; they do not change an area's underlying factor data.
      </div>

    </div>
  </section>
</template>

<style scoped>
.calculator {
  width: 394px;
  max-width:
    calc(100vw - 48px);

  overflow: hidden;

  border:
    1px solid rgba(24, 91, 82, 0.18);
  border-radius: 14px;

  background:
    rgba(255, 255, 255, 0.96);

  box-shadow:
    0 10px 30px rgba(28, 67, 61, 0.14);

  backdrop-filter: blur(10px);
}

.calculator-header {
  width: 100%;

  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;

  padding: 15px 16px;

  border: 0;

  background: transparent;
  color: var(--color-text);

  text-align: left;
  cursor: pointer;
}

.calculator-header-main {
  min-width: 0;
}

.calculator-header strong {
  display: block;

  font-size: 15px;
  font-weight: 700;
}

.chevron {
  flex-shrink: 0;

  color: var(--color-primary);
  font-size: 17px;
  font-weight: 700;
}

.score-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px 9px;

  margin-top: 10px;
}

.legend-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;

  color:
    var(--color-text-secondary);

  font-size: 9px;
  font-weight: 600;
}

.legend-item small {
  color:
    var(--color-text-secondary);

  font-size: 8px;
  font-weight: 500;
}

.legend-dot {
  width: 9px;
  height: 9px;

  display: inline-block;

  border-radius: 3px;
}

.legend-dot.low {
  background: #d96b6b;
}

.legend-dot.medium {
  background: #e1ad4f;
}

.legend-dot.high {
  background: #4b9b82;
}

.legend-dot.no-data {
  background: #d9e1e8;
}

/* Expanded body */

.calculator-body {
  max-height: none;
  overflow: visible;
}

.calculator-intro {
  display: flex;
  align-items: flex-start;
  justify-content:
    space-between;
  gap: 16px;

  padding:
    18px 16px 8px;
}

.eyebrow {
  margin: 0 0 4px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.14em;
}

.calculator-intro h3 {
  margin: 0;

  color: var(--color-text);
  font-size: 18px;
  line-height: 1.25;
}

.reset-button {
  flex-shrink: 0;

  padding: 8px 12px;

  border: 1px solid var(--color-border);
  border-radius: 9px;

  background: #ffffff;
  color: var(--color-primary);

  font-size: 11px;
  font-weight: 700;

  cursor: pointer;
}

.reset-button:hover,
.reset-button:focus-visible {
  border-color: var(--color-primary);
}

.description {
  margin: 0;

  padding: 0 16px 14px;

  color: var(--color-text-secondary);

  font-size: 11px;
  line-height: 1.55;
}

/* Factor rows */

.factor-list {
  display: flex;
  flex-direction: column;

  padding: 0 12px 12px;

  gap: 8px;
}

.factor-row {
  padding: 13px 12px;

  border: 1px solid rgba(24, 91, 82, 0.13);
  border-radius: 10px;

  background:
    rgba(244, 250, 248, 0.88);
}

.factor-row--inactive {
  background: #f2f4f3;
  opacity: 0.7;
}

.factor-row-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

.factor-name {
  display: flex;
  align-items: center;
  gap: 5px;

  min-width: 0;

  color: var(--color-text);
}

.factor-number {
  color: var(--color-text-secondary);

  font-size: 12px;
  font-weight: 700;
}

.factor-name strong {
  font-size: 13px;
}

.priority-status {
  flex-shrink: 0;

  display: flex;
  align-items: flex-end;
  flex-direction: column;
  gap: 1px;
}

.priority-status strong {
  color: var(--color-primary);
  font-size: 11px;
}

.priority-status span {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.not-selected {
  flex-shrink: 0;

  color: var(--color-text-secondary);

  font-size: 9px;
  font-weight: 700;
}

.excluded-text {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  font-size: 9px;
}

/* Slider */

.slider-row {
  margin-top: 12px;
}

.slider-row input {
  width: 100%;

  accent-color: var(--color-primary);

  cursor: pointer;
}

.slider-row--disabled input {
  cursor: not-allowed;
}

.slider-scale {
  display: flex;
  justify-content: space-between;

  margin-top: 2px;

  padding: 0 2px;

  color: var(--color-text-secondary);

  font-size: 8px;
}

/* Footer */

.calculator-note {
  margin: 0 12px 10px;

  padding: 11px 12px;

  border-radius: 9px;

  background: var(--color-primary-subtle, #edf7f4);

  color: var(--color-text-secondary);

  font-size: 10px;
  line-height: 1.5;
}

.scroll-hint {
  padding: 0 16px 15px;

  color: var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  text-align: center;
}

@media (max-width: 700px) {
  .calculator {
    width:
      min(360px, calc(100vw - 28px));
  }

  .calculator-body {
    max-height: none;
    overflow: visible;
  }
}
</style>
