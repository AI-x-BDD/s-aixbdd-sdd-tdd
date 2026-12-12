// 003 對戰技能：依 specs/003-battle-skills/testplan.md 的案例
import { expect, test } from '@playwright/test'
import { closePlayers, enterCode, guess, newPlayer, setSecretAndReady, uniqueCode } from './players.js'

test.afterEach(closePlayers)

// Fixture「對戰中的瀏覽器玩家」：A 是先手，雙方答案都是 1234
async function battle(browser) {
  const code = uniqueCode()
  const ming = await newPlayer(browser, '小明')
  await enterCode(ming, code)
  const hua = await newPlayer(browser, '小華')
  await enterCode(hua, code)
  for (const page of [ming, hua]) await setSecretAndReady(page, '1234')
  await ming.getByRole('button', { name: '開始遊戲' }).click()
  for (const page of [ming, hua]) await expect(page.getByRole('heading', { name: '對戰中' })).toBeVisible()
  // 動畫全開時，開局後有約 2 秒的開始過場（004 FR-007）；等它結束再開始量測技能動畫
  for (const page of [ming, hua]) await expect(page.getByTestId('start-gate')).toHaveCount(0)
  const firstName = await ming.getByTestId('first-player').textContent()
  return firstName === '小明'
    ? { a: ming, b: hua, aName: '小明', bName: '小華' }
    : { a: hua, b: ming, aName: '小華', bName: '小明' }
}

// 從呼叫時開始，記下頁面上新出現的特效：出現與消失的時間（毫秒）、文字
async function watchEffects(...pages) {
  for (const page of pages) {
    await page.evaluate(() => {
      window.effects = []
      window.effectObserver?.disconnect()
      const selector = '[data-testid="skill-effect"], [data-testid="guess-effect"]'
      const found = (node) =>
        node.nodeType === 1 ? [...(node.matches(selector) ? [node] : []), ...node.querySelectorAll(selector)] : []
      window.effectObserver = new MutationObserver((changes) => {
        for (const change of changes) {
          for (const node of change.addedNodes)
            for (const el of found(node))
              window.effects.push({ el, kind: el.dataset.testid, text: el.textContent, shownAt: Date.now() })
          for (const node of change.removedNodes)
            for (const el of found(node))
              for (const effect of window.effects) if (effect.el === el) effect.goneAt = Date.now()
        }
      })
      window.effectObserver.observe(document.body, { childList: true, subtree: true })
    })
  }
}

// watchEffects 之後新出現的特效
async function effects(page, kind) {
  return page.evaluate(
    (kind) => window.effects.filter((e) => e.kind === kind).map(({ text, shownAt, goneAt }) => ({ text, shownAt, goneAt })),
    kind,
  )
}

// 每個頁面的特效都剛好出現過這些文字
async function expectEffects(pages, kind, texts) {
  await Promise.all(
    pages.map((page) =>
      expect.poll(async () => (await effects(page, kind)).map((e) => e.text), { intervals: [50] }).toEqual(texts),
    ),
  )
}

// 最後一個特效在按下按鈕後 1 秒內出現（NFR-001）；時間由頁面記錄，不受測試查詢的延遲影響
async function expectShownWithinOneSecond(pages, kind, pressedAt) {
  for (const page of pages) {
    const shown = await effects(page, kind)
    expect(shown.at(-1).shownAt - pressedAt).toBeLessThanOrEqual(1_000)
  }
}

// 每個特效都在出現後 2 秒內消失（NFR-002）
async function expectGoneWithinTwoSeconds(pages, kind) {
  for (const page of pages) {
    await expect(page.getByTestId(kind)).toHaveCount(0)
    for (const { shownAt, goneAt } of await effects(page, kind)) expect(goneAt - shownAt).toBeLessThanOrEqual(2_000)
  }
}

async function expectBothSee(pages, text) {
  for (const page of pages) await expect(page.getByText(text)).toBeVisible()
}

// 確認提示打開時，背後的標題不在無障礙樹裡，所以用文字找
async function expectStillPlaying(pages) {
  for (const page of pages) await expect(page.getByText('對戰中', { exact: true })).toBeVisible()
}

async function expectGuessLogged(pages, text) {
  for (const page of pages) await expect(page.getByTestId('guesses')).toContainText(text)
}

// 雙方狀態列中，某位玩家那一列
const statusOf = (page, name) => page.getByTestId('players').getByRole('listitem').filter({ hasText: name })

