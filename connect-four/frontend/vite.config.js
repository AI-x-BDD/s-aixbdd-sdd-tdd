import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

export default defineConfig(({ mode }) => {
  const e2e = mode === 'e2e'
  return {
    plugins: [vue()],
    server: {
      host: '127.0.0.1',
      port: e2e ? 5192 : 5191,
      strictPort: true,
      proxy: {
        '/api': e2e ? 'http://127.0.0.1:8192' : 'http://127.0.0.1:8191',
      },
    },
  }
})
