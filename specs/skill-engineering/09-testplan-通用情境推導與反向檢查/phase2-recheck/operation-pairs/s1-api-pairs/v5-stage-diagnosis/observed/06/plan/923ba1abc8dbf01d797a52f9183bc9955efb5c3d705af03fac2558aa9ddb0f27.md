# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。
- **不納入**：
  - 對戰技能、公開配對、會員及排行榜、線上再戰與單方重開、跨裝置接管與歷史清單。規格 Out of Scope 明確排除這些功能。沒有排除任何已編號需求。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 首先建立既有席位、開局與棋步的前提。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 空盤與已下一手由 US1 提供。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 保證聊天不改棋局，並使用已核對的重整、續局及期限行為。 |

- 順序依開局、續局及聊天需要的可達前提。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2、§3 O2、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US3 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、info；`data/data-model.dbml` D3 | US1、US2、US3 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、info | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4，直接公開資料層與真 HTTP 測試 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立前景頁與真 HTTP 服務 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam 與最早可用 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members`、`savedGame`，US1 DB-01 至 DB-02 實作後 | D1、D2 | 跨交易讀回原席及棋局、唯一開局 | Bearer 解析與 HTTP 合約 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`，US1 BE-01 至 BE-04 待建 | B1、D1 | 房碼准入、獨立準備、收據及競爭 | 真實雙頁畫面 |
| `POST /api/online/rooms/{roomId}/moves`，US1 BE-05 待建 | B2、D2 | 合法行棋、拒絕理由、收據、終局 | 對手顯示延遲 |
| `POST /api/online/rooms/{roomId}/leave`，US1 BE-12 待建；`POST /api/online/rooms/{roomId}/sync`，US2 續局案例待建 | B3、D1、D2、D3 | 授權、離開、續局與逾時狀態 | 有排程時的提交歸因，除非另有控制證據 |
| `OnlineRoomStore.sync`、`play`、`leave`、`assessRooms`，US2 DB-03 至 DB-10 待建；`moves`、`savedGame`、`members` 為唯讀取證 | D2、D3 | 隔離同房其他寫入者，驗提交及最早可讀結果 | HTTP 負載、Bearer 轉換、瀏覽器操作及實際排程接線 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`，US3 BE-22 待建 | B4、D4 | 合規文字、序位、授權與服務重啟持久化；GET 不續期 | 排程與 POST 的獨立歸因、DOM 純文字呈現 |
| 模式選單、同房準備、落子、舊快照與終局流程，US1 FE-01 待建 | F1、F2 | 同房、版本、手數與回合、兩頁實際操作 | HTTP 拒絕與資料層競態的所有分支 |
| 原頁重連及離房，US2 FE-05 待建；房內聊天，US3 FE-07 待建 | F3、F4 | 原席重整、顯示逾時及認輸、純文字與訊息隔離 | 僅靠畫面不能識別是哪一個交易寫入 |

- 公開方法能力依 research.md §3–4 及 `reference/connect-four/backend/` 中的 OnlineRoomStore、OnlineRoomService、OnlineRoom、OnlinePresenceScheduler 和 OnlineTestEnvironment 摘錄。HTTP 依當前 OpenAPI，欄位與摘錄不同時採用當前合約。資料層摘錄沒有聊天公開寫入或查詢，故透過契約中的 GET 核對持久層；待取得公開宣告再考慮直接分案。任何入口仍需實作驗證。

## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 InnoDB，隔離容器 `connect_four_test`，每案例新庫套用 Flyway，重啟案例唯獨重用同一庫。瀏覽器案例各自使用測試資料庫與服務，使用 research.md §2 的測試埠 8194／5194。
- **資料層隔離**：只建構 `OnlineRoomStore(Connections)` 指向該容器，不啟動 HTTP context、排程或分頁。用另一線的唯讀公開方法觀測提交。research.md §3 證實直接建構能力與 SELECT 摘錄。
- **時間**：固定 T0=2026-12-13 00:00:00 UTC。資料層輸入指定 Instant 或同一固定 Clock，HTTP 及瀏覽器預計用注入業務時鐘，精度到微秒。背景處理與時鐘共用的接線要在實作時確認。
- **先手**：固定小明，除明列小華先手的案例。抽籤來源能注入，見 research.md §4。
- **識別值**：測試輸入的 R、A、B 為 UUID `00000000-0000-4000-8000-000000000101`、`00000000-0000-4000-8000-000000000102`、`00000000-0000-4000-8000-000000000103`。TA、TB 為長度 32、分別由 0x11 和 0x22 重複組成的測試憑證雜湊，H1 至 H6 分別為 32 個 0x31 至 0x36。操作 n 一律為 `00000000-0000-4000-8000-` 加前補零至 12 位的 n。HTTP 分頁各自提供高熵 Bearer，以建立房與入房回應擷取 roomId、code、成員 ID，開局回應擷取 gameId。〈房碼〉、〈原棋局 ID〉各代入這些值。
- **瀏覽器斷線控制**：各頁獨立 Chromium 情境，隔離單頁網路。時間邊界案例按步只放行明列的同步請求，舊回應案例保留已取得的原 HTTP 快照再交付。
- **本機同步量測**：兩個前景頁面均連線，無額外網路延遲且背景資料庫隔離。不啟用瀏覽器斷線及人為回應暫留。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | R、CF01、小明 A | 環境「資料庫」；`registerRoom(R, CF01, A, 小明, TA, 操作 1, H1, T0)` | US1 DB-01 後 |
| 資料層空盤 | R 雙席、小明 A、小華 B、零手 | 資料層單席；`joinRoom(CF01, B, 小華, TB, 操作 2, H2, T0)`；`ready(R, TA, 操作 3, H3, T0, 首手 0)` 再以 TB、操作 4、H4、T0、首手 0 準備 | US1 DB-02 後 |
| API 單席等候房 | 小明已開房 | 空庫；小明 Bearer 送 `POST /api/online/rooms`，暱稱「小明」、操作 11 | US1 BE-01 後 |
| API 雙席等候房 | 小明與小華尚未準備 | API 單席等候房；小華 Bearer 送 `POST /api/online/rooms/join`，暱稱「小華」、操作 12、原房碼 | US1 BE-02 後 |
| API 空盤 | 雙席、小明先手，next turn=1 | API 雙席等候房；小明、小華分別向 `POST /api/online/rooms/{roomId}/ready` 送操作 15、16 | US1 BE-04 後 |
| API 一手盤 | 小明已落第 1 欄底列，輪小華 | API 空盤；小明送 `POST /api/online/rooms/{roomId}/moves`，原棋局 ID、操作 17、手數 1、欄 1 | US1 BE-05 後 |
| API 七手終局 | 小明直連四 | API 空盤；同一 moves 端點交替送 1、2、1、2、1、2、1 欄，各手依欄序編號，操作 201–207 | US1 BE-05 後 |
| 獨立首頁 | 小明、小華或小美看見模式選單 | 環境「瀏覽器斷線控制」；各自開四子棋首頁 | US1 FE-01 |
| 瀏覽器空盤 | 小明、小華在同一房，已開局 | 獨立首頁；小明選「線上雙人」，以「小明」建房；小華以「小華」與該房碼加入。雙方按「準備」 | US1 FE-01 後 |
| API 一則訊息 | 一手盤與第 1 則「<b>將軍</b>」 | API 一手盤；小明 Bearer 向 `POST /api/online/rooms/{roomId}/messages` 送文字及操作 90 | US3 BE-22 後 |

**棋步資料**（列座標依合約由底至頂，所列每組的終局均需驗算）：

- 橫線：[1, 7, 7, 5, 2, 4, 4, 6]。第 8 手終局 connect_four、勝方小華。
- 右下斜線：[4, 7, 1, 2, 5, 6, 6, 2, 4, 6, 3, 2, 2, 3, 3]。第 15 手終局 connect_four、勝方小明。
- 右上斜線：[2, 2, 2, 4, 5, 1, 4, 1, 4, 6, 3, 5, 3, 4, 1, 3]。第 16 手終局 connect_four、勝方小華。
- 無連四滿盤：[1, 7, 7, 5, 2, 4, 4, 4, 3, 2, 7, 7, 5, 1, 2, 3, 7, 2, 4, 4, 3, 2, 5, 2, 4, 7, 6, 5, 3, 3, 1, 1, 5, 5, 3, 6, 1, 1, 6, 6, 6, 6]。第 42 手終局 draw、勝方空值。
- 有連四滿盤：[5, 2, 1, 5, 1, 1, 2, 1, 5, 2, 4, 6, 7, 4, 2, 3, 3, 5, 1, 2, 7, 6, 6, 3, 3, 2, 1, 5, 4, 3, 3, 4, 4, 5, 4, 6, 6, 7, 7, 7, 7, 6]。第 42 手終局 connect_four、勝方小華。
- 七手直線為 1、2、1、2、1、2、1，小明第 7 手占第 1 欄底 4 列。
- 滿欄前綴交替同欄六手，因此第七手無合法空格且前六手沒有連四。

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

- 「等於」指同一欄位值；「恰好」指集合無更多成員。訊息及棋步清單以明列順序逐欄比對。
- 「原值／維持」與輸入前公開讀值比對。「無」表示輸入前沒有可觀測的指定狀態。
- 「首讀」是目標操作完成後經另一連線讀到的第一筆，同時按案例列出的隔離環境判定歸因範圍。
- 「沒有／不含」指指定項目的筆數為 0。頁面文字用可見文字比較。
- 「2 秒內」以成功確認與預期可見結果的單調時間差判斷，包含等於 2 秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房提交後保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止開房回傳成功卻沒有提交成員。
- **前置條件**：環境「資料庫、時間、識別值」
- **輸入**：小明以房碼 CF01、環境中的 R、A、TA、H1、時間 T0 及操作 1 呼叫 `registerRoom`。
- **觀測通道**：回傳及另一連線首次 `members(R)`。
- **預期輸出**：回傳的房與席 ID 是 R、A。成員恰好小明一席，未準備，最後在線為 T0。
- **必須不變**：無，輸入前沒有此房的可讀狀態。
- **預期 Red**：回傳已分配 A，但 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 開局只提交一個空盤

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`savedGame`
- **意圖**：防止開局結果未持久化。
- **前置條件**：Fixture「資料層單席」
- **輸入**：用 CF01、B、TB、H2、操作 2、T0 加入小華。小明與小華各用 TA、TB、H3、H4、操作 3、4、T0 依序準備，先手來源固定 0。
- **觀測通道**：第一次準備後及第二次準備後分別從獨立連線 `savedGame(R)`，並讀 `members(R)`。
- **預期輸出**：第一次讀不到棋局。第二次讀得唯一遊戲 ID、先手 A、無棋步、in_progress、勝方空值。
- **必須不變**：席位仍恰好 A、B。
- **預期 Red**：第二次準備成功後 savedGame 仍空。
- **需求依據**：FR-003、FR-015

#### BE-01 Bearer 建房分配原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房回傳未綁定原分頁的席位。
- **前置條件**：環境「資料庫、時間、識別值」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000011", "nickname":"小明"}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201，房碼非空，狀態 waiting，房內只有小明紅席，youMemberId 等於小明的成員 ID。
- **必須不變**：無，輸入前沒有此房的可讀狀態。
- **預期 Red**：201，但 youMemberId 與唯一席位 ID 不同。
- **需求依據**：FR-001、US1-1

#### BE-02 競爭最後可用席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同房第三席被接受。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小華、小美以各自 Bearer 同時用回傳房碼送 {"operationId":"00000000-0000-4000-8000-000000000012", "code":"〈房碼〉", "nickname":"小華"}、{"operationId":"00000000-0000-4000-8000-000000000013", "code":"〈房碼〉", "nickname":"小美"}。
- **觀測通道**：兩份 HTTP 回應；完成後首次 `members(roomId)`。
- **預期輸出**：恰好一個 201，另一個 409 ROOM_FULL。保存恰好兩席。
- **必須不變**：原小明 ID 與紅席維持。
- **預期 Red**：兩份皆 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 加入重送回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止回應遺失後重送重新分配席位。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小華用原房碼送 {"operationId":"00000000-0000-4000-8000-000000000014", "code":"〈房碼〉", "nickname":"小華"}，丟棄第一次客戶端收到的回應後，原 Bearer 重送同請求。
- **觀測通道**：收集兩份 HTTP 回應及唯讀 members。
- **預期輸出**：兩次 201 且 receipt 完全相同，兩次 B 席 ID 相同，存量只有二席。
- **必須不變**：小明席位不變。
- **預期 Red**：重送回 ROOM_FULL。
- **需求依據**：FR-016

#### BE-04 兩席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備換掉已確認的棋局。
- **前置條件**：Fixture「API 雙席等候房」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000015"}；小華以 {"operationId":"00000000-0000-4000-8000-000000000016"} 重疊送兩次。
- **觀測通道**：三份 HTTP 回應及唯讀 savedGame。
- **預期輸出**：小明回應只有自己準備且 game 為空；小華兩次取得同收據，同一個已保存的 game ID；空盤、下一手 1、先手小明。
- **必須不變**：兩人暱稱與席位不變。
- **預期 Red**：兩次準備回不同 game ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子保存且換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法棋子未按重力及回合保存。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000017", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：200，lastMove 為紅第 1 欄底列第 1 手，moveCount=1，turnNumber=2，輪到小華，持久層只有第 1 手第 1 欄。
- **必須不變**：game.id、先手與原結果 in_progress 相同。
- **預期 Red**：回應或持久層棋步未出現；畫面以回應顯示手數仍為 0。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-06 相同棋步重疊只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同操作雙提交重複入帳。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明以相同原 Bearer 重疊送兩次 {"operationId":"00000000-0000-4000-8000-000000000018", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":3}。
- **觀測通道**：兩份 HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：兩份皆 200，receipt 等同；棋步恰好第 1 手第 3 欄；moveCount=1 且輪到小華。
- **必須不變**：game.id 與先手相同。
- **預期 Red**：持久層手數為 2。
- **需求依據**：FR-016、SC-003

#### BE-07 拒絕錯玩家的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受錯玩家的落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000027", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕錯手數的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受錯手數的落子。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000028", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":2}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕滿欄的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受滿欄的落子。
- **前置條件**：Fixture「API 空盤」。依序交替合法落第 1 欄 6 手
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000029", "gameId":"〈原棋局 ID〉", "turnNumber":7, "columnNumber":1}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受越界的落子。
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明 送 {"operationId":"00000000-0000-4000-8000-000000000030", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":8}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕已終局的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止接受已終局的落子。
- **前置條件**：Fixture「API 七手終局」
- **輸入**：小華 送 {"operationId":"00000000-0000-4000-8000-000000000031", "gameId":"〈原棋局 ID〉", "turnNumber":8, "columnNumber":2}。
- **觀測通道**：HTTP 回應。首次以 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)` 唯讀；先讀後才允許別的操作。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：已確認棋步及手數維持前置值。 原結果及勝方不變。
- **預期 Red**：200 且保存多一手。
- **需求依據**：FR-005、US1-5

