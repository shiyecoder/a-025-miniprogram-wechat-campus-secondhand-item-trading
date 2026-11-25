<!-- 图片上传组件 - 支持单张/多张上传和预览 -->
<template>
  <div class="image-upload">
    <el-upload
      :action="uploadUrl"
      :headers="headers"
      :file-list="fileList"
      :limit="limit"
      :on-success="handleSuccess"
      :on-remove="handleRemove"
      :on-exceed="handleExceed"
      :before-upload="beforeUpload"
      list-type="picture-card"
      accept="image/*"
    >
      <el-icon><Plus /></el-icon>
      <template #tip>
        <div class="upload-tip">支持jpg/png格式，单张不超过5MB，最多{{ limit }}张</div>
      </template>
    </el-upload>
    <!-- 图片预览对话框 -->
    <el-dialog v-model="previewVisible" title="图片预览" width="600px" append-to-body>
      <img :src="previewUrl" style="width:100%;" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'

const props = defineProps({
  // 已有图片列表（逗号分隔的路径字符串或数组）
  modelValue: { type: [String, Array], default: '' },
  // 最大上传数量
  limit: { type: Number, default: 5 },
})

const emit = defineEmits(['update:modelValue'])

const uploadUrl = '/api/upload'
const headers = computed(() => ({
  Authorization: 'Bearer ' + (localStorage.getItem('token') || ''),
}))

const previewVisible = ref(false)
const previewUrl = ref('')

// 文件列表
const fileList = ref([])

// 将传入的值转为fileList格式
function parseModelValue(val) {
  if (!val) return []
  let arr = []
  if (typeof val === 'string') {
    arr = val.split(',').filter(Boolean)
  } else if (Array.isArray(val)) {
    arr = val.filter(Boolean)
  }
  return arr.map((url, index) => ({
    name: 'image-' + index,
    url: url.startsWith('http') ? url : (url.startsWith('/uploads/') ? url : '/uploads/' + url),
    path: url.replace(/^\/uploads\//, ''),
  }))
}

// 监听外部值变化
watch(() => props.modelValue, (val) => {
  fileList.value = parseModelValue(val)
}, { immediate: true })

// 上传成功
function handleSuccess(response, file, uploadFiles) {
  if (response.code === 200) {
    file.path = response.data.path || (response.data.url && response.data.url.replace(/^\/uploads\//, ''))
    fileList.value = uploadFiles
    emitUpdate()
  } else {
    ElMessage.error(response.msg || '上传失败')
  }
}

// 删除文件
function handleRemove(file, uploadFiles) {
  fileList.value = uploadFiles
  emitUpdate()
}

// 超出限制
function handleExceed() {
  ElMessage.warning(`最多上传${props.limit}张图片`)
}

// 上传前校验
function beforeUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5
  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过5MB')
    return false
  }
  return true
}

// 发出更新事件
function emitUpdate() {
  const paths = fileList.value
    .map(f => f.path || (f.response && f.response.data && f.response.data.path))
    .filter(Boolean)
  emit('update:modelValue', paths.join(','))
}
</script>

<style scoped>
.image-upload {
  width: 100%;
}
.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>
