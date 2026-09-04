<script setup>
import {
  computed,
  onMounted,
  onUnmounted,
  ref,
} from 'vue'

import {
  calculateLiveabilityScore,
} from '@/utils/liveabilityScore'

defineProps({
  cards: {
    type: Array,
    required: true,
  },
})

const scenarios = [
  {
    label: 'Balanced priorities',

    population: 3,
    housing: 3,
    climate: 3,

    title: 'Start with equal importance',

    description:
      'Population, Housing and Climate contribute equally to the Liveability Score.',
  },

  {
    label: 'Housing matters most',

    population: 2,
    housing: 5,
    climate: 2,

    title: 'Now Housing matters more',

    description:
      'The Housing condition now has a stronger influence on the overall result.',
  },

  {
    label: 'Climate matters most',

    population: 2,
    housing: 2,
    climate: 5,

    title: 'Now Climate matters more',

    description:
      'The underlying suburb data has not changed. Only your priorities have changed.',
  },
]

const activeScenarioIndex = ref(0)

const factorScores = {
  population: 72,
  housing: 61,
  climate: 84,
}

const activeScenario = computed(
  () =>
    scenarios[
    activeScenarioIndex.value
    ],
)

const demoScore = computed(() =>
  calculateLiveabilityScore(
    factorScores,
    {
      population:
        activeScenario.value.population,

      housing:
        activeScenario.value.housing,

      climate:
        activeScenario.value.climate,
    },
  ),
)

const scoreCategory = computed(() => {
  const score = demoScore.value

  if (score >= 85) {
    return {
      label: 'Recommended',
      color: '#8b5cf6',
    }
  }

  if (score >= 65) {
    return {
      label: 'High',
      color: '#2f8f7b',
    }
  }

  if (score >= 40) {
    return {
      label: 'Medium',
      color: '#d99a2b',
    }
  }

  return {
    label: 'Low',
    color: '#b84a4a',
  }
})

const scoreRingStyle = computed(() => ({
  background: `conic-gradient(
    ${scoreCategory.value.color}
    ${demoScore.value * 3.6}deg,
    #162b3b 0deg
  )`,
}))

function priorityWidth(value) {
  return `${(value / 5) * 100}%`
}

let animationTimer = null

onMounted(() => {
  animationTimer = setInterval(() => {
    activeScenarioIndex.value =
      (
        activeScenarioIndex.value + 1
      ) % scenarios.length
  }, 2000)
})

onUnmounted(() => {
  if (animationTimer) {
    clearInterval(animationTimer)
  }
})
</script>

