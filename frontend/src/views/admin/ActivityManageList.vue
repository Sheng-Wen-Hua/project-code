<template>
  <div class="activity-manage">
    <div class="filter-bar">
      <el-input
        v-model="searchKeyword"
        placeholder="活动名称"
        clearable
        style="width: 200px"
        @clear="fetchActivities"
        @keyup.enter="fetchActivities"
      />
      <el-select
        v-model="clubTypeFilter"
        placeholder="社团类型"
        clearable
        style="width: 140px"
        @change="fetchActivities"
      >
        <el-option label="学术类" value="学术类" />
        <el-option label="文艺类" value="文艺类" />
        <el-option label="体育类" value="体育类" />
        <el-option label="志愿类" value="志愿类" />
      </el-select>
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="开始日期"
        end-placeholder="结束日期"
        style="width: 260px"
        @change="fetchActivities"
      />
      <el-button type="primary" @click="fetchActivities">搜索</el-button>
    </div>

    <el-table :data="activities" border v-loading="loading" style="width: 100%">
      <el-table-column prop="title" label="活动名称" min-width="150" />
      <el-table-column prop="club_name" label="所属社团" min-width="120" />
      <el-table-column prop="event_time" label="活动时间" width="160" />
      <el-table-column prop="location" label="地点" min-width="120" />
      <el-table-column prop="current_participants" label="报名人数" width="80" />
      <el-table-column prop="max_participants" label="名额" width="80" />
      <el-table-column label="状态" width="100">
        <template #default="scope">
          <el-tag :type="getStatusType(scope.row.status)">
            {{ getStatusText(scope.row.status) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="240" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="viewDetail(scope.row)">详情</el-button>
          <el-button size="small" type="primary" @click="editActivity(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteActivity(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchActivities"
      />
    </div>

    <!-- 编辑活动对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑活动" width="500px">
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
        <el-button type="primary" @click="submitEdit" :loading="editLoading">保存</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="活动详情">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="活动名称">{{ currentActivity.title }}</el-descriptions-item>
        <el-descriptions-item label="社团">{{ currentActivity.club_name }}</el-descriptions-item>
        <el-descriptions-item label="时间">{{ currentActivity.event_time }}</el-descriptions-item>
        <el-descriptions-item label="地点">{{ currentActivity.location }}</el-descriptions-item>
        <el-descriptions-item label="内容">{{ currentActivity.content || '无' }}</el-descriptions-item>
        <el-descriptions-item label="报名人数">{{ currentActivity.current_participants }}/{{ currentActivity.max_participants }}</el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

const activities = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const clubTypeFilter = ref('')
const dateRange = ref([])
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const editDialogVisible = ref(false)
const editForm = ref({})
const editId = ref(null)
const editLoading = ref(false)
const detailVisible = ref(false)
const currentActivity = ref({})

const getStatusText = (status) => {
  const map = { 0: '待审核', 1: '可报名', 2: '进行中', 3: '已结束', 4: '已取消' }
  return map[status] || '未知'
}
const getStatusType = (status) => {
  if (status === 1) return 'success'
  if (status === 2) return 'warning'
  if (status === 3) return 'info'
  if (status === 4) return 'danger'
  return 'info'
}

const fetchActivities = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: searchKeyword.value,
      club_type: clubTypeFilter.value
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await request.get('/activities/', { params })
    if (res.code === 200) {
      activities.value = res.data.results || []
      total.value = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取活动列表失败')
    }
  } catch (e) {
    ElMessage.error('获取活动列表失败')
  } finally {
    loading.value = false
  }
}

const viewDetail = (row) => {
  currentActivity.value = row
  detailVisible.value = true
}

const editActivity = (row) => {
  editId.value = row.activity_id
  editForm.value = { ...row }
  editDialogVisible.value = true
}

const submitEdit = async () => {
  editLoading.value = true
  try {
    await request.put(`/activities/${editId.value}/`, editForm.value)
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
      await request.delete(`/activities/${row.activity_id}/`)
      ElMessage.success('删除成功')
      fetchActivities()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.activity-manage {
  padding: 20px;
}
.filter-bar {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>