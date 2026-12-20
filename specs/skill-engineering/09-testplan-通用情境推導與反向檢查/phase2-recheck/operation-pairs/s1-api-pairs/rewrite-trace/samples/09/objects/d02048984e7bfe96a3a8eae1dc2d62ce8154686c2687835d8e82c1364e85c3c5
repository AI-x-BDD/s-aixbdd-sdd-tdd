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
- **隔離**：後端 HTTP 案例不開瀏覽器輪詢；除明列並行或重連外，凍結同房其他請求。公開 Store 用相同 MySQL 連線來源，不啟動 HTTP 應用。依 research.md §3–4，獨立 Store 可接相同連線來源。HTTP 首讀歸因以能排除從前置同步後至首讀間的定時評估，或能獨立證明實際寫入者為條件。參考啟動會使用 online profile，時鐘固定不會停止排程。條件未獲證實時依「風險與未涵蓋」限制 HTTP 結果。
- **本機雙頁**：前端 5194、後端 8194，兩前景頁均連線且不加網路延遲。依 research.md §2。

## Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 原席等候 | 小明一席 | 小明 POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華 | 原席等候，小華 POST /api/online/rooms/join，code=原房碼，nickname=小華 | US1 BE-02 之後 |
| 空盤 | 小明先手 | 雙席等候，兩席依序 POST /api/online/rooms/{roomId}/ready | US1 BE-04 之後 |
| 一手盤 | 欄 1 底列小明一子，輪小華第 2 手 | 空盤，小明 POST /api/online/rooms/{roomId}/moves，turnNumber=1、columnNumber=1、gameId=空盤棋局 | US1 BE-05 之後 |
| 錯開期限 | 小明 T、小華 T+10 秒，輪小華 | 一手盤，T+10 小華 POST /api/online/rooms/{roomId}/sync | US2 BE-14 之後 |
| 對手在線 | 小明 T、小華 T+29 秒，輪小華 | 一手盤，T+29 小華 POST /api/online/rooms/{roomId}/sync | US2 BE-14 之後 |
| 首則訊息 | 小明說「你好」，輪小華 | 一手盤，小明 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-28 之後 |

## 測試案例

比對方式

- 「等於」「相同」「不變」指對應值深度相等，包含棋盤各格、訊息欄位和順序。比對持久資料時以首個公開唯讀結果為準。終局鎖盤指七個欄控制均停用。
- 「只有」「恰好」比較數量及列明的完整集合，明示順序時逐項比較。「回應無房間資料」指未回傳任何房間快照、座位、棋局或訊息欄位。「含」指指定值存在，未指定欄位可有其他內容。「空」依型別為 null、空清單或空盤全部 null。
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

- DB-01 建房資料用 createRoom，members 只讀。BE-01 的建房重播另需原操作者與收據，registerRoom 是資料邊界的候選，createRoom 缺操作識別。BE-02 的 joinRoom、BE-04 的 ready、BE-05～BE-11 的 play、BE-12 的 leave 都有同動作的服務及 Store 候選，保留原 HTTP 驗證傳輸、權限和收據。addMember、createGame、addMove 雖可寫入相同資料，分別缺准入、雙方準備、行棋的完整條件。OnlineRoom.play 能驗重力和本局結果，無參與者憑證、收據或提交。BE-02、BE-04、BE-05 保留雙請求及首讀結果，對交易實際交疊的限制見風險段落。
- 開局前排程不會建立房或釋放座位，固定 T 的行棋評估不會觸發時間裁定。BE-12 的補位可掩蓋離房未清準備，先讀 members 確認離房已釋位、清準備，再補位；重播後亦先讀，再測關房。BE-13 的 sync 本身更新確認時間，只用於確認對手可見棋盤；棋步持久性沿用 BE-05、BE-10 首讀。
- FE-01 的同步路徑可能刷新畫面，適合驗兩頁最終一致；FE-02 控制回應交付次序，防止後續輪詢修回新版而掩蓋一次回退。窄邊界的前端協調測試無法觀察畫面是否曾顯示過時的按鈕與棋盤，保留畫面觀測。NV-01 同時取成功回應與對手 DOM，用實際輪詢與真服務；HTTP 或 Store 單獨讀取無法量到對手呈現時點。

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
- **輸入**：小明送 nickname=小明，同一 operationId 再送同一內容；另以同 ID 改 nickname=小華
- **觀測通道**：兩次成功回應、改動請求回應
- **預期輸出**：前兩次皆 201 且 receipt、room.id、code、youMemberId 分別相同，改輸入回 409 OPERATION_CONFLICT
- **必須不變**：重送前的原席位和房碼
- **預期 Red**：第二次 201 回另一個房 ID 或改輸入取得原收據
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 競爭最後座位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止兩人搶同一座位都獲准
- **前置條件**：Fixture「原席等候」
- **輸入**：小華、小美各用自己暱稱及 code=原房碼同時送出，再由成功方重送
- **觀測通道**：HTTP 回應；立即 members(原房 ID)
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。兩名成員分別為小明和成功方，成功方重播 201 及原 receipt
- **必須不變**：小明的 ID 和 seat
- **預期 Red**：兩個 201 或重送另分配一席
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 失效房碼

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

