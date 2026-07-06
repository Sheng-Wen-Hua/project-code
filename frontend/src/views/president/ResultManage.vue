<template>
  <div class="result-manage">
    <div class="toolbar">
      <el-input
        v-model="search"
        placeholder="按活动名称搜索"
        clearable
        style="width: 250px"
        @clear="handleSearch"
        @keyup.enter="handleSearch"
      />
      <el-button type="primary" @click="handleSearch">搜索</el-button>
      <el-button type="primary" class="publish-btn" @click="goToPublish">发布新成果</el-button>
    </div>

    <el-table :data="results" border v-loading="loading">
      <el-table-column prop="activity_title" label="活动名称" min-width="200" />
      <el-table-column prop="content" label="成果内容" show-overflow-tooltip min-width="300" />
      <el-table-column prop="upload_time" label="发布时间" width="180" />
      <el-table-column label="操作" width="150" align="center">
        <template #default="scope">
          <el-button size="small" @click="editResult(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteResult(scope.row)">删除</el-button>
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
        @current-change="fetchResults"
      />
    </div>

    <!-- 编辑框 -->
    <el-dialog v-model="editDialogVisible" title="编辑成果" width="600px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="成果内容">
          <el-input type="textarea" v-model="editForm.content" rows="6" />
        </el-form-item>
        <el-form-item label="成果图片">
          <!-- 显示当前图片（如果有） -->
          <div v-if="editForm.image_url && !newImageFile">
            <img :src="editForm.image_url" style="width: 100px; margin-bottom: 10px;" />
            <el-button type="text" @click="removeImage">删除图片</el-button>
          </div>
          <el-upload
            action="#"
            :auto-upload="false"
            :on-change="handleEditFileChange"
            :limit="1"
            list-type="picture"
            accept="image/jpeg,image/png,image/gif"
          >
            <el-button size="small" type="primary">重新上传图片</el-button>
            <template #tip>
              <div class="el-upload__tip">支持jpg/png/gif格式，大小不超过5MB</div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit" :loading="editLoading">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const router = useRouter()
const results = ref([])
const search = ref('')
const loading = ref(false)
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const editDialogVisible = ref(false)
const editLoading = ref(false)
const newImageFile = ref(null)
const editForm = ref({ content: '', image_url: '', image_file: null })
const editId = ref(null)

let abortController = null

// 搜索处理（重置页码）
const handleSearch = () => {
  currentPage.value = 1
  fetchResults()
}

// 获取成果列表（支持分页和搜索）
const fetchResults = async () => {
  if (abortController) {
    abortController.abort()
  }
  abortController = new AbortController()

  loading.value = true
  try {
    const res = await request.get('/activities/my-club/results/', {
      params: {
        search: search.value,
        page: currentPage.value,
        page_size: pageSize
      },
      signal: abortController.signal
    })
    if (res.code === 200) {
      // 分页结构
      if (res.data && Array.isArray(res.data.results)) {
        results.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        results.value = res.data
        total.value = results.value.length
      } else {
        results.value = []
        total.value = 0
      }
    } else {
      ElMessage.error(res.message || '获取成果列表失败')
    }
  } catch (e) {
    if (e.name !== 'AbortError') {
      ElMessage.error('获取成果列表失败')
    }
  } finally {
    loading.value = false
    abortController = null
  }
}

// 编辑成果
const editResult = (row) => {
  editId.value = row.result_id
  editForm.value = {
    content: row.content,
    image_url: row.image_url || '',
    image_file: null
  }
  newImageFile.value = null
  editDialogVisible.value = true
}

const handleEditFileChange = (file) => {
  newImageFile.value = file.raw
  if (editForm.value.image_url) {
    URL.revokeObjectURL(editForm.value.image_url)
  }
  editForm.value.image_url = URL.createObjectURL(file.raw)
}

const removeImage = () => {
  editForm.value.image_url = ''
  newImageFile.value = null
}

const saveEdit = async () => {
  editLoading.value = true
  const formData = new FormData()
  formData.append('content', editForm.value.content)
  if (newImageFile.value) {
    formData.append('image', newImageFile.value)
  } else if (editForm.value.image_url === '' && editForm.value.image_url !== null) {
    formData.append('clear_image', 'true')
  }
  try {
    const res = await request.put(`/activities/results/${editId.value}/`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    if (res.code === 200) {
      ElMessage.success('修改成功')
      editDialogVisible.value = false
      fetchResults()
    } else {
      ElMessage.error(res.message || '修改失败')
    }
  } catch (e) {
    console.error(e)
    ElMessage.error(e.response?.data?.message || '修改失败')
  } finally {
    editLoading.value = false
  }
}

const deleteResult = (row) => {
  ElMessageBox.confirm(`确定删除该成果吗？`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/activities/results/${row.result_id}/`)
      ElMessage.success('删除成功')
      fetchResults()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

const goToPublish = () => {
  router.push('/president/publish-result')
}

onMounted(() => {
  fetchResults()
})

onUnmounted(() => {
  if (abortController) {
    abortController.abort()
  }
})
</script>

<style scoped>
.result-manage {
  padding: 20px;
}
.toolbar {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>