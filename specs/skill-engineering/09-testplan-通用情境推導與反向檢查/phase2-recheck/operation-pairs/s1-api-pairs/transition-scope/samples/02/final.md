# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](project/specs/001-connect-four-online/spec.md)、[plan.md](project/specs/001-connect-four-online/plan.md)、[研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[REST 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。納入三個 User Story、既有模式回歸、持久一致性及雙前景頁同步門檻。
- **不納入**：
  - 公開配對、會員、排行、對戰技能、線上再戰或單方重開、跨裝置接管和歷史清單，依 spec.md 的 Out of Scope。FR、NFR、SC 均有案例。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 提供有權雙席、可觀測的棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 從有權雙席及已確認第一手開始，比較原位與終局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 對同一棋局驗證聊天不動盤及到期後的讀寫限制。 |

- US1 先建立房間及落子，US2 據此驗證期限和原位恢復，US3 再沿用已確認棋局和到期資格驗證聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | 公開 Store 與真 MySQL、HTTP 整合（JUnit 5、Spring Boot Test、Testcontainers、JaCoCo） | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | Chromium 畫面、雙頁驗收（Playwright Chromium） | `npm --prefix connect-four/frontend run test:e2e`（research.md §4 規劃，參考 package.json 尚未宣告此指令） |

前端及後端各執行相應測試；Store 案使用後端測試組的隔離資料庫。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局


| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 模式選單、等候房、欄按鈕、棋盤 | F1、F2 | 雙頁接線、落子可用性、同步時效及模式回歸 | 失敗前後實際存入何值 |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | 准入、請求重送與競爭、唯一開局 | 未觀測的部分寫入 |
| POST /api/online/rooms/{roomId}/moves | B2 | 輪次、手數、重力、連四、重播及拒絕 | HTTP 回應單獨不能證明資料已提交 |
| POST /api/online/rooms/{roomId}/leave | B3 | 原身分離席與房碼生命週期 | 停機後資料是否還原 |
| OnlineRoomStore.registerRoom、members、createGame、addMove、savedGame、moves | D1、D2 | 原席、實際棋步與已存棋局（research.md §3） | 直接寫入的 setup 不證明 HTTP 授權；唯讀邊界不產生裁定 |

### US2 離線後在期限內續局


| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 原頁重整、等待重連提示、離開確認 | F3 | 正確顯示原座位或終局並鎖盤 | 誰寫入裁定 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | 真憑證、回應形狀、返回、終局 | 排程可能先寫入相同結果 |
| OnlineRoomStore.assessRooms、members、savedGame | D2、D3 | 以單獨時鐘觸發的延期裁定及已提交資料 | Controller 接線、排程實際啟用 |
| OnlineRoomStore.play、leave、sync | D2、D3 | 具原憑證雜湊與實際 MySQL 的操作結果 | Bearer 解析及 HTTP 映射；命令實作效果待案例證實 |

- **候選與歸因**：HTTP moves、leave、sync 各保留真實 Bearer、回應與接線。B3 定時評估、其他會員的同步、會評估的其他命令均可能在 HTTP 首讀前完成裁定。排程參考使用 online profile 及一秒延遲，Clock 只控制業務時點。依 research.md §3–4，用不啟動 HTTP 的隔離 MySQL 與公開 Store 連線，讓 play、leave、sync 取得同一原席雜湊、原操作 ID、請求摘要、棋局和時間，獨立驗證資料效果。服務同義方法接受 authorization，但完整建構與隔離方式未提供。領域 play、evaluate、checkIn、resign、finish 只可證明記憶體規則；Store addMove、createGame 等直接建立資料方法只作前提。assessRooms 是 DB-04、DB-05 的目標，也是其他案例的可能補寫者。排程方法不公開。
- **首次取證**：members、savedGame、moves 都是讀取；先用其取得所需已提交值，才容許任何額外同步、評估或其他命令。它們無法直接讀房間保存的 status、已離席者的時間、收據與聊天。命令回傳的 Room.status 可佐證可見等待，沒有可讀的提交狀態則列風險。Store 宣告中的交易、授權與重播效果於相應案例實作後驗證，HTTP 代碼由原整合案例驗證。

### US3 在同一房間交換訊息


| seam | 介面 | 能抓到 | 抓不到 |
| 原頁聊天室、文字內容、重整 | F4 | 原字串、發訊者、順序、可見權限 | 拒絕時是否曾寫入再修復 |
| POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages | B4、D4 | 發訊、權限、排序、持久讀回 | 研究沒有可確認的公開 Store 聊天方法；不能單靠 HTTP 排除排程先裁定 |
| POST /api/online/rooms/{roomId}/sync、OnlineRoomStore.savedGame、members | B3、D2、D3 | 受限快照與首次唯讀棋局、最後在線 | sync 是可能另寫狀態的命令；Store 讀取不觀察聊天收據 |

- **B4 觀測與歸因**：GET messages 依合約只讀且須用合格原席。對遭拒的到期席分別驗回應的保密與合格席首讀的資料原值。新訊息及重播皆走 POST messages；已知較小公開邊界沒有相同的聊天權限、收據與訊息交易。sync 可續期或完成裁定，assessRooms 可補寫裁定，兩者都不執行聊天命令。按各案先取得 HTTP 回應和 Store 棋局及時鐘，再做 GET；不得先讓暫離的合格席同步返回。B3 的到期同步繼續驗 HTTP 受限快照中的聊天欄位，US2 的 Store 同步只提供棋局及在線時間證據。

## 測試資料與環境

### 環境

