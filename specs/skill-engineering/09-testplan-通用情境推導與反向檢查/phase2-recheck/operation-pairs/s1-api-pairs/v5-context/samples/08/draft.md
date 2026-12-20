# 四子棋線上雙人對戰測試規劃

Phase 2 步驟 5 首次完整規劃。案例是待實作驗證的設計。情境與案例的對應見 [selected.md](selected.md)。以下來源路徑以 `project/` 為根，簡稱 S＝`specs/001-connect-four-online`。行為由 [規格](project/specs/001-connect-four-online/spec.md) 與 [HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml) 決定，測試控制與首讀依 [技術研究](project/specs/001-connect-four-online/research.md) §2–4 及參考宣告。合約 info 指定到期後，即使命令遭拒亦要在回應前保存應有裁定。US2 的落子「棋局不變」只套用棋步與盤面，逾期裁定獨立生效。具資格者在暫停中主動離房仍判認輸，已先裁定的終局則維持。

## 測試範疇

涵蓋准入、準備、行棋、終局、離房、重連、逾時、聊天、並發重送、持久恢復、舊回應及本機同步速度。不納入規格排除的技能、公開配對、會員、排行、重開、跨裝置接管及歷史清單。交易中途故障與部分時序的可觀測限制見「風險與未涵蓋」。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | S/ui/plan.md §3.3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | S/ui/plan.md §2、§3.3 O2、§3.4、§4–5 | US1、US2 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | S/ui/plan.md §3.3 O3、§4–5 | US1、US2、US3 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | S/ui/plan.md §3.3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | S/contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | S/contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | S/contracts/openapi.yaml syncRoom、leaveRoom、info，S/data/data-model.dbml D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | S/contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | S/data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | S/data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | S/data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | S/data/data-model.dbml d4_messages | US3 | 後端 |

## 測試組

