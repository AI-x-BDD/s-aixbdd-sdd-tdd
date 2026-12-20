# 測試計劃：四子棋線上雙人對戰

**規格**：[spec.md](project/specs/001-connect-four-online/spec.md) | **分析**：[plan.md](project/specs/001-connect-four-online/plan.md)

## 測試範疇

- **納入**：FR-001～FR-018、NFR-001、SC-001～SC-005，涵蓋准入、行棋、同房狀態、原身分重連、逾時、收據、聊天及既有模式入口。
- **不納入**：spec.md 的 Out of Scope，技能依產品決定排除；公開配對、會員與排行榜超出房碼邀請與訪客身分範圍；再戰及單方重開採用返回選單重建房；跨裝置接管和歷史清單超出原頁原席續局範圍。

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

- **資料庫**：各案例開始前啟動全新 MySQL 8.4 隔離資料庫 `connect_four_test`，以 Flyway 建置。案例內重啟保留同一資料庫及已提交資料；各列、各情境獨立重置。依 research.md §3–4。直接 Store 案例使用同一隔離環境的公開連線來源，不啟動 HTTP context。
- **時間**：除畫面效能量測以單調實時時計外，業務時鐘固定起點 `2026-12-13T00:00:00Z`（t=0），只按案例推進。微秒邊界以 D3 的 UTC 微秒解析度判定。參考 OnlineTestEnvironment 的固定 Clock、推進及同庫重啟。
- **先手**：固定抽籤取小明，準備案例另外固定取小華後重跑，皆由回應確認。雙頁若不能選擇先手，以實際先手／後手識別玩家並使用相同棋序。
- **身分**：小明 A、小華 B、小美 C 各用獨立分頁憑證。每次新操作使用不同客戶端 UUID，輸入中的 `o1` 等為該案例的 UUID 代號，重送同一代號。房、席、盤及收據中系統生成的識別取自相應公開回應。
- **雙頁**：本機測試服務 8194／5194，Chromium 獨立瀏覽器情境，各頁前景並可獨立隔離連線。畫面驗收使用真應用、真後端。
- **定時處理**：依 research.md §3–4、OnlineTestEnvironment 與 OnlinePresenceScheduler，固定 Clock 控制業務時點，online context 仍宣告每秒評估。直接 Store 案完成前提後、推進至目標時點前停止 HTTP context，同庫無其他寫入者；以 SELECT 路徑 savedGame(roomId)、members(roomId)、moves(gameId) 確認既有棋步、in_progress、無勝方及原席時間。只推進時鐘並執行目標命令，首讀同三項再做其他操作。HTTP 案命令後先讀同庫，使用者同步前置只能放在目標命令之前；排程可能在請求前、請求中或回應與首讀之間先寫入，首讀只證明當時保存值。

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
| 模式選單、房間、棋盤、兩頁與同房／跨房回應 | F1、F2 | 對應提示、revision 防回退、真同步延遲、兩頁勝方 | 底層收據與交易 |

准入與準備用 HTTP 驗實際授權與收據，Store.registerRoom 能對照持久化。Store.createRoom、addMember、createGame、addMove 是不同寫入，缺原命令識別及收據，不能驗重播。Service 與 Domain 候選的交易與讀取限制見 US2。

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
- **前置條件**：Fixture「雙席等候房」，分別重建順序與並行情境。
- **輸入**：順序情境 A 先送 {operationId:o3}，B 送 {operationId:o4} 時 A 重送 o3，B 再重送 o4。並行情境 A、B 同時首次送 o3、o4，兩份都回應後 A 以新鍵 o5 再準備。
- **觀測通道**：HTTP 回應；開局後及再次準備後立即讀 savedGame(原房) 與 members(原房)。
- **預期輸出**：順序情境首次 A 為 200、game=null，只有 A ready。B 首次與重送均 200、原收據相同，A 重送保有原收據。並行情境兩次首次皆 200，完成開局的回應為 playing，先處理的席可見 game=null 或同一已開局的快照；兩種角色先後均可。開局快照 6×7 空盤、moveCount=0、turnNumber=1、currentMemberId=firstMemberId，先手為環境選中的席。新鍵再準備後讀回同局，保存 game.id 始終等於開局回應，兩席皆 ready。
- **必須不變**：原兩席與各自身分維持。
- **預期 Red**：兩次新準備回不同局，或新鍵再次準備改變已保存 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同步讀回原席且房外拒絕

- **類型**：TDD Slice
- **介面／seam**：B3／POST Q/sync
- **意圖**：防止房外身分取得房間快照。
- **前置條件**：Fixture「空棋局」。
- **輸入**：A、B、C 分別以空 body POST Q/sync，C 有房碼及房 UUID。
- **觀測通道**：各 HTTP 回應。
- **預期輸出**：A、B 為 200，同房同局且 youMemberId 各自對應原席；C 為 403 ROOM_FORBIDDEN，整份回應不含棋盤與成員，房碼無法取得 A 或 B 的原席。
- **必須不變**：已確認空盤、先手維持。
- **預期 Red**：C 讀到成員或盤面。
- **需求依據**：FR-004、FR-011、FR-016