- **資料庫**：每案從隔離的 MySQL 8.4 `connect_four_test` 空資料開始並套用遷移；同案重啟 HTTP 沿用資料庫。獨立 Store 使用同一隔離 MySQL 的連線，先在該隔離資料庫套用遷移，該組案例不啟動 HTTP 應用或排程。命令完成後以另一條連線唯讀取證。此環境依 research.md §3–4 的連線來源與公開 Store 建構能力規劃。
- **識別**：小明、小華、小美持各自高熵 Bearer。Store 使用原 Bearer 雜湊及請求摘要。UUID n 指有效固定值 `40000000-0000-4000-8000-0000000000nn`，nn 為十進位兩位的 n；多手棋使用每手不同 UUID（100 起，用末十二位表示）；房、棋局、會員 ID 取自成功回應或 Store 建立時的識別值。Store 自建房、紅席、黃席、棋局依序用 UUID 19、20、21、22。
- **時間**：邊界案例 t=0 固定 2026-12-13T00:00:00Z，t 為相對秒，微秒依 D3。期限案例在開局並保存第 1 手後，兩席在 t=0 各同步一次以建立共同基線，再按個案於 t=4、10 或 26 由小華同步。每次前置同步完成後確認兩席時間與棋局基線，前進時鐘後在目標請求前不送其他命令。HTTP 期限案例關閉其他客戶端的寫入與輪詢，期限內除了指定同步不得另確認在線。無關時間的後端案例維持 t=0。research.md §3–4 證實參考環境可控制 Clock、跨 HTTP 重啟與注入資料連線。HTTP 排程的實際啟用與隔離未經驗證。時鐘只控制業務時間，不能控制排程交錯。小華先手和動態測試服務埠依目標實作驗證；雙頁使用研究規劃的測試埠。
- **先手**：受控先手預設小明，準備案例另以小華驗證另一合法輸出。紅黃席與原會員 ID 取自建房、入房回應。
- **雙頁**：測試用 Chromium 的兩個獨立瀏覽器情境，以原頁重整保留原席。瀏覽器連正式測試 HTTP 與獨立資料庫，測試前後端埠採 research.md §2 的 5194、8194。候選服務與畫面尚待開發。
- **同步量測**：兩頁連線並在前景，在同一主機、不加網路延遲、使用實際時鐘與前景每秒同步。以共用單調時基從小明落子成功確認到小華畫面出現新棋及回合逐手記錄時間與對手的新回合狀態。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 小明房 | PLAN01、小明原席 | 依 DB-01 對公開 Store 以 PLAN01 及小明身分建房。 | US1 DB-01 之後 |
| 小明房 | 小明獨占等候房 | 小明 UUID 1、nickname=小明，POST /api/online/rooms；保存回傳 ID 與房碼。 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華未準備 | 在「小明房」用 UUID 2、nickname=小華、原 code，POST /api/online/rooms/join。 | US1 BE-03 之後 |
| 空盤對局 | 雙席、空棋盤、小明先手 | 在「雙席等候」分別以 UUID 4、5 POST /api/online/rooms/{roomId}/ready。 | US1 BE-06 之後 |
| 一手棋局 | 欄 1 底格小明棋，輪到小華 | 在「空盤對局」用 UUID 7、原 gameId、turnNumber=1、columnNumber=1 POST /api/online/rooms/{roomId}/moves；畫面案可用「線上雙人」建房、加入、雙方準備，小明按欄 1。 | HTTP 自 US1 BE-09；雙頁自 US1 FE-01，均於該案之後 |
| 七手終局 | 小明直連四獲勝 | 在「空盤對局」以新操作 UUID 依序交替下 1,2,1,2,1,2,1，從首手起手數遞增。 | US1 BE-17 之後 |
| Store 雙席 | PLAN01、小明紅席、小華黃席 | 由「Store 小明房」以小華的 memberId、暱稱小華、黃席、憑證雜湊、t=0 呼叫 `addMember` 並確認成功。DB-02 首次建立此資料。 | US1 DB-02 之後 |
| Store 一手棋局 | 小明先手，欄 1 底格一手，輪到小華 | 由「Store 雙席」以原 roomId、測試 gameId、小明 memberId 和 t=0 呼叫 `createGame`，再用 `addMove` 保存第 1 手欄 1。 | US1 DB-02 之後 |
| Store 原落子收據 | 小明原成功第 1 手欄 1 與該收據 | 依 DB-06 以小明原雜湊、UUID 7、該局與原棋步摘要由 Store.play 落子，保存回傳收據。之後兩席在 t=0 各以原雜湊同步。 | US2 DB-06 之後 |
| Store 期限時序 | 已確認一手，兩席最後在線 t=0 | 在「Store 一手棋局」依 DB-03 的同步方式由兩席於 t=0 以各自原雜湊呼叫 `sync(roomId, tokenHash, Clock)`。 | US2 DB-03 之後 |
| HTTP 期限時序 | 已確認一手，兩席最後在線 t=0 | 在「一手棋局」兩席於 t=0 各 POST /api/online/rooms/{roomId}/sync；BE-24 首次建立並驗證該入口。 | US2 BE-24 之後 |
| 小華先手期限時序 | 小華下第 1 手欄 1，輪到小明，兩席最後在線 t=0 | HTTP 用「雙席等候」及 BE-06 的小華先手資料準備，小華以 UUID 7 下第 1 手欄 1，兩席於 t=0 各 POST sync。Store 由「Store 雙席」以小華 ID 作先手建局、保存第 1 手欄 1，兩席用原雜湊於 t=0 同步。 | HTTP 自 US2 BE-24 之後；Store 自 US2 DB-03 之後 |
| 已有訊息 | 一手棋局及小明「你好」一筆 | 在「一手棋局」以小明 UUID 9、messageText=你好 POST /api/online/rooms/{roomId}/messages，保留原 receipt。 | US3 BE-44 之後 |

最後在線 t=0、10、26 的到期點分別為 t=30、40、56；暫離起點分別為 t=5、15、31。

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

等於採型別和值逐一比較，棋盤逐格比較，收據逐欄比較；恰好指基數及成員相符，順序以案中列序為準；包含指指定項目可讀且逐項相等，不含指回應全文無該內容；保留、仍、不變表示與操作前已保存或顯示的同一值相等；∅、空、null 採各欄允許的空值；≤ 含指定門檻；只允許列出的狀態集合。所有案例先解析各生成值，再按來源引用。

### US1 與朋友從建房玩到終局

#### DB-01 建房保存原座位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止建房收據確認後查無席位。
- **前置條件**：環境「資料庫」與「識別」。
- **輸入**：呼叫 registerRoom，roomId=UUID 19、房碼 PLAN01、hostId=UUID 20、暱稱小明，帶小明原憑證雜湊、操作 UUID 1、對應建房請求摘要與 t=0。
- **觀測通道**：回傳 Admission 與 `members(roomId)`。
- **預期輸出**：Admission 的房與會員 ID 等於輸入，members 恰好一席，為小明且未準備。
- **必須不變**：無。此前資料庫為空。
- **預期 Red**：回傳 Admission 後讀到零席。
- **需求依據**：FR-001、FR-015

#### DB-02 保存的棋局可重建

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`addMove`、`savedGame`、`moves`
- **意圖**：防止保存後漏讀已確認棋步。
- **前置條件**：環境「資料庫」「識別」；依「Store 雙席」的公開步驟首次建立兩席並確認 addMember 回 true。建局使用 UUID 22，小明與小華分別使用 UUID 20、21；DB-01 的小明房 roomId 使用 UUID 19。
- **輸入**：以測試 gameId 與小明 memberId 在 t=0 建局，以 `addMove` 寫第 1 手欄 1。
- **觀測通道**：`savedGame(roomId)`、`moves(gameId)`。
- **預期輸出**：棋局 ID 與先手等於輸入，棋步恰好為第 1 手欄 1，結果為 in_progress，勝方為空。
- **必須不變**：存入前後兩席相同，以 `members(roomId)` 取證。
- **預期 Red**：重讀棋步為空。
- **需求依據**：FR-015

#### BE-01 原建房請求重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送產生新房。
- **前置條件**：環境「資料庫」「識別」。
- **輸入**：小明以 UUID 1、暱稱小明建房，再送完全相同請求。
- **觀測通道**：首次 201 後先唯讀 members(roomId)，方可重送；重送完成後比對兩次回應與成員。
- **預期輸出**：兩次 201 且收據、房 ID、房碼與座位相同，members 恰好為小明。
- **必須不變**：首次建立的席位與房碼。
- **預期 Red**：首次回 201 但查不到小明，或重播回不同房 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 重用操作識別改暱稱

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止同一操作識別接受不同輸入。
- **前置條件**：Fixture「小明房」。
- **輸入**：小明以 UUID 1 改暱稱為小美建房。
- **觀測通道**：HTTP 回應和原房 `members(roomId)`。
- **預期輸出**：409，code 等於 OPERATION_CONFLICT。
- **必須不變**：原房小明席位及暱稱。
- **預期 Red**：201 且回傳另一筆操作。
- **需求依據**：FR-016

