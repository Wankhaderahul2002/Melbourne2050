<script setup>
import { onMounted, onUnmounted, ref, watch } from 'vue'
import mapboxgl from 'mapbox-gl'
import 'mapbox-gl/dist/mapbox-gl.css'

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

  resultBands: {
    type: Array,
    default: () => [],
  },

  excludedAreaCodes: {
    type: Array,
    default: () => [],
  },

  selectedArea: {
    type: Object,
    default: null,
  },

  compareAreaA: {
    type: Object,
    default: null,
  },

  compareAreaB: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['area-selected'])

const mapContainer = ref(null)

let map = null
let mapLoaded = false
let hoverPopup = null
let resizeObserver = null

let compareMarkerA = null
let compareMarkerB = null

const FACTORS = [
  {
    key: 'population',
    label: 'Population',
  },
  {
    key: 'housing',
    label: 'Housing',
  },
  {
    key: 'environment',
    label: 'Environment',
  },
  {
    key: 'green_space',
    label: 'Green Space',
  },
  {
    key: 'education',
    label: 'Education',
  },
  {
    key: 'healthcare',
    label: 'Healthcare',
  },
  {
    key: 'transport',
    label: 'Public Transport',
  },
]

const BAND_COLOURS = [
  '#d96b6b',
  '#e1ad4f',
  '#4b9b82',
]

const NO_DATA_COLOUR =
  '#9aa39f'

const EXCLUDED_COLOUR =
  '#e3e7e5'

/* =========================================================
   HELPERS
========================================================= */

function getAreaCode(item) {
  return String(
    item?.sa2_code
    ?? item?.sa2Code
    ?? item?.areaCode
    ?? item?.properties?.sa2_code
    ?? item?.properties?.asgs_code
    ?? item?.id
    ?? '',
  )
}

function getSelectedAreaCode() {
  return getAreaCode(props.selectedArea)
}

function getCompareAreaACode() {
  return getAreaCode(props.compareAreaA)
}

function getCompareAreaBCode() {
  return getAreaCode(props.compareAreaB)
}

function formatScore(value) {
  if (value === null || value === undefined || value === '') {
    return 'No Data'
  }

  const number = Number(value)

  if (!Number.isFinite(number)) {
    return 'No Data'
  }

  return Number.isInteger(number) ? String(number) : number.toFixed(1)
}

function getBandColour(index, total) {
  if (total <= 1) {
    return BAND_COLOURS[BAND_COLOURS.length - 1]
  }

  if (total === 2) {
    return index === 0 ? BAND_COLOURS[0] : BAND_COLOURS[BAND_COLOURS.length - 1]
  }

  if (total === 3) {
    return BAND_COLOURS[index]
  }

  const colourIndex = Math.round((index / (total - 1)) * (BAND_COLOURS.length - 1))

  return BAND_COLOURS[Math.min(colourIndex, BAND_COLOURS.length - 1)]
}

function buildCategoryColourExpression() {
  const bands = Array.isArray(props.resultBands)
    ? props.resultBands.filter((band) => band?.key !== null && band?.key !== undefined && String(band.key,).length > 0)
    : []

  if (bands.length === 0) {
    return NO_DATA_COLOUR
  }

  const expression = [
    'match', ['get', 'scoreCategory']
  ]

  bands.forEach(
    (band, index) => {
      expression.push(String(band.key), getBandColour(index, bands.length))
    },
  )

  expression.push(
    NO_DATA_COLOUR,
  )

  return expression
}

function buildFillColourExpression() {
  return [
    'case',
    ['get', 'isFilteredOut'],
    EXCLUDED_COLOUR,
    ['!', ['get', 'hasData']],
    NO_DATA_COLOUR,
    buildCategoryColourExpression(),
  ]
}

/* =========================================================
   BUILD SCORED GEOJSON
========================================================= */

