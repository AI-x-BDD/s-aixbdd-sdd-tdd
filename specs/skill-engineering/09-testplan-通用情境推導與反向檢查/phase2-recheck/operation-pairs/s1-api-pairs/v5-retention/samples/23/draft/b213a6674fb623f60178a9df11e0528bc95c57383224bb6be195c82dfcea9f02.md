# 四子棋線上雙人對戰測試規劃

本規劃對應 Phase 2 步驟 5。輸入為 [規格](project/specs/001-connect-four-online/spec.md)、[系統分析](project/specs/001-connect-four-online/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料規劃](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)及 [原始候選](candidates.md)。合約全域期限段落適用於同步、落子、離開及發訊，優先決定這些請求回應前應保存的裁定。拒絕命令時，其自身業務效果不提交，獨立應生效的期限裁定仍須保存。

## 測試範疇

准入、準備與開局、完整行棋及結果、原位恢復、時間裁定、訊息、持久化、操作收據、兩頁顯示及本機同步時限。覆蓋狀態為規劃；應用接線、工具與測試未執行。本文的候選代號沿用 candidates.md，各列選案見文末對照。

**不納入**：依 spec Out of Scope 排除對戰技能、公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管及歷史清單。參考資料沒有既有人機策略詳情，FR-017 驗證模式接線、合法回手與輪替。無公開證據的控制或取證見風險段。

## 測試組

| 組別 | 介面 | 層級與命令 |
| --- | --- | --- |
| 後端與資料 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開規則、HTTP、隔離 MySQL，JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4。mvn -f connect-four/backend/pom.xml verify |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁與畫面。npm --prefix connect-four/frontend run test:e2e。Node 狀態測試命令 npm --prefix connect-four/frontend test，待有可確認的公開狀態入口再配置。 |

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | [ui/plan.md](project/specs/001-connect-four-online/ui/plan.md) §3 O1/O5、§4 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | [ui/plan.md](project/specs/001-connect-four-online/ui/plan.md) §3 O2、§3.4、§4 | US1、US2 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | [ui/plan.md](project/specs/001-connect-four-online/ui/plan.md) §3 O3、§4 | US2、US3 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | [ui/plan.md](project/specs/001-connect-four-online/ui/plan.md) §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | [contracts/openapi.yaml](project/specs/001-connect-four-online/contracts/openapi.yaml) createRoom、joinRoom、markReady | US1、US2 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | [contracts/openapi.yaml](project/specs/001-connect-four-online/contracts/openapi.yaml) playMove、GameSnapshot | US1、US2、US3 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | [contracts/openapi.yaml](project/specs/001-connect-four-online/contracts/openapi.yaml) info.description、syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | [contracts/openapi.yaml](project/specs/001-connect-four-online/contracts/openapi.yaml) sendMessage、listMessages、Message | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | [data/data-model.dbml](project/specs/001-connect-four-online/data/data-model.dbml) d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | [data/data-model.dbml](project/specs/001-connect-four-online/data/data-model.dbml) d2_game | US1、US2 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | [data/data-model.dbml](project/specs/001-connect-four-online/data/data-model.dbml) d3_presence | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | [data/data-model.dbml](project/specs/001-connect-four-online/data/data-model.dbml) d4_messages | US3 | 後端與資料 |

## 開發順序

| 順序 | User Story | 依賴及理由 |
| --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無，先建立房間、身分、棋局、同步及基本落子。 |
| 2 | US2 離開、斷線與返回 | US1，使用已開局且已確認棋步的房間。 |
| 3 | US3 在同一房間交換訊息 | US1、US2，使用房間、時間狀態、原席及同庫重啟。含聊天資料的跨故事恢復安排在本節。 |

## 環境與 Fixtures

- **資料庫**：每案及每次資料帶入前啟獨立 MySQL 8.4 connect_four_test 並套用 Flyway，案後釋放。同一案的重啟用同一庫、同一原分頁和時鐘。直接 Store 層只啟資料庫及遷移，目標操作和首次觀測期間無 Spring 排程或其他客戶端。獨立套用遷移與直接命令實際接線，須在資料層可執行後核實。來源 research §3–4 與隔離環境摘錄。
- **時間**：後端控制的起始時間為 2026-12-13T00:00:00Z，未標時間的非時序案保持此刻。秒數相對起始時間，微秒精度。用 U1-DB01 及現有已驗證入口核對時間基準，只有原身分同步能建立更新的基準。隔離 Store 用明確時間或固定 Clock。HTTP 案停止非目標分頁與操作，保留 Spring 排程可能先行的限制。時間未精確對齊到業務判定點時，該門檻測量不能作通過證據。
- **先手**：隔離環境的參考來源回 0。另一抽籤結果由 ready 的公開先手輸入驗證，在 HTTP 使用第二種固定來源以前須核實可控制性。通常依開局回應綁定先手及次手。要使 X 的發起者合法，讓另一人為先手下第 1 手。
- **瀏覽器**：同一隔離後端，雙方各用獨立 BrowserContext。前景計時用本機 8194／5194，沒有額外網路延遲。拒絕與晚到案使用可控制的公開 HTTP 交付順序，確認實際回應先後。
- **識別與比對**：小明、小華、小美各有獨立憑證，受保護請求帶 Authorization Bearer。房碼、roomId、memberId、gameId、revision、收據與訊息序號從先前回應取值。命令操作 ID 由測試提供，首個可用 00000000-0000-4000-8000-000000000001，後續新操作改末尾數字，重送逐位沿用。不存在的測試棋局 ID 可用 00000000-0000-4000-8000-000000000099 並在獨立資料集確認從未建立。

| Fixture | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| 單席等候房 | 小明 POST /api/online/rooms，nickname 小明。保留房碼及回應的席位。 | US1 U1-BE01 後 |
| 雙席等候房 | 單席等候房，小華 POST /api/online/rooms/join，code 取上一步，nickname 小華。雙方未準備。 | US1 U1-BE02 後 |
| 單方準備房 | 雙席等候房，小明 POST R/ready。 | US1 U1-BE07 後 |
| 空棋局 | 單方準備房，小華 POST R/ready，收下房與棋局 ID。 | US1 U1-BE09 後 |
| 一手棋局 | 空棋局，先手 POST R/moves 下第 1 手欄 1。 | US1 U1-BE14 後 |
| 七手終局 | 空棋局，按輪次 POST R/moves，欄序 1,2,1,2,1,2,1。 | US1 U1-BE23 後 |
| 計時一手棋局 | 一手棋局，在 0 秒兩席各同步一次；A 保持 0，B 依資料點保持 0、10 或 26。到 10 及 26 秒的分支，僅 B 在所需時間送一次仍具資格的同步，A 仍未滿 30 秒。 | US2 U2-BE01 後，早期案由「時間」及一手棋局起步 |
| 有訊息房 | 雙席等候房，小明 POST R/messages 送「你好」。對局變體在空棋局／一手棋局上執行同一操作。 | US3 U3-BE01 後 |

## Seams

