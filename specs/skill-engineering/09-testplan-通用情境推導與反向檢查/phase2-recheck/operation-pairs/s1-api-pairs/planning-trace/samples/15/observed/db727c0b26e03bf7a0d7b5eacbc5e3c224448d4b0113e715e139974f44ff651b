# 測試計劃：四子棋線上雙人對戰

## 測試範疇

- 納入：本機同源線上房間、走棋、斷線、到期、重啟、聊天與原模式回歸。
- 不納入：對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單，依 spec.md Out of Scope。

以下來源均位於專案的 `specs/001-connect-four-online/`，除非另示。A 代表 `contracts/openapi.yaml`，D 代表 `data/data-model.dbml`，U 代表 `ui/plan.md`。路徑縮寫 R0 為 `/api/online/rooms`，R 為 `/api/online/rooms/{roomId}`。所有測試均待實作。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | U §§3–5 等候、模式 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | U §§2–5 棋盤、版本與結果 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | U §§3–5 等待與裁定 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | U §§3–5 聊天 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | A createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | A playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | A syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | A sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | D D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | D D2 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | D D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | D D4 | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 層級與命令 | 來源 |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4；`mvn -f connect-four/backend/pom.xml verify` | research.md §§3–4 |
| 瀏覽器 | F1–F4 | Playwright Chromium；`npm --prefix connect-four/frontend run test:e2e` | research.md §§2、4 |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立准入、棋局與走棋邊界 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要先建立並落一手的雙席棋局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 聊天續接使用原身分重整，期限交互使用已驗證的時鐘和在線分支 |

## 測試資料與環境

### 環境

- **資料庫**：每案透過新 MySQL 8.4 容器與應用遷移初始化；每組參數各用獨立新房。只有重啟案例在同案保留資料庫，關閉舊 HTTP 再啟動新 HTTP。依 research.md §§3–4。
- **獨立 Store**：依 research.md §§3–4 以隔離容器公開連線建構 OnlineRoomStore。獨立執行時沒有 HTTP 與排程；遷移後進行測試。若準備綱要需要先啟動應用，必須在建房前關閉 context。用直接交易的 members、moves、savedGame 作獨立唯讀觀測。
- **時間**：業務時間 T = 2026-12-13T00:00:00Z，除明記推進均凍結。t=x 表 T 加 x 秒，採微秒。HTTP 依 research.md §§3–4 使用可調 Clock，先確認各層都有使用同一時鐘。雙頁延遲量測使用單調經過時間。
- **身分與 ID**：小明 M、小華 H、小美 G、小安 J 各用當頁產生的獨立 Bearer。房碼、房 ID、成員 ID、遊戲 ID 取建立、加入或開局回應。業務輸入裡 `oN` 指客端 UUID `00000000-0000-4000-8000-` 加 N 的 12 位十進位補零，同案重用 oN 代表同一操作。棋步重播 Fixture 自 o100 逐手遞增。Store 測試前綴 S 的身分、房 ID、成員 ID 由客端發給 Store，憑證雜湊取各測試身分憑證的摘要，requestHash 依 D1 對正規化後目標與輸入取摘要。
- **先手**：控制抽籤結果為 M。先手另一分支以 H 代入同一開局案例，固定預期角色。依 research.md §§3–4；摘錄只顯示固定索引 0，兩分支控制待接線。
- **雙頁**：兩個獨立 Chromium context，測試埠前端 5194、後端 8194（獨立 HTTP 整合可用公開動態埠）。額外 G 頁用第三 context；開局操作與刷新以實際 UI。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 房 | M 位、空席，t=0 | 直接呼叫 registerRoom，代碼 STORE1、M 暱稱小明、o1、t=0 | US1 DB-01 後 |
| Store 雙席 | M 與 H 在 STORE1 | Store 房，joinRoom(STORE1, H, 小華, H 雜湊, o2, 摘要, T) | US1 DB-02 後 |
| Store 開局 | 空盤、M 先手 | Store 雙席，M/H 分別以 o3/o4 呼叫 ready，t=0 | US1 DB-03 後 |
| Store 一手 | M 已下欄 1、輪 H | Store 開局，M 以 o5 呼叫 play(gameId, 1, 1, T)，其餘參數依身分與 ID | US1 DB-04 後 |
| 單席房 | 小明建房 | M POST R0 `{operationId:o1,nickname:"小明"}` | US1 BE-01 後 |
| 雙席等候 | 小華加入小明房 | 單席房，H POST R0/join `{operationId:o2,code:房碼,nickname:"小華"}` | US1 BE-02 後 |
| 空棋局 | 雙席開局、M 先手 | 雙席等候，M/H 各 POST R/ready，`{operationId:o3}`、`{operationId:o4}` | US1 BE-04 後 |
| 一手棋局 | M 第 1 手在欄 1、H 下一手 | 空棋局，M POST R/moves `{operationId:o100,gameId:本局,turnNumber:1,columnNumber:1}` | US1 BE-05 後 |
| 直勝棋局 | M 七手直勝 | 空棋局，以欄序 1,2,1,2,1,2,1 輪替 POST R/moves | US1 BE-10 後 |
| 雙頁一手 | 小明、小華各原頁，M 已下欄 1 | 依 AJ-01 步驟 1–3，只執行步驟 3 的第一手 | US1 AJ-01 後 |
| H 最近確認 | M/H 原時間 0，H 在 t=28 確認，M 未確認 | 一手棋局（Store 案用 Store 一手），H 在 t=28 呼叫 POST R/sync 或 Store.sync | US2 BE-17／DB-05 後，依各入口 |
| H 暫離 | M/H 原時間 0，H 在 t=10 確認，之後無同步 | 一手棋局（Store 案用 Store 一手），H 在 t=10 呼叫 POST R/sync 或 Store.sync | US2 BE-17／DB-05 後，依各入口 |
| 一則聊天 | M 已送「先手」 | 一手棋局，M POST R/messages `{operationId:o40,messageText:"先手"}` | US3 BE-25 後 |

## 測試案例

**比對方式**：等於／維持採結構深比較，關聯 ID 與回應產生值做相等比對，陣列保持順序；會員集合忽略回傳順序，按成員 ID 比對；恰一／僅一要求精確數量；不含檢查整個回應；棋格以從底往上及從左往右的 1 起算座標指定，其餘格逐一比對；新回合前後以 currentMemberId、turnNumber 與畫面控制驗證；時限比較含端點，各參數組各自斷言；拒絕時無成功操作收據，錯誤碼依 A 指定分支。

### US1 與朋友從建房玩到終局

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、members、moves、savedGame | D1、D2 | 提交後席位、唯一開局、棋步與終局保存 | Bearer 解析與 UI |
| POST R0、R0/join、R/ready、R/moves、R/leave | B1、B2、B3 | 授權、回應、移動、准入與退房接線 | 版本顯示與畫面控制 |
| 模式、建／入房表單、準備、各欄按鈕與終局 | F1、F2 | 完整接線、交錯回應、防回退與視覺 | 首次保存由哪個交易完成 |

來源 A、D、U 及 research.md §§2–4；開始於下列各入口首案。