#### BE-07 等候房離席清除準備並可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST Q/leave
- **意圖**：防止補位後沿用原準備。
- **前置條件**：Fixture「雙席等候房」；A 以 o3 準備。
- **輸入**：B POST Q/leave {operationId:o4} 並重送；C POST P/join {operationId:o5,code:原房碼,nickname:小美}。
- **觀測通道**：離房後立即讀 members(原房)；重送後、C 加入前再讀一次；最後觀察 C 加入回應。
- **預期輸出**：離房 200，兩次讀取皆恰好 A 且 ready=false；重送 200、同一收據、room=null；C 201，原房且 game=null。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：B 離開後 A 仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST Q/leave、POST P/join
- **意圖**：防止空房仍可透過舊房碼加入。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A POST Q/leave {operationId:o2}，C POST P/join {operationId:o3,code:原房碼,nickname:小美}；獨立空庫以合法未分配房碼 K7M4PX 重跑加入。
- **觀測通道**：離房 HTTP 回應後先讀 members(原房)，再用舊碼加入並觀察 HTTP 回應。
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
- **預期輸出**：兩份 200、同一 receipt，receipt.move 均為原第 1 手第 1 欄。同步前就從落子回應核對欄 1 列 1 是 A、moveCount=1、turnNumber=2、currentMemberId=B，並讀保存棋步恰好第 1 手第 1 欄；隨後 B 同步亦見同一盤面及回合。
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
- **預期 Red**：首讀保存序列增加一手、回 409 STALE_TURN 或首讀改寫勝方。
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
- **預期 Red**：首讀保存序列增加一手、回 409 WRONG_TURN 或首讀改寫結果。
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
- **預期 Red**：首讀保存序列增加一手、回 200 或首讀由 in_progress 改為終局。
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
- **預期 Red**：首讀保存序列增加一手、回 200 或首讀結果不再為 in_progress。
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
- **預期 Red**：首讀保存序列增加一手、回 200 或首讀勝方不再為 null。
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
- **預期 Red**：首讀保存序列增加一手、回 200 或首讀將已保存勝方改寫。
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
- **預期 Red**：首讀保存序列增加一手、回 200 或首讀將結果改寫成終局。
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
- **預期 Red**：末手回 200，快照或首讀仍為 in_progress，或勝方不符。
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
- **預期 Red**：末手回 200，快照或首讀仍為 in_progress，或勝方不符。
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
- **預期 Red**：末手回 200，快照或首讀仍為 in_progress，或勝方不符。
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
  2. 兩頁同一空盤與先手，先手頁「輪到你了」、後手頁「等待對手落子」，後手頁鎖盤。
  3. 每手兩頁所見棋盤與手數一致；第 1～6 手後兩頁提示依序交換且非當前頁鎖盤。第 7 手兩頁同顯示先手勝、欄 1 底起四顆同色並鎖盤。
- **必須不變**：房碼與兩個原席位維持。
- **預期 Red**：第七手後任一頁未見同一勝方或仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到保留新回合

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤回應
- **意圖**：防止較舊同房狀態使棋盤回退。
- **前置條件**：Fixture「雙頁空棋局」，以頁面回合辨認先手與後手。
- **輸入**：在後手頁截住同房空棋盤的真同步回應；先手點第 1 欄。讓後手頁先收到手數 1 的較高 revision 真同步回應並呈現，再交付先前截住的空盤回應；觀測期間暫扣其餘回應。
- **觀測通道**：比對被截住與先呈現回應的 room.id、revision；在交付舊回應後、交付下一次輪詢回應前，讀後手頁棋盤、手數、提示及七欄控制。
- **預期輸出**：兩份回應 room.id 相同，晚交付的 revision 較低；後手頁仍為欄 1 底格有先手棋、1 手、「輪到你了」，七欄可落子。
- **必須不變**：一手後的棋盤與回合維持。
- **預期 Red**：收到舊回應後顯示空盤或 A 回合。
- **需求依據**：FR-004、US1-4

#### FE-11 原房晚到回應不改寫目前房間

- **類型**：TDD Slice
- **介面／seam**：F1、F2／房間切換與棋盤回應
- **意圖**：防止另一房的晚到回應改寫目前房的畫面。
- **前置條件**：Fixture「雙頁空棋局」。
- **輸入**：截住原席在舊房的一份真同步回應。原席按「離開房間」並確認，回到線上雙人表單以小明另建新房，小美按新碼加入。新兩席準備、當前先手按第 2 欄後，才交付舊房回應；觀測前暫扣其餘回應。
- **觀測通道**：對照兩份回應的 room.id，讀交付舊回應後及下次輪詢交付前的新頁房碼、席、棋步、回合與欄控制。
- **預期輸出**：兩個 room.id 不同；頁面仍顯示新房、小明及小美、第 2 欄底格一手、後手回合，欄控制對應於新房目前席位。
- **必須不變**：交付前的新房、兩席、棋盤、手數、回合維持。
- **預期 Red**：舊回應交付後顯示舊房碼、對手小華或空盤。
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
- **觀測通道**：用同一單調時計，以原局與手數配對每手的落子成功確認和對手頁首次渲染同一手棋及新回合。
- **預期輸出**：兩手各自確認至對手頁可見新棋與新回合的延遲 ≤ 2 秒。
- **必須不變**：原房及兩席維持。
- **預期 Red**：有一手到 2 秒時對手仍未看見新棋或回合。
- **需求依據**：NFR-001、SC-002

