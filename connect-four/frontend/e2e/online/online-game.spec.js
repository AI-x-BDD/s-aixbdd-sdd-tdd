import { chromium, expect, test } from '@playwright/test'
import { observeDrops, observeFirstFrame } from '../observeDrops.js'
import { listen } from '../listen.js'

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

async function join(page, code, name = '小周') {
  await page.getByRole('button', { name: '線上雙人' }).click({ timeout: 3_000 })
  await page.getByRole('button', { name: '加入', exact: true }).click()
  await page.getByLabel('暱稱').fill(name)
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

test('FE-01 準備大廳的按鈕在兩種寬度及狀態下都有間距', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host))
    const ready = host.getByRole('button', { name: '準備', exact: true })
    const leave = host.getByRole('button', { name: '離開房間' })

    async function checkSpacing() {
      for (const width of [1280, 390]) {
        await host.setViewportSize({ width, height: 844 })
        await expect(ready).toBeVisible()
        await expect(leave).toBeVisible()
        const left = await ready.boundingBox()
        const right = await leave.boundingBox()
        expect.soft(right.x - left.x - left.width, width + 'px 按鈕間距').toBeGreaterThan(0)
      }
    }

    await expect(ready).toBeEnabled()
    await checkSpacing()
    await ready.click()
    await expect(host.getByText('等待對手準備')).toBeVisible()
    await expect(ready).toBeDisabled()
    await checkSpacing()
  })
})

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
      await column(first, 1).hover()
      const label = await column(first, 1).locator('span').boundingBox()
      const cell = await first.getByRole('gridcell').first().boundingBox()
      expect(label.y + label.height).toBeLessThanOrEqual(cell.y)
      await expect(first.locator('.drop-guide')).toBeVisible()
      await expect(second.locator('.drop-guide')).toHaveCount(0)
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
    // Arrange 準備測試情境
    const code = await create(host)
    await join(guest, code)
    await Promise.all([checkRoom(host, code), checkRoom(guest, code)])
    const [first, second] = await start(host, guest)
    const player = first === host ? '小林' : '小周'
    const original = (page) => page.getByRole('gridcell', { name: `第 6 列第 4 欄，${player}` })
    await column(first, 4).click()
    await expectTurn(second, first)

    // Act 1 執行操作
    await guest.context().setOffline(true)

    // Assert 1 驗證結果
    for (const [page, reason] of [[host, '等待對手重連'], [guest, '重新連線中…']]) {
      const pause = page.getByRole('status').filter({ hasText: '對局暫停' })
      await expect(pause).toContainText('對局暫停・第 2 手', { timeout: 10_000 })
      await expect(pause).toContainText(reason)
      await expect(pause).toHaveCSS('background-color', 'rgb(255, 240, 223)')
      const banner = await pause.boundingBox()
      const grid = await page.getByRole('grid').boundingBox()
      expect(banner.y + banner.height).toBeLessThanOrEqual(grid.y)
      await expect(page.getByText(/輪到你|輪到對手/)).toHaveCount(0)
      for (const button of await columns(page).all()) await expect(button).toBeDisabled()
      await expect(original(page)).toBeVisible()
      await test.info().attach(reason, { body: await page.screenshot({ fullPage: true }), contentType: 'image/png' })
    }

    // Act 2 執行操作
    await guest.context().setOffline(false)
    await guest.reload()

    // Assert 2 驗證結果
    for (const page of [host, guest]) {
      await checkRoom(page, code)
      await expect(empty(page)).toHaveCount(41)
      await expect(original(page)).toBeVisible()
      await expect(page.getByText('第 2 手')).toBeVisible()
      await expect(page.getByText(/對局暫停|等待對手重連|重新連線中/)).toHaveCount(0)
    }
    await expectTurn(second, first)

    // Act 3 執行操作
    await guest.getByRole('button', { name: '離開對局' }).click({ timeout: 3_000 })
    await expect(guest.getByRole('dialog')).toContainText('離開這局會視為認輸。')
    await guest.getByRole('button', { name: '確認離開' }).click()

    // Assert 3 驗證結果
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

