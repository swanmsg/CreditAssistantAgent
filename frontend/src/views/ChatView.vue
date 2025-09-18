<template>
  <div class="chat-view">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <h1>智能客服</h1>
            <p v-if="application">
              申请ID: {{ application.application_id }} | 
              申请人: {{ application.applicant_info.name }}
            </p>
          </div>
          <div>
            <el-button @click="goBack">返回</el-button>
            <el-button type="primary" @click="goToApplicationDetail">
              查看申请详情
            </el-button>
          </div>
        </div>
      </div>

      <!-- 聊天界面 -->
      <div class="card">
        <div class="chat-container">
          <!-- 消息区域 -->
          <div class="chat-messages" ref="messagesContainer">
            <!-- 系统欢迎消息 -->
            <div class="chat-message agent">
              <div class="message-bubble agent">
                <div class="message-header">
                  <span class="sender-name">智能客服</span>
                  <span class="message-time">{{ formatTime(new Date()) }}</span>
                </div>
                <div class="message-content">
                  您好！我是您的专属信贷顾问，很高兴为您服务。我可以为您解答关于申请进度、审批流程、利率政策等相关问题。请告诉我您需要了解什么？
                </div>
              </div>
            </div>

            <!-- 历史消息 -->
            <div 
              v-for="interaction in chatHistory" 
              :key="interaction.interaction_id"
              class="message-group"
            >
              <!-- 用户消息 -->
              <div class="chat-message user">
                <div class="message-bubble user">
                  <div class="message-header">
                    <span class="sender-name">您</span>
                    <span class="message-time">{{ formatTime(interaction.interaction_time) }}</span>
                  </div>
                  <div class="message-content">
                    {{ interaction.customer_message }}
                  </div>
                </div>
              </div>

              <!-- 智能体回复 -->
              <div class="chat-message agent">
                <div class="message-bubble agent">
                  <div class="message-header">
                    <span class="sender-name">智能客服</span>
                    <span class="message-time">{{ formatTime(interaction.interaction_time) }}</span>
                  </div>
                  <div class="message-content">
                    {{ interaction.agent_response }}
                  </div>
                </div>
              </div>
            </div>

            <!-- 当前对话 -->
            <div v-if="currentUserMessage" class="chat-message user">
              <div class="message-bubble user">
                <div class="message-header">
                  <span class="sender-name">您</span>
                  <span class="message-time">{{ formatTime(new Date()) }}</span>
                </div>
                <div class="message-content">
                  {{ currentUserMessage }}
                </div>
              </div>
            </div>

            <!-- 智能体正在输入 -->
            <div v-if="isAgentTyping" class="chat-message agent">
              <div class="message-bubble agent">
                <div class="message-header">
                  <span class="sender-name">智能客服</span>
                  <span class="message-time">{{ formatTime(new Date()) }}</span>
                </div>
                <div class="message-content">
                  <el-icon class="is-loading"><Loading /></el-icon>
                  正在为您处理问题...
                </div>
              </div>
            </div>

            <!-- 智能体回复 -->
            <div v-if="currentAgentResponse" class="chat-message agent">
              <div class="message-bubble agent">
                <div class="message-header">
                  <span class="sender-name">智能客服</span>
                  <span class="message-time">{{ formatTime(new Date()) }}</span>
                </div>
                <div class="message-content">
                  {{ currentAgentResponse }}
                </div>
              </div>
            </div>
          </div>

          <!-- 输入区域 -->
          <div class="chat-input">
            <el-input
              v-model="inputMessage"
              type="textarea"
              :rows="3"
              placeholder="请输入您的问题..."
              @keydown.ctrl.enter="sendMessage"
              :disabled="isAgentTyping"
            />
            <div style="display: flex; justify-content: space-between; align-items: center; margin-top: 12px;">
              <div style="color: #909399; font-size: 12px;">
                按 Ctrl + Enter 发送消息
              </div>
              <div>
                <el-button @click="clearInput">清空</el-button>
                <el-button 
                  type="primary" 
                  @click="sendMessage"
                  :loading="isAgentTyping"
                  :disabled="!inputMessage.trim()"
                >
                  发送
                </el-button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 快捷问题 -->
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">常见问题</h2>
        </div>
        <div class="card-body">
          <div style="display: flex; flex-wrap: wrap; gap: 8px;">
            <el-button
              v-for="question in quickQuestions"
              :key="question"
              size="small"
              @click="askQuickQuestion(question)"
              :disabled="isAgentTyping"
            >
              {{ question }}
            </el-button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading } from '@element-plus/icons-vue'
