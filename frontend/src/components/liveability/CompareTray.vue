<script setup>
import { computed } from 'vue'


const props = defineProps({
  areaA: {
    type: Object,
    default: null,
  },

  areaB: {
    type: Object,
    default: null,
  },

  activeSlot: {
    type: String,
    default: null,

    validator: (value) => value === null || ['A', 'B'].includes(value),
  },

  compareMode: {
    type: Boolean,
    default: false,
  },

  expanded: {
    type: Boolean,
    default: false,
  },
})


const emit = defineEmits([
  'update:expanded',
  'close',
  'compare',
  'remove-a',
  'remove-b',
  'select-slot',
])


/* =========================================================
   AREA NAMES
========================================================= */

const areaAName = computed(() =>
  props.areaA?.name ?? props.areaA?.properties?.name ?? 'Area A',
)


const areaBName = computed(() =>
  props.areaB?.name ?? props.areaB?.properties?.name ?? 'Area B',
)


/* =========================================================
   STATE
========================================================= */

const selectedCount = computed(() =>
  Number(Boolean(props.areaA)) + Number(Boolean(props.areaB)))


const bothSelected = computed(() =>
  selectedCount.value === 2)


const hasComparison = computed(() =>
  selectedCount.value > 0)


const summaryText = computed(() => {
  if (selectedCount.value === 2) {
    return '2 areas selected'
  }

  if (selectedCount.value === 1) {
    return '1 area selected'
  }

  return 'Compare two areas side by side'
})


const expandedTitle = computed(() => {
  if (bothSelected.value) {
    return 'Ready to compare'
  }

  if (props.activeSlot) {
    return `Choose Area ${props.activeSlot}`
  }

  return 'Choose areas to compare'
})


/* =========================================================
   ACTIONS
========================================================= */

function toggleExpanded() {
  emit('update:expanded', !props.expanded)
}


function selectSlot(slot) {
  emit('select-slot', slot)
}
</script>


<template>
  <section class="compare-card" :class="{ 'compare-card--expanded': expanded, 'compare-card--active': compareMode }">
    <!-- ===================================================
         HEADER
    ==================================================== -->

    <div class="compare-header">
      <button type="button" class="compare-header-main" :aria-expanded="expanded" @click="toggleExpanded">
        <span class="compare-header-icon" aria-hidden="true">
          ⇄
        </span>

        <span class="compare-header-copy">
          <strong>
            Compare Areas
          </strong>

          <span>
            {{ summaryText }}
          </span>
        </span>

        <!-- COLLAPSED A/B FEEDBACK -->

        <span v-if="!expanded && hasComparison" class="compare-summary-slots" aria-hidden="true">
          <span v-if="areaA" class="summary-slot summary-slot--a">
            A
          </span>

          <span v-if="areaB" class="summary-slot summary-slot--b">
            B
          </span>
        </span>


        <span class="compare-chevron" aria-hidden="true">
          {{ expanded ? '⌃' : '⌄' }}
        </span>
      </button>

      <!-- CLEAR COMPARISON -->

      <button v-if="hasComparison" type="button" class="compare-clear" aria-label="Clear comparison"
        title="Clear comparison" @click.stop="emit('close')">
        ×
      </button>
    </div>

    <!-- ===================================================
         EXPANDED BODY
    ==================================================== -->

    <div v-if="expanded" class="compare-body">
      <div class="compare-body-heading">
        <strong>
          {{ expandedTitle }}
        </strong>

        <span>
          Select, replace or remove either area independently.
        </span>
      </div>


      <!-- =================================================
           AREA A
      ================================================== -->

      <div class="compare-slot"
        :class="{ 'compare-slot--selected': areaA, 'compare-slot--active': activeSlot === 'A', 'compare-slot--empty': !areaA, }">
        <span class="compare-letter compare-letter--a" :class="{ 'compare-letter--empty': !areaA, }">
          A
        </span>


        <!-- FILLED -->

        <div v-if="areaA" class="compare-slot-content">
          <span>
            Area A
          </span>

          <strong>
            {{ areaAName }}
          </strong>
        </div>


        <!-- EMPTY -->

        <button v-else type="button" class="compare-empty-action" :aria-pressed="activeSlot === 'A'"
          @click="selectSlot('A')">
          <span>
            Area A
          </span>

          <strong>
            + Choose an area
          </strong>
        </button>

        <!-- REMOVE -->

        <button v-if="areaA" type="button" class="compare-remove" :aria-label="`Remove ${areaAName} from Area A`"
          :title="`Remove ${areaAName}`" @click.stop="emit('remove-a')">
          ×
        </button>
      </div>


      <!-- =================================================
           AREA B
      ================================================== -->

      <div class="compare-slot"
        :class="{ 'compare-slot--selected': areaB, 'compare-slot--active': activeSlot === 'B', 'compare-slot--empty': !areaB, }">
        <span class="compare-letter compare-letter--b" :class="{ 'compare-letter--empty': !areaB, }">
          B
        </span>

        <!-- FILLED -->

        <div v-if="areaB" class="compare-slot-content">
          <span>
            Area B
          </span>

          <strong>
            {{ areaBName }}
          </strong>
        </div>

        <!-- EMPTY -->

        <button v-else type="button" class="compare-empty-action" :aria-pressed="activeSlot === 'B'"
          @click=" selectSlot('B')">
          <span>
            Area B
          </span>

          <strong>
            + Choose an area
          </strong>
        </button>


        <!-- REMOVE -->

        <button v-if="areaB" type="button" class="compare-remove" :aria-label="`Remove ${areaBName} from Area B`"
          :title="`Remove ${areaBName}`" @click.stop="emit('remove-b')">
          ×
        </button>
      </div>

      <!-- =================================================
           GUIDANCE
      ================================================== -->

      <p class="compare-hint">
        <template v-if="activeSlot">
          Select an area on the map, from search or from your Top 5 to fill Area {{ activeSlot }}.
        </template>

        <template v-else-if="bothSelected">
          Both areas are ready. You can compare them now or remove either area to choose another.
        </template>

        <template v-else>
          Choose Area A or Area B, then select an area using the map, search or Top 5.
        </template>
      </p>

      <!-- =================================================
           COMPARE ACTION
      ================================================== -->

      <button v-if="bothSelected" type="button" class="compare-action" @click="emit('compare')">
        <span aria-hidden="true">
          ⇄
        </span>
        Compare areas
      </button>
    </div>
  </section>
