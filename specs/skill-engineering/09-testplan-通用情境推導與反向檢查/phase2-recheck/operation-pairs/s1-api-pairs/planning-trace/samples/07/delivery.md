# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。規格的 Out of Scope 排除這些功能。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、席位與行棋入口。 |
| 2 | US2 離線後在期限內續局 | US1 | 用已確認一手的房間觀察恢復與裁定。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 用原房席位發訊息，依續局及到期入口驗證恢復、權限與時間副作用。 |

- 續局沿用基本對局；聊天沿用原席位與續局行為。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 O1/O5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 O2 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 O3 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 O4 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml → createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml → playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml → syncRoom、leaveRoom | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml → sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1～F4 | Playwright Chromium，雙頁接真後端 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 真 MySQL 的准入、收據、席位與準備保存 | Bearer 的解析和畫面回饋 |
| `OnlineRoomStore.play`、`moves`、`savedGame` | D2 | 棋步只寫一次、拒絕後的持久盤面與裁定 | HTTP 驗證與畫面 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members` | D3、D2 | 獨立連線下的最後在線、裁定寫入與定時評估 | Spring 的排程和時鐘接線 |
| 建房、加入與準備 POST（見案例完整路徑） | B1 | 房碼、操作識別、Bearer 與準備結果 | 真實畫面提示 |
| 落子 POST 與同步 POST | B2、B3、D2 | 行棋拒絕、回合與盤面；同步可重新判定 | 同步前拒絕請求是否自己保存裁定，須以唯讀首讀佐證 |
| 同步與離開 POST | B3、D1～D3 | 原身分恢復、離開及結果、跨重啟 | 定時評估與 HTTP 在首讀前的寫入歸因 |
| 訊息 POST、GET（見案例完整路徑） | B4、D4 | 房內隔離、順序、收據與持久化讀回 | 真實畫面文字節點；目前沒有已公布的 D4 Store 方法 |
| 模式／入房、棋盤各欄、離房／原頁重整、聊天 | F1～F4 | 真雙頁操作、配色、按鈕、同步與文字顯示 | 交易內寫入次序或資料庫錯誤 |

候選依據為 research.md §2–4、plan.md B3、OpenAPI 與參考宣告。公開 Store、HTTP 和畫面案例均為待實作，最早可在對應首案使用。以下歸因適用各期限案例。

| 受影響情境 | 寫入候選與選擇 | 首次觀測與限制 |
| --- | --- | --- |
| 落子發起者已到期、發起者在線而對手到期、雙方到期、另一方仍暫離 | 比較 HTTP moves、`OnlineRoomService.play`、`OnlineRoomStore.play`、`OnlineRoom.play`；採 HTTP 驗原身分與錯誤，Store 採同房、同憑證雜湊、同手數並直傳時間驗提交。領域 play 無期限輸入；領域 evaluate/checkIn 可判定狀態，沒有在拒絕落子交易提交的效果。 | `savedGame`、`moves`、`members` 先讀。sync、assessRooms、排程及其他受期限限制的請求會補寫，禁止出現在獨立 Store 的觀察前。 |
| 離房者已到期、雙方到期、對手到期而離房者在線／仍暫離 | 比較 HTTP leave、`OnlineRoomService.leave`、`OnlineRoomStore.leave`、`OnlineRoom.resign`；Store 有身分與 Clock，應用同一資格及期限裁定。領域 resign 不涵蓋期限、釋席與提交；assessRooms 不執行離房。 | 同上，另以 `members` 核對允許離開時的席位釋出或拒絕時的原席。 |
| 已到期身分只讀、未到期身分返回、雙方到期、錯開期限 | 比較 HTTP sync、`OnlineRoomService.sync`、`OnlineRoomStore.sync` 和 `OnlineRoom.checkIn`。Store 保留原身分與交易；checkIn 僅用於純判定。assessRooms 可裁定但不替玩家報到。另以直接執行 assessRooms 驗證無玩家請求也可裁定。 | `members` 比較雙席最後在線，`savedGame` 核對已提交裁定；同步回應驗等待／終局與權限。HTTP 首讀仍可能受排程影響。 |
| 訊息發起者已到期、仍暫離、在線但對手到期、雙方到期 | HTTP POST 是已知的完整寫入邊界。GET 只讀訊息；sync 與 assessRooms 可能完成裁定但不送訊息。參考 Service／Store 沒有公開發訊息宣告，不能以其他命令或領域方法替代。 | 立即 `savedGame`、`members`、GET messages。驗公開結果與副作用，HTTP 排程可能先完成裁定。 |
| 恢復與舊回應 | 重啟同一資料庫、原憑證 sync 和原頁重整保留真實旅程。同步會續期或裁定，重啟後先用 Store 唯讀確認保存；前端晚到用實際請求回應改變交付順序。 | 前端核對較高版本已畫出才交付較低版本，排除其他更新直到首讀；畫面不能證明寫入者。 |

## 測試資料與環境

### 環境

- **資料庫**：MySQL 8.4 InnoDB、Flyway。每個案例以全新隔離資料庫或在無活動服務時重置該案所有房間、席位、棋局、棋步、在線、訊息與收據。重啟案例保留同一資料庫。依 research.md §3–4 及 OnlineTestEnvironment。
- **時間**：固定於 `T0 = 2026-12-13T00:00:00Z`；`T+n` 表示開局後自 T0 前進 n 秒。普通案例停在 T0。期限案例只按指定時刻推進，讀完後才讓下一個請求進入。HTTP 接線與排程是否能隔離須實作驗證。
- **獨立 Store**：不啟動 Spring HTTP context，以 OnlineRoomStore 建構子接受測試資料庫的連線來源，使用指定的 Instant 或 Clock。只有明列命令會寫入。research.md §3–4、參考 Store SELECT 摘錄和 OnlineTestEnvironment 提供能力依據。
- **先手**：以 research.md §4 的可控來源指定小明先手；先手分支兩次各指定一席。兩頁使用獨立瀏覽情境，隔離服務用 8194、5194。NFR 用真實經過時間。
- **命令識別**：`Oₙ` 是測試發出的 UUID `00000000-0000-4000-8000-0000000000nn`，nn 為兩位十進位序號；同一命令重送才重用，棋譜使用每手不同 UUID。各人分別使用自行建立的高熵憑證，Store 使用其雜湊。房碼、房間、席位與棋局 ID 取自建房／加入／準備回應。Store 的固定輸入識別使用房間、會員、棋局各自的不同 UUID，房碼 `K7M4PX`；請求摘要取相同具名輸入的標準摘要。
- **棋譜**：列從底部 1 起算。棋譜由小明先手，奇偶手輪流。行棋記法 `玩家／手數／欄／Oₙ` 對應 Bearer 與 body 的 `gameId`、`turnNumber`、`columnNumber`、`operationId`。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 房間 | 小明獨自等待 | 環境「獨立 Store」，以 T0、K7M4PX、O₀₁ 呼叫 registerRoom，暱稱小明 | US1 DB-01 之後 |
| Store 一手盤 | 小明、小華在 T0 在線，原盤小明第 1 欄一手 | Store 房間；小華用自身憑證雜湊、O₀₂ 與房碼 joinRoom；各送 O₀₄、O₀₅ 給 ready，選小明先手。小明以 play 走第 1 手第 1 欄；兩席 T0 sync | US2 DB-03 之後 |
| HTTP 等候房 | 小明獨占一席 | 小明 POST /api/online/rooms，以 O₀₁ 和 nickname 小明 | US1 BE-01 之後 |
| HTTP 雙席 | 小明、小華各一席 | HTTP 等候房；小華 POST /api/online/rooms/join，以 O₀₂、原 code 與 nickname 小華 | US1 BE-02 之後 |
| HTTP 空盤 | 小明先手 | HTTP 雙席；依序 POST /api/online/rooms/{roomId}/ready，小明 O₀₄、小華 O₀₅ | US1 BE-03 之後 |
| HTTP 一手盤 | 小明第 1 欄底格，輪小華 | HTTP 空盤加 POST /api/online/rooms/{roomId}/moves，小明／1／1／O₀₇ | US1 BE-06 之後 |
| HTTP 七手終局 | 小明直連四 | HTTP 空盤，輪流 POST /api/online/rooms/{roomId}/moves，欄序 1,2,1,2,1,2,1，各手新 UUID | US1 BE-11 之後 |
| 雙頁空盤 | 小明、小華各用一頁，小明先手 | 小明「建立房間」，小華以顯示房碼「加入房間」，暱稱各為小明、小華，兩邊按「準備」 | US1 FE-01 之後 |
| 雙頁一手盤 | 小明第 1 欄底格、輪小華 | 雙頁空盤，小明按第 1 欄並等兩頁確認 | US1 FE-01 之後 |
| HTTP 兩則訊息 | 小明「你好」、小華「換你了」，原盤一手 | HTTP 一手盤，依序 POST /api/online/rooms/{roomId}/messages，小明 O₃₀、小華 O₃₁，messageText 分別為「你好」、「換你了」 | US3 BE-22 之後 |

期限矩陣（各案以獨立房建立，T+30 只送指定命令；未列出額外同步的席位最後確認在 T0）：

| 樣本 | 發起者小明的最後在線 | 對手小華的最後在線 | T+30 應有結果 |
| --- | --- | --- | --- |
| A | T0 | T+29，由小華 sync | timeout，小華勝 |
| B | T+29，由小明 sync | T0 | timeout，小明勝 |
| C | T0 | T0 | void，無勝方 |
| D | T0 | T+2，由小華 sync | 暫停等待，in_progress，無勝方 |

矩陣中最後在線的安排適用同一案的 Store 或 HTTP 同步公開操作。先在 T0 各確認一次；後續只安排表內單一報到。以唯讀 members 確認前提。HTTP 上若定時處理已完成，案例仍檢查狀態，歸因依風險段落。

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

- 「等於」、「相同」、「維持」按所列欄位逐值相等。盤面按六列七欄位置比對，棋步及訊息按所列順序逐項比對。「空盤」表示 42 格均空。「僅」、「恰好」表示集合或筆數完全相符；「不含」表示回應沒有對應欄位或值。
- 「獲勝」、「鎖盤」、「停用」按各案的結果、勝方與欄按鈕可操作性判定。API 錯誤列出的英文代碼指 `code` 欄位。時間差含上限。

### US1 與朋友從建房玩到終局

#### DB-01 房間資料連同有效席位提交

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：建房沒有保存首席
- **前置條件**：環境「獨立 Store」
- **輸入**：小明以房碼 K7M4PX、T0、O₀₁ 註冊房間，再以同房間 ID 讀 members
- **觀測通道**：Admission 與獨立連線的 members
- **預期輸出**：roomId、memberId 等於建房輸入，席位僅小明、ready=false、lastSeenAt=T0
- **必須不變**：無，輸入建立首席
- **預期 Red**：members 回空清單
- **需求依據**：FR-001、FR-015

#### DB-02 開局棋步可從獨立連線讀回

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：確認棋步未保存
- **前置條件**：Fixture「Store 房間」
- **輸入**：以小明為先手在 T0 建局，提交第 1 手第 1 欄
- **觀測通道**：獨立連線的 moves、savedGame
- **預期輸出**：棋步僅第 1 手第 1 欄，棋局 ID 與首手 ID 等於輸入，result=in_progress
- **必須不變**：房間 ID 相同
- **預期 Red**：savedGame 的棋步為空
- **需求依據**：FR-005、FR-015

#### BE-01 建房重送沿用原房及首席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：重試建立第二個房間
- **前置條件**：環境「資料庫」、「命令識別」
- **輸入**：小明以 O₀₁ 和 nickname 小明建房，丟棄首次回應供重試端使用，再送相同請求
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次均 201，receipt 相同，room.id、code 與 youMemberId 相同，members 僅小明，憑證不出現在回應
- **必須不變**：首次建成房間和席位在第二次維持
- **預期 Red**：第二次取得不同房碼
- **需求依據**：FR-001、FR-016

#### BE-02 最後空席只分配一次

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：兩個訪客同時取得最後一席
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小華 O₀₂、小美 O₀₃ 各以自身憑證與暱稱送同一 code，同時開始；重送成功者原請求
- **觀測通道**：三次回應與 members
- **預期輸出**：一個 201、一個 409 ROOM_FULL；重送 201 且原 receipt 相同；有效席恰好小明與成功者
- **必須不變**：小明原 ID 及席位不變
- **預期 Red**：兩個訪客都收到 201
- **需求依據**：FR-001、FR-002、FR-016、US1-2

#### BE-03 準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：重送準備建立第二局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：兩席各同時送 O₀₄、O₀₅ 準備；重送 O₀₅，再以新 O₀₆ 準備；兩個獨立房分別指定小明、小華先手
- **觀測通道**：回應、savedGame
- **預期輸出**：最後狀態 playing、雙席 ready=true、同一 game.id、空盤與 moveCount=0，firstMemberId 依指定先手
- **必須不變**：同一房兩個會員 ID 維持
- **預期 Red**：後續準備回不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 退出等候房後剩餘席可補位

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、B1／POST /api/online/rooms/join
- **意圖**：離座後剩餘玩家準備未清除
- **前置條件**：Fixture「HTTP 雙席」；小明 O₀₄ 準備
- **輸入**：小華 O₀₅ 離房後重送；小美用 O₀₆ 加入原碼
- **觀測通道**：回應、members
- **預期輸出**：離房 200、重送回相同 receipt 且 room=null；補入 201，原房兩席為小明、小美且均未準備
- **必須不變**：小明原座位與房碼相同
- **預期 Red**：小明仍為 ready=true
- **需求依據**：FR-007、FR-016、US1-7

#### BE-05 最後一席離開使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave、B1／POST /api/online/rooms/join
- **意圖**：空房仍可用原碼入房
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明 O₀₄ 離開；小華用 O₀₅ 與原碼加入
- **觀測通道**：離房及加入回應
- **預期輸出**：離房 200；加入 404 ROOM_NOT_FOUND
- **必須不變**：無，唯一席位原先有效
- **預期 Red**：原碼仍回 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-06 同一手同時提交只確認一顆

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：重送同一手重複走棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同時送小明／1／1／O₀₇ 兩次；以 O₀₇ 改第 2 欄再送
- **觀測通道**：三次回應，savedGame
- **預期輸出**：兩次 200 且 receipt 相同；改欄回 409 OPERATION_CONFLICT；僅第 1 欄底列有棋，moveCount=1、currentMemberId=小華、turnNumber=2
- **必須不變**：原 game.id、先手、result=in_progress 維持
- **預期 Red**：保存兩顆棋或仍輪到小明
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-07 非當前席不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：小華在小明回合落子
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華／1／2／O₀₇，另在獨立同樣房用小美憑證提交
- **觀測通道**：回應、savedGame
- **預期輸出**：小華 409 WRONG_TURN；小美 403 ROOM_FORBIDDEN
- **必須不變**：仍無已存棋步，result=in_progress
- **預期 Red**：不具行棋資格的席位寫入棋步
- **需求依據**：FR-005、FR-016、US1-5

#### BE-08 錯誤手數不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：接受過期手數
- **前置條件**：Fixture「HTTP 一手盤」
- **輸入**：小華／1／2／O₀₈
- **觀測通道**：回應、savedGame
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步僅第 1 手第 1 欄，result=in_progress
- **預期 Red**：保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-09 滿欄不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：接受第七顆同欄棋
- **前置條件**：Fixture「HTTP 空盤」；前六手欄序 3,3,3,3,3,3
- **輸入**：小明／7／3／O₂₀
- **觀測通道**：回應、savedGame
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：仍精確六手在第 3 欄，result=in_progress
- **預期 Red**：保存第 7 手
- **需求依據**：FR-005、US1-5

#### BE-10 越界欄不得行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：接受棋盤範圍外的欄
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：兩個獨立房分別送小明／1／0／O₀₇、小明／1／8／O₀₇
- **觀測通道**：回應、savedGame
- **預期輸出**：兩組均 400 INVALID_COLUMN
- **必須不變**：仍無棋步，result=in_progress
- **預期 Red**：回 200
- **需求依據**：FR-005、US1-5

#### BE-11 各方向連四產生相同終局效果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：特定方向的四連沒有判勝
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：每組獨立房，欄序 1,2,1,2,1,2,1；1,1,2,2,3,3,4；1,2,2,3,5,3,3,4,5,4,6,4,4；最後一組的鏡像，欄 c 改為 8-c
- **觀測通道**：逐手回應、savedGame
- **預期輸出**：前面各手皆為 in_progress，最後一手才進入終局，最後 200、finished、connect_four，小明勝，下一手與當前席均為 null。四線分別為第 1 欄列 1–4、底列欄 1–4、欄列 (1,1)(2,2)(3,3)(4,4) 與鏡像
- **必須不變**：原雙席及前面棋步相同
- **預期 Red**：斜線完成仍 in_progress
- **需求依據**：FR-005、FR-006、US1-6

#### BE-12 滿盤只在無連四時判和

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：最後一手連四被滿盤和局覆蓋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：兩組獨立棋譜依序落子。和局：1,4,3,3,3,3,2,5,4,2,5,4,6,6,3,2,5,6,1,1,2,6,5,4,7,4,7,7,2,5,4,7,7,3,1,7,2,1,5,1,6,6。連四：1,5,5,3,5,2,1,5,7,6,3,1,7,3,2,6,4,5,3,4,7,1,5,2,3,7,2,2,3,1,2,6,4,7,7,4,1,4,6,4,6,6
- **觀測通道**：第 41、42 手回應與 savedGame
- **預期輸出**：41 手均 in_progress；42 手均 finished，第一組 draw 無勝方，第二組 connect_four 小華勝
- **必須不變**：之前 41 棋步位置相同
- **預期 Red**：兩組都回 draw
- **需求依據**：FR-006、US1-6

#### BE-13 終局不再接受新棋步

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：終局被新落子改寫
- **前置條件**：Fixture「HTTP 七手終局」
- **輸入**：小華／8／2／O₂₀
- **觀測通道**：回應、savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手棋譜、connect_four 及小明勝均相同
- **預期 Red**：寫入第 8 手
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-14 同步僅認原房席位

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：房碼使用者得到他人快照
- **前置條件**：Fixture「HTTP 一手盤」
- **輸入**：小華用原 Bearer、另用小美 Bearer 各 POST 無 body
- **觀測通道**：兩次回應、savedGame
- **預期輸出**：小華 200、原 youMemberId、playing、moveCount=1 且輪小華；小美 403 ROOM_FORBIDDEN，整份回應無房間內容
- **必須不變**：已確認第 1 手第 1 欄相同
- **預期 Red**：小美讀到小華席位
- **需求依據**：FR-004、FR-011、FR-015、FR-016

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、房間與棋盤
- **意圖**：雙方無法從邀請完成同一局
- **前置條件**：環境「資料庫」、「先手」；兩個獨立前景頁面
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明並按「建立房間」
  2. 小華在另一頁選「線上雙人」，填小華及小明畫面房碼，按「加入房間」
  3. 雙方按「準備」
  4. 依次點選第 1、2、1、2、1、2 欄，每手在確認後才下一手
  5. 小明點第 1 欄完成第 7 手
- **觀測通道**：兩頁房碼、席位、盤面、手數、欄按鈕、確認成功至對手畫面更新的經過時間
- **預期輸出**：
  1. 小明看到新房碼與「等待朋友加入」
  2. 雙方房碼一致，看到兩席且各認出自己的座位
  3. 雙方空盤、手數 0，只有小明的空欄可操作
  4. 前六手兩頁各落在對應欄最低空格，手數逐手等於 1 至 6。每手由落子方收到成功確認起 2 秒內，對手看見該棋及「輪到你了」。只有當前席可操作
  5. 第 1 欄紅方四連、兩頁手數 7 並看到「小明獲勝」，全部欄停用
- **必須不變**：同一房碼與原席位全程相同
- **預期 Red**：第 7 手後仍顯示下一回合
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊回應不能退回盤面

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：晚到快照回退棋盤
- **前置條件**：Fixture「雙頁空盤」；先留置小華的空盤同步回應
- **輸入**：小明落第 1 欄；小華先看到 1 手與新回合，再接收先前空盤回應；暫不交付其他更新
- **觀測通道**：小華畫面與交付的兩個 revision
- **預期輸出**：1 手盤與「輪到你了」維持
- **必須不變**：房碼、原座位與第 1 欄棋子相同
- **預期 Red**：畫面退回空盤或失去當前回合
- **需求依據**：FR-004、US1-4

#### FE-03 同機及人機入口可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：原模式入口失效
- **前置條件**：環境「資料庫」；首頁
- **輸入**：兩個獨立頁面各選「同機雙人」與「人機對戰」，皆點第 1 欄；同機再點第 2 欄
- **觀測通道**：兩頁棋盤及目前席位
- **預期輸出**：同機有紅黃各一子及輪替；人機有玩家棋子、電腦席走棋後回到玩家，電腦走棋期間停用輸入
- **必須不變**：原模式不切換
- **預期 Red**：人機玩家落子後沒有電腦落子
- **需求依據**：FR-017、US1-8

#### FE-04 線上桌遊採指定樣式

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上畫面
- **意圖**：線上盤面遺失指定視覺
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：雙方依序點第 1、2 欄
- **觀測通道**：畫面計算樣式與兩個棋子的可讀名稱
- **預期輸出**：背景 #0B1630、兩棋 #F76472 和 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，棋子有文字名稱
- **必須不變**：原座位相同
- **預期 Red**：棋子皆顯示相同顏色
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-03 定時評估在沒有報到時保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：定時評估只改記憶體
- **前置條件**：環境「獨立 Store」；以 Store 房間為起點，小華以自身雜湊、O₀₂ 與原碼 joinRoom。雙席以 O₀₄、O₀₅ 在 T0 ready 並以小明先手，play 第 1 手第 1 欄，兩席 T0 sync；小華另於 T+29 sync
- **輸入**：T+30 直接執行 assessRooms，首次唯讀後在 T+60 再評估一次
- **觀測通道**：每次後立即 savedGame、moves、members
- **預期輸出**：第一次即 timeout、小華勝；第二次仍同一結果
- **必須不變**：已確認一手、雙方最後在線 T0／T+29 相同
- **預期 Red**：首次仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016

#### DB-04 同步只替期限內的原身分續期

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：到期報到被寫成重新在線
- **前置條件**：Fixture「Store 一手盤」；小華 T+2 同步一次
- **輸入**：小明 T+30 同步；首次讀取後另以獨立同前提房讓小華 T+31 同步
- **觀測通道**：兩次獨立同步的回傳與各自立即 members、savedGame
- **預期輸出**：小明讀到 paused 且自己的最後在線仍 T0；小華返回的房保存 timeout、小華勝，其最後在線 T+31
- **必須不變**：原盤一手，小明最後在線 T0
- **預期 Red**：小明最後在線變成 T+30
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### DB-05 拒絕的落子仍保存已到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：落子拒絕與應提交的裁定一起回滾
- **前置條件**：Fixture「Store 一手盤」；小華於 T0 加第 2 手第 2 欄，使小明成為當前席，再設定期限矩陣
- **輸入**：T+30 小明送第 2 欄及原 gameId、第 3 手、O₂₁。三個獨立房分別用矩陣 A、B、C；另以 D 驗等待不提前裁定
- **觀測通道**：拒絕結果與立即 savedGame、moves、members，期間沒有其他寫入
- **預期輸出**：四房均拒絕。A/B/C 的第一份保存資料分別為 timeout、timeout、void，勝方依矩陣。D 的結果仍 in_progress
- **必須不變**：各房原盤、手數、兩席最後在線相同
- **預期 Red**：A 的落子被拒絕但 savedGame 仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-06 離房依原資格處理已到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：離房把已到期結果改判認輸
- **前置條件**：Fixture「Store 一手盤」；矩陣 A、B、C 各一房；A 由到期席、B 由在線席、C 由任一到期席提出
- **輸入**：T+30 以原憑證雜湊與 O₂₂ 離開
- **觀測通道**：操作結果與立即 savedGame、moves、members
- **預期輸出**：A 和 C 拒絕並保留席位；B 可離開並釋出發起者席位；三房立即讀到矩陣裁定
- **必須不變**：確認棋步相同；仍有席位者最後在線相同
- **預期 Red**：B 讀到 resignation，或 A 讀到 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### BE-15 暫停門檻阻擋在線當前手

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/moves、POST /api/online/rooms/{roomId}/sync
- **意圖**：5 秒當下仍允許行棋
- **前置條件**：Fixture「HTTP 一手盤」；小華 T+4 sync，小明最後 T0
- **輸入**：三組房於 T+4.999、T+5、T+5.001 由小華／2／2／O₂₁；後兩組小華再同步
- **觀測通道**：moves 回應，先讀 savedGame、members，再讀同步快照
- **預期輸出**：前組 200，後兩組 409 GAME_PAUSED、paused
- **必須不變**：後兩組原盤一手、結果 in_progress，且小華最後在線仍為 T+4
- **預期 Red**：T+5 寫入了第 2 手
- **需求依據**：FR-005、FR-009、US2-2

#### BE-16 仍具資格者離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：對局中離房沒有裁定
- **前置條件**：Fixture「HTTP 一手盤」；兩組分別 playing 時 T0、已 paused 時 T+5（小明 T+4 同步、小華最後 T0）
- **輸入**：小華以 O₂₂ 離房後重送
- **觀測通道**：離開回應、savedGame、members
- **預期輸出**：兩組 200、原收據重播、房間快照為 null；立即讀到 resignation，小明勝，小華已無有效席位
- **必須不變**：原已確認棋步相同
- **預期 Red**：棋局結果仍 in_progress
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-17 期限內重啟回原席

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：重啟遺失已確認棋步
- **前置條件**：Fixture「HTTP 一手盤」；兩人 T+26 同步，保存同房資料
- **輸入**：停 HTTP 服務後在 T+29 啟動，原兩席各同步；第三人以原房碼 O₂₃ 加入
- **觀測通道**：重啟後第一次 sync 前先讀 savedGame、members，及三個 HTTP 回應
- **預期輸出**：首讀保留棋局 ID、手數、最後在線；兩人 200、原席、playing、原盤及輪小華；第三人加入拒絕
- **必須不變**：原房 ID、雙席、棋局及已確認棋步相同
- **預期 Red**：原憑證返回無房間
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-18 期限內報到不誤判到期

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：提前使可續局席位失效
- **前置條件**：Fixture「HTTP 一手盤」；小明 T0、小華 T+28 同步
- **輸入**：小明 T+29.999 傳送無 body sync
- **觀測通道**：回應、members、savedGame
- **預期輸出**：200、playing、canAct=true、原席，最後在線更新至 T+29.999
- **必須不變**：原盤一手，輪小華，結果 in_progress
- **預期 Red**：小明 canAct=false
- **需求依據**：FR-010、FR-011、US2-3

#### BE-19 已過期的報到只讀等待或終局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：已過期返回延長期限
- **前置條件**：Fixture「HTTP 一手盤」；獨立房套用矩陣 A、C、D；D 的小華 T+2 同步
- **輸入**：已到期的小明 T+30 同步，再讀持久狀態；兩個 D 房分別讓小華 T+31 返回及無人返回至 T+32 後由小明同步
- **觀測通道**：每次回應與其後的 members、savedGame
- **預期輸出**：A timeout 小華勝；C void 無勝方；D 首次 paused，T+31 返回組 timeout 小華勝，無人返回組 T+32 void；小明的 canAct=false
- **必須不變**：小明最後在線 T0、棋步相同，已裁定後回讀同一結果
- **預期 Red**：D 首次同步把小明最後在線變成 T+30
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-20 末手不得越過已生效的逾時

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：第七手覆蓋應先保存的逾時裁定
- **前置條件**：Fixture「HTTP 空盤」；前六手欄 1,2,1,2,1,2；四房依矩陣 A、B、C、D，保持小明為當前席
- **輸入**：小明 T+30／7／1／O₂₄ 落子
- **觀測通道**：拒絕回應，隨即 savedGame、moves、members，禁止先同步
- **預期輸出**：落子被拒；A/B/C 首讀結果依矩陣；D 原 result=in_progress
- **必須不變**：六手不變、兩席最後在線相同
- **預期 Red**：200 並改判 connect_four
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### BE-21 逾時離房按資格與既有裁定處理

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：截止時使用離房覆蓋應生效的逾時裁定
- **前置條件**：Fixture「HTTP 一手盤」；矩陣 A、B、C 各一房
- **輸入**：T+30 以小明 O₂₂ 離開
- **觀測通道**：HTTP 回應與立即 savedGame、members
- **預期輸出**：A、C 拒絕並保留原席；B 200 可以離開，保存 timeout 小明勝；其他結果按矩陣
- **必須不變**：棋步及其餘有效席在線紀錄不變
- **預期 Red**：B 被改判 resignation
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### FE-05 斷線後回原座位並處理到期

- **類型**：Acceptance Journey
- **介面／seam**：F3／斷線、重整與返回
- **意圖**：斷線後不能恢復最後確認的棋局
- **前置條件**：Fixture「雙頁一手盤」；使用獨立連線、可控服務時間
- **輸入**：
  1. 小明隔離連線，小華在 T+4 報到；到 T+5 觀看棋盤並嘗試操作第 2 欄
  2. T+6 解除隔離，小明重整原頁
  3. 新的同樣棋局中再隔離小明，使其最後在線為 T0，小華於 T+29 報到，到 T+30 顯示裁定；小明在 T+31 回原頁
- **觀測通道**：雙頁棋盤、回合、座位、提示與欄按鈕
- **預期輸出**：
  1. 小華見「等待重連」，棋盤停用，仍只有第 1 欄一棋
  2. 雙頁恢復一手盤、原位，只有小華可落子
  3. 小華見同一棋局的逾時勝利，兩頁鎖盤且返回後仍是同一結果
- **必須不變**：每組原棋盤與手數相同
- **預期 Red**：原頁重整後變成新座位
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-06 對手在畫面看到認輸鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：對手沒有看到勝方
- **前置條件**：Fixture「雙頁一手盤」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁面
- **預期輸出**：顯示「小華獲勝。小明已認輸」且所有欄停用
- **必須不變**：仍只有第 1 欄原棋
- **預期 Red**：畫面仍顯示小華可落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-22 訊息按提交順序重啟後可讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：已確認訊息重啟後遺失順序
- **前置條件**：Fixture「HTTP 一手盤」
- **輸入**：小明 O₃₀ 送「你好」，小華 O₃₁ 送「換你了」，重啟同資料庫後兩席 GET；另以兩個獨立房在 waiting 與 finished 各送「你好」並讀回
- **觀測通道**：POST 回應、重啟後兩份 GET、前後 savedGame
- **預期輸出**：200，雙方依序收到序號 1、2，暱稱與 senderMemberId 對應；另兩房都讀到原文
- **必須不變**：盤面、手數、先手及裁定相同
- **預期 Red**：重啟後清單只剩末筆
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### BE-23 房外憑證無法存取聊天

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：持房碼者能無權存取聊天
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小美持房碼及房 ID、用自己的 Bearer GET，並以 O₃₂ 送「第三人」
- **觀測通道**：兩個回應；小明 GET
- **預期輸出**：兩次 403 ROOM_FORBIDDEN，房外回應零則訊息
- **必須不變**：小明讀到原兩則與順序
- **預期 Red**：小美 GET 收到兩則訊息
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-24 空白不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：純空白寫入聊天
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小明 O₃₂ 送兩個 ASCII 空格
- **觀測通道**：POST 回應，立刻用小華 GET
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原兩則和序號相同
- **預期 Red**：出現第三則空白
- **需求依據**：FR-013、US3-2

#### BE-25 聊天上限以 Unicode 碼位計

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：有效碼位數被 UTF-16 長度取代
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：三個獨立樣本送 99 個「🙂」、100 個「🙂」、101 個「好」，各用 O₃₂
- **觀測通道**：POST 回應及小華 GET
- **預期輸出**：前兩組各 200 且新訊息完整原文；101 組 400 MESSAGE_TOO_LONG 且恰有原兩則
- **必須不變**：兩則原訊息與次序相同
- **預期 Red**：100 個「🙂」被拒絕
- **需求依據**：FR-013、US3-2

#### BE-26 重送訊息不新增第二筆

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET /api/online/rooms/{roomId}/messages
- **意圖**：重送獲得新訊息序號
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小明 O₃₂ 送「第三句」同時兩次，然後同 O₃₂ 改送「改字」
- **觀測通道**：三份回應、小華 GET
- **預期輸出**：兩次 200 同收據及第 3 號訊息；改字 409 OPERATION_CONFLICT；清單恰有三筆
- **必須不變**：原兩則位置相同
- **預期 Red**：同一內容以第 3、4 號各入列
- **需求依據**：FR-012、FR-016

#### BE-27 聊天不替暫離者報到

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST /api/online/rooms/{roomId}/messages、OnlineRoomStore.members
- **意圖**：發訊息續期導致恢復走棋
- **前置條件**：Fixture「HTTP 兩則訊息」；小明最後 T0、小華 T+2 報到
- **輸入**：小明 T+10 以 O₃₂ 送「仍在等」；第一份觀察後不再報到，T+30 用小明 sync
- **觀測通道**：回應、立即 members、GET、savedGame；再觀察 T+30 回應
- **預期輸出**：T+10 訊息只入列一次，小明最後在線仍 T0；T+30 小明 canAct=false、paused
- **必須不變**：棋步及原兩則相同，小華最後在線 T+2
- **預期 Red**：最後在線變成 T+10
- **需求依據**：FR-010、FR-012

#### BE-28 聊天期限與裁定同時生效

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST、GET /api/online/rooms/{roomId}/messages、OnlineRoomStore.savedGame、members
- **意圖**：發訊息放行已到期席位
- **前置條件**：Fixture「HTTP 兩則訊息」；矩陣 A、B、C、D 各一房
- **輸入**：小明 T+30 以 O₃₂ 送「到期檢查」。D 再用獨立房由未到期仍暫離的小華送同一句
- **觀測通道**：回應，先唯讀 savedGame、members 再由有會籍席 GET；沒有 sync
- **預期輸出**：A、C、D 的小明請求拒絕、原訊息相同；B 在線小明可送且只新增一筆，保存 timeout 小明勝；D 小華可送且只新增一筆，等待、無勝方；其餘終局按矩陣
- **必須不變**：原兩則順序、棋步與最後在線不變
- **預期 Red**：到期小明的訊息出現在清單
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US2-4

#### FE-07 兩席聊天並在重整後保留順序

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4／原頁重整與房內聊天
- **意圖**：重整後室內聊天出現不同內容次序
- **前置條件**：Fixture「雙頁一手盤」；第三個獨立頁面使用小美身分
- **輸入**：
  1. 小明傳送「你好」，小華傳送「<b>將軍</b>」
  2. 小明重整原頁
  3. 小美填該房碼嘗試加入該已開局房間
- **觀測通道**：三頁可見的訊息、作者、盤面、手數與回合
- **預期輸出**：
  1. 兩頁依序看到小明「你好」、小華的原字串，標記未成為元素
  2. 兩頁讀回同一順序、作者與內容
  3. 小美沒有該房訊息
- **必須不變**：原一手盤、手數與輪小華相同
- **預期 Red**：重整後次序反轉
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-005、US3-1、US3-2、US3-3

#### FE-08 畫面顯示不合規訊息提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：非法聊天輸入沒有對應提示
- **前置條件**：Fixture「雙頁一手盤」；小華已傳「你好」
- **輸入**：小明在獨立樣本分別輸入兩個空格及 101 個「好」後傳送
- **觀測通道**：小明聊天提示、草稿與兩頁訊息
- **預期輸出**：分別看到「請輸入訊息」與「訊息最多 100 字」
- **必須不變**：保留原草稿及原訊息「你好」
- **預期 Red**：看到沒有任何提示的新訊息
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 一方確認落子至對手看到盤面與新回合 ≤ 2 秒 | Acceptance Journey | FE-01 | 直接對旅程前六手逐次斷言，不以平均值代替。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-05 |
| FR-003 | US1 | BE-03、FE-01 |
| FR-004 | US1 | BE-06、BE-14、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-13、FE-01、DB-05、BE-15、BE-20 |
| FR-006 | US1 | BE-11、BE-12、BE-13、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2 | DB-06、BE-16、BE-21、FE-06 |
| FR-009 | US2 | BE-15、FE-05 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-06、BE-17、BE-18、BE-19、BE-20、BE-21、FE-05、BE-27、BE-28 |
| FR-011 | US1、US2 | BE-14、DB-04、BE-17、BE-18、BE-19、FE-05 |
| FR-012 | US3 | BE-22、BE-26、BE-27、BE-28、FE-07 |
| FR-013 | US3 | BE-23、BE-24、BE-25、FE-07、FE-08 |
| FR-014 | US3 | FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-14、DB-03、DB-04、DB-05、DB-06、BE-16、BE-17、BE-19、BE-20、BE-21、FE-05、BE-22、BE-28、FE-07 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-06、BE-07、BE-13、BE-14、DB-03、DB-05、DB-06、BE-16、BE-20、BE-21、BE-23、BE-26、BE-28 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-06 |
| SC-004 | US2、US3 | BE-17、BE-22 |
| SC-005 | US3 | BE-22、BE-23、FE-07 |

- FR-017、FR-018、NFR-001、SC-002 只由前端組驗證，因其結果是模式操作、視覺樣式或畫面更新時間。FR-016、SC-003 的競態及拒絕副作用以後端組驗證，瀏覽器不負責可重現的交易交錯。

## 風險與未涵蓋

- 固定 Clock 只控制業務時間。參考的 Spring `fixedDelay` 排程可能在命令抵達前或首次唯讀前先完成判定，且研究未證實能停用或單步。HTTP 案例可驗授權、回應及觀察到的已保存結果；其結果不足以歸因。獨立 Store 案例只證明其公開命令交易，HTTP、服務接線與解析仍由原案例驗。B4 缺等價 Store 方法，發訊息請求自己提交逾時終局的歸因未涵蓋。其他 HTTP 命令的逐層寫入歸因亦有同樣限制。
- `savedGame` 只讀已存棋步及結果。`members` 只讀有效席位及最後在線。兩者未提供已持久化的暫停狀態或版本，暫離時的快照／畫面可見性有案，暫停狀態由哪個 HTTP 請求保存仍待唯讀能力。D4 規劃以重啟後 GET 驗資料，現有參考無直接 D4 API 宣告。
- 合約列出期限錯誤集合，未統一定義同一輸入同時違反數項校驗時錯誤碼的優先次序。正常拒絕案例固定其餘有效條件；重連競合斷言拒絕、席位、棋步和保存的裁定。實際服務、Spring 排程控制、雙頁時鐘注入與本機同步效能均待實作執行。故障後回滾的判定依 plan.md B3；現有能力證據未指出可可靠控制交易提交前中斷且禁止補判的入口。既有人機策略細節缺少規格，覆蓋模式入口、玩家落子、電腦席運作與輪替。
