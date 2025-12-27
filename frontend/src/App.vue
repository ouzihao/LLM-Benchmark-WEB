<template>
  <a-layout class="retro-layout">
    <a-layout-header class="retro-header">
      <div class="header-title">
        <span class="title-text">LLM Benchmark Platform</span>
        <span class="title-version">v1.0</span>
      </div>
    </a-layout-header>

    <a-layout class="main-layout">
      <a-layout-sider class="retro-sider" :width="200" collapsible>
        <div class="sider-content">
          <a-menu :selected-keys="[currentRoute]" @menu-item-click="handleMenuClick" class="retro-menu">
            <a-menu-item key="dashboard">
              <template #icon><icon-dashboard /></template>
              仪表盘
            </a-menu-item>
            <a-menu-item key="benchmark">
              <template #icon><icon-thunderbolt /></template>
              新建压测
            </a-menu-item>
            <a-menu-item key="history">
              <template #icon><icon-history /></template>
              历史记录
            </a-menu-item>
            <a-menu-item key="system">
              <template #icon><icon-computer /></template>
              系统信息
            </a-menu-item>
          </a-menu>
        </div>
      </a-layout-sider>

      <a-layout-content class="retro-content">
        <div class="content-window">
          <router-view />
        </div>
      </a-layout-content>
    </a-layout>

    <a-layout-footer class="retro-footer">
      <span class="footer-item">{{ currentTime }}</span>
    </a-layout-footer>
  </a-layout>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { IconDashboard, IconThunderbolt, IconHistory, IconComputer } from '@arco-design/web-vue/es/icon'

const router = useRouter()
const route = useRoute()

const currentRoute = computed(() => route.path.substring(1) || 'dashboard')
const currentTime = ref('')

const updateTime = () => {
  currentTime.value = new Date().toLocaleString('zh-CN', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
}

let timer: number
onMounted(() => { updateTime(); timer = window.setInterval(updateTime, 1000) })
onUnmounted(() => clearInterval(timer))

const handleMenuClick = (key: string) => {
  router.push(`/${key === 'dashboard' ? '' : key}`)
}
</script>

<style scoped>
.retro-layout { min-height: 100vh; background: var(--retro-bg-dark); }

.retro-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 36px;
  background: linear-gradient(180deg, #000080 0%, #1084d0 100%);
  padding: 0 12px;
  border-bottom: 2px solid #000;
}

.header-title { display: flex; align-items: center; gap: 8px; color: #fff; font-weight: bold; }
.title-text { font-family: var(--font-pixel); font-size: 18px; }
.title-version { font-family: var(--font-pixel); font-size: 12px; opacity: 0.8; }

.main-layout { height: calc(100vh - 36px - 28px); }

.retro-sider { background: #c0c0c0 !important; border-right: 2px solid #808080; }
.sider-content { padding: 8px; }

.retro-menu { background: transparent !important; border: none !important; }
.retro-menu :deep(.arco-menu-item) { margin: 4px 0; border-radius: 0; background: #c0c0c0; border: 2px outset #fff; }
.retro-menu :deep(.arco-menu-item:hover) { background: #a0a0a0; }
.retro-menu :deep(.arco-menu-item.arco-menu-selected) { background: #000080; color: #fff; border-style: inset; }

.retro-content { background: #008080; padding: 16px; overflow: auto; }
.content-window { height: 100%; background: #c0c0c0; border: 2px outset #fff; overflow: auto; }

.retro-footer {
  display: flex; justify-content: flex-end; align-items: center;
  height: 28px; background: #c0c0c0; padding: 0 8px; border-top: 2px solid #fff;
}
.footer-item { font-family: var(--font-pixel); font-size: 14px; padding: 2px 8px; background: #fff; border: 2px inset #808080; }
</style>