候選完整清單與縮寫見 [候選公開邊界](candidates.md#候選公開邊界)。R 表示 /api/online/rooms/{roomId}。HTTP 的最早可用是各路由接通其首案，F1–F4 在各旅程可用。

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST /api/online/rooms、POST /api/online/rooms/join、POST R/ready | B1 | 准入及開局資格、授權、原收據、版本和快照 | 實際畫面、無公開查詢的孤立房記錄 |
| POST R/moves | B2 | 輪次、重力、盤面、連四與和局、命令的回應 | 排程先提交時的期限歸因 |
| POST R/sync、POST R/leave | B3 | 原身分續期資格、原席快照、認輸、離房、逾時結果 | 獨立唯讀保存狀態，因同步會寫入 |
| POST R/messages、GET R/messages | B4、D4 | 訊息授權、序號、純文字、同庫重啟保存 | 雙席皆逾時時的保存列表；未證實有可替代的直接 Java 聊天入口 |
| Store createRoom、addMember、members | D1、D3 | DB 寫讀、席位、ready、lastSeenAt；members 是唯讀 | HTTP 身分與拒絕碼、已釋出的歷史座位 |
| Store createGame、addMove、moves、savedGame | D2 | 棋步順序、已提交結果、勝方；後兩者是唯讀 | paused／playing 的保存狀態、revision、畫面 |
| Store assessRooms(Clock) | B3、D2、D3 | 隔離環境中由定時操作保存的終局 | Spring 排程接線、請求授權、回應前由哪個 HTTP 操作完成裁定 |
| 模式選單、房間表單、欄按鈕、等待／結果區、聊天室 | F1、F2、F3、F4 | 顯示、純文字、操作接線、同步、原分頁回復 | 狀態被其他寫入者先修復時的交易歸因 |

Service 各公開命令可保留 authorization 輸入，獨立組裝和提交能力待證。Store 的 play、sync、leave 可用原角色 tokenHash 及時間參數規劃隔離測試，實際共用規則、交易及命令結果待證。Domain 的公開規則能驗記憶體結果，無法取證持久化、原憑證與收據。排程入口的 Service 公開宣告未提供。

## 測試案例

**比對方式**：「同一／不變」逐欄比對本案輸入前記錄的指定公開值；「只有／恰一」比較全清單與筆數；有序清單同時比較筆數、每個位置、識別、內容；「不含」查整份回應；錯誤碼、列舉、數字、色碼和文字按來源做相等比較；到期前或後按指定 Clock 判定；延遲門檻含 2 秒。房間回應可見值和資料庫提交由各自的公開觀測獨立比對。

### US1 與朋友從建房玩到終局

#### U1-DB01 保存的有效席位可由房間讀回

- **類型**：TDD Slice
- **介面／seam**：D1 Store createRoom、addMember、members
- **意圖**：保存的有效席位可由房間讀回
- **前置條件**：環境「資料庫」「時間」，無既有房。測試傳入房 ID、席位 ID、32 位元組摘要與房碼，不依賴 HTTP。
- **輸入**：createRoom(房 UUID 末尾 101, "K7M4PX", 小明 UUID 末尾 102, "小明", 32 個 0x11, 0 秒)，再 addMember(同房, 小華 UUID 末尾 103, "小華", YELLOW, 32 個 0x22, 0 秒)。其餘 UUID 位元為 00000000-0000-4000-8000-000000000xxx。
- **觀測通道**：members(同房) 首讀
- **預期輸出**：恰兩席，小明 RED、小華 YELLOW，各 ID、名稱與 0 秒相符，ready 均 false。
- **必須不變**：無，起點無房。
- **預期 Red**：只讀到一席或任一席的 ID 綁錯。
- **需求依據**：FR-001、FR-002、FR-015

#### U1-DB02 已保存棋步依手數讀回

- **類型**：TDD Slice
- **介面／seam**：D2 Store createGame、addMove、moves、savedGame
- **意圖**：已保存棋步依手數讀回
- **前置條件**：環境「資料庫」，按 U1-DB01 建立雙席。
- **輸入**：createGame(房 UUID 末尾 101, 棋局 UUID 末尾 104, 小明 UUID 末尾 102, 0 秒)，addMove(該局,1,1) 再 addMove(該局,2,7)。
- **觀測通道**：moves(棋局) 與 savedGame(房)
- **預期輸出**：棋步順序恰好 (1,1)、(2,7)，savedGame 的 ID 與第一位對應小明，結果 in_progress，勝方空。
- **必須不變**：雙席由 members 讀得的小明與小華身分不變。
- **預期 Red**：第二次寫入成功後只讀到第一手。
- **需求依據**：FR-005、FR-015

#### U1-BE01 建房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、D1/D3 Store members(roomId)
- **意圖**：建房
- **前置條件**：環境「資料庫」「時間」。小明新分頁
- **輸入**：暱稱小明建房。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：201；新房碼、一有效席、原身分可讀回該房；回應無憑證。
- **必須不變**：無，輸入前該房不存在。
- **預期 Red**：201 卻回兩個有效席位或整份回應帶座位憑證
- **需求依據**：FR-001、FR-015、FR-016、US1-1
- **選案**：候選 R01。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE02 加入空席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：加入空席
- **前置條件**：Fixture「單席等候房」。小明房僅一席
- **輸入**：小華用該碼加入。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：201；兩人同房，座位不同，暱稱分別正確。
- **必須不變**：小明原席及房碼不變。
- **預期 Red**：201 後兩人的 youMemberId 相同
- **需求依據**：FR-001、FR-002、US1-1
- **選案**：候選 R02。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE03 滿房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：滿房
- **前置條件**：Fixture「雙席等候房」。雙席仍在等候
- **輸入**：小美用房碼加入。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：409 ROOM_FULL；原兩席的 ID、暱稱及 assignedSeat 相同。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：201 且出現第三席
- **需求依據**：FR-002、US1-2
- **選案**：候選 R03。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE04 找不到房碼

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：找不到房碼
- **前置條件**：環境「資料庫」「時間」，未發配的測試碼為 Z9M4PX。獨立環境無該碼
- **輸入**：小美用語法有效但未發配的碼加入。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。
- **預期輸出**：以未發配碼 Z9M4PX 入房回 404 ROOM_NOT_FOUND。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：不存在的碼取得 201
- **需求依據**：FR-002、US1-2
- **選案**：候選 R04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE05 同憑證新加入請求

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：同憑證新加入請求
- **前置條件**：Fixture「單席等候房」。小明已在單席等候房且尚有空位
- **輸入**：小明沿用憑證、新 UUID 加入同房。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：409 `ALREADY_JOINED`；一席不變。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：201 且相同身分成為第二席
- **需求依據**：FR-002、FR-016
- **選案**：候選 R07。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE06 同搶末席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：同搶末席
- **前置條件**：Fixture「單席等候房」。一席空著；小華、小美各持有效獨立憑證
- **輸入**：同時提交不同加入操作；另分別保留小華先和小美先的順序。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：恰一個 201；另一個 `ROOM_FULL`；共兩個有效席。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：兩個請求皆 201
- **需求依據**：FR-002、FR-016、US1-2
- **選案**：候選 R08。同時提交只驗唯一結果；已確認的兩個串行順序各用獨立資料。

#### U1-BE07 第一人準備

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：第一人準備
- **前置條件**：Fixture「雙席等候房」。等候房有雙席且均未準備
- **輸入**：只由小明準備。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：200；小明 ready=true、小華 false，room.game=null，savedGame 無棋局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：小華也變 ready 或保存了 game
- **需求依據**：FR-003、US1-3
- **選案**：候選 R09。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE08 一席準備

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D2 Store savedGame(roomId)
- **意圖**：一席準備
- **前置條件**：Fixture「單席等候房」。等候房只一席
- **輸入**：小明準備。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：未開局，等待另一席準備。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：只一席便出現 game
- **需求依據**：FR-003、US1-3
- **選案**：候選 R10。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE09 第二人準備

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D2 Store savedGame(roomId)
- **意圖**：第二人準備
- **前置條件**：Fixture「單方準備房」。雙席且小明已準備
- **輸入**：小華準備；另取可控來源選小明、選小華的資料點。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：200，game.id 唯一且與 savedGame 相同，六列七欄全空，moveCount=0、turnNumber=1；firstMemberId 是指定首手，兩個資料點分別選小明與小華。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：雙席準備後 game 仍空或先手未跟隨注入結果
- **需求依據**：FR-003、US1-3
- **選案**：候選 R11。整合驗共同開局。第二種固定抽籤如 HTTP 無法控制，另驗公開 Store ready 的 firstSeat，該入口不證明 HTTP 注入。

#### U1-BE10 準備競合

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：準備競合
- **前置條件**：Fixture「雙席等候房」。雙席均未準備
- **輸入**：雙方各自的準備重疊提交。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：雙席 ready、同一棋局；兩席的操作各只生效一次。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：兩個回應或保存查詢出現不同 game.id
- **需求依據**：FR-003、FR-016
- **選案**：候選 R12。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE11 關閉的舊碼

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：關閉的舊碼
- **前置條件**：Fixture「單席等候房」。小明為等候房最後一席
- **輸入**：小明離開後小美用原碼加入。公開請求（O 為該次操作 ID）：{"operationId": O}；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：離開後 members 為空，之後原碼加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：舊碼仍取得 201
- **需求依據**：FR-002、FR-007、US1-7
- **選案**：候選 R05。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE12 等候房離開與補位

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：等候房離開與補位
- **前置條件**：Fixture「單方準備房」。雙席等候，小明 ready，小華未 ready
- **輸入**：小華離開，小美補入；另測已準備者離開。公開請求（O 為該次操作 ID）：{"operationId": O}；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：兩個資料點各先讀 members：離開席消失、剩餘席 ready=false。之後小美取得空位；savedGame 仍無結果。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：剩餘席 ready 仍為 true
- **需求依據**：FR-007、US1-7
- **選案**：候選 R14。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE13 離開先於準備

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：離開先於準備
- **前置條件**：Fixture「單方準備房」。同 R15
- **輸入**：小明先離開，再由尚在席的小華準備；另在競合時辨認同一相對順序。公開請求（O 為該次操作 ID）：{"operationId": O}；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：剩一席，小華可等待另一席，未開局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：尚在席的小華準備後讀得棋局
- **需求依據**：FR-003、FR-007、FR-016
- **選案**：候選 R16。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE14 重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：重力與輪替
- **前置條件**：Fixture「空棋局」。空盤，兩席在線
- **輸入**：先手欄 1、後手欄 1。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：第 1 手將棋落在欄 1 列 1，moveCount=1 且 currentMemberId 為次手；同欄第 2 手落列 2，moveCount=2 且換回先手。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 2 顆出現在欄 1 列 1，或第 1 手後仍輪到先手
- **需求依據**：FR-004、FR-005、US1-4
- **選案**：候選 G02。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE15 新 UUID 再準備

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D2 Store savedGame(roomId)
- **意圖**：新 UUID 再準備
- **前置條件**：Fixture「一手棋局」。已開局並下一手
- **輸入**：原席以新 UUID 再準備。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原棋局、先手與棋步保留；無第二個棋局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：原棋局 ID 改變或原第 1 手消失
- **需求依據**：FR-003、FR-016
- **選案**：候選 R13。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE16 欄位邊界

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：欄位邊界
- **前置條件**：Fixture「空棋局」。獨立空盤、正確棋局和輪次
- **輸入**：當前玩家分別下欄 0、1、7、8。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：分別重建；0、8 回 400 INVALID_COLUMN 且仍零手，1、7 回 200 且棋各位於指定欄底列。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：欄 0 寫入，或欄 7 的第一顆沒落在列 1
- **需求依據**：FR-005、US1-5
- **選案**：候選 G03。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE17 已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：已滿欄
- **前置條件**：Fixture「空棋局」，已依輪次交替在欄 3 下六手，輪到先手下第 7 手。欄 3 交替已有 6 顆，尚未終局
- **輸入**：當前玩家下第 7 手到欄 3。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：200 的前六手依序為欄 3 共六顆。第七筆回 409 COLUMN_FULL；棋步恰為原六手、in_progress。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：欄 3 寫入第 7 顆
- **需求依據**：FR-005、US1-5
- **選案**：候選 G04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE18 錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store savedGame(roomId)
- **意圖**：錯玩家
- **前置條件**：Fixture「空棋局」。兩席在線、盤面可下
- **輸入**：非當前席用正確棋局、手數、欄 1。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：409 WRONG_TURN；空棋局仍為零手，先手未改。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：非當前席得到 200 並多出一手
- **需求依據**：FR-004、FR-005、US1-5
- **選案**：候選 G05。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE19 錯手數

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：錯手數
- **前置條件**：Fixture「一手棋局」，再由次手下欄 2，輪回先手。合法兩手後，輪到首手席
- **輸入**：該席分別送第 1 手及第 4 手，正確棋局與合法欄。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：兩手後的第 1 手與第 4 手請求各回 409 STALE_TURN，仍只有原兩手。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：舊或未到手數仍增加棋步
- **需求依據**：FR-005、US1-5
- **選案**：候選 G06。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE20 錯棋局

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：錯棋局
- **前置條件**：Fixture「空棋局」；另外獨立開一房並以其開局回應取另一棋局 ID。同時有另一房的合法棋局 ID
- **輸入**：當前席把另一房 gameId 送至本房，手數及欄均有效。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：`STALE_TURN`；兩房棋步與結果維持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：用了別房識別仍多一手
- **需求依據**：FR-005、FR-016
- **選案**：候選 G07。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE21 未開局落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store savedGame(roomId)
- **意圖**：未開局落子
- **前置條件**：Fixture「雙席等候房」。已入等候房，雙方未準備
- **輸入**：原席用合法格式 UUID、手數 1、欄 1 落子；如無目標棋局，用環境的不存在棋局 UUID，第 1 手欄 1。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：409 GAME_UNAVAILABLE；savedGame 無棋局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：等候房取得 200 且出現棋步
- **需求依據**：FR-003、FR-005
- **選案**：候選 G08。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE22 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：橫連四
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：`1,1,2,2,3,3,4`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：第 7 手首手席於底列橫勝；雙頁終局、同勝方。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 7 手仍為 in_progress
- **需求依據**：FR-006、US1-6
- **選案**：候選 G11。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE23 直連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：直連四
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：`1,2,1,2,1,2,1`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：第 7 手首手席欄 1 直勝，棋局終止且保存勝方。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 7 手仍為 in_progress
- **需求依據**：FR-006、US1-6
- **選案**：候選 G12。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE24 斜升連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：斜升連四
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：`1,2,2,3,4,3,3,4,5,4,4`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：第 11 手首手席以底部 `(1,1)` 至 `(4,4)` 連四，先前未終局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 11 手仍為 in_progress
- **需求依據**：FR-006、US1-6
- **選案**：候選 G13。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE25 斜降連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：斜降連四
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：`7,6,6,5,4,5,5,4,3,4,4`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：第 11 手首手席以 `(4,4)` 至 `(7,1)` 連四，先前未終局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 11 手仍為 in_progress
- **需求依據**：FR-006、US1-6
- **選案**：候選 G14。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE26 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：滿盤和局
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：依序下 `7,7,4,5,6,6,1,5,2,3,4,2,2,2,6,6,7,3,7,4,4,3,7,7,1,6,2,4,3,3,6,2,4,5,5,1,3,1,1,1,5,5`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：無連四；第 42 手 `draw`、勝方空、兩頁鎖盤。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 42 手不是 draw
- **需求依據**：FR-006、US1-6
- **選案**：候選 G15。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE27 最後一格連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：最後一格連四
- **前置條件**：Fixture「空棋局」。空盤
- **輸入**：依序下 `6,7,1,4,5,3,3,4,1,4,4,6,4,4,1,5,3,3,2,3,3,5,6,2,2,2,7,7,7,7,2,1,6,5,1,2,1,7,5,5,6,6`。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：每次落子回應、最後一手後先查 moves(gameId) 和 savedGame(roomId)。其後以雙頁讀到的結果驗棋盤鎖定。
- **預期輸出**：前 41 手未終局；第 42 手後手席連四勝，滿盤但結果為 `connect_four`。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 42 手錯判 draw
- **需求依據**：FR-006、US1-6
- **選案**：候選 G16。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE28 已終局落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：已終局落子
- **前置條件**：Fixture「七手終局」。在線、合法連四終局
- **輸入**：原席以新 UUID、原棋局和合法欄送新落子。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：`GAME_FINISHED`；盤面、手數、結果與勝方維持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：終局後增加一手
- **需求依據**：FR-005、FR-006、FR-016、US1-5
- **選案**：候選 G09。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE29 開始後補入

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：開始後補入
- **前置條件**：Fixture「七手終局」。對局已終局且有玩家離開，表面有空位
- **輸入**：小美用原碼加入。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：409 `ROOM_UNAVAILABLE`；不接管原席、不建第二局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：201 且讓訪客取得舊席
- **需求依據**：FR-002、FR-011、FR-016
- **選案**：候選 R06。由原席在已終局時離房再試訪客補入；已終局離開不改寫棋局。

#### U1-BE30 唯一同手，不同操作

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：唯一同手，不同操作
- **前置條件**：Fixture「空棋局」。正確當前席、正確棋局與手數
- **輸入**：同時用不同 UUID 在欄 1 和欄 2 下同一手；另測兩種提交順序。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：一筆棋步、一手、只換手一次；其餘落子無效果。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：保存兩顆棋或第 2 手不是次手席
- **需求依據**：FR-005、FR-016、SC-003
- **選案**：候選 G10。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE31 無憑證與房外權限

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、B1 POST /api/online/rooms/join、B1 POST R/ready、B2 POST R/moves、B3 POST R/sync、B3 POST R/leave、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：無憑證與房外權限
- **前置條件**：Fixture「一手棋局」。無憑證或無效憑證；另由持有效獨立憑證的小美只有房碼
- **輸入**：前者各送合法格式的建房、加入、準備、落子、同步、離開、訊息讀寫；後者送有目標房的受保護操作；如無目標棋局，用環境的不存在棋局 UUID，第 1 手欄 1。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；{"operationId": O}；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；帶原憑證，無 request body；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：例如使用缺少 Bearer、無效 Bearer 分別提交合約格式完整的六種請求，皆回 401 UNAUTHORIZED；小美的有效憑證對此房 ready、moves、sync、leave 皆回 403 ROOM_FORBIDDEN，整份回應無快照。
- **必須不變**：原席、原棋步、終局和權限維持。
- **預期 Red**：無憑證拿到 2xx，或小美受保護操作取得快照
- **需求依據**：FR-011、FR-016
- **選案**：候選 R18。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE32 建房／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、D1/D3 Store members(roomId)
- **意圖**：建房／首次與順序重送
- **前置條件**：環境「資料庫」「時間」。小明未入房
- **輸入**：暱稱小明；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送取得不同房碼
- **需求依據**：FR-016、FR-001、FR-015
- **選案**：候選 I01。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE33 建房／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、D1/D3 Store members(roomId)
- **意圖**：建房／重疊重送
- **前置條件**：環境「資料庫」「時間」。小明未入房
- **輸入**：暱稱小明；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送取得不同房碼
- **需求依據**：FR-016、FR-001、FR-015
- **選案**：候選 I02。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE34 建房／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、D1/D3 Store members(roomId)
- **意圖**：建房／提交後回應遺失
- **前置條件**：環境「資料庫」「時間」。小明未入房 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：暱稱小明；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一房碼和小明席位。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送取得不同房碼，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-001、FR-015
- **選案**：候選 I03。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE35 加入／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：加入／首次與順序重送
- **前置條件**：Fixture「單席等候房」。小明房只剩一席，小華未加入
- **輸入**：小華用原房碼及暱稱小華；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送將小華分配到不同席
- **需求依據**：FR-016、FR-001、FR-002
- **選案**：候選 I04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE36 加入／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：加入／重疊重送
- **前置條件**：Fixture「單席等候房」。小明房只剩一席，小華未加入
- **輸入**：小華用原房碼及暱稱小華；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送將小華分配到不同席
- **需求依據**：FR-016、FR-001、FR-002
- **選案**：候選 I05。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE37 加入／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：加入／提交後回應遺失
- **前置條件**：Fixture「單席等候房」。小明房只剩一席，小華未加入 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：小華用原房碼及暱稱小華；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，小華同一原成員識別，房間只增加一席。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送將小華分配到不同席，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-001、FR-002
- **選案**：候選 I06。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE38 準備／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：準備／首次與順序重送
- **前置條件**：Fixture「單方準備房」。小明已準備，輪到小華準備
- **輸入**：小華確認準備；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送出現第二個 game.id
- **需求依據**：FR-016、FR-003
- **選案**：候選 I07。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE39 準備／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：準備／重疊重送
- **前置條件**：Fixture「單方準備房」。小明已準備，輪到小華準備
- **輸入**：小華確認準備；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送出現第二個 game.id
- **需求依據**：FR-016、FR-003
- **選案**：候選 I08。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE40 準備／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：準備／提交後回應遺失
- **前置條件**：Fixture「單方準備房」。小明已準備，輪到小華準備 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：小華確認準備；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，單一棋局和先手，保持原 gameId。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送出現第二個 game.id，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-003
- **選案**：候選 I09。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE41 落子／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：落子／首次與順序重送
- **前置條件**：Fixture「空棋局」。兩席在線，輪到首手席
- **輸入**：當前席以原棋局下第 1 手、欄 1；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送增加到 2 手
- **需求依據**：FR-016、FR-005、SC-003
- **選案**：候選 I10。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE42 落子／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：落子／重疊重送
- **前置條件**：Fixture「空棋局」。兩席在線，輪到首手席
- **輸入**：當前席以原棋局下第 1 手、欄 1；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送增加到 2 手
- **需求依據**：FR-016、FR-005、SC-003
- **選案**：候選 I11。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE43 落子／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：落子／提交後回應遺失
- **前置條件**：Fixture「空棋局」。兩席在線，輪到首手席 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：當前席以原棋局下第 1 手、欄 1；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應的原始狀態與 receipt，及首次唯讀保存結果；遺失回應案以獨立取證確認提交，須在重送前取得。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，原第 1 手收據、棋盤增加一顆且只換手一次。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送增加到 2 手，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-005、SC-003
- **選案**：候選 I12。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE44 拒絕的准入重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、B3 POST R/leave、D1/D3 Store members(roomId)
- **意圖**：拒絕的准入重送
- **前置條件**：Fixture「雙席等候房」。小美在滿房送准入遭拒後，小華退掉等候席
- **輸入**：小美先用原 UUID 重送，再用新 UUID 加入。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原拒絕重送仍是原狀態和原因；新 UUID 可取得已釋座位。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：原拒絕 UUID 在釋位後錯誤轉為 201
- **需求依據**：FR-002、FR-007、FR-016
- **選案**：候選 I19。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE45 拒絕的落子重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：拒絕的落子重送
- **前置條件**：Fixture「空棋局」。小華非當前席，原手被拒；小明合法落子使小華成當前
- **輸入**：小華重送原錯誤請求，再用新 UUID 和當前手數落子。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原拒絕重送保持原狀態；合法新請求只增加一手。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：原被拒命令重送後錯誤轉為 200
- **需求依據**：FR-005、FR-016
- **選案**：候選 I20。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE46 舊成功收據配新快照

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：舊成功收據配新快照
- **前置條件**：Fixture「一手棋局」。先手第 1 手確認，對手第 2 手也已確認
- **輸入**：先手原樣重送第 1 手。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：收據仍是第 1 手；若仍在房，room 顯示第 2 手後的狀態，兩頁不回退。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送第 1 手回傳第 2 手收據或回舊盤
- **需求依據**：FR-004、FR-015、FR-016
- **選案**：候選 I21。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE47 離開後舊成功重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、B2 POST R/moves、B3 POST R/leave、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：離開後舊成功重送
- **前置條件**：Fixture「一手棋局」。取原加入或落子成功的原請求，該席已主動離開
- **輸入**：原席用舊憑證、原 UUID 與原內容重送。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原收據保留且 room 為 null；不重新佔位或影響勝方和棋步。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：原離開者收到非空 room 且再佔位
- **需求依據**：FR-007、FR-008、FR-016
- **選案**：候選 I22。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE48 操作 ID 相同改輸入

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、B1 POST /api/online/rooms/join、B2 POST R/moves、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：操作 ID 相同改輸入
- **前置條件**：Fixture「一手棋局」。同一憑證已有原收據
- **輸入**：原 UUID 分別改暱稱、改合法落子欄、改訊息；重疊與先提交均保留。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：相同憑證及 UUID 改合法暱稱或合法欄，回 409 OPERATION_CONFLICT；首次命令的內容與可見保存效果原值。發訊分支見 US3。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二份不同輸入寫入成功
- **需求依據**：FR-016
- **選案**：候選 I23。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE49 操作 ID 相同改目標

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：操作 ID 相同改目標
- **前置條件**：Fixture「雙席等候房」。同一原身分在兩房各具有效會籍
- **輸入**：用同 UUID 給兩間不同目標房各送準備；另測兩房的重疊。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：一個房間提交，另一 409，敗方沒有部分 ready 或開局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二間房也留下 ready
- **需求依據**：FR-016
- **選案**：候選 I25。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE50 最初准入跨目標競合

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、B1 POST /api/online/rooms/join、D1/D3 Store members(roomId)
- **意圖**：最初准入跨目標競合
- **前置條件**：Fixture「單席等候房」。同一原憑證尚未入兩間均有空位的房
- **輸入**：使用同 UUID 同時加入不同房碼；另以同 UUID 發建房與合法加入。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：唯一收據勝方；敗方回 `OPERATION_CONFLICT` 且相應的席位或房寫入回滾。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：敗方也留下有效席位
- **需求依據**：FR-001、FR-016
- **選案**：候選 I26。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE51 同 UUID 不同憑證

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：同 UUID 不同憑證
- **前置條件**：Fixture「雙席等候房」。雙席均可準備或發訊
- **輸入**：各自用相同 UUID 執行同類合法操作。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：雙席以同 UUID 準備，各自取得有效收據，同局只開一次。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二個憑證合法使用同 UUID 卻回 OPERATION_CONFLICT
- **需求依據**：FR-016
- **選案**：候選 I27。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE52 加入與等候離開

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、B3 POST R/leave、D1/D3 Store members(roomId)
- **意圖**：加入與等候離開
- **前置條件**：Fixture「雙席等候房」。等候房已滿或房只剩最後一席
- **輸入**：比較先離開後加入、先加入後離開及重疊。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：滿房先釋才可補位；單席房若先關閉則舊碼失效，先加入則房保留且準備清除。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：末席離開已關房後仍能用舊碼加入
- **需求依據**：FR-002、FR-007、FR-016
- **選案**：候選 I32。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-BE53 落子與收據未共同提交

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：落子與收據未共同提交
- **前置條件**：Fixture「空棋局」。合法落子，交易在棋步與收據皆確認前中斷 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：使操作失敗，首讀棋步，再以同 UUID 重試。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：無部分已確認棋步；若第一次回滾，重試只保存一顆及一次輪替；若已提交則重播原收據。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：提交前確認失敗卻已讀到棋步
- **需求依據**：FR-005、FR-015、FR-016、SC-003
- **選案**：候選 I33。待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U1-BE54 準備與建立空盤部分失敗

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：準備與建立空盤部分失敗
- **前置條件**：Fixture「單方準備房」。只差小華準備即開局 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：第二席準備交易在提交前失敗，讀保存狀態再原樣重試。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：首讀無第二席準備與開局不一致；重試後共用唯一空盤和先手。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：未形成棋局卻保存了第二席 ready
- **需求依據**：FR-003、FR-015、FR-016
- **選案**：候選 I36。待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U1-BE55 輸入界線

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms、B1 POST /api/online/rooms/join
- **意圖**：輸入界線
- **前置條件**：環境「資料庫」「時間」。合法分頁憑證；測 nickname 或 code 時其餘欄位合法
- **輸入**：暱稱用 0、1、99、100、101 字及兩個空格；建房和加入分開。房碼用 0、1、31、32、33 字格式值；有無房間另驗。公開請求（O 為該次操作 ID）：{"operationId": O, "nickname": N}，N 依本案或為「小明」；{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」。
- **觀測通道**：目標 HTTP 回應。
- **預期輸出**：暱稱 0／101 字拒絕，1／99／100 字通過長度檢查。房碼 0／33 字拒絕，1／31／32 字可進入房碼查找且未發配碼仍回 404。各請求用「好」或字母 A 重複指定長度。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：暱稱 101 字或房碼 33 字通過；合法邊界被當格式錯誤
- **需求依據**：FR-001、FR-002
- **選案**：候選 R17。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-AJ01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、房間、棋盤；B1、B2、B3
- **意圖**：雙頁從建房到七手直連四
- **前置條件**：環境「瀏覽器」
- **輸入**：
  1. 小明選「線上雙人」，在「暱稱」輸入小明，按「建立房間」。
  2. 小華選「線上雙人」，在「暱稱」輸入小華及小明所見房碼，按「加入房間」。
  3. 小明按「準備」，再由小華按「準備」。
  4. 依已確認的回合順序，點選欄 1、2、1、2、1、2、1，每手確認後檢查兩頁。
- **觀測通道**：各步完成時讀兩頁畫面及適用的公開網路回應。
- **預期輸出**：
  1. 小明看到生成房碼、座位及「等待朋友加入」。
  2. 兩頁房碼相同，顯示小明與小華兩個不同座位。
  3. 第一次準備只變更一席。兩席準備後兩頁同一 42 格空盤與先手。
  4. 手數逐手為 1 至 7。每手棋盤與回合相同，未輪到的分頁無可操作欄。第七手先手在第 1 欄連四，兩頁顯示一致勝方，所有欄停用。
- **必須不變**：從入房起到終局，房碼及各頁原座位相同。
- **預期 Red**：兩頁第 7 手後的勝方或棋步不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6
- **選案**：候選 G01。保留真瀏覽器、HTTP 與同步接線。

#### U1-FE01 滿房

- **類型**：TDD Slice
- **介面／seam**：F1
- **意圖**：滿房
- **前置條件**：環境「瀏覽器」。雙席仍在等候；獨立環境無該碼
- **輸入**：小美用房碼加入。小美用語法有效但未發配的碼加入。
- **觀測通道**：使用者畫面。
- **預期輸出**：滿房看到「房間已滿」，未發配的 Z9M4PX 看到「找不到房間，或房碼已失效」。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：201 且出現第三席；不存在的碼取得 201
- **需求依據**：FR-002、US1-2
- **選案**：候選 R03、R04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE02 輸入界線

- **類型**：TDD Slice
- **介面／seam**：F1
- **意圖**：輸入界線
- **前置條件**：環境「瀏覽器」。合法分頁憑證；測 nickname 或 code 時其餘欄位合法
- **輸入**：暱稱用 0、1、99、100、101 字及兩個空格；建房和加入分開。房碼用 0、1、31、32、33 字格式值；有無房間另驗。
- **觀測通道**：使用者畫面。
- **預期輸出**：暱稱兩個空格時顯示「請輸入暱稱」，空房碼時顯示「請輸入房碼」。最大長度与超長欄位只依合約驗可通過／拒絕，不固定未定義的畫面字句。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：暱稱 101 字或房碼 33 字通過；合法邊界被當格式錯誤
- **需求依據**：FR-001、FR-002
- **選案**：候選 R17。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE03 等候房離開與補位

- **類型**：TDD Slice
- **介面／seam**：F1、F3
- **意圖**：等候房離開與補位
- **前置條件**：環境「瀏覽器」。雙席等候，小明 ready，小華未 ready
- **輸入**：小華離開，小美補入；另測已準備者離開。
- **觀測通道**：使用者畫面。
- **預期輸出**：小華離開，從小明等候頁先看到小華座位釋出、小明未準備。小美用原房碼加入，仍待兩席各自準備。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：剩餘席 ready 仍為 true
- **需求依據**：FR-007、US1-7
- **選案**：候選 R14。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE04 較舊盤晚到

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：較舊盤晚到
- **前置條件**：環境「瀏覽器」。同房兩份已確認狀態，新 snapshot 有下一手
- **輸入**：先交付較高 revision 再交付較低者；分別取晚到的同步和命令快照。
- **觀測通道**：使用者畫面。
- **預期輸出**：棋盤、已確認手數、當前席與可操作欄均保留新狀態。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 2 手後收到舊回應時手數回到 1
- **需求依據**：FR-004、US1-4
- **選案**：候選 G17。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE05 他房快照晚到

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：他房快照晚到
- **前置條件**：環境「瀏覽器」。回到選單後以同頁進另一房，前房回應仍在途
- **輸入**：先顯示目前房間，再交付前房回應。
- **觀測通道**：使用者畫面。
- **預期輸出**：顯示與可操作欄仍屬目前房；不可用 revision 跨房覆蓋。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：前房晚到回應把現房碼覆蓋
- **需求依據**：FR-004、FR-016
- **選案**：候選 G18。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE06 等候確認

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：等候確認
- **前置條件**：環境「瀏覽器」。當前席正落子，回應仍在途
- **輸入**：按欄 1，延後確認。
- **觀測通道**：使用者畫面。
- **預期輸出**：「確認落子中…」，盤面保留，欄停用；成功確認後才顯示棋與新回合。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：落子未確認時畫面已增加棋子
- **需求依據**：FR-004、FR-016
- **選案**：候選 G19。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE07 同機模式

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：同機模式
- **前置條件**：環境「瀏覽器」。模式選單
- **輸入**：點「同機雙人」，兩席依序下欄 1、2。
- **觀測通道**：使用者畫面。
- **預期輸出**：本機盤顯示兩手，紅黃依原規則輪替、可回選單。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：兩手都顯示同一顏色或無法回模式選單
- **需求依據**：FR-017、US1-8
- **選案**：候選 G21。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE08 人機模式

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：人機模式
- **前置條件**：環境「瀏覽器」。模式選單
- **輸入**：點「人機對戰」，玩家下欄 1。
- **觀測通道**：使用者畫面。
- **預期輸出**：有人與電腦席、電腦行棋時停輸入、合法回手後輪玩家。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：電腦尚未回手時玩家能下第二顆
- **需求依據**：FR-017、US1-8
- **選案**：候選 G22。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE09 線上桌遊呈現

- **類型**：TDD Slice
- **介面／seam**：F1、F2
- **意圖**：線上桌遊呈現
- **前置條件**：環境「瀏覽器」。開線上房及已開局棋盤
- **輸入**：觀察等候區、棋盤、雙方棋與聚焦欄。
- **觀測通道**：使用者畫面。
- **預期輸出**：深藍背景 `#0B1630`，紅黃 `#F76472`、`#FFD15C`，系統 sans-serif 字體；欄可聚焦且棋色有文字名稱。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：線上背景色碼不同或欄不能聚焦
- **需求依據**：FR-018、US1-8
- **選案**：候選 G23。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U1-FE10 同步時限

- **類型**：TDD Slice
- **介面／seam**：F2、B2 POST R/moves、B3 POST R/sync
- **意圖**：同步時限
- **前置條件**：環境「瀏覽器」。本機雙獨立前景頁在線，無注入延遲
- **輸入**：先手合法下一手，以落子確認成功為起點，對手顯示該手與新回合為終點。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；帶原憑證，無 request body。
- **觀測通道**：Playwright Chromium 兩個前景分頁；以同一單調時鐘記錄行棋者收到成功確認至對手畫面同時出現該手及新回合，記錄差值。
- **預期輸出**：固定小明先手，以「第 1 欄」完成空盤第 1 手。對手兩項可見更新均於確認後 2 秒內出現。此數值門檻可在一個 red → green 判定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：對手超過 2 秒才顯示該手或新回合
- **需求依據**：NFR-001、SC-002、US1-4
- **選案**：候選 G20。公開邊界保留本案角色與效果；其他候選維持原始清單。

### US2 離開、斷線與返回

#### U2-DB01 定時評估保存單方逾時結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3 Store assessRooms(Clock)、savedGame、moves、members
- **意圖**：定時評估保存單方逾時結果
- **前置條件**：環境「資料庫」「時間」，建立隔離雙席棋局並下第 1 手欄 1。透過先前的公開時間基準確認 A 為 0 秒、B 為 26 秒。隔離資料庫，無 HTTP 排程或其他玩家。
- **輸入**：唯一觸發 assessRooms，Clock 固定 30 秒。
- **觀測通道**：返回後依序讀 savedGame(roomId)、moves(gameId)、members(roomId)。
- **預期輸出**：result=timeout、winner=B。
- **必須不變**：原一手與 A=0、B=26 秒不變。
- **預期 Red**：首次 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016

#### U2-DB02 定時評估保存雙方作廢結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3 Store assessRooms(Clock)、savedGame、moves、members
- **意圖**：定時評估保存雙方作廢結果
- **前置條件**：環境「資料庫」「時間」，隔離雙席一手棋局，兩席皆為 0 秒。無 HTTP 或其他命令。
- **輸入**：assessRooms 使用固定 30 秒 Clock。
- **觀測通道**：評估返回後先 savedGame(房)，再讀 moves(局)、members(房)。
- **預期輸出**：結果 void，勝方空。
- **必須不變**：保留原一手、原兩席 lastSeenAt。
- **預期 Red**：首讀仍為 in_progress 或產生勝方。
- **需求依據**：FR-010、FR-015、FR-016

#### U2-BE01 暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B2 POST R/moves、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：暫離門檻前
- **前置條件**：Fixture「一手棋局」。A 為當前席，B 從 0 秒未同步，A 持續在線
- **輸入**：在 4.999999 秒由 A 同步及合法落子，兩動作分次重置。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：分開重置同步與落子資料。先讀該次回應，再用 members 和 savedGame 確認保存時間及棋局。
- **預期輸出**：4.999999 秒時同步仍顯示 B 在線、playing，只有 A 的時間更新。獨立重置後由仍在線且輪到的 A 在欄 3 下第 2 手，回 200 並增加一手。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：4.999999 秒已回 paused 或拒絕當前席合法落子
- **需求依據**：FR-009、US2-2
- **選案**：候選 T04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE02 對局中認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：對局中認輸
- **前置條件**：Fixture「一手棋局」。兩席在線、已下一手
- **輸入**：A 於畫面確認「離開將判為認輸」或直接用原憑證離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原盤鎖定，B 勝、結果 `resignation`，A 席釋出。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：B 未獲勝，或 DG 仍為 in_progress
- **需求依據**：FR-008、US2-1
- **選案**：候選 T01。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE03 暫停時有效席位認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：暫停時有效席位認輸
- **前置條件**：Fixture「計時一手棋局」。兩席仍未過期，至少一席離線；分別由在線席及離線但有效席發起
- **輸入**：當事人原憑證離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：均為對手勝的 `resignation`，釋出發起席；仍離線的一方離開也不構成返回。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：有效暫離者離開後仍無 resignation
- **需求依據**：FR-008、FR-009、FR-010
- **選案**：候選 T02。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE04 已裁定後離開

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：已裁定後離開
- **前置條件**：Fixture「七手終局」。連四或逾時終局，操作席仍具資格
- **輸入**：該席以新 UUID 離開，另重送原操作。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：可離開，原勝方與結果保持，原離開重送回原收據且無快照。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：已保存的結果被改成 resignation
- **需求依據**：FR-008、FR-010、FR-016
- **選案**：候選 T03。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE05 準備先於離開

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：準備先於離開
- **前置條件**：Fixture「單方準備房」。雙席等候，小明已 ready
- **輸入**：小華準備，確認開局後小明離開；另在競合時辨認同一相對順序。公開請求（O 為該次操作 ID）：{"operationId": O}；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原棋局為認輸終局，小華獲勝，棋盤鎖定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 2 人已完成準備後離開卻未保存 resignation
- **需求依據**：FR-003、FR-007、FR-008
- **選案**：候選 R15。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE06 恰好 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B2 POST R/moves、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：恰好 5 秒暫停
- **前置條件**：Fixture「計時一手棋局」。A 當前且在線，B 從 0 秒未同步；同 T05，無 B 返回
- **輸入**：5 秒 A 同步或由定時評估後，A 以合法輸入落子。5.000001 秒評估或同步，再由在線的正確席落子。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：B `away`、`paused`、提示「等待重連」；落子 `GAME_PAUSED`，盤面、步數與 B 在線時間維持；仍暫停、拒絕落子、棋步不變。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：恰好第 5 秒仍為 playing 且可落子；5.000001 秒仍可落子
- **需求依據**：FR-009、US2-2
- **選案**：候選 T05、T06。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE07 一方期限內返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：一方期限內返回
- **前置條件**：Fixture「計時一手棋局」。A 從 0 秒離線，B 保持在線，已暫停；原頁有原憑證
- **輸入**：A 於 29.999999 秒使用原憑證同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：原座位、棋盤、下一手維持，恢復 `playing`；只更新 A 的在線時間。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：期限前原席拿到 canAct=false 或原棋步消失
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-3
- **選案**：候選 T07。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE08 兩方仍可返回，先一人

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：兩方仍可返回，先一人
- **前置條件**：Fixture「計時一手棋局」。最近 A、B 均已暫離，但兩人均未滿 30 秒
- **輸入**：A 先同步；首個回應及在線資料在 B 同步前讀取。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：A 上線並續期，B 仍 away，棋局仍 paused。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：只一人重連就回 playing
- **需求依據**：FR-009、FR-010
- **選案**：候選 T08。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE09 兩方仍可返回，再一人

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：兩方仍可返回，再一人
- **前置條件**：Fixture「計時一手棋局」。T08 後，A 仍在線；B 期限未到
- **輸入**：B 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：B 原席上線、盤面及回合原值，恢復 playing。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二人及時回來後仍為 paused
- **需求依據**：FR-009、FR-010
- **選案**：候選 T09。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE10 重啟跨越期限

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：重啟跨越期限
- **前置條件**：Fixture「計時一手棋局」。停 HTTP 前兩席同秒最後確認，已下一手
- **輸入**：同庫重啟時兩席均達 30 秒；原分頁同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：棋局作廢，棋步不變，原在線時間未續期，期限未被重啟重設。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重啟後任一逾期席取得新期限或勝方
- **需求依據**：FR-010、FR-011、FR-015
- **選案**：候選 T12。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE11 原碼無法恢復

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join、B3 POST R/sync、D1/D3 Store members(roomId)
- **意圖**：原碼無法恢復
- **前置條件**：Fixture「計時一手棋局」。A 暫離，原席仍綁 A
- **輸入**：無原憑證的小美持房碼嘗試加入及同步。公開請求（O 為該次操作 ID）：{"operationId": O, "code": K, "nickname": N}，K 取房碼，N 依本案或為「小華」；帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：不能變成 A、取回該局或收到房內資料。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：訪客使用房碼取得 A 的原席
- **需求依據**：FR-011、FR-013、FR-016、US2-3
- **選案**：候選 T13。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE12 過期返回不可改判

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：過期返回不可改判
- **前置條件**：Fixture「計時一手棋局」。已保存 timeout 或 void
- **輸入**：原過期席在 30.000001 秒或更晚同步，另重複同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：可見已有裁定，`canAct=false`；無續期、勝方與棋步保持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：過期同步後 lastSeenAt 改成請求時刻
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 T14。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE13 過期一席，對手返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：過期一席，對手返回
- **前置條件**：Fixture「計時一手棋局」。A 最後 0 秒，B 最後 10 秒，30 秒時已確認等待
- **輸入**：B 於 39.999999 秒以原身分同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：B 取得 timeout 勝；A 時間維持，局面停在原盤；不經可落子的中間結果。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：B 期限內返回後保存狀態仍 in_progress
- **需求依據**：FR-010、US2-4
- **選案**：候選 T15。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE14 過期一席，對手也到期

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B3/D2/D3 Store assessRooms(Clock)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：過期一席，對手也到期
- **前置條件**：Fixture「計時一手棋局」。同 T15，但 B 從未返回
- **輸入**：到 40 秒由排程評估；另由 B 正好 40 秒首次同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：皆到期，`void`、無勝方、盤面維持，B 無續期。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第 40 秒首次保存非 void
- **需求依據**：FR-010、US2-4
- **選案**：候選 T16。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE15 排程先處理暫離

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3 Store assessRooms(Clock)、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：排程先處理暫離
- **前置條件**：Fixture「計時一手棋局」。至少一席達 5 秒且未到 30 秒，無頁面同步
- **輸入**：目標房接受定時評估。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：唯讀確認兩席時間、已有一手及 in_progress 均相同。paused 為業務預期，缺公開唯讀房況，該保存效果未涵蓋。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：獨立觸發定時評估後若無唯讀房況，paused 的錯寫無法判紅
- **需求依據**：FR-009、FR-010
- **選案**：候選 T17。獨立 assessRooms 可以驗合法時間下未改棋步、在線時間和終局；paused 的保存缺唯讀觀測，後續同步不能證明是由定時入口先寫。

#### U2-BE16 排程處理仍可返回的對手

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3 Store assessRooms(Clock)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：排程處理仍可返回的對手
- **前置條件**：Fixture「計時一手棋局」。A 到期，B 暫離且未到期
- **輸入**：定時評估。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：savedGame 為 in_progress、無勝方，members 顯示原 B 時間；等待的保存狀態未有公開唯讀證據。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：B 仍可重連時已被判勝或作廢
- **需求依據**：FR-010
- **選案**：候選 T19。獨立 assessRooms 可以驗合法時間下未改棋步、在線時間和終局；paused 的保存缺唯讀觀測，後續同步不能證明是由定時入口先寫。

#### U2-BE17 定時處理失敗後重評

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3 Store assessRooms(Clock)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：定時處理失敗後重評
- **前置條件**：Fixture「計時一手棋局」。A 到期、B 在線；業務交易遇可辨識資料存取失敗 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：執行評估，先唯讀，再移除故障，以當時狀態再評估或同步。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：失敗房交易回滾，沒有部分裁定或時間偏移；再評依原在線時間完成所需唯一終局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：失敗房已局部保存勝方，或恢復後仍未產生 timeout
- **需求依據**：FR-010、FR-015、FR-016
- **選案**：候選 T21。定時與請求分次保存，首讀不使用另一次同步。 待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U2-BE18 正常勝手先於到期

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、B3/D2/D3 Store assessRooms(Clock)、B3 POST R/sync、D2 Store savedGame(roomId)、D2 Store moves(gameId)
- **意圖**：正常勝手先於到期
- **前置條件**：Fixture「計時一手棋局」。A 可下第七手致勝，B 尚在線；下一個時段可到期
- **輸入**：A 確認第七手後，推進時間再同步或評估。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：七手、`connect_four`、A 勝保持；新的時間事件不可覆蓋終局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：時間推進後七手的 connect_four 變成 timeout
- **需求依據**：FR-006、FR-010、FR-016
- **選案**：候選 T22。定時與請求分次保存，首讀不使用另一次同步。

#### U2-BE19 同步先於玩家操作

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B2 POST R/moves、B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：同步先於玩家操作
- **前置條件**：Fixture「計時一手棋局」。一席暫離未到期；若測落子，發起席為當前席
- **輸入**：分別驗成功返回確認後操作，以及先操作、後由原席同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：比較先重連與先落子：先重連可由當前席落子；先落子回 GAME_PAUSED 且原棋步維持。離開時只依原資格裁定且不構成返回。聊天獨立分支見 US3。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：離開或發訊後未同步即出現在線時間更新，或暫停中的落子已保存
- **需求依據**：FR-009、FR-010、FR-016
- **選案**：候選 T23。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE20 A 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，A 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 409 GAME_PAUSED。暫停，拒絕落子；DG 的 result 仍為 in_progress，DV 的 A 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍無終局而接受了暫停或逾期玩家的落子
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X01。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE21 A 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，A 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。A 未逾期，回到原席並恢復 playing；DV 只見 A 續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍在期限內的同步讀到 canAct=false
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X02。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE22 A 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，A 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。A 可離開；DG 為 resignation、B 勝，DV 中 A 席已釋出。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍具資格的離開未保存 resignation
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X03。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE23 B 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，B 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 409 GAME_PAUSED。A 仍在期限內但離線，拒絕落子，DG 無終局，DV 的 A、B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍無終局而接受了暫停或逾期玩家的落子
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X05。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE24 B 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，B 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 同步後仍等待 A，DV 只見 B 續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍應等待時錯誤保存勝方，或逾期的 A 被續期
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X06。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE25 B 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，B 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 可離開；DG 為 resignation、A 勝，DV 中 B 席已釋出。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍具資格的離開未保存 resignation
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X07。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE26 A 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線；30.000001 秒，B 在線，尚無裁定
- **輸入**：恰好 30 秒，B 在線，A 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。30.000001 秒，B 在線，尚無裁定，A 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒；回應後 DG 已保存 timeout、B 勝；DM 無新棋步，DV 的 A 不續期；遭拒，DG 已保存 timeout、B 勝，A 未續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X09、X33。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE27 A 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線；30.000001 秒，B 在線，尚無裁定
- **輸入**：恰好 30 秒，B 在線，A 同步。30.000001 秒，B 在線，尚無裁定，A 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。200，finished、canAct=false、timeout、B 勝；DG 已保存同結果，DV 的 A 不續期；可見已保存 timeout、B 勝，canAct=false，A 未續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X10、X34。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE28 A 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線；30.000001 秒，B 在線，尚無裁定
- **輸入**：恰好 30 秒，B 在線，A 離開。30.000001 秒，B 在線，尚無裁定，A 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒且未主動釋席；DG 已保存 timeout、B 勝，DV 的 A 不續期；遭拒，未主動釋席且 DG 已保存 timeout、B 勝。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X11、X35。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE29 B 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線
- **輸入**：恰好 30 秒，B 在線，B 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 409 GAME_FINISHED。棋局已需裁定，B 的新棋步遭拒；DG 已保存 timeout、B 勝，DV 的 B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X13。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE30 B 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線
- **輸入**：恰好 30 秒，B 在線，B 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。200，finished、timeout、B 勝；DG 已保存同結果，A 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X14。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE31 B 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線
- **輸入**：恰好 30 秒，B 在線，B 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 可在已裁定狀態離開；DG 保存 timeout、B 勝，DV 中 B 已釋席，結果未改成認輸。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X15。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE32 A 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，A 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒；應等待 B，DG 無勝方，DM 無新棋步，DV 的 A 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍無終局而接受了暫停或逾期玩家的落子
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X17。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE33 A 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，A 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。200，paused、canAct=false；DG 無勝方，DV 的 A、B 均不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍應等待時錯誤保存勝方，或逾期的 A 被續期
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X18。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE34 A 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，A 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒，未釋席且無認輸勝方；應等待 B，DV 的 A、B 均不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍應等待時錯誤保存勝方，或逾期的 A 被續期
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X19。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE35 B 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，B 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 409 GAME_PAUSED。B 未同步回來，棋局仍等待且落子遭拒；DG 未裁定，DV 的 B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍無終局而接受了暫停或逾期玩家的落子
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X21。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE36 B 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，B 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 在期限內以原身分返回並獲 timeout 勝；DG 已提交 B 勝，DV 的 A 時間不變。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X22。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE37 B 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，B 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 仍具資格，可在暫停時離開，DG 保存 resignation、A 勝，DV 中 B 已釋席；此操作本身未使 B 返回。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍具資格的離開未保存 resignation
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X23。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE38 A 或 B 各自重建 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 或 B 各自重建 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。兩席恰好 30 秒
- **輸入**：兩席恰好 30 秒，A 或 B 各自重建 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。發起者遭拒；DG 已保存 void、無勝方，DM 無新棋步、DV 的兩席皆無續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X25。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE39 A 或 B 各自重建 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 或 B 各自重建 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。兩席恰好 30 秒
- **輸入**：兩席恰好 30 秒，A 或 B 各自重建 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。200、finished、canAct=false、void、無勝方；DG 已提交，DV 無續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X26。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE40 A 或 B 各自重建 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：A 或 B 各自重建 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。兩席恰好 30 秒
- **輸入**：兩席恰好 30 秒，A 或 B 各自重建 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。發起者遭拒且未主動釋席；DG 已保存 void，無認輸勝方，DV 無續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X27。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE41 B 落子時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store moves(gameId)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 落子時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。40 秒，B 正好達自己的 30 秒且 A 已過期
- **輸入**：40 秒，B 正好達自己的 30 秒且 A 已過期，B 落子；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。遭拒；DG 即時保存 void、無勝方，DV 的 B 未續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X29。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE42 B 同步時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 同步時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。40 秒，B 正好達自己的 30 秒且 A 已過期
- **輸入**：40 秒，B 正好達自己的 30 秒且 A 已過期，B 同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。看到已保存 void，B 過期而不可返回，DV 的 B 未續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X30。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE43 B 離開時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：B 離開時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。40 秒，B 正好達自己的 30 秒且 A 已過期
- **輸入**：40 秒，B 正好達自己的 30 秒且 A 已過期，B 離開。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。遭拒且未主動釋席；DG 已保存 void，不可改認輸。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X31。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U2-BE44 離開／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：離開／首次與順序重送
- **前置條件**：Fixture「一手棋局」。已開始且在線，小明離開將判認輸
- **輸入**：小明以原憑證退出；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送改寫勝方或回非空 room
- **需求依據**：FR-016、FR-007、FR-008
- **選案**：候選 I13。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE45 離開／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：離開／重疊重送
- **前置條件**：Fixture「一手棋局」。已開始且在線，小明離開將判認輸
- **輸入**：小明以原憑證退出；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送改寫勝方或回非空 room
- **需求依據**：FR-016、FR-007、FR-008
- **選案**：候選 I14。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE46 離開／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：離開／提交後回應遺失
- **前置條件**：Fixture「一手棋局」。已開始且在線，小明離開將判認輸 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：小明以原憑證退出；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，首次離開收據、退出後快照為 null、只釋一席且小華唯一獲勝。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送改寫勝方或回非空 room，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-007、FR-008
- **選案**：候選 I15。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE47 到期前舊成功重送遇到期限

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：到期前舊成功重送遇到期限
- **前置條件**：Fixture「計時一手棋局」。A 已成功落子或發訊後停止同步，至 A 過期、B 在線，尚未評估
- **輸入**：A 原樣重送那筆成功操作。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：落子原樣重送回原狀態和收據，不新增棋步，回應後首次 savedGame 顯示 timeout、B 勝，A 未續期。發訊分支見 US3。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送另寫一手／一則，或首次保存讀到 in_progress
- **需求依據**：FR-010、FR-016
- **選案**：候選 I28。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE48 離開與勝手競合

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、B3 POST R/leave、D2 Store savedGame(roomId)、D2 Store moves(gameId)、D1/D3 Store members(roomId)
- **意圖**：離開與勝手競合
- **前置條件**：Fixture「一手棋局」。下一手可勝，兩席有效；由非當前席發起離開
- **輸入**：分別讓勝手先確認、讓離開先確認，另保留重疊。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：勝手先則七手連四與原勝方維持；離開先則認輸終局維持在六手，後續落子拒絕。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：認輸已保存後又被第 7 手覆蓋
- **需求依據**：FR-005、FR-006、FR-008
- **選案**：候選 I29。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE49 期限與勝手交錯

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、B3/D2/D3 Store assessRooms(Clock)、B3 POST R/sync、D2 Store savedGame(roomId)、D2 Store moves(gameId)、D1/D3 Store members(roomId)
- **意圖**：期限與勝手交錯
- **前置條件**：Fixture「計時一手棋局」。已六手，B 可下致勝手且在線，A 接近到期，確保第 7 手適格的盤面與時鐘
- **輸入**：對照尚可行棋時先確認勝手，以及 A 到期、原盤未裁定時才由 B 送勝手。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：第一順序維持連四；到期順序之 DG 先取得 timeout、B 勝且盤仍六手，禁止以相同勝方掩蓋結果、棋步差異。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：到期後第 7 手仍保存為 connect_four，即使勝方相同
- **需求依據**：FR-005、FR-006、FR-010
- **選案**：候選 I30。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE50 兩個終局事件競合

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/leave、B3 POST R/sync、B3/D2/D3 Store assessRooms(Clock)、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：兩個終局事件競合
- **前置條件**：Fixture「計時一手棋局」。一方已暫離，對手仍具資格
- **輸入**：一軌在離線者到期前，由有效席先離開；另一軌到期先裁定，再由仍具資格席離開。公開請求（O 為該次操作 ID）：{"operationId": O}；帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：第一軌為認輸且原勝方維持；第二軌為逾時且原勝方維持，兩軌都沒有第二次裁定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：已保存的 timeout 在有效席離開後變成 resignation
- **需求依據**：FR-008、FR-010、FR-016
- **選案**：候選 I31。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U2-BE51 結果寫入中斷

- **類型**：TDD Slice
- **介面／seam**：B2 POST R/moves、B3 POST R/sync、B3 POST R/leave、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：結果寫入中斷
- **前置條件**：Fixture「計時一手棋局」。有待逾時裁定及一個適格命令，交易在可見提交前發生資料存取錯誤 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：發起命令；首讀結果、棋步、席位時間後清除故障並重試。公開請求（O 為該次操作 ID）：{"operationId": O, "gameId": G, "turnNumber": T, "columnNumber": J}，G 取該局，T 取該次手數，J 依本案；帶原憑證，無 request body；{"operationId": O}。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：目標命令資料存取失敗後，唯讀結果、棋步、有效席時間沒有部分更新；移除故障後按原時間評估並只提交一次終局。發訊分支見 US3。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：失敗後已有結果但棋步或在線時間只完成一部分
- **需求依據**：FR-010、FR-015、FR-016
- **選案**：候選 I35。待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U2-AJ01 斷線等待、原頁恢復與正好到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤、等待、原分頁；B2、B3
- **意圖**：斷線等待、原頁恢復與正好到期
- **前置條件**：環境「瀏覽器」，兩人小明、小華開局並由首手點欄 1，保留原分頁座位。
- **輸入**：
  1. 保留兩頁；停止小明分頁的網路同步，推進到小明上次確認後第 5 秒；小華持續在線。
  2. 小明在第 6 秒讓原頁重整並恢復連線。
  3. 兩頁各再同步一次，停止小明同步。小華保持在線，推進到小明最後確認後正好 30 秒。
- **觀測通道**：各步完成時讀兩頁畫面及適用的公開網路回應。
- **預期輸出**：
  1. 小華看到「等待重連」，原一手保留，欄停用。
  2. 原房與小明原座位、原盤、一手及原回合恢復，只有當前席可操作。
  3. 小華勝；小明原頁返回也讀到同一裁定，所有欄停用，原盤保留。
- **必須不變**：整段使用同一房及原身分，棋步一直是第 1 手欄 1。
- **預期 Red**：第 30 秒仍能恢復行棋，或兩頁顯示不同裁定。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### U2-FE01 對局中認輸

- **類型**：TDD Slice
- **介面／seam**：F3
- **意圖**：對局中認輸
- **前置條件**：環境「瀏覽器」。兩席在線、已下一手
- **輸入**：A 於畫面確認「離開將判為認輸」或直接用原憑證離開。
- **觀測通道**：使用者畫面。
- **預期輸出**：小明按「離開房間」並確認「離開將判為認輸」，小華看到「小華獲勝。小明已認輸」，原棋盤鎖定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：B 未獲勝，或 DG 仍為 in_progress
- **需求依據**：FR-008、US2-1
- **選案**：候選 T01。公開邊界保留本案角色與效果；其他候選維持原始清單。

### US3 在同一房間交換訊息

#### U3-BE01 等候房聊天

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D2 Store savedGame(roomId)
- **意圖**：等候房聊天
- **前置條件**：Fixture「雙席等候房」。雙席等候，尚未開局
- **輸入**：兩席各送一筆並讀取。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：依序保存兩筆，兩席可讀，尚未建立遊戲。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：等候房合法訊息無法讀回第一筆
- **需求依據**：FR-012、FR-015
- **選案**：候選 C02。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE02 暫停時聊天

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：暫停時聊天
- **前置條件**：Fixture「計時一手棋局」。一方暫離但兩席均未過期；現有一手，棋局 paused
- **輸入**：以在線席送合法訊息；另用未到期暫離席送同類合法新請求。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：訊息能保存，棋步原值，暫離席最後確認時間原值，未用訊息恢復棋局。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：發訊後暫離席 lastSeenAt 升至發訊時刻
- **需求依據**：FR-009、FR-010、FR-012
- **選案**：候選 C03。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE03 終局聊天

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D2 Store savedGame(roomId)、D2 Store moves(gameId)
- **意圖**：終局聊天
- **前置條件**：Fixture「七手終局」。已確定終局，原兩席仍具資格
- **輸入**：小明送合法訊息，小華讀取。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：新訊息可讀且按序，勝方、盤面與結果維持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：終局合法訊息被拒，或勝方被改寫
- **需求依據**：FR-012、FR-015、FR-016
- **選案**：候選 C04。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE04 同房外訪客讀

- **類型**：TDD Slice
- **介面／seam**：B4 GET R/messages
- **意圖**：同房外訪客讀
- **前置條件**：Fixture「有訊息房」。房已有一則，訪客持房碼與有效但無會籍的憑證
- **輸入**：小美 GET 目標房訊息。公開請求（O 為該次操作 ID）：帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：403 `ROOM_FORBIDDEN`，整份回應無房內訊息。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：訪客收到 200 與房內訊息
- **需求依據**：FR-013、SC-005、US3-2
- **選案**：候選 C05。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE05 同房外訪客寫

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：同房外訪客寫
- **前置條件**：Fixture「有訊息房」。同 C05
- **輸入**：小美送「你好」。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：403 `ROOM_FORBIDDEN`，有權席 HG 首讀仍只有原訊息。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：訪客送出後會員的 GET 多一筆
- **需求依據**：FR-013、SC-005、US3-2
- **選案**：候選 C06。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE06 過期席位讀寫與返回快照

- **類型**：TDD Slice
- **介面／seam**：B4 GET R/messages、B4 POST R/messages、B3 POST R/sync、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：過期席位讀寫與返回快照
- **前置條件**：Fixture「計時一手棋局」。A 過期，B 在線並有先前聊天；A 仍可用原身分請求裁定
- **輸入**：分別由 A 讀訊息、送合法文字及同步。公開請求（O 為該次操作 ID）：帶指定身分憑證，無 request body；{"operationId": O, "messageText": M}，M 依本案；帶原憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：A 不能使用聊天室或以操作續期；同步只授予當前等待或裁定的可見結果；B 仍可讀原訊息。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：逾時 A 可新增或直接列出訊息
- **需求依據**：FR-010、FR-013
- **選案**：候選 C07。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE07 空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：空白訊息
- **前置條件**：Fixture「有訊息房」。有權成員且已有兩則訊息
- **輸入**：送空字串、兩個空格，另送一個定位字元。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：拒絕空白或不合格式，非空純空白為 `MESSAGE_BLANK`；原順序不變，畫面保留草稿並提示。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：純空白變成新序號
- **需求依據**：FR-013、US3-2
- **選案**：候選 C08。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE08 超過 100 碼位

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：超過 100 碼位
- **前置條件**：Fixture「有訊息房」。同 C09，原訊息已存在
- **輸入**：送 101 個「好」；另送 100 個「好」加「😀」。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：`MESSAGE_TOO_LONG`，原序列和內容不變；畫面「訊息最多 100 字」且草稿保留。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：101 碼位獲分配序號
- **需求依據**：FR-013、US3-2
- **選案**：候選 C12。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE09 保留有效文字的空白

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：保留有效文字的空白
- **前置條件**：Fixture「有訊息房」。雙席可聊天
- **輸入**：送 ` 好 `。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：訊息包含兩側空格，原樣保存與讀回。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：讀得「好」，兩側空白消失
- **需求依據**：FR-012、FR-014
- **選案**：候選 C14。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE10 兩筆不同訊息競合

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D2 Store savedGame(roomId)、D2 Store moves(gameId)
- **意圖**：兩筆不同訊息競合
- **前置條件**：Fixture「有訊息房」。雙席已知上一序號，兩席有權
- **輸入**：兩席同時送「左」「右」；另測已確認的兩種送達順序。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：保存兩筆不同連續序號，兩頁以同一順序讀回，各自暱稱對應；棋步維持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：只讀到一筆，或兩則使用同一序號
- **需求依據**：FR-012、FR-015、FR-016
- **選案**：候選 C15。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE11 同文兩個新操作

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：同文兩個新操作
- **前置條件**：Fixture「有訊息房」。同房、同憑證
- **輸入**：用不同 UUID 依序送兩次「可以」。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：兩筆同文各有獨立序號。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：兩個新操作被錯誤合併成一筆
- **需求依據**：FR-012、FR-016
- **選案**：候選 C16。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE12 讀取不續期

- **類型**：TDD Slice
- **介面／seam**：B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：讀取不續期
- **前置條件**：Fixture「計時一手棋局」。已下一手，A 暫離但未逾期，仍有權讀訊息
- **輸入**：A 事先只讀 `GET R/messages`，先 DV 再走後續時間評估。公開請求（O 為該次操作 ID）：帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：能讀原列表，DG/DM 與 DV 的時間不變，到原期限照常裁定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：GET 後 A 的 lastSeenAt 變成讀取時刻
- **需求依據**：FR-010、FR-012
- **選案**：候選 C17。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE13 碼位最小長度

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：碼位最小長度
- **前置條件**：Fixture「有訊息房」。有權席；同 C09
- **輸入**：送「好」。送 99 個「好」。分別送 100 個「好」及 100 個「😀」。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：成功保存一碼位、原樣讀回；成功保存全部 99 碼位；均成功保存全部 100 碼位，後者能區分 Unicode 碼位與 UTF-16 單元。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：「好」被拒或遭截斷；99 個「好」被拒或遭截斷；100 個「😀」被拒或存回少於 100 個
- **需求依據**：FR-013
- **選案**：候選 C09、C10、C11。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE14 無憑證與房外權限

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：無憑證與房外權限
- **前置條件**：Fixture「有訊息房」。無憑證或無效憑證；另由持有效獨立憑證的小美只有房碼
- **輸入**：前者各送合法格式的建房、加入、準備、落子、同步、離開、訊息讀寫；後者送有目標房的受保護操作；如無目標棋局，用環境的不存在棋局 UUID，第 1 手欄 1。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：無憑證及無效憑證各讀、寫一次：401 UNAUTHORIZED；有效獨立憑證的小美無會籍，GET 與 POST 回 403 ROOM_FORBIDDEN，整份回應無房內訊息。有權會員首讀的原訊息不變。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：無憑證拿到 2xx，或小美受保護操作取得快照
- **需求依據**：FR-013、FR-016
- **選案**：候選 R18。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE15 同步先於玩家操作

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B4 POST R/messages、B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：同步先於玩家操作
- **前置條件**：Fixture「計時一手棋局」。一席暫離未到期；若測落子，發起席為當前席
- **輸入**：分別驗成功返回確認後操作，以及先操作、後由原席同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：B 先合法同步再發訊時可按同步結果續期，發訊本身不續期。B 先發訊時只新增訊息，首次 members 的最後在線原值。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：離開或發訊後未同步即出現在線時間更新，或暫停中的落子已保存
- **需求依據**：FR-010、FR-012
- **選案**：候選 T23。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE16 A 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：A 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，A 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。仍有資格的 A 可傳，HG 有一個新序號；DG 仍未裁定，DV 的 A 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：未收到預期新序號，或發訊本身把暫離席時間更新
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X04。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE17 B 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：B 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。29.999999 秒，B 在線
- **輸入**：29.999999 秒，B 在線，B 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 可傳，HG 有一個新序號；DG 無終局，DV 的 A、B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：未收到預期新序號，或發訊本身把暫離席時間更新
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X08。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE18 A 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：A 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線；30.000001 秒，B 在線，尚無裁定
- **輸入**：恰好 30 秒，B 在線，A 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。30.000001 秒，B 在線，尚無裁定，A 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒，HG 保持原列表；DG 已保存 timeout、B 勝，DV 的 A 不續期；遭拒、無新增訊息，DG 已保存 timeout、B 勝，A 未續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X12、X36。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE19 B 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：B 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 在線
- **輸入**：恰好 30 秒，B 在線，B 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 仍具終局聊天資格，可新增一筆；DG 已保存 timeout、B 勝，DV 的 A、B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X16。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE20 A 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：A 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，A 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。A 遭拒，HG 原列表維持；應等待 B，DG 無勝方，A 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：仍應等待時錯誤保存勝方，或逾期的 A 被續期
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X20。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE21 B 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：B 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。恰好 30 秒，B 暫離未到期
- **輸入**：恰好 30 秒，B 暫離未到期，B 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後先 savedGame、members；在有權席存在的資料點，用該席 GET R/messages 核對一次，無其他同步。B 暫離未逾期時仍可讀。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 200。B 仍具資格，可新增一筆；DG 無勝方且仍應等待，DV 的 B 不續期。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：未收到預期新序號，或發訊本身把暫離席時間更新
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X24。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE22 A 或 B 各自重建 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：A 或 B 各自重建 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。兩席恰好 30 秒
- **輸入**：兩席恰好 30 秒，A 或 B 各自重建 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後，先 savedGame、members；雙席均已逾期時沒有合格身分可用 GET 取證保存訊息。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。發起者遭拒；首讀 savedGame 為 void 且無勝方，members 顯示兩席均無續期。原訊息不得新增；雙席均逾期，無公開唯讀訊息來源可驗其保存內容，見風險。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X28。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE23 B 發訊時維持契約所定結果

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、B4 GET R/messages
- **意圖**：B 發訊時維持契約所定結果
- **前置條件**：Fixture「計時一手棋局」；已有原訊息「你好」。原棋局已下第 1 手欄 1，發起落子的席位是次手。依本案時間把 B 固定在 26、10 或 0 秒；A 為 0 秒。兩席發起的資料各重建，40 秒分支先在 30 秒安排可確認的等待，兩者之間不接受其他玩家命令。。40 秒，B 正好達自己的 30 秒且 A 已過期
- **輸入**：40 秒，B 正好達自己的 30 秒且 A 已過期，B 發訊；本次落子為該局第 2 手欄 3，發訊文字為「到期前後」，依所選端點送出。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：HTTP 回應後，先 savedGame、members；雙席均已逾期時沒有合格身分可用 GET 取證保存訊息。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：合約回應 403 RECONNECT_EXPIRED。發起者遭拒；首讀 savedGame 為 void 且無勝方，members 顯示兩席均無續期。原訊息不得新增；雙席均逾期，無公開唯讀訊息來源可驗其保存內容，見風險。
- **必須不變**：原有棋步與位置；未成功離開的有效席位；沒有發生合格同步的席位 lastSeenAt。只有仍有資格且收到成功發訊才允許追加訊息。
- **預期 Red**：裁定應提交但首讀仍是 in_progress，或已保存的結果及勝方與本案期望不同
- **需求依據**：FR-010、FR-016、US2-4
- **選案**：候選 X32。先比較目標回應與唯讀保存結果，保留 HTTP 的真憑證與合約效果。背景定時評估仍可能先提交；本案不據此把提交歸因給 HTTP。

#### U3-BE24 發訊／首次與順序重送

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：發訊／首次與順序重送
- **前置條件**：Fixture「有訊息房」。小明仍具會籍，聊天室已有一筆
- **輸入**：小明送「確認」；先確認首次回應，再原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送新增第二個「確認」序號
- **需求依據**：FR-016、FR-012、FR-015
- **選案**：候選 I16。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE25 發訊／重疊重送

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：發訊／重疊重送
- **前置條件**：Fixture「有訊息房」。小明仍具會籍，聊天室已有一筆
- **輸入**：小明送「確認」；原請求尚在途時，以相同憑證、UUID 與內容再發一次。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送新增第二個「確認」序號
- **需求依據**：FR-016、FR-012、FR-015
- **選案**：候選 I17。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE26 發訊／提交後回應遺失

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：發訊／提交後回應遺失
- **前置條件**：Fixture「有訊息房」。小明仍具會籍，聊天室已有一筆 首次提交必須由唯讀結果或可辨識的成功回應證明，首次回應在客戶端收到前截斷。
- **輸入**：小明送「確認」；首次確已提交但客戶未收到回應時原樣重送。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：重送沿用原 HTTP 狀態及原收據，同一原訊息序號與內容，房內只增加一筆。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送新增第二個「確認」序號，即使已獨立確認首次提交
- **需求依據**：FR-016、FR-012、FR-015
- **選案**：候選 I18。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE27 操作 ID 相同改輸入

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：操作 ID 相同改輸入
- **前置條件**：Fixture「有訊息房」。同一憑證已有原收據
- **輸入**：原 UUID 分別改暱稱、改合法落子欄、改訊息；重疊與先提交均保留。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：改文字的同 ID 請求回 409 OPERATION_CONFLICT，原內容、順序與筆數維持。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二份不同輸入寫入成功
- **需求依據**：FR-016
- **選案**：候選 I23。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE28 操作 ID 相同改動作

- **類型**：TDD Slice
- **介面／seam**：B1 POST R/ready、B4 POST R/messages、B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store savedGame(roomId)
- **意圖**：操作 ID 相同改動作
- **前置條件**：Fixture「雙席等候房」。同一原身分可準備及聊天
- **輸入**：同 UUID 先準備再發訊；另測先發訊再準備，再考慮重疊。公開請求（O 為該次操作 ID）：{"operationId": O}；{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：只可提交一種效果，另一請求 `OPERATION_CONFLICT`；無敗方寫入。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：同一 UUID 同時保存 ready 及訊息
- **需求依據**：FR-016
- **選案**：候選 I24。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE29 同 UUID 不同憑證

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：同 UUID 不同憑證
- **前置條件**：Fixture「有訊息房」。雙席均可準備或發訊
- **輸入**：各自用相同 UUID 執行同類合法操作。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：不同席用同 UUID 分別送「左」「右」，兩筆皆保存且序號不同。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：第二個憑證合法使用同 UUID 卻回 OPERATION_CONFLICT
- **需求依據**：FR-016
- **選案**：候選 I27。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE30 到期前舊成功重送遇到期限

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)
- **意圖**：到期前舊成功重送遇到期限
- **前置條件**：Fixture「計時一手棋局」。A 已成功落子或發訊後停止同步，至 A 過期、B 在線，尚未評估
- **輸入**：A 原樣重送那筆成功操作。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。 建立前提後關閉非目標玩家與輪詢；目標請求回應後先讀本案指定唯讀邊界，再恢復其他請求。
- **預期輸出**：逾期的 A 重送原成功發訊不增加筆數，保留原收據。由合格 B 讀列表，首次 savedGame 為 timeout、B 勝，A 未續期。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：重送另寫一手／一則，或首次保存讀到 in_progress
- **需求依據**：FR-010、FR-016
- **選案**：候選 I28。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE31 聊天與收據或 revision 未共同提交

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages
- **意圖**：聊天與收據或 revision 未共同提交
- **前置條件**：Fixture「有訊息房」。原聊天室存在，合法新發訊交易中斷 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：使提交前中斷，有權席先 HG，再以同 UUID 重試。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：無半筆訊息、沒有孤立已確認收據，重試後只增加一個序號；有快照可查時與版本所代表的可見狀態一致。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：提交前確認失敗卻已讀到新訊息
- **需求依據**：FR-004、FR-012、FR-015
- **選案**：候選 I34。待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U3-BE32 結果寫入中斷

- **類型**：TDD Slice
- **介面／seam**：B4 POST R/messages、B4 GET R/messages、D2 Store savedGame(roomId)、D1/D3 Store members(roomId)、D2 Store moves(gameId)
- **意圖**：結果寫入中斷
- **前置條件**：Fixture「計時一手棋局」。有待逾時裁定及一個適格命令，交易在可見提交前發生資料存取錯誤 可辨認的資料存取中斷點是執行此案例的必要條件，目前僅有設計依據。
- **輸入**：發起命令；首讀結果、棋步、席位時間後清除故障並重試。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：交易故障後首次讀得原棋步、時間、訊息，尚無部分裁定；可安全重評後才保存應有唯一裁定。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：失敗後已有結果但棋步或在線時間只完成一部分
- **需求依據**：FR-010、FR-015、FR-016
- **選案**：候選 I35。待有可控制的故障點，保留條件式規劃與風險；未作現有涵蓋。

#### U3-BE33 期限內重啟服務

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：期限內重啟服務
- **前置條件**：Fixture「有訊息房」，採對局變體。一手已確認，兩席有聊天且知道自己憑證，同一 MySQL
- **輸入**：停 HTTP，時間仍在期限內再啟 HTTP，由原頁同步。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：同庫停止與重開 HTTP，兩席仍在原期限內。重開後先讀 members 確認 lastSeenAt 未被延後，再同步及讀訊息。原座位、棋步、手數與訊息順序一致。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：同庫重啟後第一手或已確認訊息消失
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3
- **選案**：候選 T11。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-BE34 保留已承諾資料

- **類型**：TDD Slice
- **介面／seam**：B3 POST R/sync、B4 GET R/messages、D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)
- **意圖**：保留已承諾資料
- **前置條件**：Fixture「有訊息房」，對局變體完成七手並已保存勝負。同一房有兩席、合法棋步、已確定終局和先前訊息
- **輸入**：獨立來源首次讀回後，同一 MySQL 停啟 HTTP 由有權原分頁再讀。公開請求（O 為該次操作 ID）：帶原憑證，無 request body；帶指定身分憑證，無 request body。
- **觀測通道**：目標 HTTP 回應。首次取證接續 D1/D3 Store members(roomId)、D2 Store moves(gameId)、D2 Store savedGame(roomId)、B4 GET R/messages，晚於該首次讀取才做同步或下一次寫入。
- **預期輸出**：同庫重啟後，各有權原頁的房碼和座位原值；savedGame、moves 與 GET messages 分別讀回原結果、勝方、全部有序棋步和原訊息序號、作者、內容。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：同庫重啟後改變座位、勝方、棋步或訊息序號
- **需求依據**：FR-015、SC-004
- **選案**：候選 C18。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-AJ01 原頁重整保留兩席訊息並限制房外讀寫

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與原頁；B3、B4
- **意圖**：原頁重整保留兩席訊息並限制房外讀寫
- **前置條件**：環境「瀏覽器」，小明、小華用各自頁面建房、準備，小明首手欄 1。小美第三個獨立頁無該房會籍。
- **輸入**：
  1. 小明在聊天室輸入「你好」並傳送。
  2. 小華輸入「換你了」並傳送。
  3. 在重連期限內重整小華原頁。
  4. 小美持房碼，不加入，從該頁驗讀寫限制並以小美憑證送 GET 和 POST，發送文字為「你好」。
- **觀測通道**：各步完成時讀兩頁畫面及適用的公開網路回應。
- **預期輸出**：
  1. 兩席均看到第一則「小明」「你好」。
  2. 兩席同序看到「小明」「你好」，再看到「小華」「換你了」。
  3. 小華回原房、原席，兩筆順序、作者、文字與重整前相同，原一手和回合相同。
  4. 小美看到 0 則房內訊息，兩種 HTTP 操作為 403 ROOM_FORBIDDEN；原席清單仍恰兩筆。
- **必須不變**：原棋盤、已確認手數與回合不因發訊或重整而改變。
- **預期 Red**：重整後訊息少一筆或小美從 HTTP 回應讀到房內訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US2-3、US3-1、US3-2
- **選案**：候選 C01、T10。C01 與 T10 是同一次同房同人原頁重整，旅程保留聊天、回合與房外讀寫斷言。

#### U3-FE01 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4、B4 POST R/messages、B4 GET R/messages
- **意圖**：純文字顯示
- **前置條件**：環境「瀏覽器」。雙席可聊天
- **輸入**：送 `<b>將軍</b>`。公開請求（O 為該次操作 ID）：{"operationId": O, "messageText": M}，M 依本案；帶指定身分憑證，無 request body。
- **觀測通道**：使用者畫面。
- **預期輸出**：小華看完整文字「<b>將軍</b>」，頁面沒有用粗體元素取代該段，且 HTTP GET 讀得同一原文字串。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：小華只看到粗體「將軍」
- **需求依據**：FR-014、US3-3
- **選案**：候選 C13。公開邊界保留本案角色與效果；其他候選維持原始清單。

#### U3-FE02 空白訊息

- **類型**：TDD Slice
- **介面／seam**：F4
- **意圖**：空白訊息
- **前置條件**：環境「瀏覽器」。有權成員且已有兩則訊息；同 C09，原訊息已存在
- **輸入**：送空字串、兩個空格，另送一個定位字元。送 101 個「好」；另送 100 個「好」加「😀」。
- **觀測通道**：使用者畫面。
- **預期輸出**：兩個空格顯示「請輸入訊息」；101 個「好」顯示「訊息最多 100 字」。兩次都保留該次草稿與原清單。
- **必須不變**：無額外項目，既存狀態的比對見預期輸出。
- **預期 Red**：純空白變成新序號；101 碼位獲分配序號
- **需求依據**：FR-013、US3-2
- **選案**：候選 C08、C12。公開邊界保留本案角色與效果；其他候選維持原始清單。

## NFR 涵蓋

| NFR | 案例 | 門檻與執行時機 |
| --- | --- | --- |
| NFR-001、SC-002 | U1-FE10 | US1 雙頁旅程完成後，在本機無額外網路延遲的兩個前景分頁，各執行一次空盤第 1 手並量測對手接收；從操作成功確認至對手看見棋步及新回合 ≤ 2 秒。規格為單次結果的絕對門檻，使用 TDD Slice。 |

## 需求涵蓋

| 需求／情境 | 案例 |
| --- | --- |
| FR-001 | U1-DB01、U1-BE01、U1-BE02、U1-BE32、U1-BE33、U1-BE34、U1-BE35、U1-BE36、U1-BE37、U1-BE50、U1-AJ01、U1-FE02、U1-BE55 |
| FR-002 | U1-DB01、U1-BE02、U1-BE03、U1-BE04、U1-BE05、U1-BE06、U1-BE11、U1-BE29、U1-BE35、U1-BE36、U1-BE37、U1-BE44、U1-BE52、U1-FE01、U1-FE02、U1-BE55 |
| FR-003 | U1-BE07、U1-BE08、U1-BE09、U1-BE10、U1-BE13、U1-BE15、U1-BE21、U1-BE38、U1-BE39、U1-BE40、U1-BE54、U1-AJ01、U2-BE05 |
| FR-004 | U1-BE14、U1-BE18、U1-BE46、U1-AJ01、U1-FE04、U1-FE05、U1-FE06、U3-BE31 |
| FR-005 | U1-DB02、U1-BE14、U1-BE16、U1-BE17、U1-BE18、U1-BE19、U1-BE20、U1-BE21、U1-BE28、U1-BE30、U1-BE41、U1-BE42、U1-BE43、U1-BE45、U1-BE53、U2-BE48、U2-BE49 |
| FR-006 | U1-BE22、U1-BE23、U1-BE24、U1-BE25、U1-BE26、U1-BE27、U1-BE28、U1-AJ01、U2-BE18、U2-BE48、U2-BE49 |
| FR-007 | U1-BE11、U1-BE12、U1-BE13、U1-BE44、U1-BE47、U1-BE52、U1-FE03、U2-BE05、U2-BE44、U2-BE45、U2-BE46 |
| FR-008 | U1-BE47、U2-BE02、U2-BE03、U2-BE04、U2-BE05、U2-BE44、U2-BE45、U2-BE46、U2-BE48、U2-BE50、U2-FE01 |
| FR-009 | U2-BE01、U2-BE03、U2-BE06、U2-BE07、U2-BE08、U2-BE09、U2-BE15、U2-BE19、U2-AJ01、U3-BE02 |
| FR-010 | U2-DB01、U2-DB02、U2-BE03、U2-BE04、U2-BE07、U2-BE08、U2-BE09、U2-BE10、U2-BE12、U2-BE13、U2-BE14、U2-BE15、U2-BE16、U2-BE17、U2-BE18、U2-BE19、U2-BE20、U2-BE21、U2-BE22、U2-BE23、U2-BE24、U2-BE25、U2-BE26、U2-BE27、U2-BE28、U2-BE29、U2-BE30、U2-BE31、U2-BE32、U2-BE33、U2-BE34、U2-BE35、U2-BE36、U2-BE37、U2-BE38、U2-BE39、U2-BE40、U2-BE41、U2-BE42、U2-BE43、U2-BE47、U2-BE49、U2-BE50、U2-BE51、U2-AJ01、U3-BE02、U3-BE06、U3-BE12、U3-BE15、U3-BE16、U3-BE17、U3-BE18、U3-BE19、U3-BE20、U3-BE21、U3-BE22、U3-BE23、U3-BE30、U3-BE32、U3-BE33 |
| FR-011 | U1-BE29、U1-BE31、U2-BE07、U2-BE10、U2-BE11、U2-AJ01、U3-BE33、U3-AJ01 |
| FR-012 | U3-BE01、U3-BE02、U3-BE03、U3-BE09、U3-BE10、U3-BE11、U3-BE12、U3-BE15、U3-BE24、U3-BE25、U3-BE26、U3-BE31、U3-AJ01 |
| FR-013 | U2-BE11、U3-BE04、U3-BE05、U3-BE06、U3-BE07、U3-BE08、U3-BE13、U3-BE14、U3-AJ01、U3-FE02 |
| FR-014 | U3-BE09、U3-FE01 |
| FR-015 | U1-DB01、U1-DB02、U1-BE01、U1-BE32、U1-BE33、U1-BE34、U1-BE46、U1-BE53、U1-BE54、U2-DB01、U2-DB02、U2-BE10、U2-BE17、U2-BE51、U3-BE01、U3-BE03、U3-BE10、U3-BE24、U3-BE25、U3-BE26、U3-BE31、U3-BE32、U3-BE33、U3-BE34、U3-AJ01 |
| FR-016 | U1-BE01、U1-BE05、U1-BE06、U1-BE10、U1-BE13、U1-BE15、U1-BE20、U1-BE28、U1-BE29、U1-BE30、U1-BE31、U1-BE32、U1-BE33、U1-BE34、U1-BE35、U1-BE36、U1-BE37、U1-BE38、U1-BE39、U1-BE40、U1-BE41、U1-BE42、U1-BE43、U1-BE44、U1-BE45、U1-BE46、U1-BE47、U1-BE48、U1-BE49、U1-BE50、U1-BE51、U1-BE52、U1-BE53、U1-BE54、U1-FE05、U1-FE06、U2-DB01、U2-DB02、U2-BE04、U2-BE11、U2-BE12、U2-BE17、U2-BE18、U2-BE19、U2-BE20、U2-BE21、U2-BE22、U2-BE23、U2-BE24、U2-BE25、U2-BE26、U2-BE27、U2-BE28、U2-BE29、U2-BE30、U2-BE31、U2-BE32、U2-BE33、U2-BE34、U2-BE35、U2-BE36、U2-BE37、U2-BE38、U2-BE39、U2-BE40、U2-BE41、U2-BE42、U2-BE43、U2-BE44、U2-BE45、U2-BE46、U2-BE47、U2-BE50、U2-BE51、U3-BE03、U3-BE10、U3-BE11、U3-BE14、U3-BE16、U3-BE17、U3-BE18、U3-BE19、U3-BE20、U3-BE21、U3-BE22、U3-BE23、U3-BE24、U3-BE25、U3-BE26、U3-BE27、U3-BE28、U3-BE29、U3-BE30、U3-BE32 |
| FR-017 | U1-FE07、U1-FE08 |
| FR-018 | U1-FE09 |
| NFR-001 | U1-FE10 |
| SC-001 | U1-AJ01 |
| SC-002 | U1-FE10 |
| SC-003 | U1-BE30、U1-BE41、U1-BE42、U1-BE43、U1-BE53 |
| SC-004 | U2-BE07、U3-BE33、U3-BE34、U3-AJ01 |
| SC-005 | U3-BE04、U3-BE05、U3-AJ01 |
| US1-1 | U1-BE01、U1-BE02、U1-AJ01 |
| US1-2 | U1-BE03、U1-BE04、U1-BE06、U1-FE01 |
| US1-3 | U1-BE07、U1-BE08、U1-BE09、U1-AJ01 |
| US1-4 | U1-BE14、U1-AJ01、U1-FE04、U1-FE10 |
| US1-5 | U1-BE16、U1-BE17、U1-BE18、U1-BE19、U1-BE28 |
| US1-6 | U1-BE22、U1-BE23、U1-BE24、U1-BE25、U1-BE26、U1-BE27、U1-AJ01 |
| US1-7 | U1-BE11、U1-BE12、U1-FE03 |
| US1-8 | U1-FE07、U1-FE08、U1-FE09 |
| US2-1 | U2-BE02、U2-FE01 |
| US2-2 | U2-BE01、U2-BE06、U2-AJ01 |
| US2-3 | U2-BE07、U2-BE11、U2-AJ01、U3-BE33、U3-AJ01 |
| US2-4 | U2-BE12、U2-BE13、U2-BE14、U2-BE20、U2-BE21、U2-BE22、U2-BE23、U2-BE24、U2-BE25、U2-BE26、U2-BE27、U2-BE28、U2-BE29、U2-BE30、U2-BE31、U2-BE32、U2-BE33、U2-BE34、U2-BE35、U2-BE36、U2-BE37、U2-BE38、U2-BE39、U2-BE40、U2-BE41、U2-BE42、U2-BE43、U2-AJ01、U3-BE16、U3-BE17、U3-BE18、U3-BE19、U3-BE20、U3-BE21、U3-BE22、U3-BE23 |
| US3-1 | U3-AJ01 |
| US3-2 | U3-BE04、U3-BE05、U3-BE07、U3-BE08、U3-AJ01、U3-FE02 |
| US3-3 | U3-FE01 |

FR-017、FR-018、NFR-001、SC-002 由前端組直接觀察，後端無畫面、可用控制或端到端延遲。FR-016 的收據交易、憑證和競態，以後端與資料組保護；瀏覽器旅程提供操作接線及可見結果，不用來判定取得交易鎖的先後。跨故事情境 1 由 U3-BE34 保存恢復，情境 2 由拒絕、重送和於同一前提下的競合案例共同保護。

## 風險與未涵蓋

- 所列測試是待執行的設計。參考後端只有宣告、部分 SELECT 實作及排程與測試環境摘錄，缺完整應用與 UI 雛形。新公開方法的真實接線、Flyway 獨立遷移、各元件是否吃測試時鐘及第二首手注入，須靠同一工作區的實作與測試環境核實。舊 Service 快照的 roomCode、缺少 canAct 與聊天收據欄位等差異，以最新 OpenAPI 的公開欄位為準。
- HTTP 使用原憑證，選已知公開唯讀 Store 為首次保存取證。各 X 保留回應、落子／離開／發訊副作用或無副作用、在線續期及已保存結果。時間跨門檻時，排程、其他玩家命令、前景同步或重啟排程仍可能先裁定，造成看似正確。缺少可證的隔離開關、鎖與事件順序控制或寫入來源。HTTP 首次讀得正確終局只支持「回應後可讀到已保存結果」，單獨不足以歸因目標命令或證明進到該命令前尚未裁定。G 或 DA 都不能代替這項 HTTP 證據。
- 對 HP／HS／HL，原 Service 入口保留 authorization，仍缺可獨立組裝及提交的證據。Store 的 play、sync、leave 接 tokenHash 及時間，可以隔離背景程序；需要可確認的同一原席、同一資格、提交與拒絕效果才可作歸因測試。明確支持的候選用途為直接 assessRooms 驗定時評估之提交，各自不替代 HTTP／UI 案例。HM 無相應的 Java 公開寫入入口證據，HG 只能讀訊息，不能做替代命令。
- T17、T19、X17–X24 在等待中的停止落子、無勝方、時間及同步快照可觀測。沒有唯讀的已保存 room.status，savedGame 無法單獨判定 paused 已寫入。X28、X32 找不到雙席均逾期後仍可合法唯讀訊息的方法；保留拒絕、作廢與未續期的可見斷言，無法證明訊息列表沒有隱性更改。無公開唯讀 revision 或收據清單，仍由請求回應和可用的資料保存觀測驗證各命令。
- 重疊請求核對唯一結果；串行版本以第一個回應及首次唯讀取證完成後再操作。只同時送出無法證明誰先持房鎖。I03／06／09／12／15／18 的遺失回應案，要先由公開可見事實確認提交，再確認客戶端未收到；若沒有相應觀測能力，只可驗重送，不得把斷線等同已提交。跨房建房失敗的孤立未知房記錄，沒有公開的全房查詢可直接取證。
- T21、I33–I36 的故障點、回滾及重試寫成條件式案例，以觀測不到部分提交為目標。缺故障注入與實際交易證據時，不宣稱已涵蓋精確中斷點。I34 只從公開訊息證據驗筆數、順序與重送；孤立 revision 的變化缺唯讀來源。先以唯讀擷取，避免重試或排程補救掩蓋原始結果。
- G17／G18 以可排序的 HTTP 回應與真畫面規劃測試，目前沒有已公開的前端狀態模組。FR-017 只按已有的畫面契約驗選單、棋步與回合。錯誤提示及資源競合的多個合理結果依合約驗業務效果；來源未定的精確字串、同時競合勝方必須視第一個可證提交而定。

## 候選選案對照

以下對照涵蓋原候選每一列。合併僅記於 merges.md。候選的其他公開邊界仍可由來源對照；本步保留上述選用與能力限制。

| 原候選 | 保留案例 |
| --- | --- |
| R01 | U1-BE01 |
| R02 | U1-BE02 |
| R03 | U1-BE03、U1-FE01 |
| R04 | U1-BE04、U1-FE01 |
| R05 | U1-BE11 |
| R06 | U1-BE29 |
| R07 | U1-BE05 |
| R08 | U1-BE06 |
| R09 | U1-BE07 |
| R10 | U1-BE08 |
| R11 | U1-BE09 |
| R12 | U1-BE10 |
| R13 | U1-BE15 |
| R14 | U1-BE12、U1-FE03 |
| R15 | U2-BE05 |
| R16 | U1-BE13 |
| R17 | U1-FE02、U1-BE55 |
| R18 | U1-BE31、U3-BE14 |
| G01 | U1-AJ01 |
| G02 | U1-BE14 |
| G03 | U1-BE16 |
| G04 | U1-BE17 |
| G05 | U1-BE18 |
| G06 | U1-BE19 |
| G07 | U1-BE20 |
| G08 | U1-BE21 |
| G09 | U1-BE28 |
| G10 | U1-BE30 |
| G11 | U1-BE22 |
| G12 | U1-BE23 |
| G13 | U1-BE24 |
| G14 | U1-BE25 |
| G15 | U1-BE26 |
| G16 | U1-BE27 |
| G17 | U1-FE04 |
| G18 | U1-FE05 |
| G19 | U1-FE06 |
| G20 | U1-FE10 |
| G21 | U1-FE07 |
| G22 | U1-FE08 |
| G23 | U1-FE09 |
| T01 | U2-BE02、U2-FE01 |
| T02 | U2-BE03 |
| T03 | U2-BE04 |
| T04 | U2-BE01 |
| T05 | U2-BE06 |
| T06 | U2-BE06 |
| T07 | U2-BE07 |
| T08 | U2-BE08 |
| T09 | U2-BE09 |
| T10 | U3-AJ01 |
| T11 | U3-BE33 |
| T12 | U2-BE10 |
| T13 | U2-BE11 |
| T14 | U2-BE12 |
| T15 | U2-BE13 |
| T16 | U2-BE14 |
| T17 | U2-BE15 |
| T18 | U2-DB01 |
| T19 | U2-BE16 |
| T20 | U2-DB02 |
| T21 | U2-BE17 |
| T22 | U2-BE18 |
| T23 | U2-BE19、U3-BE15 |
| X01 | U2-BE20 |
| X02 | U2-BE21 |
| X03 | U2-BE22 |
| X04 | U3-BE16 |
| X05 | U2-BE23 |
| X06 | U2-BE24 |
| X07 | U2-BE25 |
| X08 | U3-BE17 |
| X09 | U2-BE26 |
| X10 | U2-BE27 |
| X11 | U2-BE28 |
| X12 | U3-BE18 |
| X13 | U2-BE29 |
| X14 | U2-BE30 |
| X15 | U2-BE31 |
| X16 | U3-BE19 |
| X17 | U2-BE32 |
| X18 | U2-BE33 |
| X19 | U2-BE34 |
| X20 | U3-BE20 |
| X21 | U2-BE35 |
| X22 | U2-BE36 |
| X23 | U2-BE37 |
| X24 | U3-BE21 |
| X25 | U2-BE38 |
| X26 | U2-BE39 |
| X27 | U2-BE40 |
| X28 | U3-BE22 |
| X29 | U2-BE41 |
| X30 | U2-BE42 |
| X31 | U2-BE43 |
| X32 | U3-BE23 |
| X33 | U2-BE26 |
| X34 | U2-BE27 |
| X35 | U2-BE28 |
| X36 | U3-BE18 |
| C01 | U3-AJ01 |
| C02 | U3-BE01 |
| C03 | U3-BE02 |
| C04 | U3-BE03 |
| C05 | U3-BE04 |
| C06 | U3-BE05 |
| C07 | U3-BE06 |
| C08 | U3-BE07、U3-FE02 |
| C09 | U3-BE13 |
| C10 | U3-BE13 |
| C11 | U3-BE13 |
| C12 | U3-BE08、U3-FE02 |
| C13 | U3-FE01 |
| C14 | U3-BE09 |
| C15 | U3-BE10 |
| C16 | U3-BE11 |
| C17 | U3-BE12 |
| C18 | U3-BE34 |
| I01 | U1-BE32 |
| I02 | U1-BE33 |
| I03 | U1-BE34 |
| I04 | U1-BE35 |
| I05 | U1-BE36 |
| I06 | U1-BE37 |
| I07 | U1-BE38 |
| I08 | U1-BE39 |
| I09 | U1-BE40 |
| I10 | U1-BE41 |
| I11 | U1-BE42 |
| I12 | U1-BE43 |
| I13 | U2-BE44 |
| I14 | U2-BE45 |
| I15 | U2-BE46 |
| I16 | U3-BE24 |
| I17 | U3-BE25 |
| I18 | U3-BE26 |
| I19 | U1-BE44 |
| I20 | U1-BE45 |
| I21 | U1-BE46 |
| I22 | U1-BE47 |
| I23 | U1-BE48、U3-BE27 |
| I24 | U3-BE28 |
| I25 | U1-BE49 |
| I26 | U1-BE50 |
| I27 | U1-BE51、U3-BE29 |
| I28 | U2-BE47、U3-BE30 |
| I29 | U2-BE48 |
| I30 | U2-BE49 |
| I31 | U2-BE50 |
| I32 | U1-BE52 |
| I33 | U1-BE53 |
| I34 | U3-BE31 |
| I35 | U2-BE51、U3-BE32 |
| I36 | U1-BE54 |
