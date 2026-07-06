<template>
  <div class="signin-detail">
    <div class="back-btn-wrapper">
      <el-button type="default" size="large" @click="goBack">返回</el-button>
    </div>
    <div class="container">
      <h2>{{ activityTitle }} - 签到管理</h2>
      <div class="actions">
        <el-button type="primary" @click="generateCode" :disabled="codeGenerated" :loading="codeLoading">生成签到码</el-button>
        <span v-if="code" class="code-display">签到码：{{ code }}</span>
      </div>

      <el-table :data="students" border v-loading="loading">
        <el-table-column prop="real_name" label="姓名" />
        <el-table-column prop="student_id" label="学号" />
        <el-table-column label="签到状态">
          <template #default="scope">
            <el-tag :type="scope.row.checkin_status === 1 ? 'success' : 'danger'">
              {{ scope.row.checkin_status === 1 ? '已签到' : '未签到' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="scope">
            <el-button
              v-if="scope.row.checkin_status === 0"
              size="small"
              type="success"
              @click="manualCheckin(scope.row.user_id)"
              :loading="checkingUserId === scope.row.user_id"
            >替签</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页组件（右下角） -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="fetchStudents"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/api/request'

const route = useRoute()
const router = useRouter()
const activityId = route.params.id
const activityTitle = ref('')
const students = ref([])
const loading = ref(false)
const code = ref('')
const codeGenerated = ref(false)
const codeLoading = ref(false)
const checkingUserId = ref(null)

// 分页状态
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchActivityInfo = async () => {
  try {
    const res = await request.get(`/activities/${activityId}/`)
    if (res.code === 200) {
      activityTitle.value = res.data.title
    } else {
      activityTitle.value = '活动'
    }
  } catch (e) {
    console.error('获取活动信息失败', e)
  }
}

const fetchStudents = async () => {
  loading.value = true
  try {
    const res = await request.get(`/activities/${activityId}/enrollments/`, {
      params: {
        page: currentPage.value,
        page_size: pageSize
      }
    })
    if (res.code === 200) {
      // 兼容分页结构
      if (res.data && Array.isArray(res.data.results)) {
        students.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        students.value = res.data
        total.value = students.value.length
      } else {
        students.value = []
        total.value = 0
      }
    } else {
      alert('获取报名学生列表失败: ' + (res.message || '未知错误'))
    }
  } catch (e) {
    console.error('获取报名列表失败', e)
    alert('获取报名学生列表失败，请检查网络或权限')
  } finally {
    loading.value = false
  }
}

const generateCode = async () => {
  codeLoading.value = true
  try {
    const res = await request.post(`/activities/${activityId}/generate-code/`)
    if (res.code === 200) {
      code.value = res.data.code
      codeGenerated.value = true
      alert('签到码生成成功！')
    } else {
      alert(res.message || '生成签到码失败')
    }
  } catch (e) {
    console.error('生成签到码失败', e)
    alert(e.response?.data?.message || '生成签到码失败，请检查网络')
  } finally {
    codeLoading.value = false
  }
}

const manualCheckin = async (userId) => {
  checkingUserId.value = userId
  try {
    const res = await request.post(`/activities/${activityId}/manual-checkin/${userId}/`)
    if (res.code === 200) {
      alert('签到成功')
      await fetchStudents()
    } else {
      alert(res.message || '替签失败')
    }
  } catch (e) {
    alert(e.response?.data?.message || '替签失败')
  } finally {
    checkingUserId.value = null
  }
}

const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchActivityInfo()
  fetchStudents()
})
</script>

<style scoped>
.signin-detail {
  padding: 20px;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.container {
  max-width: 1000px;
  margin: 0 auto;
}
.actions {
  margin-bottom: 20px;
}
.code-display {
  margin-left: 15px;
  font-weight: bold;
  color: #409EFF;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>