<script setup>
import { computed, nextTick, onUnmounted, ref } from 'vue'
import FinaleNotice from './FinaleNotice.vue'
import GameBoard from './GameBoard.vue'
import OnlineChat from './OnlineChat.vue'
import { pendingEntry, saveEntry, onlineCredential, savedOnlineRoom, rememberRoom, forgetRoom, onlineRequest, onlineCommand } from '../onlineGameApi.js'
import { mergeOnlineRoomSnapshot, newOnlineMove } from '../onlineRoomSnapshot.js'

const emit = defineEmits(['back'])

const pending = ref(pendingEntry())
const recoveryKey = 'connect-four-online-recovery'
const saved = JSON.parse(sessionStorage.getItem(recoveryKey))
const nickname = ref(pending.value?.fields.nickname ?? saved?.nickname ?? '')
const invitation = ref(pending.value?.fields.roomCode ?? saved?.invitation ?? '')
const entering = ref(pending.value?.path === '/join' ? 'join' : saved?.entering ?? 'create')
const draft = ref(saved?.draft ?? '')
const notices = {
  MISSING_CREDENTIAL: ['無法確認你的身分', '目前的訪客身分已失效。使用新身分後，可能無法回到原本的對局。'],
  OPERATION_MISMATCH: ['操作內容已變更', '這次操作與上次送出的內容不同。'],
  SEAT_ALREADY_BOUND: ['已有房間紀錄', '這個訪客身分曾經加入過房間。'],
}
const rejection = ref(saved?.code ?? '')
const notice = computed(() => notices[rejection.value])
const changeDialog = ref(null)
const validateEntry = ref(false)
const invalidName = computed(() => validateEntry.value &&
  (!nickname.value.trim() || [...nickname.value].length > 255))
const invalidCode = computed(() => validateEntry.value && entering.value === 'join' &&
  (!invitation.value.trim() || invitation.value.length > 16))
const room = ref(null)
const busy = ref(false)
const roomId = ref(savedOnlineRoom())
const reconnecting = ref(!!roomId.value)
const submittingMove = ref(false)
const moveError = ref('')
const board = ref(null)
const finale = ref(null)
const liveEnding = ref(false)
const confirmation = ref(null)
const error = ref('')
const chatError = ref('')
let credential = onlineCredential()
let syncTimer
let syncRequest
let disposed = false
let pendingMessage
const game = computed(() => room.value?.game)
const me = computed(() => room.value?.members.find((member) => member.id === room.value.youMemberId))
const first = computed(() => room.value?.members.find((member) => member.id === game.value?.firstMemberId))
const second = computed(() => room.value?.members.find((member) => member.id !== game.value?.firstMemberId))
const myTurn = computed(() => room.value?.status === 'playing' && game.value?.currentMemberId === me.value?.id)
const seats = computed(() => ['a', 'b'].map(id => ({
  label: id.toUpperCase() + ' 席',
  member: room.value.members.find(member => member.assignedSeat === id),
})))
const names = computed(() => ({ FIRST: first.value?.nickname, SECOND: second.value?.nickname }))
const winner = computed(() => room.value?.members.find((member) => member.id === game.value?.winnerMemberId))

function pieceForSeat(seat) {
  if (seat === null) return null
  return seat === first.value?.assignedSeat ? 'FIRST' : 'SECOND'
}

const cells = computed(() => game.value?.board.map((row) => row.map(pieceForSeat)))

function scheduleSync() {
  clearTimeout(syncTimer)
  if (!disposed && roomId.value && !busy.value && !notice.value) {
    syncTimer = setTimeout(syncRoom, 500)
  }
}

function handleFailure(failure) {
  if (Object.hasOwn(notices, failure.apiCode)) {
    rejection.value = failure.apiCode
    reconnecting.value = false
    return
  }
  if (roomId.value && !failure.apiCode) reconnecting.value = true
  else error.value = failure.message
}

function clearNotice() {
  rejection.value = ''
  error.value = ''
  sessionStorage.removeItem(recoveryKey)
  scheduleSync()
}

