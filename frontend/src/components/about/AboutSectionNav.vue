<script setup>
import { nextTick, onBeforeUnmount, onMounted, ref, } from 'vue'

const props = defineProps({
  items: {
    type: Array,
    required: true,
  },
})

const activeTarget = ref(
  props.items?.[0]?.target ?? null,
)

let ticking = false

function getActivationLine() {
  const navbar = document.querySelector('.navbar')
  const sectionNav = document.querySelector('.section-nav')
  const navbarHeight = navbar?.getBoundingClientRect().height ?? 68
  const navHeight = sectionNav?.getBoundingClientRect().height ?? 72

  return navbarHeight + navHeight + 24
}


function updateActiveSection() {
  const activationLine = getActivationLine()

  const sections =
    props.items
      .map((item) => ({
        ...item,
        element:
          document.getElementById(item.target),
      }))
      .filter(
        (item) => item.element,
      )

  if (!sections.length) {
    return
  }

  let current = sections[0].target

  for (const section of sections) {
    const rect = section.element.getBoundingClientRect()

    if (rect.top <= activationLine) {
      current = section.target
    } else {
      break
    }
  }

  activeTarget.value = current
}


function handleScroll() {
  if (ticking) {
    return
  }

  ticking = true

  window.requestAnimationFrame(() => {
    updateActiveSection()
    ticking = false
  })
}


function scrollToSection(target) {
  const element = document.getElementById(target)

  if (!element) {
    return
  }

  activeTarget.value = target

  const navbar = document.querySelector('.navbar')
  const sectionNav = document.querySelector('.section-nav')
  const navbarHeight = navbar?.getBoundingClientRect().height ?? 68
  const navHeight = sectionNav?.getBoundingClientRect().height ?? 72
  const offset = navbarHeight + navHeight + 18
  const top = element.getBoundingClientRect().top + window.scrollY - offset

  window.scrollTo({
    top,
    behavior: 'smooth',
  })
}


onMounted(async () => {
  await nextTick()
  updateActiveSection()
  window.addEventListener(
    'scroll',
    handleScroll,
    {
      passive: true,
    },
  )

  window.addEventListener(
    'resize',
    handleScroll,
  )
})


onBeforeUnmount(() => {
  window.removeEventListener(
    'scroll',
    handleScroll,
  )

  window.removeEventListener(
    'resize',
    handleScroll,
  )
})
</script>


<template>
  <nav class="section-nav" aria-label="About page sections">
    <div class="section-nav-inner">

      <div class="nav-heading">
        <span class="nav-heading-marker" aria-hidden="true" />
        <span>
          Get to know us
        </span>
      </div>

      <div class="nav-items">
        <button v-for="item in items" :key="item.target" type="button" class="nav-item"
          :class="{ active: activeTarget === item.target }"
          :aria-current="activeTarget === item.target ? 'location' : undefined" @click="scrollToSection(item.target)">
          <span class="item-number">
            {{ item.number }}
          </span>

          <span class="item-label">
            {{ item.label }}
          </span>

          <span class="item-indicator" aria-hidden="true">
            <span v-if="activeTarget === item.target" class="active-dot" />
            <span v-else class="item-arrow">
              ↓
            </span>
          </span>
        </button>
      </div>
    </div>
  </nav>
</template>


<style scoped>
.section-nav {
  position: sticky;
  top: 68px;
  z-index: 90;
  width: 100%;
  border-top: 1px solid var(--color-border);
  border-bottom: 1px solid var(--color-border);
  background: rgba(248, 251, 249, 0.97);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  box-shadow: 0 4px 14px rgba(27, 67, 61, 0.035);
}

.section-nav-inner {
  width: min(1220px, calc(100% - 48px));
  min-height: 72px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 32px;
}

.nav-heading {
  min-height: 40px;
  display: inline-flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
  padding-right: 30px;
  border-right: 1px solid var(--color-border);
  color: var(--color-text);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.15em;
  text-transform: uppercase;
  white-space: nowrap;
}

.nav-heading-marker {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-primary);
}

.nav-items {
  min-width: 0;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 5px;
}

.nav-item {
  position: relative;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 0 12px;
  border: 1px solid transparent;
  border-radius: 8px;
  background: transparent;
  color: var(--color-text-secondary);
  font-family: inherit;
  cursor: pointer;
  transition: color var(--transition-fast), background var(--transition-fast), border-color var(--transition-fast);
}

.nav-item:hover {
  color: var(--color-primary);
  background: var(--color-primary-subtle);
}

.nav-item:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 2px;
}

.nav-item.active {
  border-color: color-mix(in srgb, var(--color-primary) 18%, transparent);
  background: var(--color-primary-soft);
  color: var(--color-primary);
}

.nav-item.active::after {
  content: '';
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: -15px;
  height: 2px;
  border-radius: 999px;
  background: var(--color-primary);
}

.item-number {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
}

.item-label {
  font-size: 10px;
  font-weight: 650;
  white-space: nowrap;
}

.item-indicator {
  width: 15px;
  height: 15px;
  display: grid;
  place-items: center;
  margin-left: 2px;
}

.item-arrow {
  color: var(--color-primary);
  font-size: 12px;
  transition: transform var(--transition-fast);
}

.nav-item:hover .item-arrow {
  transform: translateY(2px);
}

.active-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--color-primary);
}

@media (max-width: 1050px) {
  .section-nav-inner {
    width: calc(100% - 32px);
  }

  .nav-heading {
    padding-right: 18px;
  }

  .nav-items {
    overflow-x: auto;
    justify-content: flex-start;
    scrollbar-width: none;
  }

  .nav-items::-webkit-scrollbar {
    display: none;
  }

  .nav-item {
    flex-shrink: 0;
  }
}

@media (max-width: 600px) {
  .section-nav {
    top: 112px;
  }

  .section-nav-inner {
    width: 100%;
    min-height: auto;
    align-items: stretch;
    flex-direction: column;
    gap: 0;
  }

  .nav-heading {
    width: calc(100% - 32px);
    min-height: 38px;
    margin: 0 auto;
    padding: 0;
    border-right: 0;
    border-bottom: 1px solid var(--color-border);
  }

  .nav-items {
    width: 100%;
    overflow-x: auto;
    gap: 4px;
    padding: 7px 16px;
  }

  .nav-item {
    min-height: 40px;
    flex-shrink: 0;
  }

  .nav-item.active::after {
    bottom: -8px;
  }
}
</style>
