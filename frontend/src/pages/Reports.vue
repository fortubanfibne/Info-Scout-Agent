<script setup lang="ts">
import { ref, onMounted } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()
const reports = ref<any[]>([])
const loading = ref(true)

const fetchReports = async () => {
  try {
    const res = await axios.get('http://localhost:8000/api/reports?limit=30')
    reports.value = res.data.reports
  } catch (error) {
    console.error("Failed to fetch reports:", error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchReports()
})
</script>

<template>
  <div class="reports-page fade-in">
    <div class="header mb-4 flex justify-between items-center">
      <h2>📊 Daily AI Reports</h2>
      <button class="btn" @click="fetchReports">Refresh</button>
    </div>

    <div v-if="loading" class="text-center">
      <div class="loader"></div>
      <p>Loading reports...</p>
    </div>

    <div v-else-if="reports.length === 0" class="text-center">
      <p class="mt-4">No reports generated yet.</p>
    </div>

    <div v-else class="reports-grid">
      <div 
        v-for="report in reports" 
        :key="report.report_date" 
        class="card report-card"
        @click="router.push(`/reports/${report.report_date}`)"
      >
        <div class="card-header">
          <h3>📅 {{ report.report_date }}</h3>
          <span class="badge">{{ report.total_items }} items</span>
        </div>
        <p class="summary-text">{{ report.sources_summary }}</p>
        <div class="card-footer">
          <span class="date-text">Generated: {{ new Date(report.created_at).toLocaleString() }}</span>
          <span class="arrow">→</span>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
h2 {
  font-size: 2rem;
  color: #fff;
}

.reports-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 1.5rem;
  margin-top: 1.5rem;
}

.report-card {
  cursor: pointer;
  display: flex;
  flex-direction: column;
  height: 100%;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}

.card-header h3 {
  color: var(--accent);
  font-size: 1.25rem;
}

.badge {
  background: rgba(102, 126, 234, 0.2);
  color: #b0b0e5;
  padding: 0.25rem 0.75rem;
  border-radius: 999px;
  font-size: 0.85rem;
  font-weight: 600;
  border: 1px solid rgba(102, 126, 234, 0.3);
}

.summary-text {
  color: var(--text-muted);
  font-size: 0.95rem;
  flex-grow: 1;
}

.card-footer {
  margin-top: 1.5rem;
  padding-top: 1rem;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: var(--text-muted);
  font-size: 0.85rem;
}

.arrow {
  color: var(--accent);
  font-size: 1.2rem;
  transition: transform 0.3s ease;
}

.report-card:hover .arrow {
  transform: translateX(5px);
}
</style>
