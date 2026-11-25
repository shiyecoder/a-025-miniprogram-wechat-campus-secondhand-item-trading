<!-- 评价管理页面 - 查看和删除交易评价 -->
<template>
  <div class="page-container">
    <el-card shadow="never" class="search-card">
      <el-form :model="query" inline>
        <el-form-item label="评分">
          <el-select v-model="query.rating" placeholder="全部" clearable style="width:120px">
            <el-option v-for="i in 5" :key="i" :label="i + '星'" :value="i" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="query.rating = ''; query.page = 1; loadData()">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card shadow="never" class="table-card">
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="goods_title" label="商品" min-width="150" show-overflow-tooltip />
        <el-table-column prop="buyer_name" label="评价人" width="100" />
        <el-table-column prop="seller_name" label="被评价人" width="100" />
        <el-table-column label="评分" width="150">
          <template #default="{ row }">
            <el-rate v-model="row.rating" disabled />
          </template>
        </el-table-column>
        <el-table-column prop="content" label="评价内容" min-width="200" show-overflow-tooltip />
        <el-table-column label="评价时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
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
    <el-dialog v-model="editVisible" title="编辑评价" width="500px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" label-width="80px">
        <el-form-item label="评分">
          <el-rate v-model="editForm.rating" />
        </el-form-item>
        <el-form-item label="评价内容">
          <el-input v-model="editForm.content" type="textarea" :rows="4" />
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
import { reviewApi } from '../api'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const query = reactive({ rating: '', page: 1, page_size: 10 })

// 编辑状态
const editVisible = ref(false)
const submitLoading = ref(false)
const editFormRef = ref(null)
const editForm = reactive({ id: null, rating: 5, content: '' })

async function loadData() {
  loading.value = true
  try {
    const params = { ...query }
    Object.keys(params).forEach(k => { if (params[k] === '' || params[k] === null) delete params[k] })
    const res = await reviewApi.getList(params)
    if (res.data.code === 200) {
      tableData.value = res.data.data.list || []
      total.value = res.data.data.total || 0
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

// 编辑评价
async function handleEdit(row) {
  Object.assign(editForm, { id: row.id, rating: row.rating, content: row.content || '' })
  editVisible.value = true
}

// 提交编辑
async function handleSubmit() {
  submitLoading.value = true
  try {
    const res = await reviewApi.update(editForm.id, { rating: editForm.rating, content: editForm.content })
    if (res.data.code === 200) {
      ElMessage.success('编辑成功')
      editVisible.value = false
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { submitLoading.value = false }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm('确认删除该评价？', '警告', { type: 'error' })
    const res = await reviewApi.delete(row.id)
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