test('FE-03 重連逾時後雙方看見各自的結果', async ({ browser, baseURL }) => {
  // Arrange
  test.setTimeout(55_000)
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host))
    await start(host, guest)

    // Act 1
    await guest.context().setOffline(true)

    // Assert 1
    await expect(host.getByText('等待對手重連')).toBeVisible({ timeout: 10_000 })
    await expect(host.getByRole('region', { name: '對局結果' }))
      .toHaveText('你贏了・對手重連逾時', { timeout: 35_000 })
    await expect(endingCard(host)).toContainText('對手重連逾時')
    await expect(winningSeat(host)).toContainText('小林')
    await expect(winningRings(host)).toHaveCount(0)

    // Act 2
    await guest.context().setOffline(false)

    // Assert 2
    await expect(guest.getByRole('region', { name: '對局結果' })).toHaveText('對手獲勝・你重連逾時')
    for (const page of [host, guest]) {
      await expect(page.getByText(/對局暫停|等待對手重連|重新連線中|輪到你|輪到對手/)).toHaveCount(0)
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
    const body = '<b>好棋</b>'
    const chat = (page) => page.getByRole('region', { name: '聊天室' })
    const messages = (page) => chat(page).getByRole('listitem')

    async function expectSentMessage(page) {
      const list = messages(page)
      await expect(list).toHaveCount(1)
      await expect(list.getByText(sender, { exact: true })).toBeVisible()
      const text = list.locator('span')
      await expect(text).toHaveText('好棋')
      await expect(text).toHaveCSS('font-weight', '400')
      await expect(text.locator('*')).toHaveCount(0)
    }

    const outsideContext = await browser.newContext({ baseURL })
    try {
      const outside = await outsideContext.newPage()
      await outside.goto('/')
      const outsideCode = await create(outside)
      expect(outsideCode).not.toBe(code)

      // Act 1 等候方傳送文字
      await waiting.getByLabel('訊息', { exact: true }).fill(body, { timeout: 3_000 })
      await waiting.getByRole('button', { name: '傳送', exact: true }).click()

      // Assert 1 送出者看到暱稱及一般字重的純文字
      await expectSentMessage(waiting)

      // Act 2 查看對手及外房的訊息清單
      await expect(chat(first)).toBeVisible()
      await expect(chat(outside)).toBeVisible()

      // Assert 2 對手讀到一則純文字，外房維持空白
      await expectSentMessage(first)
      await expect(messages(outside)).toHaveCount(0)

      // Act 3 雙方重新整理
      await Promise.all([first.reload(), waiting.reload()])

      // Assert 3 原房保留同一則訊息，盤面與回合維持原狀
      for (const page of [first, waiting]) {
        await checkRoom(page, code)
        await expectSentMessage(page)
        await expect(empty(page)).toHaveCount(42)
        await expect(page.getByText('第 1 手')).toBeVisible()
      }
      await expectTurn(first, waiting)
    } finally {
      await outsideContext.close()
    }
  })
})

for (const joining of [false, true]) {
  test(`FE-01 回應遺失後重試${joining ? '加入' : '建房'}沿用原操作`, async ({ page, browser, baseURL }) => {
    const host = await browser.newPage({ baseURL })
    try {
      await host.goto('/')
      const code = joining ? await create(host) : null
      await page.goto('/')
      const path = joining ? '/api/online/rooms/join' : '/api/online/rooms'
      let original
      await page.route(path, async route => {
        const accepted = await route.fetch()
        original = await accepted.json()
        await route.abort()
      }, { times: 1 })
      if (joining) {
        await join(page, code)
      } else {
        await page.getByRole('button', { name: '線上雙人' }).click()
        await page.getByLabel('暱稱').fill('小林')
        await page.getByRole('button', { name: '建立房間' }).click()
      }
      await expect(page.getByText('連線中斷', { exact: true })).toBeVisible()
      await expect(page.getByLabel('暱稱')).not.toBeEditable()
      await page.getByText('稍後處理').click()
      await page.getByRole('button', { name: '線上雙人' }).click()
      await expect(page.getByText('連線中斷', { exact: true })).toBeVisible()
      await page.reload()
      const replay = page.waitForResponse(r => r.url().endsWith(path))
      await page.getByRole('button', { name: joining ? '重試加入房間' : '重試建立房間' }).click()
      expect((await (await replay).json()).receipt).toEqual(original.receipt)
      await expect(roomCode(page)).toHaveText(original.room.roomCode)
    } finally {
      await host.close()
    }
  })
}

