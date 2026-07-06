<template>
  <div class="student-layout">
    <el-header class="header">
      <div class="logo">社团活动管理系统</div>
      <div class="nav">
        <router-link to="/student">首页</router-link>
        <router-link to="/student/clubs">社团中心</router-link>
        <router-link to="/student/activities">活动中心</router-link>
        <router-link to="/student/results">活动成果展示</router-link>
        <!-- 社长专属：只有 role === 1 才显示 -->
        <router-link v-if="userRole === 1" to="/president">社长管理中心</router-link>
      </div>
      <div class="user-dropdown">
        <el-dropdown @command="handleCommand">
          <span class="username">{{ username }} <el-icon><ArrowDown /></el-icon></span>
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
    <div class="content-container">
        <router-view />
    </div>
    </el-main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const username = ref('')
const userRole = ref(0)

const handleCommand = (command) => {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'logout') {
    sessionStorage.removeItem('access_token')
    router.push('/login')
  }
}

onMounted(async () => {
  try {
    const token = sessionStorage.getItem('access_token')
    const res = await axios.get('http://127.0.0.1:8000/api/users/profile/', {
      headers: { Authorization: `Bearer ${token}` }
    })
    username.value = res.data.data.username
    userRole.value = res.data.data.role
  } catch (e) {
    console.error('获取用户信息失败')
  }
})
</script>

<style scoped>
.student-layout {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}
.header {
  background: #013365;
  color: white;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 30px;
  height: 75px;
}
.logo {
  font-size: 24px;
  font-weight: bold;
}
.nav a {
  color: white;
  margin: 0 20px;
  text-decoration: none;
  font-size: 19px;
  transition: all 0.2s;
}
.nav a.router-link-exact-active {
  font-weight: bold;
  color: white;
}
.user-dropdown {
  cursor: pointer;
}
.username {
  color: white;
  font-size: 18px;
}
.el-main {
  background-color: #f0f2f5;
  padding: 10px 20px 20px 20px;
}
@media (max-width: 1000px) {
  .header { padding: 0 15px; height: 75px; flex-wrap: wrap; }
  .logo { font-size: 18px; margin-right: 15px; }
  .nav a { margin: 0 10px; font-size: 14px; }
  .username { font-size: 13px; }
}
:deep(.el-dropdown-menu) { font-size: 14px; min-width: 120px; }
:deep(.el-dropdown-menu__item) { padding: 8px 16px; font-size: 14px; }

.content-container {
  max-width: 1200px;
  margin: 0 auto;
  width: 100%;
}
</style>