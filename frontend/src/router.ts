import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from './pages/Dashboard.vue'
import Reports from './pages/Reports.vue'
import ReportDetail from './pages/ReportDetail.vue'
import Trends from './pages/Trends.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/reports',
    name: 'Reports',
    component: Reports
  },
  {
    path: '/reports/:date',
    name: 'ReportDetail',
    component: ReportDetail
  },
  {
    path: '/trends',
    name: 'Trends',
    component: Trends
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
