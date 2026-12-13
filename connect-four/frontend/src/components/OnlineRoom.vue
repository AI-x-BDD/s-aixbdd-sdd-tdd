<script setup>
import { computed, onUnmounted, ref } from 'vue'
import GameBoard from './GameBoard.vue'
import { createOnlineCredential, onlineRequest } from '../onlineGameApi.js'
import { mergeOnlineRoomSnapshot } from '../onlineRoomSnapshot.js'

defineEmits(['back'])

const nickname = ref('')
const invitation = ref('')
const entering = ref('create')
const room = ref(null)
const busy = ref(false)
const submittingMove = ref(false)
const board = ref(null)
const error = ref('')
const credential = createOnlineCredential()
sessionStorage.setItem('connect-four-online-credential', credential)
let syncTimer
let syncRequest
let disposed = false
const game = computed(() => room.value?.game)
const me = computed(() => room.value?.members.find((member) => member.id === room.value.youMemberId))
const first = computed(() => room.value?.members.find((member) => member.id === game.value?.firstMemberId))
const second = computed(() => room.value?.members.find((member) => member.id !== game.value?.firstMemberId))
const myTurn = computed(() => room.value?.status === 'playing' && game.value?.currentMemberId === me.value?.id)
const names = computed(() => ({ FIRST: first.value?.nickname, SECOND: second.value?.nickname }))
const winner = computed(() => room.value?.members.find((member) => member.id === game.value?.winnerMemberId))

function pieceForSeat(seat) {
  if (seat === null) return null
  return seat === first.value?.assignedSeat ? 'FIRST' : 'SECOND'
}

const cells = computed(() => game.value?.board.map((row) => row.map(pieceForSeat)))

function scheduleSync() {
  clearTimeout(syncTimer)
  if (!disposed && room.value && room.value.status !== 'finished' && !busy.value) {
    syncTimer = setTimeout(syncRoom, 500)
  }
}

async function syncRoom() {
  const request = new AbortController()
  syncRequest = request
  try {
    const latest = await onlineRequest(credential, `/${room.value.id}/sync`, undefined, request.signal)
    if (!request.signal.aborted) room.value = mergeOnlineRoomSnapshot(room.value, latest)
  } catch {
    // 下一次同步會重新查詢。
  } finally {
    if (syncRequest === request) syncRequest = undefined
    scheduleSync()
  }
}

onUnmounted(() => {
  disposed = true
  clearTimeout(syncTimer)
  syncRequest?.abort()
})

async function send(path, fields) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  clearTimeout(syncTimer)
  syncRequest?.abort()
  try {
    const response = await onlineRequest(credential, path, { ...fields, operationId: crypto.randomUUID() })
    if (!disposed) room.value = mergeOnlineRoomSnapshot(room.value, response.room)
    return response.receipt
  } catch (failure) {
    error.value = failure.message
  } finally {
    busy.value = false
    scheduleSync()
  }
}

function enter() {
  const fields = { nickname: nickname.value }
  if (entering.value === 'join') {
    return send('/join', { ...fields, roomCode: invitation.value })
  }
  return send('', fields)
}

function ready() {
  return send(`/${room.value.id}/ready`, {})
}

async function play(column) {
  if (!myTurn.value || busy.value) return
  if (cells.value[0][column - 1] !== null) {
    error.value = '這一欄已滿'
    return
  }
  submittingMove.value = true
  try {
    const receipt = await send(`/${room.value.id}/moves`, {
      gameId: game.value.id,
      expectedTurnNumber: game.value.turnNumber,
      columnNumber: column,
    })
    if (receipt?.move && board.value) {
      await board.value.animateDrop({ row: receipt.move.rowNumber, column: receipt.move.columnNumber })
    }
  } finally {
    submittingMove.value = false
  }
}
</script>

<template>
  <section :class="game ? 'online-match' : 'mode-menu'">
    <div class="online-details">
      <h1>線上雙人</h1>
      <p v-if="error" role="alert">{{ error }}</p>
      <template v-if="!room">
        <div class="online-actions">
          <button type="button" :aria-pressed="entering === 'create'" :disabled="busy" @click="entering = 'create'">開房</button>
          <button type="button" :aria-pressed="entering === 'join'" :disabled="busy" @click="entering = 'join'">加入</button>
        </div>
        <form class="online-form" @submit.prevent="enter">
          <label>暱稱 <input v-model="nickname" required maxlength="255"></label>
          <label v-if="entering === 'join'">房碼 <input v-model.trim="invitation" required maxlength="16"></label>
          <button type="submit" :disabled="busy">{{ entering === 'join' ? '加入房間' : '建立房間' }}</button>
          <p v-if="busy" role="status">連線處理中…</p>
        </form>
      </template>
      <template v-else>
        <p>房碼 <strong data-testid="room-code">{{ room.roomCode }}</strong></p>
        <section aria-label="房間玩家">
          <ul class="online-members">
            <li v-for="member in room.members" :key="member.id">{{ member.nickname }}</li>
          </ul>
        </section>
        <p v-if="room.members.length === 1" role="status">等待對手加入</p>
        <template v-else-if="!game">
          <h2>準備大廳</h2>
          <p v-if="me?.ready" role="status">等待對手準備</p>
          <button type="button" :disabled="busy || me?.ready" @click="ready">準備</button>
        </template>
          <section v-else-if="game.result" class="online-result" aria-label="對局結果" role="region">
            <template v-if="game.result === 'connect_four'">
              <h2>{{ winner?.id === me?.id ? '你贏了' : '對手獲勝' }}</h2>
              <p>{{ winner?.nickname }}完成連四</p>
            </template>
            <h2 v-else-if="game.result === 'draw'">和局</h2>
          </section>
      </template>
      <button v-if="!room || game?.result" type="button" :disabled="busy"
        @click="$emit('back')">返回選擇模式</button>
    </div>
    <div v-if="game" class="online-board">
      <p v-if="game.turnNumber">
        <strong data-testid="online-turn">{{ myTurn ? '輪到你' : '輪到對手' }}</strong>
        <span class="hand">第 {{ game.turnNumber }} 手</span>
      </p>
      <p v-if="submittingMove" role="status">正在確認落子…</p>
      <GameBoard ref="board" :cells="cells" :names="names" :disabled="busy || !myTurn"
        :participant="myTurn ? pieceForSeat(me.assignedSeat) : null" @play="play" />
    </div>
  </section>
</template>

<style scoped>
.online-form { display: grid; gap: .75rem; margin-block: 1rem; }
.online-form label { display: grid; gap: .3rem; }
.online-form input {
  padding: .65rem;
  border: 1px solid #d7d0c0;
  border-radius: .35rem;
  background: #faf8f2;
  color: #282d24;
  font: inherit;
}
.online-actions { display: flex; gap: .5rem; }
.online-actions [aria-pressed="true"] { background: #e8eee2; border-color: #364636; }
.online-members { display: flex; gap: 1rem; padding-inline-start: 0; list-style: none; }
.online-match { display: grid; grid-template: "board details" / minmax(0, 1fr) minmax(12rem, 16rem); gap: 1.5rem; }
.online-details { grid-area: details; }
.online-board { grid-area: board; min-width: 0; }
@media (max-width: 680px) {
  .online-match { grid-template: "board" "details" / minmax(0, 1fr); gap: 1rem; }
}
.hand { margin-inline-start: .75rem; }
.online-result { background: #e8eee2; border-radius: .5rem; margin-block: 1rem; padding: .75rem; }
.online-result h2, .online-result p { margin: .25rem 0; }
</style>
