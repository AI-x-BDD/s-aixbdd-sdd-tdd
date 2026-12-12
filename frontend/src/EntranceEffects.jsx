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
