<template>
  <div class="publish-result">
    <div class="back-btn-wrapper">
      <el-button type="default" @click="goBack">返回</el-button>
    </div>
    <h2>发布新成果</h2>

    <el-table :data="finishedActivities" border v-loading="loading">
      <el-table-column prop="title" label="活动名称" />
      <el-table-column prop="event_time" label="活动时间" width="180" />
      <el-table-column label="操作" width="100">
        <template #default="scope">
          <el-button type="primary" size="small" @click="openPublishDialog(scope.row)">发布</el-button>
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
        @current-change="fetchFinishedActivities"
      />
    </div>

    <el-empty v-if="!loading && finishedActivities.length === 0" description="暂无已结束的活动" />

    <!-- 发布成果对话框 -->
    <el-dialog v-model="dialogVisible" title="发布成果" width="600px">
      <el-form :model="resultForm" label-width="100px">
        <el-form-item label="成果内容" required>
          <el-input type="textarea" v-model="resultForm.content" rows="6" placeholder="请填写成果内容" />
        </el-form-item>
        <el-form-item label="成果图片">
          <el-upload
            action="#"
            :auto-upload="false"
            :on-change="handleFileChange"
            :limit="1"
            list-type="picture"
            accept="image/jpeg,image/png,image/gif"
          >
            <el-button size="small" type="primary">点击上传图片</el-button>
            <template #tip>
              <div class="el-upload__tip">支持jpg/png/gif格式，大小不超过5MB</div>
            </template>
          </el-upload>
          <div v-if="uploadedImageUrl" style="margin-top: 10px;">
            <span>已上传图片：</span>
            <a :href="uploadedImageUrl" target="_blank">查看</a>
          </div>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitResult" :loading="submitLoading">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/api/request'

const router = useRouter()
const finishedActivities = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const currentActivity = ref(null)
const resultForm = ref({
  content: '',
  image_file: null
})
const uploadedImageUrl = ref('')
const submitLoading = ref(false)

// 分页状态
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

// 获取本社团已结束的活动（支持分页）
const fetchFinishedActivities = async () => {
  loading.value = true
  try {
    const res = await request.get('/activities/my-club/finished/', {
      params: {
        page: currentPage.value,
        page_size: pageSize
      }
    })
    if (res.code === 200) {
      if (res.data && Array.isArray(res.data.results)) {
        finishedActivities.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        finishedActivities.value = res.data
        total.value = finishedActivities.value.length
      } else {
        finishedActivities.value = []
        total.value = 0
      }
      if (finishedActivities.value.length === 0 && total.value === 0) {
        ElMessage.info('暂无已结束的活动')
      }
    } else {
      ElMessage.error(res.message || '获取活动失败')
    }
  } catch (e) {
    console.error('获取活动列表失败', e)
    ElMessage.error('获取活动列表失败')
  } finally {
    loading.value = false
  }
}

// 打开发布成果对话框
const openPublishDialog = (activity) => {
  currentActivity.value = activity
  resultForm.value = { content: '', image_file: null }
  uploadedImageUrl.value = ''
  dialogVisible.value = true
}

// 处理文件选择
const handleFileChange = (file) => {
  resultForm.value.image_file = file.raw
  if (uploadedImageUrl.value) {
    URL.revokeObjectURL(uploadedImageUrl.value)
  }
  uploadedImageUrl.value = URL.createObjectURL(file.raw)
}

// 提交成果
const submitResult = async () => {
  if (!resultForm.value.content.trim()) {
    ElMessage.error('请填写成果内容')
    return
  }
  const formData = new FormData()
  formData.append('activity', currentActivity.value.activity_id)
  formData.append('content', resultForm.value.content)
  if (resultForm.value.image_file) {
    formData.append('image', resultForm.value.image_file)
  }

  submitLoading.value = true
  try {
    const res = await request.post('/activities/results/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    if (res.code === 200) {
      ElMessage.success('发布成功')
      dialogVisible.value = false
      // 刷新列表（回到第一页）
      currentPage.value = 1
      fetchFinishedActivities()
      // 释放预览 URL
      if (uploadedImageUrl.value) {
        URL.revokeObjectURL(uploadedImageUrl.value)
        uploadedImageUrl.value = ''
      }
    } else {
      ElMessage.error(res.message || '发布失败')
    }
  } catch (e) {
    console.error('发布失败', e)
    ElMessage.error(e.response?.data?.message || '发布失败')
  } finally {
    submitLoading.value = false
  }
}

// 返回上一页
const goBack = () => {
  router.back()
}

onMounted(() => {
  fetchFinishedActivities()
})
</script>

<style scoped>
.publish-result {
  padding: 20px;
}
.back-btn-wrapper {
  text-align: right;
  margin-bottom: 20px;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>