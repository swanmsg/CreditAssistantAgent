<template>
  <div class="application-detail-view">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <h1>申请详情</h1>
            <p v-if="application">申请ID: {{ application.application_id }}</p>
          </div>
          <div>
            <el-button @click="goBack">返回</el-button>
            <el-button 
              type="primary" 
              @click="goToChat"
              v-if="application && canChat(application.status)"
            >
              <el-icon><ChatDotRound /></el-icon>
              智能客服
            </el-button>
          </div>
        </div>
      </div>

      <div v-if="applicationStore.loading" style="text-align: center; padding: 40px;">
        <el-icon size="48" class="is-loading"><Loading /></el-icon>
        <p>加载中...</p>
      </div>

      <div v-else-if="application">
        <!-- 申请状态卡片 -->
        <div class="card">
          <div class="card-header">
            <h2 class="card-title">申请状态</h2>
          </div>
          <div class="card-body">
            <div style="display: flex; align-items: center; gap: 16px;">
              <el-tag 
                :type="getStatusTagType(application.status)" 
                size="large"
                style="font-size: 16px; padding: 8px 16px;"
              >
                {{ getStatusText(application.status) }}
              </el-tag>
              <div>
                <p style="margin: 0; color: #606266;">
                  申请时间: {{ formatDate(application.created_at) }}
                </p>
                <p style="margin: 0; color: #606266;">
                  更新时间: {{ formatDate(application.updated_at) }}
                </p>
              </div>
            </div>
          </div>
        </div>

        <!-- 申请人信息 -->
        <div class="card">
          <div class="card-header">
            <h2 class="card-title">申请人信息</h2>
          </div>
          <div class="card-body">
            <el-row :gutter="24">
              <el-col :span="8">
                <div class="info-item">
                  <label>姓名:</label>
                  <span>{{ application.applicant_info.name }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>身份证号:</label>
                  <span>{{ maskSensitiveInfo(application.applicant_info.id_number) }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>手机号:</label>
                  <span>{{ maskSensitiveInfo(application.applicant_info.phone) }}</span>
                </div>
              </el-col>
            </el-row>
            <el-row :gutter="24">
              <el-col :span="8">
                <div class="info-item">
                  <label>年龄:</label>
                  <span>{{ application.applicant_info.age }}岁</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>月收入:</label>
                  <span>{{ formatCurrency(application.applicant_info.income) }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>就业状态:</label>
                  <span>{{ application.applicant_info.employment_status }}</span>
                </div>
              </el-col>
            </el-row>
            <el-row :gutter="24">
              <el-col :span="8">
                <div class="info-item">
                  <label>工作年限:</label>
                  <span>{{ application.applicant_info.work_years }}年</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>教育程度:</label>
                  <span>{{ application.applicant_info.education }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>婚姻状况:</label>
                  <span>{{ application.applicant_info.marital_status }}</span>
                </div>
              </el-col>
            </el-row>
          </div>
        </div>

        <!-- 申请详情 -->
        <div class="card">
          <div class="card-header">
            <h2 class="card-title">申请详情</h2>
          </div>
          <div class="card-body">
            <el-row :gutter="24">
              <el-col :span="8">
                <div class="info-item">
                  <label>申请金额:</label>
                  <span style="font-size: 18px; font-weight: 600; color: #409eff;">
                    {{ formatCurrency(application.application_details.loan_amount) }}
                  </span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>贷款期限:</label>
                  <span>{{ application.application_details.loan_term }}个月</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>贷款用途:</label>
                  <span>{{ application.application_details.loan_purpose }}</span>
                </div>
              </el-col>
            </el-row>
            <el-row :gutter="24" v-if="application.application_details.collateral_type">
              <el-col :span="8">
                <div class="info-item">
                  <label>抵押物类型:</label>
                  <span>{{ application.application_details.collateral_type }}</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>抵押物价值:</label>
                  <span>{{ formatCurrency(application.application_details.collateral_value || 0) }}</span>
                </div>
              </el-col>
            </el-row>
          </div>
        </div>

        <!-- 风险评估结果 -->
        <div class="card" v-if="application.risk_assessment">
          <div class="card-header">
            <h2 class="card-title">风险评估结果</h2>
          </div>
          <div class="card-body">
            <el-row :gutter="24">
              <el-col :span="8">
                <div class="info-item">
                  <label>风险评分:</label>
                  <span>{{ (application.risk_assessment.risk_score * 100).toFixed(1) }}分</span>
                </div>
              </el-col>
              <el-col :span="8">
                <div class="info-item">
                  <label>风险等级:</label>
                  <el-tag :type="getRiskLevelTagType(application.risk_assessment.risk_level)">
                    {{ getRiskLevelText(application.risk_assessment.risk_level) }}
                  </el-tag>
                </div>
              </el-col>
            </el-row>
            <div class="info-item" v-if="application.risk_assessment.risk_factors.length > 0">
              <label>风险因子:</label>
              <div style="margin-top: 8px;">
                <el-tag 
                  v-for="factor in application.risk_assessment.risk_factors" 
                  :key="factor"
                  type="warning"
                  style="margin-right: 8px; margin-bottom: 8px;"
                >
                  {{ factor }}
                </el-tag>
              </div>
            </div>
            <div class="info-item" v-if="application.risk_assessment.recommendations.length > 0">
              <label>建议:</label>
              <ul style="margin: 8px 0 0 0; padding-left: 20px;">
                <li v-for="rec in application.risk_assessment.recommendations" :key="rec">
                  {{ rec }}
                </li>
              </ul>
            </div>
          </div>
        </div>

        <!-- 审批结果 -->
        <div class="card" v-if="application.approval_result">
          <div class="card-header">
            <h2 class="card-title">审批结果</h2>
          </div>
          <div class="card-body">
            <el-row :gutter="24">
              <el-col :span="6">
                <div class="info-item">
                  <label>审批决定:</label>
                  <el-tag 
                    :type="application.approval_result.decision === 'approved' ? 'success' : 'danger'"
                    size="large"
                  >
                    {{ application.approval_result.decision === 'approved' ? '已批准' : '已拒绝' }}
                  </el-tag>
                </div>
              </el-col>
              <el-col :span="6" v-if="application.approval_result.approved_amount">
                <div class="info-item">
                  <label>批准金额:</label>
                  <span style="font-size: 18px; font-weight: 600; color: #67c23a;">
                    {{ formatCurrency(application.approval_result.approved_amount) }}
                  </span>
                </div>
              </el-col>
              <el-col :span="6" v-if="application.approval_result.approved_term">
                <div class="info-item">
                  <label>批准期限:</label>
                  <span>{{ application.approval_result.approved_term }}个月</span>
                </div>
              </el-col>
              <el-col :span="6" v-if="application.approval_result.interest_rate">
                <div class="info-item">
                  <label>利率:</label>
                  <span>{{ application.approval_result.interest_rate }}%</span>
                </div>
              </el-col>
            </el-row>
            <div class="info-item" v-if="application.approval_result.conditions.length > 0">
              <label>批准条件:</label>
              <ul style="margin: 8px 0 0 0; padding-left: 20px;">
                <li v-for="condition in application.approval_result.conditions" :key="condition">
                  {{ condition }}
                </li>
              </ul>
            </div>
            <div class="info-item" v-if="application.approval_result.rejection_reasons.length > 0">
              <label>拒绝原因:</label>
              <ul style="margin: 8px 0 0 0; padding-left: 20px;">
                <li v-for="reason in application.approval_result.rejection_reasons" :key="reason">
                  {{ reason }}
                </li>
              </ul>
            </div>
            <div class="info-item">
              <label>审批人:</label>
              <span>{{ application.approval_result.reviewer }}</span>
            </div>
            <div class="info-item">
              <label>审批时间:</label>
              <span>{{ formatDate(application.approval_result.review_time) }}</span>
            </div>
          </div>
        </div>
      </div>

      <div v-else-if="applicationStore.error" style="text-align: center; padding: 40px;">
        <el-icon size="48" color="#f56c6c"><WarningFilled /></el-icon>
        <p>{{ applicationStore.error }}</p>
        <el-button type="primary" @click="refreshData">重新加载</el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ChatDotRound, Loading, WarningFilled } from '@element-plus/icons-vue'
import { useApplicationStore } from '@/stores/application'
import { formatCurrency, formatDate, getStatusText, getRiskLevelText } from '@/utils/api'

const route = useRoute()
const router = useRouter()
const applicationStore = useApplicationStore()

const applicationId = computed(() => route.params.id as string)
const application = computed(() => applicationStore.currentApplication)

const refreshData = async () => {
  if (applicationId.value) {
    await applicationStore.fetchApplication(applicationId.value)
  }
}

const goBack = () => {
  router.back()
}

const goToChat = () => {
  router.push(`/chat/${applicationId.value}`)
}

const canChat = (status: string) => {
  return ['submitted', 'risk_assessment', 'approval_review', 'customer_service'].includes(status)
}

const getStatusTagType = (status: string) => {
  const typeMap: Record<string, string> = {
    'submitted': 'info',
    'risk_assessment': 'warning',
    'approval_review': 'primary',
    'approved': 'success',
    'rejected': 'danger',
    'customer_service': 'primary'
  }
  return typeMap[status] || 'info'
}

const getRiskLevelTagType = (level: string) => {
  const typeMap: Record<string, string> = {
    'low': 'success',
    'medium': 'warning',
    'high': 'danger',
    'very_high': 'danger'
  }
  return typeMap[level] || 'info'
}

const maskSensitiveInfo = (info: string) => {
  if (!info) return ''
  if (info.length <= 4) return info
  const visibleChars = 4
  const start = info.substring(0, visibleChars / 2)
  const end = info.substring(info.length - visibleChars / 2)
  const masked = '*'.repeat(info.length - visibleChars)
  return `${start}${masked}${end}`
}

onMounted(() => {
  refreshData()
})
</script>

<style scoped>
.application-detail-view {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px 0;
}

.info-item {
  margin-bottom: 16px;
}

.info-item label {
  display: inline-block;
  width: 100px;
  font-weight: 600;
  color: #606266;
  margin-right: 8px;
}

.info-item span {
  color: #303133;
}
</style>