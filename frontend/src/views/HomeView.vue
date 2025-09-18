<template>
  <div class="home-view">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>信贷多智能体助手</h1>
        <p>基于LangGraph的智能化信贷申请和审批系统</p>
      </div>

      <!-- 统计概览 -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-number">{{ applicationStore.applicationCount }}</div>
          <div class="stat-label">总申请数</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ applicationStore.pendingCount }}</div>
          <div class="stat-label">处理中</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ applicationStore.approvedCount }}</div>
          <div class="stat-label">已批准</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ applicationStore.rejectedCount }}</div>
          <div class="stat-label">已拒绝</div>
        </div>
      </div>

      <!-- 功能入口 -->
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 24px;">
        <!-- 新建申请卡片 -->
        <div class="card">
          <div class="card-body" style="text-align: center; padding: 40px;">
            <el-icon size="48" style="color: #409eff; margin-bottom: 16px;">
              <DocumentAdd />
            </el-icon>
            <h3 style="margin: 0 0 16px 0;">新建申请</h3>
            <p style="color: #606266; margin: 0 0 24px 0;">
              快速创建新的信贷申请，系统将自动进行风险评估和审批流程
            </p>
            <el-button type="primary" size="large" @click="goToApplication">
              开始申请
            </el-button>
          </div>
        </div>

        <!-- 申请管理卡片 -->
        <div class="card">
          <div class="card-body" style="text-align: center; padding: 40px;">
            <el-icon size="48" style="color: #67c23a; margin-bottom: 16px;">
              <List />
            </el-icon>
            <h3 style="margin: 0 0 16px 0;">申请管理</h3>
            <p style="color: #606266; margin: 0 0 24px 0;">
              查看和管理所有申请，跟踪申请状态和审批进度
            </p>
            <el-button type="success" size="large" @click="goToDashboard">
              查看申请
            </el-button>
          </div>
        </div>

        <!-- 管理后台卡片 -->
        <div class="card">
          <div class="card-body" style="text-align: center; padding: 40px;">
            <el-icon size="48" style="color: #e6a23c; margin-bottom: 16px;">
              <Setting />
            </el-icon>
            <h3 style="margin: 0 0 16px 0;">管理后台</h3>
            <p style="color: #606266; margin: 0 0 24px 0;">
              审批流程权限管理，用户管理和系统配置
            </p>
            <el-button type="warning" size="large" @click="goToAdmin">
              管理员登录
            </el-button>
          </div>
        </div>
      </div>

      <!-- 系统特性 -->
      <div class="card" style="margin-top: 24px;">
        <div class="card-header">
          <h2 class="card-title">系统特性</h2>
        </div>
        <div class="card-body">
          <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 24px;">
            <div class="feature-item">
              <el-icon size="32" style="color: #409eff; margin-bottom: 12px;">
                <BrainIcon />
              </el-icon>
              <h4>智能风险评估</h4>
              <p>基于多维度数据分析，自动评估申请人信用风险等级</p>
            </div>
            <div class="feature-item">
              <el-icon size="32" style="color: #67c23a; margin-bottom: 12px;">
                <Check />
              </el-icon>
              <h4>自动审批流程</h4>
              <p>智能化审批决策，提高审批效率和准确性</p>
            </div>
            <div class="feature-item">
              <el-icon size="32" style="color: #e6a23c; margin-bottom: 12px;">
                <Service />
              </el-icon>
              <h4>24/7智能客服</h4>
              <p>全天候智能客服支持，及时解答客户疑问</p>
            </div>
            <div class="feature-item">
              <el-icon size="32" style="color: #f56c6c; margin-bottom: 12px;">
                <DataAnalysis />
              </el-icon>
              <h4>实时状态跟踪</h4>
              <p>实时跟踪申请进度，透明化审批流程</p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { h } from 'vue'
import { useApplicationStore } from '@/stores/application'
import { 
  DocumentAdd, 
  List, 
  Check, 
  Service, 
  DataAnalysis,
  Setting
} from '@element-plus/icons-vue'

// 自定义脑图标组件（使用字符串模板）
const BrainIcon = {
  render() {
    return h('svg', {
      viewBox: '0 0 24 24',
      fill: 'currentColor'
    }, [
      h('path', {
        d: 'M9,2A3,3 0 0,1 12,5A3,3 0 0,1 15,2A3,3 0 0,1 18,5A3,3 0 0,1 15,8A3,3 0 0,1 12,5A3,3 0 0,1 9,8A3,3 0 0,1 6,5A3,3 0 0,1 9,2M9,10A5,5 0 0,1 14,15A5,5 0 0,1 9,20A5,5 0 0,1 4,15A5,5 0 0,1 9,10Z'
      })
    ])
  }
}

const router = useRouter()
const applicationStore = useApplicationStore()

const goToApplication = () => {
  router.push('/application')
}

const goToDashboard = () => {
  router.push('/dashboard')
}

const goToAdmin = () => {
  router.push('/admin/login')
}

onMounted(() => {
  // 获取申请统计数据
  applicationStore.fetchApplications()
})
</script>

<style scoped>
.home-view {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 40px 0;
}

.feature-item {
  text-align: center;
}

.feature-item h4 {
  margin: 12px 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
}

.feature-item p {
  margin: 0;
  font-size: 14px;
  color: #606266;
  line-height: 1.5;
}
</style>