# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`
- **不納入**：
  - 公開配對、會員、排行、技能、線上再戰、單方重開、跨裝置接管及歷史清單均在 spec 的 Out of Scope，首版無對應功能。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、席位及棋局為後續前置 |
| 2 | US2 離線後在期限內續局 | US1 | 用原房和已確認棋步驗證續局及裁定 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 需要既有席位、棋局、同步及逾期讀取資格 |

- 每案重建前置資料，開發順序只約束公開邊界的可用性。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O1、O3、O5 | US1 | 畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §2–5 O2 | US1 | 畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O3 | US2 | 畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3–5 O4 | US3 | 畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom；`plan.md` B3 定時交易 | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、真 MySQL Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 畫面 | F1、F2、F3、F4 | Playwright Chromium 雙頁及單頁，Node 狀態測試可支援版本控制 | `npm --prefix connect-four/frontend run test:e2e` |

實作位置依 `plan.md` 的 Source Code。瀏覽器驗收連真 HTTP。版本排序案例透過公開同步回應控制到達順序。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`members` | D1、D3 | 席位或時間未保存、重播座位重複 | Bearer 解析 |
| `OnlineRoomStore.ready`、`play`、`moves`、`savedGame` | D1、D2、D3 | 未提交開局、棋步及裁定，拒絕後污染資料 | HTTP 錯誤映射 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms` | D1、D2、D3 | 續期、離席及定時裁定的交易結果 | 上層授權或收據組裝、排程接線 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、準備、操作重送與 HTTP 授權 | 畫面承接 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 違法棋步、輪替、結果及重播 | 只有畫面才發生的回退 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原身分、暫停、結果、離席及重播 | 有背景寫入時單次請求的寫入歸因 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 訊息授權、順序、重播、持久化 | 顯示是否為文字，背景裁定寫入歸因 |
| 模式選單、等候房、欄按鈕與結果 | F1、F2 | 入口及棋盤操作、舊回應回退 | 資料庫交易來源 |
| 離房、斷線通知、原分頁重整 | F3 | 斷線與原席位復原體驗 | 門檻裁定的精確寫入者 |
| 房內聊天與清單 | F4 | 順序、暱稱、文字及錯誤回饋 | 交易原子性 |

公開 Store 簽名與 SELECT 觀測取自 `research.md` §3 及其摘錄。直接以隔離資料庫連線建立 Store 可避開應用啟動與排程。各 Store 操作在對應案例才實作可用，HTTP、畫面、排程接線也是待建能力。`OnlineRoom.evaluate/checkIn/play/resign/finish` 只做領域判斷；`createGame/addMove` 等低階寫入無等價的原身分、期限與收據效果。服務公開方法雖接 Authorization，摘錄缺完整建構或組裝證據，不能據以獨立啟動有等價交易的服務。案例與風險列出各情境的寫入歸因界線。

## 測試資料與環境

### 環境

- **資料庫**：各案例從已套用遷移的空白 MySQL 8.4 `connect_four_test` 開始，隔離案例間房間及收據。重啟案例在同一案例內保留資料庫，重建 HTTP 服務。依 `research.md` §3–4 的隔離連線及重啟證據。
- **時間**：受控時鐘初始 T0 = 2026-12-13T00:00:00Z。T+n 表示同一時鐘往前 n 秒，4.999999 與 29.999999 均保留微秒。Store 單獨執行時時間以公開命令的 Instant 或 Clock 傳入。HTTP 受控時鐘接線須先實作並核對，不以固定等待代替。休眠或停服後時鐘仍依案例推進。
- **先手**：基準抽籤選第一席小明，覆蓋另一分支時指定第二席。瀏覽器確定性場景須使用同一可控先手。兩位的席色讀自准入結果。
- **頁面**：每案新開各自獨立 Chromium 情境，測試 5194／8194。速度案例保持兩頁前景連線，無額外網路延遲，使用共同單調時間軸。隔離玩家時阻斷該頁對房間服務 requests，恢復時才重新允許。
- **識別**：小明 A、小華 B、小美 C、小傑 D，各用自己獨立的高熵分頁憑證；HTTP 用 Authorization，Store 用該憑證的 tokenHash。O1～O9 代表每案產生的彼此不同 UUID；未另指定的 operationId 每個新操作各取一個 UUID，明示重送才重用。Store 命令傳原目標及具體輸入對應的標準化 requestHash，重送則沿用原值。Store 建房在呼叫者建立 UUID 時用此案新 UUID 及房碼 K7M4PX；HTTP 用回應的房碼。席位 ID、gameId 取自成功回應，Store 同義識別取自回傳值。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 空房資料 | 無房、無席位 | 環境「資料庫」 | US1 第一案 |
| Store 開局 | T0，小明先手，空盤 | `registerRoom` 小明及 K7M4PX，`joinRoom` 小華；`ready` 依序小明、小華，兩者使用各自憑證摘要及不同操作摘要 | US1 DB-02 之後 |
| 等候雙席 | T0，小明、小華，未準備 | 小明 `POST /api/online/rooms`，body 暱稱「小明」；小華 `POST /api/online/rooms/join`，body 房碼用前一回應的 code、暱稱「小華」 | US1 BE-02 之後 |
| 開局空盤 | T0，小明先手，下一手 1 | 等候雙席，兩人依序 `POST /api/online/rooms/{roomId}/ready` | US1 BE-04 之後 |
| 一手盤 | T0，小明第 1 手第 1 欄，小華當前 | 開局空盤，小明 `POST /api/online/rooms/{roomId}/moves`，body 為原 gameId、turnNumber 1、columnNumber 1 | US1 BE-05 之後 |
| Store 一手盤 | T0，小明第 1 手第 1 欄，小華當前 | Store 開局後 `play` 小明、手 1、欄 1、T0 | US1 DB-03 之後 |
| HTTP 小華仍在線 | T+30，小明到期，小華上次在線 T+29 | 一手盤；T+29 由小華 `POST /api/online/rooms/{roomId}/sync`，再推至 T+30 | US1 BE-06 之後 |
| HTTP 小華暫離 | T+30，小明到期，小華上次在線 T+10 | 一手盤；T+10 由小華 `POST /api/online/rooms/{roomId}/sync`，再推至 T+30 | US1 BE-06 之後 |
| Store 小華仍在線 | T+30，小明到期，小華上次在線 T+29 | Store 一手盤；T+29 以小華執行 `sync`，再推至 T+30 | US2 DB-04 之後 |
| Store 小華暫離 | T+30，小明到期，小華上次在線 T+10 | Store 一手盤；T+10 以小華執行 `sync`，再推至 T+30 | US2 DB-04 之後 |
| 雙頁開局 | 小明、小華同房，小明先手 | 各從「線上雙人」進入，小明建立，小華輸入回應房碼加入，雙方按「準備」 | US1 FE-01 之後 |
| 有訊息的一手盤 | T0，棋盤一手，唯有小明的「你好」 | 一手盤；小明 `POST /api/online/rooms/{roomId}/messages`，O1、messageText「你好」 | US3 BE-35 之後 |

行棋序列從空盤起以手數 1 起算，奇數小明、偶數小華，送出 `gameId`、`turnNumber`、`columnNumber` 及 operationId，前置的連續落子都在 T0。列號由底起算。直勝為 1,2,1,2,1,2,1；橫勝為 1,1,2,2,3,3,4；升斜勝為 1,2,2,3,4,3,3,4,5,4,4，另一斜向把每欄 c 換作 8−c。滿盤和局為 3,1,4,4,7,1,1,7,2,5,3,6,4,2,3,6,5,3,4,3,4,4,6,5,1,7,1,7,7,5,6,2,6,2,2,5,2,7,3,6,5,1；滿盤才連四為 5,5,7,1,7,4,4,7,1,5,1,4,6,2,6,7,5,5,2,7,3,3,2,3,5,2,6,2,3,1,3,2,4,3,1,4,1,6,6,6,4,7（第 42 手小華勝）。兩條滿盤棋譜逐手依重力驗算，前 41 手皆無勝、末手各為無連線／連四。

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

- 欄位值、狀態碼、數量與時間採精確相等，另有明示不等式時採指定的界線；「仍」比對輸入前記錄的值。只檢查列出的欄位。
- 棋步與訊息清單按手數或序號逐項比對；成員以 id 辨識且無順序要求。「同盤」逐格比對六列七欄；「僅」限制列出的變更或項目。空盤 42 個 null。
- 「同收據」比對收據物件全部欄位，不含外層 room；回應不含訊息指無該房任何訊息內容或訊息項目。「看到」及「無」查頁面可見文字或指定元素；「鎖盤」指七欄都不能操作。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：由 FE-01 驗證

#### DB-01 建房提交原席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止建房回原席卻未保存
- **前置條件**：空房資料
- **輸入**：`registerRoom` 用 K7M4PX、小明、O1、T0；同一組參數再送一次
- **觀測通道**：兩次回傳及新連線 `members(roomId)`
- **預期輸出**：兩次同 roomId、memberId、原收據；只讀到小明原席、未準備、最後在線 T0
- **必須不變**：無，輸入前沒有席位
- **預期 Red**：重播多一席或新連線讀不到小明
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 雙準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.joinRoom`、`ready`、`savedGame`
- **意圖**：防止重複準備建立新局
- **前置條件**：空房資料；以 DB-01 方式建房
- **輸入**：小華 `joinRoom(K7M4PX, 小華的成員 UUID, 小華, B 憑證摘要, O2, 加入摘要, T0)`；小明 O3、小華 O4 依序 `ready`，再重播小華 O4
- **觀測通道**：加入和準備回傳；每次準備後 `savedGame(roomId)`
- **預期輸出**：小華獲第二席。第一次準備後無棋局；第二次有唯一棋局、先手小明、無棋步；重播同收據
- **必須不變**：重播前後已開棋局同 id 及同棋步清單
- **預期 Red**：第一次已開局或重播取得不同 gameId
- **需求依據**：FR-003、FR-016、US1-3

