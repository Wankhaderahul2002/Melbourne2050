<script setup>
import { computed } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const defaultFactors = [
  {
    key: 'population',
    label: 'Population',
    short_description: 'People & growth',
  },
  {
    key: 'housing',
    label: 'Housing',
    short_description: 'Housing conditions',
  },
  {
    key: 'climate',
    label: 'Climate',
    short_description: 'Climate & environment',
  },
  {
    key: 'healthcare',
    label: 'Healthcare',
    short_description: 'Services & access',
  },
  {
    key: 'schools',
    label: 'Schools',
    short_description: 'Education access',
  },
  {
    key: 'green_space',
    label: 'Green Space',
    short_description: 'Parks & open space',
  },
]

const factors = computed(() => {
  return props.home?.factors?.length
    ? props.home.factors
    : defaultFactors
})

const hero = computed(() => ({
  eyebrow:
    props.home?.hero?.eyebrow ||
    'MELBOURNE LIVEABILITY',

  title:
    props.home?.hero?.title ||
    'Explore Melbourne through',

  highlightedTitle:
    props.home?.hero?.highlighted_title ||
    'what matters to you.',

  description:
    props.home?.hero?.description ||
    'Compare liveability across Greater Melbourne using six connected factors. Explore current conditions from 2026 and projected possibilities through 2052—then shape the view around your own priorities.',

  primaryCta:
    props.home?.hero?.primary_cta || {
      label: 'Explore Melbourne Today',
      route: '/today',
    },

  secondaryCta:
    props.home?.hero?.secondary_cta || {
      label: 'Explore Future Melbourne',
      route: '/projection',
    },
}))
</script>

<template>
  <section class="hero-section">
    <div class="page-container">
      <div class="hero-content">
        <p class="hero-eyebrow"> {{ hero.eyebrow }} </p>

        <h1>
          {{ hero.title }}
          <span>{{ hero.highlightedTitle }}</span>
        </h1>

        <p class="hero-description"> {{ hero.description }} </p>

        <div class="hero-actions">
          <RouterLink :to="hero.primaryCta.route" class="hero-button primary">
            {{ hero.primaryCta.label }}

            <span aria-hidden="true">
              →
            </span>
          </RouterLink>

          <RouterLink :to="hero.secondaryCta.route" class="hero-button secondary">
            {{ hero.secondaryCta.label }}
          </RouterLink>
        </div>

        <div class="hero-factors">
          <div v-for="factor in factors" :key="factor.key" class="factor">
            <div class="factor-icon" :class="`factor-icon--${factor.key}`" aria-hidden="true">
              <svg v-if="factor.key === 'population'" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="8" />
                <circle cx="12" cy="12" r="5" />
              </svg>

              <svg v-else-if="factor.key === 'housing'" viewBox="0 0 24 24">
                <path d="M5 11.5 12 5l7 6.5V19H5z" />
                <path d="M9.5 19v-5h5v5" />
              </svg>

              <svg v-else-if="factor.key === 'climate'" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="3.2" />
                <path d="M12 3v3M12 18v3M3 12h3M18 12h3" />
                <path d="m5.6 5.6 2.1 2.1M16.3 16.3l2.1 2.1" />
                <path d="m18.4 5.6-2.1 2.1M7.7 16.3l-2.1 2.1" />
              </svg>

              <svg v-else-if="factor.key === 'healthcare'" viewBox="0 0 24 24">
                <path d="M9 4h6v5h5v6h-5v5H9v-5H4V9h5z" />
              </svg>

              <svg v-else-if="factor.key === 'schools'" viewBox="0 0 24 24">
                <rect x="5" y="4" width="14" height="16" rx="1" />
                <path d="M8 8h8M8 11h8M8 14h8M8 17h8" />
              </svg>

              <svg v-else-if="factor.key === 'green_space'" viewBox="0 0 24 24">
                <path d="M12 20v-8" />
                <path d="M12 13c-4 0-6-2-6-5 3 0 6 1 6 5Z" />
                <path d="M12 10c0-4 2-6 5-6 0 3-1 6-5 6Z" />
                <path d="M12 15c4 0 6-2 6-5-3 0-6 1-6 5Z" />
              </svg>
            </div>

            <div class="factor-copy">
              <strong>
                {{ factor.label }}
              </strong>

              <span>
                {{ factor.short_description }}
              </span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.hero-section {
  padding: 68px 0 38px;
  background: var(--color-bg);
}

.hero-content {
  width: 100%;
}

/* Eyebrow */

.hero-eyebrow {
  margin: 0 0 24px;

  color: var(--color-primary);

  font-size: 11px;
  font-weight: 750;

  letter-spacing: 0.16em;
  text-transform: uppercase;
}

/* Title */

