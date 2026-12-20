# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md` 介面盤點、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 及 `project/reference/connect-four`（以下 reference 路徑均相對於 project）。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰、跨裝置接管及歷史清單，依 spec.md「Out of Scope」。所有 FR、NFR、SC 均納入其可驗證範圍。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立可重用的房間與行棋。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從原席與已確認的一手開始驗證期限與裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用原席、已確認棋局、同步及到期資格。 |

- 同級無依賴時沿用優先序；各案重建資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、MySQL 8.4 Testcontainers；公開 Store 與 HTTP | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1–F4 | Playwright Chromium、雙隔離頁連真後端 | `npm --prefix connect-four/frontend run test:e2e` |

開發專案及測試命令據 `plan.md` 與 `research.md` §4。以下採正式介面規劃；`reference/` 僅提供宣告及局部程式。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready`，`members/savedGame` | D1、D2 | 最後一席競爭、唯一開局、準備與棋局保存 | HTTP 授權轉接、畫面 |
| `OnlineRoomStore.play/leave/sync/assessRooms`，`savedGame/moves/members` | D1、D2、D3 | 真 MySQL 寫入、結果與時間保持、獨立期限評估 | HTTP 回應與排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、房內 `POST ready` | B1、D1、D2 | 准入拒絕與操作收據 | 畫面提示 |
| 房內 `POST moves`、`POST sync`、`POST leave` | B2、B3、D1–D3 | HTTP 回合、復原與期限資格、重播 | 若排程已寫入，單靠 HTTP 結果不能確認誰先保存 |
| 房內 `POST messages`、`GET messages`、`POST sync` | B4、D4、B3 | 授權、文字、排序、唯讀聊天與快照 | 瀏覽器文字節點；合約尚未對應到獨立聊天 Store 宣告 |
| 模式選單、等候畫面、欄按鈕與結果 | F1、F2 | 操作和狀態呈現、舊快照鎖盤、實時同步 | MySQL 事務歸因 |
| 兩個獨立頁面、原頁重整與聊天清單 | F3、F4 | 恢復原座及純文字呈現 | 原始保存交易 |

Store 的方法與唯讀查詢依 `research.md` §3 及 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。HTTP 路徑與資料以 OpenAPI 為準，參考宣告的舊欄位不作斷言。公開 Service 的 create、join、ready、play、leave、sync 是 HTTP 命令候選。領域 `OnlineRoom.play/evaluate/checkIn/resign/finish/snapshot` 僅判定或改記憶體。正式 HTTP 與畫面各在下方首次案例完成後可供 Fixture 使用。

## 測試資料與環境

### 環境

- **資料庫**：隔離 MySQL 8.4 `connect_four_test`，每個案例及參數列前以遷移建立全新資料庫；重啟案例保留同一個資料庫，結束才銷毀。瀏覽器使用測試服務 8194、5194，每案重新建立分頁資料。直接 Store 案只連測試資料庫，不啟動 HTTP 或排程。
- **時間**：除雙頁同步延遲採真實單調時間，注入業務時間從 UTC 2026-12-13 00:00:00（t=0）開始，只依案例指示推進。HTTP 能注入 Clock，`online` 下有每秒排程宣告，控制能力待驗證。時限案在刺激前停止所有無關頁面請求。
- **先手**：固定小明先手，另有指定小華先手的資料列。用相應席位的成員 ID 比對結果；獨立 Store 以公開準備入口可選擇的第一或第二席作輸入。
- **憑證與請求識別**：小明、小華、小美使用各自獨立生成的分頁憑證。操作識別以新 UUID 產生，記錄具名原值供重送；資料庫命令使用相同角色的憑證雜湊與原請求摘要。房碼、房間、棋局和成員的識別均由建立或加入回傳取得。下文 `/api/online/rooms/{roomId}` 簡稱「房內」。
- **畫面**：兩個獨立前景頁面，同一測試服務、無額外網路延遲；第三人另開頁。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 等候房 | 小明已建房 | 小明 POST `/api/online/rooms`，nickname=小明 | US1 BE-01 後 |
| 雙席房 | 小明、小華，皆未準備 | 等候房中，小華以原房碼及 nickname=小華 POST `/api/online/rooms/join` | US1 BE-02 後 |
| 空盤局 | 雙席房，小明先走 | 小明、小華依序房內 POST ready，各給新 operationId | US1 BE-04 後 |
| 一手局 | 空盤局，小明在第 1 欄底格，小華當前 | 小明以開局 gameId、turnNumber=1、columnNumber=1、新 operationId 房內 POST moves | US1 BE-05 後 |
| 七手終局 | 小明直連四 | 空盤局以各自憑證依次 POST moves，欄 1、2、1、2、1、2、1 | US1 BE-11 後 |
| Store 一手局 | 小明、小華的已提交一手局，最後在線均 t=0 | Store registerRoom 建小明、joinRoom 加小華、各準備一次且選第一席，play 由小明下第 1 手第 1 欄；全部以 t=0 | US1 DB-04 後 |
| 瀏覽器空盤 | 小明、小華雙獨立頁，小明先手 | 小明線上雙人建房，小華輸入回傳房碼加入，各按「準備」 | US1 FE-01 後 |
| 瀏覽器一手局 | 小明已在第 1 欄下首手 | 瀏覽器空盤，小明按第 1 欄，等兩頁各顯示一手 | US1 FE-01 後 |
| 一則訊息 | 一手局，含小明的「你好」 | 小明房內 POST messages，messageText=你好，保存原 operationId 及回應 | US3 BE-30 後 |

列自底向上編號；盤面陣列自頂向下。5 秒起 away、30 秒起 expired。以下棋序的第 n 個欄號即 turnNumber=n，每手使用新 operationId，由先手與後手交替送出。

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

- 「等於」、「相同」或「維持」按值比對，物件比較所有列明欄位，棋盤按座標逐格比對；訊息清單比對順序、筆數及內容。
- 「僅」、「恰一」同時核對筆數及所列值；「不含」檢查指定資料沒有出現在回應或畫面；「前後」均採刺激前基線和刺激後首次觀測。時間條件含等號時寫明。

### US1 與朋友從建房玩到終局

#### DB-01 建房保存

- **類型**：TDD Slice
- **介面／seam**：D1／公開 Store 與唯讀查詢
- **意圖**：防止成員查詢為空
- **前置條件**：環境「資料庫、時間」
- **輸入**：小明以 Store registerRoom 輸入本案新房間、成員 UUID、房碼 CF0001、nickname=小明、原雜湊、建房 operationId 及摘要，t=0
- **觀測通道**：回傳及 members(房間 ID)
- **預期輸出**：恰一成員小明，成員 ID 等於輸入，ready=false、最後在線 t=0
- **必須不變**：無，起始無房
- **預期 Red**：成員查詢為空
- **需求依據**：FR-001、FR-015

#### DB-02 最後一席

- **類型**：TDD Slice
- **介面／seam**：D1／公開 Store 與唯讀查詢
- **意圖**：防止兩次均成功，或有效席位超過兩席
- **前置條件**：環境「資料庫、時間」；Store registerRoom 建小明、房碼 CF0002
- **輸入**：小華、小美各以新成員 UUID、暱稱及自己的憑證雜湊、operationId、房碼摘要於 t=0 同時 Store joinRoom(CF0002)
- **觀測通道**：回傳及 members(房間 ID)
- **預期輸出**：恰有一個成功准入，members 恰兩席，新增者是成功回傳的成員
- **必須不變**：小明 ID 與座位
- **預期 Red**：兩次均成功，或有效席位超過兩席
- **需求依據**：FR-002、FR-016

#### DB-03 唯一開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／公開 Store 與唯讀查詢
- **意圖**：防止同房回兩個棋局 ID
- **前置條件**：環境「資料庫、時間」；以 registerRoom/joinRoom 建 CF0003 小明、小華
- **輸入**：小明 Store ready 後，小華同時提交兩次原 ready(roomId,華雜湊,原 UUID,原摘要,t=0,第一席)；第二資料列重建相同房，在小華準備時改選第二席
- **觀測通道**：回傳、savedGame、members
- **預期輸出**：各資料列同房兩次收據相等，savedGame 恰一局、moves=[]、result=in_progress、firstMemberId 等於各列指定席位，兩人 ready=true
- **必須不變**：座位 ID
- **預期 Red**：同房回兩個棋局 ID
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 操作落子保存

- **類型**：TDD Slice
- **介面／seam**：D2／公開 Store 與唯讀查詢
- **意圖**：防止重送新增第 2 筆棋步
- **前置條件**：環境「資料庫、時間」；Store registerRoom/joinRoom 及雙方 ready 建 CF0004 小明先手空盤
- **輸入**：小明 Store play(roomId,明雜湊,原 UUID,原摘要,gameId,1,1,t=0) 同時送兩次
- **觀測通道**：回傳及 moves(gameId)、savedGame(roomId)
- **預期輸出**：兩份原收據相同，僅第 1 手欄 1，落在底列；下一手是小華
- **必須不變**：棋局 ID、先手
- **預期 Red**：重送新增第 2 筆棋步
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 以暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1、D1／房間 HTTP 合約與表列觀測
- **意圖**：防止第二次收到新房碼
- **前置條件**：環境「資料庫」
- **輸入**：小明 POST /api/online/rooms，nickname=小明、新 operationId，再送原請求
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：皆 201、room.id/code 與 receipt 相同，members 恰一席且是小明，原成員 ID 等於 youMemberId
- **必須不變**：首次成功後已分配席位
- **預期 Red**：第二次收到新房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 原房碼加入

- **類型**：TDD Slice
- **介面／seam**：B1、D1／房間 HTTP 合約與表列觀測
- **意圖**：防止重送分配新成員 ID
- **前置條件**：Fixture「等候房」
- **輸入**：小華以該 code、nickname=小華、新 operationId POST /api/online/rooms/join，重送原請求
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：皆 201，同房、同收據、youMemberId 為小華且異於小明
- **必須不變**：小明原席
- **預期 Red**：重送分配新成員 ID
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 房滿拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／房間 HTTP 合約與表列觀測
- **意圖**：防止小美取得有效席
- **前置條件**：Fixture「雙席房」
- **輸入**：小美用該 code、nickname=小美、新 operationId POST /api/online/rooms/join
- **觀測通道**：HTTP 回應及 members 首讀
- **預期輸出**：409 ROOM_FULL，不含房間資料
- **必須不變**：兩席及其識別
- **預期 Red**：小美取得有效席
- **需求依據**：FR-002、US1-2

#### BE-04 雙方各自準備

- **類型**：TDD Slice
- **介面／seam**：B1、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止小華重送後 game.id 改變
- **前置條件**：Fixture「雙席房」
- **輸入**：小明先房內 POST ready，小華再以新 operationId POST ready 並重送自己的原請求
- **觀測通道**：三次 HTTP 回應及 savedGame
- **預期輸出**：首回 room.game=null，後兩次 200 原收據與 game.id 相同，棋盤 42 格 null、moveCount=0、firstMemberId=小明、兩席均 ready
- **必須不變**：兩席成員 ID
- **預期 Red**：小華重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 同一手重疊送達

- **類型**：TDD Slice
- **介面／seam**：B2、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止回應成功但存了兩手
- **前置條件**：Fixture「空盤局」
- **輸入**：小明將同一 gameId、turnNumber=1、columnNumber=1、原 operationId 同時房內 POST moves 兩次
- **觀測通道**：兩次回應、moves 與 savedGame 首讀
- **預期輸出**：皆 200 且原收據相同；恰一手欄 1 底列、小華當前、下一手 2
- **必須不變**：game.id、firstMemberId
- **預期 Red**：回應成功但存了兩手
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-06 拒絕非當前席

- **類型**：TDD Slice
- **介面／seam**：B2／房間 HTTP 合約與表列觀測
- **意圖**：防止記入小華第 1 手
- **前置條件**：Fixture「空盤局」
- **輸入**：小華房內 POST moves，原 gameId、新 operationId、turnNumber=1、columnNumber=1
- **觀測通道**：HTTP 回應、savedGame 首讀
- **預期輸出**：409 WRONG_TURN
- **必須不變**：空盤棋步、in_progress、空勝方
- **預期 Red**：記入小華第 1 手
- **需求依據**：FR-005、US1-5

#### BE-07 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／房間 HTTP 合約與表列觀測
- **意圖**：防止新增第 2 手
- **前置條件**：Fixture「一手局」
- **輸入**：小華房內 POST moves，原 gameId、新 operationId、turnNumber=1、columnNumber=2
- **觀測通道**：HTTP 回應、savedGame 首讀
- **預期輸出**：409 STALE_TURN
- **必須不變**：原一手、in_progress、空勝方
- **預期 Red**：新增第 2 手
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕舊棋局

- **類型**：TDD Slice
- **介面／seam**：B2／房間 HTTP 合約與表列觀測
- **意圖**：防止任一棋局增加棋步
- **前置條件**：Fixture「一手局」
- **輸入**：小華房內 POST moves，以另一間以相同建房、加入、雙方準備流程建立之空盤局的 gameId、新 operationId、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP 回應、兩局 savedGame 首讀
- **預期輸出**：409 STALE_TURN
- **必須不變**：兩局棋步、結果及勝方
- **預期 Red**：任一棋局增加棋步
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／房間 HTTP 合約與表列觀測
- **意圖**：防止保存第七顆欄 3
- **前置條件**：Fixture「空盤局」；交替下第 3 欄六手
- **輸入**：小明房內 POST moves，以原 gameId、新 operationId、turnNumber=7、columnNumber=3
- **觀測通道**：HTTP 回應、savedGame 首讀
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：六手欄 3、in_progress、空勝方
- **預期 Red**：保存第七顆欄 3
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／房間 HTTP 合約與表列觀測
- **意圖**：防止欄 8 被存入
- **前置條件**：Fixture「空盤局」
- **輸入**：分別以獨立空盤由小明房內 POST moves，原 gameId、新 operationId、turnNumber=1、columnNumber=0 或 8
- **觀測通道**：HTTP 回應、savedGame 首讀
- **預期輸出**：各 400 INVALID_COLUMN
- **必須不變**：空盤、in_progress、空勝方
- **預期 Red**：欄 8 被存入
- **需求依據**：FR-005、US1-5

#### BE-11 棋步裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止末格同時連四被判和局
- **前置條件**：Fixture「空盤局」，每列重建
- **輸入**：房內 POST moves 依棋序欄號、每手的新 operationId 與遞增 turnNumber：直 1,2,1,2,1,2,1；橫 1,1,2,2,3,3,4；斜甲 1,2,4,6,2,1,1,6,7,4,6,6,7,1,2,6,3,3,2,5,7,7,1,2,4,1,6,3,7,7,3,2,3,4,5,4,4；斜乙 1,1,2,6,2,2,4,2,1,6,4,6,2,1,5,7,2,7,5,7,4,5,1,1,7,4；末格勝 2,7,4,6,2,7,6,1,7,1,3,7,2,2,4,3,2,5,5,2,7,3,5,1,6,4,7,4,1,3,1,1,3,4,3,6,5,5,4,5,6,6；和局 2,3,5,3,7,1,2,3,7,2,4,5,1,2,5,1,4,1,1,1,3,2,4,7,7,3,2,5,3,6,6,6,5,5,7,4,7,4,4,6,6,6
- **觀測通道**：每手回應、savedGame 首讀
- **預期輸出**：末手前 in_progress；末手 result=connect_four，直、橫、斜甲勝小明，斜乙、末格勝小華；和局 result=draw、winnerMemberId=null；終局 currentMemberId、turnNumber 均 null；手數等於各序列長度
- **必須不變**：已確認棋步順序及先手
- **預期 Red**：末格同時連四被判和局
- **需求依據**：FR-006、FR-015、US1-6

#### BE-12 終局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止勝方被改寫
- **前置條件**：Fixture「七手終局」
- **輸入**：小華用原 gameId、新 operationId、turnNumber=8、columnNumber=2，房內 POST moves
- **觀測通道**：HTTP 回應、savedGame 首讀
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：七手、connect_four、小明勝
- **預期 Red**：勝方被改寫
- **需求依據**：FR-005、FR-016、US1-5

#### BE-13 離房釋位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／房間 HTTP 合約與表列觀測
- **意圖**：防止小明仍 ready=true
- **前置條件**：Fixture「雙席房」；小明房內 POST ready
- **輸入**：小華房內 POST leave，新 operationId；首讀後小美用原房碼加入
- **觀測通道**：leave 回應、members 首讀、小美 join 回應
- **預期輸出**：leave 200，members 首讀恰一及小明 ready=false；小美 201 填補空席
- **必須不變**：小明 ID、座位、房碼
- **預期 Red**：小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-14 最後一席離開使房碼無效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／房間 HTTP 合約與表列觀測
- **意圖**：防止小美取得已關房席位
- **前置條件**：Fixture「等候房」
- **輸入**：小明房內 POST leave，新 operationId；小美以原 code、nickname=小美、新 operationId 加入
- **觀測通道**：兩 HTTP 回應與 members
- **預期輸出**：leave 200；join 404 ROOM_NOT_FOUND；無有效席位
- **必須不變**：原房間識別
- **預期 Red**：小美取得已關房席位
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-15 同一鍵改請求拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D1／房間 HTTP 合約與表列觀測
- **意圖**：防止回原成功收據給不同欄
- **前置條件**：Fixture「一手局」；保留小明原操作 UUID
- **輸入**：小明用該 UUID、原 gameId、turnNumber=1、columnNumber=2，房內 POST moves
- **觀測通道**：HTTP 回應、savedGame
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：唯一一手欄 1
- **預期 Red**：回原成功收據給不同欄
- **需求依據**：FR-016

#### FE-01 從雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B3／使用者頁面與表列 HTTP
- **意圖**：防止小華頁看不到第七手或小明勝方
- **前置條件**：環境「畫面、先手、資料庫」
- **輸入**：
  1. 小明選「線上雙人」輸入暱稱建立房間，小華於獨立頁輸入暱稱與回傳房碼加入。
  2. 兩頁各按「準備」。
  3. 小明點第 1 欄，從其成功回應計時到小華頁看到該手及回合。
  4. 其餘依序由當前玩家點 2、1、2、1、2、1。
- **觀測通道**：兩頁房碼、席位、棋盤、可用欄位、回合文字及落子成功回應時間
- **預期輸出**：
  1. 房碼相同，各顯示小明、小華及各自席位。
  2. 共用空盤；小明「輪到你了」，小華「等待對手落子」。
  3. 兩頁顯示欄 1 底列一顆與小華當前；小華頁於成功回應後 ≤2 秒顯示該手及新回合。
  4. 兩頁皆顯示七手與「小明獲勝」，所有落子欄停用。
- **必須不變**：同一房碼與兩原席
- **預期 Red**：小華頁看不到第七手或小明勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊版本不回退

- **類型**：TDD Slice
- **介面／seam**：F2／使用者頁面與表列 HTTP
- **意圖**：防止只顯示一手
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：扣住一手時的小明 sync 回應，小華下第 2 欄；小明頁先收到兩手的新 revision，才交付扣住回應
- **觀測通道**：小明頁棋盤、確認手數、回合
- **預期輸出**：仍兩手、兩底格和「輪到你了」
- **必須不變**：新版本盤面與回合
- **預期 Red**：只顯示一手
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人輪替

- **類型**：TDD Slice
- **介面／seam**：F1／使用者頁面與表列 HTTP
- **意圖**：防止連下兩顆同色
- **前置條件**：環境「畫面」
- **輸入**：選「同機雙人」依序點第 1、2 欄
- **觀測通道**：同機棋盤
- **預期輸出**：底列第 1、2 欄各一顆、紅黃輪替
- **必須不變**：其餘棋格為空
- **預期 Red**：連下兩顆同色
- **需求依據**：FR-017、US1-8

#### FE-04 人機電腦回合

- **類型**：TDD Slice
- **介面／seam**：F1／使用者頁面與表列 HTTP
- **意圖**：防止能在電腦走棋期間再下棋
- **前置條件**：環境「畫面」
- **輸入**：選「人機對戰」，玩家點第 1 欄
- **觀測通道**：棋盤與欄按鈕
- **預期輸出**：電腦走棋期間停用欄，完成後有玩家、電腦各一棋
- **必須不變**：玩家第 1 欄棋子
- **預期 Red**：能在電腦走棋期間再下棋
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／使用者頁面與表列 HTTP
- **意圖**：防止棋色或背景不符 UI 規劃
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小華點第 2 欄
- **觀測通道**：兩頁版面及實際樣式
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，使用 UI 規劃的系統 sans-serif 字型堆疊
- **必須不變**：小明第 1 欄棋子
- **預期 Red**：棋色或背景不符 UI 規劃
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-05 排程獨立保存 30 秒裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／公開 Store 與唯讀查詢
- **意圖**：防止首次唯讀仍 in_progress
- **前置條件**：Fixture「Store 一手局」；小華於 t=26 Store sync；首讀 savedGame 為 in_progress
- **輸入**：直接呼叫 Store assessRooms，時鐘 t=30
- **觀測通道**：首次 savedGame、moves、members，隨後 t=57 再執行同一評估並唯讀
- **預期輸出**：首次即 result=timeout、winner=小華；再次評估為同一終局
- **必須不變**：原棋步、兩員 lastSeenAt 分別 t=0、t=26
- **預期 Red**：首次唯讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 停機跨雙期限保留先前勝方

- **類型**：TDD Slice
- **介面／seam**：D2、D3／公開 Store 與唯讀查詢
- **意圖**：防止只按 t=57 的兩席狀態判 void
- **前置條件**：Fixture「Store 一手局」；小華 t=26 Store sync；t=26 至 t=57 不執行任何評估或命令
- **輸入**：Store assessRooms 時鐘 t=57
- **觀測通道**：首次 savedGame、members
- **預期輸出**：result=timeout、winner=小華，依小明 t=30 時小華僅 4 秒未同步
- **必須不變**：原棋步與兩席 lastSeenAt
- **預期 Red**：只按 t=57 的兩席狀態判 void
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 到期落子前保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／公開 Store 與唯讀查詢
- **意圖**：防止操作未新增棋步但 savedGame 仍 in_progress
- **前置條件**：Fixture「Store 一手局」；小華 t=0 Store play 第 2 手欄 2，t=26 Store sync；其後首讀仍 in_progress
- **輸入**：t=30 Store play(roomId,明雜湊,新 UUID,該請求摘要,gameId,3,1,當前時間)
- **觀測通道**：命令結果；同一資料庫由新連線立即 savedGame、members、moves，其間無 HTTP、同步或排程
- **預期輸出**：沒有新增落子，首次持久讀即 timeout、小華勝
- **必須不變**：原兩手及 t=0、t=26
- **預期 Red**：操作未新增棋步但 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 到期離房前保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／公開 Store 與唯讀查詢
- **意圖**：防止離房未生效但 savedGame 仍 in_progress
- **前置條件**：Fixture「Store 一手局」；小華 t=26 Store sync，首讀仍 in_progress
- **輸入**：t=30 Store leave(roomId,明雜湊,新 UUID,離房摘要,當前時鐘)
- **觀測通道**：命令結果；同一資料庫由新連線立即 savedGame、members，其間無 HTTP、同步或排程
- **預期輸出**：小明仍在席，首次持久讀即 timeout、小華勝
- **必須不變**：原棋與 t=0、t=26
- **預期 Red**：離房未生效但 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### DB-09 對手暫離仍具資格可直接認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／公開 Store 與唯讀查詢
- **意圖**：防止誤續期小華並判小華 timeout 勝
- **前置條件**：Fixture「Store 一手局」；小華 t=4 Store sync；之後不評估期限，savedGame 仍 in_progress
- **輸入**：t=31 Store leave(roomId,華雜湊,新 UUID,離房摘要,當前時鐘)
- **觀測通道**：命令結果；立即 savedGame、members，其間無 HTTP、同步或排程
- **預期輸出**：保存 resignation 且小明勝；小華離席
- **必須不變**：原一手及小明 t=0
- **預期 Red**：誤續期小華並判小華 timeout 勝
- **需求依據**：FR-008、FR-010、US2-4

#### BE-16 合法主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止離房回應成功但未保存認輸
- **前置條件**：Fixture「一手局」，t=0
- **輸入**：小明房內 POST leave，新 operationId；首讀後重送相同請求
- **觀測通道**：兩次 HTTP 回應及 savedGame、members 首讀
- **預期輸出**：首次 200 且結果 resignation、勝方小華，小明有效席已釋出；第二次 200 原 receipt、room=null
- **必須不變**：原一手
- **預期 Red**：離房回應成功但未保存認輸
- **需求依據**：FR-008、FR-016、US2-1

#### BE-17 5 秒界線暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止t=5 仍可落子
- **前置條件**：Fixture「一手局」各建一房；小華 t=4 POST sync
- **輸入**：小華用當前 gameId、新 operationId、turnNumber=2、columnNumber=2 房內 POST moves，兩資料列時間 t=4.999 與 t=5
- **觀測通道**：落子回應及 moves、members 首讀；之後小華 POST sync 讀暫停快照
- **預期輸出**：前列 200 第 2 手；後列 409 GAME_PAUSED、仍一手，後續同步快照 paused；若該同步才首次保存 paused，只計入 5 秒拒絕和快照觀測
- **必須不變**：兩列最後在線均小明 t=0、小華 t=4；第一手不變
- **預期 Red**：t=5 仍可落子
- **需求依據**：FR-009、FR-010、US2-2

#### BE-18 30 秒前原身分回位

- **類型**：TDD Slice
- **介面／seam**：B3、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止重啟後小明掉席
- **前置條件**：Fixture「一手局」；小華 t=26 POST sync；HTTP 停止並保留資料，t=29.999 重啟
- **輸入**：小明以原憑證房內 POST sync；首讀後小美用房碼及暱稱加入
- **觀測通道**：sync 與 join 回應、members 首讀
- **預期輸出**：200，playing、小明原 youMemberId、moveCount=1、小華當前；小明 lastSeenAt=t=29.999；小美拒絕且未取得原席
- **必須不變**：game.id、原棋與小華 lastSeenAt=t=26
- **預期 Red**：重啟後小明掉席
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-19 到期回應限權且不續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止小明 lastSeenAt 改 t=30
- **前置條件**：Fixture「一手局」；小華 t=26 POST sync
- **輸入**：t=30 小明原憑證房內 POST sync
- **觀測通道**：回應；members、savedGame 首讀
- **預期輸出**：200，finished、game.result=timeout、winnerMemberId=小華、canAct=false、messages=[]；保存 timeout
- **必須不變**：盤面一手；小明 t=0、小華 t=26
- **預期 Red**：小明 lastSeenAt 改 t=30
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-20 到期且對手暫離保持等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止提早判小華勝或 void
- **前置條件**：Fixture「一手局」；小華 t=4 POST sync
- **輸入**：t=30 小明原憑證房內 POST sync
- **觀測通道**：HTTP 回應、savedGame、members 首讀
- **預期輸出**：200、room.status=paused、canAct=false、game.result=in_progress、winnerMemberId=null
- **必須不變**：原棋及最後在線 t=0、t=4
- **預期 Red**：提早判小華勝或 void
- **需求依據**：FR-010、US2-4

#### BE-21 尚具資格對手同步後勝出

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止小華同步後仍等待或變作廢
- **前置條件**：Fixture「一手局」；小華 t=4 POST sync；t=30 小明 POST sync 可見 paused
- **輸入**：t=31 小華用原憑證房內 POST sync
- **觀測通道**：HTTP 回應、savedGame、members 首讀
- **預期輸出**：200、timeout、小華勝，保存同結果
- **必須不變**：原一手與小明 t=0
- **預期 Red**：小華同步後仍等待或變作廢
- **需求依據**：FR-010、US2-4

#### BE-22 尚具資格對手直接離房判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止離房被當同步並判小華 timeout 勝
- **前置條件**：Fixture「一手局」；小華 t=4 POST sync；t=30 小明 POST sync 可見 paused
- **輸入**：t=31 小華房內 POST leave，新 operationId
- **觀測通道**：回應、savedGame、members 首讀
- **預期輸出**：200、保存 resignation、小明勝；小華有效席不可讀回
- **必須不變**：原一手、小明 t=0
- **預期 Red**：離房被當同步並判小華 timeout 勝
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-23 雙席均到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2／房間 HTTP 合約與表列觀測
- **意圖**：防止小華等於 30 秒時仍可取得 timeout 勝
- **前置條件**：Fixture「一手局」；小華 t=4 POST sync；t=30 小明 POST sync 可見 paused
- **輸入**：t=34 小華原憑證房內 POST sync
- **觀測通道**：HTTP 回應、savedGame、members 首讀
- **預期輸出**：200，finished、void、winnerMemberId=null，保存作廢
- **必須不變**：棋步與 t=0、t=4
- **預期 Red**：小華等於 30 秒時仍可取得 timeout 勝
- **需求依據**：FR-010、US2-4

#### BE-24 逾期新落子遭拒仍裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止拒絕正確但首讀仍 in_progress
- **前置條件**：Fixture「一手局」；小華 t=0 先下第 2 手第 2 欄，使小明成為當前席；小華 t=26 POST sync
- **輸入**：t=30 小明房內 POST moves，原 gameId、新 operationId、turnNumber=3、columnNumber=1
- **觀測通道**：回應及立即 savedGame、moves、members；首讀前不再同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝
- **必須不變**：原手數、棋步及 t=0、t=26
- **預期 Red**：拒絕正確但首讀仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 逾期新離房遭拒仍裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止判認輸或首讀仍 in_progress
- **前置條件**：Fixture「一手局」；小華 t=26 POST sync
- **輸入**：t=30 小明房內 POST leave，新 operationId
- **觀測通道**：回應及立即 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝，小明仍在席
- **必須不變**：兩席與 t=0、t=26、原棋步
- **預期 Red**：判認輸或首讀仍 in_progress
- **需求依據**：FR-010、FR-016、US2-4

#### BE-26 到期重播回原收據

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1–D3／房間 HTTP 合約與表列觀測
- **意圖**：防止回 403，或成功重播卻續期、沒有保存裁定
- **前置條件**：Fixture「一手局」；小華 t=26 POST sync；保留小明建房、準備及落子原請求，在獨立資料列改由小華建房、小明加入且小明先手以取得其加入收據
- **輸入**：各列 t=30 小明用原憑證重播自己的 create、join、ready 或 play 原請求，每房僅重播一種
- **觀測通道**：原與重播回應，立即 savedGame、members
- **預期輸出**：create/join 原 201，ready/play 原 200；receipt 等於初次收據；room.status=finished、game.result=timeout、小華勝、canAct=false、messages=[]，裁定已存
- **必須不變**：盤面、原席與 t=0、t=26
- **預期 Red**：回 403，或成功重播卻續期、沒有保存裁定
- **需求依據**：FR-010、FR-016、US2-4

#### BE-27 當前對手在線時先裁定再拒落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止合法手搶先寫入後才裁定
- **前置條件**：Fixture「一手局」；當前小華 t=26 POST sync
- **輸入**：t=30 小華房內 POST moves，原 gameId、新 operationId、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP、立即 savedGame、moves、members
- **預期輸出**：409 GAME_FINISHED；已保存 timeout、小華勝
- **必須不變**：原一手、t=0、t=26
- **預期 Red**：合法手搶先寫入後才裁定
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-28 仍可重連但暫離的當前席不能以落子返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止小華藉落子續期、得逾時勝
- **前置條件**：Fixture「一手局」；當前小華 t=4 POST sync
- **輸入**：t=30 小華房內 POST moves，原 gameId、新 operationId、turnNumber=2、columnNumber=2
- **觀測通道**：HTTP、立即 savedGame、moves、members
- **預期輸出**：409 GAME_PAUSED；in_progress、勝方空
- **必須不變**：原一手、t=0、t=4
- **預期 Red**：小華藉落子續期、得逾時勝
- **需求依據**：FR-009、FR-010、US2-4

#### BE-29 在線對手離房保留先到期勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止先判小華認輸而改為小明勝
- **前置條件**：Fixture「一手局」；小華 t=26 POST sync
- **輸入**：t=30 小華房內 POST leave，新 operationId
- **觀測通道**：HTTP、立即 savedGame、members
- **預期輸出**：成功離席；首次持久讀 timeout、小華勝
- **必須不變**：原一手、仍在席的小明 t=0
- **預期 Red**：先判小華認輸而改為小明勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### FE-06 隔離一頁後重連及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／使用者頁面與表列 HTTP
- **意圖**：防止期限內返回卻未恢復原盤
- **前置條件**：Fixture「瀏覽器一手局」兩個獨立案例房，各自從 t=0 開始
- **輸入**：
  1. 隔離小明頁連線，小華在 t=4 同步，小明仍為 t=0，到 t=5 觀察並嘗試第 2 欄。
  2. 續局房小華 t=26 同步後，小明 t=29.999 恢復連線並重整原頁。
  3. 逾時房小華 t=26 同步，小明保持離線至 t=30，小華同步。
- **觀測通道**：雙頁的回合、棋盤、原席與結果
- **預期輸出**：
  1. 兩房的小華頁均顯示「等待重連」、第 2 欄不接受操作。
  2. 小明回原座位、原一手及原棋局，小華可下第 2 欄。
  3. 逾時房小華獲勝，落子欄鎖定。
- **必須不變**：各房小明的第 1 手在原格
- **預期 Red**：期限內返回卻未恢復原盤
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 認輸結果鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／使用者頁面與表列 HTTP
- **意圖**：防止小華仍可下第 2 欄
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小華頁結果和欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」且不可落子
- **必須不變**：原一手
- **預期 Red**：小華仍可下第 2 欄
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-30 保存並唯讀排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／房間 HTTP 合約與表列觀測
- **意圖**：防止讀回清單順序相反
- **前置條件**：Fixture「一手局」
- **輸入**：t=1 小明房內 POST messages messageText=你好、小華送 回見，各用新 operationId；t=1 兩人各 GET messages
- **觀測通道**：兩個成功回應及兩份清單、moves/members 首讀
- **預期輸出**：皆 200；兩份清單依序為小明「你好」、小華「回見」，sequenceNumber=1、2
- **必須不變**：原盤、手數、回合及兩席最後在線
- **預期 Red**：讀回清單順序相反
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-31 聊天同操作只存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／房間 HTTP 合約與表列觀測
- **意圖**：防止清單出現重複訊息
- **前置條件**：Fixture「一則訊息」
- **輸入**：小明房內 POST messages 重送兩次原 operationId 與 messageText=你好
- **觀測通道**：回應、GET messages
- **預期輸出**：原狀態及 receipt 相同，清單恰一且原序號 1
- **必須不變**：已存的原文、發送者及順序
- **預期 Red**：清單出現重複訊息
- **需求依據**：FR-012、FR-016、US3-1

#### BE-32 房外不得讀

- **類型**：TDD Slice
- **介面／seam**：B4／房間 HTTP 合約與表列觀測
- **意圖**：防止小美讀到「你好」
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美只持房碼，以自己的憑證房內 GET messages
- **觀測通道**：HTTP 回應及隨後小明 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應不含房內訊息
- **必須不變**：合法席讀原清單
- **預期 Red**：小美讀到「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-33 房外不得寫

- **類型**：TDD Slice
- **介面／seam**：B4／房間 HTTP 合約與表列觀測
- **意圖**：防止清單新增小美的訊息
- **前置條件**：Fixture「一則訊息」
- **輸入**：小美以自己的憑證房內 POST messages，messageText=旁聽、新 operationId
- **觀測通道**：HTTP 及小明 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN、整份回應不含房內訊息
- **必須不變**：原一則訊息
- **預期 Red**：清單新增小美的訊息
- **需求依據**：FR-013、US3-2

#### BE-34 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4／房間 HTTP 合約與表列觀測
- **意圖**：防止空白訊息被保存
- **前置條件**：Fixture「一則訊息」
- **輸入**：小明房內 POST messages，messageText 為兩個 U+0020、新 operationId
- **觀測通道**：HTTP 及原席 GET messages
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原一則訊息
- **預期 Red**：空白訊息被保存
- **需求依據**：FR-013、US3-2

#### BE-35 按 Unicode 碼位計算上限

- **類型**：TDD Slice
- **介面／seam**：B4／房間 HTTP 合約與表列觀測
- **意圖**：防止100 碼位被 UTF-16 字元數錯拒
- **前置條件**：Fixture「一則訊息」各建一份
- **輸入**：小明房內 POST messages，新 operationId，分別送 100 個或 101 個 U+1F600
- **觀測通道**：HTTP 及原席 GET messages
- **預期輸出**：100 碼位為 200 並附原文、序號 2；101 碼位為 400 MESSAGE_TOO_LONG 且仍僅序號 1
- **必須不變**：原訊息
- **預期 Red**：100 碼位被 UTF-16 字元數錯拒
- **需求依據**：FR-012、FR-013、US3-2

#### BE-36 到期者聊天清單拒讀

- **類型**：TDD Slice
- **介面／seam**：B4、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止小明讀到「你好」
- **前置條件**：Fixture「一則訊息」；小華 t=26 POST sync
- **輸入**：t=30 小明 GET messages
- **觀測通道**：HTTP、members，再由小華 GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，不含房內訊息；小華讀回「你好」
- **必須不變**：清單及最後在線
- **預期 Red**：小明讀到「你好」
- **需求依據**：FR-013、US3-2

#### BE-37 逾期發訊拒絕仍裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止拒絕正確但未保存裁定
- **前置條件**：Fixture「一則訊息」；小華 t=26 POST sync
- **輸入**：t=30 小明房內 POST messages，messageText=晚安、新 operationId
- **觀測通道**：HTTP，立即 savedGame/members，之後小華 GET messages
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；無新增晚安
- **必須不變**：原訊息與兩席最後在線
- **預期 Red**：拒絕正確但未保存裁定
- **需求依據**：FR-010、FR-013、FR-016、US2-4

#### BE-38 逾期重播本人訊息收據

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／房間 HTTP 合約與表列觀測
- **意圖**：防止快照仍含聊天，或截止時間被續期
- **前置條件**：Fixture「一則訊息」；小華 t=26 POST sync
- **輸入**：t=30 小明房內 POST messages，原 operationId 及 messageText=你好
- **觀測通道**：回應、立即 savedGame/members，之後小華 GET messages
- **預期輸出**：200、receipt 等於原值且含原訊息；room.status=finished、canAct=false、messages=[]；已保存 timeout、小華勝
- **必須不變**：原清單、原盤及兩席最後在線
- **預期 Red**：快照仍含聊天，或截止時間被續期
- **需求依據**：FR-010、FR-013、FR-016

#### BE-39 到期同步隱藏已有聊天

- **類型**：TDD Slice
- **介面／seam**：B3、B4／房間 HTTP 合約與表列觀測
- **意圖**：防止已逾期快照仍有「你好」
- **前置條件**：Fixture「一則訊息」；小華 t=26 POST sync
- **輸入**：t=30 小明原憑證 POST sync
- **觀測通道**：HTTP、小華 GET messages
- **預期輸出**：200、canAct=false、messages=[]、timeout、小華勝；小華仍看到原訊息
- **必須不變**：原清單
- **預期 Red**：已逾期快照仍有「你好」
- **需求依據**：FR-010、FR-013

#### BE-40 暫離對手聊天不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／房間 HTTP 合約與表列觀測
- **意圖**：防止傳訊被算作同步，變為小華 timeout 勝
- **前置條件**：Fixture「一則訊息」；小華 t=4 POST sync
- **輸入**：t=31 小華房內 POST messages，messageText=等等、新 operationId
- **觀測通道**：回應、立即 savedGame、members、房內 GET messages
- **預期輸出**：200，room.status=paused、game.result=in_progress、勝方空；清單新增小華「等等」序號 2
- **必須不變**：盤面與最後在線 t=0、t=4
- **預期 Red**：傳訊被算作同步，變為小華 timeout 勝
- **需求依據**：FR-010、FR-012、US2-4

#### BE-41 尚在線勝方發訊仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／房間 HTTP 合約與表列觀測
- **意圖**：防止訊息成功但裁定延至之後
- **前置條件**：Fixture「一則訊息」；小華 t=26 POST sync
- **輸入**：t=30 小華房內 POST messages，messageText=下次玩、新 operationId
- **觀測通道**：回應、立即 savedGame、members 及 GET messages
- **預期輸出**：200，回應及首讀 timeout、小華勝；清單新增「下次玩」序號 2
- **必須不變**：原盤、原訊息及 t=0、t=26
- **預期 Red**：訊息成功但裁定延至之後
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### FE-08 兩席聊天並重整原頁

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／使用者頁面與表列 HTTP
- **意圖**：防止重整後訊息反序
- **前置條件**：Fixture「瀏覽器一手局」，另開小美頁
- **輸入**：
  1. 小明輸入「你好」並傳送，小華輸入「回見」並傳送。
  2. 小華重整原頁後恢復。
  3. 小美以自己的頁面及原房碼嘗試加入，再用自己的憑證對此房間發送 GET messages。
- **觀測通道**：各頁聊天順序、暱稱、原盤與回合
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「回見」。
  2. 小華仍是原席、清單順序與內容相同，最後確認一手及小華回合均維持。
  3. 小美沒有該房訊息，HTTP 讀取不含房內資料。
- **必須不變**：原棋、手數、回合
- **預期 Red**：重整後訊息反序
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-09 標記字串純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／使用者頁面與表列 HTTP
- **意圖**：防止只顯示粗體「將軍」
- **前置條件**：Fixture「瀏覽器一手局」
- **輸入**：小明傳送 `<b>將軍</b>`
- **觀測通道**：小華頁聊天清單的文字及元素
- **預期輸出**：顯示完整原字串，訊息內容沒有生成 b 元素
- **必須不變**：棋盤及回合
- **預期 Red**：只顯示粗體「將軍」
- **需求依據**：FR-014、US3-3

#### FE-10 聊天輸入錯誤保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／使用者頁面與表列 HTTP
- **意圖**：防止草稿消失或空白訊息進清單
- **前置條件**：Fixture「瀏覽器一手局」；小明先送「你好」
- **輸入**：分房輸入兩個空格及 101 個「好」，嘗試傳送
- **觀測通道**：小明頁輸入、提示、聊天清單
- **預期輸出**：前者「請輸入訊息」、後者「訊息最多 100 字」；草稿維持
- **必須不變**：原聊天順序
- **預期 Red**：草稿消失或空白訊息進清單
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手本機 2 秒看到落子與新回合 | Acceptance Journey 單次斷言 | FE-01 | 規格為單筆硬門檻，可直接斷言。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-14 |
| FR-003 | US1 | DB-03、BE-04、FE-01 |
| FR-004 | US1 | BE-05、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-05、BE-06、BE-07、BE-08、BE-09、BE-10、BE-12、BE-27 |
| FR-006 | US1 | BE-11、FE-01 |
| FR-007 | US1 | BE-13、BE-14 |
| FR-008 | US2 | DB-09、BE-16、BE-22、BE-29、FE-07 |
| FR-009 | US2 | BE-17、BE-28、FE-06 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、FE-06、BE-37、BE-38、BE-39、BE-40、BE-41 |
| FR-011 | US2 | BE-18、BE-19、FE-06 |
| FR-012 | US3 | BE-30、BE-31、BE-35、BE-40、BE-41、FE-08 |
| FR-013 | US3 | BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-11、DB-05、DB-06、BE-18、BE-19、FE-06、BE-30、FE-08 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-01、BE-02、BE-04、BE-05、BE-12、BE-15、DB-05、DB-07、DB-08、BE-16、BE-24、BE-25、BE-26、BE-27、BE-29、BE-31、BE-37、BE-38、BE-41 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-05 |
| SC-004 | US3 | FE-08 |
| SC-005 | US3 | BE-30、BE-32、FE-08 |

後端的交易、重送歸因和期限精準分支由可控先後及唯讀查詢驗證，前端組驗畫面與實時同步。FR-017、FR-018、NFR-001、SC-002 僅由前端組驗證，HTTP 與 Store 無法量到畫面或渲染。SC-003 由後端組直接重疊送出同一請求，瀏覽器按鈕鎖定會阻止穩定重現。 FR-005 的錯誤分支、FR-007 的釋位與失效、FR-010 的重連期限矩陣、FR-011 的重啟保存、FR-016 的收據細節走 HTTP／Store；瀏覽器僅斷言會改變畫面或可用操作的部分。

## 風險與未涵蓋

- **期限歸因**。HTTP 保留真授權、回應、盤面與首讀查核。參考 `OnlineTestEnvironment.java` 的 `startHttp()` 啟用 online，而 `OnlinePresenceScheduler.java` 宣告每秒透過 Service 評估；凍結或跳轉 Clock 無法排除該程序先在 t=30 寫入。所有受影響案例先取 `savedGame/moves/members`，不以 POST sync 作首次取證。若排程已先寫入，HTTP 保護可見合約，但不能歸因該請求本身保存了裁定。
- **直接 Store 可隔離的效果**。以 `OnlineRoomStore(Connections)` 連同一隔離 MySQL 而不啟動 Spring 排程，直接執行 `assessRooms` 比對 t=30、延後至 t=57 的保存效果；這是定時評估候選，不能取代目標落子、離房、同步或重播。同一隔離方法亦分別執行 `play` 與 `leave` 的到期原操作者，以及仍具資格暫離席的認輸。它們接受原雜湊及摘要，能查出交易未提交、非法棋步、誤離席、錯誤勝方與可見的在線時間變動。舊摘錄未證實對應正式 HTTP 拒絕與回應組裝，故歸因限定該 Store 寫入。時間與席位由唯讀公開查詢取證；已離席的最後在線不能再從 `members` 讀出，故以認輸、勝方及席位釋出判定可見效果。
- **其餘命令候選**。HTTP/Service `play/leave/sync` 可發動原操作，但來源只有 `startHttp()` 啟用的應用，沒有獨立 Service 裝配及排程停用證據。`Store.sync` 能在真資料庫確認原席時間與裁定，但它會寫入，不能替拒絕落子、離房及發訊取證。`Store.play` 受控時鐘與原憑證雜湊可用於釐清落子；仍欠正式現役在線勝方、暫離當前席、已到期重播各路由的接線證據。`Store.leave` 可變更席位與結果，但命令回傳及已離席時間觀測不完整，HTTP 仍須保留。`registerRoom/joinRoom/ready` 有交易及收據簽章，尚無證據表明可等價執行各到期重播並交付限權快照；`play` 舊回傳型別也不足以證明限權 `messages` 或原 HTTP 狀態。聊天 `POST messages` 無已證實的獨立 Service 或 Store 入參，保留 HTTP 首讀並記錄保存歸因未證。GET 聊天只取聊天，不能證明裁定提交。`OnlineRoom.evaluate/checkIn/resign/finish/play` 無憑證交易；`createGame/addMove` 可造資料但不保留操作資格、收據或命令責任，均不能替代。未來須有經證實的排程隔離或寫入來源證據，才可將各 HTTP 命令保存歸因標為覆蓋。
- **錯誤呈現與舊模式**。OpenAPI 通用 `message` 未固定文案，只斷言錯誤碼及可觀察行為。參考資料未含可執行完整應用；人機策略與真實時限、接線須在有應用時驗證，此文件僅規劃。
- 真應用接線尚無法確認資料存取故障的精確注入點，操作收據、棋步與訊息提交的中途失敗回滾未視為已測。建房與加入衝突可由獨立 Store/HTTP 辨識，跨房異動的收據衝突仍待可控制的交易相交觀測。
