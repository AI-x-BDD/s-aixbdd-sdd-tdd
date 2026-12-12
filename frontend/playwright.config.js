import { defineConfig, devices } from '@playwright/test'
import { E2E_DATABASE_URL } from './e2e/global-setup.js'

// E2E：真的瀏覽器 → Vite dev server → 真的 FastAPI → 真的 MySQL（pvp1a2b_e2e 資料庫）
const BACKEND_PORT = 8010
const FRONTEND_PORT = 5180

export default defineConfig({
  testDir: './e2e',
  globalSetup: './e2e/global-setup.js',
  fullyParallel: true,
  timeout: 30_000,
  expect: { timeout: 5_000 },
  reporter: 'list',
  use: {
    baseURL: `http://127.0.0.1:${FRONTEND_PORT}`,
    trace: 'retain-on-failure',
  },
  // 無限循環的背景動畫在無頭瀏覽器（軟體繪圖）下，8 個以上的分頁會讓整輪慢 2～3 倍。
  // 所以一般測試用「減少動態」；另開 motion 專案在動畫全開時檢查主要路徑仍能操作。
  // 技能測試要觀察動畫，所以只在 motion 專案執行；只有 FE-13（減少動態時的靜態提示）在 chromium 專案執行。
  // 過場測試同理：只有 entrance.spec.js 的 FE-14（減少動態時三段動畫都不播放）在 chromium 專案執行。
  projects: [
    {
      name: 'chromium',
      grepInvert: [/skills\.spec\.js (?!.*FE-13\b)/, /entrance\.spec\.js (?!.*FE-14\b)/],
      use: { ...devices['Desktop Chrome'], reducedMotion: 'reduce' },
    },
    {
      name: 'motion',
      testMatch: /(full-game|chat-drawer|skills|entrance)\.spec\.js/,
      grepInvert: [/skills\.spec\.js .*FE-13\b/, /entrance\.spec\.js .*FE-14\b/],
      workers: 2, // 同時最多 4 個動畫全開的分頁；再多會過載，量不準 1 秒內出現的動畫
      use: { ...devices['Desktop Chrome'], reducedMotion: 'no-preference' },
    },
  ],
  webServer: [
    {
      name: 'backend',
      command: `uv run uvicorn pvp1a2b_backend.main:app --host 127.0.0.1 --port ${BACKEND_PORT}`,
      cwd: '../backend',
      url: `http://127.0.0.1:${BACKEND_PORT}/docs`,
      env: {
        DATABASE_URL: E2E_DATABASE_URL,
      },
      reuseExistingServer: false,
    },
    {
      name: 'frontend',
      command: `npx vite --host 127.0.0.1 --port ${FRONTEND_PORT} --strictPort`,
      url: `http://127.0.0.1:${FRONTEND_PORT}`,
      env: { BACKEND_URL: `http://127.0.0.1:${BACKEND_PORT}` },
      reuseExistingServer: false,
    },
  ],
})
