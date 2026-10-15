<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { sendAIMessage } from '@/services/aiAssistantApi'

const STORAGE_KEY = 'melbourne-liveability-ai-assistant-v1'

const initialAssistantMessage =
  'Hi, I’m your Melbourne guide. I can help you use the map, explore areas and understand your personalised results. What would you like to know?'

const props = defineProps({
  year: {
    type: Number,
    required: true,
  },
  factorCount: {
    type: Number,
    default: 0,
  },
  context: {
    type: Object,
    default: null,
  },
})

const emit = defineEmits(['close', 'open-change', 'ui-actions', 'new-chat'])

/* SESSION STORAGE */

function getInitialMessages() {
  return [
    {
      id: 1,
      role: 'assistant',
      text: initialAssistantMessage,
    },
  ]
}

function loadAssistantState() {
  if (typeof window === 'undefined') {
    return null
  }

  try {
    const storedValue = window.sessionStorage.getItem(STORAGE_KEY)

    if (!storedValue) {
      return null
    }

    const parsed = JSON.parse(storedValue)

    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      return null
    }

    return parsed
  } catch (error) {
    console.warn('Unable to restore AI Assistant state:', error)
    return null
  }
}

function normaliseStoredMessages(value) {
  if (!Array.isArray(value) || value.length === 0) {
    return getInitialMessages()
  }

  const validMessages = value
    .filter(
      (item) =>
        item &&
        ['assistant', 'user'].includes(item.role) &&
        typeof item.text === 'string',
    )
    .map((item, index) => ({
      id: Number.isFinite(Number(item.id)) ? Number(item.id) : index + 1,
      role: item.role,
      text: item.text,
    }))

  if (validMessages.length === 0) {
    return getInitialMessages()
  }

  return validMessages
}

const storedState = loadAssistantState()

const isOpen = ref(storedState?.isOpen === true)

const isMinimised = ref(
  storedState?.isOpen === true && storedState?.isMinimised === true,
)

const message = ref(
  typeof storedState?.draft === 'string' ? storedState.draft : '',
)

const isSending = ref(false)
const errorMessage = ref('')

const messages = ref(normaliseStoredMessages(storedState?.messages))

let nextMessageId =
  Math.max(0, ...messages.value.map((item) => Number(item.id) || 0)) + 1

function saveAssistantState() {
  if (typeof window === 'undefined') {
    return
  }

  try {
    window.sessionStorage.setItem(
      STORAGE_KEY,
      JSON.stringify({
        isOpen: isOpen.value,
        isMinimised: isMinimised.value,
        draft: message.value,
        messages: messages.value,
      }),
    )
  } catch (error) {
    console.warn('Unable to save AI Assistant state:', error)
  }
}

watch([isOpen, isMinimised, message, messages], saveAssistantState, {
  deep: true,
  flush: 'sync',
})

/* SUGGESTIONS */

const suggestedQuestions = [
  {
    key: 'map',
    label: 'How do I use the map?',
    icon: '⌖',
  },
  {
    key: 'compare',
    label: 'Compare two areas',
    icon: '⇄',
  },
  {
    key: 'data',
    label: 'Where does the data come from?',
    icon: '◎',
  },
  {
    key: 'years',
    label: 'Which years can I explore?',
    icon: '◷',
  },
]

/* STATUS */

const assistantStatus = computed(() => {
  const factorText =
    props.factorCount === 1
      ? '1 factor included'
      : `${props.factorCount} factors included`

  return `${props.year} · ${factorText}`
})

/* CHAT HELPERS */

function appendActionNotice(text) {
  const notice = String(text ?? '').trim()

  if (!notice) {
    return
  }

  messages.value.push({
    id: nextMessageId++,
    role: 'assistant',
    text: notice,
  })
}

/* OPEN / CLOSE */

function openAssistant() {
  isOpen.value = true
  isMinimised.value = false
  emit('open-change', true)
}

function minimiseAssistant() {
  isMinimised.value = true
  emit('open-change', false)
}

function restoreAssistant() {
  isMinimised.value = false
  emit('open-change', true)
}

function closeAssistant() {
  isOpen.value = false
  isMinimised.value = false

  emit('open-change', false)
  emit('close')
}

/* CHAT */

function startNewChat() {
  message.value = ''
  errorMessage.value = ''

  messages.value = [
    {
      id: nextMessageId++,
      role: 'assistant',
      text: initialAssistantMessage,
    },
  ]

  emit('new-chat')
}

