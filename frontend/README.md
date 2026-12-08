# Online PVP 1A2B — Frontend

React + Vite。規格：`../specs/001-online-pvp-1a2b/spec.md`；後端說明：`../backend/README.md`。

## 開發

```bash
# 先啟動後端（見 backend/README.md），預設在 http://127.0.0.1:8000
npm install
npm run dev            # http://localhost:5173，/api 會轉給後端
```

兩位玩家要用不同的瀏覽器分頁階段（例如一般視窗加無痕視窗），各自輸入暱稱與同一組配對碼。

## E2E 測試（真的瀏覽器 → Vite → FastAPI → MySQL）

```bash
cd ../backend && docker compose up -d --wait && cd ../frontend
npx playwright install chromium   # 第一次才需要
npm run test:e2e
```

Playwright 會自動啟動後端（port 8010，資料庫 `pvp1a2b_e2e`）與前端（port 5180），並在每次執行前清空 `pvp1a2b_e2e` 的資料。

| 測試檔 | 內容 |
|---|---|
| `e2e/full-game.spec.js` | 完整遊玩路徑：暱稱 → 配對 → 設答案與準備 → 開局 → 輪流猜到 4A → 結果 → 回到輸入配對碼 |
| `e2e/input-rules.spec.js` | 格式錯誤提示、未準備不能開局、改答案取消準備、還沒輪到不能猜 |
| `e2e/chat.spec.js` | 房間內聊天：各階段傳訊息、長度提示、純文字顯示、對手離開後停止傳送、斷網恢復、換對手清空 |
| `e2e/leaving.spec.js` | 對戰中離開判勝負、開局前房主離開 |
