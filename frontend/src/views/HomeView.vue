<script setup>
import { onMounted, ref } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import PageState from '@/components/PageState.vue'

import HomeHero from '@/components/home/HomeHero.vue'
import HomeFactors from '@/components/home/HomeFactors.vue'
import HomeFindMyFit from '@/components/home/HomeFindMyFit.vue'
import HomeAIAssistant from '@/components/home/HomeAIAssistant.vue'
import HomeExploration from '@/components/home/HomeExploration.vue'
import HomeTimeline from '@/components/home/HomeTimeline.vue'
import HomeResultsGuide from '@/components/home/HomeResultsGuide.vue'
import HomeFinalCTA from '@/components/home/HomeFinalCTA.vue'

import { getHomeContent } from '@/services/home'
import devHome from '@/data/home.dev'

const home = ref(null)
const loading = ref(true)
const error = ref(null)

async function loadHomeContent() {
  loading.value = true
  error.value = null

  try {
    if (import.meta.env.DEV) {
      home.value = devHome
      return
    }

    const response = await getHomeContent()
    home.value = response.data
  } catch (err) {
    console.error('Failed to load home content:', err)
    error.value = 'We could not load the page content. Please try again.'
  } finally {
    loading.value = false
  }
}

onMounted(loadHomeContent)
</script>

<template>
  <div class="home-page">
    <PageState v-if="loading" type="loading" message="Loading Melbourne Liveability…" />

    <PageState v-else-if="error" type="error" :message="error" @retry="loadHomeContent" />

    <template v-else>
      <AppNavbar :project-name="home.project_name" :data-label="home.data_label" />

      <main class="home-main">
        <HomeHero :home="home" />
        <HomeFactors :home="home" />
        <HomeFindMyFit :home="home" />
        <HomeAIAssistant :home="home" />
        <HomeExploration :home="home" />
        <HomeTimeline :home="home" />
        <HomeResultsGuide :home="home" />
        <HomeFinalCTA :home="home" />
      </main>
    </template>
  </div>
</template>

<style scoped>
.home-page {
  min-height: 100vh;
  background: var(--color-bg);
}

.home-main {
  width: 100%;
  overflow: hidden;
}
</style>
