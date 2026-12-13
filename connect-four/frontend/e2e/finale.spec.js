import { expect, test } from '@playwright/test'
import { listen } from './listen.js'

const button = (page, name) => page.getByRole('button', { name, exact: true })
const notice = page => page.getByRole('status', { name: '終局提示' })
const rings = page => page.getByRole('gridcell').and(page.locator('[aria-description="致勝連線"]'))
const badge = page => page.getByText('勝方', { exact: true })
const column = (page, number) => button(page, `第 ${number} 欄`)

async function enter(page, mode = '雙人對戰') {
  await page.addInitScript(listen)
  await page.goto('/')
  await button(page, mode).click()
  await page.getByRole('grid').waitFor()
}

async function play(page, sequence) {
  for (const number of sequence) await column(page, number).click()
}

const vertical = [1, 2, 1, 2, 1, 2, 1]

// 從提示出現的第一幀開始量測，不依賴動畫名稱或渲染標籤。
async function observeFinish(page) {
  await page.evaluate(() => {
    function track(root) {
      const nodes = [root, ...root.querySelectorAll('*')]
      const before = nodes.map(node => node.getBoundingClientRect())
      return () => nodes.some((node, i) => {
        const box = node.getBoundingClientRect()
        return ['x', 'y', 'width', 'height'].some(key => Math.abs(box[key] - before[i][key]) > .5)
      })
    }
    window.noticeCount = 0
    const observer = new MutationObserver(() => {
      const card = document.querySelector('[aria-label="終局提示"]')
      if (!card || window.lastCard === card) return
      window.noticeCount++
      window.lastCard = card
      const gridMoved = track(document.querySelector('[role="grid"]'))
      const cardMoved = track(card)
      window.motion = new Promise(resolve => {
        let frames = 0
        let grid = false
        let popup = false
        function sample() {
          grid ||= gridMoved()
          popup ||= cardMoved()
          if (++frames < 12) requestAnimationFrame(sample)
          else resolve({ grid, popup })
        }
        requestAnimationFrame(sample)
      })
    })
    observer.observe(document.body, { subtree: true, childList: true })
  })
}

test('FE-01 一眼看懂結局：末手停穩、關閉及再玩', async ({ page }) => {
  // Arrange
  await enter(page)
  await observeFinish(page)

  // Act 1
  await play(page, vertical)

  // Assert 1
  await expect(notice(page)).toContainText('玩家 A 贏了！', { timeout: 2000 })
  const result = await page.evaluate(async () => ({
    count: window.noticeCount, motion: await window.motion, notes: window.notes,
    peak: window.outputPeak, focus: window.lastCard.contains(document.activeElement),
  }))
  expect(result.count).toBe(1)
  expect(result.motion.grid).toBe(false)
  expect(result.focus).toBe(false)
  expect(result.notes).toHaveLength(15)
  expect(result.notes.at(-1).duration).toBeGreaterThan(.4)
  expect(result.peak).toBeGreaterThan(.01)
  const winner = page.getByRole('region', { name: '玩家 A', exact: true })
  await expect(winner).toContainText('勝方')
  await expect(winner).toHaveCSS('outline-width', '3px')
  await expect(rings(page)).toHaveCount(4)

  // Act 2
  await page.keyboard.press('Escape')

  // Assert 2
  await expect(notice(page)).toHaveCount(0)
  await expect(badge(page)).toHaveCount(1)
  await expect(rings(page)).toHaveCount(4)
  await expect(page.getByRole('region', { name: '對局結果' })).toContainText('玩家 A 獲勝')
  await expect(page.getByRole('gridcell', { name: /玩家 [AB]$/ })).toHaveCount(7)

  // Act 3
  await button(page, '再玩一局').click()

  // Assert 3
  await expect(page.getByRole('gridcell', { name: /空位$/ })).toHaveCount(42)
  await expect(notice(page)).toHaveCount(0)
  await expect(rings(page)).toHaveCount(0)
  await expect(badge(page)).toHaveCount(0)
})

async function expectWinner(page, title) {
  await expect(notice(page)).toContainText(title)
  await expect(rings(page)).toHaveCount(4)
  await expect(badge(page)).toHaveCount(1)
}

