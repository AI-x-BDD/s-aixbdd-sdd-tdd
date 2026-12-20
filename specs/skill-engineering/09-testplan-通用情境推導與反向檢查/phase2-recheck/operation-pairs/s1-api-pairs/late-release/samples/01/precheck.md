# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：同目錄的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。納入 FR-001～FR-018、NFR-001、SC-001～SC-005。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰與單方重開、跨裝置接管及歷史對局清單。spec.md 的 Out of Scope 排除這些項目。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房間、座位與棋局入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的入房、準備、行棋與同步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用雙席棋局、重啟續局與期限情境 |

- US1 的房間與棋局供 US2 使用。US3 再沿用 US2 的持久化和重連時序。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3 O2、§4–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove/GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom/RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4、JaCoCo，connect-four/backend/src/test/java | mvn -f connect-four/backend/pom.xml verify |
| 前端 | F1、F2、F3、F4 | Node test runner 及 Playwright Chromium，connect-four/frontend/tests | npm --prefix connect-four/frontend test；npm --prefix connect-four/frontend run test:e2e |

測試層級與命令依 research.md §4 與 plan.md 的 Source Code。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 介面 US1 與朋友從建房玩到終局



### 介面 US2 離線後在期限內續局



### 介面 US3 在同一房間交換訊息



## 測試資料與環境

### 環境

- **資料庫**：以空白 MySQL 8.4 容器 connect_four_test 執行 Flyway，每案使用新資料庫。重啟案只重啟服務，沿用該案容器。
- **時間**：後端固定 T=2026-12-13T00:00:00Z，T+n 是之後 n 秒，微秒精度。每案按指定時間推進。雙頁速度案使用真實單調時間及無額外網路延遲的本機前景頁面。
- **先手**：固定小明（紅）先手；先手專案另測小華（黃）分支。
- **身分**：小明、小華、小美、小安各用獨立高熵 Bearer 或瀏覽器分頁。對應 tokenHash 經各自憑證計算。新操作使用不同格式合法 UUID，重送使用已送的 UUID 與同一 body。重啟保留原頁憑證。房碼、房間／席位／棋局 ID 取首份成功回應；Store 建立時的 ID 由測試呼叫者預先產生。
- **直接資料邊界**：按 research.md §3–4 使用 MySQL 連線建構 OnlineRoomStore；獨立 Store 案不啟動 HTTP context。HTTP 整合重啟與 Clock 有參考入口，是否能控制排程須在實作時驗證。
- **瀏覽器**：本機測試埠 8194、5194，Chromium 分開的 BrowserContext，雙頁從模式選單開始。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候雙席 | 小明紅、小華黃 | T 透過 registerRoom 建房及 joinRoom，以原憑證摘要與新操作 UUID | US1 DB-01 之後 |
| Store 空局 | Store 等候雙席，紅先 | T 以兩個原身分 ready，首手選紅 | US1 DB-02 之後 |
| HTTP 單席 | 小明建房 | T POST /api/online/rooms，nickname=小明 | US1 BE-01 之後 |
| HTTP 雙席 | 小明和小華 | HTTP 單席，T 小華 POST /api/online/rooms/join，nickname=小華，code=原房碼 | US1 BE-02 之後 |
| HTTP 空局 | 兩人已準備、小明先手 | HTTP 雙席，T 各 POST /api/online/rooms/{roomId}/ready | US1 BE-03 之後 |
| HTTP 一手 | 首手小明下第 1 欄，小華下一手 | HTTP 空局，T 小明 POST /api/online/rooms/{roomId}/moves，gameId=開局所得、turnNumber=1、columnNumber=1，保留原 HTTP 狀態及收據 | US1 BE-05 之後 |
| Store 一手 | 小明首手第 1 欄，小華下一手 | Store 空局，T 原紅席 Store.play，棋局 ID 取 ready 結果、手數 1、欄 1 | US1 DB-03 之後 |
| HTTP 有訊息 | HTTP 一手，小明已送「你好」 | T 以原紅席 POST /api/online/rooms/{roomId}/messages，messageText=你好，保留原發訊 UUID、狀態和收據 | US3 BE-36 之後 |

棋局樣本使用 7 欄 × 6 列，依重力由底向上；紅先樣本的第奇數手為紅，第偶數手為黃。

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

數值、字串、空值與布林逐值相等。棋盤按頂列至底列、每列由左至右逐格比較；落點列號自底列 1 起算。列表按指定順序逐項相等。收據按合約欄位比較，快照另行比較；必須不變比較輸入前已觀察的指定欄位。未顯示或回應不含指查無該文字、元素或資料。次序依指定可觀測事件，門檻含等號。下文 HTTP 寫入均帶上述 operationId；落子帶開局 gameId 及指定 turnNumber、columnNumber，準備與離開 body 只含 operationId。簡寫 create/join/ready/moves/sync/leave/messages 對應合約同名操作，除 GET messages 外均 POST。Store 的命令附相同語意的 requestHash、tokenHash、ID 與時間。

### US1 與朋友從建房玩到終局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom/joinRoom/members；ready/savedGame；play/moves（research.md §3） | D1、D2 | 真 MySQL 席位唯一、開局、持久棋步與回滾 | HTTP 授權接線、畫面 | DB-01～03 |
| OnlineRoom.play/snapshot（research.md §3） | B2 | 重力與連四判定 | 交易、授權、畫面 | BE-08 |
| POST rooms、join、ready、moves、sync、leave（OpenAPI） | B1、B2、B3 | HTTP 權限與命令契約、收據及當前快照 | 首寫來源須另取證，不能驗 DOM | BE-01～07 |
| 模式選單、等候、棋盤（UI §3–5） | F1、F2 | 模式可用、回合、結果、版面、舊回應與延遲 | 不證明交易歸因 | FE-01 及其後前端案例 |

#### DB-01 最後一席只能分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、joinRoom、members
- **意圖**：防止最後一席被重複分配
- **前置條件**：環境「資料庫」「時間」「身分」
- **輸入**：T 使用 registerRoom 以小明建房，之後小華、小安各以不同憑證與 operationId 同時對原碼 joinRoom
- **觀測通道**：兩次結果與第一次 members
- **預期輸出**：只有一人取得黃席；members 只有小明及成功加入者
- **必須不變**：小明的紅席與暱稱
- **預期 Red**：兩次均成功分配，或首讀出現第三個有效成員
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### DB-02 同一棋局只保存一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止重送準備重建空局
- **前置條件**：Fixture「Store 等候雙席」
- **輸入**：T 小明 ready，接著小華以同鍵同輸入並行送兩次 ready；兩組各固定抽籤紅及黃
- **觀測通道**：ready 和首次 savedGame，不經 sync
- **預期輸出**：同組只有一個棋局 ID，先手是指定席位，棋步空；黃先組先手為小華
- **必須不變**：雙方原席
- **預期 Red**：重送產生不同棋局 ID
- **需求依據**：FR-003、FR-015、FR-016、US1-3

