import api from './api'

export async function getHomeContent() {
  return api.get('/home/')
}