| 測試組 | 層級與工具 | 命令 |
| --- | --- | --- |
| 後端 | JUnit 5 公開規則、真 MySQL 8.4 Store、Spring Boot HTTP 整合，Testcontainers | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | Node 狀態測試、Playwright Chromium 畫面與真 HTTP 雙頁整合 | `npm --prefix connect-four/frontend test`、`npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立准入、準備、行棋、等候離房及雙頁同步基線 |
| 2 | US2 離線後在期限內續局 | US1 | 從已開局或已走一手的房間控制在線時間 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用真准入、既有盤面、原席同步及重啟的邊界 |

## 環境

- **隔離庫**：每案一個新 MySQL 8.4 `connect_four_test` 及相同 Flyway 結構。重啟案在同案關閉 HTTP 並重新啟動，資料庫、時鐘與憑證保留。Store 案只連該庫，不啟動 HTTP/online 排程。若以 HTTP 建立遷移，於空庫階段完成並先關閉 HTTP，隨後才建立測試房。依 research §3–4 及 `OnlineTestEnvironment` 參考。
- **時間**：可控業務時鐘從 `T=2026-12-13T00:00:00Z` 開始。等待期間僅執行案例指定的同步。Store 命令用同一時點的 Instant 或 Clock。HTTP 可規劃以環境時間控制，但啟用的排程可能獨立寫入，固定 Clock 不能隔離排程。
- **身分與 ID**：A 小明、B 小華、X 小美、Y 小林各用自己的分頁憑證。HTTP 的 R/G/A/B 指前置建立回應的 room.id、game.id、各席會員 ID，C 指回傳房碼。測試供給的操作 ID O1、O2…依序為 `00000000-0000-4000-8000-000000000001`、末尾 `002` 等，同案指定重播才共用。前置 fixture ID 和本文輸入 ID 分開使用。異房、異棋局均取另一場實際建立的回應。
- **Store 輸入**：資料層案用測試供給的固定房、會員、操作 UUID。R、A、B、X 依序取上述 UUID 末尾 `101`–`104`；備選房 R2 為 `105`，其他各席採不同 UUID。hA、hB、hX 分別為 32 個 `01`、`02`、`03` 位元組的識別雜湊。H1 固定為 32 個 `11` 位元組，H2 為 32 個 `12` 位元組，後續不同輸入使用各自不同摘要，精確重播沿用該筆摘要。開局的 G 取 ready 返回的棋局 ID。Store 預期以對外可讀的 Members/SavedGame/輸出對照 D1–D3，Store 的拒絕不指定 Java 例外類型。
- **先手**：Store ready 的受控來源分別指定 A 或 B；其餘案例首手固定 A。HTTP/雙頁設計固定 A；參考環境提供值 0，接線仍待驗證。無法固定的雙頁環境，以開局兩頁共同顯示的先手 P、後手 Q 作角色，落欄序列及相對勝者不變。
- **本機前端**：兩個前景 Chromium 頁面使用獨立 BrowserContext，隔離無額外網路延遲。research §2 規劃測試服務 8194/5194，Java 單案參考環境可使用隨機埠。網路交錯測試由可控公開回應到達順序重現，瀏覽器續局案隔離指定頁面的請求；無關的主動請求在首讀前保持關閉。

## 測試案例

### 比對方式

`=` 表示該欄位逐值相同。清單「依序」表示元素、數量與次序完全相同；「恰好」表示該集合無多餘元素。「原收據」比對原操作的整份 receipt 及 HTTP 狀態，另依案例比對當前 room。「不變」與同案輸入前首次擷取值比較，棋局比對包含 ID、棋步、手數、結果；指定回合時也比對 currentMemberId 與 turnNumber。「不含」表示遞迴檢查整份回應沒有指定的房間、棋局、訊息資料或身分憑證。拒絕錯誤使用合約的 status/code，文案只有 UI 有原文時才比對整句。合約對同時符合數個拒絕條件的請求未指定優先序時，限於該入口列出的適用錯誤。下文 `POST ready/moves/sync/leave/messages` 和 `GET messages` 皆相對於 `/api/online/rooms/{R}`。join 為 `POST /api/online/rooms/join`，create 為 `POST /api/online/rooms`。Store 首讀從別條連線取得，以排除尚未提交的值。

### US1 與朋友從建房玩到終局

#### Seams

| 介面／公開入口 | 能抓到 | 抓不到 |
| --- | --- | --- |
| D1/D2 Store.registerRoom/joinRoom/ready/leave/play、members/moves/savedGame | 唯一席位、單局、房鎖內保存及重播差異；members、savedGame 和 moves 是首讀 | HTTP 認證、路由、畫面；createRoom/addMember/createGame/addMove 可建資料或低階寫入，無同等收據及業務資格 |
| B1/B2/B3 create/join/ready/moves/leave/sync；Service 同名對應方法 | 合約回應、原身分、不同請求競爭、房態及收據；Service 宣告接受原 Authorization | Service 獨立裝配及無排程執行未有證據，故用 Store 驗隔離提交；sync 會更新時間，禁止拿來當第一筆唯讀取證 |
| B2 OnlineRoom.play/snapshot | 重力、輪次、勝負與優先序 | 認證、棋局 ID、交易、重播 |
| F1/F2/F3 模式、等候、落欄與終局 | 可操作控制、訊息、同步、新舊快照 | 寫入者與鎖內順序 |

#### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| 店內單席 | Store.registerRoom(R, K7M4PX, A, 小明, hA, fixture ID, 摘要, T) | US1 DS01 後 |
| 店內雙席 | 店內單席；Store.joinRoom(K7M4PX, B, 小華, hB, fixture ID, 摘要, T) | US1 DS03 後 |
| 店內空盤 | 店內雙席，Store.ready 依序 A、B，各用獨立 fixture ID 與摘要、時間 T、首手指定 A | US1 DS05 後 |
| 店內一手 | 店內空盤，Store.play 用 A、G、第 1 手第 1 欄，時間 T | US1 DS07 後 |
| 網路單席 | A 以自己的 Bearer 送 create，暱稱小明，使用 fixture ID | US1 BE01 後 |
| 網路雙席 | 網路單席後 B 以自己的 Bearer 送 join，暱稱小華、房碼 C、fixture ID | US1 BE03 後 |
| 網路空盤 | 網路雙席，A、B 各送 ready，固定 A 先手 | US1 BE11 後 |
| 網路一手 | 網路空盤，A 第 1 手第 1 欄 | US1 BE21 後 |
| 網路滿欄 | 網路空盤，A、B 交替於第 3 欄下 6 手 | US1 BE21 後 |
| 網路六手 | 網路空盤，A、B 依序落欄 1,2,1,2,1,2 | US1 BE21 後 |
| 網路連四 | 網路六手，A 第 7 手第 1 欄 | US1 BE32 後 |
| 雙頁對局 | A、B 各開線上雙人，輸入暱稱，A 建房、B 按實際房碼加入，均按準備 | US1 AJ01 後 |
| 已關房碼 | 網路單席，以 A 送 leave，保留首次 create 回傳 C | US1 BE16 後 |

姓名「店內」的各 Fixture 指直接使用 Store 的資料庫狀態。重建均用新庫。以下全盤欄序各從空盤依次合法執行，最後一手前沒有連四。由欄與落點可逐步對照重力和手數。

- **和局序列**：6,5,7,1,1,7,7,2,2,4,4,5,2,5,1,2,4,1,4,4,7,6,3,4,7,6,2,2,5,3,1,7,1,6,6,3,5,6,5,3,3,3。
- **末手成線序列**：1,4,1,2,7,5,7,2,7,2,6,4,6,4,3,6,5,1,6,1,4,4,2,6,1,2,3,6,3,7,4,5,7,3,5,5,2,7,3,3,1,5。

#### DS01 保存第一席

- **類型**：TDD Slice
- **介面／seam**：D1 Store.registerRoom/members
- **意圖**：防止新房缺少首席
- **前置條件**：隔離庫、時間
- **輸入**：registerRoom(R,K7M4PX,A,小明,hA,O1,H1,T)
- **觀測通道**：Admission 與 members(R)
- **預期輸出**：回傳 R、A；members 恰好小明 A 一席
- **必須不變**：無，建房前沒有原席
- **預期 Red**：回傳房間 R 而 members 為空
- **需求依據**：FR-001、FR-015

#### DS02 重播只保存一房

- **類型**：TDD Slice
- **介面／seam**：D1 Store.registerRoom/members
- **意圖**：防止重試在後備識別另建一房
- **前置條件**：隔離庫、時間
- **輸入**：以 DS01 參數送兩次；後一次供應 R2、房碼 M8A7TX 及備用會員 X，憑證及 O1/H1 相同。另組同時送兩參數組
- **觀測通道**：兩份 Admission；members(R) 與 members(R2)
- **預期輸出**：各組僅一個房、席及收據被提交，兩次回同一組 ID，勝者庫一席，失敗候選庫零席
- **必須不變**：已有首筆結果的重播組，首個房與席 ID 不變
- **預期 Red**：兩份收據都稱成功且兩房各一席
- **需求依據**：FR-016

#### DS03 保存空席加入

- **類型**：TDD Slice
- **介面／seam**：D1 Store.joinRoom/members
- **意圖**：防止入房另建房或覆蓋原席
- **前置條件**：店內單席
- **輸入**：joinRoom(K7M4PX,B,小華,hB,O1,H1,T)
- **觀測通道**：Admission 與 members(R)
- **預期輸出**：R 內恰好 A、B，兩席顏色不同
- **必須不變**：A 的 ID、暱稱及席位
- **預期 Red**：只讀得到 B
- **需求依據**：FR-001、FR-002、FR-015

#### DS04 首席準備後仍無棋局

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.ready/members/savedGame
- **意圖**：防止只有一人準備就開局
- **前置條件**：店內雙席
- **輸入**：ready(R,hA,O1,H1,T,指定 A)
- **觀測通道**：Membership、members(R)、savedGame(R)
- **預期輸出**：A ready=true，B ready=false，savedGame 無值
- **必須不變**：兩席 ID、暱稱及在線時間
- **預期 Red**：savedGame 已有一個棋局 ID
- **需求依據**：FR-003

#### DS05 保存單一指定先手局

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.ready/savedGame
- **意圖**：防止第二席準備選錯先手
- **前置條件**：店內雙席；先依 DS04 準備 A
- **輸入**：ready(R,hB,O2,H2,T,指定 A)；重建另組指定 B
- **觀測通道**：Membership 與 savedGame(R)
- **預期輸出**：依資料組 firstMemberId=A、B；各組同一棋局 ID、棋步數 0、in_progress、無勝者
- **必須不變**：原兩席 ID
- **預期 Red**：指定 B 組讀到 A 先手
- **需求依據**：FR-003、FR-015

#### DS06 離房釋席並清準備

- **類型**：TDD Slice
- **介面／seam**：D1 Store.leave/members
- **意圖**：防止等候離房殘留準備
- **前置條件**：店內雙席；A 已準備
- **輸入**：leave(R,hB,O2,H2,Clock=T)
- **觀測通道**：Membership 與 members(R)；取證後 X 以對應參數 joinRoom
- **預期輸出**：只剩 A 且 ready=false；X 取得原空席
- **必須不變**：A 的 ID 及暱稱
- **預期 Red**：B 離席但 A ready=true
- **需求依據**：FR-007

#### DS07 保存最低空格的棋步

- **類型**：TDD Slice
- **介面／seam**：D2 Store.play/moves/savedGame
- **意圖**：防止合法落子保存錯手或錯欄
- **前置條件**：店內空盤
- **輸入**：以 hA/hB/hA 與不同 O1/O2/O3、摘要，依序 play(G,1,1,T)、play(G,2,7,T)、play(G,3,1,T)，各帶 R
- **觀測通道**：Played.game、moves(G)、savedGame(R)
- **預期輸出**：落點 (欄,列) 依序 (1,1),(7,1),(1,2)；棋步依序 (1,1),(2,7),(3,1)，下一手 4、B
- **必須不變**：每次原棋步保留且順序不變
- **預期 Red**：第三手回列 3，或首讀缺第三手
- **需求依據**：FR-004、FR-005、FR-015

#### BE01 首次建房

- **類型**：TDD Slice
- **介面／seam**：B1 create
- **意圖**：防止建房回應缺房碼或首席
- **前置條件**：隔離庫、時間；新 A 分頁
- **輸入**：A 送 {operationId:O1,nickname:小明}
- **觀測通道**：HTTP 與 members(回傳 R)
- **預期輸出**：201、room.status=waiting、非空房碼、一席小明、receipt.memberId=room.youMemberId；全回應不含憑證
- **必須不變**：無，原本無房
- **預期 Red**：201 但房碼空白
- **需求依據**：FR-001、FR-015

#### BE02 建房重播原收據

- **類型**：TDD Slice
- **介面／seam**：B1 create
- **意圖**：防止建房重送取得新房
- **前置條件**：隔離庫；新 A 分頁
- **輸入**：A 並送兩次 {operationId:O1,nickname:小明}；另組首回應不交給呼叫者，送同一 body
- **觀測通道**：兩份實際 HTTP 回應、DS02 另證資料層無第二房
- **預期輸出**：兩份 201、相同房碼及原收據、同一有效席
- **必須不變**：首筆已提交組原 room.id 與 seat ID
- **預期 Red**：第二個 201 指向另一房
- **需求依據**：FR-016

#### BE03 用房碼加入朋友

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止加入取得別間房
- **前置條件**：網路單席
- **輸入**：B 送 {operationId:O1,code:C,nickname:小華}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：201，room.id=R，B 的 ID 不同於 A，恰有兩席
- **必須不變**：A 席位與房碼
- **預期 Red**：B 回另一 room.id
- **需求依據**：FR-001、FR-002、US1-1

#### BE04 滿席拒絕

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止滿席等候房仍分配第三席
- **前置條件**：網路雙席
- **輸入**：X 送 {operationId:O1,code:C,nickname:小美}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：409 ROOM_FULL
- **必須不變**：原成員恰好 A、B
- **預期 Red**：201 或 members 出現 X
- **需求依據**：FR-002、US1-2

#### BE05 未知房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止不存在的房碼被接受
- **前置條件**：隔離庫
- **輸入**：X 送 {operationId:O1,code:UNKNOWN22,nickname:小美}
- **觀測通道**：HTTP
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無，目標房不存在
- **預期 Red**：201 並分配席位
- **需求依據**：FR-002、US1-2

#### BE06 已開局拒絕訪客接管

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止訪客以房碼接管原席
- **前置條件**：店內空盤；資料已提交，啟動 HTTP 並使業務時鐘仍為 T。使用該房的 K7M4PX 作 C
- **輸入**：X 送 {operationId:O1,code:C,nickname:小美}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：409 ROOM_UNAVAILABLE；無原席身分
- **必須不變**：原兩席 ID
- **預期 Red**：201 且 youMemberId=A 或 B
- **需求依據**：FR-011

#### BE07 競爭最後空席

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止兩名訪客同時取得最後一席
- **前置條件**：網路單席
- **輸入**：B 與 X 同時送各自 {operationId:O1,code:C,nickname:小華或小美}
- **觀測通道**：兩份 HTTP、members(R)
- **預期輸出**：一份 201、一份 409 ROOM_FULL；恰好 A 與成功者
- **必須不變**：A 的 ID、席位
- **預期 Red**：兩份 201
- **需求依據**：FR-002、FR-016

#### BE08 加入重播原席

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止相同加入再次配席
- **前置條件**：網路單席
- **輸入**：B 兩次送 {operationId:O1,code:C,nickname:小華}，分組覆蓋並送及首回應遺失後重送
- **觀測通道**：HTTP、members(R)
- **預期輸出**：兩份 201，收據相同，有效席恰好 A、B
- **必須不變**：重送組首筆加入結果
- **預期 Red**：有第二個 B 會員 ID
- **需求依據**：FR-016

#### BE09 已有憑證不能占二席

- **類型**：TDD Slice
- **介面／seam**：B1 join
- **意圖**：防止同憑證用新 ID 佔第二席
- **前置條件**：網路單席
- **輸入**：A 送 {operationId:O1,code:C,nickname:小明}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：409 ALREADY_JOINED
- **必須不變**：A 是唯一有效席
- **預期 Red**：201 且產生第二席
- **需求依據**：FR-016

#### BE10 第一人準備只標記自己

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止第一人準備即對雙方開局
- **前置條件**：網路雙席
- **輸入**：A 送 {operationId:O1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：200，A 已準備，B 未準備，room.game=null，savedGame 無值
- **必須不變**：原兩席
- **預期 Red**：B 也變已準備
- **需求依據**：FR-003

#### BE11 第二人準備取得空盤

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止雙方準備後未得到同先手的空盤
- **前置條件**：網路雙席，A 先 ready
- **輸入**：B 送 {operationId:O2}；之後 A、B 各送 sync
- **觀測通道**：B 的 ready、兩份 sync 及 savedGame(R)
- **預期輸出**：200，兩頁來源快照 game.id、firstMemberId=A、currentMemberId=A 相同；42 格 null、0 手
- **必須不變**：A、B 原席
- **預期 Red**：B 的成功回應沒有棋局，或 A 同步讀到不同先手
- **需求依據**：FR-003

#### BE12 同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止同時準備產生第二局
- **前置條件**：網路雙席
- **輸入**：A 與 B 各送一次 {operationId:O1} 並行
- **觀測通道**：HTTP、savedGame(R)，提交後兩席 sync
- **預期輸出**：兩份 200；雙方最後讀到同一個空盤 ID 與相同先手；每份非空 game 指向該局
- **必須不變**：原兩席
- **預期 Red**：兩次 ready 回不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE13 原準備重送

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止開局後重送失去原收據
- **前置條件**：網路雙席；A 以 O1、B 以 O2 準備
- **輸入**：A 再送 {operationId:O1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：200，重播 A 首次準備收據，當前 room.game 為已開的 G
- **必須不變**：棋局 G 與先手
- **預期 Red**：重送改回開局收據
- **需求依據**：FR-003、FR-016、US1-3

#### BE14 房外準備

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止外人可替席準備
- **前置條件**：網路雙席
- **輸入**：X 送 {operationId:O1}
- **觀測通道**：HTTP、members(R)、savedGame(R)
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：兩席均未準備、沒有棋局
- **預期 Red**：200 且其中一席 ready=true
- **需求依據**：FR-016

#### BE15 等候補位清準備

- **類型**：TDD Slice
- **介面／seam**：B3 leave、B1 join
- **意圖**：防止換人後沿用原房準備
- **前置條件**：網路雙席，A 已 ready
- **輸入**：B 送 leave {operationId:O1}；先讀成員後 X 送 join {operationId:O2,code:C,nickname:小美}
- **觀測通道**：leave、members(R)、join
- **預期輸出**：leave 200 且只剩未準備 A；join 201，X 可補位
- **必須不變**：A 的 ID 及原房碼
- **預期 Red**：補位後 A 仍已準備
- **需求依據**：FR-007、US1-7

#### BE16 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 leave、B1 join
- **意圖**：防止可重新使用空房房碼
- **前置條件**：網路單席
- **輸入**：A 送 leave {operationId:O1}；X 送 join {operationId:O2,code:C,nickname:小美}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：leave 200、零有效席；join 404 ROOM_NOT_FOUND
- **必須不變**：無，末席及可加入狀態須改變
- **預期 Red**：X 收到 201
- **需求依據**：FR-002、FR-007、US1-7

#### BE17 離開重播

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止原離房重送回房或失去收據
- **前置條件**：網路雙席，B 以 O1 離房
- **輸入**：B 再送 {operationId:O1}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：200、原收據、room=null
- **必須不變**：A 唯一有效席
- **預期 Red**：重送取得新的收據或 room 快照
- **需求依據**：FR-016

#### BE18 房外離開

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止房外憑證移除原席
- **前置條件**：網路雙席
- **輸入**：X 送 {operationId:O1}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：403 ROOM_FORBIDDEN，無 room 快照
- **必須不變**：有效席 A、B
- **預期 Red**：200 或原席少一位
- **需求依據**：FR-016

#### BE19 已開局的新準備不能再開局

- **類型**：TDD Slice
- **介面／seam**：B1 ready
- **意圖**：防止新準備操作替換棋局
- **前置條件**：網路空盤
- **輸入**：A 送 {operationId:O1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：保持原 G；若回成功快照仍指向 G，若回拒絕限合約 ROOM_UNAVAILABLE
- **必須不變**：原 G、0 手與先手
- **預期 Red**：出現新 game.id
- **需求依據**：FR-003、FR-016

#### BE20a 修改同 ID 的輸入衝突

- **類型**：TDD Slice
- **介面／seam**：B1 create
- **意圖**：防止同 ID 改暱稱又建立新房
- **前置條件**：A 已送 create {operationId:O1,nickname:小明}
- **輸入**：A 送 create {operationId:O1,nickname:小林}
- **觀測通道**：HTTP、members(原房)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原房仍只有小明
- **預期 Red**：回新房 201
- **需求依據**：FR-016

#### BE20b 修改同 ID 的動作衝突

- **類型**：TDD Slice
- **介面／seam**：B1 ready、B3 leave
- **意圖**：防止同 ID 改為離房仍被接受
- **前置條件**：網路雙席，A 以 O1 ready
- **輸入**：A 送 leave {operationId:O1}
- **觀測通道**：HTTP、members(R)
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：A 仍在房且 ready=true
- **預期 Red**：200 且 A 消失
- **需求依據**：FR-016

#### BE21 確認重力與換手

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止合法棋子浮空或盤面不同步
- **前置條件**：網路空盤
- **輸入**：A、B、A 各送 {operationId:O1/O2/O3,gameId:G,turnNumber:1/2/3,columnNumber:1/7/1}
- **觀測通道**：每份 HTTP、moves(G)
- **預期輸出**：三份 200；最低列依序 1、1、2；moveCount=1、2、3，currentMemberId=B、A、B，saved 欄序 1,7,1
- **必須不變**：已確認棋步依序保留
- **預期 Red**：第三手位於第 3 列
- **需求依據**：FR-004、FR-005

#### BE22 同一手只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止同操作重送新增第二手
- **前置條件**：網路空盤
- **輸入**：A 同時送兩次 {operationId:O1,gameId:G,turnNumber:1,columnNumber:1}；另組丟首回應再送
- **觀測通道**：HTTP、moves(G)
- **預期輸出**：兩份 200 回原棋步、原收據，僅一顆紅棋、moveCount=1、下一手 B
- **必須不變**：首筆已提交重播組的棋步
- **預期 Red**：同房有兩手或又變成 A 回合
- **需求依據**：FR-016、SC-003

#### BE23 不同 ID 的同手競爭

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止兩個不同命令都確認同一手
- **前置條件**：網路空盤
- **輸入**：A 並送兩份 {operationId:O1/O2,gameId:G,turnNumber:1,columnNumber:1/2}
- **觀測通道**：HTTP、moves(G)
- **預期輸出**：恰好一份 200，失敗為適用的 409 STALE_TURN 或 WRONG_TURN；持久棋步只有成功回應那一手
- **必須不變**：原 G
- **預期 Red**：兩份 200 或保存兩手
- **需求依據**：FR-005、FR-016

#### BE24 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止非當前席能代走
- **前置條件**：網路空盤
- **輸入**：B 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋局仍為空盤、0 手、in_progress
- **預期 Red**：200 且 1 手
- **需求依據**：FR-005、US1-5

#### BE25 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止當前玩家可提交舊手數
- **前置條件**：網路一手
- **輸入**：B 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:2}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：409 STALE_TURN
- **必須不變**：原棋局一手與結果
- **預期 Red**：200 且加第二手
- **需求依據**：FR-005、US1-5

#### BE26 拒絕另一棋局 ID

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止當前手用其他棋局 ID 仍能落子
- **前置條件**：網路空盤，另用獨立名額與憑證建立同樣的空盤並取 G2
- **輸入**：A 對 R 送 {operationId:O1,gameId:G2,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP、兩房 savedGame
- **預期輸出**：409 STALE_TURN
- **必須不變**：兩房均為原空盤
- **預期 Red**：任一局新增一手
- **需求依據**：FR-005

#### BE27 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止滿欄接受第七顆
- **前置條件**：網路滿欄
- **輸入**：A 送 {operationId:O1,gameId:G,turnNumber:7,columnNumber:3}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：原 6 手與結果
- **預期 Red**：200 且棋步 7 存在
- **需求依據**：FR-005、US1-5

#### BE28 拒絕欄界之外

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止接受棋盤外的欄
- **前置條件**：網路空盤
- **輸入**：A 各送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:0} 與 O2、columnNumber:8
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：400 INVALID_COLUMN，或合約格式驗證 INVALID_REQUEST
- **必須不變**：0 手及原結果
- **預期 Red**：200、持久棋步欄為 0 或 8
- **需求依據**：FR-005、US1-5

#### BE29 終局後拒落

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止終局後仍加棋步
- **前置條件**：網路六手；A 成功第七手第 1 欄
- **輸入**：B 送 {operationId:O1,gameId:G,turnNumber:8,columnNumber:2}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手、connect_four、勝方 A
- **預期 Red**：保存第八手
- **需求依據**：FR-005、FR-006、US1-5

#### BE30 未開局拒落

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止未開局房收到落子即建棋局
- **前置條件**：網路雙席，另場建立真局取得 G2
- **輸入**：A 送 {operationId:O1,gameId:G2,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：409 GAME_UNAVAILABLE
- **必須不變**：原房仍無棋局
- **預期 Red**：R 已保存空盤或一手
- **需求依據**：FR-005

#### BE31 房外拒落

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止外人能走棋或讀盤
- **前置條件**：網路空盤
- **輸入**：X 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含棋局與成員資料
- **必須不變**：原空盤、無勝者
- **預期 Red**：403 帶回 room.game 或 200
- **需求依據**：FR-016

#### BE32 四方向連線

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止某一合法方向連四漏判
- **前置條件**：網路空盤，各組先確認序列的最後一手前均 in_progress
- **輸入**：逐手交替送不同 operationId 與當前 turnNumber；直 1,2,1,2,1,2,1；橫 1,7,2,7,3,6,4；斜降 6,5,4,7,5,5,7,6,4,4,2,4；斜升 2,3,4,1,3,3,1,2,4,4,6,4
- **觀測通道**：末手 HTTP、savedGame(R) 首讀，之後兩席 sync
- **預期輸出**：末手 200，connect_four；直/橫勝 A 且 7 手，雙斜勝 B 且 12 手；兩席勝方相同，currentMemberId 及 turnNumber=null
- **必須不變**：所有末手前棋步
- **預期 Red**：斜向末手仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE33 滿盤無線和局

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止滿盤無線卻未和局
- **前置條件**：網路空盤先走和局序列前 41 手
- **輸入**：B 送 {operationId:O1,gameId:G,turnNumber:42,columnNumber:3}
- **觀測通道**：HTTP、savedGame(R)，其後雙方 sync
- **預期輸出**：42 手、draw、winnerMemberId=null，兩席終局與空回合相同
- **必須不變**：前 41 手
- **預期 Red**：42 手仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE34 滿盤有線連四優先

- **類型**：TDD Slice
- **介面／seam**：B2 moves、D2 savedGame
- **意圖**：防止第 42 手連四誤判和局
- **前置條件**：網路空盤先走末手成線序列前 41 手
- **輸入**：B 送 {operationId:O1,gameId:G,turnNumber:42,columnNumber:5}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：42 手、connect_four、勝方 B
- **必須不變**：前 41 手
- **預期 Red**：draw、無勝方
- **需求依據**：FR-006、US1-6

#### AJ01 兩個分頁從建房玩到七手終局

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2、B1/B2/B3／兩個真服務頁面
- **意圖**：防止朋友在不同分頁無法完成同一局。
- **前置條件**：本機前端、隔離庫；A、B 未入房。
- **輸入**：
  1. A 選「線上雙人」，填「小明」並按「建立房間」。B 選同模式，以 A 顯示的房碼、暱稱「小華」按「加入房間」。
  2. A 與 B 各按「準備」。
  3. 依開局的先手 P、後手 Q 交替，按欄 1,2,1,2,1,2。每手在兩頁確認後才進下一手。
  4. P 按第 1 欄。
- **觀測通道**：兩頁房碼、席位文字、棋盤、手數、回合與欄位控制。
- **預期輸出**：
  1. 同房碼、不同顏色的兩席。
  2. 兩頁同一空盤與同一首手，僅 P 可落。
  3. 每步雙頁可見同一棋盤與手數。欄 1 累積 P 三顆，欄 2 累積 Q 三顆，下一手輪 P。
  4. 兩頁都顯示 P 暱稱獲勝及 7 手，所有落欄控制停止。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-4、US1-6

#### FE01 空白暱稱提示

- **類型**：TDD Slice
- **介面／seam**：F1 建立房間
- **意圖**：防止空白暱稱沒有欄位提示
- **前置條件**：本機前端，新頁選線上雙人
- **輸入**：暱稱輸入兩個空格，按建立房間
- **觀測通道**：暱稱欄下方與目前區域
- **預期輸出**：顯示「請輸入暱稱」且仍在表單
- **必須不變**：本頁未有席位
- **預期 Red**：未顯示提示即進入等候房
- **需求依據**：FR-001

#### FE02 空房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止空房碼沒有欄位提示
- **前置條件**：本機前端，新頁
- **輸入**：輸入小華，房碼空白，按加入房間
- **觀測通道**：房碼欄下方
- **預期輸出**：顯示「請輸入房碼」
- **必須不變**：仍未有席位
- **預期 Red**：無房碼提示
- **需求依據**：FR-001

#### FE03 加入拒絕提示

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止加入遭拒卻顯示錯誤原因
- **前置條件**：網路雙席或已關房碼；X 用新頁
- **輸入**：小美輸入雙席房碼或已關房碼，按加入房間
- **觀測通道**：表單下方、目前區域
- **預期輸出**：雙席組「房間已滿」；已關房組「找不到房間，或房碼已失效」
- **必須不變**：X 未有席位
- **預期 Red**：滿席組顯示加入成功
- **需求依據**：FR-002、US1-2

#### FE04 等候補位的準備狀態

- **類型**：TDD Slice
- **介面／seam**：F1/F3 等候、離開
- **意圖**：防止新人加入仍顯示舊準備
- **前置條件**：透過 UI 建立雙席等候房，A 按準備，B 未按
- **輸入**：B 按離開房間；X 以暱稱小美及同房碼加入
- **觀測通道**：A、X 的等候頁
- **預期輸出**：小美補原空席，A 未準備，仍無可落棋盤
- **必須不變**：原房碼及 A 席位
- **預期 Red**：A 顯示已準備
- **需求依據**：FR-007、US1-7

#### FE05 同房較舊快照

- **類型**：TDD Slice
- **介面／seam**：F2 著棋/同步
- **意圖**：防止晚到舊版回退本房盤面
- **前置條件**：雙頁對局；備妥同房 revision 8 的 1 手（A 欄 1）、revision 9 的 2 手（B 欄 2）公開回應
- **輸入**：先送達 revision 9，再送達 revision 8，分組讓晚到者為落子或同步回應
- **觀測通道**：棋盤、手數及回合
- **預期輸出**：收到 8 後仍顯示 2 手與輪到 A
- **必須不變**：版 9 棋盤及回合
- **預期 Red**：回到 1 手、輪到 B
- **需求依據**：FR-004、US1-4

#### FE06 切房後遲到快照

- **類型**：TDD Slice
- **介面／seam**：F2 目前棋盤
- **意圖**：防止上一房的回應覆蓋目前房
- **前置條件**：本機前端，R1 離房後進入 R2，R2 空盤
- **輸入**：先送達 R2 的空盤回應，再送達 R1 較高 revision 的 1 手回應
- **觀測通道**：房碼、手數、棋盤
- **預期輸出**：仍在 R2、0 手
- **必須不變**：R2 盤面與房碼
- **預期 Red**：房碼變 R1 或顯示 1 手
- **需求依據**：FR-004

#### FE07 同機模式可下棋

- **類型**：TDD Slice
- **介面／seam**：F1 同機雙人
- **意圖**：防止模式入口改版破壞同機落子
- **前置條件**：本機前端，模式選單
- **輸入**：按同機雙人，按第 1 欄
- **觀測通道**：棋盤與座位文字
- **預期輸出**：第 1 欄底格顯示首手棋，換對方
- **必須不變**：無，初始空格與回合須改變
- **預期 Red**：按欄後棋盤仍空
- **需求依據**：FR-017、US1-8

#### FE08 人機模式可下棋

- **類型**：TDD Slice
- **介面／seam**：F1 人機對戰
- **意圖**：防止模式入口改版破壞人機回合
- **前置條件**：本機前端，模式選單
- **輸入**：按人機對戰，於玩家回合按第 1 欄
- **觀測通道**：棋盤與座位文字
- **預期輸出**：顯示玩家第 1 欄底格，電腦回合停止玩家輸入且電腦提交合法一手
- **必須不變**：玩家首顆留在底格
- **預期 Red**：進入電腦回合後仍可再次輸入
- **需求依據**：FR-017、US1-8

#### FE09 線上外觀

- **類型**：TDD Slice
- **介面／seam**：F1/F2 棋盤與座位
- **意圖**：防止線上盤失去指定配色或字體
- **前置條件**：雙頁對局
- **輸入**：A、B 輪流按第 1、第 2 欄
- **觀測通道**：可見盤面色值與頁面計算字體
- **預期輸出**：背景 #0B1630、棋子 #F76472 與 #FFD15C，字族為 UI §2 的 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：房碼與座位身分
- **預期 Red**：棋子顏色相同或棋盤字族為 serif
- **需求依據**：FR-018、US1-8

#### NV01 兩個前景頁在 2 秒內同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B2/B3／真服務落子確認至對手畫面
- **意圖**：防止等待下一輪同步時超過 2 秒。
- **前置條件**：本機前端；各輪使用雙頁對局，前景且無附加網路延遲。
- **量測步驟**：重建 5 局，每局確認 4 手，交替落欄 1,2,3,4。各局依相對於對手前一次同步回應的 0、250、500、750、900 毫秒開始第一手，其後每手等兩頁確認再落。每筆以落子命令確認成功時刻起算，至對手欄、手數與新回合均已呈現，以同一量測時鐘記錄。若對手先呈現結果且確認成功時仍維持該狀態，計為 0 毫秒。
- **觀測通道**：落子成功回應時刻、對手畫面棋子與回合出現時刻。
- **通過門檻**：20 筆均 ≤2,000 毫秒，且欄位、手數與換手完全正確。
- **執行時機**：US1 雙頁流程與畫面案例完成後執行。
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### Seams

| 介面／公開入口 | 能抓到 | 抓不到 |
| --- | --- | --- |
| D2/D3 Store.play、leave、sync、assessRooms，另由 savedGame、moves、members 首讀 | 同一原會員雜湊、當前合法手與精確時間下，隔離提交後的結果、棋步與現役席時間 | HTTP Auth、錯誤映射；members 看不到已離席者時間；savedGame 可辨唯一終局、不能辨已保存 paused |
| B2/B3 moves、leave、sync 與原 Authorization 的 Service 對應方法 | 原身分、傳輸、可見等待/裁定與拒絕 | online context 可能啟用排程。Service 建構及獨立接線資料不足，不假定可取代 Store 隔離 |
| B3 OnlineRoom.evaluate/checkIn/away/expired、resign/play/snapshot；Store.assessRooms | 領域門檻、回傳 paused；直接 Store 可查離線裁定提交，兩者各有用途 | Domain 不能認證或提交；直接 Store 不驗排程接線。排程參考類別及方法皆非公開 |
| F3 原頁斷線、重整、確認離房 | 等待提示、可用性、同頁恢復與終局呈現 | 副作用寫入者及真實鎖內先後 |

#### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| 店內單離線 | 店內空盤（A 當前）或店內一手（B 當前）；先確認 A、B 最後在線均 T。T+1 秒由 B 以 hB 呼叫 Store.sync，準備 5 秒門檻 | US2 DS12 後（DS12 自身由店內空盤建立） |
| 店內一席鮮活 | 店內空盤（A 當前）或店內一手（B 當前），A、B 初值 T。T+29 秒 B 以 hB 同步，首讀 A=T、B=T+29；之後到 T+30。此時 A 到期、B 在線 | US2 DS12 後 |
| 店內另一席暫離 | 同上，但 B 於 T+10 同步，接著停在 T+30，資料為 A=T、B=T+10。B 在自己的期限內但已暫離 | US2 DS12 後 |
| 店內雙到期 | 店內空盤或店內一手，雙席在線初值 T，沒有進一步同步，時鐘 T+30 | US1 DS07 後 |
| 網路時序對局 | 網路空盤（A 當前）或網路一手（B 當前）；按資料組由 B 在 T+1、T+10 或 T+29 送 sync，A 保持 T；雙到期組均不送。HTTP 只送指定操作，首讀前關閉頁面請求，排程仍可能執行 | US1 BE21 後 |
| 雙頁一手 | 雙頁對局的 P 按第 1 欄，兩頁確認一手。在時間 T 由兩頁同步，接著隔離 P | US1 AJ01 後 |
| 店內七手終局 | 店內空盤，Store.play 依序 hA/hB 交替落 1,2,1,2,1,2,1；不同操作 ID，時間 T | US1 DS07 後 |

「隔離首讀」指 Store 回傳或拒絕後，首個動作為從另一連線讀取 savedGame、moves 或 members，沒有 HTTP Context、其他請求或另外執行定時評估。HTTP 對應案保留真傳輸及可見結果。其首讀不含 sync，除非案例的目標操作就是 sync，或已先完成唯讀取證。

#### DS10 保存合格成員認輸

- **類型**：TDD Slice
- **介面／seam**：D2 Store.leave/savedGame
- **意圖**：防止認輸回成功卻沒保存勝方
- **前置條件**：店內一手；第一組 T+1 雙方在線，第二組同局在 T+5 由仍具資格 A 離房，該組先由 B 於 T+4 同步且於 T+5 直接評估為 paused
- **輸入**：A 呼叫 leave(R,hA,O1,H1,Clock=資料組時間)
- **觀測通道**：隔離首讀 savedGame(R)、members(R)
- **預期輸出**：resignation，勝方 B，A 釋席
- **必須不變**：棋步仍為 1 手，B 的最後在線仍為輸入前值
- **預期 Red**：離房完成，savedGame 仍 in_progress
- **需求依據**：FR-008、FR-010、US2-1

#### DS11 離房後評估不改既定勝負

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms/savedGame
- **意圖**：防止到期覆蓋連四終局
- **前置條件**：店內七手終局
- **輸入**：在 T+1 呼叫 leave(R,hB,O1,H1,Clock=T+1) 並首讀；再在 T+30 呼叫 assessRooms(Clock=T+30) 並首讀
- **觀測通道**：兩次隔離首讀 savedGame(R)
- **預期輸出**：兩次均為七手 connect_four，勝 A
- **必須不變**：終局與棋步
- **預期 Red**：一次讀到 timeout 或 void
- **需求依據**：FR-006、FR-008、FR-010、FR-016

#### DS12 未到暫離門檻仍可行棋

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync/members
- **意圖**：防止四捨五入提前停止遊戲
- **前置條件**：店內空盤，A、B 在線時間 T
- **輸入**：B 呼叫 sync(R,hB,Clock=T+4.999999秒)
- **觀測通道**：Membership、隔離首讀 members(R)
- **預期輸出**：Room.status=playing；A=T、B=T+4.999999秒
- **必須不變**：原 G、0 手、A 的時間
- **預期 Red**：回 paused 或 A 被續期
- **需求依據**：FR-009、FR-010

#### DS13 恰五秒的在線當前席落子遭暫停

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/members/moves
- **意圖**：防止達門檻卻接受 B 當前一手
- **前置條件**：店內單離線的 B 當前組，B=T+1、A=T
- **輸入**：B 於 T+5 送 play(R,hB,O1,H1,G,2,2,T+5)
- **觀測通道**：命令拒絕，隔離首讀 savedGame/moves/members
- **預期輸出**：拒絕，只有原第 1 手，結果 in_progress；HTTP/領域案例另驗 paused
- **必須不變**：A=T、B=T+1；原 G 與棋步
- **預期 Red**：B 的合法手成功保存
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DS14 恰五秒由原席同步可返回

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync/members
- **意圖**：防止五秒門檻誤當成不可返回
- **前置條件**：店內單離線的空盤組
- **輸入**：A 呼叫 sync(R,hA,Clock=T+5)
- **觀測通道**：Membership、隔離首讀 members(R)
- **預期輸出**：playing，原 A 仍可行棋，A=T+5、B=T+1
- **必須不變**：原 G、盤面、當前 A
- **預期 Red**：回 paused 或 A 仍為 T
- **需求依據**：FR-009、FR-010

#### DS15 另一席仍暫離時同步只續本人

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync/members
- **意圖**：防止同步把仍離線的對手一起恢復
- **前置條件**：店內一手，A、B 最後在線 T；時鐘 T+20
- **輸入**：A 呼叫 sync(R,hA,Clock=T+20)
- **觀測通道**：Membership、隔離首讀 members(R)
- **預期輸出**：paused，A=T+20、B=T，原一手與 B 回合
- **必須不變**：B 的時間與棋局
- **預期 Red**：回 playing 或 B=T+20
- **需求依據**：FR-010、FR-011

#### DS16a 到期者同步且對手在線

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止到期者同步且對手在線違反期限分支
- **前置條件**：店內一席鮮活空盤組
- **輸入**：A 呼叫 sync(R,hA,Clock=T+30)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：finished、timeout、勝 B；A=T、B=T+29，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：回傳仍可行棋，或 A 變 T+30
- **需求依據**：FR-010、FR-011、US2-4

#### DS16b 在線者同步並續期

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止在線者同步並續期違反期限分支
- **前置條件**：店內一席鮮活空盤組
- **輸入**：B 呼叫 sync(R,hB,Clock=T+30)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：finished、timeout、勝 B；A=T、B=T+30，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：savedGame 仍 in_progress，或 B 仍 T+29
- **需求依據**：FR-010、FR-011、US2-4

#### DS16c 到期者在對手暫離時同步

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止到期者在對手暫離時同步違反期限分支
- **前置條件**：店內另一席暫離空盤組
- **輸入**：A 呼叫 sync(R,hA,Clock=T+30)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：paused、in_progress、無勝者；A=T、B=T+10，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：A 變 T+30，或先裁 B 勝
- **需求依據**：FR-010、FR-011、US2-4

#### DS16d 暫離對手在自身期限內同步

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止暫離對手在自身期限內同步違反期限分支
- **前置條件**：店內另一席暫離空盤組；到期 A 已可讀等待
- **輸入**：B 呼叫 sync(R,hB,Clock=T+30)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：finished、timeout、勝 B；A=T、B=T+30，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：仍 paused，或 B 未續期
- **需求依據**：FR-010、FR-011、US2-4

#### DS16e 雙到期同步作廢

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止雙到期同步作廢違反期限分支
- **前置條件**：店內雙到期空盤組
- **輸入**：A 呼叫 sync(R,hA,Clock=T+30)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：finished、void、無勝者；A、B 均 T，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：in_progress 或呼叫者被續期
- **需求依據**：FR-010、FR-011、US2-4

#### DS16f 已到期者唯可讀既定終局

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync/members/savedGame
- **意圖**：防止已到期者唯可讀既定終局違反期限分支
- **前置條件**：店內一席鮮活空盤組，於 T+30 先依 DS16a 保存 timeout、勝 B
- **輸入**：A 呼叫 sync(R,hA,Clock=T+31)
- **觀測通道**：Membership、隔離首讀 savedGame(R)、members(R)
- **預期輸出**：finished、timeout、勝 B；A=T、B=T+29，原會籍回傳同一 A/B ID
- **必須不變**：原 G 與原棋步；逐席時間依預期比對
- **預期 Red**：房態恢復 playing，或 A=T+31
- **需求依據**：FR-010、FR-011、US2-4

#### DS17a 直接定時評估逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms/savedGame/members
- **意圖**：防止定時不保存在線對手勝
- **前置條件**：店內一席鮮活空盤組
- **輸入**：assessRooms(Clock=T+30)
- **觀測通道**：隔離首讀 savedGame(R) 與 members(R)
- **預期輸出**：timeout、勝 B
- **必須不變**：A=T、B=T+29，0 手
- **預期 Red**：in_progress
- **需求依據**：FR-010

#### DS17b 直接定時評估等待

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms/savedGame/members、B3 OnlineRoom.evaluate
- **意圖**：防止定時把仍可返回的對手提前裁為勝者
- **前置條件**：店內另一席暫離空盤組；相同棋步和席位可由 OnlineRoom(G,Side(A,red),Side(B,yellow),[]) 公開建構
- **輸入**：assessRooms(Clock=T+30)；另在獨立領域實例 evaluate(T,T+10,T+30)
- **觀測通道**：隔離首讀 savedGame(R)、members(R) 及 evaluate 回傳
- **預期輸出**：savedGame 仍 in_progress、無勝者；evaluate.status=paused，不能由這個回傳推論 Store 保存了 paused
- **必須不變**：A=T、B=T+10、0 手
- **預期 Red**：savedGame 為 timeout 或領域狀態 playing
- **需求依據**：FR-010

#### DS17c 直接定時評估雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms/savedGame/members
- **意圖**：防止定時未保存雙到期作廢
- **前置條件**：店內雙到期空盤組
- **輸入**：assessRooms(Clock=T+30)
- **觀測通道**：隔離首讀 savedGame(R)、members(R)
- **預期輸出**：void、無勝者
- **必須不變**：0 手，A=T、B=T
- **預期 Red**：in_progress 或任一人獲勝
- **需求依據**：FR-010

#### DS17d 恰 5 秒的直接評估領域結果

- **類型**：TDD Slice
- **介面／seam**：B3 OnlineRoom.evaluate、D3 Store.assessRooms/members
- **意圖**：防止定時門檻將五秒視為仍在線
- **前置條件**：店內單離線空盤組；OnlineRoom(G,Side(A,red),Side(B,yellow),[])
- **輸入**：assessRooms(Clock=T+5)；另於領域實例 evaluate(T,T+1,T+5)
- **觀測通道**：隔離首讀 members/savedGame、領域 evaluate 回傳
- **預期輸出**：領域狀態 paused；Store 首讀棋局仍 in_progress、無勝者
- **必須不變**：A=T、B=T+1、0 手
- **預期 Red**：領域 playing 或定時替 A 續期
- **需求依據**：FR-009、FR-010

#### DS18a 到期當前 A 落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/moves/savedGame/members
- **意圖**：防止到期當前 A 落子時漏做適用的期限裁定
- **前置條件**：店內一席鮮活空盤組；G、當前席及下一手已確認
- **輸入**：play(R,hA,O1,H1,G,1,2,T+30)
- **觀測通道**：拒絕訊號；隔離首讀 savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕且保存 timeout、勝 B；仍等待組只能確證尚未終局、原時間及原手數
- **必須不變**：原 G、原棋步；A=T、B=T+29
- **預期 Red**：回拒絕但保存結果仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### DS18b 在線當前 B 落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/moves/savedGame/members
- **意圖**：防止在線當前 B 落子時漏做適用的期限裁定
- **前置條件**：店內一席鮮活一手組；G、當前席及下一手已確認
- **輸入**：play(R,hB,O1,H1,G,2,2,T+30)
- **觀測通道**：拒絕訊號；隔離首讀 savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕且保存 timeout、勝 B；仍等待組只能確證尚未終局、原時間及原手數
- **必須不變**：原 G、原棋步；A=T、B=T+29
- **預期 Red**：接受 B 的第二手或結果仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### DS18c 到期 A 落子而 B 暫離

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/moves/savedGame/members
- **意圖**：防止到期 A 落子而 B 暫離時漏做適用的期限裁定
- **前置條件**：店內另一席暫離空盤組；G、當前席及下一手已確認
- **輸入**：play(R,hA,O1,H1,G,1,2,T+30)
- **觀測通道**：拒絕訊號；隔離首讀 savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕且保存 in_progress、無勝者；仍等待組只能確證尚未終局、原時間及原手數
- **必須不變**：原 G、原棋步；A=T、B=T+10
- **預期 Red**：接受第一手或裁 B 勝
- **需求依據**：FR-005、FR-010、US2-4

#### DS18d 暫離當前 B 落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/moves/savedGame/members
- **意圖**：防止暫離當前 B 落子不構成返回時漏做適用的期限裁定
- **前置條件**：店內另一席暫離一手組；G、當前席及下一手已確認
- **輸入**：play(R,hB,O1,H1,G,2,2,T+30)
- **觀測通道**：拒絕訊號；隔離首讀 savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕且保存 in_progress、無勝者；仍等待組只能確證尚未終局、原時間及原手數
- **必須不變**：原 G、原棋步；A=T、B=T+10
- **預期 Red**：B 更新 T+30、接受第二手或裁 B 勝
- **需求依據**：FR-005、FR-010、US2-4

#### DS18e 雙到期時當前 A 落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/moves/savedGame/members
- **意圖**：防止雙到期時當前 A 落子時漏做適用的期限裁定
- **前置條件**：店內雙到期空盤組；G、當前席及下一手已確認
- **輸入**：play(R,hA,O1,H1,G,1,2,T+30)
- **觀測通道**：拒絕訊號；隔離首讀 savedGame(R)、moves(G)、members(R)
- **預期輸出**：拒絕且保存 void、無勝者；仍等待組只能確證尚未終局、原時間及原手數
- **必須不變**：原 G、原棋步；A=T、B=T
- **預期 Red**：拒落但 savedGame 仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4

#### DS18f 期限內成功落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play/members
- **意圖**：防止落子被當作續期
- **前置條件**：店內空盤且 A、B 最後在線 T
- **輸入**：A 呼叫 play(R,hA,O1,H1,G,1,1,T+1)
- **觀測通道**：Played、隔離首讀 members(R) 與 moves(G)
- **預期輸出**：接受一手，欄 1 列 1
- **必須不變**：A=T、B=T
- **預期 Red**：A 時間被寫為 T+1
- **需求依據**：FR-010

#### DS19a 到期 A 離房且 B 在線

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave/savedGame/members
- **意圖**：防止到期 A 離房且 B 在線時保存了錯誤結果
- **前置條件**：店內一席鮮活空盤組
- **輸入**：leave(R,hA,O1,H1,Clock=T+30)
- **觀測通道**：命令結果；隔離首讀 savedGame(R)、members(R)
- **預期輸出**：拒絕；timeout、勝 B，A 仍有原會員記錄
- **必須不變**：棋步仍空、A=T, B=T+29
- **預期 Red**：拒絕後首讀仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS19b 在線 B 離房前先裁逾時勝

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave/savedGame/members
- **意圖**：防止在線 B 離房前先裁逾時勝時保存了錯誤結果
- **前置條件**：店內一席鮮活空盤組
- **輸入**：leave(R,hB,O1,H1,Clock=T+30)
- **觀測通道**：命令結果；隔離首讀 savedGame(R)、members(R)
- **預期輸出**：離席；timeout、勝 B，B 從有效席清單移除
- **必須不變**：棋步仍空、A=T；已離席 B 的時間不從 members 推論
- **預期 Red**：resignation、勝 A
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS19c 到期 A 離房且 B 暫離

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave/savedGame/members
- **意圖**：防止到期 A 離房且 B 暫離時保存了錯誤結果
- **前置條件**：店內另一席暫離空盤組
- **輸入**：leave(R,hA,O1,H1,Clock=T+30)
- **觀測通道**：命令結果；隔離首讀 savedGame(R)、members(R)
- **預期輸出**：拒絕；in_progress、無勝者，A 不移除
- **必須不變**：棋步仍空、A=T, B=T+10
- **預期 Red**：A 被移除或提前裁 B 勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS19d 尚可返回的暫離 B 在等待時認輸

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave/savedGame/members
- **意圖**：防止尚可返回的暫離 B 在等待時認輸時保存了錯誤結果
- **前置條件**：店內另一席暫離空盤組
- **輸入**：leave(R,hB,O1,H1,Clock=T+30)
- **觀測通道**：命令結果；隔離首讀 savedGame(R)、members(R)
- **預期輸出**：離席；resignation、勝 A，B 從有效席清單移除
- **必須不變**：棋步仍空、A=T；已離席 B 的時間不從 members 推論
- **預期 Red**：仍 in_progress、B 未離房，或 timeout、勝 B
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DS19e 雙到期 A 離房作廢

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave/savedGame/members
- **意圖**：防止雙到期 A 離房作廢時保存了錯誤結果
- **前置條件**：店內雙到期空盤組
- **輸入**：leave(R,hA,O1,H1,Clock=T+30)
- **觀測通道**：命令結果；隔離首讀 savedGame(R)、members(R)
- **預期輸出**：拒絕；void、無勝者
- **必須不變**：棋步仍空、A=T, B=T
- **預期 Red**：房間仍 in_progress 或 A 被移除
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE35 主動離開的認輸回應

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止有資格的離房當成普通退出
- **前置條件**：網路一手；分組在 T+1 行棋中，或 A 隔離至 T+5 由 B 同步成等待
- **輸入**：A 送 leave {operationId:O1}
- **觀測通道**：HTTP 及 savedGame(R) 首讀
- **預期輸出**：200，結果 resignation，勝 B，之後 B 可讀終局
- **必須不變**：原一手
- **預期 Red**：200、原棋局仍 in_progress
- **需求依據**：FR-008、US2-1

#### BE36 既定終局離房不改判

- **類型**：TDD Slice
- **介面／seam**：B3 leave、D2 savedGame
- **意圖**：防止離房覆蓋連四
- **前置條件**：網路連四
- **輸入**：B 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：200，保存 connect_four、勝 A
- **必須不變**：7 手、原 G 及勝者
- **預期 Red**：重判 resignation
- **需求依據**：FR-006、FR-008、FR-016

#### BE37 認輸和連四先確認者生效

- **類型**：TDD Slice
- **介面／seam**：B2 moves、B3 leave、D2 savedGame
- **意圖**：防止後續命令覆寫先確認終局
- **前置條件**：每組網路六手，業務時鐘 T+1、兩席有效
- **輸入**：A 第七手 {operationId:O1,gameId:G,turnNumber:7,columnNumber:1} 與 A 離房 {operationId:O2}。第一組等 moves 回應後送 leave；第二組等 leave 回應後送 moves；第三組同時送
- **觀測通道**：各 HTTP；有序組在第一回應後與第二回應後各首讀；併發組只首讀提交結果
- **預期輸出**：第一組 connect_four 勝 A、7 手；第二組 resignation 勝 B、6 手，moves 拒絕；並送結果恰為其中一項，成功收據及保存結果一致
- **必須不變**：每組原 6 手前綴；有序組第一次已保存的結果
- **預期 Red**：第一組首讀連四，後讀改認輸
- **需求依據**：FR-006、FR-008、FR-016

#### BE38 暫離之前仍可同步行棋

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止未達 5 秒回傳暫停
- **前置條件**：網路空盤，兩席最後在線 T
- **輸入**：T+4.999999 秒由 B 送 sync，無 body
- **觀測通道**：HTTP
- **預期輸出**：200 playing，A 在線
- **必須不變**：空盤、原 A 回合
- **預期 Red**：paused
- **需求依據**：FR-009

#### BE39 五秒時對手不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 moves、B3 sync
- **意圖**：防止暫離後仍受理對手合法手
- **前置條件**：網路時序對局一手組，A=T、B=T+1；首個目標動作前不做額外同步
- **輸入**：T+5 由 B 送 {operationId:O1,gameId:G,turnNumber:2,columnNumber:2}；首讀後由 B sync
- **觀測通道**：moves HTTP、savedGame(R)、members(R)，之後看 sync
- **預期輸出**：409 GAME_PAUSED，仍一手；後續同步顯示 paused
- **必須不變**：首讀 A=T、B=T+1，原棋步與 in_progress
- **預期 Red**：200，保存第 2 手
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE40 五秒時原身分同步可恢復

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止把暫離當過期拒絕本人
- **前置條件**：網路時序對局空盤組，A=T、B=T+1
- **輸入**：T+5 A 送 sync
- **觀測通道**：HTTP、members(R) 首讀
- **預期輸出**：200、playing，youMemberId=A、A=T+5
- **必須不變**：B=T+1、空盤與當前 A
- **預期 Red**：canAct=false 或 A 仍 T
- **需求依據**：FR-009、FR-010、FR-011

#### BE41 期限內重啟後同席恢復

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止服務重啟後原席無法取回已確認棋步
- **前置條件**：網路一手，A、B 在 T 最後同步
- **輸入**：關閉並重開 HTTP 連同一資料庫；B 在 T+29 用原憑證同步；T+29.999999 秒 A 用原憑證送 sync
- **觀測通道**：HTTP、savedGame(R)、members(R)
- **預期輸出**：200，R、A、G、原欄 1 一手及當前 B，playing；A 續期至 T+29.999999
- **必須不變**：B=T+29；原一手及原棋局 ID
- **預期 Red**：404 或回到 0 手
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE42 原席返回但對手仍暫離

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止有一席返回就解除等待
- **前置條件**：網路一手，A、B 起點 T
- **輸入**：T+20 A 送 sync
- **觀測通道**：HTTP、members(R)
- **預期輸出**：200、paused，youMemberId=A，A=T+20
- **必須不變**：B=T、原 G 及一手
- **預期 Red**：playing 且回傳可行棋
- **需求依據**：FR-010、FR-011

#### BE43a 到期者同步且對手在線的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、B 在 T+29 同步
- **輸入**：T+30 以 A 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=A, canAct=false；finished、timeout、勝 B；用首讀對照 A=T、B=T+29。以 DS16a 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：回傳仍可行棋，或 A 變 T+30
- **需求依據**：FR-010、FR-011、US2-4

#### BE43b 在線者同步並續期的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、B 在 T+29 同步
- **輸入**：T+30 以 B 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=B；finished、timeout、勝 B；用首讀對照 A=T、B=T+30。以 DS16b 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：savedGame 仍 in_progress，或 B 仍 T+29
- **需求依據**：FR-010、FR-011、US2-4

#### BE43c 到期者在對手暫離時同步的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、B 在 T+10 同步
- **輸入**：T+30 以 A 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=A, canAct=false；paused、in_progress、無勝者；用首讀對照 A=T、B=T+10。以 DS16c 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：A 變 T+30，或先裁 B 勝
- **需求依據**：FR-010、FR-011、US2-4

#### BE43d 暫離對手在自身期限內同步的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、B 在 T+10 同步，T+30 先由到期 A 送 sync 已取得等待
- **輸入**：T+30 以 B 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=B；finished、timeout、勝 B；用首讀對照 A=T、B=T+30。以 DS16d 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：仍 paused，或 B 未續期
- **需求依據**：FR-010、FR-011、US2-4

#### BE43e 雙到期同步作廢的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、兩席無額外同步
- **輸入**：T+30 以 A 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=A, canAct=false；finished、void、無勝者；用首讀對照 A、B 均 T。以 DS16e 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：in_progress 或呼叫者被續期
- **需求依據**：FR-010、FR-011、US2-4

#### BE43f 已到期者唯可讀既定終局的 HTTP 快照

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止同步回應暴露錯誤裁定或席位
- **前置條件**：網路時序對局，空盤、B 在 T+29 同步並於 T+30 由 A sync 確立既定 timeout
- **輸入**：T+31 以 A 原憑證送 sync，無 body
- **觀測通道**：HTTP、savedGame(R)、members(R) 首讀
- **預期輸出**：200、youMemberId=A, canAct=false；finished、timeout、勝 B；用首讀對照 A=T、B=T+29。以 DS16f 驗隔離提交
- **必須不變**：原棋步及原會員識別
- **預期 Red**：房態恢復 playing，或 A=T+31
- **需求依據**：FR-010、FR-011、US2-4

#### BE44a 到期當前 A 落子的 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止有期限限制的手經路由仍被接受
- **前置條件**：網路時序對局，空盤；B 最後在線 T+29
- **輸入**：A 在 T+30 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:2}
- **觀測通道**：HTTP、savedGame/moves/members 首讀；之後才准同步
- **預期輸出**：403 RECONNECT_EXPIRED，或 409 GAME_FINISHED；首讀該局為 timeout、勝 B，等待組其後由到期 A 同步可見 paused；提交歸因見 DS18a
- **必須不變**：原 G、棋步、A=T 與 B=T+29
- **預期 Red**：200 或首讀新增第 1 手
- **需求依據**：FR-005、FR-010、US2-4

#### BE44b 在線當前 B 落子的 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止有期限限制的手經路由仍被接受
- **前置條件**：網路時序對局，一手；B 最後在線 T+29
- **輸入**：B 在 T+30 送 {operationId:O1,gameId:G,turnNumber:2,columnNumber:2}
- **觀測通道**：HTTP、savedGame/moves/members 首讀；之後才准同步
- **預期輸出**：409 GAME_FINISHED；首讀該局為 timeout、勝 B，等待組其後由到期 A 同步可見 paused；提交歸因見 DS18b
- **必須不變**：原 G、棋步、A=T 與 B=T+29
- **預期 Red**：200 或首讀新增第 2 手
- **需求依據**：FR-005、FR-010、US2-4

#### BE44c 到期 A 落子而 B 暫離的 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止有期限限制的手經路由仍被接受
- **前置條件**：網路時序對局，空盤；B 最後在線 T+10
- **輸入**：A 在 T+30 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:2}
- **觀測通道**：HTTP、savedGame/moves/members 首讀；之後才准同步
- **預期輸出**：403 RECONNECT_EXPIRED，或 409 GAME_PAUSED；首讀該局為 in_progress、無勝者，等待組其後由到期 A 同步可見 paused；提交歸因見 DS18c
- **必須不變**：原 G、棋步、A=T 與 B=T+10
- **預期 Red**：200 或首讀新增第 1 手
- **需求依據**：FR-005、FR-010、US2-4

#### BE44d 暫離當前 B 落子不構成返回的 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止有期限限制的手經路由仍被接受
- **前置條件**：網路時序對局，一手；B 最後在線 T+10
- **輸入**：B 在 T+30 送 {operationId:O1,gameId:G,turnNumber:2,columnNumber:2}
- **觀測通道**：HTTP、savedGame/moves/members 首讀；之後才准同步
- **預期輸出**：409 GAME_PAUSED；首讀該局為 in_progress、無勝者，等待組其後由到期 A 同步可見 paused；提交歸因見 DS18d
- **必須不變**：原 G、棋步、A=T 與 B=T+10
- **預期 Red**：200 或首讀新增第 2 手
- **需求依據**：FR-005、FR-010、US2-4

#### BE44e 雙到期時當前 A 落子的 HTTP 拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 moves
- **意圖**：防止有期限限制的手經路由仍被接受
- **前置條件**：網路時序對局，空盤；B 最後在線 T
- **輸入**：A 在 T+30 送 {operationId:O1,gameId:G,turnNumber:1,columnNumber:2}
- **觀測通道**：HTTP、savedGame/moves/members 首讀；之後才准同步
- **預期輸出**：403 RECONNECT_EXPIRED，或 409 GAME_FINISHED；首讀該局為 void、無勝者，等待組其後由到期 A 同步可見 paused；提交歸因見 DS18e
- **必須不變**：原 G、棋步、A=T 與 B=T
- **預期 Red**：200 或首讀新增第 1 手
- **需求依據**：FR-005、FR-010、US2-4

#### BE45a 到期 A 離房且 B 在線的 HTTP 行為

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止離房 HTTP 套用錯誤的會員資格
- **前置條件**：網路時序對局空盤；B 在 T+29 同步
- **輸入**：T+30 A 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R) 和 members(R) 首讀
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕；timeout、勝 B，A 仍有原會員記錄。提交歸因見 DS19a
- **必須不變**：原空盤；A=T、B=T+29
- **預期 Red**：拒絕後首讀仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE45b 在線 B 離房前先裁逾時勝的 HTTP 行為

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止離房 HTTP 套用錯誤的會員資格
- **前置條件**：網路時序對局空盤；B 在 T+29 同步
- **輸入**：T+30 B 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R) 和 members(R) 首讀
- **預期輸出**：200；離席；timeout、勝 B，B 從有效席清單移除。提交歸因見 DS19b
- **必須不變**：原空盤；A=T，B 釋席後無法首讀其時間
- **預期 Red**：resignation、勝 A
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE45c 到期 A 離房且 B 暫離的 HTTP 行為

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止離房 HTTP 套用錯誤的會員資格
- **前置條件**：網路時序對局空盤；B 在 T+10 同步
- **輸入**：T+30 A 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R) 和 members(R) 首讀
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕；in_progress、無勝者，A 不移除。提交歸因見 DS19c
- **必須不變**：原空盤；A=T、B=T+10
- **預期 Red**：A 被移除或提前裁 B 勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE45d 尚可返回的暫離 B 在等待時認輸的 HTTP 行為

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止離房 HTTP 套用錯誤的會員資格
- **前置條件**：網路時序對局空盤；B 在 T+10 同步
- **輸入**：T+30 B 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R) 和 members(R) 首讀
- **預期輸出**：200；離席；resignation、勝 A，B 從有效席清單移除。提交歸因見 DS19d
- **必須不變**：原空盤；A=T，B 釋席後無法首讀其時間
- **預期 Red**：仍 in_progress、B 未離房，或 timeout、勝 B
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE45e 雙到期 A 離房作廢的 HTTP 行為

- **類型**：TDD Slice
- **介面／seam**：B3 leave
- **意圖**：防止離房 HTTP 套用錯誤的會員資格
- **前置條件**：網路時序對局空盤；雙席未另同步
- **輸入**：T+30 A 送 leave {operationId:O1}
- **觀測通道**：HTTP、savedGame(R) 和 members(R) 首讀
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕；void、無勝者。提交歸因見 DS19e
- **必須不變**：原空盤；A=T、B=T
- **預期 Red**：房間仍 in_progress 或 A 被移除
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE46 房碼與他房憑證不能同步原房

- **類型**：TDD Slice
- **介面／seam**：B3 sync
- **意圖**：防止房外讀到原席或訊息
- **前置條件**：網路一手；X 有公開房碼，Y 用自己的憑證另建一房
- **輸入**：分別以無 Bearer 但提供房碼、及 Y 的有效 Bearer 對 R 送 sync
- **觀測通道**：HTTP、members(R)
- **預期輸出**：無 Bearer 401 UNAUTHORIZED；他房 403 ROOM_FORBIDDEN；整份回應不含原席、棋局與房內訊息
- **必須不變**：原會員及時間
- **預期 Red**：返回小明會員 ID 或房內資料
- **需求依據**：FR-011、FR-013、FR-016、US2-3

#### AJ02 斷線後原位續局與逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F3/F2、B3/B2／原頁重整與對手觀察
- **意圖**：防止斷線後雙頁失去已確認棋盤及裁定。
- **前置條件**：雙頁一手。P 為隔離者，Q 為在線者。每種分支從獨立的這個 Fixture 開始。
- **輸入**：
  1. P 的連線隔離。推進業務時間到 T+5，由 Q 同步，Q 嘗試欄 2。
  2. 續局組在 T+24 由 Q 再同步，T+28 解除 P 隔離並在同一頁重整。
  3. 逾時組在 T+29 由 Q 同步，T+30 再同步；之後令 P 原頁返回。
- **觀測通道**：兩頁欄位控制、等待/勝負提示、已確認棋盤與回合。
- **預期輸出**：
  1. Q 看「等待重連」，不能下第 2 手，盤面仍為唯一第 1 欄底棋。
  2. P 回到原席，兩頁仍同一盤、1 手、輪 Q，可繼續操作。
  3. Q 顯示逾時勝且鎖盤；P 返回同局讀到 Q 勝，不能繼續落子，仍保留 1 手。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004 的棋局部分、US2-2、US2-3、US2-4

#### FE10 主動離開後對手畫面鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3/F2 離房與終局
- **意圖**：防止對手可在認輸後繼續走棋
- **前置條件**：雙頁對局，A 先手之固定組，A 按第 1 欄並確認兩頁均顯示一手，兩頁保持連線
- **輸入**：A 按「離開房間」並確認「離開將判為認輸」
- **觀測通道**：B 結果區與欄位控制
- **預期輸出**：顯示「小華獲勝。小明已認輸」，欄位皆停用
- **必須不變**：原第一手
- **預期 Red**：B 頁仍可按第 2 欄
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| 介面／公開入口 | 能抓到 | 抓不到 |
| --- | --- | --- |
| B4/D4 POST、GET messages，B3 sync | 認證、長度、原文、穩定排序、重播及跨重啟；GET 是訊息唯讀通道 | GET 回應沒有棋局及在線時間，sync 可能寫入。參考沒有 D4 公開 Store/Service 寫入宣告 |
| D2/D3 Store.savedGame/moves/members | POST/GET 後獨立連線看到棋步、結果與有效席時間 | 回應時的寫入者；不能讀保存的 paused，也不能查已離席者時間 |
| F4 聊天輸入與訊息列表、F3 原頁重整 | 純文字呈現、錯誤訊息、重整後次序及可見棋局 | 實際授權由 B4/B3 驗證；畫面本身無法查提交順序 |

#### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| 房內正常訊息 | 網路一手；A 送 POST messages {operationId:fixture ID,messageText:好}，以兩席 GET 確認序號 1 | US3 BE50 後 |
| 網路雙訊息終局 | 網路連四，在兩席仍符合會籍時，A、B 各 POST 一次，messageText 依序「好」、「收到」，各自 fixture ID | US3 BE50 後 |
| 聊天切換期限 | 網路時序對局一手組；T 時由 A 送「好」，仍以 A=T 起算。依情境 B 在 T+10、T+29 同步或無額外同步 | US3 BE50 後 |
| 雙頁聊天 | 雙頁對局，P 在欄 1 落一手，依 UI O4 在聊天輸入「好」按傳送，兩頁皆看見 | US3 AJ03 後 |

#### BE50 具會籍席在各階段發訊

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D4
- **意圖**：防止有權的原席因棋局狀態無法聊天
- **前置條件**：分組使用網路雙席、網路一手、網路連四，保持原席有效，時間 T+1
- **輸入**：A 送 {operationId:O1,messageText:好}；兩人各 GET messages
- **觀測通道**：POST 收據、兩份 GET、savedGame(R)
- **預期輸出**：POST 200，兩 GET 各恰好一則，序號 1、A、小明、好
- **必須不變**：對局組原棋步與回合，終局組原結果，等候組 game=null
- **預期 Red**：終局組 403，或文本寫入使棋盤增加一手
- **需求依據**：FR-012、FR-015

#### BE51 100 個 Unicode 碼位內原樣保存

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止將代理對當兩字而拒絕合法上限
- **前置條件**：房內正常訊息；按資料組重建
- **輸入**：A 送 {operationId:O1,messageText:😀 重複 99 次}；另組 100 次；B GET messages
- **觀測通道**：HTTP
- **預期輸出**：200；最後一筆 sequenceNumber=2、nickname=小明、原字串逐碼位相同
- **必須不變**：首筆「好」序號 1
- **預期 Red**：100 個 😀 被拒絕或存成 50 個
- **需求依據**：FR-013

#### BE52 第 101 字拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止超長訊息仍被保存
- **前置條件**：房內正常訊息
- **輸入**：A 送 {operationId:O1,messageText:😀 重複 101 次}，另組用「好」重複 101 次；B GET
- **觀測通道**：HTTP
- **預期輸出**：400 MESSAGE_TOO_LONG，若結構驗證先攔截則為適用 INVALID_REQUEST；無新訊息
- **必須不變**：原列表只有序號 1「好」
- **預期 Red**：200 且序號 2 出現
- **需求依據**：FR-013、US3-2

#### BE53 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止保存沒有內容的訊息
- **前置條件**：房內正常訊息
- **輸入**：B 送 {operationId:O1,messageText:兩個 ASCII 空格}；A GET
- **觀測通道**：HTTP
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原列表只有序號 1「好」
- **預期 Red**：序號 2 值為兩空格
- **需求依據**：FR-013、US3-2

#### BE54 訪客不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages、B3 sync
- **意圖**：防止他房憑證能讀本房內容
- **前置條件**：房內正常訊息；X 未入 R，另在 R2 持有效憑證
- **輸入**：X GET R 的 messages；重用 BE46 的無憑證和他房憑證對 R 送 sync
- **觀測通道**：HTTP 與 A 的 GET
- **預期輸出**：GET 403 ROOM_FORBIDDEN；sync 符合 BE46 的 401/403；其回應不含該房訊息及席位資料
- **必須不變**：有權 GET 仍僅一筆好
- **預期 Red**：403 body 含文字「好」的訊息欄位
- **需求依據**：FR-013、SC-005、US3-2

#### BE55 訪客不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止房外操作表面拒絕但實際寫入
- **前置條件**：房內正常訊息；X 另房有效憑證
- **輸入**：X 送 {operationId:O1,messageText:房外}；A 立即 GET messages
- **觀測通道**：HTTP
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含原訊息
- **必須不變**：列表恰好原序號 1「好」
- **預期 Red**：403 但 GET 有房外
- **需求依據**：FR-013、FR-016、US3-2

#### BE56 同一訊息操作只存一筆

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止重送分配第二個序號
- **前置條件**：房內正常訊息
- **輸入**：B 並送兩次 {operationId:O1,messageText:收到}；另組首回應遺失再重送；A 取 GET
- **觀測通道**：HTTP、GET
- **預期輸出**：兩個 200 回同一 receipt、序號 2，原列表只附加一筆
- **必須不變**：原序號 1
- **預期 Red**：新增序號 2 及 3 的「收到」
- **需求依據**：FR-016

#### BE57 不同訊息併發各有唯一序號

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止併發發訊產生同一序號
- **前置條件**：房內正常訊息
- **輸入**：A 送 {operationId:O1,messageText:左}，B 送 {operationId:O2,messageText:右}，並發後雙方各 GET
- **觀測通道**：兩收據及列表
- **預期輸出**：兩份 200；新訊息序號集合恰好 2、3，兩方列表依序一致，發訊者與原文各自相符
- **必須不變**：序號 1 原文及發訊者
- **預期 Red**：兩收據均為序號 2
- **需求依據**：FR-012、FR-016

#### BE58 服務重啟後保留終局與訊息

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages、B3 sync
- **意圖**：防止重啟後訊息順序或終局遺失
- **前置條件**：網路雙訊息終局
- **輸入**：關閉 HTTP、同庫重開。A 以原憑證 GET，再 POST sync
- **觀測通道**：HTTP、savedGame(R)
- **預期輸出**：GET 200，依序 [1 A 小明 好,2 B 小華 收到]；sync 讀原 A 與 R、G、七手 connect_four、勝 A
- **必須不變**：原席、棋步、結果、訊息次序
- **預期 Red**：列表空白或次序反轉
- **需求依據**：FR-015、US3-1

#### BE59a 到期 A 發訊而 B 在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D2/D3 Store 唯讀
- **意圖**：防止發訊未遵守會籍與期限分支
- **前置條件**：聊天切換期限，A=T、B=T+29；停止其他請求；HTTP 排程可能獨立觸發
- **輸入**：T+30 A 送 {operationId:O1,messageText:到了}
- **觀測通道**：POST 回應，立即 savedGame/moves/members 首讀；B 尚有資格時再用 B GET，禁止先 sync
- **預期輸出**：403 RECONNECT_EXPIRED，GET 只見原文好；首讀合約預期 timeout、勝 B。盤面仍保留原一手，首讀只代表當時狀態
- **必須不變**：A=T、B=T+29，原第 1 手；能 GET 時保留第一則
- **預期 Red**：訊息列表出現「到了」，或可讀結果尚未裁定
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE59b 在線 B 發訊且 A 到期

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D2/D3 Store 唯讀
- **意圖**：防止發訊未遵守會籍與期限分支
- **前置條件**：聊天切換期限，A=T、B=T+29；停止其他請求；HTTP 排程可能獨立觸發
- **輸入**：T+30 B 送 {operationId:O1,messageText:到了}
- **觀測通道**：POST 回應，立即 savedGame/moves/members 首讀；B 尚有資格時再用 B GET，禁止先 sync
- **預期輸出**：200，序號 2、發訊者 B、原文到了，room 為 finished、timeout、勝 B。盤面仍保留原一手，首讀只代表當時狀態
- **必須不變**：A=T、B=T+29，原第 1 手；能 GET 時保留第一則
- **預期 Red**：寫入了訊息，但成功 room.game 仍 in_progress
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE59c 到期 A 發訊而 B 暫離

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D2/D3 Store 唯讀
- **意圖**：防止發訊未遵守會籍與期限分支
- **前置條件**：聊天切換期限，A=T、B=T+10；停止其他請求；HTTP 排程可能獨立觸發
- **輸入**：T+30 A 送 {operationId:O1,messageText:到了}
- **觀測通道**：POST 回應，立即 savedGame/moves/members 首讀；B 尚有資格時再用 B GET，禁止先 sync
- **預期輸出**：403 RECONNECT_EXPIRED，GET 只有原文好；savedGame 仍 in_progress、無勝者。盤面仍保留原一手，首讀只代表當時狀態
- **必須不變**：A=T、B=T+10，原第 1 手；能 GET 時保留第一則
- **預期 Red**：列表新增一則，或提前裁 B 勝
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE59d 仍有資格的暫離 B 發訊

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D2/D3 Store 唯讀
- **意圖**：防止發訊未遵守會籍與期限分支
- **前置條件**：聊天切換期限，A=T、B=T+10；停止其他請求；HTTP 排程可能獨立觸發
- **輸入**：T+30 B 送 {operationId:O1,messageText:到了}
- **觀測通道**：POST 回應，立即 savedGame/moves/members 首讀；B 尚有資格時再用 B GET，禁止先 sync
- **預期輸出**：200，序號 2、發訊者 B、room.status=paused、game.result=in_progress；B 沒有同步返回。盤面仍保留原一手，首讀只代表當時狀態
- **必須不變**：A=T、B=T+10，原第 1 手；能 GET 時保留第一則
- **預期 Red**：200 但 room.status=playing 或 B=T+30
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE59e 雙到期由 A 發訊

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D2/D3 Store 唯讀
- **意圖**：防止發訊未遵守會籍與期限分支
- **前置條件**：聊天切換期限，A=T、B=T；停止其他請求；HTTP 排程可能獨立觸發
- **輸入**：T+30 A 送 {operationId:O1,messageText:到了}
- **觀測通道**：POST 回應，立即 savedGame/moves/members 首讀；B 尚有資格時再用 B GET，禁止先 sync
- **預期輸出**：403 RECONNECT_EXPIRED；首讀合約預期 void、無勝者；拒絕回應不含訊息。盤面仍保留原一手，首讀只代表當時狀態
- **必須不變**：A=T、B=T，原第 1 手；能 GET 時保留第一則
- **預期 Red**：403 回應洩漏原訊息或首讀仍未作廢
- **需求依據**：FR-010、FR-012、FR-013、FR-016

#### BE59f 正常發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4 POST messages、D3 members
- **意圖**：防止正常聊天偷偷延長期限
- **前置條件**：房內正常訊息；讀取送訊前 A、B 最後在線時間，時間固定於 T+2 且兩者仍在線
- **輸入**：B 送 {operationId:O1,messageText:收到}
- **觀測通道**：POST 回應、members(R) 首讀
- **預期輸出**：200，序號 2，兩席時間仍為輸入前時間
- **必須不變**：原兩席的最後在線時間、第一則訊息與一手棋
- **預期 Red**：B 時間變 T+2
- **需求依據**：FR-010、FR-012

#### BE59g 有權 GET 不續期或裁定

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages、D2/D3 savedGame/members
- **意圖**：防止GET 讀訊息卻充當評估或在線同步
- **前置條件**：房內正常訊息；基本組 T+2，邊界組聊天切換期限且 B=T+29，移到 T+30 後禁止其他請求
- **輸入**：B 在各指定時刻 GET messages；邊界組先取得 savedGame 的唯讀基線
- **觀測通道**：HTTP、savedGame(R) 及 members(R) 首讀
- **預期輸出**：兩組均 200，恰好序號 1「好」，B 時間不變；邊界組若能證明排程未寫，首讀結果仍 in_progress；無法排除時僅評估讀取內容與時間
- **必須不變**：原棋步、A=T、B 分別等於基本組基線與 T+29
- **預期 Red**：B 在線時間被 GET 改寫；隔離成立時結果由 in_progress 改為 timeout
- **需求依據**：FR-010、FR-012

#### BE60 同 ID 改房間目標衝突

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、D1
- **意圖**：防止同憑證同 ID 在另一房也能寫入
- **前置條件**：A 在 R、R2 均有有效席，兩房各用獨立 B，A 先對 R 送 {operationId:O1,messageText:好}
- **輸入**：A 對 R2 送同 body
- **觀測通道**：HTTP、兩房各用有效憑證 GET
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：R 只有序號 1「好」，R2 零訊息
- **預期 Red**：R2 也出現一筆序號 1
- **需求依據**：FR-016

#### AJ03 兩位房內玩家交換訊息，房外隔離並重整

- **類型**：Acceptance Journey
- **介面／seam**：F4/F3、B4/B3／雙頁聊天、房外請求與原頁恢復
- **意圖**：防止房內訊息在重整後失序或流到房外。
- **前置條件**：雙頁對局，A、B 具原憑證，X 為第三個獨立頁面且僅知道房碼與測試目標。P 按第 1 欄使雙頁確認同一手。
- **輸入**：
  1. A 在聊天輸入「好」按「傳送」。等待兩頁呈現後 B 輸入「收到」並按「傳送」。
  2. X 從自己的頁面環境以其訪客憑證對 R 送 GET messages 與 POST messages {operationId:O1,messageText:房外}。
  3. 保持時間小於重連限制，在 A 的原頁重整。
- **觀測通道**：A/B 聊天列表、棋盤及回合，X 的 HTTP 回應、可見內容。
- **預期輸出**：
  1. 兩頁皆依序顯示小明「好」、小華「收到」，原 1 手與 Q 回合保留。
  2. X 的讀寫均 403 ROOM_FORBIDDEN，房外可見該房訊息 0，兩房內頁仍恰有原兩則。
  3. A 回到原席、原 1 手與 Q 回合，雙頁的原兩則及發訊者次序相同。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE11 空白聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止純空白提交沒有對應提示
- **前置條件**：雙頁聊天
- **輸入**：B 輸入兩個空格並按傳送
- **觀測通道**：聊天輸入下方、草稿、兩頁清單
- **預期輸出**：「請輸入訊息」
- **必須不變**：草稿仍是兩空格，清單只有好
- **預期 Red**：清單新增空白，或沒有提示
- **需求依據**：FR-013、US3-2

#### FE12 超長聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止超長送出沒有對應提示
- **前置條件**：雙頁聊天
- **輸入**：B 輸入 101 個「好」並按傳送
- **觀測通道**：聊天輸入下方、草稿、兩頁清單
- **預期輸出**：「訊息最多 100 字」
- **必須不變**：草稿保留原 101 字，清單只有好
- **預期 Red**：訊息被追加或草稿消失
- **需求依據**：FR-013、US3-2

#### FE13 含標記的原字串以純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4 聊天清單
- **意圖**：防止將聊天室純文字解讀成標記
- **前置條件**：雙頁聊天
- **輸入**：A 輸入 <b>將軍</b> 並按傳送
- **觀測通道**：B 可見訊息文字和清單元素
- **預期輸出**：新訊息整段可見文字等於「<b>將軍</b>」；沒有由該文字建立的粗體元素
- **必須不變**：首筆好
- **預期 Red**：B 只顯示粗體「將軍」
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 案例 | 通過門檻 |
| --- | --- | --- |
| NFR-001 | NV01（SC-002） | 本機兩前景頁、無附加網路延遲，落子成功後 20/20 次對手在 2 秒內看到正確的新棋步與回合 |

## 需求涵蓋

| 需求 | 案例與保護 |
| --- | --- |
| FR-001 | DS01/03、BE01/03、FE01/02、AJ01：建房、房碼、入房與欄位提示 |
| FR-002 | DS03、BE04/05/07/16、FE03：兩席上限、競爭、無效或關房原因 |
| FR-003 | DS04/05、BE10–13/19、AJ01：各自準備、共用唯一棋局 |
| FR-004 | DS07、BE21、AJ01、FE05/06：盤面、回合、晚到回應 |
| FR-005 | DS07/13/18a–e、BE21/23–31/39/44a–e：重力、輪次、非法手不改棋步 |
| FR-006 | BE29/32–34/36/37、AJ01：四方向、滿盤優先、終局及鎖盤 |
| FR-007 | DS06、BE15/16、FE04：釋席、清準備、閉房 |
| FR-008 | DS10/11/19b/19d、BE35–37/45b/45d、FE10：認輸與已裁定的優先序 |
| FR-009 | DS12–14/17d、BE38–40、AJ02：5 秒暫停與拒落 |
| FR-010 | DS14–19、BE39–45/59a–g、AJ02：原時鐘、逾時狀態、允許與拒絕的副作用；部分 HTTP 歸因受下列限制 |
| FR-011 | BE06/40–43/46、AJ02/03：原頁、重啟、逾期僅讀與房外不能接管 |
| FR-012 | BE50/57/59、AJ03：房內文字、相同次序與盤面不變 |
| FR-013 | BE51–55/59、AJ03、FE11/12：碼位、輸入提示、房外讀寫 |
| FR-014 | FE13：原樣文字及無標記元素 |
| FR-015 | DS01/03/05/07、BE01/41/50/58、AJ02/03：已確認狀態跨重整或重啟 |
| FR-016 | DS02/11/19、BE02/07–09/12–14/17–20/22/23/31/36/37/45/46/55–57/59/60：身分、收據、同時操作及不可覆寫 |
| FR-017 | FE07、FE08：既有同機、人機規則入口 |
| FR-018 | FE09：線上動作樣式 |
| NFR-001 | NV01：20 次各 ≤2 秒 |
| SC-001 | AJ01：兩頁七手直連四 |
| SC-002 | NV01：對手可見同步門檻 |
| SC-003 | BE22：同一手重送僅一棋、換手一次 |
| SC-004 | AJ02/03：期限內原席、棋盤及訊息次序復原 |
| SC-005 | BE54、AJ03：房內可見、房外零資料 |

| 驗收情境 | 案例 |
| --- | --- |
| US1-1、US1-2、US1-3、US1-4 | AJ01/BE03；BE04/05/16、FE03；BE12/13；AJ01、FE05、NV01 |
| US1-5、US1-6、US1-7、US1-8 | BE24/25/27–29；BE32–34、AJ01；BE15/16、FE04；FE07–09 |
| US2-1、US2-2、US2-3、US2-4 | DS10、BE35、FE10；DS13、BE39、AJ02；BE41/46、AJ02；DS16/18/19、BE43–45、AJ02 |
| US3-1、US3-2、US3-3 | AJ03、BE58；BE52–55、FE11/12、AJ03；FE13 |
| 跨故事 1 | DS03/07、BE41/58、AJ02/03 |
| 跨故事 2 | BE07/08/12/13/17/18/20/22/23/31/37/55–57/60 |

單組驗證理由：FR-014、FR-017、FR-018、NFR-001、SC-001/002 的證據是渲染、既有模式操作或可見雙頁結果，後端組不量測畫面。FR-016 的原收據、資料競爭及提交權威在後端組斷言，前端組只驗相關操作和畫面。SC-003 的同手並送由後端直接安排，前端會停用送出控制，所以前端不證並送結果。

## 風險與未涵蓋

- **HTTP 寫入歸因**（C43–66、C82–88）。定時評估與具資格的 sync、moves、leave、POST messages 都可能先保存一樣結果。HTTP 案禁止插入同步來修復結果，使用 savedGame、moves、members 做第一筆不寫入的查詢，GET messages 在其後取證。這能固定觀測點，不能阻止定時評估介入。DS13–19 以沒有 online Context 的 Store 維持同一角色雜湊、輪次、已到期或未到期前提，隔離後才判斷 Store 提交。HTTP 用原 Bearer 保留網路與角色驗證。Service 宣告接受 Bearer，但未提供證據表明能獨立裝配、維持同一認證與提交又隔離排程。Domain 只提供計算與記憶體狀態，不能替代 Store 結果。HTTP 注入 Clock 與首手來源有參考入口，實際接線需以應用確認。[技術研究 §3–4](project/specs/001-connect-four-online/research.md)
- **等待房態的持久首讀**（C43、C44、C55、C58–59、C64、C84–85）。savedGame 只觀測棋局及勝負，members 只觀測有效席時間；兩者無法判斷是否保存了 paused。Store.sync 的回傳可驗 sync 本身，但拿它作其他命令後的首讀可能重新評估或續期。Domain.evaluate 保護門檻規則，HTTP 快照和雙頁保護可見等待，仍缺公開不改寫的房態首讀。排程類別的回呼非公開，Store.assessRooms 可證隔離交易結果，不能證排程實際觸發。[資料模型 D2、D3](project/specs/001-connect-four-online/data/data-model.dbml)
- **聊天沒有等價的較小寫入邊界**（C82–88）。GET 只讀訊息。Store 有其他業務命令可裁定，但無提供可保留聊天角色、檢查及訊息交易的公開寫入宣告。BE59a–e 保留授權、內容、成功快照、可讀棋步及時間。即便 savedGame 已顯示裁定，不能只以這份讀值認定 POST 在回應前完成寫入。雙到期時亦缺有權 GET 的角色來即時查列表副作用。BE59g 的 GET 無裁定分支需能排除定時評估，基本組仍可獨立查不續期。待證據是可隔離的公開聊天入口、可驗證的排程控制或可獨立辨識寫入者的持久證據。[HTTP 合約 info 與 messages](project/specs/001-connect-four-online/contracts/openapi.yaml)
- **已離席者的時間**（C67）。members 只讀有效席。認輸與逾時後離房驗剩餘席時間、席位、勝負及棋步。成功離房當下若只誤續已釋出席位的時間，現有公開讀取無法識別。證據缺口是可用原會員身分讀取已釋出席位的最後在線值。[Store 查詢摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)
- **並發與部分失敗**（C02、C41、C70）。BE02 確認兩次回同房，DS02 用兩組可辨 ID 保護 Store 無第二房。BE37 的兩個有序場景保護終局優先，並送只檢可見結果與收據一致。缺鎖內的可觀察先後，無法由同時開跑推知哪筆先提交。沒有可確認的公開能力能精準使評估在中途遇到資料存取錯誤，C70 未入選，待可控並可識別失敗點的能力再規劃回滾案例。[規劃 B3 與競爭持久化依據](project/specs/001-connect-four-online/plan.md)
- **合約粒度與既有模式基線**。多個拒絕分支同時成立時以可適用的合約錯誤集合比對。商業效果仍有精確斷言。既有模式參考沒有可執行的完整應用，FE07/08 只保護來源可確定的入口、合法落子及輪替，未涵蓋 AI 棋力策略。[技術研究 §1](project/specs/001-connect-four-online/research.md)