#### FE-06 滿席與失效房碼顯示原因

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
| OnlineRoomStore.registerRoom、joinRoom、ready、play、leave、sync | D1、D2、D3 | 原席 tokenHash、原房、資格及到期時點相同時，可隔離檢查落子、離席、同步和原操作重播的提交及收據 | HTTP 錯誤映射、Bearer 接線、受限快照的完整欄位 |
| OnlineRoomStore.assessRooms | D2、D3 | 定時處理與停機補判在同庫的持久結果，包含等待分支尚無終局 | 角色、命令收據及等待畫面 |
| OnlineRoomStore.savedGame、members、moves | D1、D2、D3 | 立即獨立確認已提交的棋步、裁定及在線時間 | 無法自行模擬操作者或取回 HTTP 收據 |
| POST Q/moves、Q/leave、Q/sync、原成功命令 | B1、B2、B3 | 真實授權、受限快照、回應與重啟 | 定時評估可能在回應前保存相同結果 |
| 原頁離線、重整、離開 | F3、F2 | 人可看到等待／原位恢復／終局 | 操作交易歸因 |

候選與選擇依 research.md §3–4 及參考公開宣告：

- UI 會發真 HTTP 與同步輪詢，FE-07、FE-08 保留畫面路徑；HTTP 保留各原角色、路由、錯誤碼及快照。BE-23 在 t=0 驗認輸，定時評估與後續同步無法產生同一認輸結果。其餘期限案的保存歸因以 DB-02～DB-14 對應的直接命令和唯讀首讀驗證。
- Service.create、join、ready、play、leave、sync 接受 Authorization，但獨立建構、Clock 接線及交易效果未有足夠證據；排程所呼叫的 Service.assessRooms 缺公開宣告。Store.assessRooms 可獨立產生同一逾時終局，選作 DB-02 的定時目標；它沒有原席身分、落子、離席、准入重播或發訊效果。
- Domain.evaluate／checkIn 能計算期限或返回；play／resign／finish 能改變領域棋局。這些領域操作缺原憑證、收據與資料庫提交。DB-03～DB-14 用帶原席憑證摘要的 Store 命令保留各自資格、時點和副作用；重播另保留首次操作 ID、摘要與收據。Store 的 SELECT 只觀測提交；HTTP sync 可另行裁定及續期，排在目標操作首讀之後。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 對手在線窗口 | A 最後 t=0；B 最後 t=26 | 一手棋局，B 以空 body POST Q/sync，先在 t=4、8、12、16、20、24，再在 t=26；A 不同步。若排程已標示 paused，仍保留原一手 | US1 BE-09 之後 |
| 對手暫離窗口 | A 最後 t=0；B 最後 t=4 | 一手棋局，B 在 t=4 POST Q/sync 空 body，其後雙方無同步 | US1 BE-09 之後 |
| Store 原命令的一手棋局 | 原房、兩席、首手及建房／加入／準備／落子原收據 | 無 HTTP context；t=0 以 DB-01 的 registerRoom 建房，以 joinRoom(K7M4PX, B 席 UUID, 小華, B tokenHash, o2, 加入摘要, t=0) 加入；原席依序 ready(原房, A/B 各自 tokenHash, o3/o4, 各自準備摘要, t=0, 指定先手)，先手 play(原房, 先手 tokenHash, o5, 首手摘要, 原局, 1, 1, t=0)。每一步先核對原回傳確實取得同房、對應席、同一棋局及第 1 手，留各原始入參與回傳收據。非發起席直接 sync(原房, 該席 tokenHash, Clock)，於 t=4 或依序 t=4、8、12、16、20、24、26。最後讀 savedGame、members、moves 確認未終局和兩席時間 | US2 DB-11 起建立；各目標命令的首次成功回傳是本案例重播前提，依 DB-11～DB-14 保留各自原收據 |


