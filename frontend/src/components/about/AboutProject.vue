<script setup>
defineProps({
  data: {
    type: Object,
    required: true,
  },
})
</script>

<template>
  <section class="project-section" aria-labelledby="project-heading">
    <div class="project-container">

      <div class="project-copy">
        <span v-if="data.eyebrow" class="eyebrow">
          <span class="eyebrow-dot" aria-hidden="true" />
          {{ data.eyebrow }}
        </span>

        <h2 id="project-heading">
          {{ data.heading }}
        </h2>

        <p v-if="data.description" class="project-description">
          {{ data.description }}
        </p>

        <p v-if="data.sdg_description" class="sdg-description">
          {{ data.sdg_description }}
        </p>
      </div>

      <aside v-if="data.sdg" class="sdg-panel" aria-label="Sustainable Development Goal">
        <div class="sdg-top">
          <span class="sdg-label">
            United Nations
          </span>

          <span class="sdg-arrow" aria-hidden="true">
            ↗
          </span>
        </div>

        <div class="sdg-main">
          <span class="sdg-number">
            {{ data.sdg.number }}
          </span>

          <div class="sdg-copy">
            <span>
              Sustainable Development Goal
            </span>

            <strong>
              {{ data.sdg.name }}
            </strong>
          </div>
        </div>
      </aside>
    </div>
  </section>
</template>

<style scoped>
.project-section {
  padding: 92px 24px;
  background: #163f3a;
  color: #ffffff;
}

.project-container {
  width: min(1220px, 100%);
  margin: 0 auto;
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(340px, 0.8fr);
  gap: 80px;
  align-items: center;
}

.project-copy {
  max-width: 700px;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 20px;
  color: rgba(255, 255, 255, 0.72);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ffffff;
}

h2 {
  max-width: 660px;
  margin: 0 0 22px;
  color: #ffffff;
  font-size: clamp(36px, 4vw, 54px);
  font-weight: 760;
  line-height: 1.05;
  letter-spacing: -0.04em;
}

.project-description {
  margin: 0 0 18px;
  color: rgba(255, 255, 255, 0.92);
  font-size: 15px;
  font-weight: 600;
  line-height: 1.7;
}

.sdg-description {
  max-width: 650px;
  margin: 0;
  color: rgba(255, 255, 255, 0.72);
  font-size: 13px;
  line-height: 1.75;
}

.sdg-panel {
  min-height: 240px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 28px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 18px;
  background: rgba(255, 255, 255, 0.07);
}

.sdg-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 20px;
}

.sdg-label {
  color: rgba(255, 255, 255, 0.62);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
}

.sdg-arrow {
  color: rgba(255, 255, 255, 0.75);
  font-size: 22px;
}

.sdg-main {
  display: flex;
  align-items: flex-end;
  gap: 22px;
}

.sdg-number {
  color: #ffffff;
  font-size: 76px;
  font-weight: 800;
  line-height: 0.82;
  letter-spacing: -0.06em;
}

.sdg-copy {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding-bottom: 2px;
}

.sdg-copy span {
  color: rgba(255, 255, 255, 0.58);
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}

.sdg-copy strong {
  max-width: 210px;
  color: #ffffff;
  font-size: 15px;
  line-height: 1.35;
}

@media (max-width: 900px) {
  .project-container {
    grid-template-columns: 1fr;
    gap: 42px;
  }

  .sdg-panel {
    max-width: 520px;
  }
}

@media (max-width: 600px) {
  .project-section {
    padding: 64px 16px;
  }

  h2 {
    font-size: 38px;
  }

  .project-description {
    font-size: 14px;
  }

  .sdg-panel {
    min-height: 210px;
    padding: 22px;
  }

  .sdg-number {
    font-size: 62px;
  }

  .sdg-main {
    align-items: flex-end;
    gap: 16px;
  }
}
</style>
