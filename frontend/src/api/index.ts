/**
 * API 客户端封装
 */
import axios, { type AxiosInstance, type AxiosResponse } from 'axios'

const apiClient: AxiosInstance = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json',
  },
})

apiClient.interceptors.request.use(
  (config) => config,
  (error) => Promise.reject(error)
)

apiClient.interceptors.response.use(
  (response: AxiosResponse) => response.data,
  (error) => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export interface BenchmarkConfig {
  llm_url: string
  api_key: string
  model: string
  num_requests: number
  concurrency: number
  request_timeout: number
  output_tokens: number
  use_long_context: boolean
}

export interface MetricStats {
  average: number
  p50: number | null
  p95: number | null
  p99: number | null
}

export interface BenchmarkResult {
  total_requests: number
  successful_requests: number
  concurrency: number
  request_timeout: number
  max_output_tokens: number
  use_long_context: boolean
  model: string
  total_time: number
  requests_per_second: number
  total_output_tokens: number
  latency: MetricStats
  tokens_per_second: MetricStats
  time_to_first_token: MetricStats
}

export interface Task {
  id: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled'
  config: BenchmarkConfig
  created_at: string
  updated_at: string
  started_at: string | null
  completed_at: string | null
  result: BenchmarkResult | null
  error: string | null
  progress: number
}

export interface TaskListResponse {
  tasks: Task[]
  total: number
}

export interface CreateTaskResponse {
  task_id: string
  message: string
}

export interface SystemInfo {
  platform: string
  platform_release: string
  platform_version: string
  architecture: string
  processor: string
  cpu_count: number
  cpu_percent: number
  memory_total: number
  memory_available: number
  memory_percent: number
  python_version: string
}

export const benchmarkApi = {
  create(config: BenchmarkConfig): Promise<CreateTaskResponse> {
    return apiClient.post('/benchmarks', config)
  },
  list(limit = 50, offset = 0): Promise<TaskListResponse> {
    return apiClient.get('/benchmarks', { params: { limit, offset } })
  },
  get(taskId: string): Promise<Task> {
    return apiClient.get(`/benchmarks/${taskId}`)
  },
  delete(taskId: string): Promise<{ message: string }> {
    return apiClient.delete(`/benchmarks/${taskId}`)
  },
  cancel(taskId: string): Promise<{ message: string }> {
    return apiClient.post(`/benchmarks/${taskId}/cancel`)
  },
  rerun(taskId: string): Promise<CreateTaskResponse> {
    return apiClient.post(`/benchmarks/${taskId}/rerun`)
  },
}

export const systemApi = {
  getInfo(): Promise<SystemInfo> {
    return apiClient.get('/system/info')
  },
  health(): Promise<{ status: string }> {
    return apiClient.get('/system/health')
  },
}

export default apiClient

