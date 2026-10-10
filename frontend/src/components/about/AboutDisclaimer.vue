<script setup>
defineProps({
  data: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section v-if="data.text" class="disclaimer-section">
    <div class="disclaimer-container">
      <div class="disclaimer">
        <span class="disclaimer-icon" aria-hidden="true">
          i
        </span>
        <p>
          {{ data.text }}
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.disclaimer-section {
  padding: 26px 24px 34px;
  background: #f7faf9;
}

.disclaimer-container {
  width: min(1180px, 100%);
  margin: 0 auto;
}

.disclaimer {
  max-width: 900px;
  margin: 0 auto;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  color: var(--color-text-secondary);
}

.disclaimer-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 1px solid var(--color-border);
  border-radius: 50%;
  color: var(--color-primary);

  font-family: Georgia, serif;
  font-size: 10px;
  font-weight: 700;
}

.disclaimer p {
  margin: 1px 0 0;
  font-size: 9px;
  line-height: 1.6;
}

@media (max-width: 600px) {
  .disclaimer-section {
    padding: 24px 16px 30px;
  }
}
</style>
