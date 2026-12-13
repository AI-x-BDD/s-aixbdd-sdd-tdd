<script setup>
import { computed, ref } from 'vue'
import FinaleNotice from './components/FinaleNotice.vue'
import GameBoard from './components/GameBoard.vue'
import { savedOnlineRoom, pendingEntry } from './onlineGameApi.js'
import OnlineRoom from './components/OnlineRoom.vue'
import { createGameApi } from './gameApi.js'

import { enableAudio, muted, toggleSound, loadPreference } from './dropAudio.js'

const createContext = () => new AudioContext()
const savePreference = (key, value) => localStorage.setItem(key, value)

loadPreference(key => localStorage.getItem(key))

const api = createGameApi(window.fetch.bind(window))
const game = ref(null)
const onlineEnabled = ['online', 'online-e2e'].includes(import.meta.env.MODE)
const online = ref(onlineEnabled && !!(savedOnlineRoom() || pendingEntry()))
if (online.value) enableAudio(createContext)
const board = ref(null)
const finale = ref(null)
const displayedBoard = ref(null)
const robotTurn = ref(null)
const needsSync = ref(false)
const busy = ref(null)
const errorMessage = ref('')
const modes = {
  ROBOT: { label: '與機器人對戰', title: '單人對局', names: { FIRST: '你', SECOND: '機器人' } },
  LOCAL: { label: '雙人對戰', title: '雙人對局', names: { FIRST: '玩家 A', SECOND: '玩家 B' } },
}
const mode = computed(() => modes[game.value?.mode])
const names = computed(() => mode.value?.names)
const activeParticipant = computed(() => robotTurn.value === null ? game.value?.nextParticipant : 'SECOND')
const currentTurn = computed(() => robotTurn.value ?? game.value?.turnNumber)
const resultText = computed(() => {
  if (game.value?.result === 'DRAW') return '和局'
  if (game.value?.result !== 'WIN') return ''
  const separator = game.value.mode === 'ROBOT' ? '' : ' '
  return `${names.value[game.value.winner]}${separator}獲勝`
})

function showModes() {
  game.value = null
  errorMessage.value = ''
  needsSync.value = false
}

async function startGame(mode) {
  if (busy.value) return
  busy.value = '正在開局…'
  errorMessage.value = ''
  try {
    game.value = await api.createGame(mode)
    needsSync.value = false
  } catch (error) {
    errorMessage.value = error.code === 'INVALID_REQUEST'
      ? error.message
      : '無法開局，請再試一次。'
  } finally {
    busy.value = null
  }
}

function presentGame(snapshot) {
  game.value = snapshot
  if (snapshot.result === 'WIN') {
    const local = snapshot.mode === 'LOCAL'
    const won = local || snapshot.winner === 'FIRST'
    const title = local ? `${names.value[snapshot.winner]} 贏了！` : won ? '你贏了！' : '機器人獲勝！'
    finale.value.show(title, '完成連四', won)
  } else if (snapshot.result === 'DRAW') {
    finale.value.show('和局', '棋盤已滿', false)
  }
}

async function refreshGame() {
  try {
    presentGame(await api.getGame(game.value.gameId))
    needsSync.value = false
    return true
  } catch (error) {
    if (error.code === 'GAME_NOT_FOUND') {
      game.value = null
      needsSync.value = false
      errorMessage.value = error.message
    } else {
      needsSync.value = true
      errorMessage.value = '暫時無法確認落子，請再試一次。'
    }
    return false
  }
}

async function play(column) {
  if (busy.value || game.value?.result !== 'IN_PROGRESS') return
  const priorTurn = game.value.turnNumber
  busy.value = '正在落子…'
  errorMessage.value = ''

  try {
    if (needsSync.value) {
      if (!await refreshGame()) return
      if (game.value.result !== 'IN_PROGRESS') return
      if (game.value.turnNumber !== priorTurn) {
        errorMessage.value = '回合已更新，請查看最新棋盤。'
        return
      }
    }
    const { game: snapshot, moves } = await api.playMove(game.value.gameId, column, priorTurn)
    displayedBoard.value = game.value.board.map((row) => [...row])
    for (const move of moves) {
      if (game.value.mode === 'ROBOT' && move.participant === 'SECOND') {
        robotTurn.value = move.turnNumber
      }
      displayedBoard.value[move.row - 1][move.column - 1] = move.participant
      await board.value.animateDrop(move)
    }
    presentGame(snapshot)
  } catch (error) {
    switch (error.code) {
      case 'COLUMN_FULL':
        errorMessage.value = `第 ${column} 欄已滿，請選其他欄。`
        break
      case 'GAME_NOT_FOUND':
        game.value = null
        errorMessage.value = error.message
        break
      case 'STALE_TURN':
      case 'GAME_FINISHED':
        if (await refreshGame()) errorMessage.value = error.message
        break
      case 'INVALID_REQUEST':
        errorMessage.value = error.message
        break
      default:
        needsSync.value = true
        errorMessage.value = '暫時無法確認落子，請再試一次。'
    }
  } finally {
    displayedBoard.value = null
    robotTurn.value = null
    busy.value = null
  }
}
</script>

