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
- **請求**：每案的新操作依輸入順序使用 UUID `00000000-0000-4000-8000-000000000001` 起的連號值，重播沿用原請求的 `operationId`。文字中的房、棋局、成員識別和房碼取建立回應。Store 測試的請求摘要取對應動作、目標與輸入的標準化摘要。
- **HTTP 隔離**：後端 HTTP 不開瀏覽器輪詢；除明列的操作外，兩席與其他訪客都不送同房請求。research.md §3–4 與 OnlinePresenceScheduler 參考宣告提供每秒背景評估的依據。凍結業務時鐘不會停止排程。在關鍵時間之前到首次唯讀之間，須能排除背景寫入或獨立證明順序與來源，才能把保存結果歸於該 HTTP 命令。
- **Store 隔離**：透過已驗證的公開 HTTP 操作建立資料後，在推至關鍵時點前停止 HTTP context、確認背景評估已停止，保留同一隔離資料庫。以公開 savedGame、members 確認基準，期間只由案例指定的 Store 命令寫入。命令返回或拒絕後，從另連線首次唯讀。依 research.md §3–4 與 OnlineTestEnvironment、OnlineRoomStore 參考宣告，此邊界可沿用同庫、原憑證雜湊、原請求摘要及受控時間，實際交易效果待實作驗證。
- **本機雙頁**：前端 5194、後端 8194，兩前景頁均連線且不加網路延遲。依 research.md §2。

## Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 原席等候 | 小明一席 | 小明 POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華 | 原席等候，小華 POST /api/online/rooms/join，code=原房碼，nickname=小華 | US1 BE-03 之後 |
| 空盤 | 小明先手 | 雙席等候，兩席依序 POST /api/online/rooms/{roomId}/ready | US1 BE-05 之後 |
| 一手盤 | 欄 1 底列小明一子，輪小華第 2 手 | 空盤，小明 POST /api/online/rooms/{roomId}/moves，turnNumber=1、columnNumber=1、gameId=空盤棋局 | US1 BE-06 之後 |
| 雙席到期基準 | 小明、小華最後在線均為 T，棋局 in_progress | 以「一手盤」建立。Store 案例於 T 停止 HTTP context，首讀確認原一手、無勝方及兩席時間 T | US1 BE-06 之後 |
| 五秒邊界盤 | 小明 T、小華 T+4，輪小華 | 以「一手盤」建立，小華 T+4 POST sync。Store 案例在推進前依「Store 隔離」停服務並讀基準 | US1 BE-14 之後 |
| 錯開期限 | 小明 T、小華 T+10 秒，輪小華 | 一手盤，T+10 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-14 之後 |
| 對手在線 | 小明 T、小華 T+29 秒，輪小華 | 一手盤，T+29 小華 POST /api/online/rooms/{roomId}/sync | US1 BE-14 之後 |
| 原交易重播盤 | 小明、小華原成功操作及公開收據，欄 1 一手 | 空庫、無 HTTP context。T 用小明原雜湊、暱稱小明、房碼 K7M4PX、新房與成員 ID 呼叫 registerRoom；小華持自己雜湊、暱稱小華及新成員 ID 呼叫 joinRoom；兩席用各自雜湊依序 ready，首手指定小明；小明持原局 ID 用 play 下第 1 手欄 1。各交易保留各自連號操作 ID、請求摘要、回傳與實際 ID；案例指定的原命令及其收據一併保留 | DB-14–DB-17 在各案內以公開命令觀測基準及原收據後可用 |
| 首則訊息 | 小明說「你好」，輪小華 | 一手盤，小明 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-28 之後 |

## 測試案例

比對方式

- 「等於」「相同」「不變」指對應值深度相等，包含棋盤各格、訊息欄位和順序。比對持久資料時以首個公開唯讀結果為準。終局鎖盤指七個欄控制均停用。
- 「只有」「恰好」比較數量及列明的完整集合，明示順序時逐項比較。「含」指指定值存在，未指定欄位可有其他內容。「空」依型別為 null、空清單或空盤全部 null。
- 棋步欄從左 1 起，列從底 1 起。快照盤面由頂列往底列比較，第一手由先手下，逐手交替。欄序的第 n 項使用 turnNumber=n。
- 「新命令」使用新操作 ID；相同請求重送比較原狀態及 receipt，room 依本次可見狀態斷言。所有狀態碼和欄位依 OpenAPI，畫面原文依 ui/plan.md §4–5。

