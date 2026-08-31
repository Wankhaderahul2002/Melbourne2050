<script setup>
import { computed } from 'vue'

const props = defineProps({
  score: {
    type: Number,
    default: 0,
  },

  areaName: {
    type: String,
    default: '',
  },

  year: {
    type: Number,
    default: 2026,
  },

  populationScore: {
    type: Number,
    default: 0,
  },

  housingScore: {
    type: Number,
    default: 0,
  },

  climateScore: {
    type: Number,
    default: 0,
  },
})

function getScoreCategory(score) {
  if (score >= 85) {
    return {
      label: 'Recommended',
      color: '#8b5cf6',
    }
  }

  if (score >= 65) {
    return {
      label: 'High',
      color: '#2f8f7b',
    }
  }

  if (score >= 40) {
    return {
      label: 'Medium',
      color: '#d99a2b',
    }
  }

  return {
    label: 'Low',
    color: '#b84a4a',
  }
}

const overallCategory = computed(() =>
  getScoreCategory(props.score),
)

const scoreRingStyle = computed(() => ({
  background: `conic-gradient(
    ${overallCategory.value.color} ${Math.min(Math.max(props.score, 0), 100) * 3.6}deg,
    #162b3b 0deg
  )`,
}))

function barStyle(score) {
  const category = getScoreCategory(score)

  return {
    width: `${Math.min(Math.max(score, 0), 100)}%`,
    background: category.color,
  }
}

function formatScore(score) {
  return Number.isInteger(score)
    ? score
    : score.toFixed(1)
}
</script>

<template>
  <section class="score-card">
    <div class="score-heading">
      <p class="score-label">
        PERSONAL FIT
      </p>

      <h3>Liveability Score</h3>
    </div>

    <!-- No suburb selected -->
    <div v-if="!areaName" class="empty-state">
      <span class="empty-icon" aria-hidden="true" />

      <p>
        Select an area on the map to see how well it meets your requirements.
      </p>
    </div>

    <!-- Selected suburb -->
    <div v-else class="score-content">
      <div class="score-overview">
        <div class="score-ring" :style="scoreRingStyle">
          <div class="score-ring-inner">
            <strong>{{ Math.round(score) }}</strong>
            <span>/ 100</span>
          </div>
        </div>

        <div class="area-details">
          <h4>{{ areaName }}</h4>

          <span class="active-year">
            Active year · {{ year }}
          </span>

          <span class="score-category" :style="{
            color: overallCategory.color,
            borderColor: overallCategory.color,
          }">
            {{ overallCategory.label }}
          </span>
        </div>
      </div>

      <div class="factor-list">
        <div class="factor">
          <div class="factor-heading">
            <span>Population match</span>

            <strong>
              {{ formatScore(populationScore) }} / 100
            </strong>
          </div>

          <div class="factor-track">
            <div class="factor-fill" :style="barStyle(populationScore)" />
          </div>
        </div>

        <div class="factor">
          <div class="factor-heading">
            <span>Housing match</span>

            <strong>
              {{ formatScore(housingScore) }} / 100
            </strong>
          </div>

          <div class="factor-track">
            <div class="factor-fill" :style="barStyle(housingScore)" />
          </div>
        </div>

        <div class="factor">
          <div class="factor-heading">
            <span>Climate match</span>

            <strong>
              {{ formatScore(climateScore) }} / 100
            </strong>
          </div>

          <div class="factor-track">
            <div class="factor-fill" :style="barStyle(climateScore)" />
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.score-card {
  padding: 22px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);

  background: var(--color-surface);
}

.score-heading {
  margin-bottom: 20px;
}

.score-label {
  margin: 0 0 5px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.score-heading h3 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 23px;
  line-height: 1.2;
}

.empty-state {
  min-height: 105px;
  padding: 20px;

  display: flex;
  align-items: center;
  gap: 16px;

  border: 1px dashed var(--color-border);
  border-radius: var(--radius-sm);
}

.empty-state p {
  margin: 0;

  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

.empty-icon {
  width: 26px;
  height: 26px;
  flex-shrink: 0;

  border: 2px solid var(--color-primary);
  border-radius: 50%;

  position: relative;
}

.empty-icon::after {
  content: "";
  position: absolute;
  inset: 5px;

  border: 1px solid var(--color-primary);
  border-radius: 50%;
}

.score-content {
  width: 100%;
}

.score-overview {
  display: flex;
  align-items: center;
  gap: 18px;

  margin-bottom: 24px;
}

.score-ring {
  width: 82px;
  height: 82px;

  flex-shrink: 0;

  padding: 6px;

  border-radius: 50%;
}

.score-ring-inner {
  width: 100%;
  height: 100%;

  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;

  border-radius: 50%;

  background: var(--color-surface);
}

.score-ring-inner strong {
  color: var(--color-text);

  font-family: var(--font-display);
  font-size: 25px;
  line-height: 1;
}

.score-ring-inner span {
  margin-top: 4px;

  color: var(--color-text-secondary);
  font-size: 8px;
}

/* Area information */

.area-details {
  min-width: 0;

  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.area-details h4 {
  margin: 0 0 4px;

  color: var(--color-text);

  font-family: var(--font-display);
  font-size: 18px;
  line-height: 1.2;
}

.active-year {
  margin-bottom: 9px;

  color: var(--color-text-secondary);
  font-size: 10px;
}

.score-category {
  padding: 3px 7px;

  border: 1px solid;
  border-radius: 999px;

  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.05em;
  text-transform: uppercase;
}

/* Factor scores */

.factor-list {
  display: flex;
  flex-direction: column;
  gap: 13px;
}

.factor-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;

  margin-bottom: 6px;

  font-size: 10px;
}

.factor-heading span {
  color: var(--color-text-secondary);
}

.factor-heading strong {
  color: var(--color-text);

  font-size: 10px;
  font-weight: 700;
  white-space: nowrap;
}

.factor-track {
  width: 100%;
  height: 4px;

  overflow: hidden;

  border-radius: 999px;

  background: #162b3b;
}

.factor-fill {
  height: 100%;

  border-radius: inherit;

  transition:
    width 0.25s ease,
    background 0.25s ease;
}

@media (max-width: 380px) {
  .score-overview {
    align-items: flex-start;
  }

  .score-ring {
    width: 72px;
    height: 72px;
  }

  .score-ring-inner strong {
    font-size: 22px;
  }
}
</style>
