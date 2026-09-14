import api from './api'

export async function getLiveabilityConfig() {
  return api.get('/liveability/config/')
}

export async function getLiveabilityAreas() {
  return api.get('/liveability/areas/')
}

export async function getLiveabilityScores() {
  return api.get('/liveability/scores/')
}

export async function getLiveabilityInfo() {
  return api.get('/liveability/info/')
}
