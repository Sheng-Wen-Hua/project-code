<template>
  <div class="club-detail-wrapper" v-if="club">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" class="back-btn" @click="goBack">返回</el-button>
    </div>
    <div class="club-detail-container">
      <div class="detail-card">
        <div class="club-header">
          <h1 class="club-name">{{ club.club_name }}</h1>
          <div class="action-area">
            <el-tag v-if="membershipStatus === 'joined'" type="success" size="large" class="action-tag">已加入</el-tag>
            <el-tag v-else-if="membershipStatus === 'pending'" type="warning" size="large" class="action-tag">已提交申请</el-tag>
            <el-button
              v-if="membershipStatus === 'none' && userRole !== 2"
              type="primary"
              size="large"
              class="action-btn"
              @click="applyJoin"
              :loading="joinLoading"
            >申请加入</el-button>
            <!-- 退出社团：仅普通成员可退出，社长不显示（社长不能退出自己社团） -->
            <el-button
              v-if="membershipStatus === 'joined' && userRole === 0"
              type="danger"
              size="large"
              class="action-btn"
              @click="leaveClub"
              :loading="leaveLoading"
            >退出社团</el-button>
          </div>
        </div>

        <!-- 社团信息网格 -->
        <div class="info-grid">
          <div class="info-item">
            <span class="label">社团类型</span>
            <span class="value">{{ club.type || '-' }}</span>
          </div>
          <div class="info-item">
            <span class="label">成员数量</span>
            <span class="value">{{ club.member_count || 0 }}人</span>
          </div>
          <div class="info-item">
            <span class="label">成立时间</span>
            <span class="value">{{ formatDate(club.created_at) }}</span>
          </div>
        </div>

        <!-- 社团简介 -->
        <div class="info-block">
          <h3>社团简介</h3>
          <p>{{ club.introduction || '暂无简介' }}</p>
        </div>

        <!-- 社长信息（包含联系方式） -->
        <div class="info-block">
          <h3>社长信息</h3>
          <div class="info-grid half-grid">
            <div class="info-item">
              <span class="label">姓名：</span>
              <span class="value">{{ presidentName }}</span>
            </div>
            <div class="info-item">
              <span class="label">性别：</span>
              <span class="value">{{ presidentGender || '未设置' }}</span>
            </div>
            <div class="info-item">
              <span class="label">联系方式：</span>
              <span class="value">{{ presidentPhone || '暂无' }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const club = ref(null)
const userRole = ref(null)
const membershipStatus = ref('none')
const joinLoading = ref(false)
const leaveLoading = ref(false)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const presidentName = computed(() => club.value?.president?.real_name || club.value?.president_name || '未知')
const presidentGender = computed(() => club.value?.president?.gender || '')
const presidentPhone = computed(() => club.value?.president?.phone || '')

// 获取当前用户对该社团的成员状态（已加入或待审核）
const fetchMembershipStatus = async (clubId) => {
  try {
    // 获取已加入的社团（分页）
    const joinedRes = await api.get('/clubs/my/', { params: { page_size: 100 } })
    const joinedClubs = joinedRes.data.data.results || []
    const joinedIds = joinedClubs.map(c => c.club_id)

    if (joinedIds.includes(clubId)) {
      membershipStatus.value = 'joined'
      return
    }

    // 获取待审核申请（分页）
    const appsRes = await api.get('/clubs/my-applications/', { params: { page_size: 100 } })
    const pendingApps = appsRes.data.data.results || []
    const pendingIds = pendingApps.map(app => app.club_id)

    if (pendingIds.includes(clubId)) {
      membershipStatus.value = 'pending'
    } else {
      membershipStatus.value = 'none'
    }
  } catch (e) {
    console.error('获取状态失败', e)
    membershipStatus.value = 'none'
  }
}

const fetchDetail = async () => {
  const id = Number(route.params.id)
  try {
    const [clubRes, profileRes] = await Promise.all([
      api.get(`/clubs/${id}/`),
      api.get('/users/profile/')
    ])
    club.value = clubRes.data.data
    userRole.value = profileRes.data.data.role
    if (userRole.value !== 2) {
      await fetchMembershipStatus(id)
    } else {
      membershipStatus.value = 'none'
    }
  } catch (e) {
    console.error('获取详情失败', e)
    alert('获取社团信息失败')
  }
}

const applyJoin = async () => {
  joinLoading.value = true
  try {
    await api.post(`/clubs/${club.value.club_id}/join/`)
    alert('申请已提交')
    membershipStatus.value = 'pending'   // 立即改变状态
  } catch (e) {
    alert(e.response?.data?.message || '申请失败')
  } finally {
    joinLoading.value = false
  }
}

const leaveClub = async () => {
  if (!confirm('确定退出该社团吗？')) return
  leaveLoading.value = true
  try {
    await api.post(`/clubs/${club.value.club_id}/leave/`)
    alert('已退出社团')
    membershipStatus.value = 'none'
  } catch (e) {
    alert(e.response?.data?.message || '退出失败')
  } finally {
    leaveLoading.value = false
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return `${date.getFullYear()}年${date.getMonth() + 1}月${date.getDate()}日`
}

const goBack = () => {
  const from = route.query.from
  if (from === 'myClubs') {
    router.push('/profile?tab=myClubs')
  } else {
    router.back()
  }
}

onMounted(() => {
  fetchDetail()
})
</script>

<style scoped>
.club-detail-wrapper {
  position: relative;
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.back-btn {
  font-size: 14px;
  padding: 8px 20px;
}
.club-detail-container {
  width: 100%;
}
.detail-card {
  background: #fff;
  border-radius: 24px;
  padding: 30px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}
.club-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 15px;
}
.club-name {
  font-size: 32px;
  font-weight: bold;
  margin: 0;
}
.action-area {
  display: flex;
  justify-content: flex-end;
  min-width: 140px;
}
.action-tag,
.action-btn {
  height: 40px;
  font-size: 14px;
  padding: 0 24px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.action-tag {
  border-radius: 32px;
  margin: 0;
}
.info-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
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
.half-grid {
  grid-template-columns: repeat(2, 1fr);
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