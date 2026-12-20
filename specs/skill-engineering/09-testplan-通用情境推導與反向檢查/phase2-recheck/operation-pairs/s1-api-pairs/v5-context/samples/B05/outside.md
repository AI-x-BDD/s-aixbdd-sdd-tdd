# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/spec.md`、`specs/001-connect-four-online/plan.md`、`specs/001-connect-four-online/research.md`、`specs/001-connect-four-online/techstack.md`、`specs/001-connect-four-online/contracts/openapi.yaml`、`specs/001-connect-four-online/data/data-model.dbml`、`specs/001-connect-four-online/ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，均依 spec 的版本範疇排除。其餘需求編號對應至少一項可規劃斷言，證據限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 後續案例共用准入、開局及落子能力 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用 US1 已確認的棋步與房間；增加暫停、原身分及裁定 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用 US1 的房間與棋步，以及 US2 的期限模型和原身分恢復 |

- 依賴順序為 US1 → US2 → US3。US2 只使用已驗證的房間與棋步；訊息的跨故事恢復在 US3 補齊。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` O1、O3、O5、§2、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` O2、§2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `specs/001-connect-four-online/ui/plan.md` O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` syncRoom、leaveRoom | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `specs/001-connect-four-online/contracts/openapi.yaml` sendMessage、listMessages | US2（期限規則）、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` online_rooms、online_room_members、online_operation_receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` online_games、online_moves | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` online_room_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `specs/001-connect-four-online/data/data-model.dbml` online_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test，Store 與真 MySQL、REST 與持久化整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁及有控制回應交付的畫面測試 | `npm --prefix connect-four/frontend run test:e2e` |

- 協作介面依合約及資料模型對應。D4 無可核實的公開 Store 訊息方法，以 B4 的唯讀讀取及保留資料庫的重啟觀測持久化。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 | 最早可用 |
| --- | --- | --- | --- | --- | --- |
| `OnlineRoomStore.createRoom`、`addMember`、`members` | D1、D3 | US1、US2 | 席位、準備和在線時間是否可持久讀回 | HTTP 認證、框架驗證與入房資格 | US1 DB-01 起 |
| `OnlineRoomStore.ready`、`addMove`、`savedGame`、`moves` | D1、D2 | US1、US2 | 棋局可讀回、已確認手數順序與結果 | 前端顯示、HTTP 收據格式 | US1 DB-03 起 |
| `OnlineRoomStore.play`、`sync`、`leave`、`assessRooms` | D2、D3 | US2 | 狀態、資格與交易提交，排除排程寫入 | HTTP 接線、Bearer 傳輸、排程自動執行 | US2 DB-05 起按案例完成 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1、D1 | US1 | 准入、名額與操作收據 | 持久資料之外的畫面更新 | US1 自 BE-01 起 |
| `POST /api/online/rooms/{roomId}/moves` | B2、D2 | US1、US2 | 合法棋步、遊戲規則、拒絕與收據 | 其他請求／排程可能代為裁定 | US1 BE-09 起 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3、D1、D2、D3 | US1–US3 | 原憑證授權與回傳同房狀態 | 排程與命令的提交來源歸因 | US1 BE-23 起 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | US3 | 聊天原文、授權、重播、持久序號 | 無法隔離的裁定寫入來源 | US3 BE-35 起 |
| 模式選單、建房、加入、準備、棋盤 | F1、F2 | US1 | 完整玩法、舊快照、回合與視覺 | 資料庫鎖與權限全矩陣 | US1 FE-01 起 |
| 離房確認、等待重連、原頁重整 | F3 | US2 | 對手所見暫停、終局與原局恢復 | 微秒級界線的提交歸因 | US2 FE-07 起 |
| 雙頁房內聊天、重整及房外操作 | F4 | US3 | 順序、暱稱、顯示純文字與隔離 | 衝突寫入的事務順序 | US3 FE-09 起 |

### 候選邊界與首次觀測

- **拒絕與裁定**：依 `specs/001-connect-four-online/contracts/openapi.yaml` 的總述與 playMove，拒絕落子會保留盤面及手數；FR-010 的到期裁定仍須在應答前提交。BE-10、BE-11、BE-12、BE-13、BE-22、BE-14、BE-16固定 T0，驗證沒有時間事件時結果也不變。到期案例按操作者分開，原過期席和在線對手的請求會走不同的授權、回合及裁定順序。
- **落子期限**：DB-12讓過期 A 在正確輪次用正確棋局與有效欄位；DB-13讓有效 B 在正確輪次提交。選用原 tokenHash 的 Store.play、實際 MySQL 提交及首次唯讀 savedGame / members。若原請求只拒絕卻未保存，首讀仍為 in_progress。HTTP、Service.play 會受運行中的評估干擾，未知服務接線不足以單建同樣隔離的 Service。OnlineRoom.play 不含授權與提交，addMove 只能寫棋步；同步、離房、排程都可另寫裁定，不能替代。保留 BE-29、BE-30 檢查 HTTP 實際路徑。
- **離房期限與認輸**：DB-14 驗已到期原席拒絕仍須提交；DB-15 驗有效席可離開但須先保留其 timeout 勝方；DB-16 證明正常認輸本身可提交。Store.leave 在同一隔離條件下，首次讀取可辨別錯誤裁定、漏寫與未釋位。HTTP／Service.leave 保留認證傳輸，受相同排程限制；OnlineRoom.resign 只改領域狀態，finish 會繞過離開資格。同步、落子與排程均可改裁定及其觀測結果；唯讀 savedGame／members 不能執行離席。
- **同步、等待及定時**：DB-06、DB-09 分別固定門檻前與門檻上；DB-08 檢驗在線 B 首次同步，DB-10 檢驗仍離線且可回的 B 在 A 已到期後返回。分別以原憑證呼叫 Store.sync，完成後直接唯讀；若回應顯示成功但沒有提交，savedGame 或 members 會顯示舊值。DB-07 與 DB-11 選 Store.assessRooms，以確切時鐘分開驗證同時與依次到期。HTTP／Service.sync 帶授權與傳輸但排程可搶先；OnlineRoom.checkIn／evaluate 可算時間與結果、不能做實際交易。HTTP 與雙頁續局在 BE-27、BE-33、BE-34、FE-07 保留接線驗證。
- **聊天及最後在線**：BE-45 比對過期本人，BE-46 比對在線對手。原席發出的 POST messages 可執行同一操作；GET messages 只讀結果，sync 會改最後在線並可提交裁定；Store.assessRooms、Store.play、Store.leave 可提交裁定但沒有聊天授權、內容及序號效果。無可確認的 Service／Store 聊天替代入口。首次查詢先讀 savedGame、members、GET messages，再許可後續變更；能辨識錯誤續期與誤寫訊息，保存者的限制見「風險與未涵蓋」。
- **入房、準備、重送與純讀取**：HTTP／Service 操作有同業務效果前提下，以 HTTP 直接驗證真實授權與原收據，Store.registerRoom、joinRoom、ready 可進一步驗交易，createRoom、addMember、createGame 不具同一完整資格或重播行為。BE-03 先觀測兩回應再唯讀有效席；BE-07 先比較回應及首讀，再送後續準備；BE-04、BE-09、BE-26、BE-37 比較原收據與副作用，發現同答卻重複保存。無需執行 sync 以確認這些交易歸因。
- **畫面與傳輸順序**：FE-02 以原回應的同房 id、revision 及交付前後可見畫面證明順序；僅用最終盤或等下一次同步會掩蓋回退。另房快照亦須忽略，資料來源未提供可達的生產切房／舊回應控制接線，規劃保留同房回退的驗證。FE-03 使用兩個前景真實頁，不沿用時鐘加速資料。

