# 測試計劃：四子棋線上雙人對戰

**Spec**: [spec.md](project/specs/001-connect-four-online/spec.md) | **Plan**: [plan.md](project/specs/001-connect-four-online/plan.md)
**依據**: 同目錄的 techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。

## 測試範疇

- **納入**：房間、棋局、重連、聊天、操作收據、持久化及既有模式入口，含 NFR-001。
- **不納入**：公開配對、會員、排行榜、對戰技能、線上再戰、單方重開、跨裝置接管與歷史對局清單，依 spec Out of Scope。FR、NFR、SC 全數納入。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

## 測試組

| 測試組 | 介面 | 測試層級 | 測試命令 |
| ------ | ---- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium，前端協調由 Node test runner 驗證 | `npm --prefix connect-four/frontend run test:e2e`；協調狀態 `npm --prefix connect-four/frontend test` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供入房、開局、棋步與基礎同步 |
| 2 | US2 離線後在期限內續局 | US1 | 需要已確認棋步與原席位 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 聊天必須維持棋局，並遵守到期及重播限制 |

## 環境

- **資料庫**：每個案例及資料列使用全新隔離 MySQL 8.4 InnoDB `connect_four_test`，執行 Flyway。重啟案例在案例內保留同一資料庫。依 research.md §3–4 的參考環境。
- **時間**：以 T=2026-12-13T00:00:00Z 為起點，非門檻後端案例固定 T。期限案例按案例前進業務時鐘；不以牆鐘等待期限。量測案例使用連續單調計時。
- **亂數**：規則案例指定小明先手。HTTP 案例用可控首手來源選小明，並從開局回應擷取實際 ID 和座位。瀏覽器旅程從畫面確認先手，欄序按先後手。
- **身分**：小明、小華、小美各自生成獨立高熵憑證。所有已授權 HTTP 請求送自己的 Bearer。資料邊界使用各自雜湊。瀏覽器以獨立 Chromium BrowserContext 開首頁。
- **請求**：每案的新操作依輸入順序使用 UUID `00000000-0000-4000-8000-000000000001` 起的連號值，重播沿用原請求的 `operationId`。文字中的房、棋局、成員識別和房碼取建立回應。Store 測試的請求摘要取對應動作、目標與輸入的標準化摘要。
- **隔離**：後端 HTTP 案例不開瀏覽器輪詢；除明列並行或重連外，凍結同房其他請求。獨立 Store 案共用原房的 MySQL 資料庫。以已驗證的 HTTP 建好前提後停止 HTTP context，首讀確認基準未被寫入，再推進業務時鐘，只呼叫目標 Store 命令及另連線唯讀。依 research.md §3–4 及參考 OnlineTestEnvironment，容器於 HTTP 前啟動，獨立 Store 使用同一連線來源。online profile 有每秒排程宣告。HTTP 案如無法排除排程或證明寫入者，首讀只驗該時點的保存結果。
- **本機雙頁**：前端 5194、後端 8194，兩前景頁均連線且不加網路延遲。依 research.md §2。

- **期限首讀**：目標命令完成後，任何其他業務操作前，以 savedGame 核對結果、勝方及棋步，以 members 核對有效席與最後在線，必要時以 moves 核對順序。依 research.md §3 的 SELECT 摘錄。GET messages 供仍有權者唯讀查清單，依 OpenAPI 不更新棋局或在線。同步會評估裁定及為合資格操作者續期。

## Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 原席等候 | 小明一席 | 小明 POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華 | 原席等候，小華 POST /api/online/rooms/join，code=原房碼，nickname=小華 | US1 BE-03 之後 |
| 空盤 | 小明先手 | 雙席等候，兩席依序 POST /api/online/rooms/{roomId}/ready | US1 BE-05 之後 |
| 一手盤 | 欄 1 底列小明一子，輪小華第 2 手 | 空盤，小明 POST /api/online/rooms/{roomId}/moves，turnNumber=1、columnNumber=1、gameId=空盤棋局 | US1 BE-06 之後 |
| 錯開期限 | 小明 T、小華 T+10 秒，輪小華 | 一手盤，T+10 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-14 之後 |
| 對手在線 | 小明 T、小華 T+29 秒，輪小華 | 一手盤，T+29 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-14 之後 |
| 六手直線盤 | 已確認六手，輪小明 | 空盤，交替下欄 1、2、1、2、1、2 | US1 BE-06 之後 |
| 首則訊息 | 小明說「你好」，輪小華 | 一手盤，小明 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-28 之後 |

## 測試案例

比對方式

- 「等於」「相同」「不變」指對應值深度相等，包含棋盤各格、訊息欄位和順序。比對持久資料時以首個公開唯讀結果為準。終局鎖盤指七個欄控制均停用。
- 「只有」「恰好」比較數量及列明的完整集合，明示順序時逐項比較。「含」指指定值存在，未指定欄位可有其他內容。「空」依型別為 null、空清單或空盤全部 null。
- 棋步欄從左 1 起，列從底 1 起。快照盤面由頂列往底列比較，第一手由先手下，逐手交替。欄序的第 n 項使用 turnNumber=n。
- 「新命令」使用新操作 ID；相同請求重送比較原狀態及 receipt，room 依本次可見狀態斷言。所有狀態碼和欄位依 OpenAPI，畫面原文依 ui/plan.md §4–5。

### US1 與朋友從建房玩到終局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| OnlineRoomStore.createRoom、members、savedGame、moves | D1、D2 | 原席、手數、棋步及保存裁定 | HTTP 認證與畫面；唯讀入口無法執行業務命令 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1、D1 | 准入、併發、重播與僅開一局 | 瀏覽器提示 |
| POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B2、B3、D2 | 行棋、同步與等候離開狀態 | 過時畫面回應是否被忽略 |
| 模式選單、等候、棋盤與結果 | F1、F2 | 雙頁流程、欄控制、舊快照、既有模式和外觀 | 資料保存的確切時點 |

Store 公開方法依 research.md §3，首次可用於 DB-01。B1、B2、B3 與畫面由本節對應案例首次驗證。

#### DB-01 建房後讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.createRoom、members
- **意圖**：防止成功建房卻未保存創建者席位
- **前置條件**：環境「資料庫」「時間」「身分」
- **輸入**：以房 ID 10000000-0000-4000-8000-000000000001、成員 ID 20000000-0000-4000-8000-000000000001、房碼 K7M4PX、小明憑證雜湊與 T 呼叫 createRoom
- **觀測通道**：另連線 members(房 ID)
- **預期輸出**：恰有小明一席，ID 等於輸入成員 ID，ready=false，lastSeenAt=T
- **必須不變**：無，起初為空庫
- **預期 Red**：members 回空清單
- **需求依據**：FR-001、FR-015