#### DB-03 重送同一落子只寫一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、moves、savedGame
- **意圖**：防止同一操作重複保存棋步
- **前置條件**：Fixture「Store 空局」
- **輸入**：T 小明同鍵同本文並行送第 1 手第 1 欄兩次
- **觀測通道**：play 結果；立即 moves、savedGame
- **預期輸出**：兩次回原棋步；保存清單只有第 1 手第 1 欄；小華下一手
- **必須不變**：棋局 ID、先手及 in_progress
- **預期 Red**：出現第二手或不同收據棋步
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房重取原席

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止首次成功回應遺失後重建房
- **前置條件**：環境「資料庫」「身分」
- **輸入**：小明送 nickname=小明，丟棄首次回應的客戶端交付，再用原鍵及本文重送
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：均 201，原收據、房碼、房與小明席 ID 相同；初次只有一席
- **必須不變**：首次建立的房與席
- **預期 Red**：重送取得另一個房碼或新席
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 只能使用可用席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／join、members
- **意圖**：防止滿房仍准入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華以原碼與暱稱小華加入，再以同鍵重送；小美以原碼和暱稱小美發新請求
- **觀測通道**：HTTP 回應與 members
- **預期輸出**：小華兩次 201 且同收據及席位；小美 409 ROOM_FULL
- **必須不變**：房碼與小明、小華的原席
- **預期 Red**：小美得到 201 或小華重送改席
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-03 第二席準備開局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／ready、savedGame
- **意圖**：防止重複準備改寫開局
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小明按原席 ready；小華 ready 後原鍵重送，再以新鍵送準備
- **觀測通道**：HTTP 回應；savedGame
- **預期輸出**：第一人準備後 game=null，兩人準備後 playing、空盤、一局、紅先；原鍵取原收據
- **必須不變**：重送後 game.id、firstMemberId、moveCount=0
- **預期 Red**：重送後 game.id 改變
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 同鍵異動作拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／create、join
- **意圖**：防止同一操作 ID 被當作新操作
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：小華重用 join 的原鍵改 nickname=小安；小明重用 create 的原鍵改為 join 原碼、nickname=小明
- **觀測通道**：HTTP 回應及 members
- **預期輸出**：兩例各 409 OPERATION_CONFLICT
- **必須不變**：兩原席的暱稱與席位
- **預期 Red**：回應接受改動或誤重播另一請求
- **需求依據**：FR-016

#### BE-05 確認落子依重力且換手

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止合法棋步落在錯列
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明第 1 手第 1 欄；另樣本小華第 2 手仍第 1 欄；各手保存觀測後兩席 sync
- **觀測通道**：回應、首次 savedGame、雙方快照
- **預期輸出**：200，首手紅在欄1列1，第二手黃在欄1列2；各手 moveCount=1/2 且換到下一席，雙方值一致
- **必須不變**：game.id、firstMemberId 及已落棋子的落點
- **預期 Red**：第一手懸空或第二手覆蓋第一手
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-06 離開等候房清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／leave、members
- **意圖**：防止候補者帶入已準備歷史
- **前置條件**：Fixture「HTTP 雙席」；小明 ready
- **輸入**：小華 leave；先讀 members；小美用原碼、暱稱小美 join
- **觀測通道**：各 HTTP 回應及首讀 members
- **預期輸出**：200；首讀只剩小明且 ready=false；小美 201，雙方未準備且 game=null
- **必須不變**：原房碼與小明席
- **預期 Red**：小明仍 ready 或補位即開局
- **需求依據**：FR-007、US1-7

#### BE-07 空房關閉後舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關閉的房碼再准入
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明 leave 並同鍵重送，小美以舊碼及暱稱小美 join
- **觀測通道**：HTTP 回應、members
- **預期輸出**：離開兩次 200 且同收據、room=null；小美 404 ROOM_NOT_FOUND
- **必須不變**：重送前後有效席位皆空
- **預期 Red**：小美 201 或離房重送可讀房狀態
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### BE-08 四個方向的直線判勝

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止合法連四被漏判
- **前置條件**：環境「先手」「身分」；OnlineRoom 以空欄序列、紅先建構
- **輸入**：交替從第 1 手起送欄序列：直 1,2,1,2,1,2,1；橫 1,7,2,7,3,6,4；斜 1,2,2,3,4,3,3,4,5,4,4；反斜將該序列各欄以 8 減原欄
- **觀測通道**：每手 snapshot
- **預期輸出**：末手前 in_progress；末手 connect_four、winnerMemberId=小明、下一手兩欄位為 null
- **必須不變**：此前各棋子位置
- **預期 Red**：任一方向完成後仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-09 滿盤無連四才和局

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤無勝方時仍可落子
- **前置條件**：環境「先手」；空盤紅先
- **輸入**：交替送欄 7,7,4,5,7,6,4,2,3,2,5,7,6,2,1,3,5,4,2,7,3,1,3,4,5,2,6,7,4,5,1,2,1,6,4,6,6,1,1,3,5,3，手數 1～42
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手 in_progress；42 手 draw、winnerMemberId=null、下一手欄位均 null
- **必須不變**：前 41 顆的落點
- **預期 Red**：42 手仍 in_progress
- **需求依據**：FR-006、US1-6

#### BE-10 滿盤最後一手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止最後一手連四被滿盤覆蓋
- **前置條件**：環境「先手」；空盤紅先
- **輸入**：交替送欄 6,2,6,2,1,5,1,4,2,2,6,7,7,6,7,7,2,2,5,5,6,5,5,1,1,1,7,4,5,1,4,6,4,7,3,4,3,4,3,3,3,3，手數 1～42
- **觀測通道**：每手 snapshot
- **預期輸出**：第 41 手 in_progress；第 42 手黃方第 3 欄第 6 列落子，connect_four、winnerMemberId=小華
- **必須不變**：前 41 顆的落點
- **預期 Red**：回傳 draw
- **需求依據**：FR-006、US1-6

