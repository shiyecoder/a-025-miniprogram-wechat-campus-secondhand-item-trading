const { put } = require('../../utils/request')
Page({
  data: { old_password: '', new_password: '', confirm_password: '', saving: false },
  onInput(e) { this.setData({ [e.currentTarget.dataset.field]: e.detail.value }) },
  async changePassword() {
    const { old_password, new_password, confirm_password } = this.data
    if (!old_password) return wx.showToast({ title: '请输入旧密码', icon: 'none' })
    if (!new_password || new_password.length < 6) return wx.showToast({ title: '新密码至少6位', icon: 'none' })
    if (new_password !== confirm_password) return wx.showToast({ title: '两次密码不一致', icon: 'none' })
    this.setData({ saving: true })
    try {
      await put('/wx/user/password', { old_password, new_password })
      wx.showToast({ title: '修改成功', icon: 'success' })
      setTimeout(() => wx.navigateBack(), 1500)
    } catch (e) {}
    finally { this.setData({ saving: false }) }
  },
})
