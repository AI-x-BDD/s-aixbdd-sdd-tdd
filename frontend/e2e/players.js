// 測試用的玩家：各自一個瀏覽器 context，等於兩台不同的裝置
import { expect, test } from '@playwright/test'

// newPlayer 開的 context 不會自動關閉，各測試檔用 afterEach 呼叫 closePlayers
const opened = []

export async function closePlayers() {
  await Promise.all(opened.splice(0).map((context) => context.close()))
}

export async function newPlayer(browser, nickname) {
  const context = await browser.newContext()
  opened.push(context)
  const page = await context.newPage()
  await page.goto('/')
  await page.getByLabel('暱稱').fill(nickname)
  await page.getByRole('button', { name: '進入平臺' }).click()
  return page
}

export async function enterCode(page, code) {
  await page.getByLabel('配對碼').fill(code)
  await page.getByRole('button', { name: '配對' }).click()
}

export async function setSecretAndReady(page, secret) {
  await page.getByLabel('秘密答案').fill(secret)
  await page.getByRole('button', { name: '設定答案' }).click()
  await expect(page.getByText(`你的答案：${secret}`)).toBeVisible()
  await page.getByRole('button', { name: '準備' }).click()
}

export async function guess(page, number) {
  await page.getByLabel('猜測').fill(number)
  await page.getByRole('button', { name: '送出猜測' }).click()
}

// 每個測試用不同配對碼，避免平行執行時互相配對：千位數是 worker 編號，後三位是該 worker 的流水號。
// 不同專案的 worker 各自從 1 開始數，所以 motion 專案另用 5000 起跳，不會配到其他專案留下的等待房間
let seq = 0
export function uniqueCode() {
  seq += 1
  const worker = Number(process.env.TEST_PARALLEL_INDEX ?? 0)
  const base = test.info().project.name === 'motion' ? 5000 : 0
  return String(base + worker * 1000 + seq).padStart(4, '0')
}
