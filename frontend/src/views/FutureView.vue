<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'

import AppNavbar from '@/components/AppNavbar.vue'
import LiveabilityExplorer from '@/components/liveability/LiveabilityExplorer.vue'

const route = useRoute()

function getRouteYear() {
  const year = Number(route.query.year)
  return Number.isFinite(year) ? year : 2027
}

const selectedYear = ref(getRouteYear())

watch(
  () => route.query.year,
  () => { selectedYear.value = getRouteYear() },
)
</script>

<template>
  <div class="future-page">
    <AppNavbar project-name="Melbourne Liveability" />

    <LiveabilityExplorer v-model:year="selectedYear" mode="future" />
  </div>
</template>

<style scoped>
.future-page {
  width: 100%;
  height: 100vh;

  display: flex;
  flex-direction: column;

  overflow: hidden;

  background:
    var(--color-bg);
}
</style>
