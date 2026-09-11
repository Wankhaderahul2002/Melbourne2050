<script setup>
import {
  computed,
  onMounted,
  onUnmounted,
  reactive,
  ref,
} from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const isDemoRunning = ref(true)
const activeFactorKey = ref(null)
const autoFactorIndex = ref(0)

const priorities = reactive({})

const demo = computed(() => {
  return props.home?.priorities_demo || {}
})

const tutorial = computed(() => {
  return demo.value?.tutorial || {}
})

const result = computed(() => {
  return demo.value?.result || {}
})

const factors = computed(() => {
  return [...(props.home?.factors || [])]
    .sort((a, b) => a.order - b.order)
})

const factorScores = computed(() => {
  return demo.value?.example_factor_scores || {}
})

const defaultPriorities = computed(() => {
  return demo.value?.default_priorities || {}
})

const minPriority = computed(() => {
  return tutorial.value?.min_priority ?? 1
})

const maxPriority = computed(() => {
  return tutorial.value?.max_priority ?? 5
})

const demoInterval = computed(() => {
  return tutorial.value?.demo_interval_ms ?? 2000
})

function initialisePriorities() {
  factors.value.forEach((factor) => {
    priorities[factor.key] = Number(defaultPriorities.value[factor.key] ?? 3)
  })
}

const demoScore = computed(() => {
  let weightedTotal = 0
  let totalWeight = 0

  factors.value.forEach((factor) => {
    const score = Number(factorScores.value[factor.key] ?? 0)

    const weight = Number(priorities[factor.key] ?? 0)

    weightedTotal += score * weight
    totalWeight += weight
  })

  if (totalWeight === 0) {
    return 0
  }

  return Math.round(weightedTotal / totalWeight)
})

const scoreRingStyle = computed(() => ({
  background: `conic-gradient(
    var(--color-primary)
    ${demoScore.value * 3.6}deg,
    var(--color-border) 0deg
  )`,
}))

function priorityLabel(value) {
  const labels = {
    1: 'Very low',
    2: 'Low',
    3: 'Moderate',
    4: 'High',
    5: 'Very high',
  }

  return labels[value] || ''
}

function priorityTrackStyle(value) {
  const min = minPriority.value
  const max = maxPriority.value

  const percent = ((Number(value) - min) / (max - min)) * 100

  return {
    background: `
      linear-gradient(
        to right,
        var(--color-primary) 0%,
        var(--color-primary) ${percent}%,
        #dfe7e4 ${percent}%,
        #dfe7e4 100%
      )
    `,
  }
}

let animationTimer = null

function clearDemoTimer() {
  if (animationTimer) {
    clearInterval(animationTimer)
    animationTimer = null
  }
}

function resetToDefaults() {
  factors.value.forEach((factor) => {
    priorities[factor.key] = Number(defaultPriorities.value[factor.key] ?? 3)
  })
}

function runAutoStep() {
  if (!factors.value.length) {
    return
  }

  resetToDefaults()

  const factor = factors.value[autoFactorIndex.value]

  activeFactorKey.value = factor.key

  priorities[factor.key] = maxPriority.value

  autoFactorIndex.value =(autoFactorIndex.value + 1) % factors.value.length
}

function startDemo() {
  clearDemoTimer()

  isDemoRunning.value = true

  animationTimer = setInterval(
    runAutoStep,
    demoInterval.value,
  )
}

function pauseDemo() {
  isDemoRunning.value = false
  clearDemoTimer()
}

function toggleDemo() {
  if (isDemoRunning.value) {
    pauseDemo()
    return
  }

  startDemo()
}

function handleManualChange(factorKey) {
  activeFactorKey.value = factorKey
  pauseDemo()
}

onMounted(() => {
  initialisePriorities()
  startDemo()
})

onUnmounted(() => {
  clearDemoTimer()
})
</script>

