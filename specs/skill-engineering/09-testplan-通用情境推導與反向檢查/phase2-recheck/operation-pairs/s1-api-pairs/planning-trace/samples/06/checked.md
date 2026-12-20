# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：專案相對路徑 specs/001-connect-four-online 下的 spec.md（S）、plan.md（P）、techstack.md（T）、research.md（R）、contracts/openapi.yaml（C）、data/data-model.dbml（D）、ui/plan.md（U）。
- **不納入**：
  - S Out of Scope 所列對戰技能、公開配對、會員與排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單均非首版。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、雙席、同步與落子供後續案例建立前提 |
| 2 | US2 離線後在期限內續局 | US1 | 使用一手棋局與原始席位 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用同房棋局、原分頁恢復 |

- 各案使用新資料；只有各故事的已驗證公開操作可作後續前提。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | U §3.3 O1/O5、§4–5 | US1 | 雙頁 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | U §2、§3.3 O2、§4–5 | US1、US2 | 雙頁 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | U §3.3 O3、§4–5 | US2 | 雙頁 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | U §3.3 O4、§4–5 | US3 | 雙頁 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | C createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | C playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | C syncRoom、leaveRoom；D D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | C sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | D d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | D d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | D d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | D d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers 真 MySQL | mvn -f connect-four/backend/pom.xml verify |
| 雙頁 | F1–F4 | Playwright Chromium、實際雙頁與遞送順序控制 | npm --prefix connect-four/frontend run test:e2e |

命令取自 R §4。公開 seam 皆為規劃中，最早於各自第一案實作時可用。D4 沒有已證實的 Store 方法，透過 B4 和重啟驗證。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、members | D1/D2 | 準備、席位與棋局持久化 | HTTP 識別及格式 |
| OnlineRoomStore.play、moves、savedGame | D2/D3 | 棋步、裁定、時間副作用是否已提交 | HTTP 認證及接線 |
| OnlineRoomStore.sync、leave、assessRooms；members、savedGame | D1/D2/D3 | 隔離續期、離開和定時評估 | 實際排程接線 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 房碼、空席、單局與收據 | 畫面 |
| POST /api/online/rooms/{roomId}/moves | B2 | 授權、非法走棋與重送 | 雙頁延遲 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 原身分、恢復與離房 | sync 本身可寫入，無法用來歸因前一命令 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4/D4 | 純文字資料、會籍與順序 | 聊天 HTML 呈現 |
| 模式、入房、準備 | F1 | 入口、等候錯誤、補席 | 後端交易 |
| 雙頁棋盤與結果 | F2 | 回合、舊回應、鎖盤 | 持久化歸因 |
| 原分頁重整及離開房間 | F3 | 斷線、續局、終局提示 | 寫入者與交易 |
| 房內聊天 | F4 | 呈現純文字與順序 | 資料排序交易 |

R §3–4 所引 reference/connect-four/backend 的 OnlineRoomStore.java.txt、OnlineTestEnvironment.java 和 OnlinePresenceScheduler.java 提供直接連線、Clock 及排程證據。Store 摘錄證實 members、moves、savedGame 為唯讀；GET messages 依 C 亦不改變在線或棋局。Service 採原 authorization，但其獨立建構與排程停用能力未確認。Domain 規則沒有持久化與收據。定時評估可獨立寫入，固定 Clock 仍可能與 HTTP 交錯。

## 測試資料與環境

### 環境

- **資料庫**：每案新 MySQL 8.4 connect_four_test 並套用 Flyway；重啟案只重啟 HTTP。直接 Store 案以 R §3–4 的容器連線並使用獨立 JDBC 連線，不啟動 HTTP context、排程或任何額外寫入者。
- **時間**：T0 = 2026-12-13T00:00:00Z。未指定時固定 T0；直接 Store 使用該案時點或 Clock；HTTP 使用注入時鐘，仍有定時程序。量測使用單調時鐘。
- **先手**：抽籤固定小明，第二席分支固定小華。
- **身分**：小明、小華、小美、小傑獨立憑證。Store 使用對應 tokenHash 與規範化 requestHash。變更操作用新的 UUID，重送相同 UUID 及內容。roomId、code、memberId、gameId 從建立回應或 Store 回傳取得。直建資料所需 id 使用新 UUID；房碼 K7M4PX 僅用於隔離 Store。
- **雙頁**：隔離 Chromium 情境，前端 5194、後端 8194；需控制時序時僅送指定頁面的同步，依指定順序交付回應。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明有席，T0 | 小明 registerRoom，房碼 K7M4PX、暱稱小明、T0。 | US1 DB-01 之後 |
| Store 雙席房 | 小明、小華皆未準備 | Store 單席房由小華 joinRoom，K7M4PX、小華、T0。 | US1 DB-02 之後 |
| Store 空棋局 | 小明先手，兩人最後在線 T0 | Store 雙席房，依序小明及小華 ready，固定小明先手。 | US1 DB-03 之後 |
| Store 一手棋 | 底列第 1 欄有小明棋子 | Store 空棋局由小明 play，第 1 手第 1 欄、T0。 | US1 DB-04 之後 |
| HTTP 單席房 | 小明在原房 | 小明用暱稱小明建房。 | US1 BE-01 之後 |
| HTTP 雙席房 | 兩位原席，未準備 | HTTP 單席房由小華提交暱稱小華與實際房碼。 | US1 BE-02 之後 |
| HTTP 空棋局 | 空盤，輪小明，兩席 T0 | HTTP 雙席房由小明、小華依次準備。 | US1 BE-04 之後 |
| HTTP 一手棋 | 小明第 1 欄底列、輪小華 | HTTP 空棋局以小明送第 1 手第 1 欄。 | US1 BE-07 之後 |
| HTTP 七手終局 | 小明直連四 | HTTP 空棋局交替落 1,2,1,2,1,2,1。 | US1 BE-16 之後 |
| 雙頁空棋局 | 小明先手、兩獨立頁 | 兩頁執行 FE-01 頭三步。 | US1 FE-01 之後 |
| Store 單方等待期限 | 小明 T0，小華 T0+26，輪小華 | Store 一手棋，小華在 T0+26 秒 sync 一次。 | US2 DB-05 之後 |
| Store 雙方暫離時差 | 小明 T0，小華 T0+20，輪小華 | Store 一手棋，小華在 T0+20 秒 sync 一次。 | US2 DB-05 之後 |
| HTTP 一人仍在線 | 小明最後在線 T0，小華 T0+26 秒 | HTTP 一手棋，小華於 T0+26 秒用原憑證 sync 一次。 | US2 BE-18 之後 |
| HTTP 有兩則訊息 | 一手棋，依序小明「你好」、小華「換你」 | HTTP 一手棋；小明 POST messageText=你好，小華 POST messageText=換你。 | US3 BE-30 之後 |

序列由底向上重力、奇數手小明、偶數手小華；橫直 7 手、兩斜向 11 手；42 手的兩序列分別無連四與末手小華連四。T0+26 秒至 T0+30 秒相距 4 秒，T0+20 秒至 T0+30 秒相距 10 秒。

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

