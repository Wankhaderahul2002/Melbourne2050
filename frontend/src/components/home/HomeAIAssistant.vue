<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  home: {
    type: Object,
    required: true,
  },
})

const selectedQuestion = ref(0)

const section = computed(() => ({
  eyebrow:
    props.home?.ai_assistant?.eyebrow ??
    'AI LIVEABILITY ASSISTANT',

  title:
    props.home?.ai_assistant?.title ??
    'Ask a question.',

  highlightedTitle:
    props.home?.ai_assistant?.highlighted_title ??
    'Find your next step.',

  description:
    props.home?.ai_assistant?.description ??
    'Explore Melbourne in everyday language with an assistant designed to explain results, refine your priorities and guide your next step.',

  groundingMessage:
    props.home?.ai_assistant?.grounding_message ??
    'Designed to use Melbourne Liveability data, flag missing information and explain uncertainty rather than invent results.',
}))

const capabilities = computed(() => {
  const items = props.home?.ai_assistant?.capabilities

  if (!Array.isArray(items)) {
    return []
  }

  return [...items].sort(
    (a, b) =>
      Number(a.order ?? 0) - Number(b.order ?? 0),
  )
})

const exampleQuestions = computed(() =>
  Array.isArray(props.home?.ai_assistant?.example_questions)
    ? props.home.ai_assistant.example_questions
    : [],
)

const selectedPrompt = computed(
  () =>
    exampleQuestions.value[selectedQuestion.value] ??
    'Why does this area match my preferences?',
)

const previewResponses = [
  'I can explain how an area aligns with your selected factors, preferences and importance settings.',
  'I can compare your recommended areas using the same personalised settings and year.',
  'I can explain projected changes while keeping future results clearly identified as projections.',
  'I can help you explore areas that align with the preferences already selected in Find My Fit.',
]

const selectedResponse = computed(
  () =>
    previewResponses[selectedQuestion.value] ??
    previewResponses[0],
)

function selectQuestion(index) {
  selectedQuestion.value = index
}
</script>

