<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const loading = ref(true)
const triggering = ref(false)
const report = ref<any>(null)
const trends = ref<any[]>([])

const fetchDashboardData = async () => {
  loading.value = true
  try {
    const [reportsRes, trendsRes] = await Promise.all([
      axios.get('http://localhost:8000/api/reports?limit=1'),
      axios.get('http://localhost:8000/api/trends/'),
    ])
    report.value = reportsRes.data.reports?.[0] || null
    trends.value = trendsRes.data.items || []
  } catch (error) {
    console.error('Failed to load dashboard:', error)
  } finally {
    loading.value = false
  }
}

const triggerPipeline = async () => {
  triggering.value = true
  try {
    await axios.post('http://localhost:8000/api/trigger', null, { timeout: 120000 })
    await fetchDashboardData()
  } catch (error) {
    console.error('Pipeline failed:', error)
  } finally {
    triggering.value = false
  }
}

const sourceCounts = computed(() => {
  const counts: Record<string, number> = {}
  trends.value.forEach((t: any) => {
    counts[t.source] = (counts[t.source] || 0) + 1
  })
  return counts
})

const sourceColors: Record<string, string> = {
  hackernews: '#ff6600',
  github: '#555',
  techcrunch: '#00a651',
  '36kr': '#1772f6',
  producthunt: '#da552f',
}

const totalItems = computed(() => trends.value.length)

onMounted(() => {
  fetchDashboardData()
})
</script>

<template>
  <div class="dashboard-page fade-in">
    <div class="header mb-4 flex justify-between items-center">
      <h2>🦅 HawkFeedAI Dashboard</h2>
      <button class="btn" :disabled="triggering" @click="triggerPipeline">
        <span v-if="triggering" class="loader" style="width:16px;height:16px;margin:0;"></span>
        {{ triggering ? 'Running Pipeline...' : '🚀 Trigger Pipeline' }}
      </button>
    </div>

    <div v-if="loading" class="text-center">
      <div class="loader"></div>
      <p>Loading dashboard...</p>
    </div>

    <template v-else>
      <!-- Stats Cards -->
      <div class="stats-grid">
        <div class="card stat-card" @click="router.push('/trends')">
          <div class="stat-icon">🔥</div>
          <div class="stat-value">{{ totalItems }}</div>
          <div class="stat-label">Today's Hot Topics</div>
        </div>
        <div class="card stat-card" @click="router.push('/reports')">
          <div class="stat-icon">📊</div>
          <div class="stat-value">{{ Object.keys(sourceCounts).length }}</div>
          <div class="stat-label">Active Sources</div>
        </div>
        <div class="card stat-card">
          <div class="stat-icon">🧠</div>
          <div class="stat-value">{{ report ? 'Ready' : '—' }}</div>
          <div class="stat-label">AI Analysis Status</div>
        </div>
        <div class="card stat-card" @click="report && router.push(`/reports/${report.report_date}`)">
          <div class="stat-icon">📅</div>
          <div class="stat-value">{{ report ? report.report_date : 'None' }}</div>
          <div class="stat-label">Latest Report</div>
        </div>
      </div>

      <!-- Source Breakdown -->
      <div class="card source-breakdown mt-4">
        <h3 class="section-title mb-2">📡 Data Source Breakdown</h3>
        <div class="bars-container">
          <div v-for="(count, source) in sourceCounts" :key="source" class="bar-row">
            <div class="bar-label">{{ source }}</div>
            <div class="bar-track">
              <div
                class="bar-fill"
                :style="{
                  width: (count / totalItems * 100) + '%',
                  background: sourceColors[source as string] || 'var(--accent)',
                }"
              ></div>
            </div>
            <div class="bar-count">{{ count }}</div>
          </div>
        </div>
      </div>

      <!-- Latest Trends Preview -->
      <div class="card mt-4">
        <div class="flex justify-between items-center mb-2">
          <h3 class="section-title">🔥 Top Trends Today</h3>
          <a class="view-all" @click="router.push('/trends')">View All →</a>
        </div>
        <div class="preview-list">
          <a
            v-for="trend in trends.slice(0, 8)"
            :key="trend.id"
            :href="trend.url"
            target="_blank"
            class="preview-item"
          >
            <span class="preview-badge" :style="{ background: sourceColors[trend.source] || 'var(--accent)' }">{{ trend.source }}</span>
            <span class="preview-title">{{ trend.title }}</span>
          </a>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
h2 { font-size: 2rem; color: #fff; }

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.stat-card {
  text-align: center;
  cursor: pointer;
  padding: 2rem 1.5rem;
}

.stat-icon { font-size: 2.5rem; margin-bottom: 0.5rem; }
.stat-value {
  font-size: 2rem;
  font-weight: 800;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.stat-label { color: var(--text-muted); margin-top: 0.3rem; font-size: 0.9rem; }

.section-title { color: #fff; font-size: 1.3rem; }

.source-breakdown { padding: 2rem; }

.bars-container { display: flex; flex-direction: column; gap: 1rem; margin-top: 1rem; }

.bar-row { display: flex; align-items: center; gap: 1rem; }

.bar-label {
  width: 100px;
  color: var(--text-muted);
  font-weight: 600;
  text-align: right;
  font-size: 0.9rem;
}

.bar-track {
  flex: 1;
  height: 24px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 12px;
  overflow: hidden;
}

.bar-fill {
  height: 100%;
  border-radius: 12px;
  transition: width 1s cubic-bezier(0.25, 0.8, 0.25, 1);
}

.bar-count {
  width: 30px;
  color: #fff;
  font-weight: 700;
  font-size: 0.95rem;
}

.view-all {
  color: var(--accent);
  cursor: pointer;
  font-weight: 600;
  transition: color 0.3s ease;
}
.view-all:hover { color: #a18cd1; }

.preview-list { display: flex; flex-direction: column; gap: 0.75rem; }

.preview-item {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.6rem 0;
  border-bottom: 1px solid var(--border);
  text-decoration: none;
  color: #e2e8f0;
  transition: color 0.3s ease;
}

.preview-item:hover { color: #a18cd1; }
.preview-item:last-child { border-bottom: none; }

.preview-badge {
  padding: 0.15rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 700;
  color: #fff;
  white-space: nowrap;
}

.preview-title {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
