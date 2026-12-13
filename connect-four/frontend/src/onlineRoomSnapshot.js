export function mergeOnlineRoomSnapshot(current, incoming) {
  if (!current) return incoming
  if (!incoming || incoming.id !== current.id || incoming.revision <= current.revision) return current
  return incoming
}
