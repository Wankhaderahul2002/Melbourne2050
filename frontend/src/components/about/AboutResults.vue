<script setup>
defineProps({
  data: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section id="results" class="results-section" aria-labelledby="results-heading">
    <div class="results-container">

      <div class="results-intro">
        <span class="eyebrow">
          Understanding the results
        </span>

        <h2 id="results-heading">
          {{ data.title }}
        </h2>

        <p>
          The results are designed to help you compare options,
          not declare one area universally better than another.
        </p>
      </div>

      <div v-if="Array.isArray(data.items) && data.items.length" class="results-grid">
        <article v-for="(item, index) in data.items" :key="item.key ?? index" class="result-card">
          <div class="card-top">
            <span class="card-number">
              {{ String(index + 1).padStart(2, '0') }}
            </span>

            <span class="card-marker" aria-hidden="true" />
          </div>

          <h3>
            {{ item.title }}
          </h3>

          <p>
            {{ item.description }}
          </p>
        </article>
      </div>

      <div v-else class="empty-state">
        Result guidance is currently unavailable.
      </div>
    </div>
  </section>
</template>

<style scoped>
.results-section {
  scroll-margin-top: 165px;
  padding: 96px 24px;
  background: #f4f7f5;
}

.results-container {
  width: min(1220px, 100%);
  margin: 0 auto;
}

.results-intro {
  max-width: 760px;
  margin-bottom: 46px;
}

.eyebrow {
  display: inline-block;
  margin-bottom: 18px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

h2 {
  max-width: 720px;
  margin: 0 0 18px;
  color: var(--color-text);
  font-size: clamp(34px, 4vw, 52px);
  font-weight: 760;
  line-height: 1.08;
  letter-spacing: -0.04em;
}

.results-intro>p {
  max-width: 660px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.75;
}

.results-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

.result-card {
  min-width: 0;
  padding: 30px 32px 34px;
  border-right: 1px solid var(--color-border);
}

.result-card:first-child {
  padding-left: 0;
}

.result-card:last-child {
  padding-right: 0;
  border-right: 0;
}

.card-top {
  min-height: 32px;
  margin-bottom: 46px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
}

.card-number {
  color: var(--color-primary);
  font-size: 9px;
  font-weight: 800;
}

.card-marker {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--color-primary);
}

.result-card h3 {
  max-width: 290px;
  margin: 0 0 14px;
  color: var(--color-text);
  font-size: 20px;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.025em;
}

.result-card p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.75;
}

.empty-state {
  padding: 24px;
  border: 1px dashed var(--color-border);
  border-radius: 12px;
  color: var(--color-text-secondary);
  font-size: 11px;
  text-align: center;
}

@media (max-width: 900px) {
  .results-section {
    padding: 76px 24px;
  }

  .results-grid {
    grid-template-columns: 1fr;
  }

  .result-card,
  .result-card:first-child,
  .result-card:last-child {
    padding: 26px 0;
    border-right: 0;
    border-bottom: 1px solid var(--color-border);
  }

  .result-card:last-child {
    border-bottom: 0;
  }

  .card-top {
    margin-bottom: 18px;
  }

  .result-card h3 {
    max-width: 520px;
  }
}

@media (max-width: 600px) {
  .results-section {
    scroll-margin-top: 220px;
    padding: 60px 16px;
  }

  .results-intro {
    margin-bottom: 34px;
  }

  h2 {
    font-size: 36px;
  }

  .results-intro>p {
    font-size: 13px;
  }
}
</style>
