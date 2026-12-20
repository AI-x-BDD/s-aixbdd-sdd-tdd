# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單依規格排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、棋局、落子及雙頁同步 |
| 2 | US2 離線後在期限內續局 | US1 | 用已確認棋步及原身分驗證期限、離開和復原 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 以同房雙人、原頁重整及逾期行為驗證持久化與操作權限 |

- US1 的同步建立一般更新路徑，US2 再驗證有時間影響的同步。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／Spring Boot Test，真 MySQL 8.4，HTTP 與 Store 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Playwright Chromium 雙頁與瀏覽器交錯回應 | `npm --prefix connect-four/frontend run test:e2e` |

HTTP 回應欄位以 OpenAPI 為準，Store 觀測值採 `research.md` §3 所列參考宣告。所有 seam 均待實作，最早在首次使用它的案例可用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| Seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`joinRoom`、`ready`、`play`、`leave`、`sync`、`assessRooms` | D1、D2、D3 | 真資料庫中的授權條件、交易提交、棋步、期限與裁定；各命令能觸發的狀態不同 | HTTP 認證、參數映射與錯誤碼 |
| `OnlineRoomStore.members`、`moves`、`savedGame` | D1、D2、D3 | 跨連線唯讀觀測席位、最後在線、棋步及已保存裁定 | 無法行棋、續期或裁定；沒有房間狀態或聊天的等價唯讀證據 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | 建房、准入、準備的對外授權、競爭與重送 | 畫面狀態及定時評估 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2、D3 | 落點、回合、拒絕、期限競合、贏法與收據接線 | 單靠拒絕回應無法證明已提交的裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | 原憑證續局、釋位與終局的 HTTP 接線 | 同步可能續期或寫入裁定，無法作為期限副作用的首次唯讀取證 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4、D3 | 授權、排序、重送、非法文字及讀取的無副作用 | 僅 GET 聊天不足以驗證裁定或在線時間，也無已知等價 Store 發送入口 |
| 從「線上雙人」建房、加入、準備與選欄；模式選單 | F1、F2 | 畫面同步、可操作性、鎖盤、舊回應、配色和既有模式 | Store 實際寫入者、毫秒級期限競爭 |
| 「離開房間」、中斷及原頁重整 | F3 | 本人恢復、等待與終局的呈現 | 首次提交來源、HTTP 拒絕後的保存時點 |
| 聊天輸入區及訊息清單 | F4 | 暱稱、文字節點、順序及提示 | 交易插入、重送及 HTTP 房外權限的所有變體 |

期限候選依 `research.md` §3–4 與 `plan.md` B3。畫面會自動輪詢，無法單獨歸因。服務的 `play`、`leave`、`sync` 接收 authorization，使用中的 HTTP 啟動方式會載入 online 排程；沒有資料證明能以同等接線停排程。Store 的相應方法以原席位憑證摘要與同一資料庫執行，個別案例在未啟動 HTTP 的環境比較直接交易。領域 `play`、`resign`、`evaluate`、`checkIn`、`finish` 能重現部分狀態規則，缺少實際授權與保存。低階 `addMove` 可寫棋步但跳過同一行棋命令。直接 `assessRooms` 測定時評估本身，也可能替前述命令補寫，必須在命令歸因的首讀之後才使用。

## 測試資料與環境

### 環境

- **資料庫**：每案全新 MySQL 8.4 `connect_four_test`，套用 Flyway。需要重啟的案例只重啟服務，保留同一個資料庫與原身分。測試服務使用隔離埠 8194、5194，後端整合也可用隔離動態埠。
- **時間**：後端每案的 T0 固定 UTC 2026-12-13 00:00:00，除指定推進外維持 T0。Store 直接交易採對應的 Clock 或 Instant。精準時序案先完成資料遷移，再於 HTTP context 停止後建立業務前置，直到首讀期間只由案例指定命令寫入。HTTP 期限整合案採 `research.md` §4 的 `advance(Duration)`，排程可能存在。瀏覽器延遲量測用同機單調時鐘及兩個前景頁面，無人工網路延遲。
- **身分**：小明、小華、小美、小傑使用彼此獨立的憑證及瀏覽器情境。Store 使用相對應的已知不同憑證摘要。
- **先手**：固定抽籤結果為小明，替代分支明確指定為小華。
- **操作識別**：O<n> 表示 UUID `00000000-0000-4000-8000-` 加上 n 的 12 位十進位補零。相同 O<n> 為同一操作。H<n> 為本案例命令及內容對應的請求摘要，相同輸入沿用原摘要。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明，房碼 K7M4PX | D1 `createRoom` 用環境時間及小明憑證摘要，固定房與小明 UUID 為 O901、O902 | US1 DB-01 之後 |
| Store 雙席 | 小明和小華 | Store 單席 + 小華以 O903、O1、H1、T0 加入 K7M4PX | US1 DB-02 之後 |
| Store 空局 | 小明先手、雙方最後在線 T0，記開局棋局 ID | Store 雙席 + 小明、小華依序 `ready`，用各自摘要、O2、O3、H2、H3、T0，先手小明 | US1 DB-03 之後 |
| Store 一手 | 小明落第 1 欄第 1 列，小華下一手 | Store 空局 + 小明 `play` 用 O4、H4、開局棋局 ID、手數 1、欄 1、T0 | US1 DB-04 之後 |
| HTTP 單席 | 小明等候，記回應的房 ID、房碼、會員 ID | 小明 `POST /api/online/rooms`，暱稱小明、O1 | US1 BE-01 之後 |
| HTTP 雙席 | 小明和小華，記各自席位、會員 ID | HTTP 單席 + 小華 `POST /api/online/rooms/join`，房碼取自建房回應、暱稱小華、O2 | US1 BE-02 之後 |
| HTTP 空局 | 小明先手，記開局棋局 ID | HTTP 雙席 + 小明、小華各 `POST /api/online/rooms/{roomId}/ready`，O3、O4 | US1 BE-06 之後 |
| HTTP 一手 | 小明在第 1 欄第 1 列，小華下一手 | HTTP 空局 + 小明 `POST /api/online/rooms/{roomId}/moves`，棋局 ID、手數 1、欄 1、O5 | US1 BE-07 之後 |
| HTTP 一則聊天 | 小明的「你好」，棋盤仍一手 | HTTP 一手 + 小明 `POST /api/online/rooms/{roomId}/messages`，`messageText` 為「你好」，O90 | US3 BE-30 之後 |
| 雙頁開局 | 小明、小華雙頁同房，小明先手 | 左頁「建立房間」，右頁用顯示的「房碼」加入，兩頁各按「準備」 | US1 FE-01 之後 |
| 雙頁一手 | 已確認第 1 欄底格為小明，小華下一手 | 雙頁開局 + 小明操作第 1 欄，兩頁確認手數 1 | US1 FE-01 之後 |

