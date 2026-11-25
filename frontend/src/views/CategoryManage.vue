<!-- 分类管理页面 - 树形分类的增删改查 -->
<template>
  <div class="page-container">
    <el-card shadow="never" class="table-card">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span class="card-title">商品分类管理</span>
          <el-button type="primary" @click="handleAdd(0)">新增一级分类</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" row-key="id" border default-expand-all
        :tree-props="{ children: 'children' }">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="分类名称" min-width="200" />
        <el-table-column prop="sort_order" label="排序" width="80" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'">{{ row.status === 1 ? '启用' : '禁用' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleAdd(row.id)">新增子分类</el-button>
            <el-button type="warning" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button type="danger" size="small" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑分类' : '新增分类'" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" :max="999" />
        </el-form-item>
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">启用</el-radio>
            <el-radio :value="0">禁用</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { categoryApi } from '../api'

const loading = ref(false)
const tableData = ref([])
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const editId = ref(null)

const form = reactive({
  name: '',
  parent_id: 0,
  sort_order: 0,
  status: 1,
})

const rules = {
  name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }],
}

// 加载树形分类
async function loadData() {
  loading.value = true
  try {
    const res = await categoryApi.getList({ mode: 'tree' })
    if (res.data.code === 200) {
      tableData.value = res.data.data || []
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

// 新增分类
function handleAdd(parentId) {
  isEdit.value = false
  editId.value = null
  form.name = ''
  form.parent_id = parentId
  form.sort_order = 0
  form.status = 1
  dialogVisible.value = true
}

// 编辑分类
function handleEdit(row) {
  isEdit.value = true
  editId.value = row.id
  form.name = row.name
  form.parent_id = row.parent_id || 0
  form.sort_order = row.sort_order || 0
  form.status = row.status
  dialogVisible.value = true
}

// 提交表单
async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    let res
    if (isEdit.value) {
      res = await categoryApi.update(editId.value, form)
    } else {
      res = await categoryApi.create(form)
    }
    if (res.data.code === 200) {
      ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
      dialogVisible.value = false
      loadData()
    } else {
      ElMessage.error(res.data.msg)
    }
  } catch (e) { console.error(e) }
  finally { submitting.value = false }
}

// 删除分类
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除分类"${row.name}"？`, '警告', { type: 'error' })
    const res = await categoryApi.delete(row.id)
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
.table-card { border-radius: 8px; }
.card-title { font-size: 16px; font-weight: 600; }
</style>