#### BE-11 錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止錯誤玩家改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小華送第 1 手第 1 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-12 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止過時手數改變已確認棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華送第 1 手第 2 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-13 滿欄落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止滿欄落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」；雙席交替第 1～6 手皆第 3 欄，首讀確認該欄已滿
- **輸入**：小明送第 7 手第 3 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-14 越界落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止越界落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明送第 1 手第 0 欄及第 8 欄，各用新局樣本
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-15 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止終局後落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」；雙席交替第 1～7 手欄 1,2,1,2,1,2,1 已裁定紅勝
- **輸入**：小華送第 8 手第 2 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5

#### BE-16 房外落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止房外落子改變已確認棋局
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小美以有效房外憑證送此局第 1 手第 1 欄
- **觀測通道**：HTTP 回應；不經 sync，立即以 savedGame/moves 查已提交結果
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：棋局 ID、棋步順序和落點、結果及勝方
- **預期 Red**：拒絕回應正確但首讀多一手，或終局被改寫
- **需求依據**：FR-005、US1-5、FR-016

#### BE-17 不同鍵不能提交同一手兩次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／moves、savedGame
- **意圖**：防止不同 operationId 規避手數檢查
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：小明以兩個不同鍵並行送同一局第 1 手第 1 欄
- **觀測通道**：兩次回應，首次 savedGame 及雙席後續 sync
- **預期輸出**：恰好一個 200；另一請求拒絕；只增加紅棋一顆、moveCount=1，輪小華
- **必須不變**：原棋局 ID、先手與未下棋欄
- **預期 Red**：兩次 200 或儲存兩手
- **需求依據**：FR-005、FR-016、SC-003

#### FE-01 建房到七手紅方直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候與棋盤
- **意圖**：防止兩個分頁無法共用同一局
- **前置條件**：環境「瀏覽器」「先手」
- **輸入**：
  1. 小明選「線上雙人」，輸入「小明」，點「建立房間」；小華在獨立頁選同模式、輸入「小華」及原房碼並點「加入房間」。
  2. 兩人點「準備」。
  3. 兩頁交替點欄 1,2,1,2,1,2,1，每手確認後再出下一手。
- **觀測通道**：兩頁的等候區、棋盤、手數、回合、可用欄和結果
- **預期輸出**：
  1. 兩頁同房碼各有紅小明與黃小華。
  2. 兩頁同空盤，同為小明先手。
  3. 每手同棋盤與手數，只有當前席能下；末手紅方第 1 欄列 1～4、黃第 2 欄列 1～3，兩頁「小明獲勝」，欄均停用。
- **必須不變**：各自原席及房碼
- **預期 Red**：末手兩頁勝方不一致
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊版本不能回退棋局

- **類型**：TDD Slice
- **介面／seam**：F2／對局畫面
- **意圖**：防止晚到回應覆蓋已確認棋步
- **前置條件**：環境「瀏覽器」「先手」；按 FE-01 步驟 1–2 建立雙頁
- **輸入**：保存同房空盤的同步回應；小明點第 1 欄；畫面接受新版本後才交付先前保留的回應
- **觀測通道**：兩頁棋盤、手數、回合文字與欄位可用性
- **預期輸出**：兩頁維持紅棋欄1列1、手數1，小華「輪到你了」
- **必須不變**：新版本已顯示的棋盤、手數與回合
- **預期 Red**：畫面變回空盤或紅方回合
- **需求依據**：FR-004、US1-4

#### FE-03 同機與人機入口可用

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止新增線上模式使原有玩法無法操作
- **前置條件**：環境「瀏覽器」
- **輸入**：在「同機雙人」依次選欄 1、2；回模式選單，選「人機對戰」並選欄 1
- **觀測通道**：模式與棋盤
- **預期輸出**：同機紅黃各一顆；人機顯示玩家和電腦席，電腦行棋時禁止再次輸入，完成電腦合法回應後可繼續
- **必須不變**：原模式可返回模式選單
- **預期 Red**：人機局無法完成一輪
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／對局畫面
- **意圖**：防止線上模式缺少指定棋色識別
- **前置條件**：環境「瀏覽器」；依 FE-01 開局
- **輸入**：兩席分別點欄 1、2
- **觀測通道**：頁面計算樣式和棋子位置
- **預期輸出**：背景 #0B1630，紅 #F76472，黃 #FFD15C，字族 system-ui, -apple-system, BlinkMacSystemFont, sans-serif
- **必須不變**：兩席及棋步識別
- **預期 Red**：紅黃棋使用相同色值
- **需求依據**：FR-018、US1-8

#### FE-05 兩秒內見到已確認的一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁畫面與 moves 成功回應
- **意圖**：防止對手看到落子及新回合超過兩秒
- **前置條件**：環境「瀏覽器」「時間」；按 FE-01 步驟 1–2 開局，兩前景頁均已連線
- **輸入**：小明下第 1 欄；以同一測量時鐘記錄伺服器成功回應抵達起始頁及對手頁顯示棋步和新回合時刻
- **觀測通道**：成功落子回應，對手頁畫面
- **預期輸出**：對手欄1列1為紅、手數1且顯示「輪到你了」，自確認起在 2 秒內完成
- **必須不變**：原房碼、雙方原席
- **預期 Red**：2 秒時對手頁仍為手數0或未換回合
- **需求依據**：FR-004、NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.members、moves、savedGame（research.md §3 SELECT 摘錄） | D1、D2、D3 | 首次只讀事件證據、席位、棋步、裁定、最後在線 | 不執行同步與裁定 | DB-01～03 |
| OnlineRoomStore.sync、play、leave、assessRooms（research.md §3–4） | D2、D3、B3 | 各原角色的交易入口及獨立定時評估候選 | HTTP 映射、UI、排程實際啟用 | DB-04～15 |
| OnlineRoom.evaluate/checkIn/away/expired/resign/snapshot（research.md §3） | B2、B3 | 基於時間的判定與領域狀態 | 持久性、完整授權與 HTTP | BE-31 |
| POST sync/moves/leave（OpenAPI）；房內離房及重整（UI §3 O3、§4） | B2、B3、F3 | 實際原憑證與畫面、鎖盤、期限回應 | online context 的排程可能先保存裁定 | BE-18、FE-06 |

時間樣本均從 T 累算，原棋步在 T 保存。表示在線的 T+26 同步是小華；等待樣本改成小華最後確認 T+10。每案指定的最後確認完成後，只發該案明列的請求。

