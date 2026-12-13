export function mergeOnlineRoomSnapshot(current, incoming) {
  if (!current) return incoming
  if (!incoming || incoming.id !== current.id || incoming.revision <= current.revision) return current
  return incoming
}

export function newOnlineMove(previous, current) {
  const game = current?.game
  if (!previous?.game || previous.status !== 'playing' || game?.id !== previous.game.id ||
      game.moveCount !== previous.game.moveCount + 1 || !game.lastMove) return null
  return { row: game.lastMove.rowNumber, column: game.lastMove.columnNumber }
}