<template>
  <section class="personalisation-section">
    <div class="personalisation-inner">

      <!-- Heading -->
      <div class="section-heading">
        <div>
          <p class="eyebrow">
            YOUR PRIORITIES
          </p>

          <h2>
            Liveability means something
            <span>
              different to everyone.
            </span>
          </h2>
        </div>

        <div class="heading-copy">
          <p>
            Two people can look at the same suburb
            and value it differently.
          </p>

          <p>
            Melbourne Liveability keeps the area's
            underlying conditions fixed, while changing
            how strongly each factor contributes based
            on what matters to you.
          </p>
        </div>
      </div>

      <!-- Animated demo -->
      <div class="demo-shell">

        <!-- LEFT -->
        <div class="priority-panel">
          <div class="panel-heading">
            <div>
              <p class="panel-eyebrow">
                WATCH HOW IT WORKS
              </p>

              <h3>
                Your priorities change.
              </h3>
            </div>

            <span class="animation-label">
              AUTO DEMO
            </span>
          </div>

          <div class="scenario-message">
            <span class="scenario-number">
              0{{ activeScenarioIndex + 1 }}
            </span>

            <div>
              <strong>
                {{ activeScenario.title }}
              </strong>

              <p>
                {{ activeScenario.description }}
              </p>
            </div>
          </div>

          <!-- Population -->
          <div class="priority-row">
            <div class="priority-header">
              <div>
                <strong>
                  Population
                </strong>

                <span>
                  Population conditions and growth pressure
                </span>
              </div>

              <b>
                {{ activeScenario.population }} / 5
              </b>
            </div>

            <div class="priority-track">
              <span class="priority-fill" :style="{
                width: priorityWidth(
                  activeScenario.population
                ),
              }"></span>

              <span class="priority-point" :style="{
                left: priorityWidth(
                  activeScenario.population
                ),
              }"></span>
            </div>
          </div>

          <!-- Housing -->
          <div class="priority-row">
            <div class="priority-header">
              <div>
                <strong>
                  Housing
                </strong>

                <span>
                  Housing conditions across the area
                </span>
              </div>

              <b>
                {{ activeScenario.housing }} / 5
              </b>
            </div>

            <div class="priority-track">
              <span class="priority-fill" :style="{
                width: priorityWidth(
                  activeScenario.housing
                ),
              }"></span>

              <span class="priority-point" :style="{
                left: priorityWidth(
                  activeScenario.housing
                ),
              }"></span>
            </div>
          </div>

          <!-- Climate -->
          <div class="priority-row">
            <div class="priority-header">
              <div>
                <strong>
                  Climate
                </strong>

                <span>
                  Climate and environmental conditions
                </span>
              </div>

              <b>
                {{ activeScenario.climate }} / 5
              </b>
            </div>

            <div class="priority-track">
              <span class="priority-fill" :style="{
                width: priorityWidth(
                  activeScenario.climate
                ),
              }"></span>

              <span class="priority-point" :style="{
                left: priorityWidth(
                  activeScenario.climate
                ),
              }"></span>
            </div>
          </div>

          <div class="scenario-progress">
            <span v-for="(_, index) in scenarios" :key="index" :class="{
              active:
                index === activeScenarioIndex,
            }"></span>
          </div>
        </div>

        <!-- RIGHT -->
        <div class="result-panel">
          <div class="result-heading">
            <div>
              <p class="panel-eyebrow">
                WHAT CHANGES?
              </p>

              <h3>
                The Liveability Score.
              </h3>
            </div>

            <span class="example-area">
              Example · Brunswick East
            </span>
          </div>

          <div class="result-score">
            <div class="score-ring" :style="scoreRingStyle">
              <div class="score-ring-inner">
                <strong>
                  {{ demoScore }}
                </strong>

                <span>
                  / 100
                </span>
              </div>
            </div>

            <div class="score-information">
              <span class="score-category" :style="{
                color:
                  scoreCategory.color,

                borderColor:
                  scoreCategory.color,
              }">
                {{ scoreCategory.label }}
              </span>

              <h4>
                Your Liveability Score
              </h4>

              <p>
                This score responds to the importance
                you place on each factor.
              </p>
            </div>
          </div>

          <!-- Fixed suburb conditions -->
          <div class="conditions">
            <div class="conditions-heading">
              <div>
                <span>
                  SUBURB CONDITIONS
                </span>

                <strong>
                  These do not change
                </strong>
              </div>

              <p>
                These scores describe the area itself.
                Changing your priorities does not change
                the underlying data.
              </p>
            </div>

            <div class="condition">
              <div>
                <span>
                  Population
                </span>

                <strong>
                  {{ factorScores.population }}
                </strong>
              </div>

              <div class="condition-track">
                <span :style="{
                  width:
                    `${factorScores.population}%`,
                }"></span>
              </div>
            </div>

            <div class="condition">
              <div>
                <span>
                  Housing
                </span>

                <strong>
                  {{ factorScores.housing }}
                </strong>
              </div>

              <div class="condition-track">
                <span :style="{
                  width:
                    `${factorScores.housing}%`,
                }"></span>
              </div>
            </div>

            <div class="condition">
              <div>
                <span>
                  Climate
                </span>

                <strong>
                  {{ factorScores.climate }}
                </strong>
              </div>

              <div class="condition-track">
                <span :style="{
                  width:
                    `${factorScores.climate}%`,
                }"></span>
              </div>
            </div>
          </div>

          <div class="key-message">
            <span aria-hidden="true">
              i
            </span>

            <p>
              <strong>
                Same suburb. Same underlying data.
              </strong>

              Different priorities can produce a
              different overall Liveability Score.
            </p>
          </div>
        </div>
      </div>

      <div class="bottom-explanation">
        <span class="explanation-line"></span>

        <p>
          This is why Melbourne Liveability does not
          simply tell you which suburb is “best”.
          <strong>
            It helps you explore which areas better
            align with your priorities.
          </strong>
        </p>

        <span class="explanation-line"></span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.personalisation-section {
  padding: 72px 0 76px;

  border-top:
    1px solid var(--color-border);

  background:
    linear-gradient(180deg,
      transparent,
      color-mix(in srgb,
        var(--color-surface) 35%,
        transparent),
      transparent);
}