function buildScoredGeoJson() {
  if (!props.areas?.features) {
    return null
  }

  const scoreByCode = new Map(
    props.scores.map((area) => [
      getAreaCode(area),
      area,
    ]),
  )

  const excludedCodes =
    new Set(props.excludedAreaCodes.map(String))

  return {
    ...props.areas,

    features: props.areas.features.map((feature) => {
      const sa2Code = getAreaCode(feature)

      const isFilteredOut = excludedCodes.has(sa2Code)

      const result =
        scoreByCode.get(sa2Code)

      const liveabilityScore =
        result?.liveability_score

      const hasData =
        liveabilityScore !== null &&
        liveabilityScore !== undefined && Number.isFinite(Number(liveabilityScore),)

      const scoreCategory = hasData ? String(result?.category ?? '') : 'no_data'
      const categoryLabel = hasData ? String(result?.category_label ?? '') : 'No Data'

      const displayCategory = isFilteredOut ? 'excluded' : scoreCategory

      const factorMatches = {}

      const activeFactors = Array.isArray(result?.active_factors) ? result.active_factors : []

      for (const factor of FACTORS) {
        const value = result?.factor_matches?.[factor.key] ?? result?.factor_scores?.[factor.key]

        factorMatches[factor.key] = value === null || value === undefined ? null : Number(value)
      }

      return {
        ...feature,

        properties: {
          ...feature.properties,

          sa2_code: sa2Code,
          isFilteredOut,
          hasData,

          score: hasData
            ? Number(liveabilityScore,)
            : null,

          category: displayCategory,
          scoreCategory,
          categoryLabel,

          isRecommended: Boolean(result?.is_recommended,),

          rank: result?.rank ?? null,

          populationMatch: factorMatches.population,
          housingMatch: factorMatches.housing,
          environmentMatch: factorMatches.environment,
          greenSpaceMatch: factorMatches.green_space,
          educationMatch: factorMatches.education,
          healthcareMatch: factorMatches.healthcare,
          transportMatch: factorMatches.transport,

          populationActive: activeFactors.includes('population'),
          housingActive: activeFactors.includes('housing'),
          environmentActive: activeFactors.includes('environment'),
          greenSpaceActive: activeFactors.includes('green_space'),
          educationActive: activeFactors.includes('education'),
          healthcareActive: activeFactors.includes('healthcare'),
          transportActive: activeFactors.includes('transport'),
        },
      }
    }),
  }
}

/* =========================================================
   AREA HIGHLIGHTS
========================================================= */

function setAreaLayerFilter(layerId, areaCode,) {
  if (!map || !mapLoaded || !map.getLayer(layerId)) {
    return
  }

  map.setFilter(layerId, ['==', ['get', 'sa2_code'], areaCode || ''])
}

function updateSelectedAreaHighlight() {
  setAreaLayerFilter('liveability-selected-outline', getSelectedAreaCode())
}

function updateCompareAreaHighlights() {
  setAreaLayerFilter('liveability-compare-a-outline', getCompareAreaACode())
  setAreaLayerFilter('liveability-compare-b-outline', getCompareAreaBCode())
}

/* =========================================================
   AREA GEOMETRY
========================================================= */

function addCoordinatesToBounds(coordinates, bounds) {
  if (!Array.isArray(coordinates)) {
    return
  }

  if (coordinates.length >= 2 && typeof coordinates[0] === 'number' && typeof coordinates[1] === 'number') {
    bounds.extend([coordinates[0], coordinates[1]])
    return
  }

  for (const coordinate of coordinates) {
    addCoordinatesToBounds(coordinate, bounds)
  }
}

function getAreaFeature(sa2Code) {
  if (!sa2Code || !props.areas?.features) {
    return null
  }

  return (
    props.areas.features.find((item) =>
      getAreaCode(item) === String(sa2Code)) ?? null
  )
}


function getAreaBounds(sa2Code) {
  const feature = getAreaFeature(sa2Code)

  if (!feature?.geometry) {
    return null
  }

  const bounds = new mapboxgl.LngLatBounds()

  addCoordinatesToBounds(feature.geometry.coordinates, bounds)

  if (bounds.isEmpty()) {
    return null
  }

  return bounds
}


