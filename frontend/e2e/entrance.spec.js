// 004 封面與進場過場：依 specs/004-grand-entrance-effects/testplan.md 的案例
import { expect, test } from '@playwright/test'
import { closePlayers, setSecretAndReady, uniqueCode } from './players.js'

// 本檔自己開的瀏覽器 context，測試結束後關閉
const contexts = []

test.afterEach(async () => {
  await closePlayers()
  await Promise.all(contexts.splice(0).map((context) => context.close()))
})

const TITLE = '1A2B 猜數字對戰'
const EFFECTS = ['intro-effect', 'match-splash', 'screen-flash', 'start-gate']

// 在頁面中記下特效新出現與消失的時間（毫秒）；開啟網頁前呼叫，也能記到開場動畫
function recordEffects(testids) {
  const selector = testids.map((id) => `[data-testid="${id}"]`).join(', ')
  window.effects = []
  window.effectObserver?.disconnect()
  const found = (node) =>
    node.nodeType === 1 ? [...(node.matches(selector) ? [node] : []), ...node.querySelectorAll(selector)] : []
  window.effectObserver = new MutationObserver((changes) => {
    for (const change of changes) {
      for (const node of change.addedNodes)
        for (const el of found(node)) window.effects.push({ el, kind: el.dataset.testid, shownAt: Date.now() })
      for (const node of change.removedNodes)
        for (const el of found(node)) for (const effect of window.effects) if (effect.el === el) effect.goneAt = Date.now()
    }
  })
  window.effectObserver.observe(document, { childList: true, subtree: true })
}

// 開新瀏覽器，開啟網頁前就開始記錄特效
async function openBrowser(browser, contextOptions = {}) {
  const context = await browser.newContext(contextOptions)
  contexts.push(context)
  const page = await context.newPage()
  await page.addInitScript(recordEffects, EFFECTS)
  return page
}

// 從現在開始重新記錄特效
async function watchEffects(page) {
  await page.evaluate(recordEffects, EFFECTS)
}

// 記錄開始後，這種特效新出現的次數
async function countOf(page, kind) {
  return page.evaluate((kind) => window.effects.filter((e) => e.kind === kind).length, kind)
}

function title(page) {
  return page.getByRole('heading', { level: 1 })
}

// 開啟網頁後，這種特效第一次出現的那一個消失時經過幾毫秒；還沒消失時是 null
async function goneAfterOpen(page, kind) {
  return page.evaluate((kind) => {
    const effect = window.effects.find((e) => e.kind === kind)
    return effect?.goneAt ? effect.goneAt - performance.timeOrigin : null
  }, kind)
}

// Fixture「已輸入暱稱的瀏覽器玩家」：開啟網頁，等開場動畫結束，輸入暱稱並進入平臺，停在配對碼畫面
async function enteredPlayer(browser, nickname) {
  const page = await openBrowser(browser)
  await page.goto('/')
  await expect(page.getByTestId('intro-effect')).toHaveCount(0)
  await page.getByLabel('暱稱').fill(nickname)
  await page.getByRole('button', { name: '進入平臺' }).click()
  await expect(page.getByLabel('配對碼')).toBeVisible()
  return page
}

// 記錄開始後，這種特效第一次出現的那一個，從 since（頁面時間，毫秒）到消失經過幾毫秒；還沒消失時是 null
async function goneAfter(page, kind, since) {
  return page.evaluate(
    ({ kind, since }) => {
      const effect = window.effects.find((e) => e.kind === kind)
      return effect?.goneAt ? effect.goneAt - since : null
    },
    { kind, since },
  )
}

// 頁面目前的時間（毫秒），和特效記錄用同一個時鐘
function now(page) {
  return page.evaluate(() => Date.now())
}

// 在「配對碼」輸入配對碼並按「配對」，回傳按下前的頁面時間
async function submitCode(page, code) {
  await page.getByLabel('配對碼').fill(code)
  const pressedAt = await now(page)
  await page.getByRole('button', { name: '配對' }).click()
  return pressedAt
}

// 配對過場出現並顯示「配對，已進入對戰房間」，按下後 2 秒內消失，期間閃光恰好 1 次
async function expectMatchSplash(page, pressedAt) {
  await expect(page.getByTestId('match-splash')).toContainText('配對，已進入對戰房間')
  await expect.poll(() => goneAfter(page, 'match-splash', pressedAt), { intervals: [50] }).not.toBeNull()
  expect(await goneAfter(page, 'match-splash', pressedAt)).toBeLessThanOrEqual(2_000)
  expect(await countOf(page, 'screen-flash')).toBe(1)
}

