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

- **資料庫**：各案例開始前啟動全新 MySQL 8.4 隔離資料庫 `connect_four_test`，以 Flyway 建置。案例內重啟保留同一資料庫及已提交資料；各列、各情境獨立重置。依 research.md §3–4。直接 Store 案例使用同一隔離環境的公開連線來源。需要用 HTTP 建好前提時，在最後確認在線尚未到期限時關閉 HTTP context，再用同庫 Store。
- **時間**：除畫面效能量測以單調實時時計外，業務時鐘固定起點 `2026-12-13T00:00:00Z`（t=0），只按案例推進。微秒邊界以 D3 的 UTC 微秒解析度判定。參考 OnlineTestEnvironment 的固定 Clock、推進及同庫重啟。
- **先手**：固定抽籤取小明，準備案例另外固定取小華後重跑，皆由回應確認。雙頁若不能選擇先手，以實際先手／後手識別玩家並使用相同棋序。
- **身分**：小明 A、小華 B、小美 C 各用獨立分頁憑證。每次新操作使用不同客戶端 UUID，輸入中的 `o1` 等為該案例的 UUID 代號，重送同一代號。房、席、盤及收據中系統生成的識別取自相應公開回應。
- **雙頁**：本機測試服務 8194／5194，Chromium 獨立瀏覽器情境，各頁前景並可獨立隔離連線。畫面驗收使用真應用、真後端。
- **定時處理**：HTTP online context 有每秒評估的參考宣告。直接 Store 案例維持同一隔離庫、不啟動該 context、沒有其他請求；排程行為由明確評估入口另驗。Store 時序案例先停止 HTTP、禁止其他請求，在推進 Clock 前用 savedGame、moves、members 確認原棋步、尚未終局、原席與兩席時間。推進後只執行一個目標操作，立即用這些 SELECT 路徑首讀，再做任何可能寫入的同步。HTTP 案例在命令完成後立即首讀，但排程可能在送出前、執行中或首讀前補寫，故僅驗接口結果及當時可見的保存值。依 research.md §3–4、OnlineTestEnvironment、OnlinePresenceScheduler 及 Store 讀取摘錄。

## 測試案例

**比對方式**：「為」或「等於」採精確相等（包含型別），快照只比較列出的欄位；「同一」比對原識別或原收據所有欄位；「維持」比對該欄位輸入前值；「恰好」比對整份集合及筆數（有序項按宣告順序）；「不含」搜索整份已解析內容；棋盤座標欄由左起 1～7、列由底起 1～6；「鎖盤」指七欄皆不可操作；「拒絕」比對狀態碼與有明文依據的錯誤代碼，即使同時有獨立裁定。候選結果集合只接受所列值。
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
- **輸入**：registerRoom(測試提供的房 UUID, K7M4PX, A 的席 UUID, 小明, A 的憑證雜湊, o1, 建房請求摘要, t=0)。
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
- **觀測通道**：回應與 members(原房)。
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
- **前置條件**：Fixture「雙席等候房」；A 先送 o3 準備。
- **輸入**：B 送 {operationId:o4}，同時 A 重送 {operationId:o3}；B 再重送 o4。獨立雙席等候房中，A 與 B 以從未提交的 o3、o4 併發準備，兩份回應後另以 o5 送新鍵準備。
- **觀測通道**：各 HTTP 與各階段首次唯讀 savedGame、members。
- **預期輸出**：順序列首次 A 為 200、game=null、只有 A ready；B 首次及重送 200、同一收據、playing，A 重送沿用原收據。併發列兩份均 200，至少後完成的交易產生一局；回應若含棋局即指向首讀保存的同一局，允許先準備的回應為等待或當前開局快照。雙席準備後首讀為同一局，6×7 空盤、moveCount=0、turnNumber=1，currentMemberId=firstMemberId；新鍵再次準備後 game.id、先手及空盤維持。
- **必須不變**：原兩席與各自身分維持。
- **預期 Red**：任一重複準備使保存的 game.id 或先手改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步讀回原席且房外拒絕

- **類型**：TDD Slice
- **介面／seam**：B3／POST Q/sync
- **意圖**：防止房外身分取得房間快照。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A、B、C 分別以空 body POST Q/sync，C 有房碼及房 UUID。
- **觀測通道**：各 HTTP 回應。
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
- **觀測通道**：離房及重播各完成後立即 members(原房)，第二次首讀後才讓 C 加入。
- **預期輸出**：離房 200；首次及重播後均恰好 A 且 ready=false；重送 200、同一收據、room=null；C 201，原房且 game=null。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：B 離開後 A 仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST Q/leave、POST P/join
- **意圖**：防止空房仍可透過舊房碼加入。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A POST Q/leave {operationId:o2}，C POST P/join {operationId:o3,code:原房碼,nickname:小美}；獨立空庫以合法未分配房碼 K7M4PX 重跑加入。
- **觀測通道**：離房回應後立即 members(原房)，再送舊碼加入並讀其回應。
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
- **觀測通道**：HTTP 回應；不先同步，讀 savedGame(原房)；再由 B 同步。
- **預期輸出**：兩份 200、同一 receipt，原 move 為第 1 手第 1 欄；成功回應的盤面在欄 1 列 1，moveCount=1、turnNumber=2、currentMemberId=B；尚未同步時首讀恰好第 1 手第 1 欄，再由 B 同步看相同棋盤和回合。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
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
- **預期 Red**：回應拒絕但保存序列增加一手。
- **需求依據**：FR-016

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
  1. 兩頁顯示同一房碼、兩個暱稱及各自座位。
  2. 兩頁同一空盤與先手，先手頁「輪到你了」、後手頁「等待對手落子」。
  3. 每手兩頁所見棋盤、手數與回合一致，非當前頁無可落子欄；在 7 手時兩頁同顯示先手勝、欄 1 底起四顆同色並鎖盤。
