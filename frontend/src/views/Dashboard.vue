<template>
  <div class="dashboard-page">
    <div class="page-title">
      <icon-dashboard class="title-icon" />
      <h1>仪表盘</h1>
    </div>

    <div class="stats-grid">
      <div class="retro-card stat-card">
        <div class="retro-card-header">
          <icon-file /> 总任务数
        </div>
        <div class="retro-card-body stat-value">{{ store.total }}</div>
      </div>
      <div class="retro-card stat-card">
        <div class="retro-card-header">
          <icon-sync /> 运行中
        </div>
        <div class="retro-card-body stat-value running">{{ store.runningTasks.length }}</div>
      </div>
      <div class="retro-card stat-card">
        <div class="retro-card-header">
          <icon-check-circle /> 已完成
        </div>
        <div class="retro-card-body stat-value completed">{{ store.completedTasks.length }}</div>
      </div>
    </div>

    <div class="retro-card">
      <div class="retro-card-header">
        <icon-clock-circle /> 最近任务
      </div>
      <div class="retro-card-body">
        <a-table :data="store.recentTasks" :pagination="false" size="small" :bordered="{ wrapper: true, cell: true }">
          <template #columns>
            <a-table-column title="ID" :width="220">
              <template #cell="{ record }">
                <span class="task-id">{{ record.id.substring(0, 36) }}...</span>
              </template>
            </a-table-column>
            <a-table-column title="模型" data-index="config.model" :width="150" />
            <a-table-column title="状态" :width="100">
              <template #cell="{ record }">
                <a-tag :color="getStatusColor(record.status)">{{ getStatusText(record.status) }}</a-tag>
              </template>
            </a-table-column>
            <a-table-column title="RPS" :width="100">
              <template #cell="{ record }">
                {{ record.result?.requests_per_second?.toFixed(2) ?? '-' }}
              </template>
            </a-table-column>
            <a-table-column title="创建时间" :width="170">
              <template #cell="{ record }">{{ formatTime(record.created_at) }}</template>
            </a-table-column>
            <a-table-column title="操作" :width="100">
              <template #cell="{ record }">
                <a-button type="text" size="small" @click="router.push(`/result/${record.id}`)">
                  <icon-eye /> 详情
                </a-button>
              </template>
            </a-table-column>
          </template>
        </a-table>
      </div>
    </div>

    <div class="actions">
      <a-button type="primary" size="large" @click="router.push('/benchmark')">
        <template #icon><icon-thunderbolt /></template>
        新建压测任务
      </a-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useBenchmarkStore } from '@/stores'
import { 
  IconDashboard, 
  IconThunderbolt, 
  IconFile, 
  IconSync, 
  IconCheckCircle, 
  IconClockCircle,
  IconEye 
} from '@arco-design/web-vue/es/icon'

const router = useRouter()
const store = useBenchmarkStore()

onMounted(() => store.fetchTasks())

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

function formatTime(isoString: string) {
  return new Date(isoString).toLocaleString('zh-CN')
}
</script>

<style scoped>
.dashboard-page {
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
}

.page-title .title-icon {
  font-size: 28px;
  color: #000080;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card .stat-value {
  font-family: var(--font-pixel);
  font-size: 48px;
  text-align: center;
  color: #000080;
}

.stat-value.running {
  color: #0066cc;
}

.stat-value.completed {
  color: #00aa00;
}

.task-id {
  font-family: var(--font-pixel);
}

.actions {
  margin-top: 24px;
}
</style>
