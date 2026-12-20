# 測試計劃：四子棋線上雙人對戰

**Spec**: [spec.md](project/specs/001-connect-four-online/spec.md) | **Plan**: [plan.md](project/specs/001-connect-four-online/plan.md)
**依據**: 同目錄的 techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。

## 測試範疇

- **納入**：房間、棋局、重連、聊天、操作收據、持久化及既有模式入口，含 NFR-001。
- **不納入**：公開配對、會員、排行榜、對戰技能、線上再戰、單方重開、跨裝置接管與歷史對局清單，依 spec Out of Scope。FR、NFR、SC 全數納入。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O1/O5、§4–5 | US1、US3 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2、US3 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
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
- **請求**：每案的新操作依輸入順序使用 UUID `00000000-0000-4000-8000-000000000001` 起的連號值，重播沿用原請求的 `operationId`。文字中的房、棋局、成員識別和房碼取建立回應。Store 測試的請求摘要取對應動作、目標與輸入的標準化摘要；重播沿用該原請求的表示。Store 離席的 members 每筆以有效席 ID 辨識。
- **隔離**：HTTP 案關閉瀏覽器輪詢，從基準到首讀不送未列出的同房命令。參考 OnlinePresenceScheduler 在 online profile 每秒評估，固定 Clock 仍可能執行排程。research.md §3–4 未證實停排程、可控屏障或可讀寫入來源。只有證明此期間無其他寫入，或獨立證明順序與寫入來源時，HTTP 首讀才可歸因於受測命令。
- **獨立交易**：依 research.md §3–4，用已驗證的 HTTP 在同一隔離 MySQL 準備資料，到指定最後在線時刻即停止 HTTP context 及排程，確認無在途寫入。前進關鍵時間前先讀 savedGame、members 驗基準。保留原席雜湊、原命令 ID、輸入摘要及初始回應。之後只執行所列公開 Store 命令及另連線唯讀。參考 OnlineTestEnvironment 提供同庫連線，Store 可直接接受該連線來源；正式命令接線與交易效果待實作驗證。
- **本機雙頁**：前端 5194、後端 8194，兩前景頁均連線且不加網路延遲。依 research.md §2。

## Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 原席等候 | 小明一席 | 小明 POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華 | 原席等候，小華 POST /api/online/rooms/join，code=原房碼，nickname=小華 | US1 BE-03 之後 |
| 補位等候 | 小明與補位小美 | 雙席等候，小明 POST ready，小華 POST leave；確認釋位後小美以原房碼 POST join，nickname=小美 | US1 BE-14 之後 |
| 空盤 | 小明先手 | 雙席等候，兩席依序 POST /api/online/rooms/{roomId}/ready | US1 BE-06 之後 |
| 一手盤 | 欄 1 底列小明一子，輪小華第 2 手 | 空盤，小明 POST /api/online/rooms/{roomId}/moves，turnNumber=1、columnNumber=1、gameId=空盤棋局 | US1 BE-07 之後 |
| 同時到期 | 一手盤，兩席最後在線均為 T | 在 T 完成「一手盤」並停止兩席請求 | US1 BE-07 之後 |
| 空盤對手在線 | 輪小明，兩席最後在線為 T、T+29 秒 | 空盤，小華於 T+29 POST /api/online/rooms/{roomId}/sync | US1 BE-17 之後 |
| 錯開期限 | 小明 T、小華 T+10 秒，輪小華 | 一手盤，T+10 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-17 之後 |
| 對手在線 | 小明 T、小華 T+29 秒，輪小華 | 一手盤，T+29 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-17 之後 |
| 反向在線 | 一手盤，小華 T、小明 T+29 | 一手盤，T+29 只由小明以原憑證 POST /api/online/rooms/{roomId}/sync | US1 BE-17 之後 |
| 首則訊息 | 小明說「你好」，輪小華 | 一手盤，小明 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-32 之後 |

## 測試案例

比對方式

- 「等於」「相同」「不變」指對應值深度相等，包含棋盤各格、訊息欄位和順序。比對持久資料時以首個公開唯讀結果為準。終局鎖盤指七個欄控制均停用。
- 「只有」「恰好」比較數量及列明的完整集合，明示順序時逐項比較。「含」指指定值存在，未指定欄位可有其他內容。「空」依型別為 null、空清單或空盤全部 null。
- 棋步欄從左 1 起，列從底 1 起。快照盤面由頂列往底列比較，第一手由先手下，逐手交替。欄序的第 n 項使用 turnNumber=n。
- 「新命令」使用新操作 ID；相同請求重送比較原狀態及 receipt，room 依本次可見狀態斷言。所有 HTTP 狀態碼和欄位依 OpenAPI，畫面原文依 ui/plan.md §4–5。
- 「首讀」指受測回應或 Store 呼叫結束後、任何其他業務命令前的另連線公開讀取。savedGame 讀已提交的棋局、棋步、裁定及勝方，moves 只讀已確認棋步，members 只讀有效席、準備及在線時間。三者無業務寫入（research.md §3）。GET messages 按合約不改棋局或在線，只能由有權席讀清單。sync 可能續期及裁定，不能作保存首讀。棋局尚未裁定時 winner 為空。「不含」檢查整份回應無受保護資料；「原收據」逐欄比對首次成功回應。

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
- **觀測通道**：兩次 HTTP 回應，各自結束即以 members 讀原房
- **預期輸出**：兩次均 201，receipt、room.id、code、youMemberId 相同
- **必須不變**：原房 members 僅小明一席，原 ID、座位及房碼相同
- **預期 Red**：第二次回另一個 room.id
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 相同操作 ID 拒絕改名

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止不同請求冒用原建房收據
- **前置條件**：Fixture「原席等候」
- **輸入**：小明以原 operationId 改送 nickname=小華
- **觀測通道**：HTTP 回應及原房 members
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原席 ID、暱稱小明及座位
- **預期 Red**：以改過的輸入取得 201 與原收據
- **需求依據**：FR-016