<template>
  <section class="personalisation-section">
    <div class="page-container">

      <!-- Heading -->
      <div class="discovery-heading">
        <div>
          <p class="eyebrow">
            {{ demo.eyebrow }}
          </p>

          <h2>
            Liveability means something
            <span>
              different to everyone.
            </span>
          </h2>
        </div>

        <p class="heading-description">
          {{ demo.description }}
        </p>
      </div>

      <!-- Interactive tutorial -->
      <div class="demo-shell">

        <!-- LEFT -->
        <div class="priority-panel">
          <div class="panel-heading">
            <div>
              <p class="panel-eyebrow">
                {{ tutorial.eyebrow }}
              </p>

              <h3>
                {{ tutorial.title }}
              </h3>
            </div>

            <button type="button" class="demo-control" @click="toggleDemo">
              {{ isDemoRunning ? 'Pause demo' : 'Resume demo' }}
            </button>
          </div>

          <div class="tutorial-message">
            <strong>
              Try it:
            </strong>

            <span>
              {{ tutorial.instruction }}
            </span>
          </div>

          <!-- Six factors -->

          <div class="priority-list">
            <div v-for="factor in factors" :key="factor.key" class="priority-row" :class="{ active: activeFactorKey === factor.key, }">
              <div class="priority-header">
                <div>
                  <strong>
                    {{ factor.label }}
                  </strong>

                  <span>
                    {{ factor.short_description }}
                  </span>
                </div>

                <b>
                  {{ priorities[factor.key] }} / {{ maxPriority }}

                  <span>
                    ·{{ priorityLabel(priorities[factor.key],) }}
                  </span>
                </b>
              </div>

              <input v-model.number="priorities[factor.key]
                " class="priority-slider" type="range" :min="minPriority" :max="maxPriority" step="1" :aria-label="`${factor.label} priority`
                  " :style="priorityTrackStyle(priorities[factor.key],)
                    " @input="handleManualChange(factor.key,) " />
            </div>
          </div>

          <div class="scenario-progress" aria-hidden="true">
            <span v-for="factor in factors" :key="factor.key" :class="{
              active:
                activeFactorKey === factor.key,
            }"></span>
          </div>
        </div>

        <!-- RIGHT -->
        <aside class="result-panel">
          <div>
            <p class="panel-eyebrow">
              WHAT CHANGES?
            </p>

            <h3>
              {{ result.title }}
            </h3>
          </div>
          <div class="example-area">
            <span>EXAMPLE AREA</span>
            <strong>Brunswick East</strong>
          </div>

          <div class="score-ring" :style="scoreRingStyle" aria-live="polite">
            <div class="score-ring-inner">
              <strong>
                {{ demoScore }}
              </strong>

              <span>
                /100
              </span>
            </div>
          </div>

          <div class="result-explanation">
            <strong>
              {{ result.explanation_title }}
            </strong>

            <p>
              {{ result.explanation }}
            </p>
          </div>

          <RouterLink :to="result.cta?.route || '/today'" class="result-cta">
            {{ result.cta?.label || 'Explore Melbourne Today' }}

            <span aria-hidden="true">
              →
            </span>
          </RouterLink>
        </aside>
      </div>
    </div>
  </section>
</template>

<style scoped>
.personalisation-section {
  padding: 78px 0 82px;

  border-top:
    1px solid var(--color-border);

  background:
    var(--color-bg);
}

.discovery-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(360px, 0.72fr);

  align-items: end;

  gap: clamp(50px, 7vw, 110px);

  margin-bottom: 48px;
}

.eyebrow,
.panel-eyebrow {
  margin: 0 0 20px;

  color: var(--color-primary);

  font-size: 11px;
  font-weight: 750;

  letter-spacing: 0.16em;

  text-transform: uppercase;
}

.discovery-heading h2 {
  max-width: 820px;

  margin: 0;

  color: var(--color-text);
  font-family: var(--font-body);

  font-size: clamp(44px, 4vw, 62px);

  font-weight: 750;

  line-height: 1.03;

  letter-spacing: -0.04em;
}

