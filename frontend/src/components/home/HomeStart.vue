<template>
  <section class="story-section">
    <div class="story-heading">
      <div>
        <p class="eyebrow">
          WHY LIVEABILITY MATTERS
        </p>

        <h2>
          Melbourne is changing.
          <span>
            Different areas feel it differently.
          </span>
        </h2>
      </div>

      <p class="story-intro">
        Population growth, housing conditions and climate pressures
        do not affect every part of Melbourne in the same way.
        Understanding these differences can help you explore which
        areas better align with what matters to you.
      </p>
    </div>

    <div class="factor-grid">
      <!-- Population -->
      <article class="factor-card">
        <div class="factor-top">
          <span class="factor-number">
            01
          </span>

          <span class="factor-line"></span>
        </div>

        <div class="factor-icon population-icon" aria-hidden="true">
          <span></span>
          <span></span>
          <span></span>
        </div>

        <h3>
          Population
        </h3>

        <p>
          Explore how population-related conditions and growth
          pressures vary across Greater Melbourne.
        </p>

        <span class="factor-label">
          PEOPLE & GROWTH
        </span>
      </article>

      <!-- Housing -->
      <article class="factor-card">
        <div class="factor-top">
          <span class="factor-number">
            02
          </span>

          <span class="factor-line"></span>
        </div>

        <div class="factor-icon housing-icon" aria-hidden="true">
          <span></span>
        </div>

        <h3>
          Housing
        </h3>

        <p>
          Compare housing conditions across areas and understand
          how they contribute to overall liveability.
        </p>

        <span class="factor-label">
          HOUSING CONDITIONS
        </span>
      </article>

      <!-- Climate -->
      <article class="factor-card">
        <div class="factor-top">
          <span class="factor-number">
            03
          </span>

          <span class="factor-line"></span>
        </div>

        <div class="factor-icon climate-icon" aria-hidden="true">
          <span></span>
        </div>

        <h3>
          Climate
        </h3>

        <p>
          See how climate-related conditions differ between areas
          and how they may change over time.
        </p>

        <span class="factor-label">
          CLIMATE & ENVIRONMENT
        </span>
      </article>
    </div>

    <div class="story-message">
      <span class="message-marker"></span>

      <p>
        But liveability is not only about the data.
        <strong>
          What matters most depends on you.
        </strong>
      </p>
    </div>
  </section>
</template>

<style scoped>
.story-section {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;

  padding: 72px 0 78px;
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.story-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(320px, 0.72fr);

  gap: clamp(45px,
      7vw,
      100px);

  align-items: end;

  margin-bottom: 48px;
}

.eyebrow {
  margin: 0 0 13px;

  color: var(--color-primary);

  font-size: 11px;
  font-weight: 700;

  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.story-heading h2 {
  max-width: 720px;

  margin: 0;

  color: var(--color-text);

  font-family: var(--font-display);

  font-size: clamp(38px,
      4vw,
      58px);

  line-height: 1.05;

  letter-spacing: -0.035em;
}

.story-heading h2 span {
  display: block;

  color: var(--color-text-secondary);

  opacity: 0.9;
}

.story-intro {
  margin: 0;

  color: var(--color-text-secondary);

  font-size: 14px;

  line-height: 1.75;
}

/* -------------------------------- */
/* FACTOR GRID                      */
/* -------------------------------- */

.factor-grid {
  display: grid;

  grid-template-columns:
    repeat(3, 1fr);

  border-top:
    1px solid var(--color-border);

  border-bottom:
    1px solid var(--color-border);
}

.factor-card {
  min-width: 0;

  padding: 28px 28px 30px;

  position: relative;

  border-right:
    1px solid var(--color-border);

  transition:
    background 0.2s ease,
    transform 0.2s ease;
}

.factor-card:last-child {
  border-right: 0;
}

.factor-card:hover {
  background:
    var(--color-surface);

  transform:
    translateY(-3px);
}

/* -------------------------------- */
/* CARD TOP                         */
/* -------------------------------- */

.factor-top {
  display: flex;
  align-items: center;

  gap: 13px;

  margin-bottom: 28px;
}

.factor-number {
  color: var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.12em;
}

.factor-line {
  height: 1px;

  flex: 1;

  background:
    var(--color-border);
}

/* -------------------------------- */
/* ICONS                            */
/* -------------------------------- */

.factor-icon {
  width: 42px;
  height: 42px;

  margin-bottom: 22px;

  position: relative;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-surface-dark);
}

