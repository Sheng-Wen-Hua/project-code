<template>
  <div class="president-layout">
    <el-container class="full-container">
      <!-- 左侧菜单 -->
      <el-aside width="250px" class="president-aside">
        <div class="logo">社长管理中心</div>
        <el-menu :default-active="activeMenu" router background-color="#304156" text-color="#bfcbd9" active-text-color="#409EFF">
          <el-menu-item index="/president/club-info">
            <el-icon><OfficeBuilding /></el-icon>
            <span>社团信息管理</span>
          </el-menu-item>
          <el-menu-item index="/president/members">
            <el-icon><User /></el-icon>
            <span>社团成员管理</span>
          </el-menu-item>
          <el-menu-item index="/president/applications">
            <el-icon><Document /></el-icon>
            <span>入社申请管理</span>
          </el-menu-item>
          <el-sub-menu index="activity">
            <template #title>
              <el-icon><Calendar /></el-icon>
              <span>社团活动管理</span>
            </template>
            <el-menu-item index="/president/activity-create">活动发布</el-menu-item>
            <el-menu-item index="/president/activities">活动列表</el-menu-item>
            <el-menu-item index="/president/signin">签到管理</el-menu-item>
            <el-menu-item index="/president/results">活动成果管理</el-menu-item>
          </el-sub-menu>
          <el-menu-item index="/president/statistics">
            <el-icon><DataAnalysis /></el-icon>
            <span>数据统计</span>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <!-- 右侧内容区 -->
      <el-main class="president-main">
        <div class="content-header">
          <h2>{{ pageTitle }}</h2>
          <el-button type="primary" plain @click="goBack">返回首页</el-button>
        </div>
        <router-view />
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const route = useRoute()
const username = ref('')

const pageTitle = computed(() => {
  const titles = {
    '/president/club-info': '社团信息管理',
    '/president/members': '社团成员管理',
    '/president/applications': '入社申请管理',
    '/president/activity-create': '活动发布',
    '/president/activities': '活动列表',
    '/president/signin': '签到管理',
    '/president/results': '活动成果管理',
    '/president/statistics': '数据统计'
  }
  return titles[route.path] || '社长管理中心'
})

const activeMenu = computed(() => route.path)

const goBack = () => {
  router.push('/student')
}

onMounted(async () => {
  try {
    const token = sessionStorage.getItem('access_token')
    const res = await axios.get('http://127.0.0.1:8000/api/users/profile/', {
      headers: { Authorization: `Bearer ${token}` }
    })
    username.value = res.data.data.username
  } catch (e) {
    console.error('获取用户信息失败')
  }
})
</script>

<style scoped>
.president-layout {
  height: 100vh;
}
.full-container {
  height: 100%;
}
.president-aside {
  background-color: #304156;
}
.president-aside .logo {
  text-align: center;
  padding: 20px 0;
  font-size: 23px;
  font-weight: bold;
  border-bottom: 1px solid #4a5064;
  color: white;
}
.el-menu {
  border-right: none;
  background-color: #304156;
}

/* 一级菜单项（没有子菜单的） */
.el-menu-item {
  color: #bfcbd9;
  justify-content: flex-start;
  padding-left: 50px !important;
  font-size: 16px !important;
}

/* 关键修复：带子菜单的一级菜单（社团活动管理） */
:deep(.el-sub-menu > .el-sub-menu__title) {
  color: #bfcbd9 !important;
  justify-content: flex-start !important;
  padding-left: 50px !important;
  font-size: 16px !important;
}

/* 子菜单项（活动发布、活动列表等） */
:deep(.el-menu--inline .el-menu-item) {
  padding-left: 80px !important;
  font-size: 16px !important;
}

.el-menu-item.is-active {
  color: #409eff;
  background-color: #263445;
}

.president-main {
  background-color: #fff;
  padding: 20px;
  overflow-y: auto;
}
.content-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid #e6e6e6;
}
.content-header h2 {
  margin: 0;
  font-size: 22px;
  font-weight: 500;
}
</style>