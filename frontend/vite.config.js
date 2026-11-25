import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// Vite配置
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5178, // 前端端口
    proxy: {
      // 代理后端接口
      '/api': {
        target: 'http://localhost:8084',
        changeOrigin: true
      },
      // 代理上传文件访问
      '/uploads': {
        target: 'http://localhost:8084',
        changeOrigin: true
      }
    }
  }
})
