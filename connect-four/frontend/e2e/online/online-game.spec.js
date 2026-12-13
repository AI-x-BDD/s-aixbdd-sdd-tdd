import { expect, test } from '@playwright/test'

const columns = (page) => page.getByRole('button', { name: /^第 [1-7] 欄$/ })
const column = (page, number) => page.getByRole('button', { name: `第 ${number} 欄`, exact: true })
const empty = (page) => page.getByRole('gridcell', { name: /空位$/ })
const roomCode = (page) => page.getByTestId('room-code')
const turn = (page) => page.getByTestId('online-turn')

async function twoPlayers(browser, baseURL, usePages) {
  const contexts = await Promise.all([browser.newContext({ baseURL }), browser.newContext({ baseURL })])
  try {
    const pages = await Promise.all(contexts.map((context) => context.newPage()))
    await Promise.all(pages.map((page) => page.goto('/')))
    await usePages(...pages)
  } finally {
    await Promise.all(contexts.map((context) => context.close()))
  }
}

async function create(page) {
  await page.getByRole('button', { name: '線上雙人' }).click({ timeout: 3_000 })
  await page.getByLabel('暱稱').fill('小林')
  await page.getByRole('button', { name: '建立房間' }).click()
  await expect(page.getByText('等待對手加入')).toBeVisible()
  await expect(roomCode(page)).not.toHaveText('')
  return roomCode(page).textContent()
}

async function join(page, code) {
  await page.getByRole('button', { name: '線上雙人' }).click({ timeout: 3_000 })
  await page.getByRole('button', { name: '加入', exact: true }).click()
  await page.getByLabel('暱稱').fill('小周')
  await page.getByLabel('房碼').fill(code)
  await page.getByRole('button', { name: '加入房間' }).click()
}

async function checkRoom(page, code) {
  await expect(roomCode(page)).toHaveText(code)
  const members = page.getByRole('region', { name: '房間玩家' })
  await expect(members.getByText('小林', { exact: true })).toBeVisible()
  await expect(members.getByText('小周', { exact: true })).toBeVisible()
}

async function start(host, guest) {
  await Promise.all([host, guest].map((page) => page.getByRole('button', { name: '準備', exact: true }).click()))
  for (const page of [host, guest]) {
    await expect(empty(page)).toHaveCount(42)
  }
  await expect.poll(async () => [await turn(host).textContent(), await turn(guest).textContent()].sort())
    .toEqual(['輪到你', '輪到對手'].sort())
  return (await turn(host).textContent()) === '輪到你' ? [host, guest] : [guest, host]
}

async function expectTurn(active, waiting) {
  await expect(turn(active)).toHaveText('輪到你')
  await expect(turn(waiting)).toHaveText('輪到對手')
  await expect(column(active, 1)).toBeEnabled()
  for (const button of await columns(waiting).all()) {
    await expect(button).toBeDisabled()
  }
}

test('FE-01 兩頁從開房完成直連四', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    const code = await test.step('步驟 1：開房並顯示邀請碼', () => create(host))
    await test.step('步驟 2：朋友加入同一房間', async () => {
      await join(guest, code)
      await Promise.all([checkRoom(host, code), checkRoom(guest, code)])
    })
    const [first, second] = await test.step('步驟 3：雙方準備後開局', async () => {
      const pair = await start(host, guest)
      await expectTurn(...pair)
      return pair
    })
    await test.step('步驟 4：落子後在另一頁同步換手', async () => {
      await column(first, 1).click()
      await expectTurn(second, first)
      await column(second, 2).click()
      await expectTurn(first, second)
      for (const page of [first, second]) {
        await expect(empty(page)).toHaveCount(40)
        await expect(page.getByRole('gridcell', { name: /^第 6 列第 1 欄，(小林|小周)$/ })).toBeVisible()
        await expect(page.getByRole('gridcell', { name: /^第 6 列第 2 欄，(小林|小周)$/ })).toBeVisible()
      }
    })
    await test.step('步驟 5：兩頁都看到直連四終局', async () => {
      for (const [index, number] of [1, 2, 1, 2, 1].entries()) {
        await column(index % 2 === 0 ? first : second, number).click()
      }
      const winner = first === host ? '小林' : '小周'
      await expect(first.getByRole('region', { name: '對局結果' })).toContainText('你贏了')
      await expect(second.getByRole('region', { name: '對局結果' })).toContainText('對手獲勝')
      for (const page of [first, second]) {
        await expect(page.getByRole('region', { name: '對局結果' })).toContainText(winner)
        for (const button of await columns(page).all()) {
          await expect(button).toBeDisabled()
        }
        await checkRoom(page, code)
        await expect(empty(page)).toHaveCount(35)
      }
    })
  })
})

