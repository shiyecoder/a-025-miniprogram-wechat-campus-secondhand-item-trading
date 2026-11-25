<!-- 个人信息页面 - 修改个人信息、头像、密码 -->
<template>
  <div class="page-container">
    <el-row :gutter="20">
      <!-- 左侧：个人信息 -->
      <el-col :span="14">
        <el-card shadow="never" class="info-card">
          <template #header><span class="card-title">个人信息</span></template>
          <el-form ref="infoRef" :model="infoForm" :rules="infoRules" label-width="80px">
            <el-form-item label="用户名">
              <el-input :value="adminStore.adminInfo.username" disabled />
            </el-form-item>
            <el-form-item label="姓名" prop="name">
              <el-input v-model="infoForm.name" placeholder="请输入姓名" />
            </el-form-item>
            <el-form-item label="头像">
              <div style="display:flex;align-items:center;gap:16px;">
                <el-avatar :size="72" :src="avatarPreview">
                  <el-icon :size="30"><UserFilled /></el-icon>
                </el-avatar>
                <el-upload
                  :action="'/api/upload'"
                  :headers="uploadHeaders"
                  :show-file-list="false"
                  :on-success="handleAvatarSuccess"
                  :before-upload="beforeAvatarUpload"
                  accept="image/*"
                >
                  <el-button type="primary" size="small">更换头像</el-button>
                </el-upload>
              </div>
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="infoSaving" @click="saveInfo">保存信息</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>

      <!-- 右侧：修改密码 -->
      <el-col :span="10">
        <el-card shadow="never" class="info-card">
          <template #header><span class="card-title">修改密码</span></template>
          <el-form ref="pwdRef" :model="pwdForm" :rules="pwdRules" label-width="90px">
            <el-form-item label="旧密码" prop="old_password">
              <el-input v-model="pwdForm.old_password" type="password" placeholder="请输入旧密码" show-password />
            </el-form-item>
            <el-form-item label="新密码" prop="new_password">
              <el-input v-model="pwdForm.new_password" type="password" placeholder="请输入新密码" show-password />
            </el-form-item>
            <el-form-item label="确认密码" prop="confirm_password">
              <el-input v-model="pwdForm.confirm_password" type="password" placeholder="再次输入新密码" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" :loading="pwdSaving" @click="savePassword">修改密码</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { useAdminStore } from '../store'
import { authApi } from '../api'

const adminStore = useAdminStore()
const infoRef = ref(null)
const pwdRef = ref(null)
const infoSaving = ref(false)
const pwdSaving = ref(false)

// 上传请求头
const uploadHeaders = computed(() => ({
  Authorization: 'Bearer ' + (localStorage.getItem('token') || ''),
}))

// 个人信息表单
const infoForm = reactive({
  name: '',
  avatar: '',
})

const infoRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
}

// 头像预览
const avatarPreview = computed(() => {
  if (infoForm.avatar) {
    if (infoForm.avatar.startsWith('http')) return infoForm.avatar
    return '/uploads/' + infoForm.avatar
  }
  return ''
})

// 密码表单
const pwdForm = reactive({
  old_password: '',
  new_password: '',
  confirm_password: '',
})

const pwdRules = {
  old_password: [{ required: true, message: '请输入旧密码', trigger: 'blur' }],
  new_password: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' },
  ],
  confirm_password: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== pwdForm.new_password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur',
    },
  ],
}

// 头像上传成功
function handleAvatarSuccess(response) {
  if (response.code === 200) {
    infoForm.avatar = response.data.path
    ElMessage.success('头像上传成功')
  } else {
    ElMessage.error(response.msg || '上传失败')
  }
}

// 头像上传前校验
function beforeAvatarUpload(file) {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImage) { ElMessage.error('只能上传图片'); return false }
  if (!isLt2M) { ElMessage.error('图片不能超过2MB'); return false }
  return true
}

// 保存个人信息
async function saveInfo() {
  const valid = await infoRef.value.validate().catch(() => false)
  if (!valid) return
  infoSaving.value = true
  try {
    const res = await authApi.updateProfile(infoForm)
    if (res.data.code === 200) {
      ElMessage.success('保存成功')
      // 更新store中的信息，头像同步到顶部
      adminStore.setAdminInfo({ ...adminStore.adminInfo, ...infoForm })
    } else {
      ElMessage.error(res.data.msg)
    }
  } catch (e) { console.error(e) }
  finally { infoSaving.value = false }
}

// 修改密码
async function savePassword() {
  const valid = await pwdRef.value.validate().catch(() => false)
  if (!valid) return
  pwdSaving.value = true
  try {
    const res = await authApi.changePassword({
      old_password: pwdForm.old_password,
      new_password: pwdForm.new_password,
    })
    if (res.data.code === 200) {
      ElMessage.success('密码修改成功')
      pwdForm.old_password = ''
      pwdForm.new_password = ''
      pwdForm.confirm_password = ''
    } else {
      ElMessage.error(res.data.msg)
    }
  } catch (e) { console.error(e) }
  finally { pwdSaving.value = false }
}

// 初始化表单数据
onMounted(() => {
  infoForm.name = adminStore.adminInfo.name || ''
  infoForm.avatar = adminStore.adminInfo.avatar || ''
})
</script>

<style scoped>
.page-container { display: flex; flex-direction: column; gap: 16px; }
.info-card { border-radius: 8px; }
.card-title { font-size: 16px; font-weight: 600; }
</style>
