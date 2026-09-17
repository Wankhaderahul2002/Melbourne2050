<script setup>
import { computed, } from 'vue'

const props = defineProps({
  year: {
    type: Number,
    required: true,
  },

  info: {
    type: Object,
    default: null,
  },

  error: {
    type: String,
    default: '',
  },
})

const emit = defineEmits(['close'])

//  GUIDE DATA

const title = computed(
  () => props.info?.title ?? 'Map Guide',
)

const subtitle = computed(
  () => props.info?.subtitle ?? 'Understand how to use Melbourne Liveability.',
)

const sections = computed(() => {
  const incomingSections =
    Array.isArray(props.info?.sections) ? props.info.sections : []

  return [
    ...incomingSections,
  ].sort((a, b) => Number(a?.order ?? 0) - Number(b?.order ?? 0))
})

const factors = computed(() => {
  const incomingFactors = Array.isArray(props.info?.factors) ? props.info.factors : []
  return incomingFactors
})

const isProjection = computed(() =>
  Number(props.year) > 2026,
)

const factorIcons = {
  population: '◎',
  housing: '⌂',
  climate: '☼',
  healthcare: '✚',
  schools: '▤',
  green_space: '♧',
}

function getFactorIcon(key) {
  return (factorIcons[key] ?? '•')
}

//  SECTION CONTENT

function getSectionContent(section) {
  if (Array.isArray(section?.content,)) {
    return section.content
  }

  if (typeof section?.content === 'string') {
    return [section.content,]
  }

  return []
}
</script>

<template>
  <div class="guide-layer">

    <button type="button" class="guide-backdrop" aria-label="Close map guide" @click=" emit('close')" />
    <aside class="liveability-guide" aria-label="Liveability map guide" @click.stop>
      <!-- HEADER -->

      <header class="guide-header">
        <div>
          <span class="guide-eyebrow">
            MAP GUIDE
          </span>

          <h2>
            {{ title }}
          </h2>

          <p v-if="subtitle" class="guide-subtitle">
            {{ subtitle }}
          </p>
        </div>

        <button type="button" class="guide-close" aria-label="Close map guide" title="Close" @click=" emit('close')">
          ×
        </button>
      </header>


      <div class="guide-content">
        <!-- API ERROR -->

        <div v-if="error" class="guide-error">
          <strong>
            Map guide unavailable
          </strong>

          <p>
            {{ error }}
          </p>
        </div>

        <!-- NO CONTENT -->

        <div v-else-if="!info" class="guide-loading">
          Loading map guide...
        </div>

        <template v-else>

          <section v-for="section in sections" :key="section.key ?? section.title" class="guide-section">
            <h3>
              {{ section.title }}
            </h3>

            <ol v-if="section.key === 'getting_started'" class="instruction-list">
              <li v-for="(item, index) in getSectionContent(section)" :key="index">
                {{ item }}
              </li>
            </ol>

            <div v-else class="section-content">
              <p v-for="(item, index) in getSectionContent(section)" :key="index" class="section-text">
                {{ item }}
              </p>
            </div>
          </section>

          <section v-if="factors.length > 0" class="guide-section">
            <h3>
              What each factor means
            </h3>

            <div class="factor-list">
              <div v-for="factor in factors" :key="factor.key" class="factor-item">
                <span class="factor-icon" aria-hidden="true">
                  {{ getFactorIcon(factor.key) }}
                </span>

                <div>
                  <strong>
                    {{ factor.label }}
                  </strong>

                  <p>
                    {{ factor.description }}
                  </p>

                  <p v-if="factor.higher_score_meaning" class="factor-meaning">
                    {{ factor.higher_score_meaning }}
                  </p>
                </div>
              </div>
            </div>
          </section>

          <section class="guide-section">
            <h3>
              {{ isProjection ? 'Projection being viewed' : 'Current conditions' }}
            </h3>

            <div class="year-context" :class="{ 'year-context--projection': isProjection }">
              <span class="year-context-value">
                {{ year }}
              </span>

              <div>
                <strong>
                  {{ isProjection ? 'Projection' : 'Current' }}
                </strong>

                <p>
                  {{ isProjection ? 'You are viewing projected liveability conditions for this year.' :
                    'You are viewingcurrent liveability conditions for Melbourne.' }}
                </p>
              </div>
            </div>
          </section>

          <div class="transparency-note">
            <strong>
              Your results are personalised
            </strong>

            <p>
              Changing selected factors or priorities can change area scores, rankings and your Top 5 Recommended Areas.
            </p>
          </div>
        </template>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.guide-layer {
  position: absolute;
  inset: 0;

  width: 100%;
  height: 100%;

  pointer-events: auto;
}

.guide-backdrop {
  position: absolute;
  inset: 0;

  z-index: 1;

  width: 100%;
  height: 100%;

  padding: 0;

  border: 0;

  background:
    rgba(19, 47, 43, 0.04);

  cursor: default;
}

.liveability-guide {
  position: absolute;

  top: 0;
  right: 0;
  bottom: 0;

  z-index: 2;

  width: 450px;

  max-width:
    min(450px,
      100vw);

  display: flex;
  flex-direction: column;

  overflow: hidden;

  border-left:
    1px solid rgba(26, 100, 89, 0.15);

  background: #ffffff;

  box-shadow:
    -8px 0 30px rgba(28, 67, 61, 0.10);

  animation:
    guide-slide-in 180ms ease-out;
}