#### BE-03 競爭最後座位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止兩人搶同一座位都獲准
- **前置條件**：Fixture「原席等候」
- **輸入**：小華、小美各用自己暱稱及 code=原房碼同時送出
- **觀測通道**：兩個競爭回應完成即另連線 members，任何重試之前
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。兩名成員分別為小明和成功方
- **必須不變**：小明的 ID 和 seat
- **預期 Red**：兩個 201 或保存第三席
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-04 原加入重播只保留原席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止重試已成功的加入命令另分配席位
- **前置條件**：Fixture「雙席等候」，保留小華加入所用 operationId、原 201 與完整 receipt
- **輸入**：小華以同一憑證重送原 code、nickname=小華 及原 operationId
- **觀測通道**：重播回應與首讀 members
- **預期輸出**：原 201、原 receipt，room.youMemberId 為原小華席
- **必須不變**：原房碼、小明及小華席與各自的 ID
- **預期 Red**：回 ROOM_FULL 或原成員 ID 改變
- **需求依據**：FR-001、FR-016、US1-1

#### BE-05 失效房碼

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

#### BE-06 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame
- **意圖**：防止重複準備重建棋局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明先準備；小華準備與同 ID 重送並行；再由小華用新 ID 準備
- **觀測通道**：小明首個回應後先讀 savedGame；雙席準備與同 ID 重送完成後再首讀，然後才送新 ID 並再讀
- **預期輸出**：小明準備後 waiting、game=null，savedGame 為空。雙席準備後只讀到一局，回應同 game.id、空盤、moveCount=0、先手與當前玩家均小明；同 ID 回原 receipt，新 ID 後仍是同一局
- **必須不變**：原房碼與兩席 ID
- **預期 Red**：重播後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 同一手並行只生效一次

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

#### BE-08 非當前玩家拒絕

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

#### BE-09 錯誤回合拒絕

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

#### BE-10 越界欄拒絕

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

#### BE-11 滿欄拒絕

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

#### BE-12 依連四或滿盤裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止依最後一手得到錯誤終局
- **前置條件**：Fixture「空盤」，每組獨立
- **輸入**：以正確 gameId 及各手 turnNumber 輸入欄序。
  - 直：1,2,1,2,1,2,1。橫：1,7,2,7,3,6,4。
  - 斜：1,2,2,3,7,3,3,4,7,4,6,4,4。反斜：7,6,6,5,1,5,5,4,1,4,2,4,4。
  - 和局：6,4,3,6,7,1,7,6,6,4,3,2,5,1,4,4,2,5,5,2,4,2,4,5,1,6,5,1,1,6,2,3,2,1,3,3,3,7,7,5,7,7。
  - 滿盤連四：1,3,5,5,5,4,2,3,7,5,6,2,1,6,5,3,4,5,6,4,7,1,4,4,2,1,6,1,2,4,3,2,7,2,3,7,1,7,3,7,6,6
- **觀測通道**：末手前先讀 savedGame；末手回應及立即另連線首讀
- **預期輸出**：末手前保存值 in_progress、無勝方且恰少末手。末手 200、status=finished、turnNumber 和 currentMemberId 為 null。直、橫、兩斜均 connect_four 且小明勝；和局 draw 無勝方；滿盤連四 connect_four 且小華勝。moveCount 等於欄序長度且裁定已保存
- **必須不變**：棋局 ID、先手及較早棋步
- **預期 Red**：滿盤連四被判 draw，或斜線仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-13 終局後禁止落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止連四終局被新落子覆蓋
- **前置條件**：Fixture「空盤」，依欄 1,2,1,2,1,2,1 形成小明直連四
- **輸入**：小華送原 gameId、turnNumber=8、columnNumber=2
- **觀測通道**：回應及首次 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七步、connect_four、小明勝
- **預期 Red**：接受第 8 手或變更結果
- **需求依據**：FR-005、FR-006、US1-5

#### BE-14 等候離房釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止等待中的席位未因離房而釋出
- **前置條件**：Fixture「雙席等候」，小明準備一次
- **輸入**：小華以新 ID 離開；先讀 members，再讓小美用原房碼和暱稱小美加入
- **觀測通道**：離開回應及立即 members，之後小美加入回應
- **預期輸出**：小華離開 200，首讀 剩原席小明且 ready=false；小美加入 201 且兩席未準備
- **必須不變**：首次離房前的小明 ID 和原房碼
- **預期 Red**：小美加入前小華仍有席或小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-15 最後一席離開後房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止空房仍接受舊房碼
- **前置條件**：Fixture「原席等候」
- **輸入**：小明以新操作 ID 離開，立即讀席；小華再以該房碼、新操作 ID、nickname=小華 加入
- **觀測通道**：離開後首讀 members 及 HTTP 加入回應
- **預期輸出**：首讀空清單，加入回 404 ROOM_NOT_FOUND
- **必須不變**：無，原房末席應移除
- **預期 Red**：小華以舊房碼取得 201
- **需求依據**：FR-007、US1-7

#### BE-16 退房重播保持補入者席位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.members
- **意圖**：防止原離房命令重播釋出新人席
- **前置條件**：Fixture「補位等候」，保留小華原離房 ID 及 receipt
- **輸入**：小華以原憑證與原 operationId 重送離房
- **觀測通道**：HTTP 回應及首讀 members
- **預期輸出**：原 200、原 receipt、room=null
- **必須不變**：members 恰為小明、小美及原各自 ID 和座位
- **預期 Red**：小美有效席消失
- **需求依據**：FR-016

#### BE-17 同步已確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3、D2／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.moves
- **意圖**：防止對手讀到未確認或舊盤
- **前置條件**：Fixture「一手盤」
- **輸入**：小明與小華在 T 各同步一次
- **觀測通道**：兩份 HTTP 快照；同步前與各回應後讀 moves
- **預期輸出**：兩份 200 具有相同 room.id、game.id、board、moveCount=1、turnNumber=2、currentMemberId=小華；youMemberId 分別為各自原席
- **必須不變**：moves 只含原 gameId 的第 1 手欄 1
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
- **輸入**：同房先交付 2 手、revision 9 的有效快照，確認畫面已渲染二手且輪先手；後交付 1 手、revision 8 的快照，在首次觀測前隔離其他更新回應
- **觀測通道**：revision 9 已渲染時與 revision 8 處理後、下一回應前的棋盤、手數、行棋者與欄控制
- **預期輸出**：仍為二手，輪先手
- **必須不變**：版本 9 已呈現的盤面與按鈕狀態
- **預期 Red**：舊回應後只剩一手
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至棋盤
- **意圖**：防止線上入口使同機輪替失效
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：點「同機雙人」，兩席依序點欄 1、2
- **觀測通道**：畫面席位、棋步和控制
- **預期輸出**：欄 1、2 底列各一顆，兩手紅黃輪替，下一手輪紅方
- **必須不變**：當前模式維持
- **預期 Red**：第二手仍為紅棋
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至棋盤
- **意圖**：防止電腦回合接受玩家輸入
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：點「人機對戰」，玩家可行棋時點欄 1；電腦處理期間嘗試欄 2
- **觀測通道**：畫面席位、棋盤及欄控制
- **預期輸出**：顯示玩家及電腦，玩家第一手確認後停用欄控制，電腦完成恰一手
- **必須不變**：原玩家棋子位置及人機模式
- **預期 Red**：電腦走棋前可從欄 2 再放一顆玩家棋
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤視覺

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

