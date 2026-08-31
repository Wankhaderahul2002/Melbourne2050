import api from './api'

export async function getLiveabilityAreas({
  year,
  population,
  housing,
  climate,
}) {
  return api.get(
    `/liveability/areas/?year=${year}&population=${population}&housing=${housing}&climate=${climate}`,
  )
}
