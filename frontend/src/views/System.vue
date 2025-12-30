<template>
  <div class="system-page">
    <div class="page-title">
      <icon-computer class="title-icon" />
      <h1>系统信息</h1>
      <a-button type="primary" @click="store.fetchSystemInfo()" :loading="store.loading">
        <template #icon><icon-refresh /></template>
        刷新
      </a-button>
    </div>

    <a-spin :loading="store.loading">
      <template v-if="store.systemInfo">
        <div class="info-grid">
          <div class="retro-card">
            <div class="retro-card-header">
              <icon-desktop /> 系统信息
            </div>
            <div class="retro-card-body">
              <a-descriptions :column="1" bordered>
                <a-descriptions-item label="操作系统">
                  <icon-apps /> {{ store.systemInfo.platform }}
                </a-descriptions-item>
                <a-descriptions-item label="系统版本">
                  <icon-code /> {{ store.systemInfo.platform_release }}
                </a-descriptions-item>
                <a-descriptions-item label="架构">
                  <icon-layers /> {{ store.systemInfo.architecture }}
                </a-descriptions-item>
                <a-descriptions-item label="处理器">
                  <icon-mind-mapping /> {{ store.systemInfo.processor || 'N/A' }}
                </a-descriptions-item>
                <a-descriptions-item label="Python 版本">
                  <icon-code-block /> {{ store.systemInfo.python_version }}
                </a-descriptions-item>
              </a-descriptions>
            </div>
          </div>

          <div class="retro-card">
            <div class="retro-card-header">
              <icon-dashboard /> 资源使用
            </div>
            <div class="retro-card-body">
              <div class="resource-item">
                <span class="resource-label"><icon-thunderbolt /> CPU 核心数</span>
                <span class="resource-value">{{ store.systemInfo.cpu_count }}</span>
              </div>
              <div class="resource-item">
                <span class="resource-label"><icon-fire /> CPU 使用率</span>
                <a-progress :percent="store.systemInfo.cpu_percent / 100" :show-text="true" />
              </div>
              <div class="resource-item">
                <span class="resource-label"><icon-storage /> 内存使用</span>
                <a-progress 
                  :percent="Number((store.systemInfo.memory_percent / 100).toFixed(3))"
                  :show-text="true" 
                  :status="store.systemInfo.memory_percent > 80 ? 'danger' : 'normal'" 
                />
              </div>
              <div class="resource-item">
                <span class="resource-label"><icon-common /> 总内存</span>
                <span class="resource-value">{{ store.formatBytes(store.systemInfo.memory_total) }}</span>
              </div>
              <div class="resource-item">
                <span class="resource-label"><icon-download /> 可用内存</span>
                <span class="resource-value">{{ store.formatBytes(store.systemInfo.memory_available) }}</span>
              </div>
            </div>
          </div>
        </div>
      </template>
    </a-spin>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useSystemStore } from '@/stores'
import { 
  IconComputer, 
  IconRefresh, 
  IconDesktop, 
  IconApps, 
  IconCode, 
  IconLayers,
  IconMindMapping,
  IconCodeBlock,
  IconDashboard,
  IconThunderbolt,
  IconFire,
  IconStorage,
  IconCommon,
  IconDownload
} from '@arco-design/web-vue/es/icon'

const store = useSystemStore()

onMounted(() => store.fetchSystemInfo())


</script>

<style scoped>
.system-page {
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
  font-family: 'Courier New', Courier, monospace;
  font-size: 24px;
  flex: 1;
}

.page-title .title-icon {
  font-size: 28px;
  color: #000080;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.resource-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  border-bottom: 1px solid #ddd;
}

.resource-item:last-child {
  border-bottom: none;
}

.resource-label {
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
}

.resource-value {
  font-family: 'Courier New', Courier, monospace;
  font-size: 18px;
  color: #000080;
}
</style>