// 記錄開始後，這種特效第一次出現的那一個，從出現到消失經過幾毫秒；還沒消失時是 null
async function durationOf(page, kind) {
  return page.evaluate((kind) => {
    const effect = window.effects.find((e) => e.kind === kind)
    return effect?.goneAt ? effect.goneAt - effect.shownAt : null
  }, kind)
}

// Fixture「雙方已準備的瀏覽器玩家」：小明（房主）與小華同一間房，都已設定答案並準備
async function readyPlayers(browser) {
  const ming = await enteredPlayer(browser, '小明')
  const hua = await enteredPlayer(browser, '小華')
  const code = uniqueCode()
  for (const page of [ming, hua]) {
    await page.getByLabel('配對碼').fill(code)
    await page.getByRole('button', { name: '配對' }).click()
    await expect(page.getByTestId('match-splash')).toHaveCount(0)
  }
  for (const page of [ming, hua]) await setSecretAndReady(page, '1234')
  await expect(ming.getByRole('button', { name: '開始遊戲' })).toBeEnabled()
  return { ming, hua }
}

test('FE-01 開場動畫、新標題與大字配對碼', async ({ browser }) => {
  // Arrange
  const page = await openBrowser(browser)

  // Act 1
  await page.goto('/')

  // Assert 1
  await expect.poll(() => countOf(page, 'intro-effect'), { intervals: [50] }).toBe(1)
  await expect(title(page)).not.toHaveText('1A2B 線上對戰')

  // Act 2
  await expect(page.getByTestId('intro-effect')).toHaveCount(0)

  // Assert 2
  await expect(title(page)).toHaveText(TITLE)

  // Act 3
  await page.getByLabel('暱稱').fill('小明')
  await page.getByRole('button', { name: '進入平臺' }).click()

  // Assert 3
  await expect(page.getByLabel('配對碼')).toBeVisible()
  await expect(title(page)).not.toHaveText('1A2B 線上對戰')

  // Act 4
  await page.getByLabel('配對碼').fill('0427')

  // Assert 4
  await expect(page.getByTestId('code-digit')).toHaveText(['0', '4', '2', '7'])
  await expect(title(page)).not.toHaveText('1A2B 線上對戰')

  // Act 5
  await page.getByRole('button', { name: '配對' }).click()

  // Assert 5
  await expect(page.getByText('等待對手加入')).toBeVisible()
  await expect(title(page)).toHaveText(TITLE)

  // Act 6
  await watchEffects(page)
  await page.getByRole('button', { name: '離開房間' }).click()
  await page.waitForTimeout(1_500)

  // Assert 6
  await expect(page.getByLabel('配對碼')).toBeVisible()
  await expect(title(page)).toHaveText(TITLE)
  expect(await countOf(page, 'intro-effect')).toBe(0)
})

test('FE-02 開場動畫 2 秒內結束', async ({ browser }) => {
  // Arrange
  const page = await openBrowser(browser)

  // Act
  await page.goto('/')

  // Assert
  await expect.poll(() => goneAfterOpen(page, 'intro-effect'), { intervals: [50] }).not.toBeNull()
  expect(await goneAfterOpen(page, 'intro-effect')).toBeLessThanOrEqual(2_000)
  await expect(title(page)).toHaveText(TITLE)
})

test('FE-03 開場動畫期間可以輸入暱稱', async ({ browser }) => {
  // Arrange
  const page = await openBrowser(browser)
  await page.goto('/')
  await expect.poll(() => countOf(page, 'intro-effect'), { intervals: [50] }).toBe(1)

  // Act
  await page.getByLabel('暱稱').fill('小明')
  await page.getByRole('button', { name: '進入平臺' }).click()
  const clickedAt = await page.evaluate(() => Date.now())

  // Assert
  const goneAt = await page.evaluate(() => window.effects.find((e) => e.kind === 'intro-effect').goneAt)
  expect(goneAt === undefined || goneAt > clickedAt).toBe(true)
  await expect(page.getByLabel('配對碼')).toBeVisible()
  await expect(title(page)).toHaveText(TITLE)
})

test('FE-04 只輸入 2 位時只填前 2 格', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')

  // Act
  await page.getByLabel('配對碼').fill('08')

  // Assert
  await expect(page.getByTestId('code-digit')).toHaveText(['0', '8', '', ''])
  await expect(page.getByLabel('配對碼')).toBeVisible()
})

