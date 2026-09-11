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

const activeStep = ref(0)

/* -------------------------------------------------------
 * CONTENT
 * ----------------------------------------------------- */

const section = computed(() => { return props.home?.how_it_works || {} })

const factors = computed(() => {
  return [...(props.home?.factors || [])]
    .sort((a, b) => a.order - b.order)
})

const steps = computed(() => {
  return [...(section.value?.steps || [])]
    .sort((a, b) => a.order - b.order)
    .map((step, index) => ({
      ...step,
      number: String(index + 1).padStart(2, '0'),
    }))
})

const currentStep = computed(() => { return steps.value[activeStep.value] || {} })

const priorities = computed(() => {
  return (
    props.home?.priorities_demo ?.default_priorities || {}
  )
})

const factorScores = computed(() => {
  return (
    props.home?.priorities_demo ?.example_factor_scores || {}
  )
})

/* -------------------------------------------------------
 * EXAMPLE RESULT
 * ----------------------------------------------------- */

const exampleScore = computed(() => {
  let weightedTotal = 0
  let totalWeight = 0

  factors.value.forEach((factor) => {
    const score = Number( factorScores.value[factor.key] ?? 0, )

    const weight = Number( priorities.value[factor.key] ?? 0, )

    weightedTotal += score * weight
    totalWeight += weight
  })

  if (!totalWeight) {
    return 0
  }

  return Math.round( weightedTotal / totalWeight, )
})

const scoreRingStyle = computed(() => ({
  background: `conic-gradient(
    var(--color-high)
    ${exampleScore.value * 3.6}deg,
    var(--color-border) 0deg
  )`,
}))

/* -------------------------------------------------------
 * DISPLAY HELPERS
 * ----------------------------------------------------- */

function priorityWidth(value) {
  const numericValue = Number(value || 1)

  return `${((numericValue - 1) / 4) * 100}%`
}

function scoreWidth(value) {
  return `${Number(value || 0)}%`
}

/* -------------------------------------------------------
 * AUTO TUTORIAL
 * ----------------------------------------------------- */

let timer = null

function startTimer() {
  clearInterval(timer)

  timer = setInterval(() => {
    if (!steps.value.length) {
      return
    }

    activeStep.value =
      (activeStep.value + 1) %
      steps.value.length
  }, 2000)
}

function selectStep(index) {
  activeStep.value = index
  startTimer()
}

onMounted(() => {
  startTimer()
})

onUnmounted(() => {
  clearInterval(timer)
})
</script>

