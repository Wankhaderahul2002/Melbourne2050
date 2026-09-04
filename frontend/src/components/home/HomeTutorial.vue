<script setup>
import {
  computed,
  onMounted,
  onUnmounted,
  ref,
} from 'vue'

const steps = [
  {
    number: '01',
    label: 'Set priorities',
    title: 'Tell us what matters to you.',
    description:
      'Choose how important Population, Housing and Climate are to your idea of liveability.',
  },
  {
    number: '02',
    label: 'Explore Melbourne',
    title: 'See how areas compare.',
    description:
      'The map shows how Greater Melbourne areas align with your selected priorities.',
  },
  {
    number: '03',
    label: 'Understand your result',
    title: 'Select an area and look deeper.',
    description:
      'Select an area to see its Liveability Score and the Population, Housing and Climate conditions behind it.',
  },
]

const activeStep = ref(0)

const currentStep = computed(
  () => steps[activeStep.value],
)

let timer = null

function startTimer() {
  clearInterval(timer)

  timer = setInterval(() => {
    activeStep.value =
      (activeStep.value + 1) %
      steps.length
  }, 3000)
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
    <div class="tutorial-inner">

      <!-- Heading -->
      <div class="tutorial-heading">
        <div>
          <p class="eyebrow">
            HOW IT WORKS
          </p>

          <h2>
            From your priorities
            <span>
              to your view of Melbourne.
            </span>
          </h2>
        </div>

        <p class="heading-description">
          You do not need to understand the data or scoring
          before you begin. The experience is designed around
          three simple steps.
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
              {{ step.label }}
            </span>
          </button>
        </div>

        <!-- Demo -->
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
                      YOUR REQUIREMENTS
                    </span>

                    <strong>
                      What matters to you?
                    </strong>
                  </div>

                  <span class="visual-badge">
                    PRIORITIES
                  </span>
                </div>

                <div class="mini-slider">
                  <div>
                    <span>Population</span>
                    <strong>3 / 5</strong>
                  </div>

                  <div class="slider-track">
                    <span style="width: 60%"></span>

                    <i style="left: 60%"></i>
                  </div>
                </div>

                <div class="mini-slider">
                  <div>
                    <span>Housing</span>
                    <strong>5 / 5</strong>
                  </div>

                  <div class="slider-track">
                    <span style="width: 100%"></span>

                    <i style="left: 100%"></i>
                  </div>
                </div>

                <div class="mini-slider">
                  <div>
                    <span>Climate</span>
                    <strong>2 / 5</strong>
                  </div>

                  <div class="slider-track">
                    <span style="width: 40%"></span>

                    <i style="left: 40%"></i>
                  </div>
                </div>

                <p class="visual-note">
                  Your priority levels control how strongly
                  each factor contributes to your overall
                  Liveability Score.
                </p>
              </div>

              <!-- STEP 2 -->
              <div v-else-if="activeStep === 1" key="map" class="visual-card map-visual">
                <div class="visual-header">
                  <div>
                    <span>
                      GREATER MELBOURNE
                    </span>

                    <strong>
                      Liveability map
                    </strong>
                  </div>

                  <span class="visual-badge">
                    2026
                  </span>
                </div>

                <div class="mini-map">
                  <div class="map-shape shape-one"></div>

                  <div class="map-shape shape-two"></div>

                  <div class="map-shape shape-three"></div>

                  <div class="map-shape shape-four"></div>

                  <div class="map-shape shape-five"></div>

                  <div class="map-hover">
                    <span>
                      Brunswick East
                    </span>

                    <strong>
                      76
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
              <div v-else key="result" class="visual-card result-visual">
                <div class="visual-header">
                  <div>
                    <span>
                      PERSONAL FIT
                    </span>

                    <strong>
                      Liveability Score
                    </strong>
                  </div>

                  <span class="visual-badge">
                    SELECTED AREA
                  </span>
                </div>

                <div class="selected-result">
                  <div class="mini-score-ring">
                    <div>
                      <strong>
                        76
                      </strong>

                      <span>
                        / 100
                      </span>
                    </div>
                  </div>

                  <div>
                    <h4>
                      Brunswick East
                    </h4>

                    <span class="high-label">
                      HIGH
                    </span>
                  </div>
                </div>

                <div class="result-factor">
                  <div>
                    <span>
                      Population condition
                    </span>

                    <strong>
                      72
                    </strong>
                  </div>

                  <div class="result-track">
                    <span style="width: 72%"></span>
                  </div>
                </div>

                <div class="result-factor">
                  <div>
                    <span>
                      Housing condition
                    </span>

                    <strong>
                      61
                    </strong>
                  </div>

                  <div class="result-track">
                    <span style="width: 61%"></span>
                  </div>
                </div>

                <div class="result-factor">
                  <div>
                    <span>
                      Climate condition
                    </span>

                    <strong>
                      84
                    </strong>
                  </div>

                  <div class="result-track">
                    <span style="width: 84%"></span>
                  </div>
                </div>

                <p class="visual-note">
                  The overall score helps compare areas,
                  while the factor scores show what sits
                  behind the result.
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
  padding: 68px 0 74px;

  border-top:
    1px solid var(--color-border);
}

