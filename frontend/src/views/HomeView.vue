<script setup>
import { onMounted, ref } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import PageState from '@/components/PageState.vue'
import HomeHero from '@/components/home/HomeHero.vue'
import HomeStart from '@/components/home/HomeStart.vue'
import HomeDiscovery from '@/components/home/HomeDiscovery.vue'
import HomeTutorial from '@/components/home/HomeTutorial.vue'
import HomeTimeline from '@/components/home/HomeTimeline.vue'
import HomeTransparency from '@/components/home/HomeTransparency.vue'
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

    error.value =
      'We could not load the page content. Please try again.'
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

      <main>
        <HomeHero :home="home" />
        <HomeStart :home="home" />
        <HomeDiscovery :home="home" />
        <HomeTutorial :home="home" />
        <HomeTimeline :home="home" />
        <HomeTransparency :home="home" />
        <HomeFinalCTA :home="home" />
      </main>
    </template>
  </div>
</template>

<style scoped>
.home-page {
  min-height: 100vh;
}
</style>