#### NV-01 本機雙頁兩秒同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／落子成功至對手棋盤更新
- **意圖**：防止前景對手超過兩秒才看見確認棋步
- **前置條件**：環境「本機雙頁」「身分」，兩頁開局
- **量測步驟**：獨立三房，每房按欄 1,2,1,2,1,2 按回合落六手。每手以成功落子回應抵達送方為起點，記錄對手首次同時呈現該手棋子、手數和新回合的時刻。記錄該手結果後才下下一手，使用同一單調時基
- **觀測通道**：落子成功 HTTP 回應、對手棋盤與回合文字
- **通過門檻**：18 筆各 ≤2 秒，且均呈現該手及新回合
- **執行時機**：US1 前端切片完成後
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| OnlineRoomStore.assessRooms(Clock)、savedGame、members | D1、D2、D3 | 判定時點、保存裁定與最後在線 | HTTP 授權與應用排程接線 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/{roomId}/moves | B3、B2、D1、D2、D3 | 期限、操作資格、重播、認輸及裁定 | 排程與命令同時可寫時的唯一寫入來源 |
| 先手斷線、對手提示、原頁重整、離房確認 | F3 | 鎖盤、原席恢復與終局顯示 | 哪個命令先提交裁定 |
| OnlineRoomStore.sync、play、leave、registerRoom、joinRoom、ready | D1、D2、D3 | 原角色、原請求與無排程環境下的提交及回傳 | Bearer 解析、HTTP 狀態碼、快照序列化與正式接線 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1、D1、D2、D3 | 過期重播原收據及受限快照 | 無隔離時不能判定裁定由何操作提交 |

依 research.md §3–4 與參考 Store、Service、Scheduler 宣告，DB-02 首次驗直接評估；其餘 Store 命令最早在下表資料切片驗。各 HTTP 案保留實際憑證、狀態碼、路由及序列化，FE-06 保留接線及畫面。Service 同名操作接原 Authorization，但缺少可獨立於 online context 的接線證據。OnlineRoom.evaluate、checkIn、away、expired、play、resign、finish、snapshot 可處理或讀取記憶體規則，缺席位雜湊、收據與交易提交。Store createRoom、addMember、createGame、addMove 可準備資料，缺對應正式命令的授權、期限評估或重播效果。定時路徑為 Scheduler → Service.assessRooms → Store.assessRooms，僅評估，無相應玩家續期、拒絕、落子、離席及收據。

| 情境 | 選用與排除 |
| --- | --- |
| DB-02 背景延遲 | 直接 assessRooms，排除 HTTP context。sync、leave、play、准入／準備重播及發訊都可能改寫結果，且帶玩家角色，無法證明背景評估。 |
| BE-18、BE-20、BE-21、BE-22 同步 | DB-03、DB-04、DB-05、DB-06 用同一合資格、到期或房外角色和相同 Clock，先讀原期限再執行。排程可預先存裁定，checkIn 無提交。再次 sync 可續期或裁定，不能作首讀。 |
| BE-19、BE-23、BE-24、BE-26 新落子 | DB-07、DB-08、DB-09 用仍在線、到期、具資格但暫離的正確當前行棋者。其他同步、離房、發訊及排程可先改寫結果，不能證明這筆合法棋形的拒絕或不續期；原 play 重播不同於新命令。 |
| BE-25、BE-27、BE-31 離房 | DB-10、DB-11、DB-12 依過期拒絕、暫離認輸、在線者期限前後釋位驗同一 leave 交易。sync 會復線，排程能先判勝，兩者不能代證拒絕留席或成功釋位。 |
| BE-28 落子重播 | DB-13 以原雜湊、ID、摘要重播，由首讀比對對手在線與暫離。新 play、其他帶裁定操作及排程無原落子收據。 |
| BE-29、BE-30 准入及準備重播 | DB-14、DB-15 用各自原角色及請求，registerRoom、joinRoom、ready 可保留原識別與收據；一般建房、補席、重準備、重播其他命令及排程無此原收據。公開宣告支持交易候選，若對應裁定路徑未接通，歸因缺口見風險。 |
| FE-06 斷線與返房 | 原頁重整、離房操作和房內輪詢驗可見效果；後端拒絕見 BE-19、BE-23、BE-24、BE-26，交易寫入歸因見對應 DB 案。頁面不能區分同步或排程先寫。 |