- 「首讀」指命令完成後、任何可能更新該房的操作之前，另連線讀 savedGame、members；涉及棋步也可讀 moves。savedGame 比較已提交的結果、勝方、棋局識別及完整棋步。members 比較有效席、準備及最後在線；缺席指清單無該成員 ID。GET messages 依合約唯讀，比較有權席看到的訊息；拒絕回應不含原訊息內容或房間快照。sync 能更新在線及裁定，不能代替首讀。
- Store 收據比對原命令公開回傳的 ReceiptData。HTTP 收據比對原 HTTP receipt；Store 的返回、保存資料與 HTTP 狀態碼分別在對應邊界觀測。暫停可由回傳 Room 狀態觀測；savedGame 的 in_progress 僅代表尚未保存終局。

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
- **介面／seam**：B1、D1／POST /api/online/rooms、OnlineRoomStore.members
- **意圖**：防止建房回應遺失後重試另建房間
- **前置條件**：環境「資料庫」「請求」
- **輸入**：小明送 nickname=小明，同一 operationId 再送同一內容
- **觀測通道**：原 HTTP 回應、重播回應及原房 members 首讀
- **預期輸出**：兩次皆 201，receipt、room.id、code、youMemberId 分別相同，首讀只有原小明一席
- **必須不變**：原席位和房碼
- **預期 Red**：第二次 201 回另一個房 ID
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 建房原操作 ID 不接受改內容

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms、OnlineRoomStore.members
- **意圖**：防止不同建房內容取用原成功收據
- **前置條件**：Fixture「原席等候」，保留建房操作 ID
- **輸入**：小明以同一 operationId 送 nickname=小華
- **觀測通道**：HTTP 回應及原房 members 首讀
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原房恰一席，仍為原小明 ID 及暱稱
- **預期 Red**：回 201 且使用原收據
- **需求依據**：FR-016

#### BE-03 競爭最後座位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／POST /api/online/rooms/join、OnlineRoomStore.members
- **意圖**：防止兩人搶同一座位都獲准
- **前置條件**：Fixture「原席等候」
- **輸入**：小華、小美各用自己暱稱及 code=原房碼同時送出，再由成功方重送
- **觀測通道**：兩份同時提交的 HTTP 回應後先讀 members(原房 ID)；成功方重送後取回應並再次唯讀
- **預期輸出**：恰一個 201、另一個 409 ROOM_FULL。兩名成員分別為小明和成功方，成功方重播 201 及原 receipt
- **必須不變**：小明的 ID 和 seat
- **預期 Red**：首次讀到兩個 201 或有效席不符唯一成功方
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
- **輸入**：小明先準備並首讀；小華準備與同 ID 重送並行，讀回棋局後才由小華用新 ID 準備
- **觀測通道**：每階段 HTTP 回應及其他操作之前的 savedGame(房 ID)
- **預期輸出**：第一席準備後 waiting、game=null，savedGame 為空。雙席準備後只保存原 game.id、空盤、moveCount=0、先手與當前玩家均小明；重播原 receipt，後續準備仍為同一局
- **必須不變**：原房碼與兩席 ID
- **預期 Red**：單席準備就保存棋局，或重播後 game.id 改變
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
- **觀測通道**：末手送出前唯讀 savedGame；末手回應和提交後首讀 savedGame
- **預期輸出**：末手前為 in_progress、無勝方、棋步數為欄序長度減一。末手 200、status=finished、turnNumber 和 currentMemberId 為 null。直、橫、兩斜均 connect_four、小明勝；和局 draw 無勝方；滿盤連四 connect_four、小華勝。moveCount 等於欄序長度，首讀保存同一裁定
- **必須不變**：棋局 ID、先手及較早棋步
- **預期 Red**：滿盤連四被判 draw，或斜線仍 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-12 終局後禁止落子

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

#### BE-13 等候離房釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止離開後保留已失效的席位或準備狀態
- **前置條件**：Fixture「雙席等候」，小明準備一次
- **輸入**：小華離開，小美用原房碼和暱稱小美加入；小華重送原離開。小美、小明依序離開，再由小華用新 ID 和原房碼加入
- **觀測通道**：各 HTTP 回應。小華首次離房後、任何加入前，members 首讀；重播後再查有效席
- **預期輸出**：初次離房後只剩原小明席、ready=false。小美 201 且兩席都未準備。重播 200 原 receipt、room=null，小美仍有有效席。最後加入 404 ROOM_NOT_FOUND
- **必須不變**：第一次離房前的小明 ID 及房碼保留至最後一人離開
- **預期 Red**：第一次首讀小華仍在或小明仍 ready=true，或最後離開後舊房碼仍可加入
- **需求依據**：FR-007、FR-016、US1-7

#### BE-14 同步已確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止對手讀到未確認或舊盤
- **前置條件**：Fixture「一手盤」
- **輸入**：小明與小華在 T 各同步一次
- **觀測通道**：兩份 HTTP 快照及各回應後的 moves(原 game.id)
- **預期輸出**：兩份 200 具有相同 room.id、game.id、board、moveCount=1、turnNumber=2、currentMemberId=小華；youMemberId 分別為各自原席
- **必須不變**：公開唯讀各僅有原第 1 手欄 1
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
- **輸入**：先交付含 2 手、revision 9 的有效快照，確定盤面已渲染二手且輪先手後才交付含 1 手、revision 8 的同房快照；交付後首次觀測前不得有其他新回應
- **觀測通道**：版本 9 已渲染的基準、版本 8 處理後首次可見棋盤、手數、行棋者與欄控制
- **預期輸出**：仍為二手，輪先手
- **必須不變**：版本 9 已呈現的盤面與按鈕狀態
- **預期 Red**：舊回應後只剩一手
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至棋盤
- **意圖**：防止同機雙人無法按既有順序落子
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：從首頁點「同機雙人」，依序點欄 1、2
- **觀測通道**：畫面席位、棋步和控制
- **預期輸出**：盤面兩手依紅黃輪替，各自落在欄底
- **必須不變**：同機雙人模式
- **預期 Red**：第二手仍使用第一手棋色
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式等待電腦行棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單至人機棋盤
- **意圖**：防止電腦回合接受玩家行棋
- **前置條件**：環境「身分」，首頁模式選單
- **輸入**：點「人機對戰」，玩家可行棋時點欄 1，電腦回合嘗試點欄 2
- **觀測通道**：畫面席位、棋盤與欄控制
- **預期輸出**：顯示玩家與電腦；電腦回合欄停用，電腦完成一手才交回玩家
- **必須不變**：玩家首手和人機模式
- **預期 Red**：電腦行棋前接受玩家第 2 手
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
- **量測步驟**：獨立三房，每房按欄 1,2,1,2,1,2 落六手。每手以成功落子回應抵達送方為起點，用同一單調時基記錄對手首次同時顯示該棋與該手的新回合。記錄本手之前不提交下一手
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

