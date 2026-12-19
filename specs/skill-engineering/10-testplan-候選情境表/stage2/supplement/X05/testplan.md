# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。公開方法與環境入口參考專案 reference 摘錄。
- **不納入**：
  - 依 spec 排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。所有需求編號均納入。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供建房、原席、開局及落子。 |
| 2 | US2 離線後在期限內續局 | US1 | 使用 US1 已確認的房間與棋步。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用 US1 原房及座位，US2 的原席重整與重啟提供訊息恢復路徑。 |

- 依賴順序與規格優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom；data/data-model.dbml d3_presence | US1、US2 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1～US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1–B4、D1–D4 | JUnit 5、Spring Boot HTTP、直接 Store 與 MySQL 8.4 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1–F4 | Vue 狀態與 Playwright Chromium 多頁整合 | `npm --prefix connect-four/frontend test`、`npm --prefix connect-four/frontend run test:e2e` |

D4 以真 MySQL 上的訊息 HTTP 與跨重啟讀回驗證，參考摘錄未提供訊息 Store 方法簽名。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`OnlineRoomStore.addMember`、`OnlineRoomStore.members` | D1 | 房間或席位未保存 | HTTP 格式 |
| `OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame` | D2 | 棋步、先手或裁定未保存 | 畫面鎖盤 |
| `OnlineRoomStore.members` | D3 | 最後在線未保存、錯誤續期 | 前端提示 |
| `GET /api/online/rooms/{roomId}/messages` 經真 MySQL | D4 | 跨服務重啟遺失訊息 | Store 獨立方法行為 |
| `OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢 | B3、D2、D3 | 無請求時未裁定、期限被更新、評估失敗留下部分結果 | 畫面與輪詢延時 |
| POST /api/online/rooms | B1 | 未發房碼 | 畫面提示 |
| POST /api/online/rooms/join | B1 | 錯誤准入、重複分席 | 畫面提示 |
| POST /api/online/rooms/{roomId}/ready | B1 | 先手錯誤、重複開局 | 準備按鈕 |
| POST /api/online/rooms/{roomId}/moves | B2 | 棋局計算、落子錯誤或重送 | 畫面更新 |
| POST /api/online/rooms/{roomId}/sync | B3 | 逾時、身分或恢復錯誤 | 畫面拒收舊版本 |
| POST /api/online/rooms/{roomId}/leave | B3 | 離房、重送或認輸錯誤 | 認輸文字 |
| POST /api/online/rooms/{roomId}/messages | B4、D4 | 長度、權限與重送錯誤 | 純文字渲染 |
| GET /api/online/rooms/{roomId}/messages | B4、D4 | 順序錯誤、外部身分誤讀 | 畫面樣式 |
| 模式選單與同機／人機對局 | F1 | 既有入口與走棋回歸 | 電腦策略品質 |
| 雙頁線上入房與對局 | F1、F2 | 雙方畫面、晚到狀態、樣式及同步時間 | 資料庫交易回滾 |
| 原頁重整與離開房間 | F3 | 斷線提示、原席續局、認輸與鎖盤 | 持久化時間值 |
| 聊天輸入與訊息清單 | F4 | 純文字渲染及提示 | 資料庫交易原子性 |

## 測試資料與環境

### 環境

- **資料庫**：Testcontainers MySQL 8.4，使用隔離庫 `connect_four_test`。每案例前重建空庫並套用遷移。重啟案例只重啟服務並保留該庫。瀏覽器驗收使用隔離服務 8194、5194。
- **時間**：業務 Clock 固定起點 T＝2026-12-13T00:00:00Z，依案例推進至微秒。未指定時維持當前時刻。受控案例只容許明述的同步或評估，定時接線案例保留自然排程。
- **自然排程**：在線上服務運行背景評估，業務時鐘可控，排程依實際節奏。以新連線持續唯讀觀察，5 秒為測試防卡住上限。
- **交易失敗**：在該房的資料寫入嘗試後、交易提交前出現可恢復的一次資料存取失敗。以獨立正常連線讀取失敗後狀態。恢復時保持同一 MySQL 及原業務時鐘。
- **先手**：預設固定小明；雙筆開局驗證各固定一個玩家，核對其結果傳到雙頁。
- **瀏覽器**：每位訪客一個獨立 Chromium 情境。原頁重整沿用該分頁資格。隔離指定頁面時，依案例控制其他報到時刻。
- **量測時間**：兩頁皆前景及連線、無附加網路延遲；用同一單調時基量測成功回應抵達落子頁面和對手更新。
- **資料記號**：O<n> 是外部操作 UUID，以 `00000000-0000-4000-8000-` 加上補零至 12 位的十進位 n。送 O<n> 即 body 的 operationId；另列 nickname、code、messageText 時為同一 body 欄位。M(n,t,c) 的 body 為 operationId=O<n>、gameId=開局回應的 game.id、turnNumber=t、columnNumber=c。roomId、房碼 C 及會員識別取當次回應。每頁用獨立有效憑證作 Authorization。直接 Store 參數 A、B、R、G 為 O 格式尾碼 0001、0002、0101、0201 的外部 UUID。H1、H2 各為 32 位元組，元素分別全為 1、2。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 房間 | 小明 A 紅席 | 呼叫 createRoom(R, TEST01, A, 小明, H1, T)。 | US1 BE-01 之後 |
| Store 雙席棋局 | 小明 A 紅、小華 B 黃，最後在線 T、T+4 秒，G 有第 1 手第 3 欄 | Store 房間；addMember(R,B,小華,YELLOW,H2,T+4秒)，createGame(R,G,A,T+4秒)，addMove(G,1,3)。 | US1 BE-02 之後 |
| Store 到期房 | 原棋步保留，小明時間 T，小華 T+27 秒 | Store 雙席棋局的獨立房，將小華入房及建局時間改為 T+27 秒。 | US2 BE-29 之後 |
| 等候房 | 小明已開房，C 取建房回應 | 小明對建房送 O1、nickname 小明。 | US1 BE-03 之後 |
| 雙席房 | 小明、小華同房，未準備 | 等候房；小華以 O2、code C、nickname 小華加入。 | US1 BE-04 之後 |
| 單席準備 | 只有小明已準備 | 雙席房；小明對準備送 O4。 | US1 BE-08 之後 |
| 空棋局 | 已開局，小明先手 | 單席準備；小華對準備送 O5。 | US1 BE-09 之後 |
| 一手局 | 第 3 欄底格紅，輪小華 | 空棋局；小明送 M(10,1,3)，時鐘仍為 T。 | US1 BE-11 之後 |
| 滿欄局 | 第 3 欄紅黃交替六顆 | 空棋局按欄序列 333333 下棋，每手 O11 起。 | US1 BE-11 之後 |
| 橫線待成 | 只有指定末手未下 | 空棋局按欄序列 112233 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 上升斜線待成 | 只有指定末手未下 | 空棋局按欄序列 122373347464 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 下降斜線待成 | 只有指定末手未下 | 空棋局按欄序列 766515541424 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 和局待成 | 只有指定末手未下 | 空棋局按欄序列 15677373141347653447237352226442215616556 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 滿盤連四待成 | 只有指定末手未下 | 空棋局按欄序列 42147526473214357577314713335452621561666 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 直線待成 | 只有指定末手未下 | 空棋局按欄序列 121212 下棋，每手 O20 起。 | US1 BE-11 之後 |
| 直線終局 | 小明七手直連四獲勝 | 直線待成；小明送 M(80,7,1)。 | US1 BE-23 之後 |
| 待補位房 | 僅小明未準備 | 單席準備；小華送 O6 離開，保留收據。 | US1 BE-25 之後 |
| 雙頁空局 | 兩頁同一空局，小明先手 | 重做 US1 Journey 的建房、加入與準備。 | US1 FE-01 之後 |
| 雙頁一手局 | 雙頁皆見第 1 欄底格紅 | 雙頁空局；小明落第 1 欄，等雙方確認。 | US1 FE-01 之後 |
| 在線對照局 | 小明、小華分別於 T、T+27 秒最後在線 | 一手局；兩人停止報到，T+27 秒小華用原憑證同步。 | US1 BE-05 之後 |
| 暫停局 | 原局一手；小明、小華分別於 T、T+5 秒在線 | 一手局；T+5 秒由小華同步，小明維持零請求。 | US2 BE-37 之後 |
| 逾期等候局 | 小明 T+30 秒到期，小華 T+40 秒才到期 | 暫停局在 T+10 秒由小華同步後停請求；T+30 秒小明同步取得 paused。 | US2 BE-41 之後 |
| 認輸終局 | 小華獲勝 | 一手局；T+1 秒小明送 O40 離開。 | US2 BE-46 之後 |
| 雙訊息房 | 小明好棋、小華換你，序號 1、2 | 一手局；小明 O51、messageText 好棋，小華 O52、messageText 換你。 | US3 BE-49 之後 |
| 有訊息的直線終局 | 七手直連四及兩訊息 | 直線終局；原席依序送 O51 好棋、O52 換你。 | US3 BE-49 之後 |

欄序列每字一欄，小明先手、兩人交替，手數從 1 起。逐手依重力驗算，終局序列直到末手才有指定裁定。兩個 42 手序列末手分別補第 1、2 欄頂格。30 秒含等於為到期，T+10 秒報到的第二席於 T+40 秒才到期。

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

- 「等於、為、同、相同、維持」比對指定值或輸入前基準。「恰好」為完整集合，有列出順序時按序比對。盤面逐格比對，API 陣列從頂列向下，座標文字以底列為第 1 列。
- HTTP 狀態碼後的識別值以 code 精確比對。畫面文字以可見文字比對。顏色比對計算樣式。停用指控制無法啟動。
- 「2.000 秒內」包含等於，以同一時基量測。房外 0 訊息表示整份回應無訊息項目或內容。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：FE-01。

#### BE-01 房間讀回原席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.addMember`、`OnlineRoomStore.members`
- **意圖**：防止保存後丟失會員。
- **前置條件**：環境「資料庫」。
- **輸入**：createRoom(R,"TEST01",A,"小明",H1,T)，再從另一連線 members(R)。
- **觀測通道**：會員清單。
- **預期輸出**：恰好 A、小明、紅席、未準備。
- **必須不變**：無，房間於本次建立。
- **預期 Red**：清單為空。
- **需求依據**：FR-015

