// 每幀從畫面讀取棋子相對格子的位置、棋盤位移與方向。
export async function observeDrops(page) {
  await page.getByRole('grid').evaluate(grid => {
    const frame = grid.parentElement
    const seen = new Set(grid.querySelectorAll('.piece'))
    const drops = window.drops = { positions: [], hits: [], falls: [], rebounds: [] }
    let piece
    let fall
    let hit
    function sample(time) {
      if (!grid.isConnected) return
      drops.positions.push(frame.getBoundingClientRect().top + scrollY)
      for (const current of grid.querySelectorAll('.piece')) {
        if (seen.has(current)) continue
        seen.add(current)
        piece = current
        hit = null
        fall = []
      }
      if (piece) {
        const matrix = new DOMMatrix(getComputedStyle(grid).transform)
        const offset = new DOMMatrix(getComputedStyle(piece).transform).m42
        if (!hit && matrix.m42 > 0) {
          hit = { depth: 0, tilt: 0, recovery: false }
          drops.hits.push(hit)
          drops.falls.push(fall)
        }
        if (!hit) {
          fall.push({ time, offset })
        } else {
          if (matrix.m42 > hit.depth) {
            hit.depth = matrix.m42
            hit.tilt = matrix.m12
          }
          if (offset < -1 && !hit.bounced) {
            hit.bounced = true
            drops.rebounds.push(true)
          }
          if (matrix.isIdentity && offset === 0) {
            hit.recovery = true
            piece = null
          }
        }
      }
      requestAnimationFrame(sample)
    }
    requestAnimationFrame(sample)
  })
}
