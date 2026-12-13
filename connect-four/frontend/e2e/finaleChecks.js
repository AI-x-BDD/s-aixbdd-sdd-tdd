import { expect } from '@playwright/test'

export const endingCard = page => page.getByRole('status', { name: '終局提示' })
export const winningRings = page => page.getByRole('gridcell').and(page.locator('[aria-description="致勝連線"]'))

// 逐幀核對棋盤與亮圈的呈現，避免把 PNG 邊緣的微小繪圖差異視為動畫。
export async function expectStaticBoard(page) {
  const stable = await page.getByRole('grid').evaluate(async grid => {
    function appearance() {
      return [grid, ...grid.querySelectorAll('*')].map(node => {
        const box = node.getBoundingClientRect()
        const style = getComputedStyle(node)
        return [box.x, box.y, box.width, box.height, style.opacity, style.filter,
          style.background, style.outline, style.boxShadow].join('|')
      }).join('\n')
    }

    const first = appearance()
    for (let frame = 0; frame < 12; frame++) {
      await new Promise(resolve => requestAnimationFrame(resolve))
      if (appearance() !== first) return false
    }
    return true
  })
  expect(stable).toBe(true)
}
