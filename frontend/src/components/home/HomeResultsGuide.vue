<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const section = computed(() => ({
  eyebrow: props.home?.results_guide?.eyebrow ?? 'READ YOUR RESULTS',
  title: props.home?.results_guide?.title ?? 'Higher match means closer to',
  highlightedTitle: props.home?.results_guide?.highlighted_title ?? 'your preferences.',
  description:
    props.home?.results_guide?.description
    ?? 'Factor matches show how closely an area fits each preference. Importance changes how strongly each included factor influences the overall result.',
  outsidePreferredRangeNote:
    props.home?.results_guide?.outside_preferred_range_note
    ?? 'Outside preferred range means an optional hard limit excluded the area from ranking.',
  noDataNote:
    props.home?.results_guide?.no_data_note
    ?? 'No Data means required information is unavailable. It does not mean zero.',
  aboutCta: props.home?.results_guide?.about_cta ?? {
    label: 'Learn about the project, data and methodology',
    route: '/about',
  },
}))

const states = computed(() =>
  Array.isArray(props.home?.results_guide?.states)
    ? props.home.results_guide.states
    : [],
)

function stateDescription(key) {
  const descriptions = {
    low: 'The area is less aligned with your current preferences.',
    medium: 'The area has a moderate level of alignment with your preferences.',
    high: 'The area is more closely aligned with your preferences.',
    outside_preferred_range: 'An optional hard limit has excluded this area from ranking.',
    no_data: 'The information needed for this result is unavailable.',
  }

  return descriptions[key] ?? ''
}
</script>

<template>
  <section class="results-section">
    <div class="results-orbit results-orbit--one" aria-hidden="true" />
    <div class="results-orbit results-orbit--two" aria-hidden="true" />

    <div class="page-container">
      <!-- HEADING -->

      <div class="results-heading">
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

      <!-- GUIDE -->

      <div class="results-workspace">
        <div class="results-scale">
          <div class="scale-heading">
            <div>
              <span class="scale-eyebrow">PERSONALISED RESULT</span>
              <strong>Read the match, then understand why.</strong>
            </div>

            <span class="scale-badge">Same settings · Same year</span>
          </div>

          <div class="score-preview">
            <div class="score-ring" aria-hidden="true">
              <div class="score-ring-inner">
                <span>—</span>
                <small>/100</small>
              </div>
            </div>

            <div class="score-copy">
              <span>LIVEABILITY SCORE</span>

              <strong>Your overall personalised result</strong>

              <p>
                The score combines your included factors, preferences and importance settings.
              </p>
            </div>
          </div>

          <div class="match-flow">
            <div>
              <span class="flow-number">01</span>
              <strong>Area data</strong>
              <small>Underlying conditions</small>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div>
              <span class="flow-number">02</span>
              <strong>Your preference</strong>
              <small>What suits you</small>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div>
              <span class="flow-number">03</span>
              <strong>Factor match</strong>
              <small>How closely they align</small>
            </div>

            <span class="flow-arrow" aria-hidden="true">→</span>

            <div class="flow-result">
              <span class="flow-number">04</span>
              <strong>Overall result</strong>
              <small>Weighted by importance</small>
            </div>
          </div>
        </div>

        <!-- STATES -->

        <div class="state-panel">
          <div class="state-panel-heading">
            <span>RESULT STATES</span>
            <strong>Clear states instead of hidden assumptions.</strong>
          </div>

          <div class="state-list">
            <article v-for="state in states" :key="state.key" class="state-row" :class="`state-row--${state.key}`">
              <span class="state-indicator" aria-hidden="true">
                <span v-if="state.key === 'no_data'">—</span>
                <span v-else-if="state.key === 'outside_preferred_range'">×</span>
                <span v-else />
              </span>

              <div>
                <strong>{{ state.label }}</strong>
                <p>{{ stateDescription(state.key) }}</p>
              </div>

              <span v-if="state.source" class="state-source">
                Configured
              </span>
            </article>
          </div>
        </div>
      </div>

      <!-- IMPORTANT NOTES -->

      <div class="results-notes">
        <article class="result-note result-note--range">
          <span class="note-icon" aria-hidden="true">⌁</span>

          <div>
            <span class="note-eyebrow">OPTIONAL HARD LIMIT</span>
            <strong>Outside preferred range</strong>
            <p>{{ section.outsidePreferredRangeNote }}</p>
          </div>
        </article>

        <article class="result-note result-note--data">
          <span class="note-icon" aria-hidden="true">—</span>

          <div>
            <span class="note-eyebrow">MISSING INFORMATION</span>
            <strong>No Data is not zero</strong>
            <p>{{ section.noDataNote }}</p>
          </div>
        </article>

        <article class="result-note result-note--explain">
          <span class="note-icon" aria-hidden="true">◎</span>

          <div>
            <span class="note-eyebrow">UNDERSTAND THE RESULT</span>
            <strong>Look beyond the overall score</strong>
            <p>
              Factor matches remain visible so you can see what is driving an area's personalised result.
            </p>
          </div>
        </article>
      </div>

      <!-- HOME / ABOUT SEPARATION -->

      <div class="about-strip">
        <div>
          <span class="about-eyebrow">WANT THE DETAIL?</span>

          <strong>
            Home shows you what the product can do.
          </strong>

          <p>
            About explains the project, methodology, data sources, assumptions and limitations behind it.
          </p>
        </div>

        <RouterLink :to="section.aboutCta.route" class="about-link">
          {{ section.aboutCta.label }}
          <span aria-hidden="true">→</span>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.results-section {
  position: relative;
  overflow: hidden;
  padding: clamp(86px, 9vw, 130px) 0;
  background:
    radial-gradient(circle at 86% 15%, rgba(65, 150, 132, 0.08), transparent 25%),
    radial-gradient(circle at 8% 92%, rgba(215, 169, 77, 0.06), transparent 23%),
    var(--color-bg);
}

