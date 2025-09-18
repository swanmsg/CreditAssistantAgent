import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { CreditApplication, ApplicationListItem } from '@/types'
import { applicationApi } from '@/utils/api'

export const useApplicationStore = defineStore('application', () => {
  // 状态
  const applications = ref<ApplicationListItem[]>([])
  const currentApplication = ref<CreditApplication | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // 计算属性
  const applicationCount = computed(() => applications.value.length)
  
  const approvedCount = computed(() => 
    applications.value.filter(app => app.status === 'approved').length
  )
  
  const pendingCount = computed(() => 
    applications.value.filter(app => 
      ['submitted', 'risk_assessment', 'approval_review'].includes(app.status)
    ).length
  )
  
  const rejectedCount = computed(() => 
    applications.value.filter(app => app.status === 'rejected').length
  )

  // 方法
  const fetchApplications = async (params?: { skip?: number; limit?: number }) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await applicationApi.getApplications(params)
      applications.value = response.applications
    } catch (err) {
      error.value = err instanceof Error ? err.message : '获取申请列表失败'
      console.error('获取申请列表失败:', err)
    } finally {
      loading.value = false
    }
  }

  const fetchApplication = async (id: string) => {
    loading.value = true
    error.value = null
    
    try {
      currentApplication.value = await applicationApi.getApplication(id)
    } catch (err) {
      error.value = err instanceof Error ? err.message : '获取申请详情失败'
      console.error('获取申请详情失败:', err)
    } finally {
      loading.value = false
    }
  }

  const createApplication = async (data: any) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await applicationApi.createApplication(data)
      // 重新获取申请列表
      await fetchApplications()
      return response
    } catch (err) {
      error.value = err instanceof Error ? err.message : '创建申请失败'
      console.error('创建申请失败:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const clearError = () => {
    error.value = null
  }

  const clearCurrentApplication = () => {
    currentApplication.value = null
  }

  return {
    // 状态
    applications,
    currentApplication,
    loading,
    error,
    // 计算属性
    applicationCount,
    approvedCount,
    pendingCount,
    rejectedCount,
    // 方法
    fetchApplications,
    fetchApplication,
    createApplication,
    clearError,
    clearCurrentApplication
  }
})