import { useApplicationStore } from '@/stores/application'
import { applicationApi } from '@/utils/api'
import type { ServiceInteraction } from '@/types'

const route = useRoute()
const router = useRouter()
const applicationStore = useApplicationStore()

const applicationId = computed(() => route.params.applicationId as string)
const application = computed(() => applicationStore.currentApplication)

// 聊天状态
const inputMessage = ref('')
const currentUserMessage = ref('')
const currentAgentResponse = ref('')
const isAgentTyping = ref(false)
const messagesContainer = ref<HTMLElement>()

// 聊天历史
const chatHistory = ref<ServiceInteraction[]>([])

// 快捷问题
const quickQuestions = [
  '我的申请进度如何？',
  '审批需要多长时间？',
  '利率是多少？',
  '需要补充什么材料？',
  '还款方式有哪些？',
  '如何提高通过率？'
]

// 方法
const sendMessage = async () => {
  const message = inputMessage.value.trim()
  if (!message || isAgentTyping.value) return

  try {
    // 设置当前用户消息
    currentUserMessage.value = message
    clearInput()
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
    
    // 开始智能体输入状态
    isAgentTyping.value = true
    
    // 发送消息到后端
    const response = await applicationApi.sendChatMessage({
      application_id: applicationId.value,
      message: message
    })
    
    // 设置智能体回复
    currentAgentResponse.value = response.response
    
    // 添加到聊天历史
    chatHistory.value.push({
      interaction_id: response.interaction_id,
      customer_message: message,
      agent_response: response.response,
      interaction_time: new Date().toISOString()
    })
    
    // 清空当前消息
    currentUserMessage.value = ''
    currentAgentResponse.value = ''
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
    
  } catch (error: any) {
    ElMessage.error(error.message || '发送失败，请重试')
    // 恢复输入内容
    inputMessage.value = message
    currentUserMessage.value = ''
  } finally {
    isAgentTyping.value = false
  }
}

const askQuickQuestion = (question: string) => {
  inputMessage.value = question
  sendMessage()
}

const clearInput = () => {
  inputMessage.value = ''
}

const scrollToBottom = () => {
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const formatTime = (time: string | Date) => {
  const date = typeof time === 'string' ? new Date(time) : time
  return date.toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  })
}

const goBack = () => {
  router.back()
}

const goToApplicationDetail = () => {
  router.push(`/application/${applicationId.value}`)
}

const loadChatHistory = () => {
  if (application.value?.service_interactions) {
    chatHistory.value = [...application.value.service_interactions]
  }
}

onMounted(async () => {
  // 加载申请详情
  if (applicationId.value) {
    await applicationStore.fetchApplication(applicationId.value)
    loadChatHistory()
    
    // 滚动到底部
    await nextTick()
    scrollToBottom()
  }
})
</script>

<style scoped>
.chat-view {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px 0;
}

.chat-container {
  height: 600px;
  display: flex;
  flex-direction: column;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px 8px 0 0;
}

.message-group {
  margin-bottom: 20px;
}

.chat-message {
  margin-bottom: 16px;
  display: flex;
}

.chat-message.user {
  justify-content: flex-end;
}

.chat-message.agent {
  justify-content: flex-start;
}

.message-bubble {
  max-width: 70%;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
}

.message-bubble.user {
  background: linear-gradient(135deg, #409eff, #67c23a);
  color: white;
}

.message-bubble.agent {
  background: white;
  color: #303133;
  border: 1px solid #ebeef5;
}

.message-header {
  padding: 8px 16px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.2);
  font-size: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.message-bubble.agent .message-header {
  border-bottom-color: #ebeef5;
  background: #f5f7fa;
}

.sender-name {
  font-weight: 600;
}

.message-time {
  opacity: 0.8;
}

.message-content {
  padding: 12px 16px;
  line-height: 1.5;
  white-space: pre-wrap;
  word-break: break-word;
}

.chat-input {
  padding: 20px;
  background: white;
  border-top: 1px solid #ebeef5;
  border-radius: 0 0 8px 8px;
}

/* 滚动条样式 */
.chat-messages::-webkit-scrollbar {
  width: 6px;
}

.chat-messages::-webkit-scrollbar-track {
  background: #f1f1f1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

.chat-messages::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>