#### BE-02 保存棋步

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止保存後讀不到棋步。
- **前置條件**：Fixture「Store 房間」。
- **輸入**：createGame(R,G,A,T)、addMove(G,1,3)，另開連線 moves(G)。
- **觀測通道**：棋步清單。
- **預期輸出**：恰好 (G,1,3)。
- **必須不變**：無，新棋局。
- **預期 Red**：清單為空。
- **需求依據**：FR-015

#### BE-03 訪客建房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止無可分享房碼。
- **前置條件**：環境「資料庫」。
- **輸入**：小明送 O1、nickname 小明。
- **觀測通道**：建房回應。
- **預期輸出**：201，room.code 非空，members 只有小明，youMemberId 對應其會員識別。
- **必須不變**：無，新房間。
- **預期 Red**：201 但 room.code 為空。
- **需求依據**：FR-001、US1-1

#### BE-04 訪客加入空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止加入者取得房主席位。
- **前置條件**：Fixture「等候房」。
- **輸入**：小華送 O2、code C、nickname 小華。
- **觀測通道**：加入回應。
- **預期輸出**：201，原房且雙席分屬小明小華，youMemberId 對應小華。
- **必須不變**：小明識別與席位相同。
- **預期 Red**：兩人獲同席。
- **需求依據**：FR-001、US1-1

