<template>
  <div class="application-view">
    <div class="container">
      <!-- 页面头部 -->
      <div class="page-header">
        <h1>信贷申请</h1>
        <p>请填写完整的申请信息，系统将自动进行风险评估和审批</p>
      </div>

      <!-- 申请表单 -->
      <div class="card">
        <div class="card-body">
          <el-form
            ref="formRef"
            :model="form"
            :rules="rules"
            label-width="120px"
            size="large"
            @submit.prevent
          >
            <!-- 申请人基本信息 -->
            <div class="form-section">
              <h3 class="form-section-title">申请人基本信息</h3>
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="姓名" prop="applicant_info.name">
                    <el-input v-model="form.applicant_info.name" placeholder="请输入姓名" />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="身份证号" prop="applicant_info.id_number">
                    <el-input v-model="form.applicant_info.id_number" placeholder="请输入身份证号" />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="手机号" prop="applicant_info.phone">
                    <el-input v-model="form.applicant_info.phone" placeholder="请输入手机号" />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="邮箱">
                    <el-input v-model="form.applicant_info.email" placeholder="请输入邮箱（选填）" />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="年龄" prop="applicant_info.age">
                    <el-input-number 
                      v-model="form.applicant_info.age" 
                      :min="18" 
                      :max="80" 
                      placeholder="请输入年龄"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="月收入(元)" prop="applicant_info.income">
                    <el-input-number 
                      v-model="form.applicant_info.income" 
                      :min="0" 
                      :precision="2"
                      placeholder="请输入月收入"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="就业状态" prop="applicant_info.employment_status">
                    <el-select v-model="form.applicant_info.employment_status" placeholder="请选择就业状态" style="width: 100%">
                      <el-option label="正式员工" value="正式员工" />
                      <el-option label="合同工" value="合同工" />
                      <el-option label="临时工" value="临时工" />
                      <el-option label="公务员" value="公务员" />
                      <el-option label="事业单位" value="事业单位" />
                      <el-option label="自由职业" value="自由职业" />
                      <el-option label="个体经营" value="个体经营" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="工作年限" prop="applicant_info.work_years">
                    <el-input-number 
                      v-model="form.applicant_info.work_years" 
                      :min="0" 
                      :max="50"
                      placeholder="请输入工作年限"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="教育程度" prop="applicant_info.education">
                    <el-select v-model="form.applicant_info.education" placeholder="请选择教育程度" style="width: 100%">
                      <el-option label="高中及以下" value="高中及以下" />
                      <el-option label="大专" value="大专" />
                      <el-option label="本科" value="本科" />
                      <el-option label="硕士" value="硕士" />
                      <el-option label="博士" value="博士" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="婚姻状况" prop="applicant_info.marital_status">
                    <el-select v-model="form.applicant_info.marital_status" placeholder="请选择婚姻状况" style="width: 100%">
                      <el-option label="未婚" value="未婚" />
                      <el-option label="已婚" value="已婚" />
                      <el-option label="离异" value="离异" />
                      <el-option label="丧偶" value="丧偶" />
                    </el-select>
                  </el-form-item>
                </el-col>
              </el-row>
            </div>

            <!-- 申请详情 -->
            <div class="form-section">
              <h3 class="form-section-title">申请详情</h3>
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="申请金额(元)" prop="application_details.loan_amount">
                    <el-input-number 
                      v-model="form.application_details.loan_amount" 
                      :min="1000" 
                      :max="1000000"
                      :precision="2"
                      placeholder="请输入申请金额"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="贷款期限(月)" prop="application_details.loan_term">
                    <el-input-number 
                      v-model="form.application_details.loan_term" 
                      :min="1" 
                      :max="360"
                      placeholder="请输入贷款期限"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
              </el-row>
              
              <el-form-item label="贷款用途" prop="application_details.loan_purpose">
                <el-select v-model="form.application_details.loan_purpose" placeholder="请选择贷款用途" style="width: 100%">
                  <el-option label="购房" value="购房" />
                  <el-option label="装修" value="装修" />
                  <el-option label="购车" value="购车" />
                  <el-option label="教育" value="教育" />
                  <el-option label="医疗" value="医疗" />
                  <el-option label="创业" value="创业" />
                  <el-option label="消费" value="消费" />
                  <el-option label="其他" value="其他" />
                </el-select>
              </el-form-item>
              
              <el-row :gutter="24">
                <el-col :span="12">
                  <el-form-item label="抵押物类型">
                    <el-select v-model="form.application_details.collateral_type" placeholder="请选择抵押物类型（选填）" style="width: 100%">
                      <el-option label="无" value="" />
                      <el-option label="房产" value="房产" />
                      <el-option label="车辆" value="车辆" />
                      <el-option label="其他" value="其他" />
                    </el-select>
                  </el-form-item>
                </el-col>
                <el-col :span="12">
                  <el-form-item label="抵押物价值(元)">
                    <el-input-number 
                      v-model="form.application_details.collateral_value" 
                      :min="0"
                      :precision="2"
                      placeholder="请输入抵押物价值（选填）"
                      style="width: 100%"
                    />
                  </el-form-item>
                </el-col>
              </el-row>
            </div>

            <!-- 操作按钮 -->
            <div style="text-align: center; margin-top: 40px;">
              <el-button size="large" @click="goBack">返回</el-button>
              <el-button 
                type="primary" 
                size="large" 
                :loading="loading"
                @click="submitApplication"
              >
                提交申请
              </el-button>
            </div>
          </el-form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import type { FormInstance, FormRules } from 'element-plus'