#### DB-02 延後評估按到期時點持久裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止延後評估以處理當下的在線狀態作廢原已生效勝局
- **前置條件**：Fixture「對手在線」與環境「獨立交易」。小華 T+29 同步後即停止 HTTP。推時前 savedGame 仍 in_progress、無勝方、只有原第 1 手，members 為 T、T+29
- **輸入**：以 Clock=T+60 呼叫 assessRooms；另以同時刻再次呼叫一次
- **觀測通道**：各次評估後第一個獨立唯讀 savedGame 與 members
- **預期輸出**：首次保存 timeout、小華勝；再次仍取同一裁定
- **必須不變**：原棋局 ID、第 1 手、兩席最後在線
- **預期 Red**：首次讀到 void，或第二次評估改判
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-03 期限內原同步提交續期

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步只在回應中模擬續期
- **前置條件**：環境「獨立交易」。一手盤，T+28 小華先以原憑證 HTTP 同步；另房同樣準備小美拒絕列。停 HTTP，首讀原盤與 T、T+28
- **輸入**：T+29.999 以原房 ID、小明雜湊及該刻 Clock 呼叫 sync；另房改小美雜湊
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：小明返回原 memberId、棋局及 playing，首讀小明 T+29.999。小美無獲授權的結果，該房小明仍 T
- **必須不變**：原棋步、兩席、小華 T+28
- **預期 Red**：返回值正確但小明仍 T
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-04 到期同步提交裁定而不續期

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止過期同步漏存應生效的勝局
- **前置條件**：環境「獨立交易」。兩列各用「對手在線」，基準 T、T+29
- **輸入**：小明雜湊以 T+30、T+30.001 Clock 各呼叫 sync(原房 ID, 小明雜湊, Clock)
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：首次保存均為 timeout、小華勝
- **必須不變**：原棋步及兩席時間 T、T+29
- **預期 Red**：首讀 in_progress 或小明時間改變
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 仍具資格者返回前先保留等待

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止暫離的合資格對手返回前已被判勝
- **前置條件**：環境「獨立交易」。Fixture「錯開期限」
- **輸入**：T+30 以原房 ID、小明雜湊及該刻 Clock 呼叫 sync，首讀完成後 T+31 才用小華雜湊呼叫 sync
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：第一次保存 in_progress、無勝方，小華 T+10；第二次保存 timeout、小華勝，小華 T+31
- **必須不變**：原棋步、兩席、小明 T
- **預期 Red**：第一次已判小華勝或第二次仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 最後期限到達才保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止同步以錯誤的最後期限作廢
- **前置條件**：環境「獨立交易」。獨立三列用「錯開期限」，第四列用「同時到期」
- **輸入**：用原房 ID、小明雜湊，前三列各於 T+39.999、T+40、T+40.001 以該刻 Clock 同步，第四列於 T+30 同步
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：39.999 首讀 in_progress，其餘首讀 void，均無勝方
- **必須不變**：原棋步及每列兩席最後在線
- **預期 Red**：39.999 即作廢、到期後仍 in_progress 或原時間被續期
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 公開行棋交易遵守五秒暫停

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止對手達暫離門檻仍保存一手
- **前置條件**：環境「獨立交易」。各列「一手盤」，小華 T+4 以原憑證同步後即關閉 HTTP
- **輸入**：用房 ID、小華雜湊、新操作 ID 及第 2 手欄 2 的標準摘要、原 gameId、turn=2、column=2，各於 T+4.999、T+5、T+5.001 呼叫 play
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：首列保存第 2 手欄 2，其餘拒絕且仍只有第 1 手；均 in_progress、無勝方
- **必須不變**：原第 1 手，兩席 T、T+4
- **預期 Red**：五秒界線後讀到第 2 手，或落子續期
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-08 公開交易拒絕落子仍提交已生效裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止拒絕棋形合法的新落子回滾應生效的裁定
- **前置條件**：環境「獨立交易」。第一列「空盤對手在線」輪小明；第二列「對手在線」輪小華
- **輸入**：T+30 各用房 ID、當前玩家雜湊、新 ID、對應請求摘要、gameId。第一列小明 turn=1、column=1；第二列小華 turn=2、column=2
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：均無成功棋步；首讀 timeout、小華勝，第一列零手，第二列僅原手
- **必須不變**：兩席最後在線 T、T+29，原棋局與已有棋步
- **預期 Red**：拒絕後首讀仍 in_progress 或多一手
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 暫離者的行棋交易無返回效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止輪到的暫離者以落子返回
- **前置條件**：環境「獨立交易」。Fixture「錯開期限」
- **輸入**：T+31 以房 ID、小華雜湊、新 ID、對應請求摘要、gameId、turn=2、column=2 呼叫 play
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：拒絕；首讀仍 in_progress、無勝方，只有原第 1 手
- **必須不變**：兩席與時間 T、T+10
- **預期 Red**：首讀小華時間 T+31、多一手或出現勝方
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-10 到期拒絕離房仍提交終局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止拒絕到期者離房時漏存逾時勝局
- **前置條件**：環境「獨立交易」。Fixture「對手在線」
- **輸入**：T+30 用房 ID、小明雜湊、新 ID、原房離開請求摘要及該刻 Clock 呼叫 leave
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：拒絕離房，首讀 timeout、小華勝，仍有小明原席
- **必須不變**：原棋步、兩席及原時間
- **預期 Red**：首讀仍 in_progress 或小明席消失
- **需求依據**：FR-008、FR-010、US2-4

#### DB-11 暫離者合法離房保存認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止暫離合資格者離房被當成回來獲勝
- **前置條件**：環境「獨立交易」。Fixture「錯開期限」
- **輸入**：T+31 以房 ID、小華雜湊、新 ID、原房離開摘要及該刻 Clock 呼叫 leave；首讀後才重送相同命令
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：首讀 resignation、小明勝，小華無有效席；重播維持原收據與保存結果
- **必須不變**：原棋步、小明原席與在線 T
- **預期 Red**：首讀 timeout 小華勝或小華仍有席
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### DB-12 在線勝方於期限前後離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離席命令覆寫已生效的逾時裁定
- **前置條件**：環境「獨立交易」。獨立兩列 Fixture「對手在線」
- **輸入**：同為房 ID、小華雜湊、新 ID、原房離開摘要，Clock 分別 T+29.999、T+30
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：兩列小華均離席，前列保存 resignation、小明勝，後列保存 timeout、小華勝
- **必須不變**：原棋步、原棋局及小明席與 T
- **預期 Red**：後列保存 resignation 或小華仍有席
- **需求依據**：FR-008、FR-010、US2-4

