import request from './request'

// 普通用户接口
export function getClubList(params) {
  return request.get('/clubs/', { params })
}

export function getClubDetail(id) {
  return request.get(`/clubs/${id}/`)
}

export function joinClub(clubId) {
  return request.post(`/clubs/${clubId}/join/`)
}

export function leaveClub(clubId) {
  return request.post(`/clubs/${clubId}/leave/`)
}

export function getMyClubs() {
  return request.get('/clubs/my/')
}

// 社长接口
export function getPresidentDashboard(clubId) {
  return request.get(`/clubs/president/${clubId}/dashboard/`)
}

export function reviewApplication(clubId, userId, action) {
  return request.post(`/clubs/${clubId}/review/${userId}/${action}/`)
}

export function removeMember(clubId, userId) {
  return request.post(`/clubs/${clubId}/remove/${userId}/`)
}

export function updateClub(clubId, data) {
  return request.put(`/clubs/${clubId}/`, data)
}

export function disbandClub(clubId) {
  return request.delete(`/clubs/${clubId}/`)
}

// 管理员接口
export function getAdminClubs(params) {
  return request.get('/clubs/admin/', { params })
}

export function getPendingClubs() {
  return request.get('/clubs/admin/pending/')
}

export function reviewClub(clubId, action) {
  return request.post(`/clubs/admin/review/${clubId}/`, { action })
}

export function createClubByAdmin(data) {
  return request.post('/clubs/', data)
}