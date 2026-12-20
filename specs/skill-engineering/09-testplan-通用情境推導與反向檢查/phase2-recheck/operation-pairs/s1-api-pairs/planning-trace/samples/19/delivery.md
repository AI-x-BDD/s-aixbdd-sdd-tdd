# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。規格涵蓋 FR-001～FR-018、NFR-001 與 SC-001～SC-005。下文的來源檔名均相對該功能目錄。
- **不納入**：
  - 對戰技能依使用者決定排除。公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單依 spec 的 Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 先建立房間、席位、可驗證棋步及雙頁流程 |
| 2 | US2 離線後在期限內續局 | US1 | 重用合法對局及一手棋局 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 重用房間、棋局、離開、重整及重啟邊界 |

- 跨故事的 FR-015、FR-016 分層驗證，SC-004 的訊息恢復在 US3 完成。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2–5 模式及入房 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 棋盤、回合與結果 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 離開、等待和返回 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 聊天 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1～B4、D1～D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1～F4 | Playwright Chromium，雙頁真服務 | `npm --prefix connect-four/frontend run test:e2e` |

命令與工具依 research.md §4，均為待實作後執行的入口。瀏覽器測試可觀察網路回應；D1～D3 首讀用公開 Store，D4 實際資料恢復沿用 B4 授權 HTTP。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到／最早可用 |
| --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、members | D1 | 席位、收據、準備保存與雙加入競爭 | HTTP 錯誤與畫面；DB-01～DB-03 待建 |
| OnlineRoomStore.play、moves、savedGame | D2 | 原棋步、手數及唯一裁定的持久化 | Bearer、傳輸及 UI；DB-04 待建 |
| OnlineRoomStore.sync、assessRooms、members | D3 | 在線期限、排程等效業務交易及唯讀首證 | 排程在實際服務是否接線；DB-05、DB-06 待建 |
| 建房、加入、準備及已授權離房 POST | B1、B3 | HTTP 權限、收據、房碼、席位與認輸 | 畫面；BE-01～BE-07、BE-16 待建 |
| 落子與同步 POST | B2、B3 | 授權、遊戲狀態、拒絕、重連 | 回應接收順序與某些排程歸因；BE-08 起待建 |
| 訊息 GET／POST 與原服務重啟 | B4、D4 | 原席授權、原文、順序與跨重啟持久化 | 訊息 DOM、寫入細節；BE-26 起待建 |
| 模式選單、入房表單、實際雙頁棋盤 | F1、F2 | 模式入口、兩頁回合、舊狀態及 2 秒可見 | 保存在途交易與排程歸因；FE-01 起待建 |
| 確認離房、原頁重整與聊天 | F3、F4 | 鎖盤、結果、原座位、顯示及文字節點 | Store 交易細節；FE-07、FE-09 起待建 |

研究 §3–4 提供 Store 公開建構子、連線來源與唯讀查詢摘錄。HTTP 啟動有 Clock 註冊宣告，沒有已驗證的排程抑制。跨門檻的 HTTP 首讀在一切額外同步之前，Store 案使用不啟動 HTTP context 的隔離資料庫。公開領域方法可以獨立驗算狀態規則，授權、收據及保存需要有交易的邊界。

## 測試資料與環境

### 環境

- **獨立資料庫**：每案用新隔離 Testcontainers MySQL 8.4 `connect_four_test` 並套用正式遷移。Store 案只啟動資料庫，使用研究 §3–4 的 Connections 入口，沒有 HTTP 或背景排程。重啟案在同一案例同一 DB 重啟服務。
- **HTTP**：後端以同一隔離 DB 提供原端點，HTTP 可以使用測試環境動態埠。命令案例不啟動瀏覽器，不發自動前景同步，僅送明列請求。每次用只讀公開存取觀察提交。
- **雙頁**：Chromium 各自獨立 BrowserContext，經同源測試前端連真服務。每案起始清空分頁的席位狀態，以首手來源固定小明，時序案例各分支重置房與時鐘。
- **即時量測**：前端 5194、後端 8194，兩頁前景均連線，無額外延遲；同一單調時基記下落子確認成功與對手畫面之間的差。2 秒是逐次可斷言的單次上限。
- **時間**：T 為 2026-12-13 00:00:00 UTC。除專指時序與量測者外固定於 T。T+4.999999 在暫離前一微秒，T+5 達暫離，T+29.999999 在到期前一微秒，T+30 含等於。
- **識別**：Store 紅席小明、黃席小華及小美，在各獨立案例選不同有效 UUID，憑證摘要為各 32 位元組，依各原驗證身分使用。HTTP 身分各自獨立高熵 Bearer；新操作各採不同 UUID，重送完整沿用 Bearer、目標、ID 及 body。房碼及伺服器分配的 ID 一律引用首份回應，Store 自行傳入的房碼 STOR01 與 ID 只用於其公開簽章。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 小明紅席、房碼 STOR01 | 以 DB-01 的公開 registerRoom 建立。資料 ID 固定依環境「識別」，時間 T | US1 DB-01 之後 |
| Store 雙席 | 小明紅席、小華黃席 | Store 單席上由小華用 STOR01、暱稱小華、自己的摘要和新 ID 執行 joinRoom | US1 DB-02 之後 |
| Store 空盤 | Store 雙席均準備、先手小明 | 依 DB-03 各呼叫 ready 一次 | US1 DB-03 之後 |
| Store 一手 | 第 1 欄底小明紅棋，輪小華 | Store 空盤由小明用 play 送原局第 1 手第 1 欄、新 ID、時間 T | US1 DB-04 之後 |
| HTTP 雙席 | 小明與小華兩個原席 | 依 BE-01 建房及加入，保留 Bearer、房碼、房與兩席 ID、加入 ID | US1 BE-01 之後 |
| HTTP 空盤 | 小明先手的 42 空格盤 | HTTP 雙席以原身分各送 ready，時間 T，固定首手來源為小明 | US1 BE-05 之後 |
| HTTP 一手 | 第 1 欄底小明棋、輪小華 | HTTP 空盤依 BE-08 送第 1 手第 1 欄；最後在線 T | US1 BE-08 之後 |
| HTTP 滿欄 | 第 3 欄 6 顆，輪先手 | HTTP 空盤輪流以欄序 3,3,3,3,3,3，每手新 ID，原 gameId，手數 1～6 | US1 BE-08 之後 |
| HTTP 直勝 | 小明 7 手直勝 | HTTP 空盤輪流落欄 1,2,1,2,1,2,1，每次新 ID、原 gameId 和順序手數；以唯讀 savedGame 核對結果 | US1 BE-14 之後 |
| 雙頁空盤 | 兩個 Chromium 獨立頁面、小明先手 | 依 FE-01 前三步在 UI 建房、加入及各準備一次 | US1 FE-01 之後 |
| Store 門檻局 | A 小明最後在線 T，B 小華最後在線 T+28 秒 | 由 Store 空盤在 T 建立第 1 手第 1 欄，若要輪 A，T 再由 B 落第 2 手第 2 欄。B 用原摘要，於 T+4、8、12、16、20、24、28 秒 sync；A 保持隔離。B 每次可續期，即便棋局暫停 | US2 DB-05 之後 |
| HTTP 門檻局 | A 小明最後在線 T，B 小華最後在線 T+28 秒 | 用 HTTP 一手；若要輪 A，B 在 T 落第 2 手第 2 欄。B 用原 Bearer 於 T+4、8、12、16、20、24、28 秒送 sync；停 A 同步。門檻前保存輪次、原步與在線時間 | US2 BE-17 之後 |
| HTTP 雙訊息 | 原對局一手，兩條房內訊息 | 由 HTTP 一手按 BE-26 的兩個 POST 以原席傳 你好、開始吧，保留回應收據 | US3 BE-26 之後 |

### 終局欄序

每列獨立從空盤起，保留每手回合攝錄。先手、小明由空盤 firstMemberId 確定。

