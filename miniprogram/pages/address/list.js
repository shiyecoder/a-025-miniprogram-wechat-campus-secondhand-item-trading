const { get, post, put, del } = require('../../utils/request')
Page({
  data: { addresses: [], showForm: false, form: { name: '', phone: '', address: '', is_default: false }, editId: null },
  onLoad() { this.loadAddresses() },
  async loadAddresses() {
    try {
      const res = await get('/addresses')
      this.setData({ addresses: res.data || [] })
    } catch (e) {}
  },
  onInput(e) { this.setData({ [`form.${e.currentTarget.dataset.field}`]: e.detail.value }) },
  onDefaultChange(e) { this.setData({ 'form.is_default': e.detail.value }) },
  addAddr() { this.setData({ showForm: true, editId: null, form: { name: '', phone: '', address: '', is_default: false } }) },
  editAddr(e) {
    const item = e.currentTarget.dataset.item
    this.setData({ showForm: true, editId: item.id, form: { name: item.name, phone: item.phone, address: item.address, is_default: !!item.is_default } })
  },
  closeForm() { this.setData({ showForm: false }) },
  async saveAddr() {
    const { form, editId } = this.data
    if (!form.name || !form.phone || !form.address) return wx.showToast({ title: '请填写完整', icon: 'none' })
    try {
      if (editId) { await put(`/addresses/${editId}`, form) }
      else { await post('/addresses', form) }
      wx.showToast({ title: '保存成功', icon: 'success' })
      this.setData({ showForm: false })
      this.loadAddresses()
    } catch (e) {}
  },
  async delAddr(e) {
    wx.showModal({
      title: '提示', content: '确认删除该地址？',
      success: async (r) => {
        if (r.confirm) {
          try { await del(`/addresses/${e.currentTarget.dataset.id}`); this.loadAddresses() } catch (err) {}
        }
      }
    })
  },
})
