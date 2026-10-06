<script setup>
import { ref } from 'vue'


defineProps({
  data: {
    type: Object,
    required: true,
  },
})

const openSourceId = ref(null)
const methodologyOpen = ref(false)

function toggleSource(sourceId) {
  openSourceId.value = openSourceId.value === sourceId ? null : sourceId
}

function toggleMethodology() {
  methodologyOpen.value = !methodologyOpen.value
}

function formatFactor(factor) {
  return String(factor)
    .replaceAll('_', ' ')
    .replace(/\b\w/g, (character) => character.toUpperCase())
}
</script>


<template>
  <section id="data" class="data-section" aria-labelledby="data-heading">
    <div class="data-container">

      <div class="data-intro">
        <span v-if="data.eyebrow" class="eyebrow">
          <span class="eyebrow-dot" aria-hidden="true" />
          {{ data.eyebrow }}
        </span>

        <h2 id="data-heading">
          {{ data.heading }}
        </h2>

        <p v-if="data.description" class="data-description">
          {{ data.description }}
        </p>
      </div>

      <div v-if="data.transparency" class="register-intro">
        <div>
          <span class="register-label">
            Source register
          </span>

          <h3>
            {{ data.transparency.title }}
          </h3>
        </div>

        <p>
          {{ data.transparency.description }}
        </p>
      </div>

      <div v-if="Array.isArray(data.sources) && data.sources.length" class="source-list">
        <article v-for="(source, index) in data.sources" :key="source.id" class="source-item"
          :class="{ expanded: openSourceId === source.id }">
          <button type="button" class="source-trigger" :aria-expanded="openSourceId === source.id"
            :aria-controls="`source-panel-${source.id}`" @click="toggleSource(source.id)">
            <div class="source-index">
              {{ String(index + 1).padStart(2, '0') }}
            </div>

            <div class="source-summary">
              <span class="source-label">
                {{ source.label }}
              </span>

              <span class="source-organisation">
                {{ source.organisation }}
              </span>
            </div>

            <div class="source-meta">
              <span v-for="factor in source.factor_keys ?? []" :key="factor" class="factor-tag">
                {{ formatFactor(factor) }}
              </span>
            </div>

            <span class="toggle-icon" aria-hidden="true">
              {{ openSourceId === source.id ? '−' : '+' }}
            </span>
          </button>

          <div v-show="openSourceId === source.id" :id="`source-panel-${source.id}`" class="source-panel">
            <div class="source-details">
              <div v-if="source.dataset_name" class="detail-block dataset-block">
                <span class="detail-label">
                  Dataset
                </span>

                <strong>
                  {{ source.dataset_name }}
                </strong>
              </div>


              <div v-if="source.data_period" class="detail-block">
                <span class="detail-label">
                  Data period
                </span>

                <strong>
                  {{ source.data_period }}
                </strong>
              </div>


              <div v-if="source.geography" class="detail-block">
                <span class="detail-label">
                  Geography
                </span>

                <strong>
                  {{ source.geography }}
                </strong>
              </div>
            </div>


            <div v-if="source.usage" class="source-explanation">
              <span class="detail-label">
                How we use it
              </span>

              <p>
                {{ source.usage }}
              </p>
            </div>


            <div v-if="source.notes" class="source-note">
              <span class="note-icon" aria-hidden="true">
                i
              </span>

              <div>
                <strong>
                  Important to know
                </strong>

                <p>
                  {{ source.notes }}
                </p>
              </div>
            </div>

            <a v-if="source.source_url" :href="source.source_url" target="_blank" rel="noopener noreferrer"
              class="official-link">
              View official source
              <span aria-hidden="true">
                ↗
              </span>
            </a>
          </div>
        </article>
      </div>

      <div v-else class="empty-state">
        Data source information is currently unavailable.
      </div>

      <div v-if="data.methodology" class="methodology">
        <button type="button" class="methodology-trigger" :aria-expanded="methodologyOpen"
          aria-controls="methodology-content" @click="toggleMethodology">
          <div>
            <span class="methodology-label">
              Methodology
            </span>

            <h3>
              {{ data.methodology.title }}
            </h3>

            <p v-if="data.methodology.subtitle">
              {{ data.methodology.subtitle }}
            </p>
          </div>

          <span class="methodology-icon" aria-hidden="true">
            {{ methodologyOpen ? '−' : '+' }}
          </span>
        </button>


        <div v-show="methodologyOpen" id="methodology-content" class="methodology-content">
          <div v-if="data.methodology.sections?.length" class="methodology-grid">
            <article v-for="(section, index) in data.methodology.sections" :key="section.key" class="methodology-item">
              <span class="methodology-number">
                {{ String(index + 1).padStart(2, '0') }}
              </span>

              <div>
                <h4>
                  {{ section.title }}
                </h4>

                <p>
                  {{ section.description }}
                </p>
              </div>
            </article>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>


