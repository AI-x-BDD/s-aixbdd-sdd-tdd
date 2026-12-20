# 測試計劃：四子棋線上雙人對戰

**規格**：[spec.md](./spec.md) | **分析**：[plan.md](./plan.md)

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
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁；research.md §2、4 | `npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、準備與落子供後續故事建立對局 |
| 2 | US2 離線後在期限內續局 | US1 | 沿用原席位、同步與已確認落子 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用同房對局、有效與到期身分及續局 |

## 環境

- **資料庫**：各案例開始前啟動全新 MySQL 8.4 隔離資料庫 `connect_four_test`，以 Flyway 建置。案例內重啟保留同一資料庫及已提交資料；各列、各情境獨立重置。依 research.md §3–4。直接 Store 案例使用隔離環境的公開連線來源。若以 HTTP 建立資料，於指定時間停止該服務並等待其關閉，再用原庫執行直接 Store 操作。
- **時間**：除畫面效能量測以單調實時時計外，業務時鐘固定起點 `2026-12-13T00:00:00Z`（t=0），只按案例推進。微秒邊界以 D3 的 UTC 微秒解析度判定。參考 OnlineTestEnvironment 的固定 Clock、推進及同庫重啟。
- **先手**：固定抽籤取小明，準備案例另外固定取小華後重跑，皆由回應確認。雙頁若不能選擇先手，以實際先手／後手識別玩家並使用相同棋序。
- **身分**：小明 A、小華 B、小美 C 各用獨立分頁憑證。每次新操作使用不同客戶端 UUID，輸入中的 `o1` 等為該案例的 UUID 代號，重送同一代號。房、席、盤及收據中系統生成的識別取自相應公開回應。
- **雙頁**：本機測試服務 8194／5194，Chromium 獨立瀏覽器情境，各頁前景並可獨立隔離連線。畫面驗收使用真應用、真後端。
- **定時處理**：HTTP online context 有每秒評估的參考宣告。直接 Store 案例維持同一隔離庫、不啟動該 context、沒有其他請求；排程行為由明確評估入口另驗。直接測期限時，在目標前用 savedGame、members 確認一手、in_progress 與指定的雙席時間；接著推進 Clock、執行唯一目標，立即用 savedGame、members 首讀。這兩個方法與 moves 均依 Store 摘錄使用 SELECT。HTTP 評估案例停用其他使用者請求，首讀早於任何額外同步，排程仍可能在命令之前、處理中或回應至首讀之間提交。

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
| 已失效房碼 | 已關閉房的原號 | 小明等候房，A 以 {operationId:o2} POST Q/leave 釋出最後一席，保留原房碼 | US1 BE-08 之後 |
| 一手棋局 | A 欄 1、B 第 2 手 | 空棋局由 A POST Q/moves {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1} | US1 BE-09 之後 |
| 雙頁空棋局 | 小明、小華原頁、同房空盤 | 兩頁分別從模式選單線上雙人進房，暱稱小明建房、小華以顯示房碼加入，雙方按「準備」 | US1 FE-01 之後 |


#### DB-01 以公開 Store 建房後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功卻未保存原席。
- **前置條件**：環境「資料庫、時間、身分」。
- **輸入**：registerRoom(房 UUID 00000000-0000-4000-8000-000000000001, K7M4PX, A 席 UUID 00000000-0000-4000-8000-000000000002, 小明, A 的憑證雜湊, o1, 原輸入摘要, t=0)。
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
- **輸入**：B 送 {operationId:o4}，同時 A 重送 {operationId:o3}；B 再重送 o4。另做雙方首次 o3、o4 並發，完成後由 A 以新鍵 o5 再準備。
- **觀測通道**：HTTP 回應及 savedGame(原房)。
- **預期輸出**：首次 A 為 200、game=null、只有 A ready；B 首次及重送 200、同一收據、playing；6×7 空盤，moveCount=0、turnNumber=1、currentMemberId=firstMemberId；先手依環境選中席，保存同一 game.id。A 重送保有原收據，room 可反映交錯當下。另由全新雙席等候房並發第一次 o3、o4：兩者 200，至多一份 waiting，所有 playing 回應均指向同一原局。完成後以新鍵 o5 再準備，回應及 savedGame 仍為原空盤與先手。
- **必須不變**：原兩席與各自身分維持。
- **預期 Red**：B 重送時 game.id 或先手改變。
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
- **觀測通道**：離房回應後先 members(原房)，重送後再讀 members，最後才加入。
- **預期輸出**：離房 200，先讀恰好 A 且 ready=false；重送 200、同一收據、room=null，且重送後仍恰好 A、ready=false；C 201，原房且 game=null。
- **必須不變**：A 的席位與房碼維持。
- **預期 Red**：B 離開後 A 仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-08 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST Q/leave、POST P/join
- **意圖**：防止空房仍可透過舊房碼加入。
- **前置條件**：Fixture「小明等候房」。
- **輸入**：A POST Q/leave {operationId:o2}，C POST P/join {operationId:o3,code:原房碼,nickname:小美}；獨立空庫以合法未分配房碼 K7M4PX 重跑加入。
- **觀測通道**：離房回應後先 members(原房)，再送出加入並觀測回應。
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
- **預期輸出**：兩份 200、同一 receipt，move 為首手、欄 1、列 1、A 席色；同步前保存恰好第 1 手第 1 欄；命令快照的棋子在欄 1 列 1，moveCount=1、turnNumber=2、currentMemberId=B，B 同步亦見相同。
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
- **預期輸出**：400，拒絕第 0 欄與第 8 欄。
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
  3. 每手兩頁所見棋盤、手數與當前玩家一致；終局前輪到的一頁可選未滿欄，另一頁七欄皆停用；在 7 手時兩頁同顯示先手勝、欄 1 底起四顆同色並鎖盤。
- **必須不變**：房碼與兩個原席位維持。
- **預期 Red**：第七手後任一頁未見同一勝方或仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到保留新回合

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤回應
- **意圖**：防止較舊同房狀態使棋盤回退。
- **前置條件**：Fixture「雙頁空棋局」；擷取同房空盤的一份實際同步回應並暫留，先手按第 1 欄，先確認受測後手頁已收到且渲染更新的一手快照。
- **輸入**：把較低 revision 的原空盤回應延遲至一手回應渲染後才交給同頁。
- **觀測通道**：舊回應交付並處理後、下一次可能更新畫面的同步回應交付前，觀察棋盤、手數、回合提示與欄控制。
- **預期輸出**：收到空盤回應後仍顯示第 1 欄底格、1 手；提示為「輪到你了」，第 2 欄仍可操作。
- **必須不變**：一手後的棋盤與回合維持。
- **預期 Red**：收到舊回應後顯示空盤或 A 回合。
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
- **觀測通道**：獨立單調時計，比對各手確認與對手頁渲染出新格及新回合的時刻。
- **預期輸出**：兩手各自確認至對手頁可見新棋與新回合的延遲 ≤ 2 秒。
- **必須不變**：原房及兩席維持。
- **預期 Red**：有一手到 2 秒時對手仍未看見新棋或回合。
- **需求依據**：NFR-001、SC-002

#### FE-06 滿席與失效房碼顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止拒絕加入時不顯示對應原因。
- **前置條件**：Fixture「雙席等候房」及「已失效房碼」；使用獨立資料。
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
| OnlineRoomStore.play、leave、sync、assessRooms | D2、D3 | 明確時點下直接交易；同庫無 HTTP 排程時可驗寫入歸因 | HTTP 錯誤映射、Bearer 接線 |
| OnlineRoomStore.registerRoom、joinRoom、ready、play（原命令重播） | D1、D2、D3 | 原身分與原操作在隔離資料庫的可比對收據欄位及首次保存結果 | HTTP 原狀態碼與受限快照 |
| OnlineRoomStore.savedGame、members | D2、D3 | 立即獨立確認已提交的棋步、裁定及在線時間 | 無法自行模擬操作者或取回 HTTP 收據 |
| POST Q/moves、Q/leave、Q/sync、原成功命令 | B1、B2、B3 | 真實授權、受限快照、回應與重啟 | 定時評估可能在回應前保存相同結果 |
| 原頁離線、重整、離開 | F3、F2 | 人可看到等待／原位恢復／終局 | 操作交易歸因 |

候選依 research.md §2–4、OpenAPI 各 operationId 與 Store 的讀取摘錄。前端送實際 HTTP 且有輪詢，保留畫面與真授權；Service 的 create、join、ready、play、leave、sync 接受 Authorization，缺可確認的獨立接線及交易證據；採同庫獨立 Store 的 registerRoom、joinRoom、ready、play、leave、sync 比對具名角色、原身分、原指令與提交結果。assessRooms 只對應定時工作，不代替席位請求。Domain evaluate／checkIn／play／resign／finish 缺憑證、原收據與提交；Store createRoom／addMember／createGame／addMove 缺目標操作的收據或資格效果。savedGame／members／moves 只讀，POST sync 會裁定且可能更新時間。直接 Store 不能證明 HTTP 狀態映射或受限快照。

#### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 對手在線窗口 | A 最後 t=0；B 最後 t=26 | 一手棋局，B 以空 body POST Q/sync，先在 t=4、8、12、16、20、24，再在 t=26；A 不同步。保留原一手 | US1 BE-09 之後 |
| 對手暫離窗口 | A 最後 t=0；B 最後 t=4 | 一手棋局，B 在 t=4 POST Q/sync 空 body，其後雙方無同步 | US1 BE-09 之後 |
| 到期 A 原回合 | B 首手落第 1 欄，A 第 2 手；A=t=0、B=t=26 | 雙席等候房，以先手控制固定 B，依空棋局建立步驟準備；B t=0 送 {operationId:o5,gameId:原局,turnNumber:1,columnNumber:1}，後續依對手在線窗口由 B 同步 | US1 BE-09 之後 |
| 加入者到期窗口 | B=t=0、A=t=26 或 t=4；B 的原加入收據 | 雙席等候房保留 B 的原加入回應，固定 B 先手，準備及首手同「到期 A 原回合」。只由 A 按對應窗口時刻同步，B 不再同步 | US1 BE-09 之後 |

直接 Store 的原房、原席、原棋局由公開回應取得。先前成功命令以環境所列原席憑證和相同 operationId、同一目標及同一輸入的摘要重現，依 D1；以公開回應所能比對的收據欄位和保存結果為準。


#### DB-02 直接定時評估保存期限當時的勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止停機跨兩席期限後把已生效逾時勝利改判作廢。
- **前置條件**：Fixture「對手在線窗口」；B 最後同步後停止 HTTP，依環境「定時處理」首讀。
- **輸入**：A=t=0、B=t=26，以 t=30 及 t=57 的 Clock 分別呼叫 assessRooms；各列獨立重置。
- **觀測通道**：評估完成後先 savedGame(原房)，再 members(原房)。
- **預期輸出**：兩列首次讀取均為 timeout、勝方 B。B 在 A 到期時距最近確認 4 秒。
- **必須不變**：各組原棋步及雙席各自原最後在線。
- **預期 Red**：t=57 把 t=30 已生效的 B 勝改為 void，或第一次讀取仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-03 直接落子拒絕仍保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止到期落子拒絕回滾應先保存的逾時勝負。
- **前置條件**：Fixture「對手在線窗口」；B 為當前玩家，依環境「定時處理」停止 HTTP 並確認目標前未有裁定。
- **輸入**：於 t=30 呼叫 play(原房, B 的 tokenHash, o6, 合法輸入摘要, 原局, 2, 2, t=30)。
- **觀測通道**：操作回傳或拒絕後，不開 HTTP，先讀 savedGame(原房) 再讀 members(原房)。
- **預期輸出**：B 未落子；首次唯讀即得 timeout、勝方 B。
- **必須不變**：原一手與 A=t=0、B=t=26 的最後在線維持。
- **預期 Red**：拒絕但首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-04 直接離開保留先前生效逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止在線對手主動離開覆寫已生效逾時勝負。
- **前置條件**：Fixture「對手在線窗口」；t=26 後依環境「定時處理」停止 HTTP，首讀確認原棋步及未終局。
- **輸入**：B 在 t=30 用原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：回傳後先讀 savedGame，再讀 members。
- **預期輸出**：保留 timeout、勝方 B；B 釋出席位。
- **必須不變**：既有一手維持，A 的最後在線維持 t=0。
- **預期 Red**：B 已釋位但首讀仍 in_progress，或保存 resignation、勝方 A。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-05 直接離開觸發暫離對手認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍可重連的暫離席位直接離房被錯當返回而獲勝。
- **前置條件**：Fixture「對手暫離窗口」；t=4 後依環境「定時處理」停止 HTTP，確認原棋步、未終局與兩席最後在線。
- **輸入**：B 在 t=33 以原房、其 tokenHash、o6、原輸入摘要及 Clock 呼叫 leave。
- **觀測通道**：操作後首讀 savedGame，再讀 members。
- **預期輸出**：保存 resignation、勝方已到期的 A，B 釋位，A 最後在線 t=0。
- **必須不變**：一手棋步維持。
- **預期 Red**：保存 timeout 且 B 勝，或仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-06 直接同步只刷新可返回席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止已到期席位同步重設在線期限。
- **前置條件**：Fixture「對手暫離窗口」及「對手在線窗口」，各列依環境「定時處理」停止 HTTP 並確認目標前未終局。
- **輸入**：以原 A 的 tokenHash 對原房呼叫 sync。暫離窗口分別使用 t=30、t=34；在線窗口使用 t=30。各列獨立。
- **觀測通道**：回傳後先 members 和 savedGame。
- **預期輸出**：暫離窗口 t=30 保存 in_progress、無勝方；t=34 保存 void、無勝方。在線窗口 t=30 保存 timeout、勝方 B。
- **必須不變**：三列 A 最後在線均 t=0，各列 B 原時間及原一手維持。
- **預期 Red**：A 同步令 A 最後在線更新，或回覆已裁定但同庫仍保存 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-07 到期當前席落子遭拒仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止當前席到期後被拒的落子漏存裁定。
- **前置條件**：Fixture「到期 A 原回合」；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：play(原房, A 的 tokenHash, o6, 合法輸入摘要, 原局, 2, 2, t=30)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。
- **預期輸出**：未落子；timeout、B 勝。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：落子拒絕但仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-016

#### DB-08 跨 5 秒門檻的落子交易

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止暫離生效後仍同意當前席落子。
- **前置條件**：Fixture「對手暫離窗口」；B 最後 t=4、第 2 手；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：B 呼叫 play(原房, B 的 tokenHash, o6, 合法輸入摘要, 原局, 2, 2, 該時點)，分別使用 t=4.999999、t=5、t=5.000001。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。
- **預期輸出**：首列保存第 2 手第 2 欄；後兩列拒絕且仍只有第 1 手。
- **必須不變**：原首手、in_progress、兩席及最後在線維持。
- **預期 Red**：t=5 首讀已保存第 2 手。
- **需求依據**：FR-005、FR-009、FR-010

#### DB-09 到期離房遭拒的保存結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止到期者因送出離房改寫裁定或釋位。
- **前置條件**：Fixture「對手在線窗口」及「對手暫離窗口」，各自重置；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：在 t=30 呼叫 leave(原房, A 的 tokenHash, o6, 離房輸入摘要, t=30 的 Clock)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。
- **預期輸出**：兩列皆未離席；在線窗口保存 timeout／B 勝，暫離窗口保存 in_progress／無勝方。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：拒絕但 A 消失，或在線窗口首讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 暫離未到期席同步提交逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止有資格的對手真正返回時漏存到期勝負。
- **前置條件**：Fixture「對手暫離窗口」；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：t=33 以 sync(原房, B 的 tokenHash, t=33 的 Clock) 返回。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。
- **預期輸出**：原 B 席，B 最後在線 t=33，保存 timeout、B 勝。
- **必須不變**：原一手、兩席及 A 最後在線 t=0 維持。
- **預期 Red**：回傳已終局，首讀仍 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-11 到期建房重播仍提交相應裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom、savedGame、members
- **意圖**：防止重取建房收據時跳過應保存的逾時裁定。
- **前置條件**：Fixture「對手在線窗口／對手暫離窗口」各做在線與暫離兩窗口，保留 A 的原成功回應；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：registerRoom(原房、原房碼、原 A 席、小明、A 的 tokenHash、o1、原建房摘要、t=30)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。比對回傳中與原成功收據對應的公開欄位。
- **預期輸出**：可比對的收據欄位與原值相同；在線案首次讀取為 timeout、B 勝，暫離案為 in_progress、無勝方。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：原收據仍正確但在線案首讀為 in_progress，或暫離案沒有等待。
- **需求依據**：FR-010、FR-016

#### DB-12 到期加入重播仍提交相應裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.joinRoom、savedGame、members
- **意圖**：防止重取加入收據時跳過應保存的逾時裁定。
- **前置條件**：Fixture「加入者到期窗口」各做在線與暫離兩窗口，保留 B 的原成功回應；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：joinRoom(原房碼、原 B 席、小華、B 的 tokenHash、o2、原加入摘要、t=30)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。比對回傳中與原成功收據對應的公開欄位。
- **預期輸出**：可比對的收據欄位與原值相同；在線案首次讀取為 timeout、A 勝，暫離案為 in_progress、無勝方。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：原收據仍正確但在線案首讀為 in_progress，或暫離案沒有等待。
- **需求依據**：FR-010、FR-016

#### DB-13 到期準備重播仍提交相應裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready、savedGame、members
- **意圖**：防止重取準備收據時跳過應保存的逾時裁定。
- **前置條件**：Fixture「對手在線窗口／對手暫離窗口」各做在線與暫離兩窗口，保留 A 的原成功回應；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：ready(原房、A 的 tokenHash、o3、原準備摘要、t=30、固定先手來源 A)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。比對回傳中與原成功收據對應的公開欄位。
- **預期輸出**：可比對的收據欄位與原值相同；在線案首次讀取為 timeout、B 勝，暫離案為 in_progress、無勝方。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：原收據仍正確但在線案首讀為 in_progress，或暫離案沒有等待。
- **需求依據**：FR-010、FR-016

#### DB-14 到期落子重播仍提交相應裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止重取落子收據時跳過應保存的逾時裁定。
- **前置條件**：Fixture「對手在線窗口／對手暫離窗口」各做在線與暫離兩窗口，保留 A 的原成功回應；依環境「定時處理」停止服務並確認未有裁定。
- **輸入**：play(原房、A 的 tokenHash、o5、原首手摘要、原局、1、1、t=30)。
- **觀測通道**：在操作回傳或拒絕後立即讀 savedGame(原房)，再讀 members(原房)，不啟動 HTTP。比對回傳中與原成功收據對應的公開欄位。
- **預期輸出**：可比對的收據欄位與原值相同；在線案首次讀取為 timeout、B 勝，暫離案為 in_progress、無勝方。
- **必須不變**：原已確認一手、原席及兩席最後在線維持。
- **預期 Red**：原收據仍正確但在線案首讀為 in_progress，或暫離案沒有等待。
- **需求依據**：FR-010、FR-016

#### DB-15 定時評估兩席都到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止對手仍有重連期限時提前作廢。
- **前置條件**：Fixture「對手暫離窗口」；停服務並依環境「定時處理」確定一手與兩席時間。
- **輸入**：A=t=0、B=t=4，以 t=30、t=33.999999、t=34 的 Clock 分別呼叫 assessRooms；各列獨立。
- **觀測通道**：評估完成後以 savedGame(原房)、members(原房) 首讀。
- **預期輸出**：前兩列 in_progress、無勝方；t=34 為 void、無勝方。
- **必須不變**：原一手、原雙席及最後在線維持。
- **預期 Red**：t=33.999999 已作廢，或 t=34 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 先到期時依對手的暫離門檻裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止裁定把已暫離的對手當成在線。
- **前置條件**：Fixture「對手在線窗口」；將 B 最後一次同步改為 t=25 或 t=25.000001，完成後停服務並依環境「定時處理」首讀。
- **輸入**：以 t=30 的 Clock 呼叫 assessRooms，各列獨立。
- **觀測通道**：評估完成後以 savedGame(原房)、members(原房) 首讀。
- **預期輸出**：B=t=25 距最後在線恰 5 秒，保存 in_progress、無勝方；B=t=25.000001 保存 timeout、B 勝。
- **必須不變**：原一手、原雙席及最後在線維持。
- **預期 Red**：把相隔恰 5 秒的 B 判勝，或未滿 5 秒仍未保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 5 秒門檻拒絕仍在線對手的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／POST Q/moves、POST Q/sync
- **意圖**：防止在暫離生效後仍接受當前玩家落子。
- **前置條件**：Fixture「一手棋局」；B 在 t=4 同步，A 從 t=0 起不再同步。
- **輸入**：B 以 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2} 分別在 t=4.999999、5、5.000001 獨立送出。
- **觀測通道**：落子 HTTP、首讀 savedGame、members，必要時再由 B 同步看 paused。
- **預期輸出**：前一案 200、有第 2 手；後兩案 409 GAME_PAUSED、僅一手、B 同步見 paused；落子不更新 B 最後在線 t=4。
- **必須不變**：第 1 手與未終局的結果維持。
- **預期 Red**：t=5 仍 200 且保存第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-22 29.999999 秒原憑證同庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync
- **意圖**：防止重啟消失已確認棋步或原席。
- **前置條件**：Fixture「對手在線窗口」；在 t=26 停止 HTTP，用原資料庫啟動新服務。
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
- **觀測通道**：首次離房後立即 savedGame、members；重送後再讀兩者，最後才由 B 同步。
- **預期輸出**：首次及重送皆 200、同一收據；重送 room=null。兩次首讀皆 resignation、B 勝，有效席恰好 B；B 同步 finished、無下一手。
- **必須不變**：棋步與手數維持一手。
- **預期 Red**：離房成功後仍 in_progress，或 B 看不到自己獲勝。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-24 到期席位拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST Q/moves
- **意圖**：防止以不合資格的操作改動棋局。
- **前置條件**：Fixture「到期 A 原回合」，A 原可合法下第 2 手。
- **輸入**：A 在 t=30 送 {operationId:o6,gameId:原局,turnNumber:2,columnNumber:2}。
- **觀測通道**：HTTP 回應後先 savedGame(原房) 再 members(原房)，期間無其他使用者請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、勝方 B。原成員未離席，lastSeenAt 不更新。
- **必須不變**：保存的一手棋維持。
- **預期 Red**：403 RECONNECT_EXPIRED 已回覆，但首讀仍 in_progress、A 被釋位或棋步增加。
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
- **預期 Red**：409 GAME_FINISHED 已回覆，但首讀尚未保存 timeout／B 勝或棋步增加。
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
- **預期 Red**：403 RECONNECT_EXPIRED 已回覆，但首讀仍 in_progress 或 A 被釋位。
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
- **預期 Red**：已釋位但首讀仍 in_progress 或結果成為 resignation／A 勝。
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
- **預期 Red**：已釋位但首讀為 timeout／B 勝，或仍 in_progress。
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
- **預期 Red**：403 RECONNECT_EXPIRED 已回覆，但 A 失去有效席或首讀提前出現終局。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-30 到期者只讀等待與後續裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST Q/sync
- **意圖**：防止到期同步超出當時可讀、可續期的結果。
- **前置條件**：Fixture「對手暫離窗口」。
- **輸入**：A 在 t=30 以空 body 同步；獨立執行 1：B 在 t=33 同步。獨立執行 2：B 不回，A 在 t=34 再同步。
- **觀測通道**：每次 HTTP 後首讀 savedGame、members。
- **預期輸出**：A t=30 為 200、paused、canAct=false、A expired，保存 in_progress。執行 1 得 finished、timeout、B 勝，B 最後在線 t=33。執行 2 得 finished、void、無勝方，兩席最後在線仍 t=0、t=4。
- **必須不變**：原一手及到期 A 的最後在線維持。
- **預期 Red**：A t=30 首讀更新 A 時間或提前出現終局；後續 B 返回仍未保存 B 勝，或第二席到期後仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### BE-31 到期原成功命令重取收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／HTTP 原命令重送
- **意圖**：防止到期攔截吞掉本人原成功收據。
- **前置條件**：Fixture「對手在線窗口」「對手暫離窗口」，保存 A 建房、準備及首手完整回應；加入的獨立兩列用「加入者到期窗口」，保留 B 加入完整回應。
- **輸入**：t=30，由到期原操作者以原憑證、原路由與原資料分次重送建立、加入、準備、落子；各列獨立重置。
- **觀測通道**：原始與重送 HTTP；回應後首讀 savedGame、members，不先發同步。
- **預期輸出**：HTTP 與 receipt 等於原成功結果（建房／加入 201，準備／落子 200）；room.canAct=false、messages=[]；在線窗口 room.status=finished、timeout 勝方為未過期的在線席；暫離窗口 room.status=paused、保存 in_progress。
- **必須不變**：原一手、兩席最後在線及原收據維持。
- **預期 Red**：送回到期錯誤、帶回可操作快照、增加棋步或重設時間。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-07 一手後原頁離線續局及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／原頁、斷線與重整
- **意圖**：防止玩家重整後回不到原座位並遺失最後棋步。
- **前置條件**：Fixture「雙頁空棋局」；兩個獨立情境各自重建。環境「時間」，以成功同步請求及已保存的最後在線作為斷線及時間推進基準。
- **輸入**：
  1. 先手落第 1 欄並確認，隔離先手分頁連線，在兩頁最後在線基準上推進到先手恰滿 5 秒；另一頁維持在線。
  2. 情境一在先手滿 29 秒重開連線並重整原分頁；情境二保持隔離直到先手滿 30 秒。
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

#### FE-11 較晚到的其他房間快照不得覆蓋新房

- **類型**：TDD Slice
- **介面／seam**：F1、F2／房間與棋盤同步回應
- **意圖**：防止舊房的回應在新房建立後覆蓋畫面。
- **前置條件**：Fixture「雙頁空棋局」；截留小明頁的一份舊房已確認同步回應。
- **輸入**：小明確認離開原房，從「線上雙人」用暱稱「小明新房」建立新房；看見新房碼後交付舊房同步回應。
- **觀測通道**：舊回應交付後、任何新房更新到達前，讀新房畫面。
- **預期輸出**：仍顯示新房碼、小明新房及「等待朋友加入」；不出現原局棋盤。
- **必須不變**：新房原席及房碼維持。
- **預期 Red**：畫面改回舊房碼或出現舊房棋盤。
- **需求依據**：FR-004

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST、GET Q/messages | B4、D4 | 讀寫權、字數、序號、重送、持久恢復；GET 依 OpenAPI listMessages 不確認在線 | 排程參與時不能單獨歸因 POST 的裁定保存；缺少公開聊天 Store 宣告 |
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
- **輸入**：A 以 {operationId:o6,messageText:你好} 和 B 以 {operationId:o7,messageText:收到} 依序 POST，停 HTTP 並用同庫重啟，A、B GET，然後 A 同步。
- **觀測通道**：每次發訊 HTTP；首讀 savedGame、members；同庫重啟後 A 與 B 各 GET 清單，再由 A POST Q/sync 空 body，對照保存棋步及原席。
- **預期輸出**：兩次送出 200；兩份清單恰好序號 1 小明「你好」、序號 2 小華「收到」，senderMemberId 各等於原席。重啟後 A 同步的房、席、原局與發訊快照相符，moveCount=1，第 1 欄底格為 A，currentMemberId=B。
- **必須不變**：棋步、結果與原席維持；回合仍屬 B。
- **預期 Red**：重啟後清單遺失、逆序或作者錯位。
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-33 同一訊息併發重送一次保存

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／POST、GET Q/messages
- **意圖**：防止相同操作被存兩筆。
- **前置條件**：Fixture「兩則訊息的一手棋局」；兩列獨立資料。
- **輸入**：第一列 A 並發送出兩份此前未用的 {operationId:o8,messageText:新訊息}；第二列 B 同時重送兩份已成功的 {operationId:o7,messageText:收到}。
- **觀測通道**：兩次 HTTP、B 先 GET 清單、再 savedGame。
- **預期輸出**：兩列均兩份 200、同列收據相同；新鍵列清單在原兩則後恰多序號 3「新訊息」，舊鍵列收據等於原成功且清單恰為原兩則。
- **必須不變**：棋步與結果維持。
- **預期 Red**：新鍵列保存兩次「新訊息」，或舊鍵列再保存一次「收到」。
- **需求依據**：FR-012、FR-016

#### BE-34 並行新訊息配置不同次序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET Q/messages
- **意圖**：防止並行合法新訊息相互覆蓋。
- **前置條件**：Fixture「兩則訊息的一手棋局」。
- **輸入**：A 送 {operationId:o8,messageText:左}，B 同時送 {operationId:o9,messageText:右}。
- **觀測通道**：兩份 HTTP，A 與 B 各 GET；首讀 savedGame，回合由既有棋步核對。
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
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：403 RECONNECT_EXPIRED 已回覆，首讀仍 in_progress 或清單新增「太遲」。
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
- **預期 Red**：發訊成功並保存「已到期」，但回應仍 playing，或首讀仍 in_progress。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-40 仍有期限的暫離席發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST Q/messages
- **意圖**：防止將暫離席的發訊誤計為同步。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 送 POST Q/messages，{operationId:o8,messageText:仍在等待}。
- **觀測通道**：命令 HTTP，立即 savedGame 及 members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：200、room.status=paused；保存 in_progress、勝方 null。清單加一筆 B「仍在等待」。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：發訊成功卻將 B 最後在線更新成 t=33，或把等待改判 B 逾時勝。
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
- **預期 Red**：回原收據但 room.messages 帶原聊天，清單多一筆，或首讀仍 in_progress。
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
- **預期 Red**：回原收據但 room 帶有原聊天、A 變可操作、首讀出現終局或清單多一筆。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-43 到期後拒讀聊天清單

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／GET Q/messages
- **意圖**：防止到期者仍讀到房內對話。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 送 GET Q/messages，無 body。
- **觀測通道**：GET 前後讀 savedGame、members，期間無其他使用者請求；再由未到期 B GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原訊息；保存棋局仍 in_progress、無勝方。清單仍兩筆。
- **必須不變**：已確認的一手、兩席各自原 lastSeenAt 及兩筆既有聊天的內容與序號維持。
- **預期 Red**：403 回應含原訊息，或 GET 後 A 的最後在線從 t=0 變成 t=30。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-44 對手仍暫離時拒絕到期者新發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST Q/messages、savedGame、members、GET Q/messages
- **意圖**：防止到期者在等待期間仍能發新訊息。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：A 在 t=30 POST Q/messages {operationId:o8,messageText:太遲}。
- **觀測通道**：HTTP、首讀 savedGame、members，再由 B GET Q/messages。
- **預期輸出**：403 RECONNECT_EXPIRED，保存 in_progress、無勝方，清單恰好原兩筆。
- **必須不變**：一手、兩席時間與原清單維持。
- **預期 Red**：拒絕後清單仍新增「太遲」，或等待被改為終局。
- **需求依據**：FR-010、FR-013

#### BE-45 暫離發訊後仍依原期限到期

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D3／POST Q/messages、members、POST Q/sync
- **意圖**：防止未到期發訊延後原重連期限。
- **前置條件**：Fixture「對手暫離窗口含訊息」。
- **輸入**：B 在 t=33 POST Q/messages {operationId:o8,messageText:仍在等待}，期間無同步；在 t=34 由 B POST Q/sync 空 body。
- **觀測通道**：發訊後首讀 members；再讀 t=34 同步回應及 savedGame。
- **預期輸出**：發訊 200，首讀 B 仍 t=4；同步 200、finished、canAct=false、messages=[]，保存 void、無勝方。
- **必須不變**：原一手、A 最後在線及 B=t=4 維持。
- **預期 Red**：B 最後在線變成 t=33，或 t=34 仍未作廢。
- **需求依據**：FR-010、FR-013

#### BE-46 有資格讀清單不更新期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET Q/messages、members、savedGame
- **意圖**：防止唯讀聊天清單把未到期席位算作返回。
- **前置條件**：Fixture「對手暫離窗口含訊息」，B 最後在線 t=4。
- **輸入**：B 在 t=33 GET Q/messages，無 body。
- **觀測通道**：HTTP，GET 前後 savedGame、members。
- **預期輸出**：200，清單恰好原兩筆；保存仍 in_progress、無勝方。
- **必須不變**：雙席最後在線與已確認棋步維持。
- **預期 Red**：GET 後 B 的最後在線變為 t=33。
- **需求依據**：FR-010、FR-012

#### BE-47 到期同步快照不含原聊天

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST Q/sync、savedGame、members
- **意圖**：防止到期原頁透過同步取得聊天內容。
- **前置條件**：Fixture「對手暫離窗口含訊息」，以及獨立的「對手在線窗口含訊息」。在線列先在 t=30 由 B 同步並確認已保存 B 逾時勝。
- **輸入**：各在 t=30 由 A POST Q/sync 空 body。
- **觀測通道**：HTTP，隨即 savedGame 和 members。
- **預期輸出**：兩者 200、canAct=false、messages=[]；暫離列 paused、in_progress；已裁定列 finished、timeout、B 勝。
- **必須不變**：原一手、A 最後在線 t=0 及各列同步前的 B 在線時間、棋局與結果維持。
- **預期 Red**：任一快照返回舊聊天或允許到期席操作。
- **需求依據**：FR-010、FR-013、FR-016

#### FE-09 兩位玩家交換訊息及原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天與原頁
- **意圖**：防止重整後漏掉或改寫同房已確認訊息。
- **前置條件**：Fixture「雙頁空棋局」；第三個情境使用小美的獨立憑證；以下以實際先手與後手稱呼兩位。
- **輸入**：
  1. 先手在第 1 欄下一手，然後送「你好」。
  2. 後手送「<b>將軍</b>」。
  3. 重整先手原分頁；小美使用房碼嘗試進入同一房間。
- **觀測通道**：兩位原成員畫面與小美畫面，對照棋盤及回合。
- **預期輸出**：
  1. 兩頁皆見先手暱稱及「你好」。
  2. 兩頁依序見先手「你好」、後手「<b>將軍</b>」，第二則可讀文字恰為原字串。
  3. 先手仍見原房碼、原席、同一序列、第 1 欄底格一顆棋、手數 1 及後手回合；小美可見該房的訊息恰好 0 則。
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
| FR-004 | US1、US2 | BE-06、BE-09、FE-01、FE-02、FE-11 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、DB-03、DB-07、DB-08、BE-21、BE-24、BE-25 |
| FR-006 | US1 | BE-18、BE-19、BE-20、FE-01 |
| FR-007 | US1 | BE-07、BE-08 |
| FR-008 | US2 | DB-04、DB-05、DB-09、BE-23、BE-26、BE-27、BE-28、BE-29、FE-08 |
| FR-009 | US2 | DB-08、BE-21、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-21、BE-22、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-07、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US1、US2 | BE-06、DB-06、DB-10、BE-22、FE-07 |
| FR-012 | US3 | BE-32、BE-33、BE-34、BE-46、FE-09 |
| FR-013 | US2、US3 | BE-31、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-47、FE-09、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-18、BE-19、BE-20、DB-02、DB-06、DB-10、DB-15、DB-16、BE-22、BE-30、FE-07、BE-32、BE-34、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-07、BE-09、BE-17、DB-03、DB-04、DB-05、DB-07、DB-09、DB-11、DB-12、DB-13、DB-14、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-31、BE-33、BE-34、BE-35、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-47 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-09 |
| SC-004 | US3 | BE-32、FE-09 |
| SC-005 | US3 | BE-32、BE-35、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-02、BE-08、FE-06 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-09、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-16 |
| US1-6 | US1 | BE-18、BE-19、BE-20、FE-01 |
| US1-7 | US1 | BE-07、BE-08 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-23、FE-08 |
| US2-2 | US2 | BE-21、FE-07 |
| US2-3 | US2 | BE-22、FE-07 |
| US2-4 | US2 | DB-02、DB-06、DB-10、DB-15、DB-16、BE-30、FE-07 |
| US3-1 | US3 | BE-32、FE-09 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-10 |
| US3-3 | US3 | FE-09 |

僅後端的 FR-007、FR-016、SC-003 由離席後的席位與準備、操作收據及併發提交判定。畫面可見的房碼、提示、棋局與輪替由對應前端案例觀察。NFR-001、SC-002 只由前端執行，因門檻以畫面渲染為終點。FR-017、FR-018 屬模式入口及計算樣式，由前端驗證。

## 風險與未涵蓋

- BE-01 由同房、同席與原收據辨識對外重複建房。若錯誤另外保存未回傳的房間，缺可確認的公開全房列舉或房碼，無法由原房首讀排除。
- DB-04、DB-05 離席後的 members 僅返回有效席。結果與勝方能辨識會改判的錯誤返回，已離席者歷史時間的獨立讀取缺公開入口。
- FE-07 的畫面保護為斷線等待、原位返回與可見終局。精確時間門檻由直接 Store 與 HTTP 案核對，須能對應成功同步事件與業務時鐘才可主張雙頁精確命中。FE-02、FE-11 的晚到回應需以交付時序證明，單憑最後畫面可能被新輪詢修復。

- 參考應用無法在目前目錄執行。research.md §3–4 與 OnlineTestEnvironment 宣告提供隔離資料庫、業務時鐘及重啟方式。排程在 online context 的參考宣告為每秒評估；調整時鐘不保證排程停用。正式落實測試時須證實注入時鐘及排程啟用情形。
- HTTP 期限與重播案例保留角色、授權、回應代碼、快照和同庫首讀。當排程已先寫入，回應前可見的結果不能證明是哪個 HTTP 命令負責寫入。資料庫案例以無 HTTP context 的 Store 命令和唯讀首觀測驗證所列操作與時間，但參考宣告的交易效果仍待案例實作。
- 聊天無可確認的公開 Store／Service 命令或隔離排程的 HTTP 設定。聊天回應、清單、持久狀態和不續期可驗證；命令獨立完成期限裁定的歸因待有可控制的背景執行或可證明交易先後的公開能力。
- 參考材料缺少可重現的資料存取故障注入點，無法證明每個中途失敗位置都沒有留下部分寫入；回應遺失後重送、雙寫競爭與唯讀首觀測提供已規劃的可見保護。
- BE-14 的越界欄同時不符合 PlayMove 的輸入範圍；400 可斷言，合約未指定格式驗證與欄位驗證同時適用時的錯誤分類優先序。AI 的既有策略及精確拒絕訊息若未見於規格、合約或 UI 規劃，只驗模式可操作、回應分類及可理解提示。
