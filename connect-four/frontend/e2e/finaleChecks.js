import { expect } from '@playwright/test'

export const endingCard = page => page.getByRole('status', { name: '終局提示' })
export const winningRings = page => page.getByRole('gridcell').and(page.locator('[aria-description="致勝連線"]'))

// 不關閉動畫，直接比較亮圈與棋子的畫面，連顏色和明暗一起驗。
export async function expectStaticBoard(page) {
  const board = page.getByRole('grid')
  const initial = await board.screenshot({ animations: 'allow' })
  await page.evaluate(() => new Promise(resolve => {
    let frames = 0
    function sample() {
      if (++frames >= 9) resolve()
      else requestAnimationFrame(sample)
    }
    requestAnimationFrame(sample)
  }))
  const later = await board.screenshot({ animations: 'allow' })
  expect(later.equals(initial)).toBe(true)
}
