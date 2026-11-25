/**
 * 商品列表页逻辑（按分类/搜索结果展示）
 */
const { get } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    goodsList: [],
    page: 1,
    pageSize: 10,
    loading: false,
    noMore: false,
    fileUrl: '',
    categoryId: '',
    keyword: '',
    myGoods: false,
    sortBy: 'create_time',
    minPrice: '',
    maxPrice: '',
    showPriceFilter: false,
  },

  onLoad(options) {
    this.setData({ fileUrl: app.globalData.fileUrl })
    if (options.category_id) this.setData({ categoryId: options.category_id })
    if (options.keyword) this.setData({ keyword: options.keyword })
    if (options.my) {
      this.setData({ myGoods: true })
      wx.setNavigationBarTitle({ title: '我的发布' })
    }
    this.loadGoods()
  },

  onReachBottom() {
    if (!this.data.noMore && !this.data.loading) {
      this.setData({ page: this.data.page + 1 })
      this.loadGoods()
    }
  },

  async loadGoods() {
    this.setData({ loading: true })
    try {
      const params = { page: this.data.page, page_size: this.data.pageSize }
      if (!this.data.myGoods) params.status = 1
      if (this.data.categoryId) params.category_id = this.data.categoryId
      if (this.data.keyword) params.keyword = this.data.keyword
      if (this.data.sortBy) params.sort_by = this.data.sortBy
      if (this.data.minPrice !== '' && this.data.minPrice !== null) params.min_price = this.data.minPrice
      if (this.data.maxPrice !== '' && this.data.maxPrice !== null) params.max_price = this.data.maxPrice
      if (this.data.myGoods) {
        const userInfo = app.globalData.userInfo || {}
        if (userInfo.id) params.user_id = userInfo.id
      }
      const res = await get('/goods', params)
      const newList = (res.data && res.data.list) || []
      const total = (res.data && res.data.total) || 0
      newList.forEach(item => {
        item.cover = item.images ? item.images.split(',')[0] : ''
      })
      this.setData({
        goodsList: this.data.page === 1 ? newList : this.data.goodsList.concat(newList),
        noMore: this.data.goodsList.length + newList.length >= total,
      })
    } catch (e) { console.error(e) }
    finally { this.setData({ loading: false }) }
  },

  goDetail(e) {
    wx.navigateTo({ url: `/pages/goods/detail?id=${e.currentTarget.dataset.id}` })
  },

  // 切换排序
  changeSort(e) {
    const sort = e.currentTarget.dataset.sort
    if (sort === this.data.sortBy) return
    this.setData({ sortBy: sort, page: 1, goodsList: [], noMore: false })
    this.loadGoods()
  },

  // 切换价格区间面板
  togglePriceFilter() {
    this.setData({ showPriceFilter: !this.data.showPriceFilter })
  },

  onMinPrice(e) { this.setData({ minPrice: e.detail.value }) },
  onMaxPrice(e) { this.setData({ maxPrice: e.detail.value }) },

  applyPrice() {
    const min = this.data.minPrice === '' ? null : parseFloat(this.data.minPrice)
    const max = this.data.maxPrice === '' ? null : parseFloat(this.data.maxPrice)
    if (min !== null && max !== null && min > max) {
      wx.showToast({ title: '最低价不能大于最高价', icon: 'none' })
      return
    }
    this.setData({ page: 1, goodsList: [], noMore: false, showPriceFilter: false })
    this.loadGoods()
  },

  resetPrice() {
    this.setData({ minPrice: '', maxPrice: '', page: 1, goodsList: [], noMore: false, showPriceFilter: false })
    this.loadGoods()
  },
})
