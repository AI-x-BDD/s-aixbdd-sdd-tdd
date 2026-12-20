# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[spec.md](./spec.md)、[plan.md](./plan.md)、[techstack.md](./techstack.md)、[research.md](./research.md)、[OpenAPI](./contracts/openapi.yaml)、[資料模型](./data/data-model.dbml)、[UI 計畫](./ui/plan.md)。
- **不納入**：
  - 規格 Out of Scope 的對戰技能、公開配對、會員、排行榜、線上再戰與單方重開、跨裝置接管與歷史清單，均無首版公開介面。需求編號皆有對應案例；證據限制列於「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立獨立房、準備、落子及終局 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 以已驗證的原席及一手棋局安排暫離和續局 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用房間與已確認棋局驗聊天隔離、重啟及跨故事續接 |

- 三個故事的優先序與依賴順序一致。每個案例重建具名資料，前一個案例的執行結果不共用。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3.3 O2、§3.4、§4–5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US1、US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1：rooms、members、receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2：games、moves | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3：presence | US1、US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4：messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5／Spring Boot Test／Testcontainers MySQL，含真 HTTP、公開 Store 與 JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium，真 HTTP 與獨立頁 | `npm --prefix connect-four/frontend run test:e2e` |

測試組和命令取自 research.md §4。D4 可由 B4 清單在真 MySQL 及服務重啟前後觀測；現有參考無直接訊息資料存取方法。前端狀態可由 research.md 記載的 Node test runner 補充，但本計畫使用公開瀏覽器傳輸與使用者操作檢查回退。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 瀏覽器模式選單、線上雙人表單與準備 | F1 | 不同頁加入不同房、準備無法開局、拒絕原因或既有模式入口遺失 | 真實寫入者、資料交易競態 |
| 棋盤可用欄、棋步確認與同步回應、兩頁終局 | F2 | 回合控制錯誤、舊盤覆蓋、兩秒同步失敗 | 競態先後及原交易保存 |
| 斷線、離開、原分頁重整 | F3 | 未鎖盤、錯誤席位、等待或裁定文字錯誤 | 首次寫入逾時的交易 |
| 瀏覽器聊天室及房外頁 | F4 | 順序、標記轉顯示及草稿回饋錯誤 | 房外直接呼叫 API 的錯誤 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 准入、操作重放、競爭、準備 | 前端表單及底層單獨的返回型別 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 落子資格、輪次、錯誤碼、帳號及真實接線 | 無獨立證據時的裁定寫入者 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 原憑證、房間快照、復原、認輸與裁定回應 | 單靠同步無法判定是否由先前操作保存 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 原文、排序、重送、讀寫授權、重啟後訊息保存 | 既有參考無等價的直接聊天寫入；首讀裁定若受排程干擾無法歸因 |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | 實際席位持久化及時間；唯讀首觀測 | HTTP 認證及寫入入口是否呼叫相同分支 |
| `OnlineRoomStore.createGame`、`addMove`、`play`、`savedGame`、`moves` | D2 | 實際棋步、拒絕時的棋步與保存結果、獨立首讀 | Bearer 解析、HTTP 錯誤映射 |
| `OnlineRoomStore.sync`、`leave`、`assessRooms`、`members`、`savedGame` | B3、D1、D2、D3 | 原席摘要與期限、等待／勝負／作廢交易、最後在線以及釋位 | Spring 排程註冊、輪詢、瀏覽器身分保存 |

依 research.md §2–4、OpenAPI 的 info.description／各 operationId，與 reference 中 Store、Service、Domain、Controller、Scheduler、測試環境摘錄規劃。各入口最早於首個引用案例實作並接線時可用；參考宣告與資料讀取摘錄提供能力依據。正式契約欄位以最新版 OpenAPI 為準（例如 `code`、`canAct` 與聊天欄位）。

- **落子／離開的到期角色與時間**。BE-30、BE-31 保留真正 Bearer、合法手數、序號、請求和回應。當前行棋者已逾期、行棋者未逾期且在線、仍可續局但暫離及雙方到期分開建立。對應 DB-07、DB-08、DB-09、DB-11、DB-12、DB-13 用原席摘要、相同動作與真資料庫，退出命令後立即由獨立連線唯讀保存值。在此入口可以只建立資料庫、完全不啟動 HTTP 和 scheduler，因此把拒絕本身遺漏的交易效果和排程補登區分開。等待分支另由 BE-29 保護公開 paused 狀態。DB-10 覆蓋 5 秒暫停且雙方仍具資格的認輸，與 30 秒後的逾期拒絕分開。
- **比較其他候選**。Service.play、Service.leave、Service.sync 保留 Bearer，宣告不足以確認可在無 HTTP context 或排程下建立，且沒有聊天室方法。OnlineRoom.play、resign、evaluate、checkIn、finish 可計算結果，沒有原憑證及資料提交；Store.addMove、createGame 只供建立或驗證保存，略過完整命令。Store.assessRooms 可以先寫同一裁定，另由 DB-16 驗證定時評估本身。它不能代表來自合法或過期發起者的命令，也不續期。Store.sync 會寫最後在線，可使暫離者返回或先寫裁定，不能拿來首讀；Store.members、moves、savedGame 的 SELECT 摘錄可首讀而不修正錯誤。GET messages 只能判定順序與權限，不會替落子、離開、同步或聊天下裁定。
- **返回與聊天**。DB-04、DB-14、DB-15 以同個角色、時點和原資格獨立測 sync，保留 BE-27、BE-29、FE-07 的公開返回結果、HTTP 與畫面。BE-33、BE-40、BE-41 用有效原席及合法訊息，先收目標命令回應，再由唯讀公開路徑取證。在線原席送出會碰到對手到期，逾期原席送出會觸及拒絕但仍應保存，兩者皆只讓該發起者請求進入。在沒有直接聊天命令證據及隔離排程能力時，HTTP 和聊天室頁仍保護授權、資料與接線，背景歸因見風險。等候／終局聊天與 T+29 發送的資格不同，覆蓋 BE-39、BE-40。
- **准入與棋步並發**。BE-03、BE-05、BE-08、BE-38 以同時送出建立競爭，用收據與首讀區別副作用，先後分支用已完成的確認作為下一操作前提。Store.registerRoom／joinRoom／ready 可執行資料交易，Store.createRoom／addMember／createGame 只建立底層狀態；對授權、重放及 HTTP 狀態的結果以送出原頁 Bearer 的端點為準。等待房釋位先讀 members 再補人，避免 BE-23 的補位變更準備狀態而掩蓋漏清。終局首讀先於同步、重送或後到離開。
- **版本回退**。FE-02 在可見舊回應生效後、下次同步之前觀測；同房與別房分別驗證。頁面上的輪詢、命令回應都可能使盤面恢復，唯有首次渲染能抓到短暫回退。以瀏覽器公開傳輸及 DOM 驗證，未假定本地參考提供前端匯出狀態入口。


## 測試資料與環境

### 環境

