<script setup>
defineProps({
  data: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section id="purpose" class="purpose-section" aria-labelledby="purpose-heading">
    <div class="purpose-container">

      <div class="purpose-intro">
        <span v-if="data.eyebrow" class="eyebrow">
          <span class="eyebrow-dot" aria-hidden="true" />
          {{ data.eyebrow }}
        </span>

        <h2 id="purpose-heading">
          {{ data.heading }}
        </h2>

        <p v-if="data.description" class="purpose-description">
          {{ data.description }}
        </p>
      </div>

      <div v-if="data.cards?.length" class="purpose-grid">
        <article v-for="(card, index) in data.cards" :key="card.key ?? index" class="purpose-card">
          <div class="card-top">
            <span class="card-number">
              {{ String(index + 1).padStart(2, '0') }}
            </span>

            <span class="card-eyebrow">
              {{ card.eyebrow }}
            </span>
          </div>

          <div class="card-content">
            <h3>
              {{ card.title }}
            </h3>

            <p>
              {{ card.description }}
            </p>
          </div>
        </article>
      </div>

      <div v-if="data.closing_text" class="closing-message">
        <span class="closing-line" aria-hidden="true" />
        <p>
          {{ data.closing_text }}
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.purpose-section {
  scroll-margin-top: 92px;
  padding: 96px 24px;
  background: #ffffff;
}

.purpose-container {
  width: min(1220px, 100%);
  margin: 0 auto;
}

.purpose-intro {
  max-width: 760px;
  margin-bottom: 52px;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 18px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-primary);
}

h2 {
  max-width: 720px;
  margin: 0 0 20px;
  color: var(--color-text);
  font-size: clamp(34px, 4vw, 52px);
  font-weight: 760;
  line-height: 1.08;
  letter-spacing: -0.04em;
}

.purpose-description {
  max-width: 700px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  line-height: 1.8;
}

.purpose-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
}

.purpose-card {
  min-width: 0;
  padding: 30px 32px 34px;
  border-right: 1px solid var(--color-border);
  background: #ffffff;
}

.purpose-card:first-child {
  padding-left: 0;
}

.purpose-card:last-child {
  padding-right: 0;
  border-right: 0;
}

.card-top {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 44px;
}

.card-number {
  color: var(--color-primary);
  font-size: 9px;
  font-weight: 800;
}

.card-eyebrow {
  color: var(--color-text-secondary);
  font-size: 9px;
  font-weight: 750;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.card-content h3 {
  max-width: 280px;
  margin: 0 0 14px;
  color: var(--color-text);
  font-size: 20px;
  font-weight: 700;
  line-height: 1.25;
  letter-spacing: -0.02em;
}

.card-content p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.75;
}

.closing-message {
  max-width: 780px;
  margin: 50px auto 0;
  display: flex;
  align-items: flex-start;
  gap: 18px;
}

.closing-line {
  width: 34px;
  height: 2px;
  flex-shrink: 0;
  margin-top: 12px;
  background: var(--color-primary);
}

.closing-message p {
  margin: 0;
  color: var(--color-text);
  font-size: 18px;
  font-weight: 550;
  line-height: 1.55;
}

@media (max-width: 900px) {
  .purpose-section {
    padding: 76px 24px;
  }

  .purpose-grid {
    grid-template-columns: 1fr;
  }

  .purpose-card,
  .purpose-card:first-child,
  .purpose-card:last-child {
    padding: 26px 0;
  }

  .purpose-card {
    border-right: 0;
    border-bottom: 1px solid var(--color-border);
  }

  .purpose-card:last-child {
    border-bottom: 0;
  }

  .card-top {
    margin-bottom: 18px;
  }

  .card-content h3 {
    max-width: 520px;
  }
}

@media (max-width: 600px) {
  .purpose-section {
    scroll-margin-top: 125px;
    padding: 60px 16px;
  }

  .purpose-intro {
    margin-bottom: 36px;
  }

  h2 {
    font-size: 36px;
  }

  .purpose-description {
    font-size: 14px;
  }

  .closing-message {
    margin-top: 38px;
  }

  .closing-message p {
    font-size: 16px;
  }
}
</style>
