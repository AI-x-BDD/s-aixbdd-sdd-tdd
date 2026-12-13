import { expect, test } from '@playwright/test'

const board = (page) => page.getByRole('grid', { name: '四子棋棋盤' })
const emptyCells = (page) => board(page).getByRole('gridcell', { name: /空位$/ })
const player = (page, name) => page.getByRole('region', { name, exact: true })
const columnButton = (page, column) => page.getByRole('button', { name: `第 ${column} 欄`, exact: true })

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
