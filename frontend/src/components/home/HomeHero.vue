<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const hero = computed(() => ({
  eyebrow: props.home?.hero?.eyebrow ?? 'YOUR MELBOURNE STARTING POINT',
  title: props.home?.hero?.title ?? 'Find your fit.',
  highlightedTitle: props.home?.hero?.highlighted_title ?? 'Explore your next move.',
  description:
    props.home?.hero?.description
    ?? 'Set your preferences, explore personalised matches and compare Greater Melbourne areas using current conditions or future projections.',
  supportingText:
    props.home?.hero?.supporting_text
    ?? 'Melbourne is changing, and different areas experience that change differently.',
  primaryCta: props.home?.hero?.primary_cta ?? {
    label: 'Explore Today',
    route: '/today',
  },
  secondaryCta: props.home?.hero?.secondary_cta ?? {
    label: 'Explore Future Projections',
    route: '/projection',
  },
}))

const factors = computed(() => {
  if (Array.isArray(props.home?.factors?.items)) {
    return props.home.factors.items
  }

  if (Array.isArray(props.home?.factors)) {
    return props.home.factors
  }

  return []
})
</script>

<template>
  <section class="hero-section">
    <div class="hero-orbit hero-orbit--one" aria-hidden="true" />
    <div class="hero-orbit hero-orbit--two" aria-hidden="true" />

    <div class="page-container hero-layout">
      <!-- COPY -->

      <div class="hero-copy">
        <p class="hero-eyebrow">{{ hero.eyebrow }}</p>

        <h1>
          {{ hero.title }}
          <span>{{ hero.highlightedTitle }}</span>
        </h1>

        <p class="hero-description">
          {{ hero.description }}
        </p>

        <div class="hero-actions">
          <RouterLink :to="hero.primaryCta.route" class="hero-button hero-button--primary">
            <span>{{ hero.primaryCta.label }}</span>
            <span class="hero-button-arrow" aria-hidden="true">→</span>
          </RouterLink>

          <RouterLink :to="hero.secondaryCta.route" class="hero-button hero-button--secondary">
            {{ hero.secondaryCta.label }}
          </RouterLink>
        </div>

        <div class="hero-context" aria-label="Melbourne Liveability overview">
          <div class="hero-context-item">
            <span class="context-dot context-dot--current" aria-hidden="true" />
            <span><strong>2026</strong> current conditions</span>
          </div>

          <div class="hero-context-item">
            <span class="context-dot" aria-hidden="true" />
            <span><strong>{{ factors.length || 7 }}</strong> liveability factors</span>
          </div>

          <div class="hero-context-item">
            <span class="context-dot context-dot--ai" aria-hidden="true" />
            <span>AI-assisted exploration</span>
          </div>
        </div>

        <p class="hero-supporting">
          {{ hero.supportingText }}
        </p>
      </div>

      <!-- PRODUCT PREVIEW -->

      <div class="hero-preview" aria-label="Illustrative preview of the Melbourne Liveability explorer">
        <div class="preview-glow" aria-hidden="true" />

        <div class="preview-window">
          <!-- APP HEADER -->

          <div class="preview-app-header">
            <div>
              <span class="preview-app-eyebrow">
                LIVEABILITY EXPLORER
              </span>

              <strong>
                Greater Melbourne
              </strong>
            </div>

            <div class="preview-app-status">
              <span class="preview-year">
                <small>TODAY</small>
                2026
              </span>

              <span class="preview-factor-count">
                {{ factors.length || 7 }} factors included
              </span>
            </div>
          </div>

          <!-- MAIN EXPLORER -->

          <div class="preview-explorer">
            <!-- FIND MY FIT -->

            <aside class="preview-sidebar">
              <div class="preview-sidebar-heading">
                <div>
                  <span>FIND MY FIT</span>
                  <strong>Your preferences</strong>
                </div>

                <span class="preview-sidebar-chevron" aria-hidden="true">
                  ⌃
                </span>
              </div>

              <div class="preview-step preview-step--active">
                <span class="preview-step-number">01</span>

                <div>
                  <strong>Choose factors</strong>
                  <small>{{ factors.length || 7 }} included</small>
                </div>

                <span class="preview-step-check" aria-hidden="true">
                  ✓
                </span>
              </div>

              <div class="preview-step">
                <span class="preview-step-number">02</span>

                <div>
                  <strong>Preferences</strong>
                  <small>Set suitable conditions</small>
                </div>
              </div>

              <div class="preview-step">
                <span class="preview-step-number">03</span>

                <div>
                  <strong>Importance</strong>
                  <small>Fine-tune influence</small>
                </div>
              </div>

              <div class="preview-sidebar-factors">
                <span>Population</span>
                <span>Housing</span>
                <span>Green Space</span>
                <span>Transport</span>
              </div>

              <div class="preview-sidebar-more">
                +3 more factors
              </div>
            </aside>

            <!-- MAP -->

            <div class="preview-map">
              <svg class="preview-map-lines" viewBox="0 0 620 430" preserveAspectRatio="none" aria-hidden="true">
                <path d="M-20 308C72 247 120 321 192 277S300 175 382 213s139 97 270 7" />
                <path d="M33 46c82 27 76 103 146 115s132-42 202 8 98 117 215 102" />
                <path d="M420-20c-32 63-30 127 6 181s52 111 8 190-11 108 33 121" />
                <path d="M132-20c28 76 10 128-33 176s-45 112 6 159 71 80 46 135" />
              </svg>

              <div class="preview-search">
                <span aria-hidden="true">⌕</span>
                <span>Search Greater Melbourne</span>
              </div>

              <div class="map-area map-area--one" aria-hidden="true" />
              <div class="map-area map-area--two" aria-hidden="true" />
              <div class="map-area map-area--three" aria-hidden="true" />
              <div class="map-area map-area--four" aria-hidden="true" />

              <span class="map-point map-point--one" aria-hidden="true" />
              <span class="map-point map-point--two" aria-hidden="true" />
              <span class="map-point map-point--three" aria-hidden="true" />

              <!-- SELECTED AREA -->

              <div class="preview-selected-area">
                <div class="selected-area-heading">
                  <div>
                    <span>SELECTED AREA</span>
                    <strong>Greater Melbourne area</strong>
                  </div>

                  <span class="selected-rank">
                    #1
                  </span>
                </div>

                <div class="selected-result">
                  <div>
                    <span>Liveability Score</span>
                    <strong>Personalised result</strong>
                  </div>

                  <div class="selected-score">
                    <span>—</span>
                    <small>/100</small>
                  </div>
                </div>

                <div class="selected-factors">
                  <span>
                    <i class="match-dot match-dot--high" />
                    Housing
                  </span>

                  <span>
                    <i class="match-dot match-dot--medium" />
                    Transport
                  </span>

                  <span>
                    <i class="match-dot match-dot--high" />
                    Green Space
                  </span>
                </div>

                <div class="compare-preview-button">
                  <span>Add to compare</span>
                  <span aria-hidden="true">+</span>
                </div>
              </div>

              <!-- AI -->

              <div class="preview-ai">
                <span class="preview-ai-icon" aria-hidden="true">
                  <svg viewBox="0 0 42 42">
                    <rect x="8" y="11" width="26" height="22" rx="8" />
                    <circle cx="17" cy="21" r="2" />
                    <circle cx="25" cy="21" r="2" />
                    <path d="M17 27c2.5 2 5.5 2 8 0" />
                    <path d="M21 11V6" />
                    <circle cx="21" cy="5" r="2" />
                  </svg>
                </span>

                <span>
                  <small>AI GUIDE</small>
                  Ask about this area
                </span>
              </div>
            </div>
          </div>

          <!-- PRODUCT FOOTER -->

          <div class="preview-bottom">
            <div class="preview-top-five">
              <span class="bottom-icon" aria-hidden="true">★</span>

              <div>
                <small>TOP 5</small>
                <strong>Recommended Areas</strong>
              </div>

              <span class="bottom-count">5</span>
            </div>

            <div class="preview-divider" />

            <div class="preview-compare">
              <div>
                <small>COMPARE</small>
                <strong>Area A</strong>
              </div>

              <span aria-hidden="true">⇄</span>

              <div>
                <small>AREA B</small>
                <strong>Select area</strong>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-section {
  position: relative;
  overflow: hidden;
  padding: clamp(64px, 8vw, 108px) 0 clamp(72px, 8vw, 112px);
  background:
    radial-gradient(circle at 78% 30%, rgba(90, 175, 155, 0.14), transparent 32%),
    radial-gradient(circle at 8% 84%, rgba(222, 183, 99, 0.09), transparent 26%),
    var(--color-bg);
}