#### DB-04 同步才更新最後在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members
- **意圖**：防止同步以外的行棋延長期限
- **前置條件**：Fixture「Store 空局」
- **輸入**：小明於 T+1 送第 1 手欄 1，讀取 members；於 T+2 以原紅席 sync，再讀 members
- **觀測通道**：兩次 SELECT 首讀及棋步回應
- **預期輸出**：落子後小明仍為 T；同步後小明為 T+2
- **必須不變**：小華的 T、棋步落點
- **預期 Red**：落子時 lastSeenAt 改為 T+1
- **需求依據**：FR-009、FR-010、FR-015

#### DB-05 排程補算依歷史時刻

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame、members
- **意圖**：防止延後評估用目前在線取代到期時在線
- **前置條件**：Fixture「Store 一手」；小華以原席 T+26 單獨 sync
- **輸入**：在獨立 Store 持續以同一庫，分樣本到 T+35、T+56 才以 Clock 呼叫一次 assessRooms
- **觀測通道**：第一次呼叫完成立即 savedGame、members，不先 sync
- **預期輸出**：兩樣本均 timeout、小華勝。T+30 當時小華只經過 4 秒
- **必須不變**：首手、雙方在線時間 T/T+26
- **預期 Red**：T+35 保持等待或 T+56 作廢
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.assessRooms、savedGame
- **意圖**：防止兩席逾時時任選勝方
- **前置條件**：Fixture「Store 一手」；原席最後確認均 T
- **輸入**：T+30 單獨評估；另一組採小華 T+10 sync，直到 T+40 才首次評估
- **觀測通道**：評估完成立即 savedGame
- **預期輸出**：兩樣本結果 void、勝方 null
- **必須不變**：原落子及先手
- **預期 Red**：保存 timeout 及任一勝方
- **需求依據**：FR-010、US2-4

#### DB-07 暫離未到期的玩家可直接認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.leave、savedGame、members
- **意圖**：防止離房被當成恢復在線而判逾時
- **前置條件**：Fixture「Store 一手」；小華 T+10 原席 sync；獨立 Store 到 T+30，無先前終局
- **輸入**：小華以原認證摘要、不重送的 leave 操作 ID 於 T+30 離房
- **觀測通道**：leave 結果後，首次 savedGame 與 members
- **預期輸出**：棋局已保存 resignation，小明獲勝；小華席位已釋出
- **必須不變**：小明最後在線 T、首手
- **預期 Red**：小華成為逾時勝方或首讀仍為 in_progress
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1、US2-4

#### DB-08 拒絕到期落子仍保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、savedGame、moves、members
- **意圖**：防止拒絕分支回滾應保存的逾時結果
- **前置條件**：Fixture「Store 空局」；輪小明；小華於 T+26 以原席 sync
- **輸入**：T+30 由小明以原紅席摘要送第 1 手第 1 欄
- **觀測通道**：落子拒絕後首次 savedGame/moves/members
- **預期輸出**：落子未寫入，timeout 已保存且小華勝
- **必須不變**：小明最後確認 T、小華 T+26、空盤
- **預期 Red**：落子確遭拒，首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-015、FR-016、US2-4

#### DB-09 重播舊棋步須先保存新裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store.play、savedGame、members
- **意圖**：防止重播捷徑跳過應保存的裁定
- **前置條件**：Fixture「Store 一手」；保留小明原 play 的收據與輸入，小華 T+26 原席 sync
- **輸入**：T+30 小明以同摘要、同鍵重送第 1 手第 1 欄
- **觀測通道**：Store.play 結果與第一次 savedGame、members
- **預期輸出**：原棋步收據，當前已保存 timeout 且小華勝
- **必須不變**：落子仍只有一手，小明最後確認 T
- **預期 Red**：舊收據正確但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-10 到期的發起者離房遭拒仍保存逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房拒絕使逾時交易未提交
- **前置條件**：Fixture「Store 一手」；以小華原摘要 T+26 sync；獨立 Store，兩席仍在房、尚未有終局
- **輸入**：T+30 小明以原摘要、原房、新鍵及相同離房請求摘要呼叫 leave，Clock 固定 T+30
- **觀測通道**：leave 完成後首讀 savedGame、members，期間只允許此命令及 SELECT
- **預期輸出**：操作拒絕；savedGame 已 timeout、小華勝；小明仍留席且時間 T
- **必須不變**：首手與兩席最後在線時間
- **預期 Red**：離房遭拒但結果仍為 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-11 有資格的逾時勝方離房仍保存原勝負

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房認輸覆蓋同一請求該先保存的逾時
- **前置條件**：Fixture「Store 一手」；小華最後在線 T+26、小明 T，兩席在房且未裁定，獨立 Store
- **輸入**：T+30 小華以原摘要、原房及新鍵 leave
- **觀測通道**：完成後第一次 savedGame/members，無 sync 或 assessRooms
- **預期輸出**：成功離席，已提交 timeout，小華勝
- **必須不變**：小明最後在線 T、已確認棋步
- **預期 Red**：結果變 resignation、小明獲勝
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### DB-12 在線且當前玩家不能以落子越過逾時

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止有效當前玩家的命令先寫棋才評估
- **前置條件**：Fixture「Store 一手」；小華 T+26 原席 sync，輪小華；獨立 Store、尚未裁定
- **輸入**：T+30 以小華原摘要、原 gameId 及新鍵送第 2 手欄 2
- **觀測通道**：play 拒絕後首讀 savedGame/moves/members，無其他寫入
- **預期輸出**：已提交 timeout、小華勝；只有第 1 手
- **必須不變**：兩席在線時間 T/T+26
- **預期 Red**：正確拒絕但首讀仍 in_progress，或新增第 2 手
- **需求依據**：FR-005、FR-010、FR-015、US2-4

#### DB-13 僅有資格暫離的玩家直接落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**：防止仍可重連的玩家以落子被判上線
- **前置條件**：Fixture「Store 一手」；小華 T+10 原席 sync，輪小華；獨立 Store
- **輸入**：T+30 以小華原摘要、原 gameId 及新鍵送第 2 手欄 2
- **觀測通道**：play 結果；首讀 savedGame、moves、members
- **預期輸出**：落子暫停遭拒，首讀仍 in_progress，最後在線小華 T+10
- **必須不變**：僅有首手，無勝方
- **預期 Red**：結果 timeout、小華勝，或小華時間改為 T+30
- **需求依據**：FR-005、FR-009、FR-010、US2-2、US2-4