#### DB-03 同一手只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`moves`
- **意圖**：防止同一操作提交兩手
- **前置條件**：Store 開局
- **輸入**：小明以 O5、手 1、欄 1、原 gameId、T0 並行發出兩次 `play`，各自連線，憑證與請求摘要相同
- **觀測通道**：兩次回傳與完成後 `moves(gameId)`
- **預期輸出**：兩次同收據；保存恰好一手 (1,1)，小華是下一位、下一手 2
- **必須不變**：原 gameId、先手小明
- **預期 Red**：兩次回傳不同棋步或保存兩手
- **需求依據**：FR-005、FR-016、SC-003

#### BE-01 建房回第一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房不交付房碼與第一席
- **前置條件**：空房資料
- **輸入**：小明以 O1、nickname「小明」建房，原樣再送
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次 201、同收據，room.code 非空、同房同席、只有小明
- **必須不變**：重送前後第一席不變
- **預期 Red**：重送獲不同房碼
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 依房碼加入原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止加入重播占用新席
- **前置條件**：空房資料；小明用 O1 建房
- **輸入**：小華以 O2、nickname「小華」、房碼取小明回應加入；原樣再送
- **觀測通道**：兩次回應
- **預期輸出**：兩次 201、同收據，與小明同房；會員恰好兩人、不同席色，小華 youMemberId 為加入席
- **必須不變**：小明仍在原席
- **預期 Red**：重播改變小華席位
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩位訪客各取得唯一空席
- **前置條件**：空房資料；小明以 O1 建房
- **輸入**：小華 O2、小美 O3 各以自己暱稱及該房碼同時加入，等兩個回應皆結束
- **觀測通道**：兩個回應、`members(roomId)`
- **預期輸出**：恰一筆 201、其成員 id 持久化，另一筆 409 ROOM_FULL；原房只有房主和成功者
- **必須不變**：小明 id 及席色
- **預期 Red**：兩筆 201 或失敗者也占席
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 最後一席準備後才開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備未齊就開局
- **前置條件**：等候雙席；用兩間獨立房分別指定一、二席為先手
- **輸入**：小明 O3、小華 O4 準備，原樣再送 O4，另以 O5 再準備
- **觀測通道**：HTTP 回應及 `savedGame(roomId)`
- **預期輸出**：首回 200、只小明 ready=true、game=null；次回 200、空盤、指定先手為 currentMemberId、turnNumber=1；O4 重播同收據；O5 後仍只原局
- **必須不變**：重送前後先手、空盤及 gameId 相同
- **預期 Red**：首回已開局、次回先手固定錯席或新 O5 開出另一局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-05 合法落子更新位置與回合

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落子未按重力與輪替保存
- **前置條件**：開局空盤
- **輸入**：小明 O5 原局手 1 欄 1
- **觀測通道**：回應與 `savedGame(roomId)`
- **預期輸出**：200；lastMove 為小明席色、手 1 欄 1 列 1；只有左下格有棋，moveCount=1、turnNumber=2、小華當前；保存同一棋步
- **必須不變**：gameId、第一手玩家及 in_progress
- **預期 Red**：棋在頂端或仍輪到小明
- **需求依據**：FR-004、FR-005、US1-4

