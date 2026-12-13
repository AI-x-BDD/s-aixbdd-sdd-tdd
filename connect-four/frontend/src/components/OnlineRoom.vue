<script setup>
import { computed, onUnmounted, ref } from 'vue'
import GameBoard from './GameBoard.vue'
import OnlineChat from './OnlineChat.vue'
import { pendingEntry, saveEntry, onlineCredential, savedOnlineRoom, rememberRoom, forgetRoom, onlineRequest, onlineCommand } from '../onlineGameApi.js'
import { mergeOnlineRoomSnapshot } from '../onlineRoomSnapshot.js'

const emit = defineEmits(['back'])

const pending = ref(pendingEntry())
const nickname = ref(pending.value?.fields.nickname ?? '')
const invitation = ref(pending.value?.fields.roomCode ?? '')
const entering = ref(pending.value?.path === '/join' ? 'join' : 'create')
const room = ref(null)
const busy = ref(false)
const roomId = ref(savedOnlineRoom())
const reconnecting = ref(!!roomId.value)
const submittingMove = ref(false)
const board = ref(null)
const confirmation = ref(null)
const error = ref('')
const chatError = ref('')
const credential = onlineCredential()
let syncTimer
let syncRequest
let disposed = false
let pendingMessage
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
  if (!disposed && roomId.value && !busy.value) {
    syncTimer = setTimeout(syncRoom, 500)
  }
}

function handleFailure(failure) {
  if (roomId.value && failure instanceof TypeError) reconnecting.value = true
  else error.value = failure.message
}

async function syncRoom() {
  const request = new AbortController()
  syncRequest = request
  try {
    const latest = await onlineRequest(credential, `/${roomId.value}/sync`, undefined, request.signal)
    if (!request.signal.aborted) {
      room.value = mergeOnlineRoomSnapshot(room.value, latest)
      reconnecting.value = false
    }
  } catch (failure) {
    if (request.signal.aborted) return
    handleFailure(failure)
  } finally {
    if (syncRequest === request) syncRequest = undefined
    scheduleSync()
  }
}

if (roomId.value) syncRoom()

function back() {
  forgetRoom()
  emit('back')
}

onUnmounted(() => {
  disposed = true
  clearTimeout(syncTimer)
  syncRequest?.abort()
})

async function send(path, fields, { operationId, onFailure = handleFailure } = {}) {
  if (busy.value) return
  busy.value = true
  error.value = ''
  clearTimeout(syncTimer)
  syncRequest?.abort()
  try {
    const response = await onlineCommand(credential, path, fields, operationId)
    if (!disposed && response.receipt.outcomeCode === 'ROOM_LEFT') {
      back()
    } else if (!disposed && !response.room) {
      back()
    } else if (!disposed) {
      room.value = mergeOnlineRoomSnapshot(room.value, response.room)
      roomId.value = room.value.id
      rememberRoom(roomId.value)
    }
    return response.receipt
  } catch (failure) {
    onFailure(failure)
  } finally {
    busy.value = false
    scheduleSync()
  }
}

async function sendChatMessage(body) {
  if (busy.value || reconnecting.value) return false
  chatError.value = ''
  if (pendingMessage?.body !== body) {
    pendingMessage = { body, operationId: crypto.randomUUID() }
  }
  const receipt = await send(`/${roomId.value}/messages`, { body }, {
    operationId: pendingMessage.operationId,
    onFailure(failure) {
      if (failure instanceof TypeError) {
        handleFailure(failure)
      } else {
        pendingMessage = undefined
        chatError.value = failure.message
      }
    },
  })
  if (receipt) pendingMessage = undefined
  return Boolean(receipt)
}

async function enter() {
  if (busy.value) return
  if (!pending.value) {
    const joining = entering.value === 'join'
    const fields = { nickname: nickname.value }
    if (joining) fields.roomCode = invitation.value
    pending.value = { path: joining ? '/join' : '', fields, operationId: crypto.randomUUID() }
    saveEntry(pending.value)
  }
  const { path, fields, operationId } = pending.value
  const receipt = await send(path, fields, {
    operationId,
    onFailure(failure) {
      if (!failure.code) return
      saveEntry(null)
      pending.value = null
      handleFailure(failure)
    },
  })
  if (receipt) pending.value = null
}

function leave() {
  confirmation.value?.close()
  if (!reconnecting.value && !game.value?.result) return send(`/${room.value.id}/leave`, {})
}

function ready() {
  return send(`/${room.value.id}/ready`, {})
}