- **必須不變**：房碼與兩個原席位維持。
- **預期 Red**：第七手後任一頁未見同一勝方或仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到保留新回合

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤回應
- **意圖**：防止較舊同房狀態使棋盤回退。
- **前置條件**：Fixture「雙頁空棋局」；截住後手頁已收到且尚未交付畫面的真實空盤同步回應，記下房 ID 與 revision。
- **輸入**：先手下第 1 欄；在後手頁先交付同房、較高 revision 的一手同步回應且確認畫面更新，再交付被截住的舊回應。
- **觀測通道**：後手頁處理舊回應後、下一個同步回應交付前，觀察棋盤、手數、回合提示與欄控制。
- **預期輸出**：仍顯示第 1 欄底格、1 手與「輪到你了」，可落子欄與交付舊回應前一致。
- **必須不變**：一手後的棋盤與回合維持。
- **預期 Red**：收到舊回應後顯示空盤或 A 回合。
- **需求依據**：FR-004、US1-4

#### FE-03 另一房的晚到回應不能覆蓋現房

- **類型**：TDD Slice
- **介面／seam**：F2／房間與同步回應
- **意圖**：防止舊房間回應改寫目前房間。
- **前置條件**：Fixture「雙頁空棋局」；保留 A 頁尚未交付畫面的原房同步回應。
- **輸入**：A 確認離開原房；以暱稱小明建另一房。確認新房 ID 與畫面房碼後交付原房回應。
- **觀測通道**：在下一次同步回應交付前，觀察房碼、席位及等候畫面。
- **預期輸出**：維持新房房碼、房 ID 及小明等候席，原房棋盤未出現。
- **必須不變**：交付前新房的等候狀態。
- **預期 Red**：原房棋盤覆蓋新房等候畫面。
- **需求依據**：FR-004

#### FE-04 模式選單進入既有玩法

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

#### FE-05 線上棋盤採指定樣式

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

#### FE-06 對手兩秒內看到確認手與新回合

- **類型**：TDD Slice
- **介面／seam**：F2／真雙頁畫面
- **意圖**：防止雙頁已確認落子同步超過本機門檻。
- **前置條件**：Fixture「雙頁空棋局」；環境「雙頁」，無額外延遲，保持兩頁前景連線。
- **輸入**：由先手點第 1 欄，擷取其成功確認時刻；再由後手點第 2 欄，擷取其成功確認時刻。
- **觀測通道**：獨立單調時計，以同一 game.id、手序及欄位配對成功確認與對手渲染出該手及新回合的時刻。
- **預期輸出**：兩手各自確認至對手頁可見新棋與新回合的延遲 ≤ 2 秒。
- **必須不變**：原房及兩席維持。
- **預期 Red**：有一手到 2 秒時對手仍未看見新棋或回合。
- **需求依據**：NFR-001、SC-002

#### FE-07 滿席與失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止拒絕加入時不顯示對應原因。
- **前置條件**：Fixture「雙席等候房」；另由單席房最後成員離房取得失效碼。
- **輸入**：小美各用兩個房碼，在「線上雙人」輸入暱稱小美並按「加入房間」。
- **觀測通道**：入房表單。
- **預期輸出**：滿席顯示「房間已滿」，失效碼顯示「找不到房間，或房碼已失效」。
- **必須不變**：原有兩席維持。
- **預期 Red**：拒絕後沒有原因或兩類顯示相同原因。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、leave、sync、assessRooms | D1、D2、D3 | 同庫停 HTTP 後，直接觀察原席操作、定時交易和提交 | HTTP 錯誤映射、Bearer 接線及完整快照 |
| OnlineRoomStore.savedGame、members | D2、D3 | 立即獨立確認已提交的棋步、裁定及在線時間 | 無法自行模擬操作者或取回 HTTP 收據 |
| POST Q/moves、Q/leave、Q/sync、原成功命令 | B1、B2、B3 | 真實授權、受限快照、回應與重啟 | 定時評估可能在回應前保存相同結果 |
| 原頁離線、重整、離開 | F3、F2 | 人可看到等待／原位恢復／終局 | 操作交易歸因 |

