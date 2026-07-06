import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Register from '../views/Register.vue'

// 布局组件
import AdminLayout from '../layouts/AdminLayout.vue'
import StudentLayout from '../layouts/StudentLayout.vue'
import PresidentLayout from '../layouts/PresidentLayout.vue'      // 只保留一次
import ProfileLayout from '../layouts/ProfileLayout.vue'

// 管理员页面
import ReportDashboard from '../views/admin/ReportDashboard.vue'
import AdminUsers from '../views/admin/AdminUsers.vue'
import AdminClubsManage from '../views/admin/AdminClubsManage.vue'
import ActivityManageList from '../views/admin/ActivityManageList.vue'
import ActivityResultManageList from '../views/admin/ActivityResultManageList.vue'

// 学生页面（顶部导航栏布局下的页面）
import StudentHome from '../views/student/StudentHome.vue'
import ClubList from '../views/student/ClubList.vue'
import ActivityList from '../views/student/ActivityList.vue'
import ResultList from '../views/student/ResultList.vue'

// 社长页面
import ClubInfo from '../views/president/ClubInfo.vue'
import MemberManage from '../views/president/MemberManage.vue'
import ApplicationManage from '../views/president/ApplicationManage.vue'
import ActivityCreate from '../views/president/ActivityCreate.vue'
import ActivityListPresident from '../views/president/ActivityList.vue'
import SigninManage from '../views/president/SigninManage.vue'
import ResultManage from '../views/president/ResultManage.vue'
import Statistics from '../views/president/Statistics.vue'

// 公共详情页（无菜单）
import ClubDetail from '../views/ClubDetail.vue'
import ActivityDetail from '../views/ActivityDetail.vue'
import ResultDetail from '../views/ResultDetail.vue'

// 辅助函数：获取用户角色
async function getUserRole() {
  const token = sessionStorage.getItem('access_token')
  if (!token) return null
  try {
    const { default: request } = await import('@/api/request')
    const res = await request.get('/users/profile/')
    return res.data.role
  } catch {
    return null
  }
}

const routes = [
  // 公开路由
  { path: '/login', component: Login, meta: { requiresAuth: false } },
  { path: '/register', component: Register, meta: { requiresAuth: false } },

  // ==================== 管理员路由 ====================
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, role: 2 },
    children: [
      { path: '', redirect: '/admin/dashboard' },
      { path: 'dashboard', component: ReportDashboard },
      { path: 'users', component: AdminUsers },
      { path: 'clubs', component: AdminClubsManage },
      { path: 'activities', component: ActivityManageList },
      { path: 'activity-results', component: ActivityResultManageList }
    ]
  },

  // ==================== 学生路由 ====================
  {
    path: '/club-members/:id',
    component: () => import('@/views/student/ClubMembers.vue'),
    meta: { requiresAuth: true }
  },
  { 
    path: '/activity/:id', 
    component: () => import('@/views/ActivityDetail.vue'), 
    meta: { requiresAuth: true } 
  },
  {
    path: '/result/:id',
    component: () => import('@/views/ResultDetail.vue'),
    meta: { requiresAuth: true }
  },
  { path: '/club/:id', component: ClubDetail, meta: { requiresAuth: true } },
    // 个人中心（统一使用 ProfileLayout，菜单根据角色动态显示）
  {
    path: '/profile',
    component: ProfileLayout,
    meta: { requiresAuth: true }
  },

  {
    path: '/student',
    component: StudentLayout,
    meta: { requiresAuth: true},
    children: [
      { path: '', component: StudentHome },
      { path: 'clubs', component: ClubList },
      { path: 'activities', component: ActivityList },
      { path: 'results', component: ResultList },
    ]
  },

  // ==================== 社长路由 ====================
  {
    path: '/president',
    component: PresidentLayout,
    meta: { requiresAuth: true, role: 1 },
    children: [
      { path: '', redirect: '/president/club-info' },
      { path: 'club-info', component: ClubInfo },
      { path: 'members', component: MemberManage },
      { path: 'applications', component: ApplicationManage },
      { path: 'activity-create', component: ActivityCreate },
      { path: 'activities', component: ActivityListPresident },
      { path: 'signin', component: SigninManage },
      { path: 'results', component: ResultManage },
      { path: 'statistics', component: Statistics },
      {
        path: 'enrollments/:id',
        component: () => import('@/views/president/EnrollmentList.vue'),
        name: 'EnrollmentList'
      },
      {
        path: 'signin/:id',
        component: () => import('@/views/president/SigninDetail.vue'),
        name: 'SigninDetail'
      },
      {
        path: 'publish-result',
        component: () => import('@/views/president/PublishResult.vue'),
        name: 'PublishResult'
      },
      {
        path: 'member-participation',
        component: () => import('@/views/president/MemberParticipationList.vue'),
        name: 'MemberParticipation'
      }
    ]
  },

  // 默认重定向
  { path: '/', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 全局前置守卫
router.beforeEach(async (to, from, next) => {
  const token = sessionStorage.getItem('access_token')
  const requiresAuth = to.meta.requiresAuth !== false

  if (!requiresAuth) {
    next()
    return
  }

  if (!token) {
    next('/login')
    return
  }

  // 获取用户角色
  let role = null
  try {
    const { default: request } = await import('@/api/request')
    const res = await request.get('/users/profile/')
    role = res.data.role
  } catch (e) {
    console.error('获取角色失败', e)
    next('/login')
    return
  }

  // 特殊处理：访问 /student 及其子路由时，允许学生(0)和社长(1)
  if (to.path.startsWith('/student')) {
    if (role === 0 || role === 1) {
      next()
    } else {
      next('/login')
    }
    return
  }

  // 其他路由按原有 role 限制
  const requiredRole = to.meta.role
  if (requiredRole !== undefined && role !== requiredRole) {
    // 跳转到对应角色首页
    if (role === 2) next('/admin/dashboard')
    else if (role === 1) next('/student')   // 社长重定向到学生首页
    else next('/student')
    return
  }

  next()
})

export default router