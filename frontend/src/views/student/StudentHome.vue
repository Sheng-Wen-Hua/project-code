<template>
  <div class="home">
    <div class="banner">
      <img src="@/assets/banner.png" alt="社团活动管理系统横幅" class="banner-image" />
    </div>

    <!-- 推荐社团模块 -->
    <div class="section-header">
      <h3 class="section-title">推荐社团</h3>
      <el-button type="text" class="expand-btn" @click="goToClubs">>展开</el-button>
    </div>
    <el-carousel height="200px" indicator-position="outside" v-if="topClubs.length > 0">
      <el-carousel-item v-for="club in topClubs" :key="club.club_id">
        <div class="club-card" @click="goClub(club.club_id)">
          <h4 class="club-name">{{ club.club_name }}</h4>
          <p class="club-intro">{{ club.introduction || '暂无简介' }}</p>
        </div>
      </el-carousel-item>
    </el-carousel>
    <el-empty v-else description="暂无社团数据" :image-size="80" />

    <el-row :gutter="24">
      <el-col :span="12">
        <div class="section-header">
          <h3 class="section-title">热门活动</h3>
          <el-button type="text" class="expand-btn" @click="goToActivities">>展开</el-button>
        </div>
        <div v-for="act in hotActivities" :key="act.activity_id" class="activity-item" @click="goActivity(act.activity_id)">
          <span class="activity-title">{{ act.title }}</span>
          <span class="activity-time">{{ formatTime(act.event_time) }}</span>
        </div>
        <el-empty v-if="hotActivities.length === 0" description="暂无活动数据" :image-size="60" />
      </el-col>
      <el-col :span="12">
        <div class="section-header">
          <h3 class="section-title">最新成果</h3>
          <el-button type="text" class="expand-btn" @click="goToResults">>展开</el-button>
        </div>
        <div v-for="res in latestResults" :key="res.result_id" class="result-item" @click="goResult(res.result_id)">
          <span class="result-title">{{ res.activity_title || '成果' }}</span>
          <span class="result-time">{{ formatTime(res.upload_time) }}</span>
        </div>
        <el-empty v-if="latestResults.length === 0" description="暂无成果数据" :image-size="60" />
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const topClubs = ref([])
const hotActivities = ref([])
const latestResults = ref([])

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchData = async () => {
  try {
    // 并发请求所有数据
    const [clubsRes, actsRes, resultsRes] = await Promise.all([
      api.get('/clubs/', { params: { page_size: 5 } }),
      api.get('/activities/', { params: { page_size: 5 } }),
      api.get('/activities/results/', { params: { page_size: 5 } })
    ])
    
    // 解析社团数据 - 后端返回结构: { code, data: { total, results } }
    if (clubsRes.data && clubsRes.data.code === 200) {
      const clubsData = clubsRes.data.data
      topClubs.value = clubsData.results || []
    } else {
      topClubs.value = []
    }
    
    // 解析活动数据
    if (actsRes.data && actsRes.data.code === 200) {
      const actsData = actsRes.data.data
      hotActivities.value = actsData.results || []
    } else {
      hotActivities.value = []
    }
    
    // 解析成果数据 - 后端返回结构: { code, data: [...] }
    if (resultsRes.data && resultsRes.data.code === 200) {
      latestResults.value = resultsRes.data.data.results || []
    } else {
      latestResults.value = []
    }
    
  } catch (e) {
    console.error('获取首页数据失败', e)
  }
}

const goClub = (id) => router.push(`/club/${id}`)
const goActivity = (id) => router.push(`/activity/${id}`)
const goResult = (id) => router.push(`/result/${id}`)

const goToClubs = () => router.push('/student/clubs')
const goToActivities = () => router.push('/student/activities')
const goToResults = () => router.push('/student/results')

const formatTime = (time) => {
  if (!time) return ''
  return time.replace('T', ' ').slice(0, 16)
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.home {
  padding: 5px 24px 24px 24px;   /* 上内边距减小到20px（原24px） */
}
.banner {
  width: 100%;
  height: 200px;                  /* 固定高度，使图片变矮 */
  overflow: hidden;
  border-radius: 16px;
  margin-bottom: 20px;
}
.banner-image {
  width: 100%;
  height: 100%;
  object-fit: cover;              /* 确保图片填满且不变形 */
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 28px 0 18px 0;
}
.section-title {
  font-size: 22px;
  margin: 0;
  font-weight: 500;
}
.expand-btn {
  font-size: 16px;
  color: #409EFF;
}
/* 推荐社团卡片样式 */
.club-card {
  background-image: url('@/assets/club-bg.jpg'); 
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  border-radius: 24px;
  overflow: hidden;               /* 确保圆角生效 */
  padding-top: 0px;
  cursor: pointer;
  height: 100%;
  min-height: 160px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
  transition: transform 0.2s, box-shadow 0.2s;
  display: flex;
  flex-direction: column;
  justify-content: flex-start;    /* 垂直靠上 */
  align-items: center;            /* 水平居中 */
  text-align: center;             /* 文字居中 */
}

.club-name {
  font-size: 32px;
  font-weight: bold;
  margin-bottom: 12px;
  color: #032354;   
}

.club-intro {
  font-size: 18px;
  color: #2c5282; 
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.el-carousel__item {
  border-radius: 24px;
  overflow: hidden;
}
.club-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 20px rgba(0,0,0,0.12);
}
/* 活动和成果条目样式 */
.activity-item, .result-item {
  background: #fafafa;
  margin-bottom: 16px;
  padding: 16px 20px;
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: center;
  transition: background 0.2s;
}
.activity-item:hover, .result-item:hover {
  background: #f0f0f0;
}
.activity-title, .result-title {
  font-weight: 500;
  font-size: 18px;
  color: #2c3e50;
}
.activity-time, .result-time {
  color: #7f8c8d;
  font-size: 15px;
}

</style>