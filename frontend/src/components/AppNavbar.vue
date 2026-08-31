<script setup>
defineProps({
  projectName: {
    type: String,
    required: true,
  },
  dataLabel: {
    type: String,
    default: 'OPEN DATA',
  },
})
</script>

<template>
  <header class="navbar">
    <div class="brand">
      <span class="brand-name">
        {{ projectName }}
      </span>

      <span class="data-label">
        {{ dataLabel }}
      </span>
    </div>

    <nav class="nav-links" aria-label="Main navigation">
      <RouterLink to="/">Home</RouterLink>
      <RouterLink to="/today">Today</RouterLink>
      <RouterLink to="/projection">Future Projections</RouterLink>
    </nav>
  </header>
</template>

<style scoped>
.navbar {
  width: 100%;
  padding: 14px 32px;
  background: var(--color-navbar);
  border-bottom: 1px solid var(--color-border);

  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 24px;
}

.brand {
  display: flex;
  align-items: center;
  gap: 14px;
}

.brand-name {
  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 700;
}

.data-label {
  border: 1px solid var(--color-border);
  border-radius: 999px;
  padding: 5px 10px;

  color: var(--color-text-secondary);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.nav-links {
  display: flex;
  gap: 0;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  overflow: hidden;
}

.nav-links a {
  min-width: 92px;
  padding: 13px 22px;
  border-right: 1px solid var(--color-border);

  color: var(--color-text-secondary);
  text-align: center;
  font-size: 14px;
}

.nav-links a:last-child {
  border-right: 0;
}

.nav-links a:hover,
.nav-links a:focus-visible {
  color: var(--color-text);
  background: var(--color-surface);
}

.nav-links a.router-link-exact-active {
  background: var(--color-primary);
  color: var(--color-bg);
}

@media (max-width: 700px) {
  .navbar {
    padding: 14px 20px;
    align-items: flex-start;
  }

  .brand {
    flex-direction: column;
    align-items: flex-start;
    gap: 6px;
  }

  .nav-links a {
    min-width: auto;
    padding: 11px 13px;
    font-size: 13px;
  }
}

@media (max-width: 480px) {
  .navbar {
    flex-direction: column;
    align-items: stretch;
  }

  .nav-links {
    width: 100%;
  }

  .nav-links a {
    flex: 1;
  }
}
</style>
