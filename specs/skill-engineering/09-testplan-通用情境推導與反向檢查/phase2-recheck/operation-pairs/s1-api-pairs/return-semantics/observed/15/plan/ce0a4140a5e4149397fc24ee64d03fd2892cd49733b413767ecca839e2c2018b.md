# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md` 的「系統介面盤點」、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 依規格排除公開配對、會員、排行榜、對戰技能、線上再戰與單方重開、跨裝置接管、歷史對局清單。沒有排除有編號的需求。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 先驗證可用房、開局與棋步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要合法棋局、原席與已確認一手 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 需要原房及棋局，重整與逾時情境重用續局能力 |

- 現有依賴順序與優先序一致。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O1、O5、§4 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O2、§3.4、§4 | US1、US2 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O3、§4 | US2、US3 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` §3.3 O4、§4–5 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` sendMessage、listMessages、MessageList | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5 直呼公開 Store 及 Spring Boot REST、Testcontainers 真 MySQL；JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium，兩個以上獨立情境連真後端及 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

介面與命令依 `plan.md`、`research.md` §4、`techstack.md`。表內介面及案例為待測能力。D4 尚無資料存取方法的公開宣告，保留 B4 穿過資料庫的重啟整合（BE-30）。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`；獨立 `members`、`savedGame` | D1、D2 | US1 | 空席競爭、保存重複棋局、原席遺失 | Bearer、HTTP 轉譯和頁面 |
| `OnlineRoomStore.play`、`sync`、`leave`、`assessRooms`；獨立 `savedGame`、`moves`、`members` | D1、D2、D3 | US1、US2 | 交易後棋步、裁定、席位與最後在線；單一 Store 寫入者的可歸因性 | REST 授權接線、排程實際啟動與畫面 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | US1、US2 | REST 授權、有效席位、準備重送 | 唯一交易的內部呼叫 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | US1、US2 | 行棋規則、拒絕分支、結果與重送 | 頁面回合可用性；排程存在時單靠 HTTP 未必能歸因裁定寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | US1、US2、US3 | 授權、重啟恢復及終局回應 | 同步本身會更新在線及裁定，不能作為其他命令的第一份唯讀證據 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 發訊、讀取授權、排序、恢復與重送；GET 不判在線、不改棋局 | 文字節點呈現與配置中排程寫入者歸因 |

### 前端畫面

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| 模式選單、暱稱、建房、加入及準備 | F1 | US1 | 操作接線、雙頁房碼與席位、模式入口 | 資料庫空席競爭 |
| 棋盤欄位、盤面、手數、回合及勝方 | F2 | US1 | 只開放正確玩家落子、晚到回應、同步可見時間 | 交易者身分歸因或所有底層拒絕組合 |
| 離開確認、原頁重整及「等待重連」 | F3 | US2、US3 | 暫離提示、原席與結果、終局鎖盤 | 排程和同步各自是否提交 |
| 房內聊天列、輸入及錯誤提示 | F4 | US3 | 原字串、暱稱順序、訪客頁隔離、草稿 | 原訊息交易寫入者 |

### 期限情境的候選公開邊界

依 `research.md` §3–4 的 Java 宣告、查詢摘錄、環境與排程，以及 `contracts/openapi.yaml` 的期限規則、moves、sync、leave 和 messages 判定。針對同一合法原席、棋局、時間和被保護效果，逐列判定。

| 情境 | 執行該操作的候選與取捨 | 改寫者與首讀 |
| --- | --- | --- |
| 當前席自己到期落子 DB-06、BE-22；當前席在線但對手到期 DB-07、BE-23；當前席仍具資格但離線、對手到期 DB-08；雙到期 DB-09 | REST 或 `OnlineRoomService.play` 保持完整授權；只啟動 Store 的 `play` 保留同一原席雜湊、當前手數、房／棋局及真提交，能隔離背景工作。領域 `OnlineRoom.play`／`evaluate`／`finish` 及 `addMove` 無完整原席資格和提交效果，不能代用。 | 對每個角色和期限結果排除同步、定時評估及其他寫入者；回應後首讀 `savedGame` 查裁定及棋步，`members` 查最後在線。若省略裁定，DB-06、DB-07、DB-09 首讀會顯示 in_progress。DB-08 可辨識多落一棋或錯誤終局，已保存的 paused 本身缺少純讀。 |
| 到期者離開 DB-10；在線勝方離開 DB-11；雙到期離開 DB-12；仍具資格者在對局中離開 BE-26；期限先於離開 BE-27 | REST、`OnlineRoomService.leave`、`OnlineRoomStore.leave` 是同一離開意圖的候選。Store 隔離中逐列傳原席雜湊、Clock 與操作識別；繼續保留 REST 觀察原授權、席位、收據。領域 `resign` 僅計算結果，無授權和保存，不能區分哪項命令提交。 | 定時評估、任一方同步或其他命令可先寫 timeout／void；讀取 `savedGame`、`members` 必須先於第二次命令。若已在線勝方被先當作認輸，DB-11 的勝方與 result 會錯；若離開跳過裁定，DB-10、DB-12 首讀錯。 |
| 首次同步角色是逾期者但對手仍離線 DB-13；同步者仍在線 DB-14；雙到期 DB-15；原可返回者於等待後先回 BE-24、兩人都過期 BE-25、重開服務 BE-28 | REST 或 `OnlineRoomService.sync` 同時有報到與判定。Store 的 `sync` 可按同一原席和時間執行交易；`OnlineRoom.checkIn`／`evaluate` 無完整授權／持久化。Store 不取代 BE-21、BE-24、BE-25、BE-28 或 FE-05。 | 同一操作也是別案的改寫者。DB-13 首次回傳等待狀態，獨立成員讀取找出錯誤續期。DB-14、DB-15 補抓漏存 timeout／void。Store 重啟能力與 HTTP 憑證、瀏覽器原席由原整合驗證。 |
| 背景定時評估 DB-16 | 存在 `OnlineRoomStore.assessRooms`、排程類登記的服務評估呼叫。直呼 Store 只證明該次評估提交，不證明每秒自動執行。領域 `evaluate` 無保存。 | 沒有同步、其他命令或 HTTP 排程；首讀 `savedGame` 得到 timeout。若漏存，仍 in_progress。 |
| 未到期發訊 BE-36；發訊者到期 BE-37；在線發訊、對方到期 BE-38；發訊者有效但未在線 BE-39；雙逾期 BE-40 | 只有 B4 POST 有已知完整命令合約。參考公開 Store 或 Service 宣告未證實可自主呼叫發訊，遊戲規則、`assessRooms`、`sync` 均不能保存該則訊息的作者／原文／序號與同次裁定。 | `savedGame`、`members` 及 B4 GET 是唯讀首讀候選；GET 只讀訊息，不能證明裁定。排程可能替命令先寫結果。保留 HTTP 回應和獨立首讀；此安排驗證結果及在線值，僅憑該證據仍無法排除排程。 |
| 棋局已終局後，重送、非法落子、逾期返回與離房 | 已執行 B2/B3 的公開命令與 Store 對應命令；`savedGame` 提供既有勝方，不能觸發操作。BE-16、BE-24、BE-25、BE-27 的終局保持及 DB-10～DB-12 首讀分別區分改判與把背景先裁定當成同一請求成功。 | 保留初次看到的終局及第一份獨立讀取，避免先呼叫下一個可能掩蓋缺陷的同步或定時評估。 |


## 測試資料與環境

### 環境

- **資料庫**：每個案例以及每筆獨立測試資料以乾淨的 MySQL 8.4 測試庫開始，套用正式遷移。後端使用 `connect_four_test` 的獨立容器。重啟測試保留當次資料庫，結束才重置。獨立讀使用新的連線。依 `research.md` §3–4。
- **僅 Store**：同一份測試資料只連指定的 Store 及其獨立讀取，透過公開 Store 建構子接同一隔離資料庫。不啟動 HTTP/Spring online 程序或任何排程。每次只有案例明列的操作會修改房間。由參考 Store 宣告及研究 §3–4 支持，正式接線仍待實作。
- **HTTP**：使用同一隔離資料庫與真實 REST 服務。啟動環境能註冊業務時鐘及指定先手。採 `research.md` §4 的測試埠 8194、5194；後端獨立案例也可依參考配置用系統分配埠。應用程式實際採用時鐘與排程能否停用尚未驗證。各期限案例只發列出的人工請求，首次讀取前不主動發同步、離房、落子、發訊或定時評估。
- **時間**：t0=2026-12-13T00:00:00Z。以 UTC 控制邏輯時間，精度足以分辨 1 毫秒。開局、無時間需求的落子及聊天保持 t0。期限案例只在明列時點前進，並只讓明列原席送同步。業務時鐘與 NFR 的實際計時分開。
- **先手**：除第二席先手對照外，測試指定小明先手。指定來源的輸出 0／1 分別對應本次房間第一／第二席，若正式先手來源介面調整，應仍能控制兩種結果。房碼、HTTP 房間及玩家 id、gameId 均從原回應擷取。
- **分頁**：清空案例前瀏覽器的儲存並建立獨立情境。只在重整同一分頁時保留原瀏覽器身分。斷線測試隔離指定頁面且維持另一頁連線。NFR 使用兩個前景頁面、同機真後端與 MySQL，無外加網路延遲。計時起點是落子成功回應獲確認，終點是對手看見該手及下一手。
- **測試識別**：小明、小華、小美的測試 Bearer 分別使用獨立的 32 bytes 值，十六進位表示各為 `11`、`22`、`33` 重複 32 次；Store 使用各自對應的 32 bytes 雜湊參數。房 A、三名玩家的 Store UUID 分別為 `10000000-0000-4000-8000-000000000001` 至 `10000000-0000-4000-8000-000000000004`，按上述順序分配。數字「操作 n」代表 `00000000-0000-4000-8000-` 加上 n 的 12 位補零十進位字串，摘要 n 則用 n 作 32-byte big-endian 值。HTTP body 除寫出的欄位外一律含該 operationId，同步及 GET 不帶操作識別。重複建置的獨立房使用新的測試資料，允許沿用案例用操作識別。合法角色以開房和加入回應的成員識別為準。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 等候房 | 房 A，房碼 K7M4PX，小明第一席 | 依 DB-01 呼叫 `registerRoom` | US1 DB-01 之後 |
| Store 兩席房 | 小明、小華各一席，未準備 | Store 等候房；小華以暱稱、小華 UUID、雜湊、操作 2、摘要 2、t0 呼叫 `joinRoom` | US1 DB-02 之後 |
| Store 已開局 | 房 A 已有一局空盤，小明先手 | Store 兩席房；兩席各如 DB-03 準備一次；gameId 從 `savedGame` 讀回 | US1 DB-03 之後 |
| Store 一手對局 | 空盤後小明落第 3 欄，只確認一手 | Store 已開局；小明以操作 7、摘要 7、原 gameId、手 1、欄 3、t0 呼叫 `play` | US1 DB-04 之後 |
| HTTP 小明等候房 | 小明已用暱稱「小明」建房 | 依 BE-01 第一次建房擷取 room.id、room.code、youMemberId | US1 BE-01 之後 |
| HTTP 兩席等候 | 原房，小華加入，小明和小華未準備 | HTTP 小明等候房，再依 BE-02 第一次加入 | US1 BE-02 之後 |
| HTTP 小明已準備 | 小明已準備，小華未準備 | HTTP 兩席等候，小明依 BE-04 準備 | US1 BE-04 之後 |
| HTTP 空盤對局 | 兩席已準備，小明先手，moveCount=0 | HTTP 小明已準備；依 BE-05 由小華準備，保存原 gameId | US1 BE-05 之後 |
| HTTP 開局一手 | 小明第 1 手在第 3 欄底格，小華下一手 | HTTP 空盤對局；依 BE-06 第一次合法落子 | US1 BE-06 之後 |
| HTTP 第 3 欄已滿 | 第 3 欄小明小華交錯共六顆 | HTTP 空盤對局；前六手都下第 3 欄，依回應的手數使用操作 71～76 | US1 BE-06 之後 |
| HTTP 小明直連四 | 一局小明直連四 | HTTP 空盤對局；依 BE-13 的直向序列落子 | US1 BE-13 之後 |
| HTTP 到期等候 | t0+30 秒，小明到期，小華最後在線 t0+24 秒，兩人等候 | HTTP 開局一手；依 BE-21 的第一個時點同步至 paused | US2 BE-21 之後 |
| HTTP 兩則訊息 | 小明「你好」序號 1，小華「<b>將軍</b>」序號 2 | HTTP 開局一手；依 BE-30 送兩則訊息 | US3 BE-30 之後 |
| 空白獨立頁面 | 小明、小華、小美各有乾淨首頁 | 環境段「分頁」開啟首頁 | US1 第一個案例 |
| 瀏覽器一手對局 | 兩人原頁面，小明第一手在第 3 欄 | 如 FE-01 建房與準備，僅由小明在第 3 欄落一手 | US1 FE-01 之後 |

**驗算**：奇數手小明，偶數手小華。前綴序列以 1～7 表示欄；依重力從底列 1 排棋。棋局測試按下列順序逐手使用不同的操作識別，除案例指定的最後一手外每段前置用操作 101 起依手數遞增。

| 棋局 | 欄序列 | 終手 |
| --- | --- | --- |
| 直向 | 1,2,1,2,1,2,1 | 7，小明 |
| 橫向 | 1,1,2,2,3,3,4 | 7，小明 |
| 斜向向右升 | 1,3,6,7,4,5,6,7,6,7,5,4,7 | 13，小明 |
| 斜向向左升 | 7,5,2,1,4,3,2,1,2,1,3,4,1 | 13，小明 |
| 和局 | 4,6,7,5,4,2,3,1,1,2,4,2,3,7,5,7,3,5,7,6,5,6,7,5,7,3,3,1,3,5,6,6,1,6,2,4,2,1,4,4,2,1 | 42，無勝方 |
| 滿盤連四 | 6,2,4,4,3,7,2,6,1,1,7,2,6,5,5,6,4,3,1,3,4,5,1,3,1,7,6,6,3,5,4,5,3,1,5,7,2,2,7,2,7,4 | 42，小華 |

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

- `欄位=值`、「為」、「仍是」、「相等」：比對寫出欄位的完整值；null 表示該欄位存在且值為空。HTTP 數字為狀態碼。對「拒絕」但無單一合約碼的分支，驗證相應業務行為及不該發生的效果。
- 「恰好」、「只有」比對個數及所有條目；「依序」比對條目順序；「原」比對首次成功回應或輸入前獨立讀取的相同欄位；行棋手數以已確認棋步累計。
- 「看到」比對實際可見文字／狀態；欄位停用時輸入不能生效。時間「至多 2 秒」逐手比較同一單調時基上終點減起點，不取平均。顏色比對等值 RGB，字族比對 UI 規劃所列系統字族組合。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建房後可獨立讀回原席位

- **類型**：TDD Slice
- **介面／seam**：D1／`registerRoom`、`members`
- **意圖**：防止建房回傳成功但未提交主持人的席位
- **前置條件**：環境段「資料庫」「測試識別」「時間」
- **輸入**：以房 A、小明、房碼 `K7M4PX`、小明雜湊、操作 1、摘要 1、t0 呼叫 `registerRoom`
- **觀測通道**：回傳的 Admission；新連線 `members(房 A)`
- **預期輸出**：Admission 的 roomId、memberId 等於房 A、小明；保存的成員恰好小明，ready=false，lastSeenAt=t0
- **必須不變**：無，操作前無對應的房間
- **預期 Red**：Admission 成功但獨立讀取找不到小明
- **需求依據**：FR-001、FR-015

#### DB-02 空席的加入交易只提交一次

- **類型**：TDD Slice
- **介面／seam**：D1／`joinRoom`、`members`
- **意圖**：防止競爭同一個空席時提交兩名新成員
- **前置條件**：Fixture「Store 等候房」
- **輸入**：小華、小美各自以自己的識別、暱稱、雜湊、操作 2／3、摘要 2／3、t0 同時加入 `K7M4PX`
- **觀測通道**：兩個呼叫結果及新連線 `members(房 A)`
- **預期輸出**：恰好一個 Admission 成功；獲准者就是房內第二席
- **必須不變**：房內仍有小明的原席位
- **預期 Red**：兩個 Admission 均成功，或保存名單超過兩席
- **需求依據**：FR-002、FR-016

#### DB-03 兩席完成準備後只存一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`joinRoom`、`ready`、`savedGame`
- **意圖**：防止重複準備重新建局
- **前置條件**：Fixture「Store 兩席房」
- **輸入**：小明以自己的雜湊用操作 4、摘要 4 與小華操作 5、摘要 5 並發 `ready(房 A,…,t0,先手 0)`。另以小華操作 6、摘要 6 再準備一次。
- **觀測通道**：兩個準備結果與額外準備前後各一次 `savedGame(房 A)`
- **預期輸出**：前兩次準備後存在一局，兩席已準備，所存先手為小明且棋步清單為空
- **必須不變**：額外準備前後已保存棋局的 id 相等
- **預期 Red**：額外準備換成第二個 game id
- **需求依據**：FR-003、FR-016

#### DB-04 兩個相同落子只存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`play`、`moves`
- **意圖**：防止重送同一手多存棋子
- **前置條件**：Fixture「Store 已開局」
- **輸入**：小明以房 A、小明雜湊、操作 7、摘要 7、原 gameId、手數 1、欄 3、t0 同時呼叫兩次 `play`
- **觀測通道**：兩個回傳及獨立連線 `moves(gameId)`
- **預期輸出**：兩份收據相等且各指向手 1、欄 3；保存棋步按手數恰好為 [(1,3)]
- **必須不變**：原棋局 id 等於開局時 id
- **預期 Red**：兩次回應各確認一手，或獨立讀回兩筆棋步
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 暱稱建房後重送取得原席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房重送分配第二個房間
- **前置條件**：環境段「資料庫」「測試識別」
- **輸入**：小明以操作 11 傳 `{"nickname":"小明"}`，原請求再送一次
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：均為 201；首次 room.status=waiting、room.game=null，room.code 為非空；第二次 room.id、room.code、room.youMemberId、receipt 等於首次
- **必須不變**：第二次 room.members 仍恰好是小明
- **預期 Red**：重送的 room.id 不同
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 加入重送取得同一個有效席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入失去原座位
- **前置條件**：Fixture「HTTP 小明等候房」
- **輸入**：小華以操作 12 傳 `{"code": 原房碼, "nickname":"小華"}`，成功後使用完全相同請求重送
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：均為 201；兩次 room.id 等於原房 id，room.youMemberId 與 receipt 相同；名單恰好是小明和小華，席色相異
- **必須不變**：小明仍占原席
- **預期 Red**：重送得到拒絕，或小華的席位識別改變
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 額滿拒絕第三席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`；D1／`members`
- **意圖**：防止第三名玩家加入已滿等候房
- **前置條件**：Fixture「HTTP 兩席等候」
- **輸入**：小美以操作 13 傳 `{"code": 原房碼, "nickname":"小美"}`
- **觀測通道**：HTTP 回應；`members(roomId)`
- **預期輸出**：409，code=ROOM_FULL
- **必須不變**：保存名單仍恰好小明、小華
- **預期 Red**：回應 201，保存名單多小美
- **需求依據**：FR-002、US1-2

