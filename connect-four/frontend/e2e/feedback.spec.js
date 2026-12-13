import { test, expect } from '@playwright/test'
import { observeDrops } from './observeDrops.js'
import { listen } from './listen.js'

const button = (page, name) => page.getByRole('button', { name, exact: true })

async function drop(page, column) {
  const control = button(page, `第 ${column} 欄`)
  await control.click()
  await expect(control).toBeEnabled()
}

test('FE-02 疊子與靜音偏好：由撞底到疊子，靜音後重整再開啟音效', async ({ page }) => {
  // Arrange
  await page.addInitScript(listen)
  await page.goto('/')
  await button(page, '雙人對戰').click()

  // Act 1
  await drop(page, 4)
  await drop(page, 4)

  // Assert 1
  const notes = await page.evaluate(() => window.notes)
  expect(notes).toHaveLength(4)
  const [slide, bottom, shorter, stack] = notes
  expect(shorter.duration).toBeLessThan(slide.duration)
  expect(stack.peak).toBeLessThan(bottom.peak)
  expect(stack.crossings).toBeGreaterThan(bottom.crossings)
  expect(await page.evaluate(() => window.outputPeak)).toBeGreaterThan(.01)

  // Act 2
  await button(page, '靜音').press('Enter')
  await page.reload()
  await button(page, '雙人對戰').click()
  await drop(page, 1)

  // Assert 2
  await expect(button(page, '開啟音效')).toBeVisible()
  await expect(page.getByRole('gridcell', { name: /玩家 A/ })).toHaveCount(1)
  expect(await page.evaluate(() => window.notes)).toHaveLength(0)

  // Act 3
  await button(page, '開啟音效').press('Space')
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.evaluate(() => {
    const grid = document.querySelector('[role=grid]')
    window.firstFrame = new Promise(resolve => {
      function frame() {
        const piece = grid.querySelector('[data-row="6"][data-column="7"] .piece')
        if (!piece) return requestAnimationFrame(frame)
        const cell = piece.parentElement.getBoundingClientRect()
        const box = piece.getBoundingClientRect()
        resolve({
          offset: box.y + box.height / 2 - cell.y - cell.height / 2,
          animations: grid.getAnimations({ subtree: true }).length,
        })
      }
      requestAnimationFrame(frame)
    })
  })
  await button(page, '第 7 欄').click()

  // Assert 3
  const frame = await page.evaluate(() => window.firstFrame)
  expect(Math.abs(frame.offset)).toBeLessThan(1)
  expect(frame.animations).toBe(0)
  await expect(page.getByRole('gridcell', { name: /玩家 B/ })).toHaveCount(1)
  const immediate = await page.evaluate(() => window.notes)
  expect(immediate).toHaveLength(1)
  expect(immediate[0].peak).toBeCloseTo(bottom.peak, 2)
})

for (const stage of ['建立音訊', '播放']) {
  test(`FE-03 播放失敗仍能落子：裝置拒絕${stage}仍正常換手`, async ({ page }) => {
    // Arrange
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    await page.addInitScript(stage => {
      function refuse() { throw new DOMException('音效不可用', 'NotAllowedError') }
      if (stage === '建立音訊') window.AudioContext = refuse
      else AudioBufferSourceNode.prototype.start = refuse
    }, stage)
    await page.goto('/')

    // Act
    await button(page, '雙人對戰').click()
    await drop(page, 4)

    // Assert
    await expect(page.getByText('第 2 手', { exact: true })).toBeVisible({ timeout: 1500 })
    await expect(page.getByRole('gridcell', { name: '第 6 列第 4 欄，玩家 A' })).toBeVisible()
    await expect(page.getByRole('gridcell', { name: /空位$/ })).toHaveCount(41)
    expect(errors).toEqual([])
  })
}