.hero-content h1 {
  max-width: 940px;

  margin: 0;

  color: var(--color-text);

  font-family: var(--font-body);

  font-size: clamp(52px,
      5.1vw,
      76px);

  font-weight: 750;

  line-height: 1.02;
  letter-spacing: -0.045em;
}

.hero-content h1 span {
  display: block;

  color: var(--color-primary);
}

/* Description */

.hero-description {
  max-width: 760px;

  margin: 28px 0 0;

  color: var(--color-text-secondary);

  font-size: 17px;
  line-height: 1.7;
}

/* Actions */

.hero-actions {
  display: flex;
  flex-wrap: wrap;

  gap: 12px;

  margin-top: 28px;
}

.hero-button {
  min-height: 50px;

  padding: 0 20px;

  display: inline-flex;
  align-items: center;
  justify-content: center;

  gap: 28px;

  border-radius: var(--radius-sm);

  font-size: 13px;
  font-weight: 700;

  transition:
    transform var(--transition-fast),
    background var(--transition-fast),
    border-color var(--transition-fast);
}

.hero-button:hover {
  transform: translateY(-1px);
}

.hero-button.primary {
  min-width: 280px;

  border: 1px solid var(--color-primary);

  background: var(--color-primary);

  color: #ffffff;
}

.hero-button.primary:hover {
  background: var(--color-primary-hover);
}

.hero-button.primary span {
  margin-left: auto;
  font-size: 18px;
}

.hero-button.secondary {
  min-width: 245px;

  border: 1px solid var(--color-border-strong);

  background: var(--color-surface);

  color: var(--color-primary);
}

.hero-button.secondary:hover {
  border-color: var(--color-primary);

  background: var(--color-primary-subtle);
}

/* Factors */

.hero-factors {
  width: 100%;

  margin-top: 52px;
  padding-top: 28px;

  display: grid;

  grid-template-columns:
    repeat(6, minmax(0, 1fr));

  border-top: 1px solid var(--color-border);
}

.factor {
  min-width: 0;
  padding: 0 24px;
  display: flex;
  align-items: flex-start;

  gap: 11px;

  border-right: 1px solid var(--color-border);
}

.factor:first-child {
  padding-left: 0;
}

.factor:last-child {
  padding-right: 0;

  border-right: 0;
}

.factor-icon {
  width: 18px;
  height: 18px;

  margin-top: 1px;

  flex-shrink: 0;

  color: var(--color-primary);
}

.factor-icon svg {
  width: 100%;
  height: 100%;

  fill: none;
  stroke: currentColor;

  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.factor-icon--healthcare svg path {
  fill: currentColor;
  stroke: none;
}

.factor-copy {
  min-width: 0;

  display: flex;
  flex-direction: column;

  gap: 6px;
}

.factor-copy strong {
  color: var(--color-text);

  font-size: 12px;
  font-weight: 700;

  line-height: 1.3;
}

.factor-copy span {
  color: var(--color-text-secondary);

  font-size: 11px;

  line-height: 1.45;
}

/* Responsive */

@media (max-width: 1100px) {
  .hero-factors {
    grid-template-columns:
      repeat(3, 1fr);

    row-gap: 26px;
  }

  .factor:nth-child(3) {
    border-right: 0;
  }

  .factor:nth-child(4) {
    padding-left: 0;
  }
}

@media (max-width: 700px) {
  .hero-section {
    padding: 52px 0 40px;
  }

  .hero-eyebrow {
    margin-bottom: 18px;
  }

  .hero-content h1 {
    font-size: clamp(44px,
        12vw,
        62px);
  }

  .hero-description {
    margin-top: 22px;

    font-size: 15px;
  }

  .hero-actions {
    flex-direction: column;
  }

  .hero-button,
  .hero-button.primary,
  .hero-button.secondary {
    width: 100%;

    min-width: 0;
  }

  .hero-factors {
    margin-top: 40px;

    grid-template-columns:
      repeat(2, 1fr);

    gap: 0;
  }

  .factor {
    padding: 18px 16px;

    border-bottom:
      1px solid var(--color-border);
  }

  .factor:nth-child(odd) {
    padding-left: 0;
  }

  .factor:nth-child(even) {
    border-right: 0;
  }

  .factor:nth-child(3) {
    border-right:
      1px solid var(--color-border);
  }

  .factor:nth-child(4) {
    padding-left: 16px;
  }

  .factor:nth-last-child(-n + 2) {
    border-bottom: 0;
  }
}

@media (max-width: 480px) {
  .hero-content h1 {
    font-size: 42px;
  }

  .hero-factors {
    grid-template-columns: 1fr;
  }

  .factor,
  .factor:nth-child(3),
  .factor:nth-child(4) {
    padding: 16px 0;

    border-right: 0;

    border-bottom:
      1px solid var(--color-border);
  }

  .factor:last-child {
    border-bottom: 0;
  }
}
</style>
