<script setup>
import { onUnmounted, ref } from 'vue'
import { playFinale } from '../dropAudio.js'

const message = ref(null)
let timer

function handleEscape(event) {
  if (event.key === 'Escape' && !event.isComposing) close()
}

function close() {
  clearTimeout(timer)
  window.removeEventListener('keydown', handleEscape)
  message.value = null
}

function show(title, detail, bright) {
  close()
  message.value = { title, detail, bright }
  playFinale(bright)
  timer = setTimeout(close, 4000)
  window.addEventListener('keydown', handleEscape)
}

onUnmounted(close)
defineExpose({ show })
</script>

<template>
  <div v-if="message" class="finale" :class="{ bright: message.bright }"
    role="status" aria-label="終局提示" aria-atomic="true">
    <svg class="emblem" viewBox="0 0 80 80" fill="none" aria-hidden="true">
      <circle cx="40" cy="40" r="31" fill="currentColor" opacity=".17"/>
      <g stroke="#493722" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">
        <template v-if="message.bright">
          <path d="M24 27H13q0 19 18 18M56 27h11q0 19-18 18" stroke-width="4"/>
          <path d="M37 46v9l-9 5h24l-9-5v-9" fill="#ef9b40"/>
          <path d="M22 20h36c-1 18-5 30-18 30S23 38 22 20Z" fill="#ffc754"/>
          <path d="M28 25q1 10 4 13" stroke="#fff3b9" stroke-width="3"/>
          <path d="m41 25 3 6 6 1-5 5 1 6-5-3-6 3 1-6-5-5 7-1Z" fill="#fff5d1" stroke="none"/>
          <rect x="26" y="59" width="28" height="6" rx="2" fill="#493722"/>
        </template>
        <g v-else>
          <circle cx="32" cy="34" r="16" fill="#f18a69"/>
          <circle cx="48" cy="46" r="16" fill="#efdab0"/>
          <circle cx="48" cy="46" r="10" stroke="#b49868" stroke-width="1.8"/>
        </g>
      </g>
      <path v-if="message.bright" class="rays" d="M15 17 9 11m56 6 6-6M40 12V4M11 49l-7 3m65-3 7 3"
        stroke="currentColor" stroke-width="4" stroke-linecap="round"/>
    </svg>
    <div class="copy">
      <div class="kicker">對局結束</div>
      <strong>{{ message.title }}</strong>
      <div class="reason">{{ message.detail }}</div>
    </div>
    <button type="button" aria-label="關閉終局提示" @click="close">
      <svg aria-hidden="true" width="16" height="16" viewBox="0 0 16 16">
        <path d="m3 3 10 10M3 13 13 3" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
    </button>
  </div>
</template>

<style scoped>
.finale {
  position: fixed;
  z-index: 10;
  inset: clamp(5rem, 14vh, 9rem) 0 auto;
  margin: auto;
  width: min(24rem, 94vw);
  padding: 1rem 2.75rem 1rem 1rem;
  display: flex;
  align-items: center;
  gap: .9rem;
  border: 2px solid #39372a;
  border-radius: 1.65rem;
  color: #282d24;
  background: linear-gradient(110deg, #eeeade, #fffdf7 68%);
  box-shadow: 0 5px #39372a, 0 16px 34px #201b1340;
  pointer-events: none;
}
.bright { background: linear-gradient(112deg, #ffe6a9, #fffaea 62%); }
.emblem { flex: none; width: 24%; color: #8c8064; }
.bright .emblem { color: #da832e; }
.copy { min-width: 0; }
.kicker { font-size: .75rem; letter-spacing: .21em; color: #6e5737; font-weight: 700; }
strong { display: block; margin: .16rem 0; font-size: clamp(1.3rem, 6vw, 1.85rem); line-height: 1.3; }
.reason { font-size: .9rem; color: #534833; overflow-wrap: anywhere; }
.finale button {
  pointer-events: auto;
  position: absolute;
  right: .2rem;
  top: .2rem;
  width: 2.75rem;
  height: 2.75rem;
  padding: 0;
  border: none;
  border-radius: 50%;
  background: transparent;
  display: grid;
  place-items: center;
}
.finale button:hover { background: #513c1c15; }
@media (max-width: 680px) {
  .finale { top: min(6.25rem, 18vh); min-height: 7.35rem; }
}
.online-finale {
  top: min(5.75rem, 16vh);
  min-height: 0;
  padding-block: .45rem;
}
.online-finale .emblem { width: 21%; }
@media (prefers-reduced-motion: no-preference) {
  .finale { animation: arrive .38s ease-out; }
  .rays { transform-origin: center; animation: shine .55s ease-out; }
}
@keyframes arrive {
  from { opacity: 0; transform: translateY(-22px) scale(.8); }
  60% { opacity: 1; transform: translateY(4px) scale(1.045); }
  to { transform: none; }
}
@keyframes shine {
  from { transform: scale(.45); opacity: 0; }
  70% { transform: scale(1.12); opacity: 1; }
}
</style>
