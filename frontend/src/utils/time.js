/**
 * 全局时间格式化工具函数
 * 统一处理系统中所有时间的格式化显示
 */

/**
 * 格式化时间字符串
 * @param {string|Date} time - 时间字符串或Date对象
 * @param {string} format - 格式模板,默认'YYYY-MM-DD HH:mm:ss'
 * @returns {string} 格式化后的时间字符串
 */
export function formatTime(time, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!time) return '-'

  const date = typeof time === 'string' ? new Date(time) : time
  if (isNaN(date.getTime())) return '-'

  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  const seconds = String(date.getSeconds()).padStart(2, '0')

  return format
    .replace('YYYY', year)
    .replace('MM', month)
    .replace('DD', day)
    .replace('HH', hours)
    .replace('mm', minutes)
    .replace('ss', seconds)
}

/**
 * 格式化为日期（不含时间）
 * @param {string|Date} time - 时间
 * @returns {string}
 */
export function formatDate(time) {
  return formatTime(time, 'YYYY-MM-DD')
}

/**
 * 格式化为相对时间（如"3分钟前"）
 * @param {string|Date} time - 时间
 * @returns {string}
 */
export function formatRelativeTime(time) {
  if (!time) return '-'
  const date = typeof time === 'string' ? new Date(time) : time
  const now = new Date()
  const diff = Math.floor((now - date) / 1000)

  if (diff < 60) return '刚刚'
  if (diff < 3600) return `${Math.floor(diff / 60)}分钟前`
  if (diff < 86400) return `${Math.floor(diff / 3600)}小时前`
  if (diff < 2592000) return `${Math.floor(diff / 86400)}天前`
  return formatTime(time, 'YYYY-MM-DD')
}