#### DB-13 原落子重播按當下期限保存結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止回原收據卻漏存逾期裁定
- **前置條件**：環境「獨立交易」。分別 Fixture「對手在線」「錯開期限」，保留第 1 手原收據
- **輸入**：T+30 以房 ID、小明原雜湊、原操作 ID、原摘要、gameId、turn=1、column=1 呼叫 play
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：返回之棋步收據欄位同原操作。首列首讀 timeout、小華勝，次列 in_progress、無勝方
- **必須不變**：原棋步恰一手、原兩席與各列最後在線
- **預期 Red**：原收據相符但首列仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 到期重播准入保留原席與裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom、joinRoom、savedGame、members
- **意圖**：防止准入原收據被用來重新准入
- **前置條件**：環境「獨立交易」。建房列「對手在線」；加入列用 Fixture「反向在線」。分別保留原建房或原加入收據
- **輸入**：T+30 原房主用 registerRoom(原房 ID, 原碼, 原小明 ID, 小明, 原雜湊, 原操作 ID, 原摘要, T+30)；原加入者另列用 joinRoom(原碼, 原小華 ID, 小華, 原雜湊, 原操作 ID, 原摘要, T+30)
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：回原房與原成員識別及原交易收據資料。首次保存 timeout，分別小華、小明勝
- **必須不變**：原兩席、時間、棋局與棋步
- **預期 Red**：重播後原房多一席或仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 到期重播準備保留原開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready、savedGame、members
- **意圖**：防止準備重播重建已開局的棋局
- **前置條件**：環境「獨立交易」。Fixture「反向在線」，保存小華作為第二席準備時的開局收據
- **輸入**：T+30 用房 ID、小華原雜湊、原準備 ID 與摘要、T+30 及固定小明先手呼叫 ready
- **觀測通道**：公開命令返回值（如適用）；每次受測呼叫返回或拒絕後立即另連線讀 savedGame、members
- **預期輸出**：返回原準備收據資料；首讀原局 timeout、小明勝
- **必須不變**：原棋局、先手、原棋步、兩席及時間
- **預期 Red**：新局覆蓋原棋局或首讀仍 in_progress
- **需求依據**：FR-003、FR-010、FR-016、US2-4

#### BE-18 期限內原身分同步復原

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止期限前返回失去原席或棋局
- **前置條件**：Fixture「一手盤」。T+28 小華先同步
- **輸入**：小明在 T+29.999 以原憑證 POST sync；另房同一排程以不同憑證小美請求 sync
- **觀測通道**：各回應後立即另連線 members、savedGame，任何其他同步之前比對
- **預期輸出**：小明 200、playing，原 youMemberId、game.id、已確認一手、輪小華，members 只將小明更新至 T+29.999；小美 403 ROOM_FORBIDDEN，另房 members 仍為小明 T、小華 T+28
- **必須不變**：盤面、回合及小華在線時間
- **預期 Red**：小明回應可續局但首讀仍為 T，或小美請求改寫在線值
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-19 五秒門檻停止落子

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

#### BE-20 達三十秒禁止以同步續期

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

#### BE-21 稍後返回使仍具資格者獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止一方到期而另一方暫離時提前裁定
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+30 只允許小明同步及唯讀。首讀完成後才於 T+31 由小華返回同步，再立即唯讀
- **觀測通道**：兩回應及各回應後第一個 savedGame、members
- **預期輸出**：首次 200 paused、in_progress、無勝方、canAct=false，保存仍 in_progress，小華 T+10。小華返回後 200 finished、首讀已保存 timeout、小華勝，小華 T+31
- **必須不變**：棋局 ID、棋步，小明最後在線 T
- **預期 Red**：首次已判勝或小華合法返回後未裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members
- **意圖**：防止逾時後同步仍讓任何一席續期
- **前置條件**：前三列各自重建 Fixture「錯開期限」，第四列用 Fixture「同時到期」，無其他在線確認
- **輸入**：獨立房中小明於 T+39.999、T+40、T+40.001 各請求同步；另房兩人皆最後在線 T，T+30 小明同步
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：39.999 為 paused、in_progress。其餘皆 finished、void、winnerMemberId=null，首讀已保存 void；所有小明回應 canAct=false
- **必須不變**：原棋步及兩席最後在線
- **預期 Red**：最後一席達期限仍等候或錯判任何一方獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-23 遭拒落子仍須提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止落子拒絕把已應生效的裁定一併回滾
- **前置條件**：Fixture「空盤對手在線」，輪原先手小明
- **輸入**：T+30 小明以原 gameId、turnNumber=1、columnNumber=1 新送落子
- **觀測通道**：HTTP 回應，任何其他業務請求之前立即唯讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，第一讀已保存 timeout、小華勝，moves 空
- **必須不變**：棋盤為空，兩席 lastSeenAt 分別為 T、T+29
- **預期 Red**：拒絕正確但首次保存值仍為 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### BE-24 到期裁定先於在線者的新落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止在線者能在已生效的逾時終局再落子
- **前置條件**：Fixture「對手在線」，輪小華第 2 手
- **輸入**：T+30 小華以原 gameId、turnNumber=2、columnNumber=2 送新命令
- **觀測通道**：HTTP 回應及任何其他請求前的 savedGame、members 首讀
- **預期輸出**：409 GAME_FINISHED，保存 timeout、小華勝
- **必須不變**：只有原第 1 手，兩席時間維持 T、T+29
- **預期 Red**：出現第 2 手或拒絕時首讀仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### BE-25 到期離開拒絕仍須裁定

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

#### BE-26 有資格但暫離者不能以落子返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止把輪到的暫離玩家的落子當成返回
- **前置條件**：Fixture「錯開期限」
- **輸入**：在 T+31 小華送原 gameId、turnNumber=2、columnNumber=2
- **觀測通道**：回應及首次 savedGame、members
- **預期輸出**：409 GAME_PAUSED，首讀僅原一手且無勝方
- **必須不變**：雙方最後在線、棋局 in_progress
- **預期 Red**：小華續期、保存第 2 手或被提前判 timeout 勝
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### BE-27 有資格但暫離者可直接認輸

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

#### BE-28 到期後原落子收據仍可重取

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止成功操作的逾期重播漏存裁定或重做操作
- **前置條件**：Fixture「對手在線」；另以「錯開期限」重跑
- **輸入**：T+30 小明重送原第 1 手的 gameId、turnNumber=1、columnNumber=1 與原 operationId
- **觀測通道**：回應後首讀 savedGame、members
- **預期輸出**：均為原 200、原 receipt；前列 room.finished、timeout、小華勝並已保存，後列 room.paused、in_progress；均 canAct=false、messages=[]
- **必須不變**：第 1 手、房/棋局識別、雙方最後在線
- **預期 Red**：回新收據，或終局回應正確但首次讀仍 in_progress
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-29 到期原建房與加入重播保留 201

