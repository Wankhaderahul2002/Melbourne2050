<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const AUTO_ADVANCE_MS = 2000

const activeIndex = ref(0)
const isPaused = ref(false)
const reducedMotion = ref(false)

let timerId = null

const section = computed(() => ({
  eyebrow: props.home?.timeline?.eyebrow ?? 'CHOOSE YOUR TIME VIEW',
  title: props.home?.timeline?.title ?? "Today's picture.",
  highlightedTitle: props.home?.timeline?.highlighted_title ?? 'Future possibilities.',
  description:
    props.home?.timeline?.description
    ?? 'Changing your settings or year updates the map, personalised results and Top 5 together.',
  projectionMessage:
    props.home?.timeline?.projection_message
    ?? 'Future results are projections based on available data and assumptions. They indicate possibilities, not guaranteed outcomes.',
}))

const years = computed(() => {
  const items = props.home?.timeline?.years

  if (!Array.isArray(items)) {
    return []
  }

  return [...items].sort((a, b) => Number(a.year) - Number(b.year))
})

const actions = computed(() => {
  const items = props.home?.timeline?.actions

  if (!Array.isArray(items)) {
    return []
  }

  return [...items].sort((a, b) => Number(a.order ?? 0) - Number(b.order ?? 0))
})

const activeYearData = computed(() => years.value[activeIndex.value] ?? null)

const activeYear = computed(() => activeYearData.value?.year ?? 2026)

const isCurrent = computed(() => activeYearData.value?.type === 'current')

const progress = computed(() => {
  if (years.value.length <= 1) {
    return 0
  }

  return (activeIndex.value / (years.value.length - 1)) * 100
})

function stopAutoAdvance() {
  if (timerId !== null) {
    window.clearInterval(timerId)
    timerId = null
  }
}

function startAutoAdvance() {
  stopAutoAdvance()

  if (
    reducedMotion.value
    || isPaused.value
    || years.value.length <= 1
  ) {
    return
  }

  timerId = window.setInterval(() => {
    activeIndex.value =
      (activeIndex.value + 1)
      % years.value.length
  }, AUTO_ADVANCE_MS)
}

function togglePause() {
  isPaused.value = !isPaused.value

  if (isPaused.value) {
    stopAutoAdvance()
  } else {
    startAutoAdvance()
  }
}

onMounted(() => {
  reducedMotion.value = window.matchMedia(
    '(prefers-reduced-motion: reduce)',
  ).matches

  const currentYear = Number(
    props.home?.timeline?.current_year,
  )

  const initialIndex = years.value.findIndex(
    (item) => Number(item.year) === currentYear,
  )

  activeIndex.value = initialIndex >= 0 ? initialIndex : 0

  startAutoAdvance()
})

onBeforeUnmount(stopAutoAdvance)
</script>

