<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const activeFactor = ref(null)

const section = computed(() => ({
  eyebrow: props.home?.factors?.eyebrow ?? 'START WITH WHAT SUITS YOU',
  title: props.home?.factors?.title ?? 'Seven factors.',
  highlightedTitle: props.home?.factors?.highlighted_title ?? 'Your priorities.',
  description: props.home?.factors?.description
    ?? 'Choose the factors that matter, then describe the conditions that feel right for your next move.',
}))

const factors = computed(() => {
  const items = props.home?.factors?.items

  if (!Array.isArray(items)) {
    return []
  }

  return [...items].sort((a, b) => Number(a.order ?? 0) - Number(b.order ?? 0))
})

function setActiveFactor(key) {
  activeFactor.value = key
}

function clearActiveFactor() {
  activeFactor.value = null
}
</script>

<template>
  <section class="factors-section">
    <div class="factor-glow factor-glow--one" aria-hidden="true" />
    <div class="factor-glow factor-glow--two" aria-hidden="true" />

    <div class="page-container">
      <div class="factors-heading">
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

      <div class="factors-grid">
        <article v-for="factor in factors" :key="factor.key" class="factor-card"
          :class="{ 'factor-card--active': activeFactor === factor.key }" tabindex="0"
          @mouseenter="setActiveFactor(factor.key)" @mouseleave="clearActiveFactor" @focus="setActiveFactor(factor.key)"
          @blur="clearActiveFactor">
          <div class="factor-card-top">
            <span class="factor-number">
              {{ String(factor.order).padStart(2, '0') }}
            </span>

            <div class="factor-icon" aria-hidden="true">
              <!-- POPULATION -->

              <svg v-if="factor.key === 'population'" viewBox="0 0 32 32">
                <circle cx="16" cy="11" r="4" />
                <circle cx="8" cy="14" r="3" />
                <circle cx="24" cy="14" r="3" />
                <path d="M10 27v-4c0-4 2.5-7 6-7s6 3 6 7v4" />
                <path d="M3 27v-3c0-3 2-5 5-5h2" />
                <path d="M29 27v-3c0-3-2-5-5-5h-2" />
              </svg>

              <!-- HOUSING -->

              <svg v-else-if="factor.key === 'housing'" viewBox="0 0 32 32">
                <path d="M5 15 16 6l11 9v12H5z" />
                <path d="M12 27v-8h8v8" />
              </svg>

              <!-- ENVIRONMENT -->

              <svg v-else-if="factor.key === 'environment'" viewBox="0 0 32 32">
                <circle cx="22" cy="9" r="4" />
                <path d="M3 21c4-4 7-4 11 0s7 4 11 0 4-4 6-3" />
                <path d="M3 26c4-4 7-4 11 0s7 4 11 0 4-4 6-3" />
                <path d="M22 2v2M22 14v2M15 9h2M27 9h2" />
              </svg>

              <!-- GREEN SPACE -->

              <svg v-else-if="factor.key === 'green_space'" viewBox="0 0 32 32">
                <path d="M16 28V14" />
                <path d="M16 16c-7 0-10-4-10-9 5 0 10 2 10 9Z" />
                <path d="M16 12c0-7 4-10 9-10 0 5-2 10-9 10Z" />
                <path d="M16 21c6 0 9-3 9-8-5 0-9 2-9 8Z" />
              </svg>

              <!-- EDUCATION -->

              <svg v-else-if="factor.key === 'education'" viewBox="0 0 32 32">
                <path d="m3 12 13-7 13 7-13 7z" />
                <path d="M8 16v7c5 4 11 4 16 0v-7" />
                <path d="M29 12v9" />
              </svg>

              <!-- HEALTHCARE -->

              <svg v-else-if="factor.key === 'healthcare'" viewBox="0 0 32 32">
                <path d="M12 4h8v8h8v8h-8v8h-8v-8H4v-8h8z" />
              </svg>

              <!-- TRANSPORT -->

              <svg v-else-if="factor.key === 'transport'" viewBox="0 0 32 32">
                <rect x="7" y="4" width="18" height="22" rx="4" />
                <path d="M10 10h12" />
                <path d="M10 18h12" />
                <circle cx="11" cy="23" r="1.5" />
                <circle cx="21" cy="23" r="1.5" />
                <path d="m10 27-2 3M22 27l2 3" />
              </svg>
            </div>
          </div>

          <div class="factor-copy">
            <strong>{{ factor.label }}</strong>
            <span>{{ factor.short_description }}</span>
          </div>

          <div class="factor-detail">
            <p>{{ factor.description }}</p>

            <span class="factor-detail-label">
              Personalise in Find My Fit
              <span aria-hidden="true">→</span>
            </span>
          </div>

          <div class="factor-line" aria-hidden="true" />
        </article>

        <div class="factor-summary">
          <div class="factor-summary-copy">
            <span class="factor-summary-eyebrow">ONE SHARED VIEW</span>

            <strong>
              Your selected factors work together.
            </strong>

            <p>
              Choose what matters, describe the conditions that suit you and adjust how strongly each factor should
              influence your personalised result.
            </p>
          </div>

          <div class="factor-summary-visual" aria-hidden="true">
            <div class="summary-centre">
              <span>YOUR</span>
              <strong>FIT</strong>
            </div>

            <span v-for="(factor, index) in factors" :key="factor.key" class="summary-node"
              :class="`summary-node--${index + 1}`">
              {{ String(factor.order).padStart(2, '0') }}
            </span>

            <svg viewBox="0 0 240 180" preserveAspectRatio="none">
              <line x1="120" y1="90" x2="120" y2="17" />
              <line x1="120" y1="90" x2="192" y2="42" />
              <line x1="120" y1="90" x2="216" y2="113" />
              <line x1="120" y1="90" x2="165" y2="162" />
              <line x1="120" y1="90" x2="74" y2="162" />
              <line x1="120" y1="90" x2="24" y2="113" />
              <line x1="120" y1="90" x2="48" y2="42" />
            </svg>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.factors-section {
  position: relative;
  overflow: hidden;
  padding: clamp(78px, 9vw, 126px) 0;
  background: #f6f8f5;
}

