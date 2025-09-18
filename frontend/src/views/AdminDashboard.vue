<template>
  <div class="admin-dashboard">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <div style="display: flex; justify-content: space-between; align-items: center;">
          <div>
            <h1>管理后台</h1>
            <p>审批流程权限管理</p>
          </div>
          <div>
            <el-button @click="logout" type="danger" plain>退出登录</el-button>
          </div>
        </div>
      </div>

      <!-- 功能标签页 -->
      <div class="card">
        <el-tabs v-model="activeTab" type="border-card">
          <!-- 用户管理 -->
          <el-tab-pane label="用户管理" name="users">
            <div style="margin-bottom: 16px;">
              <el-button type="primary" @click="showCreateUserDialog = true" v-if="canManageUsers">
                <el-icon><Plus /></el-icon>
                创建用户
              </el-button>
              <el-button @click="loadUsers">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </div>

            <el-table :data="users" style="width: 100%">
              <el-table-column prop="username" label="用户名" width="120" />
              <el-table-column prop="full_name" label="姓名" width="120" />
              <el-table-column prop="email" label="邮箱" width="200" />
              <el-table-column label="角色" width="120">
                <template #default="{ row }">
                  <el-tag :type="getRoleTagType(row.role)">
                    {{ getRoleDisplayName(row.role) }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="审批限额" width="120">
                <template #default="{ row }">
                  <span v-if="row.approval_limits">
                    {{ formatCurrency(row.approval_limits.max_amount) }}
                  </span>
                  <span v-else>-</span>
                </template>
              </el-table-column>
              <el-table-column label="状态" width="80">
                <template #default="{ row }">
                  <el-tag :type="row.is_active ? 'success' : 'danger'">
                    {{ row.is_active ? '活跃' : '禁用' }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column label="最后登录" width="160">
                <template #default="{ row }">
                  {{ row.last_login ? formatDate(row.last_login) : '从未登录' }}
                </template>
              </el-table-column>
              <el-table-column label="操作" width="200">
                <template #default="{ row }">
                  <el-button size="small" @click="editUser(row)" v-if="canManageUsers">
                    编辑
                  </el-button>
                  <el-button 
                    size="small" 
                    :type="row.is_active ? 'danger' : 'success'"
                    @click="toggleUserStatus(row)"
                    v-if="canManageUsers && row.user_id !== currentUser?.user_id"
                  >
                    {{ row.is_active ? '禁用' : '启用' }}
                  </el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>

          <!-- 权限管理 -->
          <el-tab-pane label="权限管理" name="permissions">
            <div class="permissions-section">
              <h3>角色权限配置</h3>
              <el-table :data="roles" style="width: 100%">
                <el-table-column prop="role_display_name" label="角色名称" width="150" />
                <el-table-column prop="description" label="描述" />
                <el-table-column label="审批限额" width="120">
                  <template #default="{ row }">
                    <span v-if="row.approval_limits">
                      {{ formatCurrency(row.approval_limits.max_amount) }}
                    </span>
                    <span v-else>-</span>
                  </template>
                </el-table-column>
                <el-table-column label="权限数量" width="100">
                  <template #default="{ row }">
                    <el-tag>{{ row.permissions.length }} 项</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="120">
                  <template #default="{ row }">
                    <el-button size="small" @click="viewRolePermissions(row)">
                      查看权限
                    </el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
          </el-tab-pane>

          <!-- 审批统计 -->
          <el-tab-pane label="审批统计" name="stats">
            <div class="stats-section">
              <el-row :gutter="24" style="margin-bottom: 24px;">
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-number">{{ stats.total_applications }}</div>
                    <div class="stat-label">总申请数</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-number">{{ stats.pending_approvals }}</div>
                    <div class="stat-label">待审批</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-number">{{ stats.approved_today }}</div>
                    <div class="stat-label">今日已批</div>
                  </div>
                </el-col>
                <el-col :span="6">
                  <div class="stat-card">
                    <div class="stat-number">{{ (stats.auto_approval_rate * 100).toFixed(1) }}%</div>
                    <div class="stat-label">自动审批率</div>
                  </div>
                </el-col>
              </el-row>

              <div class="approval-levels-chart">
                <h3>各级别审批分布</h3>
                <el-table :data="approvalLevelsData" style="width: 100%">
                  <el-table-column prop="level" label="审批级别" width="120" />
                  <el-table-column prop="count" label="数量" width="80" />
                  <el-table-column label="占比" width="200">
                    <template #default="{ row }">
                      <div style="display: flex; align-items: center;">
                        <el-progress 
                          :percentage="row.percentage" 
                          :color="row.color"
                          :show-text="false"
                          style="flex: 1; margin-right: 8px;"
                        />
                        <span>{{ row.percentage.toFixed(1) }}%</span>
                      </div>
                    </template>
                  </el-table-column>
                </el-table>
              </div>
            </div>
          </el-tab-pane>

          <!-- 审计日志 -->
          <el-tab-pane label="审计日志" name="logs" v-if="canViewAuditLogs">
            <div style="margin-bottom: 16px;">
              <el-button @click="loadAuditLogs">
                <el-icon><Refresh /></el-icon>
                刷新日志
              </el-button>
            </div>

            <el-table :data="auditLogs" style="width: 100%">
              <el-table-column prop="timestamp" label="时间" width="160">
                <template #default="{ row }">
                  {{ formatDate(row.timestamp) }}
                </template>
              </el-table-column>
              <el-table-column prop="username" label="用户" width="100" />
              <el-table-column prop="action" label="操作" width="150" />
              <el-table-column prop="resource_type" label="资源类型" width="100" />
              <el-table-column prop="resource_id" label="资源ID" width="150" />
              <el-table-column label="详情">
                <template #default="{ row }">
                  <el-popover placement="top" :width="400" trigger="hover">
                    <template #reference>
                      <el-button size="small">查看详情</el-button>
                    </template>
                    <pre>{{ JSON.stringify(row.details, null, 2) }}</pre>
                  </el-popover>
                </template>
              </el-table-column>
            </el-table>
          </el-tab-pane>
        </el-tabs>
      </div>
    </div>

    <!-- 创建用户对话框 -->
    <el-dialog v-model="showCreateUserDialog" title="创建用户" width="500px">
      <el-form :model="newUser" :rules="userRules" ref="userFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="newUser.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="newUser.email" placeholder="请输入邮箱" />
        </el-form-item>
        <el-form-item label="姓名" prop="full_name">
          <el-input v-model="newUser.full_name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="newUser.role" placeholder="请选择角色" style="width: 100%">
            <el-option 
              v-for="role in roles" 
              :key="role.role_name" 
              :label="role.role_display_name" 
              :value="role.role_name" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="newUser.password" type="password" placeholder="请输入密码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateUserDialog = false">取消</el-button>
        <el-button type="primary" @click="createUser" :loading="loading">创建</el-button>
      </template>
    </el-dialog>

    <!-- 角色权限查看对话框 -->
    <el-dialog v-model="showPermissionsDialog" title="角色权限详情" width="600px">
      <div v-if="selectedRole">
        <h4>{{ selectedRole.role_display_name }}</h4>
        <p>{{ selectedRole.description }}</p>
        <el-divider />
        <h5>权限列表：</h5>
        <el-tag 
          v-for="permission in selectedRole.permissions" 
          :key="permission" 
          style="margin: 4px;"
        >
          {{ getPermissionDisplayName(permission) }}
        </el-tag>
        <el-divider />
        <div v-if="selectedRole.approval_limits">
          <h5>审批限额：</h5>
          <p>最大金额：{{ formatCurrency(selectedRole.approval_limits.max_amount) }}</p>
          <p>最大风险评分：{{ selectedRole.approval_limits.max_risk_score }}</p>
          <p>最大处理时间：{{ selectedRole.approval_limits.max_processing_hours }} 小时</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Refresh } from '@element-plus/icons-vue'
import type { FormInstance, FormRules } from 'element-plus'

// 接口定义
interface User {
  user_id: string
  username: string
  email: string
  full_name: string
  role: string
  permissions: string[]
  approval_limits?: {
    max_amount: number
    max_risk_score: number
    max_processing_hours: number
  }
  is_active: boolean
  last_login?: string
}

interface Role {
  role_name: string
  role_display_name: string
  description: string
  permissions: string[]
  approval_limits?: {
    max_amount: number
    max_risk_score: number
    max_processing_hours: number
  }
}

const router = useRouter()

// 响应式数据
const activeTab = ref('users')
const users = ref<User[]>([])
const roles = ref<Role[]>([])
const auditLogs = ref([])
const stats = ref({
  total_applications: 0,
  pending_approvals: 0,
  approved_today: 0,
  rejected_today: 0,
  auto_approval_rate: 0,
  average_processing_time: 0,
  approval_levels: {}
})

const currentUser = ref<User | null>(null)
const loading = ref(false)
const showCreateUserDialog = ref(false)
const showPermissionsDialog = ref(false)
const selectedRole = ref<Role | null>(null)

// 表单数据
const newUser = reactive({
  username: '',
  email: '',
  full_name: '',
  role: '',
  password: ''
})

const userFormRef = ref<FormInstance>()

// 表单验证规则
const userRules: FormRules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '邮箱格式不正确', trigger: 'blur' }
  ],
  full_name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  role: [{ required: true, message: '请选择角色', trigger: 'change' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度至少6位', trigger: 'blur' }
  ]
}

