<template>
  <div>
    <div style="margin-bottom: 10px;">
      <el-input 
        v-model="search" 
        placeholder="活动名称" 
        style="width: 250px" 
        clearable 
        @clear="handleSearch" 
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch" style="margin-left: 10px;">搜索</el-button>
    </div>

    <el-table :data="activities" border v-loading="loading">
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="event_time" label="活动时间" width="180" />
      <el-table-column prop="location" label="地点" />
      <el-table-column prop="current_participants" label="报名/名额" :formatter="(row) => `${row.current_participants}/${row.max_participants}`" />
      <el-table-column label="状态" width="120">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row)">
            {{ getStatusText(scope.row) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="350" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="viewDetail(scope.row)">详情</el-button>
          <el-button size="small" type="primary" @click="editActivity(scope.row)" :disabled="!canEdit(scope.row)">修改</el-button>
          <el-button size="small" @click="viewEnrollments(scope.row)">报名情况</el-button>
          <el-button size="small" type="danger" @click="deleteActivity(scope.row)">删除</el-button>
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

    <!-- 修改活动对话框 -->
    <el-dialog v-model="editDialogVisible" title="修改活动" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="标题">
          <el-input v-model="editForm.title" />
        </el-form-item>
        <el-form-item label="内容">
          <el-input type="textarea" v-model="editForm.content" rows="4" />
        </el-form-item>
        <el-form-item label="活动时间">
          <el-date-picker v-model="editForm.event_time" type="datetime" placeholder="选择时间" value-format="YYYY-MM-DD HH:mm:ss" />
        </el-form-item>
        <el-form-item label="地点">
          <el-input v-model="editForm.location" />
        </el-form-item>
        <el-form-item label="名额上限">
          <el-input-number v-model="editForm.max_participants" :min="1" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit" :loading="editLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const activities = ref([])
const search = ref('')
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

// 编辑相关
const editDialogVisible = ref(false)
const editForm = ref({})
const editId = ref(null)
const editLoading = ref(false)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  config.headers.Authorization = `Bearer ${sessionStorage.getItem('access_token')}`
  return config
})

// 获取活动状态文本
const getStatusText = (activity) => {
  const now = new Date()
  const eventTime = new Date(activity.event_time)
  const endTime = new Date(eventTime.getTime() + 6 * 60 * 60 * 1000)
  if (activity.status === 3) return '已结束'
  if (activity.status === 4) return '已取消'
  if (activity.status === 2) return '进行中'
  if (now >= endTime) return '已结束'
  if (now >= eventTime) return '进行中'
  const oneHourBefore = new Date(eventTime.getTime() - 60 * 60 * 1000)
  if (activity.current_participants >= activity.max_participants || now >= oneHourBefore) {
    return '不可报名'
  }
  return '可报名'
}

const getStatusType = (activity) => {
  const text = getStatusText(activity)
  if (text === '可报名') return 'success'
  if (text === '进行中') return 'warning'
  if (text === '已结束') return 'info'
  if (text === '不可报名') return 'danger'
  return 'info'
}

const canEdit = (activity) => {
  const now = new Date()
  const eventTime = new Date(activity.event_time)
  return now < eventTime && activity.status !== 4
}

const fetchActivities = async () => {
  loading.value = true
  try {
    const params = {
      search: search.value,
      page: currentPage.value,
      page_size: pageSize
    }
    const res = await api.get('/activities/my-club/', { params })
    if (res.data && res.data.code === 200) {
      activities.value = res.data.data.results || []
      total.value = res.data.data.total || 0
    } else {
      activities.value = []
      total.value = 0
    }
  } catch (e) {
    ElMessage.error('获取活动列表失败')
    activities.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

// 搜索时重置页码
const handleSearch = () => {
  currentPage.value = 1
  fetchActivities()
}

const viewDetail = (activity) => {
  router.push(`/activity/${activity.activity_id}?from=presidentActivities`)
}

const editActivity = (row) => {
  editId.value = row.activity_id
  editForm.value = { ...row }
  editDialogVisible.value = true
}

const saveEdit = async () => {
  editLoading.value = true
  try {
    await api.put(`/activities/${editId.value}/`, editForm.value)
    ElMessage.success('修改成功')
    editDialogVisible.value = false
    fetchActivities()
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '修改失败')
  } finally {
    editLoading.value = false
  }
}

const deleteActivity = (row) => {
  ElMessageBox.confirm(`确定删除活动“${row.title}”吗？`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await api.delete(`/activities/${row.activity_id}/`)
      ElMessage.success('删除成功')
      fetchActivities()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const viewEnrollments = (activity) => {
  router.push(`/president/enrollments/${activity.activity_id}`)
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