test('FE-05 重新整理網頁再播一次開場動畫', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')

  // Act
  await page.reload()

  // Assert
  await expect.poll(() => countOf(page, 'intro-effect'), { intervals: [50] }).toBe(1)
  await expect(page.getByLabel('暱稱')).toBeVisible()
  await expect(title(page)).toHaveText(TITLE)
})

test('FE-06 開新房與加入房間都以閃光進入', async ({ browser }) => {
  // Arrange
  const ming = await enteredPlayer(browser, '小明')
  const hua = await enteredPlayer(browser, '小華')
  const code = uniqueCode()
  await watchEffects(ming)

  // Act 1
  const mingPressedAt = await submitCode(ming, code)

  // Assert 1
  await expectMatchSplash(ming, mingPressedAt)
  await expect(ming.getByText('等待對手加入')).toBeVisible()

  // Act 2
  await watchEffects(ming)
  await watchEffects(hua)
  const huaPressedAt = await submitCode(hua, code)

  // Assert 2
  await expectMatchSplash(hua, huaPressedAt)
  await expect(hua.getByTestId('players')).toContainText('小明')
  await expect(hua.getByTestId('players')).toContainText('小華')
  await expect(ming.getByTestId('players')).toContainText('小華')
  expect(await countOf(ming, 'match-splash')).toBe(0)
  for (const page of [ming, hua]) await expect(title(page)).toHaveText(TITLE)
})

test('FE-07 配對碼格式錯誤時不閃光', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')
  await watchEffects(page)

  // Act
  await submitCode(page, '04a7')

  // Assert
  await expect(page.getByRole('alert')).toHaveText('請輸入 4 位數字的配對碼')
  await page.waitForTimeout(300)
  expect(await countOf(page, 'match-splash')).toBe(0)
  expect(await countOf(page, 'screen-flash')).toBe(0)
  await expect(page.getByLabel('配對碼')).toBeVisible()
})

test('FE-08 暫停動效時直接進入房間', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')
  await page.getByRole('button', { name: '暫停動效' }).click()
  await watchEffects(page)

  // Act
  await submitCode(page, uniqueCode())
  await expect(page.getByText('等待對手加入')).toBeVisible()
  await page.waitForTimeout(1_000)

  // Assert
  expect(await countOf(page, 'match-splash')).toBe(0)
  expect(await countOf(page, 'screen-flash')).toBe(0)
  await expect(page.getByText('等待對手加入')).toBeVisible()
  await expect(page.getByRole('button', { name: '播放動效' })).toBeVisible()
})

test('FE-09 配對過場只閃光一次', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')
  await watchEffects(page)

  // Act
  const pressedAt = await submitCode(page, uniqueCode())
  await expect.poll(() => goneAfter(page, 'match-splash', pressedAt), { intervals: [50] }).not.toBeNull()
  await page.waitForTimeout(1_000)

  // Assert
  expect(await countOf(page, 'screen-flash')).toBe(1)
})

test('FE-10 配對過場播放中按暫停動效立即消失', async ({ browser }) => {
  // Arrange
  const page = await enteredPlayer(browser, '小明')
  const code = uniqueCode()
  await watchEffects(page)
  await submitCode(page, code)
  await expect(page.getByTestId('match-splash')).toBeVisible()

  // Act
  const pausedAt = await now(page)
  await page.getByRole('button', { name: '暫停動效' }).click()

  // Assert
  await expect.poll(() => goneAfter(page, 'match-splash', pausedAt), { intervals: [50] }).not.toBeNull()
  expect(await goneAfter(page, 'match-splash', pausedAt)).toBeLessThanOrEqual(300)
  await expect(page.getByText('等待對手加入')).toBeVisible()
  await expect(page.getByRole('heading', { name: `房間 ${code}` })).toBeVisible()
})

test('FE-11 雙方以大門過場進入對戰', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await readyPlayers(browser)
  const both = [ming, hua]
  for (const page of both) await watchEffects(page)

  // Act 1
  const pressedAt = await now(ming)
  await ming.getByRole('button', { name: '開始遊戲' }).click()

  // Assert 1
  for (const page of both) {
    await expect(page.getByTestId('start-gate')).toContainText('小明')
    await expect(page.getByTestId('start-gate')).toContainText('小華')
  }
  for (const page of both) {
    await expect.poll(() => durationOf(page, 'start-gate'), { intervals: [50] }).not.toBeNull()
    expect(await durationOf(page, 'start-gate')).toBeLessThanOrEqual(3_000)
    expect(await goneAfter(page, 'start-gate', pressedAt)).toBeLessThanOrEqual(4_000)
    expect(await countOf(page, 'screen-flash')).toBe(1)
    await expect(page.getByRole('heading', { name: '對戰中' })).toBeVisible()
    await expect(title(page)).toHaveText(TITLE)
  }
})

