<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

const route = useRoute()
const router = useRouter()
const date = route.params.date as string

const report = ref<any>(null)
const loading = ref(true)
const parsedContent = ref('')

const fetchReportData = async () => {
  try {
    const res = await axios.get(`http://localhost:8000/api/reports/${date}`)
    report.value = res.data
    
    if (res.data.daily_summary_md) {
      const rawHtml = await marked.parse(res.data.daily_summary_md)
      parsedContent.value = DOMPurify.sanitize(rawHtml as string, { ALLOWED_TAGS: ['h1', 'h2', 'h3', 'p', 'ul', 'li', 'ol', 'strong', 'em', 'a', 'blockquote', 'br', 'hr', 'code', 'pre'] })
    }
  } catch (error) {
    console.error("Failed to fetch report detail:", error)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchReportData()
})
</script>

<template>
  <div class="report-detail fade-in">
    <button class="btn btn-back mb-4" @click="router.push('/reports')">← Back to Reports</button>
    
    <div v-if="loading" class="text-center">
      <div class="loader"></div>
      <p>Loading AI Analysis...</p>
    </div>

    <div v-else-if="!report" class="text-center">
      <p class="mt-4 text-red">Report not found for this date.</p>
    </div>

    <div v-else class="report-content">
      <div class="report-header">
        <h1>{{ report.report_date }} AI Insight Report</h1>
        <p class="meta">Processed {{ report.total_items }} items from {{ report.sources_summary }}</p>
      </div>

      <div v-if="parsedContent" class="markdown-body card mt-4" v-html="parsedContent"></div>
      <div v-else class="card mt-4 text-center">
        <p>No AI analysis text available.</p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.btn-back {
  background: rgba(255, 255, 255, 0.1);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.btn-back:hover {
  background: rgba(255, 255, 255, 0.2);
}

.report-header {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.2), rgba(118, 75, 162, 0.2));
  padding: 2rem;
  border-radius: 16px;
  border: 1px solid var(--accent-glow);
  text-align: center;
}

.report-header h1 {
  font-size: 2.5rem;
  margin-bottom: 0.5rem;
  background: linear-gradient(135deg, #a18cd1, #fbc2eb);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}

.meta {
  color: var(--text-muted);
  font-size: 1.1rem;
}

/* Base markdown styles to make the AI output beautiful */
.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  color: #fff;
  margin-top: 1.5rem;
  margin-bottom: 1rem;
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.5rem;
}

.markdown-body :deep(p) {
  margin-bottom: 1.2rem;
  line-height: 1.8;
  color: #e2e8f0;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  margin-left: 2rem;
  margin-bottom: 1.5rem;
  color: #e2e8f0;
}

.markdown-body :deep(li) {
  margin-bottom: 0.5rem;
}

.markdown-body :deep(strong) {
  color: #fff;
  font-weight: 700;
  background: rgba(102, 126, 234, 0.15);
  padding: 0 4px;
  border-radius: 4px;
}

.markdown-body :deep(blockquote) {
  border-left: 4px solid var(--accent);
  padding-left: 1rem;
  margin-left: 0;
  color: var(--text-muted);
  font-style: italic;
  background: rgba(0, 0, 0, 0.2);
  padding: 1rem;
  border-radius: 4px;
}
</style>