#### BE-03 同房加入與原操作重播

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入重新分席。
- **前置條件**：Fixture「小明房」。
- **輸入**：小華以 UUID 2、暱稱小華與原房碼加入，並重送。
- **觀測通道**：首次 201 後先查原房 members(roomId)，應已新增小華，再重送；比對兩份回應與最終成員。
- **預期輸出**：兩次 201 且收據相等，room.id 等於小明房 ID，youMemberId 等於小華收據會員 ID，房內恰好兩個不同席位。
- **必須不變**：小明原席位保留。
- **預期 Red**：第一次回 201 時未保存小華，或重送回另一會員 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-04 競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩個併行加入都取得最後空席。
- **前置條件**：Fixture「小明房」。
- **輸入**：小華 UUID 2 與小美 UUID 3，各以自己的暱稱及同房碼送加入，安排請求重疊。
- **觀測通道**：兩回應與 `members(roomId)`。
- **預期輸出**：恰好一個 201 與一個 409 ROOM_FULL；席位恰好是小明與成功請求者。
- **必須不變**：小明席位及暱稱。
- **預期 Red**：兩次 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-05 同操作識別競爭不同目標

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止跨房競爭提交兩份共用收據鍵的加入。
- **前置條件**：Fixture「小明房」；小美用 UUID 3 建另一空席房。
- **輸入**：小華用 UUID 2 及暱稱小華，同時向兩個房碼各發一個加入。
- **觀測通道**：兩回應及兩房 `members(roomId)`。
- **預期輸出**：恰好一個 201，另一個 409 OPERATION_CONFLICT，只有成功房新增小華席位。
- **必須不變**：兩房原房主及座位。
- **預期 Red**：兩次 201，兩房都新增小華。
- **需求依據**：FR-016

#### BE-06 雙席準備只建立一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時與重複準備建立多局。
- **前置條件**：Fixture「雙席等候」。
- **輸入**：每組獨立房。小明 UUID 4 先準備，以原房 members 和 savedGame 讀取；小華 UUID 5 再準備，首次唯讀後才重送 UUID 5；另以小華的新 UUID 15 準備。用固定小明、小華先手各做一組，再用獨立房令兩席首次準備請求重疊，先讀結果才重送。
- **觀測通道**：HTTP 準備回應；在第一次準備後、第二席完成後且重送前、重送後各以 members(roomId) 與 savedGame(roomId) 讀取。併行組在兩次原請求完成後先讀，才重播。
- **預期輸出**：各準備成功 200。依序組第一席準備後只有小明 ready=true 且無棋局；第二席完成後兩席都準備，已保存棋局與開局快照同 ID、受控先手、42 空格、0 手。重播同一收據，新操作不換局；併行組也只保留同一局。
- **必須不變**：兩個原席相同，由快照取證。
- **預期 Red**：第二席已獲成功回應但重播前查無棋局，或重播及再次準備後棋局 ID 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-07 離開等候房釋位並清準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止空席釋出後留有前一輪準備。
- **前置條件**：Fixture「雙席等候」；小明 UUID 4 準備，回應房仍 waiting 且小明 ready=true。
- **輸入**：小華 UUID 6 離開；首次讀取後小美以 UUID 3 和原房碼加入。
- **觀測通道**：離開 HTTP 回應；先讀 `members(roomId)` 再看加入回應。
- **預期輸出**：離開 200；首次只讀到小明且未準備；小美 201 取得可用席。
- **必須不變**：小明的會員 ID 與原席位。
- **預期 Red**：首次讀仍為 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-08 清空等候房使原碼失效

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後舊碼仍可准入。
- **前置條件**：Fixture「小明房」。
- **輸入**：小明用 UUID 6 離開；首次唯讀後才由小美用 UUID 3、暱稱小美與原房碼加入。
- **觀測通道**：離開回應後先讀 members(roomId)，再讀加入回應。
- **預期輸出**：離開 200、原房無有效席位；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無。離開會移除唯一有效席位。
- **預期 Red**：離開確認後首讀仍有小明，或舊碼加入回 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-09 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止首手未落在最低空格或未交棒。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 7，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：200，lastMove 為欄 1 底列 1 的小明棋；棋盤恰好一顆，moveCount=1、turnNumber=2、currentMemberId 為小華，保存第 1 手欄 1。
- **必須不變**：先手、小明小華的原會員 ID 與棋局 ID。
- **預期 Red**：棋子出現在第 6 列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-10 同一落子併行重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一手併行重送重複保存。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明兩次併行送 UUID 7、原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：兩次 200 且 receipt 相等；只保存第 1 手欄 1。兩快照手數 1，新行棋者小華。
- **必須不變**：棋局 ID、先手與結果 in_progress。
- **預期 Red**：保存兩手或出現不同收據。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-11 不同操作競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止兩個不同操作同時占用一個手數。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明用 UUID 7 和 8 併行，分別送原 gameId、turnNumber=1、columnNumber=1 和 2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：恰好一次 200，另一次 409（手數已變且已換手，觀察 code 為 STALE_TURN 或 WRONG_TURN）；只存成功收據的那一欄。
- **必須不變**：先手及結果 in_progress。
- **預期 Red**：兩次都確認。
- **需求依據**：FR-005、FR-016

#### BE-12 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 WRONG_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數的請求被確認。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小華 UUID 8，原 gameId、turnNumber=1、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕舊棋局

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊棋局的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，另一有效 UUID 當 gameId、turnNumber=1、columnNumber=1。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄的請求被確認。
- **前置條件**：Fixture「空盤對局」；交替落六手欄 3，以唯讀查詢記錄原值。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=7、columnNumber=3。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 COLUMN_FULL。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-16 拒絕越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界的請求被確認。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明 UUID 8，原 gameId、turnNumber=1，分案測 columnNumber=0 與 8。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：400，code 等於 INVALID_COLUMN。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：HTTP 200 或首次重讀多出一手。
- **需求依據**：FR-005、US1-5

#### BE-17 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「直連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,1,2,1,2,1。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-18 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「橫連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,1,2,2,3,3,4。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 7 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=7，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 6 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-19 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左低右高斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 1,2,2,3,5,3,3,4,5,4,6,4,4。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-20 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「左高右低斜連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,6,6,5,3,5,5,4,3,4,2,4,4。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 13 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小明 ID、moveCount=13，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 12 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「滿盤無連四」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 7,4,7,6,1,7,6,7,4,3,2,4,5,7,7,2,4,4,2,5,4,2,6,1,2,1,2,5,3,6,3,5,3,6,1,3,5,1,1,3,5,6。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=draw，winnerMemberId=null、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-22 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止「末格連四優先」被判成錯誤結果。
- **前置條件**：Fixture「空盤對局」。
- **輸入**：小明先手，兩席交替使用各手不同操作 UUID，依序落欄 6,4,2,2,3,3,6,6,7,2,6,4,6,5,7,6,7,4,3,3,3,1,4,7,1,1,3,7,7,4,2,4,2,2,1,1,5,5,5,1,5,5。
- **觀測通道**：末手前以 HTTP 快照及 savedGame(roomId) 確認仍 in_progress；末手回應後立即讀 savedGame(roomId) 與 moves(gameId)。
- **預期輸出**：第 42 手回 200，room.status=finished，game.result=connect_four，winnerMemberId=小華 ID、moveCount=42，currentMemberId 與 turnNumber 為 null；保存結果及勝方同快照。 已存完整棋步包含末手；手數與欄序列恰好等於輸入。
- **必須不變**：同一棋局、先手及第 41 手前累積的棋步位置。
- **預期 Red**：末手結果仍是 in_progress 或被判成其他終局。
- **需求依據**：FR-006、US1-6

#### BE-23 終局拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局再接受一手。
- **前置條件**：Fixture「七手終局」。
- **輸入**：小華 UUID 8，以該 gameId 送 turnNumber=8、columnNumber=2。
- **觀測通道**：HTTP 回應後立即讀 `OnlineRoomStore.savedGame(roomId)` 與 `moves(gameId)`。
- **預期輸出**：409，code 等於 GAME_FINISHED。
- **必須不變**：棋步清單、棋局結果及勝方等於操作前的唯讀查詢。
- **預期 Red**：保存第 8 手。
- **需求依據**：FR-005、FR-006、US1-5