for (const [code, title] of [
  ['MISSING_CREDENTIAL', '無法確認你的身分'],
  ['SEAT_ALREADY_BOUND', '已有房間紀錄'],
  ['OPERATION_MISMATCH', '操作內容已變更'],
]) {
  test(`FE-01 明確拒絕後保留輸入：${title}`, async ({ page }) => {
    await page.goto('/')
    await page.route('/api/online/rooms', route => route.fulfill({
      status: code === 'MISSING_CREDENTIAL' ? 401 : 409,
      json: { code, message: '請確認' },
    }), { times: 1 })
    await page.getByRole('button', { name: '線上雙人' }).click()
    await page.getByLabel('暱稱').fill('小林')
    await page.getByText('建立房間', { exact: true }).click()
    await expect(page.getByText(title, { exact: true })).toBeVisible({ timeout: 2000 })
    await expect(page.getByText('重試建立房間')).toHaveCount(0)
    await expect(page.getByText('返回原房間')).toHaveCount(0)
    if (code === 'OPERATION_MISMATCH') {
      await page.getByText('返回', { exact: true }).click()
    } else {
      await page.getByText('使用新身分', { exact: true }).click()
      await page.getByText('取消', { exact: true }).click()
      await expect(page.getByText(title, { exact: true })).toBeVisible()
      await page.getByText('使用新身分', { exact: true }).click()
      await page.getByText('確認使用新身分', { exact: true }).click()
    }
    await expect(page.getByLabel('暱稱')).toHaveValue('小林')
    await expect(page.getByText(title, { exact: true })).toHaveCount(0)
  })
}

test('FE-04 訊息衝突同步後保留草稿', async ({ page }) => {
  await page.goto('/')
  await create(page)
  await page.route('**/messages', route => route.fulfill({
    status: 409, json: { code: 'OPERATION_MISMATCH', message: '請確認' },
  }), { times: 1 })
  const draft = page.getByLabel('訊息', { exact: true })
  await draft.fill('好棋')
  await page.getByText('傳送', { exact: true }).click()
  await expect(page.getByText('操作內容已變更')).toBeVisible({ timeout: 2000 })
  await page.getByText('更新房間狀態').click()
  await expect(page.getByText('操作內容已變更')).toHaveCount(0)
  await expect(draft).toHaveValue('好棋')
})

test('FE-01 同名玩家能辨認空席、準備、補位及先後手', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    const code = await create(host)
    const members = page => page.getByRole('region', { name: '房間玩家' })
    await expect(members(host)).toContainText('B 席空位', { timeout: 2000 })
    await guest.getByText('線上雙人', { exact: true }).click()
    await guest.getByText('加入', { exact: true }).click()
    await guest.getByLabel('暱稱').fill('小林')
    await guest.getByLabel('房碼').fill(code)
    await guest.getByText('加入房間', { exact: true }).click()
    await guest.getByRole('button', { name: '準備', exact: true }).click()
    await expect(members(host)).toContainText('B 席小林已準備')
    await expect(members(guest)).toContainText('B 席小林（你）已準備')
    await host.getByText('離開房間').click()
    await expect(members(guest)).toContainText('A 席空位')
    await expect(members(guest)).toContainText('B 席小林（你）未準備')
    await join(host, code)
    const [first, second] = await start(host, guest)
    for (const [page, order] of [[first, '先手'], [second, '後手']]) {
      await expect(members(page).getByRole('listitem').filter({ hasText: '（你）' })).toContainText(order)
    }
  })
})