</template>


<style scoped>
.compare-card {
  width: 330px;

  max-width:
    calc(100vw - 40px);

  overflow: hidden;

  border:
    1px solid rgba(26, 100, 89, 0.18);

  border-radius:
    14px;

  background:
    rgba(255, 255, 255, 0.97);

  box-shadow:
    0 10px 30px rgba(28, 67, 61, 0.12);

  backdrop-filter:
    blur(10px);

  transition:
    border-color 0.15s ease,
    box-shadow 0.15s ease;
}


.compare-card--active {
  border-color:
    rgba(26, 100, 89, 0.28);
}


.compare-card--expanded {
  border-color:
    rgba(26, 100, 89, 0.36);
}


/* =========================================================
   HEADER
========================================================= */

.compare-header {
  position: relative;

  display: flex;

  align-items: stretch;
}


.compare-header-main {
  min-width: 0;

  flex: 1;

  display: grid;

  grid-template-columns:
    auto minmax(0, 1fr) auto auto;

  align-items: center;

  gap: 10px;

  padding:
    13px 15px;

  border: 0;

  background:
    transparent;

  color:
    var(--color-text);

  font-family:
    inherit;

  text-align:
    left;

  cursor: pointer;
}


.compare-header-main:hover,
.compare-header-main:focus-visible {
  background:
    var(--color-primary-subtle,
      #edf7f4);

  outline: none;
}


/* HEADER ICON */

.compare-header-icon {
  width: 32px;

  height: 32px;

  display: grid;

  place-items: center;

  flex-shrink: 0;

  border-radius: 9px;

  background:
    #e8f4f0;

  color:
    var(--color-primary);

  font-size: 16px;

  font-weight: 800;
}


/* HEADER COPY */

.compare-header-copy {
  min-width: 0;

  display: flex;

  flex-direction: column;

  gap: 2px;
}


.compare-header-copy strong {
  color:
    var(--color-text);

  font-size: 13px;

  font-weight: 700;

  line-height: 1.3;
}


.compare-header-copy>span {
  overflow: hidden;

  color:
    var(--color-text-secondary);

  font-size: 9px;

  line-height: 1.3;

  text-overflow: ellipsis;

  white-space: nowrap;
}


/* COLLAPSED A/B */

.compare-summary-slots {
  display: flex;

  align-items: center;

  gap: 4px;
}


.summary-slot {
  width: 22px;

  height: 22px;

  display: grid;

  place-items: center;

  border-radius: 50%;

  color: #ffffff;

  font-size: 8px;

  font-weight: 800;
}


.summary-slot--a {
  background:
    #1a6459;
}


.summary-slot--b {
  background:
    #55778c;
}


.compare-chevron {
  color:
    var(--color-primary);

  font-size: 15px;

  font-weight: 800;
}


/* CLEAR */

.compare-clear {
  width: 34px;

  flex-shrink: 0;

  display: grid;

  place-items: center;

  padding: 0;

  border: 0;

  border-left:
    1px solid var(--color-border);

  background:
    transparent;

  color:
    var(--color-text-secondary);

  font-family:
    inherit;

  font-size: 18px;

  font-weight: 700;

  cursor: pointer;
}


.compare-clear:hover,
.compare-clear:focus-visible {
  background:
    #fff0f0;

  color:
    #a33;

  outline: none;
}


/* =========================================================
   BODY
========================================================= */

.compare-body {
  display: flex;

  flex-direction: column;

  gap: 9px;

  padding:
    12px;

  border-top:
    1px solid var(--color-border);
}


.compare-body-heading {
  display: flex;

  flex-direction: column;

  gap: 2px;

  margin-bottom: 2px;
}


.compare-body-heading strong {
  color:
    var(--color-text);

  font-size: 10px;

  font-weight: 750;
}


.compare-body-heading span {
  color:
    var(--color-text-secondary);

  font-size: 8px;

  line-height: 1.4;
}


/* =========================================================
   SLOTS
========================================================= */

.compare-slot {
  position: relative;

  min-width: 0;

  min-height: 54px;

  display: flex;

  align-items: center;

  gap: 10px;

  padding:
    8px 38px 8px 9px;

  border:
    1px solid var(--color-border);

  border-radius:
    9px;

  background:
    #fafcfc;

  transition:
    border-color 0.15s ease,
    background 0.15s ease,
    box-shadow 0.15s ease;
}


.compare-slot--selected {
  border-color:
    rgba(26, 100, 89, 0.22);

  background:
    #f5f9f8;
}


.compare-slot--empty {
  border-style: dashed;

  background:
    #ffffff;
}


.compare-slot--active {
  border-style: solid;

  border-color:
    var(--color-primary);

  background:
    #edf7f4;

  box-shadow:
    0 0 0 2px rgba(26, 100, 89, 0.07);
}


/* A / B */

.compare-letter {
  width: 28px;

  height: 28px;

  display: grid;

  place-items: center;

  flex-shrink: 0;

  border-radius: 50%;

  color: #ffffff;

  font-size: 9px;

  font-weight: 800;
}


.compare-letter--a {
  background:
    #1a6459;
}


.compare-letter--b {
  background:
    #55778c;
}


.compare-letter--empty {
  border:
    1px dashed rgba(26, 100, 89, 0.38);

  background:
    #ffffff;

  color:
    var(--color-primary);
}


/* FILLED SLOT */

.compare-slot-content {
  min-width: 0;

  display: flex;

  flex-direction: column;

  gap: 2px;
}


.compare-slot-content span {
  color:
    var(--color-text-secondary);

  font-size: 7px;
}


.compare-slot-content strong {
  overflow: hidden;

  color:
    var(--color-text);

  font-size: 10px;

  line-height: 1.3;

  text-overflow: ellipsis;

  white-space: nowrap;
}


/* EMPTY SLOT */

.compare-empty-action {
  min-width: 0;

  flex: 1;

  display: flex;

  flex-direction: column;

  gap: 2px;

  padding: 0;

  border: 0;

  background:
    transparent;

  font-family:
    inherit;

  text-align: left;

  cursor: pointer;
}


.compare-empty-action span {
  color:
    var(--color-text-secondary);

  font-size: 7px;
}


.compare-empty-action strong {
  color:
    var(--color-primary);

  font-size: 10px;

  font-weight: 750;
}


.compare-empty-action:hover strong,
.compare-empty-action:focus-visible strong {
  text-decoration: underline;
}


.compare-empty-action:focus-visible {
  outline: none;
}


/* REMOVE */

.compare-remove {
  position: absolute;

  top: 50%;

  right: 8px;

  width: 24px;

  height: 24px;

  transform:
    translateY(-50%);

  display: grid;

  place-items: center;

  padding: 0;

  border: 0;

  border-radius: 6px;

  background:
    transparent;

  color:
    var(--color-text-secondary);

  font-family:
    inherit;

  font-size: 16px;

  font-weight: 700;

  cursor: pointer;
}


.compare-remove:hover,
.compare-remove:focus-visible {
  background:
    #fff0f0;

  color:
    #a33;

  outline: none;
}


/* =========================================================
   HINT
========================================================= */

.compare-hint {
  margin:
    1px 1px 0;

  color:
    var(--color-text-secondary);

  font-size: 8px;

  line-height: 1.45;
}


/* =========================================================
   PRIMARY ACTION
========================================================= */

.compare-action {
  width: 100%;

  min-height: 38px;

  display: flex;

  align-items: center;

  justify-content: center;

  gap: 7px;

  padding:
    8px 12px;

  border: 0;

  border-radius: 8px;

  background:
    var(--color-primary);

  color:
    #ffffff;

  font-family:
    inherit;

  font-size: 9px;

  font-weight: 750;

  cursor: pointer;

  transition:
    opacity 0.15s ease,
    transform 0.15s ease;
}


.compare-action:hover,
.compare-action:focus-visible {
  opacity: 0.9;

  outline: none;
}


.compare-action:active {
  transform:
    translateY(1px);
}


/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 700px) {
  .compare-card {
    width:
      min(320px,
        calc(100vw - 28px));
  }
}
</style>