test('FE-12 過場中對手離開，過場後顯示最新畫面', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await readyPlayers(browser)
  await watchEffects(ming)
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(hua.getByTestId('start-gate')).toBeVisible()

  // Act
  await hua.getByRole('button', { name: '離開房間' }).click()

  // Assert
  await expect.poll(() => durationOf(ming, 'start-gate'), { intervals: [50] }).not.toBeNull()
  await expect(ming.getByText('對手已離開')).toBeVisible({ timeout: 2_000 })
  await expect(ming.getByRole('heading', { name: '小明 獲勝' })).toBeVisible()
  await expect(title(ming)).toHaveText(TITLE)
})

test('FE-13 開始過場播放中按暫停動效立即消失', async ({ browser }) => {
  // Arrange
  const { ming, hua } = await readyPlayers(browser)
  await watchEffects(ming)
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(ming.getByTestId('start-gate')).toBeVisible()

  // Act
  const pausedAt = await now(ming)
  await ming.getByRole('button', { name: '暫停動效' }).click()

  // Assert
  await expect.poll(() => goneAfter(ming, 'start-gate', pausedAt), { intervals: [50] }).not.toBeNull()
  expect(await goneAfter(ming, 'start-gate', pausedAt)).toBeLessThanOrEqual(300)
  await expect(ming.getByRole('heading', { name: '對戰中' })).toBeVisible()
  await expect(hua.getByRole('heading', { name: '對戰中' })).toBeVisible()
})

test('FE-14 減少動態時三段動畫都不播放', async ({ browser }) => {
  // Arrange
  const ming = await openBrowser(browser, { reducedMotion: 'reduce' })
  const hua = await openBrowser(browser, { reducedMotion: 'reduce' })
  const both = [ming, hua]
  const code = uniqueCode()

  // Act
  for (const [page, nickname] of [
    [ming, '小明'],
    [hua, '小華'],
  ]) {
    await page.goto('/')
    await page.getByLabel('暱稱').fill(nickname)
    await page.getByRole('button', { name: '進入平臺' }).click()
  }
  for (const page of both) await submitCode(page, code)
  await expect(ming.getByTestId('players')).toContainText('小華')
  for (const page of both) await setSecretAndReady(page, '1234')
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  for (const page of both) await expect(page.getByRole('heading', { name: '對戰中' })).toBeVisible()
  await ming.waitForTimeout(1_000)

  // Assert
  for (const page of both) {
    for (const kind of EFFECTS) expect(await countOf(page, kind)).toBe(0)
    await expect(page.getByRole('heading', { name: '對戰中' })).toBeVisible()
    await expect(title(page)).toHaveText(TITLE)
  }
})

// convergence.md G13：播放中按「暫停動效」後立即恢復，已結束的過場不再出現，閃光不重播（FR-010、NFR-004）
test('G13 播放中暫停再恢復，過場不重播', async ({ browser }) => {
  // Arrange：配對過場播放中
  const page = await enteredPlayer(browser, '小明')
  await submitCode(page, uniqueCode())
  await expect(page.getByTestId('match-splash')).toBeVisible()
  await watchEffects(page)

  // Act
  await page.getByRole('button', { name: '暫停動效' }).click()
  await page.getByRole('button', { name: '播放動效' }).click()
  await page.waitForTimeout(2_000)

  // Assert
  expect(await countOf(page, 'match-splash')).toBe(0)
  expect(await countOf(page, 'screen-flash')).toBe(0)
  await expect(page.getByText('等待對手加入')).toBeVisible()

  // Arrange：開始過場播放中
  const { ming } = await readyPlayers(browser)
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  await expect(ming.getByTestId('start-gate')).toBeVisible()
  await watchEffects(ming)

  // Act
  await ming.getByRole('button', { name: '暫停動效' }).click()
  await ming.getByRole('button', { name: '播放動效' }).click()
  await ming.waitForTimeout(2_500)

  // Assert
  expect(await countOf(ming, 'start-gate')).toBe(0)
  expect(await countOf(ming, 'screen-flash')).toBe(0)
  await expect(ming.getByRole('heading', { name: '對戰中' })).toBeVisible()
})