#### BE-05 同步原房

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步取得錯誤的成員。
- **前置條件**：Fixture「雙席房」。
- **輸入**：兩人成員各送無 body 同步。
- **觀測通道**：兩份同步回應。
- **預期輸出**：200，id 同房，youMemberId 各等於原會員。
- **必須不變**：兩席及暱稱相同。
- **預期 Red**：小華讀到小明為自己的會員識別。
- **需求依據**：FR-015

#### BE-06 同時競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止同時加入超收。
- **前置條件**：Fixture「等候房」。
- **輸入**：小華、小美同時送 O2、O3，各自暱稱、同一 C。
- **觀測通道**：兩份回應及小明同步。
- **預期輸出**：一份 201，一份 409 ROOM_FULL，會員恰為兩人。
- **必須不變**：小明席位相同。
- **預期 Red**：兩個 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-07 加入重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止重送無法重播原席位。
- **前置條件**：Fixture「雙席房」。
- **輸入**：小華原樣重送 O2、code C、nickname 小華。
- **觀測通道**：原加入及重送回應。
- **預期輸出**：201，receipt 等於首次。
- **必須不變**：仍是兩個原會員。
- **預期 Red**：重送變成 409 ROOM_FULL。
- **需求依據**：FR-016

#### BE-08 單席準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止一人準備就開局。
- **前置條件**：Fixture「雙席房」。
- **輸入**：小明送 O4。
- **觀測通道**：準備回應。
- **預期輸出**：200，小明 ready true，小華 false，status waiting、game null。
- **必須不變**：兩席相同。
- **預期 Red**：game 非空。
- **需求依據**：FR-003、US1-3

#### BE-09 雙方準備啟動空盤

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止先手不依指定抽籤來源。
- **前置條件**：Fixture「單席準備」。
- **輸入**：小華送 O5，小明同步。在先手分別固定為小明及小華的兩個獨立重置情境各執行一次。
- **觀測通道**：準備回應和同步。
- **預期輸出**：200；同一棋局 42 格皆 null，moveCount 0，兩席已準備，firstMemberId 與 currentMemberId 都等於本情境指定先手。
- **必須不變**：房碼與雙席相同。
- **預期 Red**：固定小華時仍回小明為先手。
- **需求依據**：FR-003、US1-3

#### BE-10 同時準備及重送只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重疊準備建立第二局。
- **前置條件**：Fixture「雙席房」。
- **輸入**：兩人同時送 O4、O5 準備後各原樣重送。
- **觀測通道**：四份回應及雙方同步。
- **預期輸出**：各為 200，重送 receipt 各等於首次；操作回應中所有非空 game.id 及同步 game.id 皆相等。
- **必須不變**：房碼與雙席相同。
- **預期 Red**：回應出現兩個不同的非空 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-11 落在最低空格並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止落子覆蓋已佔格。
- **前置條件**：Fixture「空棋局」。
- **輸入**：小明 M(10,1,3)，小華 M(11,2,3)，雙方同步。
- **觀測通道**：兩次落子回應與同步盤面。
- **預期輸出**：各 200；第一手第 3 欄底格紅，第二手其上一格黃；雙盤相同，moveCount 2、turnNumber 3、輪小明。
- **必須不變**：房間與棋局識別相同。
- **預期 Red**：盤上只剩第 3 欄底格黃棋。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-12 非當前玩家被拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止後手搶先落子。
- **前置條件**：Fixture「空棋局」。
- **輸入**：小華 M(12,1,3)。
- **觀測通道**：拒絕回應及原成員同步。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：200 且新增黃棋。
- **需求依據**：FR-005、US1-5

#### BE-13 過時手數被拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止接受舊手數。
- **前置條件**：Fixture「一手局」。
- **輸入**：小華 M(12,1,3)。
- **觀測通道**：拒絕回應及原成員同步。
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：200 且手數增至 2。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止接受第七顆同欄棋。
- **前置條件**：Fixture「滿欄局」。
- **輸入**：小明 M(19,7,3)。
- **觀測通道**：拒絕回應及原成員同步。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：200 且手數增至 7。
- **需求依據**：FR-005、US1-5

#### BE-15 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止接受越界欄位。
- **前置條件**：Fixture「空棋局」。
- **輸入**：小明 M(12,1,0) 與 M(13,1,8)。
- **觀測通道**：拒絕回應及原成員同步。
- **預期輸出**：各 400 INVALID_COLUMN。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：第 8 欄回 200。
- **需求依據**：FR-005、US1-5

#### BE-16 同時重送同手只換一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止重送同手生效兩次。
- **前置條件**：Fixture「空棋局」。
- **輸入**：小明同時送兩次 M(10,1,3)。
- **觀測通道**：兩份落子回應、雙方同步及 moves(gameId)。
- **預期輸出**：兩份均 200 且 receipt 相等；保存棋步恰有 (原棋局,1,3)，盤面只有第 3 欄底格紅棋，手數 1，下一手 2 且輪小華。
- **必須不變**：棋局識別相同。
- **預期 Red**：存出兩手。
- **需求依據**：FR-004、FR-016、SC-003

#### BE-17 同一操作識別改欄被拒

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止相同操作識別接受不同輸入。
- **前置條件**：Fixture「一手局」。
- **輸入**：小明 M(10,1,4)。
- **觀測通道**：拒絕回應及小華同步。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：200 重播原收據。
- **需求依據**：FR-016

