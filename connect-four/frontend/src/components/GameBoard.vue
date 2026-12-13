<script setup>
import { computed, nextTick, onUnmounted, ref } from 'vue'

import { winningCells } from '../winningCells.js'
import { slide, beginDrop, silence } from '../dropAudio.js'

const props = defineProps({
  cells: { type: Array, required: true },
  names: { type: Object, required: true },
  disabled: Boolean,
  winner: { type: String, default: null },
  pulseWin: { type: Boolean, default: true },
  participant: { type: String, default: null },
})

defineEmits(['play'])
const marked = computed(() => winningCells(props.cells, props.winner))
const board = ref(null)
const hoveredColumn = ref(null)
const focusedColumn = ref(null)
const activeColumn = computed(() => props.disabled ? null : focusedColumn.value ?? hoveredColumn.value)
const landingRow = computed(() => {
  const column = activeColumn.value
  if (column === null) return -1
  return props.cells.findLastIndex((row) => row[column - 1] === null)
})

function syncColumnFocus(event, column) {
  if (focusedColumn.value !== null && focusedColumn.value !== column) {
    event.currentTarget.focus({ preventScroll: true })
  }
}

const effects = new Set()

onUnmounted(() => {
  silence()
  for (const effect of effects) effect.cancel()
})

async function playEffect(target, frames, duration, easing = 'linear') {
  const effect = target.animate(frames, { duration, easing })
  effects.add(effect)
  try {
    await effect.finished
  } catch (error) {
    if (error.name !== 'AbortError') throw error
  } finally {
    effects.delete(effect)
  }
}

async function animateDrop({ row, column }, random = Math.random) {
  await nextTick()
  if (!board.value) return
  const piece = board.value.querySelector(`[data-row="${row}"][data-column="${column}"] .piece`)
  const impact = beginDrop()
  const force = Math.sqrt(row / props.cells.length)
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  if (!reduced) {
    const rise = piece.getBoundingClientRect().top - board.value.getBoundingClientRect().top + piece.offsetHeight
    slide(.24 * force, random)
    await playEffect(piece, [
      { transform: `translateY(-${rise}px)` },
      { transform: 'translateY(0)' },
    ], 240 * force, 'cubic-bezier(.38,.04,.78,.65)')
    if (!board.value) return
  }

  impact(row === props.cells.length, force)
  if (reduced) return
  const tilt = (column - 4) / 3 * .4
  const shake = amplitude => ({
    transform: `translateY(${5 * force * amplitude}px) rotate(${tilt * force * amplitude}deg)`,
    easing: 'ease-out',
  })
  await Promise.all([
    playEffect(board.value, [shake(0), shake(1), shake(-.45), shake(.16), shake(0)], 160),
    playEffect(piece, [
      { transform: 'translateY(0)' },
      { transform: `translateY(-${6 * force}px)`, offset: .42 },
      { transform: 'translateY(0)' },
    ], 125, 'ease-in-out'),
  ])
}

defineExpose({ animateDrop })
</script>

<template>
  <div class="board-surface">
    <div class="preview-strip">
      <span
        v-if="landingRow >= 0 && participant"
        class="piece waiting-piece"
        :class="participant.toLowerCase()"
        :style="{ gridColumn: activeColumn }"
        role="img"
        :aria-label="`${names[participant]} 待落棋子`"
      ></span>
    </div>
    <div ref="board" class="board" :class="{ celebrating: winner && pulseWin }" role="grid" aria-label="四子棋棋盤">
      <div v-for="(row, r) in cells" :key="r" class="board-row" role="row">
        <div
          v-for="(piece, c) in row"
          :key="c"
          class="cell"
          role="gridcell"
          :aria-description="marked.has(`${r + 1},${c + 1}`) ? '致勝連線' : undefined"
          :data-row="r + 1"
          :data-column="c + 1"
          :aria-label="`第 ${r + 1} 列第 ${c + 1} 欄，${names[piece] ?? '空位'}`"
        >
          <span v-if="piece" class="piece" :class="piece.toLowerCase()" aria-hidden="true"></span>
          <template v-else-if="landingRow === r && activeColumn === c + 1">
            <span class="drop-guide" :style="{ '--rows-above': r }" aria-hidden="true"></span>
            <span class="landing-ring" role="img" aria-label="落點預覽"></span>
          </template>
        </div>
      </div>
    </div>
    <div class="column-controls" aria-label="選擇落子欄">
      <button
        v-for="column in 7"
        :key="column"
        type="button"
        :aria-label="`第 ${column} 欄`"
        :disabled="disabled"
        :class="{ preview: activeColumn === column && landingRow >= 0 }"
        @pointerenter="hoveredColumn = column"
        @pointermove="syncColumnFocus($event, column)"
        @pointerleave="hoveredColumn = null"
        @focus="focusedColumn = column"
        @blur="focusedColumn = null"
        @click="$emit('play', column)"
      ><span>{{ column }}</span></button>
    </div>
  </div>
