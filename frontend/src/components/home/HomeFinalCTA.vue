<template>
  <section class="final-cta">
    <div class="cta-inner">
      <div class="cta-copy">
        <p class="eyebrow">
          READY TO EXPLORE?
        </p>

        <h2>
          What does liveability
          <span>
            look like for you?
          </span>
        </h2>

        <p>
          Set your priorities and explore Greater Melbourne
          based on Population, Housing and Climate.
        </p>
      </div>

      <div class="cta-actions">
        <RouterLink to="/today" class="cta-button primary">
          Explore Melbourne Today

          <span aria-hidden="true">
            →
          </span>
        </RouterLink>

        <RouterLink to="/projection" class="cta-button secondary">
          Explore Future Melbourne
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.final-cta {
  padding: 64px 0 72px;

  border-top:
    1px solid var(--color-border);

  background:
    linear-gradient(135deg,
      var(--color-surface),
      color-mix(in srgb,
        var(--color-primary) 6%,
        var(--color-surface)));
}

.cta-inner {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;

  padding: 42px 48px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 50px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-lg);

  background:
    var(--color-surface-dark);
}

/* Copy */

.eyebrow {
  margin: 0 0 12px;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.cta-copy h2 {
  max-width: 720px;

  margin: 0;

  font-family:
    var(--font-display);

  font-size: clamp(38px,
      3.8vw,
      54px);

  line-height: 1.05;

  letter-spacing: -0.035em;
}

.cta-copy h2 span {
  display: block;

  color:
    var(--color-primary);
}

.cta-copy>p:last-child {
  max-width: 620px;

  margin: 18px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.7;
}

/* Buttons */

.cta-actions {
  min-width: 250px;

  display: flex;

  flex-direction: column;

  gap: 10px;
}

.cta-button {
  min-height: 50px;

  padding: 0 18px;

  display: flex;

  align-items: center;
  justify-content: space-between;

  gap: 18px;

  border-radius:
    var(--radius-sm);

  font-size: 11px;
  font-weight: 700;

  text-decoration: none;

  transition:
    transform 0.2s ease,
    border-color 0.2s ease,
    background 0.2s ease;
}

.cta-button:hover {
  transform:
    translateY(-2px);
}

.primary {
  border:
    1px solid var(--color-primary);

  background:
    var(--color-primary);

  color: #071721;
}

.primary span {
  font-size: 18px;

  transition:
    transform 0.2s ease;
}

.primary:hover span {
  transform:
    translateX(3px);
}

.secondary {
  border:
    1px solid var(--color-border);

  color:
    var(--color-text);

  background:
    transparent;
}

.secondary:hover {
  border-color:
    var(--color-primary);
}

/* Responsive */

@media (max-width: 850px) {
  .cta-inner {
    align-items: stretch;

    flex-direction: column;
  }

  .cta-actions {
    min-width: 0;
  }
}

@media (max-width: 700px) {
  .final-cta {
    padding: 54px 0 60px;
  }

  .cta-inner {
    width: min(calc(100% - 40px),
        var(--container-width));

    padding: 30px 24px;
  }

  .cta-copy h2 {
    font-size: 38px;
  }

  .cta-copy>p:last-child {
    font-size: 12px;
  }
}
</style>