| 情境 | 欄序 | 結果 | 勝方 |
| --- | --- | --- | --- |
| 橫連四 | 1, 7, 2, 7, 3, 7, 4 | connect_four | 先手 |
| 直連四 | 1, 2, 1, 2, 1, 2, 1 | connect_four | 先手 |
| 左上斜 | 3, 3, 4, 4, 7, 3, 3, 2, 7, 3, 1, 5, 5, 5, 2, 5, 2, 3, 6, 6, 4 | connect_four | 先手 |
| 第 42 手連四 | 5, 6, 4, 3, 2, 4, 7, 5, 2, 7, 3, 4, 5, 3, 3, 3, 3, 1, 1, 5, 1, 7, 5, 4, 7, 5, 1, 2, 6, 1, 1, 7, 7, 6, 4, 4, 2, 6, 2, 6, 2, 6 | connect_four | 後手 |
| 右上斜 | 4, 5, 1, 1, 6, 2, 4, 5, 1, 5, 6, 2, 5, 6, 7, 2, 2, 7, 3, 3, 6, 3, 1, 7, 6, 5, 2, 3, 4, 5, 6, 2, 7, 7, 3, 4 | connect_four | 後手 |
| 滿盤和局 | 1, 4, 5, 2, 1, 7, 7, 5, 1, 1, 7, 3, 3, 7, 3, 1, 1, 5, 4, 3, 3, 7, 7, 3, 6, 5, 5, 4, 6, 5, 4, 4, 4, 2, 6, 6, 2, 2, 6, 6, 2, 2 | draw | null |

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

- 「等於／同／仍」指按公開欄位或畫面內容逐項等值；棋盤按列欄位置，ID 用原回應或已指定輸入，時間用 UTC 微秒。
- 「恰／只有」指數量與內容均符合，席位不看陣列順序，棋步與訊息依手數或序號比較；「不含」掃描完整回應；「原樣」比較 Unicode 碼位與次序。
- 「≤」含門檻。HTTP 狀態與錯誤 code 精確比對，沒有指定訊息文案時以來源的行為與語義斷言。畫面禁用同時核對控制無法提交。反例中首讀指目標命令返回後、任何其他可改寫請求前的首次公開唯讀。

### US1 與朋友從建房玩到終局

#### DB-01 房與席位一併保存

- **類型**： TDD Slice
- **介面／seam**： D1／OnlineRoomStore.registerRoom、members
- **意圖**： 防止建房收據所指的原席位沒有保存
- **前置條件**： 環境「獨立資料庫」與「時間」
- **輸入**： 以小明、紅席的建房預設值呼叫 `registerRoom`，同一組憑證摘要、請求摘要與操作 ID 再呼叫一次
- **觀測通道**： 兩次 Admission 及 `members(roomId)`
- **預期輸出**： 兩次 Admission 同房、同原席與同收據，成員只有小明，且時間為 T
- **必須不變**： 無，起始無房
- **預期 Red**： 回原 Admission 卻讀不到小明，或重送得到不同房
- **需求依據**： FR-001、FR-015、FR-016

#### DB-02 唯一空席的競爭

- **類型**： TDD Slice
- **介面／seam**： D1／OnlineRoomStore.joinRoom、members
- **意圖**： 防止兩個正式加入同時取得同一空席
- **前置條件**： Fixture「Store 單席」
- **輸入**： 小華與小美各以獨立席位、摘要及操作 ID，對原房碼並送 `joinRoom`，勝者以完全相同參數再送
- **觀測通道**： Admission、勝者重送收據與 `members(roomId)`
- **預期輸出**： 恰一交易成功，重送原席與原收據，房內恰有兩個相異有效席位
- **必須不變**： 小明原 ID、暱稱與席色不變
- **預期 Red**： 兩個不同加入得到成功收據或勝者重送添加席位
- **需求依據**： FR-002、FR-016、US1-2

#### DB-03 雙準備只保存一局

- **類型**： TDD Slice
- **介面／seam**： D1、D2／OnlineRoomStore.ready、savedGame
- **意圖**： 防止第二次準備重建已存在棋局
- **前置條件**： Fixture「Store 雙席」
- **輸入**： 以小明摘要及新 ID 先 `ready`，再以小華摘要及新 ID `ready`，重送小華請求並以小明新 ID 再準備；先手來源固定小明
- **觀測通道**： 每次交易結果、各次 `savedGame(roomId)`
- **預期輸出**： 第一席後無棋局；雙席後只有原棋局 ID、先手小明、0 棋步，重送仍原收據
- **必須不變**： 雙席 ID 與席色不變
- **預期 Red**： 第三次準備後存成不同棋局 ID
- **需求依據**： FR-003、FR-016、US1-3

#### DB-04 同手並送只保存一手

- **類型**： TDD Slice
- **介面／seam**： D2／OnlineRoomStore.play、moves、savedGame
- **意圖**： 防止重送同手多寫棋步
- **前置條件**： Fixture「Store 空盤」
- **輸入**： 小明以同摘要、同 ID 並送 `play` 兩次，原棋局第 1 手第 1 欄、時間 T
- **觀測通道**： 兩份操作收據、`moves(gameId)` 和 `savedGame(roomId)` 首讀
- **預期輸出**： 兩份同原收據，唯一棋步第 1 手第 1 欄；快照第 1 欄底列紅棋，手數 1，輪小華
- **必須不變**： 原棋局及先手不變
- **預期 Red**： 收據成功但首次唯讀有多一手或回合沒換
- **需求依據**： FR-004、FR-005、FR-016、SC-003

#### BE-01 房碼連起兩位訪客

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**： 防止朋友用有效房碼加入另一房
- **前置條件**： 環境「HTTP」與「時間」
- **輸入**： 小明建房 操作識別 `operationId` 為新 ID，`nickname` 為小明，小華加入 操作識別 `operationId` 為新 ID，`nickname` 為小華、`code` 為建房回傳房碼
- **觀測通道**： 兩個命令回應
- **預期輸出**： 兩個 201、原房 ID 與房碼一致、兩個席位 ID 和席色不同
- **必須不變**： 原房 ID、房碼、小明席位不變
- **預期 Red**： 加入成功但不同房 ID
- **需求依據**： FR-001、US1-1

#### BE-02 第三位不得加入等候滿房

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止第三人占用等候滿房
- **前置條件**： Fixture「HTTP 雙席」
- **輸入**： 獨立頁面的小美以自己的 Bearer加入 操作識別 `operationId` 為新 ID，`nickname` 為小美、`code` 為原房碼
- **觀測通道**： 加入回應與 `OnlineRoomStore.members(roomId)`
- **預期輸出**： 409 `ROOM_FULL`
- **必須不變**： 房內恰原兩席，暱稱、準備值不變
- **預期 Red**： 第三人成功加入或替換原席
- **需求依據**： FR-002、US1-2

#### BE-03 同操作重送沿用收據

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止遺失加入回應後重試新增席位
- **前置條件**： Fixture「HTTP 雙席」；保留小華原加入請求及收據
- **輸入**： 小華原 Bearer 重送完全相同的入房 body
- **觀測通道**： 兩份回應與 `OnlineRoomStore.members(roomId)`
- **預期輸出**： 重送仍 201，`receipt` 等於首份
- **必須不變**： 同房恰原兩席
- **預期 Red**： 重送回不同收據或回房滿
- **需求依據**： FR-016