test('NF-01 撞擊同步：撞底與疊子的聲源啟動均在落點畫格 50 ms 內', async ({ page }) => {
  // Arrange
  await page.addInitScript(listen)
  await page.goto('/')
  await button(page, '雙人對戰').click()
  await expect(page.getByRole('grid')).toBeVisible()
  await page.evaluate(() => {
    window.landed = []
    const grid = document.querySelector('[role=grid]')
    function frame() {
      const pieces = grid.querySelectorAll('.piece')
      if (pieces.length > window.landed.length) {
        const incoming = pieces[0]
        const cell = incoming.parentElement.getBoundingClientRect()
        const piece = incoming.getBoundingClientRect()
        if (Math.abs(piece.y + piece.height / 2 - cell.y - cell.height / 2) < 1) {
          window.landed.push(performance.now())
        }
      }
      requestAnimationFrame(frame)
    }
    frame()
  })

  // Act
  await drop(page, 4)
  await drop(page, 4)

  // Assert
  const result = await page.evaluate(() => ({
    peak: window.outputPeak,
    timings: window.landed.map((time, index) => window.notes[2 * index + 1].time - time),
  }))
  console.log('NF-01', JSON.stringify(result))
  expect(result.timings).toHaveLength(2)
  for (const delta of result.timings) expect(Math.abs(delta)).toBeLessThanOrEqual(50)
  expect(result.peak).toBeGreaterThan(.01)
})

for (const mode of ['雙人對戰', '與機器人對戰']) {
  test(`FE-02 疊子與靜音偏好：${mode}左右欄及回手逐一播放，重開後不補播`, async ({ page }) => {
    // Arrange
    await page.addInitScript(listen)
    await page.goto('/')
    await button(page, mode).click()
    await expect(page.getByRole('grid')).toBeVisible()
    await observeDrops(page)

    // Act 1
    for (const column of [1, 7, 4]) await drop(page, column)

    // Assert 1
    const actual = await page.evaluate(() => ({
      hits: window.drops.hits.map(hit => Math.sign(hit.tilt)), sounds: window.notes.length, peak: window.outputPeak,
    }))
    console.log(mode, actual)
    const human = mode === '雙人對戰' ? actual.hits : actual.hits.filter((_, i) => i % 2 === 0)
    expect(human).toEqual([-1, 1, 0])
    expect(actual.hits).toHaveLength(mode === '雙人對戰' ? 3 : 6)
    expect(actual.sounds).toBe(mode === '雙人對戰' ? 6 : 12)
    expect(actual.peak).toBeGreaterThan(.01)

    // Act 2
    await button(page, '重新開始').click()

    // Assert 2
    await expect(page.getByRole('gridcell', { name: /空位$/ })).toHaveCount(42)
    expect(await page.evaluate(() => window.notes.length)).toBe(actual.sounds)
  })
}

test('FE-02 疊子與靜音偏好：下落途中開啟音效，下一手才有聲音', async ({ page }) => {
  // Arrange
  await page.addInitScript(listen)
  await page.goto('/')
  await button(page, '雙人對戰').click()
  await button(page, '靜音').click()

  // Act 1
  await button(page, '第 4 欄').click()
  await expect(page.getByRole('gridcell', { name: /玩家 A/ })).toHaveCount(1)
  await button(page, '開啟音效').click()

  // Assert 1
  await expect(button(page, '第 4 欄')).toBeEnabled()
  expect(await page.evaluate(() => window.notes.length)).toBe(0)

  // Act 2
  await drop(page, 4)

  // Assert 2
  expect(await page.evaluate(() => window.notes.length)).toBe(2)
})

test('FE-02 疊子與靜音偏好：減少動態時快速重開會中止上一局的撞擊聲', async ({ page }) => {
  // Arrange
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start
    window.playing = 0
    AudioBufferSourceNode.prototype.start = function (...args) {
      // 放慢外部音訊裝置的播放，保留跨局時仍發聲的情況。
      this.playbackRate.value = .02
      window.playing++
      this.addEventListener('ended', () => window.playing--)
      return start.apply(this, args)
    }
  })
  await page.goto('/')
  await button(page, '雙人對戰').click()

  // Act 1
  await drop(page, 4)

  // Assert 1
  expect(await page.evaluate(() => window.playing)).toBe(1)

  // Act 2
  await button(page, '重新開始').click()

  // Assert 2
  await expect(page.getByRole('gridcell', { name: /空位$/ })).toHaveCount(42)
  await expect.poll(() => page.evaluate(() => window.playing), { timeout: 1200 }).toBe(0)
})
