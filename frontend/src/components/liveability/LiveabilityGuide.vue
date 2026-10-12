<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  info: {
    type: Object,
    default: null,
  },

  resultBands: {
    type: Array,
    default: () => [],
  },

  isProjection: {
    type: Boolean,
    default: false,
  },

  error: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['close'])

const scoringOpen = ref(false)
const factorsOpen = ref(false)

/* =========================================================
   GUIDE DATA
========================================================= */

const title = computed(
  () => props.info?.title ?? ''
)

const subtitle = computed(() =>
  props.info?.subtitle ?? '',
)

const gettingStarted = computed(() =>
  props.info?.getting_started ?? null,
)

const mapGuide = computed(() =>
  props.info?.map_guide ?? null,
)

const matchExplainer = computed(() =>
  props.info?.match_explainer ?? null,
)

const futureProjection = computed(() =>
  props.info?.future_projection ?? null,
)

const factors = computed(() =>
  Array.isArray(props.info?.factors) ? props.info.factors : [],
)

/* =========================================================
   PRESENTATION
========================================================= */

const BAND_COLOURS = [
  '#d96b6b',
  '#e1ad4f',
  '#4b9b82',
]

function getBandColour(
  index,
  total,
) {
  if (index < 0 || total <= 0) {
    return '#d9e1e8'
  }

  if (total === 1) {
    return BAND_COLOURS[BAND_COLOURS.length - 1]
  }

  if (total === 2) {
    return index === 0
      ? BAND_COLOURS[0]
      : BAND_COLOURS[BAND_COLOURS.length - 1]
  }

  if (total === BAND_COLOURS.length) {
    return BAND_COLOURS[Math.min(index, BAND_COLOURS.length - 1)]
  }

  const colourIndex = Math.round((index / (total - 1)) * (BAND_COLOURS.length - 1))

  return BAND_COLOURS[Math.min(colourIndex, BAND_COLOURS.length - 1,)]
}

function getBandStyle(index) {
  return {
    '--band-colour':
      getBandColour(index, props.resultBands.length),
  }
}

const factorIcons = {
  population: '◎',
  housing: '⌂',
  environment: '≈',
  green_space: '♧',
  education: '▤',
  healthcare: '✚',
  transport: '⇄',
}

function getFactorIcon(key) {
  return factorIcons[key] ?? '•'
}

const stepIcons = [
  '1',
  '2',
  '3',
]
</script>

