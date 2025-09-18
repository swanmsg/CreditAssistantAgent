import axios from 'axios'
import type { 
  CreateApplicationRequest, 
  ApplicationResponse, 
  CreditApplication,
  ApplicationListItem,
  ChatRequest,
  ChatResponse 
} from '@/types'

// 创建axios实例
const api = axios.create({
  baseURL: '/api',  // 使用相对路径，利用Vite代理
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 在开发模式下打印配置
if (import.meta.env.DEV) {
  console.log('API Configuration:', {
    VITE_API_BASE_URL: import.meta.env.VITE_API_BASE_URL,
    baseURL: api.defaults.baseURL,
    environment: import.meta.env.NODE_ENV
  })
}

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    console.log('Making API request:', {
      url: config.url,
      baseURL: config.baseURL,
      fullURL: `${config.baseURL}${config.url}`,
      method: config.method?.toUpperCase()
    })
    // 可以在这里添加认证token等
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data
  },
  (error) => {
    console.error('API Error:', error)
    console.error('Request URL:', error.config?.url)
    console.error('Base URL:', error.config?.baseURL)
    
    // 处理422验证错误
    if (error.response?.status === 422) {
      const validationErrors = error.response.data?.detail || []
      const errorMessages = validationErrors.map((err: any) => {
        const field = err.loc?.slice(1).join('.') || 'unknown'
        return `${field}: ${err.msg}`
      })
      const errorMessage = errorMessages.length > 0 
        ? `验证错误：\n${errorMessages.join('\n')}`
        : '数据验证失败'
      
      error.message = errorMessage
    }
    
    return Promise.reject(error)
  }
)

// API方法
export const applicationApi = {
  // 创建申请
  createApplication: (data: CreateApplicationRequest): Promise<ApplicationResponse> => {
    console.log('Creating application with URL:', api.defaults.baseURL + '/applications')
    return api.post('/applications', data)
  },

  // 获取申请详情
  getApplication: (id: string): Promise<CreditApplication> => {
    console.log('Getting application with URL:', api.defaults.baseURL + `/applications/${id}`)
    return api.get(`/applications/${id}`)
  },

  // 获取申请列表
  getApplications: (params?: { skip?: number; limit?: number }): Promise<{
    applications: ApplicationListItem[]
    total: number
    skip: number
    limit: number
  }> => {
    console.log('Getting applications with URL:', api.defaults.baseURL + '/applications')
    return api.get('/applications', { params })
  },

  // 发送聊天消息
  sendChatMessage: (data: ChatRequest): Promise<ChatResponse> => {
    console.log('Sending chat message with URL:', api.defaults.baseURL + '/chat')
    return api.post('/chat', data)
  }
}

// 工具函数
export const formatCurrency = (amount: number): string => {
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY'
  }).format(amount)
}

export const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleString('zh-CN')
}

export const getStatusText = (status: string): string => {
  const statusMap: Record<string, string> = {
    'submitted': '已提交',
    'risk_assessment': '风险评估中',
    'approval_review': '审批中',
    'approved': '已批准',
    'rejected': '已拒绝',
    'customer_service': '客服中'
  }
  return statusMap[status] || status
}

export const getRiskLevelText = (level: string): string => {
  const levelMap: Record<string, string> = {
    'low': '低风险',
    'medium': '中等风险',
    'high': '高风险',
    'very_high': '极高风险'
  }
  return levelMap[level] || level
}

export const getStatusColor = (status: string): string => {
  const colorMap: Record<string, string> = {
    'submitted': '#909399',
    'risk_assessment': '#E6A23C',
    'approval_review': '#409EFF',
    'approved': '#67C23A',
    'rejected': '#F56C6C',
    'customer_service': '#409EFF'
  }
  return colorMap[status] || '#909399'
}

export default api