for (const [sequence, title] of [[[4, 6, 5, 7], '你贏了！'], [[1, 1, 2, 2], '機器人獲勝！']]) {
  test(`FE-01 一眼看懂結局：只靜音，保留動態提示「${title}」`, async ({ page }) => {
    // Arrange
    await page.emulateMedia({ reducedMotion: 'no-preference' })
    await enter(page, '與機器人對戰')
    await observeFinish(page)
    await button(page, '靜音').click()

    // Act 1
    await play(page, sequence)

    // Assert 1
    await expectWinner(page, title)
    expect((await page.evaluate(() => window.motion)).popup).toBe(true)
    expect(await page.evaluate(() => window.notes.length)).toBe(0)
  })

  test(`FE-01 一眼看懂結局：只減少動態，保留短音「${title}」`, async ({ page }) => {
    // Arrange
    await page.emulateMedia({ reducedMotion: 'reduce' })
    await enter(page, '與機器人對戰')
    await observeFinish(page)

    // Act 1
    await play(page, sequence)

    // Assert 1
    await expectWinner(page, title)
    expect(await page.evaluate(() => window.motion)).toEqual({ grid: false, popup: false })
    expect(await page.getByRole('grid').evaluate(grid => grid.getAnimations({ subtree: true }).length)).toBe(0)
    expect(await page.evaluate(() => window.notes.filter(note => note.duration > .4).length)).toBe(1)
  })
}

test('FE-01 一眼看懂結局：和局沒有勝方', async ({ page }) => {
  // Arrange
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await enter(page)

  // Act 1
  await play(page, [
    6, 3, 3, 4, 5, 7, 1, 7, 7, 2, 2, 6, 5, 3, 5, 7, 7, 1, 7, 5, 2,
    1, 5, 3, 6, 5, 1, 3, 2, 1, 1, 4, 6, 6, 6, 4, 3, 2, 4, 2, 4, 4,
  ])

  // Assert 1
  await expect(notice(page)).toContainText('和局', { timeout: 2000 })
  await expect(rings(page)).toHaveCount(0)
  await expect(badge(page)).toHaveCount(0)
})

for (const [width, height] of [[390, 844], [1280, 1100]]) {
  test(`NF-01 提示停留及版面：${width} px`, async ({ page }) => {
    // Arrange
    await page.setViewportSize({ width, height })
    await enter(page)
    const top = () => page.getByRole('grid').evaluate(grid => grid.getBoundingClientRect().top + scrollY)
    const before = await top()
    await page.evaluate(() => {
      const observer = new MutationObserver(() => {
        if (document.querySelector('[aria-label="終局提示"]')) {
          window.appeared ??= performance.now()
        } else if (window.appeared) {
          window.elapsed = performance.now() - window.appeared
          observer.disconnect()
        }
      })
      observer.observe(document.body, { childList: true, subtree: true })
    })

    // Act
    await play(page, vertical)
    await notice(page).waitFor()
    await notice(page).evaluate(card => Promise.all(card.getAnimations({ subtree: true }).map(a => a.finished)))
    const box = await notice(page).boundingBox()
    const during = await top()
    const directory = process.env.FINALE_SCREENSHOTS
    if (directory) await page.screenshot({ path: `${directory}/win-${width}.png` })
    await notice(page).waitFor({ state: 'hidden', timeout: 5100 })

    // Assert
    const elapsed = await page.evaluate(() => window.elapsed)
    console.log('終局量測', JSON.stringify({ width, height, box, elapsed, before, during, after: await top() }))
    expect(elapsed).toBeGreaterThanOrEqual(3500)
    expect(elapsed).toBeLessThanOrEqual(5000)
    expect(box.x).toBeGreaterThanOrEqual(0)
    expect(box.y).toBeGreaterThanOrEqual(0)
    expect(box.x + box.width).toBeLessThanOrEqual(width)
    expect(box.y + box.height).toBeLessThanOrEqual(height)
    expect(during).toBe(before)
    expect(await top()).toBe(before)
    await expect(rings(page)).toHaveCount(4)
    await expect(badge(page)).toHaveCount(1)
  })
}

test('FE-01 一眼看懂結局：末手回應遺失後確認新勝局', async ({ page }) => {
  // Arrange
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await enter(page)
  await play(page, vertical.slice(0, -1))
  await page.route('**/moves', async route => {
    await route.fetch()
    await route.abort()
  }, { times: 1 })

  // Act 1
  await column(page, 1).click()

  // Assert 1
  await expect(page.getByRole('alert')).toBeVisible()
  await expect(notice(page)).toHaveCount(0)

  // Act 2
  await column(page, 1).click()

  // Assert 2
  await expect(notice(page)).toContainText('玩家 A 贏了！', { timeout: 2000 })
  await expect(rings(page)).toHaveCount(4)
  expect(await page.evaluate(() => window.notes.filter(note => note.duration > .4).length)).toBe(1)
})
