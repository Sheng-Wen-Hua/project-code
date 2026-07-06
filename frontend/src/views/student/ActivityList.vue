<template>
  <div class="activity-list-container">
    <h2 class="page-title">活动中心</h2>

    <div class="filter-bar">
      <el-input
        v-model="search"
        placeholder="搜索活动名称"
        clearable
        class="search-input"
        size="large"
        @clear="fetchActivities"
        @keyup.enter="fetchActivities"
      />
      <el-select
        v-model="typeFilter"
        placeholder="社团类型"
        clearable
        class="filter-select"
        size="large"
        @change="fetchActivities"
      >
        <el-option label="学术类" value="学术类" />
        <el-option label="文艺类" value="文艺类" />
        <el-option label="体育类" value="体育类" />
        <el-option label="志愿类" value="志愿类" />
      </el-select>
      <el-select
        v-model="timeFilter"
        placeholder="时间筛选"
        clearable
        class="filter-select"
        size="large"
        @change="fetchActivities"
      >
        <el-option label="本周" value="week" />
        <el-option label="本月" value="month" />
        <el-option label="本学期" value="semester" />
      </el-select>
      <el-button type="primary" size="large" class="search-btn" @click="fetchActivities">搜索</el-button>
    </div>

    <div class="activities-grid">
      <el-card
        v-for="act in activities"
        :key="act.activity_id"
        class="activity-card"
        shadow="hover"
        @click="goToDetail(act.activity_id)"
      >
        <h3>{{ act.title }}</h3>
        <p class="intro">{{ truncateIntro(act.content) }}</p>
        <p class="info">社团：{{ act.club_name }}</p>
        <p class="info">时间：{{ formatTime(act.event_time) }}</p>
        <p class="info">地点：{{ act.location }}</p>
        <p class="info">报名：{{ act.current_participants }}/{{ act.max_participants }}</p>
        <div class="card-footer">
          <el-tag v-if="act.userStatus === 'checked'" type="success" class="status-tag">已签到</el-tag>
          <el-tag v-else-if="act.userStatus === 'enrolled'" type="warning" class="status-tag">已报名</el-tag>
          <el-button
            v-if="act.userStatus === 'none' && act.status === 1 && userRole !== 2"
            type="primary"
            size="default"
            plain
            class="apply-btn"
            @click.stop="enrollActivity(act.activity_id)"
            :loading="loadingActId === act.activity_id"
          >立即报名</el-button>
        </div>
      </el-card>
    </div>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchActivities"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'

const router = useRouter()
const activities = ref([])
const search = ref('')
const typeFilter = ref('')
const timeFilter = ref('')
const currentPage = ref(1)
const pageSize = 9
const total = ref(0)
const userRole = ref(null)
const loadingActId = ref(null)

const api = request

const truncateIntro = (content) => {
  if (!content) return '暂无活动介绍'
  return content.length > 50 ? content.slice(0, 50) + '...' : content
}

const formatTime = (time) => {
  if (!time) return '-'
  return time.replace('T', ' ').slice(0, 16)
}

// 获取当前用户的角色和活动报名状态（正确解析分页数据）
const fetchUserStatus = async () => {
  try {
    const [profileRes, myActsRes] = await Promise.all([
      request.get('/users/profile/'),
      request.get('/activities/my/')
    ])
    userRole.value = profileRes.data.role
    // myActsRes.data 是分页对象 { results: [...] }
    const activities = myActsRes.data.results || []
    const enrolledIds = activities.map(a => a.activity_id)
    const checkedIds = activities.filter(a => a.checkin_status === 1).map(a => a.activity_id)
    return { enrolledIds, checkedIds }
  } catch (e) {
    console.error('获取用户状态失败', e)
    return { enrolledIds: [], checkedIds: [] }
  }
}

// 计算时间筛选参数
const getTimeParams = () => {
  if (!timeFilter.value) return {}
  const now = new Date()
  let start, end
  if (timeFilter.value === 'week') {
    start = new Date(now)
    start.setDate(now.getDate() - 7)
    end = new Date()
  } else if (timeFilter.value === 'month') {
    start = new Date(now)
    start.setMonth(now.getMonth() - 1)
    end = new Date()
  } else if (timeFilter.value === 'semester') {
    start = new Date(now)
    start.setMonth(now.getMonth() - 6)
    end = new Date()
  }
  return {
    start_date: start.toISOString().slice(0, 10),
    end_date: end.toISOString().slice(0, 10)
  }
}

const fetchActivities = async () => {
  try {
    const timeParams = getTimeParams()
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: search.value,
      club_type: typeFilter.value,
      ...timeParams
    }
    const [actRes, { enrolledIds, checkedIds }] = await Promise.all([
      request.get('/activities/', { params }),
      fetchUserStatus()
    ])
    // actRes.data 是分页对象 { results: [...] }
    const actData = actRes.data.results || []
    activities.value = actData.map(act => ({
      ...act,
      userStatus: checkedIds.includes(act.activity_id) ? 'checked' : (enrolledIds.includes(act.activity_id) ? 'enrolled' : 'none')
    }))
    total.value = actRes.data.total || 0
  } catch (e) {
    console.error('获取活动列表失败', e)
    alert('获取活动列表失败')
  }
}

const enrollActivity = async (actId) => {
  loadingActId.value = actId
  try {
    await api.post(`/activities/${actId}/enroll/`)
    alert('报名成功')
    const index = activities.value.findIndex(a => a.activity_id === actId)
    if (index !== -1) activities.value[index].userStatus = 'enrolled'
  } catch (e) {
    alert(e.response?.data?.message || '报名失败')
  } finally {
    loadingActId.value = null
  }
}

const goToDetail = (actId) => {
  router.push(`/activity/${actId}`)
}

onMounted(() => {
  fetchActivities()
})
</script>

<style scoped>
.activity-list-container {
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
  margin-bottom: 24px;
  align-items: center;
  flex-wrap: wrap;
}
.search-input {
  width: 220px;
}
.filter-select {
  width: 140px;
}
.search-input :deep(.el-input__wrapper),
.filter-select :deep(.el-input__wrapper) {
  height: 40px;
  padding: 0 12px;
  font-size: 14px;
}
.search-btn {
  height: 36px;
  padding: 0 20px;
  font-size: 14px;
}
.activities-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
.activity-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  text-align: left;
  padding-left: 35px;
  padding-right: 25px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
}
.activity-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.1);
}
.activity-card h3 {
  font-size: 18px;
  margin-bottom: 8px;
}
.activity-card .intro {
  font-size: 14px;
  color: #666;
  margin: 6px 0;
  line-height: 1.4;
  min-height: 40px;
}
.activity-card .info {
  font-size: 14px;
  margin: 6px 0;
  color: #555;
}
.card-footer {
  margin-top: 16px;
  text-align: center;
}
.status-tag {
  font-size: 14px;
  padding: 4px 12px;
  height: auto;
}
.apply-btn {
  font-size: 14px;
  padding: 4px 12px;
  height: auto;
}
.pagination {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>