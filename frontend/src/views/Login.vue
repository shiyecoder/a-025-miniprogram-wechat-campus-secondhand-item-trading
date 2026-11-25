<!-- 管理员登录页 -->
<template>
  <div class="login-wrapper">
    <!-- 左侧品牌区域 -->
    <div class="login-brand">
      <div class="brand-content">
        <div class="brand-icon">
          <svg viewBox="0 0 100 100" width="72" height="72">
            <defs>
              <linearGradient id="gd1" x1="0%" y1="0%" x2="100%" y2="100%">
                <stop offset="0%" style="stop-color:#60a5fa" />
                <stop offset="100%" style="stop-color:#38bdf8" />
              </linearGradient>
            </defs>
            <circle cx="50" cy="50" r="46" fill="none" stroke="url(#gd1)" stroke-width="3"/>
            <path d="M30 58 L42 42 L58 54 L72 36" fill="none" stroke="url(#gd1)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="30" cy="58" r="4" fill="#60a5fa"/>
            <circle cx="42" cy="42" r="4" fill="#60a5fa"/>
            <circle cx="58" cy="54" r="4" fill="#38bdf8"/>
            <circle cx="72" cy="36" r="4" fill="#38bdf8"/>
          </svg>
        </div>
        <h1 class="brand-title">校园二手物品交易</h1>
        <p class="brand-desc">后台管理系统</p>
        <div class="brand-features">
          <div class="feature-item">
            <el-icon :size="18"><Monitor /></el-icon>
            <span>数据可视化仪表盘</span>
          </div>
          <div class="feature-item">
            <el-icon :size="18"><User /></el-icon>
            <span>用户与商品全流程管理</span>
          </div>
          <div class="feature-item">
            <el-icon :size="18"><DataAnalysis /></el-icon>
            <span>交易数据实时统计</span>
          </div>
        </div>
      </div>
      <!-- 装饰浮动元素 -->
      <div class="float-shape s1"></div>
      <div class="float-shape s2"></div>
      <div class="float-shape s3"></div>
    </div>

    <!-- 右侧登录区域 -->
    <div class="login-panel">
      <div class="login-card">
        <div class="login-header">
          <h2 class="login-title">管理员登录</h2>
          <p class="login-subtitle">请使用管理员账号登录系统</p>
        </div>
        <el-form ref="formRef" :model="form" :rules="rules" class="login-form" @keyup.enter="handleLogin">
          <el-form-item prop="username">
            <el-input v-model="form.username" placeholder="请输入管理员账号" size="large" prefix-icon="User" />
          </el-form-item>
          <el-form-item prop="password">
            <el-input v-model="form.password" type="password" placeholder="请输入密码" size="large" prefix-icon="Lock" show-password />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="large" :loading="loading" class="login-btn" @click="handleLogin">
              登 录
            </el-button>
          </el-form-item>
        </el-form>
        <div class="login-footer">
          <span>默认账号: admin / 123456</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Monitor, User, DataAnalysis } from '@element-plus/icons-vue'
import { useAdminStore } from '../store'
import { authApi } from '../api'

const router = useRouter()
const route = useRoute()
const adminStore = useAdminStore()
const formRef = ref(null)
const loading = ref(false)

const form = reactive({
  username: '',
  password: '',
})

