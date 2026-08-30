<script setup>
defineProps({
  type: {
    type: String,
    default: 'loading',
    validator: (value) => ['loading', 'error'].includes(value),
  },

  message: {
    type: String,
    default: '',
  },
})

defineEmits(['retry'])
</script>

<template>
  <div
    class="state-screen"
    :role="type === 'error' ? 'alert' : 'status'"
    :aria-live="type === 'error' ? 'assertive' : 'polite'"
  >
    <p v-if="type === 'loading'">
      {{ message || 'Loading…' }}
    </p>

    <template v-else>
      <p>
        {{ message || 'Something went wrong.' }}
      </p>

      <button type="button" @click="$emit('retry')">
        Try Again
      </button>
    </template>
  </div>
</template>

<style scoped>
.state-screen {
  min-height: 70vh;
  padding: 40px;

  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 18px;

  color: var(--color-text-secondary);
  text-align: center;
}

.state-screen p {
  margin: 0;
}

.state-screen button {
  padding: 11px 20px;

  border: 0;
  border-radius: var(--radius-sm);

  background: var(--color-primary);
  color: var(--color-bg);

  font-weight: 700;

  transition:
    background 0.2s ease,
    transform 0.2s ease;
}

.state-screen button:hover {
  background: var(--color-primary-hover);
  transform: translateY(-1px);
}

.state-screen button:focus-visible {
  outline: 2px solid var(--color-text);
  outline-offset: 3px;
}
</style>
