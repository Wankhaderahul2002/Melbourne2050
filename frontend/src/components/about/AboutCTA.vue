<script setup>
import { RouterLink } from 'vue-router'

defineProps({
  data: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section class="cta-section" aria-labelledby="cta-heading">
    <div class="cta-container">

      <div class="cta-copy">
        <span v-if="data.eyebrow" class="eyebrow">
          {{ data.eyebrow }}
        </span>

        <h2 id="cta-heading">
          {{ data.heading }}
        </h2>

        <p v-if="data.description" class="cta-description">
          {{ data.description }}
        </p>
      </div>

      <div class="cta-actions">
        <RouterLink v-if="data.primary_action" :to="data.primary_action.path" class="primary-action">
          {{ data.primary_action.label }}
          <span aria-hidden="true">
            ↗
          </span>
        </RouterLink>

        <RouterLink v-if="data.secondary_action" :to="data.secondary_action.path" class="secondary-action">
          {{ data.secondary_action.label }}

          <span aria-hidden="true">
            →
          </span>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.cta-section {
  padding: 84px 24px;
  background: #e9f2ef;
}

.cta-container {
  width: min(1220px, 100%);
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(260px, 320px);
  gap: 70px;
  align-items: center;
}

.cta-copy {
  max-width: 700px;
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
  max-width: 650px;
  margin: 0 0 18px;
  color: var(--color-text);
  font-size: clamp(38px, 4.5vw, 58px);
  font-weight: 780;
  line-height: 1.04;
  letter-spacing: -0.045em;
}


.cta-description {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  line-height: 1.7;
}

.cta-actions {
  display: flex;
  flex-direction: column;
  gap: 10px;
}


.primary-action,
.secondary-action {
  min-height: 52px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
  padding: 0 18px;
  border-radius: 8px;
  font-size: 11px;
  font-weight: 750;
  text-decoration: none;

  transition:
    transform var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast);
}


.primary-action {
  border: 1px solid var(--color-primary);
  background: var(--color-primary);
  color: #ffffff;
}


.primary-action:hover {
  transform: translateY(-1px);
}


.secondary-action {
  border: 1px solid rgba(26, 100, 89, 0.24);
  background: rgba(255, 255, 255, 0.7);
  color: var(--color-primary);
}


.secondary-action:hover {
  border-color: var(--color-primary);

  background: #ffffff;
}


.primary-action:focus-visible,
.secondary-action:focus-visible {

  outline: 2px solid var(--color-primary);
  outline-offset: 3px;
}


@media (max-width: 800px) {
  .cta-container {
    grid-template-columns: 1fr;
    gap: 34px;
  }

  .cta-actions {
    width: min(360px, 100%);
  }
}

@media (max-width: 600px) {
  .cta-section {
    padding: 62px 16px;
  }

  h2 {
    font-size: 38px;
  }

  .cta-description {
    font-size: 14px;
  }

  .cta-actions {
    width: 100%;
  }
}
</style>