import { useApplicationStore } from '@/stores/application'
// import { generateCustomerId } from '@/utils/helpers'
import type { CreateApplicationRequest } from '@/types'

const router = useRouter()
const applicationStore = useApplicationStore()

const formRef = ref<FormInstance>()
const loading = ref(false)

// 表单数据
const form = reactive<CreateApplicationRequest>({
  customer_id: '',
  applicant_info: {
    name: '',
    id_number: '',
    phone: '',
    email: '',
    age: 25,
    income: 8000,
    employment_status: '',
    work_years: 1,
    education: '',
    marital_status: ''
  },
  application_details: {
    loan_amount: 100000,
    loan_purpose: '',
    loan_term: 36,
    collateral_type: '',
    collateral_value: 0
  }
})

// 表单验证规则
const rules: FormRules = {
  'applicant_info.name': [
    { required: true, message: '请输入姓名', trigger: 'blur' }
  ],
  'applicant_info.id_number': [
    { required: true, message: '请输入身份证号', trigger: 'blur' },
    { len: 18, message: '身份证号必须是18位', trigger: 'blur' }
  ],
  'applicant_info.phone': [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '手机号格式不正确', trigger: 'blur' }
  ],
  'applicant_info.age': [
    { required: true, message: '请输入年龄', trigger: 'blur' }
  ],
  'applicant_info.income': [
    { required: true, message: '请输入月收入', trigger: 'blur' }
  ],
  'applicant_info.employment_status': [
    { required: true, message: '请选择就业状态', trigger: 'change' }
  ],
  'applicant_info.work_years': [
    { required: true, message: '请输入工作年限', trigger: 'blur' }
  ],
  'applicant_info.education': [
    { required: true, message: '请选择教育程度', trigger: 'change' }
  ],
  'applicant_info.marital_status': [
    { required: true, message: '请选择婚姻状况', trigger: 'change' }
  ],
  'application_details.loan_amount': [
    { required: true, message: '请输入申请金额', trigger: 'blur' }
  ],
  'application_details.loan_term': [
    { required: true, message: '请输入贷款期限', trigger: 'blur' }
  ],
  'application_details.loan_purpose': [
    { required: true, message: '请选择贷款用途', trigger: 'change' }
  ]
}

// 生成客户ID的辅助函数
const generateCustomerId = () => {
  const timestamp = new Date().getTime().toString()
  const random = Math.random().toString(36).substring(2, 8).toUpperCase()
  return `CUS${timestamp.slice(-8)}${random}`
}

const submitApplication = async () => {
  if (!formRef.value) return
  
  try {
    const valid = await formRef.value.validate()
    if (!valid) return
    
    // 确认提交
    await ElMessageBox.confirm(
      '确认提交申请吗？提交后系统将自动进行风险评估和审批流程。',
      '确认提交',
      {
        confirmButtonText: '确认',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    loading.value = true
    
    // 生成客户ID
    form.customer_id = generateCustomerId()
    
    // 清理数据，确保空字符串在可选字段中正确处理
    const submitData = {
      customer_id: form.customer_id,
      applicant_info: {
        ...form.applicant_info,
        email: form.applicant_info.email || undefined,
        work_years: Number(form.applicant_info.work_years)
      },
      application_details: {
        ...form.application_details,
        loan_amount: Number(form.application_details.loan_amount),
        loan_term: Number(form.application_details.loan_term),
        collateral_type: form.application_details.collateral_type || undefined,
        collateral_value: form.application_details.collateral_value || undefined
      }
    }
    
    console.log('Submitting data:', JSON.stringify(submitData, null, 2))
    
    // 提交申请
    const response = await applicationStore.createApplication(submitData)
    
    ElMessage.success('申请提交成功！')
    
    // 跳转到申请详情页面
    router.push(`/application/${response.application_id}`)
    
  } catch (error: any) {
    if (error !== 'cancel') {
      console.error('Submit error:', error)
      
      // 处理不同类型的错误
      let errorMessage = '提交申请失败'
      
      if (error.response?.status === 422) {
        // 验证错误
        errorMessage = error.message || '数据验证失败，请检查表单填写'
      } else if (error.response?.status === 400) {
        errorMessage = '请求参数错误，请检查表单填写'
      } else if (error.response?.status >= 500) {
        errorMessage = '服务器错误，请稍后重试'
      } else {
        errorMessage = error.message || '提交申请失败'
      }
      
      ElMessage.error(errorMessage)
    }
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.back()
}
</script>

<style scoped>
.application-view {
  min-height: 100vh;
  background-color: #f5f7fa;
  padding: 20px 0;
}
</style>