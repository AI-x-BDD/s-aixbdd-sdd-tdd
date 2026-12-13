import { defineConfig } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const frontend = 'http://127.0.0.1:5192'

export default defineConfig({
  testDir: './e2e',
  testIgnore: '**/e2e/online/**',
  use: {
    baseURL: frontend,
    browserName: 'chromium',
  },
  webServer: [
    {
      command: 'mvn -B spring-boot:run -Dspring-boot.run.arguments=--server.port=8192',
      cwd: fileURLToPath(new URL('../backend/', import.meta.url)),
      url: 'http://127.0.0.1:8192/api/health',
      reuseExistingServer: false,
      timeout: 120_000,
    },
    {
      command: 'npm run dev -- --mode e2e',
      url: frontend,
      reuseExistingServer: false,
    },
  ],
})
