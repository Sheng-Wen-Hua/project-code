import request from './request'

export function getActivityList(params) {
  return request.get('/activities/', { params })
}

export function getActivityDetail(id) {
  return request.get(`/activities/${id}/`)
}

export function createActivity(data) {
  return request.post('/activities/', data)
}

export function updateActivity(id, data) {
  return request.put(`/activities/${id}/`, data)
}

export function deleteActivity(id) {
  return request.delete(`/activities/${id}/`)
}

export function enrollActivity(id) {
  return request.post(`/activities/${id}/enroll/`)
}

export function cancelEnroll(id) {
  return request.post(`/activities/${id}/cancel/`)
}

export function generateCheckinCode(id) {
  return request.post(`/activities/${id}/generate-code/`)
}

export function checkin(id, code) {
  return request.post(`/activities/${id}/checkin/`, { code })
}

// 成果管理
export function getActivityResults(params) {
  return request.get('/activities/results/', { params })
}

export function getActivityResultDetail(id) {
  return request.get(`/activities/results/${id}/`)
}

export function createActivityResult(data) {
  return request.post('/activities/results/', data)
}

export function updateActivityResult(id, data) {
  return request.put(`/activities/results/${id}/`, data)
}

export function deleteActivityResult(id) {
  return request.delete(`/activities/results/${id}/`)
}