.factors-heading {
  position: relative;
  z-index: 2;
  margin-bottom: 48px;
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(320px, 0.65fr);
  align-items: end;
  gap: 56px;
}

.section-eyebrow {
  margin: 0 0 17px;
  color: var(--color-primary);
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.factors-heading h2 {
  max-width: 850px;
  margin: 0;
  color: var(--color-text);
  font-size: clamp(44px, 5vw, 70px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.factors-heading h2 span {
  color: var(--color-primary);
}

.section-description {
  max-width: 440px;
  margin: 0 0 5px;
  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.7;
}

.factors-grid {
  position: relative;
  z-index: 2;
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  border: 1px solid rgba(31, 104, 91, 0.15);
  border-radius: 22px;
  overflow: hidden;
  background: rgba(255, 255, 255, 0.72);
  box-shadow: 0 28px 65px rgba(30, 76, 68, 0.07);
}

.factor-card {
  position: relative;
  min-height: 255px;
  padding: 28px 26px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(31, 104, 91, 0.13);
  border-bottom: 1px solid rgba(31, 104, 91, 0.13);
  background: rgba(255, 255, 255, 0.67);
  outline: none;
  cursor: default;
  transition:
    background 220ms ease,
    transform 220ms ease,
    box-shadow 220ms ease;
}

.factor-card:nth-child(4) {
  border-right: 0;
}

.factor-card:nth-child(n + 5) {
  border-bottom: 0;
}

.factor-card--active {
  z-index: 2;
  background: rgba(226, 241, 236, 0.92);
  box-shadow: inset 0 0 0 1px rgba(24, 113, 97, 0.16);
}

.factor-card:focus-visible {
  z-index: 3;
  box-shadow: inset 0 0 0 3px rgba(24, 113, 97, 0.28);
}

.factor-card-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 18px;
}

.factor-number {
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.17em;
}

.factor-icon {
  width: 39px;
  height: 39px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(29, 111, 97, 0.14);
  border-radius: 12px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  transition:
    background 220ms ease,
    color 220ms ease,
    transform 220ms ease;
}

.factor-card--active .factor-icon {
  background: var(--color-primary);
  color: white;
  transform: translateY(-2px);
}

.factor-icon svg {
  width: 21px;
  height: 21px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.factor-icon svg path[d^='M12 4'] {
  fill: currentColor;
  stroke: none;
}

.factor-copy {
  margin-top: auto;
  padding-top: 52px;
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.factor-copy strong {
  color: var(--color-text);
  font-size: 18px;
  font-weight: 760;
  line-height: 1.25;
}

.factor-copy span {
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.5;
}

.factor-detail {
  max-height: 0;
  overflow: hidden;
  opacity: 0;
  transform: translateY(8px);
  transition:
    max-height 260ms ease,
    margin 260ms ease,
    opacity 200ms ease,
    transform 240ms ease;
}

.factor-card--active .factor-detail {
  max-height: 130px;
  margin-top: 16px;
  opacity: 1;
  transform: translateY(0);
}

.factor-detail p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.6;
}

.factor-detail-label {
  margin-top: 12px;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 750;
}

.factor-line {
  position: absolute;
  right: 26px;
  bottom: 0;
  left: 26px;
  height: 3px;
  border-radius: 3px 3px 0 0;
  background: var(--color-primary);
  opacity: 0;
  transform: scaleX(0.3);
  transition:
    opacity 220ms ease,
    transform 220ms ease;
}

.factor-card--active .factor-line {
  opacity: 1;
  transform: scaleX(1);
}

.factor-summary {
  min-height: 255px;
  grid-column: span 1;
  padding: 28px 26px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  background:
    linear-gradient(145deg, rgba(20, 103, 89, 0.96), rgba(18, 84, 73, 0.98));
  color: white;
}

.factor-summary-copy {
  position: relative;
  z-index: 2;
}

.factor-summary-eyebrow {
  color: #aad9ce;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.17em;
}

.factor-summary-copy strong {
  margin-top: 13px;
  display: block;
  color: white;
  font-size: 17px;
  line-height: 1.35;
}

.factor-summary-copy p {
  margin: 9px 0 0;
  color: rgba(255, 255, 255, 0.72);
  font-size: 11px;
  line-height: 1.6;
}

.factor-summary-visual {
  position: relative;
  width: 100%;
  height: 110px;
  margin-top: 20px;
}

.factor-summary-visual svg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  stroke: rgba(181, 226, 215, 0.2);
  stroke-width: 1;
}

.summary-centre {
  position: absolute;
  z-index: 3;
  top: 50%;
  left: 50%;
  width: 54px;
  height: 54px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  border: 1px solid rgba(204, 238, 229, 0.34);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.08);
  transform: translate(-50%, -50%);
}

.summary-centre span {
  color: #acdace;
  font-size: 6px;
  font-weight: 800;
  letter-spacing: 0.15em;
}

.summary-centre strong {
  margin-top: 1px;
  color: white;
  font-size: 12px;
}

.summary-node {
  position: absolute;
  z-index: 3;
  width: 25px;
  height: 25px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(207, 239, 231, 0.27);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.09);
  color: #d6ede7;
  font-size: 7px;
  font-weight: 800;
}