#### BE-04 第一次準備保留等候狀態

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止一方準備便開始棋局
- **前置條件**：Fixture「HTTP 兩席等候」
- **輸入**：小明傳操作 14
- **觀測通道**：HTTP 回應
- **預期輸出**：200，僅小明 ready=true，room.status=waiting，room.game=null
- **必須不變**：名單仍是原兩位成員
- **預期 Red**：小華尚未確認已出現棋局
- **需求依據**：FR-003、US1-3

#### BE-05 第二次有效準備確認唯一空盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`；B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重送準備將已確認棋局換掉
- **前置條件**：Fixture「HTTP 小明已準備」；先手來源分別取 0、1，各自新建房
- **輸入**：小華送操作 15，兩席各同步。小華重送操作 15，兩席再同步。
- **觀測通道**：兩次準備及各次同步回應
- **預期輸出**：準備均為 200，重送收據相同；兩席快照同一 game.id、空盤、moveCount=0；首手由固定來源決定，0 選小明、1 選小華
- **必須不變**：重送前後 game.id、先手與空盤相等
- **預期 Red**：重送後出現不同 game.id，或兩席顯示不同先手
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 合法棋落到欄最低空格並換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重力落到錯誤列
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明以操作 16、原 gameId、turnNumber=1、columnNumber=3 落子；小華以操作 17、同 gameId、turnNumber=2、columnNumber=3 落子
- **觀測通道**：兩次 HTTP 回應與雙方同步
- **預期輸出**：200；第一手在欄 3、底列 1，第二手在欄 3、底列 2；moveCount 分別為 1、2；下一手依次為小華、小明；兩席盤面和下一手相同
- **必須不變**：原 game.id 相同
- **預期 Red**：第二手覆蓋底列，或落到第 3 列
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 拒絕錯誤輪次的玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；D2／`savedGame`
- **意圖**：防止伺服器接受錯誤輪次的玩家的請求
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小華，turnNumber=1、columnNumber=3，送原 gameId 與操作 20（各列各重置）
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：409、code=WRONG_TURN；收到回應後立即查已存棋局
- **必須不變**：已保存棋步、棋局 id、結果與勝方等於請求前
- **預期 Red**：回應 200 且查到新增的一手
- **需求依據**：FR-005、US1-5