#### BE-04 同一識別不得更換輸入

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/join`
- **意圖**： 防止改資料的重送被當成原命令接受
- **前置條件**： Fixture「HTTP 雙席」
- **輸入**： 小華沿用第一次加入 `operationId` 和房碼，將 `nickname` 改為小華二號
- **觀測通道**： 回應與 `OnlineRoomStore.members(roomId)`
- **預期輸出**： 409 `OPERATION_CONFLICT`
- **必須不變**： 兩席、原暱稱及準備值不變
- **預期 Red**： 回原成功或保存新暱稱
- **需求依據**： FR-016

#### BE-05 第二席準備才可開局

- **類型**： TDD Slice
- **介面／seam**： B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**： 防止單方先開局
- **前置條件**： Fixture「HTTP 雙席」
- **輸入**： 小明與小華依次各送一次 操作識別 `operationId` 為新 ID；小華原請求重送
- **觀測通道**： 三份回應及 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**： 第一份 `room.game` 為 null；第二份有唯一 42 空格、0 手與先手；重送同收據和棋局 ID
- **必須不變**： 房與兩席 ID 不變
- **預期 Red**： 第一份有棋局或重送開新局
- **需求依據**： FR-003、FR-016、US1-3

#### BE-06 離開等候房釋位並清準備

- **類型**： TDD Slice
- **介面／seam**： B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**： 防止補位者沿用離開者的準備
- **前置條件**： Fixture「HTTP 雙席」；小明先準備，小華未準備
- **輸入**： 小華送 操作識別 `operationId` 為新 ID；小美以原房碼、暱稱小美和新 ID 加入
- **觀測通道**： 離房與加入回應、唯讀 `members(roomId)`
- **預期輸出**： 離開 200；小美加入 201 取得釋出席色、與小華不同的 ID，兩席 ready 都是 false
- **必須不變**： 小明席位與房碼不變
- **預期 Red**： 補位被拒或小明仍 ready
- **需求依據**： FR-007、US1-7

#### BE-07 空房舊碼永久失效

- **類型**： TDD Slice
- **介面／seam**： B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**： 防止最後一位離開後舊房碼仍可加入
- **前置條件**： 環境「HTTP」與「時間」；小明用 BE-01 建房操作建立無第二人的房
- **輸入**： 小明送 操作識別 `operationId` 為新 ID，小美以原房碼及新 ID 加入
- **觀測通道**： 離開和加入回應
- **預期輸出**： 離開 200；加入 404 `ROOM_NOT_FOUND`
- **必須不變**： 無，關房是本操作目的
- **預期 Red**： 小美能用原碼開啟舊房
- **需求依據**： FR-002、FR-007、US1-2、US1-7

#### BE-08 合法落子回合一致

- **類型**： TDD Slice
- **介面／seam**： B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止兩位玩家讀到不同的已確認回合
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 先手送原 `gameId`、`turnNumber: 1`、`columnNumber: 1` 及新 ID，雙方各以原身分同步
- **觀測通道**： 落子與兩份同步回應、唯讀棋步
- **預期輸出**： 200，兩份 `game` 同棋局、第 1 欄底列有先手色、`moveCount: 1`、`currentMemberId` 為後手且 `turnNumber: 2`
- **必須不變**： 其餘 41 格為空
- **預期 Red**： 其中一頁讀到 0 手或仍輪先手
- **需求依據**： FR-004、FR-005、US1-4

#### BE-09 錯輪拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止非當前玩家新增棋步
- **前置條件**： Fixture「HTTP 一手」；時間固定，沒有到期
- **輸入**： 先手送第 2 手第 2 欄，原棋局 ID、新操作 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面
- **預期輸出**： 409 `WRONG_TURN`
- **必須不變**： 首次讀到的棋局 ID、棋步序列、手數、結果與勝方等於操作前
- **預期 Red**： 先手的第二顆入盤
- **需求依據**： FR-005、US1-5

#### BE-10 過時手數拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止重送成新操作的舊手數覆寫棋步
- **前置條件**： Fixture「HTTP 一手」；時間固定，沒有到期
- **輸入**： 後手送第 1 手第 2 欄，原棋局 ID、新操作 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面
- **預期輸出**： 409 `STALE_TURN`
- **必須不變**： 首次讀到的棋局 ID、棋步序列、手數、結果與勝方等於操作前
- **預期 Red**： 第 1 手被覆蓋
- **需求依據**： FR-005、US1-5

#### BE-11 欄界外拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止欄界外的輸入仍產生棋步
- **前置條件**： Fixture「HTTP 空盤」；時間固定，沒有到期
- **輸入**： 先手各以獨立局送第 1 手第 0 或 8 欄，原棋局 ID、新操作 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面
- **預期輸出**： 400 `INVALID_COLUMN`
- **必須不變**： 首次讀到的棋局 ID、棋步序列、手數、結果與勝方等於操作前
- **預期 Red**： 任一欄外請求增加 1 手
- **需求依據**： FR-005、US1-5

#### BE-12 滿欄拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止滿欄上方再落一顆棋
- **前置條件**： Fixture「HTTP 滿欄」；時間固定，沒有到期
- **輸入**： 先手送第 7 手第 3 欄，原棋局 ID、新操作 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面
- **預期輸出**： 409 `COLUMN_FULL`
- **必須不變**： 首次讀到的棋局 ID、棋步序列、手數、結果與勝方等於操作前
- **預期 Red**： 第 7 手保存至第 3 欄
- **需求依據**： FR-005、US1-5

#### BE-13 合法落子重送仍為原棋步

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.moves
- **意圖**： 防止兩份相同的落子各生效一次
- **前置條件**： Fixture「HTTP 空盤」
- **輸入**： 先手並送完全相同操作 ID、第 1 手第 1 欄和原棋局 ID
- **觀測通道**： 兩份回應與 `moves(gameId)` 首讀
- **預期輸出**： 兩個 200 同收據、只保存第 1 手第 1 欄、快照輪後手
- **必須不變**： 其餘 41 格為空
- **預期 Red**： 棋步兩筆或仍輪先手
- **需求依據**： FR-004、FR-016、SC-003

#### BE-14 全方向與滿盤終局

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止依棋形錯判終局
- **前置條件**： Fixture「HTTP 空盤」；下方「終局欄序」每組重置
- **輸入**： 依表中欄順序，先手起輪流用新 ID、原棋局 ID及遞增手數落至最後一手
- **觀測通道**： 每手回應和最後一次唯讀 `savedGame(roomId)`
- **預期輸出**： 末手前為 in_progress；末手結果及勝者等於「終局欄序」，狀態 finished、當前玩家與下一手為 null
- **必須不變**： 已確認棋子位置不變
- **預期 Red**： 第 42 手連四被判 draw，或合法斜線後還能下
- **需求依據**： FR-006、US1-6

#### BE-15 已終局拒絕

- **類型**： TDD Slice
- **介面／seam**： B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame
- **意圖**： 防止終局後額外出現棋步
- **前置條件**： Fixture「HTTP 直勝」；時間固定，沒有到期
- **輸入**： 後手送第 8 手第 2 欄，原棋局 ID、新操作 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面
- **預期輸出**： 409 `GAME_FINISHED`
- **必須不變**： 首次讀到的棋局 ID、棋步序列、手數、結果與勝方等於操作前
- **預期 Red**： 第 8 手入盤或勝方改變
- **需求依據**： FR-005、US1-5、FR-006

#### RC-01 較晚的競爭落子不能再生效

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.moves
- **意圖**：防止同一輪的兩個不同請求各成功一次
- **前置條件**：Fixture「HTTP 空盤」，時間固定 T。
- **輸入**：小明並送原棋局、第 1 手、兩個相異操作 ID；一份第 1 欄，一份第 2 欄。
- **觀測通道**：兩個 HTTP 回應，立即唯讀 `moves(gameId)`。
- **預期輸出**：恰一份 200；另一份 409，錯誤屬於過時手數或錯輪。持久棋步恰一筆，對應成功收據的欄位，且快照已輪小華。
- **必須不變**：原棋局、原兩席及先手。
- **預期 Red**：有兩個成功收據，或首次唯讀有兩手。
- **需求依據**：FR-005、FR-016

#### RC-02 房外 Bearer 無權操作原席

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外 Bearer 冒用已分配的席位
- **前置條件**：Fixture「HTTP 雙席」用於準備，Fixture「HTTP 一手」用於落子、離房與同步，每個操作獨立新房，時間固定 T。
- **輸入**：小美使用自己的有效 Bearer 與原 roomId，準備或離房送新操作 ID；落子送原 gameId、turnNumber 2、columnNumber 2、新操作 ID；同步僅原 roomId。
- **觀測通道**：HTTP 回應與 OnlineRoomStore.members、savedGame 的首次唯讀。
- **預期輸出**：各得 403 `ROOM_FORBIDDEN`，沒有房間快照、座位識別或棋局內容。
- **必須不變**：原房之兩席、準備、在線時間與棋局均保留。
- **預期 Red**：任一命令以房外身分回成功或洩漏房間快照。
- **需求依據**：FR-011、FR-016

#### FE-01 兩頁從建房到七手直勝

- **類型**： Acceptance Journey
- **介面／seam**： F1、F2／模式選單、入房表單、準備與棋盤
- **意圖**： 防止兩頁無法完成同一場線上棋局
- **前置條件**： 環境「雙頁」
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱小明後點「建立房間」。
  2. 小華在另一頁選「線上雙人」，輸入暱稱小華與小明頁房碼後點「加入房間」。
  3. 小明、小華依次點「準備」。
  4. 由畫面所示先手起，雙方輪流選第 1、2、1、2、1、2、1 欄，每次等該手確定。
- **觀測通道**： 兩頁的房碼、座位、棋盤、已確認手數、回合文字及結果
- **預期輸出**：
  1. 小明頁顯示原房碼及一席。
  2. 兩頁顯示相同房碼和相同兩名玩家，各為自己的座位。
  3. 兩頁 42 格皆空，且恰一頁顯示「輪到你了」。
  4. 兩頁棋步逐手一致，1 欄底起四子為先手，2 欄底起三子為後手，7 手後兩頁皆顯示先手暱稱獲勝且各欄停用。
- **必須不變**： 開局後房碼與座位維持
- **預期 Red**： 兩頁勝方不同或終局可再落
- **需求依據**： FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 較新盤面保留

- **類型**： TDD Slice
- **介面／seam**： F2／雙頁房內棋盤及同步回應
- **意圖**： 防止晚到舊回應回退畫面
- **前置條件**： Fixture「雙頁空盤」；小華為後手
- **輸入**： 保留小華頁第 1 手前已由伺服器產生的同步回應；小明按第 1 欄；小華先收到較新狀態並可落子，再放行同房舊回應，控制其他回應直到首次讀完畫面
- **觀測通道**： 小華頁棋盤、手數和欄位可用性；實際交付的兩份同步回應
- **預期輸出**： 舊回應交付後仍有第 1 欄底紅棋、1 手及「輪到你了」
- **必須不變**： 其餘 41 格空白
- **預期 Red**： 舊回應使小華畫面變 0 手
- **需求依據**： FR-004、US1-4

#### FE-03 保留兩種既有模式

- **類型**： TDD Slice
- **介面／seam**： F1／模式選單
- **意圖**： 防止既有對戰入口無法正常走棋
- **前置條件**： 環境「雙頁」
- **輸入**： 分別選「同機雙人」及「人機對戰」，在各新盤選第 1 欄；同機第二席選第 2 欄
- **觀測通道**： 模式頁、棋盤、回合及可用欄
- **預期輸出**： 同機紅黃輪替後兩選定欄底各一棋；人機顯示電腦席，電腦走棋期間禁輸入，走完後盤有玩家棋與一顆對手棋
- **必須不變**： 其餘未落棋格空白
- **預期 Red**： 同機或人機模式無法落第一手
- **需求依據**： FR-017、US1-8

#### FE-04 線上棋盤外觀

- **類型**： TDD Slice
- **介面／seam**： F1、F2／線上房及棋盤
- **意圖**： 防止線上盤面套錯視覺配置
- **前置條件**： Fixture「雙頁空盤」；先手與後手在第 1、2 欄各落一顆
- **輸入**： 檢視線上房與棋盤
- **觀測通道**： 頁面呈現及計算樣式
- **預期輸出**： 深藍 #0B1630、紅 #F76472、黃 #FFD15C，採 UI §2 的系統 sans-serif 字體列表，欄按鈕可聚焦
- **必須不變**： 房碼和兩席暱稱不變
- **預期 Red**： 棋子兩色相同或背景非指定深藍
- **需求依據**： FR-018、US1-8

#### FE-05 對手兩秒內看到落子

- **類型**： TDD Slice
- **介面／seam**： F2、B3／雙頁棋盤、同步與落子回應
- **意圖**： 防止對手確認後逾兩秒仍顯示舊回合
- **前置條件**： Fixture「雙頁空盤」；環境「即時量測」
- **輸入**： 小明在第 1 欄落第 1 手，從落子確認成功到小華頁同時顯示第 1 欄底棋、1 手和「輪到你了」計時
- **觀測通道**： 同一單調時間來源記錄兩端時點與小華頁狀態
- **預期輸出**： 時間差 ≤ 2000 ms
- **必須不變**： 觀測期間無第二手，其他 41 格為空
- **預期 Red**： 2100 ms 才同時顯示棋步與回合
- **需求依據**： FR-004、NFR-001、SC-002

#### FE-06 入房拒絕原因可見

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人入房表單
- **意圖**：防止訪客看不到加入被拒絕的原因
- **前置條件**：環境「雙頁」；分別以 BE-02、BE-07 建立一個等候滿房和已關空房。
- **輸入**：小美各從獨立頁面點「線上雙人」，填暱稱小美和該房碼，按「加入房間」。
- **觀測通道**：小美頁面之表單回饋、等候滿房兩原頁之座位。
- **預期輸出**：等候滿房顯示「房間已滿」；已關房碼顯示「找不到房間，或房碼已失效」。
- **必須不變**：等候滿房兩原席未被替換。
- **預期 Red**：無效碼與房滿都只顯示載入中。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

### US2 離線後在期限內續局

#### DB-05 同步才續期

- **類型**： TDD Slice
- **介面／seam**： D3／OnlineRoomStore.sync、play、members
- **意圖**： 防止非同步落子更新最後在線
- **前置條件**： Fixture「Store 空盤」；小明、小華最後在線均為 T
- **輸入**： T+4 秒小明以原摘要送第 1 手第 1 欄；立刻唯讀兩席時間；同一時點小華以原摘要 `sync`
- **觀測通道**： 操作結果及各次 `members(roomId)`
- **預期輸出**： 小明合法落子後兩席仍 T；小華同步後只有小華時間成 T+4 秒
- **必須不變**： 小明最後在線一直為 T
- **預期 Red**： 僅落子後小明時間成 T+4 秒
- **需求依據**： FR-010

#### DB-06 定時事件本身提交裁定

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**： 防止定時評估只計算結果未保存
- **前置條件**： Fixture「Store 一手」；A 小明最後在線 T，B 小華已在 T+26 秒同步並保持在線；從 T+26 前以間隔小於 5 秒同步 B
- **輸入**： 在 T+30 秒執行一次 `assessRooms`，再以 T+31 秒重複；無 HTTP context
- **觀測通道**： 每次返回後立即 `savedGame(roomId)`、`members(roomId)`、`moves(gameId)`
- **預期輸出**： 第一次已保存 timeout，B 勝，第二次完全同一終局
- **必須不變**： 原一手、兩席最後在線不變
- **預期 Red**： 第一次返回後仍 in_progress
- **需求依據**： FR-010、FR-015、FR-016、US2-4

#### DB-07 四秒後可落、五秒時拒絕

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore.play、savedGame
- **意圖**： 防止門檻當刻仍能落子
- **前置條件**： Fixture「Store 一手」；A T 最後在線，B 最後在線 T+4 秒且輪 B；每個門檻全新房
- **輸入**： B 各在 T+4.999999 和 T+5 秒以原摘要及新 ID 送第 2 手第 2 欄
- **觀測通道**： 交易結果與立即 `savedGame(roomId)`
- **預期輸出**： 前房有第 2 手；後房拒絕，只有原一手
- **必須不變**： 後房原棋局、結果 in_progress 與勝方 null 保留
- **預期 Red**： 後房已有第 2 手
- **需求依據**： FR-009、US2-2

#### DB-08 落子交易遇到期先保存裁定（B）

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**： 防止落子拒絕同交易也回滾必要的逾時裁定
- **前置條件**： Fixture「Store 門檻局」；小華在線且輪小華；無 HTTP context
- **輸入**： T+30 秒由該操作者以原摘要、新 ID、原棋局、當前下一手（B 第 2 手，A 第 3 手）、第 3 欄呼叫 `play`
- **觀測通道**： 拒絕結果後立即 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**： 落子拒絕且首次持久化為 timeout、小華勝；任何讀取前均未執行 sync/assessRooms
- **必須不變**： 原棋步、手數及兩席最後在線保持
- **預期 Red**： 命令雖拒絕，第一次唯讀結果仍 in_progress
- **需求依據**： FR-005、FR-010、FR-016、US2-4

#### DB-09 落子交易遇到期先保存裁定（A）

- **類型**： TDD Slice
- **介面／seam**： D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**： 防止落子拒絕同交易也回滾必要的逾時裁定
- **前置條件**： Fixture「Store 門檻局」；小明已過期但當前輪小明；無 HTTP context
- **輸入**： T+30 秒由該操作者以原摘要、新 ID、原棋局、當前下一手（B 第 2 手，A 第 3 手）、第 3 欄呼叫 `play`
- **觀測通道**： 拒絕結果後立即 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**： 落子拒絕且首次持久化為 timeout、小華勝；任何讀取前均未執行 sync/assessRooms
- **必須不變**： 原棋步、手數及兩席最後在線保持
- **預期 Red**： 命令雖拒絕，第一次唯讀結果仍 in_progress
- **需求依據**： FR-005、FR-010、FR-016、US2-4

#### DB-10 離房交易遇到期先保存原裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止離房交易在期限門檻改成認輸裁定
- **前置條件**：Fixture「Store 門檻局」，原局 1 手，B 小華在線；各角色獨立新房，無 HTTP context。
- **輸入**：T+30 秒由 A 小明或 B 小華，用其原身分摘要、新操作 ID、原房 ID 及當時 Clock 呼叫 `leave`。
- **觀測通道**：返回後立即唯讀 `savedGame(roomId)`、`moves(gameId)`、`members(roomId)`，期間沒有同步及排程。
- **預期輸出**：A 遭拒且原席保留，B 可離房。兩房首次唯讀均已保存 timeout、原 B 為勝方。
- **必須不變**：原一手，及仍在房內的原成員最後在線時間。
- **預期 Red**：離房給出正常的成功或拒絕，但首次唯讀是 resignation 或 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### DB-11 同步返回交易未讓到期席續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止先續期才評估同一房的期限
- **前置條件**：Fixture「Store 門檻局」，原局 1 手；無 HTTP context；另以相同房況將 B 最後一次同步定於 T+20 秒，形成仍離線的分房。
- **輸入**：兩房各在 T+30 秒由 A 小明用原摘要和當時 Clock 呼叫 `sync`。
- **觀測通道**：同步結果與立即唯讀 `members(roomId)`、`savedGame(roomId)`。
- **預期輸出**：B 在線房為 timeout、B 勝；B 離線房為 paused、in_progress、勝方 null。兩房 A 最後在線均為 T。
- **必須不變**：原席、原一手和 B 最後在線時間。
- **預期 Red**：A 時間成 T+30 秒，或僅回傳正確終局但保存仍 in_progress。
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-4

#### BE-16 對局離開後結果保持

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/leave`、OnlineRoomStore.savedGame
- **意圖**： 防止對局主動離開未判認輸
- **前置條件**： Fixture「HTTP 一手」；T+1 秒雙方在線
- **輸入**： 小明送 操作識別 `operationId` 為新 ID，再重送同一請求
- **觀測通道**： 首次離房回應及立即唯讀 savedGame，再看重送回應
- **預期輸出**： 200，首次讀到 resignation、小華勝；重送同收據且 `room: null`
- **必須不變**： 原棋步與手數不變
- **預期 Red**： 對手結果仍在進行或重送改勝方
- **需求依據**： FR-008、FR-016、US2-1

