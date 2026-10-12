<script setup>
defineProps({
  projectName: {
    type: String,
    required: true,
  },
})
</script>

<template>
  <header class="navbar">
    <div class="navbar-inner">
      <RouterLink to="/" class="brand">
        <img src="/ProjectLogo.png" alt="" class="brand-logo" />
        <span>{{ projectName }}</span>
      </RouterLink>
      <nav class="nav-links" aria-label="Main navigation">
        <RouterLink to="/"> Home </RouterLink>
        <RouterLink to="/today"> Today </RouterLink>
        <RouterLink to="/projection"> Future Projections </RouterLink>
        <RouterLink to="/about"> About </RouterLink>
      </nav>
    </div>
  </header>
</template>

<style scoped>
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;

  width: 100%;

  background: rgba(255, 255, 255, 0.96);
  border-bottom: 1px solid var(--color-border);

  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
}

.navbar-inner {
  width: min(calc(100% - 64px),
      var(--container-width));

  min-height: 68px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
}

.brand {
  display: inline-flex;
  flex-direction: row;
  align-items: center;
  gap: 12px;
  text-decoration: none;
  color: inherit;
  font-size: 20px;
  font-weight: 700;
  white-space: nowrap;
}

.brand-logo {
  display: block;
  width: 48px;
  height: 48px;
  object-fit: contain;
  flex-shrink: 0;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 4px;
}

.nav-links a {
  min-height: 42px;
  padding: 0 17px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  border: 1px solid transparent;
  border-radius: var(--radius-sm);
  color: var(--color-text-secondary);
  font-size: 13px;
  font-weight: 600;
  text-decoration: none;
  white-space: nowrap;
  transition:
    color var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast);
}

.nav-links a:hover {
  color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.nav-links a.router-link-exact-active {
  color: var(--color-primary);
  background: var(--color-primary-soft);
  border-color:
    color-mix(in srgb,
      var(--color-primary) 20%,
      var(--color-border));
}

@media (max-width: 700px) {
  .navbar-inner {
    width: min(calc(100% - 40px),
        var(--container-width));
    min-height: 64px;
    gap: 18px;
  }

  .brand {
    font-size: 15px;
  }

  .nav-links {
    gap: 2px;
  }

  .nav-links a {
    padding: 0 11px;
    font-size: 12px;
  }
}

@media (max-width: 520px) {
  .navbar-inner {
    padding: 13px 0;
    align-items: flex-start;
    flex-direction: column;
    gap: 10px;
  }

  .nav-links {
    width: 100%;
  }

  .nav-links a {
    flex: 1;
    padding: 0 7px;
    text-align: center;
  }
}
</style>
