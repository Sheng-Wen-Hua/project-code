<template>
  <div class="admin-clubs">
    <div class="toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索社团名称"
        clearable
        style="width: 200px"
        @clear="fetchClubs"
        @keyup.enter="fetchClubs"
      />
      <el-select
        v-model="typeFilter"
        placeholder="社团类型"
        clearable
        style="width: 120px"
        @change="fetchClubs"
      >
        <el-option label="全部" value="" />
        <el-option label="学术类" value="学术类" />
        <el-option label="文艺类" value="文艺类" />
        <el-option label="体育类" value="体育类" />
        <el-option label="志愿类" value="志愿类" />
      </el-select>
      <el-button type="primary" @click="fetchClubs">搜索</el-button>
      <el-button type="success" @click="showAddDialog = true">新增社团</el-button>
      <el-button type="warning" @click="openReviewDialog">审核社团</el-button>
    </div>

    <el-table :data="clubs" border v-loading="loading" style="width: 100%">
      <el-table-column prop="club_name" label="社团名称" min-width="150" />
      <el-table-column prop="president_name" label="社长" min-width="100" />
      <el-table-column prop="type" label="社团类型" width="100" />
      <el-table-column prop="introduction" label="社团简介" show-overflow-tooltip min-width="200" />
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="editClub(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteClub(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchClubs"
      />
    </div>

    <!-- 新增社团对话框 -->
    <el-dialog v-model="showAddDialog" title="新增社团" width="500px">
      <el-form :model="addForm" :rules="addRules" ref="addFormRef" label-width="80px">
        <el-form-item label="社团名称" prop="club_name">
          <el-input v-model="addForm.club_name" />
        </el-form-item>
        <el-form-item label="社团类型" prop="type">
          <el-select v-model="addForm.type">
            <el-option label="学术类" value="学术类" />
            <el-option label="文艺类" value="文艺类" />
            <el-option label="体育类" value="体育类" />
            <el-option label="志愿类" value="志愿类" />
          </el-select>
        </el-form-item>
        <el-form-item label="社团简介" prop="introduction">
          <el-input type="textarea" v-model="addForm.introduction" rows="3" />
        </el-form-item>
        <el-form-item label="社长学号" prop="president_student_id">
          <el-input v-model="addForm.president_student_id" placeholder="请输入社长学号" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addClub">确认</el-button>
      </template>
    </el-dialog>

    <!-- 编辑社团对话框 -->
    <el-dialog v-model="editDialogVisible" title="编辑社团" width="500px">
      <el-form :model="editForm" :rules="editRules" ref="editFormRef" label-width="80px">
        <el-form-item label="社团名称" prop="club_name">
          <el-input v-model="editForm.club_name" />
        </el-form-item>
        <el-form-item label="社团类型" prop="type">
          <el-select v-model="editForm.type">
            <el-option label="学术类" value="学术类" />
            <el-option label="文艺类" value="文艺类" />
            <el-option label="体育类" value="体育类" />
            <el-option label="志愿类" value="志愿类" />
          </el-select>
        </el-form-item>
        <el-form-item label="社团简介">
          <el-input type="textarea" v-model="editForm.introduction" rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 审核社团对话框 -->
    <el-dialog v-model="showReviewDialog" title="审核社团申请" width="700px">
      <el-table :data="applications" border v-loading="appLoading">
        <el-table-column prop="applicant_name" label="申请人" width="120" />
        <el-table-column prop="club_name" label="社团名称" />
        <el-table-column prop="type" label="类型" width="100" />
        <el-table-column prop="introduction" label="简介" show-overflow-tooltip />
        <el-table-column prop="apply_time" label="申请时间" width="160" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" type="success" @click="reviewApplication(scope.row, 'approve')">通过</el-button>
            <el-button size="small" type="danger" @click="reviewApplication(scope.row, 'reject')">拒绝</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!appLoading && applications.length === 0" description="暂无待审核申请" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

