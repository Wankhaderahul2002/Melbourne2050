<script setup>
defineProps({
  population: {
    type: [String, Number],
    default: '—',
  },

  housing: {
    type: [String, Number],
    default: '—',
  },

  climate: {
    type: [String, Number],
    default: '—',
  },
})
</script>

<template>
  <div class="projection-summary">
    <!-- <article class="projection-card">
      <span>Population</span>
      <strong>{{ population }}</strong>
    </article>

    <article class="projection-card">
      <span>Housing</span>
      <strong>{{ housing }}</strong>
    </article>

    <article class="projection-card">
      <span>Climate</span>
      <strong>{{ climate }}</strong>
    </article> -->
  </div>
</template>

<style scoped>
.projection-summary {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;

  margin-top: 20px;
}

.projection-card {
  min-width: 0;
  padding: 12px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);

  background: var(--color-surface);
}

.projection-card span {
  display: block;
  margin-bottom: 6px;

  color: var(--color-text-secondary);
  font-size: 9px;
}

.projection-card strong {
  color: var(--color-text);
  font-size: 12px;
  font-weight: 700;
}

@media (max-width: 480px) {
  .projection-summary {
    gap: 6px;
  }

  .projection-card {
    padding: 10px 8px;
  }

  .projection-card span {
    font-size: 8px;
  }

  .projection-card strong {
    font-size: 11px;
  }
}
</style>
