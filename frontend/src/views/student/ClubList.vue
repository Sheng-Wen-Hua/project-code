<template>
  <div class="club-list-container">
    <h2 class="page-title">社团中心</h2>

    <!-- 搜索和筛选栏：统一高度 -->
    <div class="filter-bar">
      <el-input
        v-model="search"
        placeholder="搜索社团名称"
        clearable
        class="search-input"
        size="large"
        @clear="fetchClubs"
        @keyup.enter="fetchClubs"
      />
      <el-select
        v-model="typeFilter"
        placeholder="社团类型"
        clearable
        class="filter-select"
        size="large"
        @change="fetchClubs"
      >
        <el-option label="学术类" value="学术类" />
        <el-option label="文艺类" value="文艺类" />
        <el-option label="体育类" value="体育类" />
        <el-option label="志愿类" value="志愿类" />
      </el-select>
      <el-button type="primary" size="large" class="search-btn" @click="fetchClubs">搜索</el-button>
      <el-button 
        type="success" 
        size="large" 
        class="apply-club-btn"
        @click="showApplyDialog = true"
      >申请创建社团</el-button>
    </div>
    <!-- 卡片网格 -->
    <div class="clubs-grid">
      <el-card
        v-for="club in clubs"
        :key="club.club_id"
        class="club-card"
        shadow="hover"
        @click="goToDetail(club.club_id)"
      >
        <h3>{{ club.club_name }}</h3>

        <p class="intro">{{ truncateIntro(club.introduction) }}</p>
        <p class="info">社长：{{ club.president_name }}</p>
        <p class="info">类型：{{ club.type || '-' }}</p>
        <p class="info">成员数：{{ club.member_count }}</p>
        <div class="card-footer">
          <el-tag v-if="club.userStatus === 'joined'" type="success" class="status-tag">已加入</el-tag>
          <el-tag v-else-if="club.userStatus === 'pending'" type="warning" class="status-tag">已提交申请</el-tag>
          <el-button
            v-if="club.userStatus === 'none' && userRole !== 2"
            type="primary"
            size="default"
            plain
            class="apply-btn"
            @click.stop="applyJoin(club.club_id)"
            :loading="loadingClubId === club.club_id"
          >申请加入</el-button>
        </div>
      </el-card>
    </div>
    <!-- 分页组件：位于右下角 -->
    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchClubs"
      />
    </div>
    <div class="pagination">
      <el-pagination
        v-if="total > pageSize"
        layout="prev, pager, next"
        :total="total"
        :page-size="pageSize"
        v-model:current-page="currentPage"
        @current-change="fetchClubs"
      />
    </div>

        <!-- 申请创建社团对话框 -->
    <el-dialog v-model="showApplyDialog" title="申请创建社团" width="500px">
      <el-form :model="applyForm" label-width="80px">
        <el-form-item label="社团名称" required>
          <el-input v-model="applyForm.club_name" placeholder="请输入社团名称" />
        </el-form-item>
        <el-form-item label="社团类型">
          <el-select v-model="applyForm.type" placeholder="请选择社团类型" clearable>
            <el-option label="学术类" value="学术类" />
            <el-option label="文艺类" value="文艺类" />
            <el-option label="体育类" value="体育类" />
            <el-option label="志愿类" value="志愿类" />
          </el-select>
        </el-form-item>
        <el-form-item label="社团简介">
          <el-input type="textarea" v-model="applyForm.introduction" rows="4" placeholder="请输入社团简介" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showApplyDialog = false">取消</el-button>
        <el-button type="primary" @click="submitApplication" :loading="applyLoading">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const clubs = ref([])
const search = ref('')
const typeFilter = ref('')
const currentPage = ref(1)
const pageSize = 9
const total = ref(0)
const userRole = ref(null)
const loadingClubId = ref(null)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// 截取简介（50字）
const truncateIntro = (intro) => {
  if (!intro) return '暂无简介'
  return intro.length > 50 ? intro.slice(0, 50) + '...' : intro
}

