<template>
  <div class="register-page">
    <div class="register-card">
      <h1 class="system-title">社团活动管理系统</h1>
      <h2 class="register-title">新用户注册</h2>
      <el-form :model="form" label-width="0" @keyup.enter="register">
        <el-form-item>
          <el-input v-model="form.student_id" placeholder="学号" prefix-icon="School" size="large" class="large-input"></el-input>
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" prefix-icon="User" size="large" class="large-input"></el-input>
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" prefix-icon="Lock" size="large" show-password class="large-input"></el-input>
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.real_name" placeholder="真实姓名" prefix-icon="EditPen" size="large" class="large-input"></el-input>
        </el-form-item>

        <el-form-item>
          <el-input v-model="form.phone" placeholder="手机号" prefix-icon="Phone" size="large" class="large-input"></el-input>
        </el-form-item>

        <el-form-item class="gender-item">
          <el-radio-group v-model="form.gender" size="large" class="large-radio-group">
            <el-radio value="男">男</el-radio>
            <el-radio value="女">女</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" size="large" @click="register" :loading="loading" class="register-btn">
            {{ loading ? '注册中...' : '注 册' }}
          </el-button>
        </el-form-item>
      </el-form>
      <div class="extra-links">
        <router-link to="/login">已有账号？去登录</router-link>
      </div>
      <p v-if="msg" :class="msgType === 'error' ? 'error-msg' : 'success-msg'">{{ msg }}</p>
    </div>
  </div>
</template>

<script>
import axios from 'axios'

export default {
  name: 'RegisterView',
  data() {
    return {
      form: {
        student_id: '',
        username: '',
        password: '',
        real_name: '',
        phone: '',
        gender: ''
      },
      msg: '',
      msgType: 'success',
      loading: false
    }
  },
  methods: {
    async register() {
      if (!this.form.student_id || !this.form.username || !this.form.password) {
        this.msg = '请填写完整信息'
        this.msgType = 'error'
        return
      }
      this.loading = true
      this.msg = ''
      try {
        await axios.post('http://127.0.0.1:8000/api/users/register/', this.form)
        this.msg = '注册成功！即将跳转登录页...'
        this.msgType = 'success'
        setTimeout(() => {
          this.$router.push('/login')
        }, 1500)
      } catch (err) {
        const data = err.response?.data
        const message = data?.message || data?.detail || '注册失败，请重试'
        this.msg = typeof message === 'string' ? message : JSON.stringify(message)
        this.msgType = 'error'
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.register-page {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 100vh;
  background: url('@/assets/bg.jpg') no-repeat center center fixed;
  background-size: cover;
  margin: 0;
}

.register-card {
  width: 450px;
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

.register-title {
  font-size: 18px;
  color: #666;
  margin-bottom: 25px;
  font-weight: normal;
}

.large-input :deep(.el-input__wrapper) {
  padding: 8px 15px;
  font-size: 15px;
}

/* 性别选项居中 */
.register-card .gender-item {
  text-align: center;
}

.register-card :deep(.el-radio) {
  margin-right: 20px;
  font-size: 15px;
}

.register-btn {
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

.success-msg {
  color: #67c23a;
  margin-top: 15px;
  font-size: 14px;
}

.error-msg {
  color: #f56c6c;
  margin-top: 15px;
  font-size: 14px;
}
</style>