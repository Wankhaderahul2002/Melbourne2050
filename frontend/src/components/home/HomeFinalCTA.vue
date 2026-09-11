<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const cta = computed(() => {
  return props.home?.final_cta || {}
})
</script>

<template>
  <section class="final-cta">
    <div class="page-container">
      <div class="cta-inner">
        <div class="cta-copy">
          <p class="eyebrow"> {{ cta.eyebrow }} </p>

          <h2>
            {{ cta.title }}

            <span>
              {{ cta.highlighted_title }}
            </span>
          </h2>

          <p class="cta-description"> {{ cta.description }} </p>
        </div>

        <div class="cta-actions">
          <RouterLink :to="cta.primary_cta?.route || '/today'" class="cta-button primary">
            {{ cta.primary_cta?.label || 'Explore Melbourne Today' }}

            <span aria-hidden="true">
              →
            </span>
          </RouterLink>

          <RouterLink :to="cta.secondary_cta?.route || '/projection' " class="cta-button secondary">
            {{ cta.secondary_cta?.label || 'Explore Future Melbourne' }}
          </RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.final-cta {
  padding: 48px 0 72px;

  border-top:
    1px solid var(--color-border);

  background:
    linear-gradient(135deg,
      var(--color-bg),
      var(--color-primary-soft));
}

.cta-inner {
  padding: 46px 48px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 52px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-lg);

  background:
    var(--color-surface);

  box-shadow:
    var(--shadow-md);
}

/* Copy */

.eyebrow {
  margin: 0 0 18px;

  color:
    var(--color-primary);

  font-size: 11px;
  font-weight: 750;

  letter-spacing: 0.16em;

  text-transform: uppercase;
}

.cta-copy h2 {
  max-width: 760px;

  margin: 0;

  color:
    var(--color-text);

  font-family:
    var(--font-body);

  font-size: clamp(42px, 4vw, 58px);

  font-weight: 750;

  line-height: 1.04;

  letter-spacing: -0.04em;
}

.cta-copy h2 span {
  display: block;

  color:
    var(--color-primary);
}

.cta-description {
  max-width: 620px;

  margin: 20px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 14px;

  line-height: 1.7;
}

/* ACTIONS */

.cta-actions {
  min-width: 275px;

  display: flex;

  flex-direction: column;

  gap: 10px;
}

.cta-button {
  min-height: 50px;

  padding: 0 18px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 20px;

  border-radius:
    var(--radius-sm);

  font-size: 12px;
  font-weight: 700;

  transition:
    transform var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast);
}

.cta-button:hover {
  transform:
    translateY(-1px);
}

/* Primary */

.primary {
  border:
    1px solid var(--color-primary);

  background:
    var(--color-primary);

  color: #ffffff;
}

.primary:hover {
  background:
    var(--color-primary-hover);
}

.primary span {
  font-size: 18px;

  transition:
    transform var(--transition-fast);
}

.primary:hover span {
  transform:
    translateX(3px);
}

/* Secondary */

.secondary {
  border:
    1px solid var(--color-border-strong);

  background:
    var(--color-surface);

  color:
    var(--color-primary);
}

.secondary:hover {
  border-color:
    var(--color-primary);

  background:
    var(--color-primary-subtle);
}

/* Responsive */

@media (max-width: 850px) {
  .cta-inner {
    align-items: stretch;

    flex-direction: column;

    gap: 34px;
  }

  .cta-actions {
    min-width: 0;
  }
}

@media (max-width: 700px) {
  .final-cta {
    padding: 58px 0 66px;
  }

  .cta-inner {
    padding: 30px 24px;
  }

  .cta-copy h2 {
    font-size: clamp(38px, 10vw, 50px);
  }

  .cta-description {
    font-size: 13px;
  }
}
</style>