<template>
  <div class="guide-layer">
    <button type="button" class="guide-backdrop" aria-label="Close map guide" @click="emit('close')" />

    <aside class="liveability-guide" aria-label="Liveability map guide" @click.stop>
      <!-- HEADER -->

      <header class="guide-header">
        <div class="guide-heading">
          <span class="guide-eyebrow">
            MAP GUIDE
          </span>

          <h2 v-if="title">
            {{ title }}
          </h2>

          <p v-if="subtitle" class="guide-subtitle">
            {{ subtitle }}
          </p>
        </div>

        <button type="button" class="guide-close" aria-label="Close map guide" title="Close" @click="emit('close')">
          ×
        </button>
      </header>

      <!-- CONTENT -->

      <div class="guide-content">
        <!-- ERROR -->

        <div v-if="error" class="guide-state guide-error">
          <strong>
            Map guide unavailable
          </strong>

          <span>
            {{ error }}
          </span>
        </div>

        <!-- LOADING -->

        <div v-else-if="!info" class="guide-state">
          Loading map guide...
        </div>

        <template v-else>
          <!-- =================================================
               START HERE
          ================================================== -->

          <section v-if="gettingStarted" class="guide-section guide-start">
            <h3>
              {{ gettingStarted.title }}
            </h3>

            <div class="start-grid">
              <article v-for="(step, index) in gettingStarted.steps" :key="step.key" class="start-step">
                <span class="step-number">
                  {{ stepIcons[index] ?? index + 1 }}
                </span>

                <div class="step-copy">
                  <strong>
                    {{ step.title }}
                  </strong>

                  <p>
                    {{ step.description }}
                  </p>
                </div>
              </article>
            </div>
          </section>

          <!-- =================================================
               READING THE MAP
          ================================================== -->

          <section v-if="mapGuide || resultBands.length > 0" class="guide-section">
            <h3 v-if="mapGuide?.title">
              {{ mapGuide.title }}
            </h3>

            <!-- SCORE BANDS -->

            <div v-if="resultBands.length > 0" class="map-legend">
              <div v-for="(band, index) in resultBands" :key="band.key" class="legend-band">
                <span class="legend-band-dot" :style="getBandStyle(index)" />

                <div>
                  <strong>
                    {{ band.label }}
                  </strong>

                  <span>
                    {{ band.min }}–{{ band.max }}
                  </span>
                </div>
              </div>
            </div>

            <!-- MAP STATES -->

            <div v-if="mapGuide?.states?.length" class="map-state-list">
              <article v-for="state in mapGuide.states" :key="state.key" class="map-state">
                <span v-if="state.key === 'recommended'" class="state-recommended" aria-hidden="true">
                  ★
                </span>

                <span v-else class="state-swatch" :class="`state-swatch--${state.key}`" aria-hidden="true" />

                <div>
                  <strong>
                    {{ state.label }}
                  </strong>

                  <p>
                    {{ state.description }}
                  </p>
                </div>
              </article>
            </div>
          </section>

          <!-- =================================================
               MATCH EXPLAINER
          ================================================== -->

          <section v-if="matchExplainer" class="guide-section">
            <div class="match-intro">
              <div class="match-symbol">
                %
              </div>

              <div>
                <h3>
                  {{ matchExplainer.title }}
                </h3>

                <p>
                  {{ matchExplainer.summary }}
                </p>
              </div>
            </div>

            <button v-if="matchExplainer.details?.length" type="button" class="disclosure-button"
              :aria-expanded="scoringOpen" @click="scoringOpen = !scoringOpen">
              <span>
                How it works
              </span>

              <span class="disclosure-chevron" aria-hidden="true">
                {{ scoringOpen ? '⌃' : '⌄' }}
              </span>
            </button>

            <div v-if="scoringOpen" class="disclosure-content">
              <div v-for="(detail, index) in matchExplainer.details" :key="index" class="detail-row">
                <span class="detail-dot" />

                <p>
                  {{ detail }}
                </p>
              </div>
            </div>
          </section>

          <!-- =================================================
               FACTORS
          ================================================== -->

          <section v-if="factors.length > 0" class="guide-section">
            <button type="button" class="section-disclosure" :aria-expanded="factorsOpen"
              @click="factorsOpen = !factorsOpen">
              <div>
                <strong>
                  Liveability factors
                </strong>

                <span>
                  {{ factors.length }}
                  factors used to personalise
                  your results
                </span>
              </div>

              <span class="disclosure-chevron" aria-hidden="true">
                {{ factorsOpen ? '⌃' : '⌄' }}
              </span>
            </button>

            <div v-if="factorsOpen" class="factor-list">
              <article v-for="factor in factors" :key="factor.key" class="factor-item">
                <span class="factor-icon" aria-hidden="true">
                  {{ getFactorIcon(factor.key) }}
                </span>

                <div>
                  <strong>
                    {{ factor.label }}
                  </strong>

                  <p>
                    {{ factor.description }}
                  </p>
                </div>
              </article>
            </div>
          </section>

          <!-- =================================================
               FUTURE PROJECTION
          ================================================== -->

          <section v-if="isProjection && futureProjection" class="projection-note">
            <span class="projection-icon" aria-hidden="true">
              ◷
            </span>

            <div>
              <strong>
                {{ futureProjection.title }}
              </strong>

              <p>
                {{ futureProjection.summary }}
              </p>
            </div>
          </section>
        </template>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.guide-layer {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: auto;
}