.hero-section::before {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(27, 105, 93, 0.035) 1px, transparent 1px),
    linear-gradient(90deg, rgba(27, 105, 93, 0.035) 1px, transparent 1px);
  background-size: 52px 52px;
  mask-image: linear-gradient(to bottom, rgba(0, 0, 0, 0.55), transparent 82%);
  pointer-events: none;
  content: '';
}

.hero-layout {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: minmax(0, 0.93fr) minmax(480px, 1.07fr);
  align-items: center;
  gap: clamp(48px, 7vw, 104px);
}

.hero-copy {
  max-width: 690px;
}

.hero-eyebrow {
  margin: 0 0 20px;
  color: var(--color-primary);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.hero-copy h1 {
  max-width: 720px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(54px, 5.7vw, 88px);
  font-weight: 760;
  line-height: 0.98;
  letter-spacing: -0.055em;
}

.hero-copy h1 span {
  display: block;
  margin-top: 5px;
  color: var(--color-primary);
}

.hero-description {
  max-width: 660px;
  margin: 28px 0 0;
  color: var(--color-text-secondary);
  font-size: 17px;
  line-height: 1.72;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 30px;
}

.hero-button {
  min-height: 52px;
  padding: 0 20px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 28px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 750;
  transition:
    transform var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast),
    box-shadow var(--transition-fast);
}

