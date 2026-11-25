<!-- 系统首页 - 数据概览仪表盘，包含统计卡片和多个图表 -->
<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="16" class="stat-cards">
      <el-col :span="6" v-for="card in statCards" :key="card.title">
        <el-card shadow="hover" class="stat-card" :body-style="{ padding: '20px' }">
          <div class="stat-card-body">
            <div class="stat-info">
              <div class="stat-title">{{ card.title }}</div>
              <div class="stat-value">{{ card.value }}</div>
            </div>
            <div class="stat-icon" :style="{ background: card.color }">
              <el-icon :size="28"><component :is="card.icon" /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表第一行 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">用户注册趋势</span></template>
          <div ref="userTrendRef" class="chart-area"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">商品发布趋势</span></template>
          <div ref="goodsTrendRef" class="chart-area"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表第二行 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">商品分类分布</span></template>
          <div ref="categoryRef" class="chart-area"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">交易额趋势</span></template>
          <div ref="amountTrendRef" class="chart-area"></div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">用户认证统计</span></template>
          <div ref="authStatsRef" class="chart-area"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表第三行 -->
    <el-row :gutter="16" class="chart-row">
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">交易数量趋势</span></template>
          <div ref="transTrendRef" class="chart-area"></div>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card shadow="hover" class="chart-card">
          <template #header><span class="chart-title">活跃用户排行</span></template>
          <div ref="activeUsersRef" class="chart-area"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick } from 'vue'
import * as echarts from 'echarts'
import { statsApi } from '../api'

// ===== 统计卡片数据 =====
const statCards = reactive([
  { title: '用户总数', value: 0, icon: 'User', color: '#409EFF' },
  { title: '商品总数', value: 0, icon: 'Goods', color: '#67C23A' },
  { title: '交易总数', value: 0, icon: 'ShoppingCart', color: '#E6A23C' },
  { title: '交易总额', value: '¥0', icon: 'Money', color: '#F56C6C' },
])

// ===== 图表DOM引用 =====
const userTrendRef = ref(null)
const goodsTrendRef = ref(null)
const categoryRef = ref(null)
const amountTrendRef = ref(null)
const authStatsRef = ref(null)
const transTrendRef = ref(null)
const activeUsersRef = ref(null)

// 图表实例列表（用于销毁和resize）
const chartInstances = []

// 初始化图表实例
function initChart(dom) {
  if (!dom) return null
  const chart = echarts.init(dom)
  chartInstances.push(chart)
  return chart
}

// ===== 获取概览统计 =====
async function loadOverview() {
  try {
    const res = await statsApi.getOverview()
    if (res.data.code === 200) {
      const d = res.data.data
      statCards[0].value = d.user_count || 0
      statCards[1].value = d.goods_count || 0
      statCards[2].value = d.transaction_count || 0
      statCards[3].value = '¥' + (d.total_amount || 0).toFixed(2)
    }
  } catch (e) { console.error(e) }
}

