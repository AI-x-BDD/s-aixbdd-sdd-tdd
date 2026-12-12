import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { request } from './api.js'
import Backdrop from './Backdrop.jsx'
import ChatDrawer from './ChatDrawer.jsx'
import EntranceEffects, { IntroEffect, StartGate } from './EntranceEffects.jsx'
import SkillEffects from './SkillEffects.jsx'
import { TRIPLE_GUESSES } from './skills.js'
import './App.css'

const POLL_MS = 500
// 對手加入提示顯示的時間（ui/plan §4「對手已加入」）
const JOIN_NOTICE_MS = 3000
const INTRO_MS = 1200

// 開場動畫：App 第一次掛載時播放一次，時間到就移除（FR-001、FR-003）；
// 播放中按「暫停動效」時直接結束，恢復播放後也不重播（FR-010）
function useIntro(motion) {
  const [playing, setPlaying] = useState(true)
  if (playing && !motion) setPlaying(false)
  useEffect(() => {
    const timer = setTimeout(() => setPlaying(false), INTRO_MS)
    return () => clearTimeout(timer)
  }, [])
  return playing
}

// 面板上方的 HUD 小標
function Kicker({ children }) {
  return (
    <p className="kicker" aria-hidden="true">
      {children}
    </p>
  )
}

