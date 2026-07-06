import request from './request'

export function getDashboardStats() {
  return request.get('/reports/dashboard/')
}

export function getReportSummary(params) {
  return request.get('/reports/summary/', { params })
}

export function exportReportFile(params) {
  // 导出 Excel，需要返回 blob
  return request.get('/reports/summary/', { params, responseType: 'blob' })
}

export function getMemberParticipation() {
  return request.get('/reports/member-participation/')
}