test('FE-01 檢查暱稱與房碼邊界並保留原輸入', async ({ page }) => {
  await page.goto('/')
  await page.getByText('線上雙人', { exact: true }).click()
  await page.getByText('加入', { exact: true }).click()
  const name = page.getByLabel('暱稱')
  const code = page.getByLabel('房碼')
  for (const [nickname, invitation] of [['   ', '  '], ['甲'.repeat(256), 'X'.repeat(17)]]) {
    await name.fill(nickname)
    await code.fill(invitation)
    await page.getByText('加入房間', { exact: true }).click()
    await expect(page.getByText('請輸入 1 至 255 字的暱稱')).toBeVisible({ timeout: 2000 })
    await expect(page.getByText('請輸入 1 至 16 字的房碼')).toBeVisible()
    await expect(name).toHaveValue(nickname)
    await expect(code).toHaveValue(invitation)
  }
  await name.fill('甲'.repeat(255))
  await code.fill('X'.repeat(16))
  await page.getByText('加入房間', { exact: true }).click()
  await expect(page.getByText('找不到房間或房碼已失效')).toBeVisible()
})

test('FE-01 窄畫面落子拒絕原因出現在棋盤上方', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host))
    const [actor] = await start(host, guest)
    await actor.setViewportSize({ width: 390, height: 844 })
    await actor.route('**/moves', route => route.fulfill({
      status: 409, json: { code: 'STALE_TURN', message: '棋盤已更新，請再選欄' },
    }), { times: 1 })
    await column(actor, 2).click()
    const alert = actor.getByRole('alert')
    await expect(alert).toHaveText('棋盤已更新，請再選欄')
    const message = await alert.boundingBox()
    const grid = await actor.getByRole('grid').boundingBox()
    expect(message.y + message.height).toBeLessThan(grid.y)
    await expect(empty(actor)).toHaveCount(42)
    await column(actor, 3).click()
    await expect(alert).toHaveCount(0)
  })
})

test('FE-04 聊天已寫入但回應為 502 時重送只保留一則', async ({ page }) => {
  await page.goto('/')
  await create(page)
  await page.route('**/messages', async route => {
    const saved = await route.fetch()
    expect(saved.ok()).toBe(true)
    await route.fulfill({ status: 502, contentType: 'text/html', body: '<p>Bad Gateway</p>' })
  }, { times: 1 })
  const draft = page.getByLabel('訊息', { exact: true })
  const send = page.getByText('傳送', { exact: true })
  await draft.fill('早安')
  await send.click()
  await expect(page.getByRole('listitem').filter({ hasText: '早安' })).toHaveCount(1)
  await expect(draft).toHaveValue('早安')
  await send.click()
  await expect(draft).toHaveValue('')
  await expect(page.getByRole('listitem').filter({ hasText: '早安' })).toHaveCount(1)
})

test('FE-04 移除巢狀範本標籤時保留內文及順序', async ({ page }) => {
  await page.goto('/')
  await create(page)
  await page.getByLabel('訊息', { exact: true }).fill('前<template><b>好棋</b><template>！</template></template>後')
  await page.getByText('傳送', { exact: true }).click()
  const body = page.getByRole('region', { name: '聊天室' }).getByRole('listitem').locator('span')
  await expect(body).toHaveText('前好棋！後', { timeout: 2000 })
  await expect(body.locator('*')).toHaveCount(0)
})

test('FE-03 同步請求無回應時停用落子，恢復後重讀原回合', async ({ browser, baseURL }) => {
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host))
    const [actor, waiting] = await start(host, guest)
    // 攔住下一次報到，不提供回應。後續請求直接連回真實服務。
    await actor.route('**/sync', () => {}, { times: 1 })
    await expect(actor.getByText('重新連線中…', { exact: true })).toBeVisible({ timeout: 7500 })
    await expect(column(actor, 1)).toBeDisabled()
    await expect(turn(actor)).toHaveCount(0)
    await expectTurn(actor, waiting)
    await expect(empty(actor)).toHaveCount(42)
  })
})

