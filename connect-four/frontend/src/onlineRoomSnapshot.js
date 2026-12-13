export function mergeOnlineRoomSnapshot(current, incoming) {
  if (!current) return incoming
  if (!incoming || incoming.id !== current.id || incoming.revision <= current.revision) return current
  return incoming
}

export function newOnlineMove(previous, current) {
  const game = current?.game
  if (!game?.lastMove || !previous || previous.id !== current.id) return null
  // 準備完成到第一次輪詢之間，對手可能已經落子。
  const opening = previous.status === 'waiting' && current.status === 'playing' && game.moveCount === 1
  // 本頁仍在線時，對手恢復與落子可能在同一份快照抵達。
  const next = ['playing', 'paused'].includes(previous.status) && previous.game?.id === game.id &&
    game.moveCount === previous.game.moveCount + 1
  if (!opening && !next) return null
  return { row: game.lastMove.rowNumber, column: game.lastMove.columnNumber }
}