.hero-button:hover {
  transform: translateY(-2px);
}

.hero-button:focus-visible {
  outline: 3px solid rgba(27, 105, 93, 0.23);
  outline-offset: 3px;
}

.hero-button--primary {
  min-width: 190px;
  border: 1px solid var(--color-primary);
  background: var(--color-primary);
  color: #fff;
  box-shadow: 0 12px 28px rgba(18, 85, 75, 0.16);
}

.hero-button--primary:hover {
  background: var(--color-primary-hover);
}

.hero-button--secondary {
  border: 1px solid var(--color-border-strong);
  background: rgba(255, 255, 255, 0.78);
  color: var(--color-primary);
  backdrop-filter: blur(12px);
}

.hero-button--secondary:hover {
  border-color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.hero-button-arrow {
  margin-left: auto;
  font-size: 18px;
}

.hero-context {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 18px;
  margin-top: 30px;
}

.hero-context-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.4;
}

.hero-context-item strong {
  color: var(--color-text);
  font-weight: 750;
}

.context-dot {
  width: 7px;
  height: 7px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-primary);
  box-shadow: 0 0 0 4px rgba(27, 105, 93, 0.08);
}

.context-dot--current {
  background: #d7a747;
  box-shadow: 0 0 0 4px rgba(215, 167, 71, 0.1);
}

.context-dot--ai {
  background: #4b9788;
  animation: ai-pulse 2.8s ease-in-out infinite;
}

.hero-supporting {
  max-width: 610px;
  margin: 20px 0 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.65;
}

/* PRODUCT PREVIEW */

.hero-preview {
  position: relative;
  min-width: 0;
  perspective: 1200px;
}

.preview-glow {
  position: absolute;
  inset: 10% 2% -6%;
  border-radius: 50%;
  background: rgba(42, 132, 117, 0.15);
  filter: blur(60px);
  pointer-events: none;
}

