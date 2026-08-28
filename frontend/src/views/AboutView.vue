<script setup>
import { onMounted, ref } from 'vue'
import api from '@/services/api'

const members = ref([])
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const response = await api.get('/team/')
    members.value = response.data
  } catch (err) {
    console.error(err)
    error.value = 'Unable to load team members.'
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main>
    <h1>About Us</h1>
    <p class="intro">Meet the team behind Melbourne 2050.</p>

    <p v-if="loading">Loading team members...</p>

    <p v-else-if="error">
      {{ error }}
    </p>

    <div v-else class="team-grid">
      <article
        v-for="member in members"
        :key="member.id"
        class="team-card"
      >
        <img
          v-if="member.image_url"
          :src="member.image_url"
          :alt="member.name"
          class="team-image"
        />

        <div v-else class="image-placeholder">
          {{ member.name.charAt(0) }}
        </div>

        <h2>{{ member.name }}</h2>
        <h3>{{ member.role }}</h3>
        <p>{{ member.bio }}</p>
      </article>
    </div>
  </main>
</template>

<style scoped>
main {
  max-width: 1100px;
  margin: 60px auto;
  padding: 24px;
  font-family: Arial, sans-serif;
}

h1 {
  font-size: 42px;
  margin-bottom: 8px;
}

.intro {
  font-size: 18px;
  margin-bottom: 40px;
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 24px;
}

.team-card {
  border: 1px solid #ddd;
  border-radius: 12px;
  padding: 24px;
}

.team-image,
.image-placeholder {
  width: 90px;
  height: 90px;
  border-radius: 50%;
  margin-bottom: 16px;
}

.team-image {
  object-fit: cover;
}

.image-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #eee;
  font-size: 32px;
  font-weight: bold;
}

h2 {
  margin: 0 0 6px;
}

h3 {
  margin: 0 0 12px;
  font-size: 16px;
  font-weight: normal;
}

p {
  line-height: 1.5;
}
</style>