- 相同、等於與保留表示欄位逐值一致；盤面逐格、棋步依手數、訊息依傳回順序比對。
- 「恰」「唯一」計數須精確；「無」「null」依欄位型別比對；沒下一手則終局 null 且畫面停用。
- 輸出中的房碼、席位及操作 id 取自前述回應或測試輸入；不得用雛形房碼代替實際產生的 HTTP 房碼。
- 逾期勝方使用原會員 id；錯誤同時核對 HTTP 狀態及 code（指定時）。非固定中文描述只比對行為。

### US1 與朋友從建房玩到終局

#### DB-01 建房重送

- **類型**： TDD Slice
- **介面／seam**： D1／registerRoom、members
- **意圖**： 防止同次建房取得不同席位
- **前置條件**： 環境段「資料庫」「時間」「身分」
- **輸入**： 小明 registerRoom：K7M4PX、小明、T0，原請求重送。
- **觀測通道**： members、moves、savedGame 的獨立唯讀結果與 Admission。
- **預期輸出**： 兩次房間、席位與收據相同；只有小明。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 第二次取得另一房間。
- **需求依據**： FR-001 FR-016

#### DB-02 競爭最後一席

- **類型**： TDD Slice
- **介面／seam**： D1／joinRoom、members
- **意圖**： 防止同一空席配置兩次
- **前置條件**： Fixture「Store 單席房」
- **輸入**： 小華與小美同時持各自身分加入 K7M4PX，T0。
- **觀測通道**： members、moves、savedGame 的獨立唯讀結果與 Admission。
- **預期輸出**： 僅一人加入，始終兩席。
- **必須不變**： 小明原席。
- **預期 Red**： 三人有席。
- **需求依據**： FR-002 FR-016

#### DB-03 持久化唯一開局

- **類型**： TDD Slice
- **介面／seam**： D1/D2／ready、savedGame
- **意圖**： 防止準備重送建立第二局
- **前置條件**： Fixture「Store 雙席房」
- **輸入**： 小明 ready 後小華 ready，同一小華請求重送；另建房以小華固定先手再做一次。
- **觀測通道**： members、moves、savedGame 的獨立唯讀結果與 ready 回傳。
- **預期輸出**： 首人準備無棋局；第二人後唯一空棋局，先手為固定值，重送 gameId 相同。
- **必須不變**： 兩席原 id。
- **預期 Red**： 重送得到新 gameId。
- **需求依據**： FR-003 FR-015 FR-016

#### DB-04 同手只保存一次

- **類型**： TDD Slice
- **介面／seam**： D2／play、moves、savedGame
- **意圖**： 防止同手重送重複寫入
- **前置條件**： Fixture「Store 空棋局」
- **輸入**： 並行兩次相同操作的小明 play：原 gameId、turn=1、column=1、T0。
- **觀測通道**： members、moves、savedGame 的獨立唯讀結果與兩次收據。
- **預期輸出**： 原收據相同；棋步恰一筆，第 1 手第 1 欄；下一手小華。
- **必須不變**： gameId、先手。
- **預期 Red**： 多出一筆棋步。
- **需求依據**： FR-005 FR-015 FR-016 SC-003

#### BE-01 開房取得房碼

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms
- **意圖**： 防止開房無可用房碼與座位
- **前置條件**： 環境段「資料庫」「時間」「身分」
- **輸入**： 小明送 nickname=小明，再重送相同 operationId。
- **觀測通道**： 兩次回應。
- **預期輸出**： 201；room.code 非空、小明為 room.youMemberId；兩次原房席及收據一致。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 重送出現另一房間。
- **需求依據**： FR-001 FR-016 US1-1

#### BE-02 邀請加入

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/join
- **意圖**： 防止朋友未獲原房獨立席位
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小華送原房碼、nickname=小華，再重送相同 operationId。
- **觀測通道**： 兩次回應。
- **預期輸出**： 201；房號相同、兩席 id 不同、兩次收據一致。
- **必須不變**： 小明原席。
- **預期 Red**： 小華取得另一房或小明席位。
- **需求依據**： FR-001 FR-016 US1-1

#### BE-03 拒絕滿房

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/join
- **意圖**： 防止滿房仍配席
- **前置條件**： Fixture「HTTP 雙席房」
- **輸入**： 小美以房碼送 nickname=小美。
- **觀測通道**： 回應及 members。
- **預期輸出**： 409 ROOM_FULL。
- **必須不變**： 小明及小華原席。
- **預期 Red**： 回 201 或新增小美。
- **需求依據**： FR-002 US1-2

#### BE-04 準備只開一局

- **類型**： TDD Slice
- **介面／seam**： B1／POST /api/online/rooms/{roomId}/ready
- **意圖**： 防止準備重送造成額外開局
- **前置條件**： Fixture「HTTP 雙席房」
- **輸入**： 小明準備，小華準備並重送。
- **觀測通道**： 三次回應及 savedGame。
- **預期輸出**： 首個 game=null；第二個空盤、先手小明；重送原收據與 gameId。
- **必須不變**： 原兩席。
- **預期 Red**： 重送後 gameId 改變。
- **需求依據**： FR-003 FR-016 US1-3

#### BE-05 離開等候房後補位

- **類型**： TDD Slice
- **介面／seam**： B3/D1／POST /api/online/rooms/{roomId}/leave、members
- **意圖**： 防止離開未清除準備
- **前置條件**： Fixture「HTTP 雙席房」
- **輸入**： 小明準備，小華離開；立刻讀席位後小美以原房碼加入。
- **觀測通道**： leave 回應、members、join 回應。
- **預期輸出**： 離開 200，首讀只剩小明且 ready=false；小美加入 201，取得不同於小華的 id。
- **必須不變**： 小明原席與房碼。
- **預期 Red**： 首讀小明仍為已準備。
- **需求依據**： FR-007 US1-7

#### BE-06 末席離開使房碼失效

- **類型**： TDD Slice
- **介面／seam**： B3/B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**： 防止空房仍可加入
- **前置條件**： Fixture「HTTP 單席房」
- **輸入**： 小明離開並重送，接著小美以原房碼加入。
- **觀測通道**： 離開與加入回應。
- **預期輸出**： 兩次離開 200，同收據，重送 room=null；加入 404 ROOM_NOT_FOUND。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 小美加入成功。
- **需求依據**： FR-002 FR-007 FR-016 US1-2 US1-7

#### BE-07 同一手重送只換手一次

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止同手在競爭時多次生效
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 小明同時送兩份相同操作 ID、gameId、turnNumber=1、columnNumber=1。
- **觀測通道**： 兩次回應及 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 兩次 200 同收據；第 1 欄底列一顆，moveCount=1，輪小華。
- **必須不變**： 房間及棋局識別。
- **預期 Red**： 兩筆棋步或未換手。
- **需求依據**： FR-004 FR-005 FR-016 SC-003

#### BE-08 拒絕錯玩家

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止接受錯玩家的棋步
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 小華送第 1 手欄 1。 使用原 gameId。
- **觀測通道**： 錯誤回應後立即讀 savedGame 和 moves。
- **預期輸出**： 409 WRONG_TURN。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 讀到新增的棋步。
- **需求依據**： FR-005 US1-5

