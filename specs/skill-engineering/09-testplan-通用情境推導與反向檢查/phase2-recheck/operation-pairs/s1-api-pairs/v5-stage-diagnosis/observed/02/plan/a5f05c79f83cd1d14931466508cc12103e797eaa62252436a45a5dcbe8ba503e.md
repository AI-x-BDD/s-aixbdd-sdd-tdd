# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：本功能目錄的 `spec.md`、`plan.md`、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml` 與 `ui/plan.md`。
- **不納入**：
  - 技能由使用者排除。
  - 公開配對、會員、排行、跨裝置接管、歷史清單、再戰與單方重開依 spec 的 Out of Scope 排除。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先建立入房、準備、棋局與同步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要可保存及讀回的有效房間、席位和一手棋。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 從既有席位聊天，重用原身分、期限、重啟及首次唯讀觀測。 |

- 本功能的依賴也符合規格的優先順序。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md §2、O1/O3/O5、§4` | US1 | 雙頁畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md §2、O2、§3.4、§4–5` | US1 | 雙頁畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md O3、§3.4、§4–5` | US2 | 雙頁畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md O4、§4–5` | US3 | 雙頁畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml createRoom/joinRoom/markReady` | US1 | 後端與資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml playMove、Move、GameSnapshot` | US1、US2 | 後端與資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml syncRoom/leaveRoom、info.description` | US1、US2 | 後端與資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml sendMessage/listMessages、Message` | US3 | 後端與資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml d1_room_membership` | US1、US2、US3 | 後端與資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml d2_game` | US1、US2 | 後端與資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml d3_presence` | US2、US3 | 後端與資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml d4_messages` | US3 | 後端與資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端與資料 | B1–B4、D1–D4 | JUnit 5、HTTP、公開 Store、隔離 MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 雙頁畫面 | F1–F4 | Playwright Chromium，正式雙頁及受控回應順序 | `npm --prefix connect-four/frontend run test:e2e` |

兩組命令依 `research.md` §4。直接 Store seam 和整合測試都使用規劃的 MySQL 8.4。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready/play/members/moves/savedGame` | D1、D2 | 席位競合、棋局生成、收據及棋步保存 | HTTP 認證解析與畫面 |
| `POST /api/online/rooms`、`/api/online/rooms/join`、`/api/online/rooms/{roomId}/ready` | B1 | 入房、準備與 HTTP 拒絕 | 兩頁控制的呈現 |
| `POST /api/online/rooms/{roomId}/moves`、`/api/online/rooms/{roomId}/sync`、`/api/online/rooms/{roomId}/leave` | B2、B3 | 玩家授權、合法步、結果、同步、釋位 | 實際 DOM 與對手顯示速度 |
| 模式選單、等候、棋盤與結果 | F1、F2 | 正常雙頁流程、回合開關、回應亂序、既有模式 | 具體資料庫交易歸因 |

HTTP 候選由 API 合約確認。research.md §3 與 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt` 確認公開 Store 與三個純讀入口。`OnlineRoom.play/snapshot` 可驗輸入棋步與規則，不經真席位、收據與交易。`OnlineRoomService.create/join/ready/play/leave/sync` 帶授權宣告，但建構與完整配線證據不足，目前以 HTTP 涵蓋傳輸與授權。

### US2 離線後在期限內續局

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.sync/leave/assessRooms` 及 `savedGame/members/moves` | D2、D3 | 各命令影響、保存勝方及最後在線 | Spring 排程呼叫與 HTTP 傳輸 |
| `POST /api/online/rooms/{roomId}/sync`、`/api/online/rooms/{roomId}/leave`、`/api/online/rooms/{roomId}/moves` | B2、B3 | 認證、期限錯誤、重啟相同結果 | 若排程未隔離，難由單一快照證明寫入者 |
| 原頁重整、等待重連、離開與終局 | F2、F3 | 實際 UI 狀態、原分頁資格與鎖盤 | 精確資料交易次序 |

research.md §3–4 與 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 允許同資料庫重啟；業務時鐘可前進。`reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 在 online 宣告每次執行後延遲 1 秒。其實際啟用及注入時鐘尚待開發驗證，前景分頁也可能送出有副作用的同步。

### US3 在同一房間交換訊息

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 有權讀寫、排序、重送、長度、持久復原 | 純文字是否被 DOM 重新當成標記 |
| `OnlineRoomStore.members/savedGame` | D3、D2 | 聊天期間不該變更的在線時間、原棋局 | 訊息內容、寫入命令是否由 HTTP 單獨造成逾時 |
| 聊天區、重整與房外顯示 | F4 | 發訊者、順序、純文字呈現與房外隔離 | 實際儲存異常的歸因 |

合約 B4 的 GET 只讀且不續期。提供的 Java 公開宣告無可確認的聊天寫入方法。D4 由重啟跨同一資料庫，以 B4 公開介面取證。

## 測試資料與環境

### 環境

- **資料庫**：每個 DB 或後端案例啟用獨立 MySQL 8.4 `connect_four_test` schema 並完成遷移，案例結束銷毀；重啟案例在同一案例內跨 HTTP 生命週期保留同一資料庫。直接 Store 案例以公開 JDBC 連線建構 Store，開始業務操作前 HTTP 必須未啟動或已關閉。
- **HTTP 與資料庫**：由隔離服務接遷移過的同一 MySQL。每案例新資料與新憑證；所有關鍵首讀避開有副作用的同步。
- **雙頁**：本地隔離前後端服務使用 5194、8194，實際 Chromium 瀏覽器分開 BrowserContext。案例前清空測試資料並重建瀏覽器情境，原頁重整案例保留同頁身分。NFR 兩頁都在前景且無設定網路延遲；其他情境的特定斷線依案例。
- **前端回應順序**：同一款 Chromium，僅讓指定版本的回應依案例次序送抵公開畫面；其他輪詢回應在完成比較前不交付。
- **時間**：時鐘起點 T=2026-12-13T00:00:00Z，期限場景依案例設到指定時間。固定時鐘本身不限制背景定時評估的執行次序。
- **先手**：預設固定小明；需要小華先手的資料分支另固定小華。日期和先手注入依 research.md §3–4 與參考 OnlineTestEnvironment。
- **身分與操作輸入**：小明、小華、小美、阿文為獨立分頁憑證。在直接 Store 案例，R1、A1/A2/A3 與 O1–O99 為測試提供的合法 UUID。O<n> 取 `00000000-0000-4000-8000-` 加 12 位補零十進位 n；R1 與席位 ID 使用 n=1001–1004；各 H 為原憑證的不同 32 位元組摘要，各 Q 為原請求的 32 位元組摘要，同請求重送用同一值。HTTP 系統回傳識別由建立／加入／準備回應提供，不寫死。房碼 NOTFOUND 在隔離資料庫不分配。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 單席資料房 | K7M4PX、小明 A1 | 以 R1、K7M4PX、A1、小明、H1、O1、Q1、T 呼叫 registerRoom | US1 DB-01 之後 |
| 雙席資料房 | A1 小明與 A2 小華 | 單席資料房，小華在 T 以 K7M4PX、A2、小華、H2、O2、Q2 呼叫 joinRoom | US1 DB-02 之後 |
| 資料房空盤 | 資料房小明先手、手數 0 | 雙席資料房，用 H1/O4/Q4、H2/O5/Q5 分別 ready(R1)，T，固定小明先手 | US1 DB-03 之後 |
| 資料房一手棋 | 資料房先手第 1 欄一手 | 資料房空盤，小明先手組由小明 H1/O6/Q6 在 T 呼叫 play(R1,gameId,1,1)；小華先手組以同一 ready 步驟固定小華先手，由小華 H2/O6/Q6 送第 1 手 | US1 DB-04 之後 |
| 小明單席房 | 小明及動態房碼 | 小明以已標明憑證、O1、暱稱小明送 POST /api/online/rooms | US1 BE-01 之後 |
| 雙席等候房 | 小明紅、小華黃 | 小明單席房，小華用 O2、動態房碼、暱稱小華送 POST /api/online/rooms/join | US1 BE-02 之後 |
| 在線空盤 | 雙席及已開局空盤 | 雙席等候房。用 O4/O5 分別 POST /api/online/rooms/{roomId}/ready，T，固定小明先手 | US1 BE-07 之後 |
| 在線一手棋 | 小明先手，小華下一手 | 在線空盤，小明在 T 用 O6、已取得 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves | US1 BE-08 之後 |
| 小明當前的一手棋 | 小華先手，小明下一手 | 依在線空盤兩席建局，這次固定小華先手；換小華用 O6、已取得 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves | US1 BE-08 之後 |
| 同欄六手 | 第 1 欄交替六手 | 在線空盤，小明、小華以不同 O6 至 O11 依序送第 1 到第 6 手、columnNumber=1 | US1 BE-08 之後 |
| 直向七手終局 | 小明直連四 | 在線空盤，同一局兩席以 O6–O12 交替發第 1 到第 7 手，欄 1、2、1、2、1、2、1 | US1 BE-17 之後 |
| 雙頁空盤 | 獨立兩頁、同房已準備 | 小明「線上雙人」建房，小華輸入回傳房碼及小華暱稱加入，各按「準備」，固定小明先手 | US1 FE-01 之後 |
| 雙頁一手棋 | 雙頁原位，各見同一顆棋 | 雙頁空盤，小明按第 1 欄，確認小華也看到一手，小華輪到 | US1 FE-01 之後 |
| 在線對手期限房 | 小華最後 T，小明最後 T+26；在 T+30 時小明仍在線 | 依案例 actor 採在線一手棋或小明當前的一手棋；T+26 秒由小明 POST /api/online/rooms/{roomId}/sync，其他請求不主動交付 | US2 BE-30 之後 |
| 離線對手期限房 | 小華最後 T，小明最後 T+10；在 T+30 時小明 away 未到期 | 依案例 actor 採在線一手棋或小明當前的一手棋；T+10 秒由小明 POST /api/online/rooms/{roomId}/sync，其他請求不主動交付 | US2 BE-30 之後 |
| 兩則房內訊息 | 原一手棋，列表為 (1,小明,你好)、(2,小華,將軍) | 在線一手棋；兩人分別依次用 O30 POST /api/online/rooms/{roomId}/messages「你好」及 O31「將軍」 | US3 BE-50 之後 |

