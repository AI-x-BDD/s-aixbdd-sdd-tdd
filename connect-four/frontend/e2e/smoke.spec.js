import { expect, test } from '@playwright/test'

test('SETUP-02 Chromium 透過 Vite 取得後端健康回應', async ({ page }) => {
  const response = await page.goto('/api/health')

  expect(response.status()).toBe(200)
  expect(await response.json()).toEqual({ status: 'UP' })
})
