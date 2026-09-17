<script setup>
import {
  computed,
  onMounted,
  onUnmounted,
  ref,
} from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const activeYearIndex = ref(0)

const timeline = computed(() => {
  return props.home?.timeline || {}
})

const years = computed(() => {
  return timeline.value?.years || []
})

const actions = computed(() => {
  return [...(timeline.value?.actions || [])]
    .sort((a, b) => a.order - b.order)
})

const activeYear = computed(() => {
  return years.value[activeYearIndex.value] || {}
})

const progressWidth = computed(() => {
  if (years.value.length <= 1) {
    return '0%'
  }

  return `${(
      activeYearIndex.value /
      (years.value.length - 1)
    ) * 100
    }%`
})

let timelineTimer = null

function startTimeline() {
  clearInterval(timelineTimer)

  timelineTimer = setInterval(() => {
    if (!years.value.length) {
      return
    }

    activeYearIndex.value = activeYearIndex.value >= years.value.length - 1 ? 0 : activeYearIndex.value + 1
  }, timeline.value?.animation_interval_ms ?? 1200)
}

onMounted(() => {
  startTimeline()
})

onUnmounted(() => {
  clearInterval(timelineTimer)
})
</script>

<template>
  <section class="timeline-section">
    <div class="page-container">

      <!-- Heading -->
      <div class="timeline-heading">
        <div>
          <p class="eyebrow">
            {{ timeline.eyebrow }}
          </p>

          <h2>
            Explore Melbourne
            <span>across time.</span>
          </h2>
        </div>

        <p class="heading-description">
          {{ timeline.description }}
        </p>
      </div>

      <!-- Timeline panel -->
      <div class="timeline-panel">
        <div class="timeline-summary">
          <div>
            <span class="summary-label">
              LIVEABILITY TIMELINE
            </span>

            <strong>
              {{ activeYear.year }}
            </strong>
          </div>

          <span class="active-status">
            {{
              activeYear.type === 'current'
                ? 'CURRENT CONDITIONS'
                : 'PROJECTED CONDITIONS'
            }}
          </span>
        </div>

        <div class="year-timeline">
          <div class="timeline-line">
            <div class="timeline-progress" :style="{
              width: progressWidth,
            }"></div>
          </div>

          <div v-for="(year, index) in years" :key="year.year" class="year-point" :class="{
            reached: index <= activeYearIndex,
            active: index === activeYearIndex,
          }">
            <span class="year-dot"></span>

            <strong>
              {{ year.year }}
            </strong>

            <small>
              {{ year.label }}
            </small>
          </div>
        </div>
      </div>

      <!-- Actions -->
      <div class="journey-grid">
        <RouterLink v-for="action in actions" :key="action.order" :to="action.route" class="journey-card">
          <span class="journey-number">
            {{ String(action.order) .padStart(2, '0') }}
          </span>

          <div class="journey-content">
            <span class="journey-label">
              {{ action.eyebrow }}
            </span>

            <h3>
              {{ action.label }}
              <span aria-hidden="true"> → </span>
            </h3>
          </div>
        </RouterLink>
      </div>

    </div>
  </section>
</template>

<style scoped>
.timeline-section {
  padding: 78px 0 82px;

  border-top:
    1px solid var(--color-border);

  background:
    var(--color-bg);
}

/* ------------------------------ */
/* Heading                        */
/* ------------------------------ */

.timeline-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(360px, 0.72fr);

  align-items: end;

  gap: clamp(50px, 7vw, 110px);

  margin-bottom: 48px;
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

.timeline-heading h2 {
  max-width: 760px;

  margin: 0;

  color:
    var(--color-text);

  font-family:
    var(--font-body);

  font-size: clamp(44px,
      4vw,
      62px);

  font-weight: 750;

  line-height: 1.03;

  letter-spacing: -0.04em;
}

.timeline-heading h2 span {
  display: block;

  color:
    var(--color-primary);
}

.heading-description {
  margin: 0 0 4px;

  color: var(--color-text-secondary);

  font-size: 15px;

  line-height: 1.7;
}

/* ------------------------------ */
/* Timeline panel                 */
/* ------------------------------ */

.timeline-panel {
  padding: 30px 34px 34px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  box-shadow:
    var(--shadow-sm);
}