function expectAcceleration(fall) {
  const start = fall[0]
  const end = fall.at(-1)
  const middle = fall[Math.floor(fall.length / 2)]
  const elapsed = (middle.time - start.time) / (end.time - start.time)
  const travel = (middle.offset - start.offset) / (end.offset - start.offset)
  expect(travel).toBeLessThan(elapsed)
}

const seatsOf = page => page.getByRole('region', { name: '房間玩家' }).locator('li strong').allTextContents()

async function openWithSound(host, guest) {
  for (const page of [host, guest]) {
    await page.addInitScript(listen)
    await page.reload()
  }
  await join(guest, await create(host))
}

for (const width of [1280, 390]) {
  test(`FE-01 雙頁確認、撞擊與復原：${width} 雙頁確認時外框固定，只有新落子帶來撞擊`, async ({ browser, baseURL }) => {
    // Arrange：雙頁空盤
    await twoPlayers(browser, baseURL, async (host, guest) => {
      await openWithSound(host, guest)
      const players = await start(host, guest)
      const [first, second] = players
      for (const page of players) {
        await page.setViewportSize({ width, height: 1100 })
        await observeDrops(page)
      }
      const top = page => page.getByRole('grid').evaluate(grid => grid.parentElement.getBoundingClientRect().top + scrollY)
      const seats = await Promise.all(players.map(seatsOf))
      const before = await top(first)
      let release
      const waiting = new Promise(resolve => { release = resolve })
      await first.route('**/moves', async route => {
        await waiting
        await route.continue()
      }, { times: 1 })

      // Act 1：等候伺服器確認
      await column(first, 4).click()
      await first.getByText('正在確認落子…').waitFor()
      const during = await top(first)
      release()

      // Assert 1
      console.log({ width, before, during })
      expect(during).toBe(before)
      for (const page of players) {
        await expect.poll(() => page.evaluate(() => window.drops.hits[0]?.recovery)).toBe(true)
        const { hits, falls } = await page.evaluate(() => window.drops)
        expectAcceleration(falls[0])
        expect(hits[0]).toMatchObject({ tilt: 0, bounced: true })
        expect(hits[0].depth).toBeGreaterThan(0)
        expect(await seatsOf(page)).toEqual(seats[players.indexOf(page)])
      }

      // Act 2：疊子後分別下左右欄
      for (const [player, number] of [[second, 4], [first, 1], [second, 7]]) {
        await column(player, number).click()
      }

      // Assert 2
      for (const page of players) {
        await expect.poll(() => page.evaluate(() => window.drops.hits.length)).toBe(4)
        await expect.poll(() => page.evaluate(() => window.drops.hits.at(-1).recovery)).toBe(true)
        const { hits, falls, rebounds, positions } = await page.evaluate(() => window.drops)
        console.log(width, hits, Math.max(...positions) - Math.min(...positions))
        const audio = await page.evaluate(() => ({ count: window.notes.length, peak: window.outputPeak }))
        console.log('雙頁輸出', width, audio)
        expect(audio.count).toBe(8)
        expect(audio.peak).toBeGreaterThan(.01)
        expect(new Set(positions).size).toBe(1)
        expect(falls).toHaveLength(4)
        falls.forEach(expectAcceleration)
        expect(rebounds).toHaveLength(4)
        expect(hits.every(hit => hit.recovery && hit.depth > 0)).toBe(true)
        expect(hits[0].tilt).toBe(0)
        expect(hits[1].depth).toBeLessThan(hits[0].depth)
        expect(hits[2].tilt).toBeLessThan(0)
        expect(hits[3].tilt).toBeGreaterThan(0)
      }

      // Act 3：重整
      await first.reload()

      // Assert 3
      await expect(empty(first)).toHaveCount(38)
      await expect(first.getByRole('grid').locator('.piece')).toHaveCount(4)
      expect(await first.getByRole('grid').evaluate(grid => grid.getAnimations({ subtree: true }).length)).toBe(0)
      expect(await first.evaluate(() => window.notes)).toEqual([])
      expect(await Promise.all(players.map(seatsOf))).toEqual(seats)

      // Act 4：減少動態
      await first.emulateMedia({ reducedMotion: 'reduce' })
      await observeDrops(first)
      await observeFirstFrame(first, 2)
      await column(first, 2).click()

      // Assert 4
      const landing = await first.evaluate(() => window.firstFrame)
      expect(Math.abs(landing.offset)).toBeLessThan(1)
      expect(landing.animations).toBe(0)
      await expect(empty(first)).toHaveCount(37)
      await expect(turn(first)).toHaveText('輪到對手')
      expect(await first.getByRole('grid').evaluate(grid => grid.getAnimations({ subtree: true }).length)).toBe(0)
      expect(await first.evaluate(() => window.drops.hits)).toEqual([])
      expect(await top(first)).toBe(before)
      expect(await Promise.all(players.map(seatsOf))).toEqual(seats)
    })
  })
}

