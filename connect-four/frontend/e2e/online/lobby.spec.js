import { expect, test } from '@playwright/test'

test('UI-02 線上模式切換後，手機版暱稱與聊天輸入區維持深色且可操作', async ({ page }) => {
  // Arrange
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')

  // Act 1
  await page.getByRole('button', { name: '線上雙人' }).click()
  const player = page.getByLabel('暱稱')
  await player.fill('青光')

  // Assert 1
  await expect(player).toHaveCSS('background-color', 'rgb(17, 28, 40)')
  await expect(player).toHaveValue('青光')

  // Act 2
  await page.getByRole('button', { name: '建立房間' }).click()
  const message = page.getByRole('textbox', { name: '訊息', exact: true })
  await message.fill('準備好了')

  // Assert 2
  await expect(message).toHaveCSS('background-color', 'rgb(17, 28, 40)')
  await expect(message).toHaveValue('準備好了')
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
  if (process.env.ARENA_SHOTS) await page.screenshot({ path: 'prototype/qa/room-390.png', fullPage: true })
})
