<script setup>
import { onMounted, ref } from 'vue'
import api from '@/services/api'

const loading = ref(true)
const error = ref(null)
const backendStatus = ref(null)

onMounted(async () => {
  try {
    backendStatus.value = await api.get('/health/')
  } catch (err) {
    console.error(err)
    error.value = 'Unable to connect to the backend.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main>
    <h1>Melbourne 2050</h1>
    <p>Future Liveability Simulator</p>

    <p v-if="loading">Connecting to backend...</p>

    <p v-else-if="error">
      {{ error }}
    </p>

    <div v-else>
      <p>Frontend is running successfully.</p>
      <p>Backend status: {{ backendStatus.status }}</p>
      <p>Service: {{ backendStatus.service }}</p>
    </div>
  </main>
</template>

<style scoped>
main {
  max-width: 900px;
  margin: 80px auto;
  padding: 24px;
  font-family: Arial, sans-serif;
}

h1 {
  font-size: 42px;
  margin-bottom: 8px;
}

p {
  font-size: 18px;
}
</style>