#### BE-06 兩方同步同一棋盤

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同房讀到不同已確認棋盤
- **前置條件**：一手盤
- **輸入**：T0 小明與小華各用原憑證同步一次
- **觀測通道**：兩個回應
- **預期輸出**：200、同房同版本、同盤、同棋步及 moveCount=1，都以小華為 currentMemberId
- **必須不變**：兩方 youMemberId 為各自原席；最後時間仍 T0
- **預期 Red**：一方讀到空盤或不同回合
- **需求依據**：FR-004、FR-015、US1-4

#### BE-07 非當前席不得落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存小華第 1 手
- **前置條件**：開局空盤
- **輸入**：小華 用新 O9 送出原局識別及手 1 欄 1；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 WRONG_TURN
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存小華第 1 手
- **需求依據**：FR-005、US1-5

#### BE-08 過時手數不得落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存第 2 手
- **前置條件**：一手盤
- **輸入**：小華 用新 O9 送出原局識別及手 1 欄 2；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 STALE_TURN
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-09 錯局識別不得落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存第 2 手
- **前置條件**：一手盤；另以小美與小傑開一局
- **輸入**：小華 用新 O9 送出原局識別及改送另一房 gameId、手 2 欄 2；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 STALE_TURN
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存第 2 手
- **需求依據**：FR-005、US1-5

#### BE-10 滿欄拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存第 7 手
- **前置條件**：開局空盤；依序落 3,3,3,3,3,3
- **輸入**：小明 用新 O9 送出原局識別及手 7 欄 3；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存第 7 手
- **需求依據**：FR-005、US1-5

#### BE-11 越界拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存越界棋步
- **前置條件**：開局空盤，各值重建房
- **輸入**：小明 用新 O9 送出原局識別及手 1，欄 0 及 8；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存越界棋步
- **需求依據**：FR-005、US1-5

#### BE-12 終局拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止結果變更或多一手
- **前置條件**：開局空盤；完成 1,2,1,2,1,2,1
- **輸入**：小華 用新 O9 送出原局識別及手 8 欄 2；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或結果變更或多一手
- **需求依據**：FR-005、US1-5

#### BE-13 房外不能操控對局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止保存第 2 手
- **前置條件**：一手盤
- **輸入**：小美 用新 O9 送出原局識別及手 2 欄 2；僅錯局案例以另一局識別替換
- **觀測通道**：拒絕回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：完整保存棋步清單、結果與勝方逐項等於送出前；原席不變
- **預期 Red**：收到成功或保存第 2 手
- **需求依據**：FR-005、US1-5、FR-016

#### BE-14 HTTP 同一手重送

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 HTTP 同一手重送換手兩次
- **前置條件**：開局空盤
- **輸入**：小明用 O5、手 1 欄 1 及原局識別送出兩次重疊請求
- **觀測通道**：原 HTTP 回應、重送回應；`savedGame(roomId)`
- **預期輸出**：兩次 200、同收據，room.game.moveCount=1、下一手為 2 且輪到小華；保存恰好一手
- **必須不變**：先手及原 gameId
- **預期 Red**：兩次回應對應不同棋步
- **需求依據**：FR-016、SC-003

#### BE-15 操作識別不可換輸入

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作識別改送別欄而污染棋局
- **前置條件**：開局空盤；小明以 O5 落手 1 欄 1
- **輸入**：小明仍用 O5、原局、手 1，改欄 2
- **觀測通道**：回應；立即 `savedGame(roomId)` 與 `members(roomId)`，期間不送同步或判定命令
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：棋步仍只有手 1 欄 1，結果與勝方不變
- **預期 Red**：重送回成功且收據對應錯欄
- **需求依據**：FR-016

#### BE-16 各方向連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止連線方向漏判
- **前置條件**：開局空盤；四個獨立房分別用直、橫、升斜及鏡像棋譜，各先落完末手之前所有棋步
- **輸入**：小明以對應末手及末欄送出原局落子
- **觀測通道**：回應及 `savedGame(roomId)`
- **預期輸出**：200、finished、connect_four、小明為勝方、currentMemberId 和 turnNumber 為 null；保存相同結果
- **必須不變**：末手之前的棋步依原序保留
- **預期 Red**：某方向下完仍為 in_progress
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤無勝才和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無勝仍未終局
- **前置條件**：開局空盤；從 Fixtures 驗算的和局譜先走 41 手
- **輸入**：小華 O9 原局手 42 欄 1
- **觀測通道**：回應及 `savedGame(roomId)`
- **預期輸出**：200、finished、draw、winnerMemberId=null、moveCount=42、無下一回合；保存 draw
- **必須不變**：前 41 手順序不變
- **預期 Red**：結果仍 in_progress 或給出勝方
- **需求依據**：FR-006、US1-6

#### BE-18 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止末格連四被判和局
- **前置條件**：開局空盤；從末格勝譜先走 41 手
- **輸入**：小華 O9 原局手 42 欄 7
- **觀測通道**：回應及 `savedGame(roomId)`
- **預期輸出**：200、finished、connect_four、小華勝、moveCount=42；保存連四結果
- **必須不變**：前 41 手順序不變
- **預期 Red**：結果 draw
- **需求依據**：FR-006、US1-6

#### BE-19 離房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止等候房留下舊席的準備
- **前置條件**：等候雙席；小明以 O3 準備
- **輸入**：小華用 O4 離開並重送。記錄席位後，小美以 O5、暱稱「小美」及原房碼加入
- **觀測通道**：兩次離房回應、先 `members(roomId)`、再加入回應
- **預期輸出**：兩次 200、同收據、room=null；離房後只有小明且 ready=false；小美獲空席且 ready=false，game=null
- **必須不變**：小明的 id、原席及原房碼
- **預期 Red**：小明仍 ready=true 或離開後不能補位
- **需求依據**：FR-007、FR-016、US1-7

#### BE-20 最後離房使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、B1／`POST /api/online/rooms/join`
- **意圖**：防止關房碼仍接受加入
- **前置條件**：空房資料；小明 O1 建房
- **輸入**：小明 O2 離房，收到回應後小美 O3 以原房碼加入
- **觀測通道**：離房與加入回應、`members(roomId)`
- **預期輸出**：離房 200、room=null、無席；加入 404 ROOM_NOT_FOUND
- **必須不變**：無，原席依要求移除
- **預期 Red**：小美取得原房席位
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、準備、棋盤
- **意圖**：防止兩頁無法完成同一局並顯示一致結果
- **前置條件**：環境「頁面」「先手」
- **輸入**：
  1. 小明選「線上雙人」，填「小明」，按「建立房間」；小華填「小華」及同房碼，按「加入房間」。
  2. 雙方各按「準備」。
  3. 小明與小華按先後手交替選欄 1、2、1、2、1、2、1，每手等對手畫面確認再繼續。
