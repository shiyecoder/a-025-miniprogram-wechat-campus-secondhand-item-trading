const { get, post, put } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    orders: [], loading: false, page: 1, noMore: false,
    statusMap: { 0: '待付款', 1: '已付款', 2: '已完成', 3: '已取消', 4: '已拒绝' },
    currentUserId: null,
    fileUrl: '',
    // 角色切换: all=全部, buyer=我买的, seller=我卖的
    roleTab: 'all',
    roleTabs: [
      { key: 'all', label: '全部' },
      { key: 'buyer', label: '我买的' },
      { key: 'seller', label: '我卖的' },
    ],
    // 支付弹窗
    showPayModal: false,
    payPassword: '',
    paying: false,
    payingOrderId: null,
    payingPrice: '',
    userBalance: '0.00',
  },
  onLoad() {
    const userInfo = app.globalData.userInfo || {}
    this.setData({ currentUserId: userInfo.id, fileUrl: app.globalData.fileUrl })
  },
  onShow() {
    this.refresh()
  },
  onReachBottom() {
    if (!this.data.noMore && !this.data.loading) {
      this.setData({ page: this.data.page + 1 })
      this.loadOrders()
    }
  },

  // 切换角色tab
  switchRoleTab(e) {
    const key = e.currentTarget.dataset.key
    if (key === this.data.roleTab) return
    this.setData({ roleTab: key })
    this.refresh()
  },

  refresh() {
    this.setData({ page: 1, orders: [], noMore: false })
    this.loadOrders()
  },

  async loadOrders() {
    this.setData({ loading: true })
    try {
      const params = { page: this.data.page, page_size: 10, mine: 1 }
      if (this.data.roleTab !== 'all') {
        params.role = this.data.roleTab
      }
      const res = await get('/transactions', params)
      const list = (res.data && res.data.list) || []
      const total = (res.data && res.data.total) || 0
      // 提取商品封面 + 查询已完成订单的评价情况
      const uid = this.data.currentUserId
      await Promise.all(list.map(async (item) => {
        item.cover = item.goods_images ? item.goods_images.split(',')[0] : ''
        item.hasReviewed = false
        if (item.status === 2) {
          try {
            const r = await get(`/reviews/transaction/${item.id}`)
            item.hasReviewed = !!(r.data && r.data.my_review)
          } catch (e) {}
        }
      }))
      this.setData({
        orders: this.data.page === 1 ? list : this.data.orders.concat(list),
        noMore: this.data.orders.length + list.length >= total,
      })
    } catch (e) {}
    finally { this.setData({ loading: false }) }
  },

  // 跳转到评价页面
  goReview(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/review/review?transactionId=${id}` })
  },

  // 查看评价详情
  viewReview(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/review/review?transactionId=${id}&view=1` })
  },

  // 去支付（待付款订单）
  async goPayOrder(e) {
    const id = e.currentTarget.dataset.id
    const price = e.currentTarget.dataset.price
    try {
      const walletRes = await get('/wx/wallet/balance')
      this.setData({
        userBalance: (walletRes.data.balance || 0).toFixed(2),
        payingOrderId: id,
        payingPrice: price,
        showPayModal: true,
        payPassword: '',
      })
    } catch (e) { console.error(e) }
  },

  closePayModal() {
    this.setData({ showPayModal: false, payPassword: '' })
  },

  noop() {},

  onPayPwd(e) {
    this.setData({ payPassword: e.detail.value })
  },

  async confirmPay() {
    const { payPassword, payingOrderId, userBalance, payingPrice } = this.data
    if (!payPassword || payPassword.length !== 6) {
      wx.showToast({ title: '请输入6位支付密码', icon: 'none' })
      return
    }
    if (parseFloat(userBalance) < parseFloat(payingPrice)) {
      wx.showModal({
        title: '余额不足',
        content: `当前余额¥${userBalance}，需支付¥${payingPrice}，请先充值`,
        confirmText: '去充值',
        success: (r) => {
          if (r.confirm) wx.navigateTo({ url: '/pages/wallet/wallet' })
        }
      })
      return
    }
    this.setData({ paying: true })
    try {
      await post('/wx/wallet/pay', {
        transaction_id: payingOrderId,
        pay_password: payPassword,
      })
      this.setData({ showPayModal: false })
      wx.showToast({ title: '支付成功', icon: 'success' })
      this.refresh()
    } catch (e) { console.error(e) }
    this.setData({ paying: false })
  },

  // 确认收货（买家）
  async confirmReceive(e) {
    wx.showModal({
      title: '确认收货', content: '确认已收到商品？货款将打入卖家账户',
      success: async (r) => {
        if (r.confirm) {
          try {
            await put(`/wx/wallet/confirm/${e.currentTarget.dataset.id}`)
            wx.showToast({ title: '已确认收货', icon: 'success' })
            this.setData({ page: 1, orders: [] })
            this.loadOrders()
          } catch (err) {}
        }
      }
    })
  },

  // 取消订单
  async cancelOrder(e) {
    wx.showModal({
      title: '取消订单', content: '确认取消该订单？已付款将退回余额',
      success: async (r) => {
        if (r.confirm) {
          try {
            await put(`/wx/wallet/cancel/${e.currentTarget.dataset.id}`)
            wx.showToast({ title: '已取消', icon: 'success' })
            this.setData({ page: 1, orders: [] })
            this.loadOrders()
          } catch (err) {}
        }
      }
    })
  },

  // 卖家拒绝订单
  async rejectOrder(e) {
    wx.showModal({
      title: '拒绝订单', content: '确认拒绝该订单？已付款将退回买家',
      success: async (r) => {
        if (r.confirm) {
          try {
            await put(`/wx/wallet/reject/${e.currentTarget.dataset.id}`)
            wx.showToast({ title: '已拒绝', icon: 'success' })
            this.setData({ page: 1, orders: [] })
            this.loadOrders()
          } catch (err) {}
        }
      }
    })
  },
})
