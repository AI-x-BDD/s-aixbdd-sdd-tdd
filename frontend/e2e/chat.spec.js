// 002 房間內聊天室：依 specs/002-in-room-chat/testplan.md 的案例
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
  return { code, ming, hua }
}

async function say(page, text) {
  await page.getByLabel('聊天訊息').fill(text)
  await page.getByRole('button', { name: '傳送' }).click()
}

const chat = (page) => page.getByTestId('chat').getByRole('listitem')

test('FE-01 從準備到結束都能聊天', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await twoInRoom(browser)
  const both = [ming, hua]
  const soon = { timeout: 1000 }

  // Act 1
  await say(ming, '你好')

  // Assert 1
  for (const page of both) await expect(chat(page)).toHaveText(['小明：你好'], soon)

  // Act 2
  await say(hua, '開始吧')

  // Assert 2
  for (const page of both) await expect(chat(page)).toHaveText(['小明：你好', '小華：開始吧'], soon)

  // Act 3
  await setSecretAndReady(ming, '5079')
  await setSecretAndReady(hua, '0371')
  await ming.getByRole('button', { name: '開始遊戲' }).click()

  // Assert 3
  for (const page of both) {
    await expect(page.getByRole('heading', { name: '對戰中' })).toBeVisible()
    await expect(chat(page)).toHaveText(['小明：你好', '小華：開始吧'])
  }

  // Act 4
  const mingFirst = await ming.getByText('輪到你了').isVisible()
  const [first, second] = mingFirst ? [ming, hua] : [hua, ming]
  const secondName = mingFirst ? '小華' : '小明'
  await say(second, '快點')

  // Assert 4
  const three = ['小明：你好', '小華：開始吧', `${secondName}：快點`]
  for (const page of both) await expect(chat(page)).toHaveText(three, soon)
  await expect(first.getByText('輪到你了')).toBeVisible()

  // Act 5
  await guess(first, mingFirst ? '0371' : '5079')

  // Assert 5
  for (const page of both) {
    await expect(page.getByRole('heading', { name: /獲勝/ })).toBeVisible()
    await expect(chat(page)).toHaveText(three)
  }

  // Act 6
  await say(ming, '再來')

  // Assert 6
  for (const page of both) await expect(chat(page)).toHaveText([...three, '小明：再來'], soon)
})

test('FE-02 獨自等待時無法傳送', async ({ browser }) => {
  // Arrange
  const ming = await newPlayer(browser, '小明')

  // Act
  await enterCode(ming, uniqueCode())

  // Assert
  await expect(ming.getByText('等待對手加入')).toBeVisible()
  await expect(ming.getByRole('button', { name: '傳送' })).toHaveCount(0)
})

test('FE-03 訊息長度錯誤時顯示提示', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await twoInRoom(browser)

  for (const text of ['   ', '好'.repeat(101)]) {
    // Act
    await say(ming, text)

    // Assert
    await expect(ming.getByRole('alert')).toContainText('1 到 100 個字')
    await expect(chat(hua)).toHaveCount(0)
  }
})

test('FE-04 訊息照原樣顯示', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await twoInRoom(browser)
  const title = await hua.title()
  const text = `<img src=x onerror="document.title='hacked'">`

  // Act
  await say(ming, text)

  // Assert
  await expect(chat(hua)).toHaveText([`小明：${text}`])
  await expect(hua).toHaveTitle(title)
})

async function startGame({ ming, hua }) {
  await setSecretAndReady(ming, '5079')
  await setSecretAndReady(hua, '0371')
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()
  await expect(ming.getByRole('heading', { name: '對戰中' })).toBeVisible()
}

async function finishedGame(browser) {
  const players = await twoInRoom(browser)
  await startGame(players)
  const { ming, hua } = players
  const mingFirst = await ming.getByText('輪到你了').isVisible()
  await guess(mingFirst ? ming : hua, mingFirst ? '0371' : '5079')
  await expect(hua.getByRole('heading', { name: /獲勝/ })).toBeVisible()
  await expect(ming.getByRole('heading', { name: /獲勝/ })).toBeVisible()
  return players
}

test('FE-05 對手離開結束畫面後的聊天室', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await finishedGame(browser)
  await say(ming, '好玩')
  await expect(chat(ming)).toHaveText(['小明：好玩'])

  // Act
  await hua.getByRole('button', { name: '回到輸入配對碼' }).click()

  // Assert
  await expect(ming.getByText('對手已離開', { exact: true })).toBeVisible()
  await expect(chat(ming)).toHaveText(['小明：好玩'])
})

test('FE-06 對戰中對手離開後的聊天室', async ({ browser }) => {
  // Arrange
  const players = await twoInRoom(browser)
  await startGame(players)
  const { ming, hua } = players
  await say(ming, '加油')
  await expect(chat(ming)).toHaveText(['小明：加油'])

  // Act
  await hua.getByRole('button', { name: '離開房間' }).click()

  // Assert
  await expect(ming.getByRole('button', { name: '傳送' })).toBeDisabled()
  await expect(chat(ming)).toHaveText(['小明：加油'])
})

test('FE-07 斷網恢復後補上訊息', async ({ browser }) => {
  // Arrange
  const players = await twoInRoom(browser)
  await startGame(players)
  const { ming, hua } = players

  // Act
  await hua.context().setOffline(true)
  const sent = ming.waitForResponse((res) => res.url().endsWith('/messages') && res.ok())
  await say(ming, '還在嗎')
  await sent
  await hua.context().setOffline(false)

  // Assert
  await expect(chat(hua)).toHaveText(['小明：還在嗎'])
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()
})

test('FE-08 新對手加入時畫面清空', async ({ browser }) => {
  // Arrange
  const { code, ming, hua } = await twoInRoom(browser)
  const mei = await newPlayer(browser, '小美')
  await say(ming, '只給小華看')
  await expect(chat(hua)).toHaveText(['小明：只給小華看'])

  // Act
  await ming.getByRole('button', { name: '離開房間' }).click()
  await hua.getByText('等待對手加入').waitFor()
  await enterCode(mei, code)

  // Assert
  await expect(hua.getByTestId('players')).toContainText('小美')
  await expect(mei.getByTestId('chat')).toBeAttached()
  for (const page of [hua, mei]) await expect(page.getByText('只給小華看')).toHaveCount(0)
  await expect(hua.getByRole('heading', { name: `房間 ${code}` })).toBeVisible()
})

test('FE-09 被移房後畫面清空', async ({ browser }) => {
  // Arrange
  const { code, ming, hua } = await twoInRoom(browser)
  const mei = await newPlayer(browser, '小美')
  await say(ming, '只給小華看')
  await expect(chat(hua)).toHaveText(['小明：只給小華看'])
  await enterCode(mei, code)
  await expect(mei.getByText('等待對手加入')).toBeVisible()

  // Act
  await ming.getByRole('button', { name: '離開房間' }).click()

  // Assert
  await expect(hua.getByTestId('players')).toContainText('小美房主')
  await expect(mei.getByTestId('players')).toContainText('小華')
  for (const page of [hua, mei]) await expect(page.getByText('只給小華看')).toHaveCount(0)
})

test('FE-10 對手離開結束畫面後無法傳送', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await finishedGame(browser)
  await say(ming, '好玩')
  await expect(chat(ming)).toHaveText(['小明：好玩'])

  // Act
  await hua.getByRole('button', { name: '回到輸入配對碼' }).click()

  // Assert
  await expect(ming.getByRole('button', { name: '傳送' })).toBeDisabled()
  await expect(chat(ming)).toHaveText(['小明：好玩'])
})