#### BE-08 拒絕錯誤手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；D2／`savedGame`
- **意圖**：防止伺服器接受錯誤手數的請求
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明，turnNumber=2、columnNumber=3，送原 gameId 與操作 20（各列各重置）
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：409、code=STALE_TURN；收到回應後立即查已存棋局
- **必須不變**：已保存棋步、棋局 id、結果與勝方等於請求前
- **預期 Red**：回應 200 且查到新增的一手
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕已滿的一欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；D2／`savedGame`
- **意圖**：防止伺服器接受已滿的一欄的請求
- **前置條件**：Fixture「HTTP 第 3 欄已滿」
- **輸入**：小明，turnNumber=7、columnNumber=3，送原 gameId 與操作 20（各列各重置）
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：409、code=COLUMN_FULL；收到回應後立即查已存棋局
- **必須不變**：已保存棋步、棋局 id、結果與勝方等於請求前
- **預期 Red**：回應 200 且查到新增的一手
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕超出盤面的欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；D2／`savedGame`
- **意圖**：防止伺服器接受超出盤面的欄的請求
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明，turnNumber=1，分別測 columnNumber=0 與 8，送原 gameId 與操作 20（各列各重置）
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：400；回應指出欄位越界；收到回應後立即查已存棋局
- **必須不變**：已保存棋步、棋局 id、結果與勝方等於請求前
- **預期 Red**：回應 200 且查到新增的一手
- **需求依據**：FR-005、US1-5

