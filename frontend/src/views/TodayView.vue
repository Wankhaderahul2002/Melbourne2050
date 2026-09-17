<script setup>
import AppNavbar from '@/components/AppNavbar.vue'
import LiveabilityExplorer from '@/components/liveability/LiveabilityExplorer.vue'
</script>

<template>
  <div class="today-page">
    <AppNavbar project-name="Melbourne Liveability" />

    <LiveabilityExplorer mode="today" :year="2026" />
  </div>
</template>

<style scoped>
.today-page {
  width: 100%;
  height: 100vh;

  display: flex;
  flex-direction: column;

  overflow: hidden;

  background:
    var(--color-bg);
}
</style>
