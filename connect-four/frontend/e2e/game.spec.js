import { expect, test } from '@playwright/test'
import { join } from 'node:path'

const board = (page) => page.getByRole('grid', { name: '四子棋棋盤' })
const emptyCells = (page) => board(page).getByRole('gridcell', { name: /空位$/ })
const player = (page, name) => page.getByRole('region', { name, exact: true })
const columnButton = (page, column) => page.getByRole('button', { name: `第 ${column} 欄`, exact: true })
const result = (page) => page.getByRole('region', { name: '對局結果' })

async function captureResult(page, filename) {
  const directory = process.env.CONNECT_FOUR_QA_SCREENSHOTS
  if (directory) {
    await page.screenshot({ path: join(directory, filename), fullPage: true, animations: 'disabled' })
  }
}

async function expectPlayInstructions(page) {
  await expect(page.getByText('選一欄落子，連成四顆就贏。', { exact: true })).toBeVisible()
  await expect(page.getByText('棋子會落在該欄最下方的空格。', { exact: true })).toBeVisible()
}

for (const mode of ['雙人對戰', '與機器人對戰']) {
  const layoutCase = mode === '雙人對戰' ? 'FE-01' : 'FE-06'
  test(`${layoutCase} QA-03 ${mode} 的桌面與手機版面`, async ({ page }) => {
    await page.goto('/')
    await page.getByRole('button', { name: mode }).click()
    await expect(board(page)).toBeVisible()
    for (const width of [1280, 390]) {
      await page.setViewportSize({ width, height: 844 })
      const top = await board(page).getByRole('gridcell').first().boundingBox()
      for (let number = 1; number <= 7; number++) {
        const label = await columnButton(page, number).locator('span').boundingBox()
        expect(label.y + label.height).toBeLessThanOrEqual(top.y)
      }
      await expect(page.getByRole('heading', { level: 1, name: '四子棋' })).toBeVisible()
      await expect(page.getByText('點選任一欄落子')).toBeVisible()
      await expect(page.getByText('7 欄 × 6 列')).toBeVisible()
      await expect(page.getByText('對局狀態')).toBeVisible()
      const players = page.getByRole('group', { name: '對局玩家' })
      await expect(players.getByRole('region')).toHaveCount(2)
      await expect(players.getByText('第 1 手')).toHaveCSS('color', 'rgb(255, 255, 255)')
      const restart = await page.getByRole('button', { name: '重新開始' }).boundingBox()
      const panel = await players.boundingBox()
      expect(restart.x).toBeCloseTo(panel.x, 0)
      expect(restart.width).toBeLessThan(panel.width)
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
    }
  })
}

async function openLocalGame(page) {
  await page.goto('/')
  await page.getByRole('button', { name: '雙人對戰' }).click()
}

async function openLocalGameWithFirstMove(page) {
  await openLocalGame(page)
  await columnButton(page, 4).click()
  await expect(player(page, '玩家 B').getByText('第 2 手')).toBeVisible()
}

test('FE-01 雙人完整對局並再玩', async ({ page }) => {
  // Arrange 準備
  await page.goto('/')

  // Act 1 進入雙人模式
  await expect(page.getByRole('button', { name: '與機器人對戰' })).toBeVisible()
  await page.getByRole('button', { name: '雙人對戰' }).click({ timeout: 5_000 })

  // Assert 1 盤面與玩家
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expectPlayInstructions(page)
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(player(page, '玩家 A')).toHaveAttribute('aria-current', 'true')
  await expect(player(page, '玩家 B')).toBeVisible()

  const moves = [1, 2, 1, 2, 1, 2]
  for (const [index, column] of moves.entries()) {
    // Act 2 交替落子
    await columnButton(page, column).click({ timeout: 5_000 })

    // Assert 2 回合與下一手
    const nextPlayer = index % 2 === 0 ? '玩家 B' : '玩家 A'
    await expect(player(page, nextPlayer)).toHaveAttribute('aria-current', 'true')
    await expect(player(page, nextPlayer).getByText(`第 ${index + 2} 手`)).toBeVisible()
  }

  // Act 3 完成連四
  await columnButton(page, 1).click({ timeout: 5_000 })

  // Assert 3 勝利與最後盤面
  await expect(board(page).getByRole('gridcell', { name: /玩家 [AB]$/ })).toHaveCount(7)
  for (const row of [3, 4, 5, 6]) {
    await expect(board(page).getByRole('gridcell', {
      name: `第 ${row} 列第 1 欄，玩家 A`,
    })).toBeVisible()
  }
  await expect(player(page, '玩家 A')).toBeVisible()
  await expect(player(page, '玩家 B')).toBeVisible()
  await expect(page.getByText('玩家 A 獲勝', { exact: true })).toBeVisible()
  for (let column = 1; column <= 7; column++) {
    await expect(columnButton(page, column)).toBeDisabled()
  }
  await captureResult(page, 'local-win.png')

  // Act 4 再玩一局
  await page.getByRole('button', { name: '再玩一局' }).click({ timeout: 5_000 })

  // Assert 4 同模式空盤
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(player(page, '玩家 A').getByText('第 1 手')).toBeVisible()
  await expect(page.getByText('玩家 A 獲勝', { exact: true })).toHaveCount(0)
})

