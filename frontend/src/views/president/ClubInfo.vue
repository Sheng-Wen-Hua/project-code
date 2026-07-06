<template>
  <div class="club-info">
    <div class="info-card">
      <el-form :model="form" :disabled="!isEditing" label-width="120px" label-position="right" class="info-form">
        <el-form-item label="社团名称">
          <el-input v-model="form.club_name" placeholder="请输入社团名称" class="large-input" />
        </el-form-item>
        <el-form-item label="社团类型">
        <el-select v-model="form.type" placeholder="请选择社团类型" clearable class="large-input">
            <el-option label="学术类" value="学术类" />
            <el-option label="文艺类" value="文艺类" />
            <el-option label="体育类" value="体育类" />
            <el-option label="志愿类" value="志愿类" />
        </el-select>
        </el-form-item>
        <el-form-item label="社团简介">
          <el-input type="textarea" v-model="form.introduction" rows="4" placeholder="请输入社团简介" class="large-textarea" />
        </el-form-item>
      </el-form>
      <div class="form-actions">
        <el-button v-if="!isEditing" type="primary" size="large" @click="startEdit">修改信息</el-button>
        <template v-else>
          <el-button type="success" size="large" @click="save" :loading="saveLoading">保存</el-button>
          <el-button size="large" @click="cancelEdit">取消</el-button>
        </template>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const form = ref({ club_name: '', type: '', introduction: '' })
const isEditing = ref(false)
const saveLoading = ref(false)
const clubId = ref(null)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchClubInfo = async () => {
  try {
    const res = await api.get('/clubs/my-managed/')
    const data = res.data.data
    clubId.value = data.club_id
    form.value = {
      club_name: data.club_name,
      type: data.type || '',
      introduction: data.introduction || ''
    }
  } catch (e) {
    console.error('获取社团信息失败', e)
    alert('获取社团信息失败')
  }
}

const startEdit = () => {
  isEditing.value = true
}

const cancelEdit = () => {
  isEditing.value = false
  fetchClubInfo()
}

const save = async () => {
  saveLoading.value = true
  try {
    await api.put(`/clubs/${clubId.value}/`, {
      club_name: form.value.club_name,
      type: form.value.type,
      introduction: form.value.introduction
    })
    alert('保存成功')
    isEditing.value = false
  } catch (e) {
    alert(e.response?.data?.message || '保存失败')
  } finally {
    saveLoading.value = false
  }
}

onMounted(() => {
  fetchClubInfo()
})
</script>

<style scoped>
.club-info {
  max-width: 1000px;
  margin: 0 auto;
}
.info-card {
  background: #fff;
  border-radius: 16px;
  padding: 30px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.info-form {
  max-width: 90%; 
  margin-right: auto; 
}
.info-form :deep(.el-form-item) {
  align-items: center;
}
.info-form :deep(.el-form-item__label) {
  font-size: 15px;
  line-height: 32px;
}
.info-form :deep(.el-form-item__content) {
  display: flex;
  align-items: center;
}
.large-input :deep(.el-input__wrapper) {
  padding: 4px 12px;
  font-size: 14px;
  height: 36px;
}
.large-textarea :deep(.el-textarea__inner) {
  font-size: 15px;
  padding: 8px 12px;
}
.form-actions {
  text-align: center;
  margin-top: 24px;
}
.el-button--large {
  font-size: 15px;
  padding: 8px 20px;
}
</style>