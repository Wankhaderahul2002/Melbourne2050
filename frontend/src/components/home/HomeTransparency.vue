<template>
  <section class="transparency-section">
    <div class="transparency-inner">

      <!-- Heading -->
      <div class="transparency-heading">
        <div>
          <p class="eyebrow">
            DESIGNED FOR EXPLORATION
          </p>

          <h2>
            Understand the result.
            <span>
              Not just the score.
            </span>
          </h2>
        </div>

        <p class="heading-description">
          Melbourne Liveability is designed to help you compare
          areas and explore possibilities — not to tell you where
          you should live.
        </p>
      </div>

      <!-- Principles -->
      <div class="principles-grid">

        <article class="principle">
          <span class="principle-number">
            01
          </span>

          <div>
            <h3>
              Open data
            </h3>

            <p>
              Liveability conditions are based on data used to
              compare Greater Melbourne areas consistently.
            </p>
          </div>
        </article>

        <article class="principle">
          <span class="principle-number">
            02
          </span>

          <div>
            <h3>
              Transparent scoring
            </h3>

            <p>
              Population, Housing and Climate remain visible so
              you can understand what contributes to the overall
              Liveability Score.
            </p>
          </div>
        </article>

        <article class="principle">
          <span class="principle-number">
            03
          </span>

          <div>
            <h3>
              Your priorities
            </h3>

            <p>
              The overall score responds to how important each
              liveability factor is to you.
            </p>
          </div>
        </article>

        <article class="principle">
          <span class="principle-number">
            04
          </span>

          <div>
            <h3>
              Missing data stays visible
            </h3>

            <p>
              Areas with incomplete data are clearly shown as
              No data rather than being assigned a misleading
              score of zero.
            </p>
          </div>
        </article>
      </div>

      <!-- Final note -->
      <div class="transparency-message">
        <span class="message-icon" aria-hidden="true">
          i
        </span>

        <p>
          Liveability is personal. Use these results as a way to
          <strong>
            explore and compare areas alongside the underlying
            conditions and your own circumstances.
          </strong>
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.transparency-section {
  padding: 72px 0 76px;

  border-top:
    1px solid var(--color-border);

  background:
    var(--color-surface-dark);
}

.transparency-inner {
  width: min(calc(100% - 112px),
      var(--container-width));

  margin: 0 auto;
}

/* -------------------------------- */
/* HEADING                          */
/* -------------------------------- */

.transparency-heading {
  display: grid;

  grid-template-columns:
    minmax(0, 1fr) minmax(300px, 0.6fr);

  align-items: end;

  gap: clamp(45px,
      7vw,
      100px);

  margin-bottom: 38px;
}

.eyebrow {
  margin: 0 0 12px;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.14em;

  text-transform: uppercase;
}

.transparency-heading h2 {
  margin: 0;

  font-family:
    var(--font-display);

  font-size: clamp(38px,
      3.6vw,
      52px);

  line-height: 1.05;

  letter-spacing: -0.03em;
}

.transparency-heading h2 span {
  display: block;

  color:
    var(--color-primary);
}

.heading-description {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 14px;

  line-height: 1.7;
}

/* -------------------------------- */
/* PRINCIPLES                       */
/* -------------------------------- */

.principles-grid {
  display: grid;

  grid-template-columns:
    repeat(2, minmax(0, 1fr));

  border-top:
    1px solid var(--color-border);

  border-left:
    1px solid var(--color-border);
}

.principle {
  min-height: 150px;

  padding: 26px;

  display: grid;

  grid-template-columns:
    34px 1fr;

  gap: 17px;

  border-right:
    1px solid var(--color-border);

  border-bottom:
    1px solid var(--color-border);

  transition:
    background 0.2s ease;
}

.principle:hover {
  background:
    color-mix(in srgb,
      var(--color-primary) 4%,
      transparent);
}

.principle-number {
  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;

  letter-spacing: 0.1em;
}

.principle h3 {
  margin: 0 0 9px;

  color:
    var(--color-text);

  font-family:
    var(--font-display);

  font-size: 21px;

  line-height: 1.2;
}

.principle p {
  max-width: 520px;

  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 12px;

  line-height: 1.7;
}

/* -------------------------------- */
/* FINAL MESSAGE                    */
/* -------------------------------- */

.transparency-message {
  max-width: 900px;

  margin: 26px auto 0;

  padding: 15px 18px;

  display: flex;

  align-items: flex-start;

  gap: 12px;

  border:
    1px solid var(--color-border);

  border-radius:
    var(--radius-sm);

  background:
    var(--color-surface);
}

.message-icon {
  width: 20px;
  height: 20px;

  flex-shrink: 0;

  display: flex;

  align-items: center;
  justify-content: center;

  border:
    1px solid var(--color-primary);

  border-radius: 50%;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 700;
}

.transparency-message p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 11px;

  line-height: 1.65;
}

.transparency-message strong {
  color:
    var(--color-text);
}

/* -------------------------------- */
/* RESPONSIVE                       */
/* -------------------------------- */

@media (max-width: 850px) {
  .transparency-heading {
    grid-template-columns: 1fr;

    gap: 22px;
  }

  .heading-description {
    max-width: 650px;
  }

  .principles-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 700px) {
  .transparency-section {
    padding: 60px 0 68px;
  }

  .transparency-inner {
    width: min(calc(100% - 40px),
        var(--container-width));
  }

  .transparency-heading h2 {
    font-size: 38px;
  }

  .heading-description {
    font-size: 13px;
  }

  .principle {
    min-height: auto;

    padding: 22px;
  }

  .principle p {
    font-size: 12px;
  }

  .transparency-message {
    margin-top: 22px;
  }
}
</style>
