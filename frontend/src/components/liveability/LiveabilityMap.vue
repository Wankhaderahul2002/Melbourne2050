<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'
import MapLegend from './MapLegend.vue'
import LiveabilityMethodFooter from './LiveabilityMethodFooter.vue'

const props = defineProps({
  year: {
    type: Number,
    required: true,
  },

  areas: {
    type: Object,
    default: null,
  },

  scores: {
    type: Array,
    default: () => [],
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
let hoverPopup = null

function getAreaCode(item) {
  return String(
    item?.sa2_code ??
    item?.asgs_code ??
    '',
  )
}

function getScoreCategory(score) {
  if (score >= 85) {
    return {
      label: 'Recommended',
      className: 'recommended',
    }
  }

  if (score >= 65) {
    return {
      label: 'High',
      className: 'high',
    }
  }

  if (score >= 40) {
    return {
      label: 'Medium',
      className: 'medium',
    }
  }

  return {
    label: 'Low',
    className: 'low',
  }
}

function formatScore(value) {
  const number = Number(value)

  if (!Number.isFinite(number)) {
    return '—'
  }

  return Number.isInteger(number)
    ? number
    : number.toFixed(1)
}

function buildScoredGeoJson() {
  if (!props.areas) return null

  const resultByAreaCode = new Map(
    props.scores.map((area) => [
      getAreaCode(area),
      area,
    ]),
  )

  return {
    ...props.areas,

    features: props.areas.features.map((feature) => {
      const areaCode = getAreaCode(
        feature.properties,
      )

      const result =
        resultByAreaCode.get(areaCode)

      const populationScore =
        result?.factor_scores?.population

      const housingScore =
        result?.factor_scores?.housing

      const climateScore =
        result?.factor_scores?.climate

      const liveabilityScore =
        result?.liveability_score

      const hasData =
        result !== undefined &&
        populationScore !== null &&
        populationScore !== undefined &&
        housingScore !== null &&
        housingScore !== undefined &&
        climateScore !== null &&
        climateScore !== undefined &&
        liveabilityScore !== null &&
        liveabilityScore !== undefined

      return {
        ...feature,

        properties: {
          ...feature.properties,

          areaCode,
          hasData,

          score:
            hasData
              ? Number(liveabilityScore)
              : null,

          populationScore:
            hasData
              ? Number(populationScore)
              : null,

          housingScore:
            hasData
              ? Number(housingScore)
              : null,

          climateScore:
            hasData
              ? Number(climateScore)
              : null,
        },
      }
    }),
  }
}

function getSelectedAreaCode() {
  return String(
    props.selectedArea?.areaCode ??
    props.selectedArea?.sa2Code ??
    props.selectedArea?.asgsCode ??
    props.selectedArea?.properties?.sa2_code ??
    props.selectedArea?.properties?.asgs_code ??
    '',
  )
}

function updateSelectedAreaHighlight() {
  if (
    !map ||
    !mapLoaded ||
    !map.getLayer('liveability-selected-outline')
  ) {
    return
  }

  map.setFilter(
    'liveability-selected-outline',
    [
      '==',
      ['get', 'areaCode'],
      getSelectedAreaCode(),
    ],
  )
}

function showHoverPopup(event) {
  const feature = event.features?.[0]

  if (!feature || !hoverPopup) return

  const properties =
    feature.properties || {}

  const name =
    properties.name ||
    'Selected area'

  const content =
    document.createElement('div')

  content.className = 'hover-card'

  // Title
  const title =
    document.createElement('div')

  title.className = 'hover-card-title'
  title.textContent = name

  // Year
  const year =
    document.createElement('div')

  year.className = 'hover-card-year'
  year.textContent =
    `Active year · ${props.year}`

  content.appendChild(title)
  content.appendChild(year)

  if (!properties.hasData) {
    const message =
      document.createElement('div')

    message.className =
      'hover-card-no-data'

    message.textContent =
      'Liveability data is unavailable for this area.'

    content.appendChild(message)

    hoverPopup
      .setLngLat(event.lngLat)
      .setDOMContent(content)
      .addTo(map)

    return
  }

  const populationScore =
    Number(properties.populationScore)

  const housingScore =
    Number(properties.housingScore)

  const climateScore =
    Number(properties.climateScore)

  const liveabilityScore =
    Number(properties.score)

  const category =
    getScoreCategory(liveabilityScore)

  const conditions =
    document.createElement('div')

  conditions.className =
    'hover-card-conditions'

  function createConditionRow(label, value) {
    const row =
      document.createElement('div')

    row.className = 'hover-card-row'

    const labelElement =
      document.createElement('span')

    labelElement.textContent = label

    const valueElement =
      document.createElement('strong')

    valueElement.textContent =
      formatScore(value)

    row.appendChild(labelElement)
    row.appendChild(valueElement)

    return row
  }

  conditions.appendChild(
    createConditionRow(
      'Population condition',
      populationScore,
    ),
  )

  conditions.appendChild(
    createConditionRow(
      'Housing condition',
      housingScore,
    ),
  )

  conditions.appendChild(
    createConditionRow(
      'Climate condition',
      climateScore,
    ),
  )

  // Divider
  const divider =
    document.createElement('div')

  divider.className =
    'hover-card-divider'

  // Overall score
  const total =
    document.createElement('div')

  total.className =
    `hover-card-total ${category.className}`

  const totalLabel =
    document.createElement('span')

  totalLabel.textContent =
    'Liveability Score'

  const totalValue =
    document.createElement('strong')

  totalValue.textContent =
    `${formatScore(liveabilityScore)} / 100 · ${category.label}`

  total.appendChild(totalLabel)
  total.appendChild(totalValue)

  content.appendChild(conditions)
  content.appendChild(divider)
  content.appendChild(total)

  hoverPopup
    .setLngLat(event.lngLat)
    .setDOMContent(content)
    .addTo(map)
}

function addAreaLayers() {
  if (
    !map ||
    !mapLoaded ||
    !props.areas
  ) {
    return
  }

  const geoJson =
    buildScoredGeoJson()

  if (!geoJson) return

  if (map.getSource('liveability-areas')) {
    map
      .getSource('liveability-areas')
      .setData(geoJson)

    updateSelectedAreaHighlight()
    return
  }

  map.addSource('liveability-areas', {
    type: 'geojson',
    data: geoJson,
  })

  // Area fill
  map.addLayer({
    id: 'liveability-fill',
    type: 'fill',
    source: 'liveability-areas',

    paint: {
      'fill-color': [
        'case',

        ['!', ['get', 'hasData']],
        '#d9e1e8',

        [
          'step',
          ['get', 'score'],

          '#b84a4a',

          40,
          '#d99a2b',

          65,
          '#2f8f7b',

          85,
          '#8b5cf6',
        ],
      ],

      'fill-opacity': [
        'case',

        ['!', ['get', 'hasData']],
        0.35,

        0.65,
      ],
    },
  })

  // Normal boundary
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

  // Hover boundary
  map.addLayer({
    id: 'liveability-hover-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: [
      '==',
      ['get', 'areaCode'],
      '',
    ],

    paint: {
      'line-color': [
        'case',

        ['!', ['get', 'hasData']],
        '#f4f7fa',

        [
          'step',
          ['get', 'score'],

          '#b84a4a',

          40,
          '#d99a2b',

          65,
          '#2f8f7b',

          85,
          '#8b5cf6',
        ],
      ],

      'line-width': 3,
      'line-opacity': 1,
    },
  })

  // Selected boundary
  map.addLayer({
    id: 'liveability-selected-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: [
      '==',
      ['get', 'areaCode'],
      '',
    ],

    paint: {
      'line-color': '#ffffff',
      'line-width': 3,
      'line-opacity': 1,
    },
  })

  map.on(
    'mouseenter',
    'liveability-fill',
    () => {
      map.getCanvas().style.cursor =
        'pointer'
    },
  )

  map.on(
    'mousemove',
    'liveability-fill',
    (event) => {
      const feature =
        event.features?.[0]

      if (feature) {
        map.setFilter(
          'liveability-hover-outline',
          [
            '==',
            ['get', 'areaCode'],
            String(
              feature.properties?.areaCode ||
              '',
            ),
          ],
        )
      }

      showHoverPopup(event)
    },
  )

  map.on(
    'mouseleave',
    'liveability-fill',
    () => {
      map.getCanvas().style.cursor = ''

      map.setFilter(
        'liveability-hover-outline',
        [
          '==',
          ['get', 'areaCode'],
          '',
        ],
      )

      if (hoverPopup) {
        hoverPopup.remove()
      }
    },
  )

  map.on(
    'click',
    'liveability-fill',
    (event) => {
      const feature =
        event.features?.[0]

      if (!feature) return

      const properties =
        feature.properties || {}

      if (!properties.hasData) {
        return
      }

      const clickedAreaCode =
        String(properties.areaCode || '')

      if (
        clickedAreaCode &&
        clickedAreaCode === getSelectedAreaCode()
      ) {
        emit('area-selected', null)
        return
      }

      emit('area-selected', {
        id:
          properties.area_id ??
          feature.id,

        areaCode:
          clickedAreaCode,

        sa2Code:
          properties.sa2_code,

        asgsCode:
          properties.asgs_code,

        name:
          properties.name ||
          'Selected area',

        score:
          Number(properties.score),

        properties,
      })
    },
  )

  updateSelectedAreaHighlight()
}

onMounted(() => {
  const accessToken =
    import.meta.env.VITE_MAPBOX_TOKEN

  if (!accessToken) {
    console.error(
      'Mapbox access token is missing.',
    )
    return
  }

  mapboxgl.accessToken = accessToken

  map = new mapboxgl.Map({
    container: mapContainer.value,

    style:
      'mapbox://styles/mapbox/dark-v11',

    center: [144.9631, -37.8136],
    zoom: 8.5,

    minZoom: 7,
    maxZoom: 16,
  })

  hoverPopup =
    new mapboxgl.Popup({
      closeButton: false,
      closeOnClick: false,
      offset: 10,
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
  [
    () => props.areas,
    () => props.scores,
  ],
  () => {
    addAreaLayers()
  },
  {
    deep: true,
  },
)

watch(
  () => props.selectedArea,
  () => {
    updateSelectedAreaHighlight()
  },
  {
    deep: true,
  },
)

onUnmounted(() => {
  if (hoverPopup) {
    hoverPopup.remove()
    hoverPopup = null
  }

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

    <div
      ref="mapContainer"
      class="map-container"
      aria-label="Interactive Melbourne liveability map"
    />
    <LiveabilityMethodFooter />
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

@media (max-width: 900px) {
  .map-container {
    height: 62vh;
    min-height: 420px;
  }

  .map-panel {
    position: static;
  }
}

/* Hover card */

:global(.mapboxgl-popup-content) {
  min-width: 220px;
  padding: 14px 16px;

  border: 1px solid var(--color-border);
  border-radius: 8px;

  background: #0b1d2b;
  color: var(--color-text);

  box-shadow:
    0 8px 22px rgba(0, 0, 0, 0.35);
}

:global(.mapboxgl-popup-tip) {
  border-top-color: #0b1d2b !important;
}

:global(.hover-card) {
  width: 100%;
}

:global(.hover-card-title) {
  margin-bottom: 3px;

  color: var(--color-text);

  font-family: var(--font-display);
  font-size: 18px;
  font-weight: 700;
  line-height: 1.2;
}

:global(.hover-card-year) {
  margin-bottom: 13px;

  color: var(--color-text-secondary);

  font-size: 9px;
  font-weight: 600;
}

:global(.hover-card-no-data) {
  color: var(--color-text-secondary);

  font-size: 10px;
  line-height: 1.5;
}

:global(.hover-card-conditions) {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

:global(.hover-card-row) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 22px;

  color: var(--color-text-secondary);
  font-size: 10px;
}

:global(.hover-card-row strong) {
  color: var(--color-text);

  font-size: 10px;
  font-weight: 700;
}

:global(.hover-card-divider) {
  height: 1px;

  margin: 12px 0;

  background: var(--color-border);
}

:global(.hover-card-total) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 18px;

  font-size: 10px;
  font-weight: 700;
}

:global(.hover-card-total span),
:global(.hover-card-total strong) {
  color: inherit;
}

:global(.hover-card-total strong) {
  font-size: 11px;
  font-weight: 700;
  white-space: nowrap;
}

/* Score categories */

:global(.hover-card-total.low) {
  color: #b84a4a;
}

:global(.hover-card-total.medium) {
  color: #d99a2b;
}

:global(.hover-card-total.high) {
  color: #2f8f7b;
}

:global(.hover-card-total.recommended) {
  color: #8b5cf6;
}
</style>
