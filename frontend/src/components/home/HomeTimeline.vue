<script setup>
import {
  onMounted,
  onUnmounted,
  ref,
} from 'vue'

const years = [
  { value: 2026, label: 'Today' },
  { value: 2027, label: 'Projected' },
  { value: 2032, label: 'Projected' },
  { value: 2037, label: 'Projected' },
  { value: 2042, label: 'Projected' },
  { value: 2047, label: 'Projected' },
  { value: 2052, label: 'Projected' },
]

const activeYearIndex = ref(0)

let timelineTimer = null

onMounted(() => {
  timelineTimer = setInterval(() => {
    activeYearIndex.value =
      activeYearIndex.value >= years.length - 1
        ? 0
        : activeYearIndex.value + 1
  }, 1200)
})

onUnmounted(() => {
  clearInterval(timelineTimer)
})
</script>

<template>
  <section class="timeline-section">
    <div class="timeline-inner">

      <!-- Heading -->
      <div class="timeline-heading">
        <div>
          <p class="eyebrow">
            TODAY → FUTURE
          </p>

          <h2>
            Explore Melbourne
            <span>across time.</span>
          </h2>
        </div>

        <p class="heading-description">
          Start with current conditions, then move through
          projected years to explore how Population, Housing
          and Climate may change across Greater Melbourne.
        </p>
      </div>

      <!-- Timeline panel -->
      <div class="timeline-panel">
        <div class="timeline-panel-top">
          <div>
            <span class="panel-label">
              LIVEABILITY TIMELINE
            </span>

            <strong>
              {{ years[activeYearIndex].value }}
            </strong>
          </div>

          <span class="active-status">
            {{
              activeYearIndex === 0
                ? 'CURRENT CONDITIONS'
                : 'PROJECTED CONDITIONS'
            }}
          </span>
        </div>

        <div class="year-timeline">
          <div class="timeline-line">
            <div class="timeline-progress" :style="{
              width: `${(activeYearIndex / (years.length - 1)) * 100}%`,
            }"></div>
          </div>

          <div v-for="(year, index) in years" :key="year.value" class="year-point" :class="{
            reached: index <= activeYearIndex,
            active: index === activeYearIndex,
          }">
            <span class="year-dot"></span>

            <strong>
              {{ year.value }}
            </strong>

            <small>
              {{ year.label }}
            </small>
          </div>
        </div>

        <p class="projection-note">
          Future years show projected conditions and should
          not be interpreted as guaranteed outcomes.
        </p>
      </div>

      <!-- Entry options -->
      <div class="journey-grid">
        <RouterLink to="/today" class="journey-card">
          <div class="journey-icon">
            01
          </div>

          <div class="journey-content">
            <span class="journey-label">
              MELBOURNE TODAY
            </span>

            <h3>
              Explore current conditions
            </h3>

            <p>
              Compare Greater Melbourne areas using
              current Population, Housing and Climate data.
            </p>
          </div>

          <span class="journey-arrow" aria-hidden="true">
            →
          </span>
        </RouterLink>

        <RouterLink to="/projection" class="journey-card">
          <div class="journey-icon">
            02
          </div>

          <div class="journey-content">
            <span class="journey-label">
              FUTURE MELBOURNE
            </span>

            <h3>
              Explore projected change
            </h3>

            <p>
              Move between future years and see how
              liveability conditions may evolve.
            </p>
          </div>

          <span class="journey-arrow" aria-hidden="true">
            →
          </span>
        </RouterLink>
      </div>

    </div>
  </section>
</template>

<style scoped>
.timeline-section {
  padding: 95px 0;

  border-top:
    1px solid var(--color-border);
}

.timeline-inner {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;
}

/* ------------------------------ */
/* Heading                        */
/* ------------------------------ */

.timeline-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 0.9fr) minmax(300px, 0.55fr);

  align-items: end;

  gap: clamp(45px, 7vw, 100px);

  margin-bottom: 40px;
}

.eyebrow {
  margin: 0 0 12px;

  color: var(--color-primary);

  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.timeline-heading h2 {
  margin: 0;

  font-family: var(--font-display);

  font-size: clamp(36px,
      3.6vw,
      52px);

  line-height: 1.05;

  letter-spacing: -0.03em;
}

.timeline-heading h2 span {
  color: var(--color-primary);
}

.heading-description {
  margin: 0;

  color: var(--color-text-secondary);

  font-size: 12px;
  line-height: 1.75;
}

/* ------------------------------ */
/* Timeline panel                 */
/* ------------------------------ */

.timeline-panel {
  padding: 26px 30px 24px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);
}

.timeline-panel-top {
  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 20px;

  margin-bottom: 34px;
}

.timeline-panel-top>div {
  display: flex;

  align-items: baseline;

  gap: 12px;
}

.panel-label {
  color: var(--color-text-secondary);

  font-size: 8px;
  font-weight: 700;

  letter-spacing: 0.11em;
}

