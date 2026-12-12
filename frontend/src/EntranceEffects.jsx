import { useEffect, useState } from 'react'
import './EntranceEffects.css'

const SPLASH_MS = 1600

// 玩家沒有暫停動效，作業系統也沒有設定減少動態時，才播放過場（FR-009）
function canAnimate(motion) {
  return motion && !window.matchMedia('(prefers-reduced-motion: reduce)').matches
}

// 第 count 次的特效還沒播完就回傳 true；播放 ms 毫秒後由計時器結束。
// 不能播放動畫時（暫停動效或減少動態），這一次直接記為已結束，恢復播放後也不重播（FR-009、FR-010）
function usePlaying(count, ms, animate) {
  const [finished, setFinished] = useState(0)
  if (!animate && count > finished) setFinished(count)
  useEffect(() => {
    if (!count) return
    const timer = setTimeout(() => setFinished(count), ms)
    return () => clearTimeout(timer)
  }, [count, ms])
  return count > finished
}

// 配對閃光：每次配對成功（matchCount 加一）播放一次，時間到就移除（FR-005）；暫停動效時不播放（FR-009）
export default function EntranceEffects({ matchCount, motion }) {
  const animate = canAnimate(motion)
  const splashing = usePlaying(matchCount, SPLASH_MS, animate)

  return (
    <div className="entrance">
      {animate && splashing && (
        <div key={matchCount} className="match-splash" data-testid="match-splash">
          <div className="screen-flash" data-testid="screen-flash" />
          <p className="splash-text">配對，已進入對戰房間</p>
        </div>
      )}
    </div>
  )
}

const GATE_MS = 2000

// 開場動畫的速度線層；playing 由 App 第一次掛載時的計時器決定（FR-001）
export function IntroEffect({ playing, motion }) {
  if (!playing || !canAnimate(motion)) return null
  return <span className="intro-effect" data-testid="intro-effect" aria-hidden="true" />
}

// 開始過場：房間狀態從準備中變成對戰中時播放一次，雙方畫面都走這裡（FR-007）
export function StartGate({ room, motion }) {
  // 上一次看到的房間狀態、開局的次數與當時的玩家暱稱；在 render 中比對狀態，不另外觸發一次 render
  const [seen, setSeen] = useState({ status: room.status, starts: 0, names: [] })
  if (seen.status !== room.status) {
    const started = seen.status === 'preparing' && room.status === 'playing'
    setSeen({
      status: room.status,
      starts: started ? seen.starts + 1 : seen.starts,
      names: started ? room.players.map((p) => p.nickname) : seen.names,
    })
  }
  const animate = canAnimate(motion)
  const opening = usePlaying(seen.starts, GATE_MS, animate)

  if (!animate || !opening) return null
  return (
    <div className="entrance">
      <div key={seen.starts} className="start-gate" data-testid="start-gate">
        <div className="gate-door left" />
        <div className="gate-door right" />
        <p className="gate-players">
          {seen.names.map((name) => (
            <span key={name} className="gate-player">
              {name}
            </span>
          ))}
        </p>
        <div className="screen-flash" data-testid="screen-flash" />
      </div>
    </div>
  )
}