.guide-backdrop {
  position: absolute;
  inset: 0;
  z-index: 1;
  width: 100%;
  height: 100%;
  padding: 0;
  border: 0;
  background: rgba(19, 47, 43, 0.05);
  cursor: default;
}

/* =========================================================
   PANEL
========================================================= */

.liveability-guide {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  z-index: 2;
  width: 420px;
  max-width: min(420px, 100vw);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border-left: 1px solid rgba(26, 100, 89, 0.15);
  background: #ffffff;
  box-shadow: -8px 0 30px rgba(28, 67, 61, 0.10);
  animation: guide-slide-in 180ms ease-out;
}

@keyframes guide-slide-in {
  from {
    transform: translateX(20px);
    opacity: 0;
  }

  to {
    transform: translateX(0);
    opacity: 1;
  }
}

/* =========================================================
   HEADER
========================================================= */

.guide-header {
  flex-shrink: 0;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
  padding: 22px 24px 18px;
  border-bottom: 1px solid var(--color-border);
  background: #ffffff;
}

.guide-heading {
  min-width: 0;
}

.guide-eyebrow {
  display: block;
  margin-bottom: 6px;
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.guide-header h2 {
  margin: 0;
  color: var(--color-text);
  font-size: 20px;
  font-weight: 780;
  line-height: 1.15;
}

.guide-subtitle {
  max-width: 300px;
  margin: 6px 0 0;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.45;
}

.guide-close {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  padding: 0;
  border: 1px solid rgba(26, 100, 89, 0.14);
  border-radius: 50%;
  background: #ffffff;
  color: var(--color-text-secondary);
  font-family: inherit;
  font-size: 18px;
  cursor: pointer;
}

.guide-close:hover,
.guide-close:focus-visible {
  background: #edf7f4;
  color: var(--color-primary);
  outline: none;
}

/* =========================================================
   CONTENT
========================================================= */

.guide-content {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: 0 24px 24px;
  scrollbar-width: thin;
  scrollbar-color: rgba(26, 100, 89, 0.28) transparent;
}

.guide-section {
  padding: 18px 0;
  border-bottom: 1px solid var(--color-border);
}

.guide-section h3 {
  margin: 0 0 11px;
  color: var(--color-text);
  font-size: 12px;
  font-weight: 750;
  line-height: 1.3;
}

/* =========================================================
   API STATES
========================================================= */

.guide-state {
  margin-top: 18px;
  padding: 12px;
  border-radius: 8px;
  background: #edf6f3;
  color: var(--color-text-secondary);
  font-size: 9px;
}

.guide-error {
  display: flex;
  flex-direction: column;
  gap: 4px;
  border: 1px solid rgba(183, 121, 31, 0.18);
  background: #fff8e7;
  color: #8b621f;
}

.guide-error strong {
  font-size: 9px;
}

/* =========================================================
   START HERE
========================================================= */

.start-grid {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.start-step {
  display: grid;
  grid-template-columns: 28px minmax(0, 1fr);
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  border-radius: 8px;
  background: #f7faf9;
}

.step-number {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--color-primary);
  color: #ffffff;
  font-size: 9px;
  font-weight: 800;
}

.step-copy {
  min-width: 0;
}

.step-copy strong {
  display: block;
  margin-bottom: 2px;
  color: var(--color-text);
  font-size: 9px;
  font-weight: 750;
}

.step-copy p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

/* =========================================================
   SCORE BANDS
========================================================= */

.map-legend {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(88px, 1fr));
  gap: 6px;
  margin-bottom: 12px;
}

.legend-band {
  display: flex;
  align-items: center;
  gap: 7px;
  min-width: 0;
  padding: 7px 8px;
  border-radius: 7px;
  background: #f7faf9;
}

.legend-band-dot {
  width: 10px;
  height: 10px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--band-colour);
}

