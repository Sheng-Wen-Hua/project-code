<template>
  <div class="my-clubs">
    <el-table :data="clubs" border stripe class="large-table" v-loading="loading">
      <el-table-column prop="club_name" label="社团名称" width="350" />
      <el-table-column prop="type" label="社团类型" width="350" />
      <el-table-column prop="member_count" label="成员数" width="200" />
      <el-table-column label="操作" width="300" align="center">
        <template #default="scope">
          <div class="action-buttons">
            <el-button size="small" type="primary" plain @click="viewDetail(scope.row.club_id)">查看详情</el-button>
            <el-button size="small" type="info" plain @click="viewMembers(scope.row.club_id)">成员列表</el-button>
            <el-button size="small" type="danger" plain @click="leaveClub(scope.row.club_id)">退出社团</el-button>
          </div>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件：始终显示 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchClubs"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const clubs = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchClubs = async () => {
  loading.value = true
  try {
    const res = await api.get('/clubs/my/', {
      params: { page: currentPage.value, page_size: pageSize }
    })
    if (res.data.code === 200) {
      clubs.value = res.data.data.results || []
      total.value = res.data.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const viewDetail = (clubId) => router.push(`/club/${clubId}?from=myClubs`)
const viewMembers = (clubId) => router.push(`/club-members/${clubId}?from=myClubs`)
const leaveClub = async (clubId) => {
  if (confirm('确定退出该社团吗？')) {
    await api.post(`/clubs/${clubId}/leave/`)
    fetchClubs()
  }
}

onMounted(() => fetchClubs())
</script>

<style scoped>
.my-clubs {
  max-width: 1200px;
  margin: 20px auto;
  padding: 0 20px;
}
.large-table :deep(.el-table th) {
  font-size: 14px;
  padding: 12px 0;
  background-color: #f5f7fa;
}
.large-table :deep(.el-table td) {
  font-size: 13px;
  padding: 10px 0;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
.action-buttons {
  display: flex;
  gap: 8px;
  justify-content: center;
}
</style>