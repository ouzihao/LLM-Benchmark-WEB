<template>
  <div class="result-page">
    <div class="page-title">
      <icon-bar-chart class="title-icon" />
      <h1>压测结果</h1>
      <a-space>
        <a-button 
          type="primary" 
          :disabled="!task || task.status === 'running' || task.status === 'pending'" 
          @click="handleRerun"
        >
          <template #icon><icon-redo /></template>
          重新运行
        </a-button>
        <a-button @click="router.back()">
          <template #icon><icon-left /></template>
          返回
        </a-button>
      </a-space>
    </div>

    <a-spin :loading="store.loading" style="width: 100%">
      <template v-if="task">
        <div class="status-section">
          <a-tag :color="getStatusColor(task.status)" size="large">
            <template #icon>
              <icon-sync v-if="task.status === 'running'" spin />
              <icon-check-circle v-else-if="task.status === 'completed'" />
              <icon-close-circle v-else-if="task.status === 'failed'" />
              <icon-clock-circle v-else-if="task.status === 'pending'" />
              <icon-minus-circle v-else />
            </template>
            {{ getStatusText(task.status) }}
          </a-tag>
          <a-progress 
            v-if="task.status === 'running'" 
            :percent="task.progress / 100" 
            :show-text="true" 
            style="width: 200px; margin-left: 16px" 
          />
          <a-button 
            v-if="task.status === 'running'" 
            status="danger" 
            size="small" 
            @click="handleCancel" 
            style="margin-left: 16px"
          >
            <icon-pause /> 取消
          </a-button>
        </div>

        <div class="retro-card config-card">
          <div class="retro-card-header">
            <icon-settings /> 配置信息
          </div>
          <div class="retro-card-body">
            <a-descriptions :column="3" bordered>
              <a-descriptions-item label="模型">
                 {{ task.config.model }}
              </a-descriptions-item>
              <a-descriptions-item label="请求总数">
                 {{ task.config.num_requests }}
              </a-descriptions-item>
              <a-descriptions-item label="并发数">
                 {{ task.config.concurrency }}
              </a-descriptions-item>
              <a-descriptions-item label="服务地址">
                {{ task.config.llm_url }}
              </a-descriptions-item>
              <a-descriptions-item label="超时时间">
                 {{ task.config.request_timeout }}s
              </a-descriptions-item>
              <a-descriptions-item label="输出Token">
                 {{ task.config.output_tokens }}
              </a-descriptions-item>
            </a-descriptions>
          </div>
        </div>

        <template v-if="task.result">
          <div class="metrics-grid">
            <div class="retro-card metric-card">
              <div class="retro-card-header">
                 RPS
              </div>
              <div class="retro-card-body">
                <div class="metric-value">{{ task.result.requests_per_second?.toFixed(2) ?? '-' }}</div>
                <div class="metric-label">请求/秒</div>
              </div>
            </div>
            <div class="retro-card metric-card">
              <div class="retro-card-header">
                 平均延迟
              </div>
              <div class="retro-card-body">
                <div class="metric-value">{{ (task.result.latency?.average * 1000)?.toFixed(0) ?? '-' }}</div>
                <div class="metric-label">毫秒</div>
              </div>
            </div>
            <div class="retro-card metric-card">
              <div class="retro-card-header">
                 平均 TPS
              </div>
              <div class="retro-card-body">
                <div class="metric-value">{{ task.result.tokens_per_second?.average?.toFixed(1) ?? '-' }}</div>
                <div class="metric-label">Token/秒</div>
              </div>
            </div>
            <div class="retro-card metric-card">
              <div class="retro-card-header">
                 TTFT
              </div>
              <div class="retro-card-body">
                <div class="metric-value">{{ (task.result.time_to_first_token?.average * 1000)?.toFixed(0) ?? '-' }}</div>
                <div class="metric-label">毫秒</div>
              </div>
            </div>
          </div>

          <div class="retro-card">
            <div class="retro-card-header">
              <icon-bar-chart /> 详细统计
            </div>
            <div class="retro-card-body">
              <a-table :data="detailData" :pagination="false" :bordered="{ wrapper: true, cell: true }">
                <template #columns>
                  <a-table-column title="指标" data-index="metric" :width="200" />
                  <a-table-column title="平均值" data-index="average" :width="150" />
                  <a-table-column title="P50" data-index="p50" :width="150" />
                  <a-table-column title="P95" data-index="p95" :width="150" />
                  <a-table-column title="P99" data-index="p99" :width="150" />
                </template>
              </a-table>
            </div>
          </div>
        </template>

        <div v-if="task.error" class="retro-card error-card">
          <div class="retro-card-header">
            <icon-close-circle /> 错误信息
          </div>
          <div class="retro-card-body error-content">{{ task.error }}</div>
        </div>
      </template>
    </a-spin>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Message } from '@arco-design/web-vue'
