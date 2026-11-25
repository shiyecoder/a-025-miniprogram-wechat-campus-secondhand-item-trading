/**
 * Pinia状态管理
 */
import { defineStore } from 'pinia'
import { authApi, menuApi } from '../api'

// 管理员状态
export const useAdminStore = defineStore('admin', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    adminInfo: JSON.parse(localStorage.getItem('adminInfo') || '{}'),
    menus: [],
    menuLoaded: false,
  }),
  getters: {
    isLoggedIn: (state) => !!state.token,
    avatar: (state) => state.adminInfo.avatar || '',
    name: (state) => state.adminInfo.name || state.adminInfo.username || '管理员',
  },
  actions: {
    // 设置token
    setToken(token) {
      this.token = token
      localStorage.setItem('token', token)
    },
    // 设置管理员信息
    setAdminInfo(info) {
      this.adminInfo = info
      localStorage.setItem('adminInfo', JSON.stringify(info))
    },
    // 获取管理员信息
    async fetchAdminInfo() {
      try {
        const res = await authApi.getInfo()
        if (res.data.code === 200) {
          this.setAdminInfo(res.data.data)
        }
      } catch (e) {
        console.error('获取管理员信息失败', e)
      }
    },
    // 获取动态菜单
    async fetchMenus() {
      try {
        const res = await menuApi.getMyMenus()
        if (res.data.code === 200) {
          this.menus = res.data.data || []
          this.menuLoaded = true
        }
      } catch (e) {
        console.error('获取菜单失败', e)
      }
    },
    // 登出
    logout() {
      this.token = ''
      this.adminInfo = {}
      this.menus = []
      this.menuLoaded = false
      localStorage.removeItem('token')
      localStorage.removeItem('adminInfo')
    },
  },
})