- **資料重置**：每個案例用空的隔離 MySQL 8.4 `connect_four_test` 並套用遷移；每個資料組及重測各自重建資料。重啟組保留同一 DB、原分頁憑證與業務時鐘。依 research.md §3–4 與 reference 的 OnlineTestEnvironment。
- **直接資料邊界**：由測試環境提供隔離 MySQL 連線，Store 使用同一連線來源建立；這類案例不啟動 HTTP，也無定時程序。UUID「尾碼」採 00000000-0000-4000-8000- 加十二位十進位尾碼（左補零）。小明與小華各由獨立高熵 Bearer 得摘要，Store 命令傳該席摘要。同一內容重送沿用原摘要與操作 UUID；請求摘要依 D1 的標準化動作、目標與輸入決定。T0 為 2026-12-13T00:00:00Z。直接呼叫一律用 UTC 業務時鐘或等價 Instant，首讀以另一連線確認提交結果。
- **先手與時間**：以注入業務時間控制 T0、T+n（秒），不縮短 5 秒或 30 秒原門檻。一般先手組指定小明；第二組只在雙方準備案例指定小華。依 research.md §3–4，目前摘錄只顯示第一席控制，另一席屬待實作的同一可控先手介面。規則到 T+5、T+30 含等號。沒有指定前進時間的後端案例固定 T0。
- **瀏覽器**：Playwright Chromium 開各自全新 BrowserContext。隔離測試埠 8194、5194；測試設定採真後端及真 MySQL。畫面引用的房碼、座位、房及局識別取自當次建立、加入與準備，其他頁不共用憑證。盤面測試使用邏輯欄 1–7，自底列算第 1 列。
- **受控網路**：只讓指定分頁的請求或回應通過，原分頁重整保留身分。跨 5／30 秒時以業務時鐘推進；需調整他人在線時間者先完成對應同步，再計算下一時點。測試時只對瀏覽器請求的交付做可觀測控制；HTTP 的排程停用能力未獲證實。後端命令案例用專用用戶端，首讀前禁止其他用戶端操作或再送目標請求。
- **輸入約定**：body 裡用引號標記的「小明房碼」「原房碼」「本局 game.id」以當次回應取值，不把標記字串當成入參。棋譜各手以目前局 id、手數和欄提交；每手使用新的 UUID，依序用 UUID 尾碼 1001 起的值，只有重送用原 UUID。不同案例重建資料，若前置與輸入同動作需區分，以案例列值與棋譜區間為準。回應中使用「原席」一詞時，以首次建房或入房回傳的 youMemberId 取值。
- **量測**：兩頁位於本機前景且連線、無額外網路延遲，採正常每秒同步與共用單調時間基準。每次落子的成功確認以成功命令回應完整抵達發起頁為起點。對手頁第一次同時呈現正確棋子、手數及新回合才停止。門檻逐手判定。
- **棋譜**：前置欄序只打到倒數第二手；完整欄序由先手小明開始，兩人依序交替，每手立即確認。各末手前盤面未終局；驗算如下。
  - 直連四：[1,2,1,2,1,2,1]。第 7 手才出現 小明的連四。
  - 橫連四：[1,1,2,2,3,3,4]。第 7 手才出現 小明的連四。
  - 右上斜連四：[7,1,7,4,5,6,7,7,6,6,3,5]。第 12 手才出現 小華的連四。
  - 右下斜連四：[4,4,2,5,2,3,3,3,5,2,4,2]。第 12 手才出現 小華的連四。
  - 滿盤和局：[7,5,3,6,7,6,3,2,1,3,6,5,5,7,7,4,6,6,2,5,2,4,5,3,5,6,1,3,2,1,4,7,7,1,4,1,3,2,1,2,4,4]。第 42 手填滿且任何方向均無連四。
  - 末格連四：[5,5,3,3,4,2,7,6,6,5,3,1,7,6,3,3,4,4,1,4,5,5,4,1,4,6,6,5,6,3,2,2,7,7,1,7,1,1,7,2,2,2]。第 42 手才出現 小華的連四。
  - 滿欄資料：連續六次第 3 欄，顏色交替，沒有連四，第 7 手才嘗試滿欄。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單人房 | 房 UUID 尾碼 901、小明尾碼 911、K7M4PX | 以 DB 第一個案例的 createRoom 固定入參建房 | US1 DB-01 之後 |
| 小明等候房 | 小明與產生的房碼 | 小明用原分頁 Bearer 對 `POST /api/online/rooms` 送 `{"operationId": "00000000-0000-4000-8000-000000000001", "nickname": "小明"}` | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華各一席 | 由小明等候房起，小華用原分頁 Bearer 對 `POST /api/online/rooms/join` 送 `{"operationId": "00000000-0000-4000-8000-000000000002", "code": "小明房碼", "nickname": "小華"}` | US1 BE-02 之後 |
| 小明已準備的雙席房 | 小明 ready=true、小華 ready=false | 由雙席等候房起，小明用 `POST /api/online/rooms/{roomId}/ready` 送 `{"operationId": "00000000-0000-4000-8000-000000000005"}` | US1 BE-04 之後 |
| 小明先手空盤 | 已準備雙席、原 game.id、全空 | 由雙席等候房起，先手固定小明，兩席分別用 `POST /api/online/rooms/{roomId}/ready` 送 `{"operationId": "00000000-0000-4000-8000-000000000006"}`、`{"operationId": "00000000-0000-4000-8000-000000000007"}` | US1 BE-05 之後 |
| 一手棋局 | 第 1 手第 1 欄，第二手小華 | 小明先手空盤，小明對 `POST /api/online/rooms/{roomId}/moves` 送 `{"operationId": "00000000-0000-4000-8000-000000000009", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}` | US1 BE-07 之後 |
| 第 3 欄已滿 | 六手都在第 3 欄，尚未連四 | 空盤兩人輪流提交 3、3、3、3、3、3，各用相應手數與不同操作 ID | US1 BE-07 之後 |
| 七手終局 | 小明直連四 | 由小明先手空盤依「棋譜」直連四完整七手 | US1 BE-16 之後 |
| 瀏覽器空盤 | 兩個獨立頁面原席、小明先手 | 小明選「線上雙人」以暱稱建房，小華用畫面房碼與暱稱加入，雙方按「準備」 | US1 FE-01 之後 |
| 瀏覽器一手棋局 | 兩個前景頁，第 1 欄底一棋，輪到小華 | 由瀏覽器空盤，小明按第 1 欄，等兩頁顯示一手及小華回合 | US1 FE-01 之後 |
| 資料層一手雙席棋局 | 雙席最後在線 T0，一手第 1 欄 | 從資料層單人房以 addMember 加小華，再 createGame、addMove；入參同雙席資料案例 | US2 DB-03 之後 |
| 資料層最後在線錯開棋局 | 小明 T、小華 T+4；一手，指定空盤組除外 | 從資料層一手雙席棋局，在 T+4 用小華原摘要呼叫 Store.sync；空盤組在 createGame 後略過 addMove | US2 DB-04 之後 |
| 同時最後在線的一手棋局 | 雙席最後在線 T，一手第 1 欄 | 由一手棋局起，在 T0 小明、小華分別以各自 Bearer 呼叫 `POST /api/online/rooms/{roomId}/sync` | US2 BE-25 之後 |
| 小華在 T+4 同步的一手棋局 | 小明 T、小華 T+4 | 由同時最後在線的一手棋局，在 T+4 由小華同步一次 | US2 BE-25 之後 |
| 小華在 T+26 同步的一手棋局 | 小華在線、小明仍在期限內直到 T+30 | 同時最後在線的一手棋局，僅在 T+26 由小華同步一次 | US2 BE-25 之後 |
| 已有兩則訊息的一手棋局 | 「你好」、「換你」各一則 | 由同時最後在線的一手棋局於 T+1 由小明、再由小華向 `POST /api/online/rooms/{roomId}/messages` 送 `{"operationId": "00000000-0000-4000-8000-000000000060", "messageText": "你好"}`、`{"operationId": "00000000-0000-4000-8000-000000000061", "messageText": "換你"}` | US3 BE-33 之後 |

棋譜已以 7 欄 × 6 列、重力與雙色輪替驗算；只在完整欄序末手發生對應裁定。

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

- 「等於／相同／維持」按同類型比較，物件比較所列公開欄位，棋盤逐格，棋步與訊息依序比較。值 `null` 與缺欄位不同。
- 「恰好」表示資料個數也要相符。席位與獨立請求結果以集合比對，棋譜、盤面、聊天以順序比對。
- 「未出現／不含」比對整份指定回應或畫面，拒絕房外請求時沒有訊息內容、房間或棋局欄位。字串連同前後空白與標記逐碼位相等。
- 百分比未列為門檻。≤ 2.000 秒指每手的成功確認到對手第一次呈現所需的非負單調時間差。
- 「首讀」表示目標命令回應／返回後立即讀，且在再送、同步、補位或其他可控寫入前。HTTP 背景的剩餘歸因限制列在風險。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 建立房間後可讀回第一席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止建房成功卻遺失第一席
- **前置條件**：環境段「直接資料邊界」
- **輸入**：呼叫 createRoom，固定輸入房 UUID 尾碼 901、房碼 K7M4PX、玩家 UUID 尾碼 911、小明、其憑證摘要與 T0。完整 UUID 與摘要見環境段「直接資料邊界」。
- **觀測通道**：`OnlineRoomStore.members(roomId)`，命令返回後使用獨立連線首讀
- **預期輸出**：恰好一席，識別為尾碼 911，暱稱小明，ready=false。
- **必須不變**：無，原先沒有房間。
- **預期 Red**：命令成功返回，members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 資料邊界保存受確認棋步

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.createGame`、`OnlineRoomStore.addMove`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止已確認棋步未保存
- **前置條件**：Fixture「資料層單人房」
- **輸入**：以同一房 UUID 呼叫 createGame，game UUID 尾碼 921、firstMemberId 為小明、時間 T0，再以 addMove(gameId, 1, 7) 確認第一手。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`，命令完成後用獨立連線首讀，並以 `OnlineRoomStore.members(roomId)` 核對原席，期間沒有 HTTP 或背景評估
- **預期輸出**：棋局 id 等於輸入的 game UUID。moves 恰好一筆，turn=1、column=7。
- **必須不變**：先手為小明，原席資料相同（`OnlineRoomStore.members(roomId)`）。
- **預期 Red**：命令回報已保存，首讀 moves 為空。
- **需求依據**：FR-015

