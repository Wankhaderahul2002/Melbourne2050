<script setup>
import { ref } from 'vue'


defineProps({
  data: {
    type: Object,
    required: true,
  },
})

const failedImages = ref(new Set())

function handleImageError(memberId) {
  failedImages.value = new Set([
    ...failedImages.value,
    memberId,
  ])
}

function getInitials(name = '') {
  return name
    .split(' ')
    .filter(Boolean)
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase()
}
</script>


<template>
  <section id="team" class="team-section" aria-labelledby="team-heading">
    <div class="team-container">

      <div class="team-intro">
        <span v-if="data.eyebrow" class="eyebrow">
          <span class="eyebrow-dot" aria-hidden="true" />
          {{ data.eyebrow }}
        </span>

        <h2 id="team-heading">
          {{ data.heading }}
        </h2>

        <p v-if="data.description" class="team-description">
          {{ data.description }}
        </p>
      </div>

      <div v-if=" Array.isArray(data.members) && data.members.length " class="team-grid">
        <article v-for="member in data.members" :key="member.id" class="team-member">

          <div class="member-image-wrap">
            <img v-if="member.image && !failedImages.has(member.id)" :src="member.image" :alt="`${member.name}, ${member.discipline}`" class="member-image" loading="lazy" @error="handleImageError(member.id)">

            <div v-else class="member-image-fallback" aria-hidden="true">
              {{ getInitials(member.name) }}
            </div>

            <span v-if="member.discipline_short" class="discipline-badge">
              {{ member.discipline_short }}
            </span>
          </div>

          <div class="member-details">
            <h3>
              {{ member.name }}
            </h3>

            <p>
              {{ member.discipline }}
            </p>
          </div>
        </article>
      </div>

      <div v-else class="team-empty">
        Team information is currently unavailable.
      </div>
    </div>
  </section>
</template>


<style scoped>
.team-section {
  scroll-margin-top: 92px;
  padding: 96px 24px;
  background: #f4f7f5;
}

.team-container {
  width: min(1220px, 100%);
  margin: 0 auto;
}

.team-intro {
  max-width: 760px;
  margin-bottom: 50px;
}

.eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  margin-bottom: 18px;
  color: var(--color-primary);
  font-size: 10px;
  font-weight: 800;
  letter-spacing: 0.14em;
  text-transform: uppercase;
}

.eyebrow-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-primary);
}

h2 {
  max-width: 720px;
  margin: 0 0 20px;
  color: var(--color-text);
  font-size: clamp(34px, 4vw, 52px);
  font-weight: 760;
  line-height: 1.08;
  letter-spacing: -0.04em;
}

.team-description {
  max-width: 700px;
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 15px;
  line-height: 1.8;
}

.team-grid {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 18px;
}

.team-member {
  min-width: 0;
}

.member-image-wrap {
  position: relative;
  aspect-ratio: 4 / 5;
  overflow: hidden;
  border-radius: 14px;
  background: #dfe8e4;
}

.member-image {
  width: 100%;
  height: 100%;
  display: block;
  object-fit: cover;
  object-position: center;
}

.member-image-fallback {
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  background: linear-gradient(145deg, #dce9e5, #edf3f1);
  color: var(--color-primary);
  font-size: 28px;
  font-weight: 800;
  letter-spacing: -0.04em;
}

.discipline-badge {
  position: absolute;
  left: 12px;
  bottom: 12px;
  min-width: 34px;
  min-height: 28px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 9px;
  border: 1px solid rgba(255, 255, 255, 0.4);
  border-radius: 6px;
  background: rgba(20, 71, 64, 0.86);
  color: #ffffff;
  font-size: 9px;
  font-weight: 800;
  letter-spacing: 0.06em;
  backdrop-filter: blur(6px);
  -webkit-backdrop-filter: blur(6px);
}

.member-details {
  padding: 16px 2px 0;
}

.member-details h3 {
  margin: 0 0 5px;
  color: var(--color-text);
  font-size: 15px;
  font-weight: 700;
}

.member-details p {
  margin: 0;
  color: var(--color-text-secondary);
  font-size: 10px;
  line-height: 1.5;
}

.team-empty {
  padding: 24px;
  border: 1px dashed var(--color-border);
  border-radius: 12px;
  color: var(--color-text-secondary);
  font-size: 11px;
  text-align: center;
}

@media (max-width: 1050px) {
  .team-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (max-width: 760px) {
  .team-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .team-section {
    scroll-margin-top: 125px;
    padding: 60px 16px;
  }

  .team-intro {
    margin-bottom: 36px;
  }

  h2 {
    font-size: 36px;
  }

  .team-description {
    font-size: 14px;
  }

  .team-grid {
    gap: 22px 12px;
  }

  .member-image-wrap {
    border-radius: 11px;
  }

  .discipline-badge {
    left: 9px;
    bottom: 9px;
  }
}

@media (max-width: 390px) {
  .team-grid {
    grid-template-columns: 1fr;
  }

  .member-image-wrap {
    max-width: 300px;
  }
}
</style>