## 測試資料與環境

### 環境

- **獨立資料庫**：JUnit 5／Spring Boot Test 使用 Testcontainers MySQL 8.4 的 `connect_four_test`，每案例以新容器及 Flyway 初始化，重啟驗證保留同案原容器。瀏覽器使用 8194／5194 的隔離服務及每案新資料庫。依 `specs/001-connect-four-online/research.md` §4。
- **無 HTTP 的 Store**：獨立建立 `OnlineRoomStore(Connections)`，連到該案例已遷移的容器。案例期間不啟動 HTTP context、瀏覽器或定時程序；只有明定的候選命令與 SELECT 讀取可執行。建構能力與查詢依 `specs/001-connect-four-online/research.md` §3 及 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt`。
- **時間**：T0 固定為 2026-12-13T00:00:00Z，T0+n 代表在同一時間基準加 n。Store 傳入確切時間。HTTP 與雙頁期限案例使用接上業務 Clock 的隔離測試服務，按輸入推進，並在送下一操作前確認前一操作已回應。研究 §3–4 與 `reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java` 證明測試時鐘註冊與同庫重啟的參考入口，時鐘實際接線須隨案例驗證。
- **先手**：固定小明先手；驗證另一席分支時固定小華先手。涉及實際不可控的雙頁驗收時，先手指空盤的當前席，按首次畫面解析，預期勝方以該席比對。
- **憑證**：小明、小華、小美各用獨立且固定的高熵測試 Bearer。A、B 是 Store 案自備 UUID，R、X 是自備的不同 UUID。HTTP 案 R 或 roomId 取建房回應，G 或 gameId 取開局回應，X 是與 G 不同的自備 UUID。HA／HB 是各自 Store 憑證的雜湊，Hn 是輸入的固定請求摘要。操作 ID On 代表 `00000000-0000-4000-8000-` 加 n 的 12 位十進位補零。相同 O 只在明列的重送或資料隔離的子情境重用。非重送的連續棋步可用 O101 起逐筆遞增。案例的物件寫法表示 JSON，將 O、房碼與 G 代入後送出。
- **雙頁**：小明、小華在兩個獨立 Chromium context 開首頁，小美需要時另開第三個。重整沿用原頁。UI 依 `specs/001-connect-four-online/ui/plan.md` O1–O5，測試需等確認事件，並控制下個請求的交付順序。
- **本機延遲**：兩頁保持前景、同一台測試主機、正常輪詢，不注入延遲；以同一單調時間記錄兩個觀測事件。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | R 內只有紅方小明 A，房碼 K7M4PX | 按 DB-01 呼叫 createRoom，時間 T0 | US1 DB-01 之後 |
| Store 雙席 | 小明 A 和小華 B，均未準備 | 用「Store 單席」，addMember(R,B,"小華",YELLOW,HB,T0) | US1 DB-02 之後 |
| Store 一手 | G 為保存的第一局，小明先手，第 1 手第 3 欄，雙席 T0 | 用「Store 雙席」，按 DB-03 的 ready 與 addMove 建立 | US1 DB-03 之後 |
| Store 期限錯開 | A 最後確認 T0、B 最後確認 T0+28s，輪到 B | 用「Store 一手」，在 T0+28s 由 B 呼叫 sync(R,HB,Clock(T0+28s)) | US2 DB-06 之後 |
| Store 期限錯開・輪小明 | A 最後確認 T0、B 最後確認 T0+28s，輪到 A | 用「Store 一手」，在 T0 先由 B 以 O8 落第 2 手第 4 欄，再在 T0+28s 由 B 同步 | US2 DB-06 之後 |
| HTTP 單席 | 小明建房，取回 room.code、room.id 與成員 id | 環境「憑證」，小明 POST /api/online/rooms，O1、暱稱小明 | US1 BE-01 之後 |
| 雙席等候 | 小明、小華在同一房未準備 | 用「HTTP 單席」，小華 POST /api/online/rooms/join，O2、原 code、暱稱小華 | US1 BE-03 之後 |
| 小明已準備 | 原雙席，小明 ready=true，無棋局 | 用「雙席等候」，小明 POST /api/online/rooms/{roomId}/ready，O4 | US1 BE-06 之後 |
| HTTP 空盤 | 小明先手、空盤 G | 用「小明已準備」，小華 POST /api/online/rooms/{roomId}/ready，O5 | US1 BE-07 之後 |
| HTTP 一手 | 底列欄 3 為紅棋、下一手為小華 | 用「HTTP 空盤」，小明 POST /api/online/rooms/{roomId}/moves，O7、G、turnNumber=1、columnNumber=3 | US1 BE-09 之後 |
| HTTP 連四終局 | 七手直連四、小明勝 | 用「HTTP 空盤」，新操作 ID 逐手走 1,2,1,2,1,2,1 | US1 BE-16 之後 |
| HTTP 期限錯開 | 小明最後在線 T0、小華 T0+28s，原一手棋盤 | 用「HTTP 一手」，只讓小華於 T0+28s POST /api/online/rooms/{roomId}/sync（無 body）完成；不再推時或發其他請求 | US1 BE-23 之後 |
| HTTP 期限錯開・輪小明 | 原雙席期限錯開，兩手後輪到小明 | 用「HTTP 一手」，小華以 O8 在 T0 先 POST /api/online/rooms/{roomId}/moves（G、第 2 手第 4 欄），再於 T0+28s 同步 | US1 BE-23 之後 |
| 雙頁空盤 | 小明、小華頁同房、同局空盤、各有席位 | 按 FE-01 的前三步，以畫面產生的房碼完成建房、入房及準備 | US1 FE-01 之後 |
| 雙頁一手 | 底列第 3 欄紅棋，兩頁確認一手 | 用「雙頁空盤」，小明點第 3 欄並等小華頁確認 | US1 FE-01 之後 |
| HTTP 一則訊息 | 已行一手，小明第 1 則完整訊息 | 用「HTTP 一手」，小明 POST /api/online/rooms/{roomId}/messages，O20、messageText="<b>將軍</b>" | US3 BE-35 之後 |

**驗算**：七手直連四末手在欄 1 底起第 4 列，橫向在底列欄 1–4；雙斜向各在第 11 手成線。兩組滿盤序列已按重力與交替逐手核對，和局序列 42 手無連線，另一組第 42 手才產生黃方連線。以最後確認時間 T0 起算，5.000 秒暫離、30.000 秒到期。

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

- HTTP 狀態、code、enum、文字及欄位值精確比對；查詢列與快照欄位中的相等指逐項值相同，清單標明順序時逐序比對。「只含／恰好」也檢查筆數，「不含」檢查所有項目。
- 盤面以頂到底每列七欄比對，落點列按底起數。未指定欄位只按相應的同房快照、原收據或事前唯讀所得值比對；動態識別依環境表及公開回應取值。winnerMemberId 的暱稱表示該席 id，無／空的線上欄位表示 JSON null。
- 時間按同一 UTC 基準比較，門檻含等於；跨頁延遲用單調時鐘毫秒差，等於 2000 毫秒算通過。固定作業順序以回應或畫面事件為證，並發中的先到者以回應所示角色決定。

### US1 與朋友從建房玩到終局

#### DB-01 保存建房席位

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止建房後查不到原席位
- **前置條件**：環境「獨立資料庫」「時間」
- **輸入**：`createRoom(R,"K7M4PX",A,"小明",HA,T0)`。
- **觀測通道**：首次讀取 `OnlineRoomStore.members(roomId)`
- **預期輸出**：只有 A 一席，暱稱小明、紅方、未準備、lastSeenAt=T0。
- **必須不變**：無，操作前尚無對應狀態。
- **預期 Red**：members 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.addMember`、`members`
- **意圖**：防止新席位保存後讀不回來
- **前置條件**：Fixture「Store 單席」
- **輸入**：`addMember(R,B,"小華",YELLOW,HB,T0)`。
- **觀測通道**：首次讀取 `OnlineRoomStore.members(roomId)`
- **預期輸出**：返回 true；雙席只有 A 與 B；B 為黃方、小華、未準備、lastSeenAt=T0。
- **必須不變**：A 的原席位、暱稱、準備與時間相同。
- **預期 Red**：操作返回 true，members 卻只有 A。
- **需求依據**：FR-001、FR-015

