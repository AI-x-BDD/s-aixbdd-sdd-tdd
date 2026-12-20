# 測試計劃：四子棋線上雙人對戰

**規格**：[spec.md](project/specs/001-connect-four-online/spec.md) | **分析**：[plan.md](project/specs/001-connect-four-online/plan.md)

## 測試範疇

- **納入**：FR-001～FR-018、NFR-001、SC-001～SC-005，涵蓋准入、行棋、同房狀態、原身分重連、逾時、收據、聊天及既有模式入口。
- **不納入**：spec.md 的 Out of Scope，包括技能、公開配對、會員排行、再戰、跨裝置接管及歷史清單。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 模式、建房和準備 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 棋盤、回合和結果 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 暫停、續局及裁定 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 聊天及拒絕提示 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 層級／工具 | 命令 |
| --- | --- | --- | --- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers、JaCoCo；research.md §3–4 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁與 Node test runner；research.md §2、4 | `npm --prefix connect-four/frontend run test:e2e`；`npm --prefix connect-four/frontend test` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、準備與落子供後續故事建立對局 |
| 2 | US2 離線後在期限內續局 | US1 | 沿用原席位、同步與已確認落子 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用同房對局、有效與到期身分及續局 |

## 環境

- **資料庫**：各案例開始前啟動全新 MySQL 8.4 隔離資料庫 `connect_four_test`，以 Flyway 建置。案例內重啟保留同一資料庫及已提交資料；各列、各情境獨立重置。依 research.md §3–4。直接 Store 案例使用同一隔離環境的公開連線來源。如需用 HTTP 啟動完成空庫遷移，先在 t=0 等待完成並關閉 context，再建立純 Store 前提；進入目標時序前確認沒有 HTTP context。
- **時間**：除畫面效能量測以單調實時時計外，業務時鐘固定起點 `2026-12-13T00:00:00Z`（t=0），只按案例推進。微秒邊界以 D3 的 UTC 微秒解析度判定。參考 OnlineTestEnvironment 的固定 Clock、推進及同庫重啟。
- **先手**：固定抽籤取小明，準備案例另外固定取小華後重跑，皆由回應確認。雙頁若不能選擇先手，以實際先手／後手識別玩家並使用相同棋序。
- **身分**：小明 A、小華 B、小美 C 各用獨立分頁憑證。每次新操作使用不同客戶端 UUID，輸入中的 `o1` 等為該案例的 UUID 代號，重送同一代號。房、席、盤及收據中系統生成的識別取自相應公開回應。
- **雙頁**：本機測試服務 8194／5194，Chromium 獨立瀏覽器情境，各頁前景並可獨立隔離連線。畫面驗收使用真應用、真後端。
- **定時處理**：依 research.md §3–4、OnlineTestEnvironment 與 OnlinePresenceScheduler，online context 宣告每秒評估。固定 Clock 只控制生效時點，排程可在目標前、目標中或回應後補寫。直接 Store 保留同庫，若曾啟動 HTTP，須在期限前停止 context；唯讀確認原一手、未終局及雙席時間後才推進 Clock、單獨呼叫目標、立即唯讀首觀測。savedGame、moves、members 的摘錄均用 SELECT 且無業務更新。HTTP 案先讀保存結果，後做會裁定或續期的同步；首讀只代表當時可見的保存值。

## 測試案例

**比對方式**：「為」或「等於」採精確相等（包含型別），快照只比較列出的欄位；「同一」比對原識別或原收據所有欄位；「維持」比對該欄位輸入前值；「恰好」比對整份集合及筆數（有序項按宣告順序）；「不含」搜索整份已解析內容；棋盤座標欄由左起 1～7、列由底起 1～6；「鎖盤」指七欄皆不可操作；「拒絕」比對狀態碼與有明文依據的錯誤代碼，即使同時有獨立裁定。候選結果集合只接受所列值。結果／勝方的斜線依序表示兩個欄位，null 表示無勝方。
HTTP 路徑用 `P=/api/online/rooms`，`Q=P/{roomId}`，每次以對應角色的 Authorization 發送。時間與欄序表以相對值或公開回應表示。

### US1 與朋友從建房玩到終局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、members、savedGame | D1、D2 | 房／席、當前棋局和棋步實際保存 | HTTP 授權、畫面 |
| POST P、P/join、Q/ready | B1 | 准入、重播、同時準備、首手 | 重啟後畫面 |
| POST Q/moves、Q/sync、Q/leave | B2、B3 | 真實權限、棋盤和終局輸出、離席 | 若同步能寫入則無法證明先前寫入者 |
| 模式選單、房間、棋盤、兩頁與同房回應 | F1、F2 | 對應提示、revision 防回退、真同步延遲、兩頁勝方 | 底層收據與交易 |

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 小明等候房 | 原房及 A | A POST P {operationId:o1,nickname:小明}，保留房碼、房席識別 | US1 BE-01 之後 |
| 雙席等候房 | A、B | 小明等候房加 B POST P/join {operationId:o2,code:原房碼,nickname:小華} | US1 BE-02 之後 |
| 空棋局 | A 先手、空盤 | 雙席等候房，A、B 各 POST Q/ready {operationId:o3}、{operationId:o4}，保存 game.id | US1 BE-05 之後 |
| 一手棋局 | A 欄 1、B 第 2 手 | 空棋局由 A POST Q/moves {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1} | US1 BE-09 之後 |
| 雙頁空棋局 | 小明、小華原頁、同房空盤 | 兩頁分別從模式選單線上雙人進房，暱稱小明建房、小華以顯示房碼加入，雙方按「準備」 | US1 FE-01 之後 |


#### DB-01 以公開 Store 建房後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功卻未保存原席。
- **前置條件**：環境「資料庫、時間、身分」。
- **輸入**：registerRoom(測試提供的房 UUID, K7M4PX, A 的席 UUID, 小明, A 的憑證雜湊, o1, 原輸入摘要, t=0)。
- **觀測通道**：registerRoom 回傳及獨立 members(該房)。
- **預期輸出**：原房與 A 席識別相同；成員恰好小明一席，ready=false、lastSeenAt=t=0。
- **必須不變**：無，房間初次建立。
- **預期 Red**：成功回傳後 members 為空。
- **需求依據**：FR-001、FR-015

#### BE-01 建房重送保留一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P
- **意圖**：防止回應遺失後重送建房而產生第二房。
- **前置條件**：環境「資料庫、身分」。
- **輸入**：A 兩次 POST P，兩次皆 {operationId:o1,nickname:小明}，第一次回應不交給操作者。
- **觀測通道**：比較兩次 HTTP 回應及 members(首個 room.id)。
- **預期輸出**：兩次為 201，同一房、code、席及原收據，成員恰好一席。
- **必須不變**：原房碼與 A 席維持。
- **預期 Red**：第二次 201 指向另一 room.id。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 兩人競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止併發搶位突破兩席限制。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：B 與 C 併發 POST P/join，{operationId:o2,code:原房碼,nickname:小華} 與 {operationId:o3,code:原房碼,nickname:小美}。
- **觀測通道**：各回應及兩請求完成後的首讀 members(原房)，先於任何同步或補位。
- **預期輸出**：回應集合恰好一份 201 及一份 409 ROOM_FULL；成員恰好 A 與 201 的成員，兩人席色不同。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：兩份 201 或兩個新席都存入。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 加入重送保持原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止房已滿後把原加入者重送當第三人。
- **前置條件**：Fixture「雙席等候房」。
- **輸入**：B 重送 {operationId:o2,code:原房碼,nickname:小華}。
- **觀測通道**：HTTP 回應及 members(原房)。
- **預期輸出**：201 且 receipt 與首次完全相同。
- **必須不變**：房碼及兩席維持。
- **預期 Red**：重送回 409 ROOM_FULL。
- **需求依據**：FR-016