#### BE-11 重送一手不能多落子或換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同一玩家重送一手而生效兩次
- **前置條件**：Fixture「HTTP 空盤對局」
- **輸入**：小明同時送兩份相同操作 21、原 gameId、turnNumber=1、columnNumber=3
- **觀測通道**：兩個回應；小華同步與 `moves(gameId)`
- **預期輸出**：均回 200，同一 receipt.move；moveCount=1、currentMemberId 小華、turnNumber=2；只保存 [(1,3)]
- **必須不變**：原棋局 id 相同
- **預期 Red**：保存兩顆棋，或下一手改回小明
- **需求依據**：FR-016、SC-003

#### BE-12 相同操作識別不能改寫落子資料

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一個操作識別確認兩種棋步
- **前置條件**：Fixture「HTTP 開局一手」
- **輸入**：小明以已確認的操作 16 將 columnNumber 由 3 改為 4，保留 gameId、turnNumber=1
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：409、code=OPERATION_CONFLICT
- **必須不變**：已保存棋步仍恰好 [(1,3)]
- **預期 Red**：收據換成欄 4 或保存了第二手
- **需求依據**：FR-016

#### BE-13 認出各方向連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止完成連四時仍容許下一手
- **前置條件**：Fixture「HTTP 空盤對局」；每列一間新房，按「驗算」走完最後一手之前的欄位
- **輸入**：小明以各列最後欄位、終手手數與原 gameId 送新操作；雙方同步
- **觀測通道**：落子回應、雙方快照及 `savedGame(roomId)`
- **預期輸出**：各列均為 200、result=connect_four、winnerMemberId 小明，雙方快照的 moveCount 等於終手手數，currentMemberId、turnNumber為 null；保存同一勝方
- **必須不變**：先前所有棋步保持原位
- **預期 Red**：仍是 in_progress 或勝方非小明
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 滿盤無連線判和局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四時仍保留下一手
- **前置條件**：Fixture「HTTP 空盤對局」；依「驗算」和局序列落前 41 手
- **輸入**：小華以原 gameId、turnNumber=42、columnNumber=1、操作 62 落子
- **觀測通道**：HTTP 回應及雙方同步
- **預期輸出**：game.result=draw、winnerMemberId=null、moveCount=42，兩份快照 currentMemberId、turnNumber為 null
- **必須不變**：前 41 顆棋的位置相同
- **預期 Red**：滿盤仍可行棋，或指定勝方
- **需求依據**：FR-006、US1-6

#### BE-15 第 42 手連線判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手連四被滿盤和局蓋過
- **前置條件**：Fixture「HTTP 空盤對局」；依「驗算」滿盤連四序列落前 41 手
- **輸入**：小華原 gameId、turnNumber=42、columnNumber=4、操作 62
- **觀測通道**：HTTP 回應、`savedGame(roomId)`
- **預期輸出**：game.result=connect_four、winnerMemberId 小華、moveCount=42，保存 result=connect_four
- **必須不變**：前 41 顆棋的位置相同
- **預期 Red**：回傳並保存 draw
- **需求依據**：FR-006、US1-6

#### BE-16 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後又新增棋步
- **前置條件**：Fixture「HTTP 小明直連四」
- **輸入**：小華以原 gameId、turnNumber=8、columnNumber=2、操作 23 落子
- **觀測通道**：操作回應及首讀 `savedGame(roomId)`
- **預期輸出**：409、code=GAME_FINISHED
- **必須不變**：已存棋步恰好 7 手，result=connect_four，勝方小明
- **預期 Red**：保存第 8 手或改判
- **需求依據**：FR-005、FR-016、US1-5