<template>
  <section class="ai-section">
    <div class="ai-grid-background" aria-hidden="true" />

    <div class="ai-glow ai-glow--one" aria-hidden="true" />

    <div class="ai-glow ai-glow--two" aria-hidden="true" />

    <div class="page-container ai-container">
      <!-- HEADING -->
      <div class="ai-heading">
        <div>
          <p class="ai-eyebrow">
            {{ section.eyebrow }}
          </p>

          <h2>
            {{ section.title }}
            <span>{{ section.highlightedTitle }}</span>
          </h2>
        </div>

        <div class="ai-heading-copy">
          <p>{{ section.description }}</p>

          <span class="ai-status">
            <span class="ai-status-dot" aria-hidden="true" />

            Grounded in your Melbourne Liveability view
          </span>
        </div>
      </div>

      <!-- CAPABILITIES -->
      <div class="capability-grid">
        <article v-for="capability in capabilities" :key="capability.key" class="capability-card">
          <div class="capability-top">
            <span class="capability-number">
              {{ String(capability.order).padStart(2, '0') }}
            </span>

            <span class="capability-icon" aria-hidden="true">
              <!-- UNDERSTAND -->
              <svg v-if="capability.key === 'understand'" viewBox="0 0 32 32">
                <circle cx="16" cy="16" r="11" />
                <path d="M10 19h3l2-7 3 10 2-6h3" />
              </svg>

              <!-- FIND -->
              <svg v-else-if="capability.key === 'find'" viewBox="0 0 32 32">
                <circle cx="14" cy="14" r="8" />
                <path d="m20 20 7 7" />
                <path d="M14 9v10M9 14h10" />
              </svg>

              <!-- COMPARE -->
              <svg v-else-if="capability.key === 'compare'" viewBox="0 0 32 32">
                <path d="M5 10h18" />
                <path d="m19 6 4 4-4 4" />
                <path d="M27 22H9" />
                <path d="m13 18-4 4 4 4" />
              </svg>

              <!-- GUIDE -->
              <svg v-else viewBox="0 0 32 32">
                <path d="M5 24V8l7-3 8 3 7-3v16l-7 3-8-3z" />
                <path d="M12 5v16M20 8v16" />
                <circle cx="16" cy="14" r="2.5" />
              </svg>
            </span>
          </div>

          <h3>{{ capability.title }}</h3>
          <p>{{ capability.description }}</p>

          <div class="capability-line" aria-hidden="true" />
        </article>
      </div>

      <!-- AI PREVIEW -->
      <div class="assistant-preview">
        <div class="assistant-copy">
          <span class="preview-label">
            TRY AN EXAMPLE
          </span>

          <h3>Ask in everyday language.</h3>

          <p>
            The assistant works with the same area, year,
            selected factors and personalised settings you are
            already exploring.
          </p>

          <div class="question-list">
            <button v-for="(question, index) in exampleQuestions" :key="question" type="button" class="question-chip"
              :class="{
                'question-chip--active':
                  selectedQuestion === index,
              }" :aria-pressed="selectedQuestion === index" @click="selectQuestion(index)">
              {{ question }}
            </button>
          </div>
        </div>

        <div class="assistant-window">
          <div class="assistant-window-header">
            <div class="assistant-identity">
              <span class="assistant-robot" aria-hidden="true">
                <svg viewBox="0 0 52 52">
                  <path d="M26 13V7" />
                  <circle cx="26" cy="6" r="2.5" />
                  <rect x="10" y="14" width="32" height="26" rx="10" />
                  <circle cx="21" cy="26" r="2" />
                  <circle cx="31" cy="26" r="2" />
                  <path d="M21 32c3 2.5 7 2.5 10 0" />
                </svg>
              </span>

              <div>
                <strong>Melbourne AI Guide</strong>

                <span>
                  <span class="assistant-online-dot" aria-hidden="true" />

                  Context-aware assistant
                </span>
              </div>
            </div>

            <span class="assistant-badge">
              AI ASSISTANT
            </span>
          </div>

          <div class="assistant-conversation">
            <div class="assistant-context">
              <span>2026</span>
              <span>7 factors</span>
              <span>Personalised view</span>
            </div>

            <div class="message message--user">
              <span>You</span>
              <p>{{ selectedPrompt }}</p>
            </div>

            <div class="message message--assistant">
              <span>Melbourne Guide</span>

              <p>{{ selectedResponse }}</p>

              <div class="assistant-thinking" aria-hidden="true">
                <span />
                <span />
                <span />
              </div>
            </div>
          </div>

          <div class="assistant-input-preview">
            <span>
              Ask about Melbourne Liveability...
            </span>

            <span class="assistant-send" aria-hidden="true">
              ↑
            </span>
          </div>
        </div>
      </div>

      <!-- GROUNDING / CTA -->
      <div class="ai-footer">
        <div class="grounding-note">
          <span class="grounding-icon" aria-hidden="true">
            ◎
          </span>

          <div>
            <strong>
              Designed for grounded exploration
            </strong>

            <p>{{ section.groundingMessage }}</p>
          </div>
        </div>

        <RouterLink to="/today" class="ai-cta">
          <span>Try Melbourne AI Guide</span>
          <span aria-hidden="true">→</span>
        </RouterLink>
      </div>
    </div>
  </section>
</template>

<style scoped>
.ai-section {
  position: relative;
  overflow: hidden;
  padding: clamp(88px, 10vw, 138px) 0;
  background:
    radial-gradient(circle at 75% 20%,
      rgba(80, 164, 147, 0.17),
      transparent 28%),
    radial-gradient(circle at 12% 85%,
      rgba(224, 183, 95, 0.11),
      transparent 25%),
    #145a50;
  color: white;
}

.ai-grid-background {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(205, 238, 230, 0.045) 1px,
      transparent 1px),
    linear-gradient(90deg,
      rgba(205, 238, 230, 0.045) 1px,
      transparent 1px);
  background-size: 54px 54px;
  mask-image: linear-gradient(to bottom,
      transparent,
      black 16%,
      black 84%,
      transparent);
}

.ai-glow {
  position: absolute;
  border-radius: 50%;
  filter: blur(90px);
  pointer-events: none;
}

.ai-glow--one {
  top: -120px;
  right: -70px;
  width: 410px;
  height: 410px;
  background: rgba(86, 182, 161, 0.12);
}