#### BE-01 暱稱建房及原收據重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`
- **意圖**：防止建房重送另建房間
- **前置條件**：環境段「資料重置」
- **輸入**：小明以原分頁 Bearer 送出 `{"operationId": "00000000-0000-4000-8000-000000000001", "nickname": "小明"}`。當作未收到，再以相同憑證及 body 重送。
- **觀測通道**：`POST /api/online/rooms`回應與`OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次均為 201，receipt 等於首次收據，room.id 與 room.code 相同。room 為 waiting，members 恰好小明一席，youMemberId 等於小明的 id，憑證未出現在回應。
- **必須不變**：第二次回應的原房與原席相同。
- **預期 Red**：第二次回應另有房間 id。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 入房及重送共用原房與席位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止同一入房操作多配席位
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華以自己的 Bearer 對小明房碼送出 `{"operationId": "00000000-0000-4000-8000-000000000002", "code": "小明房碼", "nickname": "小華"}`，再重送原請求。
- **觀測通道**：`POST /api/online/rooms/join`回應與`OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次均 201，receipt 與原結果相同，room.id 等於小明原房 id，youMemberId 等於小華席位。恰好小明、小華兩席，assignedSeat 恰好為 red、yellow 各一席。
- **必須不變**：小明的原席 id、暱稱、顏色相同。
- **預期 Red**：重送後小華變成新席位。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 兩名訪客競爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止兩位訪客取得同一空席
- **前置條件**：Fixture「小明等候房」
- **輸入**：小華、小美以不同憑證並發送出 `{"operationId": "00000000-0000-4000-8000-000000000003", "code": "小明房碼", "nickname": "小華"}`、`{"operationId": "00000000-0000-4000-8000-000000000004", "code": "小明房碼", "nickname": "小美"}`；各自以相同 body 重送一次。
- **觀測通道**：`POST /api/online/rooms/join`回應、`OnlineRoomStore.members(roomId)`；兩個原請求都完成後才重送
- **預期輸出**：原請求恰好一個 201 與一個 409 ROOM_FULL，重送各自保留原 HTTP 狀態，成功者取回原收據。首讀恰好小明與成功訪客兩席。
- **必須不變**：小明的席位資料相同。
- **預期 Red**：兩個原請求都回 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 一人準備仍在等候

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止單人準備提前開局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000005"}` 並原樣重送一次。
- **觀測通道**：`POST /api/online/rooms/{roomId}/ready`回應、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：兩個回應均 200，room.status 為 waiting、room.game 為 null。小明 ready=true，小華 ready=false。savedGame 為空。
- **必須不變**：原本成員識別與小華未準備狀態相同。
- **預期 Red**：小明首次準備時 room.game 已存在。
- **需求依據**：FR-003、US1-3

#### BE-05 雙方同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止同時準備建立第二局
- **前置條件**：Fixture「雙席等候房」，環境段「先手與時間」
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000006"}`，小華並發送出 `{"operationId": "00000000-0000-4000-8000-000000000007"}`。兩次回應後，各重送一次，再由小華送新操作 `{"operationId": "00000000-0000-4000-8000-000000000008"}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/ready`回應與`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：在所指定的兩組先手環境各執行一次。兩組各讀到同一個已保存 game.id，為 6×7 全 null、moveCount=0；firstMemberId 與 currentMemberId 等於該組指定的先手；兩個原重送各取回原收據。對新操作只斷言原局未被替換。
- **必須不變**：兩席識別及已確認的開局不變。
- **預期 Red**：後到的重送產生另一個 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 兩席同步同一已確認棋局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房內同步回傳不同棋局
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：T0 小明、小華分別以自己的 Bearer 同步，無其他命令。
- **觀測通道**：`POST /api/online/rooms/{roomId}/sync`回應
- **預期輸出**：均 200，同一 room.id 與 game.id，雙方盤面為 6×7 全 null、moveCount=0、turnNumber=1、currentMemberId 為小明；各自 youMemberId 為本人。
- **必須不變**：已開的空盤與先手相同。
- **預期 Red**：小華回應顯示另一個 game.id。
- **需求依據**：FR-003、FR-004

#### BE-07 合法第一手由底列落下並換手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止一手合法棋步被記成錯誤落點
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000009", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：200。receipt.move 的 turnNumber=1、columnNumber=1、rowNumber=1、assignedSeat 為小明席色。room.game 只在底列第 1 欄有一顆小明色；moveCount=1、turnNumber=2、currentMemberId 為小華。首讀恰好第 1 手第 1 欄。
- **必須不變**：原 game.id 與先手相同。
- **預期 Red**：回應把棋放在頂列。
- **需求依據**：FR-004、FR-005、FR-015、US1-4

#### BE-08 同一手同時重送只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止相同棋步操作被提交兩次
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：小明同時送出兩份 `{"operationId": "00000000-0000-4000-8000-000000000010", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 7}`，兩次完成後以相同 body 再送一次。另從空盤重建，以前一個 body 與不同操作 ID 並發，第二份請求用新操作 `{"operationId": "00000000-0000-4000-8000-000000000011", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 7}` 提交相同預期手數。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：前兩次和原樣重送皆 200，同一原收據。第一手恰好一顆在第 7 欄底列，各成功快照均為 moveCount=1、turnNumber=2、輪到小華；異 ID 組恰好一份成功、另一份被拒，存下的棋步恰好第 1 手第 7 欄。
- **必須不變**：原 game.id 不變。
- **預期 Red**：兩個請求回不同棋步收據，或首讀有兩手。
- **需求依據**：FR-005、FR-016、SC-003

#### BE-09 同一收據鍵禁止改目標或輸入

- **類型**：TDD Slice
- **介面／seam**：B1、B2、D1／`POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止同一操作鍵被另一個內容重用
- **前置條件**：Fixture「小明等候房」與 Fixture「小明先手空盤」，分別依操作建置。
- **輸入**：以原建房的 operationId 分三間獨立試驗改暱稱小華、改成 join 同房、改成向另一個用小美憑證建成的房 join。另以空盤小明送 `{"operationId": "00000000-0000-4000-8000-000000000012", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}` 成功後，用同 ID 改第 7 欄。
- **觀測通道**：各命令回應、原命令收據的重送及 `OnlineRoomStore.members(roomId)`／`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：合法可達分支皆 409 OPERATION_CONFLICT，原收據不被取代；跨房以另一訪客尚有空席的房驗證。
- **必須不變**：兩房會員不變；棋局僅原一手。
- **預期 Red**：改目標成功加入另一間房，或改欄改寫原收據。
- **需求依據**：FR-016