.tutorial-inner {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.tutorial-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(300px, 0.62fr);

  gap: clamp(45px,
      7vw,
      100px);

  align-items: end;

  margin-bottom: 36px;
}

.eyebrow {
  margin: 0 0 12px;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.tutorial-heading h2 {
  max-width: 800px;

  margin: 0;

  font-family:
    var(--font-display);

  font-size: clamp(38px,
      3.6vw,
      52px);

  line-height: 1.05;

  letter-spacing: -0.035em;
}

.tutorial-heading h2 span {
  display: block;

  color:
    var(--color-primary);
}

.heading-description {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 14px;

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
    var(--radius-lg);

  background:
    var(--color-surface);

  box-shadow:
    0 24px 55px rgba(0, 0, 0, 0.16);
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
  min-height: 58px;

  padding: 0 22px;

  display: flex;

  align-items: center;

  gap: 12px;

  border: 0;

  border-right:
    1px solid var(--color-border);

  background:
    transparent;

  color:
    var(--color-text-secondary);

  cursor: pointer;

  text-align: left;

  transition:
    background 0.2s ease,
    color 0.2s ease;
}

.step-button:last-child {
  border-right: 0;
}

.step-button:hover {
  background:
    color-mix(in srgb,
      var(--color-primary) 4%,
      transparent);
}

.step-button.active {
  background:
    color-mix(in srgb,
      var(--color-primary) 8%,
      transparent);

  color:
    var(--color-text);
}

.step-number {
  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;
}

.step-label {
  font-size: 11px;
  font-weight: 700;
}

/* -------------------------------- */
/* MAIN DEMO                        */
/* -------------------------------- */

.tutorial-demo {
  display: grid;

  grid-template-columns:
    minmax(280px, 0.55fr) minmax(0, 1fr);

  min-height: 390px;
}

/* Explanation */

.demo-copy {
  padding: 34px;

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
  font-weight: 700;

  letter-spacing: 0.12em;
}

.demo-copy h3 {
  max-width: 360px;

  margin: 0 0 14px;

  font-family:
    var(--font-display);

  font-size: 30px;

  line-height: 1.12;
}

.demo-copy p {
  max-width: 390px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 12px;

  line-height: 1.7;
}

.demo-progress {
  display: flex;

  gap: 6px;

  margin-top: 26px;
}

.demo-progress span {
  width: 24px;
  height: 3px;

  border-radius: 999px;

  background:
    var(--color-border);

  transition:
    width 0.3s ease,
    background 0.3s ease;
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
  padding: 30px;

  display: flex;

  align-items: center;
  justify-content: center;

  background:
    var(--color-surface-dark);
}

.visual-card {
  width: min(100%,
      540px);

  padding: 22px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-md);

  background:
    var(--color-surface);

  box-shadow:
    0 16px 38px rgba(0, 0, 0, 0.2);
}

.visual-header {
  display: flex;

  justify-content: space-between;
  align-items: flex-start;

  gap: 20px;

  margin-bottom: 22px;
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
  font-weight: 700;

  letter-spacing: 0.09em;
}

.visual-header strong {
  font-family:
    var(--font-display);

  font-size: 20px;
}