.ai-glow--two {
  bottom: -180px;
  left: -100px;
  width: 440px;
  height: 440px;
  background: rgba(224, 185, 97, 0.08);
}

.ai-container {
  position: relative;
  z-index: 2;
}

.ai-heading {
  margin-bottom: 52px;
  display: grid;
  grid-template-columns:
    minmax(0, 1.25fr) minmax(320px, 0.75fr);
  align-items: end;
  gap: 64px;
}

.ai-eyebrow {
  margin: 0 0 17px;
  color: #9fd8ca;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}

.ai-heading h2 {
  max-width: 870px;
  margin: 0;
  color: white;
  font-size: clamp(46px, 5.2vw, 72px);
  font-weight: 760;
  line-height: 1.02;
  letter-spacing: -0.05em;
}

.ai-heading h2 span {
  color: #e2c477;
}

.ai-heading-copy>p {
  max-width: 470px;
  margin: 0;
  color: rgba(238, 250, 247, 0.76);
  font-size: 16px;
  line-height: 1.7;
}

.ai-status {
  margin-top: 20px;
  display: inline-flex;
  align-items: center;
  gap: 9px;
  color: #b8dfd6;
  font-size: 10px;
  font-weight: 700;
}

.ai-status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #85d1be;
  box-shadow:
    0 0 0 5px rgba(133, 209, 190, 0.08);
  animation:
    status-pulse 2.6s ease-in-out infinite;
}

.capability-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  overflow: hidden;
  border: 1px solid rgba(212, 240, 233, 0.16);
  border-radius: 20px;
  background: rgba(255, 255, 255, 0.035);
  backdrop-filter: blur(12px);
}

.capability-card {
  position: relative;
  min-height: 245px;
  padding: 27px 24px 29px;
  border-right:
    1px solid rgba(212, 240, 233, 0.14);
  transition:
    background 200ms ease,
    transform 200ms ease;
}

.capability-card:last-child {
  border-right: 0;
}

.capability-card:hover {
  background: rgba(255, 255, 255, 0.055);
}

.capability-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.capability-number {
  color: #e1c271;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.16em;
}

.capability-icon {
  width: 37px;
  height: 37px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(177, 225, 214, 0.18);
  border-radius: 11px;
  background: rgba(255, 255, 255, 0.05);
  color: #9ed7ca;
}

