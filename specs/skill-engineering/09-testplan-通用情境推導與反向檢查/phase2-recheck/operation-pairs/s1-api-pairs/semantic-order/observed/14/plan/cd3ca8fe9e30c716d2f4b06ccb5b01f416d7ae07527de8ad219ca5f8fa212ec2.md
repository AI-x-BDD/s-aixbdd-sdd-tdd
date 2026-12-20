# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[規格](spec.md)、[介面盤點](plan.md#系統介面盤點)、[技術研究](research.md)、[技術堆疊](techstack.md)、[REST 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[畫面規劃](ui/plan.md)。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。皆列於 spec.md 的 Out of Scope。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、入座及開局入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已落一手的對局驗證恢復與裁定 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用既有遊戲及原座位恢復驗證聊天順序與盤面不變 |

- 共用前置條件由公開入口建立。瀏覽器案例使用既有後端行為。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4 | US1 | 瀏覽器介面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 瀏覽器介面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 瀏覽器介面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 瀏覽器介面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom；data/data-model.dbml online_room_presence | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US2、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml online_games、online_moves | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml online_room_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml online_messages | US2、US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test，使用隔離的 Testcontainers MySQL 8.4，驗證公開資料存取及 HTTP。 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器介面測試 | F1、F2、F3、F4 | Playwright Chromium，獨立分頁身分，連接獨立後端與 MySQL。 | `npm --prefix connect-four/frontend run test:e2e` |

命令取自 research.md §1、§4。HTTP 欄位依目前的 REST 合約。參考 Java 摘錄只作為公開入口與觀測能力的依據。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`members(roomId)` | D1、D3 | 席位、身分與最後在線時間保存錯誤；`members` 是唯讀。 | HTTP Bearer 的接線。 |
| `OnlineRoomStore.createGame`、`addMove`、`moves(gameId)`、`savedGame(roomId)` | D2 | 棋步、結果持久化；`moves`、`savedGame` 是唯讀。 | HTTP 的授權、輪次及錯誤格式。 |
| `OnlineRoomStore.play`、`leave`、`sync` | D1、D2、D3 | 以原席位憑證雜湊走房交易，無 HTTP 應用時可分辨是哪個命令保存結果。 | HTTP 驗證、錯誤映射、路由接線和瀏覽器畫面。交易及授權效果須由案例驗證。 |
| `OnlineRoomStore.assessRooms(Clock)` | B3、D2、D3 | 單獨推進逾時判定並確認保存。 | 排程在應用內的啟用與相位。 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 入房、席位排他和重送、準備開局。 | 個別頁面的視覺與操作。 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | HTTP 授權、落子規則及收據，拒絕和已保存的棋步。 | HTTP 執行期間由哪個寫入者提交逾時結果，見風險。 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 續局、離房和裁定的公開契約。同步也可能續期和裁定。 | 把 sync 當首次讀取時，無法分辨其他命令之前是否已保存裁定。 |
| 同房 `POST /api/online/rooms/{roomId}/messages` 與 `GET /api/online/rooms/{roomId}/messages` | B4、D4 | 發送、收據、保存順序、房外隔離。合約證實 GET 不更新最後在線或棋局。 | 排程開啟時發送本身是否保存逾時裁定。研究未列出同效的獨立訊息寫入入口。 |
| 兩頁從模式選單建房及對局 | F1、F2 | 同房、準備、合法欄可用、雙頁棋盤與結果、樣式及回應晚到。 | 真資料庫的競爭重試和完整授權組合。 |
| 原分頁斷線與返回、確認離開 | F3 | 保留盤面、回原座位、鎖盤和結果提示。 | 排程與命令各自的交易歸因。 |
| 房內傳送與原分頁重整 | F4 | 雙方顯示一致順序、文字節點與房外提示。 | 資料庫如何配置序號。 |

上述 Java 入口以 research.md §3–4 及公開宣告為依據，均待實作後使用。逾時決定依 REST 合約全域 §info.description、三個 B3／B2／B4 命令及 FR-010。下方案例只在對應操作有能力證據時，採用隔離層來查證寫入來源。

## 測試資料與環境

### 環境

- **資料庫**：每案使用新建的隔離 MySQL 8.4 測試庫並完成遷移。重啟案例保留同一測試庫，舊 HTTP 實例完全停止後啟動新實例。儲存層測試獨立連接該庫，不啟動 HTTP、定時評估或前景輪詢。只有明列為輸入的 `assessRooms` 會在儲存層案例執行。依 research.md §3–4。
- **時間**：規則案例將時計起點設為 2026-12-13T00:00:00Z，下文 t=秒數；每次推進以 `members(roomId)` 的最後在線為前提證據。未到測試時點期間，只讓指定成員在列出的時間確認在線。HTTP 整合使用注入 Clock 的已規劃環境，但沒有已證實的排程控制。不得以時間凍結、固定睡眠、少於排程間隔或反覆重試來認定沒有競爭寫入。
- **先手**：依 research.md §4 控制抽籤採兩種輸出，通常固定為小明。第一手由已確認開局的 `firstMemberId` 認定。
- **瀏覽器**：雙頁各自使用獨立 Chromium BrowserContext，開啟測試服務 5194/8194。時間量測案例保持兩頁同時前景且無額外網路延遲。同一原頁重整保留原頁憑證。每案重開分頁及資料庫。
- **請求資料**：小明、小華、小美、小傑用各自分頁生成的 Bearer；資料層需同一身分的 tokenHash。請求操作 ID 依該案例每次新命令使用固定不同 UUID，首筆為 `00000000-0000-4000-8000-000000000001`，後續尾碼每次進一，重送原值。房碼及回應產生的房、席位、棋局識別取自先前回應，資料層輸入用例可預先給固定 UUID。`roomId`、`gameId` 在後文一律指當前 Fixture 已取得的識別。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 空測試庫 | 新庫無房間 | 依環境段「資料庫」 | US1 第一個案例 |
| 儲存層單座房 | 小明、房碼 T14ONE，房與席識別取本案例提供的 UUID | 對空測試庫呼叫 `OnlineRoomStore.createRoom`，以小明身分及 t=0 建立 | US1 DB-01 之後 |
| 儲存層雙席棋局 | 小明、小華，t=0 準備及開局，小明先手 | 在空庫用 `createRoom` 建立 T14TWO，`addMember` 加入小華黃席，兩人個別 `ready`，最後讀回 `savedGame`；都用 t=0 | US1 DB-02 之後 |
| 儲存層一手棋局 | 小明第一手第 1 欄，小華接手；兩席最後在線 t=0 | 儲存層雙席棋局加小明以 `play` 在 t=0 送第 1 手第 1 欄 | US1 DB-03 之後 |
| HTTP 單座房 | 小明，持有同房房碼 | 小明用暱稱「小明」經建房入口建立 | US1 BE-01 之後 |
| HTTP 雙席等候 | 小明、小華 | HTTP 單座房加小華以暱稱「小華」及該房碼加入 | US1 BE-02 之後 |
| HTTP 開局空盤 | 小明先手，小華後手 | HTTP 雙席等候後，依序由小明、小華送準備，用環境段「先手」 | US1 BE-06 之後 |
| HTTP 一手棋局 | 小明第 1 手落欄 1；下手為小華 | HTTP 開局空盤後，小明在 t=0 提交第 1 手第 1 欄 | US1 BE-07 之後 |
| 雙頁開局空盤 | 兩個前景頁面，同房、空盤、小明先手 | 自首頁依 FE-01 的公開建房、入房、準備三步建立 | US1 FE-01 之後 |
| 雙頁一手棋局 | 雙方有同一顆第 1 欄的棋，小華當前 | 雙頁開局空盤並雙方確認小明下第 1 欄 | US1 FE-01 之後 |
| HTTP 一則訊息 | 小明送「你好」，第一則未更改盤面 | HTTP 一手棋局後，小明以新操作 ID 送出 `{"messageText":"你好"}` | US3 BE-29 之後 |