#### BE-10 房外玩家不可操作已知房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3、D1、D2／`POST /api/online/rooms/{roomId}/ready`、`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外憑證被當成房內原席
- **前置條件**：Fixture「雙席等候房」與 Fixture「小明先手空盤」，獨立執行。
- **輸入**：分別以小美有效但房外的 Bearer 送準備 `{"operationId": "00000000-0000-4000-8000-000000000013"}`、落子 `{"operationId": "00000000-0000-4000-8000-000000000014", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 3}`、離開 `{"operationId": "00000000-0000-4000-8000-000000000015"}`、同步；準備用雙席等候房，其餘用小明先手空盤。另以無 Bearer 對同四種合法內容各送一次。
- **觀測通道**：直接 HTTP 回應與 `OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：房外回 403 ROOM_FORBIDDEN，缺憑證回 401 UNAUTHORIZED。回應無 room 或棋局資料。
- **必須不變**：原席、準備與空盤相同；已保存結果相同。
- **預期 Red**：房外同步 200 並回傳原房快照。
- **需求依據**：FR-011、FR-016

#### BE-11 錯席不能走第一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止錯席的棋子出現在底列
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：小華 送出 `{"operationId": "00000000-0000-4000-8000-000000000016", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：409，code 等於 WRONG_TURN。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：回應成功且錯席的棋子出現在底列。
- **需求依據**：FR-005、US1-5

#### BE-12 輪到本人仍須使用當前手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止舊手數又落一顆
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華 送出 `{"operationId": "00000000-0000-4000-8000-000000000017", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 2}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：409，code 等於 STALE_TURN。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：回應成功且舊手數又落一顆。
- **需求依據**：FR-005、US1-5

#### BE-13 欄界線外拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第 0 欄被當成第 1 欄接受
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：小明 送出 `{"operationId": "00000000-0000-4000-8000-000000000018", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 0}`。獨立重建後以 `{"operationId": "00000000-0000-4000-8000-000000000019", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 8}` 驗證上界外。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：400，code 等於 INVALID_COLUMN。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：回應成功且第 0 欄被當成第 1 欄接受。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄拒絕第七顆

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第 3 欄落入第七顆
- **前置條件**：Fixture「第 3 欄已滿」
- **輸入**：小明 送出 `{"operationId": "00000000-0000-4000-8000-000000000020", "gameId": "本局 game.id", "turnNumber": 7, "columnNumber": 3}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：409，code 等於 COLUMN_FULL。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：回應成功且第 3 欄落入第七顆。
- **需求依據**：FR-005、US1-5

#### BE-15 舊棋局識別不能用於本局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止其他棋局的識別通過驗證
- **前置條件**：Fixture「小明先手空盤」
- **輸入**：另以小美及獨立新訪客建出第二局，取其 game.id，代入小明對第一局送出的 `{"operationId": "00000000-0000-4000-8000-000000000021", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}` 的 gameId。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：409 STALE_TURN。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：200 且第一局多出一手。
- **需求依據**：FR-005、US1-5

#### BE-16 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止直連四時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出直連四的前置欄序
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000022", "gameId": "本局 game.id", "turnNumber": 7, "columnNumber": 1}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=7、result=connect_four、winnerMemberId=小明的 id、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 6 手的顏色與位置相同。
- **預期 Red**：首讀是 in_progress。
- **需求依據**：FR-006、FR-015、US1-6、SC-001

#### BE-17 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止橫連四時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出橫連四的前置欄序
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000023", "gameId": "本局 game.id", "turnNumber": 7, "columnNumber": 4}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=7、result=connect_four、winnerMemberId=小明的 id、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 6 手的顏色與位置相同。
- **預期 Red**：首讀是 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止右上斜連四時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出右上斜連四的前置欄序
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000024", "gameId": "本局 game.id", "turnNumber": 12, "columnNumber": 5}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=12、result=connect_four、winnerMemberId=小華的 id、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 11 手的顏色與位置相同。
- **預期 Red**：首讀是 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 右下斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止右下斜連四時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出右下斜連四的前置欄序
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000025", "gameId": "本局 game.id", "turnNumber": 12, "columnNumber": 2}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=12、result=connect_four、winnerMemberId=小華的 id、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 11 手的顏色與位置相同。
- **預期 Red**：首讀是 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止滿盤和局時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出滿盤和局的前置欄序
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000026", "gameId": "本局 game.id", "turnNumber": 42, "columnNumber": 4}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=42、result=draw、winnerMemberId=null、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 41 手的顏色與位置相同。
- **預期 Red**：首讀是 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-21 末格連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止末格連四時回傳錯誤終局
- **前置條件**：Fixture「小明先手空盤」。依環境段「棋譜」送出末格連四的前置欄序
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000027", "gameId": "本局 game.id", "turnNumber": 42, "columnNumber": 2}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步，其後才由兩席用 `POST /api/online/rooms/{roomId}/sync` 讀結果
- **預期輸出**：200，room.status=finished，game.moveCount=42、result=connect_four、winnerMemberId=小華的 id、currentMemberId 與 turnNumber 均為 null。首讀已保存相同結果且含本手；兩席讀到相同棋盤與終局。
- **必須不變**：原棋譜前 41 手的顏色與位置相同。
- **預期 Red**：第 42 手被判成 draw。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-22 已終局不接受後到落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止勝負確定後又增加棋步
- **前置條件**：Fixture「七手終局」
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000028", "gameId": "本局 game.id", "turnNumber": 8, "columnNumber": 2}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/moves`回應與`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.moves(gameId)`，命令回應後立刻首讀；案例時間固定 T0，首次讀取前不執行同步
- **預期輸出**：409 GAME_FINISHED，首讀仍只有原來 7 手。
- **必須不變**：首讀盤面、已確認手數及結果等於輸入前。
- **預期 Red**：出現第 8 手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-23 等候房離開清準備並可補席

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止舊席離開後留下前一組玩家的準備狀態
- **前置條件**：Fixture「小明已準備的雙席房」
- **輸入**：小華送出 `{"operationId": "00000000-0000-4000-8000-000000000029"}` 並重送。先讀剩餘席位，再由小美以 `{"operationId": "00000000-0000-4000-8000-000000000030", "code": "小明房碼", "nickname": "小美"}` 補位。
- **觀測通道**：`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`回應與`OnlineRoomStore.members(roomId)`，離開後補位前首讀
- **預期輸出**：離開與重送均 200，重送回原收據且 room=null。首讀恰好小明，ready=false；小美加入 201，room.members 恰好小明、小美，均未準備。
- **必須不變**：留下的小明仍是原房原席。
- **預期 Red**：離開成功但小明在首次讀取仍 ready=true。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-24 最後一席離開即使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房房碼仍可加入
- **前置條件**：Fixture「小明等候房」
- **輸入**：小明送出 `{"operationId": "00000000-0000-4000-8000-000000000031"}`；首讀席位後小美用舊房碼送 `{"operationId": "00000000-0000-4000-8000-000000000032", "code": "原房碼", "nickname": "小美"}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`回應與`OnlineRoomStore.members(roomId)`
- **預期輸出**：離開回 200，首讀無有效席位；舊碼加入回 404 ROOM_NOT_FOUND。另用從未分配的房碼 N0ROOM 獨立取得同錯誤。
- **必須不變**：無，最後席位本來就應釋出。
- **預期 Red**：小美用已閉房碼取得 201。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 兩分頁建房走到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／網頁入房、準備與棋盤
- **意圖**：防止兩頁完成合法棋譜後呈現不同勝方
- **前置條件**：環境段「瀏覽器」及環境段「先手與時間」的小明先手組
- **輸入**：
  1. 小明在第一個獨立頁選「線上雙人」、輸入「小明」並按「建立房間」；小華在第二頁輸入「小華」與畫面產生的房碼，按「加入房間」。
  2. 雙方各按「準備」。
  3. 小明與小華輪流按欄 1、2、1、2、1、2；每一手確認及對方看到新回合後才按下一手。
  4. 小明按第 1 欄完成第 7 手。
- **觀測通道**：兩個頁面的房碼、座位、棋盤、手數、回合文字與欄控制
- **預期輸出**：
  1. 兩頁顯示同一房碼，且各有原小明與小華席位。
  2. 兩頁都是空的 7 欄 × 6 列棋盤，只有小明有可用欄。
  3. 每步盤面與手數相同，只有新回合的玩家可落子，棋子由底列往上疊。
  4. 兩頁皆顯示「小明獲勝」，共 7 手，左欄底部 4 顆為小明棋色，各欄停用。
- **必須不變**：雙方自入房後直到終局的房碼與席位相同。
- **預期 Red**：第七手後，其中一頁仍顯示「等待對手落子」。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-4、US1-6

#### FE-02 版本 8 晚到不回退版本 9

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤確認與同步回應
- **意圖**：防止延遲的舊快照回退已確認棋盤
- **前置條件**：Fixture「瀏覽器空盤」
- **輸入**：按第 1 欄前保留同房版本 8（空盤、小明先手），等同房版本 9（新增第 1 欄第 1 列、小華回合）已呈現後才交付 8。以同樣順序另跑一組，最後回另一房的高版本 10。版本數字是輸入樣本，真服務測試取同房實際先後回應。
- **觀測通道**：瀏覽器收到各回應的順序與版本，以及版本 8／別房回應處理後第一個畫面快照
- **預期輸出**：兩個資料組都保留版 9 的一手盤、當前小華回合與欄控制。觀測前限制後續回應，避免下一次刷新修好盤面。
- **必須不變**：版 9 的已確認棋子、手數、輪次及房碼相同。
- **預期 Red**：版 8 一送達就看到空盤。
- **需求依據**：FR-004、US1-4

#### FE-03 入房拒絕顯示具體原因

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房被拒絕而畫面藏起原因
- **前置條件**：Fixture「瀏覽器空盤」；等候房滿與舊房兩組各另建，依 BE-03、BE-24 建立前提
- **輸入**：小美在「暱稱」輸入小美，在「房碼」分別輸入雙席等候房碼或最後一人離開的舊房碼，按「加入房間」。
- **觀測通道**：小美頁面表單提示與原房座位畫面
- **預期輸出**：房滿組顯示「房間已滿」；舊碼組顯示「找不到房間，或房碼已失效」。
- **必須不變**：原有效房兩席不變。
- **預期 Red**：兩組均停在表單而無拒絕原因。
- **需求依據**：FR-002、US1-2

#### FE-04 模式選單保留既有棋局入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單、同機與人機棋盤
- **意圖**：防止線上模式上線後擋住既有模式
- **前置條件**：環境段「瀏覽器」
- **輸入**：在兩份獨立初始頁分別按「同機雙人」及「人機對戰」，各在第 4 欄下第一手；同機再由另一色按第 4 欄。
- **觀測通道**：兩份棋盤、輪替、電腦席位與輸入控制
- **預期輸出**：同機第 4 欄兩顆由底往上紅黃輪替。人機頁顯示玩家及電腦席位，玩家的第 4 欄落子確認後，電腦走棋期間玩家輸入停用，其後盤面有 2 顆並交還回合。
- **必須不變**：無，原先在模式選單。
- **預期 Red**：按「人機對戰」卻進入線上入房表單。
- **需求依據**：FR-017、US1-8

#### FE-05 線上盤面使用規劃色彩與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤漏套桌遊外觀
- **前置條件**：Fixture「瀏覽器空盤」
- **輸入**：小明使用鍵盤聚焦並啟用第 1 欄，小華啟用第 2 欄。
- **觀測通道**：計算後的背景與棋子色、有效字體堆疊、欄焦點及文字名稱
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C；字體堆疊為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。各欄可聚焦，棋盤與座位有文字名稱。
- **必須不變**：兩人仍在原房。
- **預期 Red**：第 1 顆棋子色與兩個席位色均不相符。
- **需求依據**：FR-018、US1-8

#### FE-06 每個受測確認手兩秒內傳到對手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁棋盤及 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手在確認後超過兩秒才看到新狀態
- **前置條件**：Fixture「瀏覽器空盤」與環境段「量測」
- **輸入**：小明按第 1 欄，等小華看到該手與新回合後由小華按第 7 欄。
- **觀測通道**：共用單調時間基準的成功落子回應完成時點，以及對手頁同時有正確落點、手數及新回合的首次呈現時點
- **預期輸出**：兩手分別從成功確認到對手畫面更新均 ≤ 2.000 秒；對手先呈現時記為 0，仍須比對同一確認手。
- **必須不變**：同房與兩個獨立席位相同。
- **預期 Red**：第一手確認後 2.100 秒小華才看到第 1 手與可行棋回合。
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-07 驗證。

#### DB-03 直接交易可建立雙席的已確認盤

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.addMember`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止第二席的最後在線沒有保存
- **前置條件**：Fixture「資料層單人房」
- **輸入**：用 addMember 加尾碼 912 的小華、yellow、其摘要及 T0，之後 createGame（局 UUID 尾碼 921，小明先手，T0）並 addMove(gameId, 1, 1)。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：members 恰好小明及小華，兩席 lastSeenAt=T0。首讀有一手第 1 欄。
- **必須不變**：原小明席位 id、暱稱與 lastSeenAt 相同。
- **預期 Red**：小華可讀到但其 lastSeenAt 缺失。
- **需求依據**：FR-015

#### DB-04 只有同步可將未到期原席續期

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止未到期原身分成功同步後仍保留舊期限
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：T+26 小華用原摘要同步；T+29.999 小明用原摘要同步。沒有其他寫入者。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms，另觀察第二次 sync 的公開回傳值
- **預期輸出**：兩次均回原席。第二次回房狀態 playing；members 的 lastSeenAt 小明=T+29.999、小華=T+26，各對應本人。
- **必須不變**：已保存第 1 手、第 2 手行棋者與 in_progress 結果不變。
- **預期 Red**：小明回 playing，但其最後確認時間仍為 T。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-05 合法交易落子不代替同步

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止棋步已保存但小華的最後在線增加到 T+1
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：T+1 小華以 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000040、該請求摘要、局 UUID 尾碼 921、手數 2、欄 2、指定業務時間 呼叫 play。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：保存恰好第 1 手第 1 欄與第 2 手第 2 欄。
- **必須不變**：兩席 lastSeenAt 都是 T0、房與先手維持原值。
- **預期 Red**：棋步已保存但小華的最後在線增加到 T+1。
- **需求依據**：FR-005、FR-010

#### DB-06 5 秒邊界拒絕當前玩家行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止正好 5 秒時仍接受小華合法輪次的第 2 手
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：各自重建房間後，於 T+4.999、T+5、T+5.001 以輪到的小華及 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000041、該請求摘要、局 UUID 尾碼 921、手數 2、欄 2、指定業務時間 呼叫 play；小華最後在線 T+4，小明為 T。另以空盤同法讓輪到的小明本身暫離、小華在線，在 T+5 提交第 1 手第 1 欄。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：4.999 組保存第 2 手；5 與 5.001 兩組僅原第 1 手。暫離先手組仍為空盤，四組结果為 in_progress。
- **必須不變**：各組兩席最後在線 T、T+4 不變，勝方維持無。
- **預期 Red**：正好 5 秒時仍接受小華合法輪次的第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### DB-07 當前者落子時保存到期裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止回應拒絕但首次 savedGame 仍為 in_progress
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+26 小華再同步一次。T+30 小華仍在線、本人第 2 手，使用 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000042、該請求摘要、局 UUID 尾碼 921、手數 2、欄 2、指定業務時間 呼叫 play。另用空盤、小華在線而當前的小明已到期，T+30 由小明呼叫 play 送第 1 手第 1 欄。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：兩組首讀各已保存 timeout，小華獲勝。兩組都沒有新增棋子。
- **必須不變**：原盤（1 手或 0 手）不變，兩席最後在線仍為 T、T+26。
- **預期 Red**：回應拒絕但首次 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-08 雙方到期的落子保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止落子未生效但首次 savedGame 仍為 in_progress
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：各自重建，在 T+30 及 T+30.001 由小華呼叫 play，以 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000043、該請求摘要、局 UUID 尾碼 921、手數 2、欄 2、指定業務時間 提交當前輪次。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首讀為 void，winner 為空。
- **必須不變**：原棋步恰好第 1 手第 1 欄，且兩席最後在線時間與輸入前相同。
- **預期 Red**：落子未生效但首次 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-09 一方已到期且另一方暫離的落子維持等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止首次 savedGame 提前出現 timeout
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+30 由暫離但仍可續期且輪到的小華以 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000044、該請求摘要、局 UUID 尾碼 921、手數 2、欄 2、指定業務時間 呼叫 play。另用空盤同時間由已到期且輪到的小明送第 1 手第 1 欄。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：兩組首讀維持 in_progress、無勝方，沒有新增棋子。HTTP 的等待狀態另行比對。
- **必須不變**：原盤（1 手或 0 手）不變，兩席最後在線仍為 T、T+4。
- **預期 Red**：首次 savedGame 提前出現 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 離開在期限前保存認輸

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止離開後首次 savedGame 仍為 in_progress
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：在 T+1 及 T+5 各建立一份棋局，分別由小明使用 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000045、該請求摘要、指定業務時間 離開。以同一原請求再送一次，首讀在重送之前。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首次讀取為 resignation、勝者為小華、有效席位只剩小華。
- **必須不變**：原棋步不變；留下的小華最後在線仍為 T。
- **預期 Red**：離開後首次 savedGame 仍為 in_progress。
- **需求依據**：FR-008、FR-016、US2-1

#### DB-11 期限已生效時離開不得蓋掉逾時

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止小華離開後 winner 變成小明且 result 為 resignation
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+26 小華再同步，T+30 分兩個獨立房間，分別由已到期的小明與在線的小華使用各自摘要和 00000000-0000-4000-8000-000000000046 呼叫 leave。首讀後才允許其他操作。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：兩組首讀為 timeout，勝者小華。已到期發起者組的小明未因拒絕離開被移除；在線發起者組的小華能離開，不能將結果改成認輸。
- **必須不變**：已確認棋步未變，未離房成員最後在線維持原值。
- **預期 Red**：小華離開後 winner 變成小明且 result 為 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-12 雙方到期的離開先保存作廢

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止拒絕離開後首讀仍為 in_progress
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：T+30 小明以 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000047、該請求摘要、指定業務時間 呼叫 leave。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首讀為 void、winner 為空，兩席仍可讀回。
- **必須不變**：原棋步恰好第 1 手第 1 欄，且兩席最後在線時間與輸入前相同。
- **預期 Red**：拒絕離開後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-13 一方到期而對手仍暫離時拒絕逾期離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止拒絕離開卻保存 resignation
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+30 已到期的小明以 房 UUID 尾碼 901、原席的憑證摘要、操作 UUID 00000000-0000-4000-8000-000000000048、該請求摘要、指定業務時間 呼叫 leave，小華最後在線 T+4。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首讀為 in_progress、無勝方且原席未釋出。
- **必須不變**：原棋步恰好第 1 手第 1 欄，且兩席最後在線時間與輸入前相同。
- **預期 Red**：拒絕離開卻保存 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-14 逾期同步只得讀裁定且不得續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止第一次 sync 讓小明的 lastSeenAt 變成 T+30
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+26 小華同步後，T+30 由已到期的小明以原摘要呼叫 sync；首讀完成後，T+30.001 原席再次同步並唯讀比對。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首次首讀 timeout、贏家小華；第二次結果與贏家相同，兩次小明的 lastSeenAt 均為 T。
- **必須不變**：原棋步恰好第 1 手第 1 欄，且兩席最後在線時間與輸入前相同。
- **預期 Red**：第一次 sync 讓小明的 lastSeenAt 變成 T+30。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 等待可在另一席返回或也逾時時結束

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止甲組因小華暫離就直接作廢而無法返回
- **前置條件**：Fixture「資料層最後在線錯開棋局」
- **輸入**：T+30 先由小明原摘要同步並立即首讀，再各自重建：甲組 T+33.999 由可續期的小華同步，乙組 T+34 由已到期的小華同步。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：第一次首讀 in_progress、無勝方且小明不續期。甲組為 timeout、勝者小華；乙組為 void、無勝方且小華不續期。
- **必須不變**：兩組原棋步相同，小明最後在線維持 T。
- **預期 Red**：甲組因小華暫離就直接作廢而無法返回。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 定時作業可獨立保存應有裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止評估完成後第一次 savedGame 仍為 in_progress
- **前置條件**：Fixture「資料層一手雙席棋局」
- **輸入**：在沒有 HTTP 的 MySQL 試驗中，只讓時間到 T+30，呼叫 assessRooms 一次。首讀後再呼叫一次。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`後，`OnlineRoomStore.members(roomId)`及`OnlineRoomStore.moves(gameId)`；各用獨立連線，首讀前不呼叫 sync 或 assessRooms
- **預期輸出**：首次即保存 void、無勝方，第二次不改結果。
- **必須不變**：原棋步恰好第 1 手第 1 欄，且兩席最後在線時間與輸入前相同。
- **預期 Red**：評估完成後第一次 savedGame 仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 建立可驗證的雙席在線起點

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止原席同步未保存最後在線
- **前置條件**：Fixture「一手棋局」
- **輸入**：T0 由小明、小華原憑證各同步一次。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：雙方 200，原房、原席，game.moveCount=1。唯讀兩席 lastSeenAt 均為 T0。
- **必須不變**：原盤、手數及既有結果相同。
- **預期 Red**：同步 200 但沒有原席的有效在線時間。
- **需求依據**：FR-010、FR-011

#### BE-26 正好五秒顯示等待並拒絕仍在線的當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手已暫離時場上仍可行棋
- **前置條件**：Fixture「小華在 T+4 同步的一手棋局」
- **輸入**：T+5 小華先以合法當前手資訊送 `{"operationId": "00000000-0000-4000-8000-000000000049", "gameId": "本局 game.id", "turnNumber": 2, "columnNumber": 2}`，回應後按觀測通道先讀；隨即由小華同步一次，驗證可見狀態。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：落子 409 GAME_PAUSED，首讀無第 2 手，小華 lastSeenAt 仍為 T+4；後續 sync 200，status=paused，小明 presence=away。
- **必須不變**：原盤、手數及既有結果相同。
- **預期 Red**：落子 200，盤面增加第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-27 重啟後未滿 30 秒仍能返回原席

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止服務重啟使可重連席位失效
- **前置條件**：Fixture「小華在 T+26 同步的一手棋局」
- **輸入**：在 T+28 停止 HTTP context 後接相同資料重啟，T+29.999 由小明原憑證同步。另依同樣方式重啟一房，T+30 才由小明同步。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：第一組 200，playing，房與局 id、youMemberId 屬於小明且輪到小華；小明 lastSeenAt=T+29.999。第二組 200，finished、timeout，贏家小華，lastSeenAt 仍為 T。
- **必須不變**：兩個房各自保留原有一手第 1 欄及原兩席識別。
- **預期 Red**：29.999 秒組原小明被拒或回到新局。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-28 知道開局房碼仍無法認領原席

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止訪客用房碼接管原頁座位
- **前置條件**：Fixture「小華在 T+4 同步的一手棋局」
- **輸入**：T+6 小美以自己的合法憑證及原房碼發送 `{"operationId": "00000000-0000-4000-8000-000000000050", "code": "原房碼", "nickname": "小美"}`，再以同一憑證對原房同步。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：加入 409 ROOM_UNAVAILABLE，同步 403 ROOM_FORBIDDEN，皆不給房間或棋局。
- **必須不變**：原盤、手數及既有結果相同。
- **預期 Red**：加入 201 回傳小明的原席。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-29 逾期同步的三種公開結果

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止公開同步在逾時分支揭露錯誤結果
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：各重建房間：(甲) T+26 小華同步、T+30 小明同步；(乙) T+4 小華同步、T+30 小明同步、首讀，再 T+33.999 小華同步；(丙) T+4 小華同步、T+30 小明同步、首讀，再 T+34 小華同步；(丁) 兩席保持 T，T+30 首次由小明同步。各組最後再由已過期的小明重送同步。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：甲由原身分看到 finished、timeout、小華勝。乙丙第一次為 paused、in_progress，已逾期的小明 canAct=false，lastSeenAt=T；乙第二次 timeout、小華勝，丙與丁為 void、無勝方；後到的同步沒有續期也未改終局。
- **必須不變**：原房、座位及棋步不變，小明 lastSeenAt 仍等於 T。
- **預期 Red**：乙先回作廢，或丙錯把剛好到期的小華判勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-30 有效輪次落子也受已生效的裁定約束

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已到期時仍確認一手
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：獨立重建後按下表時間送出合法手數/欄：先手空盤由小明送 `{"operationId": "00000000-0000-4000-8000-000000000051", "gameId": "本局 game.id", "turnNumber": 1, "columnNumber": 1}`，小華最後 T+26；一手盤由小華送 `{"operationId": "00000000-0000-4000-8000-000000000052", "gameId": "本局 game.id", "turnNumber": 2, "columnNumber": 2}`，小華最後 T+26；一手盤小明、小華最後均為 T 由小華送相同第 2 手；一手盤小華最後 T+4 後無人返回，由小華送同第 2 手。這四組目標命令均在 T+30。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：依序為 403 RECONNECT_EXPIRED 且 timeout 小華勝；409 GAME_FINISHED 且 timeout 小華勝；403 RECONNECT_EXPIRED 且 void；409 GAME_PAUSED 且仍 in_progress。資料層首讀確認原盤與保存結果，歸因另由 DB-07、DB-08、DB-09 隔離對應寫入。
- **必須不變**：原棋譜與兩席最後確認時間不變。
- **預期 Red**：第二組 200 或首讀已有第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、FR-016、US2-4

#### BE-31 離開不能將已生效的逾時改判認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止期限邊界把既定逾時反轉為認輸
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：以四個獨立房間在 T+30 送 `{"operationId": "00000000-0000-4000-8000-000000000053"}`：小明到期且在線小華最後 T+26，分別由小明、小華發起；兩席最後均 T 由小明發起；小華最後 T+4 由已到期小明發起。首讀後才重送第 2 組同一請求。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：依序為 403 RECONNECT_EXPIRED 加 timeout 小華勝，200 加 timeout 小華勝，403 RECONNECT_EXPIRED 加 void，403 RECONNECT_EXPIRED 且仍等待。第 2 組重送回原收據且 room=null。原席資格、裁定的交易歸因由 DB-11、DB-12、DB-13 另驗。
- **必須不變**：原棋步不變；拒絕組保留原席及其最後在線。
- **預期 Red**：第 2 組首讀為 resignation 且小明勝。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### BE-32 正常或暫停對局離開後只能裁定一次

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止認輸離開後仍保留進行中的對局
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：各重建後在 T+1 或 T+5 由小明送 `{"operationId": "00000000-0000-4000-8000-000000000054"}`，立即首讀。再原樣重送；最後由仍有權的小華以新 `{"operationId": "00000000-0000-4000-8000-000000000055"}` 離開終局。
- **觀測通道**：直接 HTTP 回應，隨即以 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)` 首讀；首讀前不發其他請求
- **預期輸出**：首次 200，首讀 result=resignation、贏家小華。原樣重送保留收據且 room=null。小華之後的合法離開不改終局。
- **必須不變**：原一手不變，仍在房的小華最後在線不被離開操作更新。
- **預期 Red**：小明離開後結果仍為 in_progress，或後到離開更換勝方。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### FE-07 兩頁斷線後續原位及到期終局

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／斷線、重整與結果
- **意圖**：防止原分頁在期限內回來時遺失已確認盤面
- **前置條件**：Fixture「瀏覽器一手棋局」；環境段「受控網路」
- **輸入**：
  1. 小明第一手下第 1 欄後隔離小明頁的網路；小華維持前景同步，業務時間推至小明最後確認在線的第 5 秒。
  2. 同房將時間推至第 29 秒，原小明頁恢復網路並重整。
  3. 以另一間新的一手棋局重做斷線，讓小華在第 26 秒在線，推至小明第 30 秒，再開原小明頁連線。
  4. 用另一間獨立一手棋局，隔離兩頁從同一最後在線時點至第 30 秒，再恢復兩頁連線。
- **觀測通道**：兩個頁面的房碼、原席、棋盤、手數、回合文字、等待與終局畫面
- **預期輸出**：
  1. 小華看到「等待重連」，第 1 欄底列原棋保留，欄位停用。
  2. 小明回原房原席，雙方為同一手盤面，仍輪到小華。
  3. 兩頁都看到對手小華獲勝的逾時終局，各欄停用。
  4. 兩頁都顯示「對局作廢。雙方重連均已逾時」，各欄停用。
- **必須不變**：在三間房各分支內，原已確認的第 1 手保留。
- **預期 Red**：原小明頁在第 29 秒重整後只顯示入房表單。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4

#### FE-08 正常離房顯示認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間與終局
- **意圖**：防止對手認輸後仍能行棋
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁結果文字、手數與各欄控制
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：第 1 欄底列棋子與 1 手相同。
- **預期 Red**：小華仍看到「輪到你了」且可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-09 驗證。

#### BE-33 房內合法訊息依確認次序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止聊天室讀回已確認訊息的次序錯誤
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：T+1 小明送 `{"operationId": "00000000-0000-4000-8000-000000000060", "messageText": "你好"}`，收到確認後由小華送 `{"operationId": "00000000-0000-4000-8000-000000000061", "messageText": "換你"}`，再各自 GET 訊息。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：兩次送出與兩個 GET 均 200。兩人讀到依序為 (1，小明 id，小明，原文「你好」)、(2，小華 id，小華，「換你」)。發送收據含對應訊息。
- **必須不變**：原一手、回合小華、in_progress 與兩席 lastSeenAt=T 不變。
- **預期 Red**：第二則先顯示，或第一則暱稱變成小華。
- **需求依據**：FR-012、FR-015、FR-010、SC-005、US3-1

#### BE-34 合法 Unicode 碼位上限與原文

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法聊天因 UTF-16 長度換算錯誤被拒
- **前置條件**：Fixture「已有兩則訊息的一手棋局」
- **輸入**：依序送出 `{"operationId": "00000000-0000-4000-8000-000000000062", "messageText": "好×99（展開為 99 個好）"}`、`{"operationId": "00000000-0000-4000-8000-000000000063", "messageText": "😀×100（展開為 100 個 😀）"}`、`{"operationId": "00000000-0000-4000-8000-000000000064", "messageText": "<b>將軍</b>"}`，再雙方各讀一次。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：三次均 200，新增訊息依序是輸入原字串、序號 3、4、5；兩份既有序號與內容不變。
- **必須不變**：既有前兩則、棋譜、回合、結果及期限不變。
- **預期 Red**：100 個 😀 被以 200 個 UTF-16 單元計為超長。
- **需求依據**：FR-013、FR-014、US3-3

#### BE-35 空白訊息不可儲存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩個空格加入序號 3
- **前置條件**：Fixture「已有兩則訊息的一手棋局」
- **輸入**：小華送 `{"operationId": "00000000-0000-4000-8000-000000000065", "messageText": "  "}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：400 MESSAGE_BLANK，兩席讀回恰好原兩則，依原順序。
- **必須不變**：原兩則內容、序號、棋譜與期限相同。
- **預期 Red**：200 且兩個空格加入序號 3。
- **需求依據**：FR-013、US3-2