/* Population */

.population-icon {
  display: flex;

  align-items: flex-end;
  justify-content: center;

  gap: 3px;

  padding: 9px;
}

.population-icon span {
  width: 6px;

  border-radius:
    999px 999px 2px 2px;

  background:
    var(--color-primary);
}

.population-icon span:nth-child(1) {
  height: 12px;

  opacity: 0.55;
}

.population-icon span:nth-child(2) {
  height: 22px;
}

.population-icon span:nth-child(3) {
  height: 17px;

  opacity: 0.75;
}

/* Housing */

.housing-icon span {
  width: 20px;
  height: 16px;

  position: absolute;

  left: 10px;
  bottom: 8px;

  border:
    2px solid var(--color-primary);

  border-top: 0;
}

.housing-icon span::before {
  content: "";

  width: 16px;
  height: 16px;

  position: absolute;

  left: 0;
  top: -9px;

  border-top:
    2px solid var(--color-primary);

  border-left:
    2px solid var(--color-primary);

  transform:
    rotate(45deg);
}

/* Climate */

.climate-icon span {
  width: 16px;
  height: 16px;

  position: absolute;

  left: 12px;
  top: 12px;

  border:
    2px solid var(--color-primary);

  border-radius: 50%;
}

.climate-icon span::before,
.climate-icon span::after {
  content: "";

  position: absolute;

  background:
    var(--color-primary);
}

.climate-icon span::before {
  width: 2px;
  height: 26px;

  left: 5px;
  top: -7px;
}

.climate-icon span::after {
  width: 26px;
  height: 2px;

  left: -7px;
  top: 5px;
}

/* -------------------------------- */
/* CARD CONTENT                     */
/* -------------------------------- */

.factor-card h3 {
  margin: 0 0 11px;

  color: var(--color-text);

  font-family: var(--font-display);

  font-size: 27px;

  line-height: 1.2;
}

.factor-card p {
  min-height: 72px;

  margin: 0 0 24px;

  color: var(--color-text-secondary);

  font-size: 13px;

  line-height: 1.7;
}

.factor-label {
  color: var(--color-muted);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.1em;
}

/* -------------------------------- */
/* STORY TRANSITION                 */
/* -------------------------------- */

.story-message {
  max-width: 900px;

  margin: 42px auto 0;

  display: flex;

  align-items: center;
  justify-content: center;

  gap: 14px;

  text-align: center;
}

.message-marker {
  width: 5px;
  height: 5px;

  flex-shrink: 0;

  border-radius: 50%;

  background:
    var(--color-primary);
}

.story-message p {
  margin: 0;

  color: var(--color-text-secondary);

  font-family: var(--font-display);

  font-size: 21px;

  line-height: 1.5;
}

.story-message strong {
  color: var(--color-text);
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 900px) {
  .story-heading {
    grid-template-columns: 1fr;

    gap: 22px;
  }

  .story-intro {
    max-width: 680px;
  }

  .factor-grid {
    grid-template-columns: 1fr;
  }

  .factor-card {
    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }

  .factor-card:last-child {
    border-bottom: 0;
  }

  .factor-card p {
    min-height: auto;
  }
}

@media (max-width: 700px) {
  .story-section {
    width: min(calc(100% - 40px),
        var(--container-width));

    padding:
      60px 0 68px;
  }

  .story-heading h2 {
    font-size: 38px;
  }

  .story-intro {
    font-size: 13px;
  }

  .factor-card {
    padding:
      25px 22px;
  }

  .story-message {
    align-items: flex-start;

    text-align: left;
  }

  .story-message p {
    font-size: 19px;
  }
}
</style>
