<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const section = computed(() => ({
  eyebrow: props.home?.exploration?.eyebrow ?? 'EXPLORE YOUR MATCHES',
  title: props.home?.exploration?.title ?? 'Shortlist clearly.',
  highlightedTitle: props.home?.exploration?.highlighted_title ?? 'Compare fairly.',
  description:
    props.home?.exploration?.description
    ?? 'Your map, recommendations and comparisons use the same active factors, preferences, importance and year.',
}))

const topAreas = computed(() => ({
  eyebrow: props.home?.exploration?.top_areas?.eyebrow ?? 'TOP 5',
  title: props.home?.exploration?.top_areas?.title ?? 'Top 5 Recommended Areas',
  description:
    props.home?.exploration?.top_areas?.description
    ?? 'Eligible areas are ranked by personalised Liveability Score. Where scores are equal, the area closer to Melbourne CBD ranks higher.',
  features: Array.isArray(props.home?.exploration?.top_areas?.features)
    ? props.home.exploration.top_areas.features
    : [],
}))

const comparison = computed(() => ({
  eyebrow: props.home?.exploration?.comparison?.eyebrow ?? 'COMPARE A / B',
  title: props.home?.exploration?.comparison?.title ?? 'Two areas, one shared view',
  description:
    props.home?.exploration?.comparison?.description
    ?? 'Compare two areas using the same settings and year, including overall score, rank, distance to the CBD and factor matches.',
  features: Array.isArray(props.home?.exploration?.comparison?.features)
    ? props.home.exploration.comparison.features
    : [],
}))

const previewRows = [
  {
    rank: '01',
    title: 'Recommended area',
    meta: 'Highest personalised match',
    badge: 'RECOMMENDED',
  },
  {
    rank: '02',
    title: 'Next closest match',
    meta: 'Ranked using the same settings',
    badge: 'VIEW',
  },
  {
    rank: '03',
    title: 'Another strong match',
    meta: 'Ready to compare',
    badge: 'VIEW',
  },
]
</script>