function getAreaCentre(sa2Code) {
  const bounds = getAreaBounds(sa2Code)
  if (!bounds) {
    return null
  }

  return bounds.getCenter()
}

function createCompareMarkerElement(label, type, areaName) {
  const element = document.createElement('div')
  element.className = `compare-map-marker compare-map-marker--${type}`
  element.textContent = label
  element.setAttribute('aria-label', `${label}: ${areaName}`)
  element.title = `${label} · ${areaName}`

  return element
}


function removeCompareMarkers() {
  compareMarkerA?.remove()
  compareMarkerB?.remove()

  compareMarkerA = null
  compareMarkerB = null
}


function updateCompareMarkers() {
  if (!map || !mapLoaded) {
    return
  }

  removeCompareMarkers()
  const areaACode = getCompareAreaACode()
  const areaBCode = getCompareAreaBCode()

  if (areaACode) {
    const centre = getAreaCentre(areaACode)

    if (centre) {
      const element = createCompareMarkerElement('A', 'a', props.compareAreaA?.name ?? 'Area A')

      compareMarkerA = new mapboxgl.Marker({ element, anchor: 'center', })
        .setLngLat(centre)
        .addTo(map)
    }
  }

  if (areaBCode) {
    const centre = getAreaCentre(areaBCode)

    if (centre) {
      const element = createCompareMarkerElement('B', 'b', props.compareAreaB?.name ?? 'Area B')

      compareMarkerB =
        new mapboxgl.Marker({ element, anchor: 'center' })
          .setLngLat(centre)
          .addTo(map)
    }
  }
}

/* =========================================================
   MAP FOCUS
========================================================= */

function getFocusPadding() {
  if (window.innerWidth > 800) {
    return {
      top: 100,
      right: 470,
      bottom: 90,
      left: 440,
    }
  }

  return {
    top: 150,
    right: 35,
    bottom: 100,
    left: 35,
  }
}

function focusSelectedArea(sa2Code) {
  if (!map || !mapLoaded || !sa2Code) {
    return
  }

  const bounds = getAreaBounds(sa2Code)
  if (!bounds) {
    return
  }

  hoverPopup?.remove()

  map.fitBounds(bounds,
    {
      padding: getFocusPadding(),
      maxZoom: 13,
      duration: 850,
      essential: true,
    },
  )
}

function resetMapView() {
  if (!map || !mapLoaded) {
    return
  }

  hoverPopup?.remove()

  map.easeTo({
    center: [
      144.9631,
      -37.8136,
    ],

    zoom: 8.5,
    duration: 850,
    essential: true,
  })
}

/* =========================================================
   HOVER HELPERS
========================================================= */

function createRow(label, value) {
  const row = document.createElement('div')

  row.className = 'hover-card-row'

  const labelElement = document.createElement('span')

  labelElement.textContent = label

  const valueElement = document.createElement('strong')

  valueElement.textContent = formatScore(value)

  row.appendChild(labelElement)
  row.appendChild(valueElement)

  return row
}

function getFactorMatchProperty(key) {
  const properties = {
    population: 'populationMatch',
    housing: 'housingMatch',
    environment: 'environmentMatch',
    green_space: 'greenSpaceMatch',
    education: 'educationMatch',
    healthcare: 'healthcareMatch',
    transport: 'transportMatch',
  }

  return properties[key]
}

function getFactorActiveProperty(key) {
  const properties = {
    population: 'populationActive',
    housing: 'housingActive',
    environment: 'environmentActive',
    green_space: 'greenSpaceActive',
    education: 'educationActive',
    healthcare: 'healthcareActive',
    transport: 'transportActive',
  }

  return properties[key]
}

/* =========================================================
   HOVER POPUP
========================================================= */