**棋序**：欄由左至右 1–7；列由底往上 1–6。棋序由先手開始交替，每欄落在最低空格。七手 `1,2,1,2,1,2,1` 令先手在欄 1 列 1–4 直連四。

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

- 欄位等於指定值按 JSON 型別比對；棋盤按格、棋步及訊息依指定順序比較，成員集合依會員 ID 比較，不要求未指定排序。相同收據按欄位比對。非空 ID 或房碼取自首次回應。座位以各自回應的 `assignedSeat` 為準。
- 「保留」表示從指定觀測通道比對到原基線；「無訊息」表示沒有訊息內容或資料；「未落子」表示棋盤及已確認手數不變；「鎖盤」表示各欄均不可操作。
- 時間差採同一單調時鐘，2 秒內包含剛好 2 秒。畫面文字採實際可見內容，棋子座標依前述欄列，配色採瀏覽器計算樣式。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-011、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 開房席位可讀回

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止建房未保存原席位
- **前置條件**：環境段「資料庫、時間、身分」
- **輸入**：`createRoom(O901, K7M4PX, O902, 小明, 小明憑證摘要, T0)`。
- **觀測通道**：另一連線 `members(O901)`。
- **預期輸出**：只讀到小明，ID 為 O902，未準備，最後在線 T0。
- **必須不變**：無，輸入前沒有房間。
- **預期 Red**：讀回零席。
- **需求依據**：FR-001、FR-015

#### DB-02 同一空席只有一個加入者

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`members`
- **意圖**：防止競爭加入共用唯一空席
- **前置條件**：Fixture「Store 單席」
- **輸入**：兩條連線於 T0 一起提交小華與小美加入 K7M4PX，會員 O903、O904，操作 O1、O6，各自憑證摘要及 H1、H6。
- **觀測通道**：兩次回傳；首次唯讀 `members(O901)`。
- **預期輸出**：恰好一項成功，保存恰好兩席，小明與成功方。
- **必須不變**：小明仍為 O902。
- **預期 Red**：兩個加入皆成功。
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 開局在兩次準備後只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`savedGame`
- **意圖**：防止重複準備替換已保存棋局
- **前置條件**：Fixture「Store 雙席」
- **輸入**：小明以 O2、H2 準備；小華以 O3、H3 準備後等同重送一次，均 T0 且先手小明。
- **觀測通道**：`ready` 回傳、每次首次唯讀 `savedGame(O901)`。
- **預期輸出**：第一次準備後尚無棋局，後兩次讀回同一棋局 ID、先手 O902 及空棋序。
- **必須不變**：小明仍為先手。
- **預期 Red**：重送後棋局 ID 改變。
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-04 同手同時提交只保存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`savedGame`
- **意圖**：防止同一操作存兩手
- **前置條件**：Fixture「Store 空局」
- **輸入**：從兩條連線由小明同時呼叫 `play(O901, 小明憑證摘要, O4, H4, 開局棋局 ID, 1, 1, T0)`。
- **觀測通道**：兩個回傳與首次唯讀 `savedGame(O901)`。
- **預期輸出**：兩次原收據相同。存檔只有手 1 欄 1，回傳棋盤僅在欄 1 列 1 新增小明棋子，下一位為小華。
- **必須不變**：棋局 ID 和先手維持。
- **預期 Red**：第二個收據代表第二手，或存檔多一手。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 用暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房沒有產生可邀請的房間
- **前置條件**：環境段「資料庫、時間、身分」
- **輸入**：小明送 `nickname=小明, operationId=O1`。
- **觀測通道**：建房回應。
- **預期輸出**：201，`room.code` 非空，`room.status=waiting`，成員只有暱稱小明，`youMemberId` 為小明會員 ID。
- **必須不變**：無，房間由本次建立。
- **預期 Red**：201 但房碼為空。
- **需求依據**：FR-001、US1-1

#### BE-02 回到同一房的另一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入分配到錯房或原席
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華送 `nickname=小華, code=建房回應房碼, operationId=O2`。
- **觀測通道**：加入回應。
- **預期輸出**：201，`room.id` 為建房回應 ID，兩個不同席位，`youMemberId` 為小華的會員 ID。
- **必須不變**：房碼和小明會員 ID 不變。
- **預期 Red**：小華取得小明的會員 ID。
- **需求依據**：FR-001、FR-011、US1-1

#### BE-03 重試加入沿用原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止回應遺失後重試建立新席
- **前置條件**：Fixture「HTTP 雙席」，對首次加入回應保留取證並模擬客戶端遺失。
- **輸入**：小華原樣重送 `nickname=小華, code=建房回應房碼, operationId=O2`。
- **觀測通道**：首次及重送回應；`members(roomId)`。
- **預期輸出**：兩次均 201，收據相同。
- **必須不變**：會員 ID 和席位集合保持兩人。
- **預期 Red**：重送改為 409。
- **需求依據**：FR-016

#### BE-04 第三人遇到額滿

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止等候房加入第三席
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小美送 `nickname=小美, code=建房回應房碼, operationId=O7`。
- **觀測通道**：加入回應及 `members(roomId)`。
- **預期輸出**：409，`code=ROOM_FULL`。
- **必須不變**：座位只有原兩人。
- **預期 Red**：小美收到 201。
- **需求依據**：FR-002、US1-2