#### BE-09 拒絕錯手數

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止接受錯手數的棋步
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： 小華送第 1 手欄 2。 使用原 gameId。
- **觀測通道**： 錯誤回應後立即讀 savedGame 和 moves。
- **預期輸出**： 409 STALE_TURN。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 讀到新增的棋步。
- **需求依據**： FR-005 US1-5

#### BE-10 拒絕滿欄

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止接受滿欄的棋步
- **前置條件**： Fixture「HTTP 空棋局」；前六手輪流下第 3 欄。
- **輸入**： 小明送第 7 手欄 3。 使用原 gameId。
- **觀測通道**： 錯誤回應後立即讀 savedGame 和 moves。
- **預期輸出**： 409 COLUMN_FULL。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 讀到新增的棋步。
- **需求依據**： FR-005 US1-5

#### BE-11 拒絕越界

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止接受越界的棋步
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 小明分別送第 1 手欄 0、8（每值獨立新房）。 使用原 gameId。
- **觀測通道**： 錯誤回應後立即讀 savedGame 和 moves。
- **預期輸出**： 400 INVALID_COLUMN。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 讀到新增的棋步。
- **需求依據**： FR-005 US1-5

#### BE-12 拒絕房外

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止接受房外的棋步
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 小美持自己的憑證送第 1 手欄 1。 使用原 gameId。
- **觀測通道**： 錯誤回應後立即讀 savedGame 和 moves。
- **預期輸出**： 403 ROOM_FORBIDDEN。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 讀到新增的棋步。
- **需求依據**： FR-005 US1-5 FR-016

#### BE-13 同步讀回已確認棋步

- **類型**： TDD Slice
- **介面／seam**： B3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止對手讀到未更新的棋盤
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： 小華用自身憑證同步原房。
- **觀測通道**： RoomSnapshot。
- **預期輸出**： 200；game.moveCount=1；底列第 1 欄有棋；下一手小華。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 小華仍讀到 0 手。
- **需求依據**： FR-004

#### BE-14 四方向連四

- **類型**： TDD Slice
- **介面／seam**： B2/D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**： 防止四方向連四判定錯誤
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 從小明起交替，turnNumber 由 1 遞增；欄序列 直向 1,2,1,2,1,2,1；橫向 1,1,3,5,4,1,2；升斜 4,6,3,5,5,6,4,6,6,6,5；降斜 5,2,3,7,2,4,4,2,2,3,3，每序列獨立建房。
- **觀測通道**： 逐手回應、末手後 savedGame 及兩席同步。
- **預期輸出**： 末手前 in_progress；末手 connect_four，勝方小明，分別 7、7、11、11 手，無下一手，雙席結果相同，唯讀已保存。
- **必須不變**： 原房席與遊戲 id。
- **預期 Red**： 末手的結果或勝方不同。
- **需求依據**： FR-006 FR-015 US1-6

#### BE-15 滿盤和局

- **類型**： TDD Slice
- **介面／seam**： B2/D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**： 防止滿盤和局判定錯誤
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 從小明起交替，turnNumber 由 1 遞增；欄序列 7,5,7,7,1,5,3,5,6,1,1,4,1,7,6,3,6,6,3,1,4,3,6,1,3,4,5,5,2,4,3,5,6,4,4,2,2,7,7,2,2,2，每序列獨立建房。
- **觀測通道**： 逐手回應、末手後 savedGame 及兩席同步。
- **預期輸出**： 末手前 in_progress；末手 draw，勝方 null，42 手，無下一手，雙席結果相同，唯讀已保存。
- **必須不變**： 原房席與遊戲 id。
- **預期 Red**： 末手的結果或勝方不同。
- **需求依據**： FR-006 FR-015 US1-6

#### BE-16 滿盤連四優先

- **類型**： TDD Slice
- **介面／seam**： B2/D2／POST /api/online/rooms/{roomId}/moves、savedGame
- **意圖**： 防止滿盤連四優先判定錯誤
- **前置條件**： Fixture「HTTP 空棋局」
- **輸入**： 從小明起交替，turnNumber 由 1 遞增；欄序列 2,3,6,4,6,3,2,1,1,6,4,7,5,7,5,5,1,4,7,4,1,1,3,6,7,3,5,1,2,4,4,3,7,7,6,3,6,2,2,5,5,2，每序列獨立建房。
- **觀測通道**： 逐手回應、末手後 savedGame 及兩席同步。
- **預期輸出**： 末手前 in_progress；末手 connect_four，勝方小華，42 手，無下一手，雙席結果相同，唯讀已保存。
- **必須不變**： 原房席與遊戲 id。
- **預期 Red**： 末手的結果或勝方不同。
- **需求依據**： FR-006 FR-015 US1-6

#### BE-17 拒絕終局後落子

- **類型**： TDD Slice
- **介面／seam**： B2／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止已裁定結果被後續落子覆蓋
- **前置條件**： Fixture「HTTP 七手終局」
- **輸入**： 小華送第 8 手第 2 欄，原 gameId。
- **觀測通道**： 回應後立刻讀 savedGame 和 moves。
- **預期輸出**： 409 GAME_FINISHED。
- **必須不變**： 既有棋步、手數與原結果。
- **預期 Red**： 終局被改寫或多一手。
- **需求依據**： FR-005 FR-016 US1-5

#### FE-01 雙頁從建房到七手終局

- **類型**： Acceptance Journey
- **介面／seam**： F1/F2／模式選單、建立房間、加入房間、準備、棋盤
- **意圖**： 防止完整對局兩頁結果不一致
- **前置條件**： 環境段「雙頁」「身分」
- **輸入**：
  1. 小明選「線上雙人」填暱稱後按「建立房間」。
  2. 小華輸入原房碼、暱稱小華並按「加入房間」。
  3. 兩人各按「準備」。
  4. 兩人交替選欄 1,2,1,2,1,2,1，逐手先確認再走。
- **觀測通道**： 兩頁房碼、座位、盤面與欄按鈕。
- **預期輸出**：
  1. 小明見房碼、自身席位及「等待朋友加入」。
  2. 兩頁同房、兩人各有一席。
  3. 同一空盤，小明先手，小華欄停用。
  4. 每手同盤同手數且只有當前者能操作；第 7 手兩頁「小明獲勝」且所有欄停用。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 第 7 手有一頁仍可落子。
- **需求依據**： FR-001 FR-003 FR-004 FR-006 SC-001 US1-1 US1-3 US1-6

#### FE-02 不接受較舊回應

- **類型**： TDD Slice
- **介面／seam**： F2／棋盤回合
- **意圖**： 防止晚到舊盤覆寫新盤
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**： 保留小華的空盤回應，讓小明下第 1 欄，先讓小華收到一手盤，再交付較低 revision。
- **觀測通道**： 小華盤面、手數與可操作欄。
- **預期輸出**： 底列第 1 欄一顆、1 手且「輪到你了」。
- **必須不變**： 首個新版顯示的盤面與行棋者。
- **預期 Red**： 重回 0 手。
- **需求依據**： FR-004 US1-4

#### FE-03 同機雙人