.visual-badge {
  padding: 5px 7px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  white-space: nowrap;
}

/* -------------------------------- */
/* PRIORITY VISUAL                  */
/* -------------------------------- */

.mini-slider {
  margin-bottom: 18px;
}

.mini-slider>div:first-child {
  display: flex;

  justify-content: space-between;

  margin-bottom: 8px;

  color:
    var(--color-text-secondary);

  font-size: 11px;
}

.mini-slider strong {
  color:
    var(--color-primary);
}

.slider-track {
  height: 4px;

  position: relative;

  border-radius: 999px;

  background: #162b3b;
}

.slider-track>span {
  height: 100%;

  display: block;

  border-radius: inherit;

  background:
    var(--color-primary);
}

.slider-track i {
  width: 14px;
  height: 14px;

  position: absolute;

  top: 50%;

  border:
    3px solid var(--color-surface);

  border-radius: 50%;

  background:
    var(--color-primary);

  transform:
    translate(-50%, -50%);
}

.visual-note {
  margin: 20px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;

  line-height: 1.55;
}

/* -------------------------------- */
/* MAP VISUAL                       */
/* -------------------------------- */

.mini-map {
  height: 230px;

  position: relative;

  overflow: hidden;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background: #071721;
}

.map-shape {
  position: absolute;

  opacity: 0.85;

  border:
    1px solid rgba(255, 255, 255, 0.25);
}

.shape-one {
  width: 38%;
  height: 45%;

  left: 5%;
  top: 7%;

  background: #2f8f7b;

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

  background: #d99a2b;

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

  background: #8b5cf6;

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

  background: #b84a4a;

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

  background: #2f8f7b;

  clip-path:
    polygon(15% 0,
      100% 10%,
      82% 100%,
      0 85%);
}

.map-hover {
  position: absolute;

  left: 50%;
  top: 48%;

  transform:
    translate(-50%, -50%);

  min-width: 150px;

  padding: 9px 11px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 20px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background: #0b1d2b;

  font-size: 10px;
}

.map-hover strong {
  color: #2f8f7b;

  font-family:
    var(--font-display);

  font-size: 18px;
}

.mini-legend {
  display: flex;

  flex-wrap: wrap;

  gap: 13px;

  margin-top: 12px;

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
  background: #b84a4a;
}

.medium {
  background: #d99a2b;
}

.high {
  background: #2f8f7b;
}

.recommended {
  background: #8b5cf6;
}

/* -------------------------------- */
/* RESULT VISUAL                    */
/* -------------------------------- */

.selected-result {
  display: flex;

  align-items: center;

  gap: 18px;

  margin-bottom: 22px;
}

.mini-score-ring {
  width: 74px;
  height: 74px;

  padding: 6px;

  flex-shrink: 0;

  border-radius: 50%;

  background:
    conic-gradient(#2f8f7b 273deg,
      #162b3b 0deg);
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
  font-family:
    var(--font-display);

  font-size: 24px;
}

.mini-score-ring span {
  color:
    var(--color-text-secondary);

  font-size: 9px;
}

.selected-result h4 {
  margin: 0 0 7px;

  font-family:
    var(--font-display);

  font-size: 20px;
}

.high-label {
  color: #2f8f7b;

  font-size: 9px;
  font-weight: 700;
}

.result-factor {
  margin-bottom: 12px;
}

.result-factor>div:first-child {
  display: flex;

  justify-content: space-between;

  margin-bottom: 6px;

  color:
    var(--color-text-secondary);

  font-size: 10px;
}

.result-factor strong {
  color:
    var(--color-text);
}

.result-track {
  height: 4px;

  overflow: hidden;

  border-radius: 999px;

  background: #162b3b;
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
    gap: 22px;
  }

  .demo-copy {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }
}

@media (max-width: 700px) {
  .tutorial-section {
    padding: 60px 0 68px;
  }

  .tutorial-inner {
    width: min(calc(100% - 40px),
        var(--container-width));
  }

  .tutorial-heading h2 {
    font-size: 38px;
  }

  .heading-description {
    font-size: 13px;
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

@media (prefers-reduced-motion: reduce) {

  .demo-enter-active,
  .demo-leave-active {
    transition: none;
  }
}
</style>
