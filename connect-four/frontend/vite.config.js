import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'

const portByMode = new Map([
  ['e2e', { frontend: 5192, backend: 8192 }],
  ['online', { frontend: 5193, backend: 8193 }],
  ['online-e2e', { frontend: 5194, backend: 8194 }],
])

export default defineConfig(({ mode }) => {
  const { frontend, backend } = portByMode.get(mode) ?? { frontend: 5191, backend: 8191 }
  return {
    plugins: [vue()],
    server: {
      host: '127.0.0.1',
      port: frontend,
      strictPort: true,
      proxy: {
        '/api': `http://127.0.0.1:${backend}`,
      },
    },
  }
})