async function selectSuggestedQuestion(question) {
  if (isSending.value) {
    return
  }

  message.value = question.label
  await handleSubmit()
}

function handleKeydown(event) {
  if (event.key !== 'Enter' || event.shiftKey) {
    return
  }

  event.preventDefault()
  handleSubmit()
}

/* REQUEST */

async function handleSubmit() {
  const trimmedMessage = message.value.trim()

  if (!trimmedMessage || isSending.value) {
    return
  }

  errorMessage.value = ''

  messages.value.push({
    id: nextMessageId++,
    role: 'user',
    text: trimmedMessage,
  })

  message.value = ''
  isSending.value = true

  try {
    // props.context is reactive, so each request receives the latest frontend state.
    const response = await sendAIMessage(trimmedMessage, props.context)

    const responseMessage =
      typeof response?.message === 'string' ? response.message.trim() : ''

    if (responseMessage) {
      messages.value.push({
        id: nextMessageId++,
        role: 'assistant',
        text: responseMessage,
      })
    }

    // Only actions[] is allowed to control the frontend.
    // data[] may contain metadata, ambiguity information or tool errors.
    if (Array.isArray(response?.actions) && response.actions.length > 0) {
      emit('ui-actions', response.actions)
    }
  } catch (error) {
    console.error('AI Assistant request failed:', error)

    if (error.status === 400) {
      errorMessage.value =
        'The assistant could not understand that request. Please try rephrasing it.'
    } else if (error.status === 429) {
      errorMessage.value =
        'The assistant is receiving too many requests. Please try again shortly.'
    } else if (error.status === 503) {
      errorMessage.value =
        'The assistant is temporarily unavailable. Please try again shortly.'
    } else {
      errorMessage.value =
        'Something went wrong while contacting the assistant. Please try again.'
    }
  } finally {
    isSending.value = false
  }
}

/* RESTORE PANEL STATE */

onMounted(() => {
  emit('open-change', isOpen.value && !isMinimised.value)
})

defineExpose({
  appendActionNotice,
})
</script>