第 1 手欄 1 底格與第 2 手同欄第 2 列依重力驗算。第 42 手資料組已模擬各手：滿盤連四組先前無終局，第 42 手黃方連四；另一組滿盤無連四。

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

- 狀態碼、錯誤碼、枚舉、字串、可見文字、ID 與單一數值以等於比對（大小寫及空白原樣）；hex 色比對瀏覽器解析後的同一 RGB。相同、原值、不變指拿指定觀測通道與操作前基準值逐欄比較。棋盤比較 6×7 個格子，底列的業務列序由 1 起，回傳 board 從頂列開始；僅列改動格時，其餘格保持基準。列表的「依序」比較位置和筆數，「恰為」比較完整集合及筆數，有指定序號時亦比較位置。「含」要求相符項存在；「不含」搜尋整份可見回應。「非空」至少有一個字元，「null」比較 JSON null 或同語意的回傳空值。資格用原憑證與房間 ID 實際送請求，分辨成功與拒絕；畫面停用驗證各欄不可提交，HTML 文字驗證顯示內容與結構。延遲以同一單調時計的兩時間點相減，門檻小於等於 2000 毫秒。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房可讀回初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／`registerRoom`、`members`
- **意圖**：防止建房回傳席位卻未保存。
- **前置條件**：環境段「資料庫」
- **輸入**：小明用輸入房識別 R1、房碼 K7M4PX、席位 A1、憑證摘要 H1、O1 與請求摘要 Q1，在 T 呼叫 `registerRoom`。
- **觀測通道**：回傳 Admission；隨即用另一次連線經 `members(R1)` 讀取。
- **預期輸出**：Admission 的房、席等於 R1、A1；members 恰為小明 A1 紅席 ready=false，最後在線等於 T。
- **必須不變**：無。操作前沒有該房的可比狀態。
- **預期 Red**：回傳 A1，但 members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 候補並發僅填一席

- **類型**：TDD Slice
- **介面／seam**：D1／`joinRoom`、`members`
- **意圖**：防止競逐同一空席時保存第三席。
- **前置條件**：Fixture「單席資料房」
- **輸入**：小華 A2、摘要 H2、O2/Q2 與小美 A3、H3、O3/Q3，同時用 K7M4PX 在 T 呼叫 joinRoom。
- **觀測通道**：兩個 Admission 結果；另一次連線經 members(R1) 首讀。
- **預期輸出**：恰好一個結果包含新 Admission；members 恰兩席，包含小明及成功方。
- **必須不變**：小明席位與暱稱等於操作前。
- **預期 Red**：兩個加入均可讀到新席，或 members 有 3 筆。
- **需求依據**：FR-002、FR-016

#### DB-03 雙方準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`ready`、`members`、`savedGame`
- **意圖**：防止雙席競合準備保存兩局。
- **前置條件**：Fixture「雙席資料房」
- **輸入**：以小明 H1/O4/Q4、小華 H2/O5/Q5 在 T 各提交 ready(R1)，固定小明先手。
- **觀測通道**：兩回傳的棋局識別；另一次連線 savedGame(R1)。
- **預期輸出**：最末就緒結果與 savedGame 棋局識別相同；首手是小明、棋步為空、in_progress、無勝方。
- **必須不變**：兩席識別、顏色和最後在線等於原值。
- **預期 Red**：兩次各得到不同棋局識別，或保存局不是回傳的開局。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 同一棋步競合只保存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`play`、`moves`、`savedGame`
- **意圖**：防止兩份同操作確認使棋步保存兩次。
- **前置條件**：Fixture「資料房空盤」
- **輸入**：小明 H1/O6/Q6 在 T 以同一棋局和同參數，並發呼叫 play 第 1 手第 1 欄兩次。
- **觀測通道**：兩份 Played 收據；另一次連線 moves(gameId) 和 savedGame(R1)。
- **預期輸出**：兩份原收據的 move 相同，棋步只有第 1 手第 1 欄；棋局結果 in_progress，回傳棋局的下一手為 2 且輪小華。
- **必須不變**：房間、棋局、先手與雙席識別等於原值。
- **預期 Red**：兩份確認的 move 不同或 moves 含第二筆。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 建房回傳房碼

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房後無可分享的房碼。
- **前置條件**：環境段「HTTP 與資料庫」
- **輸入**：小明用原分頁憑證送 POST /api/online/rooms，{"operationId":"O1","nickname":"小明"}。
- **觀測通道**：HTTP 回應。
- **預期輸出**：201；room.code 非空；status=waiting；youMemberId 等於小明，members 只有小明紅席且 game=null。
- **必須不變**：無。操作前沒有該房的可比狀態。
- **預期 Red**：201，但 code 為空或缺少小明有效席位。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼加入原房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止合法加入配置到另一房間。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小華送 POST /api/online/rooms/join，{"operationId":"O2","code":"小明建房回傳房碼","nickname":"小華"}。
- **觀測通道**：HTTP 回應及 members(roomId)。
- **預期輸出**：201；房間 ID 等於建房 ID；members 恰有小明紅席、小華黃席；youMemberId 等於小華席。
- **必須不變**：小明身分、座位與房碼等於建房值。
- **預期 Red**：201 但房間 ID 和建房不同。
- **需求依據**：FR-001、US1-1

#### BE-03 未知房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼仍可配置席位。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小美送 POST /api/online/rooms/join，{"operationId":"O3","code":"NOTFOUND","nickname":"小美"}。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND；錯誤回應不含房內快照。
- **必須不變**：無。輸入房碼未配置房間。
- **預期 Red**：201 且為未知碼分配出席位。
- **需求依據**：FR-002、US1-2

#### BE-04 房滿拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止房滿仍可配置席位。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小美送 POST /api/online/rooms/join，{"operationId":"O3","code":"小明建房回傳房碼","nickname":"小美"}。
- **觀測通道**：HTTP 回應及 members(roomId)
- **預期輸出**：409 ROOM_FULL；錯誤回應不含房內快照。
- **必須不變**：同房的既有席位等於操作前。
- **預期 Red**：201 且已有雙席的房出現小美。
- **需求依據**：FR-002、US1-2

#### BE-05 丟失加入回應可重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止相同加入請求配置第二個會員識別。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：忽略小華 O2 首次加入回應的交付，再以同憑證重送相同 O2、同房碼及暱稱小華，另比對首次收據。
- **觀測通道**：原回應及重送回應；members(roomId) 只讀。
- **預期輸出**：兩回應 201；重送 receipt 與原 receipt 相同；同房仍恰兩席。
- **必須不變**：小明及小華席位等於重送前。
- **預期 Red**：重送得到另一個 memberId 或改成 ROOM_FULL。
- **需求依據**：FR-016

#### BE-06 操作 ID 改輸入衝突

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止沿用同一操作 ID 更換加入內容。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小華仍用加入時 O2 和同房碼，暱稱改成小強。
- **觀測通道**：HTTP 回應及 members(roomId)。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：小華原 memberId、暱稱與座位等於原值。
- **預期 Red**：201 且回傳改名後的席位。
- **需求依據**：FR-016

#### BE-07 準備開局且重送不重開

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複確認準備使同一房多開棋局。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 POST /api/online/rooms/{roomId}/ready，{"operationId":"O4"}；小華 POST /api/online/rooms/{roomId}/ready，{"operationId":"O5"}；小華原樣重送 O5。各合法先手抽籤分別固定為小明及小華。
- **觀測通道**：依序讀回三個回應，並以 savedGame(roomId) 首讀。
- **預期輸出**：小明操作後僅小明 ready=true/game=null。小華兩次回應均為 200、同一原收據和 game.id，首次盤面 42 格為空；先手與下一手玩家等於當組指定，moveCount=0、turnNumber=1。
- **必須不變**：同一組的兩席身分、房間 ID 等於原值。
- **預期 Red**：重送回不同棋局 ID 或重新抽籤；首位準備就有 game。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 落子按重力堆疊並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同欄下一手不落在最低空格。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明 POST /api/online/rooms/{roomId}/moves，{"operationId":"O6","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}；以已確認第一手作前提，小華 POST /api/online/rooms/{roomId}/moves，{"operationId":"O7","gameId":"原棋局 ID","turnNumber":2,"columnNumber":1}。
- **觀測通道**：相繼 HTTP 回應及 moves(gameId)。
- **預期輸出**：第一手在第 1 欄第 1 列紅色，下一手小華；第二手在第 1 欄第 2 列黃色，game.moveCount=2、turnNumber=3、currentMemberId 等於小明。
- **必須不變**：兩次讀回同房、同局，既有已落格不變。
- **預期 Red**：第二手回 rowNumber=1 且覆蓋第一手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-09 另一席同步讀到確認盤面

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手同步讀不到已確認棋步。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小華用原憑證 POST /api/online/rooms/{roomId}/sync，業務時鐘仍為 T。
- **觀測通道**：HTTP 盤面與原落子回應。
- **預期輸出**：200；盤面、moveCount=1、turnNumber=2、currentMemberId 小華，等於已確認落子；youMemberId 等於小華。
- **必須不變**：棋局、結果與快照內的席位等於原值。
- **預期 Red**：回 200 但 moveCount=0。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-10 非當前席拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止非當前席請求增加棋步。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；以固定 T 同步對照盤面。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-11 過時手數拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數請求增加棋步。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":3}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；以固定 T 同步對照盤面。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 舊棋局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊棋局請求增加棋步。
- **前置條件**：Fixture「在線一手棋」，另用已驗證建房、加入及準備取得另一棋局 ID
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"其他房實際建立的棋局 ID","turnNumber":2,"columnNumber":3}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；以固定 T 同步對照盤面。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 越界欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄請求增加棋步。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":1,"columnNumber":0}；另在相同資料以 O21 送第 8 欄。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；以固定 T 同步對照盤面。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄請求增加棋步。
- **前置條件**：Fixture「同欄六手」
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O20","gameId":"原棋局 ID","turnNumber":7,"columnNumber":1}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；以固定 T 同步對照盤面。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且 moves 多一筆。
- **需求依據**：FR-005、US1-5