#### BE-04 同鍵跨房競爭回滾非勝方

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST P/join
- **意圖**：防止操作收據跨房競爭留下第二筆入房變更。
- **前置條件**：Fixture「小明等候房」；B 另建暱稱小華的房。
- **輸入**：C 以同一 o3 與暱稱小美同時對兩個房碼加入。
- **觀測通道**：兩份 HTTP 回應，立即 members(兩房)。
- **預期輸出**：恰好 201 及 409 OPERATION_CONFLICT；僅 201 的房有 C，另一房恰好原主持者一席。
- **必須不變**：兩房主持席維持。
- **預期 Red**：409 的房仍有小美。
- **需求依據**：FR-016

#### BE-05 雙方準備唯一開局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST Q/ready
- **意圖**：防止最後準備和重送各自開出新局。
- **前置條件**：各列使用獨立「雙席等候房」，兩席起初未準備；依環境另跑兩種指定先手。
- **輸入**：順序列先等 A 的 {operationId:o3} 回應，再並送 B 的 {operationId:o4} 與 A 原鍵 o3，之後 B 重播 o4。競爭列 A o3、B o4 皆首次提交並同時啟動；兩列保存開局後，再由 B 送新鍵 {operationId:o5}。
- **觀測通道**：每次 HTTP、members、savedGame；順序列在首次 A 回應後且送 B 前首讀，在首次確認開局後與重播／新鍵後分別首讀。
- **預期輸出**：順序列首次 A 為 200、game=null、只有 A ready，且無已保存棋局；B 首次與重播均 200、同一收據。競爭列兩席成功準備，開局前的回應可以是 game=null，已含棋局的回應均是同一原局；雙完成後兩席 ready 且恰有公開可讀的同一當前棋局。該局 6×7 空盤、moveCount=0、turnNumber=1、currentMemberId=firstMemberId=指定先手。新鍵後仍為該局，若 200，快照為原局；若回合約 409 ROOM_UNAVAILABLE，首讀同樣只見原局。
- **必須不變**：原兩席與各自身分維持。
- **預期 Red**：首位準備就有棋局，或競爭、重播、新鍵使公開可見的局識別或先手改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步讀回原席且房外拒絕

- **類型**：TDD Slice
- **介面／seam**：B3／POST Q/sync
- **意圖**：防止房外身分取得房間快照。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A、B、C 分別以空 body POST Q/sync，C 有房碼及房 UUID。
- **觀測通道**：各 HTTP 回應；A、B 比對同步快照的棋盤、先手與原席。
- **預期輸出**：A、B 為 200，同房同局且 youMemberId 各自對應原席；C 為 403 ROOM_FORBIDDEN，整份回應不含棋盤與成員。
- **必須不變**：已確認空盤、先手維持。
- **預期 Red**：C 讀到成員或盤面。
- **需求依據**：FR-004、FR-011、FR-016


#### BE-07 等候房離席清除準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST Q/leave
- **意圖**：防止補位後沿用原準備。
- **前置條件**：Fixture「雙席等候房」；A 以 o3 準備。
- **輸入**：B POST Q/leave {operationId:o4} 並重送；C POST P/join {operationId:o5,code:原房碼,nickname:小美}。
- **觀測通道**：首次離房後、重播後、補位前均唯讀 members；比對兩次離房與加入的回應。
- **預期輸出**：離房 200，首次與重播後至補位前均恰好 A 且 ready=false；重播 200、同一收據、room=null；C 201，原房且 game=null。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：B 離開後 A 仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST Q/leave、POST P/join
- **意圖**：防止空房仍可透過舊房碼加入。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A POST Q/leave {operationId:o2}，C POST P/join {operationId:o3,code:原房碼,nickname:小美}；獨立空庫以合法未分配房碼 K7M4PX 重跑加入。
- **觀測通道**：離房回應後立即讀 members(原房)，確認釋位後才執行舊碼加入；比對兩種加入回應。
- **預期輸出**：離房 200，成員空；兩種加入均 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後席位應被釋出。
- **預期 Red**：C 以舊碼取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 落子併發重送只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止同一手入庫兩次。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A 同時提交兩份 {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：兩份 HTTP 回應與 receipt.move；任何後續同步前先讀 savedGame、moves，對照傳回棋盤和回合，再由 B 同步。
- **預期輸出**：兩份 200、同一 receipt；receipt.move 為 turnNumber=1、columnNumber=1、rowNumber=1、assignedSeat=A 的原席色。首讀恰好第 1 手第 1 欄；成功快照欄 1 列 1 是 A，moveCount=1、turnNumber=2、currentMemberId=B；其後 B 同步一致。
- **必須不變**：原局 id、先手及 in_progress 維持。
- **預期 Red**：保存棋步多於一筆或回合換回 A。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-10 重力讓同欄第二棋疊高

- **類型**：TDD Slice
- **介面／seam**：B2／POST Q/moves
- **意圖**：防止第二手覆蓋底列。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:1} 落子。
- **觀測通道**：HTTP、savedGame(原房)。
- **預期輸出**：200；lastMove.rowNumber=2，底列仍 A，第二列為 B，保存欄序為 1、1，turnNumber=3、currentMemberId=A。
- **必須不變**：原第一手及 in_progress 維持。
- **預期 Red**：第二棋寫到第 1 列。
- **需求依據**：FR-005