驗算：第 1、2 欄交替 七 手的第 7 手令先手在第 1 欄連直四。下文棋譜均用 1 起算的欄值，棋步列由底部起算，快照 board 從頂列排列。

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

- 「等於」「維持」以指定的欄位、座標或清單逐項比對。先前值於第一個輸入前記錄。
- 「恰好」比對筆數與內容，若有棋步或訊息順序則按所寫順序，其餘成員依身分比對。
- 「未接受」以合約的拒絕回應及所列的不變項目判定。「整份回應不含」在原回應中搜尋指定文字。
- 「看到」以文字、可操作狀態或列明的盤面座標判定。「2 秒內」以同一單調時計比對間隔不大於 2.000 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 建房後從新連線讀回席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`members(roomId)`
- **意圖**：防止新房沒有保存原席位。
- **前置條件**：Fixture「空測試庫」
- **輸入**：以房 UUID 尾碼 101、席 UUID 尾碼 102、小明身分雜湊、暱稱「小明」、房碼 T14ONE、t=0 呼叫 `createRoom`。
- **觀測通道**：新連線 `members(roomId)`。
- **預期輸出**：恰好一位小明，席位識別為輸入 UUID，未準備，最後在線 t=0。
- **必須不變**：無。輸入前沒有此資源。
- **預期 Red**：讀回零席。
- **需求依據**：FR-001、FR-015

#### DB-02 準備後可唯讀取得同一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.addMember`、`ready`、`savedGame`
- **意圖**：防止第二個準備寫入沒有保存棋局。
- **前置條件**：Fixture「儲存層單座房」
- **輸入**：以席 UUID 尾碼 103、小華身分雜湊及黃席於 t=0 呼叫 `addMember`。小明、小華各用新 ID、對應摘要及 t=0 呼叫 `ready`，抽籤選小明。
- **觀測通道**：各次回傳值與新連線 `members`、`savedGame(roomId)`。
- **預期輸出**：第二次準備後讀回一局，棋步清單恰好空，先手小明。
- **必須不變**：小明及其席位識別維持。
- **預期 Red**：兩人準備成功但 `savedGame` 沒有棋局。
- **需求依據**：FR-003、FR-015

#### DB-03 落子後可唯讀取得原棋步

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.play`、`savedGame`、`moves`
- **意圖**：防止合法落子未提交。
- **前置條件**：Fixture「儲存層雙席棋局」
- **輸入**：小明以原憑證雜湊及正確摘要在 t=0 提交第 1 手第 1 欄。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：棋步恰好一筆，手數 1、欄 1、原棋局識別。
- **必須不變**：先手、棋局識別及進行中結果維持。
- **預期 Red**：操作已回成功，但新連線讀到空盤。
- **需求依據**：FR-005、FR-015

#### BE-01 用暱稱建立可邀請房間

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止成功建房卻沒有可分享房碼。
- **前置條件**：Fixture「空測試庫」
- **輸入**：小明送暱稱「小明」及新操作 ID。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201，room.code 非空，room.status 為 waiting，原身分對應暱稱「小明」的唯一成員。
- **必須不變**：無。輸入前沒有此資源。
- **預期 Red**：201，但 room.code 為空。
- **需求依據**：FR-001

#### BE-02 重送加入要沿用首次席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入重送占用第二次席位。
- **前置條件**：Fixture「HTTP 單座房」
- **輸入**：小華使用取得的 room.code、暱稱「小華」及同一個操作 ID 送兩次。
- **觀測通道**：兩個 HTTP 回應、`members(roomId)` 唯讀結果。
- **預期輸出**：兩次均為 201，第一筆與第二筆的房間、席位與收據一致，唯讀成員恰好小明、小華。
- **必須不變**：小明的席位識別維持。
- **預期 Red**：第二次收到不同席位的收據。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 競爭最後一個座位只錄取一人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同時入房超過兩席。
- **前置條件**：Fixture「HTTP 單座房」
- **輸入**：小華、小美用原房碼、各自暱稱及新操作 ID 同時提交。
- **觀測通道**：兩個 HTTP 回應及唯讀成員名單。
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL，成員恰好小明及成功者。
- **必須不變**：小明席位維持。
- **預期 Red**：兩個請求都確認成功。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 單方準備不開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止另一人未準備即開局。
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小明送一筆準備。
- **觀測通道**：HTTP 回應及 `savedGame(roomId)`。
- **預期輸出**：200；小明 ready 為 true，小華為 false，room.game 為 null。
- **必須不變**：兩席識別維持。
- **預期 Red**：回傳 game 且保存一局。
- **需求依據**：FR-003、US1-3

#### BE-05 第二人準備的重送只保留一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備競合再生一局。
- **前置條件**：Fixture「HTTP 雙席等候」；小明先以新操作 ID 準備。
- **輸入**：小華以同一個新操作 ID 同時送兩次準備。使用兩個獨立案例資料分別選小明或小華先手。
- **觀測通道**：兩次 HTTP 回應和首次唯讀 `savedGame(roomId)`。
- **預期輸出**：兩次 200，收據、棋局識別相同。盤面 6×7 全空、moveCount 0，firstMemberId 及 currentMemberId 均為該案例抽中的人。
- **必須不變**：原席位識別維持。
- **預期 Red**：第二次回傳新棋局識別。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 雙方同步讀到同一開局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止不同席位讀到不同局或先手。
- **前置條件**：Fixture「HTTP 雙席等候」；雙方依序送準備而抽中小明。
- **輸入**：兩人各用自己的 Bearer 送一次同步。
- **觀測通道**：兩次 HTTP 回應。
- **預期輸出**：兩次 200，room id、game id、空棋盤、手數與先手相同，youMemberId 各為原席位識別。
- **必須不變**：準備時保存的棋局識別維持。
- **預期 Red**：小華讀到不同的先手。
- **需求依據**：FR-003、FR-004、US1-3

#### BE-07 同一手重複提交只增加一顆棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重送同一手產生兩次變更。
- **前置條件**：Fixture「HTTP 開局空盤」
- **輸入**：小明同時送兩次同 ID 的第 1 手第 1 欄，另在第二次完成後重送原請求。
- **觀測通道**：三次 HTTP 回應、`moves(gameId)`；在固定 t=0 同步觀測當前下一手。
- **預期輸出**：三份收據的 move 相同。棋步恰好一筆，第 1 手欄 1、底列、原席位顏色，回合恰好轉為小華第 2 手。
- **必須不變**：棋局識別及 in_progress 結果維持。
- **預期 Red**：有兩顆棋或下一回合又回到小明。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-08 合法落子堆疊到最低空格

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第二顆棋覆蓋欄底。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=2`、`columnNumber=1`。
- **觀測通道**：HTTP 回應及 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：200，lastMove.rowNumber 為 2，盤面第 1 欄底部兩顆為先手與後手。
- **必須不變**：首手的位置與顏色維持。
- **預期 Red**：第二顆落在底列並覆蓋首手。
- **需求依據**：FR-005

