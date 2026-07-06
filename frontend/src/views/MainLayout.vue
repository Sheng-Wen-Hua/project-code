<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside width="220px" class="sidebar">
      <div class="logo">
        <h2>社团活动管理</h2>
      </div>
      <el-menu
        :default-active="activeMenu"
        router
        background-color="#304156"
        text-color="#bfcbd9"
        active-text-color="#409EFF"
      >
        <!-- 1. 个人中心 -->
        <el-sub-menu index="personal">
          <template #title>
            <el-icon><User /></el-icon>
            <span>个人中心</span>
          </template>
          <el-menu-item index="/profile">
            <el-icon><UserFilled /></el-icon>
            <span>个人信息</span>
          </el-menu-item>
          <el-menu-item index="/change-password">
            <el-icon><Lock /></el-icon>
            <span>修改密码</span>
          </el-menu-item>
        </el-sub-menu>

        <!-- 2. 社团管理 -->
        <el-sub-menu index="clubs">
          <template #title>
            <el-icon><School /></el-icon>
            <span>社团管理</span>
          </template>
          <el-menu-item index="/clubs">
            <el-icon><List /></el-icon>
            <span>社团首页</span>
          </el-menu-item>
          <el-menu-item index="/my-clubs">
            <el-icon><Star /></el-icon>
            <span>我的社团</span>
          </el-menu-item>
          <!-- 仅社长可见，动态跳转到第一个管理的社团后台 -->
          <el-menu-item
            v-if="userRole === 1"
            :index="presidentDashboardIndex"
            @click="goPresidentDashboard"
          >
            <el-icon><Setting /></el-icon>
            <span>社长后台</span>
          </el-menu-item>
          <!-- 仅管理员可见 -->
          <el-menu-item v-if="userRole === 2" index="/admin/clubs-manage">
            <el-icon><Key /></el-icon>
            <span>社团总后台</span>
          </el-menu-item>
        </el-sub-menu>

        <!-- 用户管理（仅管理员） -->
        <el-menu-item v-if="userRole === 2" index="/admin/users">
          <el-icon><Avatar /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
      </el-menu>
    </el-aside>

    <!-- 右侧主体 -->
    <el-container>
      <el-header class="header">
        <span>欢迎你，{{ username }}</span>
        <el-button type="text" @click="logout" class="logout-btn">退出登录</el-button>
      </el-header>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script>
import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

export default {
  name: 'MainLayout',
  data() {
    return {
      username: '',
      userRole: 0,
      presidentClubId: null,   // 社长管理的第一个社团ID
    }
  },
  computed: {
    activeMenu() {
      return this.$route.path
    },
    presidentDashboardIndex() {
      return this.presidentClubId ? `/president/manage/${this.presidentClubId}` : '/my-clubs'
    }
  },
  async mounted() {
    try {
      const res = await api.get('/users/profile/')
      this.username = res.data.data.username
      this.userRole = res.data.data.role
      // 如果是社长，获取他管理的第一个社团ID
      if (this.userRole === 1) {
        const clubsRes = await api.get('/clubs/my/')
        const joined = clubsRes.data.data.joined_clubs
        // 社长只能管理自己创建的社团，这里取出社长身份（role=2）的社团
        // 但 MyClubsView 返回的是已加入社团，不区分角色，所以我们再查 president 字段
        // 简单方式：遍历 joined_clubs，找 president 是自己的社团
        // 也可直接请求 /clubs/ 过滤 president，但为了便捷，我们利用已加入数据再筛选
        // 这里采用更直接的方式：请求社团列表，过滤 president
        const allClubs = await api.get('/clubs/', { params: { page_size: 100 } })
        const myManaged = allClubs.data.data.results.filter(
          c => c.president === res.data.data.user_id
        )
        if (myManaged.length > 0) {
          this.presidentClubId = myManaged[0].club_id
        }
      }
    } catch (e) {
      console.error('获取用户信息失败', e)
      this.$router.push('/login')
    }
  },
  methods: {
    goPresidentDashboard() {
      if (this.presidentClubId) {
        this.$router.push(`/president/manage/${this.presidentClubId}`)
      } else {
        // 如果没有管理的社团，提示并跳转到社团首页
        this.$message.warning('您还没有创建任何社团')
        this.$router.push('/clubs')
      }
    },
    logout() {
      sessionStorage.removeItem('access_token')
      sessionStorage.removeItem('refresh_token')
      this.$router.push('/login')
    }
  }
}
</script>

<style scoped>
.layout-container {
  height: 100vh;
}
.sidebar {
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
  font-size: 18px;
}
.header {
  background: #fff;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding-right: 20px;
}
.logout-btn {
  margin-left: 20px;
}
</style>