test('FE-01 雙頁確認、撞擊與復原：拒絕、提示換行及短暫失聯不產生位移或補播', async ({ browser, baseURL }) => {
  // Arrange
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await openWithSound(host, guest)
    const [actor] = await start(host, guest)
    await actor.setViewportSize({ width: 390, height: 844 })
    await observeDrops(actor)

    // Act 1
    await actor.route('**/moves', route => route.fulfill({
      status: 409, json: { code: 'STALE_TURN', message: '棋盤已更新，請確認目前顯示的回合與棋盤是否正確，再重新選擇一個欄位。' },
    }), { times: 1 })
    await column(actor, 4).click()

    // Assert 1
    await expect(actor.getByRole('alert')).toBeVisible()
    await expect(empty(actor)).toHaveCount(42)

    // Act 2
    await actor.route('**/sync', route => route.abort(), { times: 1 })

    // Assert 2
    await expect(actor.getByText('重新連線中…')).toBeVisible()
    await expect(column(actor, 4)).toBeEnabled()
    const result = await actor.evaluate(() => ({
      delta: Math.max(...window.drops.positions) - Math.min(...window.drops.positions),
      hits: window.drops.hits.length,
      sounds: window.notes.length,
    }))
    console.log('失敗與重連', result)
    expect(result).toEqual({ delta: 0, hits: 0, sounds: 0 })
  })
})

for (const ending of ['繼續', '認輸']) {
  test(`FE-01 雙頁確認、撞擊與復原：從大廳直接收到第一手（${ending}）`, async ({ browser, baseURL }) => {
    // Arrange
    await twoPlayers(browser, baseURL, async (host, guest) => {
      const resign = ending === '認輸'
      await openWithSound(host, guest)
      await host.getByRole('button', { name: '準備', exact: true }).click()
      await expect(host.getByText('等待對手準備')).toBeVisible()
      // 控制回應時間點，讓後手下一次看見的局面已經有一顆棋。
      for (const page of [host, guest]) {
        await page.route(/\/(ready|sync)$/, async route => {
          const response = await route.fetch()
          const json = await response.json()
          const snapshot = json.room ?? json
          const hold = snapshot.game && (snapshot.game.moveCount === 0 || (resign && !snapshot.game.result))
          if (hold && snapshot.youMemberId !== snapshot.game.firstMemberId) {
            snapshot.game = null
            snapshot.status = 'waiting'
          }
          await route.fulfill({ response, json })
        })
      }

      // Act 1
      await guest.getByRole('button', { name: '準備', exact: true }).click()
      const first = await Promise.race([host, guest].map(async page => {
        await column(page, 4).waitFor()
        return page
      }))
      await column(first, 4).click()
      if (resign) {
        await first.getByRole('button', { name: '離開對局' }).click()
        await first.getByRole('button', { name: '確認離開' }).click()
      }

      // Assert 1
      const other = first === host ? guest : host
      await expect(empty(other)).toHaveCount(41)
      if (resign) await expect(other.getByRole('region', { name: '對局結果' })).toContainText('對手認輸')
      else await expect(column(other, 4)).toBeEnabled()
      await expect.poll(() => other.evaluate(() => window.notes.filter(note => note.duration < .4).length),
        { timeout: 1500 }).toBe(2)
      if (resign) {
        await expect(endingCard(other)).toContainText('對手認輸')
        await expect(winningRings(other)).toHaveCount(0)
        expect(await other.evaluate(() => window.notes.length)).toBe(3)
      }
    })
  })
}

