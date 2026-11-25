<!-- 交易管理页面 - 交易列表、筛选、状态更新 -->
<template>
  <div class="page-container">
    <el-card shadow="never" class="search-card">
      <el-form :model="query" inline>
        <el-form-item label="交易状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width:130px">
            <el-option label="待确认" :value="0" />
            <el-option label="已付款" :value="1" />
            <el-option label="已完成" :value="2" />
            <el-option label="已取消" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="query.status = ''; query.page = 1; loadData()">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="table-card">
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="goods_title" label="商品" min-width="150" show-overflow-tooltip />
        <el-table-column prop="seller_nickname" label="卖家" width="100" />
        <el-table-column prop="buyer_nickname" label="买家" width="100" />
        <el-table-column label="交易价格" width="100">
          <template #default="{ row }">¥{{ row.transaction_price }}</template>
        </el-table-column>
        <el-table-column label="交易状态" width="100">
          <template #default="{ row }">
            <el-tag :type="statusMap[row.status]?.type || 'info'">{{ statusMap[row.status]?.label || '未知' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="remarks" label="备注" min-width="120" show-overflow-tooltip />
        <el-table-column label="交易时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="row.status === 0" type="success" size="small" @click="handleStatus(row, 1)">确认付款</el-button>
            <el-button v-if="row.status === 1" type="success" size="small" @click="handleStatus(row, 2)">确认完成</el-button>
            <el-button v-if="row.status < 2" type="warning" size="small" @click="handleStatus(row, 3)">取消</el-button>
            <el-button type="danger" size="small" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-wrap">
        <el-pagination v-model:current-page="query.page" v-model:page-size="query.page_size"
          :page-sizes="[10, 20, 50]" :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData" @current-change="loadData" />
      </div>
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editVisible" title="编辑交易" width="500px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" label-width="90px">
        <el-form-item label="交易价格">
          <el-input-number v-model="editForm.transaction_price" :min="0" :precision="2" style="width:100%" />
        </el-form-item>
        <el-form-item label="交易状态">
          <el-select v-model="editForm.status" style="width:100%">
            <el-option label="待确认" :value="0" />
            <el-option label="已付款" :value="1" />
            <el-option label="已完成" :value="2" />
            <el-option label="已取消" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="editForm.remarks" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { transactionApi } from '../api'

const statusMap = {
  0: { label: '待确认', type: 'info' },
  1: { label: '已付款', type: 'warning' },
  2: { label: '已完成', type: 'success' },
  3: { label: '已取消', type: 'danger' },
}

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const query = reactive({ status: '', page: 1, page_size: 10 })

// 编辑状态
const editVisible = ref(false)
const submitLoading = ref(false)
const editFormRef = ref(null)
const editForm = reactive({ id: null, transaction_price: 0, status: 0, remarks: '' })

async function loadData() {
  loading.value = true
  try {
    const params = { ...query }
    Object.keys(params).forEach(k => { if (params[k] === '' || params[k] === null) delete params[k] })
    const res = await transactionApi.getList(params)
    if (res.data.code === 200) {
      tableData.value = res.data.data.list || []
      total.value = res.data.data.total || 0
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

// 编辑交易
async function handleEdit(row) {
  try {
    const res = await transactionApi.getDetail(row.id)
    if (res.data.code === 200) {
      const d = res.data.data
      Object.assign(editForm, { id: d.id, transaction_price: d.transaction_price, status: d.status, remarks: d.remarks || '' })
      editVisible.value = true
    }
  } catch (e) { console.error(e) }
}

// 提交编辑
async function handleSubmit() {
  submitLoading.value = true
  try {
    const data = { transaction_price: editForm.transaction_price, status: editForm.status, remarks: editForm.remarks }
    const res = await transactionApi.update(editForm.id, data)
    if (res.data.code === 200) {
      ElMessage.success('编辑成功')
      editVisible.value = false
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { submitLoading.value = false }
}

async function handleStatus(row, status) {
  const label = statusMap[status]?.label || '该状态'
  try {
    await ElMessageBox.confirm(`确认将交易#${row.id}状态更改为"${label}"？`, '提示', { type: 'warning' })
    const res = await transactionApi.updateStatus(row.id, { status })
    if (res.data.code === 200) {
      ElMessage.success('操作成功')
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { /* 取消 */ }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除交易#${row.id}？`, '警告', { type: 'error' })
    const res = await transactionApi.delete(row.id)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { /* 取消 */ }
}

onMounted(() => loadData())
</script>

<style scoped>
.page-container { display: flex; flex-direction: column; gap: 16px; }
.search-card { border-radius: 8px; }
.table-card { border-radius: 8px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
