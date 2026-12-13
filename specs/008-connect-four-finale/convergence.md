# 收斂評估：四子棋終局提醒

- **spec 目錄**：`specs/008-connect-four-finale/`
- **程式目錄**：`connect-four/frontend/`
- **輪次**：1

## 第 1 輪

- **日期**：2026-12-13
- **評估狀態**：12d8a2d。規格與程式已提交，進度、決策與 QA 證據待提交，保留原工作樹。
- **結果**：已收斂（附加任務 0、上游缺口 0、不處理 0）

### 檢查範圍

| 項目 | 數量 | 說明 |
|---|---|---|
| FR-001、NFR-001 | 2 | App.vue 105～114 在最後一手後顯示，FinaleNotice.vue 的 show、close 負責收起與鍵盤，NF-01 驗兩寬度 |
| FR-002、SC-002 | 2 | winningCells.js、GameBoard.vue 108、202 和 App.vue 212、339。四方向與交會用 UNIT-01，持續標示用 FE-01、FE-02 |
| FR-003、SC-001 | 2 | dropAudio.js 的 playFinale 沿用靜音及輸出保護，FinaleNotice.vue 21 觸發，FE-01 與 FE-02 驗聲源段數及兩種聲音 |
| FR-004、FR-005、SC-003 | 3 | OnlineRoom.vue 的 markedWinner、announceResult、presentRoom 以會員識別與原先局面判斷，FE-02 首次終局與重整後畫面區分 |
| 故事與介面 | 2 | F1 四情境，F2 三情境。沿用原玩家及聊天區。檢查 T001～T010、技術研究三項與共用憲法及程式規範 |

驗證程式見 test/winningCells.test.js、e2e/finale.spec.js、e2e/online/online-game.spec.js。沒有新增資料庫欄位或後端介面。最後一格按既有判定，長暱稱保留玩家卡全文，交集用座標去重。

### 缺口

| ID | 缺口類型 | 嚴重度 | 來源 | 證據 | 剩餘工作 | 處理 |
|---|---|---|---|---|---|---|

### 下一步

雙軸審查後重驗，將真實音色與視覺偏好交給玩家。
