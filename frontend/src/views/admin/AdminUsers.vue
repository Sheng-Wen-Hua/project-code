<template>
  <div class="admin-users">
    <div class="toolbar">
      <el-input
        v-model="searchKeyword"
        placeholder="搜索用户名/学号"
        clearable style="width: 200px"
        @clear="fetchUsers"
        @keyup.enter="fetchUsers"
      />
      <el-select
        v-model="roleFilter"
        placeholder="角色筛选"
        clearable
        style="width: 120px"
        @change="fetchUsers"
      >
        <el-option label="全部" value="" />
        <el-option label="学生" :value="0" />
        <el-option label="社长" :value="1" />
        <el-option label="管理员" :value="2" />
      </el-select>
      <el-button type="primary" @click="fetchUsers">搜索</el-button>
      <el-button type="success" @click="showAddDialog = true">新增用户</el-button>
    </div>

    <el-table
      :data="users"
      border
      v-loading="loading"
      style="width: 100%"
    >
      <el-table-column prop="user_id" label="ID" width="60" />
      <el-table-column prop="student_id" label="学号" min-width="120" />
      <el-table-column prop="username" label="用户名" min-width="120" />
      <el-table-column prop="real_name" label="真实姓名" min-width="120" />
      <el-table-column prop="role" label="角色" width="100">
        <template #default="scope">
          {{ scope.row.role === 2 ? '管理员' : scope.row.role === 1 ? '社长' : '学生' }}
        </template>
      </el-table-column>
      <el-table-column prop="status" label="状态" width="80">
        <template #default="scope">
          <el-tag :type="scope.row.status === 1 ? 'success' : 'danger'">
            {{ scope.row.status === 1 ? '正常' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="注册时间" min-width="160" />
      <el-table-column label="操作" width="280" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="resetPassword(scope.row)">重置密码</el-button>
          <el-button
            :type="scope.row.status === 1 ? 'danger' : 'success'"
            size="small"
            @click="toggleStatus(scope.row)"
            :loading="scope.row._loading"
          >
            {{ scope.row.status === 1 ? '禁用' : '启用' }}
          </el-button>
          <el-button size="small" type="danger" @click="deleteUser(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="10"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="handleCurrentChange"
      />
    </div>

    <!-- 新增用户对话框 -->
    <el-dialog v-model="showAddDialog" title="新增用户" width="500px">
      <el-form :model="addForm" :rules="addRules" ref="addFormRef" label-width="80px">
        <el-form-item label="学号" prop="student_id">
          <el-input v-model="addForm.student_id" />
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="addForm.username" />
        </el-form-item>
        <el-form-item label="真实姓名" prop="real_name">
          <el-input v-model="addForm.real_name" />
        </el-form-item>
        <el-form-item label="角色" prop="role">
          <el-select v-model="addForm.role">
            <el-option label="学生" :value="0" />
            <el-option label="管理员" :value="2" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="addUser">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import request from '@/api/request'

const users = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const roleFilter = ref('')
const currentPage = ref(1)
const total = ref(0)

const showAddDialog = ref(false)
const addFormRef = ref(null)
const addForm = ref({
  student_id: '',
  username: '',
  real_name: '',
  role: 0
})
const addRules = {
  student_id: [{ required: true, message: '请输入学号', trigger: 'blur' }],
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }]
}

const fetchUsers = async () => {
  loading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: 10,
      search: searchKeyword.value
    }
    if (roleFilter.value !== '') {
      params.role = roleFilter.value
    }
    const res = await request.get('/users/admin/users/', { params })
    if (res.code === 200) {
      users.value = (res.data.results || []).map(u => ({ ...u, _loading: false }))
      total.value = res.data.total || 0
    } else {
      ElMessage.error(res.message || '获取用户列表失败')
    }
  } catch (e) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  fetchUsers()
}

const resetPassword = (user) => {
  ElMessageBox.confirm(`确定将用户 ${user.username} 的密码重置为 123456 吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.post(`/users/admin/users/${user.user_id}/reset-password/`)
      ElMessage.success('密码已重置为 123456')
    } catch (e) {
      ElMessage.error('重置失败')
    }
  }).catch(() => {})
}

const toggleStatus = async (user) => {
  user._loading = true
  try {
    await request.post(`/users/admin/users/${user.user_id}/status/`)
    user.status = user.status === 1 ? 0 : 1
    ElMessage.success(`用户已${user.status === 1 ? '启用' : '禁用'}`)
  } catch (e) {
    ElMessage.error('操作失败')
  } finally {
    user._loading = false
  }
}

const deleteUser = (user) => {
  ElMessageBox.confirm(`确定删除用户 ${user.username} 吗？`, '警告', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await request.delete(`/users/admin/users/${user.user_id}/`)
      ElMessage.success('删除成功')
      fetchUsers()
    } catch (e) {
      ElMessage.error('删除失败')
    }
  }).catch(() => {})
}

const addUser = async () => {
  if (!addFormRef.value) return
  await addFormRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      await request.post('/users/admin/users/', addForm.value)
      ElMessage.success('新增成功')
      showAddDialog.value = false
      addForm.value = { student_id: '', username: '', real_name: '', role: 0 }
      fetchUsers()
    } catch (e) {
      ElMessage.error(e.response?.data?.message || '新增失败')
    }
  })
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.admin-users {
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