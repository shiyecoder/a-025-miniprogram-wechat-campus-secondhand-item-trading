/**
 * 小程序全局配置
 */
App({
  globalData: {
    // 后端接口地址
    baseUrl: 'http://localhost:8084/api',
    // 上传文件地址
    uploadUrl: 'http://localhost:8084/api/upload',
    // 文件访问地址前缀
    fileUrl: 'http://localhost:8084/uploads/',
    // 用户信息
    userInfo: null,
    // 登录token
    token: '',
  },

  onLaunch() {
    // 从本地缓存读取token和用户信息
    const token = wx.getStorageSync('token')
    const userInfo = wx.getStorageSync('userInfo')
    if (token) {
      this.globalData.token = token
    }
    if (userInfo) {
      this.globalData.userInfo = userInfo
    }
  },

  // 检查是否已登录
  checkLogin() {
    return !!this.globalData.token
  },

  // 设置登录信息
  setLoginInfo(token, userInfo) {
    this.globalData.token = token
    this.globalData.userInfo = userInfo
    wx.setStorageSync('token', token)
    wx.setStorageSync('userInfo', userInfo)
  },

  // 退出登录
  logout() {
    this.globalData.token = ''
    this.globalData.userInfo = null
    wx.removeStorageSync('token')
    wx.removeStorageSync('userInfo')
  },
})