#### DB-02 直接定時評估按期限當時狀態裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms
- **意圖**：防止定時評估以執行當刻狀態替代各期限生效時的狀態。
- **前置條件**：Fixture「對手在線窗口」及「對手暫離窗口」；在線窗口另做 B 最後同步為 t=25、t=25.000001 的資料。每列獨立重建，依環境「定時處理」停止 HTTP 並確認同庫未終局。
- **輸入**：各列只呼叫 assessRooms(Clock)：A=t=0、B=t=26 時分別於 t=30、57；A=t=0、B=t=4 時分別於 t=30、33.999999、34；A=t=0、B 最後 t=25 或 t=25.000001 時均於 t=30。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：B=t=26 的兩列保存 timeout、B 勝。B=t=4 的前兩列為 in_progress、無勝方，t=34 為 void、無勝方。B=t=25 的列為 in_progress、無勝方；B=t=25.000001 的列為 timeout、B 勝。可見等待由 BE-30、FE-07 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：t=57 將原 B 勝存成 void；或 B=t=4 在 t=34 仍為 in_progress；或 B=t=25 在 t=30 被判勝。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### DB-03 直接落子受逾時終局阻擋並保存勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止在線當前席的落子拒絕回滾應保存的勝負。
- **前置條件**：Fixture「對手在線窗口」；依環境「定時處理」停止 HTTP，確認同庫未終局。 B 為當前玩家。
- **輸入**：t=30 呼叫 play(原房, B 原 tokenHash, o6, 第 2 手第 2 欄請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：落子拒絕，首讀 timeout、B 勝；409 GAME_FINISHED 由 BE-25 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：落子已拒絕但首讀仍是 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-04 直接離開保留先前生效逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線對手主動離開覆寫已生效逾時勝負。
- **前置條件**：Fixture「對手在線窗口」；依環境「定時處理」停止 HTTP，確認同庫未終局。
- **輸入**：B 在 t=30 用原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：保留 timeout、勝方 B；有效席恰好 A。
- **必須不變**：既有一手維持，A 的最後在線維持 t=0。
- **預期 Red**：首讀仍 in_progress，或保存 resignation、勝方改為 A。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-05 直接離開觸發暫離對手認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍可重連的暫離席位直接離房被錯當返回而獲勝。
- **前置條件**：Fixture「對手暫離窗口」；依環境「定時處理」停止 HTTP，確認同庫未終局。
- **輸入**：B 在 t=33 以原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：保存 resignation、勝方已到期的 A，有效席恰好 A，A 最後在線 t=0。
- **必須不變**：一手棋步維持。
- **預期 Red**：保存 timeout 且 B 勝，或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-06 直接同步到期席不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止到期席的同步改寫在線基準及隨之生效的裁定。
- **前置條件**：分別使用 Fixture「對手暫離窗口」及「對手在線窗口」，每列獨立重建，依環境「定時處理」停止 HTTP 並確認同庫未終局。
- **輸入**：用 A 原 tokenHash 呼叫 sync(原房, A 原 tokenHash, Clock)，暫離窗口分別於 t=30、t=34，在線窗口於 t=30。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：暫離窗口 t=30 仍 in_progress、無勝方，t=34 已保存 void、無勝方；在線窗口保存 timeout、B 勝。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：A 最後在線改為 t=30／34，或首讀漏保存 timeout／void。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-07 直接落子在對手暫離邊界停止

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止仍在線的當前席在對手暫離後落子。
- **前置條件**：Fixture「對手暫離窗口」；依環境「定時處理」停止 HTTP，確認同庫未終局。 B 為當前玩家。
- **輸入**：分別在 t=4.999999、5、5.000001 呼叫 play(原房, B 原 tokenHash, o6, 第 2 手第 2 欄請求摘要, 原局, 2, 2, 當列時間)，各列獨立重建。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：界線前成功，保存恰好第 1 手欄 1、第 2 手欄 2；界線及其後拒絕，僅有第 1 手。HTTP 409 GAME_PAUSED 由 BE-21 驗證。
- **必須不變**：原第 1 手、in_progress、A=t=0、B=t=4 維持。
- **預期 Red**：t=5 仍保存第 2 手，或 B 在線時間變為落子時點。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-08 直接拒絕輪到到期席的落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止到期當前席的拒絕路徑漏存逾時勝負。
- **前置條件**：Fixture「對手在線窗口」改由 B 於 t=0 先下第 1 手欄 1，固定輪 A，依環境「定時處理」停止 HTTP 並確認同庫未終局。
- **輸入**：t=30 呼叫 play(原房, A 原 tokenHash, o6, 第 2 手第 2 欄請求摘要, 原局, 2, 2, t=30)。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：落子拒絕，首讀 timeout、B 勝；403 RECONNECT_EXPIRED 由 BE-24 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：到期 A 即使是當前者仍拒絕，但首讀無已生效的 B 勝。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-09 直接拒絕到期席主動離開

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止拒絕到期席離房時仍釋出座位。
- **前置條件**：分別用 Fixture「對手在線窗口」與「對手暫離窗口」，依環境「定時處理」停止 HTTP 並確認同庫未終局。
- **輸入**：t=30 呼叫 leave(原房, A 原 tokenHash, o6, 離房請求摘要, Clock)。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：均拒絕離房，首讀仍有 A/B；在線窗口保存 timeout、B 勝，暫離窗口保持 in_progress、無勝方。403 RECONNECT_EXPIRED 由 BE-26、BE-29 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：離房表面被拒絕但 A 已不在有效席，或在線窗口首讀漏存 B 勝。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 直接同步仍可返回的暫離席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止仍在期限內的暫離對手返回後仍無逾時勝負。
- **前置條件**：Fixture「對手暫離窗口」；依環境「定時處理」停止 HTTP，確認同庫未終局。
- **輸入**：t=33 呼叫 sync(原房, B 原 tokenHash, Clock)。
- **觀測通道**：目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：B 最後在線變 t=33；首讀保存 timeout、B 勝。
- **必須不變**：原局、第 1 手、兩個原席及 A=t=0 維持。
- **預期 Red**：B 返回卻首讀仍 in_progress，或 B 最後在線仍 t=4。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-11 到期原席直接重播 registerRoom

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom
- **意圖**：防止重取原收據時略過應生效的逾時結果。
- **前置條件**：Fixture「Store 原命令的一手棋局」，A 先手且最後在線 t=0；另一席 B 分別最後在線 t=26、t=4，依環境「定時處理」確認同庫未終局。
- **輸入**：t=30 呼叫 registerRoom，依公開宣告順序傳入原房 UUID、原碼 K7M4PX、A 席 UUID、小明、A 原 tokenHash、o1、原建房摘要、t=30。
- **觀測通道**：比較原回傳與重播回傳的 receipt。目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：重取原收據及原房識別；B=t=26 的窗口首讀 timeout、勝方 B，t=4 的窗口 in_progress、無勝方。受限快照與原 HTTP 狀態由 BE-31 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：原收據相同但在線窗口首讀仍 in_progress，或重播造成多一手、改變原席或續期。
- **需求依據**：FR-010、FR-016

#### DB-12 到期原席直接重播 joinRoom

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.joinRoom
- **意圖**：防止重取原收據時略過應生效的逾時結果。
- **前置條件**：Fixture「Store 原命令的一手棋局」，B 先手且最後在線 t=0；另一席 A 分別最後在線 t=26、t=4，依環境「定時處理」確認同庫未終局。
- **輸入**：t=30 呼叫 joinRoom，依公開宣告順序傳入原碼 K7M4PX、B 席 UUID、小華、B 原 tokenHash、o2、原加入摘要、t=30。
- **觀測通道**：比較原回傳與重播回傳的 receipt。目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：重取原收據及原房識別；A=t=26 的窗口首讀 timeout、勝方 A，t=4 的窗口 in_progress、無勝方。受限快照與原 HTTP 狀態由 BE-31 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：原收據相同但在線窗口首讀仍 in_progress，或重播造成多一手、改變原席或續期。
- **需求依據**：FR-010、FR-016

#### DB-13 到期原席直接重播 ready

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready
- **意圖**：防止重取原收據時略過應生效的逾時結果。
- **前置條件**：Fixture「Store 原命令的一手棋局」，A 先手且最後在線 t=0；另一席 B 分別最後在線 t=26、t=4，依環境「定時處理」確認同庫未終局。
- **輸入**：t=30 呼叫 ready，依公開宣告順序傳入原房、A 原 tokenHash、o3、原準備摘要、t=30、原先手來源。
- **觀測通道**：比較原回傳與重播回傳的 receipt。目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：重取原收據及原房識別；B=t=26 的窗口首讀 timeout、勝方 B，t=4 的窗口 in_progress、無勝方。受限快照與原 HTTP 狀態由 BE-31 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：原收據相同但在線窗口首讀仍 in_progress，或重播造成多一手、改變原席或續期。
- **需求依據**：FR-010、FR-016

#### DB-14 到期原席直接重播 play

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play
- **意圖**：防止重取原收據時略過應生效的逾時結果。
- **前置條件**：Fixture「Store 原命令的一手棋局」，A 先手且最後在線 t=0；另一席 B 分別最後在線 t=26、t=4，依環境「定時處理」確認同庫未終局。
- **輸入**：t=30 呼叫 play，依公開宣告順序傳入原房、A 原 tokenHash、o5、原第 1 手摘要、原局、1、1、t=30。
- **觀測通道**：比較原回傳與重播回傳的 receipt。目標回傳或拒絕後，立即讀 savedGame(原房)、members(原房)、moves(原局)，之後才發其他命令。
- **預期輸出**：重取原收據及原房識別；B=t=26 的窗口首讀 timeout、勝方 B，t=4 的窗口 in_progress、無勝方。受限快照與原 HTTP 狀態由 BE-31 驗證。
- **必須不變**：原局、第 1 手、A/B 原席及各列的最後在線維持。
- **預期 Red**：原收據相同但在線窗口首讀仍 in_progress，或重播造成多一手、改變原席或續期。
- **需求依據**：FR-010、FR-016

#### BE-21 5 秒門檻拒絕仍在線對手的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST Q/moves、POST Q/sync
- **意圖**：防止在暫離生效後仍接受當前玩家落子。
- **前置條件**：Fixture「一手棋局」；B 在 t=4 同步，A 從 t=0 起不再同步。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2} 分別在 t=4.999999、5、5.000001 獨立送出。
- **觀測通道**：落子 HTTP 回應後立即讀 savedGame、moves 與 members，先確認棋步及兩席在線時間，後兩列才由 B 同步讀取 paused。
- **預期輸出**：前一案 200、有第 2 手；後兩案 409 GAME_PAUSED、僅一手、B 同步見 paused；落子不更新 B 最後在線 t=4。
- **必須不變**：第 1 手與未終局的結果維持。
- **預期 Red**：t=5 仍 200 且保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 29.999999 秒原憑證同庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止重啟消失已確認棋步或原席。
- **前置條件**：Fixture「對手在線窗口」；在 t=26 停止 HTTP，用原資料庫啟動新服務；保留 A 原分頁憑證，且 B 至目標時仍在線。
- **輸入**：A 在 t=29.999999 發 POST Q/sync 空 body。
- **觀測通道**：HTTP 回應、members 與 savedGame。
- **預期輸出**：200、playing、canAct=true、原 A 席、原房、原局；欄 1 列 1 是 A、moveCount=1、turnNumber=2、currentMemberId=B，A 最後在線為 t=29.999999、B 為 t=26。
- **必須不變**：原房、雙席、一手棋、輪替與 in_progress 維持。
- **預期 Red**：服務重啟後只回空盤或無法找回 A。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-23 對局中主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST Q/leave
- **意圖**：防止對局離開後無法對手獲勝。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：同 t=0 A 送 {operationId:o6} 到 POST Q/leave，再重送原請求。
- **觀測通道**：首次離房後立即讀 savedGame、moves、members；重送後再次讀相同三項，最後才由 B 同步。
- **預期輸出**：首次及重送皆 200、同一收據；重送 room=null；兩次首讀皆 resignation、B 勝、有效席恰好 B；B 同步 finished、無下一手。
- **必須不變**：棋步與手數維持一手。
- **預期 Red**：離房成功後仍 in_progress，或 B 看不到自己獲勝。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 到期席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「對手在線窗口」改由 B 先手，在 t=0 下第 1 手第 1 欄，A 為當前玩家；A=t=0、B=t=26。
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
- **預期 Red**：結果與 timeout、勝方 B 不同，或新增一手。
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
- **預期 Red**：結果與 in_progress，勝方 null 不同，或新增一手。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-30 到期者只讀等待與後續裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST Q/sync
- **意圖**：防止到期回覆延展期限或在對手仍暫離時搶先判勝。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 以空 body 同步；獨立執行 1：B 在 t=33 同步。獨立執行 2：B 不回，A 在 t=34 再同步。
- **觀測通道**：每次 HTTP 後首讀 savedGame、members。
- **預期輸出**：兩列的 A t=30 均為 200、paused、canAct=false、A expired；保存 in_progress、無勝方，A、B 最後在線為 t=0、t=4。執行 1 的 B t=33 為 200、finished，保存 timeout、B 勝，B 最後在線變 t=33。執行 2 的 A t=34 為 200、finished、canAct=false，保存 void、無勝方，兩席最後在線仍為 t=0、t=4。
- **必須不變**：原一手及到期 A 的最後在線維持。
- **預期 Red**：A t=30 續期，或第二席到期後仍 paused。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-31 到期原成功命令重取收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／HTTP 原命令重送
- **意圖**：防止到期攔截吞掉本人原成功收據。
- **前置條件**：各用 Fixture「對手在線窗口」與「對手暫離窗口」，保留 A 建房、準備、首手及 B 首次加入的原憑證、請求和回應。加入路徑改由 B 先手，B 自 t=0 無同步，A 按所選窗口同步至 t=26 或 t=4。
- **輸入**：每路徑與窗口各自重建。t=30 用 A 原憑證重送 POST P {operationId:o1,nickname:小明}、POST Q/ready {operationId:o3} 或 POST Q/moves {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1}；加入路徑用 B 原憑證重送 POST P/join {operationId:o2,code:原房碼,nickname:小華}。
- **觀測通道**：原始與重送 HTTP；回應後先讀 savedGame、members、moves，期間無額外使用者命令。
- **預期輸出**：原 HTTP 狀態與完整收據相同（建房／加入 201，準備／落子 200），快照同房、canAct=false、messages=[]。在線窗口回 finished 且保存 timeout，未到期席獲勝（加入為 A，其餘 B）；暫離窗口回 paused，保存 in_progress、無勝方。
- **必須不變**：原一手、兩席最後在線及原收據維持。
- **預期 Red**：送回到期錯誤、帶回可操作快照、增加棋步或重設時間。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-07 一手後原頁離線續局及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁、斷線與重整
- **意圖**：防止玩家重整後回不到原座位並遺失最後棋步。
- **前置條件**：Fixture「雙頁空棋局」；兩個獨立情境各自重建。
- **輸入**：
  1. 先手落第 1 欄並確認。記錄先手最後一次成功同步的在線基準，再隔離其分頁；另一頁繼續成功同步至畫面呈現等待。等候時嘗試操作第 2 欄。
  2. 情境一於等待出現後、先手滿 30 秒前恢復連線並重整原分頁；情境二保持隔離，直到在線頁收到逾時終局。
