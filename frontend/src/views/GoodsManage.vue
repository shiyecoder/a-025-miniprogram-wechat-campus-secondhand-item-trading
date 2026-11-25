<!-- 商品管理页面 - 商品列表、搜索、审核、编辑、删除 -->
<template>
  <div class="page-container">
    <!-- 搜索栏 -->
    <el-card shadow="never" class="search-card">
      <el-form :model="query" inline>
        <el-form-item label="关键词">
          <el-input v-model="query.keyword" placeholder="商品标题" clearable style="width:180px" @keyup.enter="loadData" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="query.category_id" placeholder="全部分类" clearable style="width:150px">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="query.status" placeholder="全部" clearable style="width:120px">
            <el-option label="在售" :value="1" />
            <el-option label="已下架" :value="0" />
            <el-option label="已售出" :value="2" />
            <el-option label="待审核" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadData">搜索</el-button>
          <el-button @click="resetQuery">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 表格 -->
    <el-card shadow="never" class="table-card">
      <div style="margin-bottom:16px">
        <el-button type="primary" @click="handleAdd">新增商品</el-button>
      </div>
      <el-table :data="tableData" v-loading="loading" stripe border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="图片" width="80">
          <template #default="{ row }">
            <el-image v-if="row.images" :src="'/uploads/' + row.images.split(',')[0]" fit="cover" style="width:50px;height:50px;border-radius:4px" :preview-src-list="row.images.split(',').map(i => '/uploads/' + i)" />
            <span v-else>无</span>
          </template>
        </el-table-column>
        <el-table-column prop="title" label="商品标题" min-width="150" show-overflow-tooltip />
        <el-table-column prop="price" label="价格" width="90">
          <template #default="{ row }">¥{{ row.price }}</template>
        </el-table-column>
        <el-table-column prop="category_name" label="分类" width="100" />
        <el-table-column prop="user_nickname" label="发布者" width="100" />
        <el-table-column prop="view_count" label="浏览量" width="80" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag v-if="row.status === 1" type="success">在售</el-tag>
            <el-tag v-else-if="row.status === 0" type="info">已下架</el-tag>
            <el-tag v-else-if="row.status === 2" type="warning">已售出</el-tag>
            <el-tag v-else-if="row.status === 3" type="danger">待审核</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" width="170">
          <template #default="{ row }">{{ $formatTime(row.create_time) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="handleView(row)">详情</el-button>
            <el-button type="warning" size="small" @click="handleEdit(row)">编辑</el-button>
            <el-button v-if="row.status === 3" type="success" size="small" @click="handleStatus(row, 1)">通过</el-button>
            <el-button v-if="row.status === 1" type="info" size="small" @click="handleStatus(row, 0)">下架</el-button>
            <el-button type="danger" size="small" plain @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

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

    <!-- 新增/编辑对话框 -->
    <el-dialog v-model="editVisible" :title="isEdit ? '编辑商品' : '新增商品'" width="650px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" :rules="editRules" label-width="90px">
        <el-form-item label="商品标题" prop="title">
          <el-input v-model="editForm.title" placeholder="请输入商品标题" maxlength="100" />
        </el-form-item>
        <el-form-item label="分类" prop="category_id">
          <el-select v-model="editForm.category_id" placeholder="请选择分类" style="width:100%">
            <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="售价" prop="price">
              <el-input-number v-model="editForm.price" :min="0" :precision="2" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="原价">
              <el-input-number v-model="editForm.original_price" :min="0" :precision="2" style="width:100%" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="交易方式">
          <el-select v-model="editForm.trade_type" placeholder="请选择" clearable style="width:100%">
            <el-option label="面交" value="面交" />
            <el-option label="邮寄" value="邮寄" />
            <el-option label="均可" value="均可" />
          </el-select>
        </el-form-item>
        <el-form-item label="交易地点">
          <el-input v-model="editForm.trade_location" placeholder="请输入交易地点" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="editForm.status" style="width:100%">
            <el-option label="在售" :value="1" />
            <el-option label="已下架" :value="0" />
            <el-option label="已售出" :value="2" />
            <el-option label="待审核" :value="3" />
          </el-select>
        </el-form-item>
        <el-form-item label="详情描述" prop="content">
          <el-input v-model="editForm.content" type="textarea" :rows="4" placeholder="请输入商品描述" />
        </el-form-item>
        <el-form-item label="商品图片">
          <ImageUpload v-model="editForm.images" :limit="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog v-model="detailVisible" title="商品详情" width="700px" destroy-on-close>
      <el-descriptions v-if="currentGoods" :column="2" border>
        <el-descriptions-item label="ID">{{ currentGoods.id }}</el-descriptions-item>
        <el-descriptions-item label="标题">{{ currentGoods.title }}</el-descriptions-item>
        <el-descriptions-item label="价格">¥{{ currentGoods.price }}</el-descriptions-item>
        <el-descriptions-item label="分类">{{ currentGoods.category_name }}</el-descriptions-item>
        <el-descriptions-item label="发布者">{{ currentGoods.user_nickname }}</el-descriptions-item>
        <el-descriptions-item label="浏览量">{{ currentGoods.view_count }}</el-descriptions-item>
        <el-descriptions-item label="交易方式">{{ currentGoods.trade_type || '-' }}</el-descriptions-item>
        <el-descriptions-item label="交易地点">{{ currentGoods.trade_location || '-' }}</el-descriptions-item>
        <el-descriptions-item label="发布时间" :span="2">{{ $formatTime(currentGoods.create_time) }}</el-descriptions-item>
        <el-descriptions-item label="详情描述" :span="2">{{ currentGoods.content || '-' }}</el-descriptions-item>
        <el-descriptions-item label="商品图片" :span="2">
          <div v-if="currentGoods.images" style="display:flex;gap:8px;flex-wrap:wrap">
            <el-image v-for="(img, idx) in currentGoods.images.split(',')" :key="idx"
              :src="'/uploads/' + img" fit="cover" style="width:100px;height:100px;border-radius:6px"
              :preview-src-list="currentGoods.images.split(',').map(i => '/uploads/' + i)" />
          </div>
          <span v-else>无图片</span>
        </el-descriptions-item>
      </el-descriptions>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { goodsApi, categoryApi } from '../api'
