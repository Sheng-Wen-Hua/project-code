<template>
  <div class="my-activities">
    <el-table :data="activities" border stripe class="large-table" v-loading="loading">
      <el-table-column prop="title" label="活动名称" min-width="200" />
      <el-table-column prop="club_name" label="所属社团" min-width="150" />
      <el-table-column prop="event_time" label="活动时间" min-width="180" />
      <el-table-column label="活动状态" width="100">
        <template #default="scope">
          {{ statusMap[scope.row.status] || '未知' }}
        </template>
      </el-table-column>
      <el-table-column label="签到状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.checkin_status === 1 ? 'success' : 'info'">
            {{ scope.row.checkin_status === 1 ? '已签到' : '未签到' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" min-width="350" align="center">
        <template #default="scope">
          <div class="action-buttons">
            <el-button size="small" type="primary" plain @click="viewDetail(scope.row.activity_id)">查看详情</el-button>
            <el-button
              size="small"
              type="danger"
              plain
              :disabled="!(scope.row.status === 1 && scope.row.checkin_status === 0)"
              @click="cancel(scope.row.activity_id)"
            >取消报名</el-button>
            <el-button
              size="small"
              type="success"
              plain
              :disabled="!(scope.row.status === 2 && scope.row.checkin_status === 0)"
              @click="showCheckinDialog(scope.row)"
            >签到</el-button>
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
        @current-change="fetchActivities"
      />
    </div>

    <!-- 签到弹窗（保持原有） -->
    <el-dialog v-model="dialogVisible" title="签到" width="400px">
      <el-form>
        <el-form-item label="签到码">
          <el-input v-model="checkinCode" placeholder="请输入签到码" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="doCheckin" :loading="checkinLoading">确认签到</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const activities = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const dialogVisible = ref(false)
const checkinCode = ref('')
const checkinLoading = ref(false)
const currentActivity = ref(null)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const statusMap = { 0: '待审核', 1: '可报名', 2: '进行中', 3: '已结束', 4: '已取消' }

const fetchActivities = async () => {
  loading.value = true
  try {
    const params = { page: currentPage.value, page_size: pageSize }
    const res = await api.get('/activities/my/', { params })
    if (res.data.code === 200) {
      activities.value = res.data.data.results || []
      total.value = res.data.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

const viewDetail = (id) => {
  router.push(`/activity/${id}?from=myActivities`)
}

const cancel = async (id) => {
  if (!confirm('确定取消报名吗？')) return
  try {
    await api.post(`/activities/${id}/cancel/`)
    alert('取消报名成功')
    fetchActivities()
  } catch (e) {
    alert(e.response?.data?.message || '取消失败')
  }
}

const showCheckinDialog = (act) => {
  currentActivity.value = act
  checkinCode.value = ''
  dialogVisible.value = true
}

const doCheckin = async () => {
  if (!checkinCode.value) {
    alert('请输入签到码')
    return
  }
  checkinLoading.value = true
  try {
    await api.post(`/activities/${currentActivity.value.activity_id}/checkin/`, { code: checkinCode.value })
    alert('签到成功')
    dialogVisible.value = false
    fetchActivities()
  } catch (e) {
    alert(e.response?.data?.message || '签到失败')
  } finally {
    checkinLoading.value = false
  }
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.my-activities {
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