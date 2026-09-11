<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const section = computed(() => ({
  eyebrow:
    props.home?.why_liveability?.eyebrow ||
    'WHY LIVEABILITY MATTERS',

  title:
    props.home?.why_liveability?.title ||
    'Melbourne is changing.',

  highlightedTitle:
    props.home?.why_liveability?.highlighted_title ||
    'Different areas experience it differently.',

  description:
    props.home?.why_liveability?.description ||
    'Population growth, housing conditions, climate pressure, access to healthcare and schools, and green space do not affect every part of Melbourne in the same way. This platform helps you explore which areas better align with the way you want to live.',

  closingMessage:
    props.home?.why_liveability?.closing_message ||
    'Liveability is not only about the data. What matters most depends on you.',
}))

const factors = computed(() => {
  return [...(props.home?.factors || [])]
    .sort((a, b) => a.order - b.order)
})

function formatNumber(index) {
  return String(index + 1).padStart(2, '0')
}
</script>

<template>
  <section class="story-section">
    <div class="page-container">
      <div class="story-heading">
        <div>
          <p class="eyebrow">
            {{ section.eyebrow }}
          </p>

          <h2>
            {{ section.title }}

            <span>
              {{ section.highlightedTitle }}
            </span>
          </h2>
        </div>

        <p class="story-intro">
          {{ section.description }}
        </p>
      </div>

      <div class="factor-grid">
        <article v-for="(factor, index) in factors" :key="factor.key" class="factor-card">
          <div class="factor-header">
            <div class="factor-icon" :class="`factor-icon--${factor.key}`" aria-hidden="true">
              <!-- Population -->
              <svg v-if="factor.key === 'population'" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="8" />
                <circle cx="12" cy="12" r="5" />
              </svg>

              <!-- Housing -->
              <svg v-else-if="factor.key === 'housing'" viewBox="0 0 24 24">
                <path d="M5 11.5 12 5l7 6.5V19H5z" />
                <path d="M9.5 19v-5h5v5" />
              </svg>

              <!-- Climate -->
              <svg v-else-if="factor.key === 'climate'" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="3.2" />
                <path d="M12 3v3M12 18v3M3 12h3M18 12h3" />
                <path d="m5.6 5.6 2.1 2.1M16.3 16.3l2.1 2.1" />
                <path d="m18.4 5.6-2.1 2.1M7.7 16.3l-2.1 2.1" />
              </svg>

              <!-- Healthcare -->
              <svg v-else-if="factor.key === 'healthcare'" viewBox="0 0 24 24">
                <path d="M9 4h6v5h5v6h-5v5H9v-5H4V9h5z" />
              </svg>

              <!-- Schools -->
              <svg v-else-if="factor.key === 'schools'" viewBox="0 0 24 24">
                <rect x="5" y="4" width="14" height="16" rx="1" />
                <path d="M8 8h8M8 11h8M8 14h8M8 17h8" />
              </svg>

              <!-- Green Space -->
              <svg v-else-if="factor.key === 'green_space'" viewBox="0 0 24 24">
                <path d="M12 20v-8" />
                <path d="M12 13c-4 0-6-2-6-5 3 0 6 1 6 5Z" />
                <path d="M12 10c0-4 2-6 5-6 0 3-1 6-5 6Z" />
                <path d="M12 15c4 0 6-2 6-5-3 0-6 1-6 5Z" />
              </svg>
            </div>

            <span class="factor-number">
              {{ formatNumber(index) }}
            </span>
          </div>

          <h3>
            {{ factor.label }}
          </h3>

          <p>
            {{ factor.description }}
          </p>
        </article>
      </div>

      <p class="story-message">
        {{ section.closingMessage }}
      </p>
    </div>
  </section>
</template>

<style scoped>
.story-section {
  padding: 78px 0 74px;

  background: var(--color-bg);
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.story-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(360px, 0.72fr);

  gap: clamp(50px,
      7vw,
      110px);

  align-items: end;

  margin-bottom: 52px;
}

.eyebrow {
  margin: 0 0 28px;

  color: var(--color-primary);

  font-size: 11px;
  font-weight: 750;

  letter-spacing: 0.16em;

  text-transform: uppercase;
}

.story-heading h2 {
  max-width: 900px;

  margin: 0;

  color: var(--color-text);

  font-family: var(--font-body);

  font-size: clamp(46px,
      4.7vw,
      70px);

  font-weight: 750;

  line-height: 1.02;

  letter-spacing: -0.045em;
}