#### DB-14 到期原席同步必須保存裁定但不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止過期同步只回暫算結果或延長期限
- **前置條件**：Fixture「Store 一手」；小華 T+26 原席 sync；獨立 Store
- **輸入**：T+30 以小明原摘要與 Clock 呼叫 sync
- **觀測通道**：sync 回傳後立即 savedGame/members，無其他寫入
- **預期輸出**：回傳原席可讀結果；棋局已保存 timeout、勝方小華，小明最後確認 T
- **必須不變**：首手，雙席最後確認 T/T+26
- **預期 Red**：sync 呈現勝方但首讀仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 僅有資格暫離的玩家以同步返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止合法返回僅更新時間卻漏裁定
- **前置條件**：Fixture「Store 一手」；小華 T+10 原席 sync；獨立 Store
- **輸入**：T+30 以小華原席與 Clock 呼叫 sync，此前未評估小明逾時
- **觀測通道**：回傳後首次 savedGame、members
- **預期輸出**：小華最後確認 T+30，已保存 timeout 且小華勝
- **必須不變**：原棋步及小明最後確認 T
- **預期 Red**：回傳顯示勝方但已提交值仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-18 進行中離房裁定認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leave、savedGame
- **意圖**：防止進行中離開無終局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 T+1 以新鍵 leave，再重送同鍵
- **觀測通道**：HTTP 回應先取；savedGame 與 members；其後重播
- **預期輸出**：首次 200，已保存 resignation、小華勝；同鍵 200 原收據且 room=null
- **必須不變**：同一棋盤及首手；重送前後結果
- **預期 Red**：首次接受離房卻未保存勝方
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 剛滿五秒拒絕在線當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止暫離門檻差一個時鐘單位
- **前置條件**：Fixture「HTTP 一手」；小華於 T+4 sync、小明維持 T
- **輸入**：分獨立局於 T+4.999999、T+5、T+5.000001，小華送第 2 手欄 2
- **觀測通道**：HTTP 回應及首讀 savedGame/moves；然後小華 sync
- **預期輸出**：T+4.999999 為 200 且兩手；等於及超過皆 409 GAME_PAUSED，只有一手，後續 sync 為 paused
- **必須不變**：拒絕樣本的首手和 in_progress 結果
- **預期 Red**：等於 T+5 時落子仍寫入
- **需求依據**：FR-005、FR-009、US2-2

#### BE-20 原席在三十秒前可返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／sync、members
- **意圖**：防止排除最後一微秒內回來的原席
- **前置條件**：Fixture「HTTP 一手」；小華 T+28 sync
- **輸入**：T+29.999999 小明原憑證 sync，首讀 members
- **觀測通道**：HTTP 快照與 members
- **預期輸出**：200，playing，小明原席；小明最後在線 T+29.999999；小華仍為下一手
- **必須不變**：同房 ID、game.id、首手及小華最後在線 T+28
- **預期 Red**：回原席卻停在 paused 或縮短期限
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-21 逾期者同步僅能讀裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期者同步僅能讀裁定」
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明於 T+30 sync，再於 T+31 原憑證 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：兩次 200、canAct=false、status=finished、game.result=timeout 且小華勝，messages=[]
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4

#### BE-22 已到期的當前玩家落子遭拒

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「已到期的當前玩家落子遭拒」
- **前置條件**：Fixture「HTTP 空局」；輪小明，小華 T+26 sync
- **輸入**：小明 T+30 送第 1 手欄 1
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝、零手
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-23 逾期者離房遭拒但保存裁定

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期者離房遭拒但保存裁定」
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明 T+30 發新 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout、小華勝；小明仍占原席
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 在線者落子前須落實對手逾時

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「在線者落子前須落實對手逾時」
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync 且是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：409 GAME_FINISHED；首讀 timeout、小華勝，仍只有一手
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-25 在線對手離房保留已生效逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「在線對手離房保留已生效逾時勝方」
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小華 T+30 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200；首讀 timeout、小華勝；小華有效席消失
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-26 唯一尚未到期但暫離的對手落子遭暫停

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「唯一尚未到期但暫離的對手落子遭暫停」
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync 且是下一手
- **輸入**：小華 T+30 送第 2 手欄 2
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：409 GAME_PAUSED；首讀 in_progress、仍一手，小華未續期
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-27 唯一尚未到期但暫離的對手離房

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「唯一尚未到期但暫離的對手離房」
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：小華 T+30 leave
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200；首讀 resignation、小明勝、小華已離席
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-28 尚在期限的對手同步返回取得逾時勝利

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「尚在期限的對手同步返回取得逾時勝利」
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：T+30 小明 sync；T+39 小華 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]；第二次 200 finished、timeout 且小華勝
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 等待中的到期玩家不能續期

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「等待中的到期玩家不能續期」
- **前置條件**：Fixture「HTTP 一手」；小華 T+10 sync
- **輸入**：以不同樣本在 T+30、T+30.000001 小明原憑證 sync，不操作小華，至 T+40 小明再 sync
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：第一次 200 paused、canAct=false、messages=[]；T+40 為 void、winnerMemberId=null
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 逾期重播仍回原棋步收據

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／指定 HTTP 操作、savedGame/members/moves
- **意圖**：防止期限處理偏離「逾期重播仍回原棋步收據」
- **前置條件**：Fixture「HTTP 一手」；小華 T+26 sync
- **輸入**：小明 T+30 以原 operationId 和同本文重送 T 的第 1 手欄 1
- **觀測通道**：HTTP 各次回應，每次立即以 savedGame、members、moves 只讀，首讀前不加其他同步
- **預期輸出**：200 原收據，room 為 finished、timeout、小華勝、canAct=false、messages=[]
- **必須不變**：既有棋步及先手；未同步且仍有席者的最後在線時間
- **預期 Red**：回應稱已拒絕、返回或重播，但首讀的裁定或原在線時間不符預期
- **需求依據**：FR-010、FR-015、US2-4、FR-016

#### BE-31 不同到期先後使用生效瞬間

- **類型**：TDD Slice
- **介面／seam**：B3／OnlineRoom.evaluate、checkIn
- **意圖**：防止只看評估當下是否在線
- **前置條件**：環境「時間」「先手」；OnlineRoom 以紅先及欄序列 1 建構
- **輸入**：evaluate(T,T+26,T+56)；另起同局 evaluate(T,T+10,T+30)，接著以黃席 checkIn(T,T+10,T+39)
- **觀測通道**：RoomState 及 GameSnapshot
- **預期輸出**：第一組 timeout 小華勝；第二組先 paused 再 timeout 小華勝
- **必須不變**：一手的落點與先手
- **預期 Red**：第一組作廢，或第二組等待中提前裁定
- **需求依據**：FR-010、US2-4