#### BE-04 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame
- **意圖**：防止重複準備重建棋局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明先準備；小華準備與同 ID 重送並行；再由小華用新 ID 準備
- **觀測通道**：HTTP 回應；首次 savedGame(房 ID)
- **預期輸出**：第一席準備後仍 waiting、game=null。雙席準備後有唯一 game.id、空盤、moveCount=0、先手與當前玩家都是小明，重播原 receipt，新 ID 的後續準備若成功，仍為原 game.id；若依房間狀態拒絕，為 409 ROOM_UNAVAILABLE；首次保存值均為原棋局
- **必須不變**：原房碼與兩席 ID
- **預期 Red**：重播後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 同一手並行只生效一次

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

#### BE-06 非當前玩家拒絕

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

#### BE-07 錯誤回合拒絕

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

#### BE-08 越界欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止欄索引越界仍被當成合法落子
- **前置條件**：Fixture「一手盤」
- **輸入**：小華送正確 gameId、turnNumber=2，columnNumber 分別為 0 或 8
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：各回 400，code=INVALID_COLUMN 或 INVALID_REQUEST；欄位驗證優先順序未在 OpenAPI 指定
- **必須不變**：棋步、棋局和結果
- **預期 Red**：回 200 或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-09 滿欄拒絕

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

#### BE-10 依連四或滿盤裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止依最後一手得到錯誤終局
- **前置條件**：Fixture「空盤」，每組獨立
- **輸入**：以正確 gameId 及各手 turnNumber 輸入欄序。
  - 直：1,2,1,2,1,2,1。橫：1,7,2,7,3,6,4。
  - 斜：1,2,2,3,7,3,3,4,7,4,6,4,4。反斜：7,6,6,5,1,5,5,4,1,4,2,4,4。
  - 和局：6,4,3,6,7,1,7,6,6,4,3,2,5,1,4,4,2,5,5,2,4,2,4,5,1,6,5,1,1,6,2,3,2,1,3,3,3,7,7,5,7,7。
  - 滿盤連四：1,3,5,5,5,4,2,3,7,5,6,2,1,6,5,3,4,5,6,4,7,1,4,4,2,1,6,1,2,4,3,2,7,2,3,7,1,7,3,7,6,6
- **觀測通道**：末手回應與首次 savedGame
- **預期輸出**：200、status=finished、turnNumber 和 currentMemberId 為 null。直、橫、兩斜均 connect_four 且小明勝；和局 draw 無勝方；滿盤連四 connect_four 且小華勝。moveCount 等於欄序長度且裁定已保存
- **必須不變**：棋局 ID、先手及較早棋步
- **預期 Red**：滿盤連四被判 draw，或斜線仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-11 終局後禁止落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止連四終局被新落子覆蓋
- **前置條件**：Fixture「空盤」，依欄 1,2,1,2,1,2,1 形成小明直連四
- **輸入**：小華送原 gameId、turnNumber=8、columnNumber=2
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七步、connect_four、小明勝
- **預期 Red**：接受第 8 手或變更結果
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-12 等候離房釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止離開後保留已失效的席位或準備狀態
- **前置條件**：Fixture「雙席等候」，小明準備一次
- **輸入**：小華離開，小美用原房碼和暱稱小美加入；小華重送原離開。小美、小明依序離開，再由小華用新 ID 和原房碼加入
- **觀測通道**：各 HTTP 回應；首次離房回應後、補位前，及重播回應後、其他離房前，各立即唯讀 members
- **預期輸出**：首次離房首讀恰有小明且 ready=false。小美 201，兩席均未準備。重播 200 原 receipt、room=null，首讀仍是小明與小美兩席。最後加入 404 ROOM_NOT_FOUND
- **必須不變**：第一次離房前的小明 ID 及房碼保留至最後一人離開
- **預期 Red**：小美加入前首讀仍有小華或小明仍 ready=true，或最後離開後舊房碼仍可加入
- **需求依據**：FR-007、FR-016、US1-7