#### DB-03 保存開局與已確認棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`addMove`、`savedGame`、`moves`
- **意圖**：防止已確認的棋步讀不回來
- **前置條件**：Fixture「Store 雙席」；環境「無 HTTP 的 Store」「先手」
- **輸入**：先以 `ready(R,HA,O4,H4,T0,首席)` 及 `ready(R,HB,O5,H5,T0,首席)` 開局；取回傳 game.id 為 G，再 `addMove(G,1,3)`。
- **觀測通道**：首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：棋局 G、先手 A，棋步只含 `(G,1,3)`，結果 `in_progress`，勝者空。
- **必須不變**：原席位 A 由 `members` 讀回仍相同。
- **預期 Red**：棋步清單為空。
- **需求依據**：FR-015

#### BE-01 房主建立房間

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房未取得可用房碼
- **前置條件**：環境「獨立資料庫」「憑證」
- **輸入**：小明送 `{"operationId":O1,"nickname":"小明"}`。
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：201，`room.code` 非空，`room.status=waiting`，`members` 只含小明，`youMemberId` 等於該席 id。
- **必須不變**：無，操作前尚無對應狀態。
- **預期 Red**：201 但房碼為空。
- **需求依據**：FR-001、US1-1

#### BE-02 原建房收據可重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms`
- **意圖**：防止同一操作重開一房
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明原身分重送 O1 和暱稱小明。
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：201 且 `receipt` 與首答相同。
- **必須不變**：room.id、code 與小明席位 id 不變。
- **預期 Red**：第二答含不同房間 id。
- **需求依據**：FR-016

#### BE-03 一席加入兩人爭位

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止同時入房佔到第三席
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小華 O2、小美 O3 各帶自身暱稱、同一 room.code 同時加入。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.members(roomId)`
- **預期輸出**：一個 201、一個 409 ROOM_FULL，201 的 `youMemberId` 是新增席位。
- **必須不變**：小明原席仍在。
- **預期 Red**：兩請求皆 201。
- **需求依據**：FR-001、FR-002、FR-016、US1-1、US1-2

#### BE-04 原加入收據可重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／`POST /api/online/rooms/join`
- **意圖**：防止加入重送再次分席
- **前置條件**：Fixture「雙席等候」
- **輸入**：小華以原 O2、原暱稱與原碼重送。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.members(roomId)`
- **預期輸出**：201，receipt 完全等於首次加入。
- **必須不變**：members 仍為同兩席。
- **預期 Red**：重送為 409 ROOM_FULL。
- **需求依據**：FR-016

#### BE-05 未知房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止未知房碼成功加入
- **前置條件**：環境「獨立資料庫」
- **輸入**：小華 O2、暱稱小華、code=NOPE22。
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：無，操作前尚無對應狀態。
- **預期 Red**：201 並回有效席位。
- **需求依據**：FR-002、US1-2

#### BE-06 首位準備保留等候

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止一席準備就開局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明送 `{"operationId":O4}`。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：200，小明 ready=true、小華 ready=false，`room.game=null` 且 savedGame 無。
- **必須不變**：成員 id 與房碼相同。
- **預期 Red**：首位準備後已有棋局。
- **需求依據**：FR-003、US1-3

#### BE-07 兩席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止第二席重送另開一局
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華同時送兩次 `{"operationId":O5}`。兩個請求完成後另送 O6 準備。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：原兩答皆 200、原收據一致、同一棋局；O6 完成後仍為同一局。首局 6×7 全空，先手及 currentMemberId 為小明、turnNumber=1、moveCount=0。
- **必須不變**：雙席及房間 id 相同。
- **預期 Red**：重送回不同 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 另一席可成為先手

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止開局永遠選房主
- **前置條件**：Fixture「小明已準備」；環境「先手」固定小華。
- **輸入**：小華送 `{"operationId":O5}`。
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：200，firstMemberId 與 currentMemberId 等於小華 id。
- **必須不變**：原雙席不變。
- **預期 Red**：先手仍是小明。
- **需求依據**：FR-003

#### BE-09 合法落子只增加一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止首手重送多放一顆棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明同時送兩次 `{operationId:O7,gameId:G,turnNumber:1,columnNumber:3}`。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：兩答 200、receipt 相同；首讀只存 `(G,1,3)`，rowNumber=1；新盤只在底列第 3 欄有紅棋，moveCount=1，currentMemberId=小華、turnNumber=2。
- **必須不變**：game.id、先手及 in_progress 相同。
- **預期 Red**：盤面有兩顆棋。
- **需求依據**：FR-004、FR-005、FR-016、SC-003、US1-4

