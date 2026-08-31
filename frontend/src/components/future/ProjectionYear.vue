<script setup>
defineProps({
  modelValue: {
    type: Number,
    required: true,
  },
})

const emit = defineEmits(['update:modelValue'])

const years = [2027, 2032, 2037, 2042, 2047, 2052]

function updateYear(event) {
  emit('update:modelValue', Number(event.target.value))
}
</script>

<template>
  <section class="projection-year">
    <div class="year-heading">
      <div>
        <p>PROJECTION YEAR</p>
        <h2>{{ modelValue }}</h2>
      </div>

      <span>2026–2050</span>
    </div>

    <input class="year-slider" type="range" min="0" :max="years.length - 1" step="1" :value="years.indexOf(modelValue)"
      aria-label="Projection year" @input="updateYear({ target: { value: years[$event.target.value] } })" />

    <div class="year-scale" aria-hidden="true">
      <span v-for="year in years" :key="year" :class="{ active: year === modelValue }">
        {{ year }}
      </span>
    </div>
  </section>
</template>

<style scoped>
.projection-year {
  width: 100%;
}

.year-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;

  margin-bottom: 22px;
}

.year-heading p {
  margin: 0 0 6px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.year-heading h2 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 34px;
  line-height: 1;
}

.year-heading>span {
  color: var(--color-text-secondary);
  font-size: 11px;
}

.year-slider {
  width: 100%;
  margin: 0;

  accent-color: var(--color-primary);
  cursor: pointer;
}

.year-slider:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 4px;
}

.year-scale {
  display: flex;
  justify-content: space-between;

  margin-top: 8px;

  color: var(--color-muted);
  font-size: 9px;
}

.year-scale .active {
  color: var(--color-primary);
  font-weight: 700;
}
</style>
