import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('@/views/Dashboard.vue'),
  },
  {
    path: '/benchmark',
    name: 'Benchmark',
    component: () => import('@/views/Benchmark.vue'),
  },
  {
    path: '/history',
    name: 'History',
    component: () => import('@/views/History.vue'),
  },
  {
    path: '/result/:id',
    name: 'Result',
    component: () => import('@/views/Result.vue'),
  },
  {
    path: '/system',
    name: 'System',
    component: () => import('@/views/System.vue'),
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router

