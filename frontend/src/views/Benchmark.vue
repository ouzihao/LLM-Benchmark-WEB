<template>
  <div class="benchmark-page">
    <div class="page-title">
      <icon-thunderbolt class="title-icon" />
      <h1>新建压测</h1>
    </div>

    <div class="form-container">
      <div class="retro-card">
        <div class="retro-card-header">
          <icon-settings /> 压测配置
        </div>
        <div class="retro-card-body">
          <a-form :model="form" layout="vertical" @submit="handleSubmit">
            <a-row :gutter="16">
              <a-col :span="12">
                <a-form-item label="LLM 服务地址" field="llm_url" :rules="[{ required: true, message: '请输入服务地址' }]">
                  <a-input v-model="form.llm_url" placeholder="http://localhost:8000/v1">
                    <template #prefix><icon-link /></template>
                  </a-input>
                </a-form-item>
              </a-col>
              <a-col :span="12">
                <a-form-item label="API Key" field="api_key">
                  <a-input-password v-model="form.api_key" placeholder="API Key (可选)" allow-clear>
                    <template #prefix><icon-lock /></template>
                  </a-input-password>
                </a-form-item>
              </a-col>
            </a-row>

            <a-row :gutter="16">
              <a-col :span="12">
                <a-form-item label="模型名称" field="model" :rules="[{ required: true, message: '请输入模型名称' }]">
                  <a-input v-model="form.model" placeholder="deepseek-r1">
                    <template #prefix><icon-robot /></template>
                  </a-input>
                </a-form-item>
              </a-col>
              <a-col :span="12">
                <a-form-item label="请求超时 (秒)" field="request_timeout">
                  <a-input-number v-model="form.request_timeout" :min="1" :max="300" style="width: 100%" />
                </a-form-item>
              </a-col>
            </a-row>

            <a-row :gutter="16">
              <a-col :span="8">
                <a-form-item label="请求总数" field="num_requests" :rules="[{ required: true, message: '请输入请求数' }]">
                  <a-input-number v-model="form.num_requests" :min="1" :max="10000" style="width: 100%" />
                </a-form-item>
              </a-col>
              <a-col :span="8">
                <a-form-item label="并发数" field="concurrency" :rules="[{ required: true, message: '请输入并发数' }]">
                  <a-input-number v-model="form.concurrency" :min="1" :max="1000" style="width: 100%" />
                </a-form-item>
              </a-col>
              <a-col :span="8">
                <a-form-item label="最大输出 Token" field="output_tokens">
                  <a-input-number v-model="form.output_tokens" :min="1" :max="8192" style="width: 100%" />
                </a-form-item>
              </a-col>
            </a-row>

            <a-form-item label="使用长上下文">
              <a-switch v-model="form.use_long_context" />
              <span class="switch-label">
                {{ form.use_long_context ? '📄 长文本（包含上下文）' : '📝 短文本（简单问题）' }}
              </span>
            </a-form-item>

            <a-form-item>
              <a-space>
                <a-button type="primary" html-type="submit" :loading="loading">
                  <template #icon><icon-play-arrow /></template>
                  开始压测
                </a-button>
                <a-button @click="resetForm">
                  <template #icon><icon-refresh /></template>
                  重置
                </a-button>
              </a-space>
            </a-form-item>
          </a-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { Message } from '@arco-design/web-vue'
import { useBenchmarkStore } from '@/stores'
import { 
  IconThunderbolt, 
  IconSettings, 
  IconLink, 
  IconLock, 
  IconRobot,
  IconPlayArrow,
  IconRefresh
} from '@arco-design/web-vue/es/icon'

const router = useRouter()
const store = useBenchmarkStore()
const loading = ref(false)

const defaultForm = {
  llm_url: 'http://localhost:8000/v1',
  api_key: 'default',
  model: 'deepseek-r1',
  num_requests: 100,
  concurrency: 10,
  request_timeout: 60,
  output_tokens: 50,
  use_long_context: false,
}

const form = reactive({ ...defaultForm })

function resetForm() {
  Object.assign(form, defaultForm)
}

async function handleSubmit() {
  loading.value = true
  try {
    const response = await store.createTask(form)
    Message.success('压测任务已创建')
    router.push(`/result/${response.task_id}`)
  } catch {
    Message.error('创建任务失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.benchmark-page {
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

.form-container {
  max-width: 800px;
}

.switch-label {
  margin-left: 12px;
  color: #666;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
</style>
