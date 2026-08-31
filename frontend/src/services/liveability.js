import api from './api'

export async function getLiveabilityConfig() {
  return api.get('/liveability/config/')
}

export async function getLiveabilityAreas() {
  return api.get('/liveability/areas/')
}

export async function calculateLiveability({
  year,
  population,
  housing,
  climate,
}) {
  return api.post('/liveability/calculate/', {
    year,
    weights: {
      population,
      housing,
      climate,
    },
  })
}
