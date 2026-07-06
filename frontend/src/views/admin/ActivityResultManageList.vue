<template>
  <div class="result-manage">
    <div class="toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="按活动名称搜索"
        clearable
        style="width: 260px"
        @clear="fetchResults"
        @keyup.enter="fetchResults"
      />
      <el-button type="primary" @click="fetchResults">搜索</el-button>
    </div>

    <el-table :data="results" border v-loading="loading" style="width: 100%">
      <el-table-column prop="activity_title" label="活动名称" min-width="150" />
      <el-table-column prop="club_name" label="举办社团" min-width="120" />
      <el-table-column prop="content" label="成果内容" show-overflow-tooltip min-width="200" />
      <el-table-column prop="upload_time" label="上传时间" width="160" />
      <el-table-column label="操作" width="240" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="viewDetail(scope.row)">详情</el-button>
          <el-button size="small" type="primary" @click="editResult(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteResult(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchResults"
      />
    </div>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="成果详情" width="500px">
      <el-descriptions :column="1" border>
        <el-descriptions-item label="活动名称">{{ currentResult.activity_title }}</el-descriptions-item>
        <el-descriptions-item label="举办社团">{{ currentResult.club_name }}</el-descriptions-item>
        <el-descriptions-item label="成果内容">{{ currentResult.content }}</el-descriptions-item>
        <el-descriptions-item v-if="currentResult.image_url" label="图片">
          <img :src="currentResult.image_url" style="max-width: 100%; max-height: 200px;" />
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑成果" width="600px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="成果内容">
          <el-input type="textarea" v-model="editForm.content" rows="6" />
        </el-form-item>
        <el-form-item label="成果图片">
          <!-- 当前图片预览 -->
          <div v-if="editForm.image_url && !newImageFile" style="margin-bottom: 10px;">
            <img :src="editForm.image_url" style="width: 100px;" />
            <el-button type="text" @click="removeImage">删除图片</el-button>
          </div>
          <el-upload
            action="#"
            :auto-upload="false"
            :on-change="handleFileChange"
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
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

const results = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const detailVisible = ref(false)
const currentResult = ref({})

const editDialogVisible = ref(false)
const editForm = ref({ content: '', image_url: '' })
const editId = ref(null)
const editLoading = ref(false)
const newImageFile = ref(null)

// 获取成果列表
const fetchResults = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: searchKeyword.value
    }
    const res = await request.get('/activities/results/', { params })
    if (res.code === 200) {
      results.value = res.data.results || []
      total.value = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取成果列表失败')
    }
  } catch (e) {
    ElMessage.error('获取成果列表失败')
  } finally {
    loading.value = false
  }
}

// 详情
const viewDetail = (row) => {
  currentResult.value = row
  detailVisible.value = true
}

// 编辑
const editResult = (row) => {
  editId.value = row.result_id
  editForm.value = {
    content: row.content,
    image_url: row.image_url || ''
  }
  newImageFile.value = null
  editDialogVisible.value = true
}

// 图片文件选择
const handleFileChange = (file) => {
  newImageFile.value = file.raw
  // 预览（可选）
  if (editForm.value.image_url) {
    URL.revokeObjectURL(editForm.value.image_url)
  }
  editForm.value.image_url = URL.createObjectURL(file.raw)
}

// 删除图片
const removeImage = () => {
  editForm.value.image_url = ''
  newImageFile.value = null
}

// 保存编辑
const saveEdit = async () => {
  editLoading.value = true
  const formData = new FormData()
  formData.append('content', editForm.value.content)
  if (newImageFile.value) {
    formData.append('image', newImageFile.value)
  } else if (editForm.value.image_url === '' && editForm.value.image_url !== null) {
    // 明确删除图片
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
    ElMessage.error(e.response?.data?.message || '修改失败')
  } finally {
    editLoading.value = false
  }
}

// 删除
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

onMounted(() => {
  fetchResults()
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
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>