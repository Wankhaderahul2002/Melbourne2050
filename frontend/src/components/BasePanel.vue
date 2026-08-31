<template>
  <section class="base-panel">
    <slot />
  </section>
</template>

<style scoped>
.base-panel {
  width: 100%;
  padding: 22px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);

  background: var(--color-surface);
}
</style>
