# Online PVP 1A2B — Backend

FastAPI + MySQL。規格：`../specs/001-online-pvp-1a2b/spec.md`。

## 啟動

```bash
docker compose up -d --wait          # MySQL 8.4，host port 3307；同時建立 pvp1a2b 與 pvp1a2b_test
cp .env.example .env                 # 可選；不放 .env 時使用相同的預設值
uv run uvicorn pvp1a2b_backend.main:app --reload
```

## 測試（E2E：真的 uvicorn server + 真的 MySQL）

```bash
uv run pytest
```

測試會清空並重建 `pvp1a2b_test` 資料庫。

### Watch 模式（存檔後自動重跑）

```bash
uv run ptw --now .                          # 跑全部測試，之後每次存檔 .py 都重跑
uv run ptw --now . tests/test_game.py       # 只盯一個測試檔，回饋較快
uv run ptw --now . -k leaving               # 路徑後面的參數會原樣傳給 pytest
```

- `--now`：一啟動就先跑一次，不用等第一次存檔。
- 監看 `backend/` 底下所有 `.py` 檔；改 `src/` 或 `tests/` 都會觸發。
- 在 watch 畫面按 `Enter` 立即重跑、`f` 只跑上次失敗的測試、`w` 看完整選單、`q` 離開。
- 全部測試約 30 秒，平常寫程式時建議只盯正在改的測試檔。

## 程式結構（三層式）

```
src/pvp1a2b_backend/
├── main.py               組裝三層，建立 FastAPI app
├── api/                  表現層：只處理 HTTP
│   ├── routes.py           解析請求 → 呼叫服務 → 回傳 JSON
│   ├── presenters.py       把 Room 轉成某位玩家看得到的 JSON（遊戲結束前藏住對手答案）
│   └── errors.py           業務錯誤 → HTTP 狀態碼
├── services/             業務層（使用案例）：決定什麼時候鎖、鎖哪幾間房、什麼時候存
│   ├── player_service.py   進入平臺、用 token 認出玩家
│   └── room_service.py     配對、看房間、設定答案、準備、開始、猜測、聊天、離開
├── domain/               業務層（規則）：純 Python，不知道資料庫與 HTTP
│   ├── room.py             Room：配對、準備、對戰、離開、斷線的所有規則
│   ├── rules.py            暱稱／配對碼／數字格式，以及幾 A 幾 B 的計分
│   ├── player.py           Player
│   └── errors.py           業務錯誤（InvalidInput、NotAllowedNow……）
└── persistence/          資料層：MySQL 存取
    ├── tables.py           資料表
    ├── room_store.py       鎖住房間，在資料列和 Room 之間轉換
    └── player_store.py     玩家的存取
```

依賴方向只有一個：`api → services → domain`，`services → persistence → domain`。要看業務規則，從 `domain/room.py` 讀起。

## API

除了建立玩家，其他請求都要帶 `Authorization: Bearer <token>`。錯誤回應為 `{"detail": "<繁體中文提示>"}`。

| 方法 | 路徑 | 用途 |
|---|---|---|
| POST | `/api/players` `{nickname}` | 用暱稱進入平臺，回傳 `token` |
| POST | `/api/matches` `{code}` | 用配對碼加入等待中房間，沒有就開新房 |
| GET | `/api/players/me/room` | 讀取玩家目前所在房間（前端每 0.5 秒輪詢；同時算作在線心跳；被移到同配對碼另一間房時會跟過去） |
| GET | `/api/rooms/{id}` | 讀取指定房間狀態（同時算作在線心跳） |
| PUT | `/api/rooms/{id}/secret` `{secret}` | 設定秘密答案（會取消準備） |
| POST | `/api/rooms/{id}/ready` | 標示準備 |
| POST | `/api/rooms/{id}/start` | 房主開始遊戲 |
| POST | `/api/rooms/{id}/guesses` `{guess}` | 送出猜測 |
| POST | `/api/rooms/{id}/messages` `{text}` | 傳送聊天訊息（1 到 100 個字；等待對手時或對手離開後不能傳） |
| POST | `/api/rooms/{id}/leave` | 離開房間（遊戲結束後呼叫，會讓對手知道你已離開） |

斷線判定：對戰中對手超過 `DISCONNECT_TIMEOUT_SECONDS`（預設 30）沒有呼叫任何房間 API，就判對手離開。