#### BE-13 同步已確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止對手讀到未確認或舊盤
- **前置條件**：Fixture「一手盤」
- **輸入**：小明與小華在 T 各同步一次
- **觀測通道**：兩份 HTTP 快照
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
- **前置條件**：環境「身分」，兩頁開局
- **輸入**：先手在欄 1 下第 1 手，在後手已看到可落子後，保留同房另一份第 1 手同步回應；後手在欄 2 下第 2 手，讓第 2 手較高 revision 的有效快照先抵達並呈現；再交付保留的較低 revision 回應，交付到首次畫面觀測期間不交付其他回應
- **觀測通道**：較低 revision 回應處理期間及其後首次可見棋盤、手數、行棋者與欄控制
- **預期輸出**：仍為二手，輪先手
- **必須不變**：較高 revision 已呈現的盤面與按鈕狀態
- **預期 Red**：舊回應後只剩一手
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至棋盤
- **意圖**：防止線上入口破壞原模式
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：各自從首頁點「同機雙人」及「人機對戰」。同機依序點欄 1、2，人機先於可行棋時點欄 1
- **觀測通道**：畫面席位、棋步和控制
- **預期輸出**：同機兩手依紅黃輪替。人機顯示玩家與電腦，電腦行棋期間停用輸入且完成一手
- **必須不變**：當前模式維持
- **預期 Red**：無法落第一手，或電腦行棋期間接受玩家輸入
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

#### FE-05 加入拒絕顯示原因

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人加入表單
- **意圖**：防止無法加入時只顯示通用錯誤而無法辨識原因
- **前置條件**：環境「身分」「資料庫」，獨立情境一為空庫，情境二用 Fixture「雙席等候」
- **輸入**：小美選「線上雙人」，填「暱稱」小美。兩情境分別填「房碼」K7M4PX 或雙席房畫面房碼，按「加入房間」
- **觀測通道**：小美的加入表單訊息與房間畫面
- **預期輸出**：兩情境分別顯示「找不到房間，或房碼已失效」及「房間已滿」，均留在入房表單
- **必須不變**：無，入房前小美未持有該房席位
- **預期 Red**：情境二只顯示找不到房間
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

依 research.md §3–4、plan.md「系統介面盤點」B3 與 OpenAPI 總述。公開評估和唯讀資料在 DB-02 可用；獨立 Store 的 sync、play、leave 分別於 DB-03～DB-05 待驗證，HTTP 保留原案例。以下同一列共用候選的理由，各案例仍按所列角色和時間分別驗證。

| 情境 | 執行該操作的公開候選與選擇 | 其他寫入與首讀 |
| ---- | ---- | ---- |
| DB-02 延後評估，無來訪者，T+60 | 定時評估或 Store.assessRooms(Clock) 都依期限評估，採停 HTTP 後的獨立 Store。OnlineRoom.evaluate 能驗歷史判定，無提交；OnlineRoom.finish 直接指定結果，無判定。同步帶入座位及續期資格，和無來訪評估不同 | 停服務排除排程及瀏覽器；評估返回便唯讀 savedGame、members，再做第二次評估 |
| BE-14、BE-16～18 同步，分別為可返回、本人到期對手在線、一方到期後仍有資格的對手返回、雙方到期 | HTTP sync 與 Service.sync 帶原 Bearer；Store.sync 帶對應 tokenHash、房 ID、Clock，共用同房評估及續期交易，DB-03 隔離驗證上述順序。OnlineRoom.checkIn 可按角色運算但不能驗憑證、保存或 HTTP 受限快照；evaluate 與 assessRooms 無來訪者，不能續期 | 排程或其他同步可先寫終局；另一席同步可改門檻。保存首讀用 savedGame、members，另保留 HTTP 查回快照；房外拒絕仍以 BE-14 為證 |
| BE-15、BE-19、BE-21、BE-26 行棋，分別為對手滿 5 秒、輪到的本人已滿 30 秒、輪到的本人仍具資格但暫離、輪到且仍在線的本人面對已到期對手 | HTTP moves 與 Service.play 帶原 Bearer；Store.play 可重現相同房、席、手、欄、操作 ID 與業務時點，DB-04 驗拒絕或落子及提交。OnlineRoom.play 的入參無憑證或時間，addMove 直接新增棋步，均無法驗完整條件 | 同步可解除暫停，排程或其他受期限約束的命令可先保存裁定。首讀 savedGame、members；HTTP 仍驗拒絕碼與真實授權 |
| BE-20、BE-22、BE-25 離房，分別為本人已到期、自己仍具資格且暫離未有終局、自己仍具資格且歷史逾時已生效 | HTTP leave 與 Service.leave 保留原憑證與收據；Store.leave 接同一席 tokenHash、請求摘要及 Clock，DB-05 以三種時序驗持久結果與有效席；OnlineRoom.resign 無憑證、期限交易、席位釋出及收據 | 同步可把暫離者變成在線並裁定其勝；排程可在有效離房前先保存歷史勝局，掩蓋離房漏評估。首讀 savedGame、members 先於重播、同步或其他操作 |
| BE-23 原落子重播、BE-24 原建房與加入重播、BE-27 原準備重播 | HTTP 與對應 Service.play、create、join、ready 保留原授權及操作；Store.play、registerRoom、joinRoom、ready 有原主體、操作 ID 和請求摘要。公開摘錄未證實重播能於同一命令內評估、提交並回原收據與受限快照。保留 HTTP，DB-02、DB-04 只驗各自評估及新落子，無法抵用重播 | 排程、同步可先存 timeout，原收據仍可能正確，需首讀及排除先寫。createRoom、addMember 和 addMove 不含重播身分與收據條件。保存時間與棋步先由 savedGame、members 取證 |
| FE-06 瀏覽器斷線、恢復及離房 | 以原分頁操作。HTTP 可驗真實授權及狀態，Store 或領域僅驗資料效果，無法替代原頁重整、提示或鎖盤 | 兩頁輪詢或定時評估可寫裁定，本案驗使用者可見結果；逾時及離房寫入來源沿用對應獨立切片的證據範圍 |

