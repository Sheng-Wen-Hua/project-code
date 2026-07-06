<template>
  <div class="login-page">
    <div class="login-card">
      <h1 class="system-title">社团活动管理系统</h1>
      <h2 class="login-title">用户登录</h2>
      <el-form :model="form" label-width="0" @keyup.enter="login">
        <el-form-item>
          <el-input
            v-model="form.username"
            placeholder="请输入用户名"
            prefix-icon="User"
            size="large"
            class="large-input"
          ></el-input>
        </el-form-item>
        <el-form-item>
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            prefix-icon="Lock"
            size="large"
            show-password
            class="large-input"
          ></el-input>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" @click="login" :loading="loading" class="login-btn">
            {{ loading ? '登录中...' : '登 录' }}
          </el-button>
        </el-form-item>
      </el-form>
      <div class="extra-links">
        <router-link to="/register">没有账号？立即注册</router-link>
      </div>
      <p v-if="errorMsg" class="error-msg">{{ errorMsg }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'LoginView',
  data() {
    return {
      form: { username: '', password: '' },
      errorMsg: '',
      loading: false
    }
  },
  methods: {
    async login() {
      if (!this.form.username || !this.form.password) {
        this.errorMsg = '请输入用户名和密码'
        return
      }
      this.loading = true
      this.errorMsg = ''
      try {
        const res = await axios.post('http://127.0.0.1:8000/api/token/', this.form)
        sessionStorage.setItem('access_token', res.data.access)
        sessionStorage.setItem('refresh_token', res.data.refresh)

        const profileRes = await axios.get('http://127.0.0.1:8000/api/users/profile/', {
          headers: { Authorization: `Bearer ${res.data.access}` }
        })
        const role = profileRes.data.data.role

        if (role === 2) {
          this.$router.push('/admin/dashboard')
        } else {
          this.$router.push('/student')
        }
      } catch (err) {
        this.errorMsg = '登录失败，请检查用户名和密码'
        sessionStorage.removeItem('access_token')
        sessionStorage.removeItem('refresh_token')
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: url('@/assets/bg.jpg') no-repeat center center fixed;
  background-size: cover;
  margin: 0;
}

.login-card {
  width: 420px;
  padding: 40px 30px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 16px;
  box-shadow: 0 16px 30px rgba(0, 0, 0, 0.3);
  text-align: center;
}

.system-title {
  font-size: 26px;
  color: #409EFF;
  margin-bottom: 8px;
  font-weight: bold;
}

.login-title {
  font-size: 18px;
  color: #666;
  margin-bottom: 25px;
  font-weight: normal;
}

.large-input :deep(.el-input__wrapper) {
  padding: 8px 15px;
  font-size: 15px;
}

.login-btn {
  width: 100%;
  font-size: 16px;
  height: 44px;  
  padding: 0;  
}

.extra-links {
  margin-top: 15px;
  text-align: right;
}

.extra-links a {
  color: #409EFF;
  text-decoration: none;
  font-size: 14px;
}

.error-msg {
  color: #f56c6c;
  margin-top: 15px;
  font-size: 14px;
}
</style>