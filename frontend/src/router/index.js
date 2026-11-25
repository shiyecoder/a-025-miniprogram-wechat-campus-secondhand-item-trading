/**
 * 路由配置
 * 包含所有后台管理页面的路由定义和导航守卫
 */
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { title: '管理员登录', noAuth: true },
  },
  {
    path: '/',
    component: () => import('../views/Layout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/Dashboard.vue'),
        meta: { title: '系统首页' },
      },
      {
        path: 'users',
        name: 'UserManage',
        component: () => import('../views/UserManage.vue'),
        meta: { title: '用户管理' },
      },
      {
        path: 'goods',
        name: 'GoodsManage',
        component: () => import('../views/GoodsManage.vue'),
        meta: { title: '商品管理' },
      },
      {
        path: 'categories',
        name: 'CategoryManage',
        component: () => import('../views/CategoryManage.vue'),
        meta: { title: '分类管理' },
      },
      {
        path: 'transactions',
        name: 'TransactionManage',
        component: () => import('../views/TransactionManage.vue'),
        meta: { title: '交易管理' },
      },
      {
        path: 'reviews',
        name: 'ReviewManage',
        component: () => import('../views/ReviewManage.vue'),
        meta: { title: '评价管理' },
      },
      {
        path: 'announcements',
        name: 'AnnouncementManage',
        component: () => import('../views/AnnouncementManage.vue'),
        meta: { title: '公告管理' },
      },
      {
        path: 'feedbacks',
        name: 'FeedbackManage',
        component: () => import('../views/FeedbackManage.vue'),
        meta: { title: '反馈管理' },
      },
      {
        path: 'roles',
        name: 'RoleManage',
        component: () => import('../views/RoleManage.vue'),
        meta: { title: '角色管理' },
      },
      {
        path: 'menus',
        name: 'MenuManage',
        component: () => import('../views/MenuManage.vue'),
        meta: { title: '菜单管理' },
      },
      {
        path: 'admins',
        name: 'AdminManage',
        component: () => import('../views/AdminManage.vue'),
        meta: { title: '管理员管理' },
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/Profile.vue'),
        meta: { title: '个人信息' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 导航守卫 - 校验token
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 校园二手交易管理系统` : '校园二手交易管理系统'

  const token = localStorage.getItem('token')
  if (to.meta.noAuth) {
    // 无需登录的页面
    if (token && to.name === 'Login') {
      next({ path: '/' })
    } else {
      next()
    }
  } else {
    // 需要登录的页面
    if (token) {
      next()
    } else {
      next({ path: '/login', query: { redirect: to.fullPath } })
    }
  }
})

export default router
