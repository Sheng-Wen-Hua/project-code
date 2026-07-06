<template>
  <div>
    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input 
        v-model="search" 
        placeholder="搜索成员姓名" 
        clearable 
        style="width: 200px;" 
        @clear="handleSearch" 
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
    </div>

    <!-- 成员表格 -->
    <el-table 
      :data="members" 
      border 
      v-loading="loading"
      :cell-style="{ textAlign: 'center' }" 
      :header-cell-style="{ textAlign: 'center' }"
    >
      <el-table-column prop="real_name" label="姓名" align="center" />
      <el-table-column prop="student_id" label="学号" align="center" />
      <el-table-column prop="join_time" label="加入时间" align="center" />
      <el-table-column label="操作" align="center">
        <template #default="scope">
          <el-button v-if="scope.row.role !== 2" size="small" type="danger" @click="remove(scope.row.member_id)">移除</el-button>
          <span v-else>——</span>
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
        @current-change="fetchMembers"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  config.headers.Authorization = `Bearer ${sessionStorage.getItem('access_token')}`
  return config
})

const members = ref([])
const search = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)
const loading = ref(false)

// 获取成员列表（支持分页和搜索）
const fetchMembers = async () => {
  loading.value = true
  try {
    const res = await api.get('/clubs/members/', {
      params: {
        page: currentPage.value,
        page_size: pageSize,
        search: search.value
      }
    })
    // 假设后端返回分页结构：{ code:200, data: { results: [...], total } }
    if (res.data && res.data.code === 200) {
      members.value = res.data.data.results || []
      total.value = res.data.data.total || 0
    } else {
      console.error('数据格式错误', res)
    }
  } catch (e) {
    console.error('获取成员列表失败', e)
    alert('获取成员列表失败')
  } finally {
    loading.value = false
  }
}

// 搜索处理（重置页码）
const handleSearch = () => {
  currentPage.value = 1
  fetchMembers()
}

// 移除成员
const remove = async (id) => {
  if (confirm('确定移除此成员？')) {
    try {
      await api.delete(`/clubs/members/${id}/`)
      fetchMembers() // 刷新当前页
    } catch (e) {
      alert('移除失败')
    }
  }
}

onMounted(() => {
  fetchMembers()
})
</script>

<style scoped>
.search-bar {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>