- **觀測通道**：同步成功事件所對應的最後在線值（由 members(原房) 讀取）、兩頁所見棋盤、席位、手數、回合、等待和終局。精確 5／30 秒分支由 DB-02、DB-07、BE-21、BE-22、BE-30 驗證。
- **預期輸出**：
  1. 在線頁顯示「等待重連」，一手棋盤保留且鎖盤，第 2 欄操作後仍只有一手。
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
| POST、GET Q/messages | B4、D4 | 讀寫權、字數、序號、重送、持久恢復；GET 不確認在線 | 排程參與時不能單獨歸因 POST 的裁定保存；缺少公開聊天 Store／Service 宣告 |
| POST Q/sync 及 Store.savedGame、members | B3、D2、D3 | 受限快照、真實保存裁定及在線時間 | POST 同步可另行裁定；Store 讀取不執行發訊 |
| 房內聊天、原頁重整 | F4、F3 | 暱稱、順序、原字串和畫面可見性 | 交易回滾點 |

BE-38～BE-42 保留 B4 POST，逐案先讀保存棋局與席位再以有權的 B GET 核對清單。GET 僅讀授權清單（BE-43），不確認在線；Store.assessRooms 或 POST sync 雖能產生同一逾時結果，沒有發訊、本人聊天重播與收據效果。Domain 僅改領域狀態，並無已知 B4 公開 Store／Service 命令可隔離排程。BE-44 驗原期限、BE-45 獨立驗受限同步；首讀與回應可證明當時的保存值，HTTP 背景寫入歸因見「風險與未涵蓋」。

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
- **觀測通道**：每次 POST 後讀 savedGame、moves、members 與該次命令快照；重啟後在同步前再讀，並由兩席 GET 清單。
- **預期輸出**：兩次送出 200；兩份清單恰好序號 1 小明「你好」、序號 2 小華「收到」，senderMemberId 各等於原席。
- **必須不變**：原局、原席、欄 1 第 1 手及 in_progress 維持；兩個命令快照均為 moveCount=1、currentMemberId=B，重啟後保存的先手與棋步相同。
- **預期 Red**：重啟後清單遺失、逆序或作者錯位。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-33 同一訊息併發重送一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST、GET Q/messages
- **意圖**：防止相同操作被存兩筆。
- **前置條件**：Fixture「一手棋局」；原房未發送訊息，o7 未使用。
- **輸入**：B 同時首次送兩份 {operationId:o7,messageText:收到} 到 POST Q/messages。
- **觀測通道**：兩次 HTTP、B 先 GET 清單、再 savedGame。
- **預期輸出**：兩份 200、原收據相同；清單恰好序號 1、原 B 席「收到」一則。
- **必須不變**：棋步與結果維持。
- **預期 Red**：兩份均成功但清單出現兩則「收到」。
- **需求依據**：FR-012、FR-016

