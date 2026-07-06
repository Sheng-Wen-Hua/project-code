<template>
  <div class="activity-detail-wrapper" v-if="activity">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" @click="goBack">返回</el-button>
    </div>
    <div class="activity-detail-container">
      <div class="detail-card">
        <div class="activity-header">
          <h1 class="title">{{ activity.title }}</h1>
          <div class="action-area">
            <el-tag v-if="userStatus === 'checked'" type="success" size="large" class="action-tag">已签到</el-tag>
            <el-tag v-else-if="userStatus === 'enrolled'" type="warning" size="large" class="action-tag">已报名</el-tag>
            <el-button
              v-if="userStatus === 'none' && activity.status === 1 && userRole !== 2 "
              type="primary"
              size="large"
              class="action-btn"
              @click="enroll"
              :loading="enrollLoading"
            >立即报名</el-button>
            <el-button
              v-if="userStatus === 'enrolled' && activity.status === 1 && userRole !== 2"
              type="danger"
              size="large"
              class="action-btn"
              @click="cancelEnroll"
              :loading="cancelLoading"
            >取消报名</el-button>
            <div v-if="userStatus === 'enrolled' && activity.status === 2 && !isChecked" class="checkin-area">
              <el-input v-model="checkinCode" placeholder="签到码" style="width: 150px; margin-right: 10px" />
              <el-button type="success" @click="doCheckin" :loading="checkinLoading">签到</el-button>
            </div>
          </div>
        </div>

        <div class="info-grid">
          <div class="info-item">
            <span class="label">社团名称</span>
            <span class="value">{{ activity.club_name }}</span>
          </div>
          <div class="info-item">
            <span class="label">活动时间</span>
            <span class="value">{{ formatTime(activity.event_time) }}</span>
          </div>
          <div class="info-item">
            <span class="label">活动地点</span>
            <span class="value">{{ activity.location }}</span>
          </div>
          <div class="info-item">
            <span class="label">报名人数</span>
            <span class="value">{{ activity.current_participants }}/{{ activity.max_participants }}</span>
          </div>
          <div class="info-item">
            <span class="label">活动状态</span>
            <span class="value">{{ statusText }}</span>
          </div>
        </div>

        <div class="info-block">
          <h3>活动详情</h3>
          <p>{{ activity.content || '暂无详细介绍' }}</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/api/request'  // 替换您自己创建的 axios 实例

const route = useRoute()
const router = useRouter()
const activity = ref(null)
const userRole = ref(null)
const userStatus = ref('none') // 'none', 'enrolled', 'checked'
const enrollLoading = ref(false)
const cancelLoading = ref(false)
const checkinLoading = ref(false)
const checkinCode = ref('')
const api = request


const statusText = computed(() => {
  const statusMap = { 0: '待审核', 1: '可报名', 2: '进行中', 3: '已结束', 4: '已取消' }
  return statusMap[activity.value?.status] || '未知'
})
const isChecked = computed(() => userStatus.value === 'checked')

const formatTime = (time) => {
  if (!time) return '-'
  return time.replace('T', ' ').slice(0, 16)
}

const fetchDetail = async () => {
  const id = route.params.id
  try {
    const [actRes, profileRes, myActsRes] = await Promise.all([
      request.get(`/activities/${id}/`),
      request.get('/users/profile/'),
      request.get('/activities/my/').catch(() => ({ data: [] }))
    ])
    if (actRes.code === 200) {
      activity.value = actRes.data
    } else {
      throw new Error(actRes.message)
    }
    userRole.value = profileRes.data.role
    // 兼容分页结构（results）或直接数组
    let myActs = []
    if (myActsRes.data && Array.isArray(myActsRes.data)) {
      myActs = myActsRes.data
    } else if (myActsRes.data && myActsRes.data.results && Array.isArray(myActsRes.data.results)) {
      myActs = myActsRes.data.results
    } else if (Array.isArray(myActsRes.data)) {
      myActs = myActsRes.data
    }
    const myAct = myActs.find(a => a.activity_id === parseInt(id))
    if (myAct) {
      userStatus.value = myAct.checkin_status === 1 ? 'checked' : 'enrolled'
    } else {
      userStatus.value = 'none'
    }
  } catch (e) {
    console.error('获取详情失败:', e)
    alert('获取活动详情失败')
    router.back()
  }
}

const enroll = async () => {
  enrollLoading.value = true
  try {
    const res = await api.post(`/activities/${activity.value.activity_id}/enroll/`)
    // 更新活动详情为后端返回的最新数据
    if (res.data && res.data.data) {
      activity.value = res.data.data
    }
    alert('报名成功')
    userStatus.value = 'enrolled'
  } catch (e) {
    alert(e.response?.data?.message || '报名失败')
  } finally {
    enrollLoading.value = false
  }
}

const cancelEnroll = async () => {
  cancelLoading.value = true
  try {
    await api.post(`/activities/${activity.value.activity_id}/cancel/`)
    alert('已取消报名')
    userStatus.value = 'none'
  } catch (e) {
    alert(e.response?.data?.message || '取消失败')
  } finally {
    cancelLoading.value = false
  }
}

const doCheckin = async () => {
  if (!checkinCode.value) {
    alert('请输入签到码')
    return
  }
  checkinLoading.value = true
  try {
    await api.post(`/activities/${activity.value.activity_id}/checkin/`, { code: checkinCode.value })
    alert('签到成功')
    userStatus.value = 'checked'
  } catch (e) {
    alert(e.response?.data?.message || '签到失败')
  } finally {
    checkinLoading.value = false
  }
}

// 在 ActivityDetail.vue 中修改 goBack 函数
const goBack = () => {
  const from = route.query.from
  if (from === 'myActivities') {
    router.push('/profile?tab=myActivities')
  } else if (from === 'myClubs') {
    router.push('/profile?tab=myClubs')
  } else if (from === 'presidentActivities') {
    router.push('/president/activities')
  } else {
    router.back()
  }
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.activity-detail-wrapper {
  position: relative;
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.back-btn-wrapper .el-button {
  font-size: 14px;
  padding: 8px 20px;
}
.activity-detail-container {
  width: 100%;
}
.detail-card {
  background: #fff;
  border-radius: 24px;
  padding: 30px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}
.activity-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}
.title {
  font-size: 32px;
  font-weight: bold;
  margin: 0;
}
.action-area {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
}
.action-tag, .action-btn {
  height: 40px;
  font-size: 14px;
  padding: 0 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.checkin-area {
  display: flex;
  align-items: center;
}
.info-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 20px;
  background: #f8f9fa;
  padding: 20px;
  border-radius: 16px;
  margin-bottom: 30px;
}
.info-item {
  display: flex;
  flex-direction: column;
}
.info-item .label {
  font-size: 13px;
  color: #909399;
  margin-bottom: 6px;
}
.info-item .value {
  font-size: 18px;
  font-weight: 500;
  color: #303133;
}
.info-block {
  margin-bottom: 30px;
  border-bottom: 1px solid #ebeef5;
  padding-bottom: 20px;
}
.info-block h3 {
  font-size: 20px;
  font-weight: 600;
  margin: 0 0 15px 0;
  color: #409EFF;
  padding-left: 12px;
  border-left: 4px solid #409EFF;
}
.info-block p {
  font-size: 15px;
  line-height: 1.6;
  color: #606266;
  margin: 0;
}
</style>