- **候選邊界**：依 research.md §2–4 與 Java 公開宣告，UI 走真實 HTTP 且可輪詢，保留畫面及整合驗證。Service create、join、ready、play、leave、sync 具 Authorization 入參，未確認可獨立接線、固定時鐘及交易；排程呼叫的 Service assessRooms 無公開宣告。Store 命令保留原房、原席 tokenHash 及命令適用的 operationId 和原請求摘要，依原角色資格與相同時點執行。DB-03、DB-07、DB-08 核對當前席落子及期限；DB-04、DB-05、DB-09、DB-10 分別驗成功及被拒的離席；DB-06、DB-11 驗不同期限下的同步；DB-13～16 驗四種原操作重播。相應 HTTP 案保留真授權、狀態碼、收據與快照。
- **其他寫入者與唯讀取證**：Store assessRooms 可寫相同逾時結果，DB-02 與 DB-12 專驗定時評估；帶原身分的 sync 也能裁定且可續期，故兩者均不得當成其他操作的替代入口或首讀。Domain evaluate、checkIn、play、resign、finish 只驗領域行為，無原憑證、收據或提交。Store createRoom、addMember、createGame、addMove 各自寫入部分效果，未帶原收據及同一操作語意。savedGame、members、moves 只讀保存值。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 對手在線窗口 | A 最後 t=0；B 最後 t=26 | 一手棋局，B 以空 body POST Q/sync，先在 t=4、8、12、16、20、24，再在 t=26；A 不同步。若排程已標示 paused，仍保留原一手 | US1 BE-09 之後 |
| 對手暫離窗口 | A 最後 t=0；B 最後 t=4 | 一手棋局，B 在 t=4 POST Q/sync 空 body，其後雙方無同步 | US1 BE-09 之後 |
| B 先手的期限窗口 | 第 1 手為 B，輪到 A；依案例指定到期席 | 雙席等候房於 t=0 以 B 為固定先手、雙方準備，B 落第 1 欄；未到期席以空 body POST Q/sync，在在線列於 t=4、8、12、16、20、24、26 同步，在暫離列只於 t=4 同步；到期席不再同步 | US1 BE-09 之後 |
| 可重播的期限窗口 | 原房原席、原一手及准入／準備／落子輸入 | 沿用對手在線窗口、對手暫離窗口或 B 先手的期限窗口。從首次呼叫保留生成的識別、原憑證、原請求及成功收據。Store 重播列在建好同庫前提時由公開 Store 建房、加入、準備與落子，各用所列角色、operationId 與資料，固定 t=0，保留首次 Store 呼叫的憑證雜湊、請求摘要、其餘入參及回傳收據。透過原未到期席的 sync 依窗口時點更新其在線時間，再按環境「定時處理」首讀 | US1 BE-09 之後 |