#### DB-02 延後評估按到期時點持久裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止延後評估以處理當下的在線狀態作廢原已生效勝局
- **前置條件**：Fixture「一手盤」。在 T+29 透過已驗證的 B3 同步小華，確認最後在線為 T、T+29。停止 HTTP 服務並保留資料庫，再將獨立 Store 評估時間設定為 T+60
- **輸入**：以 Clock=T+60 呼叫 assessRooms；另以同時刻再次呼叫一次
- **觀測通道**：各次評估後第一個獨立唯讀 savedGame 與 members
- **預期輸出**：首次保存 timeout、小華勝；再次仍取同一裁定
- **必須不變**：原棋局 ID、第 1 手、兩席最後在線
- **預期 Red**：首次讀到 void，或第二次評估改判
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-03 獨立同步提交期限判定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步回傳正確狀態卻漏存應有的續期或裁定
- **前置條件**：Fixture「一手盤」，以已驗證的 B3 同步建立各列小華最後在線，最後一次同步後、跨關鍵門檻前停止 HTTP，保留原庫，獨立 Store 全程無排程或其他寫入
- **輸入**：對原房 ID 呼叫 sync，以原席 tokenHash 和 Clock 按列傳入。小華最後在線 T+28 時，小明於 T+29.999 同步；小華最後在線 T+29 時，小明於 T+30 或 T+30.001 同步；小華最後在線 T+10 時，小明於 T+30 同步再由小華於 T+31 同步；另用 T+10 前提由小明分房於 T+39.999、T+40、T+40.001 各同步一次；兩人最後在線均 T 的另房由小明於 T+30 同步
- **觀測通道**：每次 sync 返回後、下一操作前，以獨立連線首次 savedGame、members
- **預期輸出**：依輸入順序，首列仍 in_progress 且僅小明更新至 T+29.999；次列 timeout、小華勝且兩席時間原值；第三列首讀 in_progress、兩席時間原值，次讀 timeout、小華勝且小明時間維持原值；第四列依序為 in_progress、void、void，末列 void，各席時間原值；void 無勝方
- **必須不變**：兩席識別、原棋局 ID 和第 1 手
- **預期 Red**：Store 返回終局而獨立首讀仍 in_progress，或過期原席時間被改到請求時點
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### DB-04 獨立行棋提交截至操作時點的判定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止行棋判定漏套已生效的離線期限
- **前置條件**：Fixture「一手盤」或下列指定的「空盤」。用已驗證的 B3 建立各列時間，最後一次同步後、跨門檻前停止 HTTP，保留原庫且不啟動排程
- **輸入**：在原房與棋局 ID，用合法原席 tokenHash、新操作 ID 與標準化摘要呼叫 play。小華最後在線 T+4，分別在 T+4.999、T+5、T+5.001 走第 2 手欄 2；另用空盤，小華最後在線 T+29，輪小明於 T+30 嘗試第 1 手欄 1；一手盤，小華最後在線 T+10，小華於 T+31 嘗試第 2 手欄 2；另用一手盤，小華最後在線 T+29，小華於 T+30 嘗試第 2 手欄 2
- **觀測通道**：每次 play 完成或拒絕後、任何其他命令前，以獨立連線首次 savedGame、members
- **預期輸出**：第一列保存第 2 手；接下來兩列只保留第 1 手、in_progress；空盤列保存 timeout、小華勝且無棋步；第五列只保留第 1 手、in_progress 且無勝方；末列 timeout、小華勝且保留原第 1 手
- **必須不變**：原棋局與先手、各列原先存在的棋步及兩席最後在線
- **預期 Red**：被拒的空盤列首讀仍 in_progress，或達 5 秒的列已保存第 2 手
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### DB-05 獨立離房依先前已生效的裁定提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房一律認輸或拒絕後沒有提交應有的裁定
- **前置條件**：Fixture「一手盤」。以已驗證的 B3 同步建立各列小華最後在線；在跨到期門檻前停止 HTTP 並保留原庫。獨立 Store 不啟動排程
- **輸入**：各列以原房 ID、來訪者 tokenHash、新 operationId、離房摘要及 Clock 呼叫 leave。小華最後在線 T+29 時，小明於 T+30 離房；小華最後在線 T+10 時，小華於 T+31 離房；小華最後在線 T+29 時，小華分房於 T+30、T+35 離房
- **觀測通道**：每次 leave 完成或拒絕後、任何其他命令前，以獨立連線首次 savedGame、members
- **預期輸出**：首列保存 timeout、小華勝、兩席都在；第二列保存 resignation、小明勝且只剩小明有效席；末兩列保存 timeout、小華勝且只剩小明有效席
- **必須不變**：原棋局 ID、原棋步及仍在席成員的最後在線
- **預期 Red**：拒絕後仍 in_progress，或 T+35 離房改判 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### BE-14 期限內原身分同步復原

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止期限前返回失去原席或棋局
- **前置條件**：Fixture「一手盤」。T+28 小華先同步
- **輸入**：小明在 T+29.999 以原憑證 POST sync；另房同一排程以不同憑證小美請求 sync
- **觀測通道**：回應及首次 members、savedGame
- **預期輸出**：小明 200、playing，原 youMemberId、game.id、已確認一手、輪小華，僅小明 lastSeenAt=T+29.999；小美 403 ROOM_FORBIDDEN，回應無房間資料，首讀兩席最後在線原值
- **必須不變**：盤面、回合及小華在線時間
- **預期 Red**：期限內回應禁止續局，或房外回應透露房間資料
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-15 五秒門檻停止落子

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

