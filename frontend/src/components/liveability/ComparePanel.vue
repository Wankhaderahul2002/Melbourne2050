<script setup>
import { ref } from 'vue'

import SelectedAreaCard from '@/components/liveability/SelectedAreaCard.vue'


defineProps({
  areaA: {
    type: Object,
    required: true,
  },

  areaB: {
    type: Object,
    required: true,
  },

  factors: {
    type: Array,
    default: () => [],
  },

  year: {
    type: Number,
    required: true,
  },
})


const emit = defineEmits([
  'close',
  'change-area',
])

const collapsed = ref(false)
</script>

<template>
  <section class="compare-panel" :class="{ 'compare-panel--collapsed': collapsed, }">
    <!-- HEADER -->

    <header class="compare-panel-header">
      <div class="compare-panel-heading">
        <span class="compare-eyebrow">
          AREA COMPARISON
        </span>

        <strong class="compare-title">
          Compare liveability
        </strong>

        <span class="compare-year">
          {{ year === 2026 ? 'Current conditions · 2026' : `Projection · ${year}` }}
        </span>
      </div>


      <div class="compare-header-actions">
        <!-- COLLAPSE -->

        <button type="button" class="compare-header-action"
          :aria-label="collapsed ? 'Expand area comparison' : 'Collapse area comparison'"
          :title="collapsed ? 'Expand' : 'Collapse'" :aria-expanded="!collapsed" @click="collapsed = !collapsed">
          {{ collapsed ? '⌃' : '⌄' }}
        </button>


        <!-- EXIT COMPARISON -->

        <button type="button" class="compare-header-action compare-close" aria-label="Exit area comparison"
          title="Exit comparison" @click="emit('close')">
          ×
        </button>
      </div>
    </header>


    <!-- COMPARISON -->

    <template v-if="!collapsed">
      <div class="compare-content">

        <!-- =================================================
             AREA A
        ================================================== -->

        <div class="compare-column compare-column--a">
          <div class="compare-card-actions">
            <span class="compare-slot-label compare-slot-label--a">
              A
            </span>

            <button type="button" class="change-area-button"
              :aria-label="`Change Area A from ${areaA?.name ?? areaA?.properties?.name ?? 'current area'}`"
              @click="emit('change-area', 'A')">
              <span class="change-icon" aria-hidden="true">
                ↻
              </span>
              Change
            </button>
          </div>
          <SelectedAreaCard :area="areaA" :factors="factors" :year="year" context="compare" slot-label="A" />
        </div>

        <!-- DIVIDER -->

        <div class="compare-divider" aria-hidden="true" />

        <!-- =================================================
             AREA B
        ================================================== -->

        <div class="compare-column compare-column--b">
          <div class="compare-card-actions">
            <span class="compare-slot-label compare-slot-label--b">
              B
            </span>

            <button type="button" class="change-area-button"
              :aria-label="`Change Area B from ${areaB?.name ?? areaB?.properties?.name ?? 'current area'}`"
              @click="emit('change-area', 'B')">
              <span class="change-icon" aria-hidden="true">
                ↻
              </span>
              Change
            </button>
          </div>
          <SelectedAreaCard :area="areaB" :factors="factors" :year="year" context="compare" slot-label="B" />
        </div>
      </div>


      <!-- FOOTER -->

      <footer class="compare-footer">
        <span class="compare-footer-icon" aria-hidden="true">
          ⇄
        </span>
        <p>
          Both areas use the same year, selected factors and priorities.
          Change either area without restarting the comparison.
        </p>
      </footer>
    </template>
  </section>
</template>


<style scoped>
.compare-panel {
  width:
    min(780px,
      calc(100vw - 470px));

  max-height:
    100%;

  display:
    flex;

  flex-direction:
    column;

  overflow:
    hidden;

  border:
    1px solid rgba(26, 100, 89, 0.18);

  border-radius:
    16px;

  background:
    rgba(255, 255, 255, 0.98);

  box-shadow:
    0 16px 42px rgba(28, 67, 61, 0.18);

  backdrop-filter:
    blur(12px);

  transition:
    width 0.2s ease,
    max-height 0.2s ease;
}


/* =========================================================
   COLLAPSED
========================================================= */

.compare-panel--collapsed {
  width:
    330px;

  max-height:
    none;
}


/* =========================================================
   HEADER
========================================================= */

.compare-panel-header {
  flex-shrink:
    0;

  display:
    flex;

  align-items:
    flex-start;

  justify-content:
    space-between;

  gap:
    16px;

  padding:
    16px 18px;

  border-bottom:
    1px solid var(--color-border);

  background:
    #ffffff;
}


.compare-panel--collapsed .compare-panel-header {
  border-bottom:
    0;
}


.compare-panel-heading {
  min-width:
    0;

  display:
    flex;

  flex-direction:
    column;

  gap:
    3px;
}


.compare-eyebrow {
  color:
    var(--color-primary);

  font-size:
    8px;

  font-weight:
    800;

  line-height:
    1.2;

  letter-spacing:
    0.13em;
}


.compare-title {
  color:
    var(--color-text);

  font-size:
    16px;

  font-weight:
    750;

  line-height:
    1.3;
}


.compare-year {
  margin-top:
    1px;

  color:
    var(--color-text-secondary);

  font-size:
    9px;

  font-weight:
    500;
}


/* =========================================================
   HEADER ACTIONS
========================================================= */