<template>
  <div class="ai-assistant">
    <!-- CLOSED -->
    <button v-if="!isOpen" type="button" class="ai-trigger" aria-label="Open Melbourne AI Guide" title="Ask AI"
      @click="openAssistant">
      <span class="ai-trigger-robot" aria-hidden="true">
        <svg viewBox="0 0 84 74" focusable="false">
          <ellipse cx="42" cy="66" rx="25" ry="6" fill="#b8dfd5" />
          <path d="M42 12V6" stroke="currentColor" stroke-width="3" stroke-linecap="round" />
          <circle cx="42" cy="5" r="4" fill="#e8b35c" />
          <rect x="19" y="17" width="46" height="38" rx="15" fill="currentColor" />
          <rect x="25" y="23" width="34" height="26" rx="9" fill="#e5f4ef" />
          <circle cx="35" cy="35" r="3" fill="currentColor" />
          <circle cx="49" cy="35" r="3" fill="currentColor" />
          <path d="M36 42c4 4 8 4 12 0" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" />
          <rect x="12" y="28" width="8" height="17" rx="4" fill="#69a99b" />
          <rect x="64" y="28" width="8" height="17" rx="4" fill="#69a99b" />
          <path d="M57 54H27l-5 10h40z" fill="currentColor" />
          <path d="M71 53l5-8" stroke="currentColor" stroke-width="5" stroke-linecap="round" />
          <circle cx="77" cy="43" r="3" fill="currentColor" />
        </svg>
      </span>

      <span>Ask AI</span>
    </button>

    <!-- MINIMISED -->
    <button v-else-if="isMinimised" type="button" class="ai-minimised" aria-label="Restore Melbourne AI Guide"
      @click="restoreAssistant">
      <span class="ai-minimised-dot" aria-hidden="true" />
      <span>Melbourne AI Guide</span>
    </button>

    <!-- OPEN -->
    <section v-else class="ai-panel" aria-label="Melbourne AI Guide">
      <!-- HEADER -->
      <header class="ai-header">
        <div class="ai-header-main">
          <div class="ai-header-robot" aria-hidden="true">
            <svg viewBox="0 0 84 74" focusable="false">
              <ellipse cx="42" cy="66" rx="25" ry="6" fill="#b8dfd5" />
              <path d="M42 12V6" stroke="currentColor" stroke-width="3" stroke-linecap="round" />
              <circle cx="42" cy="5" r="4" fill="#e8b35c" />
              <rect x="19" y="17" width="46" height="38" rx="15" fill="currentColor" />
              <rect x="25" y="23" width="34" height="26" rx="9" fill="#e5f4ef" />
              <circle cx="35" cy="35" r="3" fill="currentColor" />
              <circle cx="49" cy="35" r="3" fill="currentColor" />
              <path d="M36 42c4 4 8 4 12 0" fill="none" stroke="currentColor" stroke-width="2.5"
                stroke-linecap="round" />
              <rect x="12" y="28" width="8" height="17" rx="4" fill="#69a99b" />
              <rect x="64" y="28" width="8" height="17" rx="4" fill="#69a99b" />
              <path d="M57 54H27l-5 10h40z" fill="currentColor" />
              <path d="M71 53l5-8" stroke="currentColor" stroke-width="5" stroke-linecap="round" />
              <circle cx="77" cy="43" r="3" fill="currentColor" />
            </svg>
          </div>

          <div>
            <p class="ai-eyebrow">Your exploration companion</p>
            <h2>Melbourne AI Guide</h2>
            <span class="ai-badge">AI assistant</span>
          </div>
        </div>

        <div class="ai-header-actions">
          <button type="button" class="ai-icon-button" aria-label="Minimise Melbourne AI Guide" title="Minimise"
            @click="minimiseAssistant">
            −
          </button>

          <button type="button" class="ai-icon-button" aria-label="Close Melbourne AI Guide" title="Close"
            @click="closeAssistant">
            ×
          </button>
        </div>
      </header>

      <!-- STATUS -->
      <div class="ai-status">
        <span>
          <span class="ai-status-dot" aria-hidden="true" />
          {{ assistantStatus }}
        </span>

        <button type="button" class="ai-new-chat" @click="startNewChat">
          New chat ↻
        </button>
      </div>

      <!-- CHAT -->
      <div class="ai-body">
        <div class="ai-messages">
          <div v-for="chatMessage in messages" :key="chatMessage.id" class="ai-message-group" :class="{
            'ai-message-group--user': chatMessage.role === 'user',
          }">
            <div class="ai-message-label">
              <strong>
                {{ chatMessage.role === 'assistant' ? 'Melbourne Guide' : 'You' }}
              </strong>
            </div>

            <div class="ai-message" :class="{
              'ai-message--assistant': chatMessage.role === 'assistant',
              'ai-message--user': chatMessage.role === 'user',
            }">
              {{ chatMessage.text }}
            </div>
          </div>

          <div v-if="isSending" class="ai-message-group" aria-live="polite">
            <div class="ai-message-label">
              <strong>Melbourne Guide</strong>
            </div>

            <div class="ai-message ai-message--assistant ai-message--loading">
              Thinking…
            </div>
          </div>

          <p v-if="errorMessage" class="ai-error" role="alert">
            {{ errorMessage }}
          </p>
        </div>

        <!-- SUGGESTED QUESTIONS -->
        <section v-if="messages.length === 1" class="ai-suggestions" aria-labelledby="ai-suggestions-heading">
          <h3 id="ai-suggestions-heading">Start with a question</h3>

          <button v-for="question in suggestedQuestions" :key="question.key" type="button" class="ai-suggestion"
            :disabled="isSending" @click="selectSuggestedQuestion(question)">
            <span class="ai-suggestion-icon" aria-hidden="true">
              {{ question.icon }}
            </span>

            <span>{{ question.label }}</span>
            <span class="ai-suggestion-arrow" aria-hidden="true">↗</span>
          </button>
        </section>
      </div>

      <!-- INPUT -->
      <form class="ai-composer" @submit.prevent="handleSubmit">
        <label for="ai-assistant-input">
          What would you like to explore?
        </label>

        <div class="ai-input-shell">
          <textarea id="ai-assistant-input" v-model="message" rows="2" maxlength="500"
            placeholder="Ask about Melbourne Liveability..." :disabled="isSending" @keydown="handleKeydown" />

          <button type="submit" class="ai-send" :disabled="!message.trim() || isSending" aria-label="Send message">
            ↑
          </button>
        </div>

        <div class="ai-input-meta">
          <span>Enter to send · Shift + Enter for a new line</span>
          <span>{{ message.length }}/500</span>
        </div>
      </form>
    </section>
  </div>
</template>

<style scoped>
.ai-assistant {
  color: var(--color-text);
  font-family: var(--font-body);
}

/* FLOATING BUTTON */