#### BE-17 暫離中拒絕當前玩家

- **類型**： TDD Slice
- **介面／seam**： B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**： 防止暫停仍接受在線者落子
- **前置條件**： Fixture「HTTP 一手」；小明停在 T、小華 T+4 秒同步，現時 T+5 秒
- **輸入**： 小華送原棋局、第 2 手第 2 欄、新 ID；先讀保存局面，再同步小華
- **觀測通道**： 落子回應、`savedGame(roomId)` 首讀及同步回應
- **預期輸出**： 409 `GAME_PAUSED`；同步時 `status: paused`
- **必須不變**： 原一手不變，結果仍 in_progress
- **預期 Red**： 落子增加第 2 手
- **需求依據**： FR-009、US2-2

#### BE-18 落子命令跨到期門檻（B）

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame、members
- **意圖**： 防止到期當刻落子改變棋局
- **前置條件**： Fixture「HTTP 門檻局」；輪到該操作者
- **輸入**： T+30 秒由 B 送原棋局、第 2 手第 3 欄、新 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間
- **預期輸出**： 409 `GAME_FINISHED`；首讀結果 timeout、小華勝
- **必須不變**： 原棋步及兩席最後在線不變
- **預期 Red**： 多一棋或仍 in_progress
- **需求依據**： FR-005、FR-010、FR-016、US2-4

