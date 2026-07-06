<template>
  <div>
    <el-radio-group v-model="statusFilter" @change="handleStatusChange">
      <el-radio-button label="pending">待审核</el-radio-button>
      <el-radio-button label="approved">已通过</el-radio-button>
      <el-radio-button label="rejected">已拒绝</el-radio-button>
    </el-radio-group>

    <el-table 
      :data="applications" 
      border 
      v-loading="loading" 
      style="margin-top:20px"
    >
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="student_id" label="学号" />
      <el-table-column prop="apply_time" label="申请时间" />
      <el-table-column label="操作" v-if="statusFilter === 'pending'">
        <template #default="scope">
          <el-button size="small" type="success" @click="review(scope.row.member_id, 'approve')">通过</el-button>
          <el-button size="small" type="danger" @click="review(scope.row.member_id, 'reject')">拒绝</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件（右下角） -->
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
import { ref, watch, onMounted } from 'vue'
import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const statusFilter = ref('pending')
const applications = ref([])      // 始终为数组
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchApplications = async () => {
  loading.value = true
  try {
    const res = await api.get('/clubs/applications/', {
      params: {
        status: statusFilter.value,
        page: currentPage.value,
        page_size: pageSize
      }
    })
    if (res.data && res.data.code === 200) {
      // 确保 results 为数组，防止 null
      const results = res.data.data?.results
      applications.value = Array.isArray(results) ? results : []
      total.value = res.data.data?.total || 0
    } else {
      applications.value = []
      total.value = 0
    }
  } catch (e) {
    console.error('获取申请列表失败', e)
    applications.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const review = async (id, action) => {
  try {
    await api.patch(`/clubs/applications/${id}/`, { action })
    // 审核成功后刷新当前页
    fetchApplications()
  } catch (e) {
    alert(e.response?.data?.message || '操作失败')
  }
}

const handleStatusChange = () => {
  currentPage.value = 1
  fetchApplications()
}

// 监听 statusFilter 变化，重置页码
watch(statusFilter, () => {
  currentPage.value = 1
  fetchApplications()
})

// 初始化加载
onMounted(() => {
  fetchApplications()
})
</script>

<style scoped>
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>