const rules = {
  username: [{ required: true, message: '请输入管理员账号', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
}

// 登录处理
async function handleLogin() {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  loading.value = true
  try {
    const res = await authApi.login(form)
    if (res.data.code === 200) {
      adminStore.setToken(res.data.data.token)
      adminStore.setAdminInfo(res.data.data.admin)
      ElMessage.success('登录成功')
      // 跳转到之前的页面或首页
      const redirect = route.query.redirect || '/'
      router.push(redirect)
    } else {
      ElMessage.error(res.data.msg || '登录失败')
    }
  } catch (e) {
    ElMessage.error('登录失败，请检查网络')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-wrapper {
  width: 100%;
  height: 100vh;
  display: flex;
  overflow: hidden;
}

/* ===== 左侧品牌区域 ===== */
.login-brand {
  flex: 1;
  background: linear-gradient(135deg, #0f1923 0%, #1a2f42 40%, #1e3a52 70%, #1d3148 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}
/* 装饰网格背景 */
.login-brand::before {
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(circle at 20% 30%, rgba(56, 189, 248, 0.08) 0%, transparent 50%),
    radial-gradient(circle at 80% 70%, rgba(96, 165, 250, 0.06) 0%, transparent 50%);
}
.login-brand::after {
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(rgba(255,255,255,0.02) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.02) 1px, transparent 1px);
  background-size: 60px 60px;
}

.brand-content {
  position: relative;
  z-index: 2;
  text-align: center;
  color: #fff;
  padding: 40px;
}
.brand-icon {
  margin-bottom: 28px;
  filter: drop-shadow(0 4px 20px rgba(96, 165, 250, 0.3));
}
.brand-title {
  font-size: 32px;
  font-weight: 700;
  letter-spacing: 2px;
  margin-bottom: 10px;
  background: linear-gradient(135deg, #e2e8f0, #94a3b8);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.brand-desc {
  font-size: 16px;
  color: rgba(148, 163, 184, 0.8);
  margin-bottom: 48px;
  letter-spacing: 4px;
}
.brand-features {
  display: flex;
  flex-direction: column;
  gap: 18px;
  align-items: flex-start;
  margin: 0 auto;
  width: fit-content;
}
.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  color: rgba(203, 213, 225, 0.7);
  font-size: 14px;
}
.feature-item .el-icon {
  color: rgba(96, 165, 250, 0.7);
}

/* 浮动装饰 */
.float-shape {
  position: absolute;
  border-radius: 50%;
  z-index: 1;
}
.float-shape.s1 {
  width: 300px;
  height: 300px;
  border: 1px solid rgba(96, 165, 250, 0.08);
  top: -80px;
  left: -60px;
  animation: floatA 20s ease-in-out infinite;
}
.float-shape.s2 {
  width: 200px;
  height: 200px;
  background: radial-gradient(circle, rgba(56, 189, 248, 0.05), transparent 70%);
  bottom: 60px;
  right: -40px;
  animation: floatB 25s ease-in-out infinite;
}
.float-shape.s3 {
  width: 120px;
  height: 120px;
  border: 1px solid rgba(96, 165, 250, 0.06);
  top: 60%;
  left: 20%;
  animation: floatA 18s ease-in-out infinite reverse;
}

@keyframes floatA {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(15px, -20px) rotate(5deg); }
  50% { transform: translate(-10px, 15px) rotate(-3deg); }
  75% { transform: translate(20px, 10px) rotate(4deg); }
}
@keyframes floatB {
  0%, 100% { transform: translate(0, 0) scale(1); }
  33% { transform: translate(-15px, 10px) scale(1.05); }
  66% { transform: translate(10px, -15px) scale(0.95); }
}

/* ===== 右侧登录面板 ===== */
.login-panel {
  width: 480px;
  min-width: 420px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #f8fafc;
  position: relative;
}
.login-panel::before {
  content: '';
  position: absolute;
  left: 0;
  top: 10%;
  bottom: 10%;
  width: 1px;
  background: linear-gradient(transparent, rgba(148, 163, 184, 0.2), transparent);
}

.login-card {
  width: 360px;
  padding: 20px 0;
}
.login-header {
  margin-bottom: 40px;
}
.login-title {
  font-size: 26px;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 8px;
}
.login-subtitle {
  font-size: 14px;
  color: #94a3b8;
}
.login-form {
  width: 100%;
}
.login-form :deep(.el-input__wrapper) {
  border-radius: 10px;
  box-shadow: 0 0 0 1px #e2e8f0 inset;
  padding: 4px 12px;
  transition: all 0.3s;
}
.login-form :deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px #94a3b8 inset;
}
.login-form :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px #3b82f6 inset;
}
.login-btn {
  width: 100%;
  height: 46px;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 6px;
  border-radius: 10px;
  background: linear-gradient(135deg, #3b82f6, #2563eb);
  border: none;
  box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
  transition: all 0.3s;
}
.login-btn:hover {
  background: linear-gradient(135deg, #60a5fa, #3b82f6);
  box-shadow: 0 6px 20px rgba(59, 130, 246, 0.45);
  transform: translateY(-1px);
}
.login-footer {
  text-align: center;
  margin-top: 28px;
  color: #cbd5e1;
  font-size: 12px;
}

/* 响应式 */
@media (max-width: 960px) {
  .login-brand { display: none; }
  .login-panel {
    width: 100%;
    min-width: unset;
    background: linear-gradient(135deg, #0f1923 0%, #1a2f42 40%, #1e3a52 100%);
  }
  .login-panel::before { display: none; }
  .login-card {
    background: rgba(255,255,255,0.95);
    padding: 48px 36px;
    border-radius: 16px;
    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
  }
}
</style>