// 计算属性
const canManageUsers = computed(() => {
  return currentUser.value?.permissions?.includes('manage_users')
})

const canViewAuditLogs = computed(() => {
  return currentUser.value?.permissions?.includes('view_audit_logs')
})

const approvalLevelsData = computed(() => {
  const levels = stats.value.approval_levels || {}
  const total = Object.values(levels).reduce((sum: number, count: any) => sum + count, 0)
  
  const levelNames = {
    auto: '自动审批',
    junior: '初级审批',
    senior: '高级审批',
    manager: '经理审批',
    director: '总监审批'
  }
  
  const colors = {
    auto: '#67C23A',
    junior: '#409EFF',
    senior: '#E6A23C',
    manager: '#F56C6C',
    director: '#909399'
  }
  
  return Object.entries(levels).map(([level, count]: [string, any]) => ({
    level: levelNames[level as keyof typeof levelNames] || level,
    count,
    percentage: total > 0 ? (count / total) * 100 : 0,
    color: colors[level as keyof typeof colors] || '#909399'
  }))
})

// API 调用函数
const api = {
  get: async (url: string) => {
    const token = localStorage.getItem('admin_token')
    const response = await fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    })
    
    if (!response.ok) {
      if (response.status === 401) {
        router.push('/admin/login')
        return
      }
      throw new Error(`请求失败: ${response.status}`)
    }
    
    return response.json()
  },
  
  post: async (url: string, data: any) => {
    const token = localStorage.getItem('admin_token')
    const response = await fetch(url, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(data)
    })
    
    if (!response.ok) {
      throw new Error(`请求失败: ${response.status}`)
    }
    
    return response.json()
  }
}