#### BE-18 橫線完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「橫線待成」。
- **輸入**：小明送 M(80,7,4)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 4 欄底起第 1 列，moveCount 7，status finished，result connect_four，winnerMemberId 為 小明的會員識別，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-19 上升斜線完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「上升斜線待成」。
- **輸入**：小明送 M(80,13,4)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 4 欄底起第 4 列，moveCount 13，status finished，result connect_four，winnerMemberId 為 小明的會員識別，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-20 下降斜線完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「下降斜線待成」。
- **輸入**：小明送 M(80,13,4)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 4 欄底起第 4 列，moveCount 13，status finished，result connect_four，winnerMemberId 為 小明的會員識別，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-21 和局完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「和局待成」。
- **輸入**：小華送 M(80,42,1)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 1 欄底起第 6 列，moveCount 42，status finished，result draw，winnerMemberId 為 null，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤連四完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「滿盤連四待成」。
- **輸入**：小華送 M(80,42,2)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 2 欄底起第 6 列，moveCount 42，status finished，result connect_four，winnerMemberId 為 小華的會員識別，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-23 直線完成後裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終手裁定錯誤。
- **前置條件**：Fixture「直線待成」。
- **輸入**：小明送 M(80,7,1)。
- **觀測通道**：落子回應及兩人同步。
- **預期輸出**：200，雙方同盤，lastMove 在第 1 欄底起第 4 列，moveCount 7，status finished，result connect_four，winnerMemberId 為 小明的會員識別，currentMemberId、turnNumber 均為 null。
- **必須不變**：終手前棋子位置及顏色相同。
- **預期 Red**：仍為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-24 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止終局後再加一手。
- **前置條件**：Fixture「直線終局」。
- **輸入**：小華 M(81,8,3)。
- **觀測通道**：回應及小明同步。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：手數變成 8。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-25 候房離開清除剩餘準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.addMember`、`OnlineRoomStore.members`
- **意圖**：防止候房保留已準備狀態。
- **前置條件**：Fixture「單席準備」。
- **輸入**：小華送 O6 離開。
- **觀測通道**：離開回應及 members(roomId)。
- **預期輸出**：200，只剩小明且未準備。
- **必須不變**：小明識別與席位相同。
- **預期 Red**：小明仍準備。
- **需求依據**：FR-007、US1-7

#### BE-26 釋出席位可補入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止空席不能補位。
- **前置條件**：Fixture「待補位房」。
- **輸入**：小美送 O7、code C、nickname 小美。
- **觀測通道**：加入回應。
- **預期輸出**：201，只有小明小美，小美取得已釋出的席位。
- **必須不變**：小明原席未準備。
- **預期 Red**：409 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### BE-27 最後離開關房

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；B1／POST /api/online/rooms/join
- **意圖**：防止關房後房碼仍可加入。
- **前置條件**：Fixture「等候房」。
- **輸入**：小明 O8 離開，小美 O7、code C、nickname 小美加入。
- **觀測通道**：兩份回應。
- **預期輸出**：離開 200、加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，唯一席位於本次釋出。
- **預期 Red**：小美得到 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-28 離開重送保留原收據

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.addMember`、`OnlineRoomStore.members`
- **意圖**：防止離開重送失去原收據。
- **前置條件**：Fixture「待補位房」。
- **輸入**：小華原樣重送 O6。
- **觀測通道**：首次及重送回應與 members(roomId)。
- **預期輸出**：200，receipt 等於首次，room null。
- **必須不變**：僅小明且未準備。
- **預期 Red**：403 ROOM_FORBIDDEN。
- **需求依據**：FR-016

#### FE-01 兩頁從邀請到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／雙頁線上入房與對局
- **意圖**：防止兩頁無法完成同一場直連四。
- **前置條件**：環境「瀏覽器、先手、量測時間」。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱小明並按「建立房間」。
  2. 小華選「線上雙人」，輸入暱稱小華及小明畫面房碼，按「加入房間」。
  3. 兩頁各按「準備」。
  4. 小明落第 1 欄。
  5. 小華、小明輪流落 2、1、2、1、2、1，每手待兩頁顯示同一步再繼續。
- **觀測通道**：兩頁的房碼、席位、盤面、手數、回合、結果及雙方落子控制；第 1 手成功確認回應抵達小明頁面到小華畫面同時更新棋盤及回合的經過時間。
- **預期輸出**：
  1. 小明見房碼、原席與「等待朋友加入」。
  2. 兩頁同房碼、兩個不同的各自席位。
  3. 兩頁同為 42 格空盤與 0 手，僅小明可落子。
  4. 確認後 2.000 秒內，小華頁見第 1 欄底格紅棋、1 手和「輪到你了」，小明欄位停用。
  5. 兩頁皆 7 手，第 1 欄底起四紅，第 2 欄底起三黃，顯示「小明獲勝」，各欄停用。
- **必須不變**：自入房起，兩頁房碼與各自席位相同。
- **預期 Red**：第七手後任一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照晚到不回退

- **類型**：TDD Slice
- **介面／seam**：F1、F2／雙頁線上入房與對局；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止舊 revision 覆蓋新盤。
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：暫留小華 0 手時的同步回應；小明落第 1 欄，先交付含該手的較新回應，確認已顯示再交付舊回應。
- **觀測通道**：小華畫面與兩份同步 revision。
- **預期輸出**：小華仍見第 1 欄底格紅棋、1 手、「輪到你了」。
- **必須不變**：同房及原席。
- **預期 Red**：畫面退回 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 滿房提示

- **類型**：TDD Slice
- **介面／seam**：F1、F2／雙頁線上入房與對局
- **意圖**：防止房滿回應沒有提示。
- **前置條件**：環境「瀏覽器」；依 US1 Journey 前兩步，以小明開房、小華加入，雙方尚未準備。
- **輸入**：小美新頁選「線上雙人」，填小美與原房碼，按「加入房間」。
- **觀測通道**：小美表單及兩個原頁席位。
- **預期輸出**：顯示「房間已滿」。
- **必須不變**：原雙席相同。
- **預期 Red**：小美進入等候畫面。
- **需求依據**：FR-002、US1-2

#### FE-04 同機雙人輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與同機／人機對局
- **意圖**：防止線上模式改動破壞同機輪替。
- **前置條件**：環境「瀏覽器」。
- **輸入**：選「同機雙人」，依序落第 1 欄、第 2 欄。
- **觀測通道**：模式棋盤及回合。
- **預期輸出**：第 1 欄底格紅、第 2 欄底格黃，輪回紅方。
- **必須不變**：無，新局。
- **預期 Red**：第二手沒有黃棋。
- **需求依據**：FR-017、US1-8