#### BE-36 101 碼位不可儲存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長文字加入序號 3
- **前置條件**：Fixture「已有兩則訊息的一手棋局」
- **輸入**：小華送 `{"operationId": "00000000-0000-4000-8000-000000000066", "messageText": "好×101（展開為 101 個好）"}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：400 MESSAGE_TOO_LONG，兩席讀回恰好原兩則，依原順序。
- **必須不變**：原兩則內容、序號、棋譜與期限相同。
- **預期 Red**：200 且超長文字加入序號 3。
- **需求依據**：FR-013、US3-2

#### BE-37 房外讀寫不能洩漏聊天室

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只持有房碼的訪客看到房內內容
- **前置條件**：Fixture「已有兩則訊息的一手棋局」
- **輸入**：小美用房外 Bearer 讀取原房，另送 `{"operationId": "00000000-0000-4000-8000-000000000067", "messageText": "插話"}`。缺 Bearer 也各送一份同樣合法格式請求。
- **觀測通道**：兩種身分的 GET、POST 回應，原席再用 `GET /api/online/rooms/{roomId}/messages` 唯讀
- **預期輸出**：房外均 403 ROOM_FORBIDDEN，缺憑證均 401 UNAUTHORIZED。整份回應無 messages 或兩則原文；原席仍讀回原兩則。
- **必須不變**：原訊息內容與順序相同。
- **預期 Red**：訪客 GET 回 200 並讀到「你好」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-38 重送訊息維持唯一序號

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止遺失回應重送後重複保存文字
- **前置條件**：Fixture「已有兩則訊息的一手棋局」
- **輸入**：小華送出兩份同時到達的 `{"operationId": "00000000-0000-4000-8000-000000000068", "messageText": "續聊"}` 並在兩份完成後原樣重送。接著由小明送 `{"operationId": "00000000-0000-4000-8000-000000000069", "messageText": "收到"}`。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：前三個回應均 200 且 receipt 相同，序號 3。小明新訊息序號 4；兩席 GET 恰好 4 則。
- **必須不變**：原前兩則與棋局相同。
- **預期 Red**：重送產生第二則「續聊」。
- **需求依據**：FR-012、FR-016

#### BE-39 聊天室可在等候及終局保留訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室在非行棋階段失去合法讀寫
- **前置條件**：Fixture「雙席等候房」與Fixture「七手終局」，分開建房
- **輸入**：兩組各由小明送 `{"operationId": "00000000-0000-4000-8000-000000000070", "messageText": "在嗎"}`，再由小華 GET。同一終局再推進業務時間、用原席回房讀終局與訊息。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：兩組原席送出與讀取均 200，第一則暱稱小明、原文「在嗎」。終局原席返回後仍讀到原順序與七手直連四。
- **必須不變**：等候房無棋局；終局盤面、贏家及結果相同。
- **預期 Red**：終局 GET 讀不到已確認的原訊息。
- **需求依據**：FR-012、FR-015

#### BE-40 未到期的聊天不能把暫離者當作返回

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止有效訊息順手延長重連期限
- **前置條件**：Fixture「小華在 T+4 同步的一手棋局」
- **輸入**：T+29 小明以原憑證送 `{"operationId": "00000000-0000-4000-8000-000000000071", "messageText": "仍在"}`。立即唯讀；T+30 小華已暫離但未到期，先由小明再送 `{"operationId": "00000000-0000-4000-8000-000000000072", "messageText": "逾期"}`，唯讀後才由小明同步。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync；最後才觀察同步回應
- **預期輸出**：第一筆合法訊息回 200，存在於清單，小明仍是 lastSeenAt=T。正好到期的第二筆回 403 RECONNECT_EXPIRED，清單仍只有第一筆，之後同步為 paused、canAct=false。
- **必須不變**：已確認的盤、輪次與 in_progress 相同，小華最後在線 T+4。
- **預期 Red**：第一筆成功卻把小明 lastSeenAt 改成 T+29，讓第二筆在 T+30 仍成功。
- **需求依據**：FR-010、FR-012、FR-013、US2-4

#### BE-41 聊天到期請求回應時已有應有裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止聊天只回拒絕卻沒有應有終局
- **前置條件**：Fixture「同時最後在線的一手棋局」
- **輸入**：各重建：(甲) T+26 小華同步，T+30 小明送 `{"operationId": "00000000-0000-4000-8000-000000000073", "messageText": "還在嗎"}`；(乙) 小華先在 T+26 同步，T+30 由小華送相同內容；(丙) 兩人最後 T，T+30 小明送同訊息。各組只送一個目標命令，回應後先讀已保存棋局和在線時間，再讀訊息。
- **觀測通道**：`POST /api/online/rooms/{roomId}/messages`回應、`GET /api/online/rooms/{roomId}/messages`，以及 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`；先取唯讀結果，期間不發 sync
- **預期輸出**：甲 403 RECONNECT_EXPIRED，首讀 timeout、小華勝，無訊息。乙 200，首讀 timeout、小華勝，與已保存訊息序號 1；回應若含 room，須顯示相同終局。丙 403 RECONNECT_EXPIRED，首讀已保存 void、無勝方與訊息。背景評估仍可能在相同窗口寫入，歸因限制見風險。
- **必須不變**：一手原盤及兩席原最後在線時間相同。
- **預期 Red**：丙回 403 但無其他寫入時首讀仍 in_progress。
- **需求依據**：FR-010、FR-012、FR-013、FR-016、US2-4