#### BE-09 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的請求生效。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小明帶新操作 ID 與該局 gameId，送 `turnNumber=2`、`columnNumber=3`。
- **觀測通道**：HTTP 回應；其後 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：409，code 為 WRONG_TURN。
- **必須不變**：原已確認的棋步、盤面與手數維持。本案雙方均在線，原結果和勝方亦維持。
- **預期 Red**：小明的第二顆棋已保存。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數的請求生效。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=1`、`columnNumber=3`。
- **觀測通道**：HTTP 回應；其後 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：409，code 為 STALE_TURN。
- **必須不變**：原已確認的棋步、盤面與手數維持。本案雙方均在線，原結果和勝方亦維持。
- **預期 Red**：小華的第二顆棋已保存。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求生效。
- **前置條件**：Fixture「HTTP 開局空盤」；雙方先在欄 3 交替落滿 6 顆。
- **輸入**：小明帶新操作 ID 與該局 gameId，送 `turnNumber=7`、`columnNumber=3`。
- **觀測通道**：HTTP 回應；其後 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：409，code 為 COLUMN_FULL。
- **必須不變**：原已確認的棋步、盤面與手數維持。本案雙方均在線，原結果和勝方亦維持。
- **預期 Red**：第 3 欄出現第七手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕欄越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止欄越界的請求生效。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=2`、`columnNumber=0`。獨立重建後改欄 8。
- **觀測通道**：HTTP 回應；其後 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：400，code 為 INVALID_COLUMN。
- **必須不變**：原已確認的棋步、盤面與手數維持。本案雙方均在線，原結果和勝方亦維持。
- **預期 Red**：第 2 手越界後仍列入已確認棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子的請求生效。
- **前置條件**：Fixture「HTTP 開局空盤」；雙方交替下欄 1、2、1、2、1、2、1，最後一手已確認直連四。
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=8`、`columnNumber=3`。
- **觀測通道**：HTTP 回應；其後 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：409，code 為 GAME_FINISHED。
- **必須不變**：原已確認的棋步、盤面與手數維持。本案雙方均在線，原結果和勝方亦維持。
- **預期 Red**：終局多出第 8 手。
- **需求依據**：FR-005、US1-5

#### BE-14 橫判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末手的勝負形態被誤判。
- **前置條件**：Fixture「HTTP 開局空盤」；依欄序 [1, 5, 6, 7, 6, 5, 2, 3, 6, 3, 3, 6, 1, 6, 4, 3, 4, 6, 4, 4, 1, 3, 2, 3, 4, 4] 交替落子，未有終局。
- **輸入**：小明帶新操作 ID 與該局 gameId，送 `turnNumber=27`、`columnNumber=5`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)`。
- **預期輸出**：末手列 3，result 為 connect_four 且 winnerMemberId 為小明。最後回應的下一手及行棋者為 null。
- **必須不變**：前序棋步維持。
- **預期 Red**：形成連四後仍無勝方。
- **需求依據**：FR-006、US1-6

#### BE-15 右上判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末手的勝負形態被誤判。
- **前置條件**：Fixture「HTTP 開局空盤」；依欄序 [4, 2, 4, 5, 5, 7, 3, 4, 5, 1, 2, 6, 4, 4, 7, 3, 1, 3, 7, 1, 2, 2, 1, 6, 2, 2, 4, 6] 交替落子，未有終局。
- **輸入**：小明帶新操作 ID 與該局 gameId，送 `turnNumber=29`、`columnNumber=6`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)`。
- **預期輸出**：末手列 4，result 為 connect_four 且 winnerMemberId 為小明。最後回應的下一手及行棋者為 null。
- **必須不變**：前序棋步維持。
- **預期 Red**：形成連四後仍無勝方。
- **需求依據**：FR-006、US1-6

#### BE-16 右下判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末手的勝負形態被誤判。
- **前置條件**：Fixture「HTTP 開局空盤」；依欄序 [7, 3, 5, 6, 7, 5, 6, 1, 5, 4, 4, 3, 4, 3, 1, 7, 3, 1, 6, 6, 6, 5, 7, 1, 7, 1] 交替落子，未有終局。
- **輸入**：小明帶新操作 ID 與該局 gameId，送 `turnNumber=27`、`columnNumber=4`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)`。
- **預期輸出**：末手列 4，result 為 connect_four 且 winnerMemberId 為小明。最後回應的下一手及行棋者為 null。
- **必須不變**：前序棋步維持。
- **預期 Red**：形成連四後仍無勝方。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤無連四才判和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末手的勝負形態被誤判。
- **前置條件**：Fixture「HTTP 開局空盤」；依欄序 [2, 6, 5, 2, 3, 4, 7, 3, 2, 2, 3, 3, 4, 3, 5, 7, 2, 4, 7, 3, 2, 5, 5, 7, 7, 7, 1, 1, 4, 6, 6, 5, 1, 1, 1, 6, 6, 6, 5, 1, 4] 交替落子，未有終局。
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=42`、`columnNumber=4`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)`。
- **預期輸出**：末手列 6，result 為 draw 且無勝方。最後回應的下一手及行棋者為 null。
- **必須不變**：前序棋步維持。
- **預期 Red**：和局被判出勝方。
- **需求依據**：FR-006、US1-6

