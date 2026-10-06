<script setup>
import { onMounted, ref } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'

import AboutHero from '@/components/about/AboutHero.vue'
import AboutSectionNav from '@/components/about/AboutSectionNav.vue'
import AboutPurpose from '@/components/about/AboutPurpose.vue'
import AboutTeam from '@/components/about/AboutTeam.vue'
import AboutProject from '@/components/about/AboutProject.vue'
import AboutDataSources from '@/components/about/AboutDataSources.vue'
import AboutResults from '@/components/about/AboutResults.vue'
import AboutCTA from '@/components/about/AboutCTA.vue'
import AboutDisclaimer from '@/components/about/AboutDisclaimer.vue'

import { getAboutInfo } from '@/services/about'
import { devAbout } from '@/data/devAbout'


const about = ref(null)
const loading = ref(true)
const error = ref('')


function isValidAboutData(data) {
  return Boolean(
    data
    && typeof data === 'object'
    && data.hero
    && Array.isArray(data.section_navigation)
    && data.purpose
    && data.team
    && data.project
    && data.data
    && data.results
    && data.cta
    && data.disclaimer
  )
}


function getErrorMessage(err) {
  const backendMessage =
    err?.data?.error?.message
    ?? err?.data?.message
    ?? err?.data?.detail

  if (backendMessage) {
    return backendMessage
  }

  if (err?.status === 404) {
    return 'The About page content is currently unavailable.'
  }

  if (err?.status >= 500) {
    return 'The server is temporarily unavailable. Please try again shortly.'
  }

  if (!err?.status) {
    return 'Unable to connect to the server. Please check your connection and try again.'
  }

  return 'We could not load the page content. Please try again.'
}


async function loadAboutInfo() {
  loading.value = true
  error.value = ''
  about.value = null

  try {
    if (import.meta.env.DEV) {
      if (!isValidAboutData(devAbout)) {
        throw new Error('The development About page data is incomplete.')
      }
      about.value = devAbout
      return
    }
    const response = await getAboutInfo()

    let aboutData = null
    if (response && typeof response === 'object' && Object.prototype.hasOwnProperty.call(response, 'success')) {
      if (response.success === false) {
        throw new Error(
          response?.error?.message
          ?? response?.message
          ?? 'Unable to load the About page.',
        )
      }

      aboutData = response.data
    } else {
      aboutData = response
    }

    if (!isValidAboutData(aboutData)) {
      throw new Error('The About page data returned by the server is incomplete.')
    }

    about.value = aboutData
  } catch (err) {
    console.error('Failed to load about content:', err)

    if (err instanceof Error && !err.status && err.message.includes('incomplete')) {
      error.value = err.message
    } else {
      error.value = getErrorMessage(err)
    }
  } finally {
    loading.value = false
  }
}

onMounted(() => { loadAboutInfo() })
</script>

<template>
  <div class="about-view">

    <AppNavbar project-name="Melbourne Liveability" />

    <main class="about-main">

      <section v-if="loading" class="page-state" aria-live="polite" aria-busy="true">
        <div class="state-card">
          <div class="loading-ring" aria-hidden="true" />

          <div class="state-copy">
            <strong>
              Loading Melbourne Liveability
            </strong>

            <p>
              Retrieving project and data information...
            </p>
          </div>
        </div>
      </section>

      <section v-else-if="error" class="page-state" aria-live="polite">
        <div class="state-card error-card">
          <span class="error-icon" aria-hidden="true">
            !
          </span>

          <div class="state-copy">
            <strong>
              Unable to load this page
            </strong>

            <p>
              {{ error }}
            </p>
          </div>

          <button type="button" class="retry-button" @click="loadAboutInfo">
            Try again
          </button>
        </div>
      </section>

      <template v-else-if="about">
        <AboutHero :data="about.hero" />

        <div class="navigation-scope">
          <AboutSectionNav :items="about.section_navigation" />
          <AboutPurpose :data="about.purpose" />
          <AboutTeam :data="about.team" />
          <AboutProject :data="about.project" />
          <AboutDataSources :data="about.data" />
          <AboutResults :data="about.results" />
        </div>
        <AboutCTA :data="about.cta" />
        <AboutDisclaimer :data="about.disclaimer" />
      </template>
    </main>
  </div>
</template>

<style scoped>
.about-view {
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  background: #f7faf9;
}

.about-main {
  width: 100%;
  flex: 1;
}

.navigation-scope {
  position: relative;
  width: 100%;
}

.page-state {
  min-height: calc(100vh - 68px);
  display: grid;
  place-items: center;
  padding: 32px 24px;
  background: #f7faf9;
}

.state-card {
  width: min(440px, 100%);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 32px;
  border: 1px solid var(--color-border);
  border-radius: 14px;
  background: #ffffff;
  text-align: center;
  box-shadow: 0 12px 30px rgba(28, 67, 61, 0.08);
}

.state-copy {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.state-copy strong {
  color: var(--color-text);
  font-size: 14px;
}

.state-copy p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 11px;
  line-height: 1.6;
}

.loading-ring {
  width: 28px;
  height: 28px;
  border: 3px solid #dcebe6;
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-card {
  border-color: rgba(166, 76, 76, 0.18);
}

.error-icon {
  width: 34px;
  height: 34px;
  display: grid;
  place-items: center;
  border: 1px solid rgba(166, 76, 76, 0.2);
  border-radius: 50%;
  background: #fbf3f3;
  color: #994747;
  font-size: 15px;
  font-weight: 800;
}

.retry-button {
  min-height: 40px;
  padding: 0 18px;
  border: 0;
  border-radius: 8px;
  background: var(--color-primary);
  color: #ffffff;
  font-family: inherit;
  font-size: 11px;
  font-weight: 700;
  cursor: pointer;
  transition: opacity var(--transition-fast), transform var(--transition-fast);
}

.retry-button:hover {
  opacity: 0.92;
  transform: translateY(-1px);
}

.retry-button:focus-visible {
  outline: 2px solid var(--color-primary);
  outline-offset: 3px;
}

@media (max-width: 600px) {
  .page-state {
    min-height: calc(100vh - 110px);
    padding: 24px 16px;
  }

  .state-card {
    padding: 26px 20px;
  }
}
</style>
