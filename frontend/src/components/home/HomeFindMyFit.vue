<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const activeStep = ref('factors')

const demoFactors = ref({
  population: true,
  housing: true,
  environment: false,
  green_space: true,
  education: true,
  healthcare: true,
  transport: true,
})

const demoPreferences = ref({
  housing: 750,
  healthcare: 10,
})

const demoImportance = ref({
  housing: 5,
  transport: 4,
  green_space: 3,
})

const section = computed(() => ({
  eyebrow: props.home?.find_my_fit?.eyebrow ?? 'MAKE THE RESULTS YOURS',
  title: props.home?.find_my_fit?.title ?? 'Find My Fit,',
  highlightedTitle: props.home?.find_my_fit?.highlighted_title ?? 'step by step.',
  description:
    props.home?.find_my_fit?.description
    ?? 'Preferences describe suitable conditions. Importance controls how strongly each included factor influences your personalised result.',
  interactionNote:
    props.home?.find_my_fit?.interaction_note
    ?? 'Changing your selected factors, preferences or importance updates your personalised results.',
}))

const steps = computed(() => {
  const items = props.home?.find_my_fit?.steps

  if (!Array.isArray(items)) {
    return []
  }

  return [...items].sort((a, b) => Number(a.order ?? 0) - Number(b.order ?? 0))
})

const activeStepData = computed(() =>
  steps.value.find((step) => step.key === activeStep.value) ?? steps.value[0] ?? null,
)

const activeFactorCount = computed(() =>
  Object.values(demoFactors.value).filter(Boolean).length,
)

function setStep(key) {
  activeStep.value = key
}

function toggleDemoFactor(key) {
  if (!(key in demoFactors.value)) {
    return
  }

  demoFactors.value[key] = !demoFactors.value[key]
}

function resetDemo() {
  demoFactors.value = {
    population: true,
    housing: true,
    environment: false,
    green_space: true,
    education: true,
    healthcare: true,
    transport: true,
  }

  demoPreferences.value = {
    housing: 750,
    healthcare: 10,
  }

  demoImportance.value = {
    housing: 5,
    transport: 4,
    green_space: 3,
  }
}

function importanceLabel(value) {
  const labels = {
    1: 'Very low',
    2: 'Low',
    3: 'Moderate',
    4: 'High',
    5: 'Very high',
  }

  return labels[value] ?? ''
}
</script>