- **類型**： TDD Slice
- **介面／seam**： F1/F2／模式選單及棋盤
- **意圖**： 防止模式或視覺失效
- **前置條件**： 環境段「雙頁」「身分」
- **輸入**： 選同機雙人，依次點第 1、2 欄。
- **觀測通道**： 可見盤面、樣式或控制。
- **預期輸出**： 底列有兩色棋各一。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 指定盤面或樣式未出現。
- **需求依據**： FR-017 US1-8

#### FE-04 人機對戰

- **類型**： TDD Slice
- **介面／seam**： F1/F2／模式選單及棋盤
- **意圖**： 防止模式或視覺失效
- **前置條件**： 環境段「雙頁」「身分」
- **輸入**： 選人機對戰，選第 1 欄，觀察電腦行棋。
- **觀測通道**： 可見盤面、樣式或控制。
- **預期輸出**： 可辨玩家和電腦席，電腦走完各一顆。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 指定盤面或樣式未出現。
- **需求依據**： FR-017 US1-8

#### FE-05 線上外觀

- **類型**： TDD Slice
- **介面／seam**： F1/F2／模式選單及棋盤
- **意圖**：防止線上桌遊棋盤樣式偏離 UI 規劃。
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**： 分別落第 1、2 欄。
- **觀測通道**： 可見盤面、樣式或控制。
- **預期輸出**： 背景 #0B1630，棋色 #F76472 與 #FFD15C，字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 指定盤面或樣式未出現。
- **需求依據**： FR-018 US1-8

#### NV-01 兩秒雙頁同步

- **類型**： NFR 驗證
- **介面／seam**： F2/B3／棋盤
- **意圖**： 防止落子確認超過同步門檻
- **前置條件**： Fixture「雙頁空棋局」；本機雙前景頁、無附加延遲。
- **量測步驟**： 重建 10 房，每房小明下第 1 欄一次；從成功回應到小華顯示底列棋子及新回合。
- **觀測通道**： 發起頁回應、對手頁畫面與單調時計。
- **通過門檻**： 10 次皆 ≤ 2 秒；以一方收到落子成功確認為起點，若對手已提前顯示該手和新回合，該次記為 0 秒。
- **執行時機**： US1 FE 案例完成後及發佈前。
- **需求依據**： NFR-001 SC-002

### US2 離線後在期限內續局

#### DB-05 原席只在期限內續期

- **類型**： TDD Slice
- **介面／seam**： D3／OnlineRoomStore.sync、members、savedGame
- **意圖**： 防止在 30 秒門檻錯誤延長原席期限
- **前置條件**： Fixture「Store 一手棋」
- **輸入**： 獨立房內令小華在 T0+26 秒同步一次；第一房以小明在 T0+29.999999 秒 sync，第二及第三房在 T0+30 或 30.000001 秒 sync。三房在小明返回前不執行其他操作。
- **觀測通道**： 回傳後第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**：未滿 30 秒：小明時間更新至 T0+29.999999 秒，回房保持原席，原局恢復。到期與逾期：小明仍為 T0，保存 timeout 且小華勝。
- **必須不變**： 原棋步、手數、兩位原身分，小華時間為 T0+26 秒。
- **預期 Red**： 正好 30 秒時，小明時間被更新。
- **需求依據**： FR-009 FR-010 FR-011 FR-015 SC-004 US2-3 US2-4

#### DB-06 五秒暫離界線

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.play、members、moves
- **意圖**： 防止五秒到達時仍准予落子
- **前置條件**： Fixture「Store 一手棋」
- **輸入**： 各獨立房在 T0+4 秒由小華 sync，之後以小華在 4.999999、5、5.000001 秒 play：原 gameId、turn=2、column=2。
- **觀測通道**： 呼叫回傳、第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 5 秒前第 2 手落在第 2 欄底列；5 秒起拒絕且恰保留第 1 手。
- **必須不變**： 三房兩席最後在線值保持 T0 與 T0+4 秒。
- **預期 Red**： 達 5 秒仍保存第 2 手。
- **需求依據**： FR-005 FR-009 FR-010 US2-2

#### DB-07 在線小華落子的期限效果

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**： 防止拒絕落子時漏做期限判定
- **前置條件**： Fixture「Store 單方等待期限」
- **輸入**： 小華用原 tokenHash，play：gameId、turn=2、column=2、T0+30 秒。
- **觀測通道**： 目標操作完成或拋出拒絕後，不再呼叫任何改寫者，獨立連線首次 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕；savedGame.result 為 timeout，勝方 小華。
- **必須不變**： 兩席最後在線值及全部原棋步。
- **預期 Red**：回傳拒絕，但首讀仍為 in_progress。
- **需求依據**： FR-009 FR-010 FR-016 US2-4

#### DB-08 已到期小華落子的期限效果

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**： 防止拒絕落子時漏做期限判定
- **前置條件**： Fixture「Store 一手棋」
- **輸入**： 小華用原 tokenHash，play：gameId、turn=2、column=2、T0+30 秒。
- **觀測通道**： 目標操作完成或拋出拒絕後，不再呼叫任何改寫者，獨立連線首次 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕；savedGame.result 為 void，勝方 無。
- **必須不變**： 兩席最後在線值及全部原棋步。
- **預期 Red**：回傳拒絕，但首讀結果沒有由 in_progress 改為 void。
- **需求依據**： FR-009 FR-010 FR-016 US2-4

#### DB-09 已到期小明落子的期限效果

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**： 防止拒絕落子時漏做期限判定
- **前置條件**： Fixture「Store 空棋局」；小華 T0+26 秒 sync，保持 0 手。
- **輸入**： 小明用原 tokenHash，play：gameId、turn=1、column=2、T0+30 秒。
- **觀測通道**： 目標操作完成或拋出拒絕後，不再呼叫任何改寫者，獨立連線首次 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕；savedGame.result 為 timeout，勝方 小華。
- **必須不變**： 兩席最後在線值及全部原棋步。
- **預期 Red**：到期身分被拒，但首讀仍是 in_progress、無勝方。
- **需求依據**： FR-009 FR-010 FR-016 US2-4

#### DB-10 仍暫離小華落子的期限效果

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.play、savedGame、moves、members
- **意圖**： 防止拒絕落子時漏做期限判定
- **前置條件**： Fixture「Store 雙方暫離時差」
- **輸入**： 小華用原 tokenHash，play：gameId、turn=2、column=2、T0+30 秒。
- **觀測通道**： 目標操作完成或拋出拒絕後，不再呼叫任何改寫者，獨立連線首次 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕；savedGame.result 為 in_progress，勝方 無。
- **必須不變**： 兩席最後在線值及全部原棋步。
- **預期 Red**：回傳拒絕，但小華最後在線變成 T0+30 秒，或首讀已出現勝方。
- **需求依據**： FR-009 FR-010 FR-016 US2-4

#### DB-11 在線小華離開的期限效果

- **類型**： TDD Slice
- **介面／seam**： D1/D2/D3／OnlineRoomStore.leave、members、savedGame
- **意圖**： 防止離房處理忽略當前期限裁定
- **前置條件**： Fixture「Store 單方等待期限」
- **輸入**： 小華用原會員身分 leave，指定 Clock=T0+30 秒。
- **觀測通道**： 離開返回後、其他操作前第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 離開只釋席，先保存 timeout、勝方小華。
- **必須不變**： 原棋步；仍在房的成員最後在線時間。
- **預期 Red**：小華離開時首讀變成 resignation 且小明獲勝。
- **需求依據**： FR-008 FR-010 FR-016 US2-1 US2-4