#### BE-16 達三十秒禁止以同步續期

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

#### BE-17 稍後返回使仍具資格者獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止一方到期而另一方暫離時提前裁定
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+30 小明同步，立即保存值唯讀；T+31 小華同步，再立即唯讀
- **觀測通道**：兩回應及各回應後第一個 savedGame、members
- **預期輸出**：首次 200 paused、in_progress、canAct=false，雙方時間原值；第二次 200 finished、timeout、小華勝，首讀已保存且小明最後在線維持 T
- **必須不變**：棋局 ID、棋步，小明最後在線 T
- **預期 Red**：首次已判勝或小華合法返回後未裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-18 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止逾時後同步仍讓任何一席續期
- **前置條件**：Fixture「錯開期限」，小明、小華均不再確認在線
- **輸入**：獨立房中小明於 T+39.999、T+40、T+40.001 各請求同步；另房兩人皆最後在線 T，T+30 小明同步
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：39.999 為 paused、in_progress。其餘皆 finished、void、winnerMemberId=null，首讀已保存 void；所有小明回應 canAct=false
- **必須不變**：原棋步及兩席最後在線
- **預期 Red**：最後一席達期限仍等候或錯判任何一方獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-19 遭拒落子仍須提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止落子拒絕把已應生效的裁定一併回滾
- **前置條件**：Fixture「空盤」，輪小明；T+29 小華同步取得在線狀態
- **輸入**：T+30 小明以原 gameId、turnNumber=1、columnNumber=1 新送落子
- **觀測通道**：HTTP 回應，任何其他業務請求之前立即唯讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，第一讀已保存 timeout、小華勝，moves 空
- **必須不變**：棋盤為空，兩席 lastSeenAt 分別為 T、T+29
- **預期 Red**：拒絕正確但首次保存值仍為 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-20 到期離開拒絕仍須裁定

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

