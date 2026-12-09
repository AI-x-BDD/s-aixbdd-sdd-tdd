import { useEffect, useRef, useState } from 'react'

// 和 App.css 的寬螢幕斷點相同
const WIDE_SCREEN = '(min-width: 900px)'

// 聊天室收在左側抽屜。抽屜不是 modal，打開時仍可同時操作對戰畫面
export default function ChatDrawer({ room, act, error }) {
  const [text, setText] = useState('')
  const [open, setOpen] = useState(() => window.matchMedia(WIDE_SCREEN).matches)
  const [seen, setSeen] = useState(0)
  const listRef = useRef(null)
  const total = room.messages.length

  // 打開時全部算已讀；換對手後訊息清空，已讀數也跟著歸零
  if (open ? seen !== total : seen > total) setSeen(total)
  const unread = open ? 0 : total - seen

  useEffect(() => {
    const list = listRef.current
    list.scrollTop = list.scrollHeight
  }, [total, open])

  return (
    <>
      <aside id="chat-drawer" className={open ? 'drawer open' : 'drawer'} aria-label="聊天室" inert={!open}>
        <p className="drawer-title">聊天室</p>
        <ul className="chat" data-testid="chat" ref={listRef}>
          {room.messages.map((m, i) => (
            <li key={i}><span className="who">{m.nickname}</span>：{m.text}</li>
          ))}
        </ul>
        {error && <p role="alert">{error}</p>}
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
      </aside>
      <button
        type="button"
        className="drawer-toggle"
        aria-controls="chat-drawer"
        aria-expanded={open}
        onClick={() => setOpen(!open)}
      >
        聊天室
        {unread > 0 && (
          <span className="badge" data-testid="unread">
            {unread}
          </span>
        )}
      </button>
    </>
  )
}
