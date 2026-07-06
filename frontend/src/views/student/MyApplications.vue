<template>
  <div class="my-applications">
    <el-table :data="applications" border stripe class="large-table" v-loading="loading">
      <el-table-column prop="club_name" label="社团名称" min-width="300" />
      <el-table-column prop="apply_time" label="申请时间" min-width="280" />
      <el-table-column label="状态" width="180" align="center">
        <template #default="scope">
          <el-tag :type="scope.row.status === 0 ? 'warning' : 'danger'" size="large">
            {{ scope.row.status === 0 ? '待审核' : '已拒绝' }}
          </el-tag>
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
        @current-change="fetchApplications"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const applications = ref([])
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

const fetchApplications = async () => {
  loading.value = true
  try {
    const res = await api.get('/clubs/my-applications/', {
      params: { page: currentPage.value, page_size: pageSize }
    })
    if (res.data.code === 200) {
      applications.value = res.data.data.results || []
      total.value = res.data.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  fetchApplications()
})
</script>

<style scoped>
.my-applications {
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
</style>