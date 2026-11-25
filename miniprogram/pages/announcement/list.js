const { get } = require('../../utils/request')
Page({
  data: { announcements: [], expandIdx: -1 },
  onLoad() { this.loadData() },
  async loadData() {
    try {
      const res = await get('/announcements', { page: 1, page_size: 50, status: 1 })
      this.setData({ announcements: (res.data && res.data.list) || [] })
    } catch (e) {}
  },
  toggleExpand(e) {
    const idx = e.currentTarget.dataset.idx
    this.setData({ expandIdx: this.data.expandIdx === idx ? -1 : idx })
  },
})