- **類型**：TDD Slice
- **介面／seam**：B1、D2、D3／POST /api/online/rooms、POST /api/online/rooms/join、OnlineRoomStore.savedGame、members
- **意圖**：防止准入重播在原席到期後分配新席
- **前置條件**：建房列 Fixture「對手在線」，加入列 Fixture「反向在線」
- **輸入**：T+30 重送已到期者的原建房小明暱稱或原加入房碼與小華暱稱，保持原操作 ID
- **觀測通道**：HTTP 首次回應，savedGame 與 members 唯讀
- **預期輸出**：兩列均為原 201 與 receipt；room.finished、canAct=false、messages=[]，保存 timeout，仍在線的原對手勝
- **必須不變**：原房碼、原兩席、已確認棋步、兩席時間
- **預期 Red**：重播另建房或回 403，或未保存應有勝方
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-30 到期重播準備保留開局收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame、members
- **意圖**：防止原開局的準備重播另開新局
- **前置條件**：Fixture「反向在線」；小華為原第二位準備者
- **輸入**：T+30 小華以原憑證重送其準備 operationId
- **觀測通道**：原回應與重播回應，立即首讀 savedGame、members
- **預期輸出**：原 200 及 receipt，當前 finished、timeout、小明勝、canAct=false、messages=[]，首讀同一裁定
- **必須不變**：原開局 ID、先手、棋步、兩席及最後在線
- **預期 Red**：再開空盤或把現有裁定寫進原準備收據
- **需求依據**：FR-003、FR-010、FR-016、US2-4

#### BE-31 逾時已生效後有效離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止有效離房覆寫已生效的逾時勝方
- **前置條件**：Fixture「對手在線」
- **輸入**：獨立兩房，小華於 T+29.999、T+30 各以新操作 ID 直接離開，不先同步或手動評估
- **觀測通道**：各回應後立即另連線首讀 savedGame、members
- **預期輸出**：均 200、小華已離席。T+29.999 保存 resignation、小明勝；T+30 已生效 timeout、小華勝
- **必須不變**：原棋局 ID、原第 1 手與小明最後在線 T
- **預期 Red**：T+30 保存 resignation、小明勝，或小華仍有有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-06 隔離後原席恢復及逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／兩頁同步與原頁重整
- **意圖**：防止斷線後失去已確認盤面或未顯示裁定
- **前置條件**：環境「身分」「時間」，各情境用兩獨立頁面及新房，兩頁完成準備
- **輸入**：
  1. 續局房先手於欄 1 確認一手後隔離該頁。後手繼續在線，推至先手最後在線滿 5 秒，等後手首次顯示暫停，再嘗試欄 2。
  2. 同一續局房在先手最後在線後 20 秒內，停 HTTP 後以同庫重啟，恢復先手連線並重整原頁，觀察首次恢復。
  3. 逾時房另開局並先在欄 1 確認一手。隔離先手至最後在線滿 30 秒，保持後手在線，觀察後手首次顯示終局，再接回先手。
  4. 認輸房另開局並先在欄 1 確認一手。保持兩席在線，先手點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：兩頁房、座位、棋盤、回合、手數、按鈕與結果
- **預期輸出**：
  1. 後手顯示「等待重連」，欄鎖定且盤上一手。
  2. 兩頁原房原席、同一顆棋，仍輪後手走第 2 手。
  3. 兩頁均看到後手獲勝及逾時原因，鎖盤，仍只有欄 1 的一手。
  4. 後手見認輸勝局，棋盤一手並鎖定。
- **必須不變**：各分支原房 ID、已確認棋步及未離席者原座位
- **預期 Red**：續局後變成空盤，或逾時後仍能落子
- **需求依據**：FR-008、FR-009、FR-010、FR-011、FR-015、SC-004（原席及棋局）、US2-1、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| POST 及 GET /api/online/rooms/{roomId}/messages | B4、D1、D4 | 權限、原文字、排序、重播與跨重啟保存 | 畫面是否將標記當成元素 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照、已保存結果與最後在線 | 訊息保存由哪個內部方法提交 |
| 房內聊天、第三頁、原頁重整 | F1、F3、F4 | 文案、字面文字、排序與房外隔離 | 原收據與狀態碼 |

B4 HTTP 為待開發公開介面，發訊與讀取於 BE-32 後可用。規劃資料依 data/data-model.dbml D4，research.md §2–4 與參考 Service、Store、OnlineRoom 未提供公開發訊等價入口。F4 仍使用相同 B4 請求。BE-38、BE-39 分別保留過期新命令及在線新命令；BE-40 單驗具資格但暫離者，BE-43 單驗本人原命令的兩種對手狀態。各列首讀先於同房 sync、leave、play、准入／準備重播與其他發訊；這些操作及排程可代存裁定，sync 還能改變原角色資格。GET 只能由有權者讀取清單。BE-41 以拒絕讀取後首讀檢查 GET 的非改寫效果；BE-42 用獨立房查同步快照，BE-43 以非空原清單證明重播快照的過濾。

#### BE-32 發訊保存原文字及順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內訊息遺失內容或順序
- **前置條件**：Fixture「一手盤」
- **輸入**：小明發 messageText=你好，小華發 messageText=輪到你。兩人各 GET；停止 HTTP 服務以同庫重啟，兩人各再 GET
- **觀測通道**：發訊回應及每次在其他業務寫入前首讀 savedGame；兩人的首次與重啟後 GET 列表
- **預期輸出**：兩次 200，序號依次 1、2，各次回應 game 的盤面、回合維持。兩人各列表依序含原席 ID、nickname 小明與小華、messageText「你好」及「輪到你」；以同一憑證、同庫重啟後讀回同清單
- **必須不變**：棋步、棋局及行棋順序
- **預期 Red**：重啟後少一則或次序倒轉
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-33 房外拒絕讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼替代原席位憑證
- **前置條件**：Fixture「首則訊息」，小美知道房碼與房 ID，使用另一個憑證
- **輸入**：小美用自己的 Bearer GET
- **觀測通道**：小美的回應與小明 GET 列表
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含房內狀態或訊息
- **必須不變**：小明列表仍只有「你好」
- **預期 Red**：小美回應含「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-34 房外拒絕寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外請求雖拒絕仍保存訊息
- **前置條件**：Fixture「首則訊息」，小美知道房碼與房 ID
- **輸入**：小美以自己的 Bearer 送 messageText=外來訊息
- **觀測通道**：POST 回應後立即由小明 GET 列表
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房內狀態或訊息
- **必須不變**：合法列表僅原第 1 則「你好」
- **預期 Red**：即使 POST 回 403，合法列表仍多一則外來訊息
- **需求依據**：FR-013、FR-016、US3-2

