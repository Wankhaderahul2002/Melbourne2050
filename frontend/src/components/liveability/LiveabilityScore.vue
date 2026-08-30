<script setup>
defineProps({
  score: {
    type: Number,
    default: 0,
  },
  label: {
    type: String,
    default: 'Liveability score',
  },
  areaName: {
    type: String,
    default: '',
  },
})
</script>

<template>
  <section class="score-card">
    <div class="score-heading">
      <p class="score-label">
        PERSONAL FIT
      </p>

      <h3>Liveability Score</h3>
    </div>

    <!-- No suburb selected yet -->
    <div v-if="!areaName" class="empty-state">
      <span class="empty-icon" aria-hidden="true"></span>

      <p>
        Select an area on the map to see how well it meets your requirements.
      </p>
    </div>

    <!-- Suburb selected -->
    <div v-else class="score-result">
      <div>
        <p class="area-label">Selected area</p>
        <h4>{{ areaName }}</h4>
      </div>

      <div class="score-value">
        <strong>{{ Math.round(score) }}</strong>
        <span>/100</span>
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
  margin-bottom: 18px;
}

.score-label,
.area-label {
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

.score-result {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.score-result h4 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 20px;
}

.score-value {
  flex-shrink: 0;

  display: flex;
  align-items: baseline;
  gap: 4px;

  color: var(--color-primary);
}

.score-value strong {
  font-family: var(--font-display);
  font-size: 34px;
  line-height: 1;
}

.score-value span {
  color: var(--color-text-secondary);
  font-size: 13px;
}
</style>
