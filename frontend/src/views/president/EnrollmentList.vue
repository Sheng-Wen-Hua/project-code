<template>
  <div class="enrollment-list">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" @click="goBack">返回</el-button>
    </div>
    <div class="container">
      <h2>报名学生列表</h2>
      <el-table :data="enrollments" border v-loading="loading">
        <el-table-column prop="real_name" label="姓名" />
        <el-table-column prop="student_id" label="学号" />
        <el-table-column prop="enroll_time" label="报名时间" width="180" />
      </el-table>

      <!-- 分页组件（右下角） -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="fetchEnrollments"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()
const activityId = route.params.id
const enrollments = ref([])
const loading = ref(false)

// 分页状态
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchEnrollments = async () => {
  loading.value = true
  try {
    const res = await request.get(`/activities/${activityId}/enrollments/`, {
      params: {
        page: currentPage.value,
        page_size: pageSize
      }
    })
    if (res.code === 200) {
      // 兼容分页结构
      if (res.data && Array.isArray(res.data.results)) {
        enrollments.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        enrollments.value = res.data
        total.value = enrollments.value.length
      } else {
        enrollments.value = []
        total.value = 0
      }
    } else {
      alert('获取报名列表失败: ' + (res.message || '未知错误'))
    }
  } catch (e) {
    console.error('获取报名列表失败', e)
    alert('获取报名列表失败')
  } finally {
    loading.value = false
  }
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchEnrollments()
})
</script>

<style scoped>
.enrollment-list {
  padding: 20px;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.container {
  max-width: 1000px;
  margin: 0 auto;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>