#### BE-42 重啟恢復盤面、終局與訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D1、D2、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止房間恢復後遺失已確認的訊息順序
- **前置條件**：Fixture「已有兩則訊息的一手棋局」；另以「七手終局」準備終局資料組，雙方用相同內容送兩則
- **輸入**：記下原盤、手數、原席 id、結果及兩則訊息，T+1 重新啟動 HTTP 並連同一資料庫；T+2 先讀盤與訊息，各原席再以原憑證同步。
- **觀測通道**：`OnlineRoomStore.savedGame(roomId)`與 `GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`回應
- **預期輸出**：兩組都能讀回原房原席、已確認棋譜、手數及結果（進行組 1 手、輪到小華；終局組 7 手、小明直連四）。兩組恰好前兩則且順序、原文與發訊識別相同。
- **必須不變**：重啟前後的已確認資料相同。
- **預期 Red**：盤面存在，但首讀訊息順序反轉。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-09 房內雙頁交換訊息、重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天室與原頁重整
- **意圖**：防止任一頁重整後房內對話與順序遺失
- **前置條件**：Fixture「瀏覽器一手棋局」；第三個獨立頁面小美，只有房碼
- **輸入**：
  1. 小明輸入「你好」後傳送，等兩頁出現。
  2. 小華輸入「換你」後傳送，等兩頁出現。
  3. 小明原分頁重整，等原位還原。
  4. 小美從房外使用原房碼嘗試連入該房；直接讀寫的 HTTP 權限另由 BE-37 斷言。