// 長局逐幀等候前一手完成，避免連續點擊的重試退避累積超時。
async function playSequence(page, columns) {
  for (const column of columns) {
    const button = columnButton(page, column)
    await page.waitForFunction(control => !control.disabled, await button.elementHandle())
    await button.click()
  }
}

test('FE-01 雙人第 42 手填滿棋盤並連四時判勝', async ({ page }) => {
  // Arrange 準備
  await openLocalGame(page)
  const columns = [
    7, 3, 3, 3, 5, 5, 2, 2, 6, 2, 5, 1, 5, 4, 1, 2, 2, 6, 4, 4, 4,
    7, 7, 6, 1, 4, 2, 4, 3, 3, 3, 5, 1, 5, 7, 1, 1, 6, 7, 7, 6,
  ]
  await playSequence(page, columns)
  await expect(player(page, '玩家 B').getByText('第 42 手')).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(1)
  await expect(emptyCells(page)).toHaveAttribute('aria-label', '第 1 列第 6 欄，空位')
  await expect(result(page)).toHaveCount(0)

  // Act 執行
  await columnButton(page, 6).click()

  // Assert 驗證
  await expect(emptyCells(page)).toHaveCount(0)
  for (const column of [4, 5, 6, 7]) {
    await expect(board(page).getByRole('gridcell', {
      name: `第 1 列第 ${column} 欄，玩家 B`,
    })).toBeVisible()
  }
  await expect(result(page).getByRole('status')).toHaveText('玩家 B 獲勝')
})