.preview-window {
  position: relative;
  overflow: hidden;
  border: 1px solid rgba(34, 108, 96, 0.17);
  border-radius: 25px;
  background: #f8fbfa;
  box-shadow:
    0 38px 80px rgba(26, 75, 67, 0.13),
    0 8px 24px rgba(26, 75, 67, 0.06);
  transform: rotateY(-1.5deg) rotateX(0.5deg);
}

/* HEADER */

.preview-app-header {
  min-height: 70px;
  padding: 14px 17px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  border-bottom: 1px solid rgba(34, 108, 96, 0.12);
  background: rgba(255, 255, 255, 0.94);
}

.preview-app-header>div:first-child {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.preview-app-eyebrow {
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.16em;
}

.preview-app-header strong {
  color: var(--color-text);
  font-size: 13px;
}

.preview-app-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.preview-year,
.preview-factor-count {
  min-height: 34px;
  padding: 0 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(34, 108, 96, 0.13);
  border-radius: 8px;
  background: #f3f8f6;
  color: var(--color-text);
  font-size: 9px;
  font-weight: 750;
}

.preview-year {
  flex-direction: column;
}

.preview-year small {
  color: var(--color-primary);
  font-size: 5px;
  letter-spacing: 0.12em;
}

/* EXPLORER */

.preview-explorer {
  min-height: 405px;
  display: grid;
  grid-template-columns: 154px minmax(0, 1fr);
}

/* FIND MY FIT */

.preview-sidebar {
  z-index: 3;
  padding: 13px 11px;
  border-right: 1px solid rgba(34, 108, 96, 0.12);
  background: rgba(252, 253, 253, 0.97);
}

.preview-sidebar-heading {
  padding: 4px 3px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(34, 108, 96, 0.1);
}

.preview-sidebar-heading>div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.preview-sidebar-heading span {
  color: var(--color-primary);
  font-size: 6px;
  font-weight: 800;
  letter-spacing: 0.13em;
}

.preview-sidebar-heading strong {
  color: var(--color-text);
  font-size: 9px;
}

.preview-sidebar-chevron {
  font-size: 9px !important;
}

.preview-step {
  min-height: 51px;
  padding: 9px 4px;
  display: grid;
  grid-template-columns: 21px minmax(0, 1fr) auto;
  align-items: center;
  gap: 7px;
  border-bottom: 1px solid rgba(34, 108, 96, 0.08);
}

.preview-step--active {
  color: var(--color-primary);
}

.preview-step-number {
  width: 20px;
  height: 20px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(34, 108, 96, 0.17);
  border-radius: 50%;
  font-size: 6px;
  font-weight: 800;
}

.preview-step>div {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.preview-step strong {
  color: var(--color-text);
  font-size: 7px;
}

.preview-step small {
  overflow: hidden;
  color: var(--color-text-secondary);
  font-size: 6px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.preview-step-check {
  color: var(--color-primary);
  font-size: 7px;
}

.preview-sidebar-factors {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}

.preview-sidebar-factors span,
.preview-sidebar-more {
  padding: 5px 6px;
  border-radius: 6px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 6px;
  font-weight: 700;
}

.preview-sidebar-more {
  margin-top: 5px;
  display: inline-block;
  background: transparent;
  color: var(--color-text-secondary);
}

/* MAP */

.preview-map {
  position: relative;
  min-width: 0;
  overflow: hidden;
  background:
    radial-gradient(circle at 75% 20%, rgba(133, 201, 184, 0.28), transparent 28%),
    linear-gradient(145deg, #d8e8e2 0%, #edf3f0 48%, #dbe9e3 100%);
}

.preview-map-lines {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  fill: none;
  stroke: rgba(43, 113, 101, 0.17);
  stroke-width: 1.3;
}

.preview-search {
  position: absolute;
  z-index: 4;
  top: 14px;
  left: 14px;
  width: 175px;
  min-height: 33px;
  padding: 0 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  border: 1px solid rgba(34, 108, 96, 0.14);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 7px 18px rgba(30, 78, 69, 0.08);
  color: var(--color-text-secondary);
  font-size: 7px;
}

.map-area {
  position: absolute;
  border: 1px solid rgba(33, 115, 99, 0.13);
  background: rgba(255, 255, 255, 0.46);
}

.map-area--one {
  top: 57px;
  right: 31px;
  width: 132px;
  height: 101px;
  border-radius: 47% 53% 60% 40% / 52% 43% 57% 48%;
  transform: rotate(-10deg);
}

.map-area--two {
  top: 112px;
  left: 58px;
  width: 115px;
  height: 87px;
  border-radius: 40% 60% 46% 54% / 48% 40% 60% 52%;
}

.map-area--three {
  right: 133px;
  bottom: 46px;
  width: 145px;
  height: 96px;
  border-radius: 55% 45% 65% 35% / 42% 58% 42% 58%;
}

.map-area--four {
  right: -35px;
  bottom: 80px;
  width: 132px;
  height: 113px;
  border-radius: 45% 55% 45% 55%;
}

.map-point {
  position: absolute;
  z-index: 3;
  width: 13px;
  height: 13px;
  border: 4px solid white;
  border-radius: 50%;
  background: var(--color-primary);
  box-shadow: 0 5px 14px rgba(25, 82, 72, 0.2);
}

.map-point--one {
  top: 96px;
  left: 46%;
}

.map-point--two {
  top: 152px;
  right: 75px;
}

.map-point--three {
  top: 205px;
  left: 115px;
  background: #d2a14a;
}

/* SELECTED AREA */

.preview-selected-area {
  position: absolute;
  z-index: 5;
  right: 15px;
  bottom: 14px;
  width: min(270px, calc(100% - 30px));
  overflow: hidden;
  border: 1px solid rgba(34, 108, 96, 0.13);
  border-radius: 13px;
  background: rgba(255, 255, 255, 0.96);
  box-shadow: 0 14px 32px rgba(24, 73, 65, 0.12);
}

.selected-area-heading {
  padding: 11px 12px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  border-bottom: 1px solid rgba(34, 108, 96, 0.1);
}

.selected-area-heading>div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.selected-area-heading span {
  color: var(--color-primary);
  font-size: 6px;
  font-weight: 800;
  letter-spacing: 0.13em;
}

.selected-area-heading strong {
  color: var(--color-text);
  font-size: 9px;
}

.selected-rank {
  padding: 4px 6px;
  border-radius: 999px;
  background: var(--color-primary-subtle);
  letter-spacing: 0 !important;
}

.selected-result {
  padding: 10px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.selected-result>div:first-child {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.selected-result span {
  color: var(--color-text-secondary);
  font-size: 6px;
}

.selected-result strong {
  color: var(--color-text);
  font-size: 8px;
}

.selected-score {
  width: 42px;
  height: 42px;
  display: flex;
  align-items: baseline;
  justify-content: center;
  border: 4px solid #dce8e4;
  border-top-color: var(--color-primary);
  border-radius: 50%;
  color: var(--color-primary);
}

.selected-score span {
  margin-top: 9px;
  color: inherit;
  font-size: 14px;
  font-weight: 800;
}

.selected-score small {
  color: inherit;
  font-size: 5px;
}

.selected-factors {
  padding: 0 12px 9px;
  display: flex;
  flex-wrap: wrap;
  gap: 5px 8px;
}

.selected-factors span {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  color: var(--color-text-secondary);
  font-size: 6px;
}

.match-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
}

.match-dot--high {
  background: var(--color-primary);
}

.match-dot--medium {
  background: #d2a14a;
}

.compare-preview-button {
  width: 100%;
  min-height: 28px;
  padding: 0 11px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-top: 1px solid rgba(34, 108, 96, 0.1);
  background: #f3f8f6;
  color: var(--color-primary);
  font-size: 7px;
  font-weight: 750;
}

/* AI */

.preview-ai {
  position: absolute;
  z-index: 5;
  top: 56px;
  right: 15px;
  padding: 7px 9px 7px 7px;
  display: flex;
  align-items: center;
  gap: 7px;
  border: 1px solid rgba(34, 108, 96, 0.12);
  border-radius: 9px;
  background: rgba(255, 255, 255, 0.94);
  box-shadow: 0 8px 20px rgba(29, 79, 70, 0.09);
}

.preview-ai-icon {
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  border-radius: 7px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
}

.preview-ai-icon svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.preview-ai>span:last-child {
  display: flex;
  flex-direction: column;
  gap: 2px;
  color: var(--color-text);
  font-size: 7px;
  font-weight: 700;
}

.preview-ai small {
  color: var(--color-primary);
  font-size: 5px;
  letter-spacing: 0.13em;
}

/* BOTTOM */

.preview-bottom {
  min-height: 61px;
  padding: 0 15px;
  display: grid;
  grid-template-columns: 1fr 1px 1fr;
  align-items: center;
  gap: 15px;
  border-top: 1px solid rgba(34, 108, 96, 0.12);
  background: rgba(255, 255, 255, 0.96);
}

.preview-top-five,
.preview-compare {
  display: flex;
  align-items: center;
  gap: 9px;
}

.preview-top-five>div,
.preview-compare>div {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.preview-bottom small {
  color: var(--color-primary);
  font-size: 5px;
  font-weight: 800;
  letter-spacing: 0.12em;
}

.preview-bottom strong {
  color: var(--color-text);
  font-size: 7px;
}

.bottom-icon {
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  border-radius: 7px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 9px;
}

.bottom-count {
  margin-left: auto;
  color: var(--color-primary);
  font-size: 12px;
  font-weight: 800;
}

.preview-divider {
  width: 1px;
  height: 30px;
  background: rgba(34, 108, 96, 0.12);
}

.preview-compare {
  justify-content: space-between;
}

.preview-compare>span {
  color: var(--color-primary);
  font-size: 11px;
}

/* DECORATION */

.hero-orbit {
  position: absolute;
  border: 1px solid rgba(36, 115, 101, 0.08);
  border-radius: 50%;
  pointer-events: none;
}

.hero-orbit--one {
  top: -270px;
  right: -170px;
  width: 650px;
  height: 650px;
}

.hero-orbit--two {
  right: 26%;
  bottom: -430px;
  width: 570px;
  height: 570px;
}

/* MOTION */

@keyframes ai-pulse {

  0%,
  100% {
    box-shadow: 0 0 0 4px rgba(27, 105, 93, 0.08);
  }

  50% {
    box-shadow: 0 0 0 8px rgba(27, 105, 93, 0.02);
  }
}

/* RESPONSIVE */

@media (max-width: 1120px) {
  .hero-layout {
    grid-template-columns: 1fr;
  }

  .hero-copy {
    max-width: 800px;
  }

  .hero-preview {
    width: min(780px, 100%);
  }

  .preview-window {
    transform: none;
  }
}

@media (max-width: 700px) {
  .hero-section {
    padding: 52px 0 72px;
  }

  .hero-copy h1 {
    font-size: clamp(46px, 13vw, 66px);
  }

  .hero-description {
    margin-top: 22px;
    font-size: 15px;
  }

  .hero-actions {
    flex-direction: column;
  }

  .hero-button {
    width: 100%;
  }

  .hero-context {
    display: grid;
    grid-template-columns: 1fr;
    gap: 9px;
  }

  .preview-explorer {
    grid-template-columns: 112px minmax(0, 1fr);
  }

  .preview-sidebar {
    padding: 10px 8px;
  }

  .preview-factor-count {
    display: none;
  }

  .preview-selected-area {
    right: 10px;
    bottom: 10px;
    width: min(230px, calc(100% - 20px));
  }

  .preview-ai {
    right: 10px;
  }
}

@media (max-width: 480px) {
  .hero-copy h1 {
    font-size: 44px;
  }

  .preview-sidebar {
    display: none;
  }

  .preview-explorer {
    grid-template-columns: 1fr;
  }

  .preview-map {
    min-height: 370px;
  }

  .preview-bottom {
    grid-template-columns: 1fr;
    padding: 12px 15px;
  }

  .preview-divider,
  .preview-compare {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {
  .context-dot--ai {
    animation: none;
  }

  .hero-button {
    transition: none;
  }
}
</style>