test('NF-01 落子與回合的雙頁同步時限', async ({ browser, baseURL }, testInfo) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    const code = await create(host)
    await join(guest, code)
    await Promise.all([checkRoom(host, code), checkRoom(guest, code)])
    const [first, second] = await start(host, guest)
    for (const page of [first, second]) {
      expect(await page.evaluate(() => document.visibilityState)).toBe('visible')
    }
    const occupancy = new Map()
    const timings = []
    for (const [index, number] of [1, 2, 3, 4, 5, 6, 7, 4, 3, 2].entries()) {
      const [actor, opponent] = index % 2 === 0 ? [first, second] : [second, first]
      const row = 6 - (occupancy.get(number) ?? 0)
      occupancy.set(number, 7 - row)
      const name = actor === host ? '小林' : '小周'
      const cell = (page) => page.getByRole('gridcell', { name: `第 ${row} 列第 ${number} 欄，${name}` })
      const senderObserved = expect(cell(actor)).toBeVisible().then(() => performance.now())
      const opponentObserved = Promise.all([
        expect(cell(opponent)).toBeVisible(),
        expect(turn(opponent)).toHaveText('輪到你'),
      ]).then(() => performance.now())
      const [confirmed, synchronized] = await Promise.all([
        senderObserved, opponentObserved, column(actor, number).click(),
      ])
      timings.push({ turn: index + 1, milliseconds: Math.ceil(Math.max(0, synchronized - confirmed)) })
    }
    const report = { timings, passed: timings.every(({ milliseconds }) => milliseconds <= 2_000) }
    await testInfo.attach('雙頁同步量測', { body: JSON.stringify(report), contentType: 'application/json' })
    console.log(`NF-01 ${JSON.stringify(report)}`)
    expect(timings).toHaveLength(10)
    expect(report.passed).toBe(true)
  })
})

test('FE-03 同一棋局經短暫斷線恢復後可認輸', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    // Arrange
    const code = await create(host)
    await join(guest, code)
    await Promise.all([checkRoom(host, code), checkRoom(guest, code)])
    const [first, second] = await start(host, guest)
    const player = first === host ? '小林' : '小周'
    const original = (page) => page.getByRole('gridcell', { name: `第 6 列第 4 欄，${player}` })
    await column(first, 4).click()
    await expectTurn(second, first)

    // Act 1
    await guest.context().setOffline(true)

    // Assert 1
    await expect(host.getByText('等待對手重連')).toBeVisible({ timeout: 10_000 })
    await expect(guest.getByText('重新連線中')).toBeVisible()
    for (const button of await columns(host).all()) await expect(button).toBeDisabled()
    await expect(original(host)).toBeVisible()

    // Act 2
    await guest.context().setOffline(false)
    await guest.reload()

    // Assert 2
    for (const page of [host, guest]) {
      await checkRoom(page, code)
      await expect(empty(page)).toHaveCount(41)
      await expect(original(page)).toBeVisible()
      await expect(page.getByText('第 2 手')).toBeVisible()
    }
    await expectTurn(second, first)

    // Act 3
    await guest.getByRole('button', { name: '離開對局' }).click({ timeout: 3_000 })
    await expect(guest.getByRole('dialog')).toContainText('離開這局會視為認輸。')
    await guest.getByRole('button', { name: '確認離開' }).click()

    // Assert 3
    const result = host.getByRole('region', { name: '對局結果' })
    await expect(result).toContainText('你贏了')
    await expect(result).toContainText('對手認輸')
    await expect(guest.getByRole('region', { name: '對局結果' })).toContainText('對手獲勝')
    for (const page of [host, guest]) {
      await expect(empty(page)).toHaveCount(41)
      await expect(original(page)).toBeVisible()
    }
  })
})

test('FE-04 等待回合時仍可聊天並重讀', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    // Arrange 準備雙頁空棋局及另一個房間
    const code = await create(host)
    await join(guest, code)
    await Promise.all([checkRoom(host, code), checkRoom(guest, code)])
    const [first, waiting] = await start(host, guest)
    const sender = waiting === host ? '小林' : '小周'
    const body = '<b>你好</b>'
    const chat = (page) => page.getByRole('region', { name: '聊天室' })
    const messages = (page) => chat(page).getByRole('listitem')
    const outsideContext = await browser.newContext({ baseURL })
    try {
      const outside = await outsideContext.newPage()
      await outside.goto('/')
      const outsideCode = await create(outside)
      expect(outsideCode).not.toBe(code)

      // Act 1 等候方傳送文字
      await waiting.getByLabel('訊息', { exact: true }).fill(body, { timeout: 3_000 })
      await waiting.getByRole('button', { name: '傳送', exact: true }).click()

      // Assert 1 送出者看到暱稱和完整原文
      await expect(messages(waiting)).toHaveCount(1)
      await expect(messages(waiting).getByText(sender, { exact: true })).toBeVisible()
      await expect(messages(waiting).getByText(body, { exact: true })).toBeVisible()

      // Act 2 查看對手及外房的訊息清單
      await expect(chat(first)).toBeVisible()
      await expect(chat(outside)).toBeVisible()

      // Assert 2 對手讀到一則純文字，外房維持空白
      await expect(messages(first)).toHaveCount(1)
      await expect(messages(first).getByText(body, { exact: true })).toBeVisible()
      await expect(messages(outside)).toHaveCount(0)

      // Act 3 對手重新整理
      await first.reload()

      // Assert 3 原房保留同一則訊息，盤面與回合維持原狀
      await checkRoom(first, code)
      await expect(messages(first)).toHaveCount(1)
      await expect(messages(first).getByText(sender, { exact: true })).toBeVisible()
      await expect(messages(first).getByText(body, { exact: true })).toBeVisible()
      for (const page of [first, waiting]) {
        await expect(empty(page)).toHaveCount(42)
        await expect(page.getByText('第 1 手')).toBeVisible()
      }
      await expectTurn(first, waiting)
    } finally {
      await outsideContext.close()
    }
  })
})