#### BE-32 手數跨重啟保存且房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D2、D3／sync、join、savedGame
- **意圖**：防止重啟後丟失原位或已確認棋步
- **前置條件**：Fixture「HTTP 一手」；於 T+1 停服務，保留同資料庫，以 T+6 啟動
- **輸入**：小美以原房碼 join、nickname=小美；小華原憑證先 sync、小明再 sync；同案終局分組於 T+1 前小華 leave
- **觀測通道**：HTTP 回應、savedGame；原席同步的雙頁快照
- **預期輸出**：小美遭 409（ROOM_FULL 或 ROOM_UNAVAILABLE，兩者都拒絕）；原席 ID 與一手相同，雙方原席同步後小華下一手；已認輸的分組小明仍見原 resignation 及勝方
- **必須不變**：原房碼、原第一手位置、已提交終局
- **預期 Red**：重啟回空盤或房外取得舊席位
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-33 等待分支拒絕過期的新離房

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／leave、members、savedGame
- **意圖**：防止到期方以離房重寫仍在等待的棋局
- **前置條件**：Fixture「HTTP 一手」；小華最後同步 T+10，小明 T
- **輸入**：T+30 小明送新 leave
- **觀測通道**：HTTP 然後首讀 members/savedGame；對手未同步
- **預期輸出**：403 RECONNECT_EXPIRED；小明仍在房，已保存棋局仍 in_progress
- **必須不變**：原棋步與雙方最後在線時間
- **預期 Red**：拒絕返回正確但小明席被清空
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-34 等待狀態到期的當前玩家不能落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／moves、savedGame、members
- **意圖**：防止等待中的逾期席以合法手數寫棋
- **前置條件**：Fixture「HTTP 空局」；小明輪到且最後在線 T，小華 T+10 同步
- **輸入**：T+30 小明送第 1 手欄 1
- **觀測通道**：HTTP、首次 moves/savedGame/members
- **預期輸出**：403 RECONNECT_EXPIRED；首讀零手、in_progress
- **必須不變**：兩席在線時間 T/T+10
- **預期 Red**：仍寫入首手或誤裁定
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 已保存連四跨期限仍維持原結果

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／moves、sync、savedGame
- **意圖**：防止已保存勝方被逾時改寫
- **前置條件**：Fixture「HTTP 空局」；T 完成欄序 1,2,1,2,1,2,1
- **輸入**：T+31 以小明原身分 sync，再以同一操作鍵重送第 7 手欄 1
- **觀測通道**：HTTP 回應、首次 savedGame
- **預期輸出**：sync 200 與重播 200，皆為 connect_four、小明勝、7 手；重播原收據
- **必須不變**：原盤面及終局勝方
- **預期 Red**：終局變 void 或 timeout
- **需求依據**：FR-006、FR-010、FR-015、FR-016、US2-4

#### FE-06 隔離後恢復或到期裁決

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／原頁重整、等待重連及終局
- **意圖**：防止斷線後無法原位續局或看不到裁定
- **前置條件**：環境「瀏覽器」「時間」；按 FE-01 前兩步兩頁開局，紅先
- **輸入**：
  1. T 小明點欄 1 並確認；隔離小明頁連線，保持小華可同步。
  2. 兩個獨立樣本均在 T+5 將小華最後同步設為 T+5，觀察並嘗試欄 2。
  3. 續局樣本 T+29 小華同步後，小明恢復連線並重整；逾時樣本 T+29 小華同步，小明到 T+30 才原頁重整。
- **觀測通道**：兩頁房碼、席位、畫面棋盤、手數、回合及可用欄
- **預期輸出**：
  1. 紅棋欄1列1、手數1。
  2. 小華見「等待重連」，欄停用，手數仍1。
  3. 前一樣本原頁恢復同房同席、輪到小華；後一樣本兩頁小華獲勝，棋盤鎖定。
- **必須不變**：原棋子、手數與原席
- **預期 Red**：斷線可落子，或重整盤面遺失／逾期換勝方
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-07 主動離房提示並鎖定勝負

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手在認輸後仍能落子
- **前置條件**：環境「瀏覽器」；按 FE-01 前兩步開局
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」
- **觀測通道**：小明模式頁與小華棋盤
- **預期輸出**：小華見「小華獲勝。小明已認輸」，欄停用
- **必須不變**：終局前盤面
- **預期 Red**：小華仍見可行棋棋盤
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### Seams

| seam | 介面 | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- |
| POST/GET messages（OpenAPI、D4 DBML） | B4、D4 | 房內認證、Unicode 上限、順序、收據及重啟恢復 | 無已宣告的聊天 Store 方法；GET 無棋局裁定證據 | BE-36 |
| POST sync 及原成功操作重播（OpenAPI） | B3、B4 | 期限權限和快照訊息遮蔽 | 同步會續期或裁定，不能替代只讀 GET 或 savedGame | BE-44 |
| 畫面聊天室（UI §3 O4、§4–5） | F4 | 文字節點、順序、原頁重整、房外不可見 | 資料寫入來源 | FE-08 |

#### BE-36 兩席同序讀到純文字

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／POST/GET messages、savedGame
- **意圖**：防止房內發訊改變棋局
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明送 messageText=你好；小華送 messageText=收到
- **觀測通道**：兩次 HTTP 發訊回應、兩人 GET、savedGame
- **預期輸出**：兩次 200；雙方讀序號 1 小明「你好」、2 小華「收到」
- **必須不變**：棋步、先手、結果；回應 game 的回合仍為小華
- **預期 Red**：訊息清單正確，但 savedGame 已變更棋步
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-37 字數以 Unicode 碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止非 BMP 字元被算成兩字
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：在不同樣本小華分別送 1、99、100、101 個「😀」
- **觀測通道**：HTTP 回應與 GET
- **預期輸出**：1、99、100 皆 200，新增序號2與原字串；101 為 400 MESSAGE_TOO_LONG 無新增
- **必須不變**：序號1小明「你好」
- **預期 Red**：100 個表情被拒絕或 101 個被接受
- **需求依據**：FR-013、US3-2

#### BE-38 純空白發訊拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止空白訊息進入清單
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送兩個空格
- **觀測通道**：HTTP 回應、小明 GET
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：清單仍只有原第 1 則
- **預期 Red**：拒絕回應正確但清單多出空白一則
- **需求依據**：FR-013、US3-2

