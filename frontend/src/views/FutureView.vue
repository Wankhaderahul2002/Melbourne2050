<script setup>
import { ref } from 'vue'

import AppNavbar from '@/components/AppNavbar.vue'
import LiveabilityExplorer from '@/components/liveability/LiveabilityExplorer.vue'

const selectedYear = ref(2027)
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
