<template>
  <div class="result-list-container">
    <h2 class="page-title">活动成果展示</h2>

    <!-- 搜索栏 -->
    <div class="filter-bar">
      <el-input
        v-model="search"
        placeholder="按活动名称搜索"
        clearable
        class="search-input"
        size="large"
        @clear="fetchResults"
        @keyup.enter="fetchResults"
      />
      <el-button type="primary" size="large" class="search-btn" @click="fetchResults">搜索</el-button>
    </div>

    <!-- 成果表格 -->
    <el-table :data="results" border class="result-table" v-loading="loading">
    <el-table-column label="活动名称" min-width="200">
    <template #default="scope">
        {{ scope.row.activity_title || '未知活动' }}
    </template>
    </el-table-column>
    <el-table-column prop="club_name" label="举办社团" min-width="150" />
    <el-table-column prop="content" label="成果概述" show-overflow-tooltip min-width="300" />
    <el-table-column prop="upload_time" label="发布时间" width="200" />
    <el-table-column label="操作" width="120" align="center">
        <template #default="scope">
        <el-button size="small" type="primary" @click="viewDetail(scope.row.result_id)">查看详情</el-button>
        </template>
    </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchResults"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const results = ref([])
const search = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)
const loading = ref(false)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchResults = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: search.value
    }
    const res = await api.get('/activities/results/', { params })
    // 假设后端返回分页结构 { data: { total, results } }，若不是则调整
    const data = res.data.data
    results.value = data.results || data || []
    total.value = data.total || results.value.length
  } catch (e) {
    console.error('获取成果列表失败', e)
    alert('获取成果列表失败')
  } finally {
    loading.value = false
  }
}

const viewDetail = (id) => {
  router.push(`/result/${id}`)
}

onMounted(() => {
  fetchResults()
})
</script>

<style scoped>
.result-list-container {
  padding: 5px 24px 24px 24px; 
}
.page-title {
  font-size: 30px;
  margin-bottom: 20px;
  font-weight: 500;
}
.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  align-items: center;
  flex-wrap: wrap;
}
.search-input {
  width: 300px;
}
.search-input :deep(.el-input__wrapper) {
  height: 40px;
  padding: 0 12px;
  font-size: 14px;
}
.search-btn {
  height: 36px;
  padding: 0 20px;
  font-size: 14px;
}
.result-table {
  width: 100%;
  font-size: 14px;
}
:deep(.el-table th) {
  font-size: 14px;
  padding: 12px 0;
}
:deep(.el-table td) {
  font-size: 13px;
  padding: 10px 0;
}
.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>