// 等兩次輪詢：操作若有送到後端，這時畫面一定已經更新
async function settle(...pages) {
  const polled = (page) => page.waitForResponse((res) => res.url().endsWith('/players/me/room'))
  await Promise.all(
    pages.map(async (page) => {
      await polled(page)
      await polled(page)
    }),
  )
}

async function confirmTripleGuess(page) {
  await page.getByRole('button', { name: '連猜三次' }).click()
  await page.getByRole('button', { name: '確認使用' }).click()
}

// Fixture「A 已用連猜三次的瀏覽器玩家」：輪到 A，還可以猜 3 次，技能動畫已結束
async function usedTripleGuess(browser) {
  const players = await battle(browser)
  const { a, b, aName } = players
  await watchEffects(a, b)
  await confirmTripleGuess(a)
  await expectEffects([a, b], 'skill-effect', [`${aName} · 連猜三次`])
  for (const page of [a, b]) await expect(page.getByTestId('skill-effect')).toHaveCount(0)
  return players
}

// Fixture「A 連猜剩 2 次的瀏覽器玩家」：輪到 A，猜測紀錄有「A：1458 → 1A1B」
async function twoGuessesLeft(browser) {
  const players = await usedTripleGuess(browser)
  const { a, b, aName } = players
  await guess(a, '1458')
  await expectGuessLogged([a, b], `${aName}：1458 → 1A1B`)
  return players
}

// Fixture「A 的停牌已跳過的瀏覽器玩家」：A 已用過連猜三次並停牌，輪到 B
async function stunSkipped(browser) {
  const players = await twoGuessesLeft(browser)
  const { a, b, aName, bName } = players
  for (const number of ['5678', '5687']) {
    await guess(a, number)
    await expectGuessLogged([a, b], `${aName}：${number} → 0A0B`)
  }
  await guess(b, '5678')
  await expectGuessLogged([a, b], `${bName}：5678 → 0A0B`)
  return players
}

test('FE-01 A 連猜三次後停牌一回合', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  const both = [a, b]
  await watchEffects(a, b)

  // Act 1
  await a.getByRole('button', { name: '連猜三次' }).click()

  // Assert 1
  await expect(a.getByText('下一回合你會停牌。確認後才會使用。')).toBeVisible()
  await expectStillPlaying(both)

  // Act 2
  await a.getByRole('button', { name: '確認使用' }).click()
  let pressedAt = Date.now()

  // Assert 2
  await expectEffects(both, 'skill-effect', [`${aName} · 連猜三次`])
  await expectShownWithinOneSecond(both, 'skill-effect', pressedAt)
  await expectBothSee(both, '連猜三次剩餘 3 次')
  await expectStillPlaying(both)

  // Act 3
  await guess(a, '1458')
  pressedAt = Date.now()

  // Assert 3
  await expectEffects(both, 'guess-effect', [''])
  await expectShownWithinOneSecond(both, 'guess-effect', pressedAt)
  await expectGuessLogged(both, `${aName}：1458 → 1A1B`)
  await expectBothSee(both, '連猜三次剩餘 2 次')
  await expect(a.getByText('輪到你了')).toBeVisible()
  await expectStillPlaying(both)

  // Act 4
  await guess(a, '5678')
  pressedAt = Date.now()

  // Assert 4
  await expectEffects(both, 'guess-effect', ['', ''])
  await expectShownWithinOneSecond(both, 'guess-effect', pressedAt)
  await expectGuessLogged(both, `${aName}：5678 → 0A0B`)
  await expectBothSee(both, '連猜三次剩餘 1 次')
  await expectStillPlaying(both)

  // Act 5
  await guess(a, '5687')
  pressedAt = Date.now()

  // Assert 5
  await expectEffects(both, 'guess-effect', ['', '', ''])
  await expectShownWithinOneSecond(both, 'guess-effect', pressedAt)
  await expectGuessLogged(both, `${aName}：5687 → 0A0B`)
  await expectBothSee(both, `${aName} 下一回合停牌`)
  await expect(b.getByText('輪到你了')).toBeVisible()
  await expectStillPlaying(both)

  // Act 6
  await guess(b, '5678')

  // Assert 6
  await expectBothSee(both, `${aName} 停牌，本回合已跳過`)
  await expect(b.getByText('輪到你了')).toBeVisible()
  await expectStillPlaying(both)

  // Act 7
  await guess(b, '5687')

  // Assert 7
  await expect(a.getByText('輪到你了')).toBeVisible()
  await expectStillPlaying(both)
})

test('FE-02 選「先不用」不算用過', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)

  // Act
  await a.getByRole('button', { name: '連猜三次' }).click()
  await a.getByRole('button', { name: '先不用' }).click()
  await settle(a, b)

  // Assert
  for (const page of [a, b]) await expect(statusOf(page, aName)).toContainText('連猜三次 可用')
  await expect(a.getByText('輪到你了')).toBeVisible()
})

