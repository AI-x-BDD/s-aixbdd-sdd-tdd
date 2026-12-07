// 離開房間（FR-006、FR-016）
import { expect, test } from '@playwright/test'
import { enterCode, newPlayer, setSecretAndReady, uniqueCode } from './players.js'

async function twoInRoom(browser) {
  const code = uniqueCode()
  const ming = await newPlayer(browser, '小明')
  await enterCode(ming, code)
  const hua = await newPlayer(browser, '小華')
  await enterCode(hua, code)
  await expect(ming.getByTestId('players')).toContainText('小華')
  return { ming, hua }
}

test('對戰中對手離開，留下的玩家獲勝並看到對手已離開', async ({ browser }) => {
  const { ming, hua } = await twoInRoom(browser)
  await setSecretAndReady(ming, '5079')
  await setSecretAndReady(hua, '0371')
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()

  await hua.getByRole('button', { name: '離開房間' }).click()

  await expect(hua.getByLabel('配對碼')).toBeVisible()
  await expect(ming.getByRole('heading', { name: '小明 獲勝' })).toBeVisible()
  await expect(ming.getByText('對手已離開')).toBeVisible()
})

test('開局前房主離開，留下的玩家成為房主並等待對手', async ({ browser }) => {
  const { ming, hua } = await twoInRoom(browser)
  await setSecretAndReady(hua, '0371')

  await ming.getByRole('button', { name: '離開房間' }).click()

  await expect(ming.getByLabel('配對碼')).toBeVisible()
  await expect(hua.getByText('等待對手加入')).toBeVisible()
  await expect(hua.getByTestId('players')).toContainText('小華房主')
  await expect(hua.getByTestId('players')).not.toContainText('小明')
})
