import api from './api'

export async function getAboutInfo() {
  return api.get('/about/')
}