</template>

<style scoped>
.board-surface {
  --board-gap: clamp(.32rem, 1.2vw, .9rem);
  --board-padding: clamp(.55rem, 2vw, 1.4rem);
  --strip-height: clamp(1.5rem, 5vw, 3.4rem);
  --label-height: 2rem;
  position: relative;
}
.preview-strip {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  align-items: center;
  justify-items: center;
  gap: var(--board-gap);
  margin: 0 var(--board-padding);
  height: var(--strip-height);
}
.waiting-piece { max-width: clamp(1.2rem, 4vw, 2.8rem); }
.drop-guide {
  position: absolute;
  bottom: 89%;
  height: calc(var(--rows-above) * (100% + var(--board-gap)) + 11% + .35rem);
  border-left: 2px dashed #f5b09d;
  pointer-events: none;
}
.landing-ring {
  width: 78%;
  aspect-ratio: 1;
  border: 2px dashed #f9f6ed;
  border-radius: 50%;
}
.board {
  display: grid;
  gap: var(--board-gap);
  padding: var(--label-height) var(--board-padding) var(--board-padding);
  border: 1px solid #20231d;
  border-radius: 1.2rem;
  background: linear-gradient(#383b33, #22251f);
  box-shadow: 0 .5rem 1.1rem #25291e26, inset 0 1px #ffffff24;
}
.board-row {
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: var(--board-gap);
}
.cell {
  position: relative;
  display: grid;
  place-items: center;
  aspect-ratio: 1;
  border-radius: 50%;
  background: #171a16;
  box-shadow: inset 0 .15rem .3rem #0009, 0 1px #ffffff24;
}
.piece {
  width: 92%;
  aspect-ratio: 1;
  border-radius: 50%;
  box-shadow: inset 0 0 0 3px #ffffff28, 0 2px 3px #0006;
}
.first { background: radial-gradient(circle at 35% 26%, #ffa087, #f27a5b 52%, #c75a43); }
.second { background: radial-gradient(circle at 35% 26%, #fff4d6, #e6d2aa 52%, #bd9f71); }
.cell[aria-description] .piece {
  outline: 3px solid #ffda69;
  outline-offset: 1px;
  box-shadow: inset 0 0 0 2px #482c18, 0 0 12px #ffbe45b0;
}
@media (prefers-reduced-motion: no-preference) {
  .celebrating .cell[aria-description] .piece { animation: celebrate .52s ease-in-out 2; }
}
@keyframes celebrate {
  50% { filter: brightness(1.25); outline-color: #fff9d5; }
}
.column-controls {
  position: absolute;
  inset: 0 var(--board-padding);
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: var(--board-gap);
}
.column-controls button {
  display: flex;
  align-items: start;
  justify-content: center;
  border: 0;
  background: transparent;
  padding: var(--strip-height) 0 0;
  color: #e8e5d9;
  font-size: .85rem;
  border-radius: .5rem;
}
.column-controls button:not(:disabled):hover { background: transparent; }
.column-controls button span {
  width: 100%;
  line-height: var(--label-height);
  font-variant-numeric: tabular-nums;
}
.column-controls button:not(:disabled).preview { background-color: rgba(242, 231, 217, 0.14); }
.column-controls button.preview span { color: #ffb39b; }
</style>
