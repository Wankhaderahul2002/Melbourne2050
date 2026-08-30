<script setup>
import RequirementSlider from './RequirementSlider.vue'

defineProps({
  population: {
    type: Number,
    required: true,
  },
  housing: {
    type: Number,
    required: true,
  },
  climate: {
    type: Number,
    required: true,
  },
})

const emit = defineEmits([
  'update:population',
  'update:housing',
  'update:climate',
])
</script>

<template>
  <section class="requirements-panel">
    <div class="panel-heading">
      <div>
        <p class="eyebrow">YOUR REQUIREMENTS</p>

        <span class="panel-description">
          Higher values set a stricter minimum. Blue/green areas meet more of
          your needs.
        </span>
      </div>

      <button type="button" class="reset-button" @click="
        emit('update:population', 3);
      emit('update:housing', 3);
      emit('update:climate', 3)
        ">
        Reset requirements
      </button>
    </div>

    <div class="sliders">
      <RequirementSlider :model-value="population" label="Population"
        @update:model-value="emit('update:population', $event)" />

      <RequirementSlider :model-value="housing" label="Housing" @update:model-value="emit('update:housing', $event)" />

      <RequirementSlider :model-value="climate" label="Climate" @update:model-value="emit('update:climate', $event)" />
    </div>
  </section>
</template>

<style scoped>
.requirements-panel {
  width: 100%;
}

.panel-heading {
  margin-bottom: 26px;

  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 18px;
}

.eyebrow {
  margin: 0 0 5px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.panel-description {
  display: block;
  max-width: 220px;

  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.5;
}

.reset-button {
  flex-shrink: 0;

  padding: 8px 10px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);

  background: transparent;
  color: var(--color-text-secondary);

  font-size: 10px;
}

.reset-button:hover,
.reset-button:focus-visible {
  color: var(--color-primary);
  border-color: var(--color-primary);
}

@media (max-width: 420px) {
  .panel-heading {
    align-items: flex-start;
    flex-direction: column;
  }
}

.sliders {
  display: flex;
  flex-direction: column;
  gap: 34px;
}
</style>