#### BE-05 同一操作識別不能換輸入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重試覆用識別號改寫已保存的准入
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小華用 O2、同房碼但改暱稱「小美」。
- **觀測通道**：加入回應和 `members(roomId)`。
- **預期輸出**：409，`code=OPERATION_CONFLICT`。
- **必須不變**：小華原名、會員與座位不變。
- **預期 Red**：回應 201 或會員名稱變成小美。
- **需求依據**：FR-016

#### BE-06 準備重送只回到同一個空盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止最後一次準備被重送時重新開盤
- **前置條件**：Fixture「HTTP 雙席」。
- **輸入**：小明送 O3，小華送 O4；重疊提交小華相同 O4。另於獨立資料重跑，環境先手指定為小華。
- **觀測通道**：每次 HTTP 回應；`savedGame(roomId)`。
- **預期輸出**：小明的第一次回應 `game=null`；小華兩回應 200 且收據相同，`game.id` 同一、`moveCount=0`、42 格為空；`firstMemberId` 等於該組指定先手。
- **必須不變**：重送前後原棋局、先手相同。
- **預期 Red**：重送回應換棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 有效落子由底往上堆疊

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止正常落子落在錯誤列
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：小明、小華依序送出 gameId 取自開局，turnNumber=1，columnNumber=1，operationId=O5 及 gameId 取自開局，turnNumber=2，columnNumber=1，operationId=O6。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：兩次 200；第一棋位於欄 1 列 1，第二棋位於欄 1 列 2，手數各為 1、2，下一手依序為小華、小明。
- **必須不變**：第二手保留第一顆棋。
- **預期 Red**：第二顆棋落在底列並覆蓋小明棋。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 HTTP 同手雙送只換手一次

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 重送再行棋
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：小明並送兩次 gameId 取自開局，turnNumber=1，columnNumber=1，operationId=O5。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：兩次 200，原收據相同，棋盤只有欄 1 底格小明棋，存檔恰好一手，下一手為小華。
- **必須不變**：棋局識別與先手不變。
- **預期 Red**：重送另增加一手。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-09 拒絕非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的一手寫入
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：小華送 gameId 取自開局，turnNumber=1，columnNumber=1，operationId=O5。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：409，`code=WRONG_TURN`。
- **必須不變**：已保存棋步、棋局、裁定與勝方維持原樣；盤面以原棋序重建。
- **預期 Red**：小華落子成功。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕前後不符的手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的一手寫入
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小華以分別重建的相同前提送 gameId 取自開局，turnNumber=1，columnNumber=2，operationId=O6、gameId 取自開局，turnNumber=3，columnNumber=2，operationId=O7。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：409，`code=STALE_TURN`。
- **必須不變**：已保存棋步、棋局、裁定與勝方維持原樣；盤面以原棋序重建。
- **預期 Red**：保存了指定的錯誤手數。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的一手寫入
- **前置條件**：Fixture「HTTP 空局」；雙方前六手均下第 3 欄，操作 O11–O16。
- **輸入**：小明送 gameId 取自開局，turnNumber=7，columnNumber=3，operationId=O17。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：409，`code=COLUMN_FULL`。
- **必須不變**：已保存棋步、棋局、裁定與勝方維持原樣；盤面以原棋序重建。
- **預期 Red**：出現第 7 手。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的一手寫入
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：小明於兩個重建前提分別送 gameId 取自開局，turnNumber=1，columnNumber=0，operationId=O5、gameId 取自開局，turnNumber=1，columnNumber=8，operationId=O5。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：400，`code=INVALID_COLUMN`。
- **必須不變**：已保存棋步、棋局、裁定與勝方維持原樣；盤面以原棋序重建。
- **預期 Red**：越界也回 200。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕終局落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不合資格的一手寫入
- **前置條件**：Fixture「HTTP 空局」；雙方用 O11–O17 下七手直連四。
- **輸入**：小華送 gameId 取自開局，turnNumber=8，columnNumber=2，operationId=O18。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：409，`code=GAME_FINISHED`。
- **必須不變**：已保存棋步、棋局、裁定與勝方維持原樣；盤面以原棋序重建。
- **預期 Red**：已裁定後新增一手。
- **需求依據**：FR-005、US1-5

