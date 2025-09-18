import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
    meta: { title: '首页' }
  },
  {
    path: '/application',
    name: 'Application',
    component: () => import('@/views/ApplicationView.vue'),
    meta: { title: '信贷申请' }
  },
  {
    path: '/application/:id',
    name: 'ApplicationDetail',
    component: () => import('@/views/ApplicationDetailView.vue'),
    meta: { title: '申请详情' }
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('@/views/DashboardView.vue'),
    meta: { title: '申请管理' }
  },
  {
    path: '/chat/:applicationId',
    name: 'Chat',
    component: () => import('@/views/ChatView.vue'),
    meta: { title: '智能客服' }
  },
  {
    path: '/admin/login',
    name: 'AdminLogin',
    component: () => import('@/views/AdminLogin.vue'),
    meta: { title: '管理员登录' }
  },
  {
    path: '/admin/dashboard',
    name: 'AdminDashboard',
    component: () => import('@/views/AdminDashboard.vue'),
    meta: { title: '管理后台', requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes
})

// 路由守卫 - 设置页面标题和权限检查
router.beforeEach((to) => {
  document.title = `${to.meta.title || '信贷多智能体助手'} - 信贷多智能体助手`
  
  // 检查管理后台权限
  if (to.meta.requiresAuth) {
    const token = localStorage.getItem('admin_token')
    if (!token) {
      return '/admin/login'
    }
  }
})

export default router