#### BE-17 等候玩家離開重置準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；D1／`members`
- **意圖**：防止補位後沿用離開前的準備
- **前置條件**：Fixture「HTTP 小明已準備」
- **輸入**：小華用操作 24 離開；查名單後小美用操作 25、「小美」及原房碼加入
- **觀測通道**：離開回應、補位前獨立讀取、加入回應
- **預期輸出**：離開 200 且 room=null；小明 ready=false；小美加入 201，同房兩席都未準備
- **必須不變**：小明的 id 與席色相同
- **預期 Red**：小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-18 最後一席離開後原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`；B1／`POST /api/online/rooms/join`
- **意圖**：防止已關房仍可用原碼加入
- **前置條件**：Fixture「HTTP 小明等候房」
- **輸入**：小明以操作 26 離開；小美以操作 27、「小美」及原房碼加入
- **觀測通道**：兩次 HTTP 回應及 `members(roomId)`
- **預期輸出**：離開 200，加入 404、code=ROOM_NOT_FOUND，原房的有效成員為空
- **必須不變**：無，原本唯一席位由操作釋出
- **預期 Red**：小美收到 201
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁建房並在七手分勝負

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、選欄
- **意圖**：防止兩個獨立頁面未完成同一局
- **前置條件**：Fixture「空白獨立頁面」
- **輸入**：
  1. 小明選「線上雙人」，填「小明」，按「建立房間」。
  2. 小華選「線上雙人」，填「小華」與小明畫面房碼，按「加入房間」。
  3. 小明按「準備」，再由小華按「準備」。
  4. 按 1、2、1、2、1、2、1 交替落子。每次等伺服器確認才送下一手。
- **觀測通道**：兩頁房碼、席位、棋盤、手數、回合，以及落子成功回應與對手畫面的單調時鐘時間
- **預期輸出**：
  1. 小明看到一席和非空房碼。
  2. 兩頁顯示同房碼及兩個不同的席色。
  3. 兩頁空盤且同一先手，只有當前玩家欄位可用。
  4. 前六手從成功確認到對手同時看見該手與新回合各至多 2 秒。第 7 手先手直連四，雙方顯示同一勝方、7 手、所有欄位停用。
- **必須不變**：房碼與兩位原席位自加入後保持一致
- **預期 Red**：兩頁最後出現不同勝方
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊版本在新版之後抵達不回退

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤
- **意圖**：防止較晚抵達的舊回應覆蓋新棋盤
- **前置條件**：Fixture「瀏覽器一手對局」；取得原房當前版本 R 的同步回應並延後交給小明頁面
- **輸入**：小華落第 2 手欄 2。確認小明頁顯示較新的房間版本後，先前收取的 R 才抵達小明頁面。
- **觀測通道**：小明頁和兩次同房同步回應
- **預期輸出**：交付 R 後小明仍看到第 2 手以及「輪到你了」
- **必須不變**：交付 R 前後盤面、手數與欄位可用性相等
- **預期 Red**：手數退到 1，盤面漏掉第 2 手
- **需求依據**：FR-004、US1-4

#### FE-03 本機兩種模式仍能對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止新增線上模式使原本的模式無法走棋
- **前置條件**：Fixture「空白獨立頁面」
- **輸入**：各用一頁進入「同機雙人」「人機對戰」，玩家在第 1 欄落一手
- **觀測通道**：兩頁棋盤、席位和回合
- **預期輸出**：同機棋盤顯示一手並由另一席行棋；人機頁顯示玩家與電腦席，玩家的手確認後電腦自動落一手
- **必須不變**：無，進入模式後才建立棋盤
- **預期 Red**：進入後無棋盤或電腦沒有落子
- **需求依據**：FR-017、US1-8

#### FE-04 線上棋盤採指定色彩與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式和線上棋盤
- **意圖**：防止線上介面失去可辨識的棋色
- **前置條件**：Fixture「瀏覽器一手對局」；小華在第 2 欄落第二手
- **輸入**：讀取線上頁背景、兩色棋子、可聚焦欄位與頁面字族
- **觀測通道**：畫面實際色彩、字族、欄位焦點及棋色文字標示
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，採用系統 sans-serif 方案，盤面棋色有可讀名稱，可聚焦可用欄位
- **必須不變**：無，讀取本身無產品狀態變更
- **預期 Red**：兩位玩家的棋子色彩不能區分
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-05 驗證。

#### DB-05 Store 同步只刷新發起者截止時間

- **類型**：TDD Slice
- **介面／seam**：D3／`sync`、`members`
- **意圖**：防止同步同時延長未返回玩家的期限
- **前置條件**：Fixture「Store 一手對局」
- **輸入**：小華於 t0+1 秒以原雜湊同步一次，傳當下時鐘
- **觀測通道**：回傳與新連線 `members(房 A)`
- **預期輸出**：小華 lastSeenAt=t0+1 秒
- **必須不變**：小明 lastSeenAt=t0，兩位原席位相同
- **預期 Red**：小明的 lastSeenAt 也變為 t0+1 秒
- **需求依據**：FR-010、FR-015

#### DB-06 逾期輪到的人落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華是下一手，t0 後未同步；小明在 t0+26 秒同步
- **輸入**：小華以原雜湊、操作 32、摘要 32、原 gameId、手數 2、欄 2、t0+30 秒呼叫 play。在同一房唯一一次目標呼叫 play 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=timeout，winner 小明
- **必須不變**：保存的原手數 1 與欄 3 不變，兩人最後在線均等於輸入前
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-07 在線者在對手到期時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華是下一手，在 t0+26 秒同步；小明自 t0 未同步
- **輸入**：小華以原雜湊、操作 32、摘要 32、原 gameId、手數 2、欄 2、t0+30 秒呼叫 play。在同一房唯一一次目標呼叫 play 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=timeout，winner 小華
- **必須不變**：保存的原手數 1 與欄 3 不變，兩人最後在線均等於輸入前
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-08 有效但離線的人在對手到期時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華下一手，t0+24 秒同步後離線；小明自 t0 未同步
- **輸入**：小華以原雜湊、操作 32、摘要 32、原 gameId、手數 2、欄 2、t0+30 秒呼叫 play。在同一房唯一一次目標呼叫 play 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=in_progress，winner 空；小華最後在線維持 t0+24 秒
- **必須不變**：保存的原手數 1 與欄 3 不變，兩人最後在線均等於輸入前
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-09 雙方到期時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華下一手，雙方 t0 後未同步
- **輸入**：小華以原雜湊、操作 32、摘要 32、原 gameId、手數 2、欄 2、t0+30 秒呼叫 play。在同一房唯一一次目標呼叫 play 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=void，winner 空
- **必須不變**：保存的原手數 1 與欄 3 不變，兩人最後在線均等於輸入前
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-10 到期者嘗試認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小明是原先手、仍在線（t0+26 秒同步），小華自 t0 未同步
- **輸入**：小華以原雜湊、操作 33、摘要 33、t0+30 秒呼叫 leave。在同一房唯一一次目標呼叫 leave 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=timeout，winner 小明；小華仍在原席且最後在線=t0
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-11 在線者在對手到期時離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小明仍在線（t0+26 秒同步），小華自 t0 未同步
- **輸入**：小明以原雜湊、操作 33、摘要 33、t0+30 秒呼叫 leave。在同一房唯一一次目標呼叫 leave 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=timeout，winner 小明；小明釋出席位
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-12 雙方到期時離開

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；雙方自 t0 未同步
- **輸入**：小華以原雜湊、操作 33、摘要 33、t0+30 秒呼叫 leave。在同一房唯一一次目標呼叫 leave 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=void，winner 空；小華仍是原席
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-13 到期者先同步但另一方仍可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華在 t0+24 秒同步後離線，小明自 t0 未同步
- **輸入**：小明以原雜湊在 t0+30 秒呼叫 sync。在同一房唯一一次目標呼叫 sync 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=in_progress，winner 空；回傳 room.status=paused、小明最後在線仍 t0
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-14 仍在線的人在對手到期時同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；小華於 t0+26 秒同步，小明自 t0 未同步
- **輸入**：小華以原雜湊在 t0+30 秒呼叫 sync。在同一房唯一一次目標呼叫 sync 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=timeout，winner 小華；小華 lastSeenAt 更新為 t0+30 秒
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-15 雙方到期時同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期分支未將應有裁定與席位狀態完成保存
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」；雙方自 t0 未同步
- **輸入**：小明以原雜湊在 t0+30 秒呼叫 sync。在同一房唯一一次目標呼叫 sync 完成後，立即作首次讀取。
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前；先保留目標呼叫回傳或例外
- **預期輸出**：result=void，winner 空；最後在線均仍 t0
- **必須不變**：保存的原手數 1 與欄 3 不變
- **預期 Red**：第一份獨立保存讀取與此列預期結果不同，或已到期的身分被更新最後在線
- **需求依據**：FR-010、FR-015、FR-016

#### DB-16 獨立定時評估保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`
- **意圖**：防止定時評估只計算而未提交結果
- **前置條件**：Fixture「Store 一手對局」；小華於 t0+26 秒同步，小明自 t0 未同步
- **輸入**：環境段「僅 Store」；傳 t0+30 秒時鐘，呼叫 assessRooms 一次
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前
- **預期輸出**：result=timeout，winner 小華
- **必須不變**：原手數 1 與欄 3；兩位最後在線值相同
- **預期 Red**：獨立讀取 result=in_progress
- **需求依據**：FR-010、FR-015

#### DB-17 落子成功也不能延長在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`members`
- **意圖**：防止當前玩家成功落子時重設最後在線
- **前置條件**：Fixture「Store 一手對局」；環境段「僅 Store」
- **輸入**：小華以原雜湊、操作 34、摘要 34、原 gameId、手數 2、欄 2、t0+4 秒落子
- **觀測通道**：首讀 `savedGame(roomId)`；再讀 `members(roomId)`，兩者均在其他操作之前
- **預期輸出**：保留新手 (2,2)，兩位 lastSeenAt 均為 t0
- **必須不變**：第一手 (1,3) 及原座位相同
- **預期 Red**：小華 lastSeenAt 被寫成 t0+4 秒
- **需求依據**：FR-010

