import { expect, test } from '@playwright/test'

const button = (page, name) => page.getByRole('button', { name, exact: true })
const capture = async (page, view, width) => {
  if (process.env.ARENA_SHOTS) {
    await page.screenshot({ path: `prototype/qa/${view}-${width}.png`, fullPage: true })
  }
}

for (const width of [1280, 390]) {
  test(`UI-01 選擇模式、進場落子、連四與再玩（${width}）`, async ({ page }) => {
    // Arrange
    await page.setViewportSize({ width, height: 844 })
    const board = page.getByRole('grid')
    const move = n => button(page, `第 ${n} 欄`).click()
    const reduced = width === 390
    await page.emulateMedia({ reducedMotion: reduced ? 'reduce' : 'no-preference' })

    // Act 1
    await page.goto('/')

    // Assert 1
    await expect(page.locator('body')).toHaveCSS('background-color', 'rgb(7, 11, 18)', { timeout: 1500 })
    const robot = await button(page, '與機器人對戰').boundingBox()
    const local = await button(page, '雙人對戰').boundingBox()
    expect(width === 390 ? local.y > robot.y : local.x > robot.x).toBe(true)
    await expect(page.getByRole('heading', { name: '四子棋' })).toBeVisible()
    await capture(page, 'menu', width)

    // Act 2
    await button(page, '雙人對戰').click()
    await board.waitFor()
    const motion = await board.evaluate(el => el.getAnimations({ subtree: true }).length)
    await move(4)

    // Assert 2
    expect(motion > 0).toBe(!reduced)
    await expect(page.getByRole('gridcell', { name: /玩家 A$/ })).toHaveCount(1)
    await expect(page.getByText('第 2 手')).toBeVisible()
    const box = await board.boundingBox()
    expect(Math.abs(box.x + box.width / 2 - width / 2)).toBeLessThan(2)
    expect(box.y + box.height).toBeLessThanOrEqual(844)
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)

    // Act 3
    for (const n of [3, 5, 4, 6, 5]) await move(n)
    await button(page, '第 7 欄').hover()
    await expect(page.getByRole('img', { name: '落點預覽' })).toBeVisible()
    await capture(page, 'play', width)
    await move(7)

    // Assert 3
    const notice = page.getByRole('status', { name: '終局提示' })
    await expect(notice).toContainText('玩家 A')
    await expect(notice).toHaveCSS('border-left-color', 'rgb(252, 238, 9)')
    await notice.evaluate(el => Promise.all(el.getAnimations({ subtree: true }).map(a => a.finished)))
    expect((await notice.boundingBox()).y + (await notice.boundingBox()).height).toBeLessThanOrEqual(box.y)
    await capture(page, 'win', width)

    // Act 4
    await page.keyboard.press('Escape')
    await button(page, '再玩一局').click()

    // Assert 4
    await expect(page.getByRole('gridcell', { name: /空位$/ })).toHaveCount(42)
    await expect(page.getByText('第 1 手')).toBeVisible()
  })
}