.personalisation-inner {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.section-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(300px, 0.68fr);

  align-items: end;

  gap: clamp(45px,
      7vw,
      100px);

  margin-bottom: 36px;
}

.eyebrow,
.panel-eyebrow {
  margin: 0 0 12px;

  color: var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.section-heading h2 {
  max-width: 760px;

  margin: 0;

  font-family:
    var(--font-display);

  font-size: clamp(38px,
      3.6vw,
      52px);

  line-height: 1.05;

  letter-spacing: -0.035em;
}

.section-heading h2 span {
  display: block;

  color: var(--color-primary);
}

.heading-copy {
  display: flex;

  flex-direction: column;

  gap: 10px;
}

.heading-copy p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 14px;

  line-height: 1.7;
}

/* -------------------------------- */
/* DEMO                             */
/* -------------------------------- */

.demo-shell {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(350px, 0.8fr);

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
/* LEFT PANEL                       */
/* -------------------------------- */

.priority-panel {
  padding: 26px;

  border-right:
    1px solid var(--color-border);
}

.panel-heading {
  display: flex;

  justify-content: space-between;
  align-items: flex-start;

  gap: 20px;

  margin-bottom: 20px;
}

.panel-heading .panel-eyebrow,
.result-heading .panel-eyebrow {
  margin-bottom: 7px;
}

.panel-heading h3,
.result-heading h3 {
  margin: 0;

  font-family:
    var(--font-display);

  font-size: 25px;
}

.animation-label {
  padding: 5px 8px;

  border:
    1px solid var(--color-primary);

  border-radius: 999px;

  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 700;

  letter-spacing: 0.09em;
}

/* Scenario */

.scenario-message {
  min-height: 78px;

  margin-bottom: 12px;

  padding: 14px;

  display: flex;

  align-items: flex-start;

  gap: 14px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-surface-dark);
}

.scenario-number {
  flex-shrink: 0;

  color:
    var(--color-primary);

  font-family:
    var(--font-display);

  font-size: 22px;
}

.scenario-message strong {
  display: block;

  margin-bottom: 5px;

  color:
    var(--color-text);

  font-size: 12px;
}

.scenario-message p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;

  line-height: 1.55;
}

/* Priority bars */

.priority-row {
  padding: 15px 0;

  border-bottom:
    1px solid var(--color-border);
}

.priority-header {
  display: flex;

  justify-content: space-between;
  align-items: flex-start;

  gap: 24px;

  margin-bottom: 13px;
}

.priority-header>div {
  display: flex;

  flex-direction: column;

  gap: 4px;
}

.priority-header strong {
  color:
    var(--color-text);

  font-size: 12px;
}

.priority-header span {
  color:
    var(--color-text-secondary);

  font-size: 10px;
}

.priority-header b {
  color:
    var(--color-primary);

  font-size: 12px;

  white-space: nowrap;
}

.priority-track {
  width: 100%;
  height: 4px;

  position: relative;

  border-radius: 999px;

  background: #162b3b;
}

.priority-fill {
  height: 100%;

  position: absolute;

  left: 0;
  top: 0;

  border-radius: inherit;

  background:
    var(--color-primary);

  transition:
    width 0.8s ease;
}

.priority-point {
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

  box-shadow:
    0 0 0 1px var(--color-primary);

  transition:
    left 0.8s ease;
}

.scenario-progress {
  display: flex;

  gap: 6px;

  margin-top: 20px;
}

.scenario-progress span {
  width: 28px;
  height: 3px;

  border-radius: 999px;

  background:
    var(--color-border);

  transition:
    width 0.3s ease,
    background 0.3s ease;
}

.scenario-progress span.active {
  width: 50px;

  background:
    var(--color-primary);
}

/* -------------------------------- */
/* RESULT PANEL                     */
/* -------------------------------- */

.result-panel {
  padding: 26px;

  background:
    var(--color-surface-dark);
}

.result-heading {
  display: flex;

  align-items: flex-start;
  justify-content: space-between;

  gap: 20px;

  margin-bottom: 22px;
}

.example-area {
  color:
    var(--color-text-secondary);

  font-size: 10px;
}

/* Score */

.result-score {
  padding-bottom: 22px;

  display: flex;

  align-items: center;

  gap: 22px;

  border-bottom:
    1px solid var(--color-border);
}

.score-ring {
  width: 94px;
  height: 94px;

  padding: 7px;

  flex-shrink: 0;

  border-radius: 50%;

  transition:
    background 0.8s ease;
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
    var(--color-surface-dark);
}