import ImageUpload from '../components/ImageUpload.vue'

const loading = ref(false)
const tableData = ref([])
const total = ref(0)
const categories = ref([])
const detailVisible = ref(false)
const currentGoods = ref(null)

// 新增/编辑
const editVisible = ref(false)
const isEdit = ref(false)
const submitLoading = ref(false)
const editFormRef = ref(null)
const editForm = reactive({
  id: null, title: '', category_id: '', price: 0, original_price: 0,
  trade_type: '', trade_location: '', status: 1, content: '', images: '',
})
const editRules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }],
  content: [{ required: true, message: '请输入描述', trigger: 'blur' }],
}

const query = reactive({
  keyword: '',
  category_id: '',
  status: '',
  page: 1,
  page_size: 10,
})

// 加载商品列表
async function loadData() {
  loading.value = true
  try {
    const params = { ...query }
    Object.keys(params).forEach(k => { if (params[k] === '' || params[k] === null) delete params[k] })
    const res = await goodsApi.getList(params)
    if (res.data.code === 200) {
      tableData.value = res.data.data.list || []
      total.value = res.data.data.total || 0
    }
  } catch (e) { console.error(e) }
  finally { loading.value = false }
}

// 加载分类列表
async function loadCategories() {
  try {
    const res = await categoryApi.getList({ mode: 'flat' })
    if (res.data.code === 200) {
      categories.value = res.data.data || []
    }
  } catch (e) { console.error(e) }
}

function resetQuery() {
  query.keyword = ''
  query.category_id = ''
  query.status = ''
  query.page = 1
  loadData()
}

// 新增
function handleAdd() {
  isEdit.value = false
  Object.assign(editForm, { id: null, title: '', category_id: '', price: 0, original_price: 0, trade_type: '', trade_location: '', status: 1, content: '', images: '' })
  editVisible.value = true
}

// 编辑
async function handleEdit(row) {
  isEdit.value = true
  try {
    const res = await goodsApi.getDetail(row.id)
    if (res.data.code === 200) {
      const d = res.data.data
      Object.assign(editForm, { id: d.id, title: d.title, category_id: d.category_id, price: d.price, original_price: d.original_price || 0, trade_type: d.trade_type || '', trade_location: d.trade_location || '', status: d.status, content: d.content || '', images: d.images || '' })
      editVisible.value = true
    }
  } catch (e) { console.error(e) }
}

// 提交新增/编辑
async function handleSubmit() {
  if (!editFormRef.value) return
  await editFormRef.value.validate()
  submitLoading.value = true
  try {
    const data = { ...editForm }
    delete data.id
    const res = isEdit.value
      ? await goodsApi.update(editForm.id, data)
      : await goodsApi.create(data)
    if (res.data.code === 200) {
      ElMessage.success(isEdit.value ? '编辑成功' : '新增成功')
      editVisible.value = false
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { console.error(e) }
  finally { submitLoading.value = false }
}

// 查看详情
async function handleView(row) {
  try {
    const res = await goodsApi.getDetail(row.id)
    if (res.data.code === 200) {
      currentGoods.value = res.data.data
      detailVisible.value = true
    }
  } catch (e) { console.error(e) }
}

// 更新状态
async function handleStatus(row, status) {
  const msg = status === 1 ? '确认通过该商品审核？' : '确认下架该商品？'
  try {
    await ElMessageBox.confirm(msg, '提示', { type: 'warning' })
    const res = await goodsApi.updateStatus(row.id, { status })
    if (res.data.code === 200) {
      ElMessage.success('操作成功')
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { /* 取消 */ }
}

// 删除
async function handleDelete(row) {
  try {
    await ElMessageBox.confirm(`确认删除商品"${row.title}"？`, '警告', { type: 'error' })
    const res = await goodsApi.delete(row.id)
    if (res.data.code === 200) {
      ElMessage.success('删除成功')
      loadData()
    } else { ElMessage.error(res.data.msg) }
  } catch (e) { /* 取消 */ }
}

onMounted(() => {
  loadData()
  loadCategories()
})
</script>

<style scoped>
.page-container { display: flex; flex-direction: column; gap: 16px; }
.search-card { border-radius: 8px; }
.table-card { border-radius: 8px; }
.pagination-wrap { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>