test('FE-03 確認前不播放動畫', async ({ browser }) => {
  // Arrange
  const { a, b } = await battle(browser)
  await watchEffects(a, b)

  // Act
  await a.getByRole('button', { name: '連猜三次' }).click()
  await a.waitForTimeout(2_000)

  // Assert
  for (const page of [a, b]) expect(await effects(page, 'skill-effect')).toEqual([])
  await expect(a.getByText('輪到你了')).toBeVisible()
})

test('FE-04 連猜中格式錯誤時提示', async ({ browser }) => {
  // Arrange
  const { a } = await twoGuessesLeft(browser)

  // Act
  await guess(a, '1123')

  // Assert
  await expect(a.getByText('請輸入 4 個不重複的數字')).toBeVisible()
  await expect(a.getByText('連猜三次剩餘 2 次')).toBeVisible()
  await expect(a.getByTestId('guesses').getByRole('listitem')).toHaveCount(1)
})

test('FE-05 用過連猜三次後雙方看到已用', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)

  // Act
  await confirmTripleGuess(a)

  // Assert
  for (const page of [a, b]) {
    await expect(statusOf(page, aName)).toContainText('連猜三次 已用')
    await expect(statusOf(page, aName)).toContainText('更改答案 可用')
  }
})

test('FE-06 還沒輪到時不能用技能', async ({ browser }) => {
  // Arrange
  const { a, aName } = await battle(browser)

  // Act
  await guess(a, '1458')

  // Assert
  await expect(a.getByRole('button', { name: '連猜三次' })).toBeDisabled()
  await expect(a.getByText('還沒輪到你')).toBeVisible()
  await expect(statusOf(a, aName)).toContainText('連猜三次 可用')
})

test('FE-07 用過的連猜三次按鈕停用', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await stunSkipped(browser)

  // Act
  await guess(b, '5687')

  // Assert
  await expect(a.getByText('輪到你了')).toBeVisible()
  await expect(a.getByRole('button', { name: '連猜三次' })).toBeDisabled()
  await expect(a.getByText('這個技能已用過')).toBeVisible()
  await expect(statusOf(a, aName)).toContainText('連猜三次 已用')
})

test('FE-08 連猜途中猜中後顯示結果', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await twoGuessesLeft(browser)

  // Act
  await guess(a, '1234')

  // Assert
  await expectBothSee([a, b], `${aName} 獲勝`)
  await expectGuessLogged([a, b], `${aName}：1458 → 1A1B`)
})

test('FE-09 猜中的那一次也播放短動畫', async ({ browser }) => {
  // Arrange
  const { a, b } = await usedTripleGuess(browser)
  await watchEffects(a, b)

  // Act
  await guess(a, '1234')
  const pressedAt = Date.now()

  // Assert
  await expectEffects([a, b], 'guess-effect', [''])
  await expectShownWithinOneSecond([a, b], 'guess-effect', pressedAt)
})

test('FE-10 連猜途中對手離開', async ({ browser }) => {
  // Arrange
  const { a, b, aName, bName } = await twoGuessesLeft(browser)

  // Act
  await a.getByRole('button', { name: '離開房間' }).click()

  // Assert
  await expectBothSee([b], `${bName} 獲勝`)
  await expectBothSee([b], '對手已離開')
  await expectGuessLogged([b], `${aName}：1458 → 1A1B`)
})

test('FE-11 斷線重連後補播技能動畫', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  await watchEffects(b)
  await b.context().setOffline(true)

  // Act
  await confirmTripleGuess(a)
  await a.waitForTimeout(3_000)
  await b.context().setOffline(false)

  // Assert
  await expect(b.getByTestId('skill-effect')).toHaveText(`${aName} · 連猜三次`, { timeout: 3_000 })
  await settle(b)
  await expectEffects([b], 'skill-effect', [`${aName} · 連猜三次`])
  await expectStillPlaying([b])
})

test('FE-12 技能動畫不重播', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  await watchEffects(a, b)

  // Act
  await confirmTripleGuess(a)
  await a.waitForTimeout(4_000)

  // Assert
  await expectEffects([a, b], 'skill-effect', [`${aName} · 連猜三次`])
  await expectStillPlaying([a, b])
})

