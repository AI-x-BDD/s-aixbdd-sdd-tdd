<script setup>
import { nextTick, ref } from 'vue'

defineProps({
  cells: { type: Array, required: true },
  names: { type: Object, required: true },
  disabled: Boolean,
})

defineEmits(['play'])
const board = ref(null)

async function animateDrop({ row, column }) {
  await nextTick()
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

  const piece = board.value.querySelector(`[data-row="${row}"][data-column="${column}"] .piece`)
  const rise = piece.getBoundingClientRect().top - board.value.getBoundingClientRect().top + piece.offsetHeight
  await piece.animate([
    { transform: `translateY(-${rise}px)` },
    { transform: 'translateY(0)' },
  ], { duration: 240, easing: 'cubic-bezier(.38,.04,.78,.65)' }).finished
}

defineExpose({ animateDrop })
</script>

<template>
  <div class="board-surface">
  <div ref="board" class="board" role="grid" aria-label="四子棋棋盤">
    <div v-for="(row, r) in cells" :key="r" class="board-row" role="row">
      <div
        v-for="(piece, c) in row"
        :key="c"
        class="cell"
        role="gridcell"
        :data-row="r + 1"
        :data-column="c + 1"
        :aria-label="`第 ${r + 1} 列第 ${c + 1} 欄，${names[piece] ?? '空位'}`"
      >
        <span v-if="piece" class="piece" :class="piece.toLowerCase()" aria-hidden="true"></span>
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
        @click="$emit('play', column)"
      ><span>{{ column }}</span></button>
    </div>
  </div>
</template>

<style scoped>
.board-surface {
  --board-gap: clamp(.32rem, 1.2vw, .9rem);
  --board-padding: clamp(.55rem, 2vw, 1.4rem);
  position: relative;
  padding-bottom: 2.5rem;
}
.board {
  display: grid;
  gap: var(--board-gap);
  padding: var(--board-padding);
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
.column-controls {
  position: absolute;
  inset: 0 var(--board-padding);
  display: grid;
  grid-template-columns: repeat(7, minmax(0, 1fr));
  gap: var(--board-gap);
}
.column-controls button {
  display: flex;
  align-items: end;
  justify-content: center;
  border: 0;
  background: transparent;
  padding: 0 0 .2rem;
  border-radius: .5rem;
}
.column-controls button:not(:disabled):hover { background: transparent; }
.column-controls button span { min-width: 2rem; padding: .15rem; border-radius: .4rem; }
.column-controls button:not(:disabled):hover span { background: #f2e7d9; }
</style>