.legend-band div {
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.legend-band strong {
  overflow: hidden;
  color: var(--color-text);
  font-size: 8px;
  font-weight: 750;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.legend-band span:last-child {
  color: var(--color-text-secondary);
  font-size: 7px;
}

/* =========================================================
   MAP STATES
========================================================= */

.map-state-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.map-state {
  display: grid;
  grid-template-columns: 24px minmax(0, 1fr);
  align-items: center;
  gap: 9px;
  padding: 8px 9px;
  border-radius: 7px;
  background: #fafbfb;
}

.state-swatch,
.state-recommended {
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  justify-self: center;
}

.state-swatch {
  border-radius: 5px;
}

.state-swatch--excluded {
  background: #e3e7e5;
}

.state-swatch--no_data {
  border: 1px dashed #69736f;
  background: #9aa39f;
}

.state-recommended {
  color: #7c5ce7;
  font-size: 15px;
}

.map-state strong {
  display: block;
  margin-bottom: 1px;
  color: var(--color-text);
  font-size: 8px;
}

.map-state p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 7px;
  line-height: 1.4;
}

/* =========================================================
   MATCH EXPLAINER
========================================================= */

.match-intro {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr);
  align-items: center;
  gap: 10px;
}

.match-symbol {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  background: #e7f4ef;
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 800;
}

.match-intro h3 {
  margin: 0 0 3px;
}

.match-intro p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.45;
}

/* =========================================================
   DISCLOSURE
========================================================= */

.disclosure-button,
.section-disclosure {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--color-primary);
  font-family: inherit;
  cursor: pointer;
}

.disclosure-button {
  margin-top: 11px;
  font-size: 8px;
  font-weight: 750;
}

.disclosure-chevron {
  flex-shrink: 0;
  font-size: 10px;
  font-weight: 800;
}

.disclosure-content {
  display: flex;
  flex-direction: column;
  gap: 7px;
  margin-top: 10px;
  padding: 9px 10px;
  border-radius: 8px;
  background: #f7faf9;
}

.detail-row {
  display: grid;
  grid-template-columns: 5px minmax(0, 1fr);
  align-items: start;
  gap: 7px;
}

.detail-dot {
  width: 4px;
  height: 4px;
  margin-top: 5px;
  border-radius: 50%;
  background: var(--color-primary);
}

.detail-row p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.45;
}

/* =========================================================
   FACTOR DISCLOSURE
========================================================= */

.section-disclosure {
  text-align: left;
}

.section-disclosure div {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.section-disclosure strong {
  color: var(--color-text);
  font-size: 12px;
  font-weight: 750;
}

.section-disclosure span:not(.disclosure-chevron) {
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.4;
}

.factor-list {
  display: grid;
  grid-template-columns: 1fr;
  gap: 7px;
  margin-top: 12px;
}

.factor-item {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr);
  align-items: center;
  gap: 9px;
  padding: 8px 9px;
  border-radius: 7px;
  background: #f7faf9;
}

.factor-icon {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 7px;
  background: #e4f3ee;
  color: var(--color-primary);
  font-size: 13px;
}

.factor-item strong {
  display: block;
  margin-bottom: 1px;
  color: var(--color-text);
  font-size: 8px;
}

.factor-item p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 7px;
  line-height: 1.4;
}

/* =========================================================
   PROJECTION
========================================================= */

.projection-note {
  display: grid;
  grid-template-columns: 30px minmax(0, 1fr);
  align-items: start;
  gap: 9px;
  margin-top: 18px;
  padding: 11px;
  border-radius: 8px;
  background: #f4f1ff;
}

.projection-icon {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: #ebe5ff;
  color: #6b4bd1;
  font-size: 13px;
}

.projection-note strong {
  display: block;
  margin-bottom: 3px;
  color: #5640a7;
  font-size: 9px;
}

.projection-note p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.45;
}

/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 700px) {
  .liveability-guide {
    width: 100%;
    max-width: 100%;
  }

  .guide-header {
    padding: 19px 20px 16px;
  }

  .guide-content {
    padding: 0 20px 22px;
  }

  .guide-header h2 {
    font-size: 18px;
  }
}
</style>