#### BE-01 建房重播

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房回應遺失後重試另建房間
- **前置條件**：環境「資料庫」「請求」
- **輸入**：小明送 nickname=小明，同一 operationId 再送同一內容
- **觀測通道**：兩次成功回應、重播後首次 members(原房 ID)
- **預期輸出**：前兩次皆 201 且 receipt、room.id、code、youMemberId 分別相同，首次只讀到原小明一席
- **必須不變**：重送前的原席位和房碼
- **預期 Red**：第二次 201 回另一個房 ID
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 原操作識別不得改輸入

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms、OnlineRoomStore.members
- **意圖**：防止已確認的建房操作識別被不同內容使用
- **前置條件**：Fixture「原席等候」
- **輸入**：小明使用原憑證及建立操作 ID 改送 nickname=小華
- **觀測通道**：回應及首次 members(原房 ID)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原房只有小明一席
- **預期 Red**：取得新建房或原操作的成功收據
- **需求依據**：FR-016

#### BE-03 競爭最後座位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止兩人搶同一座位都獲准
- **前置條件**：Fixture「原席等候」
- **輸入**：小華、小美各用自己暱稱及 code=原房碼同時送出，再由成功方重送
- **觀測通道**：兩個競爭回應後立即 members(原房 ID)，再重送並另讀 members
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。兩名成員分別為小明和成功方，成功方重播 201 及原 receipt
- **必須不變**：小明的 ID 和 seat
- **預期 Red**：兩個 201 或重送另分配一席
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-04 失效房碼

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止找不到房碼時誤建或誤加入
- **前置條件**：環境「資料庫」
- **輸入**：小華送 code=K7M4PX、nickname=小華
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無，空庫沒有該房
- **預期 Red**：201 並取得席位
- **需求依據**：FR-002、US1-2

#### BE-05 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame
- **意圖**：防止重複準備重建棋局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明先準備；小華準備與同 ID 重送並行；再由小華用新 ID 準備
- **觀測通道**：各階段回應；首席準備後先讀 savedGame 為空；雙席準備後讀已保存開局，再驗新 ID 準備
- **預期輸出**：第一席準備後仍 waiting、game=null。雙席準備後有唯一 game.id、空盤、moveCount=0、先手與當前玩家都是小明，重播原 receipt，後續準備未另起棋局
- **必須不變**：原房碼與兩席 ID
- **預期 Red**：重播後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 同一手並行只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止同一操作增加兩顆棋
- **前置條件**：Fixture「空盤」
- **輸入**：小明同時兩次送同 ID、gameId=空盤 ID、turnNumber=1、columnNumber=1
- **觀測通道**：HTTP 回應；另連線首次 savedGame(房 ID)
- **預期輸出**：兩次 200 原 receipt 相同；moveCount=1，欄 1 列 1 僅一顆小明的棋，currentMemberId=小華，turnNumber=2；唯讀只有第 1 手欄 1
- **必須不變**：原棋局 ID 與先手
- **預期 Red**：落兩顆棋或重送再換回小明
- **需求依據**：FR-004、FR-005、FR-015、FR-016、SC-003、US1-4

#### BE-07 非當前玩家拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止輪外成員插入棋步
- **前置條件**：Fixture「一手盤」
- **輸入**：小明送 gameId=一手盤 ID、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP 回應及首次 savedGame
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋步、棋局和結果
- **預期 Red**：回 200 或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-08 錯誤回合拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止相信過時的行棋請求
- **前置條件**：Fixture「一手盤」
- **輸入**：小華送 columnNumber=2；三個獨立資料列分別送正確 gameId 與 turnNumber=1、正確 gameId 與 turnNumber=3、另一個有效 UUID 10000000-0000-4000-8000-000000000002 作 gameId 與 turnNumber=2
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：每列均 409 STALE_TURN
- **必須不變**：棋步、棋局和結果
- **預期 Red**：回 200 或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-09 越界欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止欄索引越界仍被當成合法落子
- **前置條件**：Fixture「一手盤」
- **輸入**：小華送正確 gameId、turnNumber=2，columnNumber 分別為 0 或 8
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：各回 400 INVALID_COLUMN
- **必須不變**：棋步、棋局和結果
- **預期 Red**：回 200 或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止滿欄遭覆寫
- **前置條件**：Fixture「空盤」，雙方交替在第 3 欄下滿六手
- **輸入**：小明送正確 gameId、turnNumber=7、columnNumber=3
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：六筆棋步、結果
- **預期 Red**：第七手被保存或覆蓋較早棋步
- **需求依據**：FR-005、US1-5

#### BE-11 依連四或滿盤裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止依最後一手得到錯誤終局
- **前置條件**：Fixture「空盤」，每組獨立
- **輸入**：以正確 gameId 及各手 turnNumber 輸入欄序。
  - 直：1,2,1,2,1,2,1。橫：1,7,2,7,3,6,4。
  - 斜：1,2,2,3,7,3,3,4,7,4,6,4,4。反斜：7,6,6,5,1,5,5,4,1,4,2,4,4。
  - 和局：6,4,3,6,7,1,7,6,6,4,3,2,5,1,4,4,2,5,5,2,4,2,4,5,1,6,5,1,1,6,2,3,2,1,3,3,3,7,7,5,7,7。
  - 滿盤連四：1,3,5,5,5,4,2,3,7,5,6,2,1,6,5,3,4,5,6,4,7,1,4,4,2,1,6,1,2,4,3,2,7,2,3,7,1,7,3,7,6,6