test('FE-02 選欄預覽並垂直落子', async ({ page }) => {
  // Arrange 準備
  await openLocalGame(page)
  const column = columnButton(page, 4)
  const emptyTarget = board(page).getByRole('gridcell', { name: '第 6 列第 4 欄，空位' })
  const ring = emptyTarget.getByRole('img', { name: '落點預覽' })
  const waitingPiece = page.getByRole('img', { name: '玩家 A 待落棋子' })
  const currentTurn = player(page, '玩家 A').getByText('第 1 手')

  async function expectPreview() {
    await expect(ring).toHaveCSS('border-top-style', 'dashed')
    await expect(waitingPiece).toBeVisible()
    await expect(emptyTarget.locator('.drop-guide')).toHaveCSS('border-left-style', 'dashed')
    await expect(column).toHaveCSS('background-color', 'rgba(242, 231, 217, 0.14)')
    await expect(emptyCells(page)).toHaveCount(42)
    await expect(currentTurn).toBeVisible()
  }

  // Act 執行
  await column.hover()
  await expectPreview()

  await page.getByText('CONNECT FOUR').hover()
  await expect(ring).toHaveCount(0)
  for (let step = 0; step < 4; step++) {
    await page.keyboard.press('Tab')
  }
  await expect(column).toBeFocused()
  await expectPreview()

  // Act 按住焦點欄並拖離棋盤，放開時不確認落子
  const focusedBounds = await column.boundingBox()
  await page.mouse.move(focusedBounds.x + focusedBounds.width / 2, focusedBounds.y + focusedBounds.height / 2)
  await page.mouse.down()
  await page.getByText('CONNECT FOUR').hover()
  await page.mouse.up()
  await expect(column).toBeFocused()
  await expectPreview()

  const target = await ring.boundingBox()
  await page.evaluate(() => {
    window.dropFrames = new Promise((resolve) => {
      function measure() {
        const piece = document.querySelector('[role="gridcell"][data-row="6"][data-column="4"] .piece')
        const animation = piece?.getAnimations()[0]
        if (!animation) {
          requestAnimationFrame(measure)
          return
        }
        resolve(animation.effect.getKeyframes().map(({ transform }) => {
          const { m41, m42 } = new DOMMatrixReadOnly(transform)
          return [m41, m42]
        }))
      }
      requestAnimationFrame(measure)
    })
  })
  await page.keyboard.press('Enter')

  // Assert 驗證
  const frames = await page.evaluate(() => Promise.race([
    window.dropFrames,
    new Promise((resolve) => setTimeout(() => resolve([]), 2_000)),
  ]))
  expect(frames).toEqual([[0, expect.any(Number)], [0, 0]])
  expect(frames[0][1]).toBeLessThan(0)
  const occupant = board(page).getByRole('gridcell', { name: '第 6 列第 4 欄，玩家 A' })
  await expect(player(page, '玩家 B').getByText('第 2 手')).toBeVisible()
  const settled = await occupant.locator('.piece').boundingBox()
  expect(settled.x + settled.width / 2).toBeCloseTo(target.x + target.width / 2, 0)
  expect(settled.y + settled.height / 2).toBeCloseTo(target.y + target.height / 2, 0)

  // Act 用滑鼠改選第 5 欄，先確認預覽再落子
  await column.focus()
  const fifthColumn = columnButton(page, 5)
  await fifthColumn.hover()
  await expect(fifthColumn).toBeFocused()
  await expect(board(page).getByRole('gridcell', { name: '第 6 列第 5 欄，空位' })
    .getByRole('img', { name: '落點預覽' })).toBeVisible()
  await fifthColumn.click()
  await expect(player(page, '玩家 A').getByText('第 3 手')).toBeVisible()
  await expect(board(page).getByRole('gridcell', {
    name: '第 6 列第 5 欄，玩家 B',
  })).toBeVisible()

  // Act 用空白鍵確認滑鼠改選的欄
  await columnButton(page, 6).focus()
  await columnButton(page, 7).hover()
  await expect(board(page).getByRole('gridcell', { name: '第 6 列第 7 欄，空位' })
    .getByRole('img', { name: '落點預覽' })).toBeVisible()
  await page.keyboard.press('Space')
  await expect(board(page).getByRole('gridcell', {
    name: '第 6 列第 7 欄，玩家 A',
  })).toBeVisible()

  // Assert 棋盤外的焦點保持原處，純滑鼠仍可預覽
  await expect(player(page, '玩家 B').getByText('第 4 手')).toBeVisible()
  const restart = page.getByRole('button', { name: '重新開始' })
  await restart.focus()
  await columnButton(page, 2).hover()
  await expect(restart).toBeFocused()
  await expect(board(page).getByRole('gridcell', { name: '第 6 列第 2 欄，空位' })
    .getByRole('img', { name: '落點預覽' })).toBeVisible()
})

test('FE-03 進行中重新開始', async ({ page }) => {
  // Arrange 準備
  await openLocalGameWithFirstMove(page)

  // Act 執行
  await page.getByRole('button', { name: '重新開始' }).click({ timeout: 5_000 })

  // Assert 驗證
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(player(page, '玩家 A').getByText('第 1 手')).toBeVisible()
})

const fullColumnGames = [
  { mode: '雙人對戰', title: '雙人對局', first: '玩家 A', second: '玩家 B', clicks: 6 },
  { mode: '與機器人對戰', title: '單人對局', first: '你', second: '機器人', clicks: 3 },
]

