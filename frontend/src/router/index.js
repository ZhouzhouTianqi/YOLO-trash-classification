import { createRouter, createWebHistory } from 'vue-router'

// 按需加载视图组件
const Dashboard = () => import('@/views/Dashboard.vue')
const Realtime = () => import('@/views/Realtime.vue')
const History = () => import('@/views/History.vue')       // 如果暂时没有，可忽略
const SystemMonitor = () => import('@/views/SystemMonitor.vue')

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard
  },
  {
    path: '/dashboard',
    name: 'DashboardPage',
    component: Dashboard
  },
  {
    path: '/realtime',
    name: 'Realtime',
    component: Realtime
  },
  {
    path: '/history',
    name: 'History',
    component: History
  },
  {
    path: '/monitor',
    name: 'Monitor',
    component: SystemMonitor
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
