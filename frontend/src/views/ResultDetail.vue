<template>
  <div class="result-detail-wrapper" v-if="result">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" @click="goBack">返回</el-button>
    </div>
    <div class="result-detail-container">
      <div class="detail-card">
        <h1 class="title">{{ result.activity_title }} - 成果展示</h1>
        <div class="info-meta">
          <span>举办社团：{{ result.club_name }}</span>
          <span style="margin-left: 20px;">发布时间：{{ formatTime(result.upload_time) }}</span>
        </div>
        <div class="content">
          <h3>成果内容</h3>
          <p>{{ result.content }}</p>
        </div>
        <div v-if="result.image_url" class="image">
          <h3>现场图片</h3>
          <img :src="result.image_url" alt="活动成果图片" style="max-width:100%; border-radius:12px;" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const router = useRouter()
const result = ref(null)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchResult = async () => {
  const id = route.params.id
  try {
    const res = await api.get(`/activities/results/${id}/`)
    result.value = res.data.data
  } catch (e) {
    console.error(e)
    alert('获取成果详情失败')
    router.back()
  }
}

const formatTime = (time) => {
  if (!time) return '-'
  return time.replace('T', ' ').slice(0, 16)
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchResult()
})
</script>

<style scoped>
.result-detail-wrapper {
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
.result-detail-container {
  width: 100%;
}
.detail-card {
  background: #fff;
  border-radius: 24px;
  padding: 30px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}
.title {
  font-size: 28px;
  font-weight: bold;
  margin-bottom: 12px;
}
.info-meta {
  font-size: 13px;
  color: #909399;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid #ebeef5;
}
.content h3, .image h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 20px 0 12px 0;
  color: #409EFF;
  padding-left: 10px;
  border-left: 3px solid #409EFF;
}
.content p {
  font-size: 15px;
  line-height: 1.6;
  color: #606266;
}
</style>