#### BE-34 並行新訊息配置不同次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止並行合法新訊息相互覆蓋。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:左}，B 同時送 {operationId:o9,messageText:右}。
- **觀測通道**：兩份 HTTP 的 receipt 和 room.game；在另行同步前讀 savedGame、moves，再由 A、B 各 GET 清單。
- **預期輸出**：兩份 200，兩份清單相同，原訊息後恰有序號 3、4，文字集合恰好「左」「右」，原發送者及收據序號對得上。
- **必須不變**：前兩則順序、原局、一手棋、in_progress 維持；兩個命令快照的 moveCount=1、currentMemberId=B。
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
- **前置條件**：分別使用 Fixture「對手在線窗口含訊息」和「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o8,messageText:太遲}。
- **觀測通道**：命令 HTTP，立即 savedGame、members、moves，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：兩列均 403 RECONNECT_EXPIRED，B 讀回恰好原兩筆；在線窗口首讀 timeout、B 勝，暫離窗口首讀 in_progress、無勝方。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：回 403 但清單新增「太遲」，或在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 在線席發訊保留已生效逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止發訊回覆延後既有裁定。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：B 在 t=30 送 POST Q/messages，{operationId:o8,messageText:已到期}。
- **觀測通道**：命令 HTTP，立即 savedGame、members、moves，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=finished、room.game.result=timeout、勝方 B；保存同結果。清單加一筆 B「已到期」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：清單新增「已到期」但快照仍非 finished，或首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 仍有期限的暫離席發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止將暫離席的發訊誤計為同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 送 POST Q/messages，{operationId:o8,messageText:仍在等待}。
- **觀測通道**：命令 HTTP，立即 savedGame、members、moves，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=paused；保存 in_progress、勝方 null。清單加一筆 B「仍在等待」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：清單新增「仍在等待」但 B 最後在線變 t=33，或首讀 timeout、B 勝。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-41 到期本人重播只取原聊天收據

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手在線窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame、members、moves，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、receipt 等於原成功收據且 message 是 A「你好」；room.canAct=false、room.messages=[]、finished、timeout、勝方 B；保存同結果。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：回到期錯誤、原收據被換掉或快照洩露清單，或在線窗口首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-42 等待裁定時的到期重播也限制快照

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止原收據重播授予到期席聊天讀寫權。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 POST Q/messages，{operationId:o6,messageText:你好}。
- **觀測通道**：命令 HTTP，立即 savedGame、members、moves，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、原 receipt、room.canAct=false、room.messages=[]、paused；保存 in_progress、勝方 null。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：回 200 卻新增第 3 筆、快照帶有聊天清單，或首讀提前保存 timeout。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-43 到期後拒讀清單且同步無訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止到期者仍讀到房內對話。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：t=30 由 A 送 GET Q/messages，無 body；在獨立重建的資料中改由 B 在同一時點 GET。
- **觀測通道**：各列 GET 前後讀 savedGame、moves、members，期間無同步；A 讀取列完成首讀後由 B GET 核對原清單。
- **預期輸出**：A 為 403 ROOM_FORBIDDEN，整份回應不含原訊息；B 為 200，恰好原兩則含作者及序號。各列 GET 前後均 in_progress、無勝方，A=t=0、B=t=4。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：到期 A 取得原訊息，或合法 GET 後 B 最後在線變 t=30。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-44 發訊後暫離席在原期限到期

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3／POST Q/messages、POST Q/sync
- **意圖**：防止合法發訊使暫離席延後到期。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 於 t=33 送 POST Q/messages {operationId:o8,messageText:仍在等待}；在 t=34 前無同步，t=34 B 用原憑證送 POST Q/sync 空 body。
- **觀測通道**：發訊後及同步後各立即讀 savedGame、moves、members；發訊後於 t=33 由 B GET 清單。
- **預期輸出**：發訊為 200，清單恰好多第 3 則 B「仍在等待」，首讀 in_progress。t=34 同步為 200、finished、canAct=false、messages=[]，首讀 void、無勝方。
- **必須不變**：第 1 手、原席、A=t=0 和 B=t=4 維持。
- **預期 Red**：B 到 t=34 仍可操作並使自己判勝，或 B 的時間更新至 t=33／34。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-45 到期同步的等待與終局快照皆無訊息

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止到期原席透過同步讀到聊天。
- **前置條件**：各用 Fixture「對手暫離窗口含訊息」及「對手在線窗口含訊息」；在線窗口 t=30 由 B 同步後先確認 timeout、B 勝已保存，才進行目標同步。
- **輸入**：t=30 A 以原憑證送 POST Q/sync，空 body。
- **觀測通道**：A 的 HTTP 回應及首讀 savedGame、moves、members。
- **預期輸出**：兩列皆 200、canAct=false、messages=[]；暫離列為 paused 且保存 in_progress，已保存勝方列為 finished、timeout、B 勝。
- **必須不變**：原局、一手棋、原席、目標前兩席最後在線時間維持。
- **預期 Red**：等待或終局快照中的 messages 有任一原訊息。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-09 兩位玩家交換訊息及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止重整後漏掉或改寫同房已確認訊息。
- **前置條件**：Fixture「雙頁空棋局」；第三個情境使用小美的獨立憑證。
- **輸入**：
  1. 由實際先手按第 1 欄落子，小明送「你好」。
  2. 小華送「<b>將軍</b>」。
  3. 重整小明原分頁；小美使用房碼嘗試進入同一房間。
