import assert from 'node:assert/strict'
import test from 'node:test'
import { mergeOnlineRoomSnapshot } from '../src/onlineRoomSnapshot.js'

test('FE-02 舊快照晚到不回退', () => {
  // 準備
  const current = {
    id: 'room-a',
    revision: 8,
    game: { board: [[null, null, null, 'a', null, null, null]], currentMemberId: 'b' },
  }
  const stale = {
    id: 'room-a',
    revision: 7,
    game: { board: [[null, null, null, null, null, null, null]], currentMemberId: 'a' },
  }
  const newer = {
    id: 'room-a',
    revision: 9,
    game: { board: [[null, null, null, 'a', 'b', null, null]], currentMemberId: 'a' },
  }

  // 執行
  const afterStale = mergeOnlineRoomSnapshot(current, stale)
  const afterNewer = mergeOnlineRoomSnapshot(afterStale, newer)

  // 驗證
  assert.equal(afterStale.revision, 8)
  assert.equal(afterStale.game.board[0][3], 'a')
  assert.equal(afterStale.game.currentMemberId, 'b')
  assert.deepEqual(afterNewer, newer)
})
