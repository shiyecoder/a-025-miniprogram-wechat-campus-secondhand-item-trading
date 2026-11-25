<!-- 后台布局组件 - 含侧边栏、顶部栏、内容区 -->
<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-area">
        <div class="logo-icon" style="width:32px;height:32px;border-radius:6px;background:linear-gradient(135deg,#409EFF,#67C23A);display:flex;align-items:center;justify-content:center;color:#fff;font-weight:700;font-size:18px;">易</div>
        <span v-show="!isCollapse" class="logo-text">二手交易管理</span>
      </div>
      <el-scrollbar>
        <el-menu
          :default-active="currentRoute"
          :collapse="isCollapse"
          :collapse-transition="false"
          background-color="#1d2b3a"
          text-color="#bfcbd9"
          active-text-color="#409EFF"
          @select="handleMenuSelect"
        >
          <!-- 首页固定 -->
          <el-menu-item index="/dashboard">
            <el-icon><Odometer /></el-icon>
            <template #title>系统首页</template>
          </el-menu-item>
          <!-- 动态菜单 -->
          <template v-for="menu in filteredMenus" :key="menu.id">
            <!-- 有子菜单 -->
            <el-sub-menu v-if="menu.children && menu.children.length" :index="'sub-' + menu.id">
              <template #title>
                <el-icon><component :is="menu.icon || 'Menu'" /></el-icon>
                <span>{{ menu.name }}</span>
              </template>
              <el-menu-item
                v-for="child in filterHiddenMenus(menu.children)"
                :key="child.id"
                :index="child.path"
              >
                <el-icon><component :is="child.icon || 'Document'" /></el-icon>
                <template #title>{{ child.name }}</template>
              </el-menu-item>
            </el-sub-menu>
            <!-- 无子菜单 -->
            <el-menu-item v-else :index="menu.path">
              <el-icon><component :is="menu.icon || 'Menu'" /></el-icon>
              <template #title>{{ menu.name }}</template>
            </el-menu-item>
          </template>
        </el-menu>
      </el-scrollbar>
    </el-aside>

    <el-container class="layout-main">
      <!-- 顶部栏 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon class="collapse-btn" @click="isCollapse = !isCollapse">
            <Expand v-if="isCollapse" />
            <Fold v-else />
          </el-icon>
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="$route.meta.title && $route.name !== 'Dashboard'">
              {{ $route.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="36" :src="avatarUrl" class="user-avatar">
                <el-icon :size="18"><UserFilled /></el-icon>
              </el-avatar>
              <span class="user-name">{{ adminStore.name }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>个人信息
                </el-dropdown-item>
                <el-dropdown-item command="password">
                  <el-icon><Lock /></el-icon>修改密码
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 内容区 -->
      <el-main class="layout-content">
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAdminStore } from '../store'
import { ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const adminStore = useAdminStore()
const isCollapse = ref(false)

// 当前路由路径
const currentRoute = computed(() => route.path)

// 头像地址（如果有头像，拼成完整URL）
const avatarUrl = computed(() => {
  const avatar = adminStore.avatar
  if (!avatar) return ''
  if (avatar.startsWith('http')) return avatar
  return `/uploads/${avatar}`
})

// 过滤隐藏菜单（is_hidden=1的不显示）+ 过滤掉数据库中的首页菜单（已硬编码）
const filteredMenus = computed(() => {
  return filterHiddenMenus(adminStore.menus).filter(m => m.path !== '/dashboard')
})

// 递归过滤隐藏菜单
function filterHiddenMenus(menus) {
  if (!menus) return []
  return menus.filter(m => !m.is_hidden).map(m => {
    if (m.children && m.children.length) {
      return { ...m, children: filterHiddenMenus(m.children) }
    }
    return m
  })
}

// 菜单点击手动导航（替代router模式，防止白屏）
function handleMenuSelect(index) {
  if (index && index !== route.path) {
    router.push(index)
  }
}

// 下拉菜单命令处理
function handleCommand(command) {
  if (command === 'profile') {
    router.push('/profile')
  } else if (command === 'password') {
    router.push('/profile')
  } else if (command === 'logout') {
    ElMessageBox.confirm('确定要退出登录吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning',
    }).then(() => {
      adminStore.logout()
      router.push('/login')
    }).catch(() => {})
  }
}

// 页面加载时获取管理员信息和菜单
onMounted(async () => {
  if (adminStore.isLoggedIn) {
    await Promise.all([
      adminStore.fetchAdminInfo(),
      adminStore.fetchMenus(),
    ])
  }
})
</script>

<style scoped>
.layout-container {
  height: 100vh;
  width: 100%;
}
.layout-aside {
  background-color: #1d2b3a;
  transition: width 0.3s;
  overflow: hidden;
}
.logo-area {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 10px;
  border-bottom: 1px solid rgba(255,255,255,0.08);
}
.logo-text {
  color: #fff;
  font-size: 16px;
  font-weight: 600;
  white-space: nowrap;
}
.layout-header {
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  padding: 0 20px;
  height: 60px;
  z-index: 10;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}
.collapse-btn {
  font-size: 20px;
  cursor: pointer;
  color: #333;
}
.collapse-btn:hover {
  color: #409EFF;
}
.header-right {
  display: flex;
  align-items: center;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 6px;
  transition: background 0.2s;
}
.user-info:hover {
  background: #f5f7fa;
}
.user-name {
  font-size: 14px;
  color: #333;
}
.layout-content {
  background: #f0f2f5;
  padding: 20px;
  overflow-y: auto;
}
/* el-menu样式微调 */
:deep(.el-menu) {
  border-right: none;
}
:deep(.el-menu-item.is-active) {
  background-color: rgba(64, 158, 255, 0.15) !important;
}
</style>
