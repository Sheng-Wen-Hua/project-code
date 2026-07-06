<template>
  <div class="change-password">
    <div class="pwd-card">
      <el-form :model="form" label-width="140px" label-position="right" class="info-form">
        <el-form-item label="原密码">
          <el-input v-model="form.old_password" type="password" show-password class="large-input" />
        </el-form-item>
        <el-form-item label="新密码">
          <el-input v-model="form.new_password" type="password" show-password class="large-input" />
        </el-form-item>
        <el-form-item label="确认新密码">
          <el-input v-model="form.confirm_password" type="password" show-password class="large-input" />
        </el-form-item>
      </el-form>
      <div class="form-actions">
        <el-button type="primary" size="large" @click="changePassword" :loading="loading" class="action-btn">确认修改</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const router = useRouter()
const form = ref({ old_password: '', new_password: '', confirm_password: '' })
const loading = ref(false)

const api = axios.create({ baseURL: 'http://127.0.0.1:8000/api' })
api.interceptors.request.use(config => {
  const token = sessionStorage.getItem('access_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

const changePassword = async () => {
  if (form.value.new_password !== form.value.confirm_password) {
    alert('新密码与确认密码不一致')
    return
  }
  loading.value = true
  try {
    await api.post('/users/change-password/', {
      old_password: form.value.old_password,
      new_password: form.value.new_password
    })
    alert('修改成功，请重新登录')
    sessionStorage.removeItem('access_token')
    router.push('/login')
  } catch (e) {
    alert(e.response?.data?.message || '修改失败')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.change-password {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}
.pwd-card {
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
.form-actions {
  text-align: center;
  margin-top: 30px;
}
.action-btn {
  font-size: 15px;
  padding: 8px 20px;
}
</style>