- **觀測通道**：末手前 savedGame 為 in_progress、無勝方；末手回應及之後首次 savedGame
- **預期輸出**：200、status=finished、turnNumber 和 currentMemberId 為 null。直、橫、兩斜均 connect_four 且小明勝；和局 draw 無勝方；滿盤連四 connect_four 且小華勝。moveCount 等於欄序長度且裁定已保存
- **必須不變**：棋局 ID、先手及較早棋步
- **預期 Red**：滿盤連四被判 draw，或斜線仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-12 終局後禁止落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止連四終局被新落子覆蓋
- **前置條件**：Fixture「六手直線盤」，小明下第 7 手欄 1，保存 connect_four
- **輸入**：小華送原 gameId、turnNumber=8、columnNumber=2
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七步、connect_four、小明勝
- **預期 Red**：接受第 8 手或變更結果
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-13 等候離房釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止離開後保留已失效的席位或準備狀態
- **前置條件**：Fixture「雙席等候」，小明準備一次
- **輸入**：小華離開，小美用原房碼和暱稱小美加入；小華重送原離開。小美、小明依序離開，再由小華用新 ID 和原房碼加入
- **觀測通道**：小華離房後立即讀 members，再讓小美加入；其餘各 HTTP 回應及 members
- **預期輸出**：加入前首讀只有未準備的小明；小美 201 且兩席都未準備，保留小明席。重播 200 原 receipt、room=null，亦未釋出小美席。最後加入 404 ROOM_NOT_FOUND
- **必須不變**：第一次離房前的小明 ID 及房碼保留至最後一人離開
- **預期 Red**：小美加入後小明仍 ready=true，或最後離開後舊房碼仍可加入
- **需求依據**：FR-007、FR-016、US1-7

#### BE-14 同步已確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止對手讀到未確認或舊盤
- **前置條件**：Fixture「一手盤」
- **輸入**：小明與小華在 T 各同步一次
- **觀測通道**：兩份 HTTP 快照，與 BE-06 的相同欄序及已確認棋步對照
- **預期輸出**：兩份 200 具有相同 room.id、game.id、board、moveCount=1、turnNumber=2、currentMemberId=小華；youMemberId 分別為各自原席
- **必須不變**：已確認棋步
- **預期 Red**：小華快照仍為空盤
- **需求依據**：FR-004、US1-4

#### FE-01 兩頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人等候房與棋盤
- **意圖**：防止線上雙頁流程無法完成同一場對局
- **前置條件**：環境「身分」「本機雙頁」
- **輸入**：
  1. 小明開「線上雙人」，輸入「暱稱」小明並按「建立房間」。小華在獨立頁以小華和畫面房碼按「加入房間」。
  2. 兩頁各按「準備」。
  3. 兩位交替由先手走欄 1、後手走欄 2，先下六手。
  4. 先手下第七手至欄 1。
- **觀測通道**：兩頁房碼、座位、盤面、手數、回合文字、欄按鈕及結果
- **預期輸出**：
  1. 兩頁顯示同房碼及兩席，各顯示自身座位。
  2. 同一空盤、同先手，只有先手能下。
  3. 兩盤均六手、欄 1 與 2 各三顆，只有先手可下。
  4. 兩頁均七手，先手直連四獲勝，兩頁鎖盤。
- **必須不變**：房、席及先手在開局後保持
- **預期 Red**：第七手後對手頁仍可落子或未顯示同一勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照不得回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤更新
- **意圖**：防止延後回應覆蓋新盤
- **前置條件**：環境「身分」，兩頁開局，以欄 1、2 走兩手
- **輸入**：同房交付含 2 手、revision 9 的有效快照並觀測已渲染，再交付含 1 手、revision 8 的快照；首次觀測前不交付其他快照
- **觀測通道**：可見棋盤、手數、行棋者與欄控制
- **預期輸出**：仍為二手，輪先手
- **必須不變**：版本 9 已呈現的盤面與按鈕狀態
- **預期 Red**：舊回應後只剩一手
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至棋盤
- **意圖**：防止線上入口破壞原模式
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：從首頁點「同機雙人」，依序點欄 1、2
- **觀測通道**：畫面席位、棋步和控制
- **預期輸出**：兩手依紅黃輪替
- **必須不變**：當前模式維持
- **預期 Red**：第二手仍為第一席棋色
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房間與棋盤
- **意圖**：防止棋色和控制失去設計辨識
- **前置條件**：環境「身分」，兩頁建房準備後欄 1、2 各下一手
- **輸入**：觀察房間背景、兩顆棋、字體及鍵盤聚焦欄
- **觀測通道**：頁面計算樣式、棋子文字及可聚焦欄
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字型堆疊 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。可行棋欄可聚焦，座位與棋子各有文字名稱
- **必須不變**：已確認棋步和回合
- **預期 Red**：兩席只有顏色可辨識，或背景色值錯誤
- **需求依據**：FR-018、US1-8

#### FE-05 人機模式繼續輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至人機棋盤
- **意圖**：防止電腦行棋期間仍接受人類落子
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：點「人機對戰」；玩家可行棋時選欄 1
- **觀測通道**：玩家及電腦席位、棋盤及各欄控制
- **預期輸出**：電腦行棋期間停用各欄，且完成一手
- **必須不變**：人機模式及已確認玩家棋步
- **預期 Red**：電腦回合仍開放任一欄
- **需求依據**：FR-017、US1-8

#### FE-06 入房表單顯示拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F1／「房碼」及「加入房間」
- **意圖**：防止加入失敗時未顯示對應原因
- **前置條件**：環境「身分」「本機雙頁」，一組新房由小明、小華入房並留在等候狀態；另一組兩席依序離開使房碼失效
- **輸入**：小美在獨立頁輸入暱稱「小美」與各房建立時擷取的房碼，按「加入房間」
- **觀測通道**：小美的入房表單及可見房間內容
- **預期輸出**：滿房顯示「房間已滿」；關房顯示「找不到房間，或房碼已失效」
- **必須不變**：小美仍在入房流程，原無席位
- **預期 Red**：滿房與關房顯示同一原因，或小美取得座位
- **需求依據**：FR-002、US1-2

#### NV-01 本機雙頁兩秒同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／落子成功至對手棋盤更新
- **意圖**：防止前景對手超過兩秒才看見確認棋步
- **前置條件**：環境「本機雙頁」「身分」，兩頁開局
- **量測步驟**：獨立三房，每房按欄 1,2,1,2,1,2 按回合落六手。每手以成功落子回應抵達送方為起點、對手同時呈現該棋與新回合為終點，使用同一單調時基
- **觀測通道**：落子成功 HTTP 回應、對手棋盤與回合文字
- **通過門檻**：18 筆各 ≤2 秒，且均呈現該手及新回合
- **執行時機**：US1 前端切片完成後
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| OnlineRoomStore.assessRooms(Clock)、savedGame、members | D1、D2、D3 | 判定時點、保存裁定與最後在線 | HTTP 授權與應用排程接線 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/moves | B3、B2、D2、D3 | 期限、操作資格、重播、認輸及裁定 | 排程與命令同時可寫時的唯一寫入來源 |
| 先手斷線、對手提示、原頁重整、離房確認 | F3 | 鎖盤、原席恢復與終局顯示 | 哪個命令先提交裁定 |