#### BE-19 暫離門檻含正好 5 秒

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`；B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止達 5 秒仍接受在場玩家的棋步
- **前置條件**：Fixture「HTTP 開局一手」；小華下一手，於 t0+4 秒同步；小明自 t0 未同步
- **輸入**：在獨立房分別將時鐘定在 t0+4.999 秒、t0+5 秒、t0+5.001 秒，均由小華以操作 35、原 gameId、手數 2、欄 2 落子
- **觀測通道**：落子回應；先讀 savedGame 與 members，再由小華同步
- **預期輸出**：界線前 200，保存第 2 手；在界線及其後 409、code=GAME_PAUSED，同步為 paused
- **必須不變**：拒絕分支保留原手與結果，觀測前不刷新任何最後在線值
- **預期 Red**：5 秒的落子仍回 200 且保存第二手
- **需求依據**：FR-009、FR-010、US2-2

#### BE-20 30 秒前原席可接回

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止仍在期限內的原席被視為逾期
- **前置條件**：Fixture「HTTP 開局一手」；小華於 t0+26 秒同步，小明自 t0 未同步
- **輸入**：小明在 t0+29.999 秒用原 Authorization 同步
- **觀測通道**：HTTP 回應和獨立 `members(roomId)`
- **預期輸出**：200、status=playing、canAct=true，小明 lastSeenAt=t0+29.999 秒
- **必須不變**：房、座位、原棋局 id、棋步及下一手相同
- **預期 Red**：仍為 paused，或以另一席返回
- **需求依據**：FR-010、FR-011、US2-3

#### BE-21 到期者不能藉返回復活

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已到期的同步重設原期限
- **前置條件**：Fixture「HTTP 開局一手」；小華於 t0+24 秒同步後離線，小明自 t0 未同步
- **輸入**：小明於 t0+30 秒及 t0+30.001 秒以原憑證同步；另以新房將兩角色互換重跑
- **觀測通道**：每次 HTTP 回應後先讀 savedGame 和 members，再送下一請求
- **預期輸出**：第一次及第二次均 200、status=paused、canAct=false、原身分 presence=expired；保存尚無勝方
- **必須不變**：原手數 1、欄 3；逾期者 lastSeenAt 仍是 t0，其他席位 lastSeenAt 相同
- **預期 Red**：同步回 playing，或逾期席最後在線被改寫
- **需求依據**：FR-010、FR-011、US2-4

#### BE-22 逾期者未能透過正當輪次落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法輪次的過期原席仍可落子
- **前置條件**：Fixture「HTTP 開局一手」；小華下一手，小明 t0+26 秒同步，小華 t0 後未同步
- **輸入**：小華於 t0+30 秒送操作 36、原 gameId、手 2、欄 2
- **觀測通道**：HTTP 回應，之後首讀 savedGame 及 members，再用小明同步
- **預期輸出**：回應拒絕；首讀 result=timeout、winner 小明；小明同步得到終局。
- **必須不變**：原棋步一手及小華最後在線 t0
- **預期 Red**：回 200、新增第 2 手，或首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-23 仍在線的合法輪次不能蓋過期限裁定

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線玩家在應判勝時繼續寫入棋盤
- **前置條件**：Fixture「HTTP 開局一手」；小華下一手，t0+26 秒同步；小明自 t0 未同步
- **輸入**：小華於 t0+30 秒送操作 36、原 gameId、手 2、欄 2
- **觀測通道**：HTTP 回應及首讀 savedGame，之後小華同步
- **預期輸出**：回應拒絕；首讀 result=timeout、winner 小華；小華同步讀到該終局
- **必須不變**：棋步只有原一手
- **預期 Red**：回應 200、首讀多一手，或首讀仍 in_progress
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### BE-24 等候時對手先返回則判其勝

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在仍有資格的對手先回來時持續等待
- **前置條件**：Fixture「HTTP 到期等候」
- **輸入**：小華以原憑證在 t0+31 秒同步，然後小明在相同時刻再以逾期憑證同步
- **觀測通道**：首次同步回應，首讀 savedGame 及 members，第二次同步回應
- **預期輸出**：小華第一次同步即 status=finished、game.result=timeout、winnerMemberId 小華；首次保存同結果。小明再同步仍 canAct=false 且終局相同
- **必須不變**：原棋步與小明 lastSeenAt 相同
- **預期 Red**：小華返回後仍 paused，或小明返回改判
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 仍在等待的另一方也到期則作廢

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止兩方期滿後仍保存等待結果
- **前置條件**：Fixture「HTTP 到期等候」
- **輸入**：小華在 t0+54 秒以原憑證同步，接著原時刻小明同步
- **觀測通道**：第一次同步回應、首讀 savedGame 及第二次同步回應
- **預期輸出**：第一份回應已 finished、result=void、winnerMemberId=null；首讀亦為 void；第二份仍為 void
- **必須不變**：原棋步及兩人的最後在線相同
- **預期 Red**：作廢前提已達卻保存 timeout 或 in_progress
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-26 正常或暫離中的離開保存認輸

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在可認輸狀態離開卻未保存對手勝方
- **前置條件**：Fixture「HTTP 開局一手」；每列重建：t0+4 秒（均在線）、t0+5 秒（小明 t0+4 秒同步、小華當刻暫離）
- **輸入**：小華在指定時點用原憑證送操作 37，再原樣重送一次
- **觀測通道**：每次回應；重送前先讀 savedGame 與 members，再由小明同步
- **預期輸出**：首次 200，首讀 result=resignation、winner 小明，小華席釋出；重送回原 receipt 和 room=null，終局一致
- **必須不變**：原棋步與小明最後在線保持相同，直到作為後續驗證的小明同步
- **預期 Red**：暫離但未到期的原席離開後首讀仍 in_progress
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-27 離開處理不能改判已生效的期限

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開先按認輸處理而蓋過期限
- **前置條件**：Fixture「HTTP 開局一手」；小明 t0+26 秒同步，小華自 t0 未同步；各場景另建房
- **輸入**：t0+30 秒各送操作 38：場景一小華離開；場景二小明離開；場景三雙方自 t0 未同步，由小華離開
- **觀測通道**：HTTP 回應；首讀 savedGame 及 members
- **預期輸出**：場景一小華遭拒，保存 timeout、小明勝；場景二小明獲准釋位，仍保存 timeout、小明勝；場景三拒絕且保存 void、無勝方
- **必須不變**：各場景原一手不變；拒絕者的原席及其最後在線保持不變
- **預期 Red**：任何場景保存 resignation 或 in_progress
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-28 重啟仍可續到原棋局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止同一資料庫重啟後喪失原席及原盤
- **前置條件**：Fixture「HTTP 開局一手」；小華於 t0+26 秒同步，小明自 t0 未同步
- **輸入**：關閉 HTTP 服務並以原資料庫重啟；在 t0+29 秒以小明原憑證同步
- **觀測通道**：首次 HTTP 回應，重啟前與重啟後的 `savedGame`
- **預期輸出**：200、原房、原小明席，status=playing；兩邊保存記錄相等
- **必須不變**：棋局 id、手數 1、3 欄底格與小華下一手相同
- **預期 Red**：小明用原憑證無法返回，或返回空盤
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-29 房碼不能取代原身分

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`；B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止知道房碼的新人取得原玩家席位
- **前置條件**：Fixture「HTTP 開局一手」；小明未同步至 t0+6 秒，小華 t0+4 秒同步
- **輸入**：小美以操作 39 及原房碼加入，再用自己的 Bearer 對原房同步
- **觀測通道**：兩個 HTTP 回應及獨立 members 讀取
- **預期輸出**：加入拒絕且未獲新席，同步拒絕且沒有房內狀態
- **必須不變**：保存的兩位原成員與棋局相同
- **預期 Red**：小美得到小明的位置或房內快照
- **需求依據**：FR-011、FR-016、US2-3

#### FE-05 從一手棋重連及逾期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／斷線與續局
- **意圖**：防止續局丟掉最後確認的一手
- **前置條件**：Fixture「瀏覽器一手對局」；兩個獨立房各一組同樣頁面；環境段「分頁」
- **輸入**：
  1. 中止兩個房間小明頁面的連線。小華持續同步。控制業務時鐘前進到 t0+5 秒。
  2. 第一個房間在 t0+29 秒恢復小明連線並重整原頁面；兩頁繼續等待已確認快照。
  3. 保留第二個房間小明離線，小華最後確認在線為 t0+26 秒；令時鐘到 t0+30 秒後由小華同步。再次恢復原來小明頁面。