#### FE-01 兩頁下完七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式選單、棋盤、同步
- **意圖**：防止線上模式不能由兩個獨立頁面玩到同一終局。
- **前置條件**：環境「雙頁」「先手」「同步量測」。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華在另一頁選「線上雙人」，填自己的暱稱和所見房碼，按「加入房間」。
  3. 兩頁各按一次「準備」。
  4. 小明下欄 1，從成功確認記錄小華出現新棋及新回合的時間。
  5. 小華開始交替下欄 2、1、2、1、2、1，每手等兩頁確認後才進到下一手並逐手記錄。
- **觀測通道**：兩頁的房碼、席位、棋盤格、手數、回合文字、各欄是否可用；落子確認時間與對手畫面時間。
- **預期輸出**：
  1. 小明看到房碼、自己座位及「等待朋友加入」。
  2. 兩頁房碼相同，均看到原兩席以及自己的座位。
  3. 同一空盤、0 手，只小明可落子。
  4. 兩頁均顯示欄 1 底格小明棋及 1 手；小明失去落子權，小華於 2 秒內顯示新棋與「輪到你了」。
  5. 各非終局步兩頁有同盤、同手數，舊行棋者停用、對手於 2 秒內見新棋及新回合。第 7 手兩頁顯示「小明獲勝」、7 手、欄 1 底四格為小明棋且各欄停用。
- **必須不變**：原房碼及雙方座位持續一致，以兩頁所見比對。
- **預期 Red**：小華看到不同盤面、未及時換手，或任一頁第七手後仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到低版本不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／同房同步與棋盤
- **意圖**：防止舊同步回應把新棋步消掉。
- **前置條件**：Fixture「一手棋局」；小華頁先顯示手數 1。
- **輸入**：在小華頁第 1 手可見前取得同房 0 手的低 revision 同步回應，等第 1 手較高 revision 顯示後才交付這份舊回應。
- **觀測通道**：在低版本回應處理後、下一份回應送達前立刻讀小華頁棋盤、手數與欄按鈕。
- **預期輸出**：手數等於 1，欄 1 底格仍顯示小明棋，且小華頁的合法欄仍可按。
- **必須不變**：當前行棋者為小華。
- **預期 Red**：頁面降為 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人保留模式

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口取代同機輪替。
- **前置條件**：環境「雙頁」的小明新頁。
- **輸入**：選「同機雙人」，依序下欄 1 和欄 2。
- **觀測通道**：棋盤與回合。
- **預期輸出**：前兩手由紅黃交替落在欄 1、2 底格，模式選單入口仍可返回。
- **必須不變**：無。此前位於選單。
- **預期 Red**：第二手顏色未換。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰保留模式

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口破壞人機對局。
- **前置條件**：環境「雙頁」的小明新頁。
- **輸入**：選「人機對戰」，在玩家回合下欄 1。
- **觀測通道**：棋盤與電腦席位、欄按鈕。
- **預期輸出**：玩家棋落欄 1 底格，電腦行棋期間停用輸入，接著出現一顆合法電腦棋並交回合。
- **必須不變**：玩家已確認的棋子位置保留。
- **預期 Red**：電腦未下棋或可在電腦回合插入玩家棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤主題

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上對局使用錯誤的棋子識別與配色。
- **前置條件**：Fixture「一手棋局」；小華在欄 2 下第 2 手。
- **輸入**：在兩頁查看棋盤、席位文字與字體。
- **觀測通道**：可見樣式、棋色、字型與文字名稱。
- **預期輸出**：背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C，字型宣告為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。盤與兩席都有可讀名稱。
- **必須不變**：查看前後棋盤及手數相等。
- **預期 Red**：棋子顏色無法區分。
- **需求依據**：FR-018、US1-8

#### FE-06 第三訪客看到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止房滿拒絕被顯示成成功。
- **前置條件**：Fixture「雙席等候」；新開小美頁。
- **輸入**：小美填暱稱、原房碼並按「加入房間」。
- **觀測通道**：小美頁與原房席位。
- **預期輸出**：顯示「房間已滿」，小美沒有進入等候房。
- **必須不變**：小明與小華仍在原座位。
- **預期 Red**：小美頁顯示自己已入房。
- **需求依據**：FR-002、US1-2

#### FE-07 舊房碼顯示失效提示

- **類型**：TDD Slice
- **介面／seam**：F1／「加入房間」
- **意圖**：防止舊房碼被畫面當作可入房。
- **前置條件**：環境「雙頁」；小明建房並按「離開房間」，原房碼取自建立回應。
- **輸入**：新頁填暱稱小美、原房碼，按「加入房間」。
- **觀測通道**：小美頁的提示及房間畫面。
- **預期輸出**：顯示「找不到房間，或房碼已失效」，小美仍在入房表單。
- **必須不變**：無。小美在輸入前未入房。
- **預期 Red**：小美被導向已關閉的房間。
- **需求依據**：FR-002、FR-007、US1-2

### US2 離線後在期限內續局

#### DB-03 原席的同步更新自己的時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止原席同步未更新確認時間。
- **前置條件**：Fixture「Store 一手棋局」；環境「時間」，無 HTTP 或排程。
- **輸入**：把 Clock 設為 t=1，由小華以原 roomId 及自己的憑證雜湊呼叫 sync。
- **觀測通道**：回傳 Membership 與首讀 members(roomId)、savedGame(roomId)。
- **預期輸出**：返回小華 memberId，仍為黃席且 lastSeenAt=t=1。
- **必須不變**：小明最後在線 t=0，兩席身分與棋步保留；棋步由 savedGame(roomId) 讀取。
- **預期 Red**：回傳小華原席，但首次讀到小華時間仍 t=0。
- **需求依據**：FR-010、FR-011

#### DB-04 依歷史在線狀態完成延後評估

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`、`members`
- **意圖**：防止遲到的評估以當下雙方皆過期覆蓋原已生效的勝負。
- **前置條件**：Fixture「Store 期限時序」；小華於 t=26 同步完成後停止全部寫入。
- **輸入**：把 Clock 直接移到 t=56，執行一次 `assessRooms(Clock)`。
- **觀測通道**：在目標前唯讀結果為 in_progress；評估後首讀 savedGame(roomId) 及 members(roomId)。
- **預期輸出**：result=timeout，winner 等於小華 ID。
- **必須不變**：棋步及最後在線小明 t=0、小華 t=26。
- **預期 Red**：讀到 void 且無勝方。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 雙方到期才作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms(Clock)`、`savedGame`
- **意圖**：防止第一席到期時把暫離對手提前判勝。
- **前置條件**：Fixture「Store 期限時序」；小華於 t=10 同步，無 HTTP 或其他命令。
- **輸入**：設 Clock 為 t=30 執行一次評估，取得首讀後設為 t=40 再評估。
- **觀測通道**：每次 `savedGame(roomId)`、`members(roomId)`。
- **預期輸出**：t=30 result=in_progress，winner 為空；t=40 result=void，winner 為空。
- **必須不變**：棋步及兩席最後在線 t=0、t=10。
- **預期 Red**：若 t=30 讀到 timeout，表示第一席到期就誤判；若 t=40 仍是 in_progress，表示漏掉雙到期作廢。
- **需求依據**：FR-010、US2-4

#### DB-06 Store 的合法首手一起保存棋步與收據

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止合法首手回傳收據但沒有保存該手。
- **前置條件**：Fixture「Store 雙席」；沿用 DB-02 驗證的公開 createGame 步驟於 t=0 建小明先手的空盤；無 HTTP、排程與其他命令。
- **輸入**：小明以原雜湊、UUID 7、原棋局識別及第 1 手欄 1 的請求摘要在 t=0 呼叫 play(roomId, tokenHash, operationId, requestHash, gameId, 1, 1, t=0)。
- **觀測通道**：公開命令收據；首讀 savedGame(roomId) 與 members(roomId)。
- **預期輸出**：取得第 1 手欄 1 的成功收據，讀回棋步恰好為第 1 手欄 1。
- **必須不變**：原棋局 ID、先手、結果 in_progress、原座位及雙席最後在線 t=0。
- **預期 Red**：回傳落子成功收據但首讀棋步為空。
- **需求依據**：FR-005、FR-015