.results-heading {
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

.results-heading h2 {
  max-width: 880px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(44px, 5vw, 69px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.results-heading h2 span {
  color: var(--color-primary);
}

.section-description {
  max-width: 455px;
  margin: 0 0 5px;
  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.7;
}

/* WORKSPACE */

.results-workspace {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(360px, 0.8fr);
  overflow: hidden;
  border: 1px solid rgba(31, 105, 92, 0.15);
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.9);
  box-shadow: 0 28px 70px rgba(29, 74, 66, 0.08);
}

.results-scale {
  padding: 36px;
  border-right: 1px solid rgba(31, 105, 92, 0.12);
}

.scale-heading {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 20px;
}

.scale-heading>div {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.scale-eyebrow {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.scale-heading strong {
  color: var(--color-text);
  font-size: 18px;
}

.scale-badge {
  padding: 6px 9px;
  flex-shrink: 0;
  border-radius: 999px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 750;
}

/* SCORE */

.score-preview {
  margin-top: 37px;
  padding: 28px;
  display: flex;
  align-items: center;
  gap: 28px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 17px;
  background:
    linear-gradient(135deg, rgba(236, 246, 242, 0.9), rgba(250, 252, 251, 0.95));
}

.score-ring {
  width: 112px;
  height: 112px;
  padding: 8px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 50%;
  background:
    conic-gradient(var(--color-primary) 0deg 112deg,
      #d4a44b 112deg 226deg,
      #dce7e3 226deg 360deg);
}

.score-ring-inner {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: baseline;
  justify-content: center;
  border-radius: 50%;
  background: #f8fbfa;
  color: var(--color-primary);
}

.score-ring-inner span {
  margin-top: 31px;
  font-size: 34px;
  font-weight: 800;
}

.score-ring-inner small {
  font-size: 8px;
}

.score-copy {
  display: flex;
  flex-direction: column;
}

.score-copy>span {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.score-copy strong {
  margin-top: 8px;
  color: var(--color-text);
  font-size: 18px;
  line-height: 1.3;
}

.score-copy p {
  max-width: 400px;
  margin: 8px 0 0;
  color: var(--color-text-secondary);
  font-size: 10px;
  line-height: 1.6;
}

/* FLOW */

.match-flow {
  margin-top: 28px;
  display: flex;
  align-items: center;
  gap: 13px;
}

.match-flow>div {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.flow-number {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
}

.match-flow strong {
  color: var(--color-text);
  font-size: 9px;
}

.match-flow small {
  color: var(--color-text-secondary);
  font-size: 7px;
  line-height: 1.4;
}

.flow-arrow {
  flex-shrink: 0;
  color: rgba(31, 105, 92, 0.4);
}

.flow-result {
  padding: 10px 12px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 9px;
  background: var(--color-primary-subtle);
}

/* STATE PANEL */

.state-panel {
  padding: 36px 30px;
  background:
    linear-gradient(150deg, rgba(243, 249, 246, 0.96), rgba(249, 252, 250, 0.96));
}

.state-panel-heading {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.state-panel-heading span {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.state-panel-heading strong {
  max-width: 300px;
  color: var(--color-text);
  font-size: 17px;
  line-height: 1.35;
}

.state-list {
  margin-top: 27px;
  overflow: hidden;
  border: 1px solid rgba(31, 105, 92, 0.12);
  border-radius: 13px;
  background: white;
}

.state-row {
  min-height: 68px;
  padding: 12px 13px;
  display: grid;
  grid-template-columns: 31px minmax(0, 1fr) auto;
  align-items: center;
  gap: 11px;
  border-bottom: 1px solid rgba(31, 105, 92, 0.1);
}

.state-row:last-child {
  border-bottom: 0;
}

.state-indicator {
  width: 28px;
  height: 28px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #e8efec;
}

.state-indicator>span:empty {
  width: 11px;
  height: 11px;
  display: block;
  border-radius: 50%;
}

.state-row--low .state-indicator>span:empty {
  background: #cf8d67;
}

.state-row--medium .state-indicator>span:empty {
  background: #d4a64e;
}

.state-row--high .state-indicator>span:empty {
  background: var(--color-primary);
}

.state-row--outside_preferred_range .state-indicator {
  background: #f2e9dc;
  color: #9a6b2a;
  font-size: 13px;
  font-weight: 800;
}

.state-row--no_data .state-indicator {
  background: #ecefed;
  color: #68766f;
  font-size: 14px;
  font-weight: 800;
}

.state-row>div {
  min-width: 0;
}

.state-row strong {
  color: var(--color-text);
  font-size: 10px;
}

.state-row p {
  margin: 4px 0 0;
  color: var(--color-text-secondary);
  font-size: 8px;
  line-height: 1.45;
}

.state-source {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 750;
}

/* NOTES */

.results-notes {
  position: relative;
  z-index: 2;
  margin-top: 20px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
}

.result-note {
  min-height: 150px;
  padding: 21px;
  display: flex;
  align-items: flex-start;
  gap: 13px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 15px;
  background: rgba(255, 255, 255, 0.8);
}

.note-icon {
  width: 35px;
  height: 35px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 10px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 13px;
  font-weight: 800;
}

.result-note--range .note-icon {
  background: #f3ead8;
  color: #99702c;
}

.result-note--data .note-icon {
  background: #eaeeec;
  color: #68776f;
}

.result-note>div {
  display: flex;
  flex-direction: column;
}

.note-eyebrow {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.13em;
}

.result-note--range .note-eyebrow {
  color: #99702c;
}

.result-note--data .note-eyebrow {
  color: #68776f;
}

.result-note strong {
  margin-top: 7px;
  color: var(--color-text);
  font-size: 11px;
}

.result-note p {
  margin: 7px 0 0;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.55;
}

/* ABOUT STRIP */

.about-strip {
  position: relative;
  z-index: 2;
  margin-top: 20px;
  padding: 24px 26px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 35px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 16px;
  background:
    linear-gradient(110deg, rgba(226, 241, 235, 0.85), rgba(249, 252, 250, 0.93));
}

.about-strip>div {
  max-width: 730px;
}

.about-eyebrow {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.about-strip strong {
  margin-top: 6px;
  display: block;
  color: var(--color-text);
  font-size: 13px;
}

.about-strip p {
  margin: 7px 0 0;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.55;
}

.about-link {
  min-height: 44px;
  padding: 0 15px;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 28px;
  flex-shrink: 0;
  border: 1px solid rgba(31, 105, 92, 0.18);
  border-radius: 9px;
  background: white;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 750;
  transition:
    border-color var(--transition-fast),
    transform var(--transition-fast),
    background var(--transition-fast);
}

.about-link:hover {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
  transform: translateY(-1px);
}

.about-link:focus-visible {
  outline: 3px solid rgba(31, 105, 92, 0.22);
  outline-offset: 3px;
}

/* BACKGROUND */

.results-orbit {
  position: absolute;
  border: 1px solid rgba(31, 105, 92, 0.06);
  border-radius: 50%;
  pointer-events: none;
}

.results-orbit--one {
  top: -250px;
  right: -150px;
  width: 570px;
  height: 570px;
}

.results-orbit--two {
  bottom: -340px;
  left: -220px;
  width: 620px;
  height: 620px;
}

/* RESPONSIVE */

@media (max-width: 1080px) {
  .results-heading {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .section-description {
    max-width: 680px;
  }

  .results-workspace {
    grid-template-columns: 1fr;
  }

  .results-scale {
    border-right: 0;
    border-bottom: 1px solid rgba(31, 105, 92, 0.12);
  }

  .results-notes {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 760px) {
  .results-section {
    padding: 72px 0;
  }

  .results-heading h2 {
    font-size: clamp(42px, 12vw, 60px);
  }

  .section-description {
    font-size: 15px;
  }

  .results-scale,
  .state-panel {
    padding: 27px 22px;
  }

  .score-preview {
    align-items: flex-start;
    flex-direction: column;
  }

  .match-flow {
    align-items: flex-start;
    flex-direction: column;
  }

  .flow-arrow {
    margin-left: 12px;
    transform: rotate(90deg);
  }

  .about-strip {
    align-items: stretch;
    flex-direction: column;
  }

  .about-link {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .results-workspace {
    border-radius: 17px;
  }

  .scale-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .state-row {
    grid-template-columns: 30px minmax(0, 1fr);
  }

  .state-source {
    grid-column: 2;
  }

  .result-note {
    padding: 18px;
  }
}
</style>
