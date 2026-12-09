import { useEffect, useRef, useState } from 'react'
import { request } from './api.js'
import './App.css'

const POLL_MS = 500

function NicknameForm({ onEnter }) {
  const [nickname, setNickname] = useState('')
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    try {
      onEnter(await request('/players', { method: 'POST', body: { nickname } }))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <form className="card" onSubmit={submit}>
      <h2>輸入暱稱</h2>
      <label>
        暱稱
        <input value={nickname} onChange={(e) => setNickname(e.target.value)} />
      </label>
      <button type="submit">進入平臺</button>
      {error && <p role="alert">{error}</p>}
    </form>
  )
}

function CodeForm({ player, onMatched }) {
  const [code, setCode] = useState('')
  const [error, setError] = useState('')

  async function submit(e) {
    e.preventDefault()
    try {
      onMatched(await request('/matches', { method: 'POST', body: { code }, token: player.token }))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <form className="card" onSubmit={submit}>
      <h2>輸入配對碼</h2>
      <p>和朋友約好同一組 4 位數字，就能進入同一間房間。</p>
      <label>
        配對碼
        <input value={code} onChange={(e) => setCode(e.target.value)} inputMode="numeric" />
      </label>
      <button type="submit">配對</button>
      {error && <p role="alert">{error}</p>}
    </form>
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
        </li>
      ))}
    </ul>
  )
}

function Preparing({ player, room, act }) {
  const [secret, setSecret] = useState('')
  const isHost = room.host_id === player.id

  return (
    <>
      <form
        onSubmit={(e) => {
          e.preventDefault()
          act('PUT', 'secret', { secret })
        }}
      >
        <label>
          秘密答案
          <input value={secret} onChange={(e) => setSecret(e.target.value)} inputMode="numeric" />
        </label>
        <button type="submit">設定答案</button>
      </form>
      {room.my_secret && <p>你的答案：{room.my_secret}</p>}
      <button type="button" onClick={() => act('POST', 'ready')}>
        準備
      </button>
      {isHost ? (
        <>
          <button type="button" disabled={!room.can_start} onClick={() => act('POST', 'start')}>
            開始遊戲
          </button>
          {!room.can_start && <p className="hint">請等對手準備好再開始</p>}
        </>
      ) : (
        <p className="hint">等待房主開始</p>
      )}
    </>
  )
}

function Chat({ room, act }) {
  const [text, setText] = useState('')

  return (
    <div className="chat">
      <ul data-testid="chat">
        {room.messages.map((m, i) => (
          <li key={i}>
            {m.nickname}：{m.text}
          </li>
        ))}
      </ul>
      <form
        onSubmit={async (e) => {
          e.preventDefault()
          if (await act('POST', 'messages', { text })) setText('')
        }}
      >
        <label>
          聊天訊息
          <input value={text} onChange={(e) => setText(e.target.value)} />
        </label>
        <button type="submit" disabled={room.opponent_left}>
          傳送
        </button>
      </form>
    </div>
  )
}

function nicknameOf(room, id) {
  return room.players.find((p) => p.id === id)?.nickname ?? ''
}

function GuessLog({ room }) {
  return (
    <ol className="guesses" data-testid="guesses">
      {room.game.guesses.map((g, i) => (
        <li key={i}>
          {g.nickname}：{g.guess} → {g.a}A{g.b}B
        </li>
      ))}
    </ol>
  )
}

function Playing({ player, room, act }) {
  const [number, setNumber] = useState('')
  const myTurn = room.game.turn_player_id === player.id

  return (
    <>
      <h2>對戰中</h2>
      <p>
        先手：<span data-testid="first-player">{nicknameOf(room, room.game.first_player_id)}</span>
      </p>
      <p className={myTurn ? 'turn mine' : 'turn'}>
        {myTurn ? '輪到你了' : `輪到 ${nicknameOf(room, room.game.turn_player_id)}`}
      </p>
      <form
        onSubmit={async (e) => {
          e.preventDefault()
          if (await act('POST', 'guesses', { guess: number })) setNumber('')
        }}
      >
        <label>
          猜測
          <input value={number} onChange={(e) => setNumber(e.target.value)} inputMode="numeric" />
        </label>
        <button type="submit">送出猜測</button>
      </form>
      <p className="hint">你的答案：{room.my_secret}</p>
      <GuessLog room={room} />
    </>
  )
}

function Finished({ room, onBack }) {
  const { game } = room
  return (
    <>
      <h2>{nicknameOf(room, game.winner_id)} 獲勝</h2>
      {room.opponent_left && <p>對手已離開</p>}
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
    </>
  )
}

function Room({ player, room, setRoom, onBack }) {
  const [error, setError] = useState('')

  async function act(method, action, body) {
    try {
      setRoom(await request(`/rooms/${room.id}/${action}`, { method, body, token: player.token }))
      setError('')
      return true
    } catch (err) {
      setError(err.message)
      return false
    }
  }

  async function leave() {
    try {
      await request(`/rooms/${room.id}/leave`, { method: 'POST', token: player.token })
      onBack()
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <section className="card">
      {['waiting', 'preparing'].includes(room.status) && <h2>房間 {room.code}</h2>}
      <PlayerList room={room} />
      {room.status === 'waiting' && <p className="hint">等待對手加入</p>}
      {room.status === 'preparing' && <Preparing player={player} room={room} act={act} />}
      {room.status === 'playing' && <Playing player={player} room={room} act={act} />}
      {room.status === 'finished' && <Finished room={room} onBack={leave} />}
      {['preparing', 'playing', 'finished'].includes(room.status) && <Chat room={room} act={act} />}
      {error && <p role="alert">{error}</p>}
      {room.status !== 'finished' && (
        <button type="button" className="secondary" onClick={leave}>
          離開房間
        </button>
      )}
    </section>
  )
}

export default function App() {
  const [player, setPlayer] = useState(null)
  const [room, setRoom] = useState(null)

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
    <main>
      <header>
        <h1>1A2B 線上對戰</h1>
        {player && <p className="me">玩家：{player.nickname}</p>}
      </header>
      {!player && <NicknameForm onEnter={setPlayer} />}
      {player && !room && <CodeForm player={player} onMatched={setRoom} />}
      {player && room && <Room player={player} room={room} setRoom={setRoom} onBack={leaveRoom} />}
    </main>
  )
}