#### FE-05 電腦回合結束可繼續

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與同機／人機對局
- **意圖**：防止電腦走棋後玩家無法操作。
- **前置條件**：環境「瀏覽器」。
- **輸入**：選「人機對戰」，玩家落第 1 欄後等電腦走棋。
- **觀測通道**：棋盤、席位及欄位。
- **預期輸出**：雙方各有一手，電腦走棋時欄位停用，之後可繼續。
- **必須不變**：無，新局。
- **預期 Red**：電腦落子後欄位仍停用。
- **需求依據**：FR-017、US1-8

#### FE-06 指定線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／雙頁線上入房與對局
- **意圖**：防止棋色與樣式不符。
- **前置條件**：Fixture「雙頁空局」。
- **輸入**：小明落第 1 欄，小華落第 2 欄。
- **觀測通道**：背景、棋子、文字計算樣式。
- **預期輸出**：背景 #0B1630、紅 #F76472、黃 #FFD15C、字體順序 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：既有背景與字體不因落子改變。
- **預期 Red**：紅黃兩顆棋變成同色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：FE-07。

#### BE-29 讀回原在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.members`
- **意圖**：防止重啟後遺失最後在線時間。
- **前置條件**：Fixture「Store 雙席棋局」。
- **輸入**：保持同一 MySQL，重建 Store 連線後呼叫 members(R)。
- **觀測通道**：新連線會員清單。
- **預期輸出**：A、B 的 lastSeenAt 分別等於 T、T+4 秒。
- **必須不變**：會員識別、暱稱與席位相同。
- **預期 Red**：A 的時間變成讀取時刻。
- **需求依據**：FR-011、FR-015

#### BE-30 無請求評估先提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止沒有輪詢時不裁定。
- **前置條件**：Fixture「Store 到期房」。
- **輸入**：固定 Clock 為 T+30 秒，直接呼叫 assessRooms(Clock)，先用新連線 savedGame(R)、members(R)、moves(G) 讀取；期間零 sync、零落子、零離開。
- **觀測通道**：三個 Store 唯讀回傳。
- **預期輸出**：savedGame 的 result 為 timeout、winner 等於 B。
- **必須不變**：原棋局 G、首手 A、既有棋步、兩席 lastSeenAt 原值。
- **預期 Red**：savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 雙方皆到期的定時評估作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止雙方皆到期仍等待或誤給勝方。
- **前置條件**：Fixture「Store 雙席棋局」。
- **輸入**：Clock 到 T+34 秒，呼叫 assessRooms(Clock)；不發 HTTP 請求。
- **觀測通道**：savedGame(R)、members(R)、moves(G)。
- **預期輸出**：result void，winner null。
- **必須不變**：一手棋步與雙方既有 lastSeenAt 相同。
- **預期 Red**：result timeout 且有勝方。
- **需求依據**：FR-010、US2-4

#### BE-32 定時評估在兩個期限之間保留等待

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止一方到期時把尚未到期的離線者判勝。
- **前置條件**：Fixture「Store 雙席棋局」。
- **輸入**：Clock 到 T+30 秒，呼叫 assessRooms(Clock)，以 Store 唯讀讀回；不發 HTTP 請求。
- **觀測通道**：savedGame(R)、members(R)。
- **預期輸出**：棋局 result 仍為 in_progress、winner null。
- **必須不變**：雙方原 lastSeenAt 相同。
- **預期 Red**：result timeout 且 B 被判勝。
- **需求依據**：FR-010、US2-4

#### BE-33 定時裁定失敗回滾房交易

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止儲存錯誤留下部分裁定。
- **前置條件**：Fixture「Store 到期房」；環境「交易失敗」。
- **輸入**：Clock 固定 T+30 秒，令該房評估在寫入後、提交前發生一次資料存取錯誤，走 assessRooms(Clock)；錯誤後、恢復前從獨立連線讀取。
- **觀測通道**：評估呼叫的失敗、savedGame(R)、members(R)、moves(G)。
- **預期輸出**：這次裁定未提交，讀回 result in_progress、winner null。
- **必須不變**：原棋局與棋步、兩席 lastSeenAt 相同。
- **預期 Red**：失敗後已讀到 timeout。
- **需求依據**：FR-010、FR-015、FR-016

#### BE-34 定時評估重試用原在線時間裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止回滾後重試以錯誤新期限判定。
- **前置條件**：Fixture「Store 到期房」；環境「交易失敗」。
- **輸入**：在 T+30 秒評估時出現一次提交前失敗，依上一案例唯讀確認原始值；恢復寫入後 Clock 固定 T+31 秒再呼叫 assessRooms(Clock)，中間零 sync。
- **觀測通道**：savedGame(R)、members(R)、moves(G)。
- **預期輸出**：result timeout，winner B；兩席仍以原時間判定。
- **必須不變**：原棋步與時間 T、T+27 秒相同。
- **預期 Red**：重試後仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016

#### BE-35 主動定時路徑接上應用時鐘

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止應用排程沒有提交應到期的房間。
- **前置條件**：Fixture「在線對照局」；環境「自然排程」。
- **輸入**：將時間從 T+27 推到 T+30 秒，不發任何 HTTP 命令，也不直接呼叫評估。等待背景評估，先用另一連線反覆讀 savedGame(roomId)，至判定等待上限。
- **觀測通道**：savedGame(roomId)、moves(gameId)、members(roomId) 的獨立讀取。
- **預期輸出**：先於任何同步讀到 timeout，勝方等於小華。
- **必須不變**：一手棋步與登記時間 T、T+27 秒。
- **預期 Red**：到觀測上限仍是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-36 未到 5 秒仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止暫離判定提早。
- **前置條件**：Fixture「一手局」。
- **輸入**：T+4.999999 秒由小華同步。
- **觀測通道**：同步回應。
- **預期輸出**：200、playing，小明 presence online，下一手 2。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：status paused。
- **需求依據**：FR-009

