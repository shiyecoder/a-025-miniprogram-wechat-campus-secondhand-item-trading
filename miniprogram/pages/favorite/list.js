const { get, del } = require('../../utils/request')
const app = getApp()
Page({
  data: { favorites: [], loading: false, fileUrl: '' },
  onLoad() {
    this.setData({ fileUrl: app.globalData.fileUrl })
    this.loadFavorites()
  },
  async loadFavorites() {
    this.setData({ loading: true })
    try {
      const res = await get('/favorites', { page: 1, page_size: 50 })
      const list = (res.data && res.data.list) || res.data || []
      list.forEach(item => {
        item.cover = item.goods && item.goods.images ? item.goods.images.split(',')[0] : ''
      })
      this.setData({ favorites: list })
    } catch (e) {}
    finally { this.setData({ loading: false }) }
  },
  goDetail(e) { wx.navigateTo({ url: `/pages/goods/detail?id=${e.currentTarget.dataset.id}` }) },
  async removeFav(e) {
    try {
      await del(`/favorites/${e.currentTarget.dataset.id}`)
      wx.showToast({ title: '已取消收藏', icon: 'success' })
      this.loadFavorites()
    } catch (err) {}
  },
})