#### BE-39 房外讀取無內容

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止有房碼的訪客讀到訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美有效房外憑證對原房 GET messages
- **觀測通道**：HTTP 回應，小明後續 GET
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應無該房訊息
- **必須不變**：成員可讀原第 1 則
- **預期 Red**：房外回應含「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-40 房外發訊不寫入

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止有房碼的訪客新增訊息
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小美有效房外憑證送 messageText=旁觀
- **觀測通道**：HTTP 回應、小明立即 GET
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：原清單只有第 1 則
- **預期 Red**：回應拒絕但清單已有「旁觀」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-41 發訊重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止發訊回應遺失後多新增一筆
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華並行兩次用同鍵送 messageText=收到；把一次回應視為未交付再重試
- **觀測通道**：各次 HTTP 及首次 GET
- **預期輸出**：均 200 同收據，序號2只出現一次
- **必須不變**：序號1與既有棋步
- **預期 Red**：同一則訊息多了一個序號
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-42 純文字保存並跨重啟排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止重啟後訊息純文字或順序變動
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小華送 messageText=<b>將軍</b>；兩人 GET；T+1 重啟同庫後以原憑證再 GET
- **觀測通道**：重啟前後 GET
- **預期輸出**：序號1小明「你好」，序號2小華原字串 <b>將軍</b>，發送者 ID 各是原席
- **必須不變**：已確認順序、文字與發訊者
- **預期 Red**：重啟後倒序或標記字元被剝除
- **需求依據**：FR-012、FR-014、FR-015、SC-004、US3-1、US3-3

#### BE-43 到期讀取不能讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET messages、members
- **意圖**：防止到期者從只讀路徑洩漏訊息
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明恰在 T+30 GET，小華同時段 GET
- **觀測通道**：兩次回應，members 只讀
- **預期輸出**：小明 403 ROOM_FORBIDDEN、無訊息；小華 200 讀原清單
- **必須不變**：兩人最後確認時間 T/T+26
- **預期 Red**：到期者取得舊聊天或查詢續期
- **需求依據**：FR-010、FR-013

#### BE-44 到期重播收據仍遮蔽快照聊天

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3／POST messages、sync、savedGame、members
- **意圖**：防止重播讓到期者讀到其他訊息
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync 並送「收到」
- **輸入**：小明 T+30 原鍵重送「你好」；先首讀再用小明原憑證 sync；另一樣本小華最後確認 T+10，首讀 T+30 同樣重播
- **觀測通道**：原回應、首次 savedGame/members、有權的小華 GET、小明 sync
- **預期輸出**：原 HTTP 200 和原收據含本人「你好」；兩種快照均 canAct=false、messages=[]，在線樣本保存 timeout 小華勝，暫離樣本 paused 且仍 in_progress
- **必須不變**：既有兩則清單及小明最後確認 T
- **預期 Red**：重播原收據但 room.messages 殘留「收到」或漏保存逾時結果
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-45 到期者新發訊遭拒仍要裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members
- **意圖**：防止拒絕發訊漏掉應保存的裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小明 T+30 以新鍵送 messageText=新訊息
- **觀測通道**：HTTP 回應後先 savedGame/members，再小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout，小華勝；清單只一則
- **必須不變**：棋步、小明最後在線 T 及原訊息
- **預期 Red**：HTTP 拒絕正確，但首次 savedGame 仍 in_progress
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-46 在線成員發訊也要保存已生效勝負

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止合法聊天跳過已生效的逾時裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華 T+26 sync
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 快照、首次 savedGame/members 和小華 GET
- **預期輸出**：200，新增序號2；room.status=finished 及已保存 timeout、小華勝
- **必須不變**：首手、兩人最後確認 T/T+26
- **預期 Red**：聊天成功但裁定仍 in_progress
- **需求依據**：FR-010、FR-012、FR-015

#### BE-47 仍可重連的暫離者發訊不算返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST messages、savedGame、members
- **意圖**：防止聊天恢復在線並誤裁定
- **前置條件**：Fixture「HTTP 有訊息」；小華最後確認 T+10，小明 T
- **輸入**：小華 T+30 發 messageText=收到
- **觀測通道**：HTTP 回應後首讀 savedGame/members，之後小華 GET
- **預期輸出**：200，序號2，room.status=paused、game.result=in_progress；兩人在線時間保存為 T/T+10
- **必須不變**：既有棋步、序號1及兩人期限
- **預期 Red**：發訊後小華被標在線或保存 timeout
- **需求依據**：FR-010、FR-012、FR-015

#### BE-48 等待中的到期者新發訊不寫入

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST/GET messages、savedGame、members
- **意圖**：防止到期玩家在等待中發新訊
- **前置條件**：Fixture「HTTP 有訊息」；小華最後在線 T+10，小明 T
- **輸入**：T+30 小明送 messageText=新訊息
- **觀測通道**：HTTP、首次 savedGame/members、仍有權的小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；清單仍一則、棋局 in_progress
- **必須不變**：兩人原期限及既有棋步
- **預期 Red**：拒絕後清單出現新訊息
- **需求依據**：FR-010、FR-013、FR-016

#### BE-49 不同成員同時發訊按保存順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止兩筆獨立發訊分配相同序號
- **前置條件**：Fixture「HTTP 有訊息」
- **輸入**：小明和小華分別以新鍵同時送「紅方」及「黃方」
- **觀測通道**：各自回應與兩人 GET
- **預期輸出**：兩次 200，收據分別取得互異的序號 2、3；兩清單按序號一致
- **必須不變**：序號1小明「你好」
- **預期 Red**：兩次成功卻只有一則新訊息，或兩頁順序不同
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### FE-08 房內交換文字並重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天室與有權讀取
- **意圖**：防止使用者重整後看到不一致訊息
- **前置條件**：環境「瀏覽器」；按 FE-01 前兩步開局，小明先點欄 1；另開獨立小美頁
- **輸入**：
  1. 小明在聊天輸入「你好」並傳送。
  2. 小華輸入「<b>將軍</b>」並傳送，原小華頁重整。
  3. 小美只持房碼，嘗試由房外讀取該房訊息。
- **觀測通道**：兩原頁聊天室、棋盤、回合；房外頁及 GET messages 回應
- **預期輸出**：
  1. 兩頁收到小明「你好」。
  2. 兩頁皆按小明、小華排序；小華原字串完整可見且無 b 標記元素，重整後保持同序。
  3. 小美取得 0 則房內訊息；403 ROOM_FORBIDDEN。