#### BE-14 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `1,1,2,2,3,3,4`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=7，底列欄 1–4；前一手仍為 in_progress；末手 `result=connect_four`，`winnerMemberId=小明會員 ID`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：末手未判指定玩家獲勝。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `1,2,1,2,1,2,1`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=7，欄 1 列 1–4；前一手仍為 in_progress；末手 `result=connect_four`，`winnerMemberId=小明會員 ID`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：末手未判指定玩家獲勝。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右上斜連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `3,4,2,4,7,6,5,5,1,2,3,5,4,1,5`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=15，第 15 手形成右上連線；前一手仍為 in_progress；末手 `result=connect_four`，`winnerMemberId=小明會員 ID`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：末手未判指定玩家獲勝。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右下斜連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `3,4,6,4,2,6,1,3,2,1,3,5,4,7,5,7,3`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=17，第 17 手形成右下連線；前一手仍為 in_progress；末手 `result=connect_four`，`winnerMemberId=小明會員 ID`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：末手未判指定玩家獲勝。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 滿盤最後一格連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤最後一格連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `5,4,7,1,4,2,6,4,7,2,4,4,1,7,3,6,5,7,3,4,7,3,5,1,2,5,2,1,6,7,1,1,5,5,3,2,3,2,3,6,6,6`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=42，第 42 手恰好填滿棋盤；前一手仍為 in_progress；末手 `result=connect_four`，`winnerMemberId=小華會員 ID`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：末手未判指定玩家獲勝。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四判錯結果
- **前置條件**：Fixture「HTTP 空局」。
- **輸入**：交替送欄序 `4,7,3,7,4,2,3,2,6,2,3,6,7,3,1,4,2,7,3,5,1,4,5,1,5,7,4,3,2,2,1,7,5,5,6,1,4,6,6,6,1,5`，每手使用開局 gameId、從 1 連續的 turnNumber 與 O11 起連續的 operationId。
- **觀測通道**：命令回應；首次唯讀 `OnlineRoomStore.savedGame(roomId)`（必要時 `moves(gameId)`），兩者之間不送同步。
- **預期輸出**：末手 200，moveCount=42，第 42 手恰好填滿棋盤；前一手仍為 in_progress；末手 `result=draw`，`winnerMemberId=null`，`turnNumber=null` 且 `currentMemberId=null`；保存相同結果。
- **必須不變**：先前棋步按原次序保存。
- **預期 Red**：滿盤仍為 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 離開等候房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開後座位和準備狀態留在原房
- **前置條件**：Fixture「HTTP 雙席」；小明以 O3 準備。
- **輸入**：小華以 O7 離房，再以原憑證重送 O7；小美以 O8、暱稱小美及該房碼加入。
- **觀測通道**：離房回應；小華離房後先唯讀 `members(roomId)`；小美加入回應。
- **預期輸出**：離房兩次 200、同收據且 `room=null`；首讀只見小明且未準備；小美 201，取得空席。
- **必須不變**：小明原席和房碼維持。
- **預期 Red**：首讀仍有小華或小明維持準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-21 最後一人離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止閉房房碼仍可加入
- **前置條件**：Fixture「HTTP 單席」。
- **輸入**：小明以 O7 離房；小美用 O8 與該房碼加入。
- **觀測通道**：離房、加入的 HTTP 回應。
- **預期輸出**：離房 200，加入 404 `ROOM_NOT_FOUND`。
- **必須不變**：無，唯一席位已由離房移除。
- **預期 Red**：小美仍收到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／線上雙人雙頁
- **意圖**：防止兩個獨立頁面無法完成同一排定棋局
- **前置條件**：環境段「資料庫、身分、先手、時間」，兩個前景頁面。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」後按「建立房間」。
  2. 小華選「線上雙人」，輸入「小華」及小明頁所顯示的「房碼」，按「加入房間」。
  3. 兩頁各按「準備」。
  4. 依序選欄 1、2、1、2、1、2，每次雙頁更新後由下一位操作。
  5. 小明選欄 1。
- **觀測通道**：建房與落子 HTTP 成功確認、雙頁棋盤及文字；步驟 4 每一手記錄成功回應已收到及對手盤面與新回合均可見的時間。
- **預期輸出**：
  1. 小明看到房碼、「等待朋友加入」和本人的一席。
  2. 兩頁同房碼，顯示同兩位成員及各自席位。
  3. 兩頁同一空盤，只有小明可選欄。
  4. 每手兩頁同盤同手數，只有當前玩家可操作；對手頁在成功確認後 2 秒內顯示該手及「輪到你了」。
  5. 兩頁看到「小明獲勝」與同一個七手直連四盤面，鎖盤。
- **必須不變**：原房碼與兩人席位從入房到終局相同。
- **預期 Red**：第七手後至少一頁未顯示小明獲勝，或前六手任一次顯示該手和新回合超過 2 秒。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊同步回應不能回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／對局頁同步
- **意圖**：防止晚到的舊盤覆蓋已確認的新盤
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：留住小明頁手數 1 的同步回應；小華下第 2 欄；小明先收手數 2 的回應，再放行保留的較低 revision 回應。
- **觀測通道**：小明頁的棋盤、手數與回合控制。
- **預期輸出**：放行舊回應後仍是 2 手、欄 1 和欄 2 底格各一顆，仍顯示「輪到你了」。
- **必須不變**：席位相同。
- **預期 Red**：小明退回 1 手並停用所有欄位。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人可繼續對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上模式取代原模式入口
- **前置條件**：環境段「資料庫」，首頁模式選單。
- **輸入**：選「同機雙人」；先選第 1 欄，依模式完成第二手。
- **觀測通道**：頁面席位、棋盤與可用欄。
- **預期輸出**：紅黃席可用同頁輪替，先後於欄 1、2 底格各落一顆。
- **必須不變**：無，輸入前尚無本模式棋局。
- **預期 Red**：模式選單上找不到該入口。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰可繼續對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上模式取代原模式入口
- **前置條件**：環境段「資料庫」，首頁模式選單。
- **輸入**：選「人機對戰」；先選第 1 欄，依模式完成第二手。
- **觀測通道**：頁面席位、棋盤與可用欄。
- **預期輸出**：呈現玩家與電腦席位，玩家選欄 1 後電腦自動完成一手，電腦行棋期間停用玩家輸入。
- **必須不變**：無，輸入前尚無本模式棋局。
- **預期 Red**：模式選單上找不到該入口。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋局採用指定桌遊外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤遺失指定視覺識別
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小華選第 2 欄，查看兩種棋子與棋盤。
- **觀測通道**：畫面計算樣式及可讀座位名稱。
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，使用 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，座位具可讀名稱。
- **必須不變**：兩顆棋仍按原座位配色。
- **預期 Red**：紅黃棋顏色相同。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-06 驗證