依 research.md §3–4 與 OpenAPI，DB-02 起使用獨立 Store 評估及唯讀證據。HTTP 保留實際 Bearer、路由、狀態碼與當前快照。Store 命令切片只證相同角色、資格和時間下可讀取的交易結果，無法驗證 HTTP 接線。

| 情境 | 執行同一操作的候選及選擇 | 可觀測與可能代寫的入口 |
| --- | --- | --- |
| DB-02 背景評估 | 排程經 Service assessRooms，獨立選 Store assessRooms(Clock) 保留評估時點及保存 | savedGame、members 唯讀。sync、leave、play、准入或發訊重播可先完成裁定，但有玩家操作的不同效果。 |
| BE-15、BE-17、BE-18、BE-19 原席同步 | B3 HTTP、Service sync(Authorization)、Store sync(tokenHash, Clock)。選獨立 Store 驗未到期續期、到期不續期、雙方期限及返回順序 | assessRooms 可代存但不續期。OnlineRoom.checkIn/evaluate 只驗領域判定；離房、落子、發訊均無原同步效果。 |
| BE-16、BE-20、BE-22、BE-24 落子 | B2 HTTP、Service play(Authorization)、Store play(tokenHash, 原 ID／摘要、原棋局／手數／欄、now)。各保留當前玩家、原資格、新命令或重播 | OnlineRoom.play 和 Store addMove 無完整授權及交易；sync、排程、其他裁定命令可代存但不能證目標拒絕或原收據。 |
| BE-21、BE-23、BE-26 及離房時序 | B3 HTTP、Service leave(Authorization)、Store leave(tokenHash, ID／摘要, Clock)。分過期小明、未過期暫離小華、在線小華及期限前離房 | sync 會改變是否在線；assessRooms 不會離席；OnlineRoom.resign 不提交交易。 |
| BE-25 及準備重播 | B1 HTTP、Service create/join/ready、Store registerRoom/joinRoom/ready，各保留原 actor hash、ID／摘要及入參與時間 | createRoom、addMember、createGame 無同一正式操作的重播；其他重播或排程可代裁定，無法證同一准入或準備收據。 |
| 共通限制 | Service 公開命令可保留 Authorization，參考只有宣告，尚無獨立接線證據。獨立 Store 最早於本節對應資料案例可用 | savedGame、members、moves 只見已保存資料；其中不直接提供房間 status、revision 或 HTTP 收據。F3 保留真頁面的輪詢、離開及重整。 |

#### DB-02 延後評估按到期時點持久裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止延後評估以處理當下的在線狀態作廢原已生效勝局
- **前置條件**：Fixture「對手在線」。確認最後在線為 T、T+29。停止 HTTP 服務並保留資料庫，首讀 savedGame 為 in_progress、members 為 T/T+29；才將獨立 Store 評估時間設定為 T+60
- **輸入**：以 Clock=T+60 呼叫 assessRooms；另以同時刻再次呼叫一次
- **觀測通道**：各次評估後第一個獨立唯讀 savedGame 與 members
- **預期輸出**：首次保存 timeout、小華勝；再次仍取同一裁定
- **必須不變**：原棋局 ID、第 1 手、兩席最後在線
- **預期 Red**：首次讀到 void，或第二次評估改判
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-03 同步保存原席期限及當時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止原席同步回應正確而孤立交易未提交續期或當時裁定
- **前置條件**：環境「隔離」「期限首讀」，各房以 Fixture「一手盤」開始；小華依列在 T+28、T+29、T+10 或不再同步。停妥服務時首次保存值均 in_progress，雙方時間與前提相同
- **輸入**：由原小明雜湊使用對應 Clock 呼叫 sync；只有等待後返回一列在第一次首讀後使用原小華雜湊再次 sync
- **觀測通道**：公開交易回傳及每次完成後立即另連線 savedGame、members
- **預期輸出**：
  - 以 T+28 的小華在線前提：小明在 T+29.999 返回，仍 in_progress、原席、兩席時間 T+29.999/T+28。
  - 以 T+29 的小華在線前提：小明於 T+30 或 T+30.001 到期同步，首讀 timeout、小華勝，兩席時間 T/T+29。
  - 以 T+10 的小華暫離前提：小明 T+30 同步，首讀 in_progress、無勝方、T/T+10；小華 T+31 原身分返回，首讀 timeout、小華勝、T/T+31。
  - 同為 T+10 的小華暫離前提，雙方均不返回：小明 T+39.999、T+40、T+40.001 的獨立房分別保存 in_progress、void、void。兩人均最後在線 T 的房於 T+30 保存 void。各列時間原值，無勝方。
