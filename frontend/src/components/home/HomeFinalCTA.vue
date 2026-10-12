<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const section = computed(() => ({
  eyebrow: props.home?.final_cta?.eyebrow ?? 'READY TO EXPLORE?',
  title: props.home?.final_cta?.title ?? 'What does liveability',
  highlightedTitle: props.home?.final_cta?.highlighted_title ?? 'look like for you?',
  description:
    props.home?.final_cta?.description
    ?? 'Set your preferences and explore Greater Melbourne from current conditions in 2026 through supported future projections.',
  primaryCta: props.home?.final_cta?.primary_cta ?? {
    label: 'Explore Today',
    route: '/today',
  },
  secondaryCta: props.home?.final_cta?.secondary_cta ?? {
    label: 'Explore Future Projections',
    route: '/projection',
  },
}))
</script>

<template>
  <section class="final-section">
    <div class="final-grid" aria-hidden="true" />
    <div class="final-orbit final-orbit--one" aria-hidden="true" />
    <div class="final-orbit final-orbit--two" aria-hidden="true" />
    <div class="final-glow" aria-hidden="true" />

    <div class="page-container">
      <div class="final-card">
        <div class="final-content">
          <p class="final-eyebrow">{{ section.eyebrow }}</p>

          <h2>
            {{ section.title }}
            <span>{{ section.highlightedTitle }}</span>
          </h2>

          <p class="final-description">
            {{ section.description }}
          </p>

          <div class="final-actions">
            <RouterLink :to="section.primaryCta.route" class="final-button final-button--primary">
              <span>{{ section.primaryCta.label }}</span>
              <span aria-hidden="true">→</span>
            </RouterLink>

            <RouterLink :to="section.secondaryCta.route" class="final-button final-button--secondary">
              <span>{{ section.secondaryCta.label }}</span>
              <span aria-hidden="true">↗</span>
            </RouterLink>
          </div>

          <div class="final-meta">
            <span>
              <span class="meta-dot meta-dot--current" aria-hidden="true" />
              Current conditions
            </span>

            <span>
              <span class="meta-dot meta-dot--future" aria-hidden="true" />
              Future projections
            </span>

            <span>
              <span class="meta-dot meta-dot--personal" aria-hidden="true" />
              Personalised exploration
            </span>
          </div>
        </div>

        <div class="final-visual" aria-hidden="true">
          <div class="visual-core">
            <div class="core-ring core-ring--one" />
            <div class="core-ring core-ring--two" />
            <div class="core-ring core-ring--three" />

            <div class="core-centre">
              <span>YOUR</span>
              <strong>MELBOURNE</strong>
            </div>

            <span class="core-node core-node--1">2026</span>
            <span class="core-node core-node--2">FIT</span>
            <span class="core-node core-node--3">AI</span>
            <span class="core-node core-node--4">2052</span>
            <span class="core-node core-node--5">TOP 5</span>
            <span class="core-node core-node--6">A / B</span>
          </div>

          <div class="visual-caption">
            <span>ONE PERSONALISED VIEW</span>
            <strong>From today to future possibilities.</strong>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.final-section {
  position: relative;
  overflow: hidden;
  padding: clamp(82px, 9vw, 126px) 0;
  background:
    radial-gradient(circle at 80% 20%, rgba(91, 180, 159, 0.14), transparent 28%),
    radial-gradient(circle at 12% 86%, rgba(227, 188, 102, 0.09), transparent 24%),
    #104d45;
}

.final-grid {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(215, 241, 235, 0.045) 1px, transparent 1px),
    linear-gradient(90deg, rgba(215, 241, 235, 0.045) 1px, transparent 1px);
  background-size: 52px 52px;
  mask-image: linear-gradient(to bottom, transparent, black 16%, black 84%, transparent);
}

.final-card {
  position: relative;
  z-index: 2;
  overflow: hidden;
  display: grid;
  grid-template-columns: minmax(0, 1.1fr) minmax(380px, 0.9fr);
  align-items: center;
  border: 1px solid rgba(209, 239, 231, 0.15);
  border-radius: 28px;
  background:
    linear-gradient(135deg, rgba(255, 255, 255, 0.055), rgba(255, 255, 255, 0.018));
  box-shadow: 0 32px 80px rgba(4, 37, 32, 0.16);
  backdrop-filter: blur(18px);
}

.final-content {
  padding: clamp(42px, 6vw, 72px);
}

.final-eyebrow {
  margin: 0 0 18px;
  color: #9fd9cc;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.final-content h2 {
  max-width: 750px;
  margin: 0;
  color: white;
  font-size: clamp(46px, 5.4vw, 76px);
  font-weight: 760;
  line-height: 1;
  letter-spacing: -0.055em;
}

.final-content h2 span {
  display: block;
  margin-top: 5px;
  color: #e2c477;
}

.final-description {
  max-width: 650px;
  margin: 25px 0 0;
  color: rgba(237, 249, 246, 0.74);
  font-size: 15px;
  line-height: 1.72;
}

.final-actions {
  margin-top: 31px;
  display: flex;
  flex-wrap: wrap;
  gap: 11px;
}

.final-button {
  min-height: 51px;
  padding: 0 18px;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 760;
  transition:
    transform var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast);
}

.final-button:hover {
  transform: translateY(-2px);
}

.final-button:focus-visible {
  outline: 3px solid rgba(229, 199, 118, 0.33);
  outline-offset: 3px;
}

.final-button--primary {
  min-width: 180px;
  background: white;
  color: #155f54;
}

.final-button--primary:hover {
  background: #edf7f4;
}

