<template>
  <div class="profile-layout">
    <el-container>
      <el-aside width="250px" class="profile-aside">
        <div class="logo">个人中心</div>
        <el-menu :default-active="activeTab" @select="handleSelect" class="profile-menu">
          <el-menu-item index="info">
            <el-icon><User /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item index="password">
            <el-icon><Lock /></el-icon>
            <span>修改密码</span>
          </el-menu-item>

          <!-- 学生和社长专属菜单 -->
          <template v-if="userRole === 0 || userRole === 1">
            <el-menu-item index="applications">
              <el-icon><Document /></el-icon>
              <span>我的申请</span>
            </el-menu-item>
            <el-menu-item index="myClubs">
              <el-icon><OfficeBuilding /></el-icon>
              <span>我的社团</span>
            </el-menu-item>
            <el-menu-item index="myActivities">
              <el-icon><Calendar /></el-icon>
              <span>我的活动</span>
            </el-menu-item>
          </template>
        </el-menu>
      </el-aside>

      <!-- 右侧内容区 -->
      <el-container>
        <el-header class="profile-header">
          <h2 class="page-title">{{ pageTitle }}</h2>
          <el-button type="primary" plain class="back-home-btn" @click="goHome">返回首页</el-button>
        </el-header>
        <el-main>
          <component :is="currentComponent" />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, markRaw, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'
import ProfileInfo from '@/views/student/ProfileInfo.vue'
import ChangePassword from '@/views/student/ChangePassword.vue'
import MyApplications from '@/views/student/MyApplications.vue'
import MyClubs from '@/views/student/MyClubs.vue'
import MyActivities from '@/views/student/MyActivities.vue'

const router = useRouter()
const activeTab = ref('info')
const userRole = ref(null)
const route = useRoute()

const pageTitle = computed(() => {
  const titles = {
    info: '个人信息',
    password: '修改密码',
    applications: '我的申请',
    myClubs: '我的社团',
    myActivities: '我的活动'
  }
  return titles[activeTab.value] || '个人中心'
})

const componentMap = {
  info: markRaw(ProfileInfo),
  password: markRaw(ChangePassword),
  applications: markRaw(MyApplications),
  myClubs: markRaw(MyClubs),
  myActivities: markRaw(MyActivities)
}
const currentComponent = computed(() => componentMap[activeTab.value])

const handleSelect = (index) => {
  activeTab.value = index
  router.replace({ query: { tab: index } })
}
const goHome = () => {
  if (userRole.value === 2) {
    router.push('/admin/dashboard')
  } else {
    // 社长和学生都跳转到学生首页
    router.push('/student')
  }
}

onMounted(async () => {
  try {
    const token = sessionStorage.getItem('access_token')
    const res = await axios.get('http://127.0.0.1:8000/api/users/profile/', {
      headers: { Authorization: `Bearer ${token}` }
    })
    userRole.value = res.data.data.role

    // 从 URL 参数中读取 tab，切换到对应的菜单项
    const tabParam = route.query.tab
    if (tabParam && componentMap[tabParam]) {
      activeTab.value = tabParam
    } else {
      activeTab.value = 'info'   // 默认个人信息
    }
  } catch (e) {
    console.error('获取用户信息失败')
    router.push('/login')
  }
})
</script>

<style scoped>
.profile-layout {
  height: 100vh;
  overflow: hidden;
}
.profile-layout > .el-container {
  height: 100%;
}
.profile-aside {
  background-color: #fafafa;
  border-right: 1px solid #e6e6e6;
  padding-top: 20px;
  height: 100%;
}
.logo {
  text-align: center;
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 20px;
  padding-bottom: 15px;
  border-bottom: 1px solid #e6e6e6;
}
.profile-menu {
  border-right: none;
  background-color: #fafafa;
}
/* 强制修改菜单项样式 */
.profile-menu ::v-deep .el-menu-item {
  font-size: 16px !important;
  height: 52px !important;
  line-height: 52px !important;
  text-align: left !important;
  justify-content: flex-start !important;
  padding-left: 60px !important;
}
.profile-menu ::v-deep .el-menu-item span {
  font-size: 16px !important;
}
.profile-menu ::v-deep .el-menu-item .el-icon {
  font-size: 18px !important;
  margin-right: 12px !important;
}
.profile-header {
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 24px;
  height: 70px;
}
.page-title {
  margin: 0;
  font-size: 22px;
  font-weight: 500;
}
.back-home-btn {
  font-size: 16px;
  padding: 8px 20px;
  height: auto;
}
</style>