import { useBenchmarkStore } from '@/stores'
import { 
  IconBarChart,
  IconRedo,
  IconLeft,
  IconSync,
  IconCheckCircle,
  IconCloseCircle,
  IconClockCircle,
  IconMinusCircle,
  IconPause,
  IconSettings,
  IconRobot,
  IconSend,
  IconThunderbolt,
  IconLink,
  IconCode,
  IconFire,
  IconDoubleRight
} from '@arco-design/web-vue/es/icon'

const route = useRoute()
const router = useRouter()
const store = useBenchmarkStore()

const taskId = computed(() => route.params.id as string)
const task = computed(() => store.currentTask)

const detailData = computed(() => {
  if (!task.value?.result) return []
  const r = task.value.result
  return [
    { 
      metric: '延迟 (秒)', 
      average: r.latency?.average?.toFixed(3), 
      p50: r.latency?.p50?.toFixed(3), 
      p95: r.latency?.p95?.toFixed(3), 
      p99: r.latency?.p99?.toFixed(3) 
    },
    { 
      metric: 'Token/秒', 
      average: r.tokens_per_second?.average?.toFixed(2), 
      p50: r.tokens_per_second?.p50?.toFixed(2), 
      p95: r.tokens_per_second?.p95?.toFixed(2), 
      p99: r.tokens_per_second?.p99?.toFixed(2) 
    },
    { 
      metric: 'TTFT (秒)', 
      average: r.time_to_first_token?.average?.toFixed(3), 
      p50: r.time_to_first_token?.p50?.toFixed(3), 
      p95: r.time_to_first_token?.p95?.toFixed(3), 
      p99: r.time_to_first_token?.p99?.toFixed(3) 
    },
  ]
})

onMounted(() => {
  store.fetchTask(taskId.value)
  store.startPolling(taskId.value)
})

onUnmounted(() => store.stopPolling())

function getStatusColor(status: string) {
  const colors: Record<string, string> = { 
    pending: 'gray', 
    running: 'blue', 
    completed: 'green', 
    failed: 'red', 
    cancelled: 'orange' 
  }
  return colors[status] || 'gray'
}

function getStatusText(status: string) {
  const texts: Record<string, string> = { 
    pending: '等待中', 
    running: '运行中', 
    completed: '已完成', 
    failed: '失败', 
    cancelled: '已取消' 
  }
  return texts[status] || status
}

async function handleCancel() {
  try {
    await store.cancelTask(taskId.value)
    Message.success('任务已取消')
  } catch {
    Message.error('取消失败')
  }
}

async function handleRerun() {
  if (!task.value) return
  try {
    const response = await store.rerunTask(task.value.id)
    Message.success('任务已重新运行')
    router.push(`/result/${response.task_id}`)
  } catch {
    Message.error('重新运行任务失败')
  }
}
</script>

<style scoped>
.result-page {
  padding: 24px;
}

.page-title {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.page-title h1 {
  margin: 0;
  font-family: var(--font-pixel);
  font-size: 24px;
  flex: 1;
}

.page-title .title-icon {
  font-size: 28px;
  color: #000080;
}

.status-section {
  display: flex;
  align-items: center;
  margin-bottom: 16px;
}

.config-card {
  margin-bottom: 16px;
}

.metrics-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 16px;
}

.metric-card .retro-card-body {
  text-align: center;
  padding: 24px;
}

.metric-value {
  font-family: var(--font-pixel);
  font-size: 36px;
  color: #000080;
}

.metric-label {
  font-size: 14px;
  color: #666;
  margin-top: 8px;
}

.error-card .retro-card-header {
  background: linear-gradient(90deg, #aa0000 0%, #ff4444 100%);
}

.error-content {
  font-family: var(--font-pixel);
  color: #aa0000;
}
</style>