- **觀測通道**：雙頁的房碼、席位、棋盤、回合及結果
- **預期輸出**：
  1. 同房碼、同兩席且各自身分正確。
  2. 同空盤、同先手，小明看到「輪到你了」，小華看到「等待對手落子」。
  3. 前六手雙頁每步同盤、手數加一、僅新當前玩家可選欄；第七手雙頁同七手盤，顯示「小明獲勝」並鎖盤。
- **必須不變**：原雙席及房碼
- **預期 Red**：落完第七手其中一頁仍顯示進行中
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤不得回退

- **類型**：TDD Slice
- **介面／seam**：F2／同步畫面
- **意圖**：防止低版本盤面覆蓋新盤
- **前置條件**：雙頁開局；小華有一份未送達的先前空盤同步回應
- **輸入**：小明欄 1 確認成功後先讓小華收到包含第 1 手的新 revision 回應，再交付原空盤的低 revision 回應
- **觀測通道**：小華畫面與公開同步回應實際交付次序
- **預期輸出**：小華盤面仍有小明左下棋、手數 1，仍看到「輪到你了」且欄 1 可選
- **必須不變**：高版本盤面與回合在舊回應前後一致
- **預期 Red**：回到空盤或變為等待對手
- **需求依據**：FR-004、US1-4

#### FE-03 兩種既有模式可操作

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止接入線上模式後既有模式無法走棋
- **前置條件**：環境「頁面」；兩個新頁各選一種既有模式
- **輸入**：同機雙人選欄 1、再選欄 2；人機對戰玩家選欄 1，等電腦完成一手
- **觀測通道**：各頁棋盤與操作狀態
- **預期輸出**：同機有紅黃各一，依序在 1、2 欄底；人機盤有玩家與電腦各一，電腦走棋時不能輸入
- **必須不變**：無，此處由空盤開始
- **預期 Red**：原模式不能完成一輪
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤風格

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上畫面
- **意圖**：防止線上棋盤套用錯誤樣式
- **前置條件**：雙頁開局
- **輸入**：小明與小華依序選欄 1、2
- **觀測通道**：棋盤、背景及介面計算樣式
- **預期輸出**：背景 #0B1630，棋子紅 #F76472 黃 #FFD15C；字體列為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif；欄可用鍵盤聚焦
- **必須不變**：雙方席位顏色一致
- **預期 Red**：背景或棋色不符、欄不能聚焦
- **需求依據**：FR-018、US1-8

#### FE-05 對手在兩秒內看到落子

- **類型**：TDD Slice
- **介面／seam**：F2／雙頁落子與更新
- **意圖**：防止無額外延遲的本機同步超過兩秒
- **前置條件**：雙頁開局；環境「頁面」
- **輸入**：小明用可操作欄落第 1 手於第 1 欄
- **觀測通道**：小明真正成功的落子 HTTP 確認，以及小華同一時間軸上的盤面與回合畫面
- **預期輸出**：從成功確認起小華至遲 2.000 秒看到左下棋、1 手與「輪到你了」；若確認時已顯示，記 0
- **必須不變**：雙頁仍在原席原房
- **預期 Red**：2 秒到仍缺棋或回合尚未更新
- **需求依據**：NFR-001、SC-002、FR-004

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-005、FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：由 FE-06 驗證

#### DB-04 同步是原席續期的寫入者

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止未到期同步只回復畫面而沒保存續期
- **前置條件**：Store 一手盤；B 在 T+29 同步一次，A 尚為 T0
- **輸入**：A 原 tokenHash 於 T+29.999999 呼叫 `sync(roomId, A 摘要, Clock)`
- **觀測通道**：回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：恢復 playing，並保存小明 lastSeenAt=T+29.999999
- **必須不變**：原盤一手、結果 in_progress、B lastSeenAt=T+29
- **預期 Red**：回 playing 卻仍保存 A 的 T0
- **需求依據**：FR-009、FR-010、FR-011、FR-015

#### DB-05 逾期同步自行保存裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止到期同步回傳裁定卻未提交
- **前置條件**：Store 小華仍在線
- **輸入**：A 原 tokenHash 在 T+30 `sync`
- **觀測通道**：回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變
- **必須不變**：A lastSeenAt=T0，B=T+29
- **預期 Red**：保存仍 in_progress 或 A 時間被更新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 當前在線落子不得越過對方到期

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止當前席藉落子讓應生效的逾時未保存
- **前置條件**：Store 小華仍在線；小華是當前席
- **輸入**：小華 T+30 以 B 摘要及新 O6、原局、手 2 欄 2 `play`
- **觀測通道**：命令結果或拒絕及其結束後立即 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變，第 2 手未提交
- **必須不變**：A=T0，B=T+29
- **預期 Red**：保存仍 in_progress、出現第 2 手或 B 時間刷新
- **需求依據**：FR-005、FR-010、FR-016

#### DB-07 逾期當前席落子也提交裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止會員已到期的拒絕先短路必要裁定
- **前置條件**：Store 開局；小明是當前席，T+29 小華 `sync`，T+30 小明到期
- **輸入**：小明以 A 摘要及新 O6、原局、手 1 欄 1 `play`
- **觀測通道**：命令結束後立即 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變，棋步仍空
- **必須不變**：小明仍為 T0，小華 T+29
- **預期 Red**：拒絕後保存仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016

#### DB-08 已到期的離房不能吞掉裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止到期拒絕離房時遺漏逾時勝負
- **前置條件**：Store 小華仍在線
- **輸入**：小明用 A 摘要、新 O6 與 T+30 `Clock` 執行 `leave`
- **觀測通道**：命令結束後立即 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變
- **必須不變**：兩席仍在，最後在線不變
- **預期 Red**：拒絕後結果仍 in_progress 或小明已釋席
- **需求依據**：FR-008、FR-010、FR-016

#### DB-09 在線者離房保留已生效勝局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止在線對手離房把已生效逾時勝局改成認輸
- **前置條件**：Store 小華仍在線
- **輸入**：小華用 B 摘要、新 O6 與 T+30 `Clock` 執行 `leave`
- **觀測通道**：回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變；小華離席
- **必須不變**：小明席位與 T0 不變
- **預期 Red**：小華離席但變成小明因認輸得勝
- **需求依據**：FR-008、FR-010、FR-016

