import api from './api'

export async function sendAIMessage(message, context = null) {
  const trimmedMessage = message?.trim()

  if (!trimmedMessage) {
    throw new Error('Message is required.')
  }

  const payload = {
    message: trimmedMessage,
  }

  if (context !== null && context !== undefined) {
    payload.context = context
  }

  return api.request('/ai/chat/', {
    method: 'POST',
    credentials: 'include',
    body: JSON.stringify(payload),
  })
}