- **必須不變**：已確認第 1 手、棋局 ID 及雙方原席
- **預期 Red**：回傳正確但首次保存時間仍是舊值、到期小明續期，或應有 timeout／void 仍 in_progress
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-04 落子拒絕保存當時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止正確拒絕把到期裁定一起回滾
- **前置條件**：環境「隔離」「期限首讀」。空盤房輪小明，一手房輪小華；兩房小華 T+29 同步後停妥服務，保存值皆 in_progress
- **輸入**：以 T+30 作為 now、小明原雜湊、正確棋局 ID、第 1 手、欄 1 送空盤列；以小華原雜湊、正確棋局 ID、第 2 手、欄 2 送一手列。各用新 ID 及對應摘要
- **觀測通道**：命令結果及完成後立即另連線 savedGame、members
- **預期輸出**：兩列拒絕落子，第一讀都保存 timeout、小華勝
- **必須不變**：原零手／一手，兩席時間 T/T+29
- **預期 Red**：命令拒絕但第一讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-05 行棋暫停不改棋步及在線紀錄

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止輪到的玩家以落子繞過暫停
- **前置條件**：環境「隔離」「期限首讀」，各用「一手盤」。門檻列小華於 T+4 同步，錯開列於 T+10 同步，再停妥服務
- **輸入**：小華用原雜湊、原棋局 ID、手數 2、欄 2、新 ID 及對應摘要。門檻列用 T+4.999／5／5.001，錯開列用 T+31
- **觀測通道**：命令結果及首次 savedGame、members
- **預期輸出**：T+4.999 保存第 2 手；其餘拒絕且只保存第 1 手、in_progress、無勝方
- **必須不變**：原第一手及各列最後在線時間
- **預期 Red**：T+5 保存第 2 手，或 T+31 把小華視為在線而提前判勝
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-06 離房依事件時點提交結果

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房改寫已生效或尚未生效的逾時結果
- **前置條件**：環境「隔離」「期限首讀」，各房由「一手盤」開始。小華在指定 T+29 或 T+10 同步；停妥服務並確認 in_progress
- **輸入**：各列用新 ID、對應摘要與原操作者雜湊。小華 T+29 在線前提下，分別在 T+29.999 及 T+30 由小華離開，或在 T+30 由小明離開；小華 T+10 暫離前提下，在 T+31 由小華離開
- **觀測通道**：每次命令後立即 savedGame、members
- **預期輸出**：小華在 T+29.999 離開保存 resignation、小明勝；T+30 離開保存 timeout、小華勝。小明 T+30 被拒但保存 timeout、小華勝，小明仍在。小華 T+31 離開保存 resignation、小明勝
- **必須不變**：各列原棋步及未離席成員的最後在線時間
- **預期 Red**：T+30 在線小華離房變成 resignation，或暫離小華離房變成自己逾時獲勝，或成功後仍保留離開方有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-07 到期重播提交當時裁定並保留原操作

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1、D2、D3／OnlineRoomStore.play、registerRoom、joinRoom、ready、savedGame、members
- **意圖**：防止原操作重播返回舊收據卻略過當時應保存的裁定
- **前置條件**：環境「隔離」「期限首讀」，「一手盤」於 T 建成；保留原建房、加入、準備或第 1 手的入參和收據。操作的對手 T+29 同步；落子重播另設對手 T+10 列。停止服務時保存值仍 in_progress
- **輸入**：T+30 用原憑證雜湊、原操作 ID 和摘要重送。play 用第 1 手原 gameId、turn=1、column=1；registerRoom、joinRoom 用原身分、房碼、暱稱和生效請求；ready 用原房、原操作及小明先手來源
- **觀測通道**：原收據資料、目標命令回傳及首次 savedGame、members
- **預期輸出**：返回各原收據相應資料。對手在線列保存 timeout、該對手勝；暫離對手的落子列維持 in_progress、無勝方
- **必須不變**：原房、原席、棋局、原一手與兩席最後在線
- **預期 Red**：回原收據但首讀尚未保存應有 timeout，或重播多建席位、增加棋步
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-15 期限內原身分同步復原

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止期限前返回失去原席或棋局
- **前置條件**：Fixture「一手盤」。T+28 小華先同步
- **輸入**：小明在 T+29.999 以原憑證 POST sync；另房同一排程以持原房碼的訪客小美以不同憑證請求 sync
- **觀測通道**：回應及首次 members、savedGame
- **預期輸出**：小明 200、playing，原 youMemberId、game.id、已確認一手、輪小華，僅小明 lastSeenAt=T+29.999；小美 403 ROOM_FORBIDDEN，首讀兩席仍 T/T+28
- **必須不變**：盤面、回合及小華在線時間
- **預期 Red**：期限內回應禁止續局或房外成功
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-16 五秒門檻停止落子

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.members、savedGame
- **意圖**：防止對手達暫離門檻後仍接受落子
- **前置條件**：Fixture「一手盤」，T+4 小華同步，保持輪小華
- **輸入**：三房中小華各於 T+4.999、T+5、T+5.001 送 gameId 原值、turnNumber=2、columnNumber=2
- **觀測通道**：回應，立即唯讀 savedGame、members
- **預期輸出**：第一列 200 且增加一手；其餘 409 GAME_PAUSED，仍只有原一手、in_progress；三列小華均為 T+4
- **必須不變**：原第 1 手與雙方最後在線
- **預期 Red**：T+5 得 200 或落子為小華續期
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-17 達三十秒禁止以同步續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members、savedGame
- **意圖**：防止到期同步恢復操作資格
- **前置條件**：Fixture「對手在線」
- **輸入**：小明在 T+30 與 T+30.001 的獨立房各同步一次
- **觀測通道**：HTTP 結果，第一個唯讀 savedGame、members
- **預期輸出**：兩列皆 200，finished、timeout、小華勝，canAct=false、messages=[]；首讀已保存相同裁定
- **必須不變**：第 1 手，最後在線小明 T、小華 T+29
- **預期 Red**：小明可操作或仍可為自己續期
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-18 稍後返回使仍具資格者獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止一方到期而另一方暫離時提前裁定
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+30 小明同步，立即保存值唯讀；T+31 小華同步，再立即唯讀
- **觀測通道**：兩回應及各回應後第一個 savedGame、members
- **預期輸出**：首次 200 paused、in_progress、canAct=false，雙方時間原值；第二次 200 finished、timeout、小華勝，首讀已保存且小華 lastSeenAt=T+31
- **必須不變**：棋局 ID、棋步，小明最後在線 T
- **預期 Red**：首次已判勝或小華合法返回後未裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-19 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止逾時後同步仍讓任何一席續期
- **前置條件**：Fixture「錯開期限」，小明、小華均不再確認在線
- **輸入**：獨立房中小明於 T+39.999、T+40、T+40.001 各請求同步；另房使用「一手盤」，兩人皆最後在線 T，T+30 小明同步
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：39.999 為 paused、in_progress。其餘皆 finished、void、winnerMemberId=null，首讀已保存 void；所有小明回應 canAct=false
- **必須不變**：原棋步及兩席最後在線
- **預期 Red**：最後一席達期限仍等候或錯判任何一方獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-20 遭拒落子仍須提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止落子拒絕把已應生效的裁定一併回滾
- **前置條件**：Fixture「空盤」一房輪小明；另一房用「對手在線」，輪小華。空盤房小華 T+29 同步；兩房至目標命令無其他請求
- **輸入**：T+30 空盤房小明送原 gameId、turnNumber=1、columnNumber=1；一手房小華送原 gameId、turnNumber=2、columnNumber=2。各用新操作 ID
- **觀測通道**：HTTP 回應，任何其他業務請求之前立即唯讀 savedGame、members
- **預期輸出**：小明 403 RECONNECT_EXPIRED，小華 409 GAME_FINISHED。兩房首讀均為 timeout、小華勝，分別為零手及原一手
- **必須不變**：各房的原盤，兩席 lastSeenAt 分別為 T、T+29
- **預期 Red**：拒絕正確但首次保存值仍為 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-21 到期離開拒絕仍須裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止已過期離房以認輸取代逾時
- **前置條件**：Fixture「對手在線」
- **輸入**：T+30 小明用新 ID 離開
- **觀測通道**：HTTP 回應，即刻首次 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，保存 timeout、小華勝，仍保留小明席
- **必須不變**：盤面及兩席最後在線
- **預期 Red**：收到拒絕但保存值為 in_progress 或 resignation
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-22 有資格但暫離者不能以落子返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止把輪到的暫離玩家的落子當成返回
- **前置條件**：Fixture「錯開期限」
- **輸入**：在 T+31 小華送原 gameId、turnNumber=2、columnNumber=2
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：409 GAME_PAUSED，僅原一手且無勝方
- **必須不變**：雙方最後在線、棋局 in_progress
- **預期 Red**：小華續期、保存第 2 手或被提前判 timeout 勝
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### BE-23 有資格但暫離者可直接認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止把尚可續局者的直接離房當成返回獲勝
- **前置條件**：Fixture「錯開期限」
- **輸入**：在 T+31 由小華以新 ID 主動離房，同命令再重送
- **觀測通道**：首次 HTTP 回應後立即 savedGame、members，然後重送，最後由小華使用原憑證同步
- **預期輸出**：200，首讀 resignation、小明勝，小華已離席；重播 200、原 receipt、room=null；小華原憑證再同步為 403 ROOM_FORBIDDEN
- **必須不變**：第 1 手、小明時間 T
- **預期 Red**：保存 timeout、小華勝，或保留小華有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### BE-24 到期後原落子收據仍可重取

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止成功操作的逾期重播漏存裁定或重做操作
- **前置條件**：Fixture「對手在線」；另以「錯開期限」重跑
- **輸入**：T+30 小明重送原第 1 手的 gameId、turnNumber=1、columnNumber=1 與原 operationId
- **觀測通道**：回應後首讀 savedGame、members
- **預期輸出**：均為原 200、原 receipt；前列 room.status=finished、game.result=timeout、小華勝並已保存，後列 room.status=paused、game.result=in_progress；均 canAct=false、messages=[]
- **必須不變**：第 1 手、房/棋局識別、雙方最後在線
- **預期 Red**：回新收據，或終局回應正確但首次讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-25 到期原建房與加入重播保留 201

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms、POST /api/online/rooms/join、OnlineRoomStore.savedGame、members
- **意圖**：防止准入重播在原席到期後分配新席
- **前置條件**：Fixture「對手在線」。加入列改為小華最後在線 T，小明在 T+29 同步
- **輸入**：T+30 重送已到期者的原建房小明暱稱或原加入房碼與小華暱稱，保持原操作 ID
- **觀測通道**：HTTP 首次回應，savedGame 與 members 唯讀
- **預期輸出**：兩列均為原 201 與 receipt；room.status=finished、canAct=false、messages=[]，保存 timeout，仍在線的原對手勝
- **必須不變**：原房碼、原兩席、已確認棋步、兩席時間
- **預期 Red**：重播另建房或回 403，或未保存應有勝方
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-26 逾時已生效後有效離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止有效離房覆寫已生效的逾時勝方
- **前置條件**：Fixture「對手在線」
- **輸入**：兩個獨立房，小華各在 T+29.999、T+30 以新操作 ID 直接離開；之前無其他操作
- **觀測通道**：回應、首次 savedGame、members
- **預期輸出**：均為 200，小華已離席。期限前首讀 resignation、小明勝，達期限首讀 timeout、小華勝
- **必須不變**：原棋步、棋局及小明最後在線 T
- **預期 Red**：達期限一列讀到 resignation、小明勝，或成功回應後小華仍在 members
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-27 到期仍能取回原準備收據

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame、members
- **意圖**：防止準備重播因原席到期而重做開局或失去原收據
- **前置條件**：Fixture「對手在線」，小明仍在原席
- **輸入**：T+30 小明以原憑證和原 ready 操作 ID 重送
- **觀測通道**：HTTP 回應及首次 savedGame、members
- **預期輸出**：原 200 與原 receipt，room.status=finished、canAct=false、messages=[]；首讀保存 timeout、小華勝
- **必須不變**：原房、原棋局、原一手及兩席最後在線
- **預期 Red**：403、改回其他收據或開出新局
- **需求依據**：FR-003、FR-010、FR-013、FR-016、US2-4