#### DB-10 暫離未到期者直接離開為認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止未到期暫離者離房被當作同步返回
- **前置條件**：Store 小華暫離
- **輸入**：小華用 B 摘要、新 O6 與 T+30 `Clock` 執行 `leave`
- **觀測通道**：回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：保存 resignation、勝方小明；小華離席
- **必須不變**：小明 T0、原棋步與 gameId
- **預期 Red**：結果為小華逾時勝、仍等待，或小華未離席
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### DB-11 逾期落子原收據仍可重播

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止原落子重播跳過該保存的裁定
- **前置條件**：Store 開局；小明 O5 在 T0 下手 1 欄 1，記其收據；小華於 T+29 同步
- **輸入**：小明以相同 A 摘要、O5、gameId、手 1 欄 1 的原請求摘要在 T+30 重送 `play`
- **觀測通道**：回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：回原棋步收據；保存結果 timeout，勝方小華，棋局 id 與既有棋步不變
- **必須不變**：只有原手 1，A=T0、B=T+29
- **預期 Red**：收據重取成功但保存仍 in_progress
- **需求依據**：FR-010、FR-016

#### DB-12 無請求時定時評估提交裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止評估只計算出結果而沒有寫入
- **前置條件**：Store 小華仍在線；無 HTTP 服務與頁面
- **輸入**：T+30 僅呼叫 `assessRooms(Clock)` 一次
- **觀測通道**：第一次只讀 `savedGame(roomId)` 及 `members(roomId)`
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變
- **必須不變**：A=T0，B=T+29
- **預期 Red**：保存仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 延後評估依到期時點裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止停機後以目前雙逾期覆蓋先前生效的勝負
- **前置條件**：Store 一手盤；B 在 T+26 `sync`，停掉其餘所有操作。T+30 時 B 在線，直到 T+56 才滿 B 自己期限
- **輸入**：在 T+56 首次呼叫 `assessRooms(Clock)`
- **觀測通道**：首讀 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：保存結果 timeout，勝方小華，棋局 id 與既有棋步不變
- **必須不變**：A=T0，B=T+26
- **預期 Red**：保存 void
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 無在線對手時最終雙逾期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止尚可續局的暫離席被提前判勝
- **前置條件**：Store 小華暫離
- **輸入**：T+30 `assessRooms` 後唯讀確認，再於 T+40 `assessRooms` 並唯讀確認；無頁面及其他命令
- **觀測通道**：各次 `savedGame(roomId)`、`members(roomId)`
- **預期輸出**：T+30 仍 in_progress、無勝方；T+40 為 void、無勝方
- **必須不變**：全程原棋步、A=T0、B=T+10
- **預期 Red**：T+30 已終局或 T+40 仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 暫離精確 5 秒

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止提前或延後暫停
- **前置條件**：一手盤；各時間值用另一房，A 保持 T0
- **輸入**：B 分別在 T+4.999999、T+5 同步
- **觀測通道**：回應及 `members(roomId)`
- **預期輸出**：4.999999 時 playing、A online；5 時 paused、A away，兩案 200
- **必須不變**：棋步與 A 時間不變
- **預期 Red**：T+5 還 playing
- **需求依據**：FR-009、US2-2

#### BE-22 暫停拒絕當前在線席落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止離線對手無法回應時仍能下棋
- **前置條件**：一手盤；T+5 小華同步，小明停止連線
- **輸入**：小華以 O6、手 2、欄 2、原 gameId 落子
- **觀測通道**：回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：409 GAME_PAUSED
- **必須不變**：原一手、in_progress、無勝方，A=T0、B=T+5
- **預期 Red**：回 200 或保存第 2 手
- **需求依據**：FR-005、FR-009、US2-2

#### BE-23 停服重啟保留原席及一手

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟遺失原座位或盤面
- **前置條件**：一手盤；T+26 小華同步後關 HTTP；保持同一資料庫
- **輸入**：T+29.999999 重啟 HTTP，由小明用原憑證同步；以小美的獨立憑證加同房碼嘗試加入
- **觀測通道**：兩個 HTTP 回應及 `members(roomId)`
- **預期輸出**：小明 200、playing、同 gameId、一手原盤、下一手屬小華；小美未獲舊席或盤面
- **必須不變**：原成員 id、席色與已確認棋步相同
- **預期 Red**：小明得到新席，或小美透過房碼得舊席
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-24 到期同步只讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止回 playing 
- **前置條件**：HTTP 小華仍在線
- **輸入**：小明以原憑證同步
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、finished、timeout、小華勝、canAct=false、messages=[]
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：回 playing 或小明時間刷新
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 到期當前席新落子被拒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 1 手提交
- **前置條件**：開局空盤；小華 T+29 同步，推到 T+30
- **輸入**：小明 O6 手 1 欄 1，原局
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、小華勝
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：第 1 手提交或保存沒有裁定
- **需求依據**：FR-005、FR-010、FR-016

#### BE-26 在線當前席不能下在已逾時的局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止多出第 2 手
- **前置條件**：HTTP 小華仍在線
- **輸入**：小華 O6 手 2 欄 2，原局
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：409 GAME_FINISHED；保存 timeout、小華勝
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：多出第 2 手或結果仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016

#### BE-27 已逾期不能新離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止小明離席
- **前置條件**：HTTP 小華仍在線
- **輸入**：小明 O6 離房
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、小華勝；小明仍在原席
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：小明離席或結果仍 in_progress
- **需求依據**：FR-008、FR-010、FR-016

#### BE-28 在線勝方離房不改已生效裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止小明被判認輸勝
- **前置條件**：HTTP 小華仍在線
- **輸入**：小華 O6 離房
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、room=null；保存 timeout、小華勝，小華已離席
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：小明被判認輸勝
- **需求依據**：FR-008、FR-010、FR-016

#### BE-29 未到期暫離者直接離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止小華被判逾時勝，
- **前置條件**：HTTP 小華暫離
- **輸入**：小華 O6 直接離房，之前不發同步
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、room=null；保存 resignation、小明勝；小華離席
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：小華被判逾時勝，或對局一直等待
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-30 等候中的逾期席不可恢復

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止回 playing 
- **前置條件**：HTTP 小華暫離
- **輸入**：小明原憑證同步
- **觀測通道**：HTTP 回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、paused、in_progress、canAct=false、messages=[]
- **必須不變**：gameId、盤面及手數不變；仍在席的玩家 lastSeenAt 維持前置值
- **預期 Red**：回 playing 或保存 A 時間變 T+30
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 未逾期暫離者返回時獲勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已到期對手被真正返回的原席重新帶入進行中
- **前置條件**：HTTP 小華暫離；先小明同步確認 paused
- **輸入**：T+39.999999 小華原憑證同步
- **觀測通道**：回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、finished、timeout，小華勝；保存同裁定
- **必須不變**：小明 T0、原棋步一手
- **預期 Red**：回 playing 或 void
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 雙席到期不被返回翻轉

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止等於第二席期限的同步救回原席
- **前置條件**：HTTP 小華暫離；T+30 由小明同步確認 paused
- **輸入**：小華到 T+40 用原憑證同步；小明再同步
- **觀測通道**：兩次回應與首個回應後的 `savedGame`、`members`
- **預期輸出**：兩次 200、finished、void、無勝方、canAct=false
- **必須不變**：A=T0、B=T+10，原一手盤
- **預期 Red**：小華同步後得到 timeout 勝局或續期
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-33 已逾期原落子重取收據

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止把本人成功操作重播當作新落子
- **前置條件**：開局空盤；小明用 O5 在 T0 落手 1 欄 1，記原回應；小華 T+29 同步
- **輸入**：T+30 小明原憑證重送相同 O5、原 gameId、手 1、欄 1
- **觀測通道**：回應；回應後立即以新連線 `savedGame(roomId)`、`members(roomId)` 首讀，期間無其他命令
- **預期輸出**：200、同收據，room.finished、timeout、小華勝、canAct=false、messages=[]；保存同裁定
- **必須不變**：只有原手 1，A=T0、B=T+29
- **預期 Red**：重送回 403，或回 200 但裁定未保存
- **需求依據**：FR-010、FR-016