#### DB-12 已到期小明離開的期限效果

- **類型**： TDD Slice
- **介面／seam**： D1/D2/D3／OnlineRoomStore.leave、members、savedGame
- **意圖**： 防止離房處理忽略當前期限裁定
- **前置條件**： Fixture「Store 單方等待期限」
- **輸入**： 小明用原會員身分 leave，指定 Clock=T0+30 秒。
- **觀測通道**： 離開返回後、其他操作前第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕，保留小明的席位，先保存 timeout、勝方小華。
- **必須不變**： 原棋步；仍在房的成員最後在線時間。
- **預期 Red**：離開被拒，但首次保存讀取仍是 in_progress、無勝方。
- **需求依據**： FR-008 FR-010 FR-016 US2-1 US2-4

#### DB-13 仍暫離小華離開的期限效果

- **類型**： TDD Slice
- **介面／seam**： D1/D2/D3／OnlineRoomStore.leave、members、savedGame
- **意圖**： 防止離房處理忽略當前期限裁定
- **前置條件**： Fixture「Store 雙方暫離時差」
- **輸入**： 小華用原會員身分 leave，指定 Clock=T0+30 秒。
- **觀測通道**： 離開返回後、其他操作前第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 仍具資格，離開判 resignation、勝方小明。
- **必須不變**： 原棋步；仍在房的成員最後在線時間。
- **預期 Red**：小華離開被當成返回，結果為 timeout 且勝方小華。
- **需求依據**： FR-008 FR-010 FR-016 US2-1 US2-4

#### DB-14 已到期小華離開的期限效果

- **類型**： TDD Slice
- **介面／seam**： D1/D2/D3／OnlineRoomStore.leave、members、savedGame
- **意圖**： 防止離房處理忽略當前期限裁定
- **前置條件**： Fixture「Store 一手棋」
- **輸入**： 小華用原會員身分 leave，指定 Clock=T0+30 秒。
- **觀測通道**： 離開返回後、其他操作前第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 拒絕，兩席保留，保存 void、無勝方。
- **必須不變**： 原棋步；仍在房的成員最後在線時間。
- **預期 Red**：離開被拒，但首次保存讀取仍是 in_progress。
- **需求依據**： FR-008 FR-010 FR-016 US2-1 US2-4

#### DB-15 定時評估獨立完成裁定

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.assessRooms、savedGame
- **意圖**： 防止期限需要等到玩家請求才保存
- **前置條件**： Fixture「Store 雙方暫離時差」
- **輸入**： Clock 設 T0+30 秒評估一次，先讀；再到 T0+50 秒評估一次並先讀。另用 Store 單方等待期限，T0+30 秒獨立評估。
- **觀測通道**： 每次評估返回後第一個 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**： 依序 in_progress 無勝方、void 無勝方；獨立房 timeout 小華勝。
- **必須不變**： 原棋步、兩方在線時間。
- **預期 Red**： T0+50 秒仍 in_progress。
- **需求依據**： FR-010 FR-015 US2-4

#### DB-16 未到期對手返回贏下期限裁定

- **類型**： TDD Slice
- **介面／seam**： D2/D3／OnlineRoomStore.sync、savedGame
- **意圖**： 防止對手到期後仍可恢復行棋
- **前置條件**： Fixture「Store 雙方暫離時差」
- **輸入**： 先小明在 T0+30 秒嘗試 sync，唯讀確認；再小華在 T0+49.999999 秒 sync，立刻唯讀。
- **觀測通道**：兩次回傳的房間狀態與各自首次 members、moves、savedGame 的獨立唯讀結果。
- **預期輸出**：首次回傳 paused，小明時間仍 T0；再次保存 timeout 且勝方小華，小華為唯一可更新在線時間的返回者。
- **必須不變**： 原棋步、原房席與小明時間。
- **預期 Red**： 小華返回後 result 仍 in_progress。
- **需求依據**： FR-010 FR-015 US2-4

#### BE-18 主動離房判認輸

- **類型**： TDD Slice
- **介面／seam**： B3/D2／POST /api/online/rooms/{roomId}/leave
- **意圖**： 防止主動離房後對手未獲勝
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**：小明在 T0 送 leave，回應後立刻讀 savedGame，再重送原操作；最後由小華同步。
- **觀測通道**： 回應、首個 savedGame 及小華原身分同步。
- **預期輸出**： 200，同收據；首讀 resignation、小華勝；小華快照 finished 且無下一手。
- **必須不變**： 原棋步與手數。
- **預期 Red**： 離房成功但 savedGame 仍 in_progress。
- **需求依據**： FR-008 FR-016 US2-1

#### BE-19 原頁身分跨重啟續局

- **類型**： TDD Slice
- **介面／seam**： B3/D3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止服務重啟遺失原座位及棋局。
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**：T0+29 秒只重啟 HTTP，小明持原憑證同步。
- **觀測通道**：同步回應。
- **預期輸出**：200；原房、原席、原 game.id、底列第 1 欄一手、輪小華，結果 in_progress。
- **必須不變**： 原 id、棋步與手數。
- **預期 Red**：原憑證無法恢復原席，或 game.id／棋步改變。
- **需求依據**： FR-010 FR-011 FR-015 SC-004 US2-3

#### BE-20 到期小明落子

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 空棋局」；小華 T0+26 秒同步一次。
- **輸入**： T0+30 秒以小明原憑證呼叫，輸入 原 gameId，turnNumber=1、columnNumber=2。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 命令被拒；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-21 到期小明離開

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/leave
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 空棋局」；小華 T0+26 秒同步一次。
- **輸入**： T0+30 秒以小明原憑證呼叫，輸入 新 operationId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 命令被拒；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-22 到期小明同步

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 空棋局」；小華 T0+26 秒同步一次。
- **輸入**： T0+30 秒以小明原憑證呼叫，輸入 原 roomId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 同步可讀裁定；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-23 在線小華落子

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 原 gameId，turnNumber=2、columnNumber=2。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 命令被拒；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-24 在線小華離開

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/leave
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 新 operationId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 有資格只離席，既有裁定不變；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-25 在線小華同步

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 原 roomId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 同步可讀裁定；首讀 timeout，小華勝。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-26 同時到期的小華落子

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/moves
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 原 gameId，turnNumber=2、columnNumber=2。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 命令被拒；首讀 void，無勝方。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-27 同時到期的小華離開

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/leave
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 新 operationId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 命令被拒；首讀 void，無勝方。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### BE-28 同時到期的小華同步

- **類型**： TDD Slice
- **介面／seam**： B2/B3/D2/D3／POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止HTTP 期限裁定或命令資格錯誤
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： T0+30 秒以小華原憑證呼叫，輸入 原 roomId。
- **觀測通道**： 回應後即以獨立連線首讀 members、moves、savedGame；未先送第二次會觸發裁定的操作。HTTP 定時評估仍可能先寫入。
- **預期輸出**： 同步可讀裁定；首讀 void，無勝方。
- **必須不變**： 原棋步、仍在房且未同步的成員最後在線時間。
- **預期 Red**： 未取得裁定或原時鐘被不當續期。
- **需求依據**： FR-010 FR-016 US2-4