.discovery-heading h2 span {
  display: block;

  color: var(--color-primary);
}

.heading-description {
  margin: 0 0 4px;

  color: var(--color-text-secondary);

  font-size: 15px;

  line-height: 1.7;
}

/* -------------------------------- */
/* DEMO                             */
/* -------------------------------- */

.demo-shell {
  display: grid;

  grid-template-columns:
    minmax(0, 1.65fr) minmax(320px, 0.95fr);

  overflow: hidden;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  box-shadow:
    var(--shadow-md);
}

/* -------------------------------- */
/* LEFT PANEL                       */
/* -------------------------------- */

.priority-panel {
  padding: 34px;

  border-right:
    1px solid var(--color-border);
}

.panel-heading {
  display: flex;

  align-items: flex-start;
  justify-content: space-between;

  gap: 24px;

  margin-bottom: 22px;
}

.panel-heading .panel-eyebrow,
.result-panel .panel-eyebrow {
  margin-bottom: 8px;
}

.panel-heading h3,
.result-panel h3 {
  margin: 0;

  color: var(--color-text);
  font-family: var(--font-body);

  font-size: 26px;
  font-weight: 750;
  line-height: 1.2;
  letter-spacing: -0.025em;
}

.demo-control {
  min-height: 42px;

  padding: 0 18px;
  flex-shrink: 0;

  border:
    1px solid var(--color-border-strong);

  border-radius: 999px;

  color: var(--color-primary);

  background:
    var(--color-surface);

  font-size: 12px;
  font-weight: 600;

  transition:
    border-color var(--transition-fast),
    background var(--transition-fast);
}

.demo-control:hover {
  border-color:
    var(--color-primary);

  background:
    var(--color-primary-subtle);
}

/* Instruction */

.tutorial-message {
  margin-bottom: 18px;

  padding: 14px 16px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-primary-soft);

  color:
    var(--color-text);

  font-size: 13px;
  line-height: 1.55;
}

.tutorial-message strong { font-weight: 750;}

.tutorial-message span {
  color:
    var(--color-text-secondary);
}


.priority-list {
  display: flex;
  flex-direction: column;
}

.priority-row {
  padding: 16px 12px;

  border-radius:
    var(--radius-sm);
  transition:
    background var(--transition-normal);
}

.priority-row.active {
  background:
    var(--color-primary-soft);
}

.priority-header {
  margin-bottom: 11px;
  display: flex;

  align-items: flex-start;
  justify-content: space-between;

  gap: 22px;
}

.priority-header>div {
  display: flex;
  flex-direction: column;

  gap: 3px;
}

.priority-header strong {
  color:
    var(--color-text);

  font-size: 13px;
  font-weight: 700;
}

.priority-header div span {
  color:
    var(--color-text-secondary);

  font-size: 11px;
}

.priority-header b {
  color:
    var(--color-primary);

  font-size: 11px;
  font-weight: 700;

  white-space: nowrap;
}

.priority-header b span {
  font-weight: 600;
}

.priority-slider {
  width: 100%;
  height: 5px;
  margin: 0;
  display: block;
  appearance: none;
  -webkit-appearance: none;
  border-radius: 999px;
  outline: none;
  cursor: pointer;
}


.priority-slider::-webkit-slider-thumb {
  width: 15px;
  height: 15px;

  appearance: none;
  -webkit-appearance: none;

  border: 2px solid #ffffff;
  border-radius: 50%;

  background:
    var(--color-primary);

  box-shadow:
    0 0 0 1px var(--color-primary);
  cursor: grab;
}

.priority-slider::-webkit-slider-thumb:active {
  cursor: grabbing;
}

.priority-slider::-moz-range-thumb {
  width: 13px;
  height: 13px;

  border: 2px solid #ffffff;

  border-radius: 50%;

  background:
    var(--color-primary);

  box-shadow:
    0 0 0 1px var(--color-primary);

  cursor: grab;
}