<template>
  <section class="timeline-section">
    <div class="timeline-grid-bg" aria-hidden="true" />
    <div class="timeline-glow timeline-glow--one" aria-hidden="true" />
    <div class="timeline-glow timeline-glow--two" aria-hidden="true" />

    <div class="page-container">
      <div class="timeline-heading">
        <div>
          <p class="section-eyebrow">{{ section.eyebrow }}</p>

          <h2>
            {{ section.title }}
            <span>{{ section.highlightedTitle }}</span>
          </h2>
        </div>

        <p class="section-description">
          {{ section.description }}
        </p>
      </div>

      <div class="time-explorer">
        <div class="time-display">
          <div class="time-display-top">
            <div>
              <span class="time-state" :class="{ 'time-state--projection': !isCurrent }">
                <span aria-hidden="true" />

                {{ isCurrent ? 'CURRENT CONDITIONS' : 'FUTURE PROJECTION' }}
              </span>

              <Transition name="year-fade" mode="out-in">
                <strong :key="activeYear" class="time-year">
                  {{ activeYear }}
                </strong>
              </Transition>
            </div>

            <div class="time-status">
              <span class="time-mode">
                {{ isCurrent ? 'Today' : 'Projection' }}
              </span>

              <button v-if="!reducedMotion" type="button" class="timeline-pause"
                :aria-label="isPaused ? 'Resume timeline preview' : 'Pause timeline preview'" @click="togglePause">
                <span aria-hidden="true">
                  {{ isPaused ? '▶' : 'Ⅱ' }}
                </span>

                {{ isPaused ? 'Resume' : 'Auto' }}
              </button>
            </div>
          </div>

          <Transition name="copy-fade" mode="out-in">
            <div :key="activeYear" class="time-display-copy">
              <h3>
                {{
                  isCurrent
                    ? 'Explore Melbourne today.'
                    : `Explore Melbourne in ${activeYear}.`
                }}
              </h3>

              <p v-if="isCurrent">
                See current 2026 conditions using the factors, preferences and importance settings that matter to you.
              </p>

              <p v-else>
                See how your personalised view could change at this supported future projection point.
              </p>
            </div>
          </Transition>

          <div class="time-sync">
            <span class="sync-icon" aria-hidden="true">↻</span>

            <div>
              <strong>One year updates the whole view</strong>
              <span>Map · Scores · Top 5 · Comparison</span>
            </div>
          </div>
        </div>

        <div class="timeline-control">
          <div class="timeline-control-heading">
            <div>
              <span>SUPPORTED YEARS</span>
              <strong>Melbourne through time</strong>
            </div>

            <span>2026 → 2052</span>
          </div>

          <div class="year-track">
            <div class="track-line" aria-hidden="true">
              <span class="track-progress" :style="{ width: `${progress}%` }" />
            </div>

            <div class="year-points">
              <div v-for="(year, index) in years" :key="year.year" class="year-point" :class="{
                'year-point--active': index === activeIndex,
                'year-point--passed': index < activeIndex,
                'year-point--current': year.type === 'current',
              }">
                <span class="year-dot" aria-hidden="true" />

                <strong>{{ year.year }}</strong>

                <span>
                  {{ year.type === 'current' ? 'Today' : 'Projection' }}
                </span>
              </div>
            </div>
          </div>

          <div class="timeline-preview-status">
            <span class="preview-status-label">
              AUTO PREVIEW
            </span>

            <div class="preview-sequence">
              <span v-for="(year, index) in years" :key="year.year" :class="{ active: index === activeIndex }" />
            </div>

            <span class="preview-position">
              {{ activeIndex + 1 }} / {{ years.length }}
            </span>
          </div>

          <div class="projection-note">
            <span class="projection-note-icon" aria-hidden="true">i</span>

            <p>{{ section.projectionMessage }}</p>
          </div>
        </div>
      </div>

      <div class="time-actions">
        <RouterLink v-for="action in actions" :key="action.order" :to="action.route" class="time-action"
          :class="{ 'time-action--future': action.route === '/projection' }">
          <div>
            <span>{{ action.eyebrow }}</span>
            <strong>{{ action.title }}</strong>
            <p>{{ action.description }}</p>
          </div>

          <div class="time-action-bottom">
            <span>{{ action.label }}</span>
            <span class="action-arrow" aria-hidden="true">→</span>
          </div>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.timeline-section {
  position: relative;
  overflow: hidden;
  padding: clamp(88px, 9vw, 132px) 0;
  background:
    radial-gradient(circle at 12% 18%, rgba(69, 154, 137, 0.1), transparent 27%),
    radial-gradient(circle at 92% 85%, rgba(220, 178, 87, 0.07), transparent 24%),
    #f3f7f4;
}

.timeline-grid-bg {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(28, 105, 91, 0.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(28, 105, 91, 0.03) 1px, transparent 1px);
  background-size: 54px 54px;
  mask-image: linear-gradient(to bottom, transparent, black 18%, black 82%, transparent);
}

.timeline-heading {
  position: relative;
  z-index: 2;
  margin-bottom: 50px;
  display: grid;
  grid-template-columns: minmax(0, 1.25fr) minmax(320px, 0.75fr);
  align-items: end;
  gap: 64px;
}