function showHoverPopup(event) {
  const feature = event.features?.[0]

  if (!feature || !hoverPopup) {
    return
  }

  const properties =
    feature.properties ?? {}

  const content =
    document.createElement('div')

  content.className = 'hover-card'

  /* HEADER */

  const header = document.createElement('div')

  header.className = 'hover-card-header'

  const title =
    document.createElement('div')

  title.className = 'hover-card-title'

  title.textContent = properties.name ?? 'Greater Melbourne area'

  header.appendChild(title)

  if (properties.isRecommended) {
    const recommended = document.createElement('span')

    recommended.className = 'hover-card-recommended'

    recommended.textContent = properties.rank ? `Recommended #${properties.rank}` : 'Recommended'

    header.appendChild(recommended)
  }

  content.appendChild(header)

  /* YEAR */

  const year =
    document.createElement('div')

  year.className = 'hover-card-year'
  year.textContent =
    props.year === 2026 ? 'Current conditions · 2026' : `Projection · ${props.year}`

  content.appendChild(year)

  /* EXCLUDED */

  if (properties.isFilteredOut) {
    const state = document.createElement('div')
    state.className = 'hover-card-filtered'

    const stateTitle = document.createElement('strong')
    stateTitle.textContent = 'Outside your limits'
    const stateText = document.createElement('span')
    stateText.textContent = 'This area does not meet your current Find My Fit limits. It is not included in your ranking.'

    state.appendChild(stateTitle)
    state.appendChild(stateText)
    content.appendChild(state)
  }

  /* GENUINE NO DATA */

  if (!properties.hasData) {
    const noData =
      document.createElement('div')

    noData.className =
      'hover-card-no-data'

    const noDataTitle = document.createElement('strong')
    noDataTitle.textContent = 'No Data'
    const noDataText = document.createElement('span')

    noDataText.textContent = 'A personalised result cannot be calculated because required data is unavailable for this area.'
    noData.appendChild(noDataTitle)
    noData.appendChild(noDataText)

    content.appendChild(noData)

    hoverPopup
      .setLngLat(event.lngLat)
      .setDOMContent(content)
      .addTo(map)

    return
  }

  /* FACTOR MATCHES */

  const conditionsLabel = document.createElement('div')

  conditionsLabel.className = 'hover-card-section-label'

  conditionsLabel.textContent = 'Your factor matches'

  content.appendChild(conditionsLabel)

  const conditions =
    document.createElement('div')

  conditions.className =
    'hover-card-conditions'

  for (const factor of FACTORS) {
    const activeProperty = getFactorActiveProperty(factor.key)

    if (!properties[activeProperty]) {
      continue
    }

    const matchProperty = getFactorMatchProperty(factor.key)

    conditions.appendChild(createRow(factor.label, properties[matchProperty]))
  }

  content.appendChild(conditions)

  /* DIVIDER */

  const divider =
    document.createElement('div')

  divider.className =
    'hover-card-divider'

  content.appendChild(divider)

  /* OVERALL RESULT */

  const total = document.createElement('div')

  total.className = 'hover-card-total'

  const bandIndex =
    props.resultBands.findIndex((band) => String(band?.key) === String(properties.scoreCategory))

  if (bandIndex !== -1) {
    total.style.color = getBandColour(bandIndex, props.resultBands.length)
  }

  const totalLabel =
    document.createElement('span')

  totalLabel.textContent =
    properties.isFilteredOut ? 'Your liveability · Not ranked' : 'Your liveability'

  const totalValue =
    document.createElement('strong')

  totalValue.textContent =
    properties.categoryLabel
      ? `${formatScore(properties.score)} / 100 · ${properties.categoryLabel}`
      : `${formatScore(properties.score)} / 100`

  total.appendChild(totalLabel)
  total.appendChild(totalValue)

  content.appendChild(total)

  hoverPopup
    .setLngLat(event.lngLat)
    .setDOMContent(content)
    .addTo(map)
}

/* =========================================================
   MAP LAYERS
========================================================= */

function updateFillPaint() {
  if (!map || !mapLoaded || !map.getLayer('liveability-fill')) {
    return
  }

  map.setPaintProperty(
    'liveability-fill',
    'fill-color',
    buildFillColourExpression(),
  )
}