#### BE-34 靜默房由定時工作裁定

- **類型**：TDD Slice
- **介面／seam**：B3／定時評估與 `OnlineRoomStore.savedGame`
- **意圖**：防止定時處理未接線，讓無流量的房永不裁定
- **前置條件**：一手盤；T+29 小華同步；無頁面或其他請求，應用仍在執行
- **輸入**：T+30 跨到期門檻；在測試執行時限內以唯讀查詢等待結果，不發送修復命令
- **觀測通道**：`savedGame(roomId)`、`members(roomId)`
- **預期輸出**：在期限內保存 timeout、小華勝
- **必須不變**：原棋步、A=T0、B=T+29
- **預期 Red**：一直讀到 in_progress
- **需求依據**：FR-010、FR-015

#### FE-06 一手盤斷線後原頁恢復並驗證到期

- **類型**：Acceptance Journey
- **介面／seam**：F3／等待、原頁重整、終局
- **意圖**：防止確認棋步在原頁回房時遺失
- **前置條件**：雙頁開局；兩間獨立房各走本旅程
- **輸入**：
  1. 兩間均由小明選第 1 欄，兩頁看到一手後，在同一已確認在線時點隔離小明連線。
  2. 讓小華維持每秒同步；以小明最後已確認在線起算到 5 秒門檻。
  3. 第一間在 29 秒解除隔離，重整小明原頁，等待完成同步。
  4. 第二間維持隔離至 30 秒且小華持續在線，觀察其終局，再解除隔離讓小明原頁重整。
- **觀測通道**：雙頁可見房碼、席位、盤面、手數、回合及終局；以同步確認控制相對時點
- **預期輸出**：
  1. 雙頁手數 1，左下有小明棋子，小華當前。
  2. 小華兩間均見「等待重連」、棋盤鎖住。
  3. 第一間小明回原房、原席及同一手盤；小華看到「輪到你了」。
  4. 第二間小華顯示自己獲勝及對手重連逾時，小明返回後看同一終局，兩方鎖盤。
- **必須不變**：一手棋位置與手數於暫停、恢復及終局一致
- **預期 Red**：原頁恢復成空盤，或已確定結果被逾期重整覆蓋
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-07 主動離開使對方見認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／離開確認
- **意圖**：防止對局離房後留下頁面繼續落子
- **前置條件**：雙頁開局
- **輸入**：小明選第 1 欄後按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華頁面
- **預期輸出**：顯示「小華獲勝。小明已認輸」並鎖盤
- **必須不變**：小華仍在原房，棋盤保留左下棋及一手
- **預期 Red**：小華仍可操作棋盤
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-009、FR-010、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3
- **Independent Test**：由 FE-08 驗證

#### BE-35 訊息提交後依序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息成功但未保存原文或先後次序
- **前置條件**：一手盤
- **輸入**：小明 O1 送「你好」，確認後小華 O2 送「輪到你了」；兩席 GET；同一 MySQL 上重啟後兩席再 GET
- **觀測通道**：POST、重啟前後 GET 及 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：兩 POST 200；四個 GET 200，按序只見 1 小明「你好」、2 小華「輪到你了」，各 senderMemberId 等於原席
- **必須不變**：棋盤一手、輪到小華；兩人最後在線 T0
- **預期 Red**：重啟後少訊息或兩筆倒序
- **需求依據**：FR-012、FR-015、US3-1

#### BE-36 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止空白入列
- **前置條件**：有訊息的一手盤
- **輸入**：小明 O2 送 messageText=兩個 U+0020 空格
- **觀測通道**：POST、首次唯讀 GET 與 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：400 MESSAGE_BLANK；清單仍只有原一筆
- **必須不變**：原訊息仍是序號 1；原棋步、結果及最後在線不變
- **預期 Red**：空白入列
- **需求依據**：FR-012、FR-013、US3-2

#### BE-37 101 碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止第 101 碼位仍被接受
- **前置條件**：有訊息的一手盤
- **輸入**：小華 O2 送 messageText=101 個「🟡」
- **觀測通道**：POST、首次唯讀 GET 與 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：400 MESSAGE_TOO_LONG；清單仍只有原一筆
- **必須不變**：原訊息仍是序號 1；原棋步、結果及最後在線不變
- **預期 Red**：第 101 碼位仍被接受
- **需求依據**：FR-012、FR-013、US3-2

#### BE-38 100 碼位可以送出

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止100 個補充平面碼位被截斷或拒絕
- **前置條件**：有訊息的一手盤
- **輸入**：小華 O2 送 messageText=100 個「🟡」
- **觀測通道**：POST、首次唯讀 GET 與 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：200；小華原文新增為序號 2
- **必須不變**：原訊息仍是序號 1；原棋步、結果及最後在線不變
- **預期 Red**：100 個補充平面碼位被截斷或拒絕
- **需求依據**：FR-012、FR-013

#### BE-39 房外讀取無訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房碼持有者讀到同房聊天
- **前置條件**：有訊息的一手盤；小美只持自己的憑證及房間識別
- **輸入**：小美 GET 聊天清單
- **觀測通道**：小美回應與小明 GET
- **預期輸出**：403 ROOM_FORBIDDEN，小美的整份回應不含房內訊息
- **必須不變**：小明清單仍只有「你好」
- **預期 Red**：小美得到「你好」
- **需求依據**：FR-013、SC-005、US3-2

#### BE-40 房外不能傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外訪客新增訊息
- **前置條件**：有訊息的一手盤
- **輸入**：小美用 O2、messageText「房外」送至本房
- **觀測通道**：拒絕回應；小明 GET
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含房內訊息
- **必須不變**：小明清單仍只有「你好」
- **預期 Red**：出現「房外」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-41 相同訊息操作並送只寫一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止收據相同但有兩筆永久訊息
- **前置條件**：有訊息的一手盤
- **輸入**：小華同時送相同 O2 及 messageText「收到」兩次
- **觀測通道**：兩 POST 回應與收到後立即 GET
- **預期輸出**：兩次 200、同收據；GET 恰有序號 1 小明「你好」與序號 2 小華「收到」
- **必須不變**：舊訊息完整內容與棋步
- **預期 Red**：清單出現兩個「收到」
- **需求依據**：FR-012、FR-016