#### BE-11 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止非當前玩家的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 409 WRONG_TURN，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕過時回合

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止過時回合的請求寫入棋步。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 409 STALE_TURN，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕其他棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止其他棋局識別的請求寫入棋步。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：B 送 {operationId:新 UUID,gameId:任一不同於原局的有效 UUID,turnNumber:2,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 409 STALE_TURN，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止越界欄的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:0、8 分別執行}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 400 INVALID_COLUMN，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止已滿欄的請求寫入棋步。
- **前置條件**：Fixture「空棋局」；以合法欄序 3、3、3、3、3、3 落滿欄 3。
- **輸入**：A 送 {operationId:新 UUID,gameId:原局,turnNumber:7,columnNumber:3}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 409 COLUMN_FULL，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止終局後落子的請求寫入棋步。
- **前置條件**：Fixture「空棋局」；以合法欄序 1、2、1、2、1、2、1 完成直連四。
- **輸入**：B 送 {operationId:新 UUID,gameId:原局,turnNumber:8,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 409 GAME_FINISHED，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、US1-5

#### BE-17 拒絕房外落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止房外落子的請求寫入棋步。
- **前置條件**：Fixture「空棋局」。
- **輸入**：C 送 {operationId:新 UUID,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：HTTP 回應；送出前與回應後首讀 savedGame(原房)，期間不推進時間、不另發命令。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：已保存棋步序列、結果與勝方維持；盤面與手數由棋步重建且維持。
- **預期 Red**：回應未分類為 403 ROOM_FORBIDDEN，或雖拒絕但首讀棋步增加或保存結果／勝方改寫。
- **需求依據**：FR-005、FR-016


#### BE-18 連四依橫與雙斜向判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止指定方向的連四未終局。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 1,1,2,2,3,3,4；5,3,4,7,4,2,3,2,4,1,1,4,5,3；1,3,5,3,2,2,1,2,5,4,1,6,6,1。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=connect_four；橫向勝方 A，兩個斜向勝方 B、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止無勝方滿盤仍繼續。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 7,5,2,3,2,1,4,5,3,5,3,1,6,3,5,7,6,2,3,3,4,2,1,5,6,4,2,2,5,4,4,6,6,6,1,1,1,7,4,7,7,7。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=draw、winnerMemberId=null、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 滿盤末手連四優先判勝

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST Q/moves、OnlineRoomStore.savedGame
- **意圖**：防止滿盤同時連四誤判和局。
- **前置條件**：Fixture「空棋局」。
- **輸入**：各欄序獨立執行，按先手 A 起輪替、手數從 1，POST Q/moves {operationId:每手新 UUID,gameId:原局,turnNumber:該手, columnNumber:該欄}。欄序 2,4,1,4,1,7,6,6,2,3,1,6,7,7,5,4,5,1,1,7,7,6,4,1,2,2,7,2,6,6,5,2,3,3,3,5,5,4,3,4,5,3。
- **觀測通道**：每手回應、末手後首讀 savedGame(原房)。
- **預期輸出**：各手 200；末手前均 in_progress；末手 finished、result=connect_four、winnerMemberId=B、turnNumber 與 currentMemberId 為 null，保存同結果、勝方與完整有序棋步。
- **必須不變**：原局識別、先手與末手前的棋步維持。
- **預期 Red**：末手未回應及保存應有的終局。
- **需求依據**：FR-006、FR-015、US1-6

#### FE-01 兩個獨立頁面從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、等候、棋盤
- **意圖**：防止兩個頁面無法完成同一盤確認過的棋局。
- **前置條件**：環境「雙頁、身分、先手」。
- **輸入**：
  1. 小明從「線上雙人」用暱稱小明建立房間；小華用顯示的房碼及暱稱小華加入。
  2. 兩頁各按「準備」。
  3. 由先手起輪替點欄 1、2、1、2、1、2、1。
- **觀測通道**：兩頁操作及各步後渲染的房碼、席位、棋盤、回合與結果。
- **預期輸出**：
  1. 兩頁顯示同一房碼及原雙席。
  2. 兩頁均見同一空盤；先手頁「輪到你了」、後手頁「等待對手落子」，後手七欄均停用。
  3. 每手兩頁棋盤與手數一致；第 1～6 手後，新的當前頁顯示「輪到你了」且可用欄可操作，另一頁顯示「等待對手落子」且七欄停用。第 7 手兩頁同見先手勝，欄 1 底起四顆同色，雙頁鎖盤。
- **必須不變**：房碼與兩個原席位維持。
- **預期 Red**：第七手後任一頁未見同一勝方或仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到保留新回合

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤回應
- **意圖**：防止較舊同房狀態使棋盤回退。
- **前置條件**：Fixture「雙頁空棋局」。辨識兩頁房間與實際先手，捕獲送往後手頁的同房空盤真同步回應並暫緩交付。
- **輸入**：先手按第 1 欄，後手頁先收到並渲染同房已確認一手的較高 revision，再交付原空盤回應；在下一次可改畫面的輪詢回應交付前觀察。
- **觀測通道**：棋盤、手數、回合提示與欄控制。
- **預期輸出**：交付舊回應後後手頁仍見欄 1 底格、1 手、「輪到你了」，可用欄控制維持可操作。
- **必須不變**：一手後的棋盤與回合維持。
- **預期 Red**：收到舊回應後顯示空盤或 A 回合。
- **需求依據**：FR-004、US1-4

#### FE-11 其他房間晚到回應不覆寫當前房

- **類型**：TDD Slice
- **介面／seam**：F2／公開房間回應與棋盤
- **意圖**：防止另一房晚到快照替換現房棋盤。
- **前置條件**：Fixture「雙頁空棋局」；從小明頁捕獲第一房最後一次在房的真同步回應並延遲交付。
- **輸入**：小明確認離開第一房，再用「線上雙人」建第二房，小華離開第一房後加入第二房，雙方準備。第二房先手按第 2 欄；小明頁已顯示第二房一手後，交付第一房回應，先於下一筆輪詢觀察。
- **觀測通道**：小明頁房碼、盤面、手數、回合及七欄控制，對照交付前現房。
- **預期輸出**：仍為第二房，只有欄 2 底格一手，回合與控制同交付前。
- **必須不變**：第二房房碼、席位、盤面、手數及回合維持。
- **預期 Red**：房碼回到第一房，或棋盤被替換為舊空盤。
- **需求依據**：FR-004、US1-4

#### FE-03 模式選單進入既有玩法

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口使既有對戰失去操作能力。
- **前置條件**：環境「雙頁」。
- **輸入**：從選單各開「同機雙人」「人機對戰」；同機按第 1 欄再按第 2 欄；人機在可落子時按第 1 欄。
- **觀測通道**：選單與兩種棋盤。
- **預期輸出**：同機盤新增兩顆不同色、依序輪替；人機顯示玩家及電腦席位，玩家落子後可觀察電腦完成一手。
- **必須不變**：無，兩局皆由畫面新建。
- **預期 Red**：某模式無法開盤或完成一輪。
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤採指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／等候與棋盤
- **意圖**：防止線上模式缺漏指定的視覺樣式。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：打開線上雙人房間，兩席在第 1、2 欄各下一手。
- **觀測通道**：線上畫面及瀏覽器計算樣式。
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體依 UI §2 的 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：房碼與成員顯示維持。
- **預期 Red**：棋色相同或背景／字體與 UI 規劃不符。
- **需求依據**：FR-018、US1-8

#### FE-05 對手兩秒內看到確認手與新回合

- **類型**：TDD Slice
- **介面／seam**：F2／真雙頁畫面
- **意圖**：防止雙頁已確認落子同步超過本機門檻。
- **前置條件**：Fixture「雙頁空棋局」；環境「雙頁」，無額外延遲，保持兩頁前景連線。
- **輸入**：由先手點第 1 欄，擷取其成功確認時刻；再由後手點第 2 欄，擷取其成功確認時刻。
- **觀測通道**：單調時計，按同房、同局、同手數配對每一手的成功確認與對手頁首次同時顯示該棋格和新回合。
- **預期輸出**：第 1 手與第 2 手分別由各自成功確認計，對手頁可見該手與新回合的延遲各 ≤ 2 秒。
- **必須不變**：原房及兩席維持。
- **預期 Red**：有一手到 2 秒時對手仍未看見新棋或回合。
- **需求依據**：NFR-001、SC-002

#### FE-06 滿席與失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止拒絕加入時不顯示對應原因。
- **前置條件**：Fixture「雙席等候房」；另由單席房最後成員離房取得失效碼。
- **輸入**：小美各用兩個房碼，在「線上雙人」輸入暱稱小美並按「加入房間」。
- **觀測通道**：小美的入房表單及原房成員頁。
- **預期輸出**：滿席顯示「房間已滿」，失效碼顯示「找不到房間，或房碼已失效」。
- **必須不變**：滿席情境由原成員頁確認原兩席維持；失效碼情境無有效席可比。
- **預期 Red**：拒絕後沒有原因或兩類顯示相同原因。
- **需求依據**：FR-002、FR-007、US1-2


### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、leave、sync、assessRooms | D1、D2、D3 | 明確時點下直接交易；同庫無 HTTP 排程時可驗寫入歸因 | HTTP 錯誤映射、Bearer 接線 |
| OnlineRoomStore.savedGame、moves、members | D1、D2、D3 | 立即獨立確認已提交的棋步、裁定及在線時間 | 無法自行模擬操作者或取回 HTTP 收據 |
| POST Q/moves、Q/leave、Q/sync、原成功命令 | B1、B2、B3 | 真實授權、受限快照、回應與重啟 | 定時評估可能在回應前保存相同結果 |
| 原頁離線、重整、離開 | F3、F2 | 人可看到等待／原位恢復／終局 | 操作交易歸因 |

依 research.md §2–4，UI 經 HTTP 且可輪詢，保留實際身分、路由、回應與三條雙頁旅程。Service create、join、ready、play、leave、sync 接受 Authorization，缺獨立建構、Clock 接線及交易證據。Service assessRooms 缺公開宣告。Store assessRooms 用於 DB-02 定時評估，不執行角色命令、原收據或離席。Store registerRoom／joinRoom／ready／play／leave／sync 以原 tokenHash、交易參數與時點直接驗角色資格及保存。Domain evaluate／checkIn／play／resign／finish 缺原憑證、收據及提交。Store createRoom／addMember／createGame／addMove 涉及其他效果，缺操作收據或目標裁定。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| Store 一手棋局與原命令 | 原房、雙席與一手，兩席起始 t=0 | 以 DB-01 的 registerRoom 建房；B 以原房碼、B 席 UUID、小華、B tokenHash、o2、原請求摘要、t=0 呼叫 joinRoom。雙席以原房、各自 tokenHash、o3／o4、各自請求摘要、t=0 與指定先手來源 ready；先手以原房、原憑證摘要、o5、原請求摘要、原局、1、1、t=0 呼叫 play。保存完整入參及原回傳，驗原一手與席位。其後依窗口由指定原席 sync(原房, tokenHash, Clock)，期限前確認在線時間。全程無 HTTP context。 | US1 BE-09 之後可依已驗證的公開建房、加入、準備與落子順序建立；在 US2 首次用直接命令時逐步核對對應回傳和唯讀值 |
| 對手在線窗口 | A 最後 t=0；B 最後 t=26 | 一手棋局，B 以空 body POST Q/sync，先在 t=4、8、12、16、20、24，再在 t=26；A 不同步。若排程已標示 paused，仍保留原一手 | US1 BE-09 之後 |
| 對手暫離窗口 | A 最後 t=0；B 最後 t=4 | 一手棋局，B 在 t=4 POST Q/sync 空 body，其後雙方無同步 | US1 BE-09 之後 |


#### DB-02 直接定時評估保存期限當時的勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止停機跨兩席期限後把已生效逾時勝利改判作廢。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。
- **輸入**：各時點獨立建局，A 最後 t=0，B 每 4 秒同步至 t=24 再到列示時刻（t=4 列只同步一次），其後無請求。以目標時點的 Clock 呼叫 assessRooms。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：
  
  | B 最後在線 | 評估時點 | 保存結果／勝方 |
  | --- | --- | --- |
  | t=26 | t=30、t=57 | timeout／B |
  | t=4 | t=30、t=33.999999 | in_progress／null |
  | t=4 | t=34 | void／null |
  | t=25 | t=30 | in_progress／null |
  | t=25.000001 | t=30 | timeout／B |
  
  等待房態由 BE-30 驗可見 paused。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席及各列原時間維持。
- **預期 Red**：t=57 改判 void；t=33.999999 提前作廢或 t=34 未作廢；t=25 仍判 B 勝或 t=25.000001 未判 B 勝。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-03 在線當前者落子遭拒仍保存 B 勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子拒絕回滾應先保存的逾時勝負。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 在 t=4、8、12、16、20、24、26 同步。A 先下一手，輪 B。
- **輸入**：B 在 t=30 呼叫 play(原房, B tokenHash, o6, 本次請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：遭拒且無第 2 手，首讀 timeout／B；HTTP GAME_FINISHED 見 BE-25。
- **必須不變**：原局及第 1 手第 1 欄維持，原兩席和時間維持。
- **預期 Red**：B 遭拒但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-04 直接離開保留先前生效逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線對手主動離開覆寫已生效逾時勝負。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 在 t=4、8、12、16、20、24、26 同步。
- **輸入**：B 在 t=30 用原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：B 的離房成功且有效席恰為 A；首讀 timeout、勝方 B。
- **必須不變**：既有一手維持，A 的最後在線維持 t=0。
- **預期 Red**：B 釋位後仍 in_progress，或 resignation／A 勝。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-05 直接離開觸發暫離對手認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍可重連的暫離席位直接離房被錯當返回而獲勝。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。
- **輸入**：B 在 t=33 以原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：B 的離房成功且有效席恰為 A；首讀 resignation、勝方 A。
- **必須不變**：一手棋步維持。
- **預期 Red**：B 釋位後仍 in_progress，或 timeout／B 勝。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-06 到期 A 同步時對手暫離仍等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止已到期席位同步重設在線期限。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。
- **輸入**：A 在 t=30 呼叫 sync(原房, A tokenHash, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：in_progress、勝方 null；BE-30 驗 HTTP 可見 paused。
- **必須不變**：原局及第 1 手第 1 欄維持，兩席原時間維持。
- **預期 Red**：A 最後在線改成 t=30，或提早產生終局。
- **需求依據**：FR-010、FR-015、US2-4


#### DB-07 到期且輪到 A 時落子遭拒仍保存 B 勝

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止到期當前者遭拒時回滾裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 在 t=4、8、12、16、20、24、26 同步。B 先下第 1 手，輪 A。
- **輸入**：A 在 t=30 呼叫 play(原房, A tokenHash, o6, 本次請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：拒絕且無第 2 手，首讀 timeout／B；HTTP RECONNECT_EXPIRED 見 BE-24。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席與時間維持。
- **預期 Red**：A 遭拒但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-08 在線 B 落子在 5 秒界線停止

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止尚在線的當前玩家越過暫離界線仍能落子。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。A 先下第 1 手，輪 B。
- **輸入**：t=4.999999、5、5.000001 各用獨立資料，B 呼叫 play(原房, B tokenHash, o6, 本次請求摘要, 原局, 2, 2, 該時點)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：界線前成功且保存第 2 手第 2 欄；後兩列遭拒且恰好一手。HTTP 分類與可見等待見 BE-21。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席時間及 in_progress 維持。
- **預期 Red**：t=5 首讀多第 2 手，或 B 時間更新。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-09 到期 A 離房遭拒仍保存在線 B 勝

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止到期離房破壞該窗口的席位及裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 在 t=4、8、12、16、20、24、26 同步。
- **輸入**：A 在 t=30 呼叫 leave(原房, A tokenHash, o6, 本次請求摘要, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：A 未釋位；timeout、B 勝。HTTP 403 見 BE-26。
- **必須不變**：原局及第 1 手第 1 欄維持，雙有效席及原時間維持。
- **預期 Red**：A 被移除或首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 到期 A 離房遭拒且暫離 B 仍等待

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、moves、members
- **意圖**：防止到期離房破壞該窗口的席位及裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。
- **輸入**：A 在 t=30 呼叫 leave(原房, A tokenHash, o6, 本次請求摘要, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：A 未釋位；in_progress、勝方 null。HTTP 403 見 BE-29。
- **必須不變**：原局及第 1 手第 1 欄維持，雙有效席及原時間維持。
- **預期 Red**：A 被移除或提前出現終局。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-11 暫離 B 返回完成等待中的裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步漏保存此窗口應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。
- **輸入**：B 在 t=33 呼叫 sync(原房, B tokenHash, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：B 最後在線 t=33；timeout／B。
- **必須不變**：原局及第 1 手第 1 欄維持，原雙席及 A 最後在線 t=0 維持。
- **預期 Red**：B 返回後仍 in_progress 或 B 時間仍 t=4。
- **需求依據**：FR-010、FR-015、US2-4


#### DB-12 到期 A 同步保存在線 B 勝

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步漏保存此窗口應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 在 t=4、8、12、16、20、24、26 同步。
- **輸入**：A 在 t=30 呼叫 sync(原房, A tokenHash, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：timeout／B。
- **必須不變**：原局及第 1 手第 1 欄維持，原雙席及在線時間維持。
- **預期 Red**：首讀仍 in_progress 或 A 時間變 t=30。
- **需求依據**：FR-010、FR-015、US2-4


#### DB-13 雙席到期時 A 同步保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、moves、members
- **意圖**：防止同步漏保存此窗口應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A=t=0，B 僅在 t=4 同步。
- **輸入**：A 在 t=34 呼叫 sync(原房, A tokenHash, 目標 Clock)。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：void／null。
- **必須不變**：原局及第 1 手第 1 欄維持，原雙席及在線時間維持。
- **預期 Red**：首讀仍 in_progress 或 A 時間變 t=34。
- **需求依據**：FR-010、FR-015、US2-4


#### DB-14 到期原席重播建房仍保存適用裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom、savedGame、moves、members
- **意圖**：防止建房重播回原收據卻漏保存應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A 為先手且最後 t=0；另一席 B 依在線窗口同步至 t=26 或暫離窗口僅同步至 t=4，獨立建局。
- **輸入**：t=30 以 registerRoom(原房 UUID, 原房碼, A 席 UUID, 小明, A tokenHash, o1, 原請求摘要, t=30) 重播，沿用第一次成功的識別與摘要。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：可見 ReceiptData 等於原成功值，歸屬原房原席；首讀在線列 timeout／B，暫離列 in_progress／null。原 HTTP 狀態和當前受限快照見 BE-31。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席及其準備狀態與原時間維持。
- **預期 Red**：回原收據但在線列仍未終局，或暫離列提前裁定、重開局、增棋或刷新時間。
- **需求依據**：FR-010、FR-016

#### DB-15 到期原席重播加入仍保存適用裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.joinRoom、savedGame、moves、members
- **意圖**：防止加入重播回原收據卻漏保存應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。B 為先手且最後 t=0；另一席 A 依在線窗口同步至 t=26 或暫離窗口僅同步至 t=4，獨立建局。
- **輸入**：t=30 以 joinRoom(原房碼, B 席 UUID, 小華, B tokenHash, o2, 原請求摘要, t=30) 重播，沿用第一次成功的識別與摘要。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：可見 ReceiptData 等於原成功值，歸屬原房原席；首讀在線列 timeout／A，暫離列 in_progress／null。原 HTTP 狀態和當前受限快照見 BE-31。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席及其準備狀態與原時間維持。
- **預期 Red**：回原收據但在線列仍未終局，或暫離列提前裁定、重開局、增棋或刷新時間。
- **需求依據**：FR-010、FR-016

#### DB-16 到期原席重播準備仍保存適用裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready、savedGame、moves、members
- **意圖**：防止準備重播回原收據卻漏保存應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A 為先手且最後 t=0；另一席 B 依在線窗口同步至 t=26 或暫離窗口僅同步至 t=4，獨立建局。
- **輸入**：t=30 以 ready(原房, A tokenHash, o3, 原請求摘要, t=30, 原固定先手來源) 重播，沿用第一次成功的識別與摘要。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：可見 ReceiptData 等於原成功值，歸屬原房原席；首讀在線列 timeout／B，暫離列 in_progress／null。原 HTTP 狀態和當前受限快照見 BE-31。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席及其準備狀態與原時間維持。
- **預期 Red**：回原收據但在線列仍未終局，或暫離列提前裁定、重開局、增棋或刷新時間。
- **需求依據**：FR-010、FR-016

#### DB-17 到期原席重播首手落子仍保存適用裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止首手落子重播回原收據卻漏保存應生效的裁定。
- **前置條件**：Fixture「Store 一手棋局與原命令」；期限前唯讀確認原局未終局、原棋步和兩席時間。同庫無其他寫入者。A 為先手且最後 t=0；另一席 B 依在線窗口同步至 t=26 或暫離窗口僅同步至 t=4，獨立建局。
- **輸入**：t=30 以 play(原房, A tokenHash, o5, 原請求摘要, 原局, 1, 1, t=30) 重播，沿用第一次成功的識別與摘要。
- **觀測通道**：目標命令結束後立即唯讀 savedGame(原房)、moves(原局)、members(原房)，不先同步。
- **預期輸出**：可見 ReceiptData 等於原成功值，歸屬原房原席；首讀在線列 timeout／B，暫離列 in_progress／null。原 HTTP 狀態和當前受限快照見 BE-31。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席及其準備狀態與原時間維持。
- **預期 Red**：回原收據但在線列仍未終局，或暫離列提前裁定、重開局、增棋或刷新時間。
- **需求依據**：FR-010、FR-016

#### BE-21 5 秒門檻拒絕仍在線對手的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST Q/moves、POST Q/sync
- **意圖**：防止在暫離生效後仍接受當前玩家落子。
- **前置條件**：Fixture「一手棋局」；B 在 t=4 同步，A 從 t=0 起不再同步。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2} 分別在 t=4.999999、5、5.000001 獨立送出。
- **觀測通道**：落子 HTTP 後先唯讀 savedGame、moves、members，再由 B 同步看 paused；直接交易歸因見 DB-08。
- **預期輸出**：前一案 200、有第 2 手；後兩案 409 GAME_PAUSED、僅一手、B 同步見 paused；落子不更新 B 最後在線 t=4。
- **必須不變**：第 1 手與未終局的結果維持。
- **預期 Red**：t=5 仍 200 且保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 29.999999 秒原憑證同庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止重啟消失已確認棋步或原席。
- **前置條件**：Fixture「對手在線窗口」；t=26 停 HTTP，保留同庫及 A 原憑證，在目標請求前啟動新服務，期間 A 不送同步。
- **輸入**：A 在 t=29.999999 發 POST Q/sync 空 body。
- **觀測通道**：HTTP 回應、members 與 savedGame。
- **預期輸出**：200、playing、canAct=true、原 A 席、原房、原局；欄 1 列 1 是 A、moveCount=1、turnNumber=2、currentMemberId=B，A 最後在線為 t=29.999999、B 為 t=26。
- **必須不變**：原房、雙席、一手棋、輪替與 in_progress 維持。
- **預期 Red**：服務重啟後只回空盤或無法找回 A。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-23 對局中主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST Q/leave
- **意圖**：防止活躍對局離房未提交認輸及釋位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：同 t=0 A 送 {operationId:o6} 到 POST Q/leave，再重送原請求。
- **觀測通道**：首次離房後立即 savedGame、moves、members；重播後重讀三項，再由 B 同步。
- **預期輸出**：兩次 200、同一收據；重播 room=null。兩次唯讀都為原一手、resignation／B，有效席恰為 B；B 同步 finished、無下一手。
- **必須不變**：棋步與手數維持一手。
- **預期 Red**：離房成功仍 in_progress 或 A 仍佔席，或重播改寫勝方。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 到期席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」的反向先手版本；B 先下第 1 手第 1 欄，輪 A，仍為 A=t=0、B=t=26。
- **輸入**：A 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-07。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：到期且輪 A 的合法第 2 手未回 403 RECONNECT_EXPIRED，或首讀仍 in_progress／已多一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-25 未到期當前者的落子受逾時終局阻擋

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-03。
- **預期輸出**：409 GAME_FINISHED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-26 到期者離開遭拒

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：A 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-09。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-27 在線勝方離開不改逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止把先前生效的逾時勝負改成認輸。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-04。
- **預期輸出**：200，離房生效；保存 timeout、勝方 B。成功離房者從有效成員移除。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-28 暫離對手直接離開仍算認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止把離房當成同步返回。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：B 在 t=33 送 {operationId:o6}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-05。
- **預期輸出**：200，離房生效；保存 resignation、勝方 A。成功離房者從有效成員移除。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 resignation、勝方 A 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-29 暫離對手仍有期限時到期者不能離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 後先唯讀 savedGame、moves、members，期間無其他使用者請求。直接交易歸因見 DB-10。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 in_progress，勝方 null。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 in_progress，勝方 null 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-30 到期者只讀等待與後續裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST Q/sync
- **意圖**：防止到期回覆延展期限或在對手仍暫離時搶先判勝。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 以空 body 同步；獨立執行 1：B 在 t=33 同步。獨立執行 2：B 不回，A 在 t=34 再同步。
- **觀測通道**：每次 HTTP 後首讀 savedGame、members。
- **預期輸出**：A t=30 為 200、paused、canAct=false、A expired；首讀 in_progress／null，雙席時間 t=0／t=4。執行 1 的 B t=33 為 200、finished、timeout、B 勝，首讀同結果且 B 最後在線 t=33。執行 2 的 A t=34 為 200、finished、void、無勝方、canAct=false；首讀同結果且原時點 t=0／t=4 維持。歸因見 DB-06、DB-11～13。
- **必須不變**：原一手及到期 A 的最後在線維持。
- **預期 Red**：A t=30 續期，或第二席到期後仍 paused。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-31 到期原成功命令重取收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／HTTP 原命令重送
- **意圖**：防止到期攔截吞掉本人原成功收據。
- **前置條件**：各命令及窗口獨立重建。保留第一次成功的原憑證、完整 HTTP 與收據。建房、準備、落子的 A 為先手且最後 t=0，B 同步至 t=26 或僅 t=4；加入以原成功加入的 B 重播，固定 B 先下第 1 手且最後 t=0，A 同步至 t=26 或僅 t=4。
- **輸入**：t=30 分別以原憑證重送 POST P {operationId:o1,nickname:小明}、POST P/join {operationId:o2,code:原房碼,nickname:小華}、POST Q/ready {operationId:o3}、POST Q/moves {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1}。
- **觀測通道**：比對原與重播 HTTP，回應後立即 savedGame、moves、members，不先同步。直接交易見 DB-14～17。
- **預期輸出**：建房／加入 201，準備／落子 200，與原 HTTP 狀態相同；完整 receipt 等於原值。原房原席、canAct=false、messages=[]；在線列 finished、timeout、在線席勝且保存同結果；暫離列 paused、首讀 in_progress／null。
- **必須不變**：原一手、原兩席及準備狀態、兩席最後在線及原收據維持。
- **預期 Red**：到期錯誤或舊可操作快照，或首讀增棋、續期、在線列仍未裁定或暫離列提前裁定。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-07 一手後原頁離線續局及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁、斷線與重整
- **意圖**：防止玩家重整後回不到原座位並遺失最後棋步。
- **前置條件**：Fixture「雙頁空棋局」；兩個獨立情境各自重建。
- **輸入**：
  1. 先手落第 1 欄。以頁面的成功同步事件對照唯讀成員時間，確認最後在線後隔離先手頁，後手頁維持成功同步並觀察等待。
  2. 情境一在確認先手未滿 30 秒時恢復連線並重整原頁；情境二持續隔離至看到逾時終局。只有能確認同步生效時點才在瀏覽器主張精確秒界，秒界由 DB-08／BE-21 與 DB-02／BE-30 驗證。
- **觀測通道**：兩頁所見棋盤、席位、手數、回合、等待和終局。
- **預期輸出**：
  1. 在線頁顯示「等待重連」，一手棋盤保留且鎖盤。
  2. 情境一回原席、一手棋盤與後手回合並恢復操作；情境二在線頁顯示對手重連逾時、本人獲勝並鎖盤。
- **必須不變**：原房與已確認棋步維持。
- **預期 Red**：在期限內返回出現新席位或空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離開確認後對手看見認輸終局

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止認輸後對手畫面仍可操作。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁結果與各欄控制。
- **預期輸出**：顯示「小華獲勝。小明已認輸」並鎖盤。
- **必須不變**：原空棋盤維持。
- **預期 Red**：小華頁仍顯示行棋回合。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST、GET Q/messages | B4、D4 | 讀寫權、字數、序號、重送、持久恢復；GET 不確認在線 | 排程參與時不能單獨歸因 POST 的裁定保存；缺少公開聊天 Store 宣告 |
| POST Q/sync 及 Store.savedGame、members | B3、D2、D3 | 受限快照、真實保存裁定及在線時間 | POST 同步可另行裁定；Store 讀取不執行發訊 |
| 房內聊天、原頁重整 | F4、F3 | 暱稱、順序、原字串和畫面可見性 | 交易回滾點 |

B4 發訊由原席的 POST 執行。GET 只讀有權清單，不可替代發訊。Store sync／assessRooms 能改寫裁定，不能提交原發訊或取回其收據。Domain 也缺聊天授權、收據及提交。BE-38～42 與 BE-44 保留 HTTP，先讀 savedGame、moves、members 再讀 B 的授權清單，避免先同步。缺公開聊天交易入口及 HTTP 排程控制，排程先保存逾時時，首讀無法證明發訊／重播是寫入者。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 兩則訊息的一手棋局 | 小明「你好」、小華「收到」 | 一手棋局 t=0，依序 POST Q/messages {operationId:o6,messageText:你好}、{operationId:o7,messageText:收到}，保留兩份收據 | US3 BE-32 之後 |
| 對手在線窗口含訊息 | 原兩則與 A=t=0、B=t=26 | 兩則訊息的一手棋局，按對手在線窗口的時間同步 B | US3 BE-32 之後 |
| 對手暫離窗口含訊息 | 原兩則與 A=t=0、B=t=4 | 兩則訊息的一手棋局，依對手暫離窗口同步 B | US3 BE-32 之後 |


#### BE-32 同房訊息重啟讀回順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止重啟遺失房內訊息或作者。
- **前置條件**：Fixture「一手棋局」，t=0。
- **輸入**：A 以 {operationId:o6,messageText:你好} 和 B 以 {operationId:o7,messageText:收到} 依序 POST，停 HTTP 並用同庫重啟，A、B GET。
- **觀測通道**：操作前後先比對 savedGame、moves、members；讀 HTTP 命令快照的回合及兩席 GET 清單，再依保存棋步與先手核對輪替。
- **預期輸出**：兩次送出 200；兩份清單恰好序號 1 小明「你好」、序號 2 小華「收到」，senderMemberId 各等於原席。
- **必須不變**：原局、雙席、棋步與結果維持；回合仍屬 B。
- **預期 Red**：重啟後清單遺失、逆序或作者錯位。
- **需求依據**：FR-012、FR-015、SC-005、US3-1


#### BE-33 同一訊息併發重送一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST、GET Q/messages
- **意圖**：防止相同操作被存兩筆。
- **前置條件**：Fixture「一手棋局」；t=0 A 先發 {operationId:o6,messageText:你好}。B 的 o7 尚未送出。
- **輸入**：B 首次並行提交兩份 {operationId:o7,messageText:收到}；取得兩份回應後再重播兩份相同請求。
- **觀測通道**：兩次首次請求及兩次重播的 HTTP，前後唯讀 savedGame、moves，並在兩階段各從 B GET 清單。
- **預期輸出**：四份均 200 且完整收據相同；首次並行後及重播後清單均恰有序號 1 小明「你好」、序號 2 小華「收到」。
- **必須不變**：棋步與結果維持。
- **預期 Red**：清單出現第二則「收到」。
- **需求依據**：FR-012、FR-016

#### BE-34 並行新訊息配置不同次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止並行合法新訊息相互覆蓋。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:左}，B 同時送 {operationId:o9,messageText:右}。
- **觀測通道**：操作前後先比對 savedGame、moves、members；讀 HTTP 命令快照的回合及兩席 GET 清單，再依保存棋步與先手核對輪替。
- **預期輸出**：兩份 200、清單相同；原訊息後恰有序號 3、4。允許「左」「右」或「右」「左」；各列的原發送者和收據序號必須一致。
- **必須不變**：原局、雙席、棋步與結果維持；回合仍屬 B。原兩則的順序及內容維持。
- **預期 Red**：兩次成功卻有一筆缺失或序號重複。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-35 房外拒絕讀寫

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止持房碼訪客窺見或寫入房內訊息。
- **前置條件**：Fixture「兩則訊息的一手棋局」；C 有房碼與房 UUID。
- **輸入**：C GET Q/messages，並以 {operationId:o8,messageText:訪客} POST，兩操作獨立重跑。
- **觀測通道**：C 的 HTTP 回應；A 首次 GET 清單。
- **預期輸出**：讀寫均 403 ROOM_FORBIDDEN；回應不含清單及任何房內訊息。
- **必須不變**：原兩筆內容與順序維持。
- **預期 Red**：訪客拿到一則原文或清單多一則「訪客」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-36 拒絕純空白而保留清單

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止空白被保存為訊息。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:"  "}。
- **觀測通道**：HTTP 與 A 首次 GET 清單。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：既有兩則訊息內容與序號維持。
- **預期 Red**：空白訊息列入清單。
- **需求依據**：FR-013、US3-2

#### BE-37 字數按 Unicode 碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止以編碼單元誤判字數上限。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：獨立送出 99、100、101 個 U+1F600 無分隔，以 A 的 {operationId:o8,messageText:該字串}。
- **觀測通道**：HTTP 與 A 首次 GET 清單。
- **預期輸出**：99、100 碼位均 200，原樣列為第 3 則；101 為 400 MESSAGE_TOO_LONG，清單仍恰好兩則。
- **必須不變**：原兩則內容與序號維持。
- **預期 Red**：100 個 emoji 被拒絕或 101 個被保存。
- **需求依據**：FR-013、US3-2

#### BE-38 到期新發訊拒絕並保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止過期的訊息操作略過必要裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o8,messageText:太遲}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：回 403 卻有第 3 則「太遲」，或首次保存讀取仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 在線席發訊保留已生效逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止發訊回覆延後既有裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：B 在 t=30 送 POST Q/messages，{operationId:o8,messageText:已到期}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：200、room.status=finished、room.game.result=timeout、勝方 B；保存同結果。清單加一筆 B「已到期」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：清單新增 B 的訊息但回舊 paused 快照，或首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 仍有期限的暫離席發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止將暫離席的發訊誤計為同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 送 POST Q/messages，{operationId:o8,messageText:仍在等待}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：200、room.status=paused；保存 in_progress、勝方 null。清單加一筆 B「仍在等待」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：B 最後在線改成 t=33，或提前保存 timeout／B。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-41 到期本人重播只取原聊天收據

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：200、receipt 等於原成功收據且 message 是 A「你好」；room.canAct=false、room.messages=[]、finished、timeout、勝方 B；保存同結果。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：原收據正確但回傳完整清單、續期或重複入訊，或保存仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-42 等待裁定時的到期重播也限制快照

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：200、原 receipt、room.canAct=false、room.messages=[]、paused；保存 in_progress、勝方 null。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：原收據正確但帶非空 messages，或續期、重複入訊、提前保存終局。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-43 暫離窗口到期者 GET 拒讀且無副作用

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止到期者透過 GET 取得清單或刷新狀態。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 GET Q/messages，無 body；在此觀測完成前不執行同步。
- **觀測通道**：GET 前後唯讀 savedGame、moves、members，再由未到期 B GET 比對原清單。獨立同步見 BE-47。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含房內訊息；首讀仍 in_progress／null，B 可見原兩則。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：A 讀到原文，或 GET 後 A 時間變 t=30、棋局提前終局。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-44 到期 A 新發訊拒絕且暫離 B 仍等待

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST、GET Q/messages
- **意圖**：防止拒絕到期發訊時在暫離窗口提前裁定或新增訊息。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 POST Q/messages {operationId:o8,messageText:太遲}。
- **觀測通道**：HTTP 後首先 savedGame、moves、members，期間無其他使用者請求，再由未到期 B GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 in_progress／null；B 清單恰好原兩則。
- **必須不變**：原局及第 1 手第 1 欄維持，原兩席時間及原訊息維持。
- **預期 Red**：403 但清單多出「太遲」，或首讀提前終局。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-45 暫離 B 發訊後仍在原期限到期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST、GET Q/messages
- **意圖**：防止合法發訊無聲延長暫離席的期限。
- **前置條件**：Fixture「對手暫離窗口含訊息」，A=t=0、B=t=4，期間無同步。
- **輸入**：B 在 t=33 POST {operationId:o8,messageText:仍在等待}；在 t=34 以 B 原憑證 GET，無 body。
- **觀測通道**：每次 HTTP 後立即 savedGame、moves、members；t=33 的保存讀取後可讀 B 清單；t=34 GET 前無同步。
- **預期輸出**：POST 200、paused，保存 in_progress／null，B 清單多第 3 則「仍在等待」；t=34 B GET 為 403 ROOM_FORBIDDEN，回應不含房內訊息。
- **必須不變**：原局及第 1 手第 1 欄維持，原雙席時間維持。
- **預期 Red**：t=33 發訊成功卻改成 B=t=33，或 B 在原期限還能讀清單。
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE-46 未到期 GET 成功但不更新在線時間

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／GET Q/messages
- **意圖**：防止合法清單查詢被當成同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」，B 最後 t=4。
- **輸入**：B 在 t=33 GET Q/messages，無 body。
- **觀測通道**：GET 前後唯讀 savedGame、moves、members；不先同步。
- **預期輸出**：200，仍可見原兩則的序號與內容。
- **必須不變**：原局及第 1 手第 1 欄維持，雙席時間仍 t=0／t=4，結果 in_progress／null 維持。
- **預期 Red**：回原清單卻把 B 更新至 t=33，或提前產生終局。
- **需求依據**：FR-010、FR-012、FR-013

#### BE-47 到期者同步在等待與終局均不回聊天

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3、D4／POST Q/sync
- **意圖**：防止到期席從同步取得聊天清單。
- **前置條件**：使用兩個獨立窗口含訊息；暫離列 A=t=0、B=t=4。在線列 A=t=0、B=t=26，在 t=30 讓定時路徑或 Store assessRooms 先完成，並以 savedGame 確認已保存 timeout／B，期間 A、B 無同步。
- **輸入**：各列 A 在 t=30 以原憑證 POST Q/sync 空 body。
- **觀測通道**：HTTP 回應後先 savedGame、moves、members，再由 B GET 核對清單。
- **預期輸出**：兩列 200、canAct=false、messages=[]。暫離列 paused、in_progress／null；在線列 finished、timeout／B 且保留已保存結果；B 清單原兩則。
- **必須不變**：原局及第 1 手第 1 欄維持，原兩席時間及原聊天維持。
- **預期 Red**：任一列有非空 messages 或 A 續期，或改寫已保存的 B 勝。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-09 兩位玩家交換訊息及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止重整後漏掉或改寫同房已確認訊息。
- **前置條件**：Fixture「雙頁空棋局」；依可見狀態辨識實際先手及後手，第三人用小美的獨立身分。
- **輸入**：
  1. 實際先手在第 1 欄下棋，確認後由小明傳「你好」。
  2. 小華傳「<b>將軍</b>」。
  3. 記錄小明頁最後已確認的原房、原座位、棋格、手數、回合及聊天室，在重連期限內重整原頁；小美以同房房碼嘗試加入。
- **觀測通道**：兩位原成員畫面與小美畫面，對照棋盤及回合。
- **預期輸出**：
  1. 兩頁均見欄 1 底格為先手、1 手、輪後手，以及小明「你好」。
  2. 兩頁依序見小明「你好」、小華「<b>將軍</b>」，第二則為原文字。
  3. 小明仍見記錄的同一房、同一座位、盤面、1 手、後手回合及原訊息序列；小美可見該房訊息恰好 0 則。
- **必須不變**：傳送及重整均維持一手棋盤與同一回合。
- **預期 Red**：重整清掉原訊息、解讀標記成元素或房外頁面可見訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-10 聊天無效輸入顯示原因並保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止無效輸入讓使用者失去草稿與可理解的回饋。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：小明輸入兩個空格後傳送，另一獨立情境輸入 101 個「好」傳送。
- **觀測通道**：原頁輸入區、提示、原清單。
- **預期輸出**：分別顯示「請輸入訊息」和「訊息最多 100 字」，保留中止送出的原草稿。
- **必須不變**：原訊息清單維持。
- **預期 Red**：錯誤無提示或草稿清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機已確認落子至對手看見該手及新回合 ≤ 2 秒 | TDD Slice | FE-05 | 每次個別量測均可直接斷言，規格無統計比例門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-08、FE-06 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-09、FE-01、FE-02、FE-11 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、DB-03、DB-07、DB-08、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-07、BE-08、FE-06 |
| FR-008 | US2 | DB-04、DB-05、DB-09、DB-10、BE-23、BE-26、BE-27、BE-28、BE-29、FE-08 |
| FR-009 | US2 | DB-08、BE-21、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-07、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US1、US2 | BE-06、BE-22、FE-07 |
| FR-012 | US3 | BE-32、BE-33、BE-34、BE-45、BE-46、FE-09 |
| FR-013 | US2、US3 | BE-31、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-09、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-18、BE-19、BE-20、DB-02、DB-06、DB-11、DB-12、DB-13、BE-22、BE-30、FE-07、BE-32、BE-34、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-09、BE-17、DB-03、DB-04、DB-05、DB-07、DB-09、DB-10、DB-14、DB-15、DB-16、DB-17、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-33、BE-34、BE-35、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-47 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-09 |
| SC-004 | US3 | FE-09 |
| SC-005 | US3 | BE-32、BE-35、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-08、FE-06 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-09、FE-01、FE-02、FE-11 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16 |
| US1-6 | US1 | BE-18、BE-19、BE-20、FE-01 |
| US1-7 | US1 | BE-07、BE-08 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-23、FE-08 |
| US2-2 | US2 | DB-08、BE-21、FE-07 |
| US2-3 | US2 | BE-22、FE-07 |
| US2-4 | US2 | DB-02、DB-06、DB-11、DB-12、DB-13、BE-30、FE-07 |
| US3-1 | US3 | BE-32、FE-09 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-10 |
| US3-3 | US3 | FE-09 |

只由後端驗證的項目由交易、拒絕回應、期限或併發結果決定。SC-004 以 FE-09 同時比對原房、座位、盤面、手數與訊息，BE-22 與 FE-07 另保護重啟與離線續局效果。NFR-001、SC-002 只由前端執行，因門檻以畫面渲染為終點。FR-017、FR-018 屬模式入口及計算樣式，由前端驗證。

## 風險與未涵蓋

- 參考應用無法在目前目錄執行。Store 的公開入口與可唯讀狀態有參考宣告，命令仍待實作時證實。research.md §3–4 與 OnlineTestEnvironment 宣告提供隔離資料庫、業務時鐘及重啟方式。排程在 online context 的參考宣告為每秒評估；調整時鐘不保證排程停用。正式落實測試時須證實注入時鐘及排程啟用情形。
- HTTP 期限與重播案例保留角色、授權、回應代碼、快照和同庫首讀。當排程已先寫入，回應前可見的結果不能證明是哪個 HTTP 命令負責寫入。資料庫案例以無 HTTP context 的 Store 命令和唯讀首觀測驗證所列操作與時間，但參考宣告的交易效果仍待案例實作。
- 聊天無可確認的公開 Store／Service 命令或隔離排程的 HTTP 設定。聊天回應、清單、持久狀態和不續期可驗證；命令獨立完成期限裁定的歸因待有可控制的背景執行或可證明交易先後的公開能力。
- BE-01 比對兩個回應及首房成員，缺全房公開列舉或第二個已知房碼，無法查出未在回應中出現的多建房。BE-05 首讀證明公開可見棋局唯一且未被替換，現有公開存取沒有全局列舉。
- DB-02 的 savedGame 可辨等待列未終局，缺獨立被動房態讀取；可見 paused 由 BE-30 另驗。DB-04／05 與 BE-27／28 在釋位後只能由結果抓會改判的隱性返回，members 無法讀取已離席者的歷史在線時間。
- FE-02／FE-11 使用可控制交付順序的公開回應，需確認瀏覽器確實交付舊回應到狀態入口才主張已驗證；若換房取消舊請求，只能驗取消路徑，不能據此證明已交付回應會被忽略。FE-07 精確秒界取決於瀏覽器同步能否對應實際生效時間；畫面保留等待、原位返回及終局，秒界由隔離 Store 與 HTTP 案例覆蓋。
- 參考材料缺少可重現的資料存取故障注入點，無法證明每個中途失敗位置都沒有留下部分寫入；實際並發交易先後也缺公開控制或觀測。回應遺失後重送、雙寫競爭與唯讀首觀測保護可見結果。
- AI 的既有策略及精確拒絕訊息若未見於規格、合約或 UI 規劃，只驗模式可操作、回應分類及可理解提示。
