<!-- 用户管理页面 - 展示用户列表、搜索、认证审核、启禁用 -->
<template>
  <div class="page-container">
    <!-- 搜索栏 -->
    <el-card shadow="never" class="search-card">
      <el-form :model="query" inline>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="昵称/学号/手机号" clearable style="width:200px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item label="认证状态">
          <el-select v-model="query.is_authenticated" placeholder="全部" clearable style="width:130px">
            <el-option label="未认证" :value="0" />
            <el-option label="待审核" :value="1" />
            <el-option label="已认证" :value="2" />
          </el-select>
        </el-form-item>
        <el-form-item label="账号状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width:120px">
            <el-option label="正常" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 数据表格 -->
    <el-card shadow="never" class="table-card">
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="头像" width="70">
          <template #default="{ row }">
            <el-avatar :size="36" :src="row.avatar ? '/uploads/' + row.avatar : ''">
              <el-icon><UserFilled /></el-icon>
            </el-avatar>
          </template>
        </el-table-column>
        <el-table-column prop="nickname" label="昵称" />
        <el-table-column prop="student_id" label="学号" />
        <el-table-column prop="real_name" label="真实姓名" />
        <el-table-column prop="phone" label="手机号" />
        <el-table-column label="认证状态" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.is_authenticated === 2" type="success">已认证</el-tag>
            <el-tag v-else-if="row.is_authenticated === 1" type="warning">待审核</el-tag>
            <el-tag v-else type="info">未认证</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="账号状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'">
              {{ row.status === 1 ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="注册时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="row.is_authenticated === 1" type="success" size="small" @click="handleAuth(row, 2)">通过认证</el-button>
            <el-button v-if="row.is_authenticated === 1" type="warning" size="small" @click="handleAuth(row, 0)">拒绝</el-button>
            <el-button v-if="row.status === 1" type="danger" size="small" @click="handleStatus(row, 0)">禁用</el-button>
            <el-button v-else type="success" size="small" @click="handleStatus(row, 1)">启用</el-button>
            <el-button type="danger" size="small" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination-wrap">
        <el-pagination
          v-model:current-page="query.page"
          v-model:page-size="query.page_size"
          :page-sizes="[10, 20, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="loadData"
          @current-change="loadData"
        />
      </div>
    </el-card>

    <!-- 编辑对话框 -->
    <el-dialog v-model="editVisible" title="编辑用户" width="550px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="90px">
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="editForm.nickname" />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="editForm.real_name" />
        </el-form-item>
        <el-form-item label="学号">
          <el-input v-model="editForm.student_id" />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" />
        </el-form-item>
        <el-form-item label="账号状态">
          <el-select v-model="editForm.status" style="width:100%">
            <el-option label="正常" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="认证状态">
          <el-select v-model="editForm.is_authenticated" style="width:100%">
            <el-option label="未认证" :value="0" />
            <el-option label="待审核" :value="1" />
            <el-option label="已认证" :value="2" />
          </el-select>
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
import { userApi } from '../api'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)

// 编辑状态
const editVisible = ref(false)
const submitLoading = ref(false)
const editFormRef = ref(null)
const editForm = reactive({
  id: null, nickname: '', real_name: '', student_id: '', phone: '', email: '', status: 1, is_authenticated: 0,
})
const editRules = {
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
}

const query = reactive({
  keyword: '',
  is_authenticated: '',
  status: '',
  page: 1,
  page_size: 10,
})

// 加载数据
async function loadData() {
  loading.value = true
  try {
    const params = { ...query }
    // 清理空值参数
    Object.keys(params).forEach(k => { if (params[k] === '' || params[k] === null) delete params[k] })
    const res = await userApi.getList(params)
    if (res.data.code === 200) {
      tableData.value = res.data.data.list || []
      total.value = res.data.data.total || 0
    }
  } catch (e) {
    console.error(e)
  } finally {
    loading.value = false
  }
}

// 重置查询
function resetQuery() {
  query.keyword = ''
  query.is_authenticated = ''
  query.status = ''
  query.page = 1
  loadData()
}

// 编辑用户
async function handleEdit(row) {
  try {
    const res = await userApi.getDetail(row.id)
    if (res.data.code === 200) {
      const d = res.data.data
      Object.assign(editForm, { id: d.id, nickname: d.nickname || '', real_name: d.real_name || '', student_id: d.student_id || '', phone: d.phone || '', email: d.email || '', status: d.status, is_authenticated: d.is_authenticated })
      editVisible.value = true
    }
  } catch (e) { console.error(e) }
}

// 提交编辑
async function handleSubmit() {
  if (!editFormRef.value) return
  await editFormRef.value.validate()
  submitLoading.value = true
  try {
    const data = { ...editForm }
    const id = data.id
    delete data.id
    const res = await userApi.update(id, data)
    if (res.data.code === 200) {
      ElMessage.success('编辑成功')
      editVisible.value = false
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { submitLoading.value = false }
}

// 认证审核
async function handleAuth(row, status) {
  try {
    await ElMessageBox.confirm(
      status === 2 ? `确认通过用户"${row.nickname}"的认证？` : `确认拒绝用户"${row.nickname}"的认证？`,
      '提示', { type: 'warning' }
    )
    const res = await userApi.authenticate(row.id, { is_authenticated: status })
    if (res.data.code === 200) {
      ElMessage.success('操作成功')
      loadData()
    } else {
      ElMessage.error(res.data.msg)
    }
  } catch (e) { /* 取消 */ }
}

// 启用/禁用
async function handleStatus(row, status) {
  try {
    await ElMessageBox.confirm(
      status === 0 ? `确认禁用用户"${row.nickname}"？` : `确认启用用户"${row.nickname}"？`,
      '提示', { type: 'warning' }
    )
    const res = await userApi.updateStatus(row.id, { status })
    if (res.data.code === 200) {
      ElMessage.success('操作成功')
      loadData()
    } else {
      ElMessage.error(res.data.msg)
    }
  } catch (e) { /* 取消 */ }
}

// 删除用户
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除用户"${row.nickname}"？此操作不可恢复`, '警告', { type: 'error' })
    const res = await userApi.delete(row.id)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadData()
    } else {
      ElMessage.error(res.data.msg)
    }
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