<template>
  <main class="shell" @click.capture="enableAudio(createContext)">
    <header class="masthead">
      <span class="brand"><span aria-hidden="true" class="mark"></span>CONNECT FOUR</span>
      <div v-if="game || online" class="game-tools">
        <span class="mode">{{ online ? '線上雙人' : '訪客對局' }}</span>
        <button type="button" class="sound" @click="toggleSound(createContext, savePreference)">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor"
            stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
            <path d="M3 9h4l5-4v14l-5-4H3z" />
            <path v-if="muted" d="m16 10 5 5m0-5-5 5" />
            <path v-else d="M16 9q3 3 0 6m3-9q6 6 0 12" />
          </svg>
          {{ muted ? '開啟音效' : '靜音' }}
        </button>
      </div>
    </header>

    <OnlineRoom v-if="online" @back="online = false" />
    <section v-else-if="!game" class="mode-menu">
      <h1>四子棋</h1>
      <h2>選擇模式</h2>
      <p v-if="errorMessage" class="error" role="alert">{{ errorMessage }}</p>
      <p v-if="busy" role="status">{{ busy }}</p>
      <div class="mode-options">
        <button
          v-for="(option, key) in modes"
          :key="key"
          type="button"
          :disabled="!!busy"
          @click="startGame(key)"
        >{{ option.label }}</button>
        <button v-if="onlineEnabled" type="button" :disabled="!!busy" @click="online = true">線上雙人</button>
      </div>
    </section>

    <section v-else class="game-layout">
      <FinaleNotice :key="`result-${game.gameId}`" ref="finale" />
      <div class="play-area">
        <h2 class="eyebrow">{{ mode.title }}</h2>
        <h1>四子棋</h1>
        <p class="game-hint">選一欄落子，連成四顆就贏。</p>
        <GameBoard
          :key="game.gameId"
          ref="board"
          :cells="displayedBoard ?? game.board"
          :names="names"
          :participant="game.nextParticipant"
          :winner="game.winner"
          :disabled="!!busy || game.result !== 'IN_PROGRESS'"
          @play="play"
        />
        <div class="board-caption">
          <span>點選任一欄落子</span>
          <span>7 欄 × 6 列</span>
        </div>
        <p v-if="errorMessage" class="error" role="alert">{{ errorMessage }}</p>
        <p v-if="busy" role="status">{{ busy }}</p>
      </div>
      <aside class="side-panel" aria-label="對局資訊">
        <div class="match-title">
          <p class="eyebrow">對局狀態</p>
          <h2>{{ mode.label }}</h2>
        </div>
        <div class="players" role="group" aria-label="對局玩家">
          <section
            v-for="(name, participant) in names"
            :key="participant"
            class="player-card"
            :class="{ victor: game.winner === participant }"
            :aria-label="name"
            :aria-current="activeParticipant === participant ? 'true' : undefined"
          >
            <span class="player-dot" :class="participant.toLowerCase()" aria-hidden="true"></span>
            <div>
              <h3>{{ name }}</h3>
              <p v-if="robotTurn !== null && participant === 'SECOND'" role="status">思考中…</p>
              <p v-else-if="game.result === 'IN_PROGRESS' && activeParticipant === participant">
                {{ game.mode === 'ROBOT' ? '輪到你下' : '輪到下棋' }}
              </p>
              <p v-else-if="game.result === 'IN_PROGRESS'">
                {{ game.mode === 'ROBOT' && participant === 'SECOND' ? '等待你的落子' : '等待對手落子' }}
              </p>
            </div>
            <span v-if="game.winner === participant" class="winner-tag">勝方</span>
            <span v-else-if="activeParticipant === participant" class="turn-badge">第 {{ currentTurn }} 手</span>
          </section>
        </div>
        <section v-if="game.result !== 'IN_PROGRESS'" class="result-card" aria-label="對局結果">
          <h2 role="status">{{ resultText }}</h2>
        </section>
        <template v-else>
          <section class="landing-help">
            <h2>落點預覽</h2>
            <p>棋子會落在該欄最下方的空格。</p>
          </section>
        </template>
        <div class="match-actions">
          <button type="button" :disabled="!!busy" @click="startGame(game.mode)">
            {{ game.result === 'IN_PROGRESS' ? '重新開始' : '再玩一局' }}
          </button>
          <button type="button" class="mode-return" :disabled="!!busy" @click="showModes">選擇模式</button>
        </div>
      </aside>
    </section>
  </main>
</template>

