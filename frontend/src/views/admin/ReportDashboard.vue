<template>
  <div class="dashboard">
    <h2>数据统计</h2>
    <el-row :gutter="20" class="stats-cards">
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-title">用户总数</div>
            <div class="stat-number">{{ stats.user_total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-title">社团总数</div>
            <div class="stat-number">{{ stats.club_total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-title">活动总数</div>
            <div class="stat-number">{{ stats.activity_total }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card>
          <div class="stat-item">
            <div class="stat-title">成果总数</div>
            <div class="stat-number">{{ stats.result_total }}</div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <h2>活动总结报表</h2>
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
      <el-table-column prop="event_time" label="活动时间" width="180" />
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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { getDashboardStats, getReportSummary, exportReportFile } from '@/api/report'
import axios from 'axios'

const stats = ref({ user_total: 0, club_total: 0, activity_total: 0, result_total: 0 })
const reportData = ref([])
const dateRange = ref([])
const reportLoading = ref(false)
const exportLoading = ref(false)

// 分页状态
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const fetchStats = async () => {
  try {
    const res = await getDashboardStats()
    stats.value = res.data
  } catch (e) {
    ElMessage.error('获取统计数据失败')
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
    const res = await getReportSummary(params)
    if (res.code === 200) {
      // 适配分页结构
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
  currentPage.value = 1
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
    const token = sessionStorage.getItem('access_token')
    const res = await axios.get('http://127.0.0.1:8000/api/reports/summary/', {
      params,
      responseType: 'blob',
      headers: { Authorization: `Bearer ${token}` }
    })
    const url = window.URL.createObjectURL(res.data)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', `activity_report_${new Date().toISOString().slice(0,10)}.xlsx`)
    document.body.appendChild(link)
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    console.error(e)
    ElMessage.error('导出失败')
  } finally {
    exportLoading.value = false
  }
}

onMounted(() => {
  fetchStats()
  fetchReport()
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}
.stats-cards {
  margin-bottom: 30px;
}
.stat-item {
  text-align: center;
}
.stat-title {
  font-size: 14px;
  color: #666;
}
.stat-number {
  font-size: 32px;
  font-weight: bold;
  color: #409EFF;
  margin-top: 10px;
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