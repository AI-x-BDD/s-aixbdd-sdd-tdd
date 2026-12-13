import { test, expect } from '@playwright/test'

test('UI-03 手機版標題完整顯示在玩家列上方', async ({ page }) => {
  // Arrange
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')

  // Act
  await page.getByRole('button', { name: '雙人對戰', exact: true }).click()
  await page.getByRole('grid').waitFor()

  // Assert
  const title = await page.getByRole('heading', { name: '四子棋' }).boundingBox()
  const players = await page.getByRole('group', { name: '對局玩家' }).boundingBox()
  expect(title.y + title.height).toBeLessThanOrEqual(players.y)
})

test('UI-04 手機版操作說明完整顯示在棋盤下方', async ({ page }) => {
  // Arrange
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')

  // Act
  await page.getByRole('button', { name: '雙人對戰', exact: true }).click()
  const board = await page.getByRole('grid').boundingBox()

  // Assert
  const hint = await page.getByText('選一欄落子，連成四顆就贏。').boundingBox()
  expect(hint.y).toBeGreaterThanOrEqual(board.y + board.height)
})

test('UI-05 開局有斜切轉場，啟用減少動態時停止，仍可立即選欄', async ({ page }) => {
  // Arrange
  await page.goto('/')
  await page.emulateMedia({ reducedMotion: 'no-preference' })

  // Act 1
  await page.getByRole('button', { name: '雙人對戰', exact: true }).click()
  await page.getByRole('grid').waitFor()
  const wipes = () => page.evaluate(() => document.getAnimations().filter(effect =>
    effect.effect.getKeyframes().some(frame => frame.clipPath)).length)

  // Assert 1
  expect(await wipes()).toBeGreaterThan(0)

  // Act 2
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.getByRole('button', { name: '第 1 欄' }).click()

  // Assert 2
  expect(await wipes()).toBe(0)
  await expect(page.getByRole('gridcell', { name: /玩家 A$/ })).toHaveCount(1)
})
