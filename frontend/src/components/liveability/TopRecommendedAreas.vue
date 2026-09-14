<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  areas: {
    type: Array,
    default: () => [],
  },

  year: {
    type: Number,
    required: true,
  },

  selectedArea: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['area-selected',])

const expanded = ref(false)

const recommendedAreas = computed(() =>
  props.areas
    .filter((area) =>
      area.is_recommended &&
      area.rank !== null &&
      area.rank !== undefined,
    ).sort(
      (a, b) => Number(a.rank) - Number(b.rank),
    ),
)

function getCategory(score) {
  if (score === null || score === undefined || !Number.isFinite(Number(score))) {
    return {
      key: 'no-data',
      label: 'No Data',
    }
  }

  const value = Number(score)

  if (value >= 76) {
    return {
      key: 'high',
      label: 'High',
    }
  }

  if (value >= 46) {
    return {
      key: 'medium',
      label: 'Medium',
    }
  }

  return {
    key: 'low',
    label: 'Low',
  }
}

function isSelected(area) {
  const selectedCode = String(props.selectedArea?.sa2_code ?? props.selectedArea?.sa2Code ?? '',)

  return (selectedCode !== '' && selectedCode === String(area.sa2_code))
}

function selectArea(area) {
  emit('area-selected', area)
}
</script>

<template>
  <section class="ranking-card" :class="{ 'ranking-card--expanded': expanded, }">

    <button type="button" class="ranking-header" :aria-expanded="expanded" @click="expanded = !expanded">
      <div class="ranking-heading">
        <div class="ranking-icon">
          ★
        </div>

        <div>
          <strong>
            Top 5 Recommended Areas
          </strong>

          <span>
            Based on your priorities
          </span>
        </div>
      </div>

      <span class="chevron" aria-hidden="true">
        {{ expanded ? '⌃' : '⌄' }}
      </span>
    </button>

    <!-- EXPANDED -->

    <div v-if="expanded" class="ranking-body">
      <div class="ranking-context">
        <span>
          {{ year === 2026 ? 'Current conditions · 2026' : `Projection · ${year}` }}
        </span>

        <small>
          Ranked by Liveability Score. Score ties favour the area closest to Melbourne CBD.
        </small>
      </div>

      <div v-if="recommendedAreas.length > 0" class="ranking-list">
        <button v-for="area in recommendedAreas" :key="area.sa2_code" type="button" class="ranking-item"
          :class="{ 'ranking-item--selected': isSelected(area), }" @click="selectArea(area)">
          <div class="rank-number">
            {{ area.rank }}
          </div>

          <div class="area-main">
            <strong>
              {{ area.name }}
            </strong>

            <span>
              {{ area.km_from_cbd ?? '—' }}
              km from CBD
            </span>
          </div>

          <div class="score-column">
            <strong>
              {{ area.liveability_score ?? '—' }}
            </strong>

            <span :class="`category ${getCategory(area.liveability_score,).key}`">
              {{ getCategory(area.liveability_score,).label }}
            </span>
          </div>
        </button>
      </div>

      <div v-else class="ranking-empty">
        <strong>
          No recommended areas available
        </strong>

        <span>
          Select at least one factor and ensure liveability data is available.
        </span>
      </div>

      <p class="ranking-note">
        Recommended identifies the five highest-ranked eligible areas. It is not a separate score category.
      </p>
    </div>
  </section>
</template>

<style scoped>
.ranking-card {
  width: 330px;
  max-width: calc(100vw - 40px);

  overflow: hidden;

  border: 1px solid rgba(26, 100, 89, 0.18);

  border-radius: 14px;

  background: rgba(255, 255, 255, 0.97);

  box-shadow: 0 10px 30px rgba(28, 67, 61, 0.14);

  backdrop-filter: blur(10px);
}