#### BE-15 房外不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止只有房碼的身分代替原座位落子。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小美以自己的獨立憑證送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O22","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀。
- **預期輸出**：403 ROOM_FORBIDDEN；回應不含房內快照。
- **必須不變**：棋盤、棋步、手數和原結果等於操作前。
- **預期 Red**：HTTP 200 且已保存第 1 手。
- **需求依據**：FR-016

#### BE-16 HTTP 並發重送同一步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 重送被當兩次落子。
- **前置條件**：Fixture「在線空盤」
- **輸入**：小明以同一 O6 同時送兩次 POST /api/online/rooms/{roomId}/moves，{"operationId":"O6","gameId":"原棋局 ID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：兩份 HTTP 回應與唯讀 moves(gameId)。
- **預期輸出**：兩份 200 的 receipt.move 相同；moves 僅第 1 手第 1 欄；下一手等於第 2 手小華。
- **必須不變**：房間、棋局與先手等於原值。
- **預期 Red**：重送回不同棋步，或資料多一手。
- **需求依據**：FR-016、SC-003

#### BE-17 直向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [1, 2, 1, 2, 1, 2]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O17","gameId":"原棋局 ID","turnNumber":7,"columnNumber":1}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=7；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-18 橫向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [4, 3, 5, 3, 6, 1]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O17","gameId":"原棋局 ID","turnNumber":7,"columnNumber":7}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=7；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-19 向右上斜向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止向右上斜向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [2, 4, 5, 5, 5, 3, 3, 4, 4, 4, 3, 6]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O23","gameId":"原棋局 ID","turnNumber":13,"columnNumber":5}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=13；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-20 向右下斜向確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止向右下斜向被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [4, 3, 3, 3, 6, 2, 3, 6, 5, 4, 5, 5]；此前結果 in_progress。
- **輸入**：小明 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O23","gameId":"原棋局 ID","turnNumber":13,"columnNumber":4}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小明；moveCount=13；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-21 第 42 手連四確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手連四被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [6, 5, 4, 5, 4, 3, 4, 2, 1, 2, 5, 2, 2, 5, 2, 7, 7, 7, 3, 2, 1, 4, 6, 3, 5, 4, 1, 5, 7, 4, 3, 3, 7, 1, 3, 7, 1, 1, 6, 6, 6]；此前結果 in_progress。
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O52","gameId":"原棋局 ID","turnNumber":42,"columnNumber":6}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=connect_four、winnerMemberId 等於 小華；moveCount=42；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤無連四確認終局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四被錯判。
- **前置條件**：Fixture「在線空盤」，固定 T，小明先手。輪流以各自憑證和相符手數送欄序列 [5, 3, 4, 4, 5, 1, 7, 5, 1, 7, 2, 6, 1, 1, 7, 6, 1, 2, 1, 2, 3, 4, 5, 5, 3, 3, 5, 7, 4, 7, 2, 6, 4, 3, 6, 2, 3, 7, 2, 4, 6]；此前結果 in_progress。
- **輸入**：小華 送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O52","gameId":"原棋局 ID","turnNumber":42,"columnNumber":6}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再由對手 sync 讀結果。
- **預期輸出**：200；status=finished、game.result=draw、winnerMemberId 等於 null；moveCount=42；currentMemberId、turnNumber 等於 null；持久化與對手所見同結果。
- **必須不變**：前面已確認棋步等於前提。
- **預期 Red**：最後一手後 result 仍 in_progress 或返回其他結果。
- **需求依據**：FR-006、US1-6

#### BE-23 終局後拒絕新增棋步

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局被再落子覆蓋。
- **前置條件**：Fixture「直向七手終局」
- **輸入**：小明 POST /api/online/rooms/{roomId}/moves，{"operationId":"O8","gameId":"原棋局 ID","turnNumber":8,"columnNumber":3}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：七手棋步與小明 connect_four 勝方等於原值。
- **預期 Red**：200 且有第 8 手。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-24 有人離開時清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候房補位後沿用舊準備。
- **前置條件**：Fixture「雙席等候房」，小明按前例以 O4 準備。
- **輸入**：小華送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O45"}。在首讀後，小美以合法憑證和 O46 加入原房碼。
- **觀測通道**：HTTP 離開與加入回應，離開後先讀 members(roomId)。
- **預期輸出**：離開 200、剩小明 ready=false；小美加入 201 取釋出的黃席，game=null。
- **必須不變**：小明原座位、房間、房碼等於原值。
- **預期 Red**：首讀小明 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-25 最後一人離開使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房的已用房碼重新入房。
- **前置條件**：Fixture「小明單席房」
- **輸入**：小明送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O45"}；小美送 O46、原碼與暱稱小美加入。
- **觀測通道**：離開及加入 HTTP 回應；members(roomId)。
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND；members 為空。
- **必須不變**：無。離開前唯一席位應被釋放。
- **預期 Red**：小美 201 且取得舊房席位。
- **需求依據**：FR-007、FR-002、US1-2、US1-7

#### FE-01 雙頁從建房到七手直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、等候、棋盤
- **意圖**：防止雙頁無法以同一局完成七手直連四。
- **前置條件**：環境段「雙頁」，先手固定小明。
- **輸入**：
  1. 小明按「線上雙人」，填暱稱小明，按「建立房間」；小華以獨立頁面進入，填入該房碼和小華，按「加入房間」。
  2. 雙方各按「準備」。
  3. 小明按第 1 欄；等小華可見新回合，再由雙方按欄 2、1、2、1、2、1 至七手。
- **觀測通道**：兩頁的房間、座位、手數、回合、棋盤和終局文字；同一單調時計記錄第一手成功 HTTP 回應與小華可見新棋步及回合。
- **預期輸出**：
  1. 雙頁房碼相同，紅席小明、黃席小華。
  2. 雙頁空盤且輪小明，只有小明能落子。
  3. 小華在第一手 HTTP 成功後 2 秒內看到第 1 欄底格紅棋、第 1 手及「輪到你了」。雙頁終局恰七手，第 1 欄底起四紅，第 2 欄底起三黃，均顯示「小明獲勝」，各欄停用。
- **必須不變**：由開局到終局，房碼及雙席等於加入後原值。
- **預期 Red**：小華超過 2 秒仍看見空盤；或完成七手後兩頁勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊回應不回退

- **類型**：TDD Slice
- **介面／seam**：F2／公開棋盤狀態與欄位操作
- **意圖**：防止較低房間版本覆寫最新棋盤。
- **前置條件**：Fixture「雙頁空盤」；環境段「前端回應順序」，同房兩席，已確認範例為小明欄 1、小華欄 2。
- **輸入**：先交付同房 revision 9 完整快照，紅棋在第 1 欄底格、黃棋在第 2 欄底格，moveCount=2、輪小明；再交付 revision 8 快照，僅原紅棋、moveCount=1、輪小華；無其他回應插入。
- **觀測通道**：比較兩次交付後首個畫面狀態。
- **預期輸出**：最後仍顯示兩顆棋、2 手及小明回合。
- **必須不變**：舊回應前的棋盤、手數、當前席與可按欄等於最後可見狀態。
- **預期 Red**：掉回 1 手並亮小華回合。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人維持紅黃輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單及同機棋盤
- **意圖**：防止線上入口破壞同機模式。
- **前置條件**：環境段「雙頁」的首頁，不入線上房。
- **輸入**：按「同機雙人」，紅黃各按一次第 1 欄。
- **觀測通道**：可見棋盤及回合文字。
- **預期輸出**：紅在第 1 欄最底、黃在同欄第 2 列，紅方再輪到。
- **必須不變**：第一顆紅棋不被第二手覆寫。
- **預期 Red**：第二手仍落紅棋。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式正常回交玩家

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與人機棋盤
- **意圖**：防止新增線上入口後無法行使電腦回合。
- **前置條件**：環境段「雙頁」的首頁。
- **輸入**：按「人機對戰」，玩家按第 1 欄。
- **觀測通道**：棋盤、玩家與電腦席位、可用欄。
- **預期輸出**：電腦走棋期間欄位不可操作；完成後盤面有各一顆玩家與電腦棋，交回玩家。
- **必須不變**：玩家第 1 欄底格原值。
- **預期 Red**：玩家一手後沒有電腦棋且無法繼續。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上棋盤進入既有模式的外觀。
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明按第 1 欄，小華看到後按第 2 欄。
- **觀測通道**：棋盤與背景可見樣式及文字席位。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體採 UI §2 的系統 sans-serif 系列。
- **必須不變**：房間及席位等於原值。
- **預期 Red**：紅黃棋的實際顯示色相同。
- **需求依據**：FR-018、US1-8




#### FE-06 房滿及失效房碼各有可理解的提示

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人入房表單
- **意圖**：防止入房表單隱去拒絕原因。
- **前置條件**：Fixture「雙席等候房」；另用 Fixture「小明單席房」以 O45 送 POST /api/online/rooms/{roomId}/leave 關房，保存原碼。
- **輸入**：小美按「線上雙人」，以暱稱小美輸入兩席等候房回傳房碼按「加入房間」；另一例輸入已關閉房的原碼再按「加入房間」。
- **觀測通道**：小美入房表單的可見錯誤。
- **預期輸出**：兩席等候房顯示「房間已滿」；已關房顯示「找不到房間，或房碼已失效」。
- **必須不變**：小美仍停在入房表單，無新席可見。
- **預期 Red**：兩例回到空白表單且沒有可理解原因。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、SC-004、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-07 驗證。

#### DB-05 資料存取獨立保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`leave`、`savedGame`、`members`
- **意圖**：防止離開回報成功卻未保存認輸。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：使用小明 H1/O24/Q24 於 T+1 秒呼叫 leave(R1)，不啟動 HTTP。
- **觀測通道**：首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，並讀 members(R1)。
- **預期輸出**：savedGame.result=resignation、勝方等於小華；有效 members 只剩小華。
- **必須不變**：既有第 1 手與小華最後在線等於原值。
- **預期 Red**：回傳確認但唯讀查詢仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-06 資料續期恰在期限內

- **類型**：TDD Slice
- **介面／seam**：D3／`sync`、`members`、`savedGame`
- **意圖**：防止同步忽略期限內的原席位續期。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：小明先在 T+26 秒 sync；小華於 T+29.999999 秒以 H2 sync(R1)。
- **觀測通道**：唯讀 `OnlineRoomStore.members(roomId)`及 savedGame(R1)，本次 sync 回傳。
- **預期輸出**：小華席位仍為 A2、最後在線等於 T+29.999999 秒；房 playing；棋局仍 in_progress。
- **必須不變**：小明最後在線等於 T+26 秒，棋步為原一手。
- **預期 Red**：小華時間仍等於 T，或房尚 paused。
- **需求依據**：FR-010、FR-011、FR-015

#### DB-07 資料同步處理正好到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`members`、`savedGame`
- **意圖**：防止逾期同步先更新時間而撤銷應保存的裁定。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：小明在 T+26 秒 sync；小華分別在 T+30 秒及 T+30.000001 秒以 H2 sync(R1)；每組獨立。
- **觀測通道**：首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀，再讀 members(R1)，不先同步。
- **預期輸出**：savedGame.result=timeout、winner 等於 A1；小華最後在線仍 T。
- **必須不變**：小明時間等於 T+26 秒、棋步已確定一手。
- **預期 Red**：逾期小華時間更新，savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-08 資料定時評估獨立完成裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`assessRooms`、`savedGame`、`members`
- **意圖**：防止需等下一次客戶端同步才保存雙方逾期裁定。
- **前置條件**：Fixture「資料房一手棋」
- **輸入**：兩席最後在線 T；只執行 assessRooms(時鐘 T+30 秒)。
- **觀測通道**：首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再以 members(R1) 首讀雙席時間。
- **預期輸出**：savedGame.result=void，winner=null。
- **必須不變**：棋步一手、兩席最後在線仍 T。
- **預期 Red**：直接讀到 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-09 在線對手同步必須保存逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`savedGame/members`
- **意圖**：防止 在線對手同步必須保存逾時勝 的持久狀態被遺漏。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+26 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小明以 H1 在 T+30 秒呼叫 sync(R1,H1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：timeout，小明 A1 勝；原小華時間 T。
- **必須不變**：棋步一手、小華最後在線 T。等於基準。
- **預期 Red**：回傳已完成但首讀仍 in_progress。
- **需求依據**：FR-010、FR-015

#### DB-10 逾期者同步不能喚醒離線對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`savedGame/members`
- **意圖**：防止 逾期者同步不能喚醒離線對手 的持久狀態被遺漏。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小華以 H2 在 T+30 秒呼叫 sync(R1,H2,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：回傳房狀態 paused；首讀仍 in_progress、無勝方，且小華時間 T。
- **必須不變**：兩席最後在線分別 T+10 和 T；原棋步。等於基準。
- **預期 Red**：回傳 playing，或小華最後在線改成 T+30。
- **需求依據**：FR-010、FR-015

#### DB-11 未到期的離線對手由同步返回即獲判勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`savedGame/members`
- **意圖**：防止 未到期的離線對手由同步返回即獲判勝 的持久狀態被遺漏。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小明以 H1 在 T+30 秒呼叫 sync(R1,H1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：首讀 timeout，小明 A1 勝。
- **必須不變**：小華時間仍 T，原棋步一手。等於基準。
- **預期 Red**：首讀仍 in_progress，或判成 void。
- **需求依據**：FR-010、FR-015

#### DB-12 另一席也到期且無返回時保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`sync`、`savedGame/members`
- **意圖**：防止 另一席也到期且無返回時保存作廢 的持久狀態被遺漏。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小明以 H1 在 T+40 秒呼叫 sync(R1,H1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：首讀 void，勝方 null。
- **必須不變**：兩席時間仍 T+10 與 T，原棋步一手。等於基準。
- **預期 Red**：首讀仍 in_progress，或任一席時間被延期。
- **需求依據**：FR-010、FR-015

#### DB-13 非同步合法落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`play`、`savedGame/members`
- **意圖**：防止 非同步合法落子不續期 的持久狀態被遺漏。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。兩席最後在線 T，第一手已確認且輪到小華。
- **輸入**：小華以 H2/O12/Q12 在 T+1 秒對原 gameId 呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：返回已確認，第 2 手第 3 欄已保存；仍 in_progress。
- **必須不變**：兩席最後在線均 T，原棋步第 1 手等於原值。等於基準。
- **預期 Red**：第二手保存但小華最後在線改成 T+1 秒。
- **需求依據**：FR-010、FR-015

#### DB-14 小明在 對手在線時落子的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members/moves`
- **意圖**：防止行棋入口漏做該時刻到期處理。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+26 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。使用小華先手的分支，小明是合法當前席。
- **輸入**：小明以 H1/O26/Q26、R1 與原 gameId 在 T+30 秒呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：不接受該棋步；保存 timeout，小明勝。
- **必須不變**：原第 1 手、手數、兩席最後在線時間保持基準。
- **預期 Red**：拒絕但仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-15 小華在 對手在線時落子的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members/moves`
- **意圖**：防止行棋入口漏做該時刻到期處理。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+26 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小華以 H2/O26/Q26、R1 與原 gameId 在 T+30 秒呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：不接受該棋步；保存 timeout，小明勝。
- **必須不變**：原第 1 手、手數、兩席最後在線時間保持基準。
- **預期 Red**：小華被視為回來或仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-16 小明在 對手離線未逾期時落子的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members/moves`
- **意圖**：防止行棋入口漏做該時刻到期處理。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。使用小華先手的分支，小明是合法當前席。
- **輸入**：小明以 H1/O26/Q26、R1 與原 gameId 在 T+30 秒呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：不接受該棋步；仍 in_progress，勝方 null，兩席時間維持。
- **必須不變**：原第 1 手、手數、兩席最後在線時間保持基準。
- **預期 Red**：落子被接受或小明被視為回來。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-17 小華在 對手離線未逾期時落子的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members/moves`
- **意圖**：防止行棋入口漏做該時刻到期處理。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小華以 H2/O26/Q26、R1 與原 gameId 在 T+30 秒呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：不接受該棋步；仍 in_progress，勝方 null，兩席時間維持。
- **必須不變**：原第 1 手、手數、兩席最後在線時間保持基準。
- **預期 Red**：落子被接受或小華被續期。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-18 小華在 雙方同時逾期時落子的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play/savedGame/members/moves`
- **意圖**：防止行棋入口漏做該時刻到期處理。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。兩席最後在線均 T，小明先手，小華是第 2 手合法當前席。
- **輸入**：小華以 H2/O26/Q26、R1 與原 gameId 在 T+30 秒呼叫 play 第 2 手第 3 欄。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：不接受該棋步；保存 void，勝方 null。
- **必須不變**：原第 1 手、手數、兩席最後在線時間保持基準。
- **預期 Red**：拒絕但仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015

#### DB-19 小明在 對手在線時離開的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離開流程以認輸覆蓋期限要求。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+26 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小明以 H1/O28/Q28 在 T+30 秒呼叫 leave(R1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：保存 timeout，小明勝；小明席已釋出。
- **必須不變**：原棋步、小華時間與席位等於基準。
- **預期 Red**：錯誤保存 resignation 給小華。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-20 小華在 對手在線時離開的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離開流程以認輸覆蓋期限要求。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+26 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小華以 H2/O28/Q28 在 T+30 秒呼叫 leave(R1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：拒絕離開；保存 timeout，小明勝。
- **必須不變**：原棋步、兩席位置與時間等於基準。
- **預期 Red**：拒絕但未保存 timeout。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-21 小明在 對手離線未逾期時離開的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離開流程以認輸覆蓋期限要求。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小明以 H1/O28/Q28 在 T+30 秒呼叫 leave(R1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：保存 resignation，小華勝；小明席已釋出。
- **必須不變**：原棋步及小華時間等於基準。
- **預期 Red**：先替小明續期而讓小明 timeout 勝。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-22 小華在 對手離線未逾期時離開的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離開流程以認輸覆蓋期限要求。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。只在 T+10 秒由小明 H1 呼叫 sync(R1,H1,Clock)，其後沒有請求；小華最後在線 T。依小明先手的分支，小華是合法當前席。
- **輸入**：小華以 H2/O28/Q28 在 T+30 秒呼叫 leave(R1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：拒絕離開；維持 in_progress，勝方 null。
- **必須不變**：原棋步、兩席位置與時間等於基準。
- **預期 Red**：把逾期請求當認輸或更新時間。
- **需求依據**：FR-008、FR-010、FR-015

#### DB-23 小華在 雙方同時逾期時離開的裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave/savedGame/members`
- **意圖**：防止離開流程以認輸覆蓋期限要求。
- **前置條件**：Fixture「資料房一手棋」。已停 HTTP，只有以同一測試資料庫連線直接建立的 OnlineRoomStore。兩席最後在線均 T。
- **輸入**：小華以 H2/O28/Q28 在 T+30 秒呼叫 leave(R1,Clock)。
- **觀測通道**：目標呼叫結束即用獨立連線唯讀 savedGame(R1)，再讀 members(R1) 和 moves(gameId)；目標操作前後均無 HTTP、背景排程及其他命令。
- **預期輸出**：拒絕離開；保存 void，勝方 null。
- **必須不變**：原棋步、兩席位置與時間等於基準。
- **預期 Red**：拒絕但沒有保存 void。
- **需求依據**：FR-008、FR-010、FR-015



#### DB-24 定時評估不能覆蓋已保存連四

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms/savedGame`
- **意圖**：防止兩席到期使已確認勝負改為作廢。
- **前置條件**：Fixture「資料房空盤」。在無 HTTP 的同一資料庫，以既有 play、原兩席憑證、各異 O6 至 O12，在 T 輪流下欄 1、2、1、2、1、2、1。先唯讀確認第 7 手已保存小明勝。
- **輸入**：只在 T+30 秒執行 assessRooms(Clock)。
- **觀測通道**：評估回傳後直接唯讀 savedGame(R1)；不先同步。
- **預期輸出**：結果仍 connect_four，勝方 A1。
- **必須不變**：原七手棋步與結果等於評估前。
- **預期 Red**：savedGame.result 變成 void。
- **需求依據**：FR-010、FR-015、FR-016

#### BE-26 主動離開立即確定認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止有效主動離開未給對手勝。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明於 T 送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O24"}，首讀完成後以同憑證同 O24 重送。
- **觀測通道**：首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；HTTP 原回應與重送收據；小華最後才同步。
- **預期輸出**：200；已保存 resignation、小華勝；重送回原收據且 room=null；小華同步看到 finished。
- **必須不變**：原棋步、第二次離開前的終局結果等於首次確認。
- **預期 Red**：原回應成功但首讀無勝方，或重送改判。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-27 5 秒界線前的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒界線前使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+4.999999 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=playing；小華 presence=online。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-28 5 秒恰門檻的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒恰門檻使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+5 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=paused；小華 presence=away。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-29 5 秒界線後的在線判定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 5 秒界線後使用錯誤的在線狀態。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：兩席最後在線 T，小明在 T+5.000001 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；status=paused；小華 presence=away。
- **必須不變**：棋步、棋局結果、小華最後在線 T 等於原值。
- **預期 Red**：小華 presence 顯示相反邊界判斷。
- **需求依據**：FR-009、US2-2

#### BE-30 有效當前席暫停時不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線當前席在對手暫離時仍可行棋。
- **前置條件**：Fixture「小明當前的一手棋」；在 T+5 秒使小明同步，小華不再同步。
- **輸入**：小明送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O25","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}。
- **觀測通道**：HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀與 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：第 1 手與結果等於原值；小明最後在線 T+5、小華 T。
- **預期 Red**：200 且出現第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-31 重啟後期限內同憑證恢復

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟使原授權或已確認盤面遺失。
- **前置條件**：Fixture「在線一手棋」，兩席最後在線 T。
- **輸入**：停止 HTTP，保留原 MySQL。T+3 秒重啟；小華用原分頁憑證 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：重啟後先用 savedGame(roomId) 只讀，再讀第一次 HTTP 回應。
- **預期輸出**：savedGame 有原一手；HTTP 200；原 room ID、座位、game.id、turnNumber=2、小華回合、moveCount=1 和原盤。
- **必須不變**：小明席位、最後在線 T 及棋局 in_progress 等於重啟前。
- **預期 Red**：403 或回傳 moveCount=0。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-32 原房碼不能接管仍保留的原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外持碼訪客接管離線席。
- **前置條件**：Fixture「在線一手棋」，小華離線 10 秒仍未逾期，小明在第 9 秒才同步。
- **輸入**：小美用獨立憑證與原房碼加入，再用自己的憑證同步。
- **觀測通道**：HTTP 回應及 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：加入 409 ROOM_UNAVAILABLE；同步 403 ROOM_FORBIDDEN；不含房內快照。
- **必須不變**：小華的席與最後在線 T 等於原值。
- **預期 Red**：小美拿到原小華席位或同步讀到原棋局。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-33 逾期小華同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小華 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；隨後 savedGame、members 唯讀。
- **預期輸出**：200；finished，canAct=false、timeout，勝方小明；savedGame 首讀同裁定。
- **必須不變**：小華最後在線 T；原棋步等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-07；本案在 HTTP 觀察 小華更換最後在線時間或沒有 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 在線小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 在線小明 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；隨後 savedGame、members 唯讀。
- **預期輸出**：200；finished，timeout，勝方小明；savedGame 首讀同裁定。
- **必須不變**：小華最後在線 T；原棋步等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-09；本案在 HTTP 觀察 狀態仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 逾期小華同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小華 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；隨後 savedGame、members 唯讀。
- **預期輸出**：200；paused，canAct=false、in_progress；savedGame 首讀無勝方。
- **必須不變**：兩席最後在線 T、T+10；原棋步等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-10；本案在 HTTP 觀察 小華被認定返場，或把小明提前判贏。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 仍具資格小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 仍具資格小明 在 T+30 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：仍具資格小明在 T+30 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；隨後 savedGame、members 唯讀。
- **預期輸出**：200；finished，timeout，勝方小明；savedGame 首讀同裁定。
- **必須不變**：小華最後在線 T；原棋步等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-11；本案在 HTTP 觀察 同步後仍等待或改為作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-37 逾期小明同步後的期限結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止 逾期小明 在 T+40 秒同步時得到錯誤裁定。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小明在 T+40 秒送 POST /api/online/rooms/{roomId}/sync；送出前不另做同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；隨後 savedGame、members 唯讀。
- **預期輸出**：200；finished，canAct=false、void、勝方 null；savedGame 首讀同裁定。
- **必須不變**：兩席最後在線 T、T+10；原棋步等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-12；本案在 HTTP 觀察 回傳 timeout 且有勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-38 在線小明在在線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 在線小明 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」，當前玩家為小明，形成方式依 fixture 的對應分支。
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409 GAME_FINISHED，timeout 小明勝；savedGame 的結果符合本列。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-14；本案在 HTTP 觀察 只回拒絕但仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-39 逾期小華在在線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 逾期小華 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」，當前玩家為小華，形成方式依 fixture 的對應分支。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED，timeout 小明勝；savedGame 的結果符合本列。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-15；本案在 HTTP 觀察 錯把小華落子當成返回或仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-40 在線小明在在線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 在線小明 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」。
- **輸入**：在線小明在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200，timeout 小明勝，並釋出小明席位；savedGame 的結果符合本列。
- **必須不變**：棋步與小華最後在線等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-19；本案在 HTTP 觀察 錯判小華 resignation 勝。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-41 逾期小華在在線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 逾期小華 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「在線對手期限房」。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED，timeout 小明勝；savedGame 的結果符合本列。
- **必須不變**：席位、棋步與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-20；本案在 HTTP 觀察 錯誤釋放小華席位或仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-42 有資格但離線的小明在離線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 有資格但離線的小明 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」，當前玩家為小明，形成方式依 fixture 的對應分支。
- **輸入**：有資格但離線的小明在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409 GAME_PAUSED，仍 in_progress；savedGame 的結果符合本列。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-16；本案在 HTTP 觀察 小明被當作返回，或被判贏。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-43 逾期小華在離線對手期限房的落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 逾期小華 在期限生效時的落子忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」，當前玩家為小華，形成方式依 fixture 的對應分支。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/moves，{"operationId":"O26","gameId":"原棋局 ID","turnNumber":2,"columnNumber":3}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED，仍 in_progress；savedGame 的結果符合本列。
- **必須不變**：步序與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-17；本案在 HTTP 觀察 小華被當作返回，或被接受落子。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-44 有資格但離線的小明在離線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 有資格但離線的小明 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」。
- **輸入**：有資格但離線的小明在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200，resignation 小華勝，釋出小明席位；savedGame 的結果符合本列。
- **必須不變**：棋步與小華時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-21；本案在 HTTP 觀察 把小明當作返回並判小明 timeout 勝。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-45 逾期小華在離線對手期限房的離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 逾期小華 在期限生效時的離開忽略應有裁定。
- **前置條件**：Fixture「離線對手期限房」。
- **輸入**：逾期小華在 T+30 秒送 POST /api/online/rooms/{roomId}/leave，{"operationId":"O26"}；之前沒有額外同步。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀；再讀 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403 RECONNECT_EXPIRED，仍 in_progress；savedGame 的結果符合本列。
- **必須不變**：席位、棋步與兩席時間等於操作前。
- **預期 Red**：直接寫入的辨識另見 DB-22；本案在 HTTP 觀察 錯判小明 resignation 勝或將小華續期。
- **需求依據**：FR-010、FR-015、US2-4、FR-008

#### BE-46 逾期原席同步不能覆蓋確定終局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止返回改寫已保存結果。
- **前置條件**：Fixture「直向七手終局」，兩席最後在線 T。
- **輸入**：小華於 T+45 秒送 POST /api/online/rooms/{roomId}/sync。
- **觀測通道**：HTTP 回應及 首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀。
- **預期輸出**：仍為 connect_four，小明勝，finished。
- **必須不變**：原七手、勝方、盤面與棋局識別等於原值。
- **預期 Red**：勝方改為 timeout 或結果變 void。
- **需求依據**：FR-010、FR-016、US2-4



#### BE-47 終局後有效會員離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止已確定連四被離開覆寫。
- **前置條件**：Fixture「直向七手終局」，時鐘仍 T。
- **輸入**：小明以 O60 送 POST /api/online/rooms/{roomId}/leave。
- **觀測通道**：HTTP 回應；其後直接唯讀 savedGame(roomId) 與 members(roomId)。
- **預期輸出**：200；小明有效席釋放，已保存裁定仍 connect_four、小明勝。
- **必須不變**：終局棋局識別及七手等於離開前。
- **預期 Red**：退出後裁定被換成小華 resignation 勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4



#### BE-48 兩席到期時落子拒絕且保留作廢

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止兩席到期時仍接受原當前玩家落子。
- **前置條件**：Fixture「在線一手棋」；兩席最後在線皆 T，沒有另一合法請求。
- **輸入**：小華在 T+30 秒以 O26、原棋局 ID、turnNumber=2、columnNumber=3 送 POST /api/online/rooms/{roomId}/moves。
- **觀測通道**：HTTP 回應，隨即唯讀 savedGame、members、moves；DB-18 另驗寫入歸因。
- **預期輸出**：逾期落子遭拒；首次唯讀 result=void、勝方 null。
- **必須不變**：手數仍一手，兩席最後在線仍 T。
- **預期 Red**：接受第 2 手，或只拒絕而持久狀態仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4



#### BE-49 兩席到期時離開不能用認輸取代作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止兩席到期時離開改成認輸。
- **前置條件**：Fixture「在線一手棋」；兩席最後在線皆 T，沒有另一合法請求。
- **輸入**：小華在 T+30 秒以 O28 送 POST /api/online/rooms/{roomId}/leave。
- **觀測通道**：HTTP 回應，隨即唯讀 savedGame 和 members；DB-23 另驗寫入歸因。
- **預期輸出**：逾期離開遭拒；首次唯讀 result=void、勝方 null。
- **必須不變**：原棋步、兩席仍存在且最後在線 T。
- **預期 Red**：退出回應成功並保存 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### FE-07 斷線前一步、原位恢復與期限屆滿

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁棋盤及重整
- **意圖**：防止離線後的頁面無法正確分辨續局及逾期。
- **前置條件**：Fixture「雙頁一手棋」，各分支新建一局，時間原點 T。
- **輸入**：
  1. 兩頁均有一手後封閉小華連線，控制小明同步；在小華最後在線達 5 秒時由小明看棋盤。
  2. 第一房保持小明在線，小華於 T+29 秒解除隔離並在原頁重整。
  3. 第二房保持小明在線，小華至 T+30 秒仍隔離，先觀察小明結果，再讓小華原頁重整。
- **觀測通道**：雙頁棋盤、提示、原位識別、HTTP 同步快照。
- **預期輸出**：
  1. 小明見「等待重連」，棋盤留一手且欄位停用。
  2. 小華回到原席，雙頁一手相同並恢復小華回合。
  3. 小明見「小明獲勝。對手重連已逾時」且欄位停用，小華只讀到相同結果並不能落子。
- **必須不變**：每房第 1 手與原棋步位置、棋局識別等於斷線前。
- **預期 Red**：原頁重整換席，或逾期頁面可落子。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 認輸後對手鎖定棋盤

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間與棋盤
- **意圖**：防止認輸後對手不能看到勝負。
- **前置條件**：Fixture「雙頁一手棋」
- **輸入**：小明在原頁點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華的棋盤與終局訊息。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄不可按。
- **必須不變**：原一手盤面等於認輸前。
- **預期 Red**：停留在對局且仍可按欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-09 驗證。

#### BE-50 兩位席位按序交換訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房內兩席讀到不同已確認訊息順序。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}；確認後小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O31","messageText":"將軍"}，兩人各 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：兩份收據和兩個 GET；唯讀 savedGame。
- **預期輸出**：兩次 POST 200；兩份 GET 200 且恰為 (1,小明,你好)、(2,小華,將軍)，發訊者 ID 等於原席位；快照棋盤和回合等於原值。
- **必須不變**：棋步、結果、輪替等於傳送前。
- **預期 Red**：兩份 GET 回傳文字相同但順序相反。
- **需求依據**：FR-012、FR-015、SC-005、US3-1

#### BE-51 等候的原席可送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有權會員在等候被禁止聊天。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}。
- **觀測通道**：POST 收據與唯讀 GET。
- **預期輸出**：200 且只有 (1,小明,你好)。
- **必須不變**：原棋局狀態等於發送前。
- **預期 Red**：對原席回 403。
- **需求依據**：FR-012

#### BE-52 終局的原席可送訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止有權會員在終局被禁止聊天。
- **前置條件**：Fixture「直向七手終局」
- **輸入**：小明 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"}。
- **觀測通道**：POST 收據與唯讀 GET。
- **預期輸出**：200 且只有 (1,小明,你好)。
- **必須不變**：原棋局狀態等於發送前。
- **預期 Red**：對原席回 403。
- **需求依據**：FR-012

#### BE-53 空白的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 空白 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"  "}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：200 又新增一則空白。
- **需求依據**：FR-013、US3-2

#### BE-54 99 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 99 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":99 個「好」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：200 且文字全長 99 碼位。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-55 100 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 100 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":100 個「😀」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：200 且文字全長 100 碼位。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### BE-56 101 碼位的訊息驗證

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 101 碼位 的訊息得到錯誤資格判定。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小華 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":101 個「好」組成的字串}。
- **觀測通道**：POST HTTP 回應及原成員立即 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：既有兩則原文、順序與發訊者等於操作前。
- **預期 Red**：200 且新增第 3 則。
- **需求依據**：FR-013、US3-2

#### BE-57 房外禁止讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客讀取房內訊息。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：房外小美用獨立憑證及該房識別送 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：小美 HTTP 回應，後由小明唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含兩筆房內訊息或會員快照。
- **必須不變**：既有兩則、發訊者與順序等於操作前。
- **預期 Red**：200 且小美讀到原文或列表出現外部訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-58 房外禁止寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客寫入房內訊息。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：房外小美用獨立憑證及該房識別送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"外部"}。
- **觀測通道**：小美 HTTP 回應，後由小明唯讀 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；整份回應不含兩筆房內訊息或會員快照。
- **必須不變**：既有兩則、發訊者與順序等於操作前。
- **預期 Red**：200 且小美讀到原文或列表出現外部訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-59 聊天重送只保留一個序號

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息重送被保存為另一則。
- **前置條件**：Fixture「兩則房內訊息」
- **輸入**：小明以同憑證和 O32 同時送兩次 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"收到"}。
- **觀測通道**：兩份收據及小華 GET。
- **預期輸出**：兩份收據有相同的 sequenceNumber=3；GET 恰三則，第 3 則「收到」僅一次。
- **必須不變**：前兩則順序、暱稱、發訊者與原文等於原值。
- **預期 Red**：兩份收據分別為第 3 和第 4 則。
- **需求依據**：FR-016

#### BE-60 兩席並發訊息保留一致總序

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不同發訊者同時寫入共用同一序號。
- **前置條件**：Fixture「在線一手棋」
- **輸入**：小明和小華分別並發 POST /api/online/rooms/{roomId}/messages，{"operationId":"O30","messageText":"你好"} 及 POST /api/online/rooms/{roomId}/messages，{"operationId":"O31","messageText":"將軍"}。
- **觀測通道**：兩份 POST 收據；待兩操作完成，兩席各 GET。
- **預期輸出**：兩份收據的序號恰為 1、2；各列表按序相同，包含兩則原文與各自發訊者。
- **必須不變**：棋步、結果、回合等於操作前。
- **預期 Red**：同序號或兩個列表無法同時看到兩則。
- **需求依據**：FR-012、FR-016

#### BE-61 在線小明在在線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 在線小明 的發訊改變應有的期限處理。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：在線小明 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：200；timeout 小明勝；追加 (1,小明,你好)。
- **必須不變**：兩席時間與棋步等於操作前。
- **預期 Red**：首次唯讀若見下列值即失敗；背景定時可能先完成相同裁定，歸因限制見「風險與未涵蓋」。只追加訊息，savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-62 逾期小華在在線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 逾期小華 的發訊改變應有的期限處理。
- **前置條件**：Fixture「在線對手期限房」
- **輸入**：逾期小華 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；timeout 小明勝；訊息仍空。
- **必須不變**：兩席時間、棋步及空列表等於操作前。
- **預期 Red**：首次唯讀若見下列值即失敗；背景定時可能先完成相同裁定，歸因限制見「風險與未涵蓋」。拒送卻未保存 timeout，或新增訊息。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-63 有資格但離線的小明在離線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 有資格但離線的小明 的發訊改變應有的期限處理。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：有資格但離線的小明 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：200；in_progress，房 paused；追加 (1,小明,你好)。
- **必須不變**：兩席時間與棋步等於操作前。
- **預期 Red**：首次唯讀若見下列值即失敗；背景定時可能先完成相同裁定，歸因限制見「風險與未涵蓋」。聊天令小明被判 timeout 勝或把小明續期。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-64 逾期小華在離線對手期限房發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止 逾期小華 的發訊改變應有的期限處理。
- **前置條件**：Fixture「離線對手期限房」
- **輸入**：逾期小華 在 T+30 秒送 POST /api/online/rooms/{roomId}/messages，{"operationId":"O32","messageText":"你好"}。
- **觀測通道**：先取得目標 HTTP 回應，隨即取證；不得先送另一個會改寫狀態的請求。HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 是唯讀、唯讀 `OnlineRoomStore.members(roomId)`、成員唯讀 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；in_progress；訊息仍空。
- **必須不變**：兩席時間、棋步及空列表等於操作前。
- **預期 Red**：首次唯讀若見下列值即失敗；背景定時可能先完成相同裁定，歸因限制見「風險與未涵蓋」。逾期小華仍成功送出或被續期。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-65 讀取訊息不更新最後在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止唯讀查詢被當成返回。
- **前置條件**：Fixture「兩則房內訊息」，最後在線 T，T+10 秒時小明仍有資格。
- **輸入**：小明以原憑證 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：GET 回應，隨即 唯讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；訊息內容、發訊者及順序等於原列表。
- **必須不變**：小明最後在線 T，兩席紀錄及棋步等於原值。
- **預期 Red**：GET 可見原列表，但小明最後在線成為 T+10 秒。
- **需求依據**：FR-010、FR-012、FR-015

#### BE-66 服務重啟保留同房訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止服務重啟遺失已確認訊息。
- **前置條件**：Fixture「兩則房內訊息」，同一隔離 MySQL。
- **輸入**：停 HTTP 保留資料庫，T+3 秒重新啟動，小華用原憑證直接 GET /api/online/rooms/{roomId}/messages。
- **觀測通道**：重啟後首次 GET；保存棋局的唯讀查詢。
- **預期輸出**：200；恰 (1,小明,你好)、(2,小華,將軍)，由序號升序列出。
- **必須不變**：兩則發訊者與原先會員識別相同；原棋步及結果等於重啟前。
- **預期 Red**：成功回應但訊息清單為空。
- **需求依據**：FR-012、FR-015、SC-004



#### BE-67 兩席到期時逾期發訊遭拒且保留作廢

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天把同時到期的原席誤認為合法。
- **前置條件**：Fixture「在線一手棋」；兩席最後在線皆 T、無訊息。
- **輸入**：小華在 T+30 秒，以 O32/「你好」送 POST /api/online/rooms/{roomId}/messages。
- **觀測通道**：HTTP 回應；隨即唯讀 savedGame 及 members。從 B4 GET 取得授權拒絕時只驗 POST 拒絕和無回傳訊息，無可用房內唯讀入口檢查列表。
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀 result=void、勝方 null。
- **必須不變**：原一手與兩席最後在線 T 等於操作前。
- **預期 Red**：接受訊息，或保存其他裁定。
- **需求依據**：FR-010、FR-013、FR-015

#### FE-09 雙人聊天與房外隔離及重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天室與原分頁重整
- **意圖**：防止重整後訊息順序及原房的成員範圍改變。
- **前置條件**：Fixture「雙頁一手棋」，另開小美獨立頁面。
- **輸入**：
  1. 小明在聊天室輸入「你好」並傳送；小華讀到後輸入「將軍」並傳送。
  2. 小華重整原頁，等待復原。
  3. 小美只以房碼在外部頁面嘗試進入該房，並以自己憑證請求房內訊息。
- **觀測通道**：兩個原頁的聊天室及棋盤；小美頁面與 GET 回應。
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「將軍」。
  2. 小華回到原位且看到相同兩則及順序，小明仍看到同一清單。
  3. 小美看見 0 則，房外 GET 拒絕且無房內資料。
- **必須不變**：第一手盤面、手數與原回合等於送訊前。
- **預期 Red**：重整後聊天室空白、順序不同或小美看到「你好」。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記符號以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室
- **意圖**：防止標記文字形成可見的格式化元素。
- **前置條件**：Fixture「雙頁一手棋」
- **輸入**：小明在聊天室輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華的聊天項目可見文字及結構。
- **預期輸出**：小華讀到包含左右尖括號的原字串 `<b>將軍</b>`，該訊息沒有新增 b 元素。
- **必須不變**：原棋盤、手數及回合等於傳送前。
- **預期 Red**：畫面僅顯示粗體「將軍」，沒有保留原字串。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩前景頁、無額外網路延遲，落子確認至對手畫面出現該手及新回合 ≤ 2 秒 | Acceptance Journey | FE-01 | 單次即可直接斷言，未要求比例統計。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-04、BE-25、FE-06 |
| FR-003 | US1 | DB-03、BE-07、FE-01 |
| FR-004 | US1 | BE-08、BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-08、BE-10、BE-11、BE-12、BE-13、BE-14、BE-23、BE-38、BE-39、BE-42、BE-43、DB-14、DB-15、DB-16、DB-17、DB-18、BE-48 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-24、BE-25、FE-06 |
| FR-008 | US2 | DB-05、BE-26、BE-40、BE-41、BE-44、BE-45、FE-08、DB-19、DB-20、DB-21、DB-22、DB-23、BE-47、BE-49 |
| FR-009 | US2 | BE-27、BE-28、BE-29、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、BE-30、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、FE-07、BE-61、BE-62、BE-63、BE-64、BE-65、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、BE-47、BE-48、BE-49、BE-67 |
| FR-011 | US2 | DB-06、BE-31、BE-32、FE-07 |
| FR-012 | US3 | BE-50、BE-51、BE-52、BE-60、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、FE-09 |
| FR-013 | US3 | BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、FE-09、BE-67 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-09、DB-05、DB-06、DB-07、DB-08、BE-31、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-50、BE-61、BE-62、BE-63、BE-64、BE-65、BE-66、FE-09、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、BE-48、BE-49、BE-67 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-05、BE-06、BE-07、BE-15、BE-16、BE-23、BE-26、BE-32、BE-46、BE-59、BE-60、DB-24、BE-47 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-16 |
| SC-004 | US2、US3 | BE-31、FE-07、BE-66、FE-09 |
| SC-005 | US3 | BE-50、BE-57、BE-58、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-04、BE-25、FE-06 |
| US1-3 | US1 | BE-07、FE-01 |
| US1-4 | US1 | BE-08、BE-09、FE-01、FE-02 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14、BE-23 |
| US1-6 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| US1-7 | US1 | BE-24、BE-25 |
| US1-8 | US1 | FE-03、FE-04、FE-05 |
| US2-1 | US2 | BE-26、FE-08 |
| US2-2 | US2 | BE-27、BE-28、BE-29、BE-30、FE-07 |
| US2-3 | US2 | BE-31、BE-32、FE-07 |
| US2-4 | US2 | BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、FE-07、BE-47、BE-48、BE-49 |
| US3-1 | US3 | BE-50、FE-09 |
| US3-2 | US3 | BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、FE-09 |
| US3-3 | US3 | FE-10 |

- FR-005、FR-016 的確定拒絕值及多命令競爭由後端控制，畫面沒有公開入口可安排全部邊界或讀出收據。
- FR-017、FR-018、FR-014、NFR-001、SC-001、SC-002 由畫面組驗證，後端不能判定 DOM、實際雙頁流程、文字呈現或顯示延遲。SC-003 由後端組驗證，畫面停用按鈕不證明兩個同樣請求均被後端處理。
- Global FR-015/016 分配到各故事可達狀態。FR-015 在 US2 保護房間、席位、時間、棋局與裁定，在 US3 保護跨重啟的已確認訊息。FR-016 分別驗證准入／準備／落子，認輸重送及聊天操作。

## 風險與未涵蓋

### 反向檢查與選擇依據

下列各列的首讀均在目標呼叫完成後、任何可修復錯誤的同步或重試之前。直接 Store 案例先完成遷移，再關閉 HTTP，使用相同隔離 MySQL 的公開 Store。其操作參數保留原角色的憑證摘要、原房、棋局及資格。HTTP 案例仍傳原 Bearer，驗證實際認證、格式、接線與可見結果。Store 結果不證明最上層有調用相同邏輯。

| 受保護結果與可通過的最小錯誤 | 候選比較與處理 | 會失敗的斷言／仍有限制 |
| --- | --- | --- |
| 同一格只能確定一次。兩份收據看似相同，第二次仍多寫一格。 | DB-04、BE-16 已用本機公開 Store 與 HTTP 運行同一操作；另一次連線讀 moves，不需要 sync；領域 play 不含收據，addMove 跳過席位、手數及收據保護，不等價。 | DB-04 與 BE-16 的「只有第 1 手第 1 欄」。 |
| 離房只回成功，未保存認輸。 | BE-26 已於對方 sync 前查 savedGame；排程僅能給 timeout/void，不能偽造 resignation。DB-05 同角色、未到門檻、原 H1，驗提交。OnlineRoom.resign 可生成記憶體勝負，無同一交易；對手同步不能執行離開。 | DB-05、BE-26 的首讀 resignation。 |
| 過期同步先續期，稍後另一程序補寫同一勝方。 | X 的逾期者 DB-07 禁止目標前其他評估，第一個 savedGame 取結果，members 取 T。X 的在線者 DB-09 另保留行為差。HTTP sync 具相同使用者操作但排程可能先落地；Service.sync 接線與建構未證實可單獨啟動；OnlineRoom.evaluate/checkIn 無提交；Store.assessRooms 沒有相同同步角色及續期語意。 | DB-07 的 timeout、逾期者時間 T；DB-09 的小明勝。BE-33/34 驗外部裁定及資格，HTTP 歸因留風險。 |
| 等待期間只看 paused，漏掉錯延任一期限或有資格者同步返回未裁定。 | DB-10 逾期 B 與 DB-11 仍具資格但 away 的 A 分開，相同原房時點；A 的 sync 改為在線能翻轉判定。DB-12 在 T+40 時 A 也到期，非同一業務前提。BE-35–37 保留 HTTP。assessRooms 不能代 A 返回；play/leave/發訊不能代為確認在線；savedGame/members 是取證；OnlineRoom.checkIn 只計算。 | DB-10 原兩時點及無勝方；DB-11 的小明勝；DB-12 作廢及兩時點未變。 |
| 可行棋的合法落子錯誤刷新在線時間，因正常時所有動作落在 T 而看不出。 | DB-13 刻意隔一秒，先唯讀兩席，service/HTTP 可驗外部，但同輪背景／分頁同步可另寫；domain play 無在線資料。 | DB-13 的小華 lastSeenAt 仍 T；保留 BE-08 重力、輪換和接線。 |
| X 運行落子拒絕，直到下一次檢查才保存逾時。 | DB-14 A 在線、DB-15 B 已逾期；兩個前提都讓各自合法輪到，且第 2 手第 3 欄可用。Store.play 保留角色、授權和交易。Service.play 只知宣告，無獨立建立證據。OnlineRoom.play 僅棋步；evaluate 或 assessRooms 只能代裁定，無命令授權。sync/leave/chat 是競作寫入者，均沒有執行目標落子。另保留 BE-38/39。 | DB-14/15 首讀 timeout 小明勝，且兩席時間、棋步未改。HTTP 的確切寫入者未證明。 |
| Y 的落子偷偷令操作方返場；Z 僅拒絕，首次讀不到應有作廢。 | DB-16、17 分別是 away 可續期與逾期玩家，固定操作者本來輪到；兩席時間可識別錯誤續期。Z 的 DB-18 是同時逾期且後端須落地 void；不能由 Y 的 in_progress 代證。與上一列相同的 Store、service、domain 及其他寫入入口仍須按角色及狀態判斷；這裡改用 sync 會在 Y 直接改成勝負，不能等價。 | DB-16/17 的兩席時間不變及 in_progress；DB-18 的 void。BE-42/43 保留 HTTP 資格差，Z 的 HTTP 由下列缺口另限定。 |
| X 的離開先判認輸，或逾期者回拒絕卻不保存裁定。 | DB-19 仍具資格 A、DB-20 逾期 B；Store.leave Clock 保存裁定與席位效果。Service.leave 授權宣告但無獨立接線證據；OnlineRoom.resign/finish 無席位交易；sync/assessRooms 可寫 timeout，不能代替具資格者釋位；chat/落子也不能執行離開。BE-40/41 保留 HTTP。 | DB-19 的 timeout 小明勝與有效席釋放；DB-20 的 timeout 與兩席仍在。 |
| Y 的合法離開被當作同步回來，Z 的逾期離開只拒絕。 | DB-21 由 away 尚未逾期 A 主動認輸，DB-22 由逾期 B 對照。Z DB-23 仍應由目標獨立保存 void，不能沿用角色互換的 X 勝方。service/domain/排程/其他命令的非等價依據與 X 相同，但 Y 的 sync 尤其會翻轉結果。 | DB-21 首讀小華 resignation 勝，DB-22 維持等待且席位、時間不改，DB-23 作廢；BE-44/45 保留 HTTP。 |
| 還沒有客戶端操作，定時程序漏判而後續 sync 補寫。 | DB-08 直接執行 assessRooms，先讀 savedGame，完全不啟動 Spring HTTP。參考 scheduler 是套件可見方法；其 online profile 版本缺少可驗證的定時隔離或來源控制。Synced HTTP、受影響的命令與其他客戶端均會改結果；不拿它們作首次觀測。 | DB-08 保存 void；Spring 排程是否按時接線、以及單靠排程持久化房間 paused，缺獨立可驗證的排程與只讀房狀態能力。 |
| 已確定終局晚到被改寫。 | BE-23 以原席終局後落子，BE-46 以逾期原席同步，BE-26 保護認輸重送；領域 finish 或後續 sync 不能模擬 HTTP 授權。適用原終局的後續操作不能從另一個終局案推定。一併比較定時評估（不得改終局）、離開（只釋位）及發訊（有權終局仍可送）。 | BE-23/46 勝方與七手不改，BE-26 重送勝方不改；新增終局後離開及定時的同前提可讀斷言。 |
| X 聊天已回傳正確，應有逾時才被背景補寫。 | BE-61 仍具資格 A 可追加；BE-62 逾期 B 必須被拒，首讀 savedGame、members 與 GET。候選：只有合約 B4 POST 能作發訊、授權、序號分配及期限評估；GET 只讀訊息，Store.members/moves/savedGame 只取證，Store.sync/assessRooms 與另兩命令可裁定卻無法發訊，已知 Service/Store 無公開聊天執行宣告。切換較小邊界無法保留同一動作。 | 訊息收據、列表、原棋步與原時間可區別錯誤；首讀 timeout 可驗結果，不能證明是聊天自己寫入，缺可停用或可驗證寫入來源的能力。 |
| Y 聊天仍可送，但錯把 away 原玩家視為回來並裁定。 | BE-63 與 BE-64 各用自己原憑證；合約 B4 POST 為唯一同效果，sync 在 Y 會使有資格的 A 返回，assessRooms 維持等候，其餘命令不會送出訊息。GET 及 members 是純讀；先不做任何同步。 | BE-63 的小明時間仍 T+10、結果仍 in_progress、追加一則；BE-64 列表不變、兩席時間不變。Z 的首次作廢若已被排程保存仍無法證明發訊獨立歸因。 |
| 重整或重啟先同步後，掩蓋未持久化的原棋局或訊息。 | BE-31 的 savedGame 首讀排除 sync 才把棋步建回；BE-66 GET 不更改任務結果且跨同一資料庫。瀏覽器 FE-07/08 必須保留，因為只有該層涵蓋憑證跨同頁。 | BE-31 首讀的第 1 手，BE-66 的既有兩則含原序，FE-07 原席與 FE-09 聊天 UI。 |
| 拒絕回應正確，但非法棋步／聊天仍保存。 | BE-10–15 對照 savedGame、BE-53/53–55 GET 唯讀、不先同步；手數或字數合法上下界比較 BE-08、BE-54/52。 | 兩類案均由既有盤面／列表不變斷言識別，不需要新 seam。 |
| 新版本正常顯示後，舊版本仍覆蓋且後續新取樣已修好。 | FE-02 固定到達次序，首次量測舊回應後的畫面，不交付其他輪詢。B3 不觀察 DOM，不能取代。 | FE-02 的兩手及小明回合，原舊盤不可回退。 |
| 收到錯誤回應後，仍新增房外訊息；原成員重複送出訊息索引。 | BE-58 不先讓合法方送出其他訊息，直接 GET 原列表；BE-59 兩收據與首次 GET 比對；BE-60 以兩個不同原操作比較序號集合，不猜並發誰先。 | BE-58 原兩則、BE-59 最後只有一筆第 3 則、BE-60 恰 1 和 2。 |


- 隔離規劃根只有規格、宣告和少量參考程式；正式應用、接線、交易、測試和瀏覽器均待建置驗證。參考 Java 型別與最終 HTTP 合約有差異，HTTP 斷言依合約。
- 同步和背景定時可先確定同一裁定；直接 Store 與首次唯讀觀測可先驗證已保存結果。HTTP 能驗權限及向外結果，但精確歸因需要反查已知各操作或控制排程。B4 沒有已證可獨立執行的聊天 Store；GET 不能代替 POST。
- 合約未規定多重拒絕理由優先序，案例只固定單一錯因或斷言期限與必要業務效果。
- B3 資料錯誤回滾依 plan.md；目前沒有公開且可定位裁定保存中斷點的故障控制證據，無法安排只失敗一次且原子性可重現的整合測試。需要先有可定位的故障控制入口。
- UI 規劃有既有模式與可見操作證據；參考缺完整舊應用規格，無法核對人機選欄策略的細節。

- 覆蓋限制：規劃中的 DB-18/23 用以區別 Store 落子／離開於兩席同時到期可獨立保存作廢；HTTP 另驗兩席到期的拒絕結果、在線與離線對手的資格，並以 BE-37 檢查兩席到期的同步結果。若測試環境無法證明排程順序，不能把 HTTP 最終作廢歸因於某一條命令。B4 同時到期也已有 HTTP 拒絕及首讀裁定規劃，仍受同一歸因限制。
- Store.members 僅回有效席。對於已成功離去的操作者，沒有以當前公開讀取路徑觀察該席最後在線時間的能力，因此 DB-05/19/21 只能檢查對手原在線時間、有效席釋放與結果。B4 的未逾期玩家及仍有效席由其他時序案例檢查非同步不續期。