#### BE-37 正好 5 秒暫停

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止暫離門檻漏掉等於 5 秒。
- **前置條件**：Fixture「一手局」。
- **輸入**：T+5 秒由小華同步。
- **觀測通道**：同步回應。
- **預期輸出**：200、paused，小明 presence away，裁定 in_progress。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：status playing。
- **需求依據**：FR-009、US2-2

#### BE-38 暫停時拒絕仍在線者落子

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止暫停期間可落子。
- **前置條件**：Fixture「暫停局」。
- **輸入**：T+5 秒小華 M(30,2,2)。
- **觀測通道**：落子回應及同步盤面。
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：棋盤、手數及結果與輸入前相同。
- **預期 Red**：200 且手數為 2。
- **需求依據**：FR-009、US2-2

#### BE-39 30 秒前最後微秒仍可續局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止有效重連提早過期。
- **前置條件**：Fixture「在線對照局」。
- **輸入**：小明在 T+29.999999 秒以原憑證同步。
- **觀測通道**：同步回應。
- **預期輸出**：200、playing，canAct true，youMemberId 為小明原會員，小明 presence online，仍輪小華。
- **必須不變**：房間及兩席、原盤、下一手 2。
- **預期 Red**：paused 或小明不再有權操作。
- **需求依據**：FR-010、FR-011、US2-3

#### BE-40 正好 30 秒且對手在線

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；D3／`OnlineRoomStore.members`
- **意圖**：防止等於 30 秒的返回續期。
- **前置條件**：Fixture「在線對照局」；手動推進時間，隔離自然排程。
- **輸入**：T+30 秒由小明先同步，再以 members(roomId) 讀回時間。
- **觀測通道**：同步回應、members(roomId)。
- **預期輸出**：200、finished，result timeout，勝方小華，canAct false，小明 presence expired。
- **必須不變**：一手棋盤、兩席原時間 T、T+27 秒相同。
- **預期 Red**：小明被續期且遊戲回到 playing。
- **需求依據**：FR-010、US2-4

#### BE-41 對手仍離線時先等候

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；D3／`OnlineRoomStore.members`
- **意圖**：防止尚在期限的離線對手被提前判勝。
- **前置條件**：Fixture「暫停局，在 T+10 秒小華同步後停止兩人報到」。
- **輸入**：T+30 秒小明同步。
- **觀測通道**：同步回應及 members(roomId)。
- **預期輸出**：200、paused、in_progress，勝方 null，小明 expired 且 canAct false，小華 away。
- **必須不變**：原盤；原在線時間 T、T+10 秒相同。
- **預期 Red**：房間直接判小華勝。
- **需求依據**：FR-010、US2-4

#### BE-42 尚未到期的對手回來獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止對手返回後仍卡在等待。
- **前置條件**：Fixture「逾期等候局」。
- **輸入**：小華於 T+39.999999 秒用原憑證同步。
- **觀測通道**：同步回應與 savedGame(roomId)。
- **預期輸出**：200、finished、timeout，勝方小華；持久裁定相同。
- **必須不變**：原棋步與棋局識別相同。
- **預期 Red**：仍 paused、沒有勝方。
- **需求依據**：FR-010、US2-4

#### BE-43 等候至對手也正好到期

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止第二人等於期限仍可續局。
- **前置條件**：Fixture「逾期等候局」。
- **輸入**：小華在 T+40 秒用原憑證同步。
- **觀測通道**：同步回應與 savedGame(roomId)。
- **預期輸出**：200、finished、void、勝方 null、canAct false，持久裁定相同。
- **必須不變**：原盤與棋局識別相同。
- **預期 Red**：playing 或將小華判勝。
- **需求依據**：FR-010、US2-4