依 research.md §2–4、Service／Store 參考宣告與 OpenAPI，選用以下公開入口。Service 接收原 Authorization，完整隔離接線未證。OnlineRoom 的 evaluate、checkIn、away、expired、play、resign、finish、snapshot 只支持規則或記憶體觀測；createRoom、addMember、createGame、addMove 僅用於準備。兩者缺少完整席權、裁定交易或重播收據。B1–B3 原 HTTP 案例保留 Bearer、路由、序列化、狀態碼及回應快照，Store 驗證命令結果與提交。

| 情境 | 同效果公開候選及選用 | 可能另寫或只能觀測的候選 |
| --- | --- | --- |
| DB-02 延後背景評估 | Scheduler → Service assessRooms → Store assessRooms，以隔離 Store 執行背景交易 | sync、leave、play、准入／準備重播及發訊可能另寫但帶玩家資格 |
| BE-15、BE-17–BE-19 續期、等待、返回與作廢 | B3 sync、Service sync、Store sync，DB-03–DB-07 保留各角色與門檻 | assessRooms 能裁定，無玩家續期；首讀為 members、savedGame |
| BE-16、BE-20、BE-22 五秒、到期及暫離落子 | B2 moves、Service play、Store play，DB-08–DB-10 保留輪次、棋形與三類操作資格 | sync 可復線、排程可先裁定，OnlineRoom.play、addMove 無完整交易 |
| BE-21、BE-23、BE-27 離房 | B3 leave、Service leave、Store leave，DB-11–DB-13 比較拒絕、認輸、勝者釋位 | sync 可先復線、評估可先裁定，均不代證釋位 |
| BE-24–BE-26 重播 | 原 HTTP、Service play/create/join/ready、Store play/registerRoom/joinRoom/ready，各原命令由 DB-14–DB-17 驗其交易 | 新命令與其他裁定寫入者無原收據；保存首讀無 HTTP 狀態碼 |
| FE-06 原頁隔離、重整、離房 | F3／B3 保留使用者與傳輸效果 | 輪詢及排程可先寫；鎖欄點擊不會驗後端拒絕，對應 BE-16、BE-20、BE-22 |

Store 命令與唯讀首次可用處見 DB-02–DB-17。按 research.md §3–4，以原 HTTP 製造同一隔離 MySQL 的合法基準。需要 Store 原收據時使用下列公開準備入口。

#### DB-02 延後評估按到期時點持久裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止延後評估以處理當下的在線狀態作廢原已生效勝局
- **前置條件**：Fixture「對手在線」。依環境「Store 隔離」於 T+29 停止服務，確認保存值 in_progress、無勝方、原一手及兩席 T／T+29
- **輸入**：只在 T+60 首次呼叫 assessRooms(Clock=T+60)；首讀後同時刻再評估一次
- **觀測通道**：各次評估後第一個獨立唯讀 savedGame 與 members
- **預期輸出**：首次保存 timeout、小華勝；再次仍取同一裁定
- **必須不變**：原棋局 ID、第 1 手、兩席最後在線
- **預期 Red**：首次讀到 void，或第二次評估改判
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-03 期限前同步保存續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止原席返回後漏存期限內續期
- **前置條件**：Fixture「一手盤」；小華 T+28 同步。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 sync，輸入原房 ID、小明原雜湊、Clock=T+29.999
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：回原席、playing，首讀小明 T+29.999、小華 T+28，原一手
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：回原席但小明仍為 T
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-04 到期同步不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止到期同步為原席續期
- **前置條件**：Fixture「對手在線」。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 sync，輸入原房 ID、小明原雜湊、各新房 Clock=T+30／T+30.001
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：均保存 timeout、小華勝，兩席時間 T／T+29，原一手
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：過期仍續期或首讀 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 過期同步維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止另一席暫離時提前保存勝局
- **前置條件**：Fixture「錯開期限」。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 sync，輸入原房 ID、小明原雜湊、Clock=T+30
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：返回 paused、首讀 in_progress、無勝方，兩席時間 T／T+10，原一手
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：首次已判小華勝
- **需求依據**：FR-010、US2-4

