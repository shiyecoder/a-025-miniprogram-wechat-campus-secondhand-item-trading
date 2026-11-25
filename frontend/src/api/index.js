/**
 * API接口统一管理
 */
import request from '../utils/request'

// ===== 认证相关 =====
export const authApi = {
  login: (data) => request.post('/auth/login', data),
  getInfo: () => request.get('/auth/info'),
  changePassword: (data) => request.put('/auth/password', data),
  updateProfile: (data) => request.put('/auth/profile', data),
}

// ===== 用户管理 =====
export const userApi = {
  getList: (params) => request.get('/users', { params }),
  getDetail: (id) => request.get(`/users/${id}`),
  update: (id, data) => request.put(`/users/${id}`, data),
  updateStatus: (id, data) => request.put(`/users/${id}/status`, data),
  authenticate: (id, data) => request.put(`/users/${id}/authenticate`, data),
  delete: (id) => request.delete(`/users/${id}`),
}

// ===== 商品管理 =====
export const goodsApi = {
  getList: (params) => request.get('/goods', { params }),
  getDetail: (id) => request.get(`/goods/${id}`),
  create: (data) => request.post('/goods', data),
  update: (id, data) => request.put(`/goods/${id}`, data),
  delete: (id) => request.delete(`/goods/${id}`),
  updateStatus: (id, data) => request.put(`/goods/${id}/status`, data),
}

// ===== 分类管理 =====
export const categoryApi = {
  getList: (params) => request.get('/categories', { params }),
  getTree: () => request.get('/categories', { params: { mode: 'tree', status: 1 } }),
  getDetail: (id) => request.get(`/categories/${id}`),
  create: (data) => request.post('/categories', data),
  update: (id, data) => request.put(`/categories/${id}`, data),
  delete: (id) => request.delete(`/categories/${id}`),
}

// ===== 交易管理 =====
export const transactionApi = {
  getList: (params) => request.get('/transactions', { params }),
  getDetail: (id) => request.get(`/transactions/${id}`),
  update: (id, data) => request.put(`/transactions/${id}`, data),
  updateStatus: (id, data) => request.put(`/transactions/${id}/status`, data),
  delete: (id) => request.delete(`/transactions/${id}`),
}

// ===== 评价管理 =====
export const reviewApi = {
  getList: (params) => request.get('/reviews', { params }),
  getDetail: (id) => request.get(`/reviews/${id}`),
  update: (id, data) => request.put(`/reviews/${id}`, data),
  delete: (id) => request.delete(`/reviews/${id}`),
}

// ===== 公告管理 =====
export const announcementApi = {
  getList: (params) => request.get('/announcements', { params }),
  getDetail: (id) => request.get(`/announcements/${id}`),
  create: (data) => request.post('/announcements', data),
  update: (id, data) => request.put(`/announcements/${id}`, data),
  delete: (id) => request.delete(`/announcements/${id}`),
}

// ===== 反馈管理 =====
export const feedbackApi = {
  getList: (params) => request.get('/feedbacks', { params }),
  getDetail: (id) => request.get(`/feedbacks/${id}`),
  reply: (id, data) => request.put(`/feedbacks/${id}/reply`, data),
  delete: (id) => request.delete(`/feedbacks/${id}`),
}

// ===== 菜单管理 =====
export const menuApi = {
  getList: () => request.get('/menus'),
  getMyMenus: () => request.get('/menus/my'),
  create: (data) => request.post('/menus', data),
  update: (id, data) => request.put(`/menus/${id}`, data),
  delete: (id) => request.delete(`/menus/${id}`),
}

// ===== 角色管理 =====
export const roleApi = {
  getList: (params) => request.get('/roles', { params }),
  getDetail: (id) => request.get(`/roles/${id}`),
  create: (data) => request.post('/roles', data),
  update: (id, data) => request.put(`/roles/${id}`, data),
  delete: (id) => request.delete(`/roles/${id}`),
  assignMenus: (id, data) => request.put(`/roles/${id}/menus`, data),
  getMenus: (id) => request.get(`/roles/${id}/menus`),
}

// ===== 管理员管理 =====
export const adminApi = {
  getList: (params) => request.get('/admins', { params }),
  getDetail: (id) => request.get(`/admins/${id}`),
  create: (data) => request.post('/admins', data),
  update: (id, data) => request.put(`/admins/${id}`, data),
  delete: (id) => request.delete(`/admins/${id}`),
}

// ===== 统计数据 =====
export const statsApi = {
  getOverview: () => request.get('/stats/overview'),
  getUserTrend: () => request.get('/stats/user_trend'),
  getGoodsTrend: () => request.get('/stats/goods_trend'),
  getTransactionTrend: () => request.get('/stats/transaction_trend'),
  getCategoryStats: () => request.get('/stats/category_stats'),
  getActiveUsers: () => request.get('/stats/active_users'),
  getAmountTrend: () => request.get('/stats/amount_trend'),
  getAuthStats: () => request.get('/stats/auth_stats'),
}

// ===== 文件上传 =====
export const uploadApi = {
  upload: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}