#### BE-12 等候離房清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候離房後沿用舊準備狀態。
- **前置條件**：Fixture「API 雙席等候房」。小明用操作 40 準備。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000041"}。
- **觀測通道**：離房回應及首次唯讀 members；確認後小美由原房碼加入。
- **預期輸出**：200，離房快照為 null，離房後只留小明且 ready=false；小美以同碼取得已釋席。
- **必須不變**：小明仍保有原 ID 與紅席。
- **預期 Red**：小華離房成功但小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-13 最後一席離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止舊房碼讓其他人重開舊房。
- **前置條件**：Fixture「API 單席等候房」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000042"}；小美送 {"operationId":"00000000-0000-4000-8000-000000000043", "code":"〈房碼〉", "nickname":"小美"}。
- **觀測通道**：離房與加入 HTTP 回應。
- **預期輸出**：離房 200 且 room=null；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，原席位正是要移除的對象。
- **預期 Red**：離房成功後小美以舊碼得到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-14 連四方向與滿盤優先序

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局結果與最後一手達成的條件不符。
- **前置條件**：Fixture「API 空盤」
- **輸入**：各組重建空盤。依「棋步資料」的欄序交替送出，奇數手小明、偶數手小華，operationId 末 12 位為 200 加手數，各組隔離。
- **觀測通道**：每手 HTTP 回應，最後一手後首次唯讀 savedGame。
- **預期輸出**：前綴各手 in_progress；最後一手的手數、result 與勝方等於「棋步資料」，終局回應的 currentMemberId、turnNumber 皆 null。
- **必須不變**：每組的既有棋步前綴保持原欄序。
- **預期 Red**：最後一手已連四且滿盤，卻保存 draw。
- **需求依據**：FR-006、US1-6