#### DB-06 合法返回後保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止合法返回後漏存逾時勝
- **前置條件**：Fixture「錯開期限」。依「Store 隔離」停妥服務後於 T+30 以小明原雜湊呼叫 sync；用 DB-05 首讀確認等待、兩席時間 T／T+10，再前進至 T+31
- **輸入**：呼叫 sync，輸入原房 ID、小華原雜湊、Clock=T+31
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：首讀 timeout、小華勝，小華由 T+10 續為 T+31，小明仍 T，原一手
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：返回後首讀仍 in_progress 或小華仍 T+10
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 最後期限到達才保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止最後一席到期後仍未保存作廢
- **前置條件**：Fixture「錯開期限」；同時到期列用雙席到期基準。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 sync，輸入原房 ID、小明原雜湊、前三房各 Clock=T+39.999／40／40.001；同時到期房為 T+30
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：39.999 列 in_progress，其餘 void；均無勝方且未續期，原一手
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：到期仍 in_progress 或錯判勝方
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 落子於五秒暫離邊界停止

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止對手到暫離門檻後仍接受落子
- **前置條件**：Fixture「五秒邊界盤」，各列獨立。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 play，輸入原房 ID、小華原雜湊、新 ID、原 gameId、第 2 手欄 2，now=T+4.999／5／5.001，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：4.999 保存第 2 手欄 2，其餘拒絕且只存一手；兩席時間 T／T+4
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：T+5 保存第 2 手或小華被續期
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-09 遭拒的新落子仍提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子拒絕使到期裁定回滾
- **前置條件**：Fixture「對手在線」；第一列用空盤輪小明，同樣在 T+29 由小華同步；第二列一手盤輪小華。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 play，輸入原房 ID、T+30 以對應原雜湊、新 ID、原 gameId，兩列各送小明第 1 手欄 1、小華第 2 手欄 2，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：兩列均拒絕；首讀 timeout、小華勝，分別零手與原一手，兩席時間 T／T+29
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：拒絕但首讀 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-10 暫離者不能以落子返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止將輪到的暫離者落子當作復線
- **前置條件**：Fixture「錯開期限」，輪小華。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 play，輸入原房 ID、小華原雜湊、新 ID、原 gameId、第 2 手欄 2，now=T+31，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：拒絕；首讀 in_progress、無勝方、原一手，兩席時間 T／T+10
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：小華被續期、補第 2 手或被判勝
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-11 過期離房拒絕且保留原席

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止過期離房移除原席並取代應有裁定
- **前置條件**：Fixture「對手在線」。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 leave，輸入原房 ID、小明原雜湊、新 ID、Clock=T+30，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：拒絕；首讀 timeout、小華勝，保留原一手與兩席時間 T／T+29
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：小明已離席或首讀 in_progress／resignation
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-12 暫離者合資格離房為認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止具資格的暫離者離房時被當成返回勝出
- **前置條件**：Fixture「錯開期限」。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 leave，輸入原房 ID、小華原雜湊、新 ID、Clock=T+31，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：成功；首讀 resignation、小明勝，小華無有效席
- **必須不變**：小明原席與時間 T、原棋局 ID 及已確認棋步
- **預期 Red**：首讀 timeout、小華勝或小華仍有有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### DB-13 在線勝者離房保留到期裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止仍在線對手離房覆寫剛生效的逾時勝
- **前置條件**：Fixture「對手在線」，兩房獨立。在關鍵時間之前依環境「Store 隔離」停止服務，確認保存值 in_progress、無勝方且原棋步、兩席時間符合前提
- **輸入**：呼叫 leave，輸入原房 ID、小華原雜湊、新 ID、Clock=T+29.999／T+30，摘要取對應新請求
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：均成功且小華無有效席；前列 resignation、小明勝；後列 timeout、小華勝
- **必須不變**：小明原席與時間 T、原棋局 ID 及已確認棋步
- **預期 Red**：T+30 首讀 resignation、小明勝或小華仍在有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-14 落子重播保留原收據並提交裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止落子重播漏存應生效的裁定
- **前置條件**：環境「資料庫」「Store 隔離」，依下列「原交易重播盤」準備一手盤並保存小明第 1 手的 Store 收據。各房小華分別於 T+29、T+10 用 Store sync；首讀確認原一手及兩席時間
- **輸入**：呼叫 play，輸入原房 ID、T+30 小明原雜湊、原操作 ID、原摘要、原 gameId、第 1 手欄 1
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：同原 ReceiptData；在線列 timeout、小華勝，暫離列 paused、首讀 in_progress、無勝方；均原一手與時間
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：有原收據但在線列首次 in_progress，或重複落子
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 建房重播交易保存當前裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.registerRoom、savedGame、members
- **意圖**：防止建房重播漏存應生效的裁定
- **前置條件**：環境「資料庫」「Store 隔離」，依「原交易重播盤」保存小明原建房的 Store 收據。小華 T+29 用 Store sync；首讀確認原一手及小明 T、小華 T+29
- **輸入**：呼叫 registerRoom，輸入原房 ID、房碼、小明 ID、暱稱小明、原雜湊、原建房操作 ID 及摘要、now=T+30
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：原 ReceiptData 與原席；首讀 timeout、小華勝，原兩席與時間
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：只回原收據卻未存小華勝
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 加入重播交易保存當前裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.joinRoom、savedGame、members
- **意圖**：防止加入重播漏存應生效的裁定
- **前置條件**：環境「資料庫」「Store 隔離」，依「原交易重播盤」保存小華原加入的 Store 收據。小明 T+29 用 Store sync；首讀確認原一手及小華 T、小明 T+29
- **輸入**：呼叫 joinRoom，輸入原房碼、小華 ID、暱稱小華、原雜湊、原加入操作 ID 及摘要、now=T+30
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：原 ReceiptData 與原席；首讀 timeout、小明勝，原兩席與時間
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：只回原收據卻未存小明勝
- **需求依據**：FR-010、FR-016、US2-4