for (const { mode, title, first, second, clicks } of fullColumnGames) {
  test(`FE-03 ${title}拒絕滿欄，且可重新開始`, async ({ page }) => {
    // Arrange 準備
    await page.goto('/')
    await page.getByRole('button', { name: mode, exact: true }).click()
    for (let move = 0; move < clicks; move++) {
      await columnButton(page, 4).click()
    }
    const firstPlayer = player(page, first)
    const nextTurn = firstPlayer.getByText('第 7 手')
    async function expectFullColumnAndSameTurn() {
      await expect(firstPlayer).toHaveAttribute('aria-current', 'true')
      await expect(nextTurn).toBeVisible()
      await expect(emptyCells(page)).toHaveCount(36)
      for (let row = 1; row <= 6; row++) {
        const name = row % 2 === 0 ? first : second
        await expect(board(page).getByRole('gridcell', {
          name: `第 ${row} 列第 4 欄，${name}`,
        })).toBeVisible()
      }
    }
    await expectFullColumnAndSameTurn()

    // Act 執行
    const fullColumn = columnButton(page, 4)
    await fullColumn.hover()
    await expect(fullColumn).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)')
    await expect(fullColumn.locator('span')).toHaveCSS('background-color', 'rgba(0, 0, 0, 0)')
    await expect(page.getByRole('img', { name: '落點預覽' })).toHaveCount(0)
    await expect(page.locator('.drop-guide')).toHaveCount(0)
    await fullColumn.click()

    // Assert 驗證
    await expect(page.getByRole('alert')).toHaveText('第 4 欄已滿，請選其他欄。')
    await expectFullColumnAndSameTurn()
    await columnButton(page, 7).click()
    await expect(board(page).getByRole('gridcell', { name: `第 6 列第 7 欄，${first}` })).toBeVisible()

    // Act 重新開始
    await page.getByRole('button', { name: '重新開始' }).click()

    // Assert 同模式空盤
    await expect(page.getByRole('heading', { name: title })).toBeVisible()
    await expect(emptyCells(page)).toHaveCount(42)
    await expect(firstPlayer.getByText('第 1 手')).toBeVisible()
  })
}

test('FE-04 關頁後從選單重新進入', async ({ page, context }) => {
  // Arrange 準備
  await openLocalGameWithFirstMove(page)
  const url = page.url()

  // Act 執行
  await page.close()
  const reopened = await context.newPage()
  await reopened.goto(url)

  // Assert 驗證
  await expect(board(reopened)).toHaveCount(0)
  await expect(reopened.getByRole('button', { name: '與機器人對戰' })).toBeVisible()
  await expect(reopened.getByRole('button', { name: '雙人對戰' })).toBeVisible()
})

test('FE-05 滿盤無連四時顯示和局', async ({ page }) => {
  // Arrange 準備
  await openLocalGame(page)
  const columns = [
    6, 3, 3, 4, 5, 7, 1, 7, 7, 2, 2, 6, 5, 3, 5, 7, 7, 1, 7, 5, 2,
    1, 5, 3, 6, 5, 1, 3, 2, 1, 1, 4, 6, 6, 6, 4, 3, 2, 4, 2, 4, 4,
  ]

  // Act 執行
  await playSequence(page, columns)

  // Assert 驗證
  const rows = ['ABABBAA', 'BBBAABA', 'AABABAB', 'BABBAAA', 'BAABABB', 'ABBBAAB']
  await expect(emptyCells(page)).toHaveCount(0)
  for (const [row, pieces] of rows.entries()) {
    await expect(board(page).getByRole('row').nth(row).getByRole('gridcell')).toHaveCount(7)
    for (const [column, participant] of [...pieces].entries()) {
      const name = `第 ${row + 1} 列第 ${column + 1} 欄，玩家 ${participant}`
      await expect(board(page).getByRole('gridcell', { name })).toBeVisible()
    }
  }
  await expect(page.getByRole('region', { name: '對局結果' })).toContainText('和局')
})