.section-eyebrow {
  margin: 0 0 17px;
  color: var(--color-primary);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.timeline-heading h2 {
  max-width: 850px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(44px, 5vw, 69px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.timeline-heading h2 span {
  color: var(--color-primary);
}

.section-description {
  max-width: 455px;
  margin: 0 0 5px;
  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.7;
}

.time-explorer {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: minmax(300px, 0.7fr) minmax(570px, 1.3fr);
  overflow: hidden;
  border: 1px solid rgba(31, 105, 92, 0.15);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 28px 70px rgba(29, 74, 66, 0.08);
}

.time-display {
  min-height: 440px;
  padding: 38px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(31, 105, 92, 0.13);
  background:
    radial-gradient(circle at 15% 10%, rgba(71, 161, 142, 0.1), transparent 32%),
    rgba(244, 249, 246, 0.92);
}

.time-display-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.time-display-top>div:first-child {
  display: flex;
  flex-direction: column;
}

.time-state {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.time-state>span {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-primary);
  box-shadow: 0 0 0 5px rgba(27, 105, 93, 0.07);
}

.time-state--projection {
  color: #a67c28;
}

.time-state--projection>span {
  background: #d3a44c;
  box-shadow: 0 0 0 5px rgba(211, 164, 76, 0.09);
}

.time-year {
  margin-top: 13px;
  color: var(--color-primary);
  font-size: clamp(66px, 7vw, 100px);
  font-weight: 760;
  line-height: 0.95;
  letter-spacing: -0.065em;
}

.time-status {
  display: flex;
  align-items: center;
  gap: 7px;
}

.time-mode,
.timeline-pause {
  min-height: 29px;
  padding: 0 10px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(31, 105, 92, 0.14);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.78);
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: 8px;
  font-weight: 750;
}

.timeline-pause {
  gap: 5px;
  color: var(--color-primary);
  cursor: pointer;
}

.timeline-pause:hover {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.timeline-pause:focus-visible {
  outline: 3px solid rgba(31, 105, 92, 0.2);
  outline-offset: 2px;
}

.time-display-copy {
  margin-top: auto;
}

.time-display-copy h3 {
  margin: 0;
  color: var(--color-text);
  font-size: 25px;
  font-weight: 740;
  letter-spacing: -0.03em;
}

.time-display-copy p {
  margin: 10px 0 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.65;
}

.time-sync {
  margin-top: 28px;
  padding: 13px;
  display: flex;
  align-items: center;
  gap: 11px;
  border: 1px solid rgba(31, 105, 92, 0.11);
  border-radius: 11px;
  background: rgba(223, 239, 233, 0.62);
}

.sync-icon {
  width: 32px;
  height: 32px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 9px;
  background: white;
  color: var(--color-primary);
  font-size: 14px;
}

.time-sync>div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.time-sync strong {
  color: var(--color-text);
  font-size: 9px;
}

.time-sync span:last-child {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.timeline-control {
  min-width: 0;
  padding: 38px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.timeline-control-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.timeline-control-heading>div {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.timeline-control-heading div>span {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.timeline-control-heading strong {
  color: var(--color-text);
  font-size: 19px;
}

.timeline-control-heading>span {
  padding: 6px 8px;
  border-radius: 999px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 750;
}

.year-track {
  position: relative;
  margin-top: 55px;
}

.track-line {
  position: absolute;
  top: 10px;
  right: 7%;
  left: 7%;
  height: 3px;
  overflow: hidden;
  border-radius: 999px;
  background: #dfe9e5;
}

.track-progress {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: linear-gradient(90deg, var(--color-primary), #d0a14b);
  transition: width 650ms cubic-bezier(0.22, 1, 0.36, 1);
}

.year-points {
  position: relative;
  display: grid;
  grid-template-columns: repeat(7, 1fr);
}

.year-point {
  min-width: 0;
  padding: 0 4px;
  display: flex;
  align-items: center;
  flex-direction: column;
  color: var(--color-text-secondary);
}

.year-dot {
  position: relative;
  z-index: 2;
  width: 23px;
  height: 23px;
  border: 4px solid #f8fbf9;
  border-radius: 50%;
  background: #cbdad5;
  box-shadow: 0 0 0 1px rgba(31, 105, 92, 0.12);
  transition:
    background 400ms ease,
    transform 400ms ease,
    box-shadow 400ms ease;
}

.year-point strong {
  margin-top: 11px;
  color: var(--color-text);
  font-size: 10px;
  font-weight: 740;
}

.year-point>span:last-child {
  margin-top: 3px;
  color: var(--color-text-secondary);
  font-size: 7px;
}

.year-point--passed .year-dot {
  background: rgba(27, 105, 93, 0.55);
}

.year-point--current .year-dot {
  background: var(--color-primary);
}

.year-point--active .year-dot {
  background: #d4a44b;
  box-shadow:
    0 0 0 1px rgba(164, 124, 42, 0.22),
    0 0 0 7px rgba(212, 164, 75, 0.09);
  transform: scale(1.16);
}

.year-point--active.year-point--current .year-dot {
  background: var(--color-primary);
  box-shadow:
    0 0 0 1px rgba(31, 105, 92, 0.2),
    0 0 0 7px rgba(31, 105, 92, 0.08);
}

.timeline-preview-status {
  margin-top: 34px;
  display: grid;
  grid-template-columns: auto 1fr auto;
  align-items: center;
  gap: 13px;
}

.preview-status-label,
.preview-position {
  color: var(--color-text-secondary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.preview-sequence {
  display: flex;
  gap: 5px;
}

.preview-sequence span {
  height: 3px;
  flex: 1;
  border-radius: 999px;
  background: #dce7e3;
  transition: background 250ms ease;
}

.preview-sequence span.active {
  background: var(--color-primary);
}

.projection-note {
  margin-top: 26px;
  padding: 14px 15px;
  display: flex;
  align-items: flex-start;
  gap: 11px;
  border: 1px solid rgba(174, 133, 50, 0.14);
  border-radius: 11px;
  background: rgba(246, 237, 216, 0.55);
}

.projection-note-icon {
  width: 25px;
  height: 25px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(174, 133, 50, 0.18);
  border-radius: 50%;
  color: #987328;
  font-size: 9px;
  font-weight: 800;
}

.projection-note p {
  margin: 1px 0 0;
  color: #76694f;
  font-size: 9px;
  line-height: 1.55;
}

.time-actions {
  position: relative;
  z-index: 2;
  margin-top: 20px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

.time-action {
  min-height: 220px;
  padding: 28px;
  display: flex;
  justify-content: space-between;
  flex-direction: column;
  border: 1px solid rgba(31, 105, 92, 0.15);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.85);
  color: var(--color-text);
  box-shadow: 0 18px 44px rgba(30, 76, 68, 0.05);
  transition:
    transform 180ms ease,
    border-color 180ms ease,
    box-shadow 180ms ease;
}

.time-action:hover {
  border-color: rgba(31, 105, 92, 0.3);
  box-shadow: 0 24px 52px rgba(30, 76, 68, 0.08);
  transform: translateY(-3px);
}

.time-action--future {
  background:
    linear-gradient(145deg, rgba(231, 242, 237, 0.95), rgba(255, 255, 255, 0.9));
}

.time-action>div:first-child {
  display: flex;
  flex-direction: column;
}

.time-action div>span {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.time-action div>strong {
  margin-top: 12px;
  color: var(--color-text);
  font-size: 22px;
  font-weight: 740;
}

.time-action p {
  max-width: 500px;
  margin: 9px 0 0;
  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.6;
}

.time-action-bottom {
  margin-top: 26px;
  padding-top: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(31, 105, 92, 0.1);
}

.time-action-bottom>span:first-child {
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 750;
}

.action-arrow {
  width: 31px;
  height: 31px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--color-primary);
  color: white !important;
  font-size: 14px !important;
  transition: transform 180ms ease;
}

.time-action:hover .action-arrow {
  transform: translateX(3px);
}

.time-action:focus-visible {
  outline: 3px solid rgba(31, 105, 92, 0.22);
  outline-offset: 4px;
}

.timeline-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(80px);
  pointer-events: none;
}

.timeline-glow--one {
  top: -120px;
  left: -120px;
  width: 390px;
  height: 390px;
  background: rgba(69, 154, 137, 0.07);
}

.timeline-glow--two {
  right: -140px;
  bottom: -160px;
  width: 420px;
  height: 420px;
  background: rgba(215, 169, 77, 0.05);
}

.year-fade-enter-active,
.year-fade-leave-active,
.copy-fade-enter-active,
.copy-fade-leave-active {
  transition:
    opacity 260ms ease,
    transform 260ms ease;
}

.year-fade-enter-from {
  opacity: 0;
  transform: translateY(9px);
}

.year-fade-leave-to {
  opacity: 0;
  transform: translateY(-9px);
}

.copy-fade-enter-from {
  opacity: 0;
  transform: translateX(10px);
}

.copy-fade-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

@media (max-width: 1080px) {
  .timeline-heading {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .section-description {
    max-width: 680px;
  }

  .time-explorer {
    grid-template-columns: 1fr;
  }

  .time-display {
    min-height: 350px;
    border-right: 0;
    border-bottom: 1px solid rgba(31, 105, 92, 0.13);
  }
}

@media (max-width: 760px) {
  .timeline-section {
    padding: 72px 0;
  }

  .timeline-heading h2 {
    font-size: clamp(42px, 12vw, 60px);
  }

  .section-description {
    font-size: 15px;
  }

  .time-display,
  .timeline-control {
    padding: 26px 22px;
  }

  .timeline-control {
    overflow-x: auto;
  }

  .year-track,
  .timeline-preview-status {
    min-width: 650px;
  }

  .time-actions {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .time-explorer {
    border-radius: 17px;
  }

  .time-display-top {
    flex-direction: column;
  }

  .time-status {
    align-self: flex-start;
  }

  .timeline-control-heading {
    flex-direction: column;
  }

  .time-action {
    min-height: 200px;
    padding: 23px 20px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .track-progress,
  .year-dot,
  .preview-sequence span,
  .time-action,
  .action-arrow,
  .year-fade-enter-active,
  .year-fade-leave-active,
  .copy-fade-enter-active,
  .copy-fade-leave-active {
    transition: none;
  }
}
</style>