.ranking-header {
  width: 100%;

  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;

  padding: 14px 15px;

  border: 0;

  background: transparent;
  color: var(--color-text);

  text-align: left;

  cursor: pointer;
}

.ranking-heading {
  display: flex;
  align-items: center;
  gap: 10px;

  min-width: 0;
}

.ranking-icon {
  width: 32px;
  height: 32px;

  flex-shrink: 0;

  display: grid;
  place-items: center;

  border-radius: 9px;

  background: #f0ecff;
  color: #6b4bd1;

  font-size: 14px;
}

.ranking-heading>div:last-child {
  min-width: 0;
}

.ranking-heading strong {
  display: block;

  color: var(--color-text);

  font-size: 13px;
  font-weight: 700;
}

.ranking-heading span {
  display: block;

  margin-top: 2px;

  color: var(--color-text-secondary);

  font-size: 9px;
}

.chevron {
  flex-shrink: 0;

  color: var(--color-primary);

  font-size: 16px;
  font-weight: 700;
}

.ranking-body {
  border-top: 1px solid var(--color-border);
}

.ranking-context {
  display: flex;
  flex-direction: column;
  gap: 3px;

  padding: 12px 14px;

  background: var(--color-primary-subtle, #edf7f4);
}

.ranking-context span {
  color: var(--color-primary);

  font-size: 10px;
  font-weight: 700;
}

.ranking-context small {
  color: var(--color-text-secondary);

  font-size: 9px;
  line-height: 1.4;
}

.ranking-list {
  display: flex;
  flex-direction: column;

  padding: 8px;
}

.ranking-item {
  width: 100%;

  display: grid;

  grid-template-columns: 32px minmax(0, 1fr) auto;

  align-items: center;

  gap: 9px;

  padding: 10px;

  border: 1px solid transparent;
  border-radius: 9px;

  background: transparent;

  text-align: left;

  cursor: pointer;
}

.ranking-item:hover,
.ranking-item:focus-visible {
  background:
    var(--color-primary-subtle, #edf7f4);
}

.ranking-item--selected {
  border-color: var(--color-primary);

  background: var(--color-primary-subtle, #edf7f4);
}

.rank-number {
  width: 28px;
  height: 28px;

  display: grid;
  place-items: center;

  border-radius: 8px;

  background: #f0ecff;
  color: #6b4bd1;

  font-size: 11px;
  font-weight: 800;
}

.area-main {
  min-width: 0;
}

.area-main strong {
  display: block;

  overflow: hidden;

  color: var(--color-text);

  font-size: 11px;

  text-overflow: ellipsis;
  white-space: nowrap;
}

.area-main span {
  display: block;

  margin-top: 2px;

  color: var(--color-text-secondary);

  font-size: 8px;
}

.score-column {
  display: flex;
  align-items: flex-end;
  flex-direction: column;

  flex-shrink: 0;
}

.score-column>strong {
  color: var(--color-text);

  font-size: 14px;
}

.category {
  margin-top: 1px;

  font-size: 8px;
  font-weight: 700;
}

.category.low {
  color: #c55a5a;
}

.category.medium {
  color: #b7791f;
}

.category.high {
  color: #287460;
}

.category.no-data {
  color: var(--color-text-secondary);
}

.ranking-empty {
  display: flex;
  align-items: center;
  flex-direction: column;
  gap: 5px;

  padding: 24px 18px;

  text-align: center;
}

.ranking-empty strong {
  color: var(--color-text);

  font-size: 12px;
}

.ranking-empty span {
  color: var(--color-text-secondary);

  font-size: 10px;
  line-height: 1.5;
}

.ranking-note {
  margin: 0;

  padding: 10px 14px 13px;

  border-top: 1px solid var(--color-border);

  color: var(--color-text-secondary);

  font-size: 9px;
  line-height: 1.45;
}

@media (max-width: 700px) {
  .ranking-card {
    width: min(320px, calc(100vw - 28px));
  }
}
</style>