#### FE-01 兩頁從建房玩到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人公開路徑
- **意圖**：防止兩個獨立頁面無法共同完成同一棋局。
- **前置條件**：Fixture「獨立首頁」。使用小明、小華兩頁。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱「小明」並按「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」及小明看到的房碼，按「加入房間」。
  3. 小明、小華依序按「準備」。
  4. 按確認次序，小明點第 1 欄，小華點第 2 欄，交替直到第 7 手。每手等對方讀到該手後才走下一手。
- **觀測通道**：雙頁可見座位、房碼、盤面、手數、行棋提示、勝方、各欄可用性；真 HTTP 往返。
- **預期輸出**：
  1. 小明以紅席等候，看到非空房碼。
  2. 兩頁房碼一致，顯示小明及小華，自己的席位不同。
  3. 雙頁同一個 7 欄 × 6 列空盤，只有小明可落子。
  4. 每手兩頁新棋與手數相同，行棋者輪換；第 7 手小明在第 1 欄底列至第 4 列直連四，兩頁顯示「小明獲勝」，所有欄均停用。
- **必須不變**：入房後兩人暱稱及座位在開局及終局時維持原值。
- **預期 Red**：最終小明已下第 7 手時，小華仍看到進行中。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到較舊快照不能覆蓋新盤

- **類型**：TDD Slice
- **介面／seam**：F2／同房棋盤公開同步路徑
- **意圖**：防止舊回應覆蓋已確認第 2 手。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：暫留空盤同步回應。小明點第 1 欄，小華點第 2 欄。兩頁確認第 2 手後送回暫留的同房空盤回應。
- **觀測通道**：兩頁新棋、手數與回合。
- **預期輸出**：暫留的回應一到且下一份同步回應尚未交付時，兩頁第 1 欄底列紅、第 2 欄底列黃、已下 2 手，輪到小明。
- **必須不變**：舊回應抵達前的確認盤與回合不變。
- **預期 Red**：收到舊回應後出現空盤或誤顯示手數。
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式仍可落子

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單
- **意圖**：防止線上模式讓既有模式不可行棋。
- **前置條件**：Fixture「獨立首頁」
- **輸入**：在各自新頁分別進入「同機雙人」和「人機對戰」，首手按第 1 欄。
- **觀測通道**：兩頁模式、盤面與操作可用性。
- **預期輸出**：同機第 1 欄落一紅棋並輪到黃方；人機模式先收下玩家第 1 欄，電腦行棋期間停用玩家欄，首次電腦回應確認後換回玩家。
- **必須不變**：已落定的玩家紅棋保持於底列第 1 欄。
- **預期 Red**：其中一個模式按第 1 欄後沒有玩家棋子。
- **需求依據**：FR-017、US1-8

#### FE-04 線上盤採用設計配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上盤失去可辨識的桌遊外觀。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明按第 1 欄，小華按第 2 欄。
- **觀測通道**：可見棋盤、棋色、背景與已計算的字體。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，系統 sans-serif 字族；欄位可聚焦，座位有文字名稱。
- **必須不變**：兩頁確認後各自暱稱仍相同。
- **預期 Red**：黃色棋以紅色呈現。
- **需求依據**：FR-018、US1-8

#### NV-01 確認成功後對手兩秒內看見

