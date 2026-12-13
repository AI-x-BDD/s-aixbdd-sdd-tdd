import { test, expect } from '@playwright/test'

const button = (page, name) => page.getByRole('button', { name, exact: true })

async function drop(page, column) {
  const control = button(page, `第 ${column} 欄`)
  await control.click()
  await expect(control).toBeEnabled()
}

// 在輸出邊界旁接分析器，不取代瀏覽器的合成與播放。
export function listen() {
  window.notes = []
  window.outputPeak = 0
  const connect = AudioNode.prototype.connect
  AudioNode.prototype.connect = function (destination, ...args) {
    if (destination === this.context.destination) {
      const analyser = this.context.createAnalyser()
      analyser.fftSize = 8192
      connect.call(this, analyser)
      const samples = new Float32Array(analyser.fftSize)
      const scan = () => {
        analyser.getFloatTimeDomainData(samples)
        for (const sample of samples) window.outputPeak = Math.max(window.outputPeak, Math.abs(sample))
      }
      const timer = setInterval(scan, 20)
      setTimeout(() => clearInterval(timer), 800)
    }
    return connect.call(this, destination, ...args)
  }
  const start = AudioBufferSourceNode.prototype.start
  AudioBufferSourceNode.prototype.start = function (...args) {
    const samples = this.buffer.getChannelData(0)
    const rate = this.buffer.sampleRate
    let peak = 0
    let crossings = 0
    for (let i = 0; i < samples.length; i++) {
      peak = Math.max(peak, Math.abs(samples[i]))
      if (i < rate * .05 && samples[i - 1] < 0 && samples[i] >= 0) crossings++
    }
    window.notes.push({ time: performance.now(), duration: this.buffer.duration, peak, crossings })
    return start.apply(this, args)
  }
}

test('FE-02 由撞底到疊子，靜音後重整再開啟音效', async ({ page }) => {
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
  await drop(page, 7)
  // Assert 3
  await expect(page.getByRole('gridcell', { name: /玩家 B/ })).toHaveCount(1)
  const immediate = await page.evaluate(() => window.notes)
  expect(immediate).toHaveLength(1)
  expect(immediate[0].peak).toBeCloseTo(bottom.peak, 2)
})

for (const stage of ['建立音訊', '播放']) {
  test(`FE-03 裝置拒絕${stage}仍正常換手`, async ({ page }) => {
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