// 在 chromium 專案（減少動態）執行，見 playwright.config.js
test('FE-13 減少動態時改用靜態提示', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  await watchEffects(a, b)

  // Act
  await confirmTripleGuess(a)

  // Assert
  await Promise.all(
    [a, b].map((page) => expect(page.getByRole('status')).toHaveText(`${aName} 使用了連猜三次`)),
  )
  for (const page of [a, b]) expect(await effects(page, 'skill-effect')).toEqual([])
  await expectStillPlaying([a, b])
})

test('FE-14 暫停動效時不播放短動畫', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await usedTripleGuess(browser)
  await b.getByRole('button', { name: '暫停動效' }).click()
  await watchEffects(b)

  // Act
  await guess(a, '1458')
  await expectGuessLogged([b], `${aName}：1458 → 1A1B`)
  await b.waitForTimeout(1_000)

  // Assert
  expect(await effects(b, 'guess-effect')).toEqual([])
  await expect(b.getByRole('button', { name: '播放動效' })).toBeVisible()
})

test('FE-15 連猜三次動畫 2 秒內結束', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  await watchEffects(a, b)

  // Act
  await confirmTripleGuess(a)

  // Assert
  await expectEffects([a, b], 'skill-effect', [`${aName} · 連猜三次`])
  await expectGoneWithinTwoSeconds([a, b], 'skill-effect')
  await expectStillPlaying([a, b])
})

test('FE-16 猜測短動畫 2 秒內結束', async ({ browser }) => {
  // Arrange
  const { a, b } = await usedTripleGuess(browser)
  await watchEffects(a, b)

  // Act
  await guess(a, '1458')

  // Assert
  await expectEffects([a, b], 'guess-effect', [''])
  await expectGoneWithinTwoSeconds([a, b], 'guess-effect')
  await expectStillPlaying([a, b])
})

test('FE-17 動畫播放時仍可猜測', async ({ browser }) => {
  // Arrange
  const { a, aName } = await battle(browser)
  await a.evaluate(() =>
    document.addEventListener(
      'submit',
      () => (window.effectOnSubmit = document.querySelector('[data-testid="skill-effect"]') !== null),
      { capture: true, once: true },
    ),
  )

  // Act
  await confirmTripleGuess(a)
  await expect(a.getByTestId('skill-effect')).toBeVisible()
  await guess(a, '1458')

  // Assert
  await expectGuessLogged([a], `${aName}：1458 → 1A1B`)
  expect(await a.evaluate(() => window.effectOnSubmit)).toBe(true)
  await expect(a.getByText('輪到你了')).toBeVisible()
})

test('FE-18 快速連猜時短動畫不排隊', async ({ browser }) => {
  // Arrange
  const { a, b, aName } = await battle(browser)
  await watchEffects(a, b)

  // Act
  await confirmTripleGuess(a)
  await expect(a.getByTestId('skill-effect')).toBeVisible()
  await guess(a, '1458')
  await expectGuessLogged([a], `${aName}：1458 → 1A1B`)
  await guess(a, '5678')
  const pressedAt = Date.now()

  // Assert
  await expectEffects([a, b], 'guess-effect', ['', ''])
  await expectShownWithinOneSecond([a, b], 'guess-effect', pressedAt)
  await expectStillPlaying([a, b])
})

test('雙方接連用連猜三次，兩人的停牌都提示（FR-003）', async ({ browser }) => {
  // Arrange
  const { a, b, aName, bName } = await battle(browser)

  // Act
  for (const [page, name] of [
    [a, aName],
    [b, bName],
  ]) {
    await confirmTripleGuess(page)
    await expectBothSee([a, b], '連猜三次剩餘 3 次')
    for (const number of ['1458', '5678', '5687']) {
      await guess(page, number)
      await expectGuessLogged([a, b], `${name}：${number}`)
    }
  }

  // Assert
  for (const name of [aName, bName]) await expectBothSee([a, b], `${name} 停牌，本回合已跳過`)
  await expect(a.getByText('輪到你了')).toBeVisible()
})

// Fixture「輪到 B 的瀏覽器玩家」：輪到 B，猜測紀錄有「A：1458 → 1A1B」
async function bTurn(browser) {
  const players = await battle(browser)
  const { a, b, aName } = players
  await guess(a, '1458')
  await expectGuessLogged([a, b], `${aName}：1458 → 1A1B`)
  return players
}

async function expectNoSecretOn(page, secret) {
  await expect(page.locator('body')).not.toContainText(secret)
}