#### FE-07 隔離後原席恢復及逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／兩頁同步與原頁重整
- **意圖**：防止斷線後失去已確認盤面或未顯示裁定
- **前置條件**：環境「身分」「時間」，各情境用兩獨立頁面及新房，兩頁完成準備
- **輸入**：
  1. 先手在欄 1 下一手。隔離先手連線，保持後手在線，推至先手最後在線滿 5 秒；後手嘗試欄 2。
  2. 續局房在先手最後在線後 20 秒內，關閉 HTTP 服務後以同資料庫重啟，恢復先手連線並重新整理同頁，觀測同一原席的首個恢復快照。
  3. 逾時房重做步驟 1，保持隔離至先手滿 30 秒，讓在線後手同步；先確認其終局畫面，再接回先手。
  4. 另房兩席均在線時，先手點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：兩頁房、座位、棋盤、回合、手數、按鈕與結果
- **預期輸出**：
  1. 後手顯示「等待重連」，欄鎖定且盤上一手。
  2. 兩頁原房原席、同一顆棋，仍輪後手走第 2 手。
  3. 兩頁均看到後手獲勝及逾時原因，鎖盤。
  4. 後手見認輸勝局，棋盤鎖定。
- **必須不變**：各分支原房 ID、已確認棋步及未離席者原座位
- **預期 Red**：續局後變成空盤，或逾時後仍能落子
- **需求依據**：FR-008、FR-009、FR-010、FR-011、FR-015、US2-1、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| POST 及 GET /api/online/rooms/{roomId}/messages | B4、D1、D4 | 權限、原文字、排序、重播與跨重啟保存 | 畫面是否將標記當成元素 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照、已保存結果與最後在線 | 訊息保存由哪個內部方法提交 |
| 房內聊天、第三頁、原頁重整 | F4 | 文案、字面文字、排序與房外隔離 | 原收據與狀態碼 |

B4 HTTP 為待開發公開介面，發訊與讀取於 BE-28 後可用。規劃資料依 data/data-model.dbml D4，研究未提供直接訊息存取公開方法。