#### BE-35 聊天碼位上限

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

#### BE-36 拒絕純空白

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

#### BE-37 同一訊息只保存一次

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

#### BE-38 到期後拒絕新發訊仍保存裁定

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

#### BE-39 在線席發訊仍須先保存到期勝局

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST、GET messages、OnlineRoomStore.savedGame、members
- **意圖**：防止成功發訊漏存當下已生效的裁定
- **前置條件**：Fixture「對手在線」，T+29 後無其他命令
- **輸入**：T+30 小華送新命令 messageText=收到
- **觀測通道**：HTTP 回應後立即 savedGame、members，再由小華 GET
- **預期輸出**：200，保存 timeout、小華勝；列表恰新增一則小華「收到」
- **必須不變**：原第 1 手、兩席最後在線 T、T+29
- **預期 Red**：發訊成功但首讀仍 in_progress 或小華時間被更新
- **需求依據**：FR-010、FR-012、US2-4

#### BE-40 暫離未到期發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止具資格的暫離者因聊天被當成回來
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+31 小華發 messageText=仍在等待，完成當下回應及首讀後才於 T+40 由小明用原憑證同步
- **觀測通道**：發訊及其後首次 savedGame、members，續以同步回應
- **預期輸出**：發訊 200、room.status=paused、game.result=in_progress，首讀仍 in_progress、無勝方、小華 T+10；T+40 同步回 void，只驗後續裁定
- **必須不變**：第 1 手與兩席最後在線
- **預期 Red**：發訊後小華被判 timeout 勝或時間改為 T+31
- **需求依據**：FR-010、FR-012、US2-4

#### BE-41 到期不可讀聊天列表

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止到期者讀取列表時洩露內容
- **前置條件**：Fixture「首則訊息」，T+29 小華確認在線。T+30 前首讀為一手、in_progress，最後在線 T、T+29
- **輸入**：T+30 小明 GET 聊天清單，任何 sync 前先讀 savedGame、members，再由小華 GET
- **觀測通道**：小明 HTTP 回應、首次 savedGame、members 及小華列表
- **預期輸出**：小明 403 ROOM_FORBIDDEN 且無訊息；小華仍可讀唯一原訊息「你好」
- **必須不變**：棋步與最後在線。可排除排程時，GET 前後保存均 in_progress、無勝方
- **預期 Red**：小明回應洩露「你好」，或排除其他寫入時首讀因 GET 變更
- **需求依據**：FR-010、FR-013、US3-2

#### BE-42 過期同步快照濾除非空聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4／POST sync、GET messages
- **意圖**：防止受限同步快照洩露原訊息
- **前置條件**：獨立兩房 Fixture「首則訊息」，小華分別 T+10、T+29 同步
- **輸入**：T+30 小明以原憑證同步，觀測後由小華 GET
- **觀測通道**：兩房小明同步回應、小華 GET 清單
- **預期輸出**：小明均 200、canAct=false、messages=[]；T+10 列 paused、in_progress，T+29 列 finished、timeout、小華勝
- **必須不變**：小華有權清單仍恰為原「你好」
- **預期 Red**：任一快照含「你好」
- **需求依據**：FR-010、FR-013、US3-2

#### BE-43 到期可重播本人發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止重播收據時恢復已過期的聊天權限
- **前置條件**：Fixture「首則訊息」，對手小華分兩房分別在 T+29、T+10 同步
- **輸入**：T+30 小明重送首則訊息原 ID 與 messageText=你好
- **觀測通道**：HTTP 回應後立即 savedGame、members；小華 GET 驗證清單
- **預期輸出**：兩房均回原 200、完整原 receipt（含原 receipt.message），room.canAct=false、room.messages=[]。T+29 列 finished、首讀 timeout 小華勝；T+10 列 paused、首讀 in_progress 無勝方。小華列表均僅有一則原訊息
- **必須不變**：原訊息序號、棋步、兩席最後在線
- **預期 Red**：重播傳出整串訊息，或首讀漏存已生效 timeout
- **需求依據**：FR-010、FR-013、FR-016、US3-2

#### FE-07 兩頁聊天與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F1、F3、F4／同房聊天、重整、第三頁加入
- **意圖**：防止重整後聊天遺失或洩露給房外頁面
- **前置條件**：環境「身分」「本機雙頁」，小明小華以獨立頁建房、加入、準備；先手於欄 1 確認一手，記下兩席和回合。重整在原身分期限內完成
- **輸入**：
  1. 小明傳送「你好」，小華再傳「輪到你」。
  2. 小華重整原頁。
  3. 小美以第三頁持房碼嘗試加入此房並查看聊天。
- **觀測通道**：三頁訊息文字、暱稱、順序、棋盤及回合，第三頁入房表單提示
- **預期輸出**：
  1. 兩頁同順序顯示小明「你好」、小華「輪到你」。
  2. 兩頁仍顯示相同兩則，恢復原席、原房、欄 1 一手與原輪替。
  3. 小美看到「房間已滿」，該頁有 0 則該房訊息；小明和小華仍見兩則原訊息。
- **必須不變**：已確認棋步、房、手數及輪替
- **預期 Red**：重整後順序反轉或房外頁面讀到一則訊息
- **需求依據**：FR-002、FR-012、FR-013、FR-015、SC-004、SC-005、US1-2、US3-1、US3-2

