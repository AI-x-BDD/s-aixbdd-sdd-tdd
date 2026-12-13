import test from 'node:test'
import assert from 'node:assert/strict'
import { winningCells } from '../src/winningCells.js'

const descending = ['1,1', '2,2', '3,3', '4,4']
const ascending = ['1,4', '2,3', '3,2', '4,1']
const cross = ['6,1', '6,2', '6,3', '6,4', '6,5', '3,3', '4,3', '5,3']

for (const [label, positions, winner, expected] of [
  ['下降斜線', descending, 'FIRST', descending],
  ['上升斜線', ascending, 'FIRST', ascending],
  ['交會處和五連', cross, 'FIRST', cross],
  ['只有三顆', ['6,1', '6,2', '6,3'], 'FIRST', []],
  ['非勝方', descending, 'SECOND', []],
  ['沒有勝方', ascending, null, []],
]) {
  test(`UNIT-01 圈出所有勝方連線：${label}`, () => {
    // Arrange
    const cells = Array.from({ length: 6 }, () => Array(7).fill(null))
    for (const position of positions) {
      const [row, column] = position.split(',').map(Number)
      cells[row - 1][column - 1] = 'FIRST'
    }
    const before = structuredClone(cells)

    // Act
    const marked = winningCells(cells, winner)

    // Assert
    assert.deepEqual(marked, new Set(expected))
    assert.deepEqual(cells, before)
  })
}
