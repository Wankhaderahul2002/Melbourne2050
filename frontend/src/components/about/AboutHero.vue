<script setup>
import { RouterLink } from 'vue-router'

defineProps({
  data: {
    type: Object,
    required: true,
  },
})

function scrollToSection(target) {
  const element = document.getElementById(target)

  if (element) {
    element.scrollIntoView({
      behavior: 'smooth',
      block: 'start',
    })
  }
}
</script>

<template>
  <section class="about-hero">
    <div class="hero-container">

      <div class="hero-copy">
        <span v-if="data.eyebrow" class="eyebrow">
          <span class="eyebrow-dot" aria-hidden="true" />
          {{ data.eyebrow }}
        </span>

        <h1>
          {{ data.heading }}
        </h1>

        <p v-if="data.subheading" class="hero-subheading">
          {{ data.subheading }}
        </p>

        <p v-if="data.description" class="hero-description">
          {{ data.description }}
        </p>

        <div class="hero-actions">
          <RouterLink v-if="data.primary_action" :to="data.primary_action.path" class="primary-action">
            {{ data.primary_action.label }}

            <span aria-hidden="true">
              ↗
            </span>
          </RouterLink>

          <button v-if="data.secondary_action" type="button" class="secondary-action"
            @click="scrollToSection(data.secondary_action.target)">
            {{ data.secondary_action.label }}
            <span aria-hidden="true">
              ↓
            </span>
          </button>
        </div>
      </div>

      <aside v-if="data.priority_panel" class="priority-panel">
        <div class="panel-decoration" aria-hidden="true" />

        <div class="panel-content">
          <div class="panel-top">
            <span class="panel-eyebrow">
              {{ data.priority_panel.eyebrow }}
            </span>

            <span class="panel-arrow" aria-hidden="true">
              ↗
            </span>
          </div>

          <div class="panel-main">
            <h2>
              {{ data.priority_panel.heading }}
            </h2>

            <p>
              {{ data.priority_panel.description }}
            </p>

            <div class="factor-grid">
              <span v-for="(factor, index) in data.priority_panel.factors ?? []" :key="factor" class="factor-pill">
                <small>
                  {{ String(index + 1).padStart(2, '0') }}
                </small>

                {{ factor }}
              </span>
            </div>
          </div>

          <div v-if="data.priority_panel.steps?.length" class="panel-steps">
            <template v-for="(step, index) in data.priority_panel.steps" :key="step">
              <span class="step">
                {{ step }}
              </span>

              <span v-if="index < data.priority_panel.steps.length - 1" class="step-arrow" aria-hidden="true">
                →
              </span>
            </template>
          </div>
        </div>
      </aside>
    </div>
  </section>
</template>

<style scoped>
.about-hero {
  padding: 0 24px;
  background: #f7faf8;
  border-bottom: 1px solid var(--color-border);
}

.hero-container {
  width: min(1220px, 100%);
  min-height: 580px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(380px, 0.85fr);
  gap: 80px;
  align-items: center;
  padding: 48px 0 58px;
}

.hero-copy {
  max-width: 700px;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 26px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.15em;
  text-transform: uppercase;
}

.eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-primary);
}

h1 {
  max-width: 660px;
  margin: 0 0 26px;
  color: var(--color-text);
  font-size: clamp(48px, 5.3vw, 72px);
  font-weight: 800;
  line-height: 0.98;
  letter-spacing: -0.05em;
}

.hero-subheading {
  max-width: 590px;
  margin: 0 0 20px;
  color: var(--color-text);
  font-size: 20px;
  font-weight: 500;
  line-height: 1.55;
}

.hero-description {
  max-width: 650px;
  margin: 0 0 30px;
  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.8;
}

.hero-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
}

.primary-action,
.secondary-action {
  min-height: 48px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 18px;
  padding: 0 20px;
  border-radius: 8px;
  font-family: inherit;
  font-size: 12px;
  font-weight: 750;
  text-decoration: none;
  cursor: pointer;
  transition: transform var(--transition-fast), background var(--transition-fast);
}

.primary-action {
  border: 1px solid var(--color-primary);
  background: var(--color-primary);
  color: #ffffff;
}

.primary-action:hover {
  transform: translateY(-1px);
}

.secondary-action {
  border: 1px solid transparent;
  background: transparent;
  color: var(--color-primary);
}

.secondary-action:hover {
  background: var(--color-primary-subtle);
}

.priority-panel {
  position: relative;
  min-height: 475px;
  overflow: hidden;
  border-radius: 24px;
  background: #165c53;
  color: #ffffff;
}

.panel-decoration {
  position: absolute;
  width: 420px;
  height: 420px;
  right: -210px;
  top: 55px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 50%;
  box-shadow: 0 0 0 70px rgba(255, 255, 255, 0.025), 0 0 0 140px rgba(255, 255, 255, 0.018);
}

.panel-content {
  position: relative;
  z-index: 1;
  min-height: 475px;
  display: flex;
  flex-direction: column;
  padding: 42px 34px 28px;
}

.panel-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.panel-eyebrow {
  color: rgba(255, 255, 255, 0.72);
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
}

.panel-arrow {
  font-size: 27px;
  font-weight: 300;
}

.panel-main {
  margin-top: 54px;
}

.panel-main h2 {
  max-width: 360px;
  margin: 0 0 18px;
  color: #ffffff;
  font-size: clamp(30px, 3vw, 42px);
  font-weight: 780;
  line-height: 1.05;
  letter-spacing: -0.04em;
}

.panel-main>p {
  margin: 0 0 28px;
  color: rgba(255, 255, 255, 0.78);
  font-size: 13px;
}

.factor-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}

.factor-pill {
  min-height: 36px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 10px;
  border: 1px solid rgba(255, 255, 255, 0.24);
  border-radius: 6px;
  color: rgba(255, 255, 255, 0.9);
  font-size: 9px;
  white-space: nowrap;
}

.factor-pill small {
  color: rgba(255, 255, 255, 0.56);
  font-size: 7px;
}

.panel-steps {
  margin-top: auto;
  padding-top: 22px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.2);
}

.step {
  color: rgba(255, 255, 255, 0.75);
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.step-arrow {
  color: rgba(255, 255, 255, 0.65);
  font-size: 18px;
}

@media (max-width: 1000px) {
  .hero-container {
    grid-template-columns: 1fr;
    gap: 45px;
    padding: 60px 0;
  }

  .hero-copy {
    max-width: 760px;
  }

  .priority-panel {
    width: min(620px, 100%);
  }
}

@media (max-width: 600px) {
  .about-hero {
    padding: 0 16px;
  }

  .hero-container {
    min-height: auto;
    padding: 44px 0;
  }

  .eyebrow {
    margin-bottom: 20px;
  }

  h1 {
    font-size: 46px;
  }

  .hero-subheading {
    font-size: 17px;
  }

  .hero-actions {
    align-items: stretch;
    flex-direction: column;
  }

  .primary-action,
  .secondary-action {
    width: 100%;
  }

  .priority-panel {
    min-height: 440px;
    border-radius: 18px;
  }

  .panel-content {
    min-height: 440px;
    padding: 28px 22px 24px;
  }

  .panel-main {
    margin-top: 40px;
  }

  .factor-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .panel-steps {
    gap: 8px;
  }

  .step {
    font-size: 7px;
  }
}
</style>
