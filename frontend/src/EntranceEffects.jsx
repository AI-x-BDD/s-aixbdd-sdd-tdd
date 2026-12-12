import { useEffect, useState } from 'react'
import './EntranceEffects.css'

const SPLASH_MS = 1600

// 配對閃光：每次配對成功（matchCount 加一）播放一次，時間到就移除（FR-005）；暫停動效時不播放（FR-009）
export default function EntranceEffects({ matchCount, motion }) {
  // 已播完的配對次數；還沒播完的那一次就是正在播放的配對閃光
  const [finished, setFinished] = useState(0)
  const splashing = matchCount > finished ? matchCount : 0

  useEffect(() => {
    if (!matchCount) return
    const timer = setTimeout(() => setFinished(matchCount), SPLASH_MS)
    return () => clearTimeout(timer)
  }, [matchCount])

  return (
    <div className="entrance">
      {motion && splashing > 0 && (
        <div key={splashing} className="match-splash" data-testid="match-splash">
          <div className="screen-flash" data-testid="screen-flash" />
          <p className="splash-text">配對，已進入對戰房間</p>
        </div>
      )}
    </div>
  )
}

const GATE_MS = 2000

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
  const [finished, setFinished] = useState(0)

  useEffect(() => {
    if (!seen.starts) return
    const timer = setTimeout(() => setFinished(seen.starts), GATE_MS)
    return () => clearTimeout(timer)
  }, [seen.starts])

  if (!motion || seen.starts <= finished) return null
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