<template>
  <section class="fit-section">
    <div class="fit-background-grid" aria-hidden="true" />

    <div class="page-container">
      <div class="fit-heading">
        <div>
          <p class="section-eyebrow">{{ section.eyebrow }}</p>

          <h2>
            {{ section.title }}
            <span>{{ section.highlightedTitle }}</span>
          </h2>
        </div>

        <div class="fit-heading-copy">
          <p>{{ section.description }}</p>

          <div class="fit-principle">
            <span aria-hidden="true">↳</span>
            <span>
              Preferences define what suits you. Importance defines how much it counts.
            </span>
          </div>
        </div>
      </div>

      <div class="fit-workspace">
        <!-- STEP NAVIGATION -->

        <div class="fit-tabs" role="tablist" aria-label="Find My Fit steps">
          <button v-for="step in steps" :key="step.key" type="button" class="fit-tab"
            :class="{ 'fit-tab--active': activeStep === step.key }" role="tab" :aria-selected="activeStep === step.key"
            @click="setStep(step.key)">
            <span>{{ String(step.order).padStart(2, '0') }}</span>
            <strong>{{ step.label }}</strong>
          </button>
        </div>

        <!-- STEP CONTENT -->

        <div v-if="activeStepData" class="fit-content">
          <div class="fit-explanation">
            <span class="fit-step-number">
              {{ String(activeStepData.order).padStart(2, '0') }}
            </span>

            <h3>{{ activeStepData.title }}</h3>
            <p>{{ activeStepData.description }}</p>

            <div class="fit-feedback">
              <span class="fit-feedback-dot" aria-hidden="true" />
              <span>{{ section.interactionNote }}</span>
            </div>

            <button type="button" class="demo-reset" @click="resetDemo">
              Reset example
            </button>
          </div>

          <!-- CHOOSE FACTORS -->

          <div v-if="activeStep === 'factors'" class="demo-panel">
            <div class="demo-panel-header">
              <span class="demo-badge">INTERACTIVE EXAMPLE</span>

              <div>
                <span>Factors included</span>
                <strong>{{ activeFactorCount }} / 7</strong>
              </div>
            </div>

            <div class="demo-factor-grid">
              <button v-for="factor in [
                ['population', 'Population'],
                ['housing', 'Housing'],
                ['environment', 'Environment'],
                ['green_space', 'Green Space'],
                ['education', 'Education'],
                ['healthcare', 'Healthcare'],
                ['transport', 'Transport'],
              ]" :key="factor[0]" type="button" class="demo-factor"
                :class="{ 'demo-factor--active': demoFactors[factor[0]] }" :aria-pressed="demoFactors[factor[0]]"
                @click="toggleDemoFactor(factor[0])">
                <span class="demo-checkbox" aria-hidden="true">
                  {{ demoFactors[factor[0]] ? '✓' : '' }}
                </span>

                <span>{{ factor[1] }}</span>
              </button>
            </div>

            <div class="demo-status">
              <span class="demo-status-icon" aria-hidden="true">✓</span>

              <div>
                <strong>{{ activeFactorCount }} factors will contribute</strong>
                <span>Excluded factors do not influence the personalised result.</span>
              </div>
            </div>
          </div>

          <!-- SET PREFERENCES -->

          <div v-else-if="activeStep === 'preferences'" class="demo-panel">
            <div class="demo-panel-header">
              <span class="demo-badge">INTERACTIVE EXAMPLE</span>

              <div>
                <span>Find My Fit</span>
                <strong>Preferences</strong>
              </div>
            </div>

            <div class="preference-example">
              <div class="demo-control-heading">
                <div>
                  <strong>Weekly housing budget</strong>
                  <span>Preferred maximum weekly cost</span>
                </div>

                <strong class="control-value">${{ demoPreferences.housing }}/wk</strong>
              </div>

              <input v-model.number="demoPreferences.housing" class="demo-range" type="range" min="500" max="2000"
                step="50" aria-label="Example weekly housing budget">

              <div class="range-labels">
                <span>$500</span>
                <span>$2,000</span>
              </div>
            </div>

            <div class="preference-example">
              <div class="demo-control-heading">
                <div>
                  <strong>Hospital distance</strong>
                  <span>Preferred maximum distance</span>
                </div>

                <strong class="control-value">{{ demoPreferences.healthcare }} km</strong>
              </div>

              <input v-model.number="demoPreferences.healthcare" class="demo-range" type="range" min="5" max="25"
                step="1" aria-label="Example hospital distance">

              <div class="range-labels">
                <span>5 km</span>
                <span>25 km</span>
              </div>
            </div>

            <div class="demo-status">
              <span class="demo-status-icon" aria-hidden="true">↔</span>

              <div>
                <strong>Preferences describe suitable conditions</strong>
                <span>They do not change an area's underlying data.</span>
              </div>
            </div>
          </div>

          <!-- IMPORTANCE -->

          <div v-else class="demo-panel">
            <div class="demo-panel-header">
              <span class="demo-badge">INTERACTIVE EXAMPLE</span>

              <div>
                <span>Advanced</span>
                <strong>Importance</strong>
              </div>
            </div>

            <div v-for="factor in [
              ['housing', 'Housing'],
              ['transport', 'Transport'],
              ['green_space', 'Green Space'],
            ]" :key="factor[0]" class="importance-example">
              <div class="demo-control-heading">
                <strong>{{ factor[1] }}</strong>

                <span class="importance-value">
                  {{ demoImportance[factor[0]] }} ·
                  {{ importanceLabel(demoImportance[factor[0]]) }}
                </span>
              </div>

              <input v-model.number="demoImportance[factor[0]]" class="demo-range" type="range" min="1" max="5" step="1"
                :aria-label="`${factor[1]} importance example`">
            </div>

            <div class="importance-scale">
              <span>Lower influence</span>
              <span>Higher influence</span>
            </div>

            <div class="demo-status">
              <span class="demo-status-icon" aria-hidden="true">◎</span>

              <div>
                <strong>Importance changes influence, not the data</strong>
                <span>The same area can produce different personalised results for different priorities.</span>
              </div>
            </div>
          </div>
        </div>

        <!-- PRODUCT FEEDBACK STRIP -->

        <div class="fit-result-strip">
          <div class="result-flow">
            <div class="flow-node">
              <span>01</span>
              <strong>Factors</strong>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div class="flow-node">
              <span>02</span>
              <strong>Preferences</strong>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div class="flow-node">
              <span>03</span>
              <strong>Importance</strong>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div class="flow-result">
              <span>Your personalised</span>
              <strong>Liveability view</strong>
            </div>
          </div>

          <RouterLink to="/today" class="fit-cta">
            Try Find My Fit
            <span aria-hidden="true">→</span>
          </RouterLink>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.fit-section {
  position: relative;
  overflow: hidden;
  padding: clamp(84px, 9vw, 128px) 0;
  background:
    linear-gradient(135deg, rgba(224, 240, 235, 0.82), rgba(242, 247, 244, 0.94)),
    var(--color-bg);
}