.story-heading h2 span {
  display: block;

  color: var(--color-primary);
}

.story-intro {
  margin: 0 0 4px;

  color: var(--color-text-secondary);

  font-size: 15px;

  line-height: 1.75;
}

/* -------------------------------- */
/* FACTOR GRID                      */
/* -------------------------------- */

.factor-grid {
  display: grid;

  grid-template-columns:
    repeat(3, minmax(0, 1fr));

  overflow: hidden;

  border: 1px solid var(--color-border);

  border-radius: var(--radius-md);

  background: var(--color-surface);
}

.factor-card {
  min-width: 0;

  min-height: 245px;

  padding: 30px 30px 32px;

  border-right:
    1px solid var(--color-border);

  border-bottom:
    1px solid var(--color-border);

  transition:
    background var(--transition-fast);
}

.factor-card:nth-child(3n) {
  border-right: 0;
}

.factor-card:nth-last-child(-n + 3) {
  border-bottom: 0;
}

.factor-card:hover {
  background: var(--color-primary-subtle);
}

/* -------------------------------- */
/* CARD HEADER                         */
/* -------------------------------- */

.factor-header {
  min-height: 46px;

  margin-bottom: 18px;

  display: flex;
  align-items: flex-start;
  justify-content: space-between;

  gap: 20px;
}

.factor-number {
  color: var(--color-primary);

  font-size: 10px;
  font-weight: 750;

  letter-spacing: 0.08em;
}

/* -------------------------------- */
/* ICONS                            */
/* -------------------------------- */

.factor-icon {
  width: 44px;
  height: 44px;

  padding: 10px;

  display: flex;
  align-items: center;
  justify-content: center;

  border:
    1px solid var(--color-border-strong);

  border-radius: var(--radius-sm);

  color: var(--color-primary);

  background: var(--color-surface);
}

.factor-icon svg {
  width: 100%;
  height: 100%;

  fill: none;
  stroke: currentColor;

  stroke-width: 1.65;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.factor-icon--healthcare svg path {
  fill: currentColor;
  stroke: none;
}

/* -------------------------------- */
/* CARD CONTENT                     */
/* -------------------------------- */

.factor-card h3 {
  margin: 0 0 10px;

  color: var(--color-text);

  font-family: var(--font-body);

  font-size: 23px;
  font-weight: 750;

  line-height: 1.2;

  letter-spacing: -0.025em;
}

.factor-card p {
  max-width: 370px;

  margin: 0;

  color: var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.7;
}

/* -------------------------------------------------------
 * CLOSING MESSAGE
 * ----------------------------------------------------- */

.story-message {
  margin: 0;

  padding: 0;

  margin-top: 0;

  position: relative;

  top: -1px;

  color: var(--color-text-secondary);

  font-size: 17px;

  line-height: 1.6;

  text-align: center;
}

.story-message::first-line {
  color: var(--color-text-secondary);
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 1000px) {
  .story-heading {
    grid-template-columns: 1fr;

    gap: 24px;
  }

  .story-intro {
    max-width: 760px;
  }

  .factor-grid {
    grid-template-columns:
      repeat(2, 1fr);
  }

  .factor-card,
  .factor-card:nth-child(3n) {
    border-right:
      1px solid var(--color-border);

    border-bottom:
      1px solid var(--color-border);
  }

  .factor-card:nth-child(even) {
    border-right: 0;
  }

  .factor-card:nth-last-child(-n + 2) {
    border-bottom: 0;
  }
}

@media (max-width: 700px) {
  .story-section {
    padding: 62px 0 66px;
  }

  .eyebrow {
    margin-bottom: 18px;
  }

  .story-heading {
    margin-bottom: 38px;
  }

  .story-heading h2 {
    font-size: clamp(40px,
        10vw,
        54px);
  }

  .story-intro {
    font-size: 14px;
  }

  .factor-grid {
    grid-template-columns: 1fr;
  }

  .factor-card,
  .factor-card:nth-child(3n),
  .factor-card:nth-child(even) {
    min-height: auto;

    padding: 26px 24px;

    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }

  .factor-card:last-child {
    border-bottom: 0;
  }

  .story-message {
    margin-top: 22px;

    font-size: 15px;
  }
}
</style>
