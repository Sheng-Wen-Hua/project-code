<template>
  <div class="members-page-wrapper" v-loading="loading">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" @click="goBack">返回</el-button>
    </div>
    <div class="members-container">
      <div class="members-card">
        <h1 class="title">{{ clubName }} - 成员列表</h1>
        <el-table :data="members" border stripe class="large-table" style="width: 100%">
          <el-table-column prop="real_name" label="姓名" min-width="150" />
          <el-table-column prop="student_id" label="学号" min-width="180" />
          <el-table-column prop="role" label="角色" width="120">
            <template #default="scope">
              {{ scope.row.role === 2 ? '社长' : scope.row.role === 1 ? '副社长' : '成员' }}
            </template>
          </el-table-column>
          <el-table-column prop="join_time" label="加入时间" min-width="200" />
        </el-table>
        <div v-if="members.length === 0 && !loading" class="empty-tip">暂无成员数据</div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const clubId = route.params.id
const clubName = ref('')
const members = ref([])
const loading = ref(false)

// 创建 axios 实例并配置 token 拦截器
const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

const fetchClubInfo = async () => {
  try {
    const res = await api.get(`/clubs/${clubId}/`)
    clubName.value = res.data.data.club_name
  } catch (e) {
    console.error('获取社团信息失败', e)
  }
}

const fetchMembers = async () => {
  loading.value = true
  try {
    const res = await api.get(`/clubs/${clubId}/members/`)
    members.value = res.data.data || []
  } catch (e) {
    console.error('获取成员列表失败', e)
    alert(e.response?.data?.message || '获取成员列表失败')
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  const from = route.query.from
  if (from === 'myClubs') {
    router.push('/profile?tab=myClubs')
  } else {
    router.back()
  }
}

onMounted(() => {
  fetchClubInfo()
  fetchMembers()
})
</script>

<style scoped>
.members-page-wrapper {
  position: relative;
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.back-btn-wrapper .el-button {
  font-size: 18px;
  padding: 10px 24px;
}
.members-container {
  width: 100%;
}
.members-card {
  background: #fff;
  border-radius: 28px;
  padding: 40px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.1);
}
.title {
  font-size: 36px;
  font-weight: bold;
  margin-bottom: 30px;
  text-align: center;
}
.large-table :deep(.el-table th) {
  font-size: 18px;
  padding: 16px 0;
  background-color: #f5f7fa;
}
.large-table :deep(.el-table td) {
  font-size: 16px;
  padding: 14px 0;
}
.empty-tip {
  text-align: center;
  font-size: 18px;
  color: #909399;
  padding: 40px 0;
}
</style>