.scenario-progress {
  margin-top: 20px;

  display: flex;

  gap: 6px;
}

.scenario-progress span {
  width: 28px;
  height: 3px;

  border-radius: 999px;

  background:
    var(--color-border);

  transition:
    width var(--transition-normal),
    background var(--transition-normal);
}

.scenario-progress span.active {
  width: 42px;

  background:
    var(--color-primary);
}

/* -------------------------------- */
/* RESULT PANEL                     */
/* -------------------------------- */

.result-panel {
  padding: 40px;

  display: flex;
  flex-direction: column;

  justify-content: center;

  background:
    var(--color-surface);
}

.score-ring {
  width: 116px;
  height: 116px;

  margin: 34px 0 30px;

  padding: 9px;

  border-radius: 50%;

  transition:
    background 0.6s ease;
}

.score-ring-inner {
  width: 100%;
  height: 100%;

  display: flex;

  flex-direction: column;

  align-items: center;
  justify-content: center;

  border-radius: 50%;

  background:
    var(--color-surface);
}

.score-ring-inner strong {
  color:
    var(--color-text);

  font-size: 39px;
  font-weight: 750;

  line-height: 1;
}

.score-ring-inner span {
  margin-top: 3px;

  color:
    var(--color-text-secondary);

  font-size: 12px;
}

.result-explanation {
  margin-bottom: 32px;
}

.result-explanation strong {
  display: block;

  margin-bottom: 6px;

  color:
    var(--color-text);

  font-size: 13px;
  font-weight: 750;
}

.result-explanation p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.65;
}

/* -------------------------------- */
/* CONDITIONS                       */
/* -------------------------------- */

.result-cta {
  width: 100%;
  min-height: 48px;

  padding: 0 18px;

  display: flex;

  align-items: center;
  justify-content: center;

  gap: 24px;

  border:
    1px solid var(--color-primary);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-primary);
  color: #ffffff;

  font-size: 13px;
  font-weight: 700;

  transition:
    background var(--transition-fast),
    transform var(--transition-fast);
}

.result-cta:hover {
  background:
    var(--color-primary-hover);

  transform:
    translateY(-1px);
}

.result-cta span {
  font-size: 17px;
}

.example-area {
  margin-top: 24px;
}

.example-area span {
  display: block;

  margin-bottom: 5px;

  color: var(--color-primary);

  font-size: 9px;
  font-weight: 750;

  letter-spacing: 0.12em;

  text-transform: uppercase;
}

.example-area strong {
  color: var(--color-text);

  font-size: 14px;
  font-weight: 700;
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 1000px) {

  .discovery-heading,
  .demo-shell {
    grid-template-columns: 1fr;
  }

  .discovery-heading {
    gap: 24px;
  }

  .heading-description {
    max-width: 760px;
  }

  .priority-panel {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }
}

@media (max-width: 700px) {
  .personalisation-section {
    padding: 62px 0 68px;
  }

  .discovery-heading {
    margin-bottom: 36px;
  }

  .discovery-heading h2 {
    font-size: clamp(39px,
        10vw,
        52px);
  }

  .heading-description {
    font-size: 14px;
  }

  .priority-panel,
  .result-panel {
    padding: 24px;
  }

  .panel-heading {
    align-items: stretch;

    flex-direction: column;
  }

  .demo-control {
    align-self: flex-start;
  }
}

@media (max-width: 480px) {
  .priority-header {
    gap: 10px;
  }

  .priority-header b {
    font-size: 10px;
  }

  .priority-header b span {
    display: none;
  }

  .score-ring {
    width: 100px;
    height: 100px;
  }

  .score-ring-inner strong {
    font-size: 34px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .priority-row,
  .scenario-progress span,
  .score-ring {
    transition: none;
  }
}
</style>