#### BE-42 暫離未到期發訊不視為返回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊替原席續期或恢復行棋
- **前置條件**：有訊息的一手盤；小華在 T+9 同步，小明處於暫離
- **輸入**：T+10 小明 O2 送「我回來了」；不先同步
- **觀測通道**：POST 回應與 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：200、room.status=paused，收據新增序號 2 的原文字
- **必須不變**：A=T0、B=T+9、盤面一手、未有勝方
- **預期 Red**：成功發訊但房間變 playing 或 A 最後在線變 T+10
- **需求依據**：FR-009、FR-010、FR-012

#### BE-43 逾期發新訊息仍要完成裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止逾期發訊遭拒時遺漏應生效裁定
- **前置條件**：有訊息的一手盤；小華 T+29 同步，推進到 T+30
- **輸入**：小明用新 O2、messageText「逾時新訊息」
- **觀測通道**：POST 回應；`savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入；其後小華 GET
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、小華勝；沒有新增訊息
- **必須不變**：原聊天一筆、原一手盤、A=T0、B=T+29
- **預期 Red**：雖拒絕但第一個讀取仍 in_progress，或出現新訊息
- **需求依據**：FR-010、FR-013、FR-016

#### BE-44 仍具資格者在對手逾期時發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法聊天沒有保存同一時點應有的裁定
- **前置條件**：有訊息的一手盤；小華 T+29 同步，推進到 T+30
- **輸入**：小華以新 O2、messageText「結束了」發訊
- **觀測通道**：POST 回應、`savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入；小華 GET
- **預期輸出**：200、收據為序號 2「結束了」，room.finished 及 timeout、小華勝，保存同裁定；清單僅有原訊息及新訊息
- **必須不變**：原盤、原訊息及雙方最後在線時間
- **預期 Red**：新訊息成功但裁定在首讀仍 in_progress
- **需求依據**：FR-010、FR-012、FR-016

#### BE-45 過期只見受限快照，仍可重播本人收據

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`、B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原收據重播洩漏整份聊天或重新給權限
- **前置條件**：有訊息的一手盤，保留小明 O1 首次回應；小華 T0 O2 送「僅小華」；小華 T+29 同步
- **輸入**：T+30 小明原憑證用 O1 重送「你好」，首讀後小明 GET 及同步，小華 GET
- **觀測通道**：重播回應，`savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入；兩玩家 GET 與小明同步回應
- **預期輸出**：重播 200、同收據且只保留本人原訊息的收據，room.finished、timeout、小華勝、canAct=false、messages=[]，保存同裁定；小明 GET 403 ROOM_FORBIDDEN，sync 200 且 messages=[]、canAct=false；小華清單仍有兩筆
- **必須不變**：小明最後在線 T0、小華 T+29，原盤及兩筆原訊息不變
- **預期 Red**：回 403 而無原收據，或快照載入小華的訊息、出現第三筆
- **需求依據**：FR-010、FR-013、FR-015、FR-016

#### BE-46 暫離等待的原收據也須遮蔽聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、B4、D4／`GET /api/online/rooms/{roomId}/messages`、B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止只在終局過濾過期聊天
- **前置條件**：有訊息的一手盤，保留小明 O1 首次回應；小華 T0 O2 送「僅小華」；小華 T+10 同步
- **輸入**：T+30 小明以原憑證 O1 重送「你好」，先取證，再用小明原憑證 GET 及同步
- **觀測通道**：各回應與 `savedGame(roomId)`、`members(roomId)` 第一個獨立唯讀觀測，先於任何後續同步或寫入
- **預期輸出**：重播 200、同收據，room.paused、canAct=false、messages=[]；GET 403 ROOM_FORBIDDEN；同步 200、paused、canAct=false、messages=[]
- **必須不變**：既有盤面及兩席最後在線時間、in_progress
- **預期 Red**：等待快照含「僅小華」或改為終局
- **需求依據**：FR-010、FR-013、FR-016

#### FE-08 雙頁發訊並重整且房外不可讀

- **類型**：Acceptance Journey
- **介面／seam**：F4／聊天、原頁重整及房外操作
- **意圖**：防止聊天室重整後打亂訊息順序或交付給訪客
- **前置條件**：雙頁開局；小明先落第 1 欄；小美新頁在模式選單
- **輸入**：
  1. 小明送「你好」，小華看到後送「收到了」。
  2. 重整小明原分頁。
  3. 小美只用自己的分頁身分及房碼嘗試訪問該房聊天；房外讀取走既有 B4 拒絕路徑。
- **觀測通道**：小明、小華聊天清單及棋盤；小美可見頁面與 GET 回應
- **預期輸出**：
  1. 兩頁依序顯示小明「你好」、小華「收到了」。
  2. 小明回原席、清單有原順序及暱稱，仍是左下棋一手，小華當前。
  3. 小美無該房任何訊息；B4 回 403 ROOM_FORBIDDEN。
- **必須不變**：原一手棋盤及小華當前
- **預期 Red**：重整順序對調，或小美取得該房任一訊息
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1

#### FE-09 標記以純文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天訊息
- **意圖**：防止標記被轉成 HTML 元素
- **前置條件**：雙頁開局
- **輸入**：小明送出 `<b>將軍</b>`
- **觀測通道**：兩頁聊天項文字與項目下的可見元素
- **預期輸出**：項目內容等於原字串，沒有由輸入產生的 b 元素
- **必須不變**：棋盤空，仍是小明先手
- **預期 Red**：只顯示粗體「將軍」
- **需求依據**：FR-014、US3-3

