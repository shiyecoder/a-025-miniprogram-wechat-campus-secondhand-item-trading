const { get, put, uploadFile } = require('../../utils/request')
const app = getApp()
Page({
  data: { form: { nickname: '', real_name: '', phone: '' }, userInfo: {}, saving: false, fileUrl: '' },
  onLoad() {
    this.setData({ fileUrl: app.globalData.fileUrl })
    this.loadInfo()
  },
  async loadInfo() {
    try {
      const res = await get('/wx/user/info')
      if (res.data) {
        this.setData({
          userInfo: res.data,
          'form.nickname': res.data.nickname || '',
          'form.real_name': res.data.real_name || '',
          'form.phone': res.data.phone || '',
        })
      }
    } catch (e) {}
  },
  onInput(e) { this.setData({ [`form.${e.currentTarget.dataset.field}`]: e.detail.value }) },
  changeAvatar() {
    wx.chooseMedia({
      count: 1, mediaType: ['image'],
      success: async (res) => {
        wx.showLoading({ title: '上传中...' })
        try {
          const uploadRes = await uploadFile(res.tempFiles[0].tempFilePath)
          const path = (uploadRes.data && uploadRes.data.path) || (uploadRes.data && uploadRes.data.url && uploadRes.data.url.replace(/^\/uploads\//, ''))
          if (path) {
            this.setData({ 'userInfo.avatar': path })
            // 保存头像
            await put('/wx/user/info', { avatar: path })
            app.globalData.userInfo.avatar = path
            wx.showToast({ title: '头像已更新', icon: 'success' })
          }
        } catch (e) {}
        finally { wx.hideLoading() }
      }
    })
  },
  async saveProfile() {
    this.setData({ saving: true })
    try {
      await put('/wx/user/info', this.data.form)
      Object.assign(app.globalData.userInfo, this.data.form)
      wx.setStorageSync('userInfo', app.globalData.userInfo)
      wx.showToast({ title: '保存成功', icon: 'success' })
    } catch (e) {}
    finally { this.setData({ saving: false }) }
  },
})