.fit-background-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(26, 106, 92, 0.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(26, 106, 92, 0.035) 1px, transparent 1px);
  background-size: 46px 46px;
  mask-image: linear-gradient(to bottom, transparent, black 18%, black 82%, transparent);
  pointer-events: none;
}

.fit-heading {
  position: relative;
  z-index: 2;
  margin-bottom: 48px;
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

.fit-heading h2 {
  max-width: 850px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(44px, 5vw, 68px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.fit-heading h2 span {
  color: var(--color-primary);
}

.fit-heading-copy>p {
  max-width: 470px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.7;
}

.fit-principle {
  margin-top: 18px;
  display: flex;
  gap: 10px;
  color: var(--color-primary);
  font-size: 11px;
  font-weight: 700;
  line-height: 1.55;
}

.fit-workspace {
  position: relative;
  z-index: 2;
  overflow: hidden;
  border: 1px solid rgba(31, 105, 92, 0.17);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.91);
  box-shadow: 0 30px 70px rgba(30, 76, 68, 0.09);
  backdrop-filter: blur(18px);
}

.fit-tabs {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  border-bottom: 1px solid rgba(31, 105, 92, 0.14);
}

.fit-tab {
  min-height: 72px;
  padding: 0 22px;
  display: flex;
  align-items: center;
  gap: 13px;
  border: 0;
  border-right: 1px solid rgba(31, 105, 92, 0.14);
  border-bottom: 3px solid transparent;
  background: rgba(255, 255, 255, 0.42);
  color: var(--color-text-secondary);
  font-family: inherit;
  cursor: pointer;
  transition:
    color 180ms ease,
    background 180ms ease,
    border-color 180ms ease;
}

.fit-tab:last-child {
  border-right: 0;
}

.fit-tab span {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(32, 108, 95, 0.18);
  border-radius: 50%;
  font-size: 9px;
  font-weight: 800;
}

.fit-tab strong {
  font-size: 13px;
  font-weight: 720;
}

.fit-tab--active {
  border-bottom-color: var(--color-primary);
  background: white;
  color: var(--color-primary);
}

.fit-tab--active span {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.fit-tab:focus-visible {
  outline: 3px solid rgba(27, 105, 93, 0.25);
  outline-offset: -4px;
}

.fit-content {
  min-height: 430px;
  padding: 52px 48px;
  display: grid;
  grid-template-columns: minmax(260px, 0.7fr) minmax(480px, 1.3fr);
  align-items: center;
  gap: clamp(48px, 7vw, 100px);
}

.fit-explanation {
  max-width: 430px;
}

.fit-step-number {
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.18em;
}

.fit-explanation h3 {
  margin: 16px 0 0;
  color: var(--color-text);
  font-size: clamp(30px, 3vw, 42px);
  font-weight: 750;
  line-height: 1.05;
  letter-spacing: -0.035em;
}

.fit-explanation>p {
  margin: 18px 0 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  line-height: 1.7;
}

.fit-feedback {
  margin-top: 24px;
  padding: 13px 15px;
  display: flex;
  align-items: flex-start;
  gap: 10px;
  border: 1px solid rgba(31, 105, 92, 0.12);
  border-radius: 10px;
  background: var(--color-primary-subtle);
  color: var(--color-text-secondary);
  font-size: 10px;
  line-height: 1.55;
}

.fit-feedback-dot {
  width: 7px;
  height: 7px;
  margin-top: 4px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-primary);
}

.demo-reset {
  margin-top: 18px;
  padding: 0;
  border: 0;
  border-bottom: 1px solid currentColor;
  background: transparent;
  color: var(--color-primary);
  font-family: inherit;
  font-size: 10px;
  font-weight: 750;
  cursor: pointer;
}

.demo-panel {
  width: 100%;
  padding: 26px;
  border: 1px solid rgba(31, 105, 92, 0.16);
  border-radius: 18px;
  background:
    linear-gradient(145deg, rgba(249, 252, 251, 0.96), rgba(241, 247, 244, 0.96));
  box-shadow: 0 18px 46px rgba(30, 76, 68, 0.06);
}

.demo-panel-header {
  margin-bottom: 25px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.demo-panel-header>div {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 3px;
}

.demo-panel-header>div span {
  color: var(--color-text-secondary);
  font-size: 9px;
}

.demo-panel-header>div strong {
  color: var(--color-text);
  font-size: 14px;
}

.demo-badge {
  padding: 7px 10px;
  border-radius: 999px;
  background: #f3e6c9;
  color: #856526;
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.13em;
}

.demo-factor-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.demo-factor {
  min-height: 48px;
  padding: 0 13px;
  display: flex;
  align-items: center;
  gap: 10px;
  border: 1px solid rgba(31, 105, 92, 0.15);
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.8);
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: 11px;
  font-weight: 680;
  text-align: left;
  cursor: pointer;
  transition:
    border-color 160ms ease,
    background 160ms ease,
    color 160ms ease,
    transform 160ms ease;
}

.demo-factor:hover {
  transform: translateY(-1px);
}

.demo-factor--active {
  border-color: rgba(23, 116, 100, 0.3);
  background: white;
  color: var(--color-text);
}

.demo-checkbox {
  width: 19px;
  height: 19px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(31, 105, 92, 0.27);
  border-radius: 5px;
  background: white;
  color: transparent;
  font-size: 10px;
}

.demo-factor--active .demo-checkbox {
  border-color: var(--color-primary);
  background: var(--color-primary);
  color: white;
}

.preference-example+.preference-example,
.importance-example+.importance-example {
  margin-top: 27px;
}

.demo-control-heading {
  margin-bottom: 10px;
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 20px;
}

.demo-control-heading>div {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.demo-control-heading strong {
  color: var(--color-text);
  font-size: 12px;
}

.demo-control-heading>div span {
  color: var(--color-text-secondary);
  font-size: 9px;
}

.control-value,
.importance-value {
  color: var(--color-primary) !important;
  font-size: 10px !important;
  font-weight: 760;
}

.demo-range {
  width: 100%;
  height: 5px;
  margin: 0;
  border-radius: 999px;
  background: #dce8e4;
  accent-color: var(--color-primary);
  cursor: pointer;
}

.range-labels,
.importance-scale {
  margin-top: 7px;
  display: flex;
  justify-content: space-between;
  color: var(--color-text-secondary);
  font-size: 8px;
}

.demo-status {
  margin-top: 27px;
  padding: 13px 14px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-radius: 10px;
  background: rgba(221, 238, 232, 0.65);
}

.demo-status-icon {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 8px;
  background: var(--color-primary);
  color: white;
  font-size: 12px;
}

.demo-status>div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.demo-status strong {
  color: var(--color-text);
  font-size: 10px;
}

.demo-status span:last-child {
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.4;
}

.fit-result-strip {
  padding: 18px 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 25px;
  border-top: 1px solid rgba(31, 105, 92, 0.13);
  background: rgba(239, 247, 244, 0.82);
}

.result-flow {
  display: flex;
  align-items: center;
  gap: 15px;
}

.flow-node,
.flow-result {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.flow-node span,
.flow-result span {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.flow-node strong,
.flow-result strong {
  color: var(--color-text);
  font-size: 10px;
}

.flow-arrow {
  color: rgba(27, 105, 93, 0.45);
  font-size: 13px;
}

.flow-result {
  padding: 9px 12px;
  border: 1px solid rgba(27, 105, 93, 0.15);
  border-radius: 9px;
  background: white;
}

.fit-cta {
  min-height: 43px;
  padding: 0 16px;
  display: inline-flex;
  align-items: center;
  gap: 25px;
  flex-shrink: 0;
  border: 1px solid var(--color-primary);
  border-radius: 9px;
  background: var(--color-primary);
  color: white;
  font-size: 11px;
  font-weight: 740;
  transition:
    transform var(--transition-fast),
    background var(--transition-fast);
}

.fit-cta:hover {
  background: var(--color-primary-hover);
  transform: translateY(-1px);
}

.fit-cta:focus-visible {
  outline: 3px solid rgba(27, 105, 93, 0.25);
  outline-offset: 3px;
}

@media (max-width: 1050px) {
  .fit-heading {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .fit-heading-copy>p {
    max-width: 680px;
  }

  .fit-content {
    grid-template-columns: 1fr;
    gap: 36px;
  }

  .fit-explanation {
    max-width: 680px;
  }

  .demo-panel {
    max-width: 720px;
  }
}

@media (max-width: 760px) {
  .fit-section {
    padding: 72px 0;
  }

  .fit-heading h2 {
    font-size: clamp(42px, 12vw, 60px);
  }

  .fit-tabs {
    grid-template-columns: 1fr;
  }

  .fit-tab {
    min-height: 58px;
    border-right: 0;
    border-bottom: 1px solid rgba(31, 105, 92, 0.13);
    border-left: 3px solid transparent;
  }

  .fit-tab--active {
    border-bottom-color: rgba(31, 105, 92, 0.13);
    border-left-color: var(--color-primary);
  }

  .fit-content {
    min-height: 0;
    padding: 34px 22px;
  }

  .demo-factor-grid {
    grid-template-columns: 1fr;
  }

  .fit-result-strip {
    align-items: stretch;
    flex-direction: column;
  }

  .result-flow {
    overflow-x: auto;
    padding-bottom: 5px;
  }

  .fit-cta {
    justify-content: space-between;
  }
}

@media (max-width: 480px) {
  .fit-workspace {
    border-radius: 16px;
  }

  .fit-content {
    padding: 28px 18px;
  }

  .demo-panel {
    padding: 20px 17px;
  }

  .demo-panel-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .demo-panel-header>div {
    align-items: flex-start;
  }

  .demo-control-heading {
    align-items: flex-start;
    flex-direction: column;
    gap: 7px;
  }
}

@media (prefers-reduced-motion: reduce) {

  .fit-tab,
  .demo-factor,
  .fit-cta {
    transition: none;
  }
}
</style>
