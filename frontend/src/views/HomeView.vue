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

const home = ref(null)
const loading = ref(true)
const error = ref(null)

async function loadHomeContent() {
  loading.value = true
  error.value = null

  try {
    const response = await getHomeContent()
    home.value = response.data
  } catch (err) {
    console.error('Failed to load home content:', err)

    /*
     * Development-only fallback.
     * Production still requires the backend API.
     */
    if (import.meta.env.DEV) {
      home.value = {
        project_name: 'Melbourne Liveability',
        data_label: 'OPEN DATA',
        start_year: 2026,
        end_year: 2050,

        hero: {
          title: 'Find the Melbourne area that fits your life.',
          description:
            'This platform helps people with different needs explore suitable places to live across Greater Melbourne. It combines population change, housing conditions, climate and environment data into an interactive map, so you can compare areas today and see how your options may change from 2026 to 2050.',
        },

        dimensions: [
          {
            key: 'population',
            label: 'Population & growth',
          },
          {
            key: 'housing',
            label: 'Housing',
          },
          {
            key: 'climate',
            label: 'Climate & environment',
          },
        ],

        tutorial: {
          title: 'Three steps to your result',
          media_url: '',
          steps: [
            'Adjust requirements',
            'Choose a year',
            'Select an area',
          ],
        },

        discovery_cards: [
          {
            order: 1,
            title: 'Find areas that fit you',
            description:
              'Set your requirements to explore Melbourne areas that match your priorities.',
          },
          {
            order: 2,
            title: 'Understand each area',
            description:
              'Compare population, housing and climate conditions across Melbourne.',
          },
          {
            order: 3,
            title: 'Look ahead to 2050',
            description:
              'Explore how Melbourne’s liveability conditions are projected to change toward 2050.',
          },
        ],
      }
    } else {
      error.value = 'We could not load the page content. Please try again.'
    }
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
        <HomeStart />
        <HomeDiscovery :cards="home.discovery_cards" />
        <HomeTutorial />
        <HomeTimeline />
        <HomeTransparency />
        <HomeFinalCTA />
      </main>
    </template>
  </div>
</template>

<style scoped>
.home-page {
  min-height: 100vh;
}
</style>