.ai-trigger {
  width: 88px;
  min-height: 104px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 10px 8px;
  border: 1px solid var(--color-border);
  border-radius: 26px;
  background: var(--color-surface);
  color: #126f65;
  box-shadow: var(--shadow-md);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.12em;
  text-transform: uppercase;
  cursor: pointer;
}

.ai-trigger:hover {
  border-color: var(--color-border-strong);
  background: var(--color-primary-subtle);
}

.ai-trigger:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 3px;
}

.ai-trigger-robot {
  width: 52px;
  height: 46px;
}

.ai-trigger-robot svg {
  display: block;
  width: 100%;
  height: 100%;
}

/* MINIMISED */

.ai-minimised {
  min-height: 42px;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 0 14px;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  background: var(--color-surface);
  color: var(--color-primary);
  box-shadow: var(--shadow-md);
  font-size: 12px;
  font-weight: 700;
  cursor: pointer;
}

.ai-minimised:hover {
  background: var(--color-primary-subtle);
}

.ai-minimised:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 3px;
}

.ai-minimised-dot {
  width: 8px;
  height: 8px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-primary);
}

/* PANEL */

.ai-panel {
  width: min(410px, calc(100vw - 40px));
  height: min(610px, calc(100vh - 190px));
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid var(--color-border);
  border-radius: 18px;
  background: var(--color-surface);
  box-shadow: var(--shadow-lg);
}

/* HEADER */

.ai-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 14px;
  padding: 16px 18px;
  border-bottom: 1px solid var(--color-border);
  background: linear-gradient(110deg,
      var(--color-primary-subtle),
      var(--color-surface));
}

.ai-header-main {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 11px;
}

.ai-header-robot {
  width: 50px;
  height: 44px;
  flex-shrink: 0;
  color: #126f65;
}

.ai-header-robot svg {
  display: block;
  width: 100%;
  height: 100%;
}

.ai-header-main>div:last-child {
  min-width: 0;
}

.ai-eyebrow {
  margin: 0 0 3px;
  color: var(--color-text-secondary);
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.ai-header h2 {
  margin: 0 0 6px;
  color: var(--color-text);
  font-size: 19px;
  line-height: 1.15;
}

.ai-badge {
  display: inline-flex;
  align-items: center;
  min-height: 24px;
  padding: 3px 10px;
  border: 1px solid var(--color-border);
  border-radius: 999px;
  background: var(--color-primary-soft);
  color: #35675d;
  font-size: 11px;
  font-weight: 700;
}

.ai-header-actions {
  display: flex;
  align-items: center;
  gap: 2px;
  flex-shrink: 0;
}

.ai-icon-button {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--color-text-secondary);
  font-size: 21px;
  line-height: 1;
  cursor: pointer;
}

.ai-icon-button:hover {
  background: var(--color-primary-subtle);
  color: var(--color-text);
}

.ai-icon-button:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 2px;
}

/* STATUS */

.ai-status {
  min-height: 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 0 18px;
  border-bottom: 1px solid var(--color-border);
  color: var(--color-text-secondary);
  font-size: 12px;
}

.ai-status>span {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.ai-status-dot {
  width: 7px;
  height: 7px;
  flex-shrink: 0;
  border-radius: 50%;
  background: var(--color-primary);
}

.ai-new-chat {
  flex-shrink: 0;
  padding: 7px 3px;
  border: 0;
  background: transparent;
  color: var(--color-primary);
  font-size: 11px;
  font-weight: 750;
  cursor: pointer;
}

.ai-new-chat:hover {
  text-decoration: underline;
}

.ai-new-chat:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 2px;
  border-radius: 4px;
}

/* BODY */

.ai-body {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  overscroll-behavior: contain;
  padding: 18px;
}

/* MESSAGES */

.ai-message-group {
  margin-bottom: 16px;
}

.ai-message-group--user {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
}

.ai-message-label {
  margin-bottom: 8px;
  color: #557168;
  font-size: 12px;
}

.ai-message-group--user .ai-message-label {
  width: 100%;
  text-align: right;
}

.ai-message {
  max-width: 100%;
  padding: 14px 16px;
  border: 1px solid var(--color-border);
  border-radius: 14px;
  color: var(--color-text);
  font-size: 13px;
  line-height: 1.55;
  white-space: pre-wrap;
  overflow-wrap: anywhere;
}

.ai-message--assistant {
  background: var(--color-surface);
}

.ai-message--user {
  max-width: 88%;
  border-color: color-mix(in srgb,
      var(--color-primary) 30%,
      var(--color-border));
  background: var(--color-primary-subtle);
}

