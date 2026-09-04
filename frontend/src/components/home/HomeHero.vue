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
        MELBOURNE LIVEABILITY
        <span>•</span>
        OPEN DATA
      </p>

      <h1>
        Explore Melbourne through
        <span>what matters to you.</span>
      </h1>

      <p class="hero-description">
        Compare liveability across Greater Melbourne using
        Population, Housing and Climate.
      </p>

      <p class="hero-supporting">
        Set your priorities, explore different areas and see how
        liveability conditions may change across future years.
      </p>

      <div class="hero-actions">
        <RouterLink to="/today" class="hero-button primary">
          Explore Melbourne Today

          <span aria-hidden="true">
            →
          </span>
        </RouterLink>

        <RouterLink to="/projection" class="hero-button secondary">
          Explore Future Melbourne
        </RouterLink>
      </div>

      <div class="hero-factors">
        <div class="factor">
          <span class="factor-icon"></span>

          <div>
            <strong>Population</strong>
            <span>People & growth</span>
          </div>
        </div>

        <div class="factor">
          <span class="factor-icon"></span>

          <div>
            <strong>Housing</strong>
            <span>Housing conditions</span>
          </div>
        </div>

        <div class="factor">
          <span class="factor-icon"></span>

          <div>
            <strong>Climate</strong>
            <span>Climate & environment</span>
          </div>
        </div>
      </div>

      <div class="hero-footnote">
        <span>
          Greater Melbourne
        </span>

        <span class="divider"></span>

        <span>
          Current + projected conditions
        </span>

        <span class="divider"></span>

        <span>
          Personalised liveability
        </span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-section {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;

  padding: 68px 0 58px;
}

.hero-content {
  width: 100%;
  max-width: 1100px;
}

/* Eyebrow */

.eyebrow {
  display: flex;
  align-items: center;

  gap: 10px;

  margin: 0 0 16px;

  color: var(--color-primary);

  font-size: 12px;
  font-weight: 700;

  letter-spacing: 0.13em;

  text-transform: uppercase;
}

.eyebrow span {
  opacity: 0.5;
}

/* Main heading */

.hero-content h1 {
  max-width: 1100px;

  margin: 0;

  color: var(--color-text);

  font-family: var(--font-display);

  font-size: clamp(54px,
      5vw,
      76px);

  font-weight: 700;

  line-height: 0.98;

  letter-spacing: -0.04em;
}

.hero-content h1 span {
  display: block;

  color: var(--color-primary);
}

/* Description */

.hero-description {
  max-width: 760px;

  margin: 24px 0 0;

  color: var(--color-text);

  font-size: 16px;
  line-height: 1.6;
}

.hero-supporting {
  max-width: 720px;

  margin: 7px 0 0;

  color: var(--color-text-secondary);

  font-size: 14px;
  line-height: 1.6;
}

/* Actions */

.hero-actions {
  display: flex;
  flex-wrap: wrap;

  gap: 12px;

  margin-top: 24px;
}

.hero-button {
  min-height: 48px;

  padding: 0 22px;

  display: inline-flex;

  align-items: center;
  justify-content: center;

  gap: 16px;

  border-radius: var(--radius-sm);

  font-size: 13px;
  font-weight: 700;

  text-decoration: none;

  transition:
    transform 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.hero-button:hover {
  transform: translateY(-2px);
}

.hero-button.primary {
  border: 1px solid var(--color-primary);

  background: var(--color-primary);

  color: #071721;
}

.hero-button.primary span {
  font-size: 19px;
}

.hero-button.secondary {
  border: 1px solid var(--color-border);

  background: transparent;

  color: var(--color-text);
}

.hero-button.secondary:hover {
  border-color: var(--color-primary);
}

/* Factors */

.hero-factors {
  max-width: 780px;

  margin-top: 30px;
  padding-top: 20px;

  display: grid;

  grid-template-columns:
    repeat(3, 1fr);

  gap: 28px;

  border-top: 1px solid var(--color-border);
}

.factor {
  display: flex;
  align-items: center;

  gap: 12px;
}

.factor-icon {
  width: 9px;
  height: 9px;

  flex-shrink: 0;

  border-radius: 50%;

  background: var(--color-primary);

  box-shadow:
    0 0 0 5px color-mix(in srgb,
      var(--color-primary) 10%,
      transparent);
}

.factor div {
  display: flex;
  flex-direction: column;

  gap: 4px;
}

.factor strong {
  color: var(--color-text);

  font-size: 13px;
}

.factor div span {
  color: var(--color-text-secondary);

  font-size: 12px;
}

/* Footer information */

.hero-footnote {
  display: flex;
  flex-wrap: wrap;

  align-items: center;

  gap: 11px;

  margin-top: 20px;

  color: var(--color-text-secondary);

  font-size: 12px;
}

.divider {
  width: 4px;
  height: 4px;

  border-radius: 50%;

  background: var(--color-border);
}

/* Responsive */

@media (max-width: 700px) {
  .hero-section {
    min-height: auto;

    width: min(calc(100% - 40px),
        var(--container-width));

    padding: 52px 0 64px;
  }

  .hero-content h1 {
    font-size: clamp(46px,
        12vw,
        64px);
  }

  .hero-description {
    font-size: 16px;
  }

  .hero-supporting {
    font-size: 14px;
  }

  .hero-actions {
    flex-direction: column;
  }

  .hero-button {
    width: 100%;
  }

  .hero-factors {
    grid-template-columns: 1fr;

    gap: 17px;
  }
}

@media (max-width: 480px) {
  .hero-content h1 {
    font-size: 44px;
  }

  .eyebrow {
    font-size: 10px;
  }

  .hero-footnote {
    align-items: flex-start;
    flex-direction: column;

    gap: 6px;
  }

  .hero-footnote .divider {
    display: none;
  }
}
</style>