<template>
  <section class="tutorial-section">
    <div class="page-container">

      <!-- Heading -->
      <div class="tutorial-heading">
        <div>
          <p class="eyebrow">
            {{ section.eyebrow }}
          </p>

          <h2>
            From your priorities
            <span>
              to your view of Melbourne.
            </span>
          </h2>
        </div>

        <p class="heading-description">
          {{ section.description }}
        </p>
      </div>

      <!-- Tutorial -->
      <div class="tutorial-shell">

        <!-- Navigation -->
        <div class="step-navigation">
          <button v-for="(step, index) in steps" :key="step.number" type="button" class="step-button" :class="{
            active:
              activeStep === index,
          }" @click="selectStep(index)">
            <span class="step-number">
              {{ step.number }}
            </span>

            <span class="step-label">
              {{ step.title }}
            </span>
          </button>
        </div>

        <!-- Main content -->
        <div class="tutorial-demo">

          <!-- Explanation -->
          <div class="demo-copy">
            <span class="demo-step">
              STEP {{ currentStep.number }}
            </span>

            <h3>
              {{ currentStep.title }}
            </h3>

            <p>
              {{ currentStep.description }}
            </p>

            <div class="demo-progress">
              <span v-for="(_, index) in steps" :key="index" :class="{
                active:
                  activeStep === index,
              }"></span>
            </div>
          </div>

          <!-- Visual -->
          <div class="demo-visual">
            <Transition name="demo" mode="out-in">

              <!-- STEP 1 -->
              <div v-if="activeStep === 0" key="priorities" class="visual-card priorities-visual">
                <div class="visual-header">
                  <div>
                    <span>
                      YOUR PRIORITIES
                    </span>

                    <strong>
                      What matters to you?
                    </strong>
                  </div>

                  <span class="visual-badge">
                    1–5
                  </span>
                </div>

                <div class="mini-priorities">
                  <div v-for="factor in factors" :key="factor.key" class="mini-slider">
                    <div class="mini-slider-heading">
                      <span> {{ factor.label  }}
                      </span>
                      <strong> {{ priorities[ factor.key ] }} / 5 </strong>
                    </div>

                    <div class="slider-track">
                      <span :style="{
                        width: priorityWidth( priorities[ factor.key ], ), }"></span>

                      <i :style="{ left: priorityWidth( priorities[ factor.key ], ), }"></i>
                    </div>
                  </div>
                </div>

                <p class="visual-note">
                  Your priorities control how
                  strongly each factor contributes
                  to your personalised Liveability
                  Score.
                </p>
              </div>

              <!-- STEP 2 -->
              <div v-else-if="activeStep === 1" key="map" class="visual-card">
                <div class="visual-header">
                  <div>
                    <span>
                      GREATER MELBOURNE
                    </span>

                    <strong>
                      Explore areas
                    </strong>
                  </div>

                  <span class="visual-badge">
                    2026
                  </span>
                </div>

                <div class="map-toolbar">
                  <div class="map-search">
                    Search an area
                  </div>
                  <span> Top 5 </span>
                </div>

                <div class="mini-map">
                  <div class="map-shape shape-one"></div>

                  <div class="map-shape shape-two"></div>

                  <div class="map-shape shape-three"></div>

                  <div class="map-shape shape-four"></div>

                  <div class="map-shape shape-five"></div>

                  <div class="map-hover">
                    <div>
                      <span>
                        Brunswick East
                      </span>
                      <small>
                        Selected area
                      </small>
                    </div>

                    <strong>
                      {{ exampleScore }}
                    </strong>
                  </div>
                </div>

                <div class="mini-legend">
                  <span>
                    <i class="low"></i>
                    Low
                  </span>

                  <span>
                    <i class="medium"></i>
                    Medium
                  </span>

                  <span>
                    <i class="high"></i>
                    High
                  </span>

                  <span>
                    <i class="recommended"></i>
                    Recommended
                  </span>
                </div>
              </div>

              <!-- STEP 3 -->
              <div v-else key="result" class="visual-card">
                <div class="visual-header">
                  <div>
                    <span>
                      SELECTED AREA
                    </span>

                    <strong>
                      Understand the result
                    </strong>
                  </div>

                  <span class="visual-badge">
                    2026
                  </span>
                </div>

                <div class="selected-result">
                  <div class="mini-score-ring" :style="scoreRingStyle">
                    <div>
                      <strong>
                        {{ exampleScore }}
                      </strong>

                      <span>
                        / 100
                      </span>
                    </div>
                  </div>

                  <div class="selected-area-copy">
                    <span>
                      LIVEABILITY SCORE
                    </span>

                    <h4>
                      Brunswick East
                    </h4>

                    <strong>
                      HIGH
                    </strong>
                  </div>
                </div>

                <div class="result-factors">
                  <div v-for="factor in factors" :key="factor.key" class="result-factor">
                    <div>
                      <span>
                        {{ factor.label }}
                      </span>

                      <strong>
                        {{ factorScores[ factor.key ] }}
                      </strong>
                    </div>

                    <div class="result-track">
                      <span :style="{ width: scoreWidth( factorScores[ factor.key ], ), }"></span>
                    </div>
                  </div>
                </div>

                <p class="visual-note">
                  The overall score shows your
                  personalised result, while the
                  six factor scores show what sits
                  behind it.
                </p>
              </div>

            </Transition>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.tutorial-section {
  padding: 78px 0 82px;

  border-top:
    1px solid var(--color-border);

  background:
    var(--color-bg);
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.tutorial-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(360px, 0.72fr);

  gap: clamp(50px,
      7vw,
      110px);

  align-items: end;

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

.tutorial-heading h2 {
  max-width: 820px;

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

.tutorial-heading h2 span {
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
/* SHELL                            */
/* -------------------------------- */

.tutorial-shell {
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
/* STEP NAVIGATION                  */
/* -------------------------------- */

.step-navigation {
  display: grid;

  grid-template-columns:
    repeat(3, 1fr);

  border-bottom:
    1px solid var(--color-border);
}

.step-button {
  min-height: 60px;

  padding: 0 22px;

  display: flex;
  align-items: center;

  gap: 12px;

  border: 0;

  border-right:
    1px solid var(--color-border);

  background:
    var(--color-surface);

  color:
    var(--color-text-secondary);

  text-align: left;

  transition:
    background var(--transition-fast),
    color var(--transition-fast);
}

.step-button:last-child {
  border-right: 0;
}

.step-button:hover {
  background:
    var(--color-primary-subtle);
}

.step-button.active {
  color:
    var(--color-text);

  background:
    var(--color-primary-soft);
}

.step-number {
  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 750;
}

.step-label {
  font-size: 11px;
  font-weight: 700;
}

/* -------------------------------- */
/* MAIN DEMO                        */
/* -------------------------------- */

.tutorial-demo {
  min-height: 470px;

  display: grid;

  grid-template-columns:
    minmax(280px, 0.55fr) minmax(0, 1fr);
}

/* Explanation */

.demo-copy {
  padding: 38px 34px;

  display: flex;

  flex-direction: column;

  justify-content: center;

  border-right:
    1px solid var(--color-border);
}

.demo-step {
  margin-bottom: 12px;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 750;

  letter-spacing: 0.12em;
}

.demo-copy h3 {
  max-width: 360px;

  margin: 0 0 14px;

  color:
    var(--color-text);

  font-family:
    var(--font-body);

  font-size: 30px;
  font-weight: 750;

  line-height: 1.12;

  letter-spacing: -0.025em;
}

.demo-copy p {
  max-width: 390px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.7;
}

.demo-progress {
  margin-top: 26px;

  display: flex;

  gap: 6px;
}

.demo-progress span {
  width: 24px;
  height: 3px;

  border-radius: 999px;

  background:
    var(--color-border);

  transition:
    width var(--transition-normal),
    background var(--transition-normal);
}

.demo-progress span.active {
  width: 48px;

  background:
    var(--color-primary);
}

/* -------------------------------- */
/* VISUAL                           */
/* -------------------------------- */

.demo-visual {
  padding: 34px;

  display: flex;

  align-items: center;
  justify-content: center;

  background:
    var(--color-surface-soft);
}

.visual-card {
  width: min(100%,
      570px);

  padding: 24px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  box-shadow:
    var(--shadow-lg);
}

.visual-header {
  margin-bottom: 22px;

  display: flex;

  align-items: flex-start;
  justify-content: space-between;

  gap: 20px;
}

.visual-header>div {
  display: flex;

  flex-direction: column;

  gap: 5px;
}

.visual-header span {
  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 750;

  letter-spacing: 0.11em;

  text-transform: uppercase;
}

.visual-header strong {
  color:
    var(--color-text);

  font-size: 20px;
  font-weight: 750;
}

.visual-badge {
  padding: 5px 8px;

  border:
    1px solid var(--color-border-strong);

  border-radius:
    var(--radius-sm);

  white-space: nowrap;
}

/* -------------------------------- */
/* PRIORITY VISUAL                  */
/* -------------------------------- */

.mini-priorities {
  display: grid;

  grid-template-columns:
    repeat(2, 1fr);

  gap: 18px 22px;
}

.mini-slider-heading {
  margin-bottom: 8px;

  display: flex;

  justify-content: space-between;

  gap: 12px;

  color:
    var(--color-text-secondary);

  font-size: 10px;
}

.mini-slider-heading strong {
  color:
    var(--color-primary);
}

.slider-track {
  height: 4px;

  position: relative;

  border-radius: 999px;

  background: var(--color-border);
}

.slider-track>span {
  height: 100%;

  display: block;

  border-radius: inherit;

  background:
    var(--color-primary);
}

.slider-track i {
  width: 13px;
  height: 13px;

  position: absolute;

  top: 50%;

  border: 2px solid #ffffff;

  border-radius: 50%;

  background:
    var(--color-primary);

  box-shadow: 0 0 0 1px var(--color-primary);

  transform:
    translate(-50%, -50%);
}

.visual-note {
  margin: 22px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;

  line-height: 1.6;
}

/* -------------------------------- */
/* MAP VISUAL                       */
/* -------------------------------- */

.map-toolbar {
  margin-bottom: 12px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 10px;
}

.map-search {
  min-height: 30px;

  padding: 0 12px;

  display: flex;

  align-items: center;

  flex: 1;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  color:
    var(--color-muted);

  font-size: 9px;
}

.map-toolbar>span {
  padding: 7px 10px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 700;
}

.mini-map {
  height: 230px;

  position: relative;

  overflow: hidden;

  border-radius:
    var(--radius-sm);

  background: #dfe9e5;
}

.map-shape {
  position: absolute;

  opacity: 0.92;

  border:
    2px solid rgba(255, 255, 255, 0.8);
}

.shape-one {
  width: 38%;
  height: 45%;

  left: 5%;
  top: 7%;

  background: var(--color-high);

  clip-path:
    polygon(0 10%,
      85% 0,
      100% 80%,
      20% 100%);
}

.shape-two {
  width: 37%;
  height: 43%;

  left: 37%;
  top: 4%;

  background: var(--color-medium);

  clip-path:
    polygon(10% 0,
      100% 15%,
      80% 100%,
      0 78%);
}

.shape-three {
  width: 31%;
  height: 48%;

  right: 2%;
  top: 15%;

  background: var(--color-recommended);

  clip-path:
    polygon(15% 0,
      100% 10%,
      85% 100%,
      0 75%);
}

.shape-four {
  width: 42%;
  height: 45%;

  left: 10%;
  bottom: 2%;

  background: var(--color-low);

  clip-path:
    polygon(5% 0,
      100% 15%,
      80% 100%,
      0 75%);
}

.shape-five {
  width: 43%;
  height: 46%;

  right: 8%;
  bottom: 0;

  background: var(--color-high);

  clip-path:
    polygon(15% 0,
      100% 10%,
      82% 100%,
      0 85%);
}

.map-hover {
  min-width: 175px;

  padding: 10px 12px;

  position: absolute;

  left: 50%;
  top: 49%;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 20px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background: var(--color-surface);

  box-shadow: var(--shadow-md);

  transform: translate(-50%, -50%);
}

.map-hover>div {
  display: flex;

  flex-direction: column;

  gap: 2px;
}

.map-hover span {
  color: var(--color-text);

  font-size: 10px;
  font-weight: 700;
}

.map-hover small {
  color: var(--color-muted);

  font-size: 8px;
}

.map-hover strong {
  color: var(--color-primary);

  font-size: 18px;
}

.mini-legend {
  margin-top: 12px;

  display: flex;

  flex-wrap: wrap;

  gap: 13px;

  color:
    var(--color-text-secondary);

  font-size: 9px;
}

.mini-legend span {
  display: flex;

  align-items: center;

  gap: 5px;
}

.mini-legend i {
  width: 7px;
  height: 7px;

  border-radius: 2px;
}

.low {
  background: var(--color-low);
}

.medium {
  background: var(--color-medium);
}

.high {
  background: var(--color-high);
}

.recommended {
  background: var(--color-recommended);
}

/* -------------------------------- */
/* RESULT VISUAL                    */
/* -------------------------------- */

.selected-result {
  margin-bottom: 20px;

  display: flex;

  align-items: center;

  gap: 18px;
}

.mini-score-ring {
  width: 78px;
  height: 78px;

  padding: 6px;

  flex-shrink: 0;

  border-radius: 50%;
}

.mini-score-ring>div {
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

.mini-score-ring strong {
  color: var(--color-text);

  font-size: 24px;
}

.mini-score-ring span {
  color:
    var(--color-text-secondary);

  font-size: 9px;
}

.selected-area-copy>span {
  color: var(--color-muted);

  font-size: 8px;
  font-weight: 700;

  letter-spacing: 0.08em;
}

.selected-area-copy h4 {
  margin: 4px 0;

  color: var(--color-text);

  font-size: 20px;
  font-weight: 750;
}

.selected-area-copy>strong {
  color: var(--color-high);

  font-size: 9px;
}

.result-factors {
  display: grid;

  grid-template-columns: repeat(2, 1fr);

  gap: 14px 20px;
}

.result-factor>div:first-child {
  margin-bottom: 6px;

  display: flex;

  justify-content: space-between;

  gap: 10px;

  color:
    var(--color-text-secondary);

  font-size: 9px;
}

.result-factor strong {
  color:
    var(--color-text);
}

.result-track {
  height: 4px;

  overflow: hidden;

  border-radius: 999px;

  background: var(--color-border);
}

.result-track span {
  height: 100%;

  display: block;

  border-radius: inherit;

  background:
    var(--color-primary);
}

/* -------------------------------- */
/* TRANSITION                       */
/* -------------------------------- */

.demo-enter-active,
.demo-leave-active {
  transition:
    opacity 0.22s ease,
    transform 0.22s ease;
}

.demo-enter-from {
  opacity: 0;

  transform:
    translateY(8px);
}

.demo-leave-to {
  opacity: 0;

  transform:
    translateY(-6px);
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 900px) {

  .tutorial-heading,
  .tutorial-demo {
    grid-template-columns: 1fr;
  }

  .tutorial-heading {
    gap: 24px;
  }

  .demo-copy {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }
}

@media (max-width: 700px) {
  .tutorial-section {
    padding: 62px 0 68px;
  }

  .tutorial-heading {
    margin-bottom: 36px;
  }

  .tutorial-heading h2 {
    font-size: clamp(39px, 10vw, 52px);
  }

  .heading-description {
    font-size: 14px;
  }

  .step-navigation {
    grid-template-columns: 1fr;
  }

  .step-button {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }

  .step-button:last-child {
    border-bottom: 0;
  }

  .demo-copy,
  .demo-visual {
    padding: 24px 22px;
  }
}

@media (max-width: 520px) {

  .mini-priorities,
  .result-factors {
    grid-template-columns: 1fr;
  }

  .visual-card {
    padding: 20px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .demo-enter-active,
  .demo-leave-active {
    transition: none;
  }
}
</style>