.compare-header-actions {
  display:
    flex;

  align-items:
    center;

  gap:
    3px;

  flex-shrink:
    0;
}


.compare-header-action {
  width:
    30px;

  height:
    30px;

  display:
    grid;

  place-items:
    center;

  padding:
    0;

  border:
    0;

  border-radius:
    7px;

  background:
    transparent;

  color:
    var(--color-primary);

  font-family:
    inherit;

  font-size:
    17px;

  font-weight:
    700;

  cursor:
    pointer;
}


.compare-header-action:hover,
.compare-header-action:focus-visible {
  background:
    #edf7f4;

  outline:
    none;
}


.compare-close {
  color:
    var(--color-text-secondary);

  font-size:
    20px;
}


.compare-close:hover,
.compare-close:focus-visible {
  background:
    #fff0f0;

  color:
    #a33;
}


/* =========================================================
   CONTENT
========================================================= */

.compare-content {
  min-height:
    0;

  flex:
    1;

  display:
    grid;

  grid-template-columns:
    minmax(0, 1fr) 1px minmax(0, 1fr);

  gap:
    16px;

  overflow-y:
    auto;

  padding:
    16px;

  scrollbar-width:
    thin;

  scrollbar-color:
    rgba(26, 100, 89, 0.3) transparent;
}


.compare-column {
  min-width:
    0;

  display:
    flex;

  flex-direction:
    column;

  align-items:
    stretch;

  gap:
    8px;
}


/* =========================================================
   CHANGE AREA CONTROLS
========================================================= */

.compare-card-actions {
  display:
    flex;

  align-items:
    center;

  justify-content:
    space-between;

  gap:
    10px;

  min-height:
    30px;

  padding:
    0 2px;
}


.compare-slot-label {
  width:
    25px;

  height:
    25px;

  display:
    grid;

  place-items:
    center;

  flex-shrink:
    0;

  border-radius:
    50%;

  color:
    #ffffff;

  font-size:
    9px;

  font-weight:
    800;
}


.compare-slot-label--a {
  background:
    #1a6459;
}


.compare-slot-label--b {
  background:
    #55778c;
}


.change-area-button {
  display:
    inline-flex;

  align-items:
    center;

  gap:
    5px;

  padding:
    5px 8px;

  border:
    1px solid rgba(26, 100, 89, 0.18);

  border-radius:
    7px;

  background:
    #ffffff;

  color:
    var(--color-primary);

  font-family:
    inherit;

  font-size:
    8px;

  font-weight:
    700;

  cursor:
    pointer;

  transition:
    background 0.15s ease,
    border-color 0.15s ease;
}


.change-area-button:hover,
.change-area-button:focus-visible {
  border-color:
    rgba(26, 100, 89, 0.38);

  background:
    #edf7f4;

  outline:
    none;
}


.change-icon {
  font-size:
    11px;

  line-height:
    1;
}


/* =========================================================
   REUSED AREA CARD
========================================================= */

.compare-column:deep(.selected-area-card) {
  width:
    100%;

  max-width:
    none;

  height:
    fit-content;

  border-color:
    rgba(26, 100, 89, 0.14);

  background:
    #ffffff;

  box-shadow:
    none;
}


.compare-column--a:deep(.selected-area-card) {
  border-top:
    3px solid #1a6459;
}


.compare-column--a:deep(.area-eyebrow) {
  color:
    #1a6459;
}


.compare-column--b:deep(.selected-area-card) {
  border-top:
    3px solid #55778c;
}


.compare-column--b:deep(.area-eyebrow) {
  color:
    #55778c;
}


.compare-column:deep(.area-name) {
  white-space:
    normal;

  overflow:
    visible;

  text-overflow:
    unset;
}


/* =========================================================
   DIVIDER
========================================================= */

.compare-divider {
  width:
    1px;

  min-height:
    100%;

  background:
    var(--color-border);
}


/* =========================================================
   FOOTER
========================================================= */

.compare-footer {
  flex-shrink:
    0;

  display:
    flex;

  align-items:
    flex-start;

  gap:
    9px;

  padding:
    11px 18px;

  border-top:
    1px solid var(--color-border);

  background:
    #f7faf9;
}


.compare-footer-icon {
  flex-shrink:
    0;

  color:
    var(--color-primary);

  font-size:
    14px;

  line-height:
    1.2;
}


.compare-footer p {
  margin:
    0;

  color:
    var(--color-text-secondary);

  font-size:
    8px;

  line-height:
    1.5;
}


/* =========================================================
   TABLET
========================================================= */

@media (max-width: 1100px) {
  .compare-panel {
    width:
      min(680px,
        calc(100vw - 430px));
  }


  .compare-panel--collapsed {
    width:
      320px;
  }


  .compare-content {
    gap:
      12px;

    padding:
      14px;
  }
}


/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 800px) {
  .compare-panel {
    width:
      100%;

    max-width:
      620px;

    max-height:
      100%;
  }


  .compare-panel--collapsed {
    width:
      min(330px,
        100%);

    margin-left:
      auto;
  }


  .compare-content {
    grid-template-columns:
      1fr;

    gap:
      14px;

    overflow-y:
      auto;
  }


  .compare-divider {
    width:
      100%;

    min-height:
      1px;

    height:
      1px;
  }


  .compare-column {
    width:
      100%;
  }
}
</style>