#### BE-44 服務重啟取回盤面和期限

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；D3／`OnlineRoomStore.members`
- **意圖**：防止重新啟動把期限與棋局重設。
- **前置條件**：Fixture「在線對照局」。
- **輸入**：T+28 秒關閉並重啟 HTTP，保留資料庫及同一時間來源；T+29 秒小明以原憑證同步。
- **觀測通道**：重啟前的快照、重啟後首次同步與首個同步前的 members(roomId)。
- **預期輸出**：重啟後首個同步前時間為 T、T+27 秒；同步 200，playing，仍為原房、原會員、原棋局、1 手且下一手為小華。
- **必須不變**：原棋盤、房間及座位、結果 in_progress 相同。
- **預期 Red**：缺少原棋步或不同棋局識別。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-45 房碼不能取代原座位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止持房碼的外部訪客可取得原座位。
- **前置條件**：Fixture「暫停局」。
- **輸入**：小美用自己的新憑證 O7、C、小美加入，再對原房送無 body 的同步。
- **觀測通道**：兩份回應以及原房唯讀會員。
- **預期輸出**：加入被拒，sync 403 ROOM_FORBIDDEN，沒有原席位或房間快照。
- **必須不變**：原會員識別及席位相同。
- **預期 Red**：加入回 201 並取得小明席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-46 主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；B3／POST /api/online/rooms/{roomId}/sync；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止對局離開未判對手勝。
- **前置條件**：Fixture「一手局」。
- **輸入**：T+1 秒小明送 O40 離開，小華同步。
- **觀測通道**：離開回應、同步及 savedGame(roomId)。
- **預期輸出**：離開 200，finished、resignation、勝方小華，currentMemberId 和 turnNumber null，持久裁定相同。
- **必須不變**：一手棋位置與手數相同。
- **預期 Red**：棋局仍為 in_progress。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-47 終局重啟與逾期返回均不改裁定

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；B3／POST /api/online/rooms/{roomId}/leave；B3、D2、D3／`OnlineRoomStore.assessRooms(Clock)`、線上應用自然排程、Store 唯讀查詢；D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.moves`、`OnlineRoomStore.savedGame`；D3／`OnlineRoomStore.members`
- **意圖**：防止後續評估覆蓋已確定結果。
- **前置條件**：Fixture「認輸終局」。
- **輸入**：保持同一資料庫於 T+35 秒重啟 HTTP，小華同步；小華再以 O41 離開。
- **觀測通道**：savedGame(roomId)、members(roomId) 及同步回應。
- **預期輸出**：重啟後同步仍顯示 resignation、勝方小華；後續離開未改持久裁定。
- **必須不變**：原棋步、勝方與結果相同。
- **預期 Red**：結果被改寫成 void。
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### BE-48 逾期原身分不可用新操作

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/sync；D3／`OnlineRoomStore.members`
- **意圖**：防止失去資格仍可操作。
- **前置條件**：Fixture「逾期等候局」。
- **輸入**：T+31 秒小明送 M(41,2,2)，再同步。
- **觀測通道**：落子回應、同步及 members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED；同步顯示 expired、canAct false。
- **必須不變**：原盤及小明時間 T。
- **預期 Red**：落子回 200。
- **需求依據**：FR-009、FR-010、FR-016

#### FE-07 隔離一頁後確認續局或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／原頁重整與離開房間
- **意圖**：防止斷線後無法依原身份及期限繼續。
- **前置條件**：環境「瀏覽器、時間、先手」。
- **輸入**：
  1. 建立兩間獨立雙頁空局，各由小明下第 1 欄。
  2. 兩房從 T 起隔離小明的連線；T+5 秒小華同步並嘗試操作第 2 欄。
  3. 第一房 T+8 秒小華同步、T+9 秒恢復小明的原頁連線並重整。
  4. 第二房讓小華在 T+27 秒仍在線，T+30 秒更新畫面，再讓小明重整返回。
- **觀測通道**：兩房頁面的房碼、座位、棋盤、手數、回合、狀態及欄位。
- **預期輸出**：
  1. 各自兩頁均見 1 手、第 1 欄底格紅、小華回合。
  2. 兩房小華均見「等待重連」、各欄停用，仍 1 手。
  3. 第一房小明回原房原席，兩頁維持 1 手，只有小華能走棋。
  4. 第二房兩原頁均顯示小華因對手逾時獲勝，棋盤鎖定。
- **必須不變**：隔離後各房原棋步位置與手數相同。
- **預期 Red**：第一房重整回空盤。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-08 認輸結果同步到對手

- **類型**：TDD Slice
- **介面／seam**：F3／原頁重整與離開房間
- **意圖**：防止主動離開後對手仍可行棋。
- **前置條件**：Fixture「雙頁一手局」。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華畫面、棋盤及落子控制。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：第 1 欄底格紅棋，1 手。
- **預期 Red**：小華仍可點第 2 欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：FE-09。

#### BE-49 傳訊不動棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止送訊息改變回合。
- **前置條件**：Fixture「一手局」。
- **輸入**：小明送 O51、messageText 好棋。
- **觀測通道**：送出回應及雙方同步。
- **預期輸出**：200，receipt.message 暱稱為小明、messageText 為好棋；雙方快照同一訊息。
- **必須不變**：原盤、下一手及行棋者皆相同。
- **預期 Red**：下一手改回小明。
- **需求依據**：FR-012、US3-1

#### BE-50 原席雙方按序讀取

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止兩個席位取得不同順序。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：兩席各發 GET messages。
- **觀測通道**：兩份讀取回應。
- **預期輸出**：均 200，messages 依序為序號 1 小明「好棋」、序號 2 小華「換你」，發訊者各為其原識別。
- **必須不變**：原訊息文字及順序相同。
- **預期 Red**：一頁得到相反順序。
- **需求依據**：FR-012、SC-005、US3-1

#### BE-51 重啟後訊息與終局一起保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages；B3／POST /api/online/rooms/{roomId}/sync；D4／`GET /api/online/rooms/{roomId}/messages` 經真 MySQL
- **意圖**：防止讀回終局時丟掉既有訊息。
- **前置條件**：Fixture「有訊息的直線終局」。
- **輸入**：同資料庫重啟，原兩席同步及讀訊。
- **觀測通道**：同步和 GET 回應。
- **預期輸出**：兩頁讀回相同的原兩則訊息、發訊者與順序。
- **必須不變**：原房席位、棋局、七步及結果相同。
- **預期 Red**：訊息清單為空。
- **需求依據**：FR-015、SC-004、US3-1

#### BE-52 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止持房碼的外部訪客讀得到訊息。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小美持房碼 C 但用自己的憑證讀取本房訊息。
- **觀測通道**：訪客回應及原席讀訊。
- **預期輸出**：403 ROOM_FORBIDDEN，整份回應沒有任何房內訊息。
- **必須不變**：原順序與內容相同。
- **預期 Red**：收到任何房內訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-53 房外發送被拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訪客寫入房內聊天。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小美送 O53，messageText 你好。
- **觀測通道**：訪客回應及原席讀訊。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原兩筆及順序相同。
- **預期 Red**：新增第 3 筆。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-54 純空白被拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止空白內容入列。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小明送 O53、messageText 為兩個半形空格。
- **觀測通道**：送出回應及原席讀訊。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原兩筆及順序相同。
- **預期 Red**：200 且新增空格訊息。
- **需求依據**：FR-013、US3-2

#### BE-55 101 碼位被拒

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止超長內容入列。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小明送 O54、messageText 為 101 個「好」。
- **觀測通道**：送出回應及原席讀訊。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原兩筆及順序相同。
- **預期 Red**：200 且新增第三筆。
- **需求依據**：FR-013、US3-2

#### BE-56 100 個非 BMP 碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B4、D4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止用 UTF-16 單元計數誤拒合法訊息。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小明送 O55、messageText 為 100 個「🙂」。
- **觀測通道**：送出及原席讀訊。
- **預期輸出**：200，第三筆文字恰為原 100 個 Unicode 碼位。
- **必須不變**：原兩筆及順序相同。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013

#### BE-57 同時重送一則訊息只落一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages；B4、D4／GET /api/online/rooms/{roomId}/messages；D4／`GET /api/online/rooms/{roomId}/messages` 經真 MySQL
- **意圖**：防止重送多出一筆訊息。
- **前置條件**：Fixture「雙訊息房」。
- **輸入**：小明同時送兩次 O56、messageText 你好。
- **觀測通道**：兩份送出回應及雙席讀訊。
- **預期輸出**：均 200、receipt 相等；雙方清單皆恰新增第 3 筆「你好」。
- **必須不變**：原兩筆及順序相同。
- **預期 Red**：清單出現兩筆「你好」。
- **需求依據**：FR-012、FR-016

#### FE-09 房內傳訊、房外拒絕與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天輸入與訊息清單；F3／原頁重整與離開房間
- **意圖**：防止原頁重整丟失既有聊天。
- **前置條件**：Fixture「雙頁一手局」；另開小美獨立頁面。
- **輸入**：
  1. 小明輸入「好棋」並傳送。
  2. 小華輸入「換你」並傳送。
  3. 小美持房碼 C，用自己的分頁身份請求讀取原房訊息。
  4. 小明在 30 秒內重整原頁。
- **觀測通道**：兩原頁的訊息清單、盤面、回合、房碼席位及小美頁面的讀取回應。
- **預期輸出**：
  1. 兩頁見小明「好棋」一則。
  2. 兩頁依序見小明「好棋」、小華「換你」。
  3. 小美讀取被拒且得到 0 則房內訊息。
  4. 小明回原房原席，原訊息、發訊者及順序保留。
- **必須不變**：步驟 1～4 的盤面仍是第 1 欄底格紅棋、1 手、輪小華。
- **預期 Red**：重整後清單顛倒順序。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記符號按純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與訊息清單
- **意圖**：防止訊息被解讀為標記。
- **前置條件**：Fixture「雙頁一手局」。
- **輸入**：小明輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華聊天清單的渲染文字。
- **預期輸出**：訊息文字等於含尖括號的原字串 `<b>將軍</b>`。
- **必須不變**：原盤與回合相同。
- **預期 Red**：只顯示「將軍」而尖括號消失。
- **需求依據**：FR-014、US3-3

#### FE-11 空白回饋

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與訊息清單
- **意圖**：防止純空白被拒卻未說明。
- **前置條件**：Fixture「雙頁一手局」。
- **輸入**：小明輸入兩個半形空格並傳送。
- **觀測通道**：輸入區提示及訊息清單。
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：原空白草稿及原清單相同。
- **預期 Red**：沒有提示。
- **需求依據**：FR-013、US3-2

#### FE-12 超長回饋

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與訊息清單
- **意圖**：防止超長被拒卻未說明。
- **前置條件**：Fixture「雙頁一手局」。
- **輸入**：小明輸入 101 個「好」並傳送。
- **觀測通道**：輸入區提示及訊息清單。
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：原草稿及原清單相同。
- **預期 Red**：沒有提示。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機兩個前景連線頁面，確認到對手更新 ≤ 2 秒 | Acceptance Journey | FE-01 | 可直接斷言單次硬門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-03、BE-04、FE-01 |
| FR-002 | US1 | BE-06、BE-27、FE-03 |
| FR-003 | US1 | BE-08、BE-09、BE-10、FE-01 |
| FR-004 | US1 | BE-11、BE-16、FE-01、FE-02 |
| FR-005 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-24 |
| FR-006 | US1 | BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-25、BE-26、BE-27 |
| FR-008 | US2 | BE-46、BE-47、FE-08 |
| FR-009 | US2 | BE-36、BE-37、BE-38、BE-48、FE-07 |
| FR-010 | US2 | BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-47、BE-48、FE-07 |
| FR-011 | US2、US3 | BE-29、BE-39、BE-44、BE-45、FE-07、FE-09 |
| FR-012 | US3 | BE-49、BE-50、BE-57、FE-09 |
| FR-013 | US3 | BE-52、BE-53、BE-54、BE-55、BE-56、FE-09、FE-11、FE-12 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | BE-01、BE-02、BE-05、BE-29、BE-30、BE-33、BE-34、BE-35、BE-44、BE-46、BE-47、BE-51、FE-09 |
| FR-016 | US1、US2、US3 | BE-06、BE-07、BE-10、BE-16、BE-17、BE-24、BE-28、BE-33、BE-34、BE-45、BE-47、BE-48、BE-53、BE-57 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-16 |
| SC-004 | US3 | BE-51、FE-09 |
| SC-005 | US3 | BE-50、BE-52、FE-09 |

- FR-005、FR-007、FR-016、SC-003 由後端斷言拒絕、席位與交易結果，前端操作可能在送出前即被阻止。FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 由前端觀察對應的純文字渲染、既有模式、樣式、雙頁全程與耗時。

## 風險與未涵蓋

- BE-35 驗證線上應用的排程及時鐘接線。評估後的第一個觀測使用 Store 唯讀，因同步本身會觸發評估，可能掩蓋接線缺漏。
- 參考提供棋局、棋步及在線紀錄的唯讀入口。房間狀態與 revision 的唯讀入口、可恢復的資料存取失敗控制點，以及排程可否隔離仍需在實作時驗證。回滾案例先查可讀取的原裁定、時間及棋步，若要斷言整房回滾，需有可觀測的唯讀結果。
- 未提供 D4 公開 Store 介面及完整電腦對手策略，D4 經真資料庫 HTTP 驗證，電腦模式測入口和走棋循環。2 秒門檻限指定本機條件。
