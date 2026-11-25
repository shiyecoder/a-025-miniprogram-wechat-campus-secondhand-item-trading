/**
 * 网络请求工具
 * 封装wx.request，自动携带token，统一处理错误
 */
const app = getApp()

/**
 * 发起HTTP请求
 * @param {string} url - 接口路径（不含baseUrl）
 * @param {string} method - 请求方法
 * @param {object} data - 请求数据
 * @returns {Promise}
 */
function request(url, method = 'GET', data = {}) {
  return new Promise((resolve, reject) => {
    wx.request({
      url: app.globalData.baseUrl + url,
      method,
      data,
      header: {
        'Content-Type': 'application/json',
        'Authorization': app.globalData.token ? ('Bearer ' + app.globalData.token) : '',
      },
      success(res) {
        if (res.statusCode === 200 && res.data.code === 200) {
          resolve(res.data)
        } else if (res.statusCode === 401 || (res.data && res.data.code === 401)) {
          // token过期，跳转登录
          app.logout()
          wx.navigateTo({ url: '/pages/login/login' })
          reject(new Error('请重新登录'))
        } else {
          const msg = (res.data && res.data.msg) ? res.data.msg : '网络异常'
          wx.showToast({ title: msg, icon: 'none' })
          reject(new Error(msg))
        }
      },
      fail(err) {
        wx.showToast({ title: '网络连接失败', icon: 'none' })
        reject(err)
      },
    })
  })
}

// 快捷方法
const get = (url, data) => request(url, 'GET', data)
const post = (url, data) => request(url, 'POST', data)
const put = (url, data) => request(url, 'PUT', data)
const del = (url, data) => request(url, 'DELETE', data)

/**
 * 上传图片
 * @param {string} filePath - 本地文件路径
 * @returns {Promise}
 */
function uploadFile(filePath) {
  return new Promise((resolve, reject) => {
    wx.uploadFile({
      url: app.globalData.uploadUrl,
      filePath,
      name: 'file',
      header: {
        'Authorization': app.globalData.token ? ('Bearer ' + app.globalData.token) : '',
      },
      success(res) {
        try {
          const data = JSON.parse(res.data)
          if (data.code === 200) {
            resolve(data)
          } else {
            wx.showToast({ title: data.msg || '上传失败', icon: 'none' })
            reject(new Error(data.msg))
          }
        } catch (e) {
          reject(e)
        }
      },
      fail(err) {
        wx.showToast({ title: '上传失败', icon: 'none' })
        reject(err)
      },
    })
  })
}

module.exports = { request, get, post, put, del, uploadFile }