- **觀測通道**：雙方畫面房碼、席色、盤面、手數、回合與欄位狀態
- **預期輸出**：
  1. 小華看到「等待重連」，第 3 欄底格保留、各欄停用。
  2. 原房、原小明席及原盤恢復，小華仍是下一手。
  3. 小華看到自己因對手逾時獲勝，雙方均鎖盤，重整後勝方相同。
- **必須不變**：第一手棋位維持第 3 欄底格
- **預期 Red**：原頁重整出現新席或空盤
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-06 對戰離開顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手認輸後留下的頁面仍可落子
- **前置條件**：Fixture「瀏覽器一手對局」；環境時間未達 5 秒
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華的頁面
- **預期輸出**：看到「小華獲勝。小明已認輸」；所有欄停用
- **必須不變**：原一手及棋位相同
- **預期 Red**：小華仍可點欄落子
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-07 驗證。

#### BE-30 原文字與順序能跨服務重啟

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止服務重啟後房內訊息順序或內容遺失
- **前置條件**：Fixture「HTTP 開局一手」
- **輸入**：小明以操作 41 送 `{"messageText":"你好"}`，小華以操作 42 送 `{"messageText":"<b>將軍</b>"}`；以同資料庫重啟服務，原兩席各讀 GET messages
- **觀測通道**：兩次送出回應與重啟前後雙方 GET；首讀 savedGame 與 members
- **預期輸出**：兩位讀得相同依序清單，恰好序號 1 小明「你好」、序號 2 小華「<b>將軍</b>」，原作者 id；重啟前後相等
- **必須不變**：送出前後原手數、欄位、下一手及雙方最後在線相同
- **預期 Red**：第二則在重啟後消失或順序顛倒
- **需求依據**：FR-012、FR-014、FR-015、US3-1、US3-3

#### BE-31 同一則訊息重送只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送後訊息有兩個序號
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小華同時重送兩次原操作 42，內容保持 `<b>將軍</b>`
- **觀測通道**：HTTP 回應及小明 GET messages
- **預期輸出**：兩份原收據相等，receipt.message.sequenceNumber=2；清單仍依序為 1、2
- **必須不變**：兩個既有作者與文字相同
- **預期 Red**：收到新序號 3 或新增第三則
- **需求依據**：FR-012、FR-016

#### BE-32 房外不得讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外頁面讀到房內文字
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小美用自己的 Bearer 及原 roomId GET messages
- **觀測通道**：HTTP 回應；小明讀取已存訊息
- **預期輸出**：403、code=ROOM_FORBIDDEN；回應不含原房或兩則文字
- **必須不變**：原清單仍恰有兩則及原順序
- **預期 Red**：小美讀到「你好」
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-33 房外不得寫入訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止無原席的訪客寫入訊息
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小美用操作 43、原 roomId、`{"messageText":"我是訪客"}` 送出
- **觀測通道**：HTTP 回應；小明讀取已存訊息
- **預期輸出**：403、code=ROOM_FORBIDDEN；回應沒有房內狀態
- **必須不變**：原清單仍恰有兩則及原順序
- **預期 Red**：清單出現「我是訪客」
- **需求依據**：FR-013、FR-016、US3-2

#### BE-34 純空白不新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止將純空白儲存成合法訊息
- **前置條件**：Fixture「HTTP 兩則訊息」
- **輸入**：小華送操作 44，messageText 是兩個半形空格
- **觀測通道**：HTTP 回應及 GET messages
- **預期輸出**：400，拒絕純空白並提供繁體中文提示
- **必須不變**：原清單仍恰有兩則及原順序
- **預期 Red**：回 200 並新增空白為第三則
- **需求依據**：FR-013、US3-2

#### BE-35 100 個 Unicode 碼位是可接受的上限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止用 UTF-16 長度或錯誤門檻判定 100 碼位
- **前置條件**：Fixture「HTTP 兩則訊息」；每筆從獨立新房開始
- **輸入**：小明送操作 45，messageText 分別為一個「好」、99 個、100 個和 101 個 `😀`
- **觀測通道**：HTTP 回應及 GET messages
- **預期輸出**：1、99、100 碼位均回 200，保存對應原文字。101 碼位回 400，拒絕超長並提供繁體中文提示
- **必須不變**：每房原兩則作者與文字、順序保持一致；101 碼位分支沒有第三則
- **預期 Red**：100 個 😀 被拒，或 101 個被存入
- **需求依據**：FR-012、FR-013、US3-2

#### BE-36 發訊息成功不能算在線報到

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止合法發訊息在尚未到期時延長期限
- **前置條件**：Fixture「HTTP 開局一手」；時鐘 t0+4 秒，尚未有同步
- **輸入**：小華傳操作 46，messageText=`你好`
- **觀測通道**：HTTP 回應；先讀 members 與 savedGame，再讀 GET messages
- **預期輸出**：200；讀得原文字與作者；小華 lastSeenAt=t0
- **必須不變**：原手與下一手、另一人的最後在線維持相同
- **預期 Red**：成功送出後小華 lastSeenAt 變成 t0+4 秒
- **需求依據**：FR-010、FR-012

#### BE-37 到期原席的訊息拒絕仍需保存裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`
- **意圖**：防止以有效文字走到期分支後裁定尚未保存
- **前置條件**：Fixture「HTTP 兩則訊息」；小華為到期原席，小明於 t0+26 秒同步
- **輸入**：小華於 t0+30 秒用新操作 47 送 `{"messageText":"逾期文字"}`
- **觀測通道**：HTTP 回應後立即首讀 savedGame 及 members，再由小明 GET messages；沒有任何觀測用 sync
- **預期輸出**：403、code=RECONNECT_EXPIRED；首讀 result=timeout、winner 小明
- **必須不變**：小華 lastSeenAt=t0；原棋步和兩則消息保持相同
- **預期 Red**：回 200、新增訊息，或首讀仍未保存 timeout
- **需求依據**：FR-010、FR-013、FR-016

#### BE-38 在線原席發訊息不得把終局延後

