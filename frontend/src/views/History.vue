<template>
  <div class="history-page">
    <div class="page-title">
      <icon-history class="title-icon" />
      <h1>历史记录</h1>
      <a-button type="primary" @click="store.fetchTasks()" :loading="store.loading">
        <template #icon><icon-refresh /></template>
        刷新
      </a-button>
    </div>

    <div class="retro-card">
      <div class="retro-card-header">
        <icon-list /> 任务列表
      </div>
      <div class="retro-card-body">
        <a-table 
          :data="store.tasks" 
          :loading="store.loading" 
          :pagination="{ pageSize: 15 }" 
          :bordered="{ wrapper: true, cell: true }"
        >
          <template #columns>
            <a-table-column title="任务ID" :width="140">
              <template #cell="{ record }">
                <span class="task-id">{{ record.id.substring(0, 8) }}...</span>
              </template>
            </a-table-column>
            <a-table-column title="模型" :width="150">
              <template #cell="{ record }">
                 {{ record.config.model }}
              </template>
            </a-table-column>
            <a-table-column title="配置" :width="180">
              <template #cell="{ record }">
                 {{ record.config.num_requests }} 请求 / {{ record.config.concurrency }} 并发
              </template>
            </a-table-column>
            <a-table-column title="状态" :width="140">
              <template #cell="{ record }">
                <a-tag :color="getStatusColor(record.status)">
                  <template #icon>
                    <icon-sync v-if="record.status === 'running'" spin />
                    <icon-check-circle v-else-if="record.status === 'completed'" />
                    <icon-close-circle v-else-if="record.status === 'failed'" />
                    <icon-clock-circle v-else-if="record.status === 'pending'" />
                    <icon-minus-circle v-else />
                  </template>
                  {{ getStatusText(record.status) }}
                </a-tag>
                <a-progress 
                  v-if="record.status === 'running'" 
                  :percent="record.progress / 100" 
                  size="small" 
                  style="width: 60px; margin-left: 8px" 
                />
              </template>
            </a-table-column>
            <a-table-column title="RPS" :width="100">
              <template #cell="{ record }">
                <span v-if="record.result?.requests_per_second">
                  {{ record.result.requests_per_second.toFixed(2) }}
                </span>
                <span v-else>-</span>
              </template>
            </a-table-column>
            <a-table-column title="创建时间" :width="170">
              <template #cell="{ record }">
                 {{ formatTime(record.created_at) }}
              </template>
            </a-table-column>
            <a-table-column title="操作" :width="200" fixed="right">
              <template #cell="{ record }">
                <a-space>
                  <a-button type="text" size="small" @click="router.push(`/result/${record.id}`)">
                    <icon-eye /> 详情
                  </a-button>
                  <a-button 
                    type="text" 
                    size="small" 
                    :disabled="record.status === 'running' || record.status === 'pending'" 
                    @click="handleRerun(record.id)"
                  >
                    <icon-redo /> 重跑
                  </a-button>
                  <a-popconfirm content="确定要删除这条记录吗？" @ok="handleDelete(record.id)">
                    <a-button type="text" size="small" status="danger">
                      <icon-delete /> 删除
                    </a-button>
                  </a-popconfirm>
                </a-space>
              </template>
            </a-table-column>
          </template>
        </a-table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Message } from '@arco-design/web-vue'
import { useBenchmarkStore } from '@/stores'
import { 
  IconHistory, 
  IconRefresh, 
  IconList, 
  IconRobot, 
  IconThunderbolt,
  IconSync,
  IconCheckCircle,
  IconCloseCircle,
  IconClockCircle,
  IconMinusCircle,
  IconFire,
  IconCalendar,
  IconEye,
  IconRedo,
  IconDelete
} from '@arco-design/web-vue/es/icon'

const router = useRouter()
const store = useBenchmarkStore()

onMounted(() => store.fetchTasks())

function getStatusColor(status: string) {
  const colors: Record<string, string> = {  // Record是TS中的一个类型，表示一个键值对的集合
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

async function handleDelete(taskId: string) {
  try {
    await store.deleteTask(taskId)
    Message.success('删除成功')
  } catch {
    Message.error('删除失败')
  }
}

async function handleRerun(taskId: string) {
  try {
    const response = await store.rerunTask(taskId)
    Message.success('任务已重新运行')
    router.push(`/result/${response.task_id}`)
  } catch {
    Message.error('重新运行任务失败')
  }
}
</script>

<style scoped>
.history-page {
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

.task-id {
  font-family: var(--font-pixel);
}
</style>