.capability-icon svg {
  width: 20px;
  height: 20px;
  fill: none;
  stroke: currentColor;
  stroke-width: 1.7;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.capability-card h3 {
  margin: 34px 0 0;
  color: white;
  font-size: 18px;
  font-weight: 730;
  line-height: 1.3;
}

.capability-card p {
  margin: 10px 0 0;
  color: rgba(237, 248, 245, 0.7);
  font-size: 11px;
  line-height: 1.65;
}

.capability-line {
  position: absolute;
  right: 24px;
  bottom: 0;
  left: 24px;
  height: 2px;
  background: #84c9b8;
  opacity: 0;
  transform: scaleX(0.3);
  transition:
    opacity 200ms ease,
    transform 200ms ease;
}

.capability-card:hover .capability-line {
  opacity: 0.75;
  transform: scaleX(1);
}

/* ASSISTANT PREVIEW */

.assistant-preview {
  margin-top: 28px;
  padding: 34px;
  display: grid;
  grid-template-columns:
    minmax(300px, 0.8fr) minmax(520px, 1.2fr);
  align-items: center;
  gap: clamp(42px, 7vw, 96px);
  border: 1px solid rgba(212, 240, 233, 0.15);
  border-radius: 22px;
  background: linear-gradient(135deg,
      rgba(255, 255, 255, 0.045),
      rgba(255, 255, 255, 0.018));
}

.preview-label {
  color: #e1c271;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.17em;
}

.assistant-copy h3 {
  margin: 15px 0 0;
  color: white;
  font-size: clamp(30px, 3vw, 42px);
  font-weight: 740;
  letter-spacing: -0.035em;
}

.assistant-copy>p {
  max-width: 480px;
  margin: 15px 0 0;
  color: rgba(237, 248, 245, 0.7);
  font-size: 13px;
  line-height: 1.7;
}

.question-list {
  margin-top: 26px;
  display: flex;
  flex-wrap: wrap;
  gap: 9px;
}

.question-chip {
  padding: 9px 12px;
  border:
    1px solid rgba(198, 234, 225, 0.18);
  border-radius: 999px;
  background: rgba(255, 255, 255, 0.045);
  color: rgba(242, 250, 248, 0.78);
  font-family: inherit;
  font-size: 9px;
  cursor: pointer;
  transition:
    background 170ms ease,
    border-color 170ms ease,
    color 170ms ease;
}

.question-chip:hover,
.question-chip--active {
  border-color: rgba(224, 194, 113, 0.55);
  background: rgba(224, 194, 113, 0.1);
  color: #f0d78f;
}

.question-chip:focus-visible {
  outline:
    3px solid rgba(228, 199, 118, 0.24);
  outline-offset: 3px;
}

/* CHAT WINDOW */

.assistant-window {
  overflow: hidden;
  border: 1px solid rgba(212, 240, 233, 0.16);
  border-radius: 18px;
  background: #f8fbfa;
  box-shadow:
    0 24px 60px rgba(3, 38, 32, 0.18);
}

.assistant-window-header {
  min-height: 72px;
  padding: 14px 17px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 15px;
  border-bottom:
    1px solid rgba(33, 108, 94, 0.12);
}

.assistant-identity {
  display: flex;
  align-items: center;
  gap: 11px;
}

.assistant-robot {
  width: 40px;
  height: 40px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border-radius: 12px;
  background: #e4f1ed;
  color: #176f60;
}

.assistant-robot svg {
  width: 29px;
  height: 29px;
  fill: none;
  stroke: currentColor;
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.assistant-identity>div {
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.assistant-identity strong {
  color: #20342f;
  font-size: 12px;
}

.assistant-identity div>span {
  display: flex;
  align-items: center;
  gap: 6px;
  color: #687b76;
  font-size: 8px;
}

.assistant-online-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: #2a9a82;
}

.assistant-badge {
  padding: 6px 8px;
  border-radius: 999px;
  background: #e4f1ed;
  color: #176f60;
  font-size: 7px;
  font-weight: 800;
  letter-spacing: 0.11em;
}

.assistant-conversation {
  min-height: 350px;
  padding: 18px;
  display: flex;
  flex-direction: column;
  background:
    radial-gradient(circle at 95% 0%,
      rgba(74, 151, 135, 0.08),
      transparent 30%),
    #f8fbfa;
}

.assistant-context {
  display: flex;
  flex-wrap: wrap;
  gap: 7px;
}

.assistant-context span {
  padding: 5px 8px;
  border-radius: 999px;
  background: #eaf3f0;
  color: #58716a;
  font-size: 7px;
  font-weight: 700;
}

.message {
  max-width: 82%;
  margin-top: 22px;
}

.message>span {
  display: block;
  margin-bottom: 6px;
  color: #617771;
  font-size: 8px;
  font-weight: 700;
}

.message p {
  margin: 0;
  padding: 12px 14px;
  border-radius: 13px;
  color: #263d37;
  font-size: 10px;
  line-height: 1.65;
}

.message--user {
  align-self: flex-end;
}

.message--user>span {
  text-align: right;
}

.message--user p {
  border-bottom-right-radius: 4px;
  background: #dceee9;
}

.message--assistant {
  align-self: flex-start;
}

.message--assistant p {
  border: 1px solid rgba(32, 103, 90, 0.12);
  border-bottom-left-radius: 4px;
  background: white;
}

.assistant-thinking {
  margin-top: 8px;
  display: flex;
  gap: 4px;
}

.assistant-thinking span {
  width: 4px;
  height: 4px;
  border-radius: 50%;
  background: #7caea2;
  animation:
    thinking 1.5s ease-in-out infinite;
}

.assistant-thinking span:nth-child(2) {
  animation-delay: 0.18s;
}

.assistant-thinking span:nth-child(3) {
  animation-delay: 0.36s;
}

.assistant-input-preview {
  min-height: 58px;
  margin: 0 15px 15px;
  padding: 0 11px 0 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border: 1px solid rgba(27, 105, 93, 0.2);
  border-radius: 12px;
  background: white;
  color: #83938f;
  font-size: 9px;
}

.assistant-send {
  width: 30px;
  height: 30px;
  display: grid;
  place-items: center;
  border-radius: 8px;
  background: #dcece7;
  color: #176f60;
  font-size: 14px;
  font-weight: 700;
}

/* FOOTER */

.ai-footer {
  margin-top: 28px;
  padding-top: 27px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 30px;
  border-top:
    1px solid rgba(206, 238, 230, 0.15);
}

.grounding-note {
  max-width: 700px;
  display: flex;
  align-items: flex-start;
  gap: 13px;
}

.grounding-icon {
  width: 35px;
  height: 35px;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  border: 1px solid rgba(224, 194, 113, 0.25);
  border-radius: 10px;
  background: rgba(224, 194, 113, 0.08);
  color: #e2c477;
}

.grounding-note strong {
  color: #f0d88e;
  font-size: 11px;
}

.grounding-note p {
  margin: 5px 0 0;
  color: rgba(237, 248, 245, 0.68);
  font-size: 10px;
  line-height: 1.6;
}

.ai-cta {
  min-height: 48px;
  padding: 0 18px;
  display: inline-flex;
  align-items: center;
  justify-content: space-between;
  gap: 34px;
  flex-shrink: 0;
  border-radius: 10px;
  background: white;
  color: #155f53;
  font-size: 11px;
  font-weight: 760;
  transition:
    transform var(--transition-fast),
    background var(--transition-fast);
}

.ai-cta:hover {
  background: #edf7f4;
  transform: translateY(-2px);
}

.ai-cta:focus-visible {
  outline:
    3px solid rgba(231, 202, 124, 0.35);
  outline-offset: 3px;
}

@keyframes status-pulse {

  0%,
  100% {
    box-shadow:
      0 0 0 5px rgba(133, 209, 190, 0.08);
  }

  50% {
    box-shadow:
      0 0 0 9px rgba(133, 209, 190, 0.02);
  }
}

@keyframes thinking {

  0%,
  60%,
  100% {
    opacity: 0.35;
    transform: translateY(0);
  }

  30% {
    opacity: 1;
    transform: translateY(-2px);
  }
}

@media (max-width: 1080px) {
  .ai-heading {
    grid-template-columns: 1fr;
    gap: 20px;
  }

  .ai-heading-copy>p {
    max-width: 700px;
  }

  .capability-grid {
    grid-template-columns: repeat(2, 1fr);
  }

  .capability-card:nth-child(2) {
    border-right: 0;
  }

  .capability-card:nth-child(-n + 2) {
    border-bottom:
      1px solid rgba(212, 240, 233, 0.14);
  }

  .assistant-preview {
    grid-template-columns: 1fr;
  }

  .assistant-copy {
    max-width: 700px;
  }

  .assistant-window {
    max-width: 760px;
  }
}

@media (max-width: 700px) {
  .ai-section {
    padding: 76px 0;
  }

  .ai-heading h2 {
    font-size: clamp(44px, 12vw, 60px);
  }

  .capability-grid {
    grid-template-columns: 1fr;
  }

  .capability-card,
  .capability-card:nth-child(2) {
    min-height: 210px;
    border-right: 0;
    border-bottom:
      1px solid rgba(212, 240, 233, 0.14);
  }

  .capability-card:last-child {
    border-bottom: 0;
  }

  .assistant-preview {
    padding: 24px 20px;
  }

  .assistant-window-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .assistant-badge {
    align-self: flex-start;
  }

  .message {
    max-width: 92%;
  }

  .ai-footer {
    align-items: stretch;
    flex-direction: column;
  }

  .ai-cta {
    width: 100%;
  }
}

@media (max-width: 480px) {
  .assistant-preview {
    padding: 20px 15px;
  }

  .assistant-conversation {
    padding: 14px;
  }

  .assistant-context span:nth-child(3) {
    display: none;
  }
}

@media (prefers-reduced-motion: reduce) {

  .ai-status-dot,
  .assistant-thinking span {
    animation: none;
  }

  .capability-card,
  .capability-line,
  .question-chip,
  .ai-cta {
    transition: none;
  }
}
</style>