<template>
  <section class="exploration-section">
    <div class="exploration-orbit exploration-orbit--one" aria-hidden="true" />
    <div class="exploration-orbit exploration-orbit--two" aria-hidden="true" />

    <div class="page-container">
      <!-- HEADING -->

      <div class="exploration-heading">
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

      <!-- PRODUCT PREVIEWS -->

      <div class="exploration-grid">
        <!-- TOP 5 -->

        <article class="product-card product-card--top">
          <div class="product-card-heading">
            <span class="product-eyebrow">{{ topAreas.eyebrow }}</span>

            <span class="preview-label">PRODUCT PREVIEW</span>
          </div>

          <h3>{{ topAreas.title }}</h3>
          <p>{{ topAreas.description }}</p>

          <div class="recommendation-preview">
            <div v-for="row in previewRows" :key="row.rank" class="recommendation-row">
              <span class="recommendation-rank">{{ row.rank }}</span>

              <div class="recommendation-copy">
                <strong>{{ row.title }}</strong>
                <span>{{ row.meta }}</span>
              </div>

              <span class="recommendation-badge" :class="{ 'recommendation-badge--recommended': row.rank === '01' }">
                {{ row.badge }}
              </span>
            </div>
          </div>

          <div class="feature-list">
            <span v-for="feature in topAreas.features" :key="feature" class="feature-item">
              <span aria-hidden="true">✓</span>
              {{ feature }}
            </span>
          </div>
        </article>

        <!-- COMPARE -->

        <article class="product-card product-card--compare">
          <div class="product-card-heading">
            <span class="product-eyebrow">{{ comparison.eyebrow }}</span>

            <span class="preview-label">SHARED SETTINGS</span>
          </div>

          <h3>{{ comparison.title }}</h3>
          <p>{{ comparison.description }}</p>

          <div class="compare-preview">
            <div class="compare-area">
              <span class="compare-letter">A</span>

              <div>
                <strong>Area one</strong>
                <span>Personalised result</span>
              </div>

              <div class="compare-score">
                <span>—</span>
                <small>/100</small>
              </div>
            </div>

            <div class="compare-divider">
              <span />
              <strong>VERSUS</strong>
              <span />
            </div>

            <div class="compare-area">
              <span class="compare-letter compare-letter--b">B</span>

              <div>
                <strong>Area two</strong>
                <span>Personalised result</span>
              </div>

              <div class="compare-score">
                <span>—</span>
                <small>/100</small>
              </div>
            </div>

            <div class="shared-settings">
              <div>
                <span class="shared-icon" aria-hidden="true">◎</span>
                <span>
                  <strong>Same settings</strong>
                  <small>Factors · Preferences · Importance</small>
                </span>
              </div>

              <div>
                <span class="shared-icon" aria-hidden="true">◷</span>
                <span>
                  <strong>Same year</strong>
                  <small>Current or projected view</small>
                </span>
              </div>
            </div>
          </div>

          <div class="feature-list">
            <span v-for="feature in comparison.features" :key="feature" class="feature-item">
              <span aria-hidden="true">✓</span>
              {{ feature }}
            </span>
          </div>
        </article>
      </div>

      <!-- RELATIONSHIP STRIP -->

      <div class="exploration-flow">
        <div class="flow-intro">
          <span class="flow-eyebrow">ONE CONSISTENT EXPLORATION</span>

          <strong>
            Change a setting once. See it reflected everywhere.
          </strong>
        </div>

        <div class="flow-steps">
          <div class="flow-step">
            <span>01</span>

            <div>
              <strong>Find My Fit</strong>
              <small>Your settings</small>
            </div>
          </div>

          <span class="flow-arrow" aria-hidden="true">→</span>

          <div class="flow-step">
            <span>02</span>

            <div>
              <strong>Map + Top 5</strong>
              <small>Your results</small>
            </div>
          </div>

          <span class="flow-arrow" aria-hidden="true">→</span>

          <div class="flow-step">
            <span>03</span>

            <div>
              <strong>Compare</strong>
              <small>Your shortlist</small>
            </div>
          </div>
        </div>

        <RouterLink to="/today" class="exploration-cta">
          Explore your matches
          <span aria-hidden="true">→</span>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.exploration-section {
  position: relative;
  overflow: hidden;
  padding: clamp(84px, 9vw, 126px) 0;
  background:
    radial-gradient(circle at 94% 14%, rgba(73, 155, 138, 0.09), transparent 27%),
    radial-gradient(circle at 3% 90%, rgba(216, 171, 79, 0.06), transparent 22%),
    var(--color-bg);
}