#### BE-18 末手連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末手的勝負形態被誤判。
- **前置條件**：Fixture「HTTP 開局空盤」；依欄序 [4, 3, 3, 6, 6, 2, 3, 1, 2, 2, 2, 4, 1, 2, 7, 6, 7, 3, 2, 7, 4, 4, 6, 4, 3, 6, 5, 4, 7, 1, 3, 7, 1, 1, 7, 5, 6, 5, 1, 5, 5] 交替落子，未有終局。
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=42`、`columnNumber=5`。
- **觀測通道**：HTTP 回應；唯讀 `savedGame(roomId)`。
- **預期輸出**：末手列 6，result 為 connect_four 且 winnerMemberId 為小華。最後回應的下一手及行棋者為 null。
- **必須不變**：前序棋步維持。
- **預期 Red**：形成連四後仍無勝方。
- **需求依據**：FR-006、US1-6

#### BE-19 等候房離開清準備並允許補位

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止退房後離開者的席位仍佔用。
- **前置條件**：Fixture「HTTP 雙席等候」；先由兩席中的小華準備。
- **輸入**：小明以新操作 ID 離開，先讀取 `members`，再由小美用原房碼與暱稱「小美」加入。
- **觀測通道**：離開、加入回應及 `members` 唯讀結果。
- **預期輸出**：離開 200，首次讀回只有小華且未準備。加入 201，小美補原空缺。
- **必須不變**：小華席位識別維持。
- **預期 Red**：小美收到 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### BE-20 最後一人離開立即使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止關房後舊碼能重新入座。
- **前置條件**：Fixture「HTTP 單座房」
- **輸入**：小明以新操作 ID 離開；小華使用原房碼加入。
- **觀測通道**：兩個 HTTP 回應及 `members(roomId)`。
- **預期輸出**：離開 200，加入 404 ROOM_NOT_FOUND，房內零有效席位。
- **必須不變**：無。最後一席在本次操作移除。
- **預期 Red**：小華仍收到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-21 同一 ID 改送不同落子內容遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止操作衝突增加另一筆棋步。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小明以已確認第 1 手 ID 重送同手，將 columnNumber 改為 4。
- **觀測通道**：HTTP 回應及 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：新欄的棋步覆蓋原棋步。
- **需求依據**：FR-016

#### FE-01 兩頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／公開模式選單、等候與棋盤
- **意圖**：防止雙頁無法完成同一局對戰。
- **前置條件**：環境段「瀏覽器」與「先手」（小明先手）。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱「小明」，點「建立房間」。
  2. 小華於另一頁選「線上雙人」，輸入暱稱「小華」和小明的房碼，點「加入房間」。
  3. 雙方各按「準備」。
  4. 雙方按當前回合交替落第 1、2、1、2、1、2、1 欄，每一步等待該手確認後才下下一手。
- **觀測通道**：兩頁房碼、席位、棋盤、手數與欄位可用狀態。
- **預期輸出**：
  1. 小明看到非空房碼、自己的座位及「等待朋友加入」。
  2. 雙頁有同一房碼，顯示各自席位和另一名玩家。
  3. 雙頁為同一空棋盤，小明可落子，小華看到「等待對手落子」。
  4. 每手雙頁顏色、座標及手數相同；之後手數為 7，第 1 欄為小明直連四，兩頁看到「小明獲勝」，各欄停用。
- **必須不變**：小明及小華入房後的席位直到終局均維持。
- **預期 Red**：第 7 手後一頁仍顯示進行中。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊同步快照晚到不能回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤
- **意圖**：防止畫面吃掉已確認的一手。
- **前置條件**：Fixture「雙頁開局空盤」；取得同房尚未落子的舊同步回應並控制其送達順序。
- **輸入**：小明按第 1 欄；先讓小華頁收到含該手的較新快照並顯示，才送達已取得的舊快照。
- **觀測通道**：小華頁棋盤、手數、回合及可用欄位；已送達快照順序。
- **預期輸出**：舊回應處理後仍是手數 1，小明棋位於欄 1 底列，小華可落子。
- **必須不變**：本次舊回應前的已確認盤面及輪次維持。
- **預期 Red**：手數回到 0，列 1 棋子消失。
- **需求依據**：FR-004、US1-4

#### FE-03 既有同機與人機模式可以對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單 O5
- **意圖**：防止線上入口取代既有模式入口。
- **前置條件**：環境段「瀏覽器」。
- **輸入**：先選「同機雙人」在欄 1、2 各下 1 手，返回選單，再選「人機對戰」並在欄 1 落子。
- **觀測通道**：兩種模式的棋盤與回合。
- **預期輸出**：同機紅黃各落一顆。人機顯示玩家與電腦席位，電腦行棋時玩家不能再落。
- **必須不變**：無。兩次選擇各自開新盤。
- **預期 Red**：人機頁仍要求線上房碼。
- **需求依據**：FR-017、US1-8

#### FE-04 線上桌遊外觀符合規格

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局視覺
- **意圖**：防止指定桌遊外觀遺漏。
- **前置條件**：Fixture「雙頁一手棋局」。
- **輸入**：小華在欄 2 落子後讀取兩種棋子的視覺屬性。
- **觀測通道**：棋盤畫面的計算色彩、字型和可聚焦欄操作。
- **預期輸出**：深藍 #0B1630、紅 #F76472、黃 #FFD15C，字型清單依 UI §2；空欄可透過可聚焦按鈕操作。
- **必須不變**：先前小明原棋位維持。
- **預期 Red**：紅黃棋顏色無法依指定色區分。
- **需求依據**：FR-018、US1-8

#### FE-05 已確認一手在 2 秒內同步到對手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙前景對局
- **意圖**：防止對手在門檻內看不到新盤與回合。
- **前置條件**：Fixture「雙頁開局空盤」；環境段「瀏覽器」。
- **輸入**：小明按第 1 欄，於本方呈現已確認手數 1 時記錄起點，記錄小華首次同時顯示該棋及新回合的時間。
- **觀測通道**：兩邊頁面與同一單調時計。
- **預期輸出**：小華於起點後至多 2 秒看到欄 1 底列小明棋及「輪到你了」。若對手已先看到兩者，差值以 0 計。
- **必須不變**：房碼與座位維持。
- **預期 Red**：2 秒時小華仍未看到該棋和新回合。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-06 驗證

#### DB-04 首次同步恰逢暫離界線

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止 5 秒等於時仍可行棋。
- **前置條件**：Fixture「儲存層一手棋局」；小華以原憑證雜湊在 t=4 於交易入口 `OnlineRoomStore.sync(roomId, tokenHash, Clock)` 確認在線。
- **輸入**：以三間同前提房分別在 t=4.999、5、5.001 由小華同步。
- **觀測通道**：該次 sync 回傳與隨後 `members`、`savedGame` 唯讀。
- **預期輸出**：4.999 為 playing，5 與 5.001 為 paused，小明最後在線 t=0。
- **必須不變**：原已確認的棋步、盤面與手數維持。結果為 in_progress。
- **預期 Red**：5 時仍為 playing。
- **需求依據**：FR-009、US2-2

#### DB-05 尚可續局時同步恢復同一手

- **類型**：TDD Slice
- **介面／seam**：D3、D2／`OnlineRoomStore.sync`
- **意圖**：防止門檻前原身分仍被當作到期。
- **前置條件**：Fixture「儲存層一手棋局」；小明不報到，小華每隔 4 秒同步至 t=28。
- **輸入**：小明以原憑證雜湊在 t=29.999 於交易入口 `OnlineRoomStore.sync(roomId, tokenHash, Clock)` 確認在線。
- **觀測通道**：同步回傳與首次 `members(roomId)` 唯讀。
- **預期輸出**：playing，原小明席位最後在線為 t=29.999，仍輪到小華第 2 手。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：仍為 paused，且沒有接納小明返回。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-06 到期者落子時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小華自 t=0 不再確認，小明由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小華以原憑證雜湊送原棋局第 2 手第 2 欄及新操作 ID／摘要；小華是當前玩家。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小明的原會員識別。原成員已到期，落子／離開不能接受。
- **必須不變**：原已確認的棋步、盤面與手數維持。小華原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 在線者落子時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小華以原憑證雜湊送原棋局第 2 手第 2 欄及新操作 ID／摘要；小華是當前玩家。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小華的原會員識別。落子因應有終局未接受。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 到期者離開時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小明以原憑證雜湊送新操作 ID 與請求摘要。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小華的原會員識別。原成員已到期，落子／離開不能接受。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 在線者離開時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離開先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小華以原憑證雜湊送新操作 ID 與請求摘要。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小華的原會員識別。若離開完成，其效果只限離房，原逾時勝方維持。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 到期者同步時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止同步先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小明以原憑證雜湊用原席位憑證雜湊與 Clock 同步。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小華的原會員識別。同步回傳原身分可讀的已裁定結果，不准續期。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 在線者同步時保存應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止同步先處理命令再略過到期結果。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：t=30 固定，小華以原憑證雜湊用原席位憑證雜湊與 Clock 同步。該命令返回或拒絕後，先讀下列唯讀通道，不同步、不呼叫 assessRooms。
- **觀測通道**：命令結果；用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，並以 `members` 核對仍可讀席位的最後在線。
- **預期輸出**：`savedGame` 已是 timeout，winner 為小華的原會員識別。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明原最後在線 t=0，直到首次唯讀時維持。
- **預期 Red**：命令回傳後唯讀仍為 in_progress，等下一次同步才出現 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 一方已到期而另一方尚在重連期限

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止評估將暫離但未到期的一方直接判勝。
- **前置條件**：Fixture「儲存層一手棋局」；小華在 t=4 原憑證同步一次，兩人此後不報到。
- **輸入**：固定 t=30，單獨執行 `assessRooms(Clock)`。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀；另以 `members(roomId)` 確認原在線紀錄。
- **預期輸出**：仍為 in_progress 且無勝方。下一次同步只能在首次觀測之後另行執行。
- **必須不變**：原已確認的棋步、盤面與手數維持。雙席最後在線 t=0、4 維持。
- **預期 Red**：立刻保存 timeout。
- **需求依據**：FR-010、US2-4

#### DB-13 等待中的另一方回來獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`sync`
- **意圖**：防止等待中的房間裁定錯誤。
- **前置條件**：Fixture「儲存層一手棋局」；小華 t=4 報到，雙方之後不報到，t=30 已單獨評估但未成立終局。
- **輸入**：未到期小華在 t=33.999 原身分同步。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀；命令回傳。
- **預期輸出**：首次唯讀結果為 timeout，勝方為小華。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：唯讀結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 等待中的另一方也到期時作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`sync`
- **意圖**：防止等待中的房間裁定錯誤。
- **前置條件**：Fixture「儲存層一手棋局」；小華 t=4 報到，雙方之後不報到，t=30 已單獨評估但未成立終局。
- **輸入**：t=34 單獨再執行 `assessRooms(Clock)`。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀；命令回傳。
- **預期輸出**：首次唯讀結果為 void，勝方為無。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：唯讀結果仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 兩席同時到期的操作不能漏作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`
- **意圖**：防止到期行棋被拒但仍留未裁定。
- **前置條件**：Fixture「儲存層一手棋局」；兩席最後在線 t=0。
- **輸入**：t=30 小華以正確身份、棋局、第 2 手第 2 欄及新操作 ID、摘要落子。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀；命令拒絕。
- **預期輸出**：拒絕，且首次唯讀已保存 void、無勝方。
- **必須不變**：原已確認的棋步、盤面與手數維持。兩席在線時間維持 t=0。
- **預期 Red**：拒絕但首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 定時評估由自己提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`
- **意圖**：防止定時評估仰賴下一次同步才完成。
- **前置條件**：Fixture「儲存層一手棋局」；小明自 t=0 不再確認，小華由原席位每 4 秒同步至 t=28。用唯讀入口確認兩者最後在線分別為 t=0 和 28，未有終局。
- **輸入**：固定 t=30，單獨呼叫 `assessRooms`。
- **觀測通道**：用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：已保存 timeout，勝方為小華。
- **必須不變**：原已確認的棋步、盤面與手數維持。兩席最後在線維持。
- **預期 Red**：唯讀仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 開局中離開只確認一次認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開重送覆蓋認輸或無法重播。
- **前置條件**：Fixture「HTTP 一手棋局」；雙方在線。
- **輸入**：小明帶相同新操作 ID 並行提交離開兩次；讀過裁定後由小華再以有效身分送離開。
- **觀測通道**：兩次 HTTP 收據及各命令後首次 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：小明同一離開收據；已保存 resignation，勝方是小華。小華之後離開不改判。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：第一次為小華勝，重送後變為相反勝方。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-23 在線的當前玩家在對手暫離時遭拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫停狀態仍接受在線玩家落子。
- **前置條件**：Fixture「HTTP 一手棋局」；小華保持一般 HTTP 同步，固定 t=5 小明恰達暫離界線，小華是第 2 手當前玩家。
- **輸入**：小華帶新操作 ID 與該局 gameId，送 `turnNumber=2`、`columnNumber=2`。
- **觀測通道**：HTTP 回應，且先 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀，之後另行同步檢查暫停回應。
- **預期輸出**：409 GAME_PAUSED，之後同步為 paused。
- **必須不變**：原已確認的棋步、盤面與手數維持。結果維持 in_progress。
- **預期 Red**：回應成功並保存第 2 手。
- **需求依據**：FR-009、US2-2

#### BE-24 過期與在線角色的落子拒絕具原結果

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 在逾時狀態接受仍可到達的落子。
- **前置條件**：Fixture「HTTP 一手棋局」；每次用新房，在 t=28 讓指定在線者完成最近同步。固定 t=30，其餘 bot 不送請求。
- **輸入**：兩個獨立房均由有權提交第 2 手的小華送第 2 手欄 2。第一房小華到期、小明近期在線。第二房小明到期、小華近期在線。
- **觀測通道**：HTTP 回應；命令完成後、任何測試發起同步前 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：第一房 403 RECONNECT_EXPIRED 且勝方小明；第二房 409 GAME_FINISHED 且勝方小華。都保存 timeout。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：回應卻確認第 2 手，或裁定勝方錯置。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 HTTP 逾時離開不可翻轉勝方

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 HTTP 離開在門檻重寫應有勝方。
- **前置條件**：Fixture「HTTP 一手棋局」；兩個獨立房，小明 t=0 後離線，小華最近一次同步 t=28。兩個請求都固定在 t=30。
- **輸入**：第一房小明送新離開；第二房小華送新離開。
- **觀測通道**：HTTP 回應與每房首次 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：小明的離開為 403 RECONNECT_EXPIRED；小華離開是對裁定後房間的正常離開。兩房皆為 timeout，小華獲勝。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：其中一房因離開改判 resignation。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 逾時返回唯讀不再延長期限

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止舊席位返回錯誤地續期或改判。
- **前置條件**：Fixture「HTTP 一手棋局」；小明 t=0 最後在線，小華最近同步 t=28，小明已到期，小華在線。
- **輸入**：小明分別於 t=30 與 t=30.001 用原 Bearer 同步。
- **觀測通道**：兩次 HTTP 回應，以及每次後首次 `savedGame`、`members` 唯讀。
- **預期輸出**：200、canAct 為 false，固定為 timeout 且 winnerMemberId 是小華。
- **必須不變**：小明最後在線 t=0，兩次前後盤面與手數維持。
- **預期 Red**：小明讀到可操作或最後在線變成 t=30。
- **需求依據**：FR-010、FR-011、US2-4

#### BE-27 原身分於服務重啟後回到原局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失已保存座位或棋盤。
- **前置條件**：Fixture「HTTP 一手棋局」；保留房與棋局識別、兩席及兩張盤面。
- **輸入**：於 t=4 停止舊 HTTP、以同資料庫啟動新 HTTP。讓小華於 t=4、8、12、16、20、24、28 完成同步，小明 於 t=29.999 以原 Bearer 同步。
- **觀測通道**：小明重啟後的 HTTP 回應。
- **預期輸出**：返回原房間、座位、棋局，恢復可走狀態，盤面只有小明欄 1 底列，moveCount 為 1 且原回合為小華。
- **必須不變**：棋局識別、玩家座位與 in_progress 結果維持。
- **預期 Red**：以原 Bearer 查不到原局。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-28 僅房碼不能接管原席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房碼被當作原會員憑證。
- **前置條件**：Fixture「HTTP 一手棋局」；小明暫離滿 5 秒但未到期。
- **輸入**：小美用新 Bearer、原房碼和暱稱「小明」申請加入，並以同 Bearer 嘗試同步。
- **觀測通道**：兩次 HTTP 回應，及唯讀保存席位。
- **預期輸出**：加入 409 ROOM_UNAVAILABLE，同步 403 ROOM_FORBIDDEN。
- **必須不變**：原小明席位持有人維持。
- **預期 Red**：小美的同步回傳小明的 youMemberId。
- **需求依據**：FR-010、FR-011、FR-016、US2-3

#### FE-06 同一用戶流程驗證期限內返回及到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原頁續局及裁定
- **意圖**：防止原分頁離線後沒有明確的續局或終局結果。
- **前置條件**：Fixture「雙頁一手棋局」；分兩間獨立房重跑同樣情境。小明最後在線 t=0，小華在 t=4、8、12、16、20、24、28 確認在線。
- **輸入**：
  1. 隔離小明所在頁的連線至 t=5，保留原分頁。小華觀察棋盤並嘗試選第 2 欄。
  2. 第一房在 t=29.999 讓小明原頁恢復連線並重整。
  3. 第二房不讓小明返回，在 t=30 觀察小華，然後讓小明以原分頁回來。
- **觀測通道**：兩頁正在恢復、回合、等待重連、終局及落子可用狀態；以首次已完成的同步回應判定畫面。
- **預期輸出**：
  1. 雙頁已確認首手保存，小華顯示「等待重連」，第 2 欄停用。
  2. 兩頁呈現同一座位、盤面和第 2 手由小華行棋，離線期間沒有額外棋子。
  3. 小華顯示逾時獲勝且棋盤鎖定，小明回來沒有變更裁定。
- **必須不變**：兩房的原首手位置和手數從斷線到續局或終局均維持。
- **預期 Red**：第一房回到選單且無法恢復原座位。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4、SC-004

#### FE-07 原頁確認離開後對手看到認輸終局

- **類型**：TDD Slice
- **介面／seam**：F3／離開操作 O3
- **意圖**：防止主動離開後對手仍可落子。
- **前置條件**：Fixture「雙頁一手棋局」。
- **輸入**：小明選「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面的結果及七欄按鈕。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：小華盤面保留原第 1 手。
- **預期 Red**：頁面依舊顯示「輪到你了」且可按欄位。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-08 驗證

#### BE-29 發送訊息保存暱稱與順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止成功送出後兩位玩家讀到不同訊息。
- **前置條件**：Fixture「HTTP 一手棋局」
- **輸入**：小明帶新 ID 送「你好」，先由兩名成員各自 GET。
- **觀測通道**：發送回應、兩次唯讀訊息與 用獨立連線 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)` 立即唯讀
- **預期輸出**：發送 200；兩個清單恰好序號 1、小明及「你好」，發訊人的 memberId 對應原席位。
- **必須不變**：原已確認的棋步、盤面與手數維持。
- **預期 Red**：小華的訊息清單是空的。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-30 房外身分不能讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持房碼的訪客讀到原訊息。
- **前置條件**：Fixture「HTTP 一則訊息」；房外小美持原房碼及自己的 Bearer，但尚無座位。
- **輸入**：小美向原房 GET。
- **觀測通道**：原房外回應；原成員 GET 比對。
- **預期輸出**：403 ROOM_FORBIDDEN，完整回應無「你好」及訊息清單。
- **必須不變**：原成員仍恰好看到該一則。
- **預期 Red**：小美回應含「你好」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-31 房外身分不能寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客寫入房內。
- **前置條件**：Fixture「HTTP 一則訊息」；房外小美持原房碼及自己的 Bearer，但尚無座位。
- **輸入**：小美送「房外測試」與新操作 ID。
- **觀測通道**：回應及原成員 GET。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原清單恰好原序號 1 「你好」。
- **預期 Red**：GET 看到「房外測試」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-32 拒絕空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止無效訊息寫入排序。
- **前置條件**：Fixture「HTTP 一則訊息」。
- **輸入**：小華帶新操作 ID 送 兩個空格。
- **觀測通道**：HTTP 回應及原成員 GET。
- **預期輸出**：400，code 為 MESSAGE_BLANK。
- **必須不變**：原清單恰好序號 1、小明、「你好」。
- **預期 Red**：該無效訊息出現在序號 2。
- **需求依據**：FR-013、US3-2

