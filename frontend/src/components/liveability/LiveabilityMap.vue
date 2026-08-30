<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'
import MapLegend from './MapLegend.vue'

const props = defineProps({
  year: {
    type: Number,
    required: true,
  },

  areas: {
    type: Object,
    default: null,
  },

  selectedArea: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['area-selected'])

const mapContainer = ref(null)

let map = null
let mapLoaded = false

function addAreaLayers() {
  if (!map || !mapLoaded || !props.areas) return

  if (map.getSource('liveability-areas')) {
    map.getSource('liveability-areas').setData(props.areas)
    return
  }

  map.addSource('liveability-areas', {
    type: 'geojson',
    data: props.areas,
  })

  map.addLayer({
    id: 'liveability-fill',
    type: 'fill',
    source: 'liveability-areas',

    paint: {
      'fill-color': [
        'interpolate',
        ['linear'],
        ['coalesce', ['get', 'score'], 0],

        0,
        '#7f1d1d',

        40,
        '#d97706',

        65,
        '#0f766e',

        100,
        '#11c7bd',
      ],

      'fill-opacity': 0.65,
    },
  })

  map.addLayer({
    id: 'liveability-outline',
    type: 'line',
    source: 'liveability-areas',

    paint: {
      'line-color': '#dce8ef',
      'line-width': 0.7,
      'line-opacity': 0.55,
    },
  })

  map.on('mouseenter', 'liveability-fill', () => {
    map.getCanvas().style.cursor = 'pointer'
  })

  map.on('mouseleave', 'liveability-fill', () => {
    map.getCanvas().style.cursor = ''
  })

  map.on('click', 'liveability-fill', (event) => {
    const feature = event.features?.[0]

    if (!feature) return

    emit('area-selected', {
      id: feature.id ?? feature.properties?.id,
      name:
        feature.properties?.name ||
        feature.properties?.suburb_name ||
        'Selected area',
      score: Number(feature.properties?.score || 0),
      properties: feature.properties,
    })
  })
}

onMounted(() => {
  const accessToken = import.meta.env.VITE_MAPBOX_TOKEN

  if (!accessToken) {
    console.error('Mapbox access token is missing.')
    return
  }

  mapboxgl.accessToken = accessToken

  map = new mapboxgl.Map({
    container: mapContainer.value,
    style: 'mapbox://styles/mapbox/dark-v11',

    center: [144.9631, -37.8136],
    zoom: 8.5,

    minZoom: 7,
    maxZoom: 16,
  })

  map.addControl(
    new mapboxgl.NavigationControl(),
    'top-right',
  )

  map.on('load', () => {
    mapLoaded = true
    addAreaLayers()
  })
})

watch(
  () => props.areas,
  () => {
    addAreaLayers()
  },
  { deep: true },
)

onUnmounted(() => {
  if (map) {
    map.remove()
    map = null
  }
})
</script>

<template>
  <section class="map-panel">
    <div class="map-header">
      <div>
        <p class="map-eyebrow">
          GREATER MELBOURNE
        </p>

        <h2>
          Liveability map
        </h2>
      </div>

      <span class="map-year">
        {{ year }}
      </span>
    </div>
    <MapLegend />

    <div ref="mapContainer" class="map-container" aria-label="Interactive Melbourne liveability map" />

    <div v-if="selectedArea" class="selected-area">
      <span>Selected area</span>
      <strong>{{ selectedArea.name }}</strong>
    </div>
  </section>
</template>

<style scoped>
.map-panel {
  width: 100%;
  min-width: 0;

  position: sticky;
  top: 90px;
}

.map-header {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 24px;

  margin-bottom: 18px;
}

.map-eyebrow {
  margin: 0 0 6px;

  color: var(--color-primary);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
}

.map-header h2 {
  margin: 0;

  font-family: var(--font-display);
  font-size: 26px;
  line-height: 1.2;
}

.map-year {
  padding: 6px 10px;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);

  color: var(--color-primary);
  font-size: 12px;
  font-weight: 700;
}

.map-container {
  width: 100%;
  height: clamp(480px, 68vh, 760px);

  overflow: hidden;

  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);

  background: var(--color-surface-dark);
}

.selected-area {
  margin-top: 12px;

  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;

  color: var(--color-text-secondary);
  font-size: 12px;
}

.selected-area strong {
  color: var(--color-text);
}

@media (max-width: 900px) {
  .map-container {
    height: 62vh;
    min-height: 420px;
  }

  .map-panel {
    position: static;
  }
}
</style>
