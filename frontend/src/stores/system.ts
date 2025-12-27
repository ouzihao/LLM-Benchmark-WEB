import { defineStore } from 'pinia'
import { ref } from 'vue'
import { systemApi, type SystemInfo } from '@/api'

export const useSystemStore = defineStore('system', () => {
  const systemInfo = ref<SystemInfo | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const isHealthy = ref(false)

  async function fetchSystemInfo() {
    loading.value = true
    error.value = null
    try {
      systemInfo.value = await systemApi.getInfo()
    } catch (e: any) {
      error.value = e.message || '获取系统信息失败'
    } finally {
      loading.value = false
    }
  }

  async function checkHealth() {
    try {
      const response = await systemApi.health()
      isHealthy.value = response.status === 'healthy'
    } catch {
      isHealthy.value = false
    }
  }

  function formatBytes(bytes: number): string {
    if (bytes === 0) return '0 Bytes'
    const k = 1024
    const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB']
    const i = Math.floor(Math.log(bytes) / Math.log(k))
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
  }

  return { systemInfo, loading, error, isHealthy, fetchSystemInfo, checkHealth, formatBytes }
})