.exploration-heading {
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

.exploration-heading h2 {
  max-width: 830px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(44px, 5vw, 68px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.exploration-heading h2 span {
  color: var(--color-primary);
}

.section-description {
  max-width: 455px;
  margin: 0 0 5px;
  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.7;
}

/* MAIN CARDS */

.exploration-grid {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 20px;
}

.product-card {
  min-width: 0;
  padding: 34px;
  border: 1px solid rgba(31, 105, 92, 0.15);
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.88);
  box-shadow: 0 25px 60px rgba(30, 76, 68, 0.07);
  backdrop-filter: blur(16px);
}

.product-card-heading {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;
}

.product-eyebrow {
  color: var(--color-primary);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.16em;
}

.preview-label {
  padding: 6px 9px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 999px;
  background: var(--color-primary-subtle);
  color: var(--color-text-secondary);
  font-size: 7px;
  font-weight: 750;
  letter-spacing: 0.1em;
}

.product-card h3 {
  margin: 20px 0 0;
  color: var(--color-text);
  font-size: clamp(26px, 2.6vw, 36px);
  font-weight: 750;
  line-height: 1.15;
  letter-spacing: -0.035em;
}

.product-card>p {
  max-width: 620px;
  min-height: 76px;
  margin: 14px 0 0;
  color: var(--color-text-secondary);
  font-size: 13px;
  line-height: 1.7;
}

/* TOP 5 PREVIEW */

.recommendation-preview {
  margin-top: 28px;
  overflow: hidden;
  border: 1px solid rgba(31, 105, 92, 0.14);
  border-radius: 14px;
  background: #f9fbfa;
}

.recommendation-row {
  min-height: 76px;
  padding: 0 16px;
  display: grid;
  grid-template-columns: 38px minmax(0, 1fr) auto;
  align-items: center;
  gap: 13px;
  border-bottom: 1px solid rgba(31, 105, 92, 0.11);
}

.recommendation-row:last-child {
  border-bottom: 0;
}

.recommendation-rank {
  color: var(--color-primary);
  font-size: 15px;
  font-weight: 760;
}

.recommendation-copy {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.recommendation-copy strong {
  overflow: hidden;
  color: var(--color-text);
  font-size: 11px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.recommendation-copy span {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.recommendation-badge {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.1em;
}

.recommendation-badge--recommended {
  padding: 5px 7px;
  border-radius: 999px;
  background: var(--color-primary-subtle);
}

/* COMPARE PREVIEW */

.compare-preview {
  margin-top: 28px;
  padding: 22px;
  border: 1px solid rgba(31, 105, 92, 0.14);
  border-radius: 14px;
  background:
    linear-gradient(145deg, rgba(247, 251, 249, 0.96), rgba(238, 246, 243, 0.96));
}

.compare-area {
  min-height: 80px;
  padding: 13px 15px;
  display: grid;
  grid-template-columns: 39px minmax(0, 1fr) auto;
  align-items: center;
  gap: 12px;
  border: 1px solid rgba(31, 105, 92, 0.13);
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.88);
}

.compare-letter {
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 50%;
  background: var(--color-primary);
  color: white;
  font-size: 13px;
  font-weight: 800;
}

.compare-letter--b {
  background: #327f72;
}

.compare-area>div:not(.compare-score) {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.compare-area strong {
  color: var(--color-text);
  font-size: 11px;
}

.compare-area div>span {
  color: var(--color-text-secondary);
  font-size: 8px;
}

.compare-score {
  width: 46px;
  height: 46px;
  display: flex;
  align-items: baseline;
  justify-content: center;
  border: 4px solid #deebe6;
  border-top-color: var(--color-primary);
  border-radius: 50%;
  color: var(--color-primary);
  transform: rotate(10deg);
}

.compare-score span,
.compare-score small {
  transform: rotate(-10deg);
}

.compare-score span {
  font-size: 17px;
  font-weight: 800;
}

.compare-score small {
  font-size: 6px;
}

.compare-divider {
  min-height: 38px;
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  gap: 9px;
}

.compare-divider span {
  height: 1px;
  background: rgba(31, 105, 92, 0.14);
}

.compare-divider strong {
  color: var(--color-text-secondary);
  font-size: 7px;
  letter-spacing: 0.12em;
}

.shared-settings {
  margin-top: 18px;
  padding-top: 16px;
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
  border-top: 1px solid rgba(31, 105, 92, 0.1);
}

.shared-settings>div {
  padding: 10px;
  display: flex;
  align-items: center;
  gap: 10px;
  border-radius: 9px;
  background: rgba(220, 238, 232, 0.6);
}

.shared-icon {
  width: 27px;
  height: 27px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 8px;
  background: white;
  color: var(--color-primary);
  font-size: 11px;
}

.shared-settings>div>span:last-child {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.shared-settings strong {
  color: var(--color-text);
  font-size: 8px;
}

.shared-settings small {
  color: var(--color-text-secondary);
  font-size: 7px;
}

/* FEATURE LIST */

.feature-list {
  margin-top: 22px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.feature-item {
  padding: 7px 9px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid rgba(31, 105, 92, 0.11);
  border-radius: 999px;
  background: rgba(241, 247, 245, 0.78);
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 650;
}

.feature-item>span {
  color: var(--color-primary);
  font-size: 8px;
}

/* FLOW STRIP */

.exploration-flow {
  position: relative;
  z-index: 2;
  margin-top: 20px;
  padding: 22px 24px;
  display: grid;
  grid-template-columns: minmax(210px, 0.9fr) minmax(440px, 1.4fr) auto;
  align-items: center;
  gap: 30px;
  border: 1px solid rgba(31, 105, 92, 0.14);
  border-radius: 17px;
  background:
    linear-gradient(110deg, rgba(225, 241, 235, 0.88), rgba(248, 251, 249, 0.92));
}

.flow-intro {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.flow-eyebrow {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.14em;
}

.flow-intro strong {
  max-width: 260px;
  color: var(--color-text);
  font-size: 11px;
  line-height: 1.45;
}

.flow-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 13px;
}

.flow-step {
  display: flex;
  align-items: center;
  gap: 8px;
}

.flow-step>span {
  width: 27px;
  height: 27px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(31, 105, 92, 0.17);
  border-radius: 50%;
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
}

.flow-step>div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.flow-step strong {
  color: var(--color-text);
  font-size: 9px;
}

.flow-step small {
  color: var(--color-text-secondary);
  font-size: 7px;
}

.flow-arrow {
  color: rgba(31, 105, 92, 0.4);
}

.exploration-cta {
  min-height: 43px;
  padding: 0 15px;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 26px;
  border: 1px solid var(--color-primary);
  border-radius: 9px;
  background: var(--color-primary);
  color: white;
  font-size: 10px;
  font-weight: 750;
  white-space: nowrap;
  transition:
    transform var(--transition-fast),
    background var(--transition-fast);
}

.exploration-cta:hover {
  background: var(--color-primary-hover);
  transform: translateY(-1px);
}

.exploration-cta:focus-visible {
  outline: 3px solid rgba(31, 105, 92, 0.24);
  outline-offset: 3px;
}

/* BACKGROUND */

.exploration-orbit {
  position: absolute;
  border: 1px solid rgba(31, 105, 92, 0.06);
  border-radius: 50%;
  pointer-events: none;
}

.exploration-orbit--one {
  top: -230px;
  right: -150px;
  width: 550px;
  height: 550px;
}

.exploration-orbit--two {
  bottom: -320px;
  left: -170px;
  width: 570px;
  height: 570px;
}

/* RESPONSIVE */

@media (max-width: 1100px) {
  .exploration-heading {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .section-description {
    max-width: 680px;
  }

  .exploration-flow {
    grid-template-columns: 1fr;
  }

  .flow-steps {
    justify-content: flex-start;
  }

  .exploration-cta {
    width: fit-content;
  }
}

@media (max-width: 860px) {
  .exploration-grid {
    grid-template-columns: 1fr;
  }

  .product-card>p {
    min-height: 0;
  }
}

@media (max-width: 700px) {
  .exploration-section {
    padding: 72px 0;
  }

  .exploration-heading h2 {
    font-size: clamp(42px, 12vw, 60px);
  }

  .section-description {
    font-size: 15px;
  }

  .product-card {
    padding: 26px 21px;
  }

  .shared-settings {
    grid-template-columns: 1fr;
  }

  .flow-steps {
    align-items: flex-start;
    flex-direction: column;
  }

  .flow-arrow {
    margin-left: 13px;
    transform: rotate(90deg);
  }

  .exploration-cta {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .product-card {
    border-radius: 16px;
  }

  .product-card-heading {
    align-items: flex-start;
    flex-direction: column;
  }

  .recommendation-row {
    grid-template-columns: 31px minmax(0, 1fr);
  }

  .recommendation-badge {
    grid-column: 2;
    justify-self: start;
    margin-bottom: 10px;
  }

  .compare-area {
    grid-template-columns: 35px minmax(0, 1fr);
  }

  .compare-score {
    display: none;
  }

  .exploration-flow {
    padding: 20px 18px;
  }
}

@media (prefers-reduced-motion: reduce) {
  .exploration-cta {
    transition: none;
  }
}
</style>