test('FE-19 B 更改答案後繼續對戰', async ({ browser }) => {
  // Arrange
  const { a, b, aName, bName } = await bTurn(browser)
  const both = [a, b]
  await watchEffects(a, b)

  // Act 1
  await b.getByRole('button', { name: '更改答案' }).click()

  // Assert 1
  await expect(b.getByLabel('新答案（4 位數字）')).toBeVisible()
  await expectNoSecretOn(a, '5079')

  // Act 2
  await b.getByLabel('新答案（4 位數字）').fill('5079')
  await b.getByRole('button', { name: '確認更改' }).click()
  const pressedAt = Date.now()

  // Assert 2
  await expectEffects(both, 'skill-effect', [`${bName} · 更改答案`])
  await expectShownWithinOneSecond(both, 'skill-effect', pressedAt)
  for (const page of both)
    await expect(page.getByTestId('guesses').getByRole('listitem')).toHaveText([
      `${aName}：1458 → 1A1B`,
      `${bName} 更改了答案`,
    ])
  await expect(b.getByText('輪到你了')).toBeVisible()
  await expectNoSecretOn(a, '5079')

  // Act 3
  await guess(b, '5678')

  // Assert 3
  await expectGuessLogged(both, `${bName}：5678 → 0A0B`)
  await expect(a.getByText('輪到你了')).toBeVisible()
  await expectNoSecretOn(a, '5079')

  // Act 4
  await guess(a, '5079')

  // Assert 4
  await expectBothSee(both, `${aName} 獲勝`)
  await expectBothSee(both, `${bName}的答案：5079`)
})

async function changeSecret(page, secret) {
  await page.getByRole('button', { name: '更改答案' }).click()
  await page.getByLabel('新答案（4 位數字）').fill(secret)
  await page.getByRole('button', { name: '確認更改' }).click()
}

test('FE-20 新答案格式錯誤時提示', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)

  // Act
  await changeSecret(b, '1123')

  // Assert
  await expect(b.getByText('請輸入 4 個不重複的數字')).toBeVisible()
  await settle(a, b)
  for (const page of [a, b]) await expect(statusOf(page, bName)).toContainText('更改答案 可用')
})

test('FE-21 新答案和目前答案相同時提示', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)

  // Act
  await changeSecret(b, '1234')

  // Assert
  await expect(b.getByText('新答案要和目前的答案不同')).toBeVisible()
  await settle(a, b)
  for (const page of [a, b]) await expect(statusOf(page, bName)).toContainText('更改答案 可用')
})

test('FE-22 取消更改答案不算用過', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)

  // Act
  await b.getByRole('button', { name: '更改答案' }).click()
  await b.getByLabel('新答案（4 位數字）').fill('5079')
  await b.getByRole('button', { name: '取消' }).click()
  await settle(a, b)

  // Assert
  await expect(b.getByLabel('新答案（4 位數字）')).toHaveCount(0)
  await expect(statusOf(b, bName)).toContainText('更改答案 可用')
  await expect(b.getByText('你的答案：1234')).toBeVisible()
})

test('FE-23 用過更改答案後雙方看到已用', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)

  // Act
  await changeSecret(b, '5079')

  // Assert
  for (const page of [a, b]) {
    await expect(statusOf(page, bName)).toContainText('更改答案 已用')
    await expect(statusOf(page, bName)).toContainText('連猜三次 可用')
  }
})

test('FE-24 更改答案後連猜三次按鈕停用', async ({ browser }) => {
  // Arrange
  const { b } = await bTurn(browser)

  // Act
  const changed = b.waitForResponse((res) => res.url().endsWith('/skills/change-secret'))
  await changeSecret(b, '5079')
  await changed

  // Assert
  await expect(b.getByRole('button', { name: '連猜三次' })).toBeDisabled()
  await expect(b.getByText('一回合只能用一個技能')).toBeVisible()
  await expect(b.getByText('輪到你了')).toBeVisible()
})

test('FE-25 暫停動效時改用靜態提示', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)
  await a.getByRole('button', { name: '暫停動效' }).click()
  await watchEffects(a)

  // Act
  await changeSecret(b, '5079')

  // Assert
  await expect(a.getByRole('status')).toHaveText(`${bName} 使用了更改答案`)
  expect(await effects(a, 'skill-effect')).toEqual([])
  await expect(a.getByRole('button', { name: '播放動效' })).toBeVisible()
})

test('FE-26 更改答案動畫 2 秒內結束', async ({ browser }) => {
  // Arrange
  const { a, b, bName } = await bTurn(browser)
  await watchEffects(a, b)

  // Act
  await changeSecret(b, '5079')

  // Assert
  await expectEffects([a, b], 'skill-effect', [`${bName} · 更改答案`])
  await expectGoneWithinTwoSeconds([a, b], 'skill-effect')
  await expectStillPlaying([a, b])
})