// 方法
const loadCurrentUser = async () => {
  try {
    currentUser.value = await api.get('/api/admin/profile')
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

const loadUsers = async () => {
  try {
    users.value = await api.get('/api/admin/users')
  } catch (error) {
    ElMessage.error('加载用户列表失败')
  }
}

const loadRoles = async () => {
  try {
    roles.value = await api.get('/api/admin/roles')
  } catch (error) {
    ElMessage.error('加载角色列表失败')
  }
}

const loadStats = async () => {
  try {
    stats.value = await api.get('/api/admin/approval-stats')
  } catch (error) {
    ElMessage.error('加载统计信息失败')
  }
}

const loadAuditLogs = async () => {
  try {
    auditLogs.value = await api.get('/api/admin/audit-logs')
  } catch (error) {
    ElMessage.error('加载审计日志失败')
  }
}

const createUser = async () => {
  if (!userFormRef.value) return
  
  try {
    const valid = await userFormRef.value.validate()
    if (!valid) return
    
    loading.value = true
    await api.post('/api/admin/users', newUser)
    
    ElMessage.success('用户创建成功')
    showCreateUserDialog.value = false
    
    // 重置表单
    Object.assign(newUser, {
      username: '',
      email: '',
      full_name: '',
      role: '',
      password: ''
    })
    
    // 重新加载用户列表
    await loadUsers()
    
  } catch (error) {
    ElMessage.error('创建用户失败')
  } finally {
    loading.value = false
  }
}

const editUser = (user: User) => {
  // 这里可以实现编辑用户功能
  ElMessage.info('编辑功能待实现')
}

const toggleUserStatus = async (user: User) => {
  try {
    await ElMessageBox.confirm(
      `确认${user.is_active ? '禁用' : '启用'}用户 ${user.username} 吗？`,
      '确认操作',
      { type: 'warning' }
    )
    
    // 这里调用API更新用户状态
    ElMessage.success(`用户已${user.is_active ? '禁用' : '启用'}`)
    
  } catch (error) {
    // 用户取消操作
  }
}

const viewRolePermissions = (role: Role) => {
  selectedRole.value = role
  showPermissionsDialog.value = true
}

const logout = async () => {
  try {
    await ElMessageBox.confirm('确认退出登录吗？', '确认操作', { type: 'warning' })
    localStorage.removeItem('admin_token')
    router.push('/admin/login')
  } catch (error) {
    // 用户取消
  }
}

// 工具函数
const formatCurrency = (amount: number): string => {
  if (amount === Infinity) return '无限额'
  return new Intl.NumberFormat('zh-CN', {
    style: 'currency',
    currency: 'CNY'
  }).format(amount)
}

const formatDate = (dateString: string): string => {
  return new Date(dateString).toLocaleString('zh-CN')
}

const getRoleTagType = (role: string): string => {
  const typeMap: Record<string, string> = {
    'admin': 'danger',
    'director': 'warning',
    'manager': 'primary',
    'senior': 'success',
    'junior': 'info',
    'viewer': ''
  }
  return typeMap[role] || ''
}

const getRoleDisplayName = (role: string): string => {
  const nameMap: Record<string, string> = {
    'admin': '系统管理员',
    'director': '总监',
    'manager': '部门经理',
    'senior': '高级审批员',
    'junior': '初级审批员',
    'viewer': '查看者'
  }
  return nameMap[role] || role
}

const getPermissionDisplayName = (permission: string): string => {
  const nameMap: Record<string, string> = {
    'view_applications': '查看申请',
    'manage_users': '用户管理',
    'junior_approve': '初级审批',
    'senior_approve': '高级审批',
    'manager_approve': '经理审批',
    'director_approve': '总监审批',
    'view_reports': '查看报表',
    'view_audit_logs': '查看审计日志'
  }
  return nameMap[permission] || permission
}

// 生命周期
onMounted(async () => {
  await loadCurrentUser()
  await loadUsers()
  await loadRoles()
  await loadStats()
  
  if (canViewAuditLogs.value) {
    await loadAuditLogs()
  }
})
</script>

<style scoped>
.admin-dashboard {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px 0;
}

.permissions-section {
  padding: 20px;
}

.stats-section {
  padding: 20px;
}

.stat-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  color: #409EFF;
  margin-bottom: 8px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.approval-levels-chart {
  background: white;
  padding: 20px;
  border-radius: 8px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}
</style>