.timeline-panel-top strong {
  color: var(--color-primary);

  font-family: var(--font-display);

  font-size: 24px;
}

.active-status {
  padding: 5px 8px;

  border:
    1px solid var(--color-border);

  border-radius: 999px;

  color: var(--color-text-secondary);

  font-size: 7px;
  font-weight: 700;

  letter-spacing: 0.08em;
}

/* ------------------------------ */
/* Animated years                 */
/* ------------------------------ */

.year-timeline {
  position: relative;

  display: grid;

  grid-template-columns:
    repeat(7, 1fr);

  padding: 0 8px;
}

.timeline-line {
  position: absolute;

  top: 5px;

  left: 7%;
  right: 7%;

  height: 2px;

  overflow: hidden;

  border-radius: 999px;

  background:
    var(--color-border);
}

.timeline-progress {
  height: 100%;

  border-radius: inherit;

  background:
    var(--color-primary);

  transition:
    width 0.75s ease;
}

.year-point {
  position: relative;

  z-index: 1;

  display: flex;

  flex-direction: column;

  align-items: center;

  text-align: center;
}

.year-dot {
  width: 10px;
  height: 10px;

  margin-bottom: 12px;

  border:
    2px solid var(--color-border);

  border-radius: 50%;

  background:
    var(--color-surface);

  transition:
    background 0.3s ease,
    border-color 0.3s ease,
    transform 0.3s ease,
    box-shadow 0.3s ease;
}

.year-point strong {
  color: var(--color-text-secondary);

  font-size: 9px;

  transition:
    color 0.3s ease;
}

.year-point small {
  margin-top: 3px;

  color: var(--color-muted);

  font-size: 7px;
}

.year-point.reached .year-dot {
  border-color:
    var(--color-primary);

  background:
    var(--color-primary);
}

.year-point.reached strong {
  color:
    var(--color-primary);
}

.year-point.active .year-dot {
  transform:
    scale(1.25);

  box-shadow:
    0 0 0 5px color-mix(in srgb,
      var(--color-primary) 12%,
      transparent);
}

.projection-note {
  margin:
    26px 0 0;

  color:
    var(--color-muted);

  font-size: 8px;

  text-align: center;
}

/* ------------------------------ */
/* Journey cards                  */
/* ------------------------------ */

.journey-grid {
  display: grid;

  grid-template-columns:
    repeat(2, 1fr);

  gap: 14px;

  margin-top: 16px;
}

.journey-card {
  min-height: 150px;

  padding: 22px;

  display: grid;

  grid-template-columns:
    auto 1fr auto;

  align-items: center;

  gap: 18px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  color: inherit;

  text-decoration: none;

  transition:
    transform 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.journey-card:hover {
  transform:
    translateY(-3px);

  border-color:
    var(--color-primary);

  background:
    color-mix(in srgb,
      var(--color-primary) 3%,
      var(--color-surface));
}

.journey-icon {
  width: 38px;
  height: 38px;

  display: flex;

  align-items: center;
  justify-content: center;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 700;
}

.journey-content {
  min-width: 0;
}

.journey-label {
  display: block;

  margin-bottom: 6px;

  color:
    var(--color-primary);

  font-size: 7px;
  font-weight: 700;

  letter-spacing: 0.11em;
}

.journey-content h3 {
  margin:
    0 0 7px;

  font-family:
    var(--font-display);

  font-size: 20px;

  line-height: 1.2;
}

.journey-content p {
  max-width: 430px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 9px;

  line-height: 1.6;
}

.journey-arrow {
  color:
    var(--color-primary);

  font-size: 20px;

  transition:
    transform 0.2s ease;
}

.journey-card:hover .journey-arrow {
  transform:
    translateX(4px);
}

/* ------------------------------ */
/* Responsive                     */
/* ------------------------------ */

@media (max-width: 900px) {
  .timeline-heading {
    grid-template-columns: 1fr;

    gap: 20px;
  }

  .heading-description {
    max-width: 650px;
  }

  .journey-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .timeline-section {
    padding: 75px 0;
  }

  .timeline-inner {
    width: min(calc(100% - 40px),
        var(--container-width));
  }

  .timeline-panel {
    padding:
      22px 18px;
  }

  .timeline-panel-top {
    align-items: flex-start;

    flex-direction: column;

    gap: 8px;
  }

  .year-timeline {
    overflow-x: auto;

    grid-template-columns:
      repeat(7,
        minmax(80px, 1fr));

    padding-bottom: 8px;
  }

  .timeline-line {
    left: 42px;
    right: 42px;
  }

  .journey-card {
    grid-template-columns:
      auto 1fr;

    min-height: auto;
  }

  .journey-arrow {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {

  .timeline-progress,
  .year-dot,
  .year-point strong,
  .journey-card,
  .journey-arrow {
    transition: none;
  }
}
</style>
