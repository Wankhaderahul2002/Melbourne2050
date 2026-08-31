<script setup>
defineProps({
  cards: {
    type: Array,
    required: true,
  },
})
</script>

<template>
  <section class="discover-section">
    <div class="discover-inner">
      <div class="discover-heading">
        <p class="eyebrow">WHAT YOU CAN DISCOVER</p>

        <h2>
          A clearer way to compare where to live.
        </h2>

        <p class="discover-description">
          This is the first stage of the platform. Future releases will add more
          influences on liveability and continue improving the data, comparisons
          and guidance available to users.
        </p>
      </div>

      <div class="discover-cards">
        <article
          v-for="card in cards"
          :key="card.order"
          class="discover-card"
        >
          <span class="card-number">
            {{ String(card.order).padStart(2, '0') }}
          </span>

          <h3>{{ card.title }}</h3>

          <p>{{ card.description }}</p>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.discover-section {
  border-top: 1px solid var(--color-border);
  padding: 85px 0 100px;
}

.discover-inner {
  width: min(calc(100% - 112px), var(--container-width));
  margin: 0 auto;
}

.discover-heading {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(300px, 0.8fr);
  gap: clamp(40px, 7vw, 110px);
  align-items: end;

  margin-bottom: 52px;
}

.eyebrow {
  grid-column: 1 / -1;

  margin: 0 0 -12px;

  color: var(--color-primary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.13em;
  text-transform: uppercase;
}

.discover-heading h2 {
  margin: 0;
  max-width: 720px;

  font-family: var(--font-display);
  font-size: clamp(44px, 4vw, 62px);
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.025em;
}

.discover-description {
  margin: 0;

  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.7;
}

.discover-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 18px;
}

.discover-card {
  min-height: 230px;
  padding: 28px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  background: var(--color-surface);
}

.card-number {
  display: block;
  margin-bottom: 42px;

  color: var(--color-primary);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.08em;
}

.discover-card h3 {
  margin: 0 0 14px;

  font-family: var(--font-display);
  font-size: 23px;
  font-weight: 700;
  line-height: 1.2;
}

.discover-card p {
  margin: 0;

  color: var(--color-text-secondary);
  font-size: 14px;
  line-height: 1.65;
}

@media (max-width: 1050px) {
  .discover-heading {
    grid-template-columns: 1fr;
    gap: 24px;
  }

  .eyebrow {
    margin-bottom: 0;
  }

  .discover-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 700px) {
  .discover-section {
    padding: 65px 0 75px;
  }

  .discover-inner {
    width: min(calc(100% - 40px), var(--container-width));
  }

  .discover-cards {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .discover-card {
    min-height: auto;
  }
}
</style>