#### BE-19 落子命令跨到期門檻（A）

- **類型**： TDD Slice
- **介面／seam**： B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、OnlineRoomStore.savedGame、members
- **意圖**： 防止到期當刻落子改變棋局
- **前置條件**： Fixture「HTTP 門檻局」；輪到該操作者
- **輸入**： T+30 秒由 A 送原棋局、第 3 手第 3 欄、新 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間
- **預期輸出**： 403 `RECONNECT_EXPIRED`；首讀結果 timeout、小華勝
- **必須不變**： 原棋步及兩席最後在線不變
- **預期 Red**： 多一棋或仍 in_progress
- **需求依據**： FR-005、FR-010、FR-016、US2-4

#### BE-20 離房命令跨到期門檻（A）

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、OnlineRoomStore.savedGame、members
- **意圖**： 防止先離房而蓋掉應有的逾時裁定
- **前置條件**： Fixture「HTTP 門檻局」；原局有 1 手
- **輸入**： T+30 秒由 A 送 操作識別 `operationId` 為新 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間
- **預期輸出**： 403 `RECONNECT_EXPIRED` 且原席未離開；首讀已保存 timeout、小華勝
- **必須不變**： 原一手保持，仍存在的席位最後在線不變
- **預期 Red**： 首讀 resignation 或仍 in_progress
- **需求依據**： FR-008、FR-010、FR-016、US2-4

#### BE-21 離房命令跨到期門檻（B）

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、OnlineRoomStore.savedGame、members
- **意圖**： 防止先離房而蓋掉應有的逾時裁定
- **前置條件**： Fixture「HTTP 門檻局」；原局有 1 手
- **輸入**： T+30 秒由 B 送 操作識別 `operationId` 為新 ID
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間
- **預期輸出**： 200，B 離開，原終局的勝方仍是 B；首讀已保存 timeout、小華勝
- **必須不變**： 原一手保持，仍存在的席位最後在線不變
- **預期 Red**： 首讀 resignation 或仍 in_progress
- **需求依據**： FR-008、FR-010、FR-016、US2-4

#### BE-22 到期返回無法續期