function returnToMenu() {
  sessionStorage.setItem(recoveryKey, JSON.stringify({
    nickname: nickname.value, invitation: invitation.value, entering: entering.value,
    draft: draft.value, code: rejection.value,
  }))
  emit('back')
}

function useNewIdentity() {
  changeDialog.value.close()
  syncRequest?.abort()
  forgetRoom()
  roomId.value = null
  room.value = null
  pendingMessage = undefined
  credential = onlineCredential()
  clearNotice()
}

const animating = ref(false)

const markedWinner = computed(() => {
  if (animating.value || game.value?.result !== 'connect_four' || !winner.value) return null
  return pieceForSeat(winner.value.assignedSeat)
})

function announceResult() {
  const result = game.value.result
  if (result === 'draw') return finale.value.show('和局', '棋盤已滿', false)
  if (!winner.value) return finale.value.show('對局作廢', '雙方重連逾時', false)

  const won = winner.value.id === me.value.id
  const name = Array.from(winner.value.nickname)
  const short = name.length > 12 ? name.slice(0, 12).join('') + '…' : winner.value.nickname
  const seat = winner.value.assignedSeat.toUpperCase()
  const reason = {
    connect_four: '完成連四',
    resignation: won ? '對手認輸' : '你已認輸',
    timeout: won ? '對手重連逾時' : '你重連逾時',
  }[result]
  const detail = result === 'connect_four'
    ? `${short}（${seat} 席）${reason}`
    : `${short}（${seat} 席）獲勝・${reason}`
  finale.value.show(won ? '你贏了！' : '對手獲勝！', detail, won)
}

async function presentRoom(incoming) {
  const previous = room.value
  room.value = mergeOnlineRoomSnapshot(previous, incoming)
  const move = !reconnecting.value && newOnlineMove(previous, room.value)
  const ended = previous && !previous.game?.result && game.value?.result
  if (move) {
    submittingMove.value = false
    animating.value = true
    try {
      await nextTick()
      await board.value?.animateDrop(move)
    } finally {
      animating.value = false
    }
  }
  if (ended && !disposed) {
    liveEnding.value = true
    announceResult()
  }
}

async function syncRoom() {
  if (syncRequest || !roomId.value || rejection.value === 'MISSING_CREDENTIAL') return
  const request = new AbortController()
  syncRequest = request
  try {
    const latest = await onlineRequest(credential, `/${roomId.value}/sync`, undefined, request.signal)
    if (!request.signal.aborted) {
      if (latest.revision > room.value?.revision) moveError.value = ''
      await presentRoom(latest)
      reconnecting.value = false
      if (notice.value) clearNotice()
    }
  } catch (failure) {
    if (request.signal.aborted) return
    handleFailure(failure)
  } finally {
    if (syncRequest === request) syncRequest = undefined
    scheduleSync()
  }
}

if (roomId.value && !notice.value) syncRoom()
else reconnecting.value = false

function back() {
  sessionStorage.removeItem(recoveryKey)
  forgetRoom()
  emit('back')
}

onUnmounted(() => {
  disposed = true
  clearTimeout(syncTimer)
  syncRequest?.abort()
})

async function send(path, fields, { operationId, onFailure = handleFailure } = {}) {
  if (busy.value || notice.value) return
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
      await presentRoom(response.room)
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
  if (busy.value || notice.value || reconnecting.value) return false
  chatError.value = ''
  if (pendingMessage?.body !== body) {
    pendingMessage = { body, operationId: crypto.randomUUID() }
  }
  const receipt = await send(`/${roomId.value}/messages`, { body }, {
    operationId: pendingMessage.operationId,
    onFailure(failure) {
      if (failure.apiCode) pendingMessage = undefined
      if (!failure.apiCode || Object.hasOwn(notices, failure.apiCode)) handleFailure(failure)
      else chatError.value = failure.message
    },
  })
  if (receipt) pendingMessage = undefined
  return Boolean(receipt)
}