#### BE-33 拒絕超過百碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止無效訊息寫入排序。
- **前置條件**：Fixture「HTTP 一則訊息」。
- **輸入**：小華帶新操作 ID 送 101 個「😀」。
- **觀測通道**：HTTP 回應及原成員 GET。
- **預期輸出**：400，code 為 MESSAGE_TOO_LONG。
- **必須不變**：原清單恰好序號 1、小明、「你好」。
- **預期 Red**：該無效訊息出現在序號 2。
- **需求依據**：FR-013、US3-2

#### BE-34 接受 99 與 100 個碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 Unicode 碼元當作碼位計數。
- **前置條件**：Fixture「HTTP 一則訊息」。
- **輸入**：在獨立資料分別由小華送 99 及 100 個「😀」。
- **觀測通道**：HTTP 回應及原成員 GET。
- **預期輸出**：兩案均 200，第二筆原字串完整保存，序號 2。
- **必須不變**：第一則及其序號維持。
- **預期 Red**：100 個「😀」被拒絕為 MESSAGE_TOO_LONG。
- **需求依據**：FR-013

#### BE-35 同時重送保存同一訊息序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重試額外新增一則。
- **前置條件**：Fixture「HTTP 一則訊息」。
- **輸入**：小華用同一新 ID 同送兩次「收到」。
- **觀測通道**：兩次發送 HTTP 回應和兩個房內成員 GET。
- **預期輸出**：兩次收據 message 同值，清單恰好依序為小明「你好」、小華「收到」。
- **必須不變**：第一則及其序號 1 維持。
- **預期 Red**：GET 多出另一個「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-36 到期席位發訊息時保留應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2／`savedGame`
- **意圖**：防止發送結果與命令完成時的裁定不一致。
- **前置條件**：Fixture「HTTP 一手棋局」；小明最後在線 t=0，小華最近同步 t=28。先用 `members` 核對兩時間，無終局時建立前提。
- **輸入**：固定 t=30，小明用原 Bearer、合法新 ID 送「截止訊息」。收到回應前後均不發起任何 sync、leave、move 或其他寫入。
- **觀測通道**：HTTP 回應；首次獨立唯讀 `savedGame`、`members`，小華用合約 GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED。唯讀結果已為 timeout，勝方小華，對手 GET 零則訊息。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明最後在線 t=0 維持。
- **預期 Red**：回應已完成但首讀沒有 timeout，或讀到錯誤勝方。
- **需求依據**：FR-010、FR-013、FR-015、US2-4