function addAreaLayers() {
  if (!map || !mapLoaded || !props.areas) {
    return
  }

  const geoJson =
    buildScoredGeoJson()

  if (!geoJson) {
    return
  }

  const existingSource = map.getSource('liveability-areas')

  if (existingSource) {
    existingSource.setData(geoJson)

    updateFillPaint()
    updateSelectedAreaHighlight()
    updateCompareAreaHighlights()
    updateCompareMarkers()

    return
  }

  map.addSource('liveability-areas', {
    type: 'geojson',
    data: geoJson,
  })

  /* SCORE FILL */

  map.addLayer({
    id: 'liveability-fill',
    type: 'fill',
    source: 'liveability-areas',

    paint: {
      'fill-color': buildFillColourExpression(),

      'fill-opacity': [
        'case',

        /* Excluded */
        [
          'get',
          'isFilteredOut',
        ],
        0.38,

        /* No Data */
        [
          '!',
          [
            'get',
            'hasData',
          ],
        ],
        0.58,

        /* Scored */
        0.62,
      ],
    },
  })

  /* NORMAL BOUNDARY */

  map.addLayer({
    id: 'liveability-outline',
    type: 'line',

    source: 'liveability-areas',

    paint: {
      'line-color': '#ffffff',
      'line-width': 0.7,
      'line-opacity': 0.8,
    },
  })

  /* NO DATA OUTLINE */

  map.addLayer({
    id: 'liveability-no-data-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: [
      'all',
      [
        '==',
        ['get', 'hasData'],
        false,
      ],
      [
        '==',
        ['get', 'isFilteredOut'],
        false,
      ],
    ],

    paint: {
      'line-color': '#69736f',
      'line-width': 1.2,
      'line-opacity': 0.75,
      'line-dasharray': [2, 1.5,],
    },
  })

  /* RECOMMENDED OUTLINE */

  map.addLayer({
    id: 'liveability-recommended-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: [
      '==',
      ['get', 'isRecommended'],
      true,
    ],

    paint: {
      'line-color':
        '#7c5ce7',

      'line-width':
        2.5,

      'line-opacity':
        1,
    },
  })

  /* HOVER OUTLINE */

  map.addLayer({
    id: 'liveability-hover-outline',

    type: 'line',

    source: 'liveability-areas',

    filter: [
      '==',
      ['get', 'sa2_code'],
      '',
    ],

    paint: {
      'line-color': '#173f3a',

      'line-width': 2.5,

      'line-opacity': 1,
    },
  })

  /* SELECTED AREA */

  map.addLayer({
    id: 'liveability-selected-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: [
      '==',
      ['get', 'sa2_code'],
      '',
    ],

    paint: {
      'line-color': '#0c312d',
      'line-width': 4,
      'line-opacity': 1,
    },
  })

  /* COMPARE AREA A */

  map.addLayer({
    id: 'liveability-compare-a-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: ['==', ['get', 'sa2_code'], ''],

    paint: {
      'line-color': '#1a6459',
      'line-width': 5,
      'line-opacity': 1,
    },
  })


  /* COMPARE AREA B */

  map.addLayer({
    id: 'liveability-compare-b-outline',
    type: 'line',
    source: 'liveability-areas',

    filter: ['==', ['get', 'sa2_code'], ''],

    paint: {
      'line-color': '#55778c',
      'line-width': 5,
      'line-opacity': 1,
      'line-dasharray': [1.3, 0.8],
    },
  })

  /* HOVER */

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

      if (!feature) {
        return
      }

      map.setFilter(
        'liveability-hover-outline',
        [
          '==',

          ['get', 'sa2_code'],

          String(
            feature.properties?.sa2_code ?? '',
          ),
        ],
      )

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
          ['get', 'sa2_code'],
          '',
        ],
      )

      hoverPopup?.remove()
    },
  )

  /* AREA CLICK */

  map.on(
    'click',
    'liveability-fill',
    (event) => {
      const feature =
        event.features?.[0]

      if (!feature) {
        return
      }

      const properties = feature.properties ?? {}

      const sa2Code = String(properties.sa2_code ?? '')

      if (!sa2Code) {
        return
      }

      focusSelectedArea(sa2Code)

      emit('area-selected', {
        sa2_code:
          sa2Code,

        sa2Code,

        name:
          properties.name ??
          'Selected area',

        liveability_score:
          properties.hasData ? Number(properties.score) : null,

        score:
          properties.hasData ? Number(properties.score) : null,

        category: properties.scoreCategory,
        category_label: properties.categoryLabel,

        has_data: Boolean(properties.hasData),
        is_filtered_out: Boolean(properties.isFilteredOut),

        rank: properties.rank ?? null,

        is_recommended: Boolean(properties.isRecommended),

        factor_matches: {
          population: properties.populationMatch,
          housing: properties.housingMatch,
          environment: properties.environmentMatch,
          green_space: properties.greenSpaceMatch,
          education: properties.educationMatch,
          healthcare: properties.healthcareMatch,
          transport: properties.transportMatch,
        },

        factor_scores: {
          population: properties.populationMatch,
          housing: properties.housingMatch,
          environment: properties.environmentMatch,
          green_space: properties.greenSpaceMatch,
          education: properties.educationMatch,
          healthcare: properties.healthcareMatch,
          transport: properties.transportMatch,
        },

        properties,
      })
    },
  )

  updateSelectedAreaHighlight()
  updateCompareAreaHighlights()
  updateCompareMarkers()
}