#### FE-06 斷線後續局與到期分支

- **類型**： Acceptance Journey
- **介面／seam**： F2/F3／原分頁與棋盤
- **意圖**： 防止斷線後無法返回原局或錯誤呈現終局
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**：
  1. 小明落第 1 欄，確認小華見 1 手。
  2. 阻斷小明頁同步，將時間推至 T0+5 秒，讓小華原頁取得同步。
  3. 獨立重建步驟 1–2 的兩房；兩房小華皆在 T0+26 秒同步。一房在 T0+29 秒恢復小明連線並原頁重整，另一房的小明保持斷線至 T0+30 秒，小華取得同步。
- **觀測通道**： 雙頁盤面、座位、欄按鈕及狀態文字。
- **預期輸出**：
  1. 雙頁第 1 欄底列一棋，輪到小華。
  2. 顯示「等待重連」，小華所有欄停用，保留 1 手。
  3. 第一房小明恢復原房、原席、1 手，仍輪小華。第二房小華為逾時勝方，棋盤鎖定。
- **必須不變**： 已確認的第 1 手與原席。
- **預期 Red**： 原頁重整建立新座位，或逾期房仍可落子。
- **需求依據**： FR-009 FR-010 FR-011 FR-015 SC-004 US2-2 US2-3 US2-4

#### FE-07 認輸可見且鎖盤

- **類型**： TDD Slice
- **介面／seam**： F3/F2／離開房間、棋盤
- **意圖**： 防止主動離開在對手頁無可見終局
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**： 小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**： 小華頁。
- **預期輸出**： 顯示「小華獲勝。小明已認輸」，欄位停用。
- **必須不變**： 原空盤。
- **預期 Red**： 小華頁仍可下棋。
- **需求依據**： FR-008 US2-1

### US3 在同一房間交換訊息

#### BE-29 聊天室只允許房內成員讀取

- **類型**： TDD Slice
- **介面／seam**： B4／GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止房外讀到房內訊息
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： 小美使用自身憑證對原 roomId 讀取；小華用自身憑證對同房讀取。
- **觀測通道**： 兩次 HTTP 回應。
- **預期輸出**： 小美 403 ROOM_FORBIDDEN 且無訊息；小華 200，messages 空。
- **必須不變**： 無，輸入前未建立本案目標狀態。
- **預期 Red**： 小美收到房內 messages 欄位。
- **需求依據**： FR-013 US3-2

#### BE-30 合法訊息只保存一次

- **類型**： TDD Slice
- **介面／seam**： B4/D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止重送產生重複訊息
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： 小明以同一操作連送兩次 messageText=你好；其後小華送 messageText=換你。
- **觀測通道**： 兩次重送收據、GET 結果、savedGame。
- **預期輸出**： 兩次同收據；小華和小明讀得相同兩筆，第一則小明「你好」，第二則小華「換你」，sequenceNumber 遞增；棋步仍第 1 欄底列一顆且輪小華。
- **必須不變**： 原盤、手數、回合。
- **預期 Red**： 讀回三則或原順序錯亂。
- **需求依據**： FR-012 FR-015 FR-016 US3-1

#### BE-31 拒絕房外寫入

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止允許房外寫入
- **前置條件**： Fixture「HTTP 有兩則訊息」
- **輸入**： 小美送 messageText=你好。
- **觀測通道**： 回應後立刻由小華 GET messages。
- **預期輸出**： 403 ROOM_FORBIDDEN。
- **必須不變**： 兩筆訊息的順序、發訊者與內容。
- **預期 Red**： 回 200 或多一則訊息。
- **需求依據**： FR-013 US3-2

#### BE-32 拒絕純空白

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止允許純空白
- **前置條件**： Fixture「HTTP 有兩則訊息」
- **輸入**： 小明送兩個 U+0020。
- **觀測通道**： 回應後立刻由小華 GET messages。
- **預期輸出**： 400 MESSAGE_BLANK。
- **必須不變**： 兩筆訊息的順序、發訊者與內容。
- **預期 Red**： 回 200 或多一則訊息。
- **需求依據**： FR-013 US3-2

#### BE-33 拒絕101 碼位

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止允許101 碼位
- **前置條件**： Fixture「HTTP 有兩則訊息」
- **輸入**： 小明送 101 個「好」。
- **觀測通道**： 回應後立刻由小華 GET messages。
- **預期輸出**： 400 MESSAGE_TOO_LONG。
- **必須不變**： 兩筆訊息的順序、發訊者與內容。
- **預期 Red**： 回 200 或多一則訊息。
- **需求依據**： FR-013 US3-2

#### BE-34 接受 99 與 100 Unicode 碼位

- **類型**： TDD Slice
- **介面／seam**： B4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止誤以 UTF-16 長度拒絕合規訊息
- **前置條件**： Fixture「HTTP 有兩則訊息」
- **輸入**： 兩個獨立房各由小明送 99 或 100 個「😀」（U+1F600）。
- **觀測通道**： POST 回應和 GET messages。
- **預期輸出**： 200；新增一則，全文逐碼位相同。
- **必須不變**： 原兩則訊息與先後順序。
- **預期 Red**： 100 碼位被拒絕。
- **需求依據**： FR-012 FR-013

#### BE-35 重啟後依原序讀回

- **類型**： TDD Slice
- **介面／seam**： B4/D4／GET /api/online/rooms/{roomId}/messages、POST /api/online/rooms/{roomId}/sync
- **意圖**： 防止重啟後遺失已確認訊息順序
- **前置條件**： Fixture「HTTP 有兩則訊息」
- **輸入**： T0+1 秒重啟 HTTP，小明以原憑證 GET messages，再 sync。
- **觀測通道**： 兩回應、savedGame。
- **預期輸出**： 200；兩訊息的 sequenceNumber、暱稱、字串依序相同；原房、座位和棋步相同。
- **必須不變**： 已確認房、席、棋步、手數、兩則訊息。
- **預期 Red**： 訊息逆序或缺失。
- **需求依據**： FR-012 FR-015 SC-004 US3-1

#### BE-36 過期者而對手在線送訊的期限效果

- **類型**： TDD Slice
- **介面／seam**： B4/D2/D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止聊天回應忽略期限裁定或錯誤續期
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**： T0+30 秒由小明以原憑證送 messageText=你好。
- **觀測通道**： 收到回應後，先以獨立連線唯讀 savedGame/members，再作 GET messages。若無具讀取資格的原席，訊息副作用以回應可見結果為限；之後的同步不可作首讀。
- **預期輸出**： 403 RECONNECT_EXPIRED；timeout，小華勝；小華 GET 仍為空。
- **必須不變**： 原棋步與仍在房者的最後在線時間。
- **預期 Red**：回 403，但首讀仍為 in_progress，或小華 GET 出現本次訊息。
- **需求依據**： FR-010 FR-012 FR-016

#### BE-37 對手逾期而自己在線送訊的期限效果