#### DB-02 直接定時評估保存期限當時的勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止停機跨兩席期限後把已生效逾時勝利改判作廢。
- **前置條件**：Fixture「對手在線窗口」；另兩組在 B 最後一次同步分別設 t=25、t=25.000001（前次 t=24）。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：各列獨立呼叫 assessRooms(固定 Clock)：B 最後 t=26 時在 t=30、t=57 分別評估；B 最後為 t=25 與 t=25.000001 時均在 t=30 評估。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：t=26 的兩列均保存 timeout、B 勝；B 最後 t=25 列仍 in_progress、無勝方；t=25.000001 列保存 timeout、B 勝。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：t=57 讀到 void；或 t=25 的列把恰滿 5 秒的 B 當作在線而保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-03 直接落子拒絕仍保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子拒絕回滾應先保存的逾時勝負。
- **前置條件**：Fixture「對手在線窗口」，B 為當前玩家。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：t=30 呼叫 play(原房, B tokenHash, o6, 此請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：B 的落子遭拒；首次唯讀即得 timeout、勝方 B。
- **必須不變**：原一手與 A=t=0、B=t=26 的最後在線維持。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-04 直接離開保留先前生效逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線對手主動離開覆寫已生效逾時勝負。
- **前置條件**：Fixture「對手在線窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：B 在 t=30 用原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：保留 timeout、勝方 B；B 釋出席位。
- **必須不變**：既有一手維持，A 的最後在線維持 t=0。
- **預期 Red**：B 釋位後首讀仍 in_progress，或變成 resignation、A 勝。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-05 直接離開觸發暫離對手認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍可重連的暫離席位直接離房被錯當返回而獲勝。
- **前置條件**：Fixture「對手暫離窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：B 在 t=33 以原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：保存 resignation、勝方已到期的 A，B 釋位，A 最後在線 t=0。
- **必須不變**：一手棋步維持。
- **預期 Red**：保存 timeout 且 B 勝，或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-06 直接同步只刷新可返回席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止已到期席位同步重設在線期限。
- **前置條件**：Fixture「對手暫離窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：A 在 t=30、t=34 分別以獨立資料呼叫 sync(原房, A tokenHash, 當列 Clock)；另用 Fixture「對手在線窗口」在 t=30 同樣同步。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：暫離窗口 t=30 為 in_progress、無勝方，t=34 為 void、無勝方；在線窗口 t=30 為 timeout、B 勝。三列均不刷新 A。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：A 的最後在線改成請求時刻，或在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 當前落子在 5 秒界線停止

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止將已暫離對手的當前落子寫入。
- **前置條件**：Fixture「一手棋局」，B 在 t=4 同步，A 最後 t=0。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：B 以各列時間呼叫 play(原房, B tokenHash, o6, 此請求摘要, 原局, 2, 2, 當列時間)，分別為 t=4.999999、5、5.000001。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：界線前成功且保存第 2 手第 2 欄；界線與之後拒絕且僅一手。三列均維持 in_progress。
- **必須不變**：原第 1 手、兩席與最後在線 t=0、t=4 維持。
- **預期 Red**：t=5 已保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-08 到期當前席落子拒絕仍提交

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止到期且輪到自己的玩家被拒時漏保存勝方。
- **前置條件**：Fixture「B 先手的期限窗口」的在線列，A 到期且是當前玩家。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：t=30 呼叫 play(原房, A tokenHash, o6, 此請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：拒絕落子，首讀保存 timeout、B 勝。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：拒絕但首次讀到 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-09 到期席離開遭拒，對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止到期者在離席遭拒時改動席位。
- **前置條件**：Fixture「對手在線窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：A 在 t=30 呼叫 leave(原房, A tokenHash, o6, 此請求摘要, t=30 的 Clock)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：拒絕離開；首讀保存 timeout、B 勝。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：拒絕但 A 從有效席消失，或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 到期席離開遭拒，對手暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止到期者在離席遭拒時改動席位。
- **前置條件**：Fixture「對手暫離窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：A 在 t=30 呼叫 leave(原房, A tokenHash, o6, 此請求摘要, t=30 的 Clock)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：拒絕離開；首讀保存 in_progress、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：拒絕但 A 從有效席消失，或讀到終局。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-11 暫離對手同步返回並保存勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止仍有期限的暫離席返回時漏做裁定。
- **前置條件**：Fixture「對手暫離窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：B 在 t=33 呼叫 sync(原房, B tokenHash, t=33 的 Clock)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：B lastSeenAt=t=33；首讀 timeout、B 勝。
- **必須不變**：原一手、兩席身分、A=t=0 維持。
- **預期 Red**：B 已續期但仍保存 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-12 雙方無返回的定時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止第二席到期時仍保留未終局。
- **前置條件**：Fixture「對手暫離窗口」。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：分別於 t=30、33.999999、34，以各列獨立資料呼叫 assessRooms(當列 Clock)。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。
- **預期輸出**：前兩列 in_progress、無勝方；t=34 保存 void、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。
- **預期 Red**：t=34 首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 直接重播 registerRoom 保留原操作

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom
- **意圖**：防止到期重播返回原收據卻漏存已生效的裁定。
- **前置條件**：Fixture「可重播的期限窗口」，A 固定為先手及到期者，B 為在線或暫離者。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：在兩個獨立窗口以首次成功的入參重播 registerRoom(原房 UUID, 原房碼, A 席 UUID, 小明, A tokenHash, o1, 原請求摘要, t=30)，只改執行時點。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。 同時比對入口實際回傳的房席、棋局及收據欄位。
- **預期輸出**：入口可取得的房席及收據與首次成功回傳一致；若回傳當前棋局，id 為前置條件已確認的原局。在線列保存 timeout、勝方為未到期席，暫離列 in_progress、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。 已保存的遊戲識別與可取得的原收據維持。
- **預期 Red**：重播回原收據，在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-016

#### DB-14 直接重播 joinRoom 保留原操作

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.joinRoom
- **意圖**：防止到期重播返回原收據卻漏存已生效的裁定。
- **前置條件**：Fixture「可重播的期限窗口」，B 固定為先手及到期者，A 為在線或暫離者。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：在兩個獨立窗口以首次成功的入參重播 joinRoom(原房碼, B 席 UUID, 小華, B tokenHash, o2, 原請求摘要, t=30)，只改執行時點。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。 同時比對入口實際回傳的房席、棋局及收據欄位。
- **預期輸出**：入口可取得的房席及收據與首次成功回傳一致；若回傳當前棋局，id 為前置條件已確認的原局。在線列保存 timeout、勝方為未到期席，暫離列 in_progress、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。 已保存的遊戲識別與可取得的原收據維持。
- **預期 Red**：重播回原收據，在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-016

#### DB-15 直接重播 ready 保留原操作

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready
- **意圖**：防止到期重播返回原收據卻漏存已生效的裁定。
- **前置條件**：Fixture「可重播的期限窗口」，A 固定為先手及到期者，B 為在線或暫離者。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：在兩個獨立窗口以首次成功的入參重播 ready(原房, A tokenHash, o3, 原請求摘要, t=30, 原先手來源)，只改執行時點。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。 同時比對入口實際回傳的房席、棋局及收據欄位。
- **預期輸出**：入口可取得的房席及收據與首次成功回傳一致；若回傳當前棋局，id 為前置條件已確認的原局。在線列保存 timeout、勝方為未到期席，暫離列 in_progress、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。 已保存的遊戲識別與可取得的原收據維持。
- **預期 Red**：重播回原收據，在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-016

#### DB-16 直接重播 play 保留原操作

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play
- **意圖**：防止到期重播返回原收據卻漏存已生效的裁定。
- **前置條件**：Fixture「可重播的期限窗口」，A 固定為先手及到期者，B 為在線或暫離者。按環境「定時處理」停 HTTP，推進前確認尚未裁定。
- **輸入**：在兩個獨立窗口以首次成功的入參重播 play(原房, A tokenHash, o5, 原請求摘要, 原局, 1, 1, t=30)，只改執行時點。
- **觀測通道**：呼叫完成或拒絕後，立即依序讀 savedGame、moves、members；無同步及其他寫入者。 同時比對入口實際回傳的房席、棋局及收據欄位。
- **預期輸出**：入口可取得的房席及收據與首次成功回傳一致；若回傳當前棋局，id 為前置條件已確認的原局。在線列保存 timeout、勝方為未到期席，暫離列 in_progress、無勝方。
- **必須不變**：原一手及原兩席時間、身分維持。 已保存的遊戲識別與可取得的原收據維持。
- **預期 Red**：重播回原收據，在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-016

#### BE-21 5 秒門檻拒絕仍在線對手的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST Q/moves、POST Q/sync
- **意圖**：防止在暫離生效後仍接受當前玩家落子。
- **前置條件**：Fixture「一手棋局」；B 在 t=4 同步，A 從 t=0 起不再同步。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2} 分別在 t=4.999999、5、5.000001 獨立送出。
- **觀測通道**：HTTP 回應、立即首讀 savedGame、moves、members，再由 B 同步取得對外等待快照。
- **預期輸出**：前一案 200、有第 2 手；後兩案 409 GAME_PAUSED、僅一手、B 同步見 paused；落子不更新 B 最後在線 t=4。
- **必須不變**：第 1 手與未終局的結果維持。
- **預期 Red**：t=5 仍 200 且保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 29.999999 秒原憑證同庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止重啟消失已確認棋步或原席。
- **前置條件**：Fixture「對手在線窗口」；在 t=26 停止 HTTP，用原資料庫啟動新服務；C 只有房碼和自己的新憑證。
- **輸入**：A 在 t=29.999999 發 POST Q/sync 空 body；獨立同前提資料由 C 同時點送 POST P/join {operationId:o8,code:原房碼,nickname:小美}。
- **觀測通道**：各 HTTP 回應後先讀 savedGame 與 members，兩列獨立。
- **預期輸出**：A 得 200、playing、canAct=true、原 A 席、原房、原局；欄 1 列 1 是 A 的席色、moveCount=1、turnNumber=2、currentMemberId=B，A 最後在線為 t=29.999999、B 為 t=26。C 得 409 ROOM_FULL 或 ROOM_UNAVAILABLE，原兩席及其時間均未改動。
- **必須不變**：原房、雙席、一手棋、輪替與 in_progress 維持。
- **預期 Red**：A 回空盤或無法取回原席；C 的回應或成員保存值將 A 席給了小美。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-23 對局中主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST Q/leave
- **意圖**：防止對局離開後無法對手獲勝。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：同 t=0 A 送 {operationId:o6} 到 POST Q/leave，再重送原請求。
- **觀測通道**：首次離房後立即 savedGame、members；重播後再讀同兩項，最後才由 B 同步。
- **預期輸出**：首次及重送皆 200、同一收據；重送 room=null。兩次首讀均為 resignation、B 勝，成員恰好 B；B 同步 finished、無下一手。
- **必須不變**：棋步與手數維持一手。
- **預期 Red**：離房成功後仍 in_progress，或 B 看不到自己獲勝。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 到期席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「B 先手的期限窗口」的在線列，A 是到期且當前的席位。
- **輸入**：A 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
- **需求依據**：FR-005、FR-010、FR-016

#### BE-25 未到期當前者的落子受逾時終局阻擋

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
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
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：403 回應後原 A 席消失，或首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-27 在線勝方離開不改逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/leave
- **意圖**：防止把先前生效的逾時勝負改成認輸。
- **前置條件**：Fixture「對手在線窗口」。
- **輸入**：B 在 t=30 送 {operationId:o6}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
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
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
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
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 in_progress，勝方 null。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：403 回應後原 A 席消失，或首讀已是終局。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-30 到期者只讀等待與後續裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST Q/sync
- **意圖**：防止到期回覆延展期限或在對手仍暫離時搶先判勝。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 以空 body 同步；獨立執行 1：B 在 t=33 同步。獨立執行 2：B 不回，A 在 t=34 再同步。
- **觀測通道**：每次 HTTP 後首讀 savedGame、members。
- **預期輸出**：兩列的 A/t=30 均為 200、paused、canAct=false、A expired；首讀 in_progress、兩席時間 t=0、t=4。返回列 B/t=33 為 200、finished，首讀 timeout、B 勝且 B 最後在線 t=33。無返回列 A/t=34 為 200、finished，首讀 void、無勝方，時間仍 t=0、t=4。
- **必須不變**：原一手及到期 A 的最後在線維持。
- **預期 Red**：A t=30 續期，或第二席到期後仍 paused。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-31 到期原成功命令重取收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／HTTP 原命令重送
- **意圖**：防止到期攔截吞掉本人原成功收據。
- **前置條件**：Fixture「可重播的期限窗口」。建房、準備、首手由到期 A 重播；加入由 B 先手窗口的到期 B 重播，A 分別在線或暫離。
- **輸入**：在 t=30 各自以原憑證重送原建房、加入、準備、落子請求，分次獨立重置。
- **觀測通道**：原始與重送 HTTP；回應後首讀 savedGame、members，不先發同步。
- **預期輸出**：HTTP 與 receipt 等於原成功結果（建房／加入 201，準備／落子 200）；room.canAct=false、messages=[]；在線窗口 room.status=finished、timeout 勝方為未過期的在線席；暫離窗口 room.status=paused、保存 in_progress。
- **必須不變**：原一手、兩席最後在線及原收據維持。
- **預期 Red**：送回到期錯誤、帶回可操作快照、增加棋步或重設時間。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-08 一手後原頁離線續局及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁、斷線與重整
- **意圖**：防止玩家重整後回不到原座位並遺失最後棋步。
- **前置條件**：Fixture「雙頁空棋局」；兩個獨立情境各自重建。
- **輸入**：
  1. 先手落第 1 欄並確認，確認先手最近一次成功同步的業務時點作為最後在線基準，再隔離其分頁連線；跨過 5 秒後讀在線頁的等待畫面，另一頁保持同步。
  2. 情境一以成功同步事件確認先手在 30 秒內重開連線並重整原分頁；情境二保持隔離，讓在線頁跨過原期限後觀察終局。精確門檻由 DB-07、BE-21、BE-22 與 BE-30 保護。
- **觀測通道**：兩頁所見棋盤、席位、手數、回合、等待和終局。
- **預期輸出**：
  1. 在線頁顯示「等待重連」，一手棋盤保留且鎖盤。
  2. 情境一回原席、一手棋盤與後手回合並恢復操作；情境二在線頁顯示對手重連逾時、本人獲勝並鎖盤。
- **必須不變**：原房與已確認棋步維持。
- **預期 Red**：在期限內返回出現新席位或空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 離開確認後對手看見認輸終局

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
- **觀測通道**：每次發訊後立即 savedGame、moves、members；重啟後同庫首讀，再由 A、B 各取清單。以保存的一手及先手推得回合。
- **預期輸出**：兩次送出 200；兩份清單恰好序號 1 小明「你好」、序號 2 小華「收到」，senderMemberId 各等於原席。
- **必須不變**：棋步、結果與原席維持；回合仍屬 B。
- **預期 Red**：重啟後清單遺失、逆序或作者錯位。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-33 同一訊息併發重送一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST、GET Q/messages
- **意圖**：防止相同操作被存兩筆。
- **前置條件**：Fixture「一手棋局」；t=0，房內尚無訊息。
- **輸入**：B 併發提交兩份首次 POST Q/messages，皆為 {operationId:o7,messageText:收到}；兩份都送出前不得已有收據。
- **觀測通道**：兩份 HTTP 回應後首讀 savedGame、moves，再由 B GET 清單。
- **預期輸出**：兩份 200 且 receipt 完全相同；清單恰好序號 1 的 B「收到」。
- **必須不變**：棋步與結果維持。
- **預期 Red**：清單出現第二則「收到」。
- **需求依據**：FR-012、FR-016

#### BE-34 並行新訊息配置不同次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止並行合法新訊息相互覆蓋。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:左}，B 同時送 {operationId:o9,messageText:右}。
- **觀測通道**：兩份 HTTP 後立即 savedGame、moves，然後 A 與 B 各 GET；以保存棋步及先手核對回合。
- **預期輸出**：兩份 200，兩份清單相同，原訊息後恰有序號 3、4，文字集合恰好「左」「右」，原發送者及收據序號對得上。
- **必須不變**：前兩則順序、棋步與結果維持。
- **預期 Red**：兩次成功卻有一筆缺失或序號重複。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-35 房外拒絕讀寫

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET Q/messages
- **意圖**：防止持房碼訪客窺見或寫入房內訊息。
- **前置條件**：Fixture「兩則訊息的一手棋局」；C 有房碼與房 UUID。
- **輸入**：C GET Q/messages，並以 {operationId:o8,messageText:訪客} POST，兩操作獨立重跑。
- **觀測通道**：C 的 HTTP 回應；A 首次 GET 清單。
- **預期輸出**：讀寫均 403 ROOM_FORBIDDEN；回應不含清單或任何房內訊息，A 所讀清單恰好原兩筆。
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
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：收到 403，但清單多出 A「太遲」或首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 在線席發訊保留已生效逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止發訊回覆延後既有裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：B 在 t=30 送 POST Q/messages，{operationId:o8,messageText:已到期}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=finished、room.game.result=timeout、勝方 B；保存同結果。清單加一筆 B「已到期」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：清單已新增 B「已到期」，回覆卻是 paused 或首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 仍有期限的暫離席發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止將暫離席的發訊誤計為同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 送 POST Q/messages，{operationId:o8,messageText:仍在等待}；首讀並取清單後，兩席均無同步，t=34 再由 B 用新 o9 發「到期」。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：t=33 為 200、room.status=paused，首讀 in_progress、無勝方，清單加一筆 B「仍在等待」；t=34 發訊為 403 RECONNECT_EXPIRED，首讀 void、無勝方。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：發訊 200 卻令 B 最後在線變成 t=33，或首讀變成 timeout。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-41 到期本人重播只取原聊天收據

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、receipt 等於原成功收據且 message 是 A「你好」；room.canAct=false、room.messages=[]、finished、timeout、勝方 B；保存同結果。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：重播回到期錯誤、曝露 room.messages、重複插入原訊息或首讀未保存 timeout。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-42 等待裁定時的到期重播也限制快照

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、原 receipt、room.canAct=false、room.messages=[]、paused；保存 in_progress、勝方 null。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：重播帶出原訊息清單、延後 A 的期限或提前保存終局。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-43 到期後拒讀清單且同步無訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止到期者仍讀到房內對話。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 GET Q/messages，無 body。
- **觀測通道**：GET 前以 savedGame、moves、members 記下保存值，回應後立即再讀；無同步，然後由未到期 B GET 核對兩筆原訊息。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原訊息；清單仍兩筆，棋局維持 in_progress、無勝方。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：GET 回傳原訊息、改變最後在線或將棋局推成終局。
- **需求依據**：FR-010、FR-013

#### BE-44 對手暫離時到期席不能新發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止到期拒絕在等待期間留下新訊息。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 {operationId:o8,messageText:太遲}。
- **觀測通道**：HTTP、立即 savedGame、moves、members，最後由 B GET。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 in_progress、無勝方，清單恰好兩筆原訊息。
- **必須不變**：原棋步、兩席時間、兩則原訊息維持。
- **預期 Red**：拒絕回應後 B 仍讀到 A「太遲」。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-45 未到期 GET 不延長期限

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止合法讀取被計為返回。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 GET Q/messages，無 body。
- **觀測通道**：GET 前後立即 savedGame、moves、members；無同步。
- **預期輸出**：200 且恰好原兩則。
- **必須不變**：原棋步、in_progress、兩席最後在線不變（A=t=0、B=t=4）。
- **預期 Red**：B 最後在線變成 t=33。
- **需求依據**：FR-010、FR-013

#### BE-46 到期同步的快照無聊天

- **類型**：TDD Slice
- **介面／seam**：B3、D3、D4／POST Q/sync
- **意圖**：防止到期同步快照洩露聊天。
- **前置條件**：Fixture「對手暫離窗口含訊息」和「對手在線窗口含訊息」各重建一列；在線列先由 B 在 t=30 同步並確認保存 timeout、B 勝。
- **輸入**：A 在 t=30 以原憑證送 POST Q/sync 空 body。
- **觀測通道**：HTTP 快照後立即 savedGame、moves、members。
- **預期輸出**：200、canAct=false、messages=[]；暫離列 paused 且保存 in_progress，在線列 finished 且保存 timeout、B 勝。
- **必須不變**：既有棋步及兩席最後在線維持。
- **預期 Red**：A 的快照帶出任一原訊息。
- **需求依據**：FR-010、FR-013

#### FE-10 兩位玩家交換訊息及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止重整後漏掉或改寫同房已確認訊息。
- **前置條件**：Fixture「雙頁空棋局」；小美用獨立憑證。兩則訊息確認後，在小明最近一次成功同步起 30 秒內重整並確認續局。
- **輸入**：
  1. 由實際先手在第 1 欄下一手並確認；小明在聊天送「你好」。
  2. 小華送「<b>將軍</b>」。
  3. 重整小明原分頁；小美使用房碼嘗試進入同一房間。
- **觀測通道**：兩位原成員畫面與小美畫面，對照棋盤及回合。
- **預期輸出**：
  1. 兩頁皆見小明「你好」。
  2. 兩頁依序見小明「你好」、小華「<b>將軍</b>」，第二則可讀文字恰為原字串。
  3. 小明仍見原房、原席、一手棋盤、原手數及後手回合，已確認兩則訊息的內容與順序相同；小美可見該房的訊息恰好 0 則。
- **必須不變**：第二次傳送及重整均維持第一手已確認的棋盤與回合。
- **預期 Red**：重整清掉原訊息、解讀標記成元素或房外頁面可見訊息。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-11 聊天無效輸入顯示原因並保留草稿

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
| NFR-001 | 本機已確認落子至對手看見該手及新回合 ≤ 2 秒 | TDD Slice | FE-06 | 每次個別量測均可直接斷言，規格無統計比例門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-08、FE-07 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-06、BE-09、FE-01、FE-02、FE-03 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、DB-03、DB-07、DB-08、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-04、DB-05、DB-09、DB-10、BE-23、BE-26、BE-27、BE-28、BE-29、FE-09 |
| FR-009 | US2 | DB-07、BE-21、BE-30、FE-08 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-08、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46 |
| FR-011 | US1、US2 | BE-06、DB-11、BE-22、FE-08 |
| FR-012 | US3 | BE-32、BE-33、BE-34、FE-10 |
| FR-013 | US2、US3 | BE-31、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、FE-10、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、BE-18、BE-19、BE-20、DB-02、DB-06、DB-11、DB-12、BE-22、BE-30、FE-08、BE-32、BE-34、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-09、BE-17、DB-03、DB-04、DB-05、DB-08、DB-09、DB-10、DB-13、DB-14、DB-15、DB-16、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-33、BE-34、BE-35、BE-38、BE-39、BE-40、BE-41、BE-42、BE-44 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-09 |
| SC-004 | US3 | FE-10 |
| SC-005 | US3 | BE-32、BE-35、FE-10 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-08、FE-07 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-09、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16 |
| US1-6 | US1 | BE-18、BE-19、BE-20、FE-01 |
| US1-7 | US1 | BE-07、BE-08 |
| US1-8 | US1 | FE-04、FE-05 |
| US2-1 | US2 | BE-23、FE-09 |
| US2-2 | US2 | DB-07、BE-21、FE-08 |
| US2-3 | US2 | BE-22、FE-08 |
| US2-4 | US2 | DB-02、DB-06、DB-11、DB-12、BE-30、FE-08 |
| US3-1 | US3 | BE-32、FE-10 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-11 |
| US3-3 | US3 | FE-10 |

FR-005 的精確落子拒絕與首讀、FR-007 的釋位與準備清除、FR-016 的授權與收據、SC-003 的首次併發效果由後端驗證，前端畫面無對應的交易／收據觀測。FR-014 的純文字以對手實際渲染驗證。NFR-001、SC-002 只由前端執行，因門檻以畫面渲染為終點。FR-017、FR-018 屬模式入口及計算樣式，由前端驗證。

## 風險與未涵蓋

- DB-02、DB-12 的唯讀棋局可驗終局與未終局，摘錄未提供獨立房間狀態讀取以確認等待標示。BE-21、BE-30 和 FE-08 驗證可見等待；同步自身可評估，因此這些觀察無法歸因等待標示的首個寫入者。
- DB-04、DB-05 只能從有效 members 讀到留下的一席，無法檢查已離席者的歷史時間；結果可辨識足以改判的隱性返回。BE-01 無公開全房列舉，不能排除重播後產生回應未揭露的第二房。BE-05、BE-33、BE-34 驗併發可見結果，缺少公開交易順序控制與完整歷史查詢。
- FE-08 仰賴成功同步事件確立斷線前基準；若瀏覽器環境無法控制精確微秒邊界，仍驗原頁返回、等待和終局，界線由後端資料列驗證。

- 目前目錄只有參考摘錄，應用、時間接線及交易效果待測試實作後執行驗證。直接 Store 重播使用首次公開 Store 呼叫的入參；HTTP 到 Store 的請求標準化與憑證轉換由獨立 HTTP 整合案例保護。research.md §3–4 與 OnlineTestEnvironment 宣告提供隔離資料庫、業務時鐘及重啟方式。排程在 online context 的參考宣告為每秒評估；調整時鐘不保證排程停用。正式落實測試時須證實注入時鐘及排程啟用情形。
- HTTP 期限與重播案例保留角色、授權、回應代碼、快照和同庫首讀。當排程已先寫入，回應前可見的結果不能證明是哪個 HTTP 命令負責寫入。資料庫案例以無 HTTP context 的 Store 命令和唯讀首觀測驗證所列操作與時間，但參考宣告的交易效果仍待案例實作。
- BE-38～42、BE-44～46 的聊天用例保留 B4 真 HTTP、原席授權及唯讀清單。GET messages 只能讀取，Store assessRooms 和 sync 都可能完成裁定但沒有發訊效果，Domain 亦沒有憑證及訊息提交。聊天無可確認的公開 Store／Service 命令或隔離排程的 HTTP 設定。聊天回應、清單、持久狀態和不續期可驗證；命令獨立完成期限裁定的歸因待有可控制的背景執行或可證明交易先後的公開能力。
- 參考材料缺少可重現的資料存取故障注入點，無法證明每個中途失敗位置都沒有留下部分寫入；回應遺失後重送、雙寫競爭與唯讀首觀測提供已規劃的可見保護。
- AI 的既有策略及精確拒絕訊息若未見於規格、合約或 UI 規劃，只驗模式可操作、回應分類及可理解提示。