#### DB-07 在線當前玩家在 t=5 落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=4 以原雜湊同步。前進至 t=5 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／4，沒有其他命令或排程。
- **輸入**：由輪到的小華呼叫 play(roomId, 原憑證雜湊, UUID 8, 此棋步的請求摘要, 原 gameId, 2, 2, t=5)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：無終局，無新棋；回傳拒絕，公開拒絕型別如 GamePaused 依實作驗證。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=4 保留。
- **預期 Red**：確認第 2 手或小華時間變成 t=5。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-08 到期當前玩家遇在線對手時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期者落子被拒後漏存對手勝負。
- **前置條件**：Fixture「小華先手期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：由輪到的小明呼叫 play(roomId, 原憑證雜湊, UUID 8, 此棋步的請求摘要, 原 gameId, 2, 2, t=30)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕新棋，首讀 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：拒絕表面正確，首讀仍是 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-09 在線當前玩家於對手到期時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止在線對手落子被拒後漏存勝負。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：由輪到的小華呼叫 play(roomId, 原憑證雜湊, UUID 8, 此棋步的請求摘要, 原 gameId, 2, 2, t=30)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕新棋，首讀 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：拒絕表面正確，首讀仍是 in_progress。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-10 到期席遇在線對手時離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期離房遭拒後漏存對手勝負。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小明呼叫 leave(roomId, 原憑證雜湊, UUID 6, 此離房請求摘要, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕離房且兩席有效，首讀 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：拒絕離房但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-11 在線勝方離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止在線勝方離席覆寫到期勝負。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小華呼叫 leave(roomId, 原憑證雜湊, UUID 6, 此離房請求摘要, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳成功收據，首讀 timeout、小華勝；小華有效席已釋出。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。
- **預期 Red**：結果為 resignation 或 in_progress。
- **需求依據**：FR-008、FR-010、US2-4

#### DB-12 到期席同步且對手在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期席同步回正確結果卻未保存。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小明用原憑證雜湊呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳房間 finished，首讀 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：回傳 finished 但首讀 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-13 到期席在對手在線時重播落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期後重播只回舊收據而未保存應有勝負。
- **前置條件**：Fixture「Store 原落子收據」；小華於 t=26 再同步。前進至 t=30，先讀 in_progress 及兩席 t=0／26，期間無其他命令或排程。
- **輸入**：小明在 t=30 以相同房、雜湊、UUID 7、請求摘要、原 gameId、第 1 手欄 1，原樣呼叫 play。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳原棋步收據與 finished，首讀 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：回原收據但首讀 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 到期當前玩家遇暫離對手時落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止到期者落子使還可返回的對手獲勝。
- **前置條件**：Fixture「小華先手期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：由輪到的小明呼叫 play(roomId, 原憑證雜湊, UUID 8, 此棋步的請求摘要, 原 gameId, 2, 2, t=30)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕新棋；首讀 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=10 保留。
- **預期 Red**：首讀提前裁出勝方或確認第 2 手。
- **需求依據**：FR-005、FR-010、US2-4

#### DB-15 未到期暫離的當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止暫離者透過落子恢復在線資格。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：由輪到的小華呼叫 play(roomId, 原憑證雜湊, UUID 8, 此棋步的請求摘要, 原 gameId, 2, 2, t=30)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕新棋；首讀 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=10 保留。
- **預期 Red**：首讀小華時間變為 t=30 或出現 timeout。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### DB-16 到期席遇暫離對手時離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止到期席的離房命令誤釋出席位。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小明呼叫 leave(roomId, 原憑證雜湊, UUID 6, 此離房請求摘要, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：拒絕離房、保留兩席；首讀 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=10 保留。
- **預期 Red**：首讀小明已離席或棋局提前裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-17 未到期暫離席直接離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止暫離者離房被誤當作返回並判逾時。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小華呼叫 leave(roomId, 原憑證雜湊, UUID 6, 此離房請求摘要, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳成功收據，小華已離席；首讀 resignation、小明勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。
- **預期 Red**：首讀 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### DB-18 到期席同步且對手暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止到期席同步延長自己的期限。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小明用原憑證雜湊呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳房間 paused，首讀 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=10 保留。
- **預期 Red**：回傳 playing 或首讀小明已續期。
- **需求依據**：FR-010、US2-4

#### DB-19 仍有期限的暫離席同步返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止仍具資格的原席同步返回時漏存逾時勝負。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=10 以原雜湊同步。前進至 t=30 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／10，沒有其他命令或排程。
- **輸入**：Clock 固定 t=30，由小華用原憑證雜湊呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳房間 finished；首讀 timeout、小華勝及小華 lastSeenAt=t=30。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席保留。
- **預期 Red**：回傳 finished 但首讀尚無勝方，或小華時間仍 t=10。
- **需求依據**：FR-010、US2-4

#### DB-20 到期席在對手暫離時重播落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止等待期間重播落子再度生效。
- **前置條件**：Fixture「Store 原落子收據」；小華於 t=10 再同步。前進至 t=30，先讀 in_progress 及兩席 t=0／10，期間無其他命令或排程。
- **輸入**：小明在 t=30 以相同房、雜湊、UUID 7、請求摘要、原 gameId、第 1 手欄 1，原樣呼叫 play。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳原棋步收據及 paused；首讀 in_progress、無勝方。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=10 保留。
- **預期 Red**：回傳原收據但新增棋步、續期或提前判勝。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-21 延後同步按生效時點裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`savedGame`、`members`
- **意圖**：防止延後同步用當下雙到期覆寫歷史裁定。
- **前置條件**：Fixture「Store 期限時序」的獨立 Store 資料；小華於 t=26 以原雜湊同步。前進至 t=56 後，先查仍 in_progress、尚無勝方、兩席最後在線 t=0／26，沒有其他命令或排程。
- **輸入**：Clock 固定 t=56，由小明用原憑證雜湊呼叫 sync(roomId, tokenHash, Clock)。
- **觀測通道**：公開命令回傳或可觀察的拒絕；該操作後首讀 savedGame(roomId)、members(roomId)，期間不再同步、評估或送其他命令。
- **預期輸出**：回傳房間 finished，首讀按 t=30 的在線狀態保存 timeout、小華勝。
- **必須不變**：棋局 ID、先手、第 1 手欄 1 與小明原席、lastSeenAt=t=0。小華原席與最後在線 t=26 保留。
- **預期 Red**：首讀 void 或小明最後在線被續期。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-24 同步可在期限前原位返回

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止尚差一微秒才到期就拒絕原身分返回。
- **前置條件**：環境「時間」及 Fixture「一手棋局」；兩席於 t=0 各 POST sync，確認原第 1 手及兩席時間。小華 t=26 同步後停止服務，同一資料庫重啟。
- **輸入**：t=29.999999，小明用原 Bearer 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=playing，youMemberId=小明 ID，原 gameId、欄 1 底格小明棋、moveCount=1、currentMemberId=小華，canAct=true；members 首讀小明 lastSeenAt=t=29.999999。
- **必須不變**：小華最後在線 t=26、舊棋步和原座位。
- **預期 Red**：小明首次讀取仍 t=0，或回應為新會員或到期受限快照。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-25 房碼無法接管原座位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證憑房碼取得原會員席位。
- **前置條件**：Fixture「HTTP 期限時序」，t=6；小美只知道房碼與測試觀測用房間 ID。
- **輸入**：小美使用自己的 Bearer、UUID 3、暱稱小美以房碼加入，再嘗試同步。
- **觀測通道**：先讀加入回應及 members(roomId)，再用小美原憑證嘗試 sync 並觀察回應。
- **預期輸出**：加入遭 409 拒絕，同步 403 ROOM_FORBIDDEN；小美不在成員清單。
- **必須不變**：兩個原成員與座位。
- **預期 Red**：同步回 200 且回傳原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-26 落子於暫離門檻前

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻前錯誤拒絕落子。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
- **輸入**：t=4.999999，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，盤面與存檔增加第 2 手欄 2。
- **必須不變**：兩席最後在線 t=0、t=4，結果 in_progress。
- **預期 Red**：門檻前回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-27 落子於暫離門檻即時

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止五秒門檻仍確認落子。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=4 同步。
- **輸入**：t=5，小華 UUID 8，原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED，首讀仍只有第 1 手；小華再同步看到 paused 與原棋盤。
- **必須不變**：用 sync 前的首讀比對棋步仍只有第 1 手欄 1，棋局 ID、先手、席次與小明 t=0、小華 t=4 的最後在線保持原值。
- **預期 Red**：門檻時存下第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-28 小明於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「小華先手期限時序」；確認輪到小明、第 1 手為小華下欄 1。小華於 t=26 同步完成後無其他請求。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：首讀仍為原棋局 ID、先手小華、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-29 小華於在線對手逾期裁定情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_FINISHED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-30 小明於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 小華於在線對手逾期裁定情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在線勝方離席把逾時勝負改為認輸。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，原離席成功，小華席次已釋出；savedGame 的 result 與 winner 為 timeout、小華 ID。
- **必須不變**：已存棋步與小明席次保留；確認小華已離席，不以 members 讀離席者時間。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-008、FR-010、US2-4

#### BE-32 小明於在線對手逾期裁定情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：小明用原 Bearer 於 t=30 POST sync，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished、canAct=false、messages=[]、game.result=timeout、勝方小華；首讀保存相同裁定。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、US2-4

#### BE-33 小明於在線對手逾期裁定情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止此操作回應前未保存已生效的逾期勝負。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=26 同步，無其他請求。
- **輸入**：小明於 t=30 以原 Bearer 完整重送 UUID 7、原 gameId、第 1 手欄 1；第一次成功後已保存原 HTTP 狀態與收據。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：原 200 與原 receipt，room.status=finished、canAct=false、messages=[]；savedGame 的結果及勝方為 timeout、小華 ID。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回應看似符合，但首次讀到 in_progress；若已有終局，改判 resignation 亦需失敗。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-34 小明於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「小華先手期限時序」；確認輪到小明、第 1 手為小華下欄 1。小華於 t=10 同步完成後無其他請求。
- **輸入**：t=30，由小明送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：首讀仍為原棋局 ID、先手小華、第 1 手欄 1；兩席保留，小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-005、FR-010、US2-4

#### BE-35 小華於另一席暫離情境執行moves

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 8、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：409 GAME_PAUSED；保存結果為 in_progress，無勝方。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### BE-36 小明於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小明送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 小華於另一席暫離情境執行leave

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止把仍可返回的暫離席離房當成返回而判逾時。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：t=30，由小華送 UUID 6。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，小華已離席；首次讀到 resignation、小明勝。
- **必須不變**：小明保留原席、t=0 和第 1 手欄 1。
- **預期 Red**：離房回 200，但首次讀為 timeout、小華勝。
- **需求依據**：FR-008、FR-010、US2-1、US2-4

#### BE-38 小明於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：小明用原 Bearer 於 t=30 POST sync，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=paused、canAct=false、game.moveCount=1；保存結果為 in_progress，無勝方。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、US2-4

#### BE-39 小華於另一席暫離情境執行sync

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：小華用原 Bearer 於 t=30 POST sync，不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200、status=finished、game.result=timeout、勝方小華，由 savedGame 首讀確認相同結果；members 首讀小華 lastSeenAt=t=30。
- **必須不變**：小明最後在線 t=0、原棋步與座位。
- **預期 Red**：回應顯示小華獲勝但首讀沒有 timeout，或小華仍為 t=10。
- **需求依據**：FR-010、US2-4

#### BE-40 小明於另一席暫離情境執行落子重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期一席而另一席仍可返回時，出現錯誤裁定。
- **前置條件**：Fixture「HTTP 期限時序」；小華於 t=10 同步，之後兩席均沒有同步。
- **輸入**：小明於 t=30 以原 Bearer 完整重送 UUID 7、原 gameId、第 1 手欄 1；第一次成功後已保存原 HTTP 狀態與收據。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：原 200 與原 receipt，room.status=paused、canAct=false、messages=[]；savedGame 的結果及勝方為 in_progress、無勝方。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=10。
- **預期 Red**：首次讀回與預期不同的終局或勝方。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-41 正常對局的原席離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中離席沒有保存認輸結果。
- **前置條件**：Fixture「HTTP 期限時序」，t=1 從小明原憑證送操作。
- **輸入**：小明 UUID 6 離開；後續原樣重送。
- **觀測通道**：首次 HTTP 回應後先查 savedGame(roomId) 及 members(roomId)，再同樣重送並唯讀比對重送前後。
- **預期輸出**：首次讀 result=resignation、勝方小華，小明已離席；兩次 200 且 receipt 相等，重播 room=null。
- **必須不變**：原棋步、小華席位與最後在線；重播前後的裁定及有效席名單也相同。
- **預期 Red**：離開 200 但第一次查詢仍 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-42 遲到回應仍依原期限勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止停機後第一次請求將已生效的勝負判成作廢。
- **前置條件**：Fixture「HTTP 期限時序」；小華 t=26 同步，然後停機；t=56 用同一資料庫重啟。
- **輸入**：小明使用原憑證 t=56 同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，status=finished，canAct=false，game.result=timeout，winnerMemberId=小華；首讀保存相同裁定。
- **必須不變**：首讀仍為原棋局 ID、先手小明、第 1 手欄 1；兩席保留，小明 t=0、小華 t=26。
- **預期 Red**：回 void 或改寫小明在線時間。
- **需求依據**：FR-010、FR-011、FR-015、US2-4

#### BE-43 已裁定連四後離開不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止離開覆寫已有的終局。
- **前置條件**：Fixture「七手終局」，t=1。
- **輸入**：小明 UUID 6 離開。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。
- **預期輸出**：200，小明已離席，保存的結果仍為 connect_four，勝方小明。
- **必須不變**：7 手棋步及原勝方。
- **預期 Red**：保存結果變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### FE-08 隔離後從原頁返回並觀察逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／原分頁重整、等待與終局
- **意圖**：防止原頁失去續局或合理終局。
- **前置條件**：Fixture「一手棋局」；環境「雙頁」及「時間」，原頁都採實際建立並保存自己的席位。
- **輸入**：
  1. 在 t=0 小明同步確認後立即隔離小明頁的連線及輪詢寫入；小華於 t=4 同步，t=5 取得更新，嘗試下欄 2。
  2. t=25 恢復小明連線並重整原頁；小華 t=24 已同步。
  3. t=25 確認小明的返回同步完成後立即再次隔離其連線及輪詢寫入，小華在 t=51 成功同步，在 t=55 收到同步回應與裁定。
- **觀測通道**：兩頁畫面、欄按鈕和棋盤；小華的時點同步回應。
- **預期輸出**：
  1. 小華頁顯示「等待重連」，欄 2 不可使用，已確認棋盤仍為一手。
  2. 小明恢復原座位；兩頁仍只有欄 1 底部原有的棋，輪到小華。
  3. 小華顯示自己獲勝及對手逾時，所有欄位停用。
- **必須不變**：棋局與座位的原身分、原第 1 手與手數。
- **預期 Red**：重整後從空盤開始，或在逾時前無法返回、到期後仍開放落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 認輸後對手頁停止落子

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止對手看不到認輸。
- **前置條件**：Fixture「一手棋局」；原兩頁已顯示棋局。
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁的狀態文字、棋盤和欄控制。
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，棋欄全停用。
- **必須不變**：欄 1 底列原棋及原手數。
- **預期 Red**：小華仍可選欄。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-44 訊息的字數與原文保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止按 UTF-16 長度錯誤拒絕合規 Unicode 碼位。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：各用獨立房，小明以 UUID 9 送 1、99、100 個「😀」；另在獨立房以同一 UUID 9 送「你好」，保存收據供「已有訊息」建立方式使用。
- **觀測通道**：POST 回應的快照，及原席 GET、savedGame(roomId)；首讀前不送 sync。
- **預期輸出**：均 200，messages 恰好一筆，原文與暱稱相等，sequenceNumber=1。
- **必須不變**：POST 快照仍輪到小華、原盤逐格相同；savedGame 棋步恰好為原第 1 手欄 1。
- **預期 Red**：100 個 emoji 回 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、FR-015、US3-1

#### BE-45 拒絕MESSAGE_BLANK

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送兩個 ASCII 空格。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_BLANK。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-46 拒絕MESSAGE_TOO_LONG

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合規訊息進入清單。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小明以 UUID 10 發送101 個「好」。
- **觀測通道**：HTTP 回應；立即由原席 GET，讀 `savedGame(roomId)`。
- **預期輸出**：400，code 等於 MESSAGE_TOO_LONG。
- **必須不變**：只保留原本那一筆訊息、原棋步與結果。
- **預期 Red**：回 200 或 GET 多出一筆。
- **需求依據**：FR-013、US3-2

#### BE-47 房外訪客無法讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 讀取清單。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：回 200 或揭露「你好」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-48 房外訪客無法發送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外憑證取得房內訊息能力。
- **前置條件**：Fixture「已有訊息」；小美未入房。
- **輸入**：小美憑自己的 Bearer 送 UUID 10、messageText=「房外」。
- **觀測通道**：小美 HTTP 回應、原身分 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，小美回應不含房內訊息；原身分只讀到原訊息。
- **必須不變**：原訊息內容與順序。
- **預期 Red**：小美收到 403，但合格席首次 GET 多出「房外」。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-49 並行重送訊息只保存一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止發訊重送多存一筆。
- **前置條件**：Fixture「已有訊息」。
- **輸入**：小華併行送 UUID 10、messageText=「收到」兩次。
- **觀測通道**：兩次 POST 的收據與棋局快照，原席 GET，及同步前 savedGame(roomId) 的棋步。
- **預期輸出**：兩次 200 且原 receipt 相等，清單依序為「你好」、「收到」，序號 1、2。
- **必須不變**：第一筆原發訊者與內容保留；盤上只有欄 1 底格小明棋，仍輪到小華，唯讀保存棋步只有第 1 手欄 1。
- **預期 Red**：GET 讀到兩筆「收到」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-50 兩個發訊者併行取得各自順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同房併行寫入共用同一訊息序號。
- **前置條件**：Fixture「一手棋局」。
- **輸入**：小明以 UUID 9 送「你好」，小華以 UUID 10 併行送「收到」。
- **觀測通道**：兩次 POST 的收據與棋局快照，原席 GET，及同步前 savedGame(roomId) 的棋步。
- **預期輸出**：兩次 200，雙方清單相同，序號恰好依序為 1、2，每筆對應回應的正確發訊者與原文。
- **必須不變**：盤上只有欄 1 底格小明棋，仍輪到小華，唯讀保存棋步只有第 1 手欄 1。
- **預期 Red**：兩回應回報相同序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-51 重啟後原席原順序讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失訊息或打亂同房順序。
- **前置條件**：Fixture「已有訊息」；小華 UUID 10 接著發「收到」。
- **輸入**：停止 HTTP 後同庫重啟，於 t=1 先由原席 GET，再由兩席用原憑證同步。
- **觀測通道**：同步前的 GET 回應，接著讀兩份同步快照。
- **預期輸出**：首次 GET 為 200，清單依序小明「你好」、小華「收到」，序號和發訊者與重啟前相同。同步皆 200，原房、原席、原棋局、欄 1 底格與第 1 手、下一位小華及原結果相同。
- **必須不變**：已確認房、席位、棋步、結果及訊息順序。
- **預期 Red**：重啟後只剩一筆訊息。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### BE-52 到期聊天：小明、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席的新聊天請求寫入訊息。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 timeout，小華勝。清單恰好只有原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=26。合格小華仍可讀原訊息。
- **預期 Red**：POST 表面拒絕，合格小華首次 GET 卻多出一筆「新訊息」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-53 到期聊天：小華、對手在線、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線席在對手到期後發訊而回傳錯誤裁定快照。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，收據新增小華「新訊息」序號 2，room.status=finished、game.result=timeout、勝方小華。首次 savedGame 同一裁定；GET 依序為原筆及新筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=26。合格小華仍可讀原訊息。
- **預期 Red**：訊息已保存，但房間快照仍未裁定或裁定錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-54 到期聊天：小明、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期席在對手仍可返回時新增訊息。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 RECONNECT_EXPIRED；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=10。合格小華仍可讀原訊息。
- **預期 Red**：POST 回 403，但 GET 仍多出一筆「新訊息」。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-55 到期聊天：小華、對手暫離、POST

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止把暫離席發訊當作同步返回。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小華用原 Bearer UUID 10、messageText=「新訊息」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200、小華收據序號 2；當前快照 paused，保存結果 in_progress、無勝方。GET 依序為原筆及小華新筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=10。合格小華仍可讀原訊息。
- **預期 Red**：首讀小華時間變 t=30，或返回後錯誤裁 timeout、小華勝。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-56 到期聊天：小明、對手在線、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止在線對手情境的到期訊息重播洩露房間清單。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=26 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：原 HTTP 200 和原收據，收據可含本人的原訊息；room.canAct=false、messages=[]、status=finished、game.result=timeout、勝方小華。首讀相同裁定，GET 恰好原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=26。合格小華仍可讀原訊息。
- **預期 Red**：原收據正確，但 room.messages 仍含原房訊息。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-57 到期聊天：小明、對手暫離、重播

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期聊天重播改變暫離分支的等待與操作資格。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 原 UUID 9 與原文「你好」。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：200，原 receipt，room.canAct=false、room.messages=[]、status=paused；保存結果為 in_progress，無勝方。清單恰好只有原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=10。合格小華仍可讀原訊息。
- **預期 Red**：room.canAct=true、快照透露聊天清單或重播後多存一則。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US3-2

#### BE-58 到期聊天：小明、對手在線、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止已到期的原席在有既定逾時勝負時仍可讀取聊天。
- **前置條件**：Fixture「已有訊息」；小明 t=0、小華 t=26 同步，t=30 由小明 sync 確認 timeout、小華勝並唯讀核對保存後才進入本案，後續無其他輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應無聊天；保存結果仍是 timeout、小華勝，合格席讀到原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=26。合格小華仍可讀原訊息。
- **預期 Red**：GET 回 200 或包含原訊息，或覆寫已確定的勝負。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-59 到期聊天：小明、對手暫離、GET

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止到期原席在對手仍暫離時讀到聊天。
- **前置條件**：Fixture「已有訊息」；小明最後同步 t=0，小華於 t=10 同步，雙頁後續不輪詢。
- **輸入**：t=30，小明用原 Bearer 不送 body。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由仍合格小華 GET 清單。
- **預期輸出**：403 ROOM_FORBIDDEN，回應無聊天；首讀仍 in_progress、無勝方，合格席清單恰好原筆。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=10。合格小華仍可讀原訊息。
- **預期 Red**：GET 回 200 或含原訊息，或首讀提前判勝。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-60 到期同步只提供受限快照

- **類型**：TDD Slice
- **介面／seam**：B3、B4／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期身分從同步讀取原聊天室。
- **前置條件**：Fixture「已有訊息」；小華 t=10 同步。
- **輸入**：t=30 小明用原憑證同步。
- **觀測通道**：回應後立即依序讀 `savedGame(roomId)` 與 `members(roomId)`，期間無其他測試請求。再由小華 GET。
- **預期輸出**：200，status=paused、canAct=false、messages=[]；首讀無勝方，合格小華 GET 仍只讀到原文「你好」。
- **必須不變**：首讀保留棋局 ID、先手、第 1 手欄 1 與兩席；小明最後在線 t=0、小華 t=10。合格小華仍可讀原訊息。
- **預期 Red**：小明快照包含原訊息或時間被續期。
- **需求依據**：FR-010、FR-013、US3-2

#### BE-61 合格席正常發訊不更新最後在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止發訊偷偷延長最後在線時間。
- **前置條件**：Fixture「已有訊息」；小明與小華最後在線均 t=0，無其他客戶端請求。
- **輸入**：小華在 t=1 用自己的 Bearer 與 UUID 10 發「收到」。
- **觀測通道**：HTTP 回應後立即查 members(roomId)，其間無 sync，再由合格席 GET。
- **預期輸出**：200，原筆之後新增小華「收到」，序號 2。
- **必須不變**：兩席最後在線仍為 t=0，原第一筆保留。
- **預期 Red**：訊息已保存，但小華 lastSeenAt=t=1。
- **需求依據**：FR-010、FR-012

#### FE-10 兩席通訊、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天與房外訊息讀取
- **意圖**：防止雙頁聊天不能依原順序恢復並隔離房外。
- **前置條件**：Fixture「一手棋局」；兩個原頁已看到該手，另開小美新頁。
- **輸入**：
  1. 小明在聊天送「你好」。
  2. 小華送「收到」。
  3. 重整小華原頁並等待顯示原房。
  4. 用小美房外身分讀取該房聊天室。
- **觀測通道**：原兩頁聊天清單、暱稱、盤面與輪替；房外頁及 GET 回應。
- **預期輸出**：
  1. 兩頁都看到小明「你好」，共一則。
  2. 兩頁清單依序為小明「你好」、小華「收到」。
  3. 原頁依同序讀回兩筆並仍為原席。
  4. 小美看到零則該房訊息，GET 為 403 ROOM_FORBIDDEN。
- **必須不變**：兩房內頁原棋盤、原手數與輪到小華的狀態。
- **預期 Red**：原頁重整後訊息亂序，或小美看見任一訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-11 標記字串只以純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止聊天室把文字解讀成標記。
- **前置條件**：Fixture「一手棋局」；同房兩個原頁。
- **輸入**：小明送 `<b>將軍</b>`。
- **觀測通道**：小華頁的訊息文字及呈現。
- **預期輸出**：訊息逐字顯示 `<b>將軍</b>`。
- **必須不變**：盤面與當前回合。
- **預期 Red**：只看見粗體「將軍」，遺失標記字面值。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 對手在 2 秒內看到已確認的一手及新回合 | Acceptance Journey 斷言 | FE-01 | 單一時間上限，可直接判定。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-04、BE-08、FE-06、FE-07 |
| FR-003 | US1 | BE-06、FE-01 |
| FR-004 | US1 | BE-09、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、DB-06、DB-07、DB-08、DB-09、DB-14、BE-26、BE-27、BE-28、BE-29、BE-34 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、FE-01 |
| FR-007 | US1 | BE-07、BE-08、FE-07 |
| FR-008 | US2 | DB-11、DB-17、BE-31、BE-37、BE-41、BE-43、FE-09 |
| FR-009 | US2 | DB-07、DB-15、BE-26、BE-27、BE-35、FE-08 |
| FR-010 | US2、US3 | DB-03、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-24、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-42、BE-43、FE-08、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61 |
| FR-011 | US2、US3 | DB-03、BE-24、BE-25、BE-42、FE-08、BE-51 |
| FR-012 | US3 | BE-44、BE-49、BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-61、FE-10 |
| FR-013 | US3 | BE-44、BE-45、BE-46、BE-47、BE-48、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、BE-59、BE-60、FE-10 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-04、DB-06、DB-21、BE-24、BE-42、FE-08、BE-44、BE-49、BE-50、BE-51、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-04、BE-05、BE-06、BE-10、BE-11、DB-10、DB-13、DB-16、DB-20、BE-25、BE-30、BE-33、BE-36、BE-40、BE-41、BE-43、BE-49、BE-50、BE-52、BE-53、BE-54、BE-55、BE-56、BE-57 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-10 |
| SC-004 | US2、US3 | BE-24、BE-51 |
| SC-005 | US3 | BE-47、BE-48、FE-10 |

只有後端案例涵蓋的權限、併行、重播及儲存斷言需要精確請求與首次唯讀結果，瀏覽器控制不提供資料來源歸因。FR-017、FR-018 與 NFR-001 只由前端量測或驗證，API 不含原模式的介面、樣式或畫面出現時間。

- FR-005、FR-016 由後端驗證公開命令拒絕、交易及同 ID 並行；前端整合保護正常行棋、合法控制及可見終局。SC-003 的同一手併行重播由後端控制，UI 會停用待確認操作。
- FR-014、FR-017、FR-018 與 NFR-001、SC-001、SC-002 的純文字呈現、模式、視覺、雙頁完整路徑與時效須從前端觀察。後端驗證發訊原文及棋局資料，不能代替呈現和雙頁時效。SC-004 的重啟且保留訊息由 BE-51 驗證；FE-08 保護原頁的棋盤續局。

## 風險與未涵蓋

- HTTP online 排程可能從目標操作前到首讀間提交相同裁定。BE-27–40、BE-42 保留 HTTP 接線與可見效果；獨立 Store 案用相同角色、資格、時點與首讀隔離有對應入口的情境。從 HTTP 成功或立即首讀只可認定當時可觀察狀態。注入 Clock 的實際接線、排程隔離能力、遷移、候選方法交易與前端回應交付控制均有待實作驗證。
- BE-52、53、56 的 POST 到期裁定缺少等價的發訊或聊天重播交易入口、可控制的排程或寫入來源證據，無法歸因由該 HTTP 請求於回應前完成。BE-54、55、57、59 仍可驗無終局、期限與訊息；相應等待分支的已保存房間 status 沒有等效公開唯讀入口，回應 paused 及其後的 sync 無法取代此證據。本限制同樣適用於 DB-05、拒絕之 Store 及 HTTP 等待分支。離席後的時間不在 members 的有效席位讀取範圍，不能單獨證明曾否短暫改值。
- BE-58 在已保存終局後驗拒讀及不改判；在尚未評估的真 HTTP 到期視窗，缺少寫入來源證據以區分 GET 與排程。FE-02、FE-04、FE-08 的觀察窗口，分別需控制回應交付、取得行棋中的可見狀態、固定前景同步與隔離時序；若無相關控制，只能判定各已觀察的畫面狀態。
- 交易失敗中斷、回應遺失後的恢復只透過相同操作重送、併行與資料恢復觀察。缺少可確定位置的公開故障注入；特定半途失敗的回滾尚未證明。
- 同機、人機保留模式按可查證的落子與輪替驗證，研究未提供電腦策略規格。
- 畫面識別器、聊天送出按鈕文字、連線競態下錯誤優先序未列合約。使用可見行為與適用代碼集合。
