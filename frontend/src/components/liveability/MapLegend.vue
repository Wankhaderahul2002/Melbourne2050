<template>
  <div class="map-legend" aria-label="Liveability score legend">
    <div class="legend-item">
      <span class="legend-dot low"></span>
      <span>Low</span>
    </div>

    <div class="legend-item">
      <span class="legend-dot medium"></span>
      <span>Medium</span>
    </div>

    <div class="legend-item">
      <span class="legend-dot high"></span>
      <span>High</span>
    </div>

    <div class="legend-item">
      <span class="legend-dot recommended"></span>
      <span>Recommended</span>
    </div>

    <div class="legend-item">
      <span class="legend-dot no-data"></span>
      <span>No data</span>
    </div>
  </div>
</template>

<style scoped>
.map-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 18px;

  margin-bottom: 14px;

  color: var(--color-text-secondary);
  font-size: 11px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 7px;
}

.legend-dot {
  width: 10px;
  height: 10px;

  border-radius: 3px;
}

.low {
  background: #b84a4a;
}

.medium {
  background: #d99a2b;
}

.high {
  background: #2f8f7b;
}

.recommended {
  background: #8b5cf6;
}

.no-data {
  background: #d9e1e8;
}
</style>
