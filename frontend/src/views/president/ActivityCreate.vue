<template>
  <div class="activity-create">
    <h2>发布新活动</h2>
    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px" style="max-width:600px">
      <el-form-item label="活动标题" prop="title">
        <el-input v-model="form.title" placeholder="请输入活动标题" />
      </el-form-item>
      <el-form-item label="活动内容" prop="content">
        <el-input type="textarea" v-model="form.content" :rows="5" placeholder="请输入活动详细内容" />
      </el-form-item>
      <el-form-item label="活动时间" prop="event_time">
        <el-date-picker 
          v-model="form.event_time" 
          type="datetime" 
          placeholder="选择活动时间" 
          value-format="YYYY-MM-DD HH:mm:ss"
          :disabled-date="disabledDate"
        />
      </el-form-item>
      <el-form-item label="活动地点" prop="location">
        <el-input v-model="form.location" placeholder="请输入活动地点" />
      </el-form-item>
      <el-form-item label="名额上限" prop="max_participants">
        <el-input-number v-model="form.max_participants" :min="1" :max="200" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="submit" :loading="submitting">发布活动</el-button>
        <el-button @click="resetForm">重置</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const formRef = ref(null)
const submitting = ref(false)
const clubId = ref(null)

const form = reactive({
  title: '',
  content: '',
  event_time: '',
  location: '',
  max_participants: 30,
  club_id: null,
  club: null   // 新增 club 字段，用于满足序列化器
})

const rules = {
  title: [{ required: true, message: '请输入活动标题', trigger: 'blur' }],
  event_time: [{ required: true, message: '请选择活动时间', trigger: 'change' }],
  location: [{ required: true, message: '请输入活动地点', trigger: 'blur' }],
  max_participants: [{ required: true, message: '请设置名额上限', trigger: 'blur' }]
}

const disabledDate = (time) => {
  return time.getTime() < Date.now() - 24 * 60 * 60 * 1000
}

const fetchManagedClub = async () => {
  try {
    const res = await request.get('/clubs/my-managed/')
    const clubData = res.data
    if (clubData && clubData.club_id) {
      clubId.value = clubData.club_id
      form.club_id = clubData.club_id
      form.club = clubData.club_id   // 同时赋值 club
    } else {
      ElMessage.error('未找到您管理的社团，请确认您是社长')
    }
  } catch (e) {
    const msg = e.response?.data?.message || '获取社团信息失败'
    ElMessage.error(msg)
  }
}

const submit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    if (!form.club_id) {
      ElMessage.error('社团信息未加载，请刷新页面重试')
      return
    }
    
    submitting.value = true
    try {
      const res = await request.post('/activities/', form)
      if (res.code === 200) {
        ElMessage.success('活动发布成功')
        resetForm()
      } else {
        ElMessage.error(res.message || '发布失败')
      }
    } catch (e) {
      const errData = e.response?.data
      if (errData && errData.message) {
        if (typeof errData.message === 'string') {
          ElMessage.error(errData.message)
        } else {
          const firstKey = Object.keys(errData.message)[0]
          const firstMsg = errData.message[firstKey]?.[0]
          ElMessage.error(firstMsg || '发布失败，请检查表单')
        }
      } else {
        ElMessage.error('发布失败，请检查网络或联系管理员')
      }
    } finally {
      submitting.value = false
    }
  })
}

const resetForm = () => {
  form.title = ''
  form.content = ''
  form.event_time = ''
  form.location = ''
  form.max_participants = 30
  form.club_id = clubId.value
  form.club = clubId.value
  formRef.value?.clearValidate()
}

onMounted(() => {
  fetchManagedClub()
})
</script>

<style scoped>
.activity-create {
  padding: 20px;
  max-width: 700px;
  margin: 0 auto;
}
.activity-create h2 {
  margin-bottom: 24px;
  font-size: 24px;
}
</style>