#### BE-10 錯誤玩家落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯誤玩家請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小華 送 {operationId:O30,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-11 舊手數落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊手數請求寫入棋步
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華 送 {operationId:O30,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-12 滿欄落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」；雙方依當前手數在第 3 欄交替下滿六手
- **輸入**：小明 送 {operationId:O30,gameId:G,turnNumber:7,columnNumber:3}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-13 越界欄落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 {operationId:O30,gameId:G,turnNumber:1,columnNumber:0、8（分別重建）}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-14 房外身分落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止房外身分請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小美 送 {operationId:O30,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-016

#### BE-15 異局識別落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止異局識別請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送 {operationId:O30,gameId:X,turnNumber:1,columnNumber:3}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-16 直向裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止直向棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [1,2,1,2,1,2,1]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=7，result=connect_four，winnerMemberId=小明，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-17 橫向裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止橫向棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [1,7,2,7,3,6,4]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=7，result=connect_four，winnerMemberId=小明，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-18 右上斜向裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止右上斜向棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [1,2,2,3,4,3,3,4,7,4,4]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=11，result=connect_four，winnerMemberId=小明，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-19 左上斜向裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止左上斜向棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [7,6,6,5,4,5,5,4,1,4,4]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=11，result=connect_four，winnerMemberId=小明，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-20 滿盤無連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤無連四棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [2,4,3,6,7,7,6,1,7,1,7,3,4,1,7,3,5,3,5,5,5,2,4,5,1,6,2,1,5,7,1,6,6,2,4,4,3,3,2,2,6,4]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=42，result=draw，winnerMemberId=空，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-21 滿盤末手連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿盤末手連四棋局得出錯誤結果
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：雙方用 G、依當前輪次和手數、每手新操作 ID，依序提交欄 [2,2,6,5,3,2,2,7,4,3,5,1,3,5,6,3,2,2,4,5,1,4,6,5,3,6,4,3,6,6,4,7,1,4,1,1,7,7,7,7,1,5]。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：末手前均 in_progress。末手 200、moveCount=42，result=connect_four，winnerMemberId=小華，currentMemberId、turnNumber 空；保存同一結果。
- **必須不變**：先前確認的棋步順序與位置相同。
- **預期 Red**：末手後仍 in_progress或誤判 draw。
- **需求依據**：FR-005、FR-006、US1-6

#### BE-22 終局後落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後請求寫入棋步
- **前置條件**：Fixture「HTTP 空盤」；依當前順序走 1,2,1,2,1,2,1 至小明獲勝
- **輸入**：小華 送 {operationId:O30,gameId:G,turnNumber:8,columnNumber:2}。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.savedGame(roomId)` 及 `moves(gameId)`
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：先後讀回棋局、已確認棋步與裁定相同；固定 T0 無到期事件。
- **預期 Red**：回拒絕但讀回額外棋步。
- **需求依據**：FR-005、US1-5

#### BE-23 同步讀回已確認棋步

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手同步仍看到舊盤
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小華 POST sync，無 body。
- **觀測通道**：目標 HTTP 回應
- **預期輸出**：200，同房同局；moveCount=1，底列第 3 欄紅棋，turnNumber=2、currentMemberId=小華。
- **必須不變**：已確認結果保持 in_progress。
- **預期 Red**：同步仍回空盤。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-24 等候離席清準備

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止補位前保留舊準備
- **前置條件**：Fixture「小明已準備」
- **輸入**：小華送 {operationId:O10}，完成後小美用原房碼、暱稱小美及 O11 加入。
- **觀測通道**：目標 HTTP 回應；離開後、加入前讀 `members`，再讀加入回應
- **預期輸出**：離開 200；首次讀回只有小明且 ready=false；加入 201，新成員是小美，兩席均未準備。
- **必須不變**：room.id 與小明 id 相同。
- **預期 Red**：小明離房後仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-25 空房關閉

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後房碼仍可用
- **前置條件**：Fixture「HTTP 單席」
- **輸入**：小明送 O10 離開，再由小美 O11、原房碼、暱稱小美加入。
- **觀測通道**：目標 HTTP 回應；首次讀取 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開 200，members 空；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，最後有效席位即目標變更。
- **預期 Red**：舊碼加入 201。
- **需求依據**：FR-002、FR-007、US1-7

#### FE-01 雙頁從建房玩到終局

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式、邀請、準備、棋盤
- **意圖**：驗證雙頁共用一局至七手直連四
- **前置條件**：環境「雙頁」「先手」
- **輸入**：
  1. 小明選「線上雙人」，輸入小明後按「建立房間」。
  2. 小華在另一頁選「線上雙人」，輸入小華與畫面房碼，按「加入房間」。
  3. 雙方各按「準備」。
  4. 先手欄 1、後手欄 2，交替提交六手，每手等兩頁同步。
  5. 先手點第 1 欄完成第七手。
- **觀測通道**：兩頁房碼、席位、棋盤、手數、回合提示與結果；網路確認回應
- **預期輸出**：
  1. 小明看到房碼及「等待朋友加入」。
  2. 兩頁房碼相同、雙席同為小明與小華，各自座位正確。
  3. 兩頁同一空盤，唯一「輪到你了」在先手頁。
  4. 每手兩頁手數、落點與當前玩家一致；只有當前頁有可落子欄。
  5. 兩頁都顯示先手獲勝、7 手並停用各欄。
- **必須不變**：步驟 2 後原房碼、雙方分配的座位都相同。
- **預期 Red**：末手後有一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到快照保留新盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：防止舊同步回應回退棋盤
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：先扣住小華頁新手前的 sync 回應；小明點第 3 欄，讓小華頁的新回應實際渲染後，才交付原回應。 以回應交付與畫面可見為事件屏障，在首次觀測前不再放行其他房間回應。
- **觀測通道**：小華頁收到原回應後的第一個畫面更新；對應兩次回應 revision、room.id
- **預期輸出**：兩次回應為同房且後交付者 revision 較低，小華頁仍顯示手數 1、底列第 3 欄紅棋及「輪到你了」。
- **必須不變**：渲染新盤時已確認的棋盤、手數、回合相同。
- **預期 Red**：舊回應交付後畫面回到 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 對手兩秒內看到一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／落子確認與前景同步
- **意圖**：防止已確認落子超過 2 秒才出現在對手頁
- **前置條件**：Fixture「雙頁空盤」；環境「本機延遲」
- **輸入**：小明點第 3 欄一次。
- **觀測通道**：同一單調計時基準，起點為小明 moves 成功確認，終點為小華畫面顯示棋子、手數 1 與「輪到你了」
- **預期輸出**：終點減起點 ≤ 2000 毫秒，底列第 3 欄紅棋、手數 1。
- **必須不變**：房間及雙方席位相同。
- **預期 Red**：確認後 2001 毫秒仍未看到新回合。
- **需求依據**：NFR-001、SC-002

#### FE-04 同機雙人可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口取代同機雙人玩法
- **前置條件**：環境「雙頁」的首頁
- **輸入**：選「同機雙人」，同一頁先點欄 1 再點欄 2。
- **觀測通道**：模式選單、同機棋盤與紅黃輪替
- **預期輸出**：兩顆不同色棋分別在欄 1、2 底列，回合返回首色。
- **必須不變**：無，操作前尚無對應狀態。
- **預期 Red**：第二手無法落子。
- **需求依據**：FR-017、US1-8

#### FE-05 人機對戰可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機模式電腦未接手
- **前置條件**：環境「雙頁」的首頁
- **輸入**：選「人機對戰」，玩家第一次可落子時按第 4 欄，等電腦走完回到玩家回合。
- **觀測通道**：玩家與電腦席位、落子控制、棋盤
- **預期輸出**：電腦思考期間不可再輸入；玩家第 4 欄多一棋，電腦另加一棋後回到玩家回合。
- **必須不變**：無，操作前尚無對應狀態。
- **預期 Red**：玩家走棋後沒有電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-06 線上配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤遺失指定視覺
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：依序點第 1、2 欄各一手，讀可見背景、棋子及介面文字。
- **觀測通道**：實際渲染的色值、字體及可操作欄按鈕
- **預期輸出**：背景 #0B1630，紅棋 #F76472、黃棋 #FFD15C，字體使用系統 sans-serif 堆疊，當前席可聚焦合法欄。
- **必須不變**：房間跟席位不變。
- **預期 Red**：紅黃棋顯示相同色值。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### DB-04 雙席最後在線可唯讀

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.addMember`、`members`
- **意圖**：防止持久時間依讀取時間改寫
- **前置條件**：Fixture「Store 單席」；環境「無 HTTP 的 Store」
- **輸入**：`addMember(R,B,"小華",YELLOW,HB,T0+1s)`；業務時鐘到 T0+5s 後讀兩次。
- **觀測通道**：`members(R)` 兩次回傳
- **預期輸出**：A 為 T0，B 為 T0+1s。
- **必須不變**：兩席 id、暱稱、準備及最後在線不變。
- **預期 Red**：第二次讀取將 B 改成 T0+5s。
- **需求依據**：FR-009、FR-010、FR-015

#### DB-05 合法落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子自行延長重連期限
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；兩席 T0，時點 T0+4.999s
- **輸入**：`play(R,HB,O8,H8,G,2,4,T0+4.999s)`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：確認第 2 手第 4 欄，棋局仍 in_progress。
- **必須不變**：A 與 B 的 lastSeenAt 均保持 T0；第 1 手相同。
- **預期 Red**：第 2 手存在但 B 的 lastSeenAt 變成 T0+4.999s。
- **需求依據**：FR-005、FR-010

#### DB-06 同步資格界線

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`
- **意圖**：防止原席位提早失去續期資格
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；兩席初值 T0
- **輸入**：`sync(R,HA,Clock(T0+29.999s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令；sync 回傳
- **預期輸出**：A 的 lastSeenAt 變成 T0+29.999s，B 仍離線，回傳房間 paused。
- **必須不變**：B 的 lastSeenAt 及原棋步、in_progress 保持。
- **預期 Red**：A 仍為 T0。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-07 定時以原時鐘裁定作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止沒有頁面同步便不裁定雙逾時
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；兩席最後確認 T0
- **輸入**：首次呼叫 `assessRooms(Clock(T0+30s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：savedGame.result=void，winner 空。
- **必須不變**：保存棋步只含第 1 手第 3 欄；未續期的席位保留原 lastSeenAt。
- **預期 Red**：定時處理返回，savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 在線對手由同步提交逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止同步回裁定卻未提交
- **前置條件**：Fixture「Store 期限錯開」；環境「無 HTTP 的 Store」
- **輸入**：小華 `sync(R,HB,Clock(T0+30s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令；sync 回傳
- **預期輸出**：同步回傳 finished；首讀 result=timeout，winner=B；B 的 lastSeenAt 為 T0+30s。
- **必須不變**：保存棋步只含第 1 手第 3 欄；未續期的席位保留原 lastSeenAt。
- **預期 Red**：回傳已終局但首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 已到期同步不可延長

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止逾期原席讀取等待時續期
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；由小華在 T0+4s 同步，兩者此後不再同步
- **輸入**：小明 `sync(R,HA,Clock(T0+30s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令；sync 回傳
- **預期輸出**：回傳 paused、savedGame.result=in_progress；A 仍為 T0，B 仍 T0+4s。
- **必須不變**：保存棋步只含第 1 手第 3 欄；未續期的席位保留原 lastSeenAt。
- **預期 Red**：A 的最後在線變成 T0+30s。
- **需求依據**：FR-010、US2-4

#### DB-10 等候者返回時保存勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`
- **意圖**：防止只因一席到期就過早固定裁定
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；小華先在 T0+4s 同步
- **輸入**：`sync(R,HA,Clock(T0+30s))` 並作首次唯讀；小華再 `sync(R,HB,Clock(T0+31s))`，再作首次唯讀。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令；兩次 sync 回傳
- **預期輸出**：第一次 paused/in_progress；第二次 finished/timeout、勝者 B，只有 B 續期至 T0+31s。
- **必須不變**：保存棋步只含第 1 手第 3 欄；未續期的席位保留原 lastSeenAt。
- **預期 Red**：第一次已回 finished，或第二次首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 仍有期限者也逾時時作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`
- **意圖**：防止依次到期誤判先到期者敗北
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；小華先在 T0+4s 同步
- **輸入**：依序 `assessRooms(Clock(T0+30s))` 及 `assessRooms(Clock(T0+34s))`，每次返回後先唯讀。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：第一次 result=in_progress；第二次 result=void，winner 空。
- **必須不變**：保存棋步只含第 1 手第 3 欄；未續期的席位保留原 lastSeenAt。
- **預期 Red**：第一次裁定 timeout。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 逾期棋手落子先保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子跳過本次到期裁定
- **前置條件**：Fixture「Store 期限錯開・輪小明」；環境「無 HTTP 的 Store」
- **輸入**：`play(R,HA,O9,H9,G,3,5,T0+30s)`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：首讀 savedGame.result=timeout、winner=B；保存原手數與欄序。
- **必須不變**：兩席時間和輸入前的所有棋步相同。
- **預期 Red**：返回後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 在線對手落子先保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子跳過本次到期裁定
- **前置條件**：Fixture「Store 期限錯開」；環境「無 HTTP 的 Store」
- **輸入**：`play(R,HB,O9,H9,G,2,4,T0+30s)`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：首讀 savedGame.result=timeout、winner=B；保存原手數與欄序。
- **必須不變**：兩席時間和輸入前的所有棋步相同。
- **預期 Red**：返回後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 逾期棋手離房先保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離房跳過本次到期裁定
- **前置條件**：Fixture「Store 期限錯開」；環境「無 HTTP 的 Store」
- **輸入**：`leave(R,HA,O9,H9,Clock(T0+30s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：首讀 savedGame.result=timeout、winner=B；A 仍有原活動席位。
- **必須不變**：既有棋步及仍留在房內成員的 lastSeenAt 相同。
- **預期 Red**：返回後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-15 在線對手離房先保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止離房跳過本次到期裁定
- **前置條件**：Fixture「Store 期限錯開」；環境「無 HTTP 的 Store」
- **輸入**：`leave(R,HB,O9,H9,Clock(T0+30s))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：首讀 savedGame.result=timeout、winner=B，且 members 不再包含 B。
- **必須不變**：既有棋步及仍留在房內成員的 lastSeenAt 相同。
- **預期 Red**：返回後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-16 未到期離房先保存認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`
- **意圖**：防止認輸沒有保存
- **前置條件**：Fixture「Store 一手」；環境「無 HTTP 的 Store」；固定 T0、兩席在線
- **輸入**：`leave(R,HA,O10,H10,Clock(T0))`。
- **觀測通道**：目標呼叫返回或拋出後，第一個讀取為唯讀 `savedGame(R)`、`members(R)`，期間無其他命令
- **預期輸出**：savedGame.result=resignation、winner=B，A 不在有效席位。
- **必須不變**：原棋步、B 的席位與時間相同。
- **預期 Red**：A 已釋席但首讀仍 in_progress。
- **需求依據**：FR-008、FR-015、US2-1

#### BE-26 認輸回應可重播

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止認輸重送改變原裁定
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 O10 離開，收到應答後以同一身分、相同 O10 重送。
- **觀測通道**：HTTP 兩答；每答後即唯讀 savedGame
- **預期輸出**：首答 200；savedGame 為 resignation，小華獲勝；重送仍 200、原 receipt、room=null。
- **必須不變**：第二次呼叫前的終局、勝方和棋步相同。
- **預期 Red**：重送改勝方。
- **需求依據**：FR-008、FR-016、US2-1

#### BE-27 五秒門檻顯示暫停

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止在錯誤時間標示暫離
- **前置條件**：Fixture「HTTP 一手」；小明固定 T0 最後在線
- **輸入**：小華於 T0+4.999s、T0+5s、T0+5.001s 各同步一次，不送小明同步。
- **觀測通道**：依序三個 HTTP 回應
- **預期輸出**：三答 200；依序 playing/online、paused/away、paused/away（presence 指小明）。
- **必須不變**：棋盤、已確認手數、in_progress 相同。
- **預期 Red**：T0+5s 仍 playing 且小明 online。
- **需求依據**：FR-009、US2-2

#### BE-28 暫停時輪到的在線席無法落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止暫停期間接受在線玩家的新手
- **前置條件**：Fixture「HTTP 一手」；小華於 T0+5s 同步，小明停在 T0
- **輸入**：小華送 `{operationId:O8,gameId:G,turnNumber:2,columnNumber:4}`。
- **觀測通道**：HTTP 回應；立即唯讀 savedGame、members
- **預期輸出**：409 GAME_PAUSED。
- **必須不變**：棋局 in_progress、舊棋步及雙席最後在線相同。
- **預期 Red**：409 但額外保存第 2 手。
- **需求依據**：FR-009、FR-010、US2-2

#### BE-29 逾期原席落子的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止逾期原席的落子收到錯誤的期限處理
- **前置條件**：Fixture「HTTP 期限錯開・輪小明」
- **輸入**：小明於 T0+30s 提交 {operationId:O9,gameId:G,turnNumber:3,columnNumber:5}。
- **觀測通道**：原 HTTP 回應；立即唯讀 savedGame；其他頁不發請求
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 timeout，勝者小華。
- **必須不變**：原棋步相同，仍在房內成員的最後在線不變。
- **預期 Red**：收到 200。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 在線對手落子的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止在線對手的落子收到錯誤的期限處理
- **前置條件**：Fixture「HTTP 期限錯開」
- **輸入**：小華於 T0+30s 提交 {operationId:O9,gameId:G,turnNumber:2,columnNumber:5}。
- **觀測通道**：原 HTTP 回應；立即唯讀 savedGame；其他頁不發請求
- **預期輸出**：409 GAME_FINISHED；savedGame 為 timeout，勝者小華。
- **必須不變**：原棋步相同，仍在房內成員的最後在線不變。
- **預期 Red**：新增一手。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 逾期原席離房的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止逾期原席的離房收到錯誤的期限處理
- **前置條件**：Fixture「HTTP 期限錯開」
- **輸入**：小明於 T0+30s 提交 {operationId:O9}。
- **觀測通道**：原 HTTP 回應；立即唯讀 savedGame；其他頁不發請求
- **預期輸出**：403 RECONNECT_EXPIRED；savedGame 為 timeout，勝者小華。
- **必須不變**：原棋步相同，仍在房內成員的最後在線不變。
- **預期 Red**：收到 200。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-32 在線對手離房的 HTTP 結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止在線對手的離房收到錯誤的期限處理
- **前置條件**：Fixture「HTTP 期限錯開」
- **輸入**：小華於 T0+30s 提交 {operationId:O9}。
- **觀測通道**：原 HTTP 回應；立即唯讀 savedGame；其他頁不發請求
- **預期輸出**：200 且小華離席；savedGame 為 timeout，勝者小華。
- **必須不變**：原棋步相同，仍在房內成員的最後在線不變。
- **預期 Red**：勝方被改為小明。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-33 重啟仍認得原座位

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止重啟遺失原局
- **前置條件**：Fixture「HTTP 期限錯開」；停止 HTTP，保留同一 MySQL；於 T0+29.999s 啟動 HTTP
- **輸入**：新版 HTTP 接受小明原 Bearer 的 sync，無 body；小美以原房碼 O11 嘗試 join。
- **觀測通道**：兩個 HTTP 回應；保存時間以 members 讀回
- **預期輸出**：sync 200，原房、座位、棋局 id，playing，底列第 3 欄紅棋、1 手、下一位小華、in_progress；小美 join 被拒，無原席憑證或快照。
- **必須不變**：小華 lastSeenAt 仍 T0+28s。
- **預期 Red**：重啟後原分頁得到空盤或新席。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-34 逾期原席只可看已裁定結果

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止逾期查看重設期限
- **前置條件**：Fixture「HTTP 期限錯開」
- **輸入**：小明首次於 T0+30s 同步，並於 T0+31s 再同步。
- **觀測通道**：兩個 HTTP 回應；各答後先讀 savedGame、members
- **預期輸出**：兩答 200、finished、canAct=false、小華 timeout 勝；保存該唯一裁定。
- **必須不變**：原棋步與兩席最後在線值相同。
- **預期 Red**：第二次取得可落子資格。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### FE-07 斷線後原席續局並驗證逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／等待、原頁重整及裁定
- **意圖**：驗證一手後隔離玩家與依時間恢復或裁定
- **前置條件**：Fixture「雙頁一手」；環境「邏輯時鐘」
- **輸入**：
  1. 小華頁斷線，只讓小明頁保持每秒同步。推時至小華最後在線加 5 秒。
  2. 在加 29.999 秒時解除隔離、同一小華頁重整並讓首次同步完成。
  3. 另建同樣雙頁一手的房間，隔離小華並讓小明保持在線，推至小華最後在線加 30 秒後讓小明同步。
  4. 小華解除隔離並於原頁重整。
- **觀測通道**：兩頁顯示；目標 sync 確認回應
- **預期輸出**：
  1. 小明顯示「等待重連」，一手仍在，欄不可用。
  2. 小華拿回原席、原盤和第 2 手資格；小明看到對手回合。
  3. 小明見「小明獲勝。對手重連已逾時」，棋盤鎖定。
  4. 小華看到同一裁定且無可用欄。
- **必須不變**：各房的房碼、尚未離開的席位、已確認的第 1 手均相同。
- **預期 Red**：小華到期後恢復行棋。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 對局離房顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3、B3／離房
- **意圖**：防止存下的認輸沒有顯示給對手
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：離開提示及小華的棋盤、欄控制
- **預期輸出**：小華顯示「小華獲勝。小明已認輸」，欄全部停用。
- **必須不變**：原確認的一手相同。
- **預期 Red**：小華頁仍可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-35 聊天室接受有效原文

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止合法文字儲存後無法原樣讀回
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 O20 送 {messageText:"<b>將軍</b>"}；小華讀無 body 的 GET。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：POST 200，receipt.message 與 GET 首筆都是 sequenceNumber=1、senderMemberId 為小明、nickname=小明、messageText="<b>將軍</b>"。
- **必須不變**：保存棋步、下一手與最後在線相同。
- **預期 Red**：GET 內容變成「將軍」。
- **需求依據**：FR-012、FR-014、FR-015、SC-005、US3-1、US3-3

#### BE-36 並發訊息有唯一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止多位發訊者取得相同序號
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小明 O21 送「再來」，小華 O22 送「好」；同時送出，等待兩回應後兩人分別 GET。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：兩答 200、分別得到 2、3 且序號各一次；兩個 GET 按 1、2、3 包含三則原文與對應暱稱，每筆與確認收據一致。
- **必須不變**：第 1 筆、棋盤、回合、最後在線相同。
- **預期 Red**：兩個回應都拿到 sequenceNumber=2。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### BE-37 送出訊息重播一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一操作重送新增訊息
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小明帶相同 bearer 和 O20，送兩次原文 "<b>將軍</b>"。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：兩答 200，原 receipt.message 相同；GET 恰好只有原第 1 筆。
- **必須不變**：原第 1 筆及棋局相同。
- **預期 Red**：GET 的訊息數變為 3。
- **需求依據**：FR-016

#### BE-38 同一操作改內容拒絕

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止相同操作 ID 覆寫訊息
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小明帶相同 bearer 和 O20 改送「改字」。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：詞文、訊息序號與棋盤、最後在線相同。
- **預期 Red**：409 但第 1 筆變成「改字」。
- **需求依據**：FR-016

#### BE-39 房外訪客無法讀訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房碼授予房外訪客聊天權限
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小美持有房碼、以自己的 Bearer 對該房送 GET。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對，讀回由小華執行
- **預期輸出**：403 ROOM_FORBIDDEN，房外回應不含該房訊息。
- **必須不變**：小華讀回與原第 1 筆完全一致。
- **預期 Red**：小美收到 200。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-40 房外訪客無法寫訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止房碼授予房外訪客聊天權限
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小美持有房碼、以自己的 Bearer 對該房送 {operationId:O25,messageText:"旁觀"}。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對，讀回由小華執行
- **預期輸出**：403 ROOM_FORBIDDEN，房外回應不含該房訊息。
- **必須不變**：小華讀回與原第 1 筆完全一致。
- **預期 Red**：小美收到 200。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### BE-41 拒絕全空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白進入訊息序列
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華 O25 送兩個空格。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：仍只有原第 1 筆，棋局相同。
- **預期 Red**：回 400 但多一筆空白。
- **需求依據**：FR-013、US3-2

#### BE-42 接受 100 碼位以內訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止字數用 UTF-16 單位判定
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華以新操作 ID 送 1、99、100 個 U+1F600（每個長度分別重建）。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：各組均 200，序號 2，訊息原碼位逐一相同。
- **必須不變**：原第 1 筆及棋局相同。
- **預期 Red**：100 個 U+1F600 得 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013

#### BE-43 拒絕 101 碼位訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長訊息獲確認
- **前置條件**：Fixture「HTTP 一則訊息」
- **輸入**：小華 O25 送 101 個「好」。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：仍只有原第 1 筆，棋局相同。
- **預期 Red**：回 400 但多一筆超長訊息。
- **需求依據**：FR-013、US3-2

#### BE-44 等候和終局仍可聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天室被限制為對局中
- **前置條件**：Fixture「雙席等候」及獨立重建的 Fixture「HTTP 連四終局」
- **輸入**：小華在各房使用 O25 送「好」。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：各答 200；消息清單含小華的第 1 則「好」。
- **必須不變**：等候房沒有棋局；終局仍為原來的連四勝方與七手。
- **預期 Red**：終局房合法訊息遭拒。
- **需求依據**：FR-012、FR-015

#### BE-45 已逾期小明發訊遭拒

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天把過期席的發訊當成續期
- **前置條件**：Fixture「HTTP 期限錯開」；禁止兩頁及其他操作者同步，HTTP 排程可能仍會觸發
- **輸入**：T0+30s 由小明以 O25 送「到期」；首讀完成前不再送任何變更請求。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：403 RECONNECT_EXPIRED，GET 無新增訊息；首讀保存 timeout、勝方小華。
- **必須不變**：棋步、雙席原本最後在線相同。
- **預期 Red**：拒絕後小明的在線時間續至 T0+30s。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-46 在線小華發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止聊天把仍在線對手的發訊當成續期
- **前置條件**：Fixture「HTTP 期限錯開」；禁止兩頁及其他操作者同步，HTTP 排程可能仍會觸發
- **輸入**：T0+30s 由小華以 O25 送「到期」；首讀完成前不再送任何變更請求。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：200，GET 新增小華的「到期」；首讀保存 timeout、勝方小華。
- **必須不變**：棋步、雙席原本最後在線相同。
- **預期 Red**：小華的在線時間被續至 T0+30s。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-47 讀聊天室不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止唯讀訊息查詢成為時間寫入者
- **前置條件**：Fixture「HTTP 一則訊息」；環境「時間」；將業務時鐘停在 T0+1s，沒有其他請求
- **輸入**：小華 GET，無 body。
- **觀測通道**：HTTP 回應；首次以 GET /api/online/rooms/{roomId}/messages 唯讀；另以 savedGame、members 比對
- **預期輸出**：200 且只見原訊息。
- **必須不變**：兩席 lastSeenAt、棋局及結果與首讀前相同。
- **預期 Red**：GET 將小華時間改成 T0+1s。
- **需求依據**：FR-010、FR-012

#### BE-48 服務重啟保留原房成果

- **類型**：TDD Slice
- **介面／seam**：B4、D4、B3／`GET /api/online/rooms/{roomId}/messages`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止確認過的房內歷史在重啟時遺失
- **前置條件**：Fixture「HTTP 連四終局」；小明、小華依序送 O23「好棋」、O24「謝謝」，確認後重啟 HTTP 且保留 MySQL
- **輸入**：小華以原 bearer POST sync、GET messages。
- **觀測通道**：HTTP 回應及唯讀 savedGame
- **預期輸出**：原房、原座位、七手、原勝方仍在；消息為序號 1 小明「好棋」、2 小華「謝謝」。
- **必須不變**：重啟前後確認的資料相同。
- **預期 Red**：棋局存在但消息清單為空。
- **需求依據**：FR-012、FR-015、SC-004、SC-005、US3-1

#### FE-09 三頁驗證聊天與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4、B3／房內聊天及房外限制
- **意圖**：驗證兩位成員與一位訪客能見的訊息及重整順序
- **前置條件**：Fixture「雙頁一手」；環境「雙頁」，加一個獨立的小美情境
- **輸入**：
  1. 小明輸入「<b>將軍</b>」並傳送。
  2. 小華輸入「好棋」並傳送。
  3. 小華用原頁重整。
  4. 小美用自己的 Bearer 與同一 roomId 呼叫 GET /api/online/rooms/{roomId}/messages，再呼叫 POST /api/online/rooms/{roomId}/messages，內容「旁觀」、操作 ID O25。
- **觀測通道**：兩個成員頁的聊天與棋盤；第三方 GET／POST 回應
- **預期輸出**：
  1. 雙頁顯示小明與完整原字串 <b>將軍</b>。
  2. 雙頁依序顯示小明 <b>將軍</b>、小華 好棋。
  3. 重整保留原兩則順序、暱稱、房間、座位與一手棋盤。
  4. 小美沒有讀到該房訊息，寫入遭拒；兩成員仍只看見原兩筆。
- **必須不變**：舊盤、回合及兩席相同。
- **預期 Red**：重整後先顯示「好棋」。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 錯誤文字保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天室驗證
- **意圖**：防止不合規文字送出後遺失草稿
- **前置條件**：Fixture「雙頁一手」；先送小明「好棋」並在小華頁確認
- **輸入**：小華輸入兩個空格並按傳送；另重建後輸入 101 個「好」並按傳送。
- **觀測通道**：聊天輸入、提示、既有清單
- **預期輸出**：兩組顯示「請輸入訊息」及「訊息最多 100 字」各自對應的提示，草稿維持所輸入值。
- **必須不變**：只有小明的「好棋」，棋盤回合相同。
- **預期 Red**：顯示拒絕後草稿被清空。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁對手落子同步 ≤ 2 秒 | TDD Slice | FE-03 | 可用一手在同一單調時鐘直接斷言；沒有樣本比例門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、DB-02、BE-01、BE-03、FE-01 |
| FR-002 | US1 | BE-03、BE-05、BE-25 |
| FR-003 | US1 | BE-06、BE-07、BE-08、FE-01 |
| FR-004 | US1 | BE-09、BE-23、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-09、BE-10、BE-11、BE-12、BE-13、BE-22、BE-15、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、DB-05 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-01 |
| FR-007 | US1 | BE-24、BE-25 |
| FR-008 | US2 | DB-16、BE-26、FE-08 |
| FR-009 | US2 | DB-04、BE-27、BE-28、FE-07 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-07、BE-45、BE-46、BE-47 |
| FR-011 | US2 | DB-06、BE-33、FE-07 |
| FR-012 | US3 | BE-35、BE-36、BE-42、BE-44、BE-45、BE-46、BE-47、BE-48、FE-09 |
| FR-013 | US3 | BE-39、BE-40、BE-41、BE-42、BE-43、FE-09、FE-10 |
| FR-014 | US3 | BE-35、FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-23、DB-04、DB-07、DB-08、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-33、BE-34、BE-35、BE-36、BE-44、BE-48、FE-09 |
| FR-016 | US1、US2、US3 | BE-02、BE-03、BE-04、BE-07、BE-09、BE-14、DB-12、DB-13、DB-14、DB-15、BE-26、BE-29、BE-30、BE-31、BE-32、BE-34、BE-36、BE-37、BE-38、BE-39、BE-40、BE-45、BE-46 |
| FR-017 | US1 | FE-04、FE-05 |
| FR-018 | US1 | FE-06 |
| NFR-001 | US1 | FE-03 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-03 |
| SC-003 | US1 | BE-09 |
| SC-004 | US2、US3 | BE-33、FE-07、BE-48、FE-09 |
| SC-005 | US3 | BE-35、BE-39、BE-40、BE-48、FE-09 |

- FR-002、FR-005、FR-007、FR-016 及 SC-003 的完整拒絕、釋席或重送斷言以後端為主，因畫面不提供惡意值、交易收據及明確競爭時序。FR-017、FR-018、NFR-001 及 SC-002 由畫面組驗證，後端無法觀測本機模式、頁面字體、顏色及對手看到新盤的時間。其餘只出現在單層的情境依該層的公開授權、保存證據或具體畫面行為取證。

## 風險與未涵蓋

- **HTTP 的期限裁定歸因**：`reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java` 在 online profile 每 1000 毫秒呼叫評估。參考環境未證明排程能獨立停用或可觀察實際寫入者。凍結業務時鐘、只停使用者輪詢或在回應後查詢，均不足以排除該排程。BE-29、BE-30、BE-31、BE-32、BE-34沿用實際 HTTP 權限、錯誤回應及最後可見狀態。BE-45、BE-46保留聊天的拒絕／保存、時間與裁定可見斷言；在沒有可獨立啟動的聊天交易、可控排程或可證明寫入者的介面前，無法證明聊天請求本身在回應前提交應有裁定。不要用 GET messages 證明裁定，該路徑只讀訊息。
- **等待狀態與非同步更新**：保存棋步及裁定由 savedGame 證明；它不回 room.status，members 也只回席位及在線時間。等待狀態由當次 sync／評估可觀測回傳或雙頁驗收證明。排程自啟動的唯一歸因、及真實 HTTP 在排程前提交暫離房間狀態，缺少排程控制及房間狀態唯讀邊界。DB-07直接驗證可控制的 Store 時鐘及提交，涵蓋定時處理的業務效果。
- **離席後本人最後在線**：members 只讀有效席。成功離席後只可由公開查詢驗證仍在席者時間、原棋步和裁定。缺少原離席者的唯讀在線紀錄，不能證明本人最後在線未被改寫。
- **不完整實作與命令**：目前只有參考摘錄及規劃，未執行容器、HTTP、瀏覽器或延遲案例。參考 package.json 只有 dev、build；規劃中的 test、test:e2e 待建。Store 宣告可用作測試目標，完整實作及 Clock 接線仍待驗證。人機測試覆蓋模式交互及基本回合，缺少既有策略細節與可執行版以比對完整策略。
- **失敗注入、競合與計時**：資料來源沒有證明可公開地卡在交易中間或控制鎖取得順序。並發案例可以驗證上限、唯一鍵及收據一致；任一跨房收據鍵失敗的實際回滾順序、落子與認輸同時競逐的確切先後，以及定時交易失敗後由何次嘗試完成，均未證明。NFR 只量本機前景雙頁，沒有外網或背景頁面的要求。
