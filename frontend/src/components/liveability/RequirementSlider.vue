<script setup>
import { computed } from 'vue'

const props = defineProps({
  label: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: '',
  },
  modelValue: {
    type: Number,
    required: true,
  },
  min: {
    type: Number,
    default: 1,
  },
  max: {
    type: Number,
    default: 5,
  },
  step: {
    type: Number,
    default: 1,
  },
})

const levelLabel = computed(() => {
  const labels = {
    1: 'Very low',
    2: 'Low',
    3: 'Moderate',
    4: 'High',
    5: 'Very high',
  }

  return labels[props.modelValue] || ''
})

const emit = defineEmits(['update:modelValue'])

function updateValue(event) {
  emit('update:modelValue', Number(event.target.value))
}
</script>

<template>
  <div class="requirement-slider">
    <div class="slider-header">
      <div>
        <label class="slider-label">
          {{ label }}
        </label>

        <p class="slider-description">
          {{ levelLabel }}
        </p>
      </div>

      <span class="slider-value">
        {{ modelValue }}
      </span>
    </div>

    <input class="slider-input" type="range" :min="min" :max="max" :step="step" :value="modelValue" :aria-label="label"
      @input="updateValue" />

    <div class="slider-scale" aria-hidden="true">
      <span>1</span>
      <span>2</span>
      <span>3</span>
      <span>4</span>
      <span>5</span>
    </div>
  </div>
</template>

<style scoped>
.requirement-slider {
  width: 100%;
}

.slider-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
}

.slider-label {
  color: var(--color-text);
  font-size: 14px;
  font-weight: 700;
}

.slider-description {
  margin: 5px 0 0;

  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
}

.slider-value {
  min-width: 38px;
  padding: 4px 8px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);

  color: var(--color-primary);
  text-align: center;
  font-size: 12px;
  font-weight: 700;
}

.slider-input {
  width: 100%;
  margin: 18px 0 7px;

  accent-color: var(--color-primary);
  cursor: pointer;
}

.slider-input:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 4px;
}

.slider-scale {
  display: flex;
  justify-content: space-between;

  color: var(--color-muted);
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
}
</style>