#### DB-05 同步先確認暫離門檻再續期

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止同步提前或延後顯示另一位玩家暫離
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。
- **輸入**：分兩組在 T+4.999999、T+5 秒由小華以原摘要 `sync(O901, 小華憑證摘要, 時點 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：第一組 `status=playing`，第二組 `status=paused`；各組唯讀小華最後在線為同步時點。
- **必須不變**：小明最後在線維持 T0。
- **預期 Red**：T+5 秒仍回 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-06 原身分在期限前恢復原盤

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止未到期的原玩家失去續局權
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+28 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：在 T+29.999999 秒，小明以原摘要 `sync(O901, 小明憑證摘要, 該時點 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：回傳 playing，小明原會員 ID O902，小華仍為下一手，保存小明的新時間 T+29.999999 秒。
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。
- **預期 Red**：小明明明仍在期限內卻未恢復行棋。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### DB-07 在線的當前玩家送落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止期限生效時落子處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+29 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒由小華呼叫 `play(O901, 小華憑證摘要, O62, H62, 開局棋局 ID, 2, 2, T+30 秒)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=timeout`，勝方為小華會員 ID。命令未確認新棋步。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-08 剛到期的當前玩家送落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止期限生效時落子處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 由小明在 T+29 秒用原摘要同步，小華是原當前玩家且最後在線 T0。
- **輸入**：T+30 秒由小華呼叫 `play(O901, 小華憑證摘要, O62, H62, 開局棋局 ID, 2, 2, T+30 秒)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=timeout`，勝方為小明會員 ID。命令未確認新棋步。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-09 雙方都到期時原當前玩家送落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止期限生效時落子處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 雙方最後在線都是 T0。
- **輸入**：T+30 秒由小華呼叫 `play(O901, 小華憑證摘要, O62, H62, 開局棋局 ID, 2, 2, T+30 秒)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=void`，勝方為空。命令未確認新棋步。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 對手已到期時在線玩家離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止期限生效時離房處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+29 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒由小華呼叫 `leave(O901, 小華憑證摘要, O62, H62, T+30 秒 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：原操作可完成離房，首次唯讀 `result=timeout`，勝方為小華會員 ID。
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 剛到期玩家離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止期限生效時離房處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+29 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒由小明呼叫 `leave(O901, 小明憑證摘要, O62, H62, T+30 秒 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=timeout`，勝方為小華會員 ID。到期者未取得新的離房操作權。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-12 雙方都到期時有玩家離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止期限生效時離房處理漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 雙方最後在線都是 T0。
- **輸入**：T+30 秒由小明呼叫 `leave(O901, 小明憑證摘要, O62, H62, T+30 秒 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=void`，勝方為空。到期者未取得新的離房操作權。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 已到期者同步且對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止期限生效時同步漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+29 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒由小明呼叫 `sync(O901, 小明憑證摘要, T+30 秒 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=timeout`，勝方為小華會員 ID。同步回傳為 finished。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 已到期者同步且兩人均到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止期限生效時同步漏存應有裁定
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 雙方最後在線都是 T0。
- **輸入**：T+30 秒由小明呼叫 `sync(O901, 小明憑證摘要, T+30 秒 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 `result=void`，勝方為空。同步回傳為 finished。 
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 未釋出的席位，其最後在線維持各自前置時點。
- **預期 Red**：首次唯讀仍讀到 in_progress，直到下一位同步或排程才出現裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-15 到期者回來時另一席仍在期限內且離線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`members`、`savedGame`
- **意圖**：防止過期的同步延長期限
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+10 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：小明於 T+30 秒以原摘要 `sync(O901, 小明憑證摘要, 該時點 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：回傳 paused，保存結果仍 in_progress，小明最後在線仍為 T0。
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 小華時間維持 T+10 秒。
- **預期 Red**：小明最後在線被改為 T+30 秒。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 未到期的離線對手返回即勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止回來的未到期玩家仍停在等待
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+10 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒小華以原摘要 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：回傳 finished，首次唯讀保存 timeout，勝方小華。
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 小明最後在線維持 T0。
- **預期 Red**：首次唯讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 定時評估獨立提交已生效裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止定時評估只得到記憶體結果
- **前置條件**：Fixture「Store 一手」，環境段「時間」的無 HTTP 寫入環境。 小華先在 T+29 秒以原摘要呼叫 `sync(O901, 小華憑證摘要, 該時點 Clock)`。
- **輸入**：T+30 秒僅呼叫 `assessRooms(該時點 Clock)`。
- **觀測通道**：命令回傳；命令結束後立刻用另一連線讀 `savedGame(O901)`、`members(O901)`，期間沒有其他命令。
- **預期輸出**：首次唯讀保存 timeout 且勝方小華。
- **必須不變**：棋局 ID、棋步（手 1 欄 1）和已記錄的先手不變。 兩人最後在線保持 T0、T+29 秒。
- **預期 Red**：首次唯讀結果仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 對局中主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止合法離開未保存對手勝利
- **前置條件**：Fixture「HTTP 一手」，時間維持 T0。
- **輸入**：小明以 O51 `POST /api/online/rooms/{roomId}/leave`；首次唯讀後以原憑證重送 O51。
- **觀測通道**：HTTP 回應；首次唯讀 `savedGame(roomId)`；`members(roomId)`。
- **預期輸出**：兩次 200、相同收據且 `room=null`。首讀 `result=resignation`，勝方小華；小明原席釋出。
- **必須不變**：原棋步及小華最後在線時間不變。
- **預期 Red**：首次唯讀未保存小華勝利。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-23 暫離時拒絕當前玩家有效落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止棋局暫停後仍可以落子
- **前置條件**：Fixture「HTTP 一手」，小明最後在線 T0，小華在 T+4 秒同步。
- **輸入**：T+5 秒小華送 `operationId=O52, gameId=開局棋局 ID, turnNumber=2, columnNumber=2`；第一次唯讀後小華同步。
- **觀測通道**：落子回應；首次唯讀 `savedGame(roomId)`、`members(roomId)`；同步回應。
- **預期輸出**：409 `GAME_PAUSED`；同步 `status=paused`，小明 `presence=away`。
- **必須不變**：落子後原棋盤與已保存手數不變，小華時間仍 T+4 秒。
- **預期 Red**：暫停期間增加棋步。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-24 成功落子不續期

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子偷偷延長原確認期限
- **前置條件**：Fixture「HTTP 一手」；雙方時間 T0。
- **輸入**：T+4 秒小華送 `operationId=O52, gameId=開局棋局 ID, turnNumber=2, columnNumber=2`。
- **觀測通道**：HTTP 回應；`members(roomId)` 首讀。
- **預期輸出**：200，保存手數 2。
- **必須不變**：小華最後在線仍為 T0。
- **預期 Red**：小華最後在線被寫成 T+4 秒。
- **需求依據**：FR-010

#### BE-25 30 秒時的落子拒絕與保存

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止期限已生效時正確回合仍可落子
- **前置條件**：Fixture「HTTP 一手」；小華 T+29 秒同步，小明停在 T0。
- **輸入**：T+30 秒由當前玩家小華送 `operationId=O52, gameId=開局棋局 ID, turnNumber=2, columnNumber=2`。
- **觀測通道**：HTTP 回應；無同步介入即讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：落子 409 `GAME_FINISHED`，唯讀見 timeout 及勝方小華。
- **必須不變**：仍只有一手且小華最後在線 T+29 秒。
- **預期 Red**：落子回 200，棋步變成兩手。
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### BE-26 到期者離房仍被拒且保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止過期原座位透過離房改判
- **前置條件**：Fixture「HTTP 一手」；小華 T+29 秒同步，小明停在 T0。
- **輸入**：T+30 秒小明以新操作 O52 離房。
- **觀測通道**：HTTP 回應；無同步介入即讀 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：403 `RECONNECT_EXPIRED`，唯讀結果 timeout，勝方小華。
- **必須不變**：仍一手，小明最後在線維持 T0。
- **預期 Red**：結果變成 resignation。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-27 服務重啟從原身分還原棋局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已確認棋局在服務重啟後遺失
- **前置條件**：Fixture「HTTP 一手」；小明最後在線 T0，小華 T+25 秒同步。
- **輸入**：T+29 秒重啟 HTTP 服務，保留資料庫和時鐘。小明用原憑證同步。
- **觀測通道**：`savedGame(roomId)` 重啟後首讀，及同步 HTTP 快照。
- **預期輸出**：首讀仍是一手；200，房、會員、棋局 ID 相同，playing、小華的下一手為 2，盤面保有小明欄 1 底格。
- **必須不變**：勝方仍為 null，已確認棋步相同。
- **預期 Red**：原身分讀到一個新棋局或空盤。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-28 房碼不能代替原頁身分

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止第三人用房碼接管斷線席
- **前置條件**：Fixture「HTTP 一手」；小明在 T+5 秒暫離，小華仍在線。
- **輸入**：小美以房碼和自己憑證加入（O9）；同身分同步該房 ID。
- **觀測通道**：兩個回應，及 `members(roomId)`。
- **預期輸出**：加入拒絕；同步 403 `ROOM_FORBIDDEN`，不含盤面。
- **必須不變**：小明原會員與席位保留。
- **預期 Red**：小美取得小明的會員 ID 或盤面。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-29 已確定連四保留到期限後

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾時改寫先前已確認的連四
- **前置條件**：Fixture「HTTP 空局」，T0 用 O11–O17 下七手直連四。
- **輸入**：兩席最後在線 T0，T+30 秒小華以原身分同步。
- **觀測通道**：HTTP 快照、同步前後 `savedGame(roomId)`。
- **預期輸出**：兩次唯讀與快照均顯示 connect_four、小明獲勝。
- **必須不變**：棋步、先手和棋局 ID 相同。
- **預期 Red**：同步後結果被改為 void。
- **需求依據**：FR-006、FR-010、FR-015、FR-016

#### FE-06 隔離原分頁後續局或到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／網路隔離與原頁恢復
- **意圖**：防止已確認的棋步在斷線續局遺失
- **前置條件**：Fixture「雙頁一手」；以三組獨立棋局控制服務時間，T0 為斷線玩家最後一次同步。
- **輸入**：
  1. 隔離小明頁，小華保持前景同步，時間推至 T+5 秒。
  2. 第一組 T+29 秒時讓小明原頁恢復網路並重整，小華維持在線。
  3. 第二組維持小華在線，時間推至 T+30 秒，由小華觀看結果。
  4. 第三組讓兩席最後在線同為 T0，隔離兩頁，在 T+30 秒再讓兩原頁觀看。
- **觀測通道**：原分頁、對手頁、已確認棋盤及欄控制。
- **預期輸出**：
  1. 小華見「等待重連」、一手棋盤與鎖盤。
  2. 小明原房原席、兩頁原盤一手；小華恢復可行棋。
  3. 小華看到自己為逾時勝方，鎖盤。
  4. 兩頁見「對局作廢。雙方重連均已逾時」，鎖盤。
- **必須不變**：每組已確認的欄 1 底格棋子與一手狀態持續可見。
- **預期 Red**：小明未滿 30 秒重整後顯示空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 主動離開讓對手看到認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手無法辨認主動離開的結果
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面的結果、欄控制。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，鎖盤。
- **必須不變**：小華仍看到原先的一手。
- **預期 Red**：小華只看到「等待重連」。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-08 驗證

#### BE-30 有效訊息按 Unicode 碼位計數

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止 100 個補充平面碼位被錯算或截斷
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：逐一重建相同前提。小明送 O90，`messageText` 分別為「你好」、99 個「😀」、100 個「😀」。
- **觀測通道**：HTTP 發送回應，隨即小華以原憑證讀取 `GET /api/online/rooms/{roomId}/messages`；另唯讀 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：200；讀回唯一訊息，內容完整，sequenceNumber=1，暱稱小明，senderMemberId 等於小明會員 ID。
- **必須不變**：已保存棋步、原棋局結果、回合及兩人最後在線不變。
- **預期 Red**：100 個 😀 遭拒，或讀回字串被截短。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1

#### BE-31 拒絕純空白並保留舊序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白被保存為新訊息
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小華以 O91 送兩個 U+0020 空格。
- **觀測通道**：HTTP 發送回應，隨即小華以原憑證讀取 `GET /api/online/rooms/{roomId}/messages`；另唯讀 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：400 `MESSAGE_BLANK`。
- **必須不變**：清單仍只有小明「你好」，原序號不變。
- **預期 Red**：清單新增第二則空白訊息。
- **需求依據**：FR-013、US3-2

#### BE-32 拒絕第 101 個碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天上限超過 100 碼位
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小華以 O91 送 101 個「好」。
- **觀測通道**：HTTP 發送回應，隨即小華以原憑證讀取 `GET /api/online/rooms/{roomId}/messages`；另唯讀 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：400 `MESSAGE_TOO_LONG`。
- **必須不變**：原清單及序號不變。
- **預期 Red**：多保存一則或擅自截成 100 字。
- **需求依據**：FR-013、US3-2

#### BE-33 有房碼仍無法倚此讀取聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外身分讀取房內訊息
- **前置條件**：Fixture「HTTP 一則聊天」；小美知道該房房碼與房 ID。
- **輸入**：小美以自己的憑證讀取該房的 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：小美的回應，再由小華在 GET 讀取。
- **預期輸出**：小美 403 `ROOM_FORBIDDEN`，整份回應不含「你好」或訊息資料。
- **必須不變**：小華仍讀到原清單。
- **預期 Red**：小美回應可見「你好」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-34 房外身分無法插入聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止知道房碼的第三人寫入
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小美以自己的憑證送 `messageText=第三人, operationId=O92`。
- **觀測通道**：HTTP 發送回應，隨即小華以原憑證讀取 `GET /api/online/rooms/{roomId}/messages`；另唯讀 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：403 `ROOM_FORBIDDEN`。
- **必須不變**：原房訊息仍只有小明「你好」。
- **預期 Red**：原清單多出「第三人」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-35 併發重送只能保存一則聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息請求被重播成兩筆
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小華並送兩次 `messageText=換你了, operationId=O91`。
- **觀測通道**：HTTP 發送回應，隨即小華以原憑證讀取 `GET /api/online/rooms/{roomId}/messages`；另唯讀 `savedGame(roomId)` 及 `members(roomId)`。
- **預期輸出**：兩次 200，同一原收據；原房清單依序為小明「你好」、小華「換你了」，序號 1、2。
- **必須不變**：首則訊息完整保留。
- **預期 Red**：清單出現兩筆「換你了」。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-36 兩席同時發送仍有唯一訊息順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩個獨立發送分到相同序號
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小明以 O91 送「紅」，小華以 O92 送「黃」，兩個發送重疊。
- **觀測通道**：兩個發送回應，兩人各自的 GET 清單。
- **預期輸出**：兩次 200；兩則分別取得 2、3（先取得者不限），兩份清單都按相同的 1、2、3 排序並保留各筆正確暱稱及文字。
- **必須不變**：序號 1 仍是小明「你好」。
- **預期 Red**：兩份清單順序不同，或 O91、O92 收據都取得 2。
- **需求依據**：FR-012、FR-016、US3-1

#### BE-37 已裁定的聊天跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失已確認的訊息順序
- **前置條件**：Fixture「HTTP 一則聊天」。
- **輸入**：小華以 O91 發送「收到」，小明以 O52 離房；保留資料庫重啟，從小華原憑證 GET 及同步。
- **觀測通道**：重啟前後的 GET、重啟後同步與唯讀 `savedGame(roomId)`。
- **預期輸出**：重啟後按序為小明「你好」、小華「收到」；同房原席，已確認一手與小華認輸勝方保留。
- **必須不變**：訊息序號、發訊者與已確認結果不變。
- **預期 Red**：重啟後清單為空。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-38 30 秒時小明發訊且自己到期

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期裁定被發送聊天延後
- **前置條件**：Fixture「HTTP 一則聊天」。小華 T+29 秒同步。
- **輸入**：T+30 秒由小明送 `messageText=等你, operationId=O95`。
- **觀測通道**：發送回應；回應後首次唯讀 `savedGame(roomId)`、`members(roomId)`，未送同步；由原合資格席 GET 比對訊息（無合資格席時只用回應）。
- **預期輸出**：403 `RECONNECT_EXPIRED`；首次唯讀 `result=timeout`、勝方小華。
- **必須不變**：保存仍一手，各席最後在線維持前置值。若有合資格讀者，原訊息仍在序號 1。
- **預期 Red**：發送回應正確但首讀結果仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-39 30 秒時小華發訊且自己在線

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期裁定被發送聊天延後
- **前置條件**：Fixture「HTTP 一則聊天」。小華 T+29 秒同步。
- **輸入**：T+30 秒由小華送 `messageText=等你, operationId=O95`。
- **觀測通道**：發送回應；回應後首次唯讀 `savedGame(roomId)`、`members(roomId)`，未送同步；由原合資格席 GET 比對訊息（無合資格席時只用回應）。
- **預期輸出**：200，新增一則「等你」；首次唯讀 `result=timeout`、勝方小華。
- **必須不變**：保存仍一手，各席最後在線維持前置值。若有合資格讀者，原訊息仍在序號 1。
- **預期 Red**：發送回應正確但首讀結果仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-40 30 秒時小明發訊且兩席到期

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期裁定被發送聊天延後
- **前置條件**：Fixture「HTTP 一則聊天」。兩人最後在線為 T0。
- **輸入**：T+30 秒由小明送 `messageText=等你, operationId=O95`。
- **觀測通道**：發送回應；回應後首次唯讀 `savedGame(roomId)`、`members(roomId)`，未送同步；由原合資格席 GET 比對訊息（無合資格席時只用回應）。
- **預期輸出**：403 `RECONNECT_EXPIRED`；首次唯讀 `result=void`、勝方為空。
- **必須不變**：保存仍一手，各席最後在線維持前置值。若有合資格讀者，原訊息仍在序號 1。
- **預期 Red**：發送回應正確但首讀結果仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-41 期限內的離線玩家發訊不視為返回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有資格的離線發訊者重設期限
- **前置條件**：Fixture「HTTP 一則聊天」；小華於 T+10 秒同步，之後不再同步，小明最後在線 T0。
- **輸入**：T+30 秒由小華送 `messageText=等你, operationId=O95`。
- **觀測通道**：回應；立即唯讀 `savedGame(roomId)`、`members(roomId)`；小華 GET。
- **預期輸出**：200，當前 `room.status=paused`，結果仍 in_progress，清單依序為「你好」「等你」。
- **必須不變**：一手與兩人的最後在線 T0、T+10 秒維持。
- **預期 Red**：回應或首讀顯示小華已在線並因此勝出。
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### FE-08 兩位玩家交換訊息並保留原順序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與重整
- **意圖**：防止換頁生命週期破壞同房聊天室資料
- **前置條件**：Fixture「雙頁一手」；小美用獨立第三頁。
- **輸入**：
  1. 小明輸入「你好」並傳送。
  2. 小華輸入「換你了」並傳送。
  3. 小華原頁重整；小美持有房碼，嘗試加入並存取該房聊天。
- **觀測通道**：三頁可見訊息、暱稱、棋盤與回合；房外存取的 HTTP 回應。
- **預期輸出**：
  1. 兩房內頁只看到小明「你好」。
  2. 兩頁依序顯示小明「你好」、小華「換你了」。
  3. 重整後小華仍為原席，雙頁原序與暱稱相同；小美見零則該房訊息。
- **必須不變**：兩席原盤一手與小華的回合維持原值。
- **預期 Red**：重整後小華看到倒序或空清單。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1

#### FE-09 標記符號保留為可見文字

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止聊天室把輸入的標記解析成 HTML
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華的訊息清單文字內容與訊息 DOM。
- **預期輸出**：可見原樣 `<b>將軍</b>`，這則訊息無由輸入產生的 b 元素。
- **必須不變**：仍是同一手棋及小華回合。
- **預期 Red**：畫面只出現粗體「將軍」。
- **需求依據**：FR-012、FR-014、US3-3

#### FE-10 空白草稿顯示提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止空白訊息無法得到對應提示
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小華輸入兩個空格後傳送。
- **觀測通道**：小華頁面輸入區及訊息清單。
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：原草稿與訊息清單保留。
- **預期 Red**：無空白提示或新增一則空白訊息。
- **需求依據**：FR-013、US3-2

#### FE-11 超長草稿顯示提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止超長訊息無法得到對應提示
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小華輸入 101 個「好」後傳送。
- **觀測通道**：小華頁面輸入區及訊息清單。
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿與原清單保留。
- **預期 Red**：沒有超長提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 前景雙頁本機同步每手 ≤ 2 秒 | Acceptance Journey | FE-01 | 六手逐次從落子成功確認至對手畫面見該手及新回合，無統計比例要求 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-04、BE-21 |
| FR-003 | US1 | DB-03、BE-06、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、BE-25 |
| FR-006 | US1、US2 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01、BE-29 |
| FR-007 | US1 | BE-20、BE-21 |
| FR-008 | US2 | BE-22、FE-07 |
| FR-009 | US2 | DB-05、BE-23、FE-06 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、FE-06、BE-38、BE-39、BE-40、BE-41 |
| FR-011 | US1、US2、US3 | BE-02、DB-06、BE-27、BE-28、FE-06、BE-37、FE-08 |
| FR-012 | US3 | BE-30、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、FE-08、FE-09 |
| FR-013 | US3 | BE-30、BE-31、BE-32、BE-33、BE-34、FE-08、FE-10、FE-11 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-22、BE-25、BE-26、BE-27、BE-29、FE-06、BE-30、BE-37、BE-38、BE-39、BE-40、BE-41、FE-08 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-03、BE-05、BE-06、BE-08、BE-20、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-22、BE-26、BE-28、BE-29、BE-33、BE-34、BE-35、BE-36 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-08 |
| SC-004 | US2、US3 | DB-06、BE-27、FE-06、BE-37、FE-08 |
| SC-005 | US3 | BE-30、BE-33、FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | DB-02、BE-04、BE-21 |
| US1-3 | US1 | DB-03、BE-06、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02 |
| US1-5 | US1 | BE-09、BE-10、BE-11、BE-12、BE-13 |
| US1-6 | US1 | BE-14、BE-15、BE-16、BE-17、BE-18、BE-19、FE-01 |
| US1-7 | US1 | BE-20、BE-21 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-22、FE-07 |
| US2-2 | US2 | DB-05、BE-23、FE-06 |
| US2-3 | US2 | DB-06、BE-27、BE-28、FE-06 |
| US2-4 | US2、US3 | DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-25、BE-26、FE-06、BE-38、BE-39、BE-40、BE-41 |
| US3-1 | US3 | BE-30、BE-35、BE-36、BE-37、FE-08 |
| US3-2 | US3 | BE-31、BE-32、BE-33、BE-34、FE-10、FE-11 |
| US3-3 | US3 | FE-09 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 的模式、視覺、完整雙頁旅程與延遲結果由前端組驗證，後端組用個別命令驗證相應資料。
- FR-005 的拒絕變體、FR-016 的並送與收據、SC-003 的同手並送由後端控制請求與首次唯讀取證，前端的操作限制透過頁面可用性驗證。
- 跨故事情境 1 由 BE-37 及原頁重整旅程驗證；情境 2 由房間、準備、落子、離開與訊息的授權及重送案例驗證。

## 風險與未涵蓋

- **期限副作用歸因**：DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-16、DB-17 分別由 Store 的原席位操作和獨立定時評估，在無 HTTP context 下首讀保存證據。這些案例無法證明 HTTP 授權或錯誤轉換。BE-25、BE-26 保留 HTTP 接線與首次可見結果。HTTP context 的排程可能先寫入，無獨立排程開關或寫入來源證據。同步可自行寫入，因此首次讀取使用 Store 的 SELECT。沒有等價的讀取能證明保存的房間暫停欄位，因此等待的斷言採用命令返回的狀態及唯讀期限、結果。
- **發訊期限歸因**：BE-38、BE-39、BE-40、BE-41 以原憑證的發訊 HTTP 命令及唯讀棋局、時間與訊息取證。同步與定時評估會產生相同的到期終局；測試不在首次讀取前送同步，此方式仍無法排除排程先完成裁定。研究沒有列出可獨立提交訊息與收據的 Store 方法，領域操作缺少聊天與授權，不宣稱已證明由發訊命令造成保存。
- **競爭與回滾**：重疊請求只判定共享限制、收據及結果；目前缺少交易故障注入與寫入順序觀測證據，未覆蓋各提交中斷點和排程失敗後的歸因。沒有用固定等待或輪詢到成功證明先後。
- **現有適用性**：研究附的應用內容為參考宣告，需在開發時驗證 Flyway、注入 Clock、HTTP 接線及 Store 方法效果。人機既有演算法沒有可執行基準，計畫只檢查模式入口及合法輪替。牽涉多重拒絕條件時以可隔離前提測試，UI 無確定文字的情境比較可觀察行為。
- **效能範圍**：同步門檻只量測指定的本機雙前景頁面，無真實網路、背景分頁或負載分布保證。