- **類型**： TDD Slice
- **介面／seam**： B3、D3／`POST /api/online/rooms/{roomId}/sync`、OnlineRoomStore.members
- **意圖**： 防止過期憑證仍重設期限
- **前置條件**： Fixture「HTTP 一手」；小明最後在線 T，小華最後在線 T+20 秒（此前每次間隔小於 5 秒維持）；現時 T+30 秒
- **輸入**： 先由小明用原 Bearer 同步，唯讀後於 T+30.000001 秒由小華原 Bearer 同步
- **觀測通道**： 兩份回應；各次 `members(roomId)`、`savedGame(roomId)` 首讀
- **預期輸出**： 小明 200 paused、expired、canAct false，仍為 T；小華隨後 200 finished，timeout 且自己獲勝；只小華最後在線可更新
- **必須不變**： 同盤同手數、原席位不變
- **預期 Red**： 小明續期或小華返回後未獲勝
- **需求依據**： FR-009、FR-010、FR-011、US2-4

#### BE-23 雙逾期作廢

- **類型**： TDD Slice
- **介面／seam**： B3、D2／`POST /api/online/rooms/{roomId}/sync`、OnlineRoomStore.savedGame
- **意圖**： 防止雙方過期仍產生勝者
- **前置條件**： Fixture「HTTP 一手」；A 小明最後在線 T，B 小華在 T+1 秒同步一次，其後均不操作
- **輸入**： 在 T+30 秒 A 同步；T+31 秒 A 再同步；T+32 秒 B 用原身分同步
- **觀測通道**： 每次原房快照，T+31 秒回應後首次 `savedGame(roomId)`
- **預期輸出**： 先 paused，次 finished、void 且 winnerMemberId null；B 讀到相同作廢
- **必須不變**： 原棋步、原席及最後在線保持
- **預期 Red**： T+31 秒仍等待或錯給勝者
- **需求依據**： FR-010、FR-016、US2-4

#### BE-24 期限內重啟找回原盤

- **類型**： TDD Slice
- **介面／seam**： B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、OnlineRoomStore.savedGame
- **意圖**： 防止服務重啟丟失已確認的原遊戲
- **前置條件**： Fixture「HTTP 一手」；小明最後在線 T，保持小華每 4 秒同步至 T+28 秒
- **輸入**： 保留同一 MySQL，停啟 HTTP 服務；T+29.999999 秒用小明原 Bearer 同步；小美另用房碼及自己身分加入
- **觀測通道**： 重啟前後 savedGame 與原身分同步回應、加入回應
- **預期輸出**： 小明 200、原 room ID 與原 youMemberId、playing、同一棋局、盤與下一手；小美 409 `ROOM_UNAVAILABLE`
- **必須不變**： 原一手、先手與輪小華不變
- **預期 Red**： 重啟後新棋局、手數歸零或小美取得原席
- **需求依據**： FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-25 到期前回來恢復資格

- **類型**： TDD Slice
- **介面／seam**： B3、D3／`POST /api/online/rooms/{roomId}/sync`、OnlineRoomStore.members
- **意圖**： 防止 30 秒前一微秒被提前視為過期
- **前置條件**： Fixture「HTTP 門檻局」；原有一手
- **輸入**： 小明在 T+29.999999 秒用原身分同步
- **觀測通道**： 同步回應與 `members(roomId)` 首讀
- **預期輸出**： 200，playing、canAct true、原席 online、最後在線為請求時點
- **必須不變**： 盤、手數及輪次不變
- **預期 Red**： 提前 timeout 或最後在線仍 T
- **需求依據**： FR-009、FR-010、FR-011、US2-3

#### FE-07 一手後斷線、返回與逾時

- **類型**： Acceptance Journey
- **介面／seam**： F2、F3／雙頁棋盤及原分頁續局
- **意圖**： 防止已確認棋局在斷線與返回後不可用
- **前置條件**： Fixture「雙頁空盤」；以下各分支用獨立新房，保持小華在線
- **輸入**：
  1. 小明在第 1 欄落第 1 手，等兩頁都顯示 1 手。
  2. 隔離小明的連線，從其最後在線推進 5 秒。
  3. 在第一間房 30 秒前恢復小明連線並重整原頁。
  4. 另一間房重做步驟 1、2，保持小華在線，小明滿 30 秒後始重整。
- **觀測通道**： 兩頁的原席、棋盤、手數、回合、等待與終局
- **預期輸出**：
  1. 同盤第 1 欄底紅棋、輪小華。
  2. 小華看到「等待重連」，各欄鎖住。
  3. 小明回原座位，雙方看到同一手和原回合；只有小華能落子。
  4. 兩頁顯示小華獲勝及重連逾時，盤鎖住，小明重整未改判。
- **必須不變**： 兩分支始終保留原已確認棋盤
- **預期 Red**： 返回新空盤、錯誤換手或逾時後恢復
- **需求依據**： FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-08 離開確認及對手見認輸

- **類型**： TDD Slice
- **介面／seam**： F3／離開房間
- **意圖**： 防止主動離開後對手看不到認輸
- **前置條件**： Fixture「雙頁空盤」；小明第 1 欄先下一手
- **輸入**： 小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**： 小華頁面結果及各欄
- **預期輸出**： 顯示「小華獲勝。小明已認輸」，全部欄停用
- **必須不變**： 小華頁原一手保留
- **預期 Red**： 小華仍見一般回合提示或可落子
- **需求依據**： FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-26 房內合法純文字排序

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止已接受的訊息順序或作者與提交不同
- **前置條件**： Fixture「HTTP 一手」
- **輸入**： 小明送 `messageText: 你好`，小華再送 `messageText: 開始吧`，操作 ID 各新
- **觀測通道**： 兩份收據、雙方 GET，及訊後 `savedGame(roomId)`
- **預期輸出**： 兩個 200，雙方訊息依序為 (1,小明,你好)、(2,小華,開始吧)，發訊者等於席位原 ID
- **必須不變**： 原一手、輪次所依棋步、結果不變
- **預期 Red**： 雙方讀出不同次序或棋步變多
- **需求依據**： FR-012、FR-015、SC-005、US3-1

#### BE-27 房外讀取看不到訊息

- **類型**： TDD Slice
- **介面／seam**： B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止房外訪客讀到聊天室
- **前置條件**： Fixture「HTTP 雙訊息」
- **輸入**： 獨立頁面的小美以自己的 Bearer以該房 ID 發 GET
- **觀測通道**： GET 回應與原成員 GET
- **預期輸出**： 小美 403 `ROOM_FORBIDDEN`，整份回應不含任一訊息
- **必須不變**： 原成員仍見同兩筆
- **預期 Red**： 房外回應含 你好
- **需求依據**： FR-013、SC-005、US3-2

#### BE-28 房外寫入遭拒絕

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止知道房碼即可送訊息
- **前置條件**： Fixture「HTTP 雙訊息」
- **輸入**： 獨立頁面的小美以自己的 Bearer用原房 ID 送 操作識別 `operationId` 為新 ID，`messageText: 我來了`
- **觀測通道**： POST 及成員 GET
- **預期輸出**： 403 `ROOM_FORBIDDEN`
- **必須不變**： 原訊息逐項同序
- **預期 Red**： 列表出現 我來了
- **需求依據**： FR-013、FR-016、US3-2

#### BE-29 拒絕純空白

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止純空白進入聊天記錄
- **前置條件**： Fixture「HTTP 雙訊息」
- **輸入**： 小明送 操作識別 `operationId` 為新 ID，`messageText: "  "`
- **觀測通道**： POST 和成員 GET
- **預期輸出**： 400 `MESSAGE_BLANK`
- **必須不變**： 原訊息逐項同序
- **預期 Red**： 列表多一則空白
- **需求依據**： FR-013、US3-2

#### BE-30 Unicode 碼位界線

