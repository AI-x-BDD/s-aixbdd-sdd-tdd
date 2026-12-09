// 完整遊玩路徑：暱稱 → 配對 → 設答案與準備 → 開局 → 輪流猜到 4A → 結果 → 回到輸入配對碼
import { expect, test } from '@playwright/test'
import { closePlayers, enterCode, guess, newPlayer, setSecretAndReady, uniqueCode } from './players.js'

test.afterEach(closePlayers)

test('完整遊玩路徑', async ({ browser }) => {
  const code = uniqueCode()

  // 1. 輸入暱稱與配對碼，兩人進入同一間房
  const ming = await newPlayer(browser, '小明')
  await expect(ming.getByText('玩家：小明')).toBeVisible()
  await enterCode(ming, code)
  await expect(ming.getByText('等待對手加入')).toBeVisible()

  const hua = await newPlayer(browser, '小華')
  await enterCode(hua, code)
  await expect(hua.getByTestId('players')).toContainText('小明')
  await expect(ming.getByTestId('players')).toContainText('小華')

  // 2. 各自設定秘密答案並準備；對手只看得到準備狀態
  await setSecretAndReady(hua, '0371')
  await expect(ming.getByTestId('players')).toContainText('小華已準備')
  await expect(ming.getByText('0371')).toHaveCount(0)
  await setSecretAndReady(ming, '5079')

  await expect(hua.getByRole('button', { name: '開始遊戲' })).toHaveCount(0)
  await expect(hua.getByText('等待房主開始')).toBeVisible()

  // 3. 房主開始，雙方都進入對戰畫面，看到同一位先手
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(ming.getByRole('heading', { name: '對戰中' })).toBeVisible()
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()
  const firstMing = await ming.getByTestId('first-player').textContent()
  await expect(hua.getByTestId('first-player')).toHaveText(firstMing)

  // 4. 輪流猜測；猜測紀錄雙方相同
  const mingFirst = firstMing === '小明'
  const [first, second] = mingFirst ? [ming, hua] : [hua, ming]
  const [firstName, secondName] = mingFirst ? ['小明', '小華'] : ['小華', '小明']
  // 小明的答案 5079、小華的答案 0371；0458 對 0371 是 1A0B，對 5079 是 0A2B
  const firstResult = mingFirst ? '1A0B' : '0A2B'

  await expect(first.getByText('輪到你了')).toBeVisible()
  await expect(second.getByText(`輪到 ${firstName}`)).toBeVisible()
  await guess(first, '0458')
  await expect(first.getByTestId('guesses')).toContainText(`${firstName}：0458 → ${firstResult}`)
  // NFR-001／SC-004：對手 1 秒內看到猜測與結果
  await expect(second.getByTestId('guesses')).toContainText(`${firstName}：0458 → ${firstResult}`, {
    timeout: 1_000,
  })
  await expect(second.getByText('輪到你了')).toBeVisible()

  // 2468 和 5079、0371 都沒有相同數字，所以是 0A0B
  await guess(second, '2468')
  await expect(first.getByTestId('guesses')).toContainText(`${secondName}：2468 → 0A0B`)

  // 5. 先手猜到對手答案，遊戲結束，雙方看到勝者與兩人答案
  await guess(first, mingFirst ? '0371' : '5079')
  for (const page of [first, second]) {
    await expect(page.getByRole('heading', { name: `${firstName} 獲勝` })).toBeVisible()
    await expect(page.getByText('小明的答案：5079')).toBeVisible()
    await expect(page.getByText('小華的答案：0371')).toBeVisible()
  }

  // 6. 回到輸入配對碼
  await second.getByRole('button', { name: '回到輸入配對碼' }).click()
  await expect(second.getByLabel('配對碼')).toBeVisible()
})
