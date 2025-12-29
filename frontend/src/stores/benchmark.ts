import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { benchmarkApi, type Task, type BenchmarkConfig, type TaskListResponse } from '@/api'

export const useBenchmarkStore = defineStore('benchmark', () => {
  const tasks = ref<Task[]>([])
  const currentTask = ref<Task | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const total = ref(0)

  const runningTasks = computed(() => tasks.value.filter(t => t.status === 'running'))
  const completedTasks = computed(() => tasks.value.filter(t => t.status === 'completed'))
  const recentTasks = computed(() => tasks.value.slice(0, 5))

  async function fetchTasks(limit = 50, offset = 0) {
    loading.value = true
    error.value = null
    try {
      const response: TaskListResponse = await benchmarkApi.list(limit, offset)
      tasks.value = response.tasks
      total.value = response.total
    } catch (e: any) {
      error.value = e.message || '获取任务列表失败'
    } finally {
      loading.value = false
    }
  }

  async function fetchTask(taskId: string) {
    loading.value = true
    error.value = null
    try {
      currentTask.value = await benchmarkApi.get(taskId)
    } catch (e: any) {
      error.value = e.message || '获取任务详情失败'
    } finally {
      loading.value = false
    }
  }

  async function createTask(config: BenchmarkConfig) {
    loading.value = true
    error.value = null
    try {
      const response = await benchmarkApi.create(config)
      await fetchTasks()
      return response
    } catch (e: any) {
      error.value = e.message || '创建任务失败'
      throw e
    } finally {
      loading.value = false
    }
  }

  async function deleteTask(taskId: string) {
    try {
      await benchmarkApi.delete(taskId)
      tasks.value = tasks.value.filter(t => t.id !== taskId)
      if (currentTask.value?.id === taskId) {
        currentTask.value = null
      }
    } catch (e: any) {
      error.value = e.message || '删除任务失败'
      throw e
    }
  }

  async function cancelTask(taskId: string) {
    try {
      await benchmarkApi.cancel(taskId)
      await fetchTask(taskId)
    } catch (e: any) {
      error.value = e.message || '取消任务失败'
      throw e
    }
  }

  async function rerunTask(taskId: string) {
    try {
      const response = await benchmarkApi.rerun(taskId)
      await fetchTasks()
      return response
    } catch (e: any) {
      error.value = e.message || '重新运行任务失败'
      throw e
    }
  }

  let pollTimer: ReturnType<typeof setInterval> | null = null

  function startPolling(taskId: string, interval = 3000) {
    stopPolling()
    // pollInterval = window.setInterval(async () => {
    //   await fetchTask(taskId)
    //   if (currentTask.value && ['completed', 'failed', 'cancelled'].includes(currentTask.value.status)) {
    //     stopPolling()
    //   }
    // }, interval)
    pollTimer = setInterval(async () => {
      await fetchTask(taskId)
      if (currentTask.value && currentTask.value.status in ['completed', 'failed', 'cancelled']) {
        stopPolling()
      }
    }, interval)
  }

  function stopPolling() {
    if (pollTimer) {
      clearInterval(pollTimer)
      pollTimer = null
    }
  }

  return {
    tasks, currentTask, loading, error, total,
    runningTasks, completedTasks, recentTasks,
    fetchTasks, fetchTask, createTask, deleteTask, cancelTask, rerunTask,
    startPolling, stopPolling,
  }
})