- **類型**： TDD Slice
- **介面／seam**： B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止聊天字數以編碼單位錯算
- **前置條件**： Fixture「HTTP 雙訊息」；每筆輸入用新房
- **輸入**： 小明以新 ID 送由 1、99、100、101 個「😀」組成的四種字串
- **觀測通道**： POST、收據和成員 GET
- **預期輸出**： 前 3 組 200，逐字原樣保存為第 3 則；101 碼位時 400 `MESSAGE_TOO_LONG`
- **必須不變**： 所有組別的既有 2 筆逐項同序
- **預期 Red**： 100 碼位被拒或 101 碼位被保存
- **需求依據**： FR-012、FR-013、US3-2

#### BE-31 聊天重送保存一份

- **類型**： TDD Slice
- **介面／seam**： B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止同一操作重送重複寫入
- **前置條件**： Fixture「HTTP 雙訊息」
- **輸入**： 小明同一新 ID 及 `messageText: 又見面` 並送兩次
- **觀測通道**： 兩份收據、成員 GET
- **預期輸出**： 兩次 200 相同收據，只添序號 3 的原訊息
- **必須不變**： 原兩筆逐項同序
- **預期 Red**： 多出序號 4 的相同文字
- **需求依據**： FR-016

#### BE-32 聊天遇到期門檻（A）

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、OnlineRoomStore.savedGame、members
- **意圖**： 防止聊天命令跳過應保存的逾時裁定
- **前置條件**： Fixture「HTTP 門檻局」；原局有 1 手且尚無訊息
- **輸入**： T+30 秒由 A 送 操作識別 `operationId` 為新 ID，`messageText: 還在嗎`
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間，然後由小華 GET
- **預期輸出**： 403 `RECONNECT_EXPIRED`，列表無新訊息；首讀已保存 timeout、小華勝
- **必須不變**： 原棋步與雙席最後在線不變
- **預期 Red**： 訊息請求表面正確，唯讀卻仍 in_progress
- **需求依據**： FR-010、FR-012、FR-016、US2-4

#### BE-33 聊天遇到期門檻（B）

- **類型**： TDD Slice
- **介面／seam**： B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、OnlineRoomStore.savedGame、members
- **意圖**： 防止聊天命令跳過應保存的逾時裁定
- **前置條件**： Fixture「HTTP 門檻局」；原局有 1 手且尚無訊息
- **輸入**： T+30 秒由 B 送 操作識別 `operationId` 為新 ID，`messageText: 還在嗎`
- **觀測通道**： 操作回應後立即以 `OnlineRoomStore.savedGame(roomId)` 唯讀原房，依棋步重建手數、盤面，並以 `OnlineRoomStore.members(roomId)` 唯讀仍在房中的原席位與最後在線時間，然後由小華 GET
- **預期輸出**： 200，新訊息在列表恰一次；首讀已保存 timeout、小華勝
- **必須不變**： 原棋步與雙席最後在線不變
- **預期 Red**： 訊息請求表面正確，唯讀卻仍 in_progress
- **需求依據**： FR-010、FR-012、FR-016、US2-4

#### BE-34 跨重啟還原訊息與終局

- **類型**： TDD Slice
- **介面／seam**： B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**： 防止恢復時原訊息與已確認終局失聯
- **前置條件**： Fixture「HTTP 雙訊息」；小明在 T+1 秒離開認輸
- **輸入**： 保持同一 MySQL，重啟 HTTP 後小華用原憑證同步及 GET
- **觀測通道**： 重啟前後 savedGame、同步及 GET
- **預期輸出**： 同房、同原席位、同一手底列位置、resignation、小華勝；兩則訊息、作者及次序相同
- **必須不變**： 所有已確認房內資料保持
- **預期 Red**： 重啟仍有終局卻只有一則訊息
- **需求依據**： FR-011、FR-015、SC-004、US3-1

#### RC-03 對手已離線時聊天不構成返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、OnlineRoomStore.members、savedGame
- **意圖**：防止仍有資格的離線 B 因送訊息被裁定為已返回
- **前置條件**：Fixture「HTTP 一手」；小明最後在線 T，小華最後在線 T+20 秒（之前每 4 秒同步），無雙頁輪詢。
- **輸入**：T+30 秒小華以原 Bearer 送新操作 ID、`messageText: 還在嗎`；先唯讀，之後同一固定時點小華才送同步。
- **觀測通道**：命令後立即唯讀 members、savedGame，並用訊息 GET 確認已保存，再觀察同步快照。
- **預期輸出**：聊天已保存且 B 最後在線仍 T+20 秒、棋局尚無勝方；直到其同步才可判 timeout 且小華勝。
- **必須不變**：原棋步及小明最後在線不變。
- **預期 Red**：一送訊息就把 B 在線時間寫成 T+30 秒或判 B 獲勝。
- **需求依據**：FR-010、FR-012、US2-4

#### FE-09 兩位原玩家與房外訪客驗證訊息

- **類型**： Acceptance Journey
- **介面／seam**： F3、F4、B4／聊天室、原頁重整及訊息讀取
- **意圖**： 防止同房訊息在重整後遺失或外洩
- **前置條件**： Fixture「雙頁空盤」；小明第 1 欄先下一手；第三頁屬小美
- **輸入**：
  1. 小明輸入 你好 並傳送，小華輸入 開始吧 並傳送。
  2. 重整小華原頁，等待回原座位。
  3. 小美持房碼及房間 ID、以自己的憑證由房外讀該房訊息。
- **觀測通道**： 兩個房內頁的訊息文字、作者與棋盤；第三頁的房外讀取回應
- **預期輸出**：
  1. 兩頁按小明 你好、小華 開始吧 的次序顯示。
  2. 小華恢復原位，雙頁仍顯示同一順序和發訊者。
  3. 房外回應 403，含可理解的錯誤，該房訊息是 0 則。
- **必須不變**： 原一手和小華的回合保留
- **預期 Red**： 重整後排序相反或小美讀到任一則
- **需求依據**： FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-10 標記字樣逐字呈現

- **類型**： TDD Slice
- **介面／seam**： F4／聊天文字
- **意圖**： 防止聊天室把字串解讀為標記
- **前置條件**： Fixture「雙頁空盤」
- **輸入**： 小明輸入 `<b>將軍</b>` 並傳送
- **觀測通道**： 小華的訊息項目文字及該項目的元素結構
- **預期輸出**： 文字逐字為 `<b>將軍</b>`，該字串出現在文字節點
- **必須不變**： 原棋盤與回合保持
- **預期 Red**： 只看到「將軍」且出現 b 元素
- **需求依據**： FR-014、US3-3

#### FE-11 不合規文字有就地提示

- **類型**： TDD Slice
- **介面／seam**： F4／聊天室驗證
- **意圖**： 防止聊天輸入遭拒卻無對應提示
- **前置條件**： Fixture「雙頁空盤」；小明先送 你好
- **輸入**： 分別輸入兩個空格及 101 個「好」後送出
- **觀測通道**： 輸入區下方提示、草稿及訊息清單
- **預期輸出**： 分別顯示「請輸入訊息」「訊息最多 100 字」，草稿保留
- **必須不變**： 原清單仍只一則 你好
- **預期 Red**： 無提示或清單添空白
- **需求依據**： FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機對手可見延遲 ≤ 2 秒 | TDD Slice | FE-05 | 逐次可斷言，規格未定統計比例 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-07、FE-06 |
| FR-003 | US1 | DB-03、BE-05、FE-01 |
| FR-004 | US1 | DB-04、BE-08、BE-13、FE-01、FE-02、FE-05 |
| FR-005 | US1、US2 | DB-04、BE-08、BE-09、BE-10、BE-11、BE-12、BE-15、RC-01、DB-08、DB-09、BE-18、BE-19 |
| FR-006 | US1 | BE-14、BE-15、FE-01 |
| FR-007 | US1 | BE-06、BE-07、FE-06 |
| FR-008 | US2 | DB-10、BE-16、BE-20、BE-21、FE-08 |
| FR-009 | US2 | DB-07、BE-17、BE-22、BE-25、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-08、DB-09、DB-10、DB-11、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、FE-07、BE-32、BE-33、RC-03 |
| FR-011 | US1、US2、US3 | RC-02、DB-11、BE-22、BE-24、BE-25、FE-07、BE-34 |
| FR-012 | US3 | BE-26、BE-30、BE-32、BE-33、RC-03、FE-09 |
| FR-013 | US3 | BE-27、BE-28、BE-29、BE-30、FE-09、FE-11 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-06、DB-11、BE-24、FE-07、BE-26、BE-34、FE-09 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、DB-04、BE-03、BE-04、BE-05、BE-13、RC-01、RC-02、DB-06、DB-08、DB-09、DB-10、DB-11、BE-16、BE-18、BE-19、BE-20、BE-21、BE-23、BE-28、BE-31、BE-32、BE-33 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-04、BE-13 |
| SC-004 | US2、US3 | BE-24、FE-07、BE-34 |
| SC-005 | US3 | BE-26、BE-27、FE-09 |