B4 發訊以 HTTP 為可確認的執行入口。F4 仍走同一 HTTP；Service、Store 與領域參考沒有具相同權限、交易及重播效果的發訊入口。GET messages 只觀測訊息及資格；savedGame、members 首讀觀測保存結果。sync、排程及其他到期命令都能代存裁定。BE-34、BE-35、BE-37 各自以首回應與首讀比對，排程未隔離時歸因限制見風險段。

#### BE-28 發訊保存原文字及順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內訊息遺失內容或順序
- **前置條件**：Fixture「一手盤」
- **輸入**：小明發 messageText=你好，小華發 messageText=輪到你。兩人各 GET；停止 HTTP 服務以同庫重啟，兩人各再 GET
- **觀測通道**：各 HTTP 回應，發訊後在其他業務寫入前先讀 savedGame，再讀首次列表及同庫重啟後的列表
- **預期輸出**：兩次 200，第一、第二則 sequenceNumber 分別為 1、2；每份列表順序為小明的「你好」、小華的「輪到你」，senderMemberId 各為原席。重啟後列表相同
- **必須不變**：棋步、棋局及行棋順序
- **預期 Red**：重啟後少一則或次序倒轉
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-29 房外拒絕讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET 及 POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼替代原席位憑證
- **前置條件**：Fixture「首則訊息」，小美知道房碼與房 ID，使用另一個憑證
- **輸入**：小美 GET 該房聊天清單
- **觀測通道**：GET 回應，之後小明 GET 列表
- **預期輸出**：403 ROOM_FORBIDDEN，房外回應不含訊息及房內狀態資料
- **必須不變**：小明列表仍只有「你好」
- **預期 Red**：小美取得列表或拒絕回應夾帶原訊息
- **需求依據**：FR-013、SC-005、US3-2

#### BE-30 房外不得保存訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止持有房碼的房外訪客寫入訊息
- **前置條件**：Fixture「首則訊息」，小美有房碼和房 ID，使用獨立憑證
- **輸入**：小美 POST messageText=外來訊息
- **觀測通道**：回應，隨即由小明 GET 清單
- **預期輸出**：403 ROOM_FORBIDDEN，無房內資料
- **必須不變**：清單只有原「你好」
- **預期 Red**：拒絕回應正確但清單多出「外來訊息」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-31 聊天碼位上限

- **類型**：TDD Slice
- **介面／seam**：B4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止以錯誤計數單位或邊界驗證長度
- **前置條件**：Fixture「首則訊息」，各列獨立
- **輸入**：小華依列發 messageText 為 1、99、100、101 個「🙂」
- **觀測通道**：回應；小明 GET 列表
- **預期輸出**：1、99、100 均 200 且新增一則，內容碼位逐一相等；101 回 400 MESSAGE_TOO_LONG 且列表保持一則
- **必須不變**：原首則訊息的內容和序號
- **預期 Red**：100 個「🙂」被拒絕或 101 個竟可保存
- **需求依據**：FR-012、FR-013、US3-2

#### BE-32 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止沒有非空白碼位的訊息被保存
- **前置條件**：Fixture「首則訊息」
- **輸入**：小華發 messageText 為兩個 ASCII 空格
- **觀測通道**：回應；小明 GET 列表
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：列表仍只有「你好」
- **預期 Red**：成功或多出空白訊息
- **需求依據**：FR-013、US3-2

#### BE-33 同一訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止發訊重送產生重複訊息
- **前置條件**：Fixture「首則訊息」
- **輸入**：小華以同一 ID 並行送兩次 messageText=收到
- **觀測通道**：原回應及小明 GET 列表
- **預期輸出**：皆 200 且 receipt 相同，列表依序 1「你好」與 2「收到」，只有一則「收到」
- **必須不變**：原第 1 則訊息及其序號
- **預期 Red**：出現兩則「收到」
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-34 到期後拒絕新發訊仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止被拒發訊延後已應生效的逾時裁定
- **前置條件**：Fixture「對手在線」，T+29 之後兩人先無其他操作
- **輸入**：獨立兩房在 T+30 由小明、小華各自用新 ID 送 messageText=仍在線
- **觀測通道**：回應後首次 savedGame、members，再由小華 GET 訊息
- **預期輸出**：小明 403 RECONNECT_EXPIRED、列表空；小華 200、列表只新增小華的「仍在線」。兩房首讀均為 timeout、小華勝
- **必須不變**：棋步與兩席最後在線
- **預期 Red**：回 403 但第一讀仍 in_progress，或拒絕列已寫入訊息
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-35 暫離未到期發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止具資格的暫離者因聊天被當成回來
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+31 小華發 messageText=仍在等待；T+40 小明用原憑證同步
- **觀測通道**：發訊及其後首次 savedGame、members，續以同步回應
- **預期輸出**：發訊 200、room.status=paused、game.result=in_progress；小華仍 T+10，之後同步回 void
- **必須不變**：第 1 手與兩席最後在線
- **預期 Red**：發訊後小華被判 timeout 勝或時間改為 T+31
- **需求依據**：FR-010、FR-012、US2-4

#### BE-36 到期不可讀聊天列表

- **類型**：TDD Slice
- **介面／seam**：B4、B3／GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止逾期身分從列表或同步取得聊天
- **前置條件**：Fixture「首則訊息」。小華按獨立情境在 T+29 或 T+10 確認在線，目標操作前無其他請求
- **輸入**：T+30 小明在獨立房分別 GET 聊天清單或以原憑證同步；小華在首讀後才 GET 自己有權讀的清單
- **觀測通道**：各 HTTP 首回應及 savedGame、members；GET 後首讀早於任何同步
- **預期輸出**：GET 403 ROOM_FORBIDDEN 且無任何訊息；同步 200、在線對手列 finished、暫離對手列 paused，皆 canAct=false、messages=[]
- **必須不變**：兩席最後在線、原有訊息順序；小華仍可讀「你好」。若排除排程，GET 後保存結果仍 in_progress
- **預期 Red**：GET 露出內容，或同步 messages 含「你好」
- **需求依據**：FR-010、FR-013、US3-2