function NicknameForm({ onEnter }) {
  const [nickname, setNickname] = useState('')
  const [error, setError] = useState('')
  // 送出失敗時暱稱欄顯示紅框，輸入改變後移除（ui/plan §5「暱稱空白」）
  const [invalid, setInvalid] = useState(false)

  async function submit(e) {
    e.preventDefault()
    // 沒有輸入任何文字：不送出，提示「請輸入暱稱」；其他暱稱錯誤沿用後端的提示（ui/plan §5「暱稱空白」）
    if (nickname === '') {
      setError('請輸入暱稱')
      setInvalid(true)
      return
    }
    try {
      onEnter(await request('/players', { method: 'POST', body: { nickname } }))
    } catch (err) {
      setError(err.message)
      setInvalid(true)
    }
  }

  return (
    <form className="panel screen" onSubmit={submit}>
      <Kicker>身分登錄</Kicker>
      <h2>輸入暱稱</h2>
      <label>
        暱稱
        <input
          className="nick-input"
          value={nickname}
          onChange={(e) => {
            setNickname(e.target.value)
            setInvalid(false)
          }}
          aria-invalid={invalid}
        />
      </label>
      <button type="submit">進入平臺</button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}

function CodeForm({ player, onMatched }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState('')
  // 送出失敗時 4 個位數格與輸入欄顯示紅框，輸入改變後移除（ui/plan §4「欄位驗證錯誤」）
  const [invalid, setInvalid] = useState(false)
  // 送出後到回應前為配對中：按鈕顯示「配對中…」，按鈕與欄位停用（ui/plan §4「配對中」）
  const [pairing, setPairing] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setPairing(true)
    try {
      onMatched(await request('/matches', { method: 'POST', body: { code }, token: player.token }))
    } catch (err) {
      setError(err.message)
      setInvalid(true)
    } finally {
      setPairing(false)
    }
  }

  return (
    <form className="panel screen" onSubmit={submit}>
      <Kicker>配對大廳</Kicker>
      <h2>輸入配對碼</h2>
      <p className="hint">和朋友約好同一組 4 位數字，就能進入同一間房間。</p>
      <label className="code-field">
        配對碼
        <input
          className="code-input"
          value={code}
          onChange={(e) => {
            setCode(e.target.value)
            setInvalid(false)
          }}
          inputMode="numeric"
          maxLength={4}
          autoComplete="off"
          aria-invalid={invalid}
          disabled={pairing}
        />
        {/* 4 個大字位數格，逐位顯示輸入的配對碼（FR-004） */}
        <span className={invalid ? 'code-slots invalid' : 'code-slots'} aria-hidden="true">
          {[0, 1, 2, 3].map((i) => (
            <span key={i} className="code-digit" data-testid="code-digit">
              {code[i] ?? ''}
            </span>
          ))}
        </span>
      </label>
      <button type="submit" disabled={pairing}>
        {pairing ? '配對中…' : '配對'}
      </button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}

// 技能的顯示順序與名稱
const SKILLS = [
  ['triple_guess', '連猜三次'],
  ['change_secret', '更改答案'],
]

function SkillStatus({ available }) {
  return (
    <span className="chips">
      {SKILLS.map(([skill, name]) => {
        const usable = available.includes(skill)
        return (
          <span key={skill} className={usable ? 'chip' : 'chip used'}>
            {name} <b>{usable ? '可用' : '已用'}</b>
          </span>
        )
      })}
    </span>
  )
}

function PlayerList({ room }) {
  return (
    <ul className="players" data-testid="players">
      {room.players.map((p) => (
        <li key={p.id}>
          <span className="name">{p.nickname}</span>
          {p.id === room.host_id && <span className="tag">房主</span>}
          {room.status === 'preparing' && (
            <span className={p.ready ? 'ready' : 'not-ready'}>{p.ready ? '已準備' : '尚未準備'}</span>
          )}
          {room.status === 'playing' && <SkillStatus available={room.game.available_skills[p.id]} />}
        </li>
      ))}
    </ul>
  )
}

function Preparing({ player, room, act }) {
  const [secret, setSecret] = useState('')
  const isHost = room.host_id === player.id

  return (
    <div className="screen">
      <form
        onSubmit={(e) => {
          e.preventDefault()
          act('PUT', 'secret', { secret })
        }}
      >
        <label>
          秘密答案
          <input className="digits" value={secret} onChange={(e) => setSecret(e.target.value)} inputMode="numeric" />
        </label>
        <button type="submit" className="outline">
          設定答案
        </button>
      </form>
      {room.my_secret && <p className="my-secret">你的答案：{room.my_secret}</p>}
      <div className="actions">
        <button type="button" className="outline" onClick={() => act('POST', 'ready')}>
          準備
        </button>
        {isHost && (
          <button type="button" disabled={!room.can_start} onClick={() => act('POST', 'start')}>
            開始遊戲
          </button>
        )}
      </div>
      {isHost && !room.can_start && <p className="hint">請等對手準備好再開始</p>}
      {!isHost && <p className="hint">等待房主開始</p>}
    </div>
  )
}

function nicknameOf(room, id) {
  return room.players.find((p) => p.id === id)?.nickname ?? ''
}

// 猜測紀錄；更改答案的標示插在使用時已有的猜測之後（FR-007）
function GuessLog({ room }) {
  const { guesses, skill_uses } = room.game
  const changesAt = (position) =>
    skill_uses.filter((use) => use.skill === 'change_secret' && use.guess_count === position)
  const rows = []
  for (let position = 0; position <= guesses.length; position += 1) {
    for (const use of changesAt(position)) {
      rows.push(
        <li key={`change-${use.id}`} className="changed">
          {use.nickname} 更改了答案
        </li>,
      )
    }
    const g = guesses[position]
    if (g) {
      rows.push(
        <li key={`guess-${position}`}>
          {g.nickname}：{g.guess} → <strong>{g.a}A{g.b}B</strong>
        </li>,
      )
    }
  }
  return (
    <ol className="guesses" data-testid="guesses">
      {rows}
    </ol>
  )
}

// 使用連猜三次前先確認（FR-013）；按「先不用」或 Esc 只關閉提示
function TripleGuessButton({ disabled, onConfirm }) {
  const dialogRef = useRef(null)

  return (
    <>
      <button type="button" className="outline" disabled={disabled} onClick={() => dialogRef.current.showModal()}>
        連猜三次
      </button>
      <dialog ref={dialogRef} aria-labelledby="triple-title">
        <h2 id="triple-title">使用「連猜三次」？</h2>
        <p>下一回合你會停牌。確認後才會使用。</p>
        <div className="actions">
          <button type="button" className="outline" onClick={() => dialogRef.current.close()}>
            先不用
          </button>
          <button
            type="button"
            onClick={() => {
              dialogRef.current.close()
              onConfirm()
            }}
          >
            確認使用
          </button>
        </div>
      </dialog>
    </>
  )
}

// 剛被跳過回合的玩家暱稱：看到停牌變成已執行時出現，下一次猜測後消失
function useSkippedPlayers(game) {
  // 停牌已執行：連猜三次都猜完，而且沒有待執行的停牌。雙方同時被跳過時，後者不會出現 stun_pending
  const served = game.skill_uses.filter(
    (use) =>
      use.skill === 'triple_guess' && !use.stun_pending && game.guesses.length >= use.guess_count + TRIPLE_GUESSES,
  )
  const servedIds = served.map((use) => use.id)
  const [seen, setSeen] = useState({ servedIds, nicknames: [], guessCount: 0 })

  if (seen.servedIds.join() !== servedIds.join()) {
    setSeen({
      servedIds,
      nicknames: served.filter((use) => !seen.servedIds.includes(use.id)).map((use) => use.nickname),
      guessCount: game.guesses.length,
    })
  }
  return seen.guessCount === game.guesses.length ? seen.nicknames : []
}

// 不能用連猜三次的原因；可以用時是空字串
function whyTripleGuessDisabled(game, playerId) {
  if (game.turn_player_id !== playerId) return '還沒輪到你'
  if (!game.available_skills[playerId].includes('triple_guess')) return '這個技能已用過'
  if (usedSkillThisTurn(game, playerId)) return '一回合只能用一個技能'
  return ''
}

// 上次猜測之後用過技能，就是這一回合已用過（FR-010）
function usedSkillThisTurn(game, playerId) {
  return game.skill_uses.some((use) => use.player_id === playerId && use.guess_count === game.guesses.length)
}

// 更改答案的新答案欄；確認成功後由呼叫者收起，取消時技能不算用過（FR-005、FR-006）
function ChangeSecretForm({ onConfirm, onCancel, error }) {
  const [secret, setSecret] = useState('')

  return (
    <form
      onSubmit={(e) => {
        e.preventDefault()
        onConfirm(secret)
      }}
    >
      <label>
        新答案（4 位數字）
        <input
          className="digits"
          value={secret}
          onChange={(e) => setSecret(e.target.value)}
          inputMode="numeric"
          aria-invalid={Boolean(error)}
        />
      </label>
      {error && <p role="alert">{error}</p>}
      <div className="actions">
        <button type="button" className="outline" onClick={onCancel}>
          取消
        </button>
        <button type="submit">確認更改</button>
      </div>
    </form>
  )
}

// 輪到自己、本局還沒用過、也不在連猜中，才可以更改答案（FR-005、FR-009、FR-010）
function canChangeSecret(game, playerId) {
  return (
    game.turn_player_id === playerId &&
    game.available_skills[playerId].includes('change_secret') &&
    !game.triple_guess_remaining
  )
}

function Playing({ player, room, act, guessError, secretError }) {
  const [number, setNumber] = useState('')
  const myTurn = room.game.turn_player_id === player.id
  const skillHint = whyTripleGuessDisabled(room.game, player.id)
  const skippedPlayers = useSkippedPlayers(room.game)
  const [changingSecret, setChangingSecret] = useState(false)

  return (
    <div className="screen">
      <Kicker>交戰區</Kicker>
      <h2>對戰中</h2>
      <p className="hint">
        先手：<span data-testid="first-player">{nicknameOf(room, room.game.first_player_id)}</span>
      </p>
      <p className={myTurn ? 'turn mine' : 'turn'}>
        {myTurn ? '輪到你了' : `輪到 ${nicknameOf(room, room.game.turn_player_id)}`}
      </p>
      {room.game.skill_uses
        .filter((use) => use.stun_pending)
        .map((use) => (
          <p key={use.id} className="stun">
            {use.nickname} 下一回合停牌
          </p>
        ))}
      {skippedPlayers.map((nickname) => (
        <p key={nickname} className="stun">
          {nickname} 停牌，本回合已跳過
        </p>
      ))}
      <div className="actions">
        <TripleGuessButton
          disabled={Boolean(skillHint) || changingSecret}
          onConfirm={() => act('POST', 'skills/triple-guess')}
        />
        <button
          type="button"
          className="outline"
          disabled={!canChangeSecret(room.game, player.id)}
          onClick={() => setChangingSecret(true)}
        >
          更改答案
        </button>
      </div>
      {changingSecret && (
        <ChangeSecretForm
          onConfirm={async (secret) => {
            if (await act('POST', 'skills/change-secret', { secret })) setChangingSecret(false)
          }}
          onCancel={() => setChangingSecret(false)}
          error={secretError}
        />
      )}
      {skillHint && <p className="hint">{skillHint}</p>}
      {myTurn && room.game.triple_guess_remaining && <p className="hint">連猜中，先完成三次猜測</p>}
      {room.game.triple_guess_remaining && (
        <p className="remaining">連猜三次剩餘 {room.game.triple_guess_remaining} 次</p>
      )}
      <form
        onSubmit={async (e) => {
          e.preventDefault()
          if (await act('POST', 'guesses', { guess: number })) setNumber('')
        }}
      >
        <label>
          猜測
          <input
            className="digits"
            value={number}
            onChange={(e) => setNumber(e.target.value)}
            inputMode="numeric"
            aria-invalid={Boolean(guessError)}
            disabled={!myTurn}
          />
        </label>
        <button type="submit" disabled={!myTurn}>
          送出猜測
        </button>
      </form>
      {guessError && <p role="alert">{guessError}</p>}
      <p className="my-secret">你的答案：{room.my_secret}</p>
      <GuessLog room={room} />
    </div>
  )
}

function Finished({ room, onBack }) {
  const { game } = room
  return (
    <div className="screen">
      <Kicker>戰果結算</Kicker>
      <h2 className="winner">{nicknameOf(room, game.winner_id)} 獲勝</h2>
      {room.opponent_left && <p className="notice">對手已離開</p>}
      <ul className="secrets">
        {room.players.map((p) => (
          <li key={p.id}>
            {p.nickname}的答案：{game.secrets?.[String(p.id)]}
          </li>
        ))}
      </ul>
      <GuessLog room={room} />
      <button type="button" onClick={onBack}>
        回到輸入配對碼
      </button>
    </div>
  )
}

function Room({ player, room, setRoom, onBack, motion }) {
  const [error, setError] = useState(null)
  // 上一次看到的房間狀態（research §2）；看到從準備中變成對戰中時記一次開局與當時的玩家暱稱，
  // 房主從開始遊戲的回應、對手從輪詢得知，兩邊走同一段程式（FR-007）。在畫面繪出前比對，過場不晚一格出現
  const lastStatus = useRef(room.status)
  const [gate, setGate] = useState({ starts: 0, names: [] })
  useLayoutEffect(() => {
    if (lastStatus.current === 'preparing' && room.status === 'playing') {
      const names = room.players.map((p) => p.nickname)
      setGate((g) => ({ starts: g.starts + 1, names }))
    }
    lastStatus.current = room.status
  }, [room.status, room.players])

  // 開房後對手才加入：同一間房的玩家由 1 位變成 2 位時，顯示「<對手暱稱> 已加入」3 秒，不播放配對閃光（FR-005）。
  // 加入的玩家一進房就有 2 位玩家，被系統移到另一間房時房號會變，兩者都不顯示
  const lastPlayers = useRef({ roomId: room.id, count: room.players.length })
  const [joinNotice, setJoinNotice] = useState(null)
  useLayoutEffect(() => {
    const last = lastPlayers.current
    if (last.roomId === room.id && last.count === 1 && room.players.length === 2) {
      const rival = room.players.find((p) => p.id !== player.id)
      setJoinNotice({ nickname: rival?.nickname ?? '' })
    }
    lastPlayers.current = { roomId: room.id, count: room.players.length }
  }, [room.id, room.players, player.id])
  useEffect(() => {
    if (!joinNotice) return
    const timer = setTimeout(() => setJoinNotice(null), JOIN_NOTICE_MS)
    return () => clearTimeout(timer)
  }, [joinNotice])

  async function act(method, action, body) {
    try {
      setRoom(await request(`/rooms/${room.id}/${action}`, { method, body, token: player.token }))
      setError(null)
      return true
    } catch (err) {
      setError({ action, message: err.message })
      return false
    }
  }

  async function leave() {
    try {
      await request(`/rooms/${room.id}/leave`, { method: 'POST', token: player.token })
      onBack()
    } catch (err) {
      setError({ action: 'leave', message: err.message })
    }
  }

  const chatting = ['preparing', 'playing', 'finished'].includes(room.status)
  // 傳訊息的錯誤顯示在抽屜裡，其他錯誤顯示在主面板
  const chatError = chatting && error?.action === 'messages'
  // 猜測的錯誤顯示在猜測欄下
  const guessError = room.status === 'playing' && error?.action === 'guesses'
  // 新答案的錯誤顯示在新答案欄下
  const secretError = room.status === 'playing' && error?.action === 'skills/change-secret'

  return (
    <>
      <section className="panel">
        {['waiting', 'preparing'].includes(room.status) && <h2 className="room-title">
            房間 <span className="code">{room.code}</span>
          </h2>}
        <PlayerList room={room} />
        {joinNotice && <p className="hint">{joinNotice.nickname} 已加入</p>}
        {room.status === 'waiting' && (
          <div className="screen waiting">
            <div className="radar" aria-hidden="true" />
            <p className="hint">等待對手加入</p>
          </div>
        )}
        {room.status === 'preparing' && <Preparing player={player} room={room} act={act} />}
        {room.status === 'playing' && (
          <Playing
            player={player}
            room={room}
            act={act}
            guessError={guessError ? error.message : ''}
            secretError={secretError ? error.message : ''}
          />
        )}
        {room.status === 'finished' && <Finished room={room} onBack={leave} />}
        {error && !chatError && !guessError && !secretError && <p role="alert">{error.message}</p>}
        {room.status !== 'finished' && (
          <button type="button" className="ghost" onClick={leave}>
            離開房間
          </button>
        )}
      </section>
      <SkillEffects game={room.game} motion={motion} />
      <StartGate starts={gate.starts} names={gate.names} motion={motion} />
      {chatting && <ChatDrawer room={room} act={act} error={chatError ? error.message : ''} />}
    </>
  )
}

export default function App() {
  const [player, setPlayer] = useState(null)
  const [room, setRoom] = useState(null)
  const [motion, setMotion] = useState(true)
  const intro = useIntro(motion)
  // 配對成功的次數；每加一就播放一次配對閃光
  const [matchCount, setMatchCount] = useState(0)

  const roomId = room?.id
  // 離開房間時加一：離開前已送出、離開後才到的輪詢回應就會被丟掉，不會把玩家拉回房間
  const leaves = useRef(0)

  function leaveRoom() {
    leaves.current += 1
    setRoom(null)
  }

  useEffect(() => {
    if (!player || !roomId) return
    let active = true
    const timer = setInterval(async () => {
      const leavesBefore = leaves.current
      try {
        // 讀「我目前的房間」：被系統移到同配對碼的另一間房時也會跟過去（FR-016）
        const latest = await request('/players/me/room', { token: player.token })
        if (active && leavesBefore === leaves.current) setRoom(latest)
      } catch {
        // 下一次輪詢再試
      }
    }, POLL_MS)
    return () => {
      active = false
      clearInterval(timer)
    }
  }, [player, roomId])

  return (
    <div className={motion ? 'app' : 'app still'}>
      <Backdrop />
      <button type="button" className="motion-toggle" onClick={() => setMotion(!motion)}>
        {motion ? '暫停動效' : '播放動效'}
      </button>
      <main>
        <header className={room ? 'hero compact' : 'hero'}>
          <h1>
            <span className="brand">1A2B</span> <span className="brand-sub">猜數字對戰</span>
            <IntroEffect playing={intro} motion={motion} />
          </h1>
          {player && <p className="me">玩家：{player.nickname}</p>}
        </header>
        {!player && <NicknameForm onEnter={setPlayer} />}
        {player && !room && (
          <CodeForm
            player={player}
            onMatched={(matched) => {
              setRoom(matched)
              setMatchCount((count) => count + 1)
            }}
          />
        )}
        {player && room && (
          <Room player={player} room={room} setRoom={setRoom} onBack={leaveRoom} motion={motion} />
        )}
      </main>
      <EntranceEffects matchCount={matchCount} motion={motion} />
    </div>
  )
}