/* =========================================================
   MAP INITIALISATION
========================================================= */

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
      'mapbox://styles/mapbox/light-v11',

    center: [144.9631, -37.8136],
    zoom: 8.5,

    minZoom: 7,
    maxZoom: 16,
  })

  if (mapContainer.value && typeof ResizeObserver !== 'undefined') {
    resizeObserver = new ResizeObserver(() => { map?.resize() })

    resizeObserver.observe(mapContainer.value)
  }

  hoverPopup =
    new mapboxgl.Popup({
      closeButton: false,
      closeOnClick: false,
      offset: 10,
    })

  map.addControl(
    new mapboxgl.NavigationControl(),
    'bottom-right',
  )

  map.on('load', () => {
    mapLoaded = true
    addAreaLayers()

    const selectedCode = getSelectedAreaCode()

    if (selectedCode) {
      focusSelectedArea(selectedCode)
    }
  })
})

/* =========================================================
   DATA WATCHER
========================================================= */

watch(
  [
    () => props.areas,
    () => props.scores,
    () => props.resultBands,
    () => props.excludedAreaCodes,
  ],

  () => {
    addAreaLayers()
  },
  {
    deep: true,
  },
)

/* =========================================================
   SELECTED AREA WATCHER
========================================================= */

watch(
  () =>
    getSelectedAreaCode(),

  (newCode, oldCode) => {
    updateSelectedAreaHighlight()

    if (!newCode && oldCode) {
      resetMapView()
      return
    }

    if (!newCode || newCode === oldCode) {
      return
    }

    focusSelectedArea(newCode)
  },
)

/* =========================================================
   COMPARE WATCHER
========================================================= */

watch(
  [
    () => getCompareAreaACode(),
    () => getCompareAreaBCode(),
  ],

  () => {
    updateCompareAreaHighlights()
    updateCompareMarkers()
  },
)

/* =========================================================
   CLEANUP
========================================================= */

onUnmounted(() => {
  hoverPopup?.remove()
  hoverPopup = null
  removeCompareMarkers()
  resizeObserver?.disconnect()
  resizeObserver = null
  map?.remove()

  map = null
  mapLoaded = false
})
</script>

<template>
  <div class="liveability-map">
    <div ref="mapContainer" class="map-container" aria-label="Interactive Greater Melbourne liveability map" />
  </div>
</template>