.timeline-summary {
  margin-bottom: 36px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 20px;
}

.timeline-summary>div {
  display: flex;

  align-items: baseline;

  gap: 14px;
}

.summary-label {
  color:
    var(--color-text-secondary);

  font-size: 9px;
  font-weight: 750;

  letter-spacing: 0.11em;
}

.timeline-summary strong {
  color: var(--color-primary);

  font-size: 25px;
  font-weight: 750;
}

.active-status {
  padding: 6px 9px;

  border:
    1px solid var(--color-border-strong);

  border-radius: 999px;

  color: var(--color-primary);

  background:
    var(--color-primary-subtle);

  font-size: 8px;
  font-weight: 750;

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
  width: 11px;
  height: 11px;

  margin-bottom: 13px;

  border:
    2px solid var(--color-border-strong);

  border-radius: 50%;

  background:
    var(--color-surface);

  transition:
    background var(--transition-normal),
    border-color var(--transition-normal),
    transform var(--transition-normal),
    box-shadow var(--transition-normal);
}

.year-point strong {
  color: var(--color-text-secondary);

  font-size: 13px;
  font-weight: 700;

  transition:
    color var(--transition-normal);
}

.year-point small {
  margin-top: 4px;

  color: var(--color-muted);

  font-size: 9px;
}

.year-point.reached .year-dot {
  border-color:
    var(--color-primary);

  background:
    var(--color-primary);
}

.year-point.reached strong {
  color:
    var(--color-text);
}

.year-point.active .year-dot {
  transform:
    scale(1.25);

  box-shadow:
    0 0 0 5px color-mix(in srgb,
      var(--color-primary) 13%,
      transparent);
}

.year-point.active strong {
  color:
    var(--color-primary);
}

/* ------------------------------ */
/* Journey cards                  */
/* ------------------------------ */

.journey-grid {
  margin-top: 22px;

  display: grid;

  grid-template-columns:
    repeat(2, 1fr);

  gap: 16px;
}

.journey-card {
  min-height: 108px;

  padding: 24px 26px;

  display: flex;

  align-items: center;

  gap: 18px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  transition:
    transform var(--transition-fast),
    border-color var(--transition-fast),
    background var(--transition-fast);
}

.journey-card:hover {
  transform:
    translateY(-2px);

  border-color:
    var(--color-primary);

  background:
    var(--color-primary-subtle);
}

.journey-number {
  flex-shrink: 0;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 750;
}

.journey-content {
  min-width: 0;
}

.journey-label {
  display: block;

  margin-bottom: 8px;

  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 700;

  letter-spacing: 0.1em;
}

.journey-content h3 {
  margin: 0;

  display: flex;

  align-items: center;

  gap: 8px;

  color:
    var(--color-text);

  font-size: 18px;
  font-weight: 750;

  line-height: 1.25;

  letter-spacing: -0.015em;
}

.journey-content h3 span {
  color:
    var(--color-primary);

  transition:
    transform var(--transition-fast);
}

.journey-card:hover .journey-content h3 span {
  transform:
    translateX(4px);
}

/* ------------------------------ */
/* Responsive                     */
/* ------------------------------ */

@media (max-width: 900px) {
  .timeline-heading {
    grid-template-columns: 1fr;

    gap: 24px;
  }

  .heading-description {
    max-width: 760px;
  }

  .journey-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .timeline-section {
    padding: 62px 0 68px;
  }

  .timeline-heading {
    margin-bottom: 36px;
  }

  .timeline-heading h2 {
    font-size: clamp(39px,
        10vw,
        52px);
  }

  .heading-description {
    font-size: 14px;
  }

  .timeline-panel {
    padding:
      24px 18px 28px;
  }

  .timeline-summary {
    align-items: flex-start;

    flex-direction: column;

    gap: 9px;
  }

  .year-timeline {
    overflow-x: auto;

    grid-template-columns:
      repeat(7,
        minmax(82px, 1fr));

    padding-bottom: 10px;
  }

  .timeline-line {
    left: 45px;
    right: 45px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .timeline-progress,
  .year-dot,
  .year-point strong,
  .journey-card,
  .journey-content h3 span {
    transition: none;
  }
}
</style>
