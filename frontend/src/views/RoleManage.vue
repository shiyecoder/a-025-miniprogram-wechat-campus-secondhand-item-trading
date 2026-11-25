<!-- 角色管理页面 - 角色的增删改查和菜单分配 -->
<template>
  <div class="page-container">
    <el-card shadow="never" class="table-card">
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <span class="card-title">角色管理</span>
          <el-button type="primary" @click="handleAdd">新增角色</el-button>
        </div>
      </template>

      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="角色名称" min-width="150" />
        <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
        <el-table-column label="创建时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button type="success" size="small" @click="handleAssignMenus(row)">分配菜单</el-button>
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

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑角色' : '新增角色'" width="500px" destroy-on-close>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="form.description" type="textarea" :rows="3" placeholder="请输入角色描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 分配菜单对话框 -->
    <el-dialog v-model="menuDialogVisible" title="分配菜单" width="500px" destroy-on-close>
      <div style="margin-bottom:12px;color:#909399;font-size:13px">为角色"{{ currentRole?.name }}"分配可访问的菜单</div>
      <el-tree
        ref="menuTreeRef"
        :data="menuTree"
        show-checkbox
        node-key="id"
        :default-checked-keys="checkedMenuIds"
        :props="{ label: 'name', children: 'children' }"
      />
      <template #footer>
        <el-button @click="menuDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="menuSubmitting" @click="submitMenus">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { roleApi, menuApi } from '../api'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const query = reactive({ page: 1, page_size: 10 })
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const editId = ref(null)
const form = reactive({ name: '', description: '' })
const rules = { name: [{ required: true, message: '请输入角色名称', trigger: 'blur' }] }

// 菜单分配相关
const menuDialogVisible = ref(false)
const menuSubmitting = ref(false)
const menuTreeRef = ref(null)
const menuTree = ref([])
const checkedMenuIds = ref([])
const currentRole = ref(null)

async function loadData() {
  loading.value = true
  try {
    const res = await roleApi.getList(query)
    if (res.data.code === 200) {
      tableData.value = res.data.data.list || res.data.data || []
      total.value = res.data.data.total || tableData.value.length
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

function handleAdd() {
  isEdit.value = false
  editId.value = null
  form.name = ''
  form.description = ''
  dialogVisible.value = true
}

function handleEdit(row) {
  isEdit.value = true
  editId.value = row.id
  form.name = row.name
  form.description = row.description || ''
  dialogVisible.value = true
}

async function handleSubmit() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const res = isEdit.value
      ? await roleApi.update(editId.value, form)
      : await roleApi.create(form)
    if (res.data.code === 200) {
      ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
      dialogVisible.value = false
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { submitting.value = false }
}

async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除角色"${row.name}"？`, '警告', { type: 'error' })
    const res = await roleApi.delete(row.id)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { /* 取消 */ }
}

// 分配菜单 - 加载菜单树和已分配菜单
async function handleAssignMenus(row) {
  currentRole.value = row
  try {
    // 并行加载菜单树和角色已有菜单
    const [menuRes, roleMenuRes] = await Promise.all([
      menuApi.getList(),
      roleApi.getMenus(row.id),
    ])
    if (menuRes.data.code === 200) {
      // 过滤掉隐藏的菜单管理选项（is_hidden=1的菜单不在分配树中显示）
      menuTree.value = filterHiddenMenus(menuRes.data.data || [])
    }
    if (roleMenuRes.data.code === 200) {
      checkedMenuIds.value = roleMenuRes.data.data || []
    }
    menuDialogVisible.value = true
  } catch (e) { console.error(e) }
}

// 过滤隐藏菜单
function filterHiddenMenus(menus) {
  return menus.filter(m => !m.is_hidden).map(m => ({
    ...m,
    children: m.children ? filterHiddenMenus(m.children) : [],
  }))
}

// 提交菜单分配
async function submitMenus() {
  menuSubmitting.value = true
  try {
    // 获取树勾选的菜单ID（包括半选的父节点）
    const checkedIds = menuTreeRef.value.getCheckedKeys()
    const halfCheckedIds = menuTreeRef.value.getHalfCheckedKeys()
    const menuIds = [...checkedIds, ...halfCheckedIds]
    const res = await roleApi.assignMenus(currentRole.value.id, { menu_ids: menuIds })
    if (res.data.code === 200) {
      ElMessage.success('菜单分配成功')
      menuDialogVisible.value = false
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { menuSubmitting.value = false }
}

onMounted(() => loadData())
</script>

<style scoped>
.page-container { display: flex; flex-direction: column; gap: 16px; }
.table-card { border-radius: 8px; }
.card-title { font-size: 16px; font-weight: 600; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
