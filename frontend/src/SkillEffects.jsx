import { useEffect, useRef, useState } from 'react'
import './SkillEffects.css'
import { TRIPLE_GUESSES } from './skills.js'

const SKILL_MS = 1500
const GUESS_MS = 600

const SKILL_NAMES = { triple_guess: '連猜三次', change_secret: '更改答案' }

const REDUCED_MOTION = '(prefers-reduced-motion: reduce)'

// 第 number 筆猜測是不是連猜三次的其中一次
function isTripleGuess(game, number) {
  return game.skill_uses.some(
    (use) =>
      use.skill === 'triple_guess' && number > use.guess_count && number <= use.guess_count + TRIPLE_GUESSES,
  )
}

// 技能動畫與連猜的短動畫：只播放編號比上次大的技能紀錄與猜測，所以輪詢不會重播，斷線後會補播漏掉的
export default function SkillEffects({ game, motion }) {
  const [effects, setEffects] = useState([])
  const lastSkillId = useRef(0)
  const lastGuess = useRef(0)

  useEffect(() => {
    if (!game) return

    function play(effect, ms) {
      setEffects((playing) => [...playing, effect])
      setTimeout(() => setEffects((playing) => playing.filter((e) => e.key !== effect.key)), ms)
    }

    // 暫停動效或減少動態時，技能改用靜態提示，短動畫不顯示（FR-012）
    const still = !motion || window.matchMedia(REDUCED_MOTION).matches

    for (const use of game.skill_uses) {
      if (use.id <= lastSkillId.current) continue
      lastSkillId.current = use.id
      const skill = SKILL_NAMES[use.skill]
      play(
        still
          ? { key: `skill-${use.id}`, kind: 'still', text: `${use.nickname} 使用了${skill}` }
          : { key: `skill-${use.id}`, kind: 'skill', skill: use.skill, text: `${use.nickname} · ${skill}` },
        SKILL_MS,
      )
    }
    while (lastGuess.current < game.guesses.length) {
      lastGuess.current += 1
      if (!still && isTripleGuess(game, lastGuess.current)) {
        play({ key: `guess-${lastGuess.current}`, kind: 'guess' }, GUESS_MS)
      }
    }
  }, [game, motion])

  return (
    <div className="effects">
      <div role="status">
        {effects
          .filter((effect) => effect.kind === 'still')
          .map((effect) => (
            <p key={effect.key} className="still-notice">
              {effect.text}
            </p>
          ))}
      </div>
      {effects
        .filter((effect) => effect.kind === 'guess')
        .map((effect) => (
          <div key={effect.key} className="effect guess" data-testid="guess-effect">
            <span className="streak" />
          </div>
        ))}
      {effects
        .filter((effect) => effect.kind === 'skill')
        .map((effect) => (
          // 兩個技能外觀不同：連猜三次是三道青色速度線，更改答案是一道洋紅光刃（ui/plan.md §4）
          <div
            key={effect.key}
            className={effect.skill === 'change_secret' ? 'effect change' : 'effect triple'}
            data-testid="skill-effect"
          >
            {effect.skill === 'change_secret' ? (
              <span className="blade" />
            ) : (
              <>
                <span className="streak" />
                <span className="streak" />
                <span className="streak" />
              </>
            )}
            <p className="effect-label">{effect.text}</p>
          </div>
        ))}
    </div>
  )
}
