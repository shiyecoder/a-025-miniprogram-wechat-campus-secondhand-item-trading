const { post } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    form: { student_id: '', nickname: '', password: '' },
    confirmPwd: '',
    loading: false,
  },

  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [`form.${field}`]: e.detail.value })
  },

  onConfirmInput(e) {
    this.setData({ confirmPwd: e.detail.value })
  },

  async doRegister() {
    const { form, confirmPwd } = this.data
    if (!form.student_id || form.student_id.length !== 13) return wx.showToast({ title: '学号需为13位', icon: 'none' })
    if (!form.nickname) return wx.showToast({ title: '请输入昵称', icon: 'none' })
    if (!form.password || form.password.length < 6) return wx.showToast({ title: '密码至少6位', icon: 'none' })
    if (form.password !== confirmPwd) return wx.showToast({ title: '两次密码不一致', icon: 'none' })

    this.setData({ loading: true })
    try {
      const res = await post('/wx/user/register', form)
      if (res.data) {
        app.setLoginInfo(res.data.token, res.data.user)
        wx.showToast({ title: '注册成功', icon: 'success' })
        setTimeout(() => wx.switchTab({ url: '/pages/mine/mine' }), 1000)
      }
    } catch (e) { console.error(e) }
    finally { this.setData({ loading: false }) }
  },

  goLogin() { wx.navigateBack() },
})