async function play(column) {
  if (!myTurn.value || busy.value || reconnecting.value) return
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
      <p v-if="reconnecting && !game" role="status">重新連線中…</p>
      <template v-if="!roomId">
        <div class="online-actions">
          <button type="button" :aria-pressed="entering === 'create'" :disabled="busy || !!pending" @click="entering = 'create'">開房</button>
          <button type="button" :aria-pressed="entering === 'join'" :disabled="busy || !!pending" @click="entering = 'join'">加入</button>
        </div>
        <form class="online-form" @submit.prevent="enter">
          <label>暱稱 <input v-model="nickname" :readonly="!!pending" required maxlength="255"></label>
          <label v-if="entering === 'join'">房碼 <input v-model.trim="invitation" :readonly="!!pending" required maxlength="16"></label>
          <section v-if="pending && !busy" class="pause-notice" role="alert">
            <strong>連線中斷</strong>
            <p>{{ pending.path ? '目前無法確認是否成功加入房間。' : '目前無法確認房間是否建立成功。' }}請在網路恢復後重試。</p>
            <div class="online-actions">
              <button type="submit">{{ pending.path ? '重試加入房間' : '重試建立房間' }}</button>
              <button type="button" @click="emit('back')">稍後處理</button>
            </div>
          </section>
          <button v-else type="submit" :disabled="busy">{{ entering === 'join' ? '加入房間' : '建立房間' }}</button>
          <p v-if="busy" role="status">連線處理中…</p>
        </form>
      </template>
      <template v-else-if="room">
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
        </template>
        <section v-else-if="game.result" class="online-result" aria-label="對局結果" role="region">
          <h2 v-if="game.result === 'draw'">和局</h2>
          <h2 v-else-if="game.result === 'voided'">對局作廢</h2>
          <h2 v-else-if="game.result === 'timeout'">
            {{ winner?.id === me?.id ? '你贏了・對手重連逾時' : '對手獲勝・你重連逾時' }}
          </h2>
          <template v-else>
            <h2>{{ winner?.id === me?.id ? '你贏了' : '對手獲勝' }}</h2>
            <p v-if="game.result === 'connect_four'">{{ winner?.nickname }}完成連四</p>
            <p v-else-if="game.result === 'resignation'">{{ winner?.id === me?.id ? '對手認輸' : '你已認輸' }}</p>
          </template>
        </section>
        <div v-if="!game" class="online-actions">
          <button v-if="room.members.length === 2" type="button"
            :disabled="busy || reconnecting || me?.ready" @click="ready">準備</button>
          <button type="button" :disabled="busy || reconnecting" @click="leave">離開房間</button>
        </div>
        <template v-else-if="!game.result">
          <button type="button" :disabled="busy || reconnecting" @click="confirmation.showModal()">離開對局</button>
          <dialog ref="confirmation" aria-labelledby="leave-title">
            <p id="leave-title">離開這局會視為認輸。</p>
            <div class="online-actions">
              <button type="button" autofocus @click="confirmation.close()">取消</button>
              <button type="button" :disabled="busy || reconnecting" @click="leave">確認離開</button>
            </div>
          </dialog>
        </template>
        <OnlineChat :messages="room.messages" :disabled="busy || reconnecting" :error="chatError"
          :send-message="sendChatMessage" />
      </template>
      <button v-if="!pending && (!room || game?.result)" type="button" :disabled="busy"
        @click="back">返回選擇模式</button>
    </div>
    <div v-if="game" class="online-board">
      <p v-if="!game.result && (reconnecting || room.status === 'paused')" class="pause-notice" role="status">
        <strong>對局暫停・第 {{ game.turnNumber }} 手</strong>
        <span>{{ reconnecting ? '重新連線中…' : '等待對手重連' }}</span>
      </p>
      <p v-else-if="!game.result && game.turnNumber">
        <strong data-testid="online-turn">{{ myTurn ? '輪到你' : '輪到對手' }}</strong>・<span>第 {{ game.turnNumber }} 手</span>
      </p>
      <p v-if="submittingMove" role="status">正在確認落子…</p>
      <GameBoard ref="board" :cells="cells" :names="names" :disabled="busy || reconnecting || !myTurn"
        :participant="myTurn ? pieceForSeat(me.assignedSeat) : null" @play="play" />
    </div>
  </section>
</template>

<style scoped>
dialog { border: 1px solid #d7d0c0; border-radius: .75rem; background: #faf8f2; color: #282d24; padding: 1.5rem; }
dialog::backdrop { background: rgb(25 33 25 / 45%); }
dialog p { margin-top: 0; }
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
.online-actions { display: flex; flex-wrap: wrap; gap: .5rem; }
.online-actions [aria-pressed="true"] { background: #e8eee2; border-color: #364636; }
.online-members { display: flex; gap: 1rem; padding-inline-start: 0; list-style: none; }
.online-match { display: grid; grid-template: "board details" / minmax(0, 1fr) minmax(12rem, 16rem); gap: 1.5rem; }
.online-details { grid-area: details; }
.online-board { grid-area: board; min-width: 0; }
@media (max-width: 680px) {
  .online-match { grid-template: "board" "details" / minmax(0, 1fr); gap: 1rem; }
}
.pause-notice {
  display: grid;
  gap: .25rem;
  padding: .75rem 1rem;
  border-radius: .75rem;
  background: #fff0df;
  color: #763b1e;
}
.online-result { background: #e8eee2; border-radius: .5rem; margin-block: 1rem; padding: .75rem; }
.online-result h2, .online-result p { margin: .25rem 0; }
</style>
