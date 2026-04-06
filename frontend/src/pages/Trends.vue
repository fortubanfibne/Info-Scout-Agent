<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'

const trends = ref<any[]>([])
const loading = ref(true)

const fetchTrends = async () => {
  try {
    const res = await axios.get('http://localhost:8000/api/trends?limit=50')
    trends.value = res.data.items
  } catch (error) {
    console.error("Failed to fetch trends:", error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchTrends()
})

const getSourceBadgeColor = (source: string) => {
  switch(source.toLowerCase()) {
    case 'hackernews': return 'bg-orange';
    case 'github': return 'bg-gray';
    case 'techcrunch': return 'bg-green';
    case '36kr': return 'bg-blue';
    default: return 'bg-purple';
  }
}
</script>

<template>
  <div class="trends-page fade-in">
    <div class="header mb-4 flex justify-between items-center">
      <h2>🔥 Live Tech Trends</h2>
      <button class="btn" @click="fetchTrends">Refresh Feed</button>
    </div>

    <div v-if="loading" class="text-center">
      <div class="loader"></div>
      <p>Loading hot topics...</p>
    </div>

    <div v-else class="feed-container">
      <a 
        v-for="trend in trends" 
        :key="trend.id" 
        :href="trend.url" 
        target="_blank" 
        class="card trend-card"
      >
        <div class="flex justify-between items-start gap-4">
          <div class="content-left">
            <h3 class="trend-title">{{ trend.title }}</h3>
            <div class="metadata mt-2">
              <span :class="['badge-source', getSourceBadgeColor(trend.source)]">{{ trend.source }}</span>
              <span class="score" v-if="trend.score">Score: {{ trend.score }}</span>
              <span class="time">{{ new Date(trend.published_at).toLocaleString() }}</span>
            </div>
            <p v-if="trend.summary" class="trend-summary mt-2">{{ trend.summary }}</p>
          </div>
          <div class="arrow-icon">↗</div>
        </div>
      </a>
    </div>
  </div>
</template>

<style scoped>
h2 {
  font-size: 2rem;
  color: #fff;
}

.feed-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.trend-card {
  text-decoration: none;
  color: inherit;
  display: block;
}

.trend-card:hover .trend-title {
  color: #a18cd1;
}

.trend-card:hover .arrow-icon {
  transform: translate(3px, -3px);
  color: #a18cd1;
}

.trend-title {
  font-size: 1.25rem;
  line-height: 1.4;
  color: #fff;
  transition: color 0.3s ease;
}

.trend-summary {
  font-size: 0.95rem;
  color: var(--text-muted);
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.metadata {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-size: 0.85rem;
}

.badge-source {
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  font-weight: 600;
  color: #fff;
}

.bg-orange { background: rgba(255, 102, 0, 0.8); }
.bg-gray { background: rgba(85, 85, 85, 0.8); }
.bg-green { background: rgba(0, 166, 81, 0.8); }
.bg-blue { background: rgba(23, 114, 246, 0.8); }
.bg-purple { background: var(--accent); }

.score, .time {
  color: var(--text-muted);
}

.arrow-icon {
  font-size: 1.5rem;
  color: var(--text-muted);
  transition: all 0.3s ease;
}
</style>