.final-button--secondary {
  border: 1px solid rgba(218, 241, 235, 0.22);
  background: rgba(255, 255, 255, 0.05);
  color: #d6ede7;
}

.final-button--secondary:hover {
  border-color: rgba(226, 196, 119, 0.45);
  background: rgba(226, 196, 119, 0.08);
  color: #efd78f;
}

.final-meta {
  margin-top: 27px;
  display: flex;
  flex-wrap: wrap;
  gap: 11px 18px;
}

.final-meta>span {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  color: rgba(229, 244, 240, 0.62);
  font-size: 9px;
}

.meta-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
}

.meta-dot--current {
  background: #84c8b8;
}

.meta-dot--future {
  background: #dfba67;
}

.meta-dot--personal {
  background: white;
}

/* VISUAL */

.final-visual {
  position: relative;
  min-height: 480px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-left: 1px solid rgba(208, 239, 231, 0.12);
  background:
    radial-gradient(circle at center, rgba(97, 181, 162, 0.13), transparent 55%);
}

.visual-core {
  position: relative;
  width: 330px;
  height: 330px;
}

.core-ring {
  position: absolute;
  border: 1px solid rgba(189, 229, 219, 0.15);
  border-radius: 50%;
}

.core-ring--one {
  inset: 8px;
  animation: ring-rotate 24s linear infinite;
}

.core-ring--two {
  inset: 56px;
  border-style: dashed;
  animation: ring-rotate-reverse 19s linear infinite;
}

.core-ring--three {
  inset: 100px;
  border-color: rgba(227, 196, 116, 0.24);
}

.core-centre {
  position: absolute;
  top: 50%;
  left: 50%;
  width: 108px;
  height: 108px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-direction: column;
  border: 1px solid rgba(215, 239, 233, 0.22);
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.055);
  box-shadow: 0 0 42px rgba(81, 165, 147, 0.1);
  transform: translate(-50%, -50%);
}

.core-centre span {
  color: #9ed7ca;
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.16em;
}

.core-centre strong {
  margin-top: 4px;
  color: white;
  font-size: 12px;
}

.core-node {
  position: absolute;
  min-width: 46px;
  min-height: 29px;
  padding: 0 9px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid rgba(207, 237, 229, 0.18);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.065);
  color: #d5ece6;
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.05em;
  box-shadow: 0 8px 22px rgba(3, 36, 31, 0.1);
}

.core-node--1 {
  top: 8px;
  left: 50%;
  transform: translateX(-50%);
}

.core-node--2 {
  top: 70px;
  right: 7px;
}

.core-node--3 {
  right: 15px;
  bottom: 68px;
  color: #e6c87a;
}

.core-node--4 {
  bottom: 6px;
  left: 50%;
  transform: translateX(-50%);
}

.core-node--5 {
  bottom: 67px;
  left: 4px;
}

.core-node--6 {
  top: 69px;
  left: 4px;
}

.visual-caption {
  position: absolute;
  right: 28px;
  bottom: 28px;
  left: 28px;
  padding-top: 16px;
  display: flex;
  justify-content: space-between;
  gap: 20px;
  border-top: 1px solid rgba(209, 239, 231, 0.11);
}

.visual-caption span {
  color: #9fd8cc;
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.14em;
}

.visual-caption strong {
  color: rgba(241, 249, 247, 0.74);
  font-size: 9px;
  font-weight: 650;
}

/* BACKGROUND */

.final-orbit {
  position: absolute;
  border: 1px solid rgba(199, 232, 224, 0.06);
  border-radius: 50%;
  pointer-events: none;
}

.final-orbit--one {
  top: -320px;
  right: -210px;
  width: 660px;
  height: 660px;
}

.final-orbit--two {
  bottom: -370px;
  left: -240px;
  width: 690px;
  height: 690px;
}

.final-glow {
  position: absolute;
  top: 20%;
  right: 17%;
  width: 310px;
  height: 310px;
  border-radius: 50%;
  background: rgba(91, 180, 159, 0.08);
  filter: blur(80px);
}

/* MOTION */

@keyframes ring-rotate {
  from {
    transform: rotate(0deg);
  }

  to {
    transform: rotate(360deg);
  }
}

@keyframes ring-rotate-reverse {
  from {
    transform: rotate(360deg);
  }

  to {
    transform: rotate(0deg);
  }
}

/* RESPONSIVE */

@media (max-width: 1000px) {
  .final-card {
    grid-template-columns: 1fr;
  }

  .final-visual {
    min-height: 400px;
    border-top: 1px solid rgba(208, 239, 231, 0.12);
    border-left: 0;
  }
}

@media (max-width: 700px) {
  .final-section {
    padding: 72px 0;
  }

  .final-content {
    padding: 38px 25px;
  }

  .final-content h2 {
    font-size: clamp(44px, 12vw, 61px);
  }

  .final-description {
    font-size: 14px;
  }

  .final-actions {
    flex-direction: column;
  }

  .final-button {
    width: 100%;
  }

  .final-visual {
    min-height: 350px;
  }

  .visual-core {
    width: 280px;
    height: 280px;
  }

  .core-centre {
    width: 94px;
    height: 94px;
  }

  .visual-caption {
    align-items: flex-start;
    flex-direction: column;
  }
}

@media (max-width: 440px) {
  .final-card {
    border-radius: 19px;
  }

  .final-meta {
    flex-direction: column;
  }

  .final-visual {
    min-height: 315px;
  }

  .visual-core {
    transform: scale(0.86);
  }
}

@media (prefers-reduced-motion: reduce) {

  .core-ring--one,
  .core-ring--two {
    animation: none;
  }

  .final-button {
    transition: none;
  }
}
</style>
