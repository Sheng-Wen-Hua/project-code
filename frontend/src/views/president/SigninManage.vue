<template>
  <div>
    <el-table :data="activities" border v-loading="loading">
      <el-table-column prop="title" label="活动名称" />
      <el-table-column prop="event_time" label="活动时间" width="180" />
      <el-table-column label="操作" width="150">
        <template #default="scope">
          <el-button type="primary" size="small" @click="goToSignin(scope.row)">进入签到</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页组件（右下角） -->
    <div class="pagination" v-if="total > 0">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchActivities"
      />
    </div>

    <el-empty v-if="!loading && activities.length === 0" description="暂无进行中的活动" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'

const router = useRouter()
const activities = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchActivities = async () => {
  loading.value = true
  try {
    const res = await request.get('/activities/my-club/', {
      params: {
        status: 2,               // 进行中
        page: currentPage.value,
        page_size: pageSize
      }
    })
    if (res.code === 200) {
      // 兼容分页结构
      const data = res.data
      if (Array.isArray(data)) {
        activities.value = data
        total.value = data.length
      } else if (data && Array.isArray(data.results)) {
        activities.value = data.results
        total.value = data.total || 0
      } else {
        activities.value = []
        total.value = 0
      }
    } else {
      activities.value = []
      total.value = 0
    }
  } catch (e) {
    console.error('获取进行中活动失败', e)
    activities.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const goToSignin = (activity) => {
  router.push(`/president/signin/${activity.activity_id}`)
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>