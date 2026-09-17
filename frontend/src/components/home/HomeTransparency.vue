<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const transparency = computed(() => {
  return props.home?.transparency || {}
})

const principles = computed(() => {
  return [...(transparency.value?.principles || [])]
    .sort((a, b) => a.order - b.order)
})
</script>

<template>
  <section class="transparency-section">
    <div class="page-container">

      <!-- Heading -->
      <div class="transparency-heading">
        <div>
          <p class="eyebrow">
            {{ transparency.eyebrow }}
          </p>

          <h2>
            {{ transparency.title }}

            <span>
              {{ transparency.highlighted_title }}
            </span>
          </h2>
        </div>

        <p class="heading-description">
          {{ transparency.description }}
        </p>
      </div>

      <!-- Principles -->
      <div class="principles-grid">
        <article v-for="principle in principles" :key="principle.order" class="principle" >
          <span class="principle-number">
            {{ String(principle.order) .padStart(2, '0') }}
          </span>

          <div>
            <h3>
              {{ principle.title }}
            </h3>

            <p>
              {{ principle.description }}
            </p>
          </div>
        </article>
      </div>

      <!-- Final note -->
      <div class="transparency-message">
        <span class="message-icon" aria-hidden="true">
          i
        </span>

        <p>
          Liveability is personal. Use these results
          to explore and compare areas alongside the
          underlying conditions and your own
          circumstances.
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.transparency-section {
  padding: 78px 0 82px;

  border-top:
    1px solid var(--color-border);

  background:
    var(--color-surface-soft);
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.transparency-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr)
    minmax(360px, 0.72fr);

  align-items: end;

  gap: clamp(50px,
    7vw,
    110px);

  margin-bottom: 46px;
}

.eyebrow {
  margin: 0 0 22px;

  color:
    var(--color-primary);

  font-size: 11px;
  font-weight: 750;

  letter-spacing: 0.16em;

  text-transform: uppercase;
}

.transparency-heading h2 {
  max-width: 800px;

  margin: 0;
  color: var(--color-text);

  font-family:
    var(--font-body);

  font-size: clamp(44px,
    4vw,
    62px);

  font-weight: 750;

  line-height: 1.03;

  letter-spacing: -0.04em;
}

.transparency-heading h2 span {
  display: block;

  color:
    var(--color-primary);
}

.heading-description {
  margin: 0 0 4px;

  color:
    var(--color-text-secondary);

  font-size: 15px;

  line-height: 1.7;
}

/* -------------------------------- */
/* PRINCIPLES                       */
/* -------------------------------- */

.principles-grid {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  overflow: hidden;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);
}

.principle {
  min-height: 165px;

  padding: 30px;

  display: grid;

  grid-template-columns:
    38px 1fr;

  gap: 18px;

  border-right:
    1px solid var(--color-border);

  border-bottom:
    1px solid var(--color-border);

  transition:
    background var(--transition-fast);
}

.principle:nth-child(even) {
  border-right: 0;
}

.principle:nth-last-child(-n + 2) {
  border-bottom: 0;
}

.principle:hover {
  background:
    var(--color-primary-subtle);
}

.principle-number {
  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 750;

  letter-spacing: 0.1em;
}

.principle h3 {
  margin: 0 0 10px;

  color:
    var(--color-text);

  font-family:
    var(--font-body);

  font-size: 21px;
  font-weight: 750;

  line-height: 1.2;

  letter-spacing: -0.02em;
}

.principle p {
  max-width: 520px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.7;
}

/* -------------------------------- */
/* FINAL MESSAGE                    */
/* -------------------------------- */

.transparency-message {
  max-width: 900px;

  margin: 26px auto 0;

  padding: 16px 18px;

  display: flex;

  align-items: flex-start;

  gap: 12px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-surface);
}

.message-icon {
  width: 21px;
  height: 21px;

  flex-shrink: 0;

  display: flex;

  align-items: center;
  justify-content: center;

  border:
    1px solid var(--color-primary);

  border-radius: 50%;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 750;
}

.transparency-message p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 12px;

  line-height: 1.65;
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 850px) {
  .transparency-heading {
    grid-template-columns: 1fr;

    gap: 24px;
  }

  .heading-description {
    max-width: 760px;
  }

  .principles-grid {
    grid-template-columns: 1fr;
  }

  .principle,
  .principle:nth-child(even),
  .principle:nth-last-child(-n + 2) {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }

  .principle:last-child {
    border-bottom: 0;
  }
}

@media (max-width: 700px) {
  .transparency-section {
    padding: 62px 0 68px;
  }

  .transparency-heading {
    margin-bottom: 36px;
  }

  .transparency-heading h2 {
    font-size: clamp(
      39px,
      10vw,
      52px
    );
  }

  .heading-description {
    font-size: 14px;
  }

  .principle {
    min-height: auto;

    padding: 24px;
  }

  .principle p {
    font-size: 12px;
  }

  .transparency-message {
    margin-top: 22px;
  }
}
</style>
