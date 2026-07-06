<template>
  <div class="member-participation-list">
    <div class="back-btn-wrapper">
      <el-button type="default" @click="goBack">返回</el-button>
    </div>
    <h2>成员活动参与次数统计</h2>
    <div class="search-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="按姓名搜索成员"
        clearable
        style="width: 250px"
        @clear="handleSearch"
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
    </div>
    <el-table :data="participationList" border v-loading="loading">
      <el-table-column prop="real_name" label="姓名" />
      <el-table-column prop="participation_count" label="参与次数" sortable />
    </el-table>

    <!-- 分页组件（右下角） -->
    <div class="pagination" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchFullList"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'
import { ElMessage } from 'element-plus'

const router = useRouter()
const participationList = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchFullList = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize
    }
    if (searchKeyword.value) {
      params.search = searchKeyword.value
    }
    const res = await request.get('/reports/participation/', { params })
    if (res.code === 200) {
      // 兼容分页结构
      if (res.data && Array.isArray(res.data.results)) {
        participationList.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        participationList.value = res.data
        total.value = participationList.value.length
      } else {
        participationList.value = []
        total.value = 0
      }
    } else {
      ElMessage.error(res.message || '获取数据失败')
    }
  } catch (e) {
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 搜索时重置页码
const handleSearch = () => {
  currentPage.value = 1
  fetchFullList()
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchFullList()
})
</script>

<style scoped>
.member-participation-list {
  padding: 20px;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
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