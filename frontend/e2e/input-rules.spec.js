// 格式錯誤與狀態限制的提示（FR-003、FR-007、FR-011～FR-014、NFR-002）
import { expect, test } from '@playwright/test'
import { closePlayers, enterCode, guess, newPlayer, setSecretAndReady, uniqueCode } from './players.js'

test.afterEach(closePlayers)

async function twoInRoom(browser) {
  const code = uniqueCode()
  const ming = await newPlayer(browser, '小明')
  await enterCode(ming, code)
  const hua = await newPlayer(browser, '小華')
  await enterCode(hua, code)
  await expect(ming.getByTestId('players')).toContainText('小華')
  return { ming, hua }
}

async function playing(browser) {
  const { ming, hua } = await twoInRoom(browser)
  await setSecretAndReady(ming, '5079')
  await setSecretAndReady(hua, '0371')
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()
  const firstName = await ming.getByTestId('first-player').textContent()
  return firstName === '小明' ? { first: ming, second: hua } : { first: hua, second: ming }
}

test('沒有輸入暱稱時提示暱稱長度', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('button', { name: '進入平臺' }).click()
  await expect(page.getByRole('alert')).toHaveText('請輸入 1 到 12 個字的暱稱')
  await expect(page.getByLabel('配對碼')).toHaveCount(0)
})

test('配對碼含非數字時提示格式', async ({ browser }) => {
  const ming = await newPlayer(browser, '小明')
  await enterCode(ming, '12a4')
  await expect(ming.getByRole('alert')).toHaveText('請輸入 4 位數字的配對碼')
})

test('秘密答案有重複數字時提示格式，未設定答案不能準備', async ({ browser }) => {
  const { hua } = await twoInRoom(browser)

  await hua.getByRole('button', { name: '準備' }).click()
  await expect(hua.getByRole('alert')).toHaveText('請先設定秘密答案')

  await hua.getByLabel('秘密答案').fill('1123')
  await hua.getByRole('button', { name: '設定答案' }).click()
  await expect(hua.getByRole('alert')).toHaveText('請輸入 4 個不重複的數字')
})

test('對手還沒準備時，房主的開始按鈕不能用', async ({ browser }) => {
  const { ming } = await twoInRoom(browser)
  await setSecretAndReady(ming, '5079')

  await expect(ming.getByRole('button', { name: '開始遊戲' })).toBeDisabled()
  await expect(ming.getByText('請等對手準備好再開始')).toBeVisible()
})

test('準備後修改答案，雙方都看到尚未準備', async ({ browser }) => {
  const { ming, hua } = await twoInRoom(browser)
  await setSecretAndReady(hua, '5079')
  await expect(ming.getByTestId('players')).toContainText('小華已準備')

  await hua.getByLabel('秘密答案').fill('5078')
  await hua.getByRole('button', { name: '設定答案' }).click()

  await expect(ming.getByTestId('players')).toContainText('小華尚未準備')
  await expect(hua.getByTestId('players')).toContainText('小華尚未準備')
})

test('還沒輪到時不能猜，格式錯誤的猜測不算一次', async ({ browser }) => {
  const { first, second } = await playing(browser)

  await expect(second.getByLabel('猜測')).toBeDisabled()
  await expect(second.getByText('還沒輪到你')).toBeVisible()

  await guess(first, '1123')
  await expect(first.getByRole('alert')).toHaveText('請輸入 4 個不重複的數字')
  await expect(first.getByText('輪到你了')).toBeVisible()
  await expect(first.getByTestId('guesses').locator('li')).toHaveCount(0)
})
