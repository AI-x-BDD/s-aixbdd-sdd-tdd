import { defineConfig } from '@playwright/test'
import { fileURLToPath } from 'node:url'

const frontend = 'http://127.0.0.1:5194'

export default defineConfig({
  testDir: './e2e/online',
  use: {
    baseURL: frontend,
    browserName: 'chromium',
  },
  webServer: [
    {
      command: 'mvn -B spring-boot:run -Dspring-boot.run.arguments=--server.port=8194',
      cwd: fileURLToPath(new URL('../backend/', import.meta.url)),
      env: {
        SPRING_PROFILES_ACTIVE: 'online',
        SPRING_DATASOURCE_URL: 'jdbc:mysql://127.0.0.1:3309/connect_four_e2e',
        SPRING_DATASOURCE_USERNAME: 'connect_four',
        SPRING_DATASOURCE_PASSWORD: process.env.CONNECT_FOUR_E2E_DB_PASSWORD || 'connect_four_e2e_local',
      },
      url: 'http://127.0.0.1:8194/api/health',
      reuseExistingServer: false,
      timeout: 120_000,
      gracefulShutdown: { signal: 'SIGTERM', timeout: 5_000 },
    },
    {
      command: 'npm run dev -- --mode online-e2e',
      cwd: fileURLToPath(new URL('./', import.meta.url)),
      url: frontend,
      reuseExistingServer: false,
      gracefulShutdown: { signal: 'SIGTERM', timeout: 5_000 },
    },
  ],
})