#### DB-17 準備重播交易保存當前裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.ready、savedGame、members
- **意圖**：防止準備重播漏存應生效的裁定
- **前置條件**：環境「資料庫」「Store 隔離」，依「原交易重播盤」保存小明原準備的 Store 收據。小華 T+29 用 Store sync；首讀確認原一手及小明 T、小華 T+29
- **輸入**：呼叫 ready，輸入原房 ID、小明原雜湊、原準備操作 ID 及摘要、now=T+30、首手來源指定小明
- **觀測通道**：命令返回或拒絕後、任何其他業務操作前，另連線首讀 savedGame(原房 ID)、members(原房 ID)，並比較公開命令回傳
- **預期輸出**：原 ReceiptData、原開局；首讀 timeout、小華勝，原兩席與時間
- **必須不變**：原棋局 ID 及已確認棋步
- **預期 Red**：重開棋局或首讀仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-15 期限內原身分同步復原

- **類型**：TDD Slice
- **介面／seam**：B3、D3／POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.members
- **意圖**：防止期限前返回失去原席或棋局
- **前置條件**：Fixture「一手盤」。T+28 小華先同步
- **輸入**：小明在 T+29.999 以原憑證 POST sync；另房同一排程以不同憑證小美請求 sync
- **觀測通道**：回應及首次 members、savedGame
- **預期輸出**：小明 200、playing、原 youMemberId、game.id、已確認一手、輪小華，members 首讀小明 T+29.999、小華 T+28。小美列 403 ROOM_FORBIDDEN，首讀兩席仍 T／T+28
- **必須不變**：盤面、回合及小華在線時間
- **預期 Red**：小明回應原席但 members 首讀仍 T，或小美請求讓原席續期
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-16 五秒門檻停止落子

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.members、savedGame
- **意圖**：防止對手達暫離門檻後仍接受落子
- **前置條件**：Fixture「五秒邊界盤」，每列獨立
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
- **預期輸出**：首次 200 paused、in_progress、canAct=false，首讀小華仍 T+10、無勝方。至 T+31 才允許小華返回，第二次 200 finished；首讀 timeout、小華勝且小華 T+31
- **必須不變**：棋局 ID、棋步，小明最後在線 T
- **預期 Red**：首次已判勝或小華合法返回後未裁定
- **需求依據**：FR-010、FR-015、US2-4

#### BE-19 雙方到期作廢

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

#### BE-20 遭拒落子仍須提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止落子拒絕把已應生效的裁定一併回滾
- **前置條件**：第一列 Fixture「空盤」輪小明；第二列「一手盤」輪小華。兩列均 T+29 由小華同步，只有指定新命令在 T+30 送出
- **輸入**：T+30 兩列各以原 gameId、新 ID 送小明第 1 手欄 1、小華第 2 手欄 2
- **觀測通道**：HTTP 回應，任何其他業務請求之前立即唯讀 savedGame、members
- **預期輸出**：第一列 403 RECONNECT_EXPIRED，第二列 409 GAME_FINISHED。各首讀 timeout、小華勝，第一列零手、第二列僅第 1 手
- **必須不變**：各列原棋步，兩席最後在線 T／T+29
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
- **觀測通道**：HTTP 回應後立即另連線首讀 savedGame、members，確認認輸及已離席後才重播
- **預期輸出**：200，首讀 resignation、小明勝，小華已離席；重播 200、原 receipt、room=null
- **必須不變**：第 1 手、小明時間 T
- **預期 Red**：保存 timeout、小華勝，或保留小華有效席
- **需求依據**：FR-008、FR-010、FR-016、US2-1、US2-4

#### BE-24 到期後原落子收據仍可重取

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame、members
- **意圖**：防止成功操作的逾期重播漏存裁定或重做操作
- **前置條件**：Fixture「對手在線」；另以「錯開期限」重跑
- **輸入**：T+30 小明重送原第 1 手的 gameId、turnNumber=1、columnNumber=1 與原 operationId
- **觀測通道**：HTTP 回應後立即另連線首讀 savedGame、members，各列先前均不得有改變期限或裁定的其他業務請求
- **預期輸出**：均為原 200、原 receipt；前列 room.finished、timeout、小華勝並已保存，後列 room.paused、in_progress；均 canAct=false、messages=[]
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
- **預期輸出**：兩列均為原 201 與 receipt；room.finished、canAct=false、messages=[]，保存 timeout，仍在線的原對手勝
- **必須不變**：原房碼、原兩席、已確認棋步、兩席時間
- **預期 Red**：重播另建房或回 403，或未保存應有勝方
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-26 到期重播原準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2、D3／POST /api/online/rooms/{roomId}/ready、OnlineRoomStore.savedGame、members
- **意圖**：防止原準備重播另開局
- **前置條件**：Fixture「對手在線」，保存小明原準備回應
- **輸入**：T+30 小明持原憑證、原 operationId 重送原準備
- **觀測通道**：HTTP 回應後、任何其他業務請求前，首次另連線唯讀 savedGame、members
- **預期輸出**：原 200、原 receipt；快照 finished、canAct=false、messages=[]，首讀 timeout、小華勝
- **必須不變**：原兩席、時間、房及棋局 ID 與原一手
- **預期 Red**：取得新棋局或首讀未保存小華勝
- **需求依據**：FR-003、FR-010、FR-013、FR-016、US2-4