#### BE-21 有資格但暫離者不能以落子返回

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

#### BE-22 有資格但暫離者可直接認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止把尚可續局者的直接離房當成返回獲勝
- **前置條件**：Fixture「錯開期限」
- **輸入**：在 T+31 由小華以新 ID 主動離房，同命令再重送
- **觀測通道**：首次 HTTP 回應後立即 savedGame、members，然後重送
- **預期輸出**：200，首讀 resignation、小明勝，小華已離席；重播 200、原 receipt、room=null
- **必須不變**：第 1 手、小明時間 T
- **預期 Red**：保存 timeout、小華勝，或保留小華有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### BE-23 到期後原落子收據仍可重取

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止成功操作的逾期重播漏存裁定或重做操作
- **前置條件**：Fixture「對手在線」；另以「錯開期限」重跑
- **輸入**：T+30 小明重送原第 1 手的 gameId、turnNumber=1、columnNumber=1 與原 operationId
- **觀測通道**：回應後首讀 savedGame、members
- **預期輸出**：均為原 200、原 receipt；前列 room.status=finished、timeout、小華勝並已保存，後列 room.status=paused、in_progress；均 canAct=false、messages=[]
- **必須不變**：第 1 手、房/棋局識別、雙方最後在線
- **預期 Red**：回新收據，或終局回應正確但首次讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-24 到期原建房與加入重播保留 201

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

#### BE-25 逾時已生效後有效離房

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止有效離房覆寫已生效的逾時勝方
- **前置條件**：Fixture「對手在線」
- **輸入**：小華在兩獨立房分別於 T+30、T+35 以新操作 ID 直接離開。後列在小明到期時仍在線，處理離房時已暫離但仍有資格
- **觀測通道**：HTTP 回應及首次 savedGame、members，先於任何同步或重播
- **預期輸出**：兩列均 200，首讀保存 timeout、小華勝且只剩小明有效席，另見 DB-05 對相同時點的歸因
- **必須不變**：原棋步與棋局
- **預期 Red**：結果成為 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-26 已在線的當前玩家不能在逾時終局後行棋

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止仍有資格且輪到的對手在逾時勝局確立前插入一手
- **前置條件**：Fixture「對手在線」，小華原應走第 2 手
- **輸入**：T+30 小華以自己的原憑證、新 ID、原 gameId、turnNumber=2、columnNumber=2 送出落子
- **觀測通道**：HTTP 回應；任何其他請求前首次 savedGame、members
- **預期輸出**：409 GAME_FINISHED；首讀為 timeout、小華勝，只有原第 1 手；DB-04 相同資料列另驗持久結果
- **必須不變**：原棋局、原棋步及兩席最後在線
- **預期 Red**：回 200 保存第 2 手，或拒絕後首次唯讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-27 到期仍可重取原準備收據

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame、members
- **意圖**：防止重播原準備時因到期而漏回成功收據
- **前置條件**：Fixture「對手在線」，保留小明原準備的 operationId 和回應
- **輸入**：T+30 由小明對原房以原憑證重送該 operationId
- **觀測通道**：HTTP 回應及首次 savedGame、members，先於任何同步
- **預期輸出**：原 200 及原 receipt；room.status=finished、canAct=false、messages=[]；首讀保存 timeout、小華勝
- **必須不變**：原兩席、棋局、棋步與兩席最後在線
- **預期 Red**：重送回 403，或仍未保存應有終局
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### FE-06 隔離後原席恢復及逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／兩頁同步與原頁重整
- **意圖**：防止斷線後失去已確認盤面或未顯示裁定
- **前置條件**：環境「身分」「時間」，每個分支各用兩獨立頁面及新房，兩頁完成準備；續局和逾時分支各先重做步驟 1
- **輸入**：
  1. 先手在欄 1 下一手。隔離先手連線，保持後手在線，推至先手最後在線滿 5 秒；後手查看欄 2 並嘗試操作。
  2. 續局房在先手最後在線後 20 秒內，關閉 HTTP 服務後以同資料庫重啟，恢復先手連線並重新整理同頁，等待同步。
  3. 逾時房保持隔離至先手滿 30 秒，先以最後在線紀錄確認後手在該門檻時距最近同步未滿 5 秒，讓後手繼續同步；再接回先手。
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