- **必須不變**：手數1、首手落點和輪到小華
- **預期 Red**：重整後倒序、標記被當成元素，或房外讀到任一則
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子確認到對手新盤與回合，2 秒內 | TDD Slice | FE-05 | 固定本機條件下可逐次用 2 秒直接斷言 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-01、BE-02、BE-07 |
| FR-003 | US1 | DB-02、BE-03、FE-01 |
| FR-004 | US1 | BE-05、FE-01、FE-02、FE-05 |
| FR-005 | US1、US2 | DB-03、BE-05、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-17、DB-08、BE-19、BE-22、BE-24、BE-26、DB-12、DB-13、BE-34 |
| FR-006 | US1 | BE-08、BE-09、BE-10、FE-01、BE-35 |
| FR-007 | US1 | BE-06、BE-07 |
| FR-008 | US2 | DB-07、BE-18、BE-25、BE-27、FE-07、DB-11 |
| FR-009 | US2 | DB-04、BE-19、FE-06、DB-13 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、FE-06、BE-43、BE-44、BE-45、BE-46、BE-47、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-33、BE-34、BE-35、BE-48 |
| FR-011 | US2 | BE-20、BE-32、FE-06 |
| FR-012 | US3 | BE-36、BE-41、BE-42、BE-46、BE-47、FE-08、BE-49 |
| FR-013 | US3 | BE-37、BE-38、BE-39、BE-40、BE-43、BE-44、BE-45、FE-08、BE-48 |
| FR-014 | US3 | BE-42、FE-08 |
| FR-015 | US1、US2、US3 | DB-02、DB-03、BE-05、DB-04、DB-05、DB-07、DB-08、DB-09、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-36、BE-41、BE-42、BE-44、BE-45、BE-46、BE-47、FE-08、DB-10、DB-11、DB-12、DB-14、DB-15、BE-33、BE-35、BE-49 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-07、BE-16、BE-17、DB-05、DB-07、DB-08、DB-09、BE-18、BE-30、BE-40、BE-41、BE-44、BE-45、DB-10、BE-33、BE-35、BE-48、BE-49 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-03、BE-17 |
| SC-004 | US2、US3 | BE-20、BE-32、FE-06、BE-42、FE-08 |
| SC-005 | US3 | BE-36、BE-39、FE-08 |

情境對照見各案例的需求依據。FR-017、FR-018、NFR-001、SC-001、SC-002 由前端組驗證實際雙頁、模式或畫面輸出。FR-002、FR-005、FR-007、FR-016、SC-003 的拒絕、交易或併發保證由後端組驗證，瀏覽器操作難以精確定位個別交易。其他需求由上表列出的公開邊界提供互補證據。

## 風險與未涵蓋

- 歸因反查：把「回應顯示正確但第一筆資料庫觀測仍錯」作為反例。單純等待或先 sync 會由 B3 修復，不能作為首次觀測。DB-07、DB-08、DB-09、DB-10～15 用同一個原成員摘要、原房同棋局、相同操作類型、Clock 及已遷移 MySQL；只建構 Store，測試序列只有該命令和 SELECT。各案的首次 savedGame/members/moves 會抓到少提交、誤續期、追加棋步與被覆判。Store 為計畫中的交易邊界，需驗證實作保留摘要授權和業務交易；HTTP 接線及可見輸出由 BE-21～30、FE-06 補足。
- 逾時後仍可能寫同一結果的入口有 HTTP／服務 sync、moves、leave、POST messages、相同操作重播及 assessRooms；已知只讀候選為 Store 查詢與 GET messages，後者僅能驗聊天清單與讀取權。不能以 GET 查到原訊息證明裁定已寫；不能以領域 evaluate/checkIn/resign 或直接 finish 取代命令交易。服務宣告有 Authorization，但沒有可驗證的獨立無排程建構環境，不能用它主張歸因。DB-05/06 的 assessRooms 是定時評估本身的交易測試，不能抵用 HTTP 或 Store 命令分支。
- 逐例歸因：BE-22 到期發起者落子對 DB-08；BE-24 在線對手合法輪次落子對 DB-12；BE-26 暫離且未到期的當前玩家落子對 DB-13；BE-23 到期離房對 DB-10；BE-25 在線逾時勝方離房對 DB-11；BE-27 暫離者直接離房對 DB-07；BE-21 到期同步對 DB-14；BE-28 尚可返回對手同步對 DB-15；BE-30 到期原落子收據對 DB-09。該組只讀證據在目標命令後立即取得；其中 DB-07 的離席後 members 無法讀小華歷史時間，歸因依同一請求保存的 resignation 與小明勝，以及無同步的時序。若缺完整 HTTP 接線隔離，仍需保留原整合案例驗證契約。
- 訊息 BE-44～44、BE-48 的 HTTP 可分辨有權與到期、重播與新送、在線與暫離；以首個 response、savedGame、members、GET 保護資訊、盤面與期限。無獨立聊天寫入入口；直接 Store.assessRooms/sync 及領域 evaluate 的角色、效果均不同。若排程先寫終局，可掩蓋發訊漏裁定。保留 HTTP 首次回應與唯讀首讀，將「該 POST 自己先提交」列為歸因限制；需可證明暫停排程或寫入者的公開環境能力。
- DB-03/BE-17 的 first read 不補棋步；BE-06 先觀測再補位，避免 join 掩蓋 ready 未清。BE-41 讀取清單可以抓到兩個收據表面相同但已多提交一筆；BE-47 的 members 可抓到只有在線時間被改寫而聊天/棋局回應正常。FE-02 控制交付順序，固定等待不能證明回應順序。

- 各測試 seam 為規劃。research.md §1 的隔離根無可執行原應用，FE-03 僅驗文件確認的同機與人機行為，缺既有 AI 策略細節。
- HTTP 整合使用 online context，排程與同房同步皆可先寫裁定。savedGame、members、moves 是唯讀觀測。若未能隔離排程，首讀只能證明該時點已保存，不能證明是哪個寫入入口。獨立 Store 案可補部分歸因。
- 交易中斷回滾的精準故障時點、各 read/write 在真實環境的競合順序，須確認對應控制能力。無公開聊天 Store 宣告，D4 透過 HTTP 及真庫重啟觀察。

- BE-33、BE-34 的等待分支以原角色及同一輪次到達，BE-23、BE-22 的終局分支不能抵用。HTTP 若已有排程先評估，仍可查拒絕及原席／棋步；欲證明首次等待狀態由該命令保存，須有公開的無排程 HTTP 環境或可辨識寫入事件。Store 的 savedGame 僅能證明棋局進行中，無唯讀的房間 status 查詢證據。