- **觀測通道**：兩位原成員和小美畫面；在小明重整前後記錄同一房碼、原席、盤面、手數、回合及訊息順序。
- **預期輸出**：
  1. 兩頁皆見小明「你好」及欄 1 底格的先手棋、1 手、後手回合。
  2. 兩頁依序見小明「你好」、小華「<b>將軍</b>」，第二則可讀文字恰為原字串。
  3. 小明回到原房、原席；兩席仍顯示同一訊息序列，小美可見該房的訊息恰好 0 則。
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
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、DB-03、DB-07、DB-08、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-04、DB-05、DB-09、BE-23、BE-26、BE-27、BE-28、BE-29、FE-08 |
| FR-009 | US2 | DB-02、DB-07、BE-21、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-07、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45 |
| FR-011 | US1、US2 | BE-06、DB-06、DB-10、BE-22、FE-07 |
| FR-012 | US3 | BE-32、BE-33、BE-34、FE-09 |
| FR-013 | US2、US3 | BE-31、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-09、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-18、BE-19、BE-20、DB-02、DB-06、DB-10、BE-22、BE-30、FE-07、BE-32、BE-34、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-09、BE-17、DB-03、DB-04、DB-05、DB-08、DB-09、DB-11、DB-12、DB-13、DB-14、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-33、BE-34、BE-35、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45 |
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
| US2-2 | US2 | DB-07、BE-21、FE-07 |
| US2-3 | US2 | BE-22、FE-07 |
| US2-4 | US2 | DB-02、DB-06、DB-10、BE-30、FE-07 |
| US3-1 | US3 | BE-32、FE-09 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-10 |
| US3-3 | US3 | FE-09 |

