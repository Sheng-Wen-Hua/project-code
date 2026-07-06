<template>
  <div class="profile-info">
    <div class="info-card">
      <el-form :model="form" :disabled="!isEditing" label-width="140px" label-position="right" class="info-form">
        <el-form-item label="用户名">
          <el-input v-model="form.username" :disabled="!isEditing" class="large-input" />
        </el-form-item>
        <el-form-item label="姓名">
          <el-input v-model="form.real_name" placeholder="请输入真实姓名" class="large-input" />
        </el-form-item>
        <el-form-item label="性别">
          <el-radio-group v-model="form.gender" :disabled="!isEditing" class="large-radio-group">
            <el-radio value="男">男</el-radio>
            <el-radio value="女">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="form.phone" placeholder="请输入手机号" class="large-input" />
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

const form = ref({ username: '', real_name: '', gender: '', phone: '' })
const isEditing = ref(false)
const saveLoading = ref(false)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const fetchProfile = async () => {
  try {
    const res = await api.get('/users/profile/')
    const data = res.data.data
    form.value = {
      username: data.username,
      real_name: data.real_name || '',
      gender: data.gender || '',
      phone: data.phone || ''
    }
  } catch (e) {
    console.error('获取个人信息失败', e)
  }
}

const startEdit = () => {
  isEditing.value = true
}

const cancelEdit = () => {
  isEditing.value = false
  fetchProfile()
}

const save = async () => {
  saveLoading.value = true
  try {
    await api.put('/users/profile/', {
      username: form.value.username,
      real_name: form.value.real_name,
      gender: form.value.gender,
      phone: form.value.phone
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
  fetchProfile()
})
</script>

<style scoped>
.info-form :deep(.el-form-item) {
  align-items: center;
}
.profile-info {
  max-width: 1000px;
  margin: 0 auto;
}
.info-card {
  background: #fff;
  border-radius: 16px;
  padding: 30px;
  margin-top:20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.info-form {
  max-width: 90%; 
  margin-right: auto; 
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
.large-radio-group :deep(.el-radio) {
  margin-right: 20px;
  font-size: 14px;
}
.large-radio-group :deep(.el-radio__label) {
  font-size: 14px;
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