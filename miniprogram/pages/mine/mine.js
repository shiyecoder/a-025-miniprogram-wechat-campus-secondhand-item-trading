/**
 * 个人中心页逻辑
 */
const { get } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    userInfo: {},
    isLoggedIn: false,
    fileUrl: '',
    userBalance: '0.00',
  },

  onShow() {
    this.setData({
      fileUrl: app.globalData.fileUrl,
      isLoggedIn: app.checkLogin(),
      userInfo: app.globalData.userInfo || {},
    })
    // 刷新用户数据
    if (app.checkLogin()) {
      this.refreshUserInfo()
      this.loadBalance()
    }
  },

  async refreshUserInfo() {
    try {
      const res = await get('/wx/user/info')
      if (res.data) {
        this.setData({ userInfo: res.data })
        app.globalData.userInfo = res.data
        wx.setStorageSync('userInfo', res.data)
      }
    } catch (e) { /* 忽略 */ }
  },

  async loadBalance() {
    try {
      const res = await get('/wx/wallet/balance')
      this.setData({ userBalance: (res.data.balance || 0).toFixed(2) })
    } catch (e) { /* 忽略 */ }
  },

  goLogin() {
    wx.navigateTo({ url: '/pages/login/login' })
  },

  goProfile() {
    if (!app.checkLogin()) {
      this.goLogin()
      return
    }
    wx.navigateTo({ url: '/pages/mine/profile' })
  },

  goMyGoods() {
    if (!app.checkLogin()) { this.goLogin(); return }
    wx.navigateTo({ url: '/pages/goods/list?my=1' })
  },

  goPage(e) {
    if (!app.checkLogin()) {
      this.goLogin()
      return
    }
    wx.navigateTo({ url: e.currentTarget.dataset.url })
  },

  doLogout() {
    wx.showModal({
      title: '提示',
      content: '确定退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          app.logout()
          this.setData({ isLoggedIn: false, userInfo: {} })
          wx.showToast({ title: '已退出', icon: 'success' })
        }
      },
    })
  },
})