#### BE-27 逾時已生效後有效離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／POST /api/online/rooms/{roomId}/leave、OnlineRoomStore.savedGame、members
- **意圖**：防止有效離房覆寫已生效的逾時勝方
- **前置條件**：Fixture「對手在線」
- **輸入**：T+30 小華以新操作 ID 直接離開
- **觀測通道**：HTTP 回應後、任何其他業務請求前，首次另連線唯讀 savedGame、members
- **預期輸出**：200，首讀 timeout、小華勝，同時小華已無有效席
- **必須不變**：原棋步、棋局、小明原席及時間 T
- **預期 Red**：結果成為 resignation、小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-06 隔離後原席恢復及逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／兩頁同步與原頁重整
- **意圖**：防止斷線後失去已確認盤面或未顯示裁定
- **前置條件**：環境「身分」「時間」，各情境用兩獨立頁面及新房，兩頁完成準備
- **輸入**：
  1. 暫停房先由先手在欄 1 下一手並確認後手已見一手，再隔離先手連線，保持後手在線，推至先手最後在線滿 5 秒；後手嘗試欄 2。
  2. 續局房另下相同第一手，兩頁見一手後隔離先手。在先手最後在線後 20 秒內，以同庫重啟 HTTP，恢復先手連線並重新整理原頁，觀察第一次恢復快照。
  3. 逾時房另下相同第一手，確認兩頁之後隔離先手。在後手持續在線時把先手推至滿 30 秒，先觀察後手終局，再接回先手觀察第一次同步。
  4. 另房兩席均在線並確認欄 1 第一手時，先手點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：兩頁房、座位、棋盤、回合、手數、按鈕與結果
- **預期輸出**：
  1. 後手顯示「等待重連」，欄鎖定且盤上一手。
  2. 兩頁原房原席、同一顆棋，仍輪後手走第 2 手。
  3. 兩頁均看到後手獲勝及逾時原因，鎖盤。
  4. 後手見認輸勝局，棋盤鎖定。
- **必須不變**：各分支原房 ID、已確認棋步及未離席者原座位
- **預期 Red**：續局後變成空盤，或逾時後仍能落子
- **需求依據**：FR-008、FR-009、FR-010、FR-011、FR-015、SC-004、US2-1、US2-2、US2-3、US2-4

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| POST 及 GET /api/online/rooms/{roomId}/messages | B4、D1、D4 | 權限、原文字、排序、重播與跨重啟保存 | 畫面是否將標記當成元素 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照、已保存結果與最後在線 | 訊息保存由哪個內部方法提交 |
| 房內聊天、第三頁、原頁重整 | F4 | 文案、字面文字、排序與房外隔離 | 原收據與狀態碼 |

B4 發訊與讀取於 BE-28 後可用。依 OpenAPI、data/data-model.dbml D4、ui/plan.md O4 及 research.md §2–4，POST 是 BE-34、BE-35、BE-36、BE-39 的公開發訊入口。F4 發訊仍走該 HTTP，輪詢或同期的 sync、leave、play、准入／準備重播及 assessRooms 可另外改寫裁定；其中 sync 可為原席續期。Service、Store、OnlineRoom 參考沒有等價的公開發訊交易。BE-37 的 GET messages 只讀有權者清單，與同步、發訊重播的結果過濾分開觀測。savedGame、members 唯讀棋局與席位；由於不是訊息讀口，首讀後才由有權席 GET。

#### BE-28 發訊保存原文字及順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房內訊息遺失內容或順序
- **前置條件**：Fixture「一手盤」
- **輸入**：小明發 messageText=你好，小華發 messageText=輪到你；逐次發送後先唯讀保存棋步。兩人各 GET；以同庫重啟 HTTP，兩席以原憑證各再 GET
- **觀測通道**：各 HTTP 回應，首次列表及重啟後列表；唯讀 savedGame
- **預期輸出**：兩次 200，序號 1、2；各份列表逐項為原席 ID、暱稱小明及原文字「你好」、暱稱小華及原文字「輪到你」，重啟後同序同內容
- **必須不變**：原棋局與棋步；發訊回應顯示仍輪小華走第 2 手
- **預期 Red**：重啟後少一則或次序倒轉
- **需求依據**：FR-012、FR-015、US3-1

#### BE-29 房外拒絕讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼替代原席位憑證
- **前置條件**：Fixture「首則訊息」，小美知道房碼與房 ID，使用另一個憑證
- **輸入**：小美以自己憑證 GET 原房訊息
- **觀測通道**：拒絕回應，其後小明 GET 列表
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含訊息及房內狀態資料
- **必須不變**：小明列表仍只有「你好」
- **預期 Red**：小美取得原列表
- **需求依據**：FR-013、SC-005、US3-2