<style>
:root {
  font-family: system-ui, 'PingFang TC', 'Microsoft JhengHei', sans-serif;
  color: #282d24;
  background: #faf8f2;
  font-synthesis: none;
}
* { box-sizing: border-box; }
body { margin: 0; min-width: 280px; background: linear-gradient(155deg, #faf8f2, #eee9dd); }
button {
  font: inherit;
  font-weight: 650;
  color: #282d24;
  background: #f9f6ed;
  border: 1px solid #aba28e;
  border-radius: .65rem;
  padding: .65rem 1rem;
  cursor: pointer;
}
button:disabled { opacity: .62; cursor: default; }
button:focus-visible { outline: 2px solid #88402d; outline-offset: 3px; }
button:not(:disabled):hover { background: #f2e7d9; }
.shell { max-width: 76rem; min-height: 100vh; margin: auto; padding: 1.25rem clamp(1rem, 4vw, 3.25rem) 3rem; }
.masthead { display: flex; align-items: center; justify-content: space-between; padding: .6rem 0 1rem; border-bottom: 1px solid #d7d0c0; }
.brand { display: inline-flex; align-items: center; gap: .65rem; font-size: .75rem; font-weight: 750; letter-spacing: .13em; }
.mark { width: 1.35rem; aspect-ratio: 1; border: 4px solid #383b33; border-radius: 50%; background: #f27a5b; }
.game-tools, .sound { display: inline-flex; align-items: center; gap: .75rem; }
.sound { justify-content: center; gap: .35rem; min-width: 7rem; padding: .5rem; font-size: .875rem; border-radius: 2rem; }
@media (max-width: 30rem) {
  .game-tools .mode { display: none; }
  .masthead { flex-wrap: wrap; gap: .5rem; }
}
.mode { color: #5d6456; font-size: .9rem; }
.mode-menu { max-width: 36rem; margin: clamp(2rem, 12vh, 8rem) auto 0; padding: clamp(1.25rem, 5vw, 3rem); background: #f9f6ed; border: 1px solid #d7d0c0; border-radius: 1.2rem; }
.mode-options { display: grid; gap: .75rem; margin-top: 1.35rem; }
.game-layout { display: grid; grid-template-columns: minmax(0, 1fr) minmax(17rem, 20rem); gap: clamp(1rem, 4vw, 3rem); align-items: start; margin-top: 2rem; }
h1 { font-family: 'Songti TC', 'PMingLiU', Georgia, serif; font-size: clamp(2rem, 5vw, 3.8rem); margin: 0 0 1rem; }
h2 { font-size: 1.05rem; margin: 0; }
.game-hint { margin: -.5rem 0 0; color: #5d6456; }
.eyebrow { margin: 0 0 .35rem; color: #626957; font-size: .9rem; font-weight: 500; letter-spacing: .1em; }
.play-area h1 { line-height: 1.12; }
.board-caption {
  display: flex;
  justify-content: space-between;
  margin: 1.25rem .5rem 0;
  font-size: .85rem;
  color: #555c4e;
}
.board-caption span:first-child::before { content: ''; display: inline-block; width: .55rem; height: .55rem; margin-right: .55rem; border-radius: 50%; background: #c85a40; }
.side-panel { display: grid; gap: 1.6rem; padding-top: 3rem; }
.match-title h2 { font-size: 1.8rem; }
.players { background: #f9f6ed; border: 1px solid #d7d0c0; border-radius: 1.25rem; padding: .75rem; }
.player-card {
  display: flex;
  align-items: center;
  gap: .75rem;
  min-height: 5.5rem;
  padding: .75rem;
  border: 1px solid transparent;
  border-radius: .85rem;
}
.player-card h3 { margin: 0; font-size: 1.1rem; }
.player-card + .player-card { margin-top: .5rem; }
.turn-badge {
  margin-left: auto;
  padding: .4rem .85rem;
  border-radius: 2rem;
  background: #282d24;
  color: white;
  font-weight: 650;
  font-size: .8rem;
  white-space: nowrap;
}
.match-actions { display: flex; flex-wrap: wrap; gap: .6rem; }
.player-card[aria-current="true"] { background: #f2e7d9; border-color: #ad8068; }
.player-card p { font-size: .85rem; color: #5d6456; margin: .2rem 0 0; }
.player-card[aria-current="true"] p { color: #88402d; }
.player-dot { flex: none; width: 2.25rem; aspect-ratio: 1; border-radius: 50%; border: 1px solid #282d2444; }
.player-dot.first { background: #f27a5b; }
.player-dot.second { background: #e6d2aa; }
.landing-help { padding: .75rem 0; border-top: 1px solid #d7d0c0; }
.landing-help p { margin: .35rem 0 0; color: #5d6456; }
.result-card {
  padding: 1rem;
  background: #ece6d6;
  border: 1px solid #d7d0c0;
  border-radius: .85rem;
}
.shell .victor {
  background: #fff1c9;
  outline: 3px solid #ad651c;
  outline-offset: -2px;
  box-shadow: 0 3px 10px #82521b20;
}
.winner-tag {
  display: inline-block;
  margin-left: auto;
  border-radius: 2rem;
  padding: .28rem .72rem;
  background: #754214;
  color: #fff8dd;
  font-size: .85rem;
  font-weight: 750;
  white-space: nowrap;
}
.mode-return { background: transparent; }
.error { color: #88402d; }
@media (max-width: 680px) {
  .game-layout { grid-template-columns: minmax(0, 1fr); }
  .side-panel { padding-top: 0; gap: 1rem; }
  .player-card { padding: .5rem; gap: .5rem; }
  .turn-badge { padding-inline: .6rem; }
}
</style>