- BE-28～30 的訊息寫入由 HTTP POST 執行，GET 可獨立查看行為結果且不續期、不寫棋局。同步也回傳訊息，但更新在線與可能裁定，因此不作訊息寫入的首讀。發訊收據僅驗此一操作，列表才能驗數量及順序。BE-28 保留同庫重啟與首次 GET 以揭露執行期快取遺失；FE-07、FE-08 保留畫面以驗順序、原席及文字呈現。
- BE-33 到期新發訊、BE-34 仍具資格的暫離玩家發訊、BE-36 到期原發訊重播，皆用各自的 B4 POST 角色及時點。研究沒有對應公開 Service 或 Store 發訊命令。OnlineRoom.evaluate 和 Store.assessRooms 可先產生相同終局，但無聊天室認證、發訊、收據或原命令交易。採 savedGame、members 首讀，先於 GET 列表或同步；排除或記錄排程與同房其他寫入者後方能歸因。
- BE-35 的 GET 驗到期者無權讀，並在後續同步前先查看留存狀態。同步及過期重播同樣遮蔽訊息，但會依各自合約評估；該效果分別由 BE-35 與 BE-36 驗證。BE-36 仍具資格的對手在尚未到期時才可讀清單，讀者固定小華，與原收據的發起者小明不同。

#### BE-28 發訊保存原文字及順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內訊息遺失內容或順序
- **前置條件**：Fixture「一手盤」
- **輸入**：小明發 messageText=你好，小華發 messageText=輪到你。兩人各 GET；停止 HTTP 服務以同庫重啟，兩人各再 GET
- **觀測通道**：各 HTTP 回應，首次列表及重啟後列表；唯讀 savedGame
- **預期輸出**：兩次 200，第一、第二則 sequenceNumber 分別為 1、2；每份列表順序為小明的「你好」、小華的「輪到你」，senderMemberId 各為原席。重啟後列表相同
- **必須不變**：棋步、棋局及行棋順序
- **預期 Red**：重啟後少一則或次序倒轉
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-29 房外拒絕讀寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET 及 POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼替代原席位憑證
- **前置條件**：Fixture「首則訊息」，小美知道房碼與房 ID，使用另一個憑證
- **輸入**：小美 GET 後 POST messageText=外來訊息
- **觀測通道**：兩份回應，之後小明 GET 列表
- **預期輸出**：皆 403 ROOM_FORBIDDEN，房外回應不含訊息及房內狀態資料
- **必須不變**：小明列表仍只有「你好」
- **預期 Red**：小美取得列表或小明列表新增外來訊息
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-30 聊天碼位上限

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

#### BE-31 拒絕純空白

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

#### BE-32 同一訊息只保存一次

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

#### BE-33 到期後拒絕新發訊仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止被拒發訊延後已應生效的逾時裁定
- **前置條件**：Fixture「對手在線」，T+29 之後兩人先無其他操作
- **輸入**：T+30 小明送 messageText=仍在線
- **觀測通道**：回應後首次 savedGame、members，再由小華 GET 訊息
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；列表空
- **必須不變**：棋步與兩席最後在線
- **預期 Red**：回 403 但第一讀仍 in_progress，或訊息已寫入
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-34 暫離未到期發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止具資格的暫離者因聊天被當成回來
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+31 小華發 messageText=仍在等待；T+40 小明用原憑證同步
- **觀測通道**：發訊及其後首次 savedGame、members，續以同步回應
- **預期輸出**：發訊 200、room.status=paused，首讀 game.result=in_progress 且小華仍 T+10，之後同步回 void
- **必須不變**：第 1 手與兩席最後在線
- **預期 Red**：發訊後小華被判 timeout 勝或時間改為 T+31
- **需求依據**：FR-010、FR-012、US2-4

#### BE-35 到期不可讀聊天列表

- **類型**：TDD Slice
- **介面／seam**：B4、B3／GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**：防止逾期身分從列表或同步取得聊天
- **前置條件**：Fixture「首則訊息」，T+29 小華確認在線
- **輸入**：T+30 小明 GET 聊天清單，立即以獨立連線首讀 savedGame、members，再以同憑證同步
- **觀測通道**：兩份回應、GET 前及 GET 後首次唯讀 savedGame、members。棋局比對需要能排除其間定時寫入，最後在線仍使用各次唯讀值
- **預期輸出**：GET 403 ROOM_FORBIDDEN 且無任何訊息；同步 200、finished、canAct=false、messages=[]
- **必須不變**：原有訊息順序，由小華仍可讀「你好」；GET 前後原兩席最後在線及保存棋局一致，先於同步比對
- **預期 Red**：GET 透露內容、在無其他寫者時改寫首讀的棋局或最後在線，或同步 messages 含「你好」
- **需求依據**：FR-010、FR-013、US3-2