const clubs = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const typeFilter = ref('')
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const openReviewDialog = () => {
  fetchApplications()
  showReviewDialog.value = true
}
// 新增社团
const showAddDialog = ref(false)
const addFormRef = ref(null)
const addForm = ref({
  club_name: '',
  type: '',
  introduction: '',
  president_student_id: ''  
})
const addRules = {
  club_name: [{ required: true, message: '请输入社团名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择社团类型', trigger: 'change' }],
  president_student_id: [{ required: true, message: '请输入社长学号', trigger: 'blur' }]
}

// 编辑社团
const editDialogVisible = ref(false)
const editFormRef = ref(null)
const editForm = ref({
  club_id: null,
  club_name: '',
  type: '',
  introduction: ''
})
const editRules = {
  club_name: [{ required: true, message: '请输入社团名称', trigger: 'blur' }],
  type: [{ required: true, message: '请选择社团类型', trigger: 'change' }]
}

// 审核社团
const showReviewDialog = ref(false)
const applications = ref([])
const appLoading = ref(false)

// 获取社团列表
const fetchClubs = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize,
      search: searchKeyword.value,
      type: typeFilter.value
    }
    const res = await request.get('/clubs/admin/manage/', { params })
    if (res.code === 200) {
      clubs.value = res.data.results || []
      total.value = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取社团列表失败')
    }
  } catch (e) {
    ElMessage.error('获取社团列表失败')
  } finally {
    loading.value = false
  }
}

// 新增社团
const addClub = async () => {
  if (!addFormRef.value) return
  await addFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await request.post('/clubs/admin/manage/', {
        club_name: addForm.value.club_name,
        type: addForm.value.type,
        introduction: addForm.value.introduction,
        president_student_id: addForm.value.president_student_id   // 发送学号
      })
      ElMessage.success('新增成功')
      showAddDialog.value = false
      addForm.value = { club_name: '', type: '', introduction: '', president_student_id: '' }
      fetchClubs()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '新增失败')
    }
  })
}

// 编辑社团
const editClub = (row) => {
  editForm.value = {
    club_id: row.club_id,
    club_name: row.club_name,
    type: row.type,
    introduction: row.introduction || ''
  }
  editDialogVisible.value = true
}

const saveEdit = async () => {
  if (!editFormRef.value) return
  await editFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await request.put(`/clubs/admin/manage/${editForm.value.club_id}/`, {
        club_name: editForm.value.club_name,
        type: editForm.value.type,
        introduction: editForm.value.introduction
      })
      ElMessage.success('修改成功')
      editDialogVisible.value = false
      fetchClubs()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '修改失败')
    }
  })
}

// 删除社团（级联删除）
const deleteClub = (row) => {
  ElMessageBox.confirm(`确定删除社团“${row.club_name}”吗？删除后该社团的所有活动、成员关系等数据将一并清除。`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/clubs/admin/manage/${row.club_id}/`)
      ElMessage.success('删除成功')
      fetchClubs()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '删除失败')
    }
  }).catch(() => {})
}

// 获取待审核申请列表
const fetchApplications = async () => {
  appLoading.value = true
  try {
    const res = await request.get('/clubs/admin/applications/')
    if (res.code === 200) {
      applications.value = Array.isArray(res.data) ? res.data : []
    } else {
      ElMessage.error(res.message || '获取申请列表失败')
    }
  } catch (e) {
    ElMessage.error('获取申请列表失败')
  } finally {
    appLoading.value = false
  }
}

// 审核申请
const reviewApplication = async (app, action) => {
  try {
    await request.post(`/clubs/admin/applications/${app.app_id}/`, { action })
    ElMessage.success(action === 'approve' ? '已通过' : '已拒绝')
    fetchApplications()
    fetchClubs()  // 若通过，刷新社团列表
  } catch (e) {
    ElMessage.error(e.response?.data?.message || '操作失败')
  }
}

// 显示审核对话框时加载申请列表
const showReviewDialogHandler = () => {
  showReviewDialog.value = true
  fetchApplications()
}

onMounted(() => {
  fetchClubs()
})
</script>

<style scoped>
.admin-clubs {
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