FR-005、FR-007、FR-016 的交易、拒絕分類、席位重設及收據從 HTTP 和 Store 驗證。SC-003 的同一操作併發重送從後端配對收據與已保存棋步，前端只操作各已確認回合。FR-014 由前端核對純文字渲染。NFR-001、SC-002 的門檻以畫面渲染為終點。SC-001、SC-004 由雙頁旅程驗證跨頁一致與原分頁整體恢復；FR-017、FR-018 由前端驗證模式入口及計算樣式。

## 風險與未涵蓋

- 參考應用無法在目前目錄執行。research.md §3–4 與 OnlineTestEnvironment 宣告提供隔離資料庫、業務時鐘及重啟方式。排程在 online context 的參考宣告為每秒評估；調整時鐘不保證排程停用。正式落實測試時須證實注入時鐘及排程啟用情形。
- HTTP 期限與重播案例保留角色、授權、回應代碼、快照和同庫首讀。排程可在目標前、目標中或回應與首讀之間寫入；HTTP 首讀只證明當時已保存的值。資料庫案例以無 HTTP context 的 Store 命令和唯讀首觀測驗證所列操作與時間，但參考宣告的交易效果仍待案例實作。
- 聊天無可確認的公開 Store／Service 命令或隔離排程的 HTTP 設定。聊天回應、清單、持久狀態和不續期可驗證；命令獨立完成期限裁定的歸因待有可控制的背景執行或可證明交易先後的公開能力。
- 參考材料缺少可重現的資料存取故障注入點，無法證明每個中途失敗位置都沒有留下部分寫入；回應遺失後重送、雙寫競爭與唯讀首觀測提供已規劃的可見保護。
- BE-01 的同一回應房識別及首房成員可揭露回傳第二房或多佔首房席位。缺公開全房列舉或已知第二房碼，無法判定是否暗中多建未回傳的房。
- DB-04／05 的 members 只讀有效席。已離席 B 若被無聲改寫歷史在線時間、且未改變裁定，目前沒有公開讀取可驗。
- FE-07 以同步成功事件及等待／續局／終局畫面為依據；瀏覽器精確命中門檻和 HTTP 排程前後次序仍未證實。
- 並行案例確認可見回應與保存結果，缺少公開控制或事件可證實精確的交易先後。
- AI 的既有策略及精確拒絕訊息若未見於規格、合約或 UI 規劃，只驗模式可操作、回應分類及可理解提示。新鍵再準備的 200／409 分支未有單獨的合約映射，BE-05 核對保存的原局與首手，避免將新鍵回應格式當成必要斷言。
