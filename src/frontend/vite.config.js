import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vitejs.dev/config/
export default defineConfig({
  // 配置Vue插件
  plugins: [vue()],
  
  // 路径别名配置（简化导入路径）
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')  // 将@指向src目录
    }
  },
  
  // 开发服务器配置
  server: {
    port: 5173,  // 开发服务器端口（默认5173）
    open: true,  // 启动时自动打开浏览器
    // 跨域代理配置（解决开发环境API跨域问题）
    proxy: {
      '/api': {
        target: 'http://localhost:5000',  // 后端API地址
        changeOrigin: true,  // 允许跨域
        rewrite: (path) => path.replace(/^\/api/, '')  // 去除URL中的/api前缀
      }
    }
  },
  
  // 构建配置
  build: {
    outDir: 'dist',  // 构建输出目录
    assetsDir: 'assets',  // 静态资源目录
    sourcemap: false,  // 生产环境不生成sourcemap
    rollupOptions: {
      // 确保外部化处理那些你不想打包进库的依赖
      external: [],
      // 自定义输出文件名
      output: {
        chunkFileNames: 'js/[name]-[hash].js',
        entryFileNames: 'js/[name]-[hash].js',
        assetFileNames: '[ext]/[name]-[hash].[ext]'
      }
    }
  }
})
