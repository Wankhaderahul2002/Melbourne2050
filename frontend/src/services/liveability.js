import api from './api'

export async function getLiveabilityConfig() {
  return api.get('/liveability/config/')
}

export async function getLiveabilityAreas() {
  return api.get('/liveability/areas/')
}

export async function getLiveabilityPositions() {
  return api.get('/liveability/positions/')
}

export async function getLiveabilityInfo() {
  return api.get('/liveability/info/')
}

export async function getLiveabilityDetail(sa2Code,year) {
  const params = new URLSearchParams({
    sa2_code: sa2Code,
    year: String(year),
  })

  return api.get(`/liveability/detail/?${params.toString()}`)
}
