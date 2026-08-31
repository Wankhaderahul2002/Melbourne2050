const API_BASE_URL = import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, '')
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1'
const API_ROOT = `${API_BASE_URL}/${API_VERSION}`

async function request(endpoint, options = {}) {
  try {
    const response = await fetch(`${API_ROOT}${endpoint}`, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    })

    let data = null

    try {
      data = await response.json()
    } catch {
      data = null
    }

    if (!response.ok) {
      const error = new Error(
        data?.error?.message || `Request failed with status ${response.status}`,
      )

      error.status = response.status
      error.data = data

      throw error
    }

    return data
  } catch (error) {
    console.error('API request failed:', {
      endpoint,
      message: error.message,
      status: error.status,
    })

    throw error
  }
}

export function get(endpoint) {
  return request(endpoint)
}

export function post(endpoint, body) {
  return request(endpoint, {
    method: 'POST',
    body: JSON.stringify(body),
  })
}

export default {
  get,
  post,
  request,
}
