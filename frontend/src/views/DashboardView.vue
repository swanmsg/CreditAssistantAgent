<template>
  <div class="dashboard-view">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>申请管理</h1>
        <p>查看和管理所有信贷申请</p>
      </div>

      <!-- 搜索和筛选 -->
      <div class="card">
        <div class="card-body">
          <el-row :gutter="16" style="margin-bottom: 16px;">
            <el-col :span="6">
              <el-input
                v-model="searchText"
                placeholder="搜索申请人姓名或申请ID"
                clearable
                @change="handleSearch"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>
            </el-col>
            <el-col :span="4">
              <el-select v-model="statusFilter" placeholder="筛选状态" clearable @change="handleFilter">
                <el-option label="全部" value="" />
                <el-option label="已提交" value="submitted" />
                <el-option label="风险评估中" value="risk_assessment" />
                <el-option label="审批中" value="approval_review" />
                <el-option label="已批准" value="approved" />
                <el-option label="已拒绝" value="rejected" />
                <el-option label="客服中" value="customer_service" />
              </el-select>
            </el-col>
            <el-col :span="4">
              <el-button type="primary" @click="refreshData">
                <el-icon><Refresh /></el-icon>
                刷新
              </el-button>
            </el-col>
          </el-row>
        </div>
      </div>

      <!-- 申请列表 -->
      <div class="card">
        <div class="card-header">
          <h2 class="card-title">申请列表</h2>
          <el-button type="primary" @click="goToNewApplication">
            <el-icon><Plus /></el-icon>
            新建申请
          </el-button>
        </div>
        <div class="card-body" style="padding: 0;">
          <el-table
            :data="filteredApplications"
            v-loading="applicationStore.loading"
            style="width: 100%"
            @row-click="viewApplication"
          >
            <el-table-column prop="application_id" label="申请ID" width="180" />
            <el-table-column prop="applicant_name" label="申请人" width="120" />
            <el-table-column prop="loan_amount" label="申请金额" width="120">
              <template #default="{ row }">
                {{ formatCurrency(row.loan_amount) }}
              </template>
            </el-table-column>
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                <el-tag :type="getStatusTagType(row.status)">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="申请时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column prop="updated_at" label="更新时间" width="180">
              <template #default="{ row }">
                {{ formatDate(row.updated_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button 
                  size="small" 
                  type="primary" 
                  @click.stop="viewApplication(row)"
                >
                  查看详情
                </el-button>
                <el-button 
                  size="small" 
                  type="success" 
                  @click.stop="chatWithApplication(row)"
                  v-if="canChat(row.status)"
                >
                  客服
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </div>

      <!-- 分页 -->
      <div style="display: flex; justify-content: center; margin-top: 20px;">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="totalCount"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search, Refresh, Plus } from '@element-plus/icons-vue'
import { useApplicationStore } from '@/stores/application'
import { formatCurrency, formatDate, getStatusText } from '@/utils/api'
import type { ApplicationListItem } from '@/types'

const router = useRouter()
const applicationStore = useApplicationStore()

// 搜索和筛选
const searchText = ref('')
const statusFilter = ref('')

// 分页
const currentPage = ref(1)
const pageSize = ref(20)
const totalCount = ref(0)

// 计算属性：过滤后的申请列表
const filteredApplications = computed(() => {
  let filtered = applicationStore.applications

  // 按状态筛选
  if (statusFilter.value) {
    filtered = filtered.filter(app => app.status === statusFilter.value)
  }

  // 按搜索文本筛选
  if (searchText.value) {
    const search = searchText.value.toLowerCase()
    filtered = filtered.filter(app => 
      app.applicant_name.toLowerCase().includes(search) ||
      app.application_id.toLowerCase().includes(search)
    )
  }

  totalCount.value = filtered.length
  
  // 分页
  const start = (currentPage.value - 1) * pageSize.value
  const end = start + pageSize.value
  return filtered.slice(start, end)
})

// 方法
const refreshData = async () => {
  await applicationStore.fetchApplications()
}

const handleSearch = () => {
  currentPage.value = 1
}

const handleFilter = () => {
  currentPage.value = 1
}

const handleSizeChange = (size: number) => {
  pageSize.value = size
  currentPage.value = 1
}

const handleCurrentChange = (page: number) => {
  currentPage.value = page
}

const viewApplication = (row: ApplicationListItem) => {
  router.push(`/application/${row.application_id}`)
}

const chatWithApplication = (row: ApplicationListItem) => {
  router.push(`/chat/${row.application_id}`)
}

const goToNewApplication = () => {
  router.push('/application')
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

onMounted(() => {
  refreshData()
})
</script>

<style scoped>
.dashboard-view {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px 0;
}

.el-table__row {
  cursor: pointer;
}

.el-table__row:hover {
  background-color: #f5f7fa;
}
</style>