test('FE-01 雙頁確認、撞擊與復原：對手恢復後立刻下棋仍能看到新手', async ({ browser, baseURL }) => {
  // Arrange
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await openWithSound(host, guest)
    const [first, other] = await start(host, guest)
    await observeDrops(other)

    // Act 1
    await first.context().setOffline(true)

    // Assert 1
    await expect(other.getByText('等待對手重連')).toBeVisible({ timeout: 10000 })
    expect(await other.evaluate(() => window.notes.length)).toBe(0)

    // Act 2：下一份同步資料同時帶回恢復狀態與新手
    let release
    const gate = new Promise(resolve => { release = resolve })
    await other.route('**/sync', async route => {
      await gate
      await route.continue()
    }, { times: 1 })
    await first.context().setOffline(false)
    await column(first, 4).click()
    await first.getByRole('gridcell', { name: /^第 6 列第 4 欄，(小林|小周)$/ }).waitFor()
    release()

    // Assert 2
    await expect(empty(other)).toHaveCount(41)
    await expect(column(other, 4)).toBeEnabled()
    expect(await other.evaluate(() => window.notes.length)).toBe(2)
    expect(await other.evaluate(() => window.drops.hits.length)).toBe(1)
  })
})

test('FE-01 雙頁確認、撞擊與復原：重整不補播，允許播放時能聽見對手下一手', async ({ baseURL }) => {
  // Arrange
  const browser = await chromium.launch({ args: ['--autoplay-policy=no-user-gesture-required'] })
  try {
    await twoPlayers(browser, baseURL, async (host, guest) => {
      await openWithSound(host, guest)
      const [first, other] = await start(host, guest)

      // Act 1
      await other.reload()

      // Assert 1
      await expect(empty(other)).toHaveCount(42)
      expect(await other.evaluate(() => window.notes)).toEqual([])

      // Act 2
      await column(first, 4).click()

      // Assert 2
      await expect(empty(other)).toHaveCount(41)
      await expect(column(other, 4)).toBeEnabled()
      expect(await other.evaluate(() => window.notes.length)).toBe(2)
    })
  } finally {
    await browser.close()
  }
})

const endingCard = page => page.getByRole('status', { name: '終局提示' })
const winningRings = page => page.getByRole('gridcell').and(page.locator('[aria-description="致勝連線"]'))
const winningSeat = page => page.getByRole('region', { name: '房間玩家' }).getByRole('listitem')
  .filter({ hasText: '勝方' })