// ===== 用户注册趋势 =====
async function loadUserTrend() {
  try {
    const res = await statsApi.getUserTrend()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const chart = initChart(userTrendRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 50, right: 20, top: 20, bottom: 30 },
        xAxis: { type: 'category', data: data.map(i => i.date), axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value', minInterval: 1 },
        series: [{ name: '注册用户', type: 'line', data: data.map(i => i.count), smooth: true, areaStyle: { color: 'rgba(64,158,255,0.15)' }, lineStyle: { color: '#409EFF' }, itemStyle: { color: '#409EFF' } }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 商品发布趋势 =====
async function loadGoodsTrend() {
  try {
    const res = await statsApi.getGoodsTrend()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const chart = initChart(goodsTrendRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 50, right: 20, top: 20, bottom: 30 },
        xAxis: { type: 'category', data: data.map(i => i.date), axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value', minInterval: 1 },
        series: [{ name: '发布商品', type: 'bar', data: data.map(i => i.count), itemStyle: { color: '#67C23A', borderRadius: [4, 4, 0, 0] } }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 商品分类分布 =====
async function loadCategoryStats() {
  try {
    const res = await statsApi.getCategoryStats()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const chart = initChart(categoryRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
        legend: { bottom: 0, type: 'scroll', textStyle: { fontSize: 11 } },
        series: [{
          type: 'pie', radius: ['35%', '60%'], center: ['50%', '45%'],
          data: data.map(i => ({ name: i.name, value: i.value })),
          label: { fontSize: 11 },
          emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0,0,0,0.2)' } },
        }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 交易额趋势 =====
async function loadAmountTrend() {
  try {
    const res = await statsApi.getAmountTrend()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const chart = initChart(amountTrendRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'axis', formatter: '{b}<br/>{a}: ¥{c}' },
        grid: { left: 60, right: 20, top: 20, bottom: 30 },
        xAxis: { type: 'category', data: data.map(i => i.date), axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value' },
        series: [{ name: '交易额', type: 'line', data: data.map(i => i.amount), smooth: true, areaStyle: { color: 'rgba(230,162,60,0.15)' }, lineStyle: { color: '#E6A23C' }, itemStyle: { color: '#E6A23C' } }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 用户认证统计 =====
async function loadAuthStats() {
  try {
    const res = await statsApi.getAuthStats()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const colorMap = { '已认证': '#67C23A', '待审核': '#E6A23C', '未认证': '#909399' }
      const chart = initChart(authStatsRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'item' },
        legend: { bottom: 0, textStyle: { fontSize: 11 } },
        series: [{
          type: 'pie', radius: '55%', center: ['50%', '45%'],
          data: data.map(item => ({ name: item.name, value: item.value, itemStyle: { color: colorMap[item.name] || '#409EFF' } })),
          label: { fontSize: 11 },
        }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 交易数量趋势 =====
async function loadTransactionTrend() {
  try {
    const res = await statsApi.getTransactionTrend()
    if (res.data.code === 200) {
      const data = res.data.data || []
      const chart = initChart(transTrendRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'axis' },
        grid: { left: 50, right: 20, top: 20, bottom: 30 },
        xAxis: { type: 'category', data: data.map(i => i.date), axisLabel: { fontSize: 11 } },
        yAxis: { type: 'value', minInterval: 1 },
        series: [{ name: '交易数', type: 'bar', data: data.map(i => i.count), itemStyle: { color: '#F56C6C', borderRadius: [4, 4, 0, 0] } }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 活跃用户排行 =====
async function loadActiveUsers() {
  try {
    const res = await statsApi.getActiveUsers()
    if (res.data.code === 200) {
      const data = (res.data.data || []).reverse()
      const chart = initChart(activeUsersRef.value)
      if (!chart) return
      chart.setOption({
        tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
        grid: { left: 90, right: 30, top: 10, bottom: 20 },
        xAxis: { type: 'value', minInterval: 1 },
        yAxis: { type: 'category', data: data.map(i => i.nickname || i.student_id || ('用户' + i.id)), axisLabel: { fontSize: 11 } },
        series: [{ name: '发布商品数', type: 'bar', data: data.map(i => i.goods_count), itemStyle: { color: '#409EFF', borderRadius: [0, 4, 4, 0] } }],
      })
    }
  } catch (e) { console.error(e) }
}

// ===== 窗口resize自适应 =====
function handleResize() {
  chartInstances.forEach(c => c && c.resize())
}

onMounted(async () => {
  await nextTick()
  // 并行加载所有数据
  await Promise.all([
    loadOverview(),
    loadUserTrend(),
    loadGoodsTrend(),
    loadCategoryStats(),
    loadAmountTrend(),
    loadAuthStats(),
    loadTransactionTrend(),
    loadActiveUsers(),
  ])
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  chartInstances.forEach(c => c && c.dispose())
})
</script>

<style scoped>
.dashboard {
  min-height: 100%;
}
.stat-cards {
  margin-bottom: 16px;
}
.stat-card {
  border-radius: 10px;
}
.stat-card-body {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.stat-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}
.stat-value {
  font-size: 26px;
  font-weight: 700;
  color: #303133;
}
.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
}
.chart-row {
  margin-bottom: 16px;
}
.chart-card {
  border-radius: 10px;
}
.chart-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
}
.chart-area {
  height: 260px;
  width: 100%;
}
</style>
