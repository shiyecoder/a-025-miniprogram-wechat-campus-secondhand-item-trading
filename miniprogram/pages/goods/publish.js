/**
 * 发布商品页逻辑
 */
const { get, post, put, uploadFile } = require('../../utils/request')
const app = getApp()

Page({
  data: {
    form: {
      title: '',
      price: '',
      category_id: '',
      content: '',
      trade_type: 1,
      trade_location: '',
    },
    categories: [],
    categoryNames: [],
    categoryIndex: -1,
    tradeTypes: ['线下交易', '邮寄', '都可以'],
    tradeTypeIndex: 0,
    imageList: [],
    submitting: false,
    fileUrl: '',
    editId: null,
  },

  onLoad() {
    this.setData({ fileUrl: app.globalData.fileUrl })
  },

  onShow() {
    // 每次显示时检查登录
    if (!app.checkLogin()) {
      wx.navigateTo({ url: '/pages/login/login' })
      return
    }
    if (!this.data.categories.length) {
      this.loadCategories()
    }
    // 检查是否有编辑数据
    const editGoods = app.globalData._editGoods
    if (editGoods) {
      app.globalData._editGoods = null
      this.setData({ editId: editGoods.id })
      wx.setNavigationBarTitle({ title: '编辑商品' })
      this.fillEditData(editGoods)
    }
  },

  // 填充编辑数据
  fillEditData(g) {
    const tradeTypeVal = typeof g.trade_type === 'string'
      ? { '当面交易': 1, '线下交易': 1, '邮寄': 2, '自提': 2, '均可': 3, '都可以': 3 }[g.trade_type] || 1
      : (g.trade_type || 1)
    this.setData({
      form: {
        title: g.title || '',
        price: g.price ? String(g.price) : '',
        category_id: g.category_id || '',
        content: g.content || '',
        trade_type: tradeTypeVal,
        trade_location: g.trade_location || '',
      },
      tradeTypeIndex: tradeTypeVal - 1,
      imageList: g.images ? g.images.split(',').filter(Boolean) : [],
    })
    const catIdx = this.data.categories.findIndex(c => c.id === g.category_id)
    if (catIdx >= 0) this.setData({ categoryIndex: catIdx })
  },

  // 加载分类
  async loadCategories() {
    try {
      const res = await get('/categories', { mode: 'flat', status: 1 })
      const categories = res.data || []
      this.setData({
        categories,
        categoryNames: categories.map(c => c.name),
      })
    } catch (e) { console.error(e) }
  },

  // 通用输入
  onInput(e) {
    const field = e.currentTarget.dataset.field
    this.setData({ [`form.${field}`]: e.detail.value })
  },

  // 选择分类
  onCategoryChange(e) {
    const idx = e.detail.value
    this.setData({
      categoryIndex: idx,
      'form.category_id': this.data.categories[idx].id,
    })
  },

  // 选择交易方式
  onTradeTypeChange(e) {
    this.setData({
      tradeTypeIndex: e.detail.value,
      'form.trade_type': Number(e.detail.value) + 1,
    })
  },

  // 选择图片
  chooseImage() {
    const remain = 5 - this.data.imageList.length
    wx.chooseMedia({
      count: remain,
      mediaType: ['image'],
      sourceType: ['album', 'camera'],
      success: async (res) => {
        wx.showLoading({ title: '上传中...' })
        try {
          for (const file of res.tempFiles) {
            const uploadRes = await uploadFile(file.tempFilePath)
            if (uploadRes.data && uploadRes.data.path) {
              this.setData({
                imageList: [...this.data.imageList, uploadRes.data.path],
              })
            }
          }
        } catch (e) { console.error(e) }
        finally { wx.hideLoading() }
      },
    })
  },

  // 移除图片
  removeImage(e) {
    const idx = e.currentTarget.dataset.index
    const list = [...this.data.imageList]
    list.splice(idx, 1)
    this.setData({ imageList: list })
  },

  // 提交发布
  async submitGoods() {
    const { form, imageList } = this.data
    // 校验
    if (!form.title.trim()) return wx.showToast({ title: '请输入商品标题', icon: 'none' })
    if (!form.price || Number(form.price) <= 0) return wx.showToast({ title: '请输入正确的价格', icon: 'none' })
    if (!form.category_id) return wx.showToast({ title: '请选择分类', icon: 'none' })

    this.setData({ submitting: true })
    try {
      const data = {
        ...form,
        price: Number(form.price),
        images: imageList.join(','),
      }
      if (this.data.editId) {
        await put(`/goods/${this.data.editId}`, data)
        wx.showToast({ title: '保存成功', icon: 'success' })
        this.resetForm()
        setTimeout(() => wx.navigateBack(), 1500)
      } else {
        await post('/goods', data)
        wx.showToast({ title: '发布成功', icon: 'success' })
        this.resetForm()
        setTimeout(() => wx.switchTab({ url: '/pages/index/index' }), 1500)
      }
    } catch (e) { console.error(e) }
    finally { this.setData({ submitting: false }) }
  },

  // 重置表单
  resetForm() {
    this.setData({
      editId: null,
      form: { title: '', price: '', category_id: '', content: '', trade_type: 1, trade_location: '' },
      categoryIndex: -1,
      tradeTypeIndex: 0,
      imageList: [],
    })
    wx.setNavigationBarTitle({ title: '发布闲置' })
  },
})