test('FE-02 雙方確認同一勝方：關閉後及重整不重播', async ({ browser, baseURL }) => {
  // Arrange
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await host.setViewportSize({ width: 1280, height: 1100 })
    await guest.setViewportSize({ width: 390, height: 844 })
    await openWithSound(host, guest)
    const players = await start(host, guest)
    const [first, second] = players
    const name = first === host ? '小林' : '小周'
    const seat = await first.getByRole('region', { name: '房間玩家' }).getByRole('listitem')
      .filter({ hasText: name }).locator('small').innerText()

    // Act 1
    for (const c of [1, 2, 1, 2, 1, 2, 1]) await column(c === 1 ? first : second, c).click()

    // Assert 1
    const frequencies = []
    for (const page of players) {
      await expect(endingCard(page)).toContainText(page === first ? '你贏了！' : '對手獲勝！', { timeout: 2500 })
      await expect(endingCard(page)).toContainText(`${name}（${seat}）完成連四`)
      await expect(winningSeat(page)).toHaveCount(1)
      await expect(winningSeat(page)).toContainText(name)
      await expect(winningSeat(page)).toContainText(seat)
      await expect(winningSeat(page)).toHaveCSS('outline-width', '3px')
      await expect(winningRings(page)).toHaveCount(4)
      const notes = await page.evaluate(() => window.notes)
      expect(notes).toHaveLength(15)
      expect(notes.at(-1).duration).toBeGreaterThan(.4)
      frequencies.push(notes.at(-1).crossings)
      await endingCard(page).evaluate(el => Promise.all(el.getAnimations({ subtree: true }).map(a => a.finished)))
      const card = await endingCard(page).boundingBox()
      const grid = await page.getByRole('grid').boundingBox()
      expect(card.y + card.height).toBeLessThanOrEqual(grid.y)
    }
    expect(frequencies[0]).toBeGreaterThan(frequencies[1])
    const directory = process.env.FINALE_SCREENSHOTS
    if (directory) {
      for (const page of players) {
        await page.screenshot({ path: `${directory}/online-${page.viewportSize().width}.png`, fullPage: true })
      }
    }

    // Act 2
    await Promise.all(players.map(page => page.getByRole('button', { name: '關閉終局提示' }).click()))
    for (let i = 0; i < 2; i++) {
      await Promise.all(players.map(page => page.waitForResponse('**/sync')))
    }

    // Assert 2
    for (const page of players) {
      await expect(endingCard(page)).toHaveCount(0)
      await expect(winningSeat(page)).toContainText(name)
      await expect(winningSeat(page)).toContainText(seat)
      expect(await page.evaluate(() => window.notes.length)).toBe(15)
    }

    // Act 3
    await Promise.all(players.map(page => page.reload()))

    // Assert 3
    for (const page of players) {
      await expect(page.getByRole('region', { name: '對局結果' })).toContainText(name)
      await expect(winningSeat(page)).toHaveCount(1)
      await expect(winningSeat(page)).toContainText(name)
      await expect(winningSeat(page)).toContainText(seat)
      await expect(winningRings(page)).toHaveCount(4)
      expect(await page.getByRole('grid').evaluate(grid => grid.getAnimations({ subtree: true }).length)).toBe(0)
      await expect(endingCard(page)).toHaveCount(0)
      expect(await page.evaluate(() => window.notes.length)).toBe(0)
    }
  })
})

test('FE-02 雙方確認同一勝方：同名認輸以席位區分', async ({ browser, baseURL }) => {
  // Arrange
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host), '小林')
    await start(host, guest)

    // Act 1
    await host.getByRole('button', { name: '離開對局' }).click()
    await host.getByRole('button', { name: '確認離開' }).click()

    // Assert 1
    for (const page of [host, guest]) {
      await expect(endingCard(page)).toContainText('小林（B 席）獲勝')
      await expect(endingCard(page)).toContainText(page === host ? '你已認輸' : '對手認輸')
      await expect(winningSeat(page)).toHaveCount(1)
      await expect(winningSeat(page)).toContainText('B 席')
      await expect(winningRings(page)).toHaveCount(0)
    }
  })
})

test('FE-02 雙方確認同一勝方：作廢不標記勝方', async ({ browser, baseURL }) => {
  // Arrange
  test.setTimeout(50000)
  await twoPlayers(browser, baseURL, async (host, guest) => {
    await join(guest, await create(host))
    await start(host, guest)
    const contexts = [host.context(), guest.context()]

    // Act 1：雙方都超過真實後端的 30 秒期限才恢復網路
    await Promise.all(contexts.map(context => context.setOffline(true)))
    await host.waitForTimeout(31500)
    await Promise.all(contexts.map(context => context.setOffline(false)))

    // Assert 1
    for (const page of [host, guest]) {
      await expect(endingCard(page)).toContainText('對局作廢')
      await expect(winningSeat(page)).toHaveCount(0)
      await expect(winningRings(page)).toHaveCount(0)
    }
  })
})