<style scoped>
.data-section {
  scroll-margin-top: 92px;
  padding: 100px 24px;
  background: #ffffff;
}


.data-container {
  width: min(1220px, 100%);
  margin: 0 auto;
}

.data-intro {
  max-width: 760px;
  margin-bottom: 58px;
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


.data-intro h2 {
  max-width: 720px;
  margin: 0 0 20px;
  color: var(--color-text);
  font-size: clamp(34px, 4vw, 52px);
  font-weight: 760;
  line-height: 1.08;
  letter-spacing: -0.04em;
}


.data-description {
  max-width: 720px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  line-height: 1.8;
}

.register-intro {
  display: grid;
  grid-template-columns: minmax(260px, 0.8fr) minmax(0, 1.2fr);
  gap: 60px;
  align-items: end;
  margin-bottom: 26px;
  padding-bottom: 26px;
  border-bottom: 1px solid var(--color-border);
}


.register-label,
.methodology-label {
  display: inline-block;
  margin-bottom: 8px;
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}


.register-intro h3 {
  margin: 0;
  color: var(--color-text);
  font-size: 24px;
  letter-spacing: -0.025em;
}


.register-intro p {
  max-width: 650px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.7;
}

.source-list {
  border-top: 1px solid var(--color-border);
}

.source-item {
  border-bottom: 1px solid var(--color-border);
  transition: background var(--transition-fast);
}

.source-item.expanded {
  background: #f7faf8;
}

.source-trigger {
  width: 100%;
  min-height: 82px;
  display: grid;
  grid-template-columns: 50px minmax(220px, 1fr) minmax(120px, auto) 36px;
  gap: 22px;
  align-items: center;
  padding: 15px 4px;
  border: 0;
  background: transparent;
  color: inherit;
  font-family: inherit;
  text-align: left;
  cursor: pointer;
  transition: background var(--transition-fast);
}

.source-trigger:hover {
  background: rgba(26, 100, 89, 0.035);
}

.source-trigger:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: -2px;
}

.source-index {
  color: var(--color-primary);
  font-size: 9px;
  font-weight: 800;
}

.source-summary {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.source-label {
  color: var(--color-text);
  font-size: 14px;
  font-weight: 700;
}

.source-organisation {
  overflow: hidden;
  color: var(--color-text-secondary);
  font-size: 10px;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.source-meta {
  display: flex;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 5px;
}

.factor-tag {
  padding: 4px 8px;
  border-radius: 999px;
  background: #eaf3f0;
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 700;
}

.toggle-icon,
.methodology-icon {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  justify-self: end;
  border: 1px solid rgba(26, 100, 89, 0.18);
  border-radius: 50%;
  color: var(--color-primary);
  font-size: 18px;
  font-weight: 400;
  transition: background var(--transition-fast);
}

.source-trigger:hover .toggle-icon {
  background: #e7f1ee;
}

.source-panel {
  padding: 8px 62px 30px 76px;
}

.source-details {
  display: grid;
  grid-template-columns: minmax(0, 2fr) minmax(160px, 0.8fr) minmax(100px, 0.5fr);
  gap: 28px;
  padding: 22px 0;
  border-top: 1px solid var(--color-border);
}


.detail-block {
  display: flex;
  flex-direction: column;
  gap: 7px;
}


.detail-label {
  color: var(--color-text-secondary);
  font-size: 8px;
  font-weight: 800;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}


.detail-block strong {
  color: var(--color-text);
  font-size: 10px;
  font-weight: 650;
  line-height: 1.55;
}


.source-explanation {
  max-width: 850px;
  margin-top: 2px;
}


.source-explanation p {
  margin: 7px 0 0;
  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.7;
}

.source-note {
  max-width: 850px;
  margin-top: 18px;
  display: flex;
  align-items: flex-start;
  gap: 11px;
  padding: 14px 15px;
  border-left: 3px solid #c0964b;
  background: #faf7ee;
}


.note-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border: 1px solid rgba(116, 95, 54, 0.28);
  border-radius: 50%;
  color: #745f36;
  font-family: Georgia, serif;
  font-size: 10px;
  font-weight: 700;
}


.source-note strong {
  display: block;
  margin-bottom: 4px;
  color: #68552f;
  font-size: 9px;
}

.source-note p {
  margin: 0;
  color: #745f36;
  font-size: 9px;
  line-height: 1.6;
}

.official-link {
  margin-top: 20px;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 750;
  text-decoration: none;
}

.official-link:hover {
  text-decoration: underline;
}

.official-link:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 4px;
}

