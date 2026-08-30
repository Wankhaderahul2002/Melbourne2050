<script setup>
import { ref } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import RequirementsPanel from '@/components/liveability/RequirementsPanel.vue'
import LiveabilityScore from '@/components/liveability/LiveabilityScore.vue'
import LiveabilityMap from '@/components/liveability/LiveabilityMap.vue'
import ProjectionYear from '@/components/future/ProjectionYear.vue'
import ProjectionSummary from '@/components/future/ProjectionSummary.vue'
import BasePanel from '@/components/BasePanel.vue'

const selectedYear = ref(2027)

const population = ref(3)
const housing = ref(3)
const climate = ref(3)

const selectedArea = ref(null)
const score = ref(0)

function handleAreaSelected(area) {
  selectedArea.value = area
  score.value = area.score
}
</script>

<template>
  <div class="future-page">
    <AppNavbar project-name="Melbourne Liveability" data-label="OPEN DATA" />

    <main class="future-layout">
      <div class="future-snapshot">
        <BasePanel>
          <p>FUTURE SCENARIO</p>

          <h1>To 2050</h1>

          <span>
            Explore how Melbourne’s liveability conditions are projected to
            change over time.
          </span>
        </BasePanel>
      </div>

      <div class="future-projection">
        <BasePanel>
          <ProjectionYear v-model="selectedYear" />

          <ProjectionSummary population="—" housing="—" climate="—" />
        </BasePanel>
      </div>

      <section class="future-map">
        <LiveabilityMap :year="selectedYear" :selected-area="selectedArea" @area-selected="handleAreaSelected" />
      </section>

      <div class="future-requirements">
        <BasePanel>
          <RequirementsPanel v-model:population="population" v-model:housing="housing" v-model:climate="climate" />
        </BasePanel>
      </div>
      <div class="future-score">
        <LiveabilityScore :score="score" :area-name="selectedArea?.name || ''" />
      </div>
    </main>
  </div>
</template>

<style scoped>
.future-page {
  min-height: 100vh;
}

.future-layout {
  display: grid;

  grid-template-columns: minmax(290px, 360px) minmax(0, 1fr);

  grid-template-areas:
    "snapshot map"
    "projection map"
    "requirements map"
    "score map";

  align-items: start;

  column-gap: clamp(28px, 4vw, 60px);
  row-gap: 42px;

  width: min(calc(100% - 64px), var(--container-width));
  margin: 0 auto;

  padding: 42px 0 60px;
}

.future-snapshot {
  grid-area: snapshot;
}

.future-snapshot p {
  margin: 0 0 7px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.future-snapshot h1 {
  margin: 0 0 14px;

  font-family: var(--font-display);
  font-size: 34px;
  line-height: 1.1;
}

.future-snapshot span {
  color: var(--color-text-secondary);
  font-size: 12px;
  line-height: 1.6;
}

.future-projection {
  grid-area: projection;
}

.future-requirements {
  grid-area: requirements;
}

.future-score {
  grid-area: score;
}

.future-map {
  grid-area: map;
  min-width: 0;
  align-self: stretch;
}

@media (max-width: 900px) {
  .future-layout {
    grid-template-columns: 1fr;

    grid-template-areas:
      "snapshot"
      "projection"
      "map"
      "requirements"
      "score";

    row-gap: 42px;
  }
}

@media (max-width: 700px) {
  .future-layout {
    width: min(calc(100% - 40px), var(--container-width));
    padding-top: 30px;
  }
}
</style>
