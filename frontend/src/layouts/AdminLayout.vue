<template>
  <el-container class="admin-container">
    <el-aside width="250px" class="admin-sidebar">
      <div class="logo">
        <h2>社团管理系统</h2>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <el-menu-item index="/admin/dashboard">
          <el-icon><DataLine /></el-icon>
          <span>报表中心</span>
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        <el-menu-item index="/admin/clubs">
          <el-icon><OfficeBuilding /></el-icon>
          <span>社团管理</span>
        </el-menu-item>
        <el-sub-menu index="activity">
          <template #title>
            <el-icon><Calendar /></el-icon>
            <span>活动管理</span>
          </template>
          <el-menu-item index="/admin/activities">
            <el-icon><List /></el-icon>
            <span>活动列表</span>
          </el-menu-item>
          <el-menu-item index="/admin/activity-results">
            <el-icon><Picture /></el-icon>
            <span>活动成果</span>
          </el-menu-item>
        </el-sub-menu>
      </el-menu>
    </el-aside>

    <el-container>
      <el-header class="admin-header">
        <div class="header-left">
          <h2 class="page-title">{{ pageTitle }}</h2>
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCommand">
            <span class="username">
              欢迎您，{{ username }}
              <el-icon><CaretBottom /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">个人中心</el-dropdown-item>
                <el-dropdown-item command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from 'axios'

const router = useRouter()
const route = useRoute()
const username = ref('')

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/admin/dashboard': '报表中心',
    '/admin/users': '用户管理',
    '/admin/clubs': '社团管理',
    '/admin/activities': '活动列表',
    '/admin/activity-results': '活动成果'
  }
  return titles[route.path] || '管理后台'
})

const fetchUserInfo = async () => {
  try {
    const token = sessionStorage.getItem('access_token')
    const res = await axios.get('http://127.0.0.1:8000/api/users/profile/', {
      headers: { Authorization: `Bearer ${token}` }
    })
    username.value = res.data.data.username
  } catch {
    ElMessage.error('获取用户信息失败')
    router.push('/login')
  }
}

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('refresh_token')
    router.push('/login')
  }
}

onMounted(() => {
  fetchUserInfo()
})
</script>

<style scoped>
.admin-container {
  height: 100vh;
}
.admin-sidebar {
  background-color: #304156;
  overflow-y: auto;
}
.logo {
  text-align: center;
  padding: 20px 0;
  color: white;
  border-bottom: 1px solid #4a5064;
}
.logo h2 {
  margin: 0;
  font-size: 23px;
}
.el-menu {
  border-right: none;
  background-color: #304156;
}
/* 一级菜单项（没有子菜单的） */
.el-menu-item {
  color: #bfcbd9;
  justify-content: flex-start;
  padding-left: 65px !important;
}
/* 带子菜单的一级菜单（活动管理） */
:deep(.el-sub-menu > .el-sub-menu__title) {
  color: #bfcbd9 !important;
  justify-content: flex-start !important;
  padding-left: 65px !important;
}
/* 子菜单项（活动列表、活动成果） */
:deep(.el-menu--inline .el-menu-item) {
  padding-left: 65px !important;
}
.el-menu-item.is-active {
  color: #409eff;
  background-color: #263445;
}
.admin-header {
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0 20px;
  height: 70px;
}
.header-left .page-title {
  margin: 0;
  font-size: 20px;
  font-weight: 500;
}
.username {
  cursor: pointer;
  font-weight: 500;
}
.el-menu-item,
:deep(.el-sub-menu > .el-sub-menu__title) {
  font-size: 16px;
}
:deep(.el-menu--inline .el-menu-item) {
  font-size: 16px;
}
.el-menu-item .el-icon,
:deep(.el-sub-menu__title .el-icon) {
  font-size: 18px;
}
</style>