#### BE-37 到期可重播本人發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止重播收據時恢復已過期的聊天權限
- **前置條件**：Fixture「首則訊息」，對手小華分兩房分別在 T+29、T+10 同步
- **輸入**：T+30 小明重送首則訊息原 ID 與 messageText=你好
- **觀測通道**：HTTP 回應後立即 savedGame、members；首讀後才由小華 GET 驗證清單
- **預期輸出**：兩房回原 200、原 receipt.message、room.canAct=false、room.messages=[]；分別為已保存 timeout 小華勝及等待 in_progress。小華列表均僅有一則原訊息
- **必須不變**：原訊息序號、棋步、兩席最後在線
- **預期 Red**：重播傳出整串訊息，或首讀漏存已生效 timeout
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### FE-08 兩頁聊天與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4／同房聊天
- **意圖**：防止重整後聊天遺失或洩露給房外頁面
- **前置條件**：環境「身分」，小明小華用獨立頁入房，兩方準備，先手已於欄 1 下一手
- **輸入**：
  1. 小明傳送「你好」，小華再傳「輪到你」。
  2. 小華重整原頁。
  3. 小美以第三頁持房碼嘗試加入此房並查看聊天。
- **觀測通道**：三頁訊息文字、暱稱、順序、棋盤及回合
- **預期輸出**：
  1. 兩頁同順序顯示小明「你好」、小華「輪到你」。
  2. 兩頁仍顯示相同兩則，恢復原席、原房、欄 1 一手與原輪替。
  3. 小美未取得該房訊息；小明和小華仍見兩則原訊息。
- **必須不變**：已確認棋步、房、手數及輪替
- **預期 Red**：重整後順序反轉或房外頁面讀到一則訊息
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 聊天室以純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止訊息標記變成畫面元素
- **前置條件**：環境「身分」，兩玩家在同一等候房
- **輸入**：小華輸入並傳送 <b>將軍</b>
- **觀測通道**：小明的聊天清單文字與公開 DOM
- **預期輸出**：原字串 <b>將軍</b> 以文字節點顯示，一則，發訊者小華
- **必須不變**：原房、席與先前訊息
- **預期 Red**：只顯示粗體「將軍」或產生 b 元素
- **需求依據**：FR-014、US3-3

#### FE-10 聊天欄顯示輸入拒絕原因

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止不合規草稿被清掉且沒有錯誤提示
- **前置條件**：環境「身分」，獨立兩房，小明小華完成入房，小明已發「你好」
- **輸入**：小華在兩房各輸入兩個 ASCII 空格及 101 個「好」，按傳送
- **觀測通道**：聊天輸入欄、提示文字、兩頁清單
- **預期輸出**：各顯示「請輸入訊息」及「訊息最多 100 字」
- **必須不變**：草稿與既有清單
- **預期 Red**：草稿消失、錯誤提示缺漏或清單新增訊息
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功落子至前景對手看到同手與新回合 ≤2 秒 | NFR 驗證 | NV-01 | 用兩頁及真服務量測，避免以凍結時鐘替代瀏覽器更新時間 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-04、FE-06 |
| FR-003 | US1、US2 | BE-05、FE-01、BE-27 |
| FR-004 | US1 | BE-06、BE-14、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-08、BE-09、BE-10、BE-12、DB-04、DB-05、BE-16、BE-20、BE-22 |
| FR-006 | US1 | BE-11、BE-12、FE-01 |
| FR-007 | US1 | BE-13 |
| FR-008 | US2 | DB-06、BE-21、BE-23、BE-26、FE-07 |
| FR-009 | US2 | DB-05、BE-16、BE-22、FE-07 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、FE-07、BE-34、BE-35、BE-36、BE-37 |
| FR-011 | US2 | DB-03、BE-15、FE-07 |
| FR-012 | US3 | BE-28、BE-31、BE-33、BE-35、FE-08 |
| FR-013 | US2、US3 | BE-17、BE-24、BE-25、BE-27、BE-29、BE-30、BE-31、BE-32、BE-34、BE-36、BE-37、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-06、BE-11、DB-02、DB-03、DB-07、BE-15、BE-17、BE-18、BE-19、FE-07、BE-28、BE-33、FE-08 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-12、BE-13、DB-02、DB-04、DB-06、DB-07、BE-20、BE-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-30、BE-33、BE-34、BE-37 |
| FR-017 | US1 | FE-03、FE-05 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US3 | BE-28、FE-08 |
| SC-005 | US3 | BE-28、BE-29、FE-08 |

FR-007 的離房交易、FR-016 的操作收據、SC-003 的重送提交次數由後端直接驗證，畫面無法讀取提交順序與收據。FR-017、FR-018、FR-014 的模式操作、外觀及文字渲染在瀏覽器觀測。SC-001、NFR-001 和 SC-002 以真雙頁呈現作見證。含後端和前端案例的需求由表中各案例的具體斷言取證。

## 風險與未涵蓋

- US2 期限 HTTP 案例、BE-27、BE-34、BE-35、BE-36、BE-37 的 HTTP 首讀可能已被 online 排程寫入。需可證實的排程控制或寫入來源才可對 HTTP 層歸因。DB-02、DB-03、DB-04、DB-05、DB-06、DB-07 規劃以只啟用指定公開 Store 操作的隔離環境驗可見交易效果，仍待實作接線及各方法實際行為驗證。特別是 registerRoom、joinRoom、ready 的參考宣告不足以確認逾時重播會在該 Store 方法提交必要裁定。若該責任只在 Service／HTTP，這部分缺獨立隔離證據。
- BE-34、BE-35、BE-37 暫無其他等價發訊入口。排程先寫時可驗拒絕／接受、原收據、受限快照、原清單和最後在線等結果；缺少能證明發訊自身先提交裁定的隔離能力。BE-36 的 GET 不改棋局也須排除背景寫入才可從首讀單獨歸因。savedGame 不提供已保存 room.status、revision，這些值由 HTTP 和 UI 斷言可見結果。
- BE-01 的公開讀取可核對已知房及原席；沒有依原操作查全部房間的公開唯讀入口，無法排除回應未揭露的額外房間。FE-02 的短暫回退需能安排舊回應並在任何修復前觀測。

- 實作接線未執行驗證。research.md §3–4 的參考 Clock、首手與定時評估提供規劃依據；需確認真正注入及可隔離條件。
- 過期命令後的首讀不得使用 sync，因其能重新評估並保存裁定。使用 savedGame 和 members 的公開 SELECT；另須排除排程先寫。
- 既有人機細節沒有完整可執行參考，僅覆蓋模式入口、輪替、電腦期間禁操作及落子。API Error.message 未提供全部字串，使用 code 或 UI 規劃的可見文字。
- 部分寫入的故障注入與可分辨真正交易重疊的控制尚未證實。先驗證提交後的一致結果，保留相應歸因限制。
