/**
 * 商品详情页逻辑
 */
const { get, post, del } = require('../../utils/request')
const { formatTime } = require('../../utils/util')
const app = getApp()

Page({
  data: {
    goods: null,
    imageList: [],
    isFavorite: false,
    isOwner: false,
    fileUrl: '',
    tradeTypeText: '',
    // 支付相关
    showPayModal: false,
    payPassword: '',
    paying: false,
    userBalance: '0.00',
    currentTransactionId: null,
  },

  onLoad(options) {
    this.setData({ fileUrl: app.globalData.fileUrl })
    if (options.id) {
      this._goodsId = options.id
      this.loadDetail(options.id)
      // 登录状态下检查是否已收藏
      if (app.checkLogin()) {
        this.checkFavorite(options.id)
      }
    }
  },

  onShow() {
    // 从编辑页返回时刷新数据
    if (this._goodsId && this.data.isOwner) {
      this.loadDetail(this._goodsId)
    }
  },

  // 加载商品详情
  async loadDetail(id) {
    try {
      const res = await get(`/goods/${id}`)
      const goods = res.data
      const imageList = goods.images ? goods.images.split(',').filter(Boolean).map(p => p.replace(/^\/uploads\//, '')) : []
      const tradeTypeMap = { 1: '线下交易', 2: '邮寄', 3: '均可' }
      const userInfo = app.globalData.userInfo || {}
      this.setData({
        goods,
        imageList,
        isOwner: !!(userInfo.id && userInfo.id === goods.user_id),
        tradeTypeText: tradeTypeMap[goods.trade_type] || '面议',
      })
      // 设置页面标题
      wx.setNavigationBarTitle({ title: goods.title || '商品详情' })
    } catch (e) { console.error(e) }
  },

  // 检查是否已收藏
  async checkFavorite(goodsId) {
    try {
      const res = await get(`/favorites/check/${goodsId}`)
      this.setData({ isFavorite: res.data && res.data.is_favorite })
    } catch (e) { /* 忽略 */ }
  },

  // 切换收藏
  async toggleFavorite() {
    if (this.data.isOwner) return
    if (!app.checkLogin()) {
      wx.navigateTo({ url: '/pages/login/login' })
      return
    }
    try {
      if (this.data.isFavorite) {
        await del(`/favorites/${this.data.goods.id}`)
        this.setData({ isFavorite: false })
        wx.showToast({ title: '已取消收藏', icon: 'none' })
      } else {
        await post('/favorites', { goods_id: this.data.goods.id })
        this.setData({ isFavorite: true })
        wx.showToast({ title: '收藏成功', icon: 'success' })
      }
    } catch (e) { console.error(e) }
  },

  // 预览图片
  previewImage(e) {
    const url = e.currentTarget.dataset.url
    wx.previewImage({
      current: url,
      urls: this.data.imageList.map(i => this.data.fileUrl + i),
    })
  },

  // 编辑自己的商品
  editGoods() {
    app.globalData._editGoods = this.data.goods
    wx.switchTab({ url: '/pages/goods/publish' })
  },

  // 下架/上架商品
  async toggleStatus() {
    const goods = this.data.goods
    const newStatus = goods.status === 1 ? 0 : 1
    const action = newStatus === 0 ? '下架' : '上架'
    wx.showModal({
      title: '确认操作',
      content: `确定${action}该商品吗？`,
      success: async (res) => {
        if (res.confirm) {
          try {
            const { put } = require('../../utils/request')
            await put(`/goods/${goods.id}`, { status: newStatus })
            this.setData({ 'goods.status': newStatus })
            wx.showToast({ title: `${action}成功`, icon: 'success' })
          } catch (e) { console.error(e) }
        }
      }
    })
  },

  // 联系卖家 - 拨打电话或复制联系方式
  contactSeller() {
    if (!app.checkLogin()) {
      wx.navigateTo({ url: '/pages/login/login' })
      return
    }
    const phone = this.data.goods.user_phone
    if (phone) {
      wx.showActionSheet({
        itemList: [`拨打电话: ${phone}`, '复制号码'],
        success: (res) => {
          if (res.tapIndex === 0) {
            wx.makePhoneCall({ phoneNumber: phone }).catch(() => {})
          } else {
            wx.setClipboardData({ data: phone })
          }
        }
      })
    } else {
      wx.showToast({ title: '卖家未留联系方式', icon: 'none' })
    }
  },

  // 立即购买 - 创建交易订单后弹出支付窗口
  async buyGoods() {
    if (!app.checkLogin()) {
      wx.navigateTo({ url: '/pages/login/login' })
      return
    }
    // 先检查是否设置了支付密码
    try {
      const walletRes = await get('/wx/wallet/balance')
      if (!walletRes.data.has_pay_password) {
        wx.showModal({
          title: '提示',
          content: '请先设置支付密码',
          confirmText: '去设置',
          success: (r) => {
            if (r.confirm) wx.navigateTo({ url: '/pages/wallet/setpwd' })
          }
        })
        return
      }
      this.setData({ userBalance: (walletRes.data.balance || 0).toFixed(2) })
    } catch (e) { return }

    wx.showModal({
      title: '确认购买',
      content: `确认以¥${this.data.goods.price}购买"${this.data.goods.title}"？`,
      success: async (res) => {
        if (res.confirm) {
          try {
            const orderRes = await post('/transactions', {
              goods_id: this.data.goods.id,
              transaction_price: this.data.goods.price,
            })
            const transactionId = orderRes.data ? orderRes.data.id : null
            if (!transactionId) {
              wx.showToast({ title: '下单失败', icon: 'none' })
              return
            }
            // 弹出支付密码窗口
            this.setData({
              currentTransactionId: transactionId,
              showPayModal: true,
              payPassword: '',
            })
          } catch (e) { console.error(e) }
        }
      },
    })
  },

  closePayModal() {
    this.setData({ showPayModal: false, payPassword: '' })
  },

  noop() {},

  onPayPwd(e) {
    this.setData({ payPassword: e.detail.value })
  },

  // 确认支付
  async confirmPay() {
    const { payPassword, currentTransactionId, userBalance, goods } = this.data
    if (!payPassword || payPassword.length !== 6) {
      wx.showToast({ title: '请输入6位支付密码', icon: 'none' })
      return
    }
    // 前端余额校验
    if (parseFloat(userBalance) < parseFloat(goods.price)) {
      wx.showModal({
        title: '余额不足',
        content: `当前余额¥${userBalance}，需支付¥${goods.price}，请先充值`,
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
        transaction_id: currentTransactionId,
        pay_password: payPassword,
      })
      this.setData({ showPayModal: false })
      wx.showToast({ title: '支付成功', icon: 'success' })
      setTimeout(() => {
        wx.navigateTo({ url: '/pages/order/list' })
      }, 1500)
    } catch (e) { console.error(e) }
    this.setData({ paying: false })
  },

  // 格式化时间（供wxml调用）
  formatTime(dateStr) {
    return formatTime(dateStr)
  },
})
