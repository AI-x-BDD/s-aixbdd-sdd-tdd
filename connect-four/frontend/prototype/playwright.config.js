import local from '../playwright.config.js'
import online from '../playwright.online.config.js'
import { fileURLToPath } from 'node:url'

// 舊指令也要執行正式測試，包括移入 e2e 的原型案例。
const source = process.env.ARENA_ONLINE ? online : local
const cwd = fileURLToPath(new URL('../', import.meta.url))
export default {
  ...source,
  testDir: cwd + source.testDir,
  outputDir: cwd + (process.env.ARENA_ONLINE ? 'test-results/arena-online' : 'test-results/arena'),
  webServer: source.webServer.map(server => ({ cwd, ...server })),
}