.methodology {
  margin-top: 52px;
  border: 1px solid rgba(26, 100, 89, 0.16);
  border-radius: 14px;
  overflow: hidden;
  background: #f3f8f6;
}

.methodology-trigger {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  padding: 24px 26px;
  border: 0;
  background: transparent;
  font-family: inherit;
  text-align: left;
  cursor: pointer;
}

.methodology-trigger:hover {
  background: rgba(26, 100, 89, 0.035);
}

.methodology-trigger:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: -2px;
}

.methodology-trigger h3 {
  margin: 0 0 6px;
  color: var(--color-text);
  font-size: 18px;
}


.methodology-trigger p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 10px;
}

.methodology-content {
  padding: 0 26px 28px;
}

.methodology-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  border-top: 1px solid rgba(26, 100, 89, 0.14);
}

.methodology-item {
  display: grid;
  grid-template-columns: 34px minmax(0, 1fr);
  gap: 12px;
  padding: 22px 20px 22px 0;
  border-bottom: 1px solid rgba(26, 100, 89, 0.1);
}

.methodology-item:nth-child(odd) {
  border-right: 1px solid rgba(26, 100, 89, 0.1);
}

.methodology-item:nth-child(even) {
  padding-left: 20px;
}

.methodology-number {
  color: var(--color-primary);
  font-size: 8px;
  font-weight: 800;
}

.methodology-item h4 {
  margin: 0 0 7px;
  color: var(--color-text);
  font-size: 12px;
}

.methodology-item p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 9px;
  line-height: 1.65;
}

.empty-state {
  padding: 22px;
  border: 1px dashed var(--color-border);
  border-radius: 10px;
  color: var(--color-text-secondary);
  font-size: 10px;
  text-align: center;
}

@media (max-width: 900px) {
  .register-intro {
    grid-template-columns: 1fr;
    gap: 12px;
  }

  .source-trigger {
    grid-template-columns: 38px minmax(0, 1fr) 36px;
  }

  .source-meta {
    display: none;
  }

  .source-panel {
    padding: 6px 48px 26px 42px;
  }

  .source-details {
    grid-template-columns: 1fr 1fr;
  }

  .dataset-block {
    grid-column: 1 / -1;
  }
}

@media (max-width: 600px) {
  .data-section {
    scroll-margin-top: 125px;
    padding: 64px 16px;
  }

  .data-intro {
    margin-bottom: 42px;
  }

  .data-intro h2 {
    font-size: 36px;
  }

  .data-description {
    font-size: 14px;
  }

  .source-trigger {
    min-height: 76px;
    grid-template-columns: 28px minmax(0, 1fr) 34px;
    gap: 12px;
  }

  .source-organisation {
    white-space: normal;
  }

  .source-panel {
    padding: 4px 0 26px 40px;
  }

  .source-details {
    grid-template-columns: 1fr;
    gap: 18px;
  }

  .dataset-block {
    grid-column: auto;
  }

  .methodology {
    margin-top: 38px;
  }

  .methodology-trigger {
    padding: 20px;
  }

  .methodology-content {
    padding: 0 20px 24px;
  }

  .methodology-grid {
    grid-template-columns: 1fr;
  }

  .methodology-item,
  .methodology-item:nth-child(even) {
    padding: 18px 0;
    border-right: 0;
  }
}
</style>