#### FE-08 聊天室以純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及清單
- **意圖**：防止訊息標記變成畫面元素
- **前置條件**：環境「身分」，兩玩家在同一等候房
- **輸入**：小華輸入並傳送 `<b>將軍</b>`（碼位依序 U+003C U+0062 U+003E U+5C07 U+8ECD U+003C U+002F U+0062 U+003E）
- **觀測通道**：小明的聊天清單文字與公開 DOM
- **預期輸出**：原九碼位 `<b>將軍</b>` 以文字節點顯示，該則由小華發送，無 b 元素
- **必須不變**：無，該案例的第一則訊息只觀測聊天呈現
- **預期 Red**：只顯示粗體「將軍」或產生 b 元素
- **需求依據**：FR-014、US3-3

#### FE-09 聊天輸入拒絕顯示對應文字

- **類型**：TDD Slice
- **介面／seam**：F4／訊息輸入區
- **意圖**：防止拒絕無效聊天時丟失對應回饋
- **前置條件**：環境「身分」，兩頁加入同房，小明已傳「你好」；每列獨立
- **輸入**：小華分別輸入兩個 ASCII 空格、101 個「好」並嘗試「傳送」
- **觀測通道**：小華聊天輸入區、草稿及兩頁清單
- **預期輸出**：空格列顯示「請輸入訊息」，101 字列顯示「訊息最多 100 字」
- **必須不變**：小華原草稿與兩頁唯一原訊息「你好」
- **預期 Red**：提示缺失或與輸入錯誤不符
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功落子至前景對手看到同手與新回合 ≤2 秒 | NFR 驗證 | NV-01 | 用兩頁及真服務量測，避免以凍結時鐘替代瀏覽器更新時間 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、BE-04、FE-01 |
| FR-002 | US1、US3 | BE-03、BE-05、FE-07 |
| FR-003 | US1、US2 | BE-06、FE-01、DB-15、BE-30 |
| FR-004 | US1 | BE-07、BE-17、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-07、BE-08、BE-09、BE-10、BE-11、BE-13、DB-07、DB-08、DB-09、BE-19、BE-23、BE-24、BE-26 |
| FR-006 | US1 | BE-12、BE-13、FE-01 |
| FR-007 | US1 | BE-14、BE-15 |
| FR-008 | US2 | DB-10、DB-11、DB-12、BE-25、BE-27、BE-31、FE-06 |
| FR-009 | US2 | DB-07、DB-09、BE-19、BE-26、FE-06 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-06、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43 |
| FR-011 | US2 | DB-03、BE-18、FE-06 |
| FR-012 | US3 | BE-32、BE-35、BE-37、BE-39、BE-40、FE-07 |
| FR-013 | US2、US3 | BE-20、BE-28、BE-29、BE-33、BE-34、BE-35、BE-36、BE-38、BE-41、BE-42、BE-43、FE-07、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、BE-07、BE-12、DB-02、DB-03、DB-04、DB-05、DB-06、BE-18、BE-20、BE-21、BE-22、FE-06、BE-32、BE-37、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-06、BE-07、BE-16、DB-02、DB-11、DB-13、DB-14、DB-15、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-34、BE-37、BE-38、BE-43 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-07 |
| SC-004 | US2、US3 | FE-06、FE-07 |
| SC-005 | US3 | BE-32、BE-33、FE-07 |

- FR-007 的釋位及 FR-016 的收據、交易及重播目前以後端公開回應與保存資料驗證。前端旅程觀測可見房間、房滿回饋及棋盤；FR-016 的交易原子性需要後端證據。
- FR-014、FR-017、FR-018 由前端直接檢查 DOM、模式操作與樣式。NFR-001、SC-001、SC-002 由雙頁 UI 見證，後端單獨無法確認對手實際看到的畫面。SC-003 由後端雙提交及一次換手的斷言驗證。

## 風險與未涵蓋

- HTTP context 的排程隔離、事件屏障和獨立寫入來源未證實。固定時鐘與關瀏覽器輪詢都不能排除 OnlinePresenceScheduler。BE-18、BE-20、BE-21、BE-22 的同步續期／裁定，BE-19、BE-23、BE-24、BE-26 的落子及拒絕，BE-25、BE-27、BE-31 的離席結果及 BE-28、BE-29、BE-30 的重播仍驗 HTTP 授權、拒絕、收據、可見快照及首讀資料。命令交易的寫入歸因由 DB-03～DB-15 的隔離範圍驗證。若准入及準備的 Store 交易缺對應重播裁定接線，BE-29、BE-30 的 HTTP 裁定提交歸因仍待可控排程或獨立寫入證據。
- B4 缺公開等價交易入口。BE-38 過期新發訊拒絕的逾時勝局、BE-39 在線新發訊的逾時勝局、BE-40 暫離合資格者的等待、BE-43 兩列重播的逾時勝局及等待，皆保留首讀、資格、無續期與相應清單／收據。若不能隔離排程或證明順序，不能判定發訊本身在回應前完成裁定。BE-41 同樣缺隔離時只證拒絕、無內容外洩與可觀測的無續期，無法歸因 GET 對棋局的非改寫效果。
- savedGame、members、moves 測不到房間的已保存 status、revision 或原 HTTP 收據。首回應可證可見值，若需獨立保存斷言則缺公開唯讀。Store 的公開宣告未定義拒絕回傳形狀、准入重播的候選新 ID 或 HTTP 摘要編碼，實作時需按既有公開參數語意取得原角色與請求，HTTP 錯誤和原收據欄位以 B1、B2、B3 的合約案例為準。BE-01 以已知房 ID 驗原席與回收據，缺公開列房入口，無法偵測未回傳的額外房。
- FE-02 須證明舊版已被處理並能在下一個更新前觀測畫面。若無此控制，只能看穩定後的畫面，無法證明未短暫回退。FE-06 需前後端測試環境能控制各房最後在線與重啟後時鐘；若不足，保留實際可見的恢復、鎖盤與終局，時序及寫入者由後端相應案例取證。鎖欄點擊不能單獨證明後端拒絕。
- BE-03、BE-06、BE-07、BE-37 同時提交可驗外部回應及保存的一致結果；無受控交易屏障時無法證明實際重疊順序。部分持久寫入後故障缺可控注入點，無法強制觀測每種回滾中斷。各案保留已提交結果及必要不變資料的斷言。
- 既有人機細節沒有完整可執行參考，目前涵蓋模式入口、輪替、電腦期間禁操作與落子。API Error.message 未提供全部字串，各案依合約 code 及 UI 規劃可見文字斷言。