FR-002、FR-007 另用 FE-06 驗錯誤呈現。FR-016 的完整重送、授權與交易競爭證據依後端控制角色和提交，瀏覽器使用者操作不能充分辨識收據及提交順序。FR-017、FR-018 為畫面與操作，後端未驗。NFR-001、SC-002 要量真前景頁，後端僅單邊回應。SC-003 驗真提交及並送，瀏覽器控制在途按鈕不能取代並送。FR-005 的錯輪、手數、越界、滿欄與已終局用 HTTP 精確輸入，部分被 UI 預防。FR-014 由 DOM 驗純文字，B4 驗原文保存且不承擔瀏覽器解讀。

## 風險與未涵蓋

- Spring Boot 線上服務的 Clock、先手及 HTTP 接線是規劃能力。固定時鐘不能使 HTTP 背景排程停止。DB-08、DB-09 的首讀先隔離其他寫入者，BE-18、BE-19 保留 HTTP 觀察實際拒絕及持久狀態。未證明 HTTP 的實際寫入來源。
- 定時寫入失敗後的可靠故障注入未見公開控制，DB-06 確認正常定時提交及終局冪等。資料存取錯誤時一房回滾、其後重試及 HTTP 實際排程接線尚未證明。來源為 plan.md B3 與 research.md §3。
- 參考資料缺既有人機演算法細節，FE-03 確認入口、走棋、輪替與禁用，無法逐步核對既有選步。
- 合約未定對同一請求多重違規時的通用錯誤優先順序。拒絕案例固定單一一般違規；FR-010 期限所需裁定另有保存斷言，錯誤碼依受影響的操作與身分。


### 反向檢查與取證限制

| 可能漏過的錯誤 | 候選比較與選用 | 首次有效斷言／限制 |
| --- | --- | --- |
| 兩個不同操作各成功一手，但單一收據重送仍正確 | 同 ID 的 DB-04、BE-13 保留。RC-01 用原玩家與兩個新 ID 保護不同候選；公領域 play 不驗交易，addMove 無資格及收據。 | RC-01 兩份回應中的成功數與 moves 首讀同時核對。 |
| 正確顯示拒絕，合法角色在到期時漏裁定；後續同步或排程補寫 | 分別以 B 在線且輪 B、A 過期但原本輪 A 保留 BE-18、BE-19。OnlineRoomService.play 無獨立組裝證據；Store play 保留原摘要、輪次、交易並隔離排程，對應 DB-08、DB-09；OnlineRoom.play/evaluate 無持久化。 | DB-08、DB-09 首讀已存 timeout、小華勝且棋步與時間沒改。HTTP 案只證明整合回應與首讀狀態，背景可能較早提交。 |
| 到期時 A 或 B 的離房自行改為認輸，或先拒絕再由排程補裁定 | 保留 BE-20、BE-21 真 HTTP；OnlineRoomService.leave 無獨立組裝證據；Store leave 可維持原摘要及同等業務提交，選 DB-10；純 resign 略過期限。sync、assessRooms 可能補裁定。 | DB-10 分房雙角色首次唯讀 timeout；A 原席保留、B 釋位。 |
| 過期同步先更新 A，在另一位在線或尚離線時錯把 A 當返回 | 保留 BE-22、BE-23 和 FE-07。Store sync 可獨立，選 DB-11；OnlineRoom.checkIn 只規則；store assessRooms 與排程可判定但沒有原身分返回。 | DB-11 直接查 A 仍 T，另核對 B 在線已終局、B 離線仍等待。DB-06 隔離相反方向，確定無使用者交互也能提交。 |
| 到期聊天錯過裁定，背景先寫入正確終局 | BE-32、BE-33 分角色保留 HTTP 和首讀。GET 只取訊息，不能寫裁定；service/store 無已確認聊天入口；domain evaluate 沒有訊息與交易。sync 和排程皆可能補寫。 | BE-32、BE-33 確認首次可見終局及訊息許可，無 HTTP 排程隔離或獨立寫入來源，故不能歸因聊天命令。 |
| 過時畫面被短暫覆蓋而被下一次輪詢修好 | FE-02 由前端網路回應交付順序建立前提，觀察舊回應交付後且再交新回應前的畫面。純 HTTP 沒有 Vue 採納行為；真雙頁旅程保留。 | FE-02 舊回應後仍是第 1 手、小華可落，不等下次輪詢。 |
| 原座位、棋步、結果或訊息重啟遺失，畫面快取仍看似正確 | BE-24、BE-34 用同 DB 重啟及原身分讀回，B1 join 驗冒用限制；Store savedGame/read GET 可在同步前或獨立於快取驗持久化。 | BE-24 核對期內資格、盤面與席；BE-34 核對完成的棋局與聊天順序。FE-07、FE-09 另驗頁面。 |
| 被拒操作修改棋步或訊息，但提示正確 | 落子用 savedGame 而非 sync 先取棋步；聊天用成員 GET，不續期。不同拒絕各保留正常時間、角色、盤面及具體錯誤。 | BE-09～BE-12、BE-15 的原棋步，BE-28～BE-30 的原訊息清單與 DB-07 的門檻前後。 |


### 核對記錄

- Rule 1：十二個介面沿用 plan.md 的編號、名稱及端點類型。原斷言來源依 UI、REST 與資料模型分列，測試命令由 research.md §4 支持。
- Rule 2：US1 提供房、席位、棋盤，US2 提供續局及重啟，US3 承接可讀回的訊息。各故事從資料層至 HTTP 和雙頁。終局 fixture 排在 BE-14 之後。
- Rule 3：直接 Store 交易及 SELECT 各自標示強度；回應、同步、定時評估和背景寫入不是同一個觀測來源。Schedule 接線與聊天命令歸因維持未涵蓋。
- Rule 4：三段 Journey 各對應 Independent Test。孤立首讀案例保留 HTTP 與真雙頁保護；RC-02 補上同一房外授權規則，RC-03 在 B 尚可續局但離線時核對非同步不算返回。FE-06 重新核對原本要求可見的兩種入房錯誤。
- Rule 5：30 秒依合約總則於回應前保存獨立裁定。FR-005 的拒絕不寫入棋步及手數，若同時有 FR-010 到期則另斷言應有裁定。5 秒含等於，結果及回合依來源；不斷言暫停時 next 欄位必為空。角色或輸入有多項一般違規時未自訂優先順序。
- Rule 6：需求表由各案援引的斷言重核。FR-015 用重啟與雙頁重整，FR-016 用首次、重送和競爭；所有 US1-1～US1-8、US2-1～US2-4、US3-1～US3-3 均有案例。真正的本機同步上限由 FE-05 驗證。
- Rule 7：具名資料以原請求或環境重建，時間分支各新房。同房每步沿用取得的識別與固定先手；滿盤與兩斜欄序經重力、輪替和每手連線驗算。
- Rule 8：案例操作與觀測採公開 HTTP、使用者操作與已列出的公開 Store。使用相對專案路徑。各環境的控制以目標狀態記載，未視為已實作。
