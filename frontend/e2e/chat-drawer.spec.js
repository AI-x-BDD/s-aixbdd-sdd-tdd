// 聊天室收在左側抽屜：寬螢幕預設展開，窄螢幕預設收合
import { expect, test } from '@playwright/test'
import { closePlayers, enterCode, newPlayer, uniqueCode } from './players.js'

test.afterEach(closePlayers)

const NARROW = { width: 390, height: 800 }

async function twoInRoom(browser, { huaViewport } = {}) {
  const code = uniqueCode()
  const ming = await newPlayer(browser, '小明')
  await enterCode(ming, code)
  const hua = await newPlayer(browser, '小華')
  if (huaViewport) await hua.setViewportSize(huaViewport)
  await enterCode(hua, code)
  await expect(ming.getByTestId('players')).toContainText('小華')
  return { ming, hua }
}

const toggle = (page) => page.getByRole('button', { name: '聊天室' })

test('寬螢幕預設展開聊天抽屜，可以收合再打開', async ({ browser }) => {
  const { ming } = await twoInRoom(browser)
  await expect(ming.getByLabel('聊天訊息')).toBeVisible()
  await expect(toggle(ming)).toHaveAttribute('aria-expanded', 'true')

  await toggle(ming).click()
  await expect(ming.getByLabel('聊天訊息')).toBeHidden()
  await expect(toggle(ming)).toHaveAttribute('aria-expanded', 'false')

  await toggle(ming).click()
  await expect(ming.getByLabel('聊天訊息')).toBeVisible()
})

test('窄螢幕預設收合，顯示未讀數量，打開後清除', async ({ browser }) => {
  const { ming, hua } = await twoInRoom(browser, { huaViewport: NARROW })
  await expect(toggle(hua)).toHaveAttribute('aria-expanded', 'false')
  await expect(hua.getByLabel('聊天訊息')).toBeHidden()

  await ming.getByLabel('聊天訊息').fill('你好')
  await ming.getByRole('button', { name: '傳送' }).click()
  await expect(hua.getByTestId('unread')).toHaveText('1')

  await toggle(hua).click()
  await expect(hua.getByTestId('chat').getByRole('listitem')).toHaveText(['小明：你好'])
  await expect(hua.getByTestId('unread')).toHaveCount(0)

  await toggle(hua).click()
  await expect(hua.getByTestId('unread')).toHaveCount(0)
})