async function enter() {
  if (busy.value || notice.value) return
  if (!pending.value) {
    error.value = ''
    validateEntry.value = true
    if (invalidName.value || invalidCode.value) return
    validateEntry.value = false
    const joining = entering.value === 'join'
    const fields = { nickname: nickname.value }
    if (joining) fields.roomCode = invitation.value.trim()
    pending.value = { path: joining ? '/join' : '', fields, operationId: crypto.randomUUID() }
    saveEntry(pending.value)
  }
  const { path, fields, operationId } = pending.value
  const receipt = await send(path, fields, {
    operationId,
    onFailure(failure) {
      if (!failure.apiCode) return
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
  if (!myTurn.value || animating.value || busy.value || notice.value || reconnecting.value) return
  moveError.value = ''
  if (cells.value[0][column - 1] !== null) {
    moveError.value = '這一欄已滿'
    return
  }
  submittingMove.value = true
  try {
    await send(`/${room.value.id}/moves`, {
      gameId: game.value.id,
      expectedTurnNumber: game.value.turnNumber,
      columnNumber: column,
    }, {
      onFailure(failure) {
        if (!failure.apiCode || Object.hasOwn(notices, failure.apiCode)) handleFailure(failure)
        else moveError.value = failure.message
      },
    })
  } finally {
    submittingMove.value = false
  }
}
</script>

<template>
  <FinaleNotice ref="finale" class="online-finale" />
  <section :class="game ? 'online-match' : 'mode-menu'">
    <div class="online-details">
      <h1>線上雙人</h1>
      <section v-if="notice" class="pause-notice" role="alert">
        <strong>{{ notice[0] }}</strong>
        <span>{{ notice[1] }}</span>
        <template v-if="rejection === 'OPERATION_MISMATCH'">
          <template v-if="roomId">
            <span>請先確認目前的房間狀態。</span>
            <button type="button" @click="syncRoom">更新房間狀態</button>
          </template>
          <button type="button" @click="clearNotice">返回</button>
        </template>
        <template v-else>
          <template v-if="roomId && rejection === 'SEAT_ALREADY_BOUND'">
            <span>你可以嘗試返回原房間。</span>
            <button type="button" @click="syncRoom">返回原房間</button>
          </template>
          <button type="button" @click="changeDialog.showModal()">使用新身分</button>
          <button type="button" @click="returnToMenu">返回選單</button>
        </template>
      </section>
      <dialog ref="changeDialog" aria-label="切換訪客身分">
        <p>新身分無法接管原座位，確定要切換嗎？</p>
        <div class="online-actions">
          <button type="button" autofocus @click="changeDialog.close()">取消</button>
          <button type="button" @click="useNewIdentity">確認使用新身分</button>
        </div>
      </dialog>
      <p v-if="error" role="alert">{{ error }}</p>
      <p v-if="reconnecting && !game" role="status">重新連線中…</p>
      <template v-if="!roomId">
        <div class="online-actions">
          <button type="button" :aria-pressed="entering === 'create'" :disabled="busy || !!pending" @click="entering = 'create'">開房</button>
          <button type="button" :aria-pressed="entering === 'join'" :disabled="busy || !!pending" @click="entering = 'join'">加入</button>
        </div>
        <form class="online-form" @submit.prevent="enter">
          <label>暱稱 <input v-model="nickname" :readonly="!!pending" :aria-invalid="invalidName"
            :aria-describedby="invalidName ? 'nickname-error' : undefined"></label>
          <p v-if="invalidName" id="nickname-error" role="alert">請輸入 1 至 255 字的暱稱</p>
          <label v-if="entering === 'join'">房碼 <input v-model="invitation" :readonly="!!pending"
            :aria-invalid="invalidCode" :aria-describedby="invalidCode ? 'room-code-error' : undefined"></label>
          <p v-if="invalidCode" id="room-code-error" role="alert">請輸入 1 至 16 字的房碼</p>
          <section v-if="pending && !busy" class="pause-notice" role="alert">
            <strong>連線中斷</strong>
            <p>{{ pending.path ? '目前無法確認是否成功加入房間。' : '目前無法確認房間是否建立成功。' }}請在網路恢復後重試。</p>
            <div class="online-actions">
              <button type="submit">{{ pending.path ? '重試加入房間' : '重試建立房間' }}</button>
              <button type="button" @click="emit('back')">稍後處理</button>
            </div>
          </section>
          <button v-else type="submit" :disabled="busy || !!notice">{{ entering === 'join' ? '加入房間' : '建立房間' }}</button>
          <p v-if="busy" role="status">連線處理中…</p>
        </form>
      </template>
      <template v-else-if="room">
        <p>房碼 <strong data-testid="room-code">{{ room.roomCode }}</strong></p>
        <section aria-label="房間玩家">
          <ul class="online-members">
            <li v-for="{ label, member } in seats" :key="label" :class="{ own: member && member.id === me.id, victor: member && member.id === winner?.id && !animating }">
              <small>{{ label }}</small>
              <template v-if="member">
                <span v-if="member.id === winner?.id && !animating" class="winner-tag">勝方</span>
                <strong>{{ member.nickname }}</strong><span v-if="member.id === me.id">（你）</span>
                <p v-if="game">{{ member.id === game.firstMemberId ? '先手' : '後手' }}</p>
                <p v-else>{{ member.ready ? '已準備' : '未準備' }}</p>
              </template>
              <span v-else>空位</span>
            </li>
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
            :disabled="busy || !!notice || reconnecting || me?.ready" @click="ready">準備</button>
          <button type="button" :disabled="busy || !!notice || reconnecting" @click="leave">離開房間</button>
        </div>
        <template v-else-if="!game.result">
          <button type="button" :disabled="busy || !!notice || reconnecting" @click="confirmation.showModal()">離開對局</button>
          <dialog ref="confirmation" aria-labelledby="leave-title">
            <p id="leave-title">離開這局會視為認輸。</p>
            <div class="online-actions">
              <button type="button" autofocus @click="confirmation.close()">取消</button>
              <button type="button" :disabled="busy || !!notice || reconnecting" @click="leave">確認離開</button>
            </div>
          </dialog>
        </template>
        <OnlineChat v-model="draft" :messages="room.messages" :disabled="busy || !!notice || reconnecting" :error="chatError"
          :send-message="sendChatMessage" />
      </template>
      <button v-if="!pending && !notice && (!room || game?.result)" type="button" :disabled="busy"
        @click="back">返回選擇模式</button>
    </div>
    <div v-if="game" class="online-board">
      <div class="turn-status">
        <p v-if="!game.result && (reconnecting || room.status === 'paused')" class="pause-notice" role="status">
          <strong>對局暫停・第 {{ game.turnNumber }} 手</strong>
          <span>{{ reconnecting ? '重新連線中…' : '等待對手重連' }}</span>
        </p>
        <p v-else-if="!game.result && game.turnNumber">
          <strong data-testid="online-turn">{{ myTurn ? '輪到你' : '輪到對手' }}</strong>・<span>第 {{ game.turnNumber }} 手</span>
        </p>
        <p v-if="moveError && !game.result && !reconnecting && room.status !== 'paused'" role="alert">{{ moveError }}</p>
        <p v-if="submittingMove" role="status">正在確認落子…</p>
      </div>
      <GameBoard ref="board" :winner="markedWinner" :pulse-win="liveEnding" :cells="cells" :names="names" :disabled="busy || !!notice || reconnecting || animating || !myTurn"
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
.online-members { display: grid; gap: .5rem; padding: 0; list-style: none; }
.online-members li { padding: .65rem .85rem; background: #f9f6ed; border: 1px solid #d7d0c0; border-radius: .75rem; overflow-wrap: anywhere; }
.online-members .own:not(.victor) { border-color: #ad8068; background: #f2e7d9; }
.online-members .winner-tag { float: right; margin-left: .35rem; }
.online-members small { margin-right: .6rem; color: #5d6456; }
.online-members p { margin: .25rem 0 0; font-size: .9rem; }
.online-match { display: grid; grid-template: "board details" / minmax(0, 1fr) minmax(12rem, 16rem); gap: 1.5rem; }
.online-details { grid-area: details; }
.turn-status {
  height: 5.5rem;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  justify-content: safe center;
  gap: .25rem;
  overflow-wrap: anywhere;
}
.turn-status p { margin: 0; }
.turn-status [role="alert"] { color: #883c25; }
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