- **觀測通道**：兩個房內畫面的原房、席位、棋盤與聊天室，及第三頁可見的內容
- **預期輸出**：
  1. 兩頁都恰好一則「小明」發的「你好」。
  2. 兩頁都依序看到「小明」的「你好」、小華的「換你」。
  3. 回到原席，讀到相同兩則、相同順序、同一第 1 手及小華回合。
  4. 小美仍在房外，畫面中該房訊息恰好 0 則。
- **必須不變**：兩頁在聊天操作前後原棋盤、手數與回合相同。
- **預期 Red**：重整後房間和盤面都在，但兩則訊息反序。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記符號以原樣文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室訊息
- **意圖**：防止純文字訊息在對手畫面被解讀為標記
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：小明輸入並送出 `<b>將軍</b>`。
- **觀測通道**：兩頁聊天項目文字及該項目渲染結構
- **預期輸出**：訊息顯示暱稱小明及原字串 `<b>將軍</b>`，該字串比對逐字相等，沒有由訊息產生的 b 元素。
- **必須不變**：盤面、手數及回合相同。
- **預期 Red**：畫面僅顯示粗體「將軍」，尖括號消失。
- **需求依據**：FR-014、US3-3

#### FE-11 空白與過長提示保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室輸入與錯誤
- **意圖**：防止驗證失敗後介面清除未確認輸入
- **前置條件**：Fixture「瀏覽器一手棋局」
- **輸入**：雙方先送出「你好」與「換你」。小華分別輸入兩個空格及 101 個「好」，各嘗試傳送一次。
- **觀測通道**：小華的輸入草稿、錯誤文字與兩頁訊息清單
- **預期輸出**：兩組分別顯示「請輸入訊息」及「訊息最多 100 字」，保留該組原草稿。
- **必須不變**：房內訊息順序仍是「你好」、「換你」。
- **預期 Red**：拒絕超長後草稿變成空字串。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 每手確認後兩秒內對手看到棋步與新回合 | 前端 TDD Slice 逐手量測 | FE-06 | spec 直接給每手絕對門檻，可在一個案例斷言兩個角色；沒有統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-24、FE-03 |
| FR-003 | US1 | BE-04、BE-05、BE-06、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-07、BE-08、BE-11、BE-12、BE-13、BE-14、BE-15、BE-22、FE-01、DB-05、BE-30 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-23、BE-24 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| FR-008 | US2 | DB-10、BE-31、BE-32、FE-08 |
| FR-009 | US2 | DB-06、BE-26、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-25、BE-26、BE-27、BE-29、BE-30、BE-31、FE-07、BE-33、BE-40、BE-41 |
| FR-011 | US1、US2、US3 | BE-10、DB-04、BE-25、BE-27、BE-28、FE-07、BE-42、FE-09 |
| FR-012 | US3 | BE-33、BE-38、BE-39、BE-40、BE-41、BE-42、FE-09 |
| FR-013 | US3 | BE-34、BE-35、BE-36、BE-37、BE-40、BE-41、FE-09、FE-11 |
| FR-014 | US3 | BE-34、FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、BE-07、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、DB-03、DB-16、BE-27、BE-29、BE-32、BE-33、BE-39、BE-42、FE-09 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-08、BE-09、BE-10、BE-22、BE-23、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-28、BE-29、BE-30、BE-31、BE-32、BE-37、BE-38、BE-41 |
| SC-001 | US1 | BE-16、FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-08 |
| SC-004 | US3 | BE-42、FE-09 |
| SC-005 | US3 | BE-33、BE-37、FE-09 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-24、FE-03 |
| US1-3 | US1 | BE-04、BE-05 |
| US1-4 | US1 | BE-07、FE-01、FE-02 |
| US1-5 | US1 | BE-11、BE-12、BE-13、BE-14、BE-15、BE-22 |
| US1-6 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-01 |
| US1-7 | US1 | BE-23、BE-24 |
| US1-8 | US1 | FE-04、FE-05 |
| US2-1 | US2 | DB-10、BE-32、FE-08 |
| US2-2 | US2 | DB-06、BE-26、FE-07 |
| US2-3 | US2 | DB-04、BE-27、BE-28、FE-07 |
| US2-4 | US2、US3 | DB-07、DB-08、DB-09、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-29、BE-30、BE-31、FE-07、BE-40、BE-41 |
| US3-1 | US3 | BE-33、BE-42、FE-09 |
| US3-2 | US3 | BE-35、BE-36、BE-37、FE-09、FE-11 |
| US3-3 | US3 | BE-34、FE-10 |
| 跨故事驗收 1 | US2、US3 | BE-27、BE-42 |
| 跨故事驗收 2 | US1、US2、US3 | BE-03、BE-05、BE-08、BE-10、BE-23、BE-31、BE-37、BE-38 |