<style scoped>
.liveability-map {
  width: 100%;
  height: 100%;
  min-width: 0;
  min-height: 0;
}

.map-container {
  width: 100%;
  height: 100%;
  min-height: 0;
  background: #eef3f0;
}

:global(.mapboxgl-map) {
  font-family: var(--font-body);
}

/* =========================================================
   COMPARE MARKERS
========================================================= */

:global(.compare-map-marker) {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border: 3px solid #ffffff;
  border-radius: 50%;
  color: #ffffff;
  font-family: var(--font-body);
  font-size: 11px;
  font-weight: 800;
  line-height: 1;

  box-shadow: 0 3px 10px rgba(20, 55, 48, 0.28);
  pointer-events: none;
  user-select: none;
}

:global(.compare-map-marker--a) {
  background: #1a6459;
}

:global(.compare-map-marker--b) {
  background: #55778c;
}

/* =========================================================
   HOVER CARD
========================================================= */

:global(.mapboxgl-popup-content) {
  min-width: 260px;
  padding: 16px;

  border: 1px solid var(--color-border);

  border-radius: 12px;
  background: #ffffff;
  color: var(--color-text);
  box-shadow:
    0 12px 32px rgba(20, 55, 48, 0.16);
}

:global(.mapboxgl-popup-tip) {
  border-top-color: #ffffff !important;
}

:global(.hover-card) {
  width: 100%;
}

:global(.hover-card-header) {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
}

:global(.hover-card-title) {
  color: var(--color-text);
  font-size: 15px;
  font-weight: 700;
  line-height: 1.3;
}

:global(.hover-card-recommended) {
  flex-shrink: 0;
  padding: 4px 7px;
  border-radius: 999px;

  background: #f0ecff;

  color: #6544ce;

  font-size: 9px;
  font-weight: 700;
}

:global(.hover-card-year) {
  margin-top: 3px;
  margin-bottom: 14px;

  color: var(--color-text-secondary);

  font-size: 10px;
  font-weight: 500;
}

/* =========================================================
   NO DATA / EXCLUDED
========================================================= */

:global(.hover-card-no-data),
:global(.hover-card-filtered) {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 10px;
  border-radius: 8px;
  font-size: 10px;
  line-height: 1.5;
}

:global(.hover-card-no-data) {
  border:
    1px solid #cbcfcf;
  background: #e7e9e8;
  color: #545d59;
}

:global(.hover-card-filtered) {
  margin-bottom: 12px;
  border:
    1px solid #e2e6e4;
  background: #f6f8f7;
  color: #747d79;
}

:global(.hover-card-no-data strong),
:global(.hover-card-filtered strong) {
  font-size: 10px;
  font-weight: 750;
}

:global(.hover-card-no-data span),
:global(.hover-card-filtered span) {
  font-size: 9px;
}

/* =========================================================
   FACTOR MATCHES
========================================================= */

:global(.hover-card-section-label) {
  margin-bottom: 7px;
  color:
    var(--color-text-secondary);
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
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
  gap: 20px;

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

/* =========================================================
   OVERALL SCORE
========================================================= */

:global(.hover-card-total) {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  color: var(--color-text);
  font-size: 10px;
  font-weight: 700;
}

:global(.hover-card-total strong) {
  font-size: 11px;
  white-space: nowrap;
}

/* =========================================================
   MAPBOX CONTROLS
========================================================= */

:global(.mapboxgl-ctrl-group) {
  overflow: hidden;

  border: 1px solid rgba(23, 63, 58, 0.12);

  border-radius: 10px;

  box-shadow: 0 4px 18px rgba(20, 55, 48, 0.12);
}

/* =========================================================
   MOBILE
========================================================= */

@media (max-width: 700px) {
  .map-container {
    min-height: 520px;
  }

  :global(.mapboxgl-popup-content) {
    min-width: 220px;
  }

  :global(.compare-map-marker) {
    width: 27px;
    height: 27px;
    font-size: 10px;
  }
}
</style>
