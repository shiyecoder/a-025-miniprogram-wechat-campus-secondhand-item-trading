/**
 * 首页逻辑 - 搜索、分类筛选、商品列表
 */
const { get } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    keyword: '',
    categories: [],
    currentCategory: 0,
    currentCateName: '',
    goodsList: [],
    announcements: [],
    unreadCount: 0,
    page: 1,
    pageSize: 10,
    total: 0,
    loading: false,
    noMore: false,
    fileUrl: '',
    tradeTypeMap: { 1: '线下交易', 2: '邮寄', 3: '均可' },
  },

  onLoad() {
    this.setData({ fileUrl: app.globalData.fileUrl })
    this.loadCategories()
    this.loadAnnouncements()
    this.loadGoods()
  },

  onShow() {
    // 刷新未读数
    this.updateUnreadCount()
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.setData({ page: 1, noMore: false, goodsList: [] })
    this.loadGoods().then(() => wx.stopPullDownRefresh())
  },

  // 上拉加载更多
  onReachBottom() {
    if (!this.data.noMore && !this.data.loading) {
      this.setData({ page: this.data.page + 1 })
      this.loadGoods()
    }
  },

  // 加载分类
  async loadCategories() {
    try {
      const res = await get('/categories', { mode: 'flat', status: 1 })
      this.setData({ categories: res.data || [] })
    } catch (e) { console.error(e) }
  },

  // 加载公告
  async loadAnnouncements() {
    try {
      const res = await get('/announcements', { page: 1, page_size: 5, status: 1 })
      this.setData({ announcements: (res.data && res.data.list) || [] })
      this.updateUnreadCount()
    } catch (e) { console.error(e) }
  },

  // 计算未读公告数
  updateUnreadCount() {
    const readCount = wx.getStorageSync('announcement_read_count') || 0
    const total = this.data.announcements.length
    this.setData({ unreadCount: Math.max(0, total - readCount) })
  },

  // 加载商品列表
  async loadGoods() {
    if (this.data.loading) return
    this.setData({ loading: true })
    try {
      const params = {
        page: this.data.page,
        page_size: this.data.pageSize,
        status: 1,
      }
      if (this.data.keyword) params.keyword = this.data.keyword
      if (this.data.currentCategory) params.category_id = this.data.currentCategory

      const res = await get('/goods', params)
      const newList = (res.data && res.data.list) || []
      const total = (res.data && res.data.total) || 0

      // 映射交易方式文本 + 提取封面图
      const tradeTypeMap = this.data.tradeTypeMap
      newList.forEach(item => {
        item.trade_type_text = tradeTypeMap[item.trade_type] || ''
        item.cover = item.images ? item.images.split(',')[0] : ''
      })

      this.setData({
        goodsList: this.data.page === 1 ? newList : this.data.goodsList.concat(newList),
        total: total,
        noMore: this.data.goodsList.length + newList.length >= total,
      })
    } catch (e) { console.error(e) }
    finally {
      this.setData({ loading: false })
    }
  },

  // 关键词输入
  onKeywordInput(e) {
    this.setData({ keyword: e.detail.value })
  },

  // 搜索
  doSearch() {
    this.setData({ page: 1, noMore: false, goodsList: [] })
    this.loadGoods()
  },

  // 选择分类
  selectCategory(e) {
    const id = Number(e.currentTarget.dataset.id)
    const cat = this.data.categories.find(c => c.id === id)
    this.setData({ currentCategory: id, currentCateName: cat ? cat.name : '', page: 1, noMore: false, goodsList: [] })
    this.loadGoods()
  },

  // 跳转商品详情
  goDetail(e) {
    const id = e.currentTarget.dataset.id
    wx.navigateTo({ url: `/pages/goods/detail?id=${id}` })
  },

  // 跳转公告列表
  goAnnouncements() {
    // 标记全部已读
    wx.setStorageSync('announcement_read_count', this.data.announcements.length)
    this.setData({ unreadCount: 0 })
    wx.navigateTo({ url: '/pages/announcement/list' })
  },

  // 通用页面跳转
  goPage(e) {
    const url = e.currentTarget.dataset.url
    if (url) wx.navigateTo({ url })
  },
})
