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
| POST | `/api/rooms/{id}/leave` | 離開房間 |

斷線判定：對戰中對手超過 `DISCONNECT_TIMEOUT_SECONDS`（預設 30）沒有呼叫任何房間 API，就判對手離開。