- **類型**：TDD Slice
- **介面／seam**：B4、D2／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`
- **意圖**：防止在線成員合法發訊息卻略過對手已生效的逾期裁定
- **前置條件**：Fixture「HTTP 兩則訊息」；小華自 t0 未同步，小明於 t0+26 秒同步
- **輸入**：小明在 t0+30 秒用新操作 48 送 `{"messageText":"收到"}`
- **觀測通道**：HTTP 回應後立即首讀 savedGame 及 members，再 GET messages；沒有觀測用 sync
- **預期輸出**：200；room.game.result=timeout、winnerMemberId 小明；首讀保存同一裁定，清單第三則為小明「收到」
- **必須不變**：原棋步與兩席最後在線相同
- **預期 Red**：200 且訊息已保存，但回應或首讀顯示仍在進行
- **需求依據**：FR-010、FR-012、FR-015

#### BE-39 發訊息無法將等待中的有效離線席視為返回

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止發訊息使仍離線的成員成為在線勝方
- **前置條件**：Fixture「HTTP 兩則訊息」；小華 t0+24 秒同步後離線，小明自 t0 未同步
- **輸入**：小華在 t0+30 秒用新操作 48 送 `{"messageText":"收到"}`
- **觀測通道**：回應後首讀 savedGame、members，再 GET messages；沒有觀測用 sync
- **預期輸出**：合法訊息回 200；room.status=paused、game.result=in_progress；無保存勝方
- **必須不變**：小華 lastSeenAt=t0+24 秒，小明仍 t0，原棋步保留
- **預期 Red**：小華被判 timeout 勝方，或 room.status 變為 playing
- **需求依據**：FR-010、FR-012、FR-015

#### BE-40 雙方到期時發訊息不能延後作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止訊息拒絕讓已生效的雙逾期仍未裁定
- **前置條件**：Fixture「HTTP 兩則訊息」；兩席自 t0 未同步
- **輸入**：小華在 t0+30 秒用新操作 49 送 `{"messageText":"仍在嗎"}`
- **觀測通道**：回應後首讀 savedGame、members；再以原成員讀取合法可取得訊息的 GET
- **預期輸出**：拒絕發送；首讀 result=void、沒有勝方
- **必須不變**：棋步、最後在線及可讀訊息的既有順序保持相同
- **預期 Red**：首讀 result=in_progress，或收到訊息成功回應
- **需求依據**：FR-010、FR-013、FR-016

#### FE-07 兩頁交換原文並在原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與原頁重整
- **意圖**：防止原頁重整後房內消息顯示不完整
- **前置條件**：Fixture「瀏覽器一手對局」；另開小美獨立訪客頁
- **輸入**：
  1. 小明送「你好」，小華再送「<b>將軍</b>」。
  2. 小明使用原頁重整。
  3. 小美以原房碼與自己的訪客身分嘗試進房查看聊天。
- **觀測通道**：兩個房內頁面與小美的房外頁面的訊息列、暱稱、原盤回合與席位
- **預期輸出**：
  1. 兩頁顯示恰好兩則，按送出順序顯示作者及原文字，含字面標記。
  2. 仍以小明原席返回，同房兩頁的兩則訊息、棋步、盤面手數及小華下一手均與重整前相同。
  3. 房外頁顯示 0 則該房訊息。
- **必須不變**：盤面、手數與回合始終等於聊天前
- **預期 Red**：重整後訊息順序顛倒或漏掉原文字
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-3

#### FE-08 拒絕無效聊天並保留輸入

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄位
- **意圖**：防止無效草稿在送出失敗時消失
- **前置條件**：Fixture「瀏覽器一手對局」；小明先送「你好」
- **輸入**：小華分兩次輸入兩個半形空格與 101 個「好」，各嘗試傳送
- **觀測通道**：小華頁面聊天錯誤、草稿、兩頁訊息列
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」；草稿等於各次輸入
- **必須不變**：原列表只有小明「你好」
- **預期 Red**：沒有顯示拒絕或草稿清空
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 兩個前景頁面、無外加延遲時，從落子確認到對手看見該手及新回合至多 2 秒 | Acceptance Journey 逐手斷言 | FE-01 | 每手有直接上限，規格無百分位或額外統計門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-03、BE-18 |
| FR-003 | US1 | DB-03、BE-04、BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-04、BE-06、BE-07、BE-08、BE-09、BE-10、BE-16、FE-01、BE-22、BE-23 |
| FR-006 | US1 | BE-13、BE-14、BE-15、FE-01 |
| FR-007 | US1 | BE-17、BE-18 |
| FR-008 | US2 | BE-26、BE-27、FE-06 |
| FR-009 | US2 | BE-19、FE-05 |
| FR-010 | US2、US3 | DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-27、BE-28、FE-05、BE-36、BE-37、BE-38、BE-39、BE-40 |
| FR-011 | US2、US3 | BE-20、BE-21、BE-28、BE-29、FE-05、FE-07 |
| FR-012 | US3 | BE-30、BE-31、BE-35、BE-36、BE-38、BE-39、FE-07 |
| FR-013 | US3 | BE-32、BE-33、BE-34、BE-35、BE-37、BE-40、FE-07、FE-08 |
| FR-014 | US3 | BE-30、FE-07 |
| FR-015 | US1、US2、US3 | DB-01、DB-04、BE-13、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-24、BE-25、BE-26、BE-28、BE-30、BE-38、BE-39、FE-07 |
| FR-016 | US1、US2、US3 | DB-02、DB-03、DB-04、BE-01、BE-02、BE-05、BE-11、BE-12、BE-16、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-29、BE-31、BE-32、BE-33、BE-37、BE-40 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-04、BE-11 |
| SC-004 | US3 | FE-07 |
| SC-005 | US3 | BE-32、FE-07 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-18 |
| US1-3 | US1 | BE-04、BE-05、FE-01 |
| US1-4 | US1 | BE-06、FE-01、FE-02 |
| US1-5 | US1 | BE-07、BE-08、BE-09、BE-10、BE-16 |
| US1-6 | US1 | BE-13、BE-14、BE-15、FE-01 |
| US1-7 | US1 | BE-17、BE-18 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-26、FE-06 |
| US2-2 | US2 | BE-19、FE-05 |
| US2-3 | US2 | BE-20、BE-28、BE-29、FE-05 |
| US2-4 | US2 | BE-21、BE-22、BE-23、BE-24、BE-25、BE-27、FE-05 |
| US3-1 | US3 | BE-30、FE-07 |
| US3-2 | US3 | BE-32、BE-33、BE-34、BE-35、FE-08 |
| US3-3 | US3 | BE-30、FE-07 |

- NFR-001、SC-002、FR-017、FR-018 在真實畫面觀察，後端測試無法驗證可見時間、模式入口、畫面樣式。SC-003 由 DB-04、BE-11 在同一原身分與操作識別同時提交，畫面按鈕的防重送不能證明兩個請求的原子性。FR-015、FR-016 跨故事驗收由各列關聯案例的相應操作與原席覆蓋。

## 風險與未涵蓋

- **實際可執行性**：`research.md` §1、3–4 的宣告及片段證明入口與可用的隔離方式，完整應用仍待實作。隔離的 Store 測試必須維持原席、參數、交易及真資料庫；實際授權、交易與 HTTP 接線由後端整合及旅程驗證。
- **HTTP 排程歸因**：線上 profile 參考配置宣告定時評估每秒執行。固定時鐘只能控制條件何時生效，不能阻止相同時間點背景工作提交。BE-22、BE-23、BE-27 保留 HTTP 整合，DB-06～DB-12 在同一角色資格和時點隔離並立即獨立讀回。BE-21、BE-24、BE-25 的回應證明原席恢復或逾時行為；DB-13～DB-15 另外識別同步自己的寫入。DB-16 證明一次評估的寫入，排程接線與真實週期仍待驗證。
- **房內訊息逾時**：BE-36 的首個唯讀成員查詢可找出錯誤續期。BE-37～BE-40 的 HTTP 及獨立唯讀結果仍可能由定時評估寫成，無證據證明發訊命令本身完成裁定。現有公開入口未提供等價的隔離發訊交易，尚缺能停用排程的接線、可證明寫入來源與先後的公開證據，或可離開 HTTP 單獨執行且保留完整交易與授權的發訊入口。
- **等待狀態及離席**：`savedGame` 可首讀終局與棋步，`members` 可首讀在席者最後在線值。無獨立唯讀房間 status 邊界，故 DB-08 無法確認 paused 的保存時點。成功離開後 `members` 不會回傳離席成員，無法觀測釋位以前是否曾錯誤更新該成員的最後在線。離開拒絕分支及終局則有獨立斷言。
- **異常交易與接線**：沒有公開能力可在單次提交內可靠地切斷資料庫連線並讀出責任歸因。保留真資料庫、重啟及重送案例；未證明每個中斷點回滾。控制瀏覽器回應交付順序需要 Playwright 可掌控回應交付，實際應用接線需在 FE-02 建立時驗證。
- **本地量測**：FE-01 依規格只量測無額外網路延遲的本機雙前景頁面。沒有量測外部網路、背景分頁或隨機先手的分布。