#### BE-30 房外拒絕寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST 及 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房外身分新增房內訊息
- **前置條件**：Fixture「首則訊息」；小美有原房碼與房 ID，用自己憑證
- **輸入**：小美 POST messageText=外來訊息
- **觀測通道**：HTTP 回應，隨即小明 GET 原房列表
- **預期輸出**：403 ROOM_FORBIDDEN，拒絕回應無訊息與房內狀態
- **必須不變**：原清單只有小明「你好」與原序號
- **預期 Red**：小明清單出現「外來訊息」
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
- **輸入**：T+30 小明送 messageText=仍在線
- **觀測通道**：回應後首次 savedGame、members，再由小華 GET 訊息
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；列表空
- **必須不變**：棋步與兩席最後在線
- **預期 Red**：回 403 但第一讀仍 in_progress，或訊息已寫入
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-35 在線對手發訊仍提交到期勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST 及 GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止有效新發訊略過當時應生效的逾時裁定
- **前置條件**：Fixture「對手在線」，T+29 後到首次唯讀前兩席無其他業務操作
- **輸入**：T+30 小華用新 ID 送 messageText=我還在
- **觀測通道**：HTTP 回應後、任何其他業務請求前，首次另連線唯讀 savedGame、members，然後小華 GET 訊息
- **預期輸出**：200、首讀 timeout、小華勝；列表恰一則小華「我還在」
- **必須不變**：第 1 手及兩席在線時間 T／T+29
- **預期 Red**：發訊成功但首讀仍 in_progress，或小華時鐘續期
- **需求依據**：FR-010、FR-012、US2-4

#### BE-36 暫離未到期發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止具資格的暫離者因聊天被當成回來
- **前置條件**：Fixture「錯開期限」
- **輸入**：T+31 小華發 messageText=仍在等待；T+40 小明用原憑證同步
- **觀測通道**：發訊及其後首次 savedGame、members，續以同步回應
- **預期輸出**：發訊 200、room.status=paused、game.result=in_progress；首讀仍 in_progress、無勝方、小華 T+10，沒有第 2 手。此後 T+40 同步為 void，只驗後續裁定
- **必須不變**：第 1 手與兩席最後在線
- **預期 Red**：發訊後小華被判 timeout 勝或時間改為 T+31
- **需求依據**：FR-010、FR-012、US2-4

#### BE-37 到期不可讀聊天列表

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止逾期玩家從聊天列表讀到原訊息
- **前置條件**：Fixture「首則訊息」。T+29 小華同步，唯讀基準為 in_progress、原一手，小明 T、小華 T+29
- **輸入**：T+30 小明 GET 聊天清單，首次保存觀測前不做任何同步
- **觀測通道**：HTTP 回應後、任何其他業務請求前，首次另連線唯讀 savedGame、members；之後小華 GET
- **預期輸出**：403 ROOM_FORBIDDEN 且無訊息；在所列隔離條件可成立時，首讀仍 in_progress、無勝方
- **必須不變**：兩席最後在線與原棋步，小華仍能讀到原「你好」
- **預期 Red**：GET 洩露原訊息；隔離時首讀變成 timeout 顯示 GET 改寫資料
- **需求依據**：FR-010、FR-013、US3-2

#### BE-38 到期同步快照過濾既有訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止過期同步傳出既有聊天
- **前置條件**：Fixture「首則訊息」；獨立兩房的小華分別 T+10、T+29 同步
- **輸入**：T+30 小明以原憑證同步；首觀測後才由小華讀清單
- **觀測通道**：第一份 HTTP 快照、小華 GET
- **預期輸出**：200、canAct=false、messages=[]；兩房依序 paused／finished，原先在線列為 timeout、小華勝
- **必須不變**：小華清單仍只有原「你好」
- **預期 Red**：任一快照含「你好」
- **需求依據**：FR-010、FR-013、US3-2

#### BE-39 到期可重播本人發訊收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：防止重播收據時恢復已過期的聊天權限
- **前置條件**：Fixture「首則訊息」，對手小華分兩房分別在 T+29、T+10 同步
- **輸入**：T+30 小明重送首則訊息原 ID 與 messageText=你好
- **觀測通道**：HTTP 回應後立即另連線首讀 savedGame、members，然後由仍具資格的小華 GET 驗證清單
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
- **輸入**：小華輸入並傳送字面字串 `<b>將軍</b>`，其中兩組尖括號為 U+003C、U+003E
- **觀測通道**：小明的聊天清單文字與公開 DOM
- **預期輸出**：一則小華訊息，文字碼位逐一等於 `<b>將軍</b>`，該則內容 DOM 只有文字、沒有 b 元素
- **必須不變**：原房、席與先前訊息
- **預期 Red**：只顯示粗體「將軍」或產生 b 元素
- **需求依據**：FR-014、US3-3

#### FE-09 聊天拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入或房外畫面
- **意圖**：防止拒絕情境缺少對應畫面提示
- **前置條件**：環境「身分」；同房雙頁已有小明「你好」
- **輸入**：小華輸入兩個 ASCII 空格並按「傳送」
- **觀測通道**：聊天室輸入、提示與訊息清單
- **預期輸出**：輸入區下方顯示「請輸入訊息」，保留輸入草稿
- **必須不變**：原有訊息及順序
- **預期 Red**：畫面沒有該情境提示，或原清單被寫入額外訊息
- **需求依據**：FR-013、US3-2

#### FE-10 聊天拒絕超長

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入或房外畫面
- **意圖**：防止拒絕情境缺少對應畫面提示
- **前置條件**：環境「身分」；同房雙頁已有小明「你好」
- **輸入**：小華輸入 101 個「好」並按「傳送」
- **觀測通道**：聊天室輸入、提示與訊息清單
- **預期輸出**：輸入區下方顯示「訊息最多 100 字」，保留輸入草稿
- **必須不變**：原有訊息及順序
- **預期 Red**：畫面沒有該情境提示，或原清單被寫入額外訊息
- **需求依據**：FR-013、US3-2