#### FE-10 無效聊天保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天錯誤提示
- **意圖**：防止聊天錯誤抹除草稿而無法修正
- **前置條件**：雙頁開局；小明先發「你好」
- **輸入**：各用獨立房，小華輸入兩空格或 101 個「好」並嘗試送出
- **觀測通道**：小華聊天欄、提示與雙頁訊息清單
- **預期輸出**：依輸入顯示「請輸入訊息」或「訊息最多 100 字」，草稿完整且清單無新增
- **必須不變**：前一筆「你好」保持第一筆
- **預期 Red**：無提示或草稿被清空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 前景雙頁、本機連線中，對手在落子確認後 2 秒內看到該手與新回合 | TDD Slice | FE-05 | 2 秒可直接斷言，spec 沒有要求統計比例；與 SC-002 使用同一測量 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-03、BE-20 |
| FR-003 | US1 | DB-02、BE-04、FE-01 |
| FR-004 | US1 | BE-05、BE-06、FE-01、FE-02、FE-05 |
| FR-005 | US1、US2 | DB-03、BE-05、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、BE-13、FE-01、DB-06、DB-07、BE-22、BE-25、BE-26 |
| FR-006 | US1 | BE-16、BE-17、BE-18、FE-01 |
| FR-007 | US1 | BE-19、BE-20 |
| FR-008 | US2 | DB-08、DB-09、DB-10、BE-27、BE-28、BE-29、FE-07 |
| FR-009 | US2、US3 | DB-04、BE-21、BE-22、FE-06、BE-42 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-06、BE-42、BE-43、BE-44、BE-45、BE-46 |
| FR-011 | US2 | DB-04、BE-23、FE-06 |
| FR-012 | US3 | BE-35、BE-36、BE-37、BE-38、BE-41、BE-42、BE-44、FE-08 |
| FR-013 | US3 | BE-36、BE-37、BE-38、BE-39、BE-40、BE-43、BE-45、BE-46、FE-08、FE-10 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、BE-06、DB-04、DB-05、DB-12、DB-13、DB-14、BE-23、BE-31、BE-32、BE-34、FE-06、BE-35、BE-45、FE-08 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-02、BE-03、BE-04、BE-13、BE-14、BE-15、BE-19、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-13、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-33、BE-40、BE-41、BE-43、BE-44、BE-45、BE-46 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-05 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-05 |
| SC-003 | US1 | DB-03、BE-14 |
| SC-004 | US3 | FE-08 |
| SC-005 | US3 | BE-39、FE-08 |

- SC-003、FR-016 的並行與同收據由後端檢查，畫面無交易觀測通道。SC-002、NFR-001、FR-017、FR-018 由畫面驗證，HTTP 與 Store 無 DOM、更新時間或既有模式。FR-014 的純文字由畫面確認，HTTP 只傳原字串。
- FR-002、FR-007 由後端驗證房滿、釋位及房碼拒絕，雙頁主旅程專注成功路徑。US1-1～US1-8、US2-1～US2-4、US3-1～US3-3 於各案例依據列示。
- FR-015 跨故事由後端重啟續局與聊天順序、獨立讀取及原分頁旅程共同驗證；FR-016 由並發、重播、房外拒絕、不同角色的期限交錯及 Store 首讀共同驗證。

## 風險與未涵蓋

- **當前請求與排程寫入歸因**。HTTP 的 Spring online profile 有固定延遲的背景評估宣告；可調 Clock 不等於可控制排程先後。HTTP 案首讀採 `savedGame`、`members`，沒有先呼叫可補裁定的 `sync`。保留 HTTP 的授權、回應與保存值檢查。其時間控制與首讀無法證明 HTTP handler 寫入先於背景；需要可查證的排程隔離或具來源的交易順序。定時接線案例只在無其他寫入者、有受控 Clock 接線後才能驗證；唯讀查詢等待上限取測試執行環境的明確時限，並以當次觀察到保存值為成功條件。
- **候選與選擇依各情境**。以下 Store 案在直連獨立資料庫且不啟動 HTTP 或 scheduler 時，以原 actor tokenHash、同前提、同一筆命令順序及新連線首讀觀測。摘錄證明可建構、方法簽名和唯讀 SELECT，未證實現成業務行為；對等的交易效果由案例本身的 Green 驗證，HTTP 原整合案仍須通過。

  | 情境與整合案 | 用於歸因的公開邊界 | 其他可影響此結果的候選及排除理由 |
  | --- | --- | --- |
  | 原席在界線前返回、等於 30 秒只讀、另一席返回得勝或也到期（BE-23、BE-24、BE-31、BE-32） | `Store.sync` 的原憑證摘要及 Clock（DB-04、DB-05）；雙逾時另由 DB-14 驗證 | HTTP／Service sync 能續期也能補裁定，首讀前排除額外同步；領域 checkIn 只計算，assessRooms 不接受原身分也不續期。未另隔離驗證等待中 B 返回的 HTTP 寫入歸因。 |
  | 在線當前席與逾期當前席的新落子（BE-26、BE-25） | 兩角色各自的 `Store.play`（DB-06、DB-07） | HTTP／Service play 接線由整合案保留；`OnlineRoom.play`、`addMove` 缺同一授權與裁定交易；sync 或 assessRooms 可先補裁定但無該落子請求，首讀前排除。 |
  | 逾期者新離房、在線勝方離房、未到期暫離者直接離房（BE-27、BE-28、BE-29） | 每種角色分別以 `Store.leave`（DB-08、DB-09、DB-10） | HTTP／Service leave 可發動同操作，但排程或對手先 sync 可改成另一終局；領域 resign／finish 缺席位釋出與交易。members 只回有效席，不能取證已離席者的最後在線時間，暫離情境以保存的認輸勝方及釋位驗證其未被當成返回。 |
  | 到期當前裁定與原落子重播（BE-33） | `Store.play` 帶原摘要及操作 ID（DB-11） | assessRooms、sync、新 ID 落子都沒有原操作收據路徑；Service、HTTP 的狀態碼與受限快照仍由整合案確認。建房／加入／準備的逾期重播 HTTP 及其裁定原子性尚未全部驗證。 |
  | 靜默及延遲裁定（BE-34） | 直連 `Store.assessRooms` 以固定時點單次寫入（DB-12、DB-13、DB-14） | scheduler、Service 評估與各到期命令都可能保存裁定，隔離時停用整個 HTTP 應用；領域 evaluate 無提交、唯讀 Store 只取證。現有摘錄未提供在交易中確實失敗且能獨立首讀的控制證據，定時回滾與下次重試未覆蓋。 |
  | 到期新發訊拒絕、在線對手同時合法發訊、逾期原訊息重播（BE-43、BE-44、BE-45、BE-46） | B4 HTTP 保留原角色、操作回應、訊息及棋局首讀。摘錄無同義的獨立訊息寫入或重播公開 API | GET messages 只取證訊息，savedGame／members 只取證結果，sync、assessRooms、play、leave 可先寫同一裁定但不具聊天效果。可能是背景評估先提交，無法證明發訊的接受、拒絕及重播各自完成裁定交易。 |

- **其它驗證界線**。隔離規劃只有參考宣告與摘錄，尚未執行產品案例。原人機演算法細節缺少現成可執行基線，FR-017 只驗入口與走棋。HTTP 錯誤中文全文只依已列 UI 文案核對，合約未定全文的錯誤以代碼及原因檢查。NFR-001 只適用指定本機環境，未推論廣域網路或背景頁。
