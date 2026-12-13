import { expect, test } from '@playwright/test'

const board = (page) => page.getByRole('grid', { name: '四子棋棋盤' })
const emptyCells = (page) => board(page).getByRole('gridcell', { name: /空位$/ })
const player = (page, name) => page.getByRole('region', { name, exact: true })
const columnButton = (page, column) => page.getByRole('button', { name: `第 ${column} 欄`, exact: true })

async function openLocalGame(page) {
  await page.goto('/')
  await page.getByRole('button', { name: '雙人對戰' }).click()
}

test('FE-01 雙人完整對局並再玩', async ({ page }) => {
  // Arrange 準備
  await page.goto('/')

  // Act 1 進入雙人模式
  await expect(page.getByRole('button', { name: '與機器人對戰' })).toBeVisible()
  await page.getByRole('button', { name: '雙人對戰' }).click({ timeout: 5_000 })

  // Assert 1 盤面與玩家
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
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

  // Act 4 再玩一局
  await page.getByRole('button', { name: '再玩一局' }).click({ timeout: 5_000 })

  // Assert 4 同模式空盤
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(player(page, '玩家 A').getByText('第 1 手')).toBeVisible()
  await expect(page.getByText('玩家 A 獲勝', { exact: true })).toHaveCount(0)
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
})

test('FE-03 進行中重新開始', async ({ page }) => {
  // Arrange 準備
  await openLocalGame(page)
  await columnButton(page, 4).click()
  await expect(player(page, '玩家 B').getByText('第 2 手')).toBeVisible()

  // Act 執行
  await page.getByRole('button', { name: '重新開始' }).click({ timeout: 5_000 })

  // Assert 驗證
  await expect(page.getByRole('heading', { name: '雙人對局' })).toBeVisible()
  await expect(emptyCells(page)).toHaveCount(42)
  await expect(player(page, '玩家 A').getByText('第 1 手')).toBeVisible()
})

test('FE-04 關頁後從選單重新進入', async ({ page, context }) => {
  // Arrange 準備
  await openLocalGame(page)
  await columnButton(page, 4).click()
  await expect(player(page, '玩家 B').getByText('第 2 手')).toBeVisible()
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
