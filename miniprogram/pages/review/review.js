/**
 * 订单评价页面
 */
const { get, post } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    transactionId: null,
    transaction: null,
    fileUrl: '',
    cover: '',
    isViewMode: false,
    role: '', // buyer / seller
    // 已有评价
    myReview: null,
    otherReview: null,
    // 表单
    rating: 5,
    content: '',
    submitting: false,
  },

  onLoad(options) {
    const id = options.transactionId
    const isView = options.view === '1'
    this.setData({
      transactionId: id,
      isViewMode: isView,
      fileUrl: app.globalData.fileUrl,
    })
    this.loadData()
  },

  async loadData() {
    try {
      const tRes = await get(`/transactions/${this.data.transactionId}`)
      const t = tRes.data
      const userInfo = app.globalData.userInfo || {}
      const isBuyer = t.buyer_id === userInfo.id
      const isSeller = t.seller_id === userInfo.id
      const role = isBuyer ? 'buyer' : (isSeller ? 'seller' : '')
      const cover = t.goods_images ? t.goods_images.split(',')[0] : ''
      this.setData({ transaction: t, role, cover })
      wx.setNavigationBarTitle({ title: this.data.isViewMode ? '查看评价' : '订单评价' })

      const rRes = await get(`/reviews/transaction/${this.data.transactionId}`)
      const list = (rRes.data && rRes.data.list) || []
      const myReview = rRes.data && rRes.data.my_review
      const otherReview = list.find(r => r.reviewer_id !== userInfo.id) || null
      this.setData({ myReview, otherReview })
      // 如果已评价，自动切换到查看模式
      if (myReview && !this.data.isViewMode) {
        this.setData({ isViewMode: true })
      }
    } catch (e) { console.error(e) }
  },

  setRating(e) {
    const v = parseInt(e.currentTarget.dataset.value)
    this.setData({ rating: v })
  },

  onContent(e) {
    this.setData({ content: e.detail.value })
  },

  async submit() {
    if (this.data.submitting) return
    if (!this.data.content.trim()) {
      wx.showToast({ title: '请输入评价内容', icon: 'none' })
      return
    }
    this.setData({ submitting: true })
    try {
      await post('/reviews', {
        transaction_id: this.data.transactionId,
        rating: this.data.rating,
        content: this.data.content.trim(),
      })
      wx.showToast({ title: '评价成功', icon: 'success' })
      setTimeout(() => wx.navigateBack(), 1000)
    } catch (e) { console.error(e) }
    this.setData({ submitting: false })
  },
})