// 获取当前用户的角色和社团状态（已加入ID、待审核ID）
const fetchUserStatus = async () => {
  try {
    const [profileRes, joinedRes, appsRes] = await Promise.all([
      api.get('/users/profile/'),
      api.get('/clubs/my/', { params: { page_size: 100 } }),
      api.get('/clubs/my-applications/', { params: { page_size: 100 } })
    ])
    userRole.value = profileRes.data.data.role
    const joinedClubs = joinedRes.data.data.results || []
    const joinedIds = joinedClubs.map(c => c.club_id)
    const pendingApps = appsRes.data.data.results || []
    const pendingIds = pendingApps.map(app => app.club_id)
    return { joinedIds, pendingIds }
  } catch (e) {
    console.error('获取用户状态失败', e)
    return { joinedIds: [], pendingIds: [] }
  }
}

const fetchClubs = async () => {
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: search.value,
      type: typeFilter.value
    }
    const [clubRes, { joinedIds, pendingIds }] = await Promise.all([
      api.get('/clubs/', { params }),
      fetchUserStatus()
    ])
    const clubData = clubRes.data.data.results
    clubs.value = clubData.map(club => ({
      ...club,
      userStatus: joinedIds.includes(club.club_id) ? 'joined' : (pendingIds.includes(club.club_id) ? 'pending' : 'none')
    }))
    total.value = clubRes.data.data.total
  } catch (e) {
    console.error('获取社团列表失败', e)
    alert('获取社团列表失败')
  }
}

const applyJoin = async (clubId) => {
  loadingClubId.value = clubId
  try {
    await api.post(`/clubs/${clubId}/join/`)
    alert('申请已提交')
    // 立即更新对应卡片的 userStatus 为 'pending'
    const index = clubs.value.findIndex(c => c.club_id === clubId)
    if (index !== -1) {
      clubs.value[index].userStatus = 'pending'
    }
  } catch (e) {
    alert(e.response?.data?.message || '申请失败')
  } finally {
    loadingClubId.value = null
  }
}
const goToDetail = (clubId) => {
  router.push(`/club/${clubId}`)
}

const showApplyDialog = ref(false)
const applyLoading = ref(false)
const applyForm = ref({
  club_name: '',
  type: '',
  introduction: ''
})

const submitApplication = async () => {
  if (!applyForm.value.club_name) {
    alert('请填写社团名称')
    return
  }
  applyLoading.value = true
  try {
    await api.post('/clubs/apply-club/', applyForm.value)
    alert('申请已提交，等待管理员审核')
    showApplyDialog.value = false
    applyForm.value = { club_name: '', type: '', introduction: '' }
  } catch (e) {
    alert(e.response?.data?.message || '提交失败')
  } finally {
    applyLoading.value = false
  }
}

onMounted(() => {
  fetchClubs()
})
</script>

<style scoped>
.club-list-container {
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
  height: 38px;
  padding: 0 20px;
  font-size: 14px;
}
.clubs-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}
.club-card {
  cursor: pointer;
  transition: transform 0.2s, box-shadow 0.2s;
  text-align: left;  
  padding-left: 35px;   
  padding-right: 25px;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;  
}
.club-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.1);
}
.club-card h3 {
  font-size: 18px;
  margin-bottom: 8px;
  text-align: left;
  margin-left: 0; 
}
.club-card .intro {
  font-size: 14px;
  color: #666;
  margin: 6px 0;
  line-height: 1.4;
  min-height: 40px;
  text-align: left;
  margin-left: 0; 
}
.club-card .info {
  font-size: 14px;
  margin: 4px 0;
  color: #555;
  text-align: left;
  margin-left: 0; 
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
.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
  align-items: center;
  flex-wrap: wrap;
}
/* 让申请创建社团按钮靠右 */
.apply-club-btn {
  margin-left: auto;
  height: 38px;
  padding: 0 20px;
  font-size: 14px;
}
</style>