// 只標示已裁定勝方的連線。重疊的四格視窗共用一個座標集合。
const directions = [[0, 1], [1, 0], [1, 1], [1, -1]]

export function winningCells(cells, winner) {
  const marked = new Set()
  if (!winner) return marked
  cells.forEach((line, row) => line.forEach((piece, column) => {
    if (piece !== winner) return
    for (const [dy, dx] of directions) {
      const run = []
      for (let step = 0; step < 4; step++) {
        const y = row + step * dy
        const x = column + step * dx
        if (cells[y]?.[x] !== winner) break
        run.push(`${y + 1},${x + 1}`)
      }
      if (run.length === 4) run.forEach(position => marked.add(position))
    }
  }))
  return marked
}