- **類型**：NFR 驗證
- **介面／seam**：F2、B2、B3／兩前景頁面真實落子及同步
- **意圖**：防止本機雙頁在確認後超過 2 秒才同步盤和回合。
- **前置條件**：Fixture「瀏覽器空盤」及環境「本機同步量測」。
- **量測步驟**：在 3 間獨立房中各交替落 6 手，欄序 1、2、1、2、1、2。共同單調時間來源記錄落子方成功確認時刻，以及對手首次同時看到該手與新回合的時刻。等待該手完成才提交下一手。
- **觀測通道**：落子成功確認及對手可見棋子、手數與回合，18 筆時間差。
- **通過門檻**：18 筆全部小於或等於 2.000 秒；缺一筆視為失敗。
- **執行時機**：US1 的前端案例完成後。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證。

#### DB-03 單獨同步在 5 秒前後判定暫離

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止暫離門檻把等於 5 秒排除。
- **前置條件**：Fixture「資料層空盤」。環境「資料層隔離」。
- **輸入**：各自重建後讓小華在 T0 + 4.999999 秒及 T0 + 5 秒同步，固定小明最後在線為 T0。
- **觀測通道**：sync 所回 Membership 及唯讀 members。
- **預期輸出**：前者 playing，後者 paused，兩次均只續期小華。
- **必須不變**：小明的 lastSeenAt=T0；原盤與結果相同。
- **預期 Red**：恰好 5 秒仍回 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-04 已到期小明同步的到期效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步漏掉應在本交易保存的到期處理。
- **前置條件**：Fixture「資料層空盤」。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明於 T0 + 30 秒以 `sync(R, TA, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：小明首次送出的同步完成後保存 timeout、勝方 B，原身分讀到該終局。
- **必須不變**：A 最後在線 T0，B 是 T0 + 26 秒，棋步不變。
- **預期 Red**：小明同步獲回房但 lastSeenAt 被改到 T0 + 30 秒。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 仍在線小華同步的到期效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止同步漏掉應在本交易保存的到期處理。
- **前置條件**：Fixture「資料層空盤」。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：仍在線小華於 T0 + 30 秒以 `sync(R, TB, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：小華同步完成時保存 timeout、勝方 B；B 的最後在線更新到 T0 + 30 秒。
- **必須不變**：A 最後在線 T0，棋步不變。
- **預期 Red**：小華同步回房時 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 已到期小明落子仍須提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕落子同時遺漏應提交的到期裁定。
- **前置條件**：Fixture「資料層空盤」。小明先手。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明呼叫 `play(R, TA, 操作 66, H5, 原棋局 ID, 1, 1, T0 + 30 秒)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：提交後首次端點讀得 timeout 且勝方 B，沒有成功棋步。
- **必須不變**：棋步仍空，A 與 B 的最後在線分別是 T0 與 T0 + 26 秒。
- **預期 Red**：落子被拒，但另連線首先讀到 in_progress。
- **需求依據**：FR-009、FR-010、FR-016、US2-4

#### DB-07 仍在線小華落子仍須提交到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕落子同時遺漏應提交的到期裁定。
- **前置條件**：Fixture「資料層空盤」。另建相同空盤但開局首手來源固定 1，故輪到小華。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：仍在線小華呼叫 `play(R, TB, 操作 67, H5, 原棋局 ID, 1, 1, T0 + 30 秒)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：提交後首次端點讀得 timeout 且勝方 B，沒有成功棋步。
- **必須不變**：棋步仍空，A 與 B 的最後在線分別是 T0 與 T0 + 26 秒。
- **預期 Red**：落子被拒，但另連線首先讀到 in_progress。
- **需求依據**：FR-009、FR-010、FR-016、US2-4

#### DB-08 已到期小明離房時保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止主動離房覆蓋同時應確定的逾時勝負。
- **前置條件**：Fixture「資料層空盤」。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：已到期小明呼叫 `leave(R, TA, 操作 68, H6, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：保存結果 timeout，勝方為 B；棋步清單唯讀。
- **必須不變**：棋步仍空，小明仍在有效席位且 lastSeenAt=T0，小華 lastSeenAt=T0 + 26 秒。
- **預期 Red**：首讀 result=resignation 且勝方為離房者的對手。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-09 仍在線小華離房時保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止主動離房覆蓋同時應確定的逾時勝負。
- **前置條件**：Fixture「資料層空盤」。兩人最後確認時間皆 T0。環境「資料層隔離」中，只於 T0 + 26 秒讓小華用 TB 呼叫 `OnlineRoomStore.sync(R, TB, Clock)`。確認 savedGame 仍為 in_progress 後推進到 T0 + 30 秒。 期間沒有 HTTP、分頁、排程及其他房間寫入。
- **輸入**：仍在線小華呼叫 `leave(R, TB, 操作 69, H6, Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：保存結果 timeout，勝方為 B；棋步清單唯讀。
- **必須不變**：棋步仍空，逾期小明未續期；小華的已釋席紀錄無法從 members 讀取。
- **預期 Red**：首讀 result=resignation 且勝方為離房者的對手。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-10 定時評估單獨裁定兩人到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止沒人同步時無法保存作廢。
- **前置條件**：Fixture「資料層空盤」。隔離所有玩家請求，雙方最後在線 T0，先驗 savedGame=in_progress。
- **輸入**：推進到 T0 + 30 秒，僅呼叫一次 `assessRooms(Clock)`。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。
- **預期輸出**：首次保存結果 void、勝方空值。
- **必須不變**：兩人最後在線均 T0，棋步保持空。
- **預期 Red**：沒有同步時 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 一人逾時後等待對手返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止仍可重連但未返回的席位提早獲勝。
- **前置條件**：Fixture「資料層空盤」。小華只在 T0 + 10 秒以 TB 同步一次。環境「資料層隔離」。
- **輸入**：T0 + 30 秒由小明 TA 同步；首次唯讀後，在 T0 + 31 秒由小華 TB 同步。
- **觀測通道**：回傳或拒絕；命令結束後另一連線先讀 `savedGame(R)`，再讀 `members(R)`。 每次 sync 後各讀一次。
- **預期輸出**：小明同步回 paused，首讀 savedGame 仍是 in_progress 且勝方為空；其後小華同步保存 timeout、勝方 B。
- **必須不變**：小明 lastSeenAt 保持 T0，原棋步清單保持空。
- **預期 Red**：小明同步後首次唯讀已出現 timeout。
- **需求依據**：FR-010、US2-4

#### DB-12 合法行棋不會更新在線時間

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`members`
- **意圖**：防止合法落子偷偷延長操作者續局的期限。
- **前置條件**：Fixture「資料層空盤」及環境「資料層隔離」，兩人最後在線為 T0。
- **輸入**：R 房小明以 TA、操作 72、H5、原棋局 ID、手數 1、欄 1、Instant T0 + 4 秒呼叫 `play`。
- **觀測通道**：play 的原收據、另一連線第一次唯讀 `members(R)`；觀測前沒有同步或排程。
- **預期輸出**：有效棋步回第 1 手第 1 欄。
- **必須不變**：小明與小華的 lastSeenAt 各為 T0。
- **預期 Red**：落子確定後小明的 lastSeenAt 為 T0 + 4 秒。
- **需求依據**：FR-010

#### BE-15 對局離房認輸並保留收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止主動離開未記錄對手勝出。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明同一 Bearer 先後兩次送 {"operationId":"00000000-0000-4000-8000-000000000080"}。
- **觀測通道**：兩份離房回應；首次離房完成先唯讀 savedGame 再送第二次。
- **預期輸出**：兩次 200、room=null 且同一收據；首次 savedGame 結果 resignation、勝方小華。
- **必須不變**：已確認棋步及手數維持前置值。
- **預期 Red**：離房成功，首次 savedGame 結果仍為 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-16 對手正好暫離時拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止仍在線當前玩家趁對手暫離行棋。
- **前置條件**：Fixture「API 一手盤」。小華為當前玩家，兩人最後在線均為 T0。於 T0 + 4 秒僅小華同步。固定 T0 + 5 秒，關閉所有分頁輪詢。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000081", "gameId":"〈原棋局 ID〉", "turnNumber":2, "columnNumber":2}。
- **觀測通道**：HTTP 回應、唯讀 savedGame、members。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：已確認棋步及手數維持前置值。 結果原為 in_progress 不變，小華 lastSeenAt=T0 + 4 秒。
- **預期 Red**：回應 200，保存新棋步。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-17 到期邊界由小明送出合法棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效時仍接受原本合法的棋步。
- **前置條件**：Fixture「API 空盤」。輪到小明，兩席最後在線 T0。小華只在 T0 + 26 秒以原席憑證雜湊呼叫 OnlineRoomStore.sync。到 T0 + 30 秒只允許目標 HTTP 請求。
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000082", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應；先以 savedGame、members 取首筆唯讀。
- **預期輸出**：到期之席的落子遭拒，沒有新增棋步；首次保存的結果 timeout，勝方小華。
- **必須不變**：棋步仍空，兩人不因落子續期。
- **預期 Red**：200 且保存新棋步。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-18 到期邊界由小華送出合法棋步

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效時仍接受原本合法的棋步。
- **前置條件**：Fixture「API 空盤」。先手來源固定小華，輪到小華，兩席最後在線 T0。小華只在 T0 + 26 秒以原席憑證雜湊呼叫 OnlineRoomStore.sync。到 T0 + 30 秒只允許目標 HTTP 請求。
- **輸入**：小華送 {"operationId":"00000000-0000-4000-8000-000000000083", "gameId":"〈原棋局 ID〉", "turnNumber":1, "columnNumber":1}。
- **觀測通道**：HTTP 回應；先以 savedGame、members 取首筆唯讀。
- **預期輸出**：拒絕落子，沒有新增棋步；首次保存的結果 timeout，勝方小華。
- **必須不變**：棋步仍空，兩人不因落子續期。
- **預期 Red**：200 且保存新棋步。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-19 到期身分不能續期

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止正好到期的原分頁被重新授予操作資格。
- **前置條件**：Fixture「API 空盤」。小明最後在線 T0，小華僅於 T0 + 26 秒以原席憑證雜湊呼叫 OnlineRoomStore.sync。到 T0 + 30 秒只允許小明同步。
- **輸入**：小明使用原 Bearer 送無 body 同步。
- **觀測通道**：回應及首次 savedGame、members。
- **預期輸出**：200，canAct=false、小明 presence=expired，返回並保存 timeout，勝方小華。
- **必須不變**：小明 lastSeenAt=T0，棋步不變。
- **預期 Red**：200 且 canAct=true。
- **需求依據**：FR-010、US2-4

#### BE-20 重啟後期限內回原棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟遺失最後確認棋局。
- **前置條件**：Fixture「API 一手盤」。T0 + 26 秒只以小華憑證雜湊呼叫 OnlineRoomStore.sync，使用原資料庫重啟。小美只持房碼。
- **輸入**：在 T0 + 29.999999 秒小明用原 Bearer 送無 body 同步，小美用自己的 Bearer 送同房無 body 同步。
- **觀測通道**：重啟後先唯讀 savedGame、members；再讀兩份 HTTP 回應。
- **預期輸出**：小明 200 且原 ID、原席與 game ID 相同，playing、moveCount=1、currentMemberId=小華；小美 403 ROOM_FORBIDDEN，未取得房內快照。
- **必須不變**：棋步第 1 欄底列紅棋，先手，結果 in_progress 與原值相同。
- **預期 Red**：原玩家重啟後拿到空盤。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 到期離房不覆蓋勝方

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止同時應確定逾時時，被離房操作覆寫為認輸。
- **前置條件**：Fixture「API 空盤」。小明最後在線 T0，小華在 T0 + 26 秒同步一次。於 T0 + 30 秒建立各自獨立樣本，分別由小明和小華送請求。
- **輸入**：兩組各用本人原 Bearer 送 {"operationId":"00000000-0000-4000-8000-000000000087"}。
- **觀測通道**：HTTP 回應；首次 savedGame、members。
- **預期輸出**：逾期小明受拒；在線小華離房可成功；兩組保存的結果均為 timeout，勝方小華。
- **必須不變**：棋步仍空，逾期小明沒有更新最後在線。
- **預期 Red**：在線小華離房被記為 resignation，且小明反而獲勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-05 一手後斷線、原席續局及到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2、B3、D3／原分頁斷線與返回
- **意圖**：防止兩名玩家無法在可重連情境保持同一盤。
- **前置條件**：Fixture「瀏覽器空盤」。環境「時間」及「瀏覽器斷線控制」。
- **輸入**：
  1. 兩組獨立房中小明都點第 1 欄。兩頁確認後，以 T0 為小明最後在線，隔離小明分頁。
  2. 兩組在 T0 + 5 秒讓小華同步。
  3. 第一組讓小華在 T0 + 26 秒同步，於 T0 + 29 秒恢復小明連線並重整原頁。
  4. 第二組只讓小華於 T0 + 26 秒同步，到 T0 + 30 秒由小華同步，再恢復並重整小明原頁。
- **觀測通道**：雙頁可見狀態、盤、手數、回合、座位、按鈕及勝方。
- **預期輸出**：
  1. 兩頁同一手，第 1 欄底列紅，輪到小華。
  2. 小華顯示「等待重連」，棋盤鎖定。
  3. 小明仍在原紅席、原房且盤保持一手；兩頁恢復對局且只可由小華行棋。
  4. 小華看見自己因對手重連逾時而獲勝，棋盤鎖定。原逾時頁只能讀原裁定，沒有操作資格。
- **必須不變**：各組已落定的第 1 手在暫停、續局、到期後保持。
- **預期 Red**：第一組小明提早返回卻在原房看到空盤。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-06 主動離開顯示認輸勝方

- **類型**：TDD Slice
- **介面／seam**：F3、F2、B3／離開確認及對手結果
- **意圖**：防止認輸未顯示在仍留房玩家的棋盤。
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁面可見勝方及欄位可用性。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停止落子。
- **必須不變**：原空棋盤保留。
- **預期 Red**：小華頁仍顯示輪到玩家並可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-07 驗證。

#### BE-22 合法聊天保存原文和發訊者

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法聊天未以發訊者原樣保存。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小明送 {"operationId":"00000000-0000-4000-8000-000000000090", "messageText":"<b>將軍</b>"}，小華送 {"operationId":"00000000-0000-4000-8000-000000000091", "messageText":"收到"}。
- **觀測通道**：送出回應；小華首先 GET，另唯讀檢查 members、savedGame，並比對兩次 POST 回傳的回合與原回合。
- **預期輸出**：兩次 200。GET 回兩則，依序為序號 1 小明原字串與序號 2 小華「收到」。
- **必須不變**：第一手、輪替與棋局結果不變；兩席 lastSeenAt 皆 T0。
- **預期 Red**：讀回內容為「將軍」且標記被剝除。
- **需求依據**：FR-010、FR-012、FR-014、FR-015、US3-1、US3-3

#### BE-23 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規內容寫入聊天。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華以操作 123 傳 messageText 為兩個 ASCII 空白。
- **觀測通道**：HTTP 回應；小明先 GET。
- **預期輸出**：400 MESSAGE_BLANK，沒有新增訊息。
- **必須不變**：原清單恰好仍只有序號 1 的小明原訊息。
- **預期 Red**：200 且清單多一筆。
- **需求依據**：FR-013、US3-2

#### BE-24 拒絕超過 100 碼位訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規內容寫入聊天。
- **前置條件**：Fixture「API 一則訊息」。
- **輸入**：小華以操作 124 傳 messageText 為101 個 😀。
- **觀測通道**：HTTP 回應；小明先 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG，沒有新增訊息。
- **必須不變**：原清單恰好仍只有序號 1 的小明原訊息。
- **預期 Red**：200 且清單多一筆。
- **需求依據**：FR-013、US3-2

#### BE-25 允許恰好 100 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數上限依 UTF-16 單元誤拒合法文字。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華用操作 125 送 messageText 為 100 個 😀；以獨立房另測 99 個。
- **觀測通道**：HTTP 回應；小明先 GET。
- **預期輸出**：兩份各自為 200 且只保存一筆，原字串長度分別為 100 與 99 個碼位。
- **必須不變**：原有第一手及回合保持。
- **預期 Red**：100 個 😀 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-013

#### BE-26 房外無法讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外訪客取得房內聊天能力。
- **前置條件**：Fixture「API 一則訊息」。小美只有房碼和自己的 Bearer。
- **輸入**：小美送請求，不含 body。
- **觀測通道**：訪客 HTTP 回應；小明立即 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原房訊息。
- **必須不變**：小明查到的訊息恰好維持原有的一筆。
- **預期 Red**：訪客回 200。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-27 房外無法寫取訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的房外訪客取得房內聊天能力。
- **前置條件**：Fixture「API 一則訊息」。小美只有房碼和自己的 Bearer。
- **輸入**：小美送請求，{"operationId":"00000000-0000-4000-8000-000000000127", "messageText":"房外寫入"}。
- **觀測通道**：訪客 HTTP 回應；小明立即 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含原房訊息。
- **必須不變**：小明查到的訊息恰好維持原有的一筆。
- **預期 Red**：訪客回 200。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-28 聊天重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同步重送產生重複聊天訊息。
- **前置條件**：Fixture「API 一手盤」
- **輸入**：小華以原 Bearer 重疊送兩次 {"operationId":"00000000-0000-4000-8000-000000000128", "messageText":"同一則"}。
- **觀測通道**：兩份 HTTP 回應；小明首先 GET。
- **預期輸出**：兩份原收據相同、序號 1；小明讀到恰好一筆「同一則」。
- **必須不變**：已落棋步與回合維持原值。
- **預期 Red**：讀到 2 筆「同一則」。
- **需求依據**：FR-016

#### BE-29 到期玩家聊天遭拒且保留裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止過期席位仍能發送訊息。
- **前置條件**：Fixture「API 一則訊息」。小明最後在線 T0，小華只在 T0 + 26 秒同步。T0 + 30 秒關閉分頁輪詢。
- **輸入**：到期小明用原 Bearer 送 {"operationId":"00000000-0000-4000-8000-000000000129", "messageText":"過期後送出"}。
- **觀測通道**：HTTP 回應，先讀 savedGame、members，再以小華做唯讀 GET。
- **預期輸出**：到期之席遭拒，回應不提供成功收據；首讀保存 timeout、勝方小華；一則訊息仍存。
- **必須不變**：雙方原 lastSeenAt、已確認首手與原訊息清單維持。
- **預期 Red**：回 200 且聊天新增一則。
- **需求依據**：FR-010、FR-013、FR-016

#### BE-30 在線玩家到期時聊天不覆蓋裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止有合法席位發訊息時遺漏已應保存的到期裁定。
- **前置條件**：Fixture「API 一則訊息」。小明最後在線 T0，小華僅於 T0 + 26 秒同步。T0 + 30 秒關閉分頁輪詢。
- **輸入**：仍在線小華送 {"operationId":"00000000-0000-4000-8000-000000000130", "messageText":"先到此為止"}。
- **觀測通道**：HTTP 回應，先讀 savedGame、members，再以小華做唯讀 GET。
- **預期輸出**：首次唯讀保存 timeout、勝方小華；有會籍的小華可以聊天，GET 新增其序號 2。
- **必須不變**：雙方原 lastSeenAt、已確認棋步及原序號 1 保持。
- **預期 Red**：收到合法聊天後首讀仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-016

#### BE-31 重啟後讀回聊天序位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止服務重啟讓已確認訊息遺失或順序改變。
- **前置條件**：Fixture「API 一則訊息」。小華用操作 131 送「收到」。同資料庫重啟，維持 T0。
- **輸入**：重啟後小華以原 Bearer GET，同一時間不執行同步。
- **觀測通道**：HTTP 回應及原確認訊息回應。
- **預期輸出**：200，兩則依序號 1 小明、2 小華，內容等於重啟前。
- **必須不變**：原序位、發訊者與內容逐欄相等。
- **預期 Red**：重啟後 GET 只有一筆。
- **需求依據**：FR-015、SC-004、US3-1

#### FE-07 雙方聊天、訪客隔離與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B3、B4／三個獨立頁面
- **意圖**：防止同房聊天在原分頁重整後無法一致讀回。
- **前置條件**：Fixture「瀏覽器空盤」；小明在第 1 欄已落第一手；小美另外開新首頁。
- **輸入**：
  1. 小明在聊天輸入「<b>將軍</b>」並送出。
  2. 小華看到第一則後輸入「收到」並送出。
  3. 小美以原訪客 Bearer 向房間聊天的公開 GET 發出讀取；同時小華在未滿 30 秒重整原頁。
- **觀測通道**：三個獨立頁面可見訊息、發訊者及盤面回合，並觀察訪客 GET 的拒絕回應。
- **預期輸出**：
  1. 兩頁首筆均由小明發出，原字串是可見純文字，沒有新粗體元素。
  2. 兩頁依序顯示小明「<b>將軍</b>」、小華「收到」。
  3. 小美 HTTP 403 且頁面看到該房 0 則；小華重整後與小明的序位、發訊者、文字一致，原席與手數一致。
- **必須不變**：小明第一手與輪到小華的狀態，在聊天及重整前後一致。
- **預期 Red**：小華重整後只看見自己的訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機確認落子後 2 秒內對手看到棋步及新回合 | NFR 驗證 | NV-01 | 真雙頁逐手量測門檻，無人為延遲。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-13 |
| FR-003 | US1 | DB-02、BE-04、FE-01 |
| FR-004 | US1 | BE-05、FE-01、FE-02 |
| FR-005 | US1 | BE-05、BE-07、BE-08、BE-09、BE-10、BE-11、FE-01 |
| FR-006 | US1 | BE-14、FE-01 |
| FR-007 | US1 | BE-12、BE-13 |
| FR-008 | US2 | DB-08、DB-09、BE-15、BE-21、FE-06 |
| FR-009 | US2 | DB-03、DB-06、DB-07、BE-16、FE-05 |
| FR-010 | US2、US3 | DB-12、DB-03、DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-05、BE-22、BE-29、BE-30 |
| FR-011 | US2、US3 | BE-20、FE-05、FE-07 |
| FR-012 | US3 | BE-22、BE-30、FE-07 |
| FR-013 | US3 | BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、FE-07 |
| FR-014 | US3 | BE-22、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-05、DB-04、DB-05、DB-10、BE-20、BE-22、BE-31、FE-07 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-04、BE-06、DB-06、DB-07、DB-08、DB-09、BE-15、BE-17、BE-18、BE-21、BE-28、BE-29、BE-30 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-20、FE-05、BE-31、FE-07 |
| SC-005 | US3 | BE-26、BE-27、FE-07 |

- FR-002、FR-007、FR-016、SC-003 的房碼錯誤、清席或並發細節由後端直接取證，畫面案例保護同房及正常操作。
- FR-017、FR-018、SC-001、NFR-001、SC-002 由真瀏覽器保護，後端無法觀測使用者模式、樣式或畫面同步延遲。NFR-001 與 SC-002 同用 NV-01。

## 風險與未涵蓋

### 反向檢查與候選取捨

下表沿用「Seams」、案例欄位與「風險與未涵蓋」。各 ID 的案例含可重建前提及首次觀測。以下採用 candidates.md 中所有已知候選的效果與資料來源。research.md §3 的參考 Store 為低層公開入口，須重用原身分雜湊及房間交易。Domain 評估僅回記憶體效果，Service 需要未確認的 Spring 接線。這兩者均不能取代 Store 的首次持久觀測或 HTTP 的真實授權。只有 Store 唯讀的 members、moves、savedGame 可觀察所列效果而不改寫期限與終局。GET messages 唯讀範圍限訊息。

| 受保護結果與最小錯誤 | 會讓原斷言通過的其他寫入者 | 候選取捨、首讀及反例結果 |
| --- | --- | --- |
| 建房 HTTP 顯示小明，但交易未寫入席位 | 後續 join 或重送可寫入不同席位 | DB-01 第一個操作後以獨立連線 members，空清單即失敗。F1/HTTP 負責顯示及授權，Store.createRoom 缺收據，不能替代 registerRoom。 |
| 準備回空盤但漏存、重送時重新開局 | 其他 ready 或 createGame 補建 | DB-02 首次 savedGame 若空即失敗。BE-04 同時比較收據與 game ID。F1 仍核對雙頁一致，createGame 只產生棋局。 |
| 加入回正確回應卻多保存第三席，或重送分配另一席 | 離房可釋出多餘席位，其他加入可改席 | BE-02/03 在等待且固定 T0 關閉其他寫入；獨立 members 存量／原 ID 可發現。F1 不發直接競爭；Store.joinRoom 可保護持久化但不驗 HTTP，addMember 缺收據與准入。 |
| 等候離房顯示成功卻未清準備，或舊碼晚些仍可加入 | 新加入及重新準備可改旗標 | BE-12 先讀 members 原旗標，再由小美嘗試補席。BE-13 對閉房碼驗 404。Store.leave 可執行等候離房但不能代替 HTTP 確認權限與房碼。 |
| 回應顯示棋步但提交漏寫，或拒絕仍偷偷寫棋 | 後續落子可碰巧補相同落點，sync 可修復狀態呈現 | BE-05 至 BE-11 先唯讀 moves、savedGame；保存前綴或原結果不符即失敗。Offline Store.addMove 缺身份與時間，domain play 無交易；不替代 API。BE-06 對同操作鎖定一筆棋步及一份原收據。 |
| 完成最後一手卻未保存勝負，或稍後請求覆蓋前次裁定 | leave、assessRooms、後續落子或同步均可能重算 | BE-14 在固定 T0 首讀，漏存會是 in_progress。BE-11 在已終局送合法形狀的下一手，BE-21 保留到期裁定。FE-01 核對兩頁顯示。 |
| 同房較舊回應造成倒退 | 頁面再次輪詢可重繪新狀態 | FE-02 在舊回應第一次送達後、新同步回應前觀測；出現空盤即失敗。HTTP 不能直接驗 DOM。 |
| 5 秒界線錯後移；已暫停仍落子 | 首次觀測若先 sync 會拉回同一狀態 | DB-03 用隔離 sync 比較 4.999999 與 5 秒，BE-16 直接由合法當手玩家嘗試落子，首讀 savedGame 及 members；錯誤若存一手，BE-16 失敗。F3 顯示保留。 |
| 逾期方 A 同步只拒絕或只回正確狀態，未保存；曾過期的 A 被續期 | B 同步、定時 assessRooms、合法 play、leave、chat 可能先寫同一裁定 | DB-04 Store.sync 採原角色 TA、B 最近在線、A 到期；另一線首讀 savedGame、members 能抓漏保存及違規續期。同一 HTTP 由 BE-19 驗 200、原身分 canAct=false。Domain.checkIn 僅部分效果。 |
| 在線 B 同步未裁定 A，前次早到 A 的 sync 或排程補寫 | 同上，外加晚到的 A sync | DB-05 用 TB 而非 TA；B 無權改 A 原最後在線，自己可續期。DB-04 的 A 結果不能替代。B3 真實 HTTP 的返回呈現在 FE-05。 |
| A 到期、B 暫離且仍在期限內，錯誤提早讓 B 勝出 | B 後續 sync 會得到相同最終勝負而掩蓋過早裁定 | DB-11 在 A sync 和 B 真正返回間先讀 savedGame；若已為 timeout 即失敗。兩席到期且無玩家請求則 DB-10 驗 assessRooms 自己寫入 void。暫離仍可等待，但沒有公開唯讀 room status，無法以 savedGame 單獨證實其他操作有把 paused 存下。 |
| A 到期、輪 A，B 在線。拒絕落子卻漏存裁定 | sync 任一原席、排程、其他到期命令可補寫 | DB-06 直接以 TA、合法棋局、手數 1、欄 1、精確 Instant 執行 Store.play；首次 savedGame 仍 in_progress 即失敗。BE-17 驗原 Bearer HTTP 效果。Service.play 存在但不具已證明的背景隔離方式，addMove 與 OnlineRoom.play 均缺等價授權／交易期限。 |
| A 到期、輪 B，B 在線，合法落子漏寫裁定 | 同上，若換成 A 已被拒資格而沒有跑到 B 分支 | DB-07 保持 B 正當回合的 TB，首讀同時驗棋步不增加、B 沒續期且勝方為 B，與 BE-18 的 HTTP 雙層保護。不可用 DB-06 代替。 |
| 到期 A 離房拒絕時漏寫裁定，或把 A 當仍可認輸 | sync、排程、play、chat 可先寫 timeout | DB-08 直接 leave(R, TA…)；首讀沒有 timeout 或完成 resignation 即失敗；BE-21 原 Bearer HTTP 確認拒絕。domain resign 無活動資格和提交。 |
| B 在線離房時把 A 已應逾時改寫為 B 認輸 | 其他逾時寫入者會提前鎖定終局，迫使本來錯誤的路徑只退出 | DB-09 保留 TB 在線、A 到期而未裁定，先執行 Store.leave；首讀 resignation 即失敗。BE-21 同前提原 HTTP。對手沒到期的認輸仍保留 BE-15、FE-06。 |
| 排程只在有人同期 sync 時看似正確 | 玩家 sync、play、leave、chat 掩蓋漏掉的 assess | DB-10 只允許公開 assessRooms，savedGame 若為 in_progress 即失敗。此案不證明排程接線。 |
| A 到期送聊天室請求，拒絕正常、卻漏提交裁定 | schedule、sync、離房或落子可寫 timeout | BE-29 停止瀏覽器及所有其他請求、先讀 savedGame，再 GET。HTTP context 排程尚不可控，仍可能誤通過。已列為未證明，沒有具備原席角色、文字交易、保存皆等價的較小公開命令。 |
| B 在線送聊天室請求，文字正常寫入、卻漏裁定 A | 同上，但 B 合法發訊不同於 A 拒絕；錯用 A 用例不會驗 B 的成功寫入 | BE-30 首讀順序同上並比較新序號、原時間。仍受排程干擾，保留整合案及限制。GET messages 只能觀測保留，不能執行裁定。 |
| 過期返回後續期，結果被另一玩家覆蓋；或重啟用新狀態掩蓋漏持久化 | 重啟後首次 sync 可建立新的快照 | DB-04/05 的 members 讀到 A 改時間即失敗。BE-20 重啟先唯讀，才讓原 B／A 成員同步；盤值、原席或手數變更皆失敗。BE-31 重啟先 GET。 |
| 聊天正確回覆但訊息漏存、重排、被違規內容新增，或更動既有棋步 | 重送、同步或其他玩家發訊可使畫面稍後正確 | BE-22 至 BE-28 首次用唯讀 GET 及 savedGame（需要觀測棋步時），不靠重送修復。FE-07 核對 DOM 與實際頁面隔離範圍，合法次序由服務端確認。 |
| 既有模式可點卻沒落子；兩前景頁面延遲超標 | 單看最後畫面容易通過 | FE-03 以合法棋步與換回玩家檢查，NV-01 記錄確認及對手首次可見的時點。FE-04 以樣式查值，後端不能替代。 |

### 逐條驗證紀錄

1. Rule 1：逐列比對 F1–F4、B1–B4、D1–D4 的名稱、類型與組別。採用 research.md §4 的原命令。
2. Rule 2：開局、棋步、續局、聊天依故事順序交付。BE-16 至 BE-19 的時間前置使用已驗的 Store.sync，HTTP sync 依自身案例驗證。每個故事僅一個 Acceptance Journey。
3. Rule 3：逐一核對公開入口、候選角色、原授權、首次觀測、可用時點及可確認能力。D4 沒有公開資料方法，保留 GET 取證。
4. Rule 4：逐一核對輸入、可斷言的結果、必須不變、預期 Red 與干擾。另以 DB-12 防止 BE-05 固定時間時偵測不到成功落子會續期的錯誤。
5. Rule 5：狀態與欄位來源為規格、OpenAPI、資料規劃及 UI 規劃。遇同時可能含多種拒絕的期限案例只斷言受拒及到期副作用。沒有新增阻礙必要斷言的語意未決項目。
6. Rule 6：比對全部 18 個 FR、1 個 NFR、5 個 SC 與三個故事共 15 個驗收情境。保留規格列明的範圍排除。
7. Rule 7：每案例可從隔離資料源重建；時間、首手與回傳的識別值均有來源。
8. Rule 8：案例及 Fixture 使用公開 HTTP、Store、可見畫面或公開回傳值。未用測試框架 API 指定實作。

### 未涵蓋範圍

- 覆蓋保存但未證明寫入方的 HTTP 案例包括 BE-16 至 BE-21、BE-29、BE-30。即使首讀早於任何後續用戶請求，排程仍可在固定時間點先提交。DB-03 至 DB-11 的無 HTTP 隔離可證明列出的 Store 交易效果，保留 HTTP 的授權和傳輸測試。
- research.md §3–4 的參考紀錄沒有完整應用，精密注入時鐘、HTTP 排程啟用及交易接線尚待驗證。測試執行結果不能由規劃推定。
- B4 的公開入口僅有 HTTP；沒有證據可獨立叫出等價聊天命令，也未查證 HTTP context 可禁止排程。BE-29、BE-30 首讀只證明當下已保存的結果，排程可能先寫。要證明聊天自己的交易確實先裁定，需要排程控制或寫入來源證據。保留聊天與逾時整合。
- `OnlineRoomStore.members` 只回有效席位；離房成功後無從以該讀取路徑證明已釋席成員時間確切未變。可觀察結果為對手紀錄、原棋步及唯一終局。
- 參考沒有既有人機的選棋細節。FE-03 核對既有公開模式、合法落子及回合，尚無法驗證原策略的完整等價。
- 規格沒有指定重疊的多種拒絕理由優先順序。BE-17、BE-18、BE-21、BE-29 以可核對的授權和以不生效、保留資料及應保存的獨立裁定驗證，待補具體優先序才固定更多錯誤碼。
- 真 MySQL、HTTP、頁面及 NFR 測試均為待實作。測試計劃格式查核不能驗證這些行為。
