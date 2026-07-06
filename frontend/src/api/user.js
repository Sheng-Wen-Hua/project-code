import request from './request'

export function login(username, password) {
  return request.post('/token/', { username, password })
}

export function register(data) {
  return request.post('/users/register/', data)
}

export function getUserProfile() {
  return request.get('/users/profile/')
}

export function changePassword(data) {
  return request.post('/users/change-password/', data)
}

// 管理员接口
export function getAdminUsers(params) {
  return request.get('/users/admin/users/', { params })
}

export function createUser(data) {
  return request.post('/users/admin/users/', data)
}

export function resetUserPassword(userId) {
  return request.post(`/users/admin/reset-password/${userId}/`)
}

export function toggleUserStatus(userId) {
  return request.post(`/users/admin/users/${userId}/status/`)
}

export function deleteUser(userId) {
  return request.delete(`/users/admin/users/${userId}/`)
}