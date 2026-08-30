<template>
  <section class="start-section">
    <RouterLink to="/today" class="start-button">
      Let’s Start →
    </RouterLink>

    <p>
      Start with today’s map. You can switch to future projections at any time.
    </p>
  </section>
</template>

<style scoped>
.start-section {
  width: min(calc(100% - 112px), var(--container-width));
  margin: 0 auto;
  padding: 22px 0 85px;
}

.start-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;

  min-width: 170px;
  padding: 16px 25px;

  border-radius: var(--radius-sm);
  background: var(--color-primary);
  color: var(--color-bg);

  font-size: 14px;
  font-weight: 700;

  transition:
    transform 0.2s ease,
    background 0.2s ease;
}

.start-button:hover {
  transform: translateY(-2px);
  background: var(--color-primary-hover);
}

.start-button:focus-visible {
  outline: 2px solid var(--color-text);
  outline-offset: 3px;
}

.start-section p {
  margin: 17px 0 0;

  color: var(--color-muted);
  font-size: 13px;
  line-height: 1.5;
}

@media (max-width: 700px) {
  .start-section {
    width: min(calc(100% - 40px), var(--container-width));
  }
}

@media (max-width: 480px) {
  .start-button {
    width: 100%;
  }
}
</style>
