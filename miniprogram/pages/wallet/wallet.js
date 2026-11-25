/**
 * 钱包页面逻辑
 */
const { get, post } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    balance: '0.00',
    hasPayPassword: false,
    logs: [],
    showRecharge: false,
    amountOptions: [10, 20, 50, 100, 200, 500],
    rechargeAmount: '',
    customAmount: '',
    rechargePwd: '',
    recharging: false,
    page: 1,
    noMore: false,
    loading: false,
  },

  onShow() {
    this.loadBalance()
    this.setData({ page: 1, logs: [], noMore: false })
    this.loadLogs()
  },

  // 获取余额
  async loadBalance() {
    try {
      const res = await get('/wx/wallet/balance')
      this.setData({
        balance: (res.data.balance || 0).toFixed(2),
        hasPayPassword: res.data.has_pay_password,
      })
    } catch (e) { console.error(e) }
  },

  // 获取流水
  async loadLogs() {
    if (this.data.loading || this.data.noMore) return
    this.setData({ loading: true })
    try {
      const res = await get('/wx/wallet/logs', { page: this.data.page, page_size: 20 })
      const list = (res.data && res.data.list) || []
      const total = (res.data && res.data.total) || 0
      const allLogs = this.data.page === 1 ? list : this.data.logs.concat(list)
      this.setData({
        logs: allLogs,
        noMore: allLogs.length >= total,
      })
    } catch (e) { console.error(e) }
    this.setData({ loading: false })
  },

  onReachBottom() {
    if (!this.data.noMore && !this.data.loading) {
      this.setData({ page: this.data.page + 1 })
      this.loadLogs()
    }
  },

  // 打开充值弹窗
  goRecharge() {
    if (!this.data.hasPayPassword) {
      wx.showModal({
        title: '提示',
        content: '请先设置支付密码',
        confirmText: '去设置',
        success: (res) => {
          if (res.confirm) {
            wx.navigateTo({ url: '/pages/wallet/setpwd' })
          }
        }
      })
      return
    }
    this.setData({ showRecharge: true, rechargeAmount: '', customAmount: '', rechargePwd: '' })
  },

  closeRecharge() {
    this.setData({ showRecharge: false })
  },

  noop() {},

  selectAmount(e) {
    const amount = e.currentTarget.dataset.amount
    this.setData({ rechargeAmount: amount, customAmount: '' })
  },

  onCustomAmount(e) {
    const val = e.detail.value
    this.setData({ customAmount: val, rechargeAmount: val })
  },

  onRechargePwd(e) {
    this.setData({ rechargePwd: e.detail.value })
  },

  // 确认充值
  async doRecharge() {
    const { rechargeAmount, rechargePwd } = this.data
    if (!rechargeAmount || Number(rechargeAmount) <= 0) {
      wx.showToast({ title: '请选择充值金额', icon: 'none' })
      return
    }
    if (!rechargePwd || rechargePwd.length !== 6) {
      wx.showToast({ title: '请输入6位支付密码', icon: 'none' })
      return
    }
    this.setData({ recharging: true })
    try {
      const res = await post('/wx/wallet/recharge', {
        amount: Number(rechargeAmount),
        pay_password: rechargePwd,
      })
      wx.showToast({ title: '充值成功', icon: 'success' })
      this.setData({ showRecharge: false, balance: (res.data.balance || 0).toFixed(2) })
      // 刷新流水
      this.setData({ page: 1, logs: [], noMore: false })
      this.loadLogs()
    } catch (e) { console.error(e) }
    this.setData({ recharging: false })
  },

  // 设置/修改支付密码
  goSetPayPwd() {
    wx.navigateTo({ url: '/pages/wallet/setpwd' })
  },
})
