/**
 * 登录页逻辑
 */
const { post } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    student_id: '',
    password: '',
    loading: false,
    logoError: false,
  },

  onLogoError() {
    this.setData({ logoError: true })
  },

  onStudentIdInput(e) {
    this.setData({ student_id: e.detail.value })
  },

  onPasswordInput(e) {
    this.setData({ password: e.detail.value })
  },

  // 登录
  async doLogin() {
    const { student_id, password } = this.data
    if (!student_id) return wx.showToast({ title: '请输入学号', icon: 'none' })
    if (!password) return wx.showToast({ title: '请输入密码', icon: 'none' })

    this.setData({ loading: true })
    try {
      const res = await post('/wx/user/login', { student_id, password })
      if (res.data) {
        app.setLoginInfo(res.data.token, res.data.user)
        wx.showToast({ title: '登录成功', icon: 'success' })
        setTimeout(() => {
          wx.switchTab({ url: '/pages/mine/mine' })
        }, 1000)
      }
    } catch (e) { console.error(e) }
    finally { this.setData({ loading: false }) }
  },

  goRegister() {
    wx.navigateTo({ url: '/pages/register/register' })
  },
})