.ai-message--loading {
  color: var(--color-text-secondary);
  font-style: italic;
}

.ai-error {
  margin: 10px 0 16px;
  padding: 11px 13px;
  border: 1px solid #c96b6b;
  border-radius: 10px;
  background: #fff5f5;
  color: #8a3030;
  font-size: 12px;
  line-height: 1.45;
}

/* SUGGESTIONS */

.ai-suggestions {
  margin-top: 22px;
}

.ai-suggestions h3 {
  margin: 0 0 11px;
  color: #6d847c;
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
}

.ai-suggestion {
  width: 100%;
  min-height: 49px;
  display: grid;
  grid-template-columns: 32px minmax(0, 1fr) auto;
  align-items: center;
  gap: 10px;
  margin-bottom: 8px;
  padding: 7px 11px;
  border: 1px solid var(--color-border);
  border-radius: 11px;
  background: var(--color-surface);
  color: #275f55;
  text-align: left;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
}

.ai-suggestion:last-child {
  margin-bottom: 0;
}

.ai-suggestion:hover:not(:disabled) {
  border-color: var(--color-border-strong);
  background: var(--color-primary-subtle);
}

.ai-suggestion:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.ai-suggestion:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 2px;
}

.ai-suggestion-icon {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: var(--color-primary-subtle);
  color: var(--color-primary);
  font-size: 16px;
}

.ai-suggestion-arrow {
  color: var(--color-primary);
  font-size: 16px;
}

/* COMPOSER */

.ai-composer {
  flex-shrink: 0;
  padding: 12px 18px 14px;
  border-top: 1px solid var(--color-border);
  background: var(--color-surface);
}

.ai-composer label {
  display: block;
  margin-bottom: 8px;
  color: #43655d;
  font-size: 12px;
  font-weight: 750;
}

.ai-input-shell {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 44px;
  align-items: end;
  gap: 6px;
  padding: 6px;
  border: 2px solid var(--color-primary);
  border-radius: 13px;
  background: var(--color-surface);
}

.ai-input-shell:focus-within {
  box-shadow: 0 0 0 3px var(--color-primary-soft);
}

.ai-input-shell textarea {
  width: 100%;
  min-height: 42px;
  max-height: 100px;
  resize: none;
  padding: 8px 9px;
  border: 0;
  background: transparent;
  color: var(--color-text);
  font: inherit;
  font-size: 13px;
  line-height: 1.4;
  outline: none;
}

.ai-input-shell textarea::placeholder {
  color: var(--color-muted);
}

.ai-input-shell textarea:disabled {
  cursor: not-allowed;
  opacity: 0.7;
}

.ai-send {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  padding: 0;
  border: 0;
  border-radius: 11px;
  background: var(--color-primary);
  color: #ffffff;
  font-size: 22px;
  line-height: 1;
  cursor: pointer;
}

.ai-send:hover:not(:disabled) {
  opacity: 0.9;
}

.ai-send:disabled {
  background: var(--color-primary-soft);
  color: var(--color-muted);
  cursor: not-allowed;
}

.ai-send:focus-visible {
  outline: 3px solid var(--color-primary);
  outline-offset: 3px;
}

.ai-input-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-top: 6px;
  color: var(--color-muted);
  font-size: 10px;
  line-height: 1.3;
}

/* SCROLLBAR */

.ai-body::-webkit-scrollbar {
  width: 7px;
}

.ai-body::-webkit-scrollbar-thumb {
  border-radius: 999px;
  background: var(--color-border-strong);
}

.ai-body::-webkit-scrollbar-track {
  background: transparent;
}

/* MOBILE */

@media (max-width: 800px) {
  .ai-trigger {
    width: 76px;
    min-height: 88px;
    border-radius: 22px;
  }

  .ai-trigger-robot {
    width: 43px;
    height: 38px;
  }

  .ai-panel {
    width: calc(100vw - 24px);
    height: min(620px, calc(100vh - 120px));
    border-radius: 16px;
  }

  .ai-header {
    padding: 14px 15px;
  }

  .ai-header-robot {
    width: 45px;
    height: 40px;
  }

  .ai-header h2 {
    font-size: 17px;
  }

  .ai-status {
    padding-inline: 15px;
  }

  .ai-body {
    padding: 15px;
  }

  .ai-composer {
    padding: 11px 15px 13px;
  }

  .ai-input-meta span:first-child {
    display: none;
  }

  .ai-input-meta {
    justify-content: flex-end;
  }
}
</style>