- **類型**： TDD Slice
- **介面／seam**： B4/D2/D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止聊天回應忽略期限裁定或錯誤續期
- **前置條件**： Fixture「HTTP 一人仍在線」
- **輸入**： T0+30 秒由小華以原憑證送 messageText=你好。
- **觀測通道**： 收到回應後，先以獨立連線唯讀 savedGame/members，再作 GET messages。若無具讀取資格的原席，訊息副作用以回應可見結果為限；之後的同步不可作首讀。
- **預期輸出**： 200 且保存 timeout、小華勝；GET 讀得恰一則小華的「你好」。
- **必須不變**： 原棋步與仍在房者的最後在線時間。
- **預期 Red**：小華收到成功，已保存勝方仍為空。
- **需求依據**： FR-010 FR-012 FR-016

#### BE-38 同時到期送訊的期限效果

- **類型**： TDD Slice
- **介面／seam**： B4/D2/D3／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**： 防止聊天回應忽略期限裁定或錯誤續期
- **前置條件**： Fixture「HTTP 一手棋」
- **輸入**： T0+30 秒由小華以原憑證送 messageText=你好。
- **觀測通道**： 收到回應後，先以獨立連線唯讀 savedGame/members，再作 GET messages。若無具讀取資格的原席，訊息副作用以回應可見結果為限；之後的同步不可作首讀。
- **預期輸出**： 403 RECONNECT_EXPIRED；void，無勝方；錯誤回應不含訊息收據。
- **必須不變**： 原棋步與仍在房者的最後在線時間。
- **預期 Red**：回 403，但首讀仍為 in_progress。
- **需求依據**： FR-010 FR-012 FR-016

#### BE-39 對手逾期且自己暫離時發訊

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止未逾期成員發訊被當成返回。
- **前置條件**：Fixture「HTTP 一手棋」；小華於 T0+20 秒同步，小明自 T0 起未同步。
- **輸入**：T0+30 秒小華以原憑證送 messageText=你好。
- **觀測通道**：回應後第一個 savedGame 與 members；小華 GET /api/online/rooms/{roomId}/messages。
- **預期輸出**：200，件數增加 1，快照 paused；savedGame 為 in_progress、無勝方。
- **必須不變**：小華最後在線仍 T0+20 秒，小明仍 T0；既有一手棋不變。
- **預期 Red**：發訊後小華在線時間被改為 T0+30 秒，棋局被判小華獲勝。
- **需求依據**：FR-010 FR-012

#### FE-08 雙頁聊天、訪客與重整

- **類型**： Acceptance Journey
- **介面／seam**： F4/F3／聊天室及原分頁重整
- **意圖**： 防止房內重整失序或房外能看到訊息
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**：
  1. 小明先下第 1 欄，接著送「你好」。
  2. 小華送「換你」。
  3. 小華在原分頁重整；小美以獨立身分開同房聊天入口，持房碼但不用原憑證。
- **觀測通道**： 兩位原席與訪客頁面。
- **預期輸出**：
  1. 雙席看到小明「你好」；一手棋，輪小華。
  2. 雙席先小明「你好」後小華「換你」，盤面一手且仍輪小華。
  3. 重整後兩席清單同序、暱稱及文字相同，原房、席與盤面維持；房外看到 0 則，顯示「僅房內玩家可讀取或傳送訊息」。
- **必須不變**： 原棋步、手數與回合。
- **預期 Red**： 重整後順序變更，或房外出現其中一則。
- **需求依據**： FR-012 FR-013 FR-015 SC-004 SC-005 US3-1 US3-2

#### FE-09 標記字元原樣呈現

- **類型**： TDD Slice
- **介面／seam**： F4／聊天室
- **意圖**： 防止聊天字串被解析為標記
- **前置條件**： Fixture「雙頁空棋局」
- **輸入**： 小明傳送 <b>將軍</b>。
- **觀測通道**： 小華頁訊息文字與呈現。
- **預期輸出**： 逐字顯示 <b>將軍</b>，訊息內容沒有生成粗體元素。
- **必須不變**： 兩席原位置與棋盤。
- **預期 Red**： 只顯示粗體「將軍」。
- **需求依據**： FR-014 US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁 ≤ 2 秒 | NFR 驗證 | NV-01 | 從成功確認到對手同時見該手與新回合 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-06 |
| FR-003 | US1 | DB-03、BE-04、FE-01 |
| FR-004 | US1 | BE-07、BE-13、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-17、DB-06 |
| FR-006 | US1 | BE-14、BE-15、BE-16、FE-01 |
| FR-007 | US1 | BE-05、BE-06 |
| FR-008 | US2 | DB-11、DB-12、DB-13、DB-14、BE-18、FE-07 |
| FR-009 | US2 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、FE-06 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06、BE-36、BE-37、BE-38、BE-39 |
| FR-011 | US2 | DB-05、BE-19、FE-06 |
| FR-012 | US3 | BE-30、BE-34、BE-35、BE-36、BE-37、BE-38、FE-08、BE-39 |
| FR-013 | US3 | BE-29、BE-31、BE-32、BE-33、BE-34、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-03、DB-04、BE-14、BE-15、BE-16、DB-05、DB-15、DB-16、BE-19、FE-06、BE-30、BE-35、FE-08 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-01、BE-02、BE-04、BE-06、BE-07、BE-12、BE-17、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-18、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-30、BE-36、BE-37、BE-38 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | DB-04、BE-07 |
| SC-004 | US2、US3 | DB-05、BE-19、FE-06、BE-35、FE-08 |
| SC-005 | US3 | FE-08 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-06 |
| US1-3 | US1 | BE-04、FE-01 |
| US1-4 | US1 | FE-02 |
| US1-5 | US1 | BE-08、BE-09、BE-10、BE-11、BE-12、BE-17 |
| US1-6 | US1 | BE-14、BE-15、BE-16、FE-01 |
| US1-7 | US1 | BE-05、BE-06 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | DB-11、DB-12、DB-13、DB-14、BE-18、FE-07 |
| US2-2 | US2 | DB-06、FE-06 |
| US2-3 | US2 | DB-05、BE-19、FE-06 |
| US2-4 | US2 | DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、FE-06 |
| US3-1 | US3 | BE-30、BE-35、FE-08 |
| US3-2 | US3 | BE-29、BE-31、BE-32、BE-33、FE-08 |
| US3-3 | US3 | FE-09 |

- 只有後端組的 FR-002、FR-005、FR-007、FR-016、SC-003 對應錯誤分支、持久化與競爭歸因，畫面無法提供同嚴格度的首讀。只有雙頁組的 FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-005 對應純文字呈現、既有入口、樣式及雙頁驗收與延遲。

## 風險與未涵蓋

- 早期 HTTP 摘錄與 C 欄位不同，以最新 C 為準。公開 Service 的交易與隔離能力未核對，不以其宣告代替整合案例。
- 定時程序與 HTTP 可先寫入；目前沒有已證實的停排程控制。BE-36～BE-39 無可隔離的發訊層；雙方到期且無公開訊息讀權時，BE-38 亦無法從回應排除靜默寫入。HTTP 案可證明資格與可見／已保存結果，只有不啟動 HTTP context 的 Store 案能隔離操作本身。B4 的發訊沒有證實可隔離的低層入口。
- P B3 的交易中途失敗、重試下的提交歸因缺乏公開故障注入能力，保留風險。應用實際接線、計時、Flyway 初始化與各測試命令待實作。
- 既有人機完整規則與策略沒有可執行參考，僅驗現有入口與基本輪替；提示文字只依 C/U，未記載者以行為驗證。