.summary-node--1 {
  top: -1px;
  left: calc(50% - 12px);
}

.summary-node--2 {
  top: 13px;
  right: 7%;
}

.summary-node--3 {
  right: 0;
  bottom: 10px;
}

.summary-node--4 {
  right: 20%;
  bottom: -5px;
}

.summary-node--5 {
  bottom: -5px;
  left: 20%;
}

.summary-node--6 {
  bottom: 10px;
  left: 0;
}

.summary-node--7 {
  top: 13px;
  left: 7%;
}

.factor-glow {
  position: absolute;
  border-radius: 50%;
  pointer-events: none;
  filter: blur(80px);
}

.factor-glow--one {
  top: -70px;
  right: 4%;
  width: 320px;
  height: 320px;
  background: rgba(69, 157, 140, 0.07);
}

.factor-glow--two {
  bottom: -130px;
  left: -80px;
  width: 330px;
  height: 330px;
  background: rgba(215, 168, 77, 0.05);
}

@media (max-width: 1100px) {
  .factors-heading {
    grid-template-columns: 1fr;
    gap: 22px;
  }

  .section-description {
    max-width: 680px;
  }

  .factors-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .factor-card {
    border-right: 1px solid rgba(31, 104, 91, 0.13);
    border-bottom: 1px solid rgba(31, 104, 91, 0.13);
  }

  .factor-card:nth-child(even) {
    border-right: 0;
  }

  .factor-card:nth-child(4) {
    border-right: 0;
  }

  .factor-card:nth-child(n + 5) {
    border-bottom: 1px solid rgba(31, 104, 91, 0.13);
  }

  .factor-summary {
    grid-column: span 1;
  }
}

@media (max-width: 700px) {
  .factors-section {
    padding: 72px 0;
  }

  .factors-heading {
    margin-bottom: 34px;
  }

  .factors-heading h2 {
    font-size: clamp(42px, 12vw, 60px);
  }

  .section-description {
    font-size: 15px;
  }

  .factors-grid {
    grid-template-columns: 1fr;
    border-radius: 16px;
  }

  .factor-card {
    min-height: 205px;
    padding: 24px 22px;
    border-right: 0;
    border-bottom: 1px solid rgba(31, 104, 91, 0.13);
  }

  .factor-card:nth-child(even),
  .factor-card:nth-child(4),
  .factor-card:nth-child(n + 5) {
    border-right: 0;
    border-bottom: 1px solid rgba(31, 104, 91, 0.13);
  }

  .factor-copy {
    padding-top: 36px;
  }

  .factor-summary {
    min-height: 270px;
  }
}

@media (hover: none) {
  .factor-card .factor-detail {
    max-height: 130px;
    margin-top: 16px;
    opacity: 1;
    transform: none;
  }

  .factor-card .factor-line {
    opacity: 0.4;
    transform: scaleX(1);
  }
}

@media (prefers-reduced-motion: reduce) {

  .factor-card,
  .factor-icon,
  .factor-detail,
  .factor-line {
    transition: none;
  }
}
</style>