#### FE-11 房外聊天顯示權限限制

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入或房外畫面
- **意圖**：防止拒絕情境缺少對應畫面提示
- **前置條件**：環境「身分」；小明、小華在同房且有一則「你好」，小美頁面處於 UI §4 房外限制狀態
- **輸入**：以僅持原房碼、沒有席位憑證的小美查看房外聊天畫面
- **觀測通道**：聊天室輸入、提示與訊息清單
- **預期輸出**：房外限制顯示「僅房內玩家可讀取或傳送訊息」，沒有房內訊息；兩席仍見原清單
- **必須不變**：兩名原席各仍見「你好」及原序號
- **預期 Red**：畫面沒有該情境提示，或原清單被寫入額外訊息
- **需求依據**：FR-013、SC-005、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 成功落子至前景對手看到同手與新回合 ≤2 秒 | NFR 驗證 | NV-01 | 用兩頁及真服務量測，避免以凍結時鐘替代瀏覽器更新時間 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-04 |
| FR-003 | US1、US2 | BE-05、FE-01、BE-26 |
| FR-004 | US1 | BE-06、BE-14、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-07、BE-08、BE-09、BE-10、BE-12、DB-08、DB-09、DB-10、BE-16、BE-20、BE-22 |
| FR-006 | US1 | BE-11、BE-12、FE-01 |
| FR-007 | US1 | BE-13 |
| FR-008 | US2 | DB-11、DB-12、DB-13、BE-21、BE-23、BE-27、FE-06 |
| FR-009 | US2 | DB-08、DB-10、BE-16、BE-22、FE-06 |
| FR-010 | US2、US3 | DB-02、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、FE-06、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39 |
| FR-011 | US2 | DB-03、BE-15、FE-06 |
| FR-012 | US3 | BE-28、BE-31、BE-33、BE-35、BE-36、FE-07 |
| FR-013 | US2、US3 | BE-17、BE-24、BE-25、BE-26、BE-29、BE-30、BE-31、BE-32、BE-34、BE-37、BE-38、BE-39、FE-07、FE-09、FE-10、FE-11 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、BE-06、BE-11、DB-02、DB-03、DB-04、DB-06、DB-07、BE-15、BE-17、BE-18、BE-19、FE-06、BE-28、BE-33、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-12、BE-13、DB-02、DB-09、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-20、BE-21、BE-23、BE-24、BE-25、BE-26、BE-27、BE-30、BE-33、BE-34、BE-39 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | FE-06、FE-07 |
| SC-005 | US3 | BE-29、FE-07、FE-11 |

FR-002、FR-005、FR-007、FR-016 的細分拒絕、持久副作用與操作收據由後端觀測，前端案例負責實際使用路徑與可見狀態。FR-017、FR-018 只有前端可直接觀察。NFR-001、SC-001、SC-002 的見證是雙頁畫面。HTTP/Store 規則與 BrowserContext 互補，逐項依表列證據。

## 風險與未涵蓋

- 實作接線未執行驗證。research.md §3–4 的參考 Clock、首手與定時評估提供規劃依據；需確認真正注入及可隔離條件。
- 過期命令後的首讀不得使用 sync，因其能重新評估並保存裁定。使用 savedGame 和 members 的公開 SELECT；另須排除排程先寫。
- 既有人機細節沒有完整可執行參考，僅覆蓋模式入口、輪替、電腦期間禁操作及落子。API Error.message 未提供全部字串，使用 code 或 UI 規劃的可見文字。
- 部分寫入的故障注入與可分辨真正交易重疊的控制尚未證實。先驗證提交後的一致結果，保留相應歸因限制。

- HTTP 和瀏覽器案例保留實際授權、快照及可見結果。BE-15–BE-27 首讀可驗保存值，若不能證明排程及同房寫入者在命令之前未提交，命令歸因取相應 DB-03–DB-17 的受控交易。DB-15–DB-17 的回傳與提交效果待實作；若實際准入或準備交易接線無法隔離，原 HTTP 結果仍可檢查，但該路徑缺排程控制或獨立的寫入順序見證。
- 聊天缺少等價獨立發訊交易，也缺少 HTTP profile 停排程或識別寫入者的證據。BE-34、31A 的指定勝局、BE-36 的首讀等待及 BE-39 的在線勝／暫離等待，不能只從並行中的首讀歸因於發訊。保留各命令的授權、可見快照、訊息寫入／不重複、原收據及無續期。BE-37 可驗拒絕及不外洩；無背景隔離時，首讀已終局無法判定 GET 是否改寫。
- 獨立保存讀取可見結果、勝方、棋步與有效席，缺少持久房間 status、revision 及原 HTTP 收據觀測。BE-01 原房首讀可辨原席異動，缺少列出其他房間的公開口，無法發現未回傳的額外新房。
- FE-02 缺少可中途觀測渲染且控管舊回應交付的接線時，無法證明沒有短暫退版。FE-06 若不能在瀏覽器服務控制時間及各請求順序，保留可見的原席續局、提示和終局，無法從頁面辨識第一個裁定寫入者。FE-11 的房外聊天限制提示依 UI §4–5；提示文字由 UI §4–5 定義；實際加入拒絕與房外限制畫面的接線待開發。
