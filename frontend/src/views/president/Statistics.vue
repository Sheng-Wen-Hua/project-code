<template>
  <div class="statistics">

    <!-- 成员活动参与次数 -->
    <div class="section">
      <div class="section-header">
        <h3>成员活动参与次数</h3>
        <el-button type="text" @click="goToFullList">> 展开</el-button>
      </div>
      <el-table :data="topParticipation" border>
        <el-table-column prop="real_name" label="姓名" />
        <el-table-column prop="participation_count" label="参与次数" />
      </el-table>
      <el-empty v-if="topParticipation.length === 0" description="暂无数据" />
    </div>

    <!-- 活动总结报表 -->
    <div class="section">
      <h3>活动总结报表</h3>
      <div class="report-toolbar">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          @change="handleDateChange"
        />
        <el-button type="primary" @click="exportReport" :loading="exportLoading">导出Excel</el-button>
      </div>
      <el-table :data="reportData" border v-loading="reportLoading">
        <el-table-column prop="club_name" label="社团名称" />
        <el-table-column prop="activity_name" label="活动名称" />
        <el-table-column prop="event_time" label="活动时间" />
        <el-table-column prop="enroll_count" label="报名人数" />
        <el-table-column prop="checkin_count" label="签到人数" />
        <el-table-column prop="participation_rate" label="参与率" />
      </el-table>

      <!-- 分页组件（右下角） -->
      <div class="pagination" v-if="total > 0">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="fetchReport"
        />
      </div>

      <el-empty v-if="!reportLoading && reportData.length === 0" description="暂无已结束活动" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import request from '@/api/request'
import { ElMessage } from 'element-plus'

const router = useRouter()
const topParticipation = ref([])
const dateRange = ref([])
const reportData = ref([])
const reportLoading = ref(false)
const exportLoading = ref(false)

// 分页状态
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchParticipation = async () => {
  try {
    const res = await request.get('/reports/participation/')
    if (res.code === 200) {
      // 兼容分页或数组
      let all = []
      if (Array.isArray(res.data)) {
        all = res.data
      } else if (res.data && Array.isArray(res.data.results)) {
        all = res.data.results
      }
      topParticipation.value = all.slice(0, 5)
    } else {
      ElMessage.error(res.message || '获取参与统计失败')
    }
  } catch (e) {
    ElMessage.error('获取参与统计失败')
  }
}

const fetchReport = async () => {
  reportLoading.value = true
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize
    }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await request.get('/reports/summary/', { params })
    if (res.code === 200) {
      if (res.data && Array.isArray(res.data.results)) {
        reportData.value = res.data.results
        total.value = res.data.total || 0
      } else if (Array.isArray(res.data)) {
        reportData.value = res.data
        total.value = reportData.value.length
      } else {
        reportData.value = []
        total.value = 0
      }
    } else {
      ElMessage.error(res.message || '获取报表失败')
    }
  } catch (e) {
    ElMessage.error('获取报表失败')
  } finally {
    reportLoading.value = false
  }
}

const handleDateChange = () => {
  currentPage.value = 1   // 日期变化时重置页码
  fetchReport()
}

const exportReport = async () => {
  exportLoading.value = true
  try {
    const params = { export: 1 }
    if (dateRange.value && dateRange.value.length === 2) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    const res = await request.get('/reports/summary/', { params, responseType: 'blob' })
    const url = window.URL.createObjectURL(new Blob([res]))
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `activity_report_${new Date().toISOString().slice(0,10)}.xlsx`)
    document.body.appendChild(link)
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}

const goToFullList = () => {
  router.push('/president/member-participation')
}

onMounted(() => {
  fetchParticipation()
  fetchReport()
})
</script>

<style scoped>
.statistics {
  padding: 20px;
}
.section {
  margin-bottom: 40px;
}
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.report-toolbar {
  margin-bottom: 20px;
  display: flex;
  gap: 10px;
  align-items: center;
  width: 400px;
}
.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>