- 僅後端驗證 FR-007、FR-016、SC-003、US1-3、US1-5、US1-7、跨故事驗收 1、跨故事驗收 2。這些條目要辨識資料層、角色資格、精確邊界或真 HTTP 的拒絕原因，畫面案例無法提供同一首讀或確切狀態碼。
- 僅前端驗證 FR-017、FR-018、NFR-001、SC-002、US1-8。這些條目取決於畫面、輸入控制、視覺樣式或兩頁呈現時間，後端回應本身不測得。

## 風險與未涵蓋

- **聊天引發裁定的寫入歸因**。BE-41 能驗證權限、聊天增量、棋盤及首次已保存結果。若命令未完成裁定，定時程序可先寫入相同結果，使此項仍通過。參考只有 online profile 下的 fixedDelay 排程、可注入 Clock、讀取及 Store 建構宣告，沒有可獨立執行的聊天命令、可控排程或交易寫入來源。GET messages 不會裁定，sync、其他期限敏感命令和 assessRooms 都能改寫裁定。BE-40 避免先以 sync 蓋掉最後在線時間的誤更新；BE-41 的聊天命令歸因未涵蓋。
- **HTTP 實際與直接 Store 的界線**。到期 play、leave、sync 使用隔離 Store 測試其原成員資格與提交。HTTP 也驗證真實授權與 wire 格式，仍可能被先完成的排程掩蓋 HTTP 接線漏觸發裁定；沒有實際 HTTP 應用接線、可凍結排程或處理順序來源可獨立證明。固定 Clock 只控制何時到期。定時評估的交易由 DB-16 驗證，排程實際啟用與每秒調度尚待可執行服務驗證。
- **交易失敗與競態**。競爭與事後重試可核對可見的結果與收據；沒有可獨立控制及觀測的連線故障點或鎖獲取順序，無法可靠指稱其中一個命令在指定兩個寫入間中斷，亦不將未受控的「同時送出」當成指定房鎖交錯證明。敗方回滾、故障後下一次定時評估補做與收據共同提交，在可控制真交易中斷前不主張全部涵蓋。
- **契約細節**。錯誤依 OpenAPI code 判定；只在 UI 有原文時逐字比對。跨動作收據衝突與房內授權可能同時拒絕時，BE-09 選有資格的動作與可加入的目標，避開先因授權、滿房拒絕。參考服務 DTO 與正式合約不同的欄位、缺少聊天宣告及既有 AI 細節，待正式接線確認；FE-04 驗證模式入口、重力、輪替與可見鎖定，不指定 AI 欄位策略。
- **畫面、亂數及統計**。舊版控制需可在首個渲染後、下次輪詢前觀察；以已排定的回應順序及第一個畫面驗證。先手分支驗證接線與雙方結果一致，不主張機率分布。FE-06 的逐手門檻適用本機、前景、無額外延遲的合約環境。