### 反向檢查

| 情境與保持通過的最小錯誤 | 同角色候選與判定 | 首次有效斷言與保留整合 |
| --- | --- | --- |
| 5 秒前後小華合法輪次，回應拒絕但偷偷寫棋、刷新在線 | F2 只能觀察。HTTP moves 與 Service.play 可發起，先後可能受 sync/定時影響。Store.play 可重現合法原 tokenHash、現在時間與棋步交易。Domain.play/addMove 缺席位與期限交易。 | DB-06 首讀 moves 和 members，兩值分別阻止偷落子及刷新。FE-06 保留暫停與 UI 鎖盤。 |
| 正在行棋且在線的小華送第 2 手，小明正好逾期；回正確拒絕，只由定時或 sync 補上勝負 | F2/HTTP moves/Service.play 同效果，排程隔離未證實；Store.play 可用原操作者、gameId、手數、Clock 時點隔離。不以 sync、assessRooms、leave 或 Domain.evaluate 代替小華落子。 | DB-07 第一個 savedGame 必須 timeout/小華，moves 保持一手。BE-23 保留 HTTP。 |
| 到期小明仍輪到自己，或雙方恰到期仍輪小華。錯誤只拒絕而未提交，最後讀取若是同步則修好 | HTTP moves、Service.play、Store.play 同類入口；拒錯權限的房外訪客不同。Domain.play 不提交，其他終局寫入者不能替代；隔離 Store。 | DB-08、DB-09 首讀分別要 void、timeout/小華，且時鐘、走法未動。BE-20、BE-26 保留接線。 |
| 小明過期、小華仍暫離且輪到她。拒絕卻把小華視為返回，或錯判作廢 | moves／Service.play 仍可測公開路由，Store.play 隔離原身分與合法輪次；Domain 無持久化。sync 會令小華真正返回，assessRooms 只評估。 | DB-10 首讀 in_progress、無勝方、兩個時間不變。暫時等待狀態的完整顯示由 FE-06 驗。 |
| 小華在線、小明到期；小華主動離房。若定時先完成，漏做期限檢查的 leave 也只會離房 | UI／HTTP leave／Service.leave 同角色；後兩者接線與交易不夠控制，Store.leave 有原 tokenHash、Clock、請求收據。Domain.resign 不做期限與席位交易。 | DB-11 須保存 timeout、小華勝，且釋出小華席；BE-24 保留授權與傳輸。 |
| 到期小明送 leave、或雙方到期由小華送 leave；錯誤先拒絕但漏寫裁定，或事後才被同步修復 | UI 已鎖住到期操作，保留 HTTP／Service.leave 候選；同角色及時點由 Store.leave 重現。Domain.resign、定時與對手同步無法代表離房。 | DB-12/DB-14 首讀原席、在線值與 timeout/void。BE-21/BE-27 保留 HTTP。 |
| 小明已逾期，小華未逾期但仍暫離時主動離開；錯把離房視為返回再判自己贏 | Store.leave 可隔離合法離房；HTTP/Service.leave 有等效業務入口但仍需排除同時同步；Domain.resign 無持久層。 | DB-13 第一個 savedGame 要小明獲勝且為 resignation，未離席者時間維持。 |
| 29.999999 秒返回漏續期，或 30 秒後的原玩家讀到裁定但被錯誤續期 | 原頁／HTTP sync／Service.sync、Store.sync 俱為返回入口；Domain.checkIn 只做規則。對手的 sync 不是同一角色。 | DB-05 首讀 members 核對時間和裁定，BE-19/BE-22、FE-06 驗原身分及畫面。 |
| 小明逾期且小華仍暫離，等待被提前改為終局；小華真正先返回卻到期作廢 | HTTP sync／Service.sync／Store.sync 可返回；只有 Store 可依指定順序單次執行；assessRooms 是另一寫入者，Domain.checkIn 無交易。 | DB-16 分兩次首讀，T0+30 要等待，T0+49.999999 要 timeout/小華，不能用最後快照代替第一次。 |
| 定時程序漏寫而玩家 sync 補上；一方到期等待被誤判 | P B3 定時程序呼叫後端評估；Store.assessRooms 有 Clock 與提交，Domain.evaluate 只算結果，sync 改在線且角色不同。 | DB-15 每次操作返回立即讀保存結果。只證明公開評估的持久化，排程接線仍待驗。 |
| 訊息請求失敗但未完成期限裁定，或合法聊天悄悄刷新在線 | UI 聊天與 HTTP POST messages，C 有合約；無已證實 Service 或 Store 訊息入口。GET messages 只讀，Store.savedGame/members 取證，不能執行發訊；sync、assessRooms 可掩蓋漏寫。 | BE-36～BE-38 保留 HTTP 資格、首讀與時間斷言；未能歸因裁定。BE-39 另驗暫離且仍具資格的成員發訊，首讀需保留 paused 與原時間。 |
| 入房、準備、同手或聊天重送回正確收據卻額外改動保存資料 | B1/B2/B4 HTTP 保留，Store 的 registerRoom/joinRoom/ready/play 直接取證；不用類似的基礎寫入代替完整命令。 | DB-01～DB-04、BE-04/BE-07/BE-30 核對唯讀首讀的席位、棋局、棋步、訊息；BE-05 先讀準備再加入。 |
| UI 一致但暗自使用舊盤；終局顯示正確但持久層漏寫 | F2 是新版顯示及順序的公開入口；B2/D2 保存可用 savedGame 首讀。 | FE-02 明定先交新版再交舊版；BE-14～BE-17 比對保存結果，FE-01 保留完整雙頁。 |
| 訊息拒絕時仍落資料，或回正確列表但重啟後順序錯 | GET messages 確定唯讀並置於拒絕後第一個觀測；HTTP 原席與瀏覽器仍保留。 | BE-31～BE-35 捕捉新增與排序；FE-08/FE-09 驗 UI 恢復、房外可見性和純文字。 |

### 核對結果

- 對照 P 逐一檢查 12 個介面歸組與名稱；命令、時間、資料來源及公開查詢取自 R、T 與 C。Store 執行時點不經過另一個會執行期限判定的命令。
- 對照 S、C、D 與 U 核對門檻含等號、拒絕不寫棋步、期限裁定獨立保存、只有 sync 可續期及已裁定終局不覆蓋。精確錯誤代碼取自 C，未明文保證的 HTTP 優先錯誤代碼只比對拒絕行為。
- 核對各前置與原保護。BE-18 將首讀移到重送前。DB-05/DB-16 讀取原時間與先等待後結算；BE-19 維持重啟真 HTTP。頁面保留失效提示、暫停與操作控制的可見面向，HTTP/Store 的首讀只主張已可觀測的資料。房碼不能取代原身分，UI 測試以獨立分頁且無原憑證驗證。
- 檢查各故事恰一條 Journey、案例開發順序、需求與驗收情境對照、Fixture 最早位置、量測步驟及風險。計畫描述可據以實作的斷言，尚無遊戲實測結果。
