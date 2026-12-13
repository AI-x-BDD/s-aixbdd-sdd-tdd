import { ref } from 'vue'

const key = 'connect-four-muted'
export const muted = ref(false)

export function loadPreference(read) {
  try {
    muted.value = read(key) === 'true'
  } catch {
    // 儲存空間不可用時，沿用分頁內的選擇。
  }
}

export function toggleSound(createContext, save) {
  muted.value = !muted.value
  if (muted.value) silence()
  else enableAudio(createContext)
  try {
    save(key, String(muted.value))
  } catch {
    // 私密模式可能限制寫入。
  }
}

let context
const active = new Set()

export function enableAudio(createContext) {
  if (muted.value) return
  try {
    context ??= createContext()
    if (context.state === 'suspended') context.resume().catch(() => {})
  } catch {
    // 裝置可能拒絕建立音訊，仍讓操作繼續。
  }
}

let generation = 0

export function beginDrop() {
  const current = generation
  const enabled = !muted.value
  return (bottom, force) => {
    if (enabled && current === generation) impact(bottom, force)
  }
}

export function silence() {
  generation++
  for (const source of active) source.stop()
  active.clear()
}

function play(duration, sample) {
  if (muted.value || context?.state !== 'running') return
  try {
    render(duration, sample)
  } catch {
    // 本手略過音訊，不延後補播。
  }
}

function render(duration, sample) {
  const rate = context.sampleRate
  const buffer = context.createBuffer(1, Math.ceil(rate * duration), rate)
  const data = buffer.getChannelData(0)
  for (let i = 0; i < data.length; i++) data[i] = sample(i / rate)
  const source = context.createBufferSource()
  source.buffer = buffer
  source.connect(context.destination)
  source.onended = () => active.delete(source)
  source.start()
  active.add(source)
}

const wave = cycles => Math.sin(2 * Math.PI * cycles)

export function slide(duration, random) {
  // 淡入淡出的下滑聲，加入少許滑軌摩擦。
  let air = 0
  play(duration, t => {
    air = air * .88 + (random() - .5) * .12
    const envelope = Math.sin(Math.PI * t / duration) ** 2
    return envelope * (.022 * wave(660 * t - 190 * t * t / duration) + .14 * air)
  })
}

function impact(bottom, force) {
  // 短促的塑膠敲擊，疊子較高，空腔底部的低頻衰減較慢。
  const pitch = bottom ? 245 : 435
  const decay = bottom ? 32 : 52
  play(.15, t => {
    const ring = wave(pitch * t) + .42 * wave(pitch * 2.67 * t) * Math.exp(-55 * t)
    const tap = .32 * wave(1790 * t) * Math.exp(-250 * t)
    return .3 * force * (ring * Math.exp(-decay * t) + tap)
  })
}

// 同一段波形內安排所有音符，靜音或換局即可一次停止。
export function playFinale(bright) {
  const notes = bright ? [523.25, 659.25, 784, 1046.5] : [392, 329.63, 293.66]
  play(.94, time => {
    let chord = 0
    for (const [index, pitch] of notes.entries()) {
      const age = time - .115 * index
      if (age < 0) break
      const strike = Math.min(1, age / .009) * Math.exp(-7 * age)
      chord += strike * (wave(age * pitch) + .22 * wave(age * pitch * 2))
    }
    return .115 * chord * Math.min(1, (.94 - time) / .08)
  })
}