test('FE-06 機器人完整對局並再玩', async ({ page }) => {
  // Arrange 準備
  await page.goto('/')
  const you = player(page, '你')
  const robot = player(page, '機器人')
  const pieces = []
  async function expectPieces(...newPieces) {
    pieces.push(...newPieces)
    await expect(emptyCells(page)).toHaveCount(42 - pieces.length)
    for (const [row, column, name] of pieces) {
      await expect(board(page).getByRole('gridcell', {
        name: `第 ${row} 列第 ${column} 欄，${name}`,
      })).toBeVisible()
    }
  }

  // Act 1 進入單人對局
  await page.getByRole('button', { name: '與機器人對戰' }).click({ timeout: 5_000 })

  // Assert 1 空盤與先手
  await expect(page.getByRole('heading', { name: '單人對局' })).toBeVisible()
  await expectPlayInstructions(page)
  await expect(you.getByText('第 1 手')).toBeVisible()
  await expect(robot).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)

  // Act 2 玩家在第 4 欄落子
  await columnButton(page, 4).click()

  // Assert 2 機器人依序回手
  await expect(robot.getByText('思考中…')).toBeVisible()
  await expect(you.getByText('第 3 手')).toBeVisible()
  await expectPieces([6, 4, '你'], [5, 4, '機器人'])

  // Act 3 玩家在第 6 欄落子
  await columnButton(page, 6).click()

  // Assert 3 機器人回第 4 欄
  await expect(you.getByText('第 5 手')).toBeVisible()
  await expectPieces([6, 6, '你'], [4, 4, '機器人'])

  // Act 4 玩家在第 5 欄落子
  await columnButton(page, 5).click()

  // Assert 4 機器人堵第 3 欄
  await expect(you.getByText('第 7 手')).toBeVisible()
  await expect(you.getByText('輪到你下', { exact: true })).toBeVisible()
  await expectPieces([6, 5, '你'], [6, 3, '機器人'])

  // Act 5 玩家在第 7 欄連四
  await columnButton(page, 7).click()

  // Assert 5 玩家獲勝且沒有第 8 手
  await expectPieces([6, 7, '你'])
  await expect(page.getByText('你獲勝', { exact: true })).toBeVisible()
  for (let column = 1; column <= 7; column++) {
    await expect(columnButton(page, column)).toBeDisabled()
  }
  await captureResult(page, 'robot-win.png')

  // Act 6 在同模式再玩
  await page.getByRole('button', { name: '再玩一局' }).click()

  // Assert 6 回到空盤
  await expect(page.getByRole('heading', { name: '單人對局' })).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(you.getByText('第 1 手')).toBeVisible()
  await expect(page.getByText('你獲勝', { exact: true })).toHaveCount(0)
})

test('FE-07 由機器人模式切到雙人', async ({ page }) => {
  // Arrange 準備
  await page.goto('/')
  await page.getByRole('button', { name: '與機器人對戰' }).click()
  await columnButton(page, 4).click()
  await expect(player(page, '你').getByText('第 3 手')).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(40)
  const previousUrl = page.url()

  // Act 執行
  await page.getByRole('button', { name: '選擇模式' }).click({ timeout: 5_000 })
  await page.getByRole('button', { name: '雙人對戰' }).click()

  // Assert 驗證
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expect(player(page, '玩家 A').getByText('第 1 手')).toBeVisible()
  await expect(player(page, '玩家 B')).toBeVisible()
  await expect(player(page, '機器人')).toHaveCount(0)
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(page).toHaveURL(previousUrl)
})

test('FE-08 機器人先連四時顯示機器人獲勝', async ({ page }) => {
  // Arrange 準備
  await page.goto('/')
  await page.getByRole('button', { name: '與機器人對戰' }).click()

  // Act 執行
  for (const column of [1, 1, 2, 2]) {
    await columnButton(page, column).click()
  }

  // Assert 驗證
  await expect(emptyCells(page)).toHaveCount(34)
  for (const row of [3, 4, 5, 6]) {
    await expect(board(page).getByRole('gridcell', {
      name: `第 ${row} 列第 4 欄，機器人`,
    })).toBeVisible()
  }
  for (const [row, column] of [[6, 1], [5, 1], [6, 2], [5, 2]]) {
    await expect(board(page).getByRole('gridcell', {
      name: `第 ${row} 列第 ${column} 欄，你`,
    })).toBeVisible()
  }
  await expect(page.getByRole('region', { name: '對局結果' }).getByRole('status'))
    .toHaveText('機器人獲勝')
})
