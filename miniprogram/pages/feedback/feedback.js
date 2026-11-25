const { get, post } = require('../../utils/request')
Page({
  data: { content: '', feedbacks: [], submitting: false },
  onLoad() { this.loadFeedbacks() },
  onInput(e) { this.setData({ content: e.detail.value }) },
  async loadFeedbacks() {
    try {
      const res = await get('/feedbacks', { page: 1, page_size: 50, mine: 1 })
      this.setData({ feedbacks: (res.data && res.data.list) || [] })
    } catch (e) {}
  },
  async submitFeedback() {
    if (!this.data.content.trim()) return wx.showToast({ title: '请输入反馈内容', icon: 'none' })
    this.setData({ submitting: true })
    try {
      await post('/feedbacks', { content: this.data.content })
      wx.showToast({ title: '提交成功', icon: 'success' })
      this.setData({ content: '' })
      this.loadFeedbacks()
    } catch (e) {}
    finally { this.setData({ submitting: false }) }
  },
})