.score-ring-inner strong {
  font-family:
    var(--font-display);

  font-size: 30px;

  line-height: 1;
}

.score-ring-inner span {
  margin-top: 4px;

  color:
    var(--color-text-secondary);

  font-size: 9px;
}

.score-information {
  min-width: 0;

  display: flex;

  flex-direction: column;

  align-items: flex-start;
}

.score-category {
  margin-bottom: 9px;

  padding: 3px 7px;

  border: 1px solid;

  border-radius: 999px;

  font-size: 9px;
  font-weight: 700;

  text-transform: uppercase;
}

.score-information h4 {
  margin: 0 0 6px;

  font-family:
    var(--font-display);

  font-size: 20px;
}

.score-information p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;

  line-height: 1.5;
}

/* -------------------------------- */
/* CONDITIONS                       */
/* -------------------------------- */

.conditions {
  padding: 20px 0;
}

.conditions-heading {
  margin-bottom: 16px;
}

.conditions-heading>div {
  display: flex;

  justify-content: space-between;

  gap: 20px;

  margin-bottom: 7px;

  font-size: 9px;
  font-weight: 700;

  letter-spacing: 0.08em;
}

.conditions-heading>div span {
  color:
    var(--color-text-secondary);
}

.conditions-heading>div strong {
  color:
    var(--color-primary);
}

.conditions-heading p {
  margin: 0;

  color:
    var(--color-muted);

  font-size: 10px;

  line-height: 1.5;
}

.condition {
  margin-bottom: 12px;
}

.condition:last-child {
  margin-bottom: 0;
}

.condition>div:first-child {
  display: flex;

  justify-content: space-between;

  margin-bottom: 6px;

  color:
    var(--color-text-secondary);

  font-size: 10px;
}

.condition>div strong {
  color:
    var(--color-text);
}

.condition-track {
  height: 4px;

  overflow: hidden;

  border-radius: 999px;

  background: #162b3b;
}

.condition-track span {
  height: 100%;

  display: block;

  border-radius: inherit;

  background:
    var(--color-primary);
}

/* -------------------------------- */
/* EXPLANATION                      */
/* -------------------------------- */

.key-message {
  padding: 13px;

  display: flex;

  gap: 10px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    color-mix(in srgb,
      var(--color-primary) 5%,
      transparent);
}

.key-message>span {
  width: 18px;
  height: 18px;

  flex-shrink: 0;

  display: flex;

  align-items: center;
  justify-content: center;

  border:
    1px solid var(--color-primary);

  border-radius: 50%;

  color:
    var(--color-primary);

  font-size: 9px;
  font-weight: 700;
}

.key-message p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;

  line-height: 1.55;
}

.key-message strong {
  color:
    var(--color-text);
}

/* Bottom message */

.bottom-explanation {
  max-width: 900px;

  margin: 32px auto 0;

  display: flex;

  align-items: center;

  gap: 22px;

  text-align: center;
}

.explanation-line {
  height: 1px;

  flex: 1;

  background:
    var(--color-border);
}

.bottom-explanation p {
  max-width: 650px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-family:
    var(--font-display);

  font-size: 18px;

  line-height: 1.5;
}

.bottom-explanation strong {
  color:
    var(--color-text);
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 950px) {

  .section-heading,
  .demo-shell {
    grid-template-columns: 1fr;
  }

  .section-heading {
    gap: 22px;
  }

  .priority-panel {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }
}

@media (max-width: 700px) {
  .personalisation-section {
    padding: 60px 0 68px;
  }

  .personalisation-inner {
    width: min(calc(100% - 40px),
        var(--container-width));
  }

  .section-heading h2 {
    font-size: 38px;
  }

  .heading-copy p {
    font-size: 13px;
  }

  .priority-panel,
  .result-panel {
    padding: 22px;
  }

  .bottom-explanation {
    align-items: flex-start;

    text-align: left;
  }

  .explanation-line {
    display: none;
  }
}

@media (max-width: 480px) {
  .result-score {
    align-items: flex-start;
  }

  .score-ring {
    width: 82px;
    height: 82px;
  }

  .score-ring-inner strong {
    font-size: 26px;
  }

  .result-heading {
    flex-direction: column;

    gap: 8px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .priority-fill,
  .priority-point,
  .score-ring {
    transition: none;
  }
}
</style>