#### BE-37 仍在線席位發訊息時保留應有逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、D2／`savedGame`
- **意圖**：防止發送結果與命令完成時的裁定不一致。
- **前置條件**：Fixture「HTTP 一手棋局」；小明最後在線 t=0，小華最近同步 t=28。先用 `members` 核對兩時間，無終局時建立前提。
- **輸入**：固定 t=30，小華用原 Bearer、合法新 ID 送「截止訊息」。收到回應前後均不發起任何 sync、leave、move 或其他寫入。
- **觀測通道**：HTTP 回應；首次獨立唯讀 `savedGame`、`members`，小華用合約 GET 訊息。
- **預期輸出**：200。唯讀結果已為 timeout，勝方小華；房內 GET 僅有原樣的「截止訊息」。
- **必須不變**：原已確認的棋步、盤面與手數維持。小明最後在線 t=0 維持。
- **預期 Red**：回應已完成但首讀沒有 timeout，或讀到錯誤勝方。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-38 服務重啟仍讀回已確認的原座位、終局和訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／同房 `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、B3／原憑證同步
- **意圖**：防止跨重啟復原丟失同房狀態。
- **前置條件**：Fixture「HTTP 一則訊息」；小華再送「收到」。兩位玩家從首手繼續按欄序 2、1、2、1、2、1 使小明獲勝。
- **輸入**：同一資料庫重啟 HTTP，於 t=4 用原 Bearer 同步並各自 GET 訊息。
- **觀測通道**：重啟前後的兩份快照及訊息清單。
- **預期輸出**：房、座位、棋局、手數 7、棋子位置、勝方小明、排序「你好」「收到」與重啟前相同。
- **必須不變**：原席位的識別及對局裁定維持。
- **預期 Red**：房碼仍可用，但重啟後一方查不到原本兩則訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-08 兩位成員與房外訪客驗證聊天及重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／房內聊天及原頁恢復
- **意圖**：防止同房雙方聊天或重整後看不到同一序列。
- **前置條件**：Fixture「雙頁一手棋局」；另開小美的獨立分頁。
- **輸入**：
  1. 小明輸入「你好」並傳送。
  2. 小華輸入 `<b>將軍</b>` 並傳送。
  3. 小美在獨立頁只以房碼嘗試加入已開局的房，並查看有無聊天內容。
  4. 小明重整原分頁並等待恢復。
- **觀測通道**：各頁的訊息、暱稱、順序、文字節點以及棋盤與回合。
- **預期輸出**：
  1. 兩位成員都看到一則小明的「你好」。
  2. 兩頁依序看到小明「你好」、小華原字串 `<b>將軍</b>`，內容是單一純文字節點。
  3. 小美未入座，無任何該房聊天內容。
  4. 小明原位登入，兩頁仍看相同發訊者與順序，原棋盤及輪次維持。
- **必須不變**：每一步前後的盤面和行棋者維持。
- **預期 Red**：重整後漏掉第二則。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、US3-2、US3-3

#### FE-09 無效聊天文字顯示原因並保留原列表

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入及錯誤提示
- **意圖**：防止無效文字有送出效果。
- **前置條件**：Fixture「雙頁一手棋局」；小明先送「你好」。
- **輸入**：小華分別輸入兩個空格及 101 個「好」並按傳送，讀取提示。
- **觀測通道**：聊天輸入及訊息清單。
- **預期輸出**：分別顯示「請輸入訊息」「訊息最多 100 字」。
- **必須不變**：兩次原訊息順序及文字維持。
- **預期 Red**：無提示，且清單新增無效訊息。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁面的落子確認至對手更新不超過 2 秒 | TDD Slice | FE-05 | 規格是每次觀測可直接判定的門檻，沒有統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-20 |
| FR-003 | US1 | DB-02、BE-04、BE-05、BE-06、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1 | DB-03、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13 |
| FR-006 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、FE-01 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | BE-22、FE-07 |
| FR-009 | US2 | DB-04、BE-23、FE-06 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06、BE-36、BE-37 |
| FR-011 | US2、US3 | DB-05、BE-26、BE-27、BE-28、FE-06、BE-38 |
| FR-012 | US3 | BE-29、BE-35、BE-37、BE-38、FE-08 |
| FR-013 | US3 | BE-30、BE-31、BE-32、BE-33、BE-34、BE-36、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-13、DB-14、DB-15、DB-16、BE-22、BE-24、BE-25、BE-27、FE-06、BE-29、BE-35、BE-36、BE-37、BE-38、FE-08 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-05、BE-07、BE-21、BE-22、BE-28、BE-30、BE-31、BE-35 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | BE-07 |
| SC-004 | US2、US3 | BE-27、FE-06、BE-38 |
| SC-005 | US3 | BE-29、BE-30、FE-08 |

- 瀏覽器的例示文字、樣式、各欄可用性、同步秒數與既有遊戲模式只由瀏覽器組驗證。HTTP 回應不含畫面及實際計時。
- 並行競爭、精確門檻、操作收據及只讀的首次提交觀測只由後端組證明。瀏覽器含背景同步與操作防重，無法隔離同一交易的寫入時間。
- 拒絕時的棋盤及手數不變適用所有非法落子。FR-005 中的結果不變由雙方在線的拒絕案例驗證。遇到期限時，[REST 合約](contracts/openapi.yaml) 的全域規則明定另依 FR-010 保存應有裁定，即使同一命令遭拒。

## 風險與未涵蓋

- **期限、首次觀測與歸因**：research.md §2–4、plan.md L71 與 REST 合約確認前景 sync、定時 assessRooms、另外一次觸發期限的 moves、leave、messages 均可能先保存裁定。sync 還可能更新請求者的最後在線。棋局已完結的終局原先不可改寫。對已過期與仍在線的獨立呼叫，固定同一身分、席位資格、輪次與時間前提，保存了 HTTP 回應／授權／存取路徑的整合保護。SELECT 型的 `savedGame`、`moves`、`members` 和合約的訊息 GET 可作首次觀測，不能提交裁定。沒有 HTTP 工作環境時，只由明列的資料存取命令執行，故能歸因至各自的 play、leave、sync 或單獨 assessRooms 交易。實際 HTTP 應用中排程可能先寫入，HTTP 案的首次唯讀結果只證明回應時已有狀態。
- **同效候選與排除**：進行中落子的 HTTP、瀏覽器與 `OnlineRoomService.play` 同效地轉入交易，但已知 HTTP 啟動會引入排程，沒有獨立服務組裝證據。走 `OnlineRoomStore.play` 時保留原憑證雜湊、同手數、相同操作與提交，並省去 HTTP 應用。離開依相同理由使用 `OnlineRoomStore.leave`。同步使用 `OnlineRoomStore.sync` 並在首次讀前不再同步。這三類的遊戲領域 `play`、`resign`、`finish`、`checkIn`、`evaluate` 只有公開記憶體運算宣告，證明不了原授權、時間紀錄或交易提交。低階 `addMove`、`createGame`、`addMember` 等只能寫部分資料。 `assessRooms` 沒有命令角色，需由獨立案例證明自己的定時寫入，無法代替玩家操作。房碼加入與準備的合約未提供進行中同效裁定。原瀏覽器旅程仍驗傳輸、權限、畫面與回復。
- **訊息的期限提交歸因**：原成員到期遭拒且對手在線，以及仍在線原成員在對手到期時合法發訊息，是不同前提。兩案各自保留同一 HTTP 發送及唯讀首觀察。research.md §3 沒有列出同效的公開訊息寫入資料層或服務入口。訊息 GET 不能發送，move、leave、sync、assessRooms 也無法驗證該發送命令的授權、序號及同一交易。現有 HTTP 啟動無已證實的排程排除或寫入者證據，無法判定發送本身是否保存裁定。若 HTTP 接線會忽略預先驗證過的資料存取交易，亦受相同限制。這影響 HTTP 按命令的因果斷言，但仍能驗證不續期、正確勝方、棋步與訊息結果。
- **重疊與故障**：同時加入、操作重送及裁定後離開的案例可驗證衝突後對外結果。對於落子或訊息與定時交易的重疊，現有來源未證實可控的排程、交易順序或寫入者訊號。無法保證指定誰先持有房鎖，也缺可重現的提交中斷入口。案例不假定兩個並行動作的實際先後，也不聲稱已驗證提交中斷點。
- **測試基礎**：隔離專案只有宣告與摘錄。研究確認 Clock 的註冊，但元件採用與排程接線尚待執行。舊快照案例使用公開訊息送達順序，須在畫面測試能控制送達時執行。既有人機對手的完整策略、實網延遲、設備組合及抽籤分布未涵蓋。
