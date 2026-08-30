<script setup>
defineProps({
  home: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section class="hero-section">
    <div class="hero-content">
      <p class="eyebrow">
        {{ home.project_name }} • {{ home.start_year }}–{{ home.end_year }}
      </p>

      <h1>
        {{ home.hero.title }}
      </h1>

      <p class="hero-description">
        {{ home.hero.description }}
      </p>

      <div class="dimension-tags">
        <span
          v-for="dimension in home.dimensions"
          :key="dimension.key"
          class="dimension-tag"
        >
          {{ dimension.label }}
        </span>
      </div>
    </div>

    <div class="tutorial-card">
      <div class="tutorial-header">
        <div class="tutorial-heading">
          <p>Quick Tutorial</p>
          <h2>{{ home.tutorial.title }}</h2>
        </div>

        <span class="auto-replay">AUTO REPLAY</span>
      </div>

      <div class="tutorial-media">
        <video
          v-if="home.tutorial.media_url"
          :src="home.tutorial.media_url"
          autoplay
          muted
          loop
          playsinline
        />
      </div>

      <div class="tutorial-steps">
        <div
          v-for="step in home.tutorial.steps"
          :key="step"
          class="tutorial-step"
        >
          {{ step }}
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-section {
  width: min(calc(100% - 112px), var(--container-width));
  margin: 0 auto;
  padding: 95px 0 55px;

  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(420px, 0.85fr);
  align-items: start;
  gap: clamp(50px, 7vw, 110px);
}

.hero-content {
  min-width: 0;
}

.eyebrow {
  margin: 0 0 24px;

  color: var(--color-primary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
}

.hero-content h1 {
  margin: 0;
  max-width: 650px;

  font-family: var(--font-display);
  font-size: clamp(64px, 6.2vw, 96px);
  font-weight: 700;
  line-height: 1.02;
  letter-spacing: -0.045em;
}

.hero-description {
  max-width: 680px;
  margin: 32px 0 0;

  color: var(--color-text-secondary);
  font-size: 16px;
  line-height: 1.75;
}

.dimension-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-top: 28px;
}

.dimension-tag {
  padding: 7px 13px;

  border: 1px solid var(--color-border);
  border-radius: 999px;

  color: var(--color-text-secondary);
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.04em;
}

/* Tutorial */

.tutorial-card {
  overflow: hidden;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  background: var(--color-surface);
}

.tutorial-header {
  padding: 24px 26px 22px;

  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 24px;
}

.tutorial-heading p {
  margin: 0 0 8px;

  color: var(--color-primary);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
}

.tutorial-heading h2 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 700;
  line-height: 1.2;
}

.auto-replay {
  flex-shrink: 0;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.tutorial-media {
  min-height: 360px;
  overflow: hidden;

  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);

  background: var(--color-surface-dark);

  display: flex;
  align-items: center;
  justify-content: center;
}

.tutorial-media video {
  width: 100%;
  height: 100%;
  min-height: 360px;
  object-fit: cover;
}

.tutorial-steps {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
}

.tutorial-step {
  min-width: 0;
  padding: 20px 18px;

  border-right: 1px solid var(--color-border);

  color: var(--color-text-secondary);
  text-align: center;
  font-size: 12px;
  line-height: 1.4;
}

.tutorial-step:last-child {
  border-right: 0;
}

/* Tablet */

@media (max-width: 1050px) {
  .hero-section {
    grid-template-columns: 1fr;
  }

  .tutorial-card {
    max-width: 720px;
  }
}

/* Mobile */

@media (max-width: 700px) {
  .hero-section {
    width: min(calc(100% - 40px), var(--container-width));
    padding-top: 65px;
    gap: 45px;
  }

  .hero-content h1 {
    font-size: clamp(48px, 13vw, 68px);
  }

  .hero-description {
    font-size: 15px;
  }

  .tutorial-media,
  .tutorial-media video {
    min-height: 250px;
  }
}

/* Small mobile */

@media (max-width: 480px) {
  .hero-section {
    padding-top: 48px;
  }

  .hero-content h1 {
    font-size: clamp(42px, 13vw, 56px);
  }

  .tutorial-header {
    padding: 20px;
  }

  .tutorial-steps {
    grid-template-columns: 1fr;
  }

  .tutorial-step {
    border-right: 0;
    border-bottom: 1px solid var(--color-border);
  }

  .tutorial-step:last-child {
    border-bottom: 0;
  }
}
</style>
