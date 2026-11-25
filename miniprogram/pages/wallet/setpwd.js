/**
 * 设置/修改支付密码
 */
const { get, post } = require('../../utils/request')

Page({
  data: {
    hasOldPwd: false,
    oldPwd: '',
    newPwd: '',
    confirmPwd: '',
    submitting: false,
  },

  onLoad() {
    this.checkHasPwd()
  },

  async checkHasPwd() {
    try {
      const res = await get('/wx/wallet/balance')
      this.setData({ hasOldPwd: res.data.has_pay_password })
      wx.setNavigationBarTitle({
        title: res.data.has_pay_password ? '修改支付密码' : '设置支付密码'
      })
    } catch (e) {}
  },

  onOldPwd(e) { this.setData({ oldPwd: e.detail.value }) },
  onNewPwd(e) { this.setData({ newPwd: e.detail.value }) },
  onConfirmPwd(e) { this.setData({ confirmPwd: e.detail.value }) },

  async doSubmit() {
    const { hasOldPwd, oldPwd, newPwd, confirmPwd } = this.data

    if (hasOldPwd && (!oldPwd || oldPwd.length !== 6)) {
      wx.showToast({ title: '请输入6位原密码', icon: 'none' })
      return
    }
    if (!newPwd || newPwd.length !== 6) {
      wx.showToast({ title: '请输入6位新密码', icon: 'none' })
      return
    }
    if (newPwd !== confirmPwd) {
      wx.showToast({ title: '两次密码不一致', icon: 'none' })
      return
    }

    this.setData({ submitting: true })
    try {
      const params = { pay_password: newPwd }
      if (hasOldPwd) params.old_pay_password = oldPwd

      await post('/wx/wallet/pay_password', params)
      wx.showToast({ title: '设置成功', icon: 'success' })
      setTimeout(() => wx.navigateBack(), 1500)
    } catch (e) { console.error(e) }
    this.setData({ submitting: false })
  },
})