#### BE-36 到期可重播本人發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止重播收據時恢復已過期的聊天權限
- **前置條件**：Fixture「首則訊息」，對手小華分兩房分別在 T+29、T+10 同步
- **輸入**：T+30 小明重送首則訊息原 ID 與 messageText=你好
- **觀測通道**：HTTP 回應後立即 savedGame、members；小華 GET 驗證清單
- **預期輸出**：兩房回原 200、原 receipt.message、room.canAct=false、room.messages=[]；分別為已保存 timeout 小華勝及等待 in_progress。小華列表均僅有一則原訊息
- **必須不變**：原訊息序號、棋步、兩席最後在線
- **預期 Red**：重播傳出整串訊息，或首讀漏存已生效 timeout
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### FE-07 兩頁聊天與房外隔離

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

#### FE-08 聊天室以純文字呈現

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

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功落子至前景對手看到同手與新回合 ≤2 秒 | NFR 驗證 | NV-01 | 用兩頁及真服務量測，避免以凍結時鐘替代瀏覽器更新時間 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、FE-05 |
| FR-003 | US1 | BE-04、FE-01 |
| FR-004 | US1 | BE-05、BE-13、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-05、BE-06、BE-07、BE-08、BE-09、BE-11、DB-04、BE-15、BE-19、BE-21、BE-26 |
| FR-006 | US1 | BE-10、BE-11、FE-01 |
| FR-007 | US1 | BE-12 |
| FR-008 | US2 | DB-05、BE-20、BE-22、BE-25、FE-06 |
| FR-009 | US2 | DB-04、BE-15、BE-21、FE-06 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、FE-06、BE-33、BE-34、BE-35、BE-36 |
| FR-011 | US2 | DB-03、BE-14、FE-06 |
| FR-012 | US3 | BE-28、BE-30、BE-32、BE-34、FE-07 |
| FR-013 | US2、US3 | BE-16、BE-23、BE-24、BE-27、BE-29、BE-30、BE-31、BE-33、BE-35、BE-36、FE-07 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、BE-05、BE-10、DB-02、DB-03、DB-04、DB-05、BE-14、BE-16、BE-17、BE-18、BE-26、FE-06、BE-28、BE-32、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-04、BE-05、BE-11、BE-12、DB-02、DB-05、BE-19、BE-20、BE-22、BE-23、BE-24、BE-25、BE-27、BE-29、BE-32、BE-33、BE-36 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-05 |
| SC-004 | US3 | BE-28、FE-07 |
| SC-005 | US3 | BE-28、BE-29、FE-07 |

FR-002、FR-005、FR-007、FR-016 的細分拒絕、持久副作用與操作收據由後端觀測，前端案例負責實際使用路徑與可見狀態。FR-017、FR-018 只有前端可直接觀察。NFR-001、SC-001、SC-002 的見證是雙頁畫面。HTTP/Store 規則與 BrowserContext 互補，逐項依表列證據。

## 風險與未涵蓋

- 實作接線未執行驗證。research.md §3–4 的參考 Clock、首手與定時評估提供規劃依據；需確認真正注入及可隔離條件。
- HTTP 服務的 online 定時評估會獨立觸發，無已查證的停用或寫入歸因控制（research.md §3–4）。BE-16～20、BE-22～27、BE-33、BE-35～34 仍驗 HTTP 契約及首讀可見的保存值；若排程可能於命令或 GET 前後先寫，首讀無法證明該命令單獨提交或 GET 本身未寫。DB-02～05 的獨立環境可驗各自的持久效果，HTTP 授權、傳輸、錯誤映射和原收據仍由原整合案例驗證。沒有獨立發訊或准入重播能力的證據，保留其命令交易歸因未涵蓋。等待房狀態沒有獨立公開唯讀房間查詢，等待斷言使用操作快照、原棋局和最後在線；不能由 savedGame 推論已提交獨立的房間狀態更新。
- DB-05 的 members 只呈現有效席，釋位後原席的最後在線無法直接由此讀出。已讀到的裁定與仍在席者時間可驗；要證明離席者未曾在同一交易內續期，缺少涵蓋歷史席位且不改寫結果的公開觀測。
- 既有人機細節沒有完整可執行參考，僅覆蓋模式入口、輪替、電腦期間禁操作及落子。API Error.message 未提供全部字串，使用 code 或 UI 規劃的可見文字。
- 部分寫入的故障注入與可分辨真正交易重疊的控制尚未證實。先驗證提交後的一致結果，保留相應歸因限制。