@keyframes guide-slide-in {
  from {
    transform: translateX(20px);
    opacity: 0;
  }

  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.guide-header {
  flex-shrink: 0;

  display: flex;
  align-items: flex-start;
  justify-content:
    space-between;

  gap: 20px;

  padding:
    30px 34px 24px;

  border-bottom:
    1px solid var(--color-border);

  background: #ffffff;
}

.guide-eyebrow {
  display: block;

  margin-bottom: 9px;

  color:
    var(--color-primary);

  font-size: 10px;
  font-weight: 800;

  letter-spacing:
    0.16em;
}

.guide-header h2 {
  max-width: 320px;

  margin: 0;

  color:
    var(--color-text);

  font-size: 24px;
  font-weight: 780;

  line-height: 1.12;
}

.guide-subtitle {
  max-width: 320px;

  margin:
    9px 0 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;
  line-height: 1.5;
}

.guide-close {
  width: 40px;
  height: 40px;

  flex-shrink: 0;

  display: grid;
  place-items: center;

  padding: 0;

  border:
    1px solid rgba(26, 100, 89, 0.15);

  border-radius: 50%;

  background: #ffffff;

  color:
    var(--color-text);

  font-size: 20px;

  cursor: pointer;
}

.guide-close:hover,
.guide-close:focus-visible {
  background: #edf7f4;

  color:
    var(--color-primary);

  outline: none;
}

/* CONTENT */

.guide-content {
  flex: 1;
  min-height: 0;

  overflow-y: auto;

  padding:
    0 34px 34px;

  scrollbar-width: thin;

  scrollbar-color:
    rgba(26, 100, 89, 0.28) transparent;
}

.guide-section {
  padding:
    22px 0;

  border-bottom:
    1px solid var(--color-border);
}

.guide-section h3 {
  margin:
    0 0 12px;

  color:
    var(--color-text);

  font-size: 15px;
  font-weight: 750;

  line-height: 1.3;
}

.section-content {
  display: flex;
  flex-direction: column;

  gap: 9px;
}

.section-text {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 11px;
  line-height: 1.55;
}

.section-text strong {
  color:
    var(--color-text);
}

/* API STATE */

.guide-loading {
  margin-top: 22px;

  padding: 14px;

  border-radius: 9px;

  background:
    #edf6f3;

  color:
    var(--color-text-secondary);

  font-size: 10px;
}

.guide-error {
  margin-top: 22px;

  padding: 14px;

  border:
    1px solid rgba(183, 121, 31, 0.2);

  border-radius: 9px;

  background:
    #fff8e7;
}

.guide-error strong {
  display: block;

  margin-bottom: 5px;

  color:
    #8b621f;

  font-size: 10px;
}

.guide-error p {
  margin: 0;

  color:
    #8b621f;

  font-size: 9px;
  line-height: 1.5;
}

/* INSTRUCTIONS */

.instruction-list {
  margin: 0;

  padding-left: 22px;

  color:
    var(--color-text-secondary);

  font-size: 11px;
  line-height: 1.55;
}

.instruction-list li+.instruction-list li {
  margin-top: 6px;
}

/* FACTORS */

.factor-list {
  display: flex;
  flex-direction: column;

  gap: 14px;
}

.factor-item {
  display: grid;

  grid-template-columns:
    36px minmax(0, 1fr);

  align-items: start;

  gap: 11px;
}

.factor-icon {
  width: 36px;
  height: 36px;

  display: grid;
  place-items: center;

  border-radius: 8px;

  background: #e4f3ee;

  color:
    var(--color-primary);

  font-size: 16px;
}

.factor-item strong {
  display: block;

  margin-bottom: 3px;

  color:
    var(--color-text);

  font-size: 11px;
}

.factor-item p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 10px;
  line-height: 1.45;
}

.factor-item .factor-meaning {
  margin-top: 5px;

  color:
    var(--color-primary);

  font-size: 9px;
}

/* ACTIVE YEAR */

.year-context {
  display: flex;
  align-items: center;

  gap: 12px;

  padding: 12px;

  border-radius: 9px;

  background: #edf6f3;
}

.year-context--projection {
  background: #f4f1ff;
}

.year-context-value {
  min-width: 52px;

  color:
    var(--color-primary);

  font-size: 20px;
  font-weight: 800;
}

.year-context--projection .year-context-value {
  color: #6b4bd1;
}

.year-context strong {
  display: block;

  margin-bottom: 2px;

  color:
    var(--color-text);

  font-size: 9px;
}

.year-context p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 8px;
  line-height: 1.45;
}

/* TRANSPARENCY */

.transparency-note {
  margin-top: 22px;

  padding: 14px;

  border-radius: 9px;

  background: #edf6f3;
}

.transparency-note strong {
  display: block;

  margin-bottom: 5px;

  color:
    var(--color-primary);

  font-size: 10px;
}

.transparency-note p {
  margin: 0;

  color:
    var(--color-text-secondary);

  font-size: 9px;
  line-height: 1.5;
}

/* MOBILE */

@media (max-width: 700px) {
  .liveability-guide {
    width: 100%;
    max-width: 100%;
  }

  .guide-header {
    padding:
      22px 22px 18px;
  }

  .guide-header h2 {
    font-size: 20px;
  }

  .guide-content {
    padding:
      0 22px 25px;
  }
}
</style>
