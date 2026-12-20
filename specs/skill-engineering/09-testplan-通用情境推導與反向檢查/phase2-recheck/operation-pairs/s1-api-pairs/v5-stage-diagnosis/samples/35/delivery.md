# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`spec.md`、`plan.md` 系統介面、`techstack.md`、`research.md` §1–4、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單。spec 的 Out of Scope 排除這些能力；原頁面原身分復原屬本計畫。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 提供房間、棋局與已確認棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從 US1 的原席棋局推進時間並重啟。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 與 US1 已確認棋步並行，沿用 US2 的期限資料及同資料庫重啟。 |

- US2 需要已確認棋步。US3 同時需要已確認棋步、期限資料與同一資料庫重啟。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1/O5、§4 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4/5 | US1、US2 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4/5 | US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4/5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom；data/data-model.dbml D3 | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages | US2、US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1，rooms/members/receipts | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2，games/moves | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3，presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4，messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | 直接 Store 真 MySQL、HTTP + 真 MySQL；JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 雙頁連真服務與 MySQL | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| Store.createRoom/registerRoom/joinRoom/addMember/ready/members | D1 | US1、US2 | 准入、唯一席、席位資料 | 實際 HTTP Bearer 接線 |
| Store.createGame/addMove/play/moves/savedGame | D2 | US1、US2 | 落子交易與首讀結果 | UI、HTTP、手動 addMove 不代表已執行行棋授權 |
| Store.sync/leave/assessRooms/members/savedGame | D3、B3 | US2 | 在隔離服務下原身分與期限可歸因 | 排程接線、HTTP 映射 |
| POST /api/online/rooms；POST /api/online/rooms/join；POST /api/online/rooms/{roomId}/ready | B1 | US1 | 准入、準備、收據、介面授權 | 頁面與精確競爭先後 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 行棋、錯誤與終局的 HTTP 行為 | 排程重疊時首寫來源 |
| POST /api/online/rooms/{roomId}/sync；POST /api/online/rooms/{roomId}/leave | B3 | US1、US2 | 身分、暫離、離開、續局和重啟 | sync 會寫入；不能當作一般唯讀 |
| POST /api/online/rooms/{roomId}/messages；GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 授權、持久排序、結果回應 | GET 僅有訊息；HTTP 和排程共存時無法證明首次裁定者 |
| 兩獨立頁的模式、棋盤、續局、聊天 | F1、F2、F3、F4 | US1、US2、US3 | 按鈕、實際同步與房外顯示 | 交易先後、資料列寫入來源 |

- Store 與領域宣告依 `research.md` §3 及所引用的 reference 檔案；MySQL 隔離、時鐘與先手依 §4。HTTP 契約待實作後可用；F1–F4 待正式頁面及接線後可用。Store 命令及唯讀觀察依各 DB 案例交付後可用。D4 現有公開能力由 B4 的 HTTP 觀測。

### 受干擾情境的公開邊界比較

依 `specs/001-connect-four-online/research.md` §2–4、`specs/001-connect-four-online/contracts/openapi.yaml` info.description 與各操作、`specs/001-connect-four-online/data/data-model.dbml` D1–D4。下表的時間均以「時間」段計算。A 是小明，B 是小華。隔離案例保留相同原會員、棋局及交易資料源。HTTP 保留路由、真實 Bearer、輸入與回應契約的保護。已提供的技術證據能安排直接 Store 的單一寫入者。若參考命令的實際交易能力不同，須以整合案例留下的限制為準。

| 情境與案例 | 同一效果、角色與順序 | 選用與可使斷言失敗的情境 |
| --- | --- | --- |
| 自動評估 A 到期且 B 在線，DB-04 | A t0、B t26，t30 後不送任何玩家操作。HTTP 及 Service 的 sync/play/leave 需要玩家，會改變因果。領域 evaluate 只算結果。排程可呼叫評估，但其執行順序未證實。 | 使用 Store.assessRooms 公開交易，唯讀 savedGame 立即檢查 timeout、B 勝。若定時工作未保存，首讀仍為 in_progress。這只證明評估交易，線上定時接線另見風險。 |
| 自動評估等待至第二期限，DB-05 | A t0、B t20，在 t30 不裁定、t50 雙到期。sync 可以影響資格，leave 可以認輸，moves/chat 帶發起者，皆不能等價模擬沒有任何請求。 | 在兩個時點分別呼叫 assessRooms，分別以 savedGame 首讀。提早裁定使 t30 斷言失敗，漏掉第二期限使 t50 斷言失敗。 |
| 原身分 sync：A，B t26，DB-06／BE-31 | A 滿 30 秒，只可讀，B 在線勝。HTTP/Service/Store sync 是同一目標的公開候選；只有 Store 建構及獨立資料源已有證據。assessRooms 可先寫同結果但不能驗 A 的資格；evaluate/checkIn 沒有授權及提交。 | Store.sync 在 t30 交易後以 savedGame、members 首讀；漏保存使首讀 in_progress，誤續期使 A 時間變 t30。BE-31 保留真 Bearer 與快照。 |
| 原身分 sync：A，B t20，DB-07／BE-32 | A 滿 30 秒、B 暫離，必須等待。assessRooms 可以寫等待，但不驗 A；B 的 sync 會直接改為 B 勝。領域與唯讀查詢不能執行同一交易。 | 隔離 Store.sync 同時看交易回傳 paused、首讀棋局仍 in_progress 及兩席舊時間。若只能看 savedGame，漏標 paused 仍可能通過。HTTP 另驗 paused 和 A 無操作資格。 |
| 原身分 sync：A，B t0，DB-08／BE-33 | 同時雙到期。assessRooms 或任一席後續 sync 都可補寫 void。領域計算沒有交易。 | 隔離 A 的 Store.sync，首次 savedGame 為 void 且無勝方，members 仍 t0/t0。漏保存即失敗。 |
| 原身分 sync：B，B t20，DB-09／BE-34 | A 到期、B 未到期但暫離，只有 B 原身分 sync 可更新 B 在線並取勝。A sync、assessRooms 不會令 B 在線；checkIn 可算但無授權或資料提交。 | 隔離 B 的 Store.sync，首讀必須同時見 timeout/B 勝及 B=t30、A=t0。只更新時鐘或只寫裁定均會失敗。 |
| 原身分 sync：A 剛未到期或剛超過，DB-20／BE-45／BE-46 | B t26。t29.999 A 可更新及原位復盤；t30.001 A 只能讀裁定。另一席同步、評估不能替 A 續期。領域 checkIn 無原憑證及保存。重啟必須經 HTTP 啟動／接線。 | DB-20 直接 Store 首讀 A=t29.999；BE-45 在 HTTP 首讀 A=t0，防錯誤延長。BE-46 同庫重啟，先核對舊時間再讓 A 同步，避免回應透過重設時間碰巧成功。 |
| moves：A，B t26，DB-10／BE-35 | 盤 [1,2]，合法第 3 手角色 A，但 A 到期且 B 在線。替換 B 先被輪次擋住。assessRooms 或 sync 可同判 timeout，但未執行這次拒絕。 | 隔離 Store.play，首讀 timeout／B 勝且棋步不增、在線不刷新。HTTP 檢查 403 RECONNECT_EXPIRED。 |
| moves：B，B t26，DB-11／BE-36 | 盤 [1]，應輪 B、B 有效但對局先終局。A 由資格擋；OnlineRoom.play 無保存及原憑證；addMove 直接寫資料繞過資格。assessRooms 可補寫。 | 隔離 B 的 Store.play，首讀應為 timeout／B 勝、原盤原時間；HTTP 檢查 409 GAME_FINISHED。 |
| moves：A，B t20，DB-12／BE-37 | 盤 [1,2]，A 為當前席但到期，B 暫離。B sync 會改成 timeout，assessRooms 可令房維持暫停。Service 建構、接線與隔離未證實。 | 直接 Store.play 首讀保護原棋步、兩席時間和無終局。HTTP 拒絕 403。缺少不改寫的房狀態觀測，首讀 in_progress 無法證明本次有保存 paused。 |
| moves：B，B t20，DB-13／BE-38 | 盤 [1]，B 為當前席且未到期，仍暫離。B sync 會取代這次落子並取勝，assessRooms 可先寫 paused。OnlineRoom.play 跳過保存。 | 直接 Store.play 驗未增步、未續期、未終局。HTTP 驗 409 GAME_PAUSED。只讀代表範圍與 DB-12 相同。 |
| moves：A，B t0，DB-14／BE-39 | 盤 [1,2]，A 原輪次，雙到期。其他請求或 assessRooms 可先寫 void；addMove 不檢核資格。 | 隔離 Store.play，首讀應見 void、無勝方、無新步；漏保存即 in_progress。HTTP 保留 403。 |
| moves：B 於 4.999、5、5.001 秒，DB-21／BE-28–30 | 盤 [1]，A t0、B t4 且輪 B。排程在 5 秒後可以先保存等待；B 同步也能更新資格。OnlineRoom.play/evaluate 分離且無同一保存交易；addMove 不能驗暫停。 | 新增一個以三組時間執行的 Store.play 案。讀原棋步、時間及有無新增第 2 手，阻止定時工作替落子檢查掩蓋錯誤。三個 HTTP 案保留狀態碼。 |
| leave：A，B t26，DB-15／BE-40 | A 到期不能離房，B 在線，仍須 timeout。assessRooms 或 sync 能同判但不檢查離房，OnlineRoom.resign 無授權及提交。 | 隔離 Store.leave；首讀 timeout／B 勝而原兩席留存。HTTP 保留 403。 |
| leave：B，B t26，DB-16／BE-41 | B 有資格離開，但先因 A 到期成為勝方；如果先離開判認輸會錯給 A。assessRooms 可能先寫 timeout，掩蓋 leave 先後錯誤，sync 不釋出席。 | 隔離 Store.leave；首讀 timeout／B 勝且 B 席已釋出。HTTP 保留 200 及首讀席位。 |
| leave：A，B t20，DB-17／BE-42 | A 到期且 B 暫離，原兩席須維持等待。assessRooms 可替代評估但不證明拒絕離房；同步可改變 B 期限。 | 首讀保護棋局無終局、原兩席、原時間，HTTP 保留 403。沒有唯讀房狀態來源，以 paused 保存歸因為未涵蓋。 |
| leave：B，B t20，DB-18／BE-43 | B 未到期但暫離，具資格 leave；等候尚未裁出逾時勝方，因此 B 認輸、A 勝。B sync 會當成返回使 B 勝，assessRooms 只會等待。 | Store.leave 隔離後首讀 resignation／A 勝且 B 席釋出。若把 leave 當成同步，勝方或時間檢查失敗。 |
| leave：A，B t0，DB-19／BE-44 | A 到期、雙到期，void。assessRooms 可以先保持同一結果，OnlineRoom.finish 可計入記憶體但無授權、交易及席位效果。 | Store.leave 隔離後先讀 void、無勝方且保留兩席。HTTP 檢查 403。 |
| chat：A，B t26，BE-58 | A 到期拒絕，B 在線獲勝。只保留 POST 原 Bearer；GET 不寫且不能送訊。Store/Service 沒有已知送訊交易，assessRooms/sync 會把終局補成 timeout 但不驗拒絕與訊息。 | 先看 POST 拒絕，savedGame/moves/members 首讀及 B 的 GET。排程若補寫 timeout 仍可能通過。該案不能證明送訊本身提交裁定。 |
| chat：B，B t26，BE-59 | B 仍有效，送訊成功，同房 A 到期，B 在線勝。assessRooms 可補寫 timeout 但不能新增訊息；B sync 會改期限，GET 只讀。 | 核對回應收據、B GET 一筆、沒刷新時間、首讀 timeout。漏送訊或把聊天當同步會失敗；終局歸因受排程限制。 |
| chat：A，B t20，BE-60 | A 到期拒絕，B 仍可返回但暫離；B sync 會使 B 勝；GET 是唯一已知不改寫訊息的公開入口。 | POST 403、B GET 仍空、首讀無終局及原時間。只能辨識錯誤寫訊、刷新時間與過早終局，不能辨識漏保存等待。 |
| chat：B，B t20，BE-61 | B 未到期，可以送訊，但 B 不能藉發訊被當作已返回。assessRooms 可補寫 paused，B sync 會使 B 勝。 | B POST 200、無終局、GET 一則、B 仍 t20。把發訊視為續期會使時間或裁定斷言失敗。 |
| chat：A，B t0，BE-62 | A 到期且兩席都到期。GET 不能執行送訊；Store 無已確認訊息讀寫。排程或同步可先寫 void。 | POST 403 且不含訊息收據，首讀 void、原棋步及仍存在的原席。雙到期 GET 資格與單一寫入者限制見風險。 |
| 舊回應可能被下一次輪詢蓋過，FE-02 | 同一房，先取得 0 手回應，後收到 1 手，再釋放 0 手。HTTP 可供輸入；服務或 Store 不能觀測畫面。 | 控制公開網路回應次序，攔住後續同步，舊回應處理後立刻讀畫面。若有畫面回到 0 手，此時沒有新回應可以恢復。 |
| 離房後再補位，BE-10／BE-11 | 補位與同步可能修正準備狀態；關房後重新加入是房碼是否失效的公開驗證。直接 Store 的唯讀 members 能在補位前查有效席與準備。 | 保留第一次離房後先讀 members，再用新身分補位。若漏清準備，首讀失敗；最後離開漏關房，舊碼加入失敗斷言會紅。 |
| 操作重送與競爭，DB-02、BE-02／04／09／24／27／56／57 | 後續查詢可能重新計算房間，重送回應也可能掩蓋第一次不正確的提交；直接 Store 准入不證明 HTTP、手動 addMove 不驗收據，GET 只讀訊息。 | 兩次併發回應逐一核對並在第三次重送前首讀已提交結果。准入只添一席，同手只添一步，訊息只添一筆；原收據與同識別不同輸入不變。首讀或收據可揭露錯誤，取得鎖的先後另見風險。 |
| 終局及錯誤落子，BE-13–23、BE-26／27、BE-40–44、FE-01／08 | sync 或評估可能補裁定。但固定 t0 的連四、和局、認輸無其他到期寫入者；合法競合另由上述離房案例處理。OnlineRoom 公開計算不證明保存。 | 保留 HTTP 命令及首次 savedGame、moves，先讀後續同步之前的已提交狀態。多一手、錯誤終局優先順序、勝方被改，已由既有首讀與原值斷言抓到。 |
| 一般讀寫與重新啟動，BE-01／03／05–08／12／25／46–55、FE-01／03–07／09–12 | 固定時鐘、獨立房、兩頁及保持同一資料源。POST sync 可以更新時間，不可替代獨立唯讀。GET messages 是訊息首讀；渲染不提示資料寫入身分。 | 各案例保留已指定的公開操作。錯誤席、盤、手數、回合、訊息順序、房外洩露、空白／上限和畫面純文字，分別使對應 HTTP/首讀/DOM 斷言失敗。同機、人機、畫面配色及 2 秒僅用原本 UI 邊界。 |

## 測試資料與環境

### 環境

- **資料庫**：空的 MySQL 8.4 Testcontainers `connect_four_test`，各案例使用隔離資料庫和新房，先套用 Flyway。服務重啟保留本案同資料庫，跨案例重新建立空資料庫。來源 `techstack.md`、`research.md` §3/4。
- **時間**：t0 = 2026-12-13T00:00:00Z。tN 為 t0 加 N 秒，保存以 UTC 微秒觀測。除了明示移時，業務時鐘維持 t0。隔離 Store 案例持有同一測試資料源，關閉 HTTP context 並停止頁面請求才推進時間，保證當時無 online 排程；只有指定同步或評估可以寫入。HTTP 使用相同業務時鐘，透過真請求檢查接線；該 context 啟動時可能有排程。來源 `research.md` §3/4。
- **先手**：除兩個抽籤資料組外，固定小明是先手；角色比對引用實際分配的棋色與會員 ID。來源 `research.md` §4。
- **瀏覽器**：Playwright Chromium 獨立 BrowserContext，甲頁小明、乙頁小華、第三頁小美，原頁重整保留同一 context 與分頁；雙頁使用隔離埠 8194/5194，開發埠 8193/5193。JUnit 的測試環境可用後端所配置的隔離埠。來源 `research.md` §2/4。
- **本機同步**：兩頁前景、連線，無額外延遲。以同一單調時鐘記錄落子成功及對方頁首次同時可見新棋步與回合，一次操作即可斷言門檻，不需要以多次量測的統計比例代替。
- **識別**：HTTP 各人使用自身分頁 Bearer 憑證，房間 `{roomId}`、`{code}`、`{gameId}` 取自成功回應。Store 時限案例 R/G 由該次准入與開局回應取得，A/B 為小明/小華原會員 ID，甲乙雜湊是各自同一憑證摘要。存放庫直接建房用固定測試 UUID R/A/B/G = 00000000-0000-4000-8000-000000000001 至末位 4。C 末位 5。J1/J2 分別是末三位 092/093 的操作 UUID。每次命令摘要對應具體輸入，重播沿用原摘要。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 存放庫等候房 | R/K7M4PX；小明 A | 使用 DB-01 具體 `createRoom` 操作。 | US1 DB-01 之後 |
| 存放庫雙席 | 小明 A、小華 B | 存放庫等候房，單獨送出 DB-02 的小華 joinRoom。 | US1 DB-02 之後 |
| HTTP 等候房 | 小明一席 | 環境資料庫，小明 送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`。 | US1 BE-01 之後 |
| HTTP 雙席等候 | 小明、小華原席 | HTTP 等候房後 小華 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`。 | US1 BE-03 之後 |
| HTTP 小明已準備 | 小明 ready=true，小華尚未 | HTTP 雙席等候後 小明 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}`。 | US1 BE-07 之後 |
| HTTP 空盤 | 小明先手，第 1 手 | HTTP 小明已準備後 小華 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`。 | US1 BE-08 之後 |
| HTTP 一手 | 第 1 欄底一顆，小華下一手 | HTTP 空盤後 小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000121","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`。 | US1 BE-12 之後 |
| HTTP 小明直連四 | 7 手、connect_four、小明勝 | HTTP 空盤，以各手的唯一操作識別，由小明起交替送第 1 至 7 手欄序 [1,2,1,2,1,2,1]。 | US1 BE-17 之後 |
| 雙頁新局 | 同房空棋盤，小明先手 | 以獨立兩頁執行 FE-01 第 1–3 步。 | US1 FE-01 之後 |
| 隔離時限棋局 | 原會員、已確認棋步、t0 開局 | HTTP 空盤後於 t0 按案例放 1 或 2 手（欄 1、再欄 2）。在各案指定 t4/t20/t26 只讓小華同步；雙 t0 不需再次同步。保留同一資料源。關閉 HTTP 並確認所有請求和排程都已停止，再移至目標時間。先用獨立 Store 公開唯讀讀取原棋局、原棋步及在線時間，確認初始前提，再執行目標操作。 | US1 BE-25 之後 |
| HTTP 時限棋局 | 同隔離時限棋局的前提，保留或重啟 HTTP | HTTP 空盤後於 t0 放案例指定棋步。指定 t20/t26 只讓小華同步，後續精確推移業務時鐘並不發頁面同步。 | US1 BE-25 之後 |
| HTTP 兩則訊息 | 小明 1「你好」、小華 2「下一手」 | HTTP 一手後 小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"你好"}`；小華 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000402","messageText":"下一手"}`。 | US3 BE-48 之後 |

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

- 「等於／相同／維持」逐值比對；清單標示「依序」時逐項比對順序；「恰好」檢查集合內容與筆數；「同房」比對 room.id 與房碼；「首讀」是目標操作返回後第一個不改寫所保護資料的讀取；「空」代表 null、空列表或空盤中表明的形式；「可用」指可聚焦或可觸發的操作控制；≤ 含等於。

### US1 與朋友從建房玩到終局

#### DB-01 新房保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.createRoom、members
- **意圖**：防止建房遺漏房主席位
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：以測試房間 R、房碼 K7M4PX、會員 A、小明、甲雜湊與 t0 呼叫 `createRoom`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：`members(R)` 恰好是小明 A 一席，ready=false，lastSeenAt=t0。
- **必須不變**：無，空資料庫沒有既存房間。
- **預期 Red**：建房後 `members(R)` 為空。
- **需求依據**：FR-001、FR-015

#### DB-02 唯一空席在准入競爭中只分配一次

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止兩個競爭方同時分到唯一空席
- **前置條件**：Fixture「存放庫等候房」
- **輸入**：小華 B、小美 C 以各自雜湊及不同操作 ID J1/J2 並發呼叫 `joinRoom(K7M4PX, memberId, nickname, tokenHash, operationId, requestHash, t0)`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：恰有一個准入成功，`members(R)` 恰好 2 席，新增 ID 對應成功者。
- **必須不變**：小明席位 A 保留。
- **預期 Red**：兩次都准入成功。
- **需求依據**：FR-002、FR-016

#### DB-03 讀回已提交棋步

- **類型**：TDD Slice
- **介面／seam**：D2／Store.createGame、addMove、moves、savedGame
- **意圖**：防止棋步寫入後讀回遺漏
- **前置條件**：Fixture「存放庫雙席」
- **輸入**：`createGame(R,G,A,t0)`，依序 `addMove(G,1,1)`、`addMove(G,2,1)`。
- **觀測通道**：回傳及獨立連線的首次唯讀結果
- **預期輸出**：`savedGame(R)` 的 G 先手 A、in_progress、勝方空；`moves(G)` 恰好是第 1、2 手第 1 欄且依序。
- **必須不變**：原雙席及分配顏色維持。
- **預期 Red**：`moves(G)` 只有第 2 手。
- **需求依據**：FR-015

#### BE-01 建房可取得房碼

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止建房回傳無法邀請的房間
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：小明 送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，room.id、room.code 與小明會員 ID 有值，status=waiting，只有小明一席。
- **必須不變**：無，空資料庫沒有既存房間。
- **預期 Red**：201 但 room.code 為空。
- **需求依據**：FR-001、US1-1

#### BE-02 重送建房回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／create
- **意圖**：防止相同建房操作產生兩間房
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明 送出 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000101","nickname":"小明"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，原 room.id、code、youMemberId 與 receipt。
- **必須不變**：原小明席位保留。
- **預期 Red**：第二次回應的新房 ID 不同。
- **需求依據**：FR-016

#### BE-03 房碼准入空席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止房碼把新訪客配往別房
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小華 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，同一 room.id 與 code，小明、小華為不同 ID、不同顏色。
- **必須不變**：小明 ID 及席位保留。
- **預期 Red**：201 但 room.id 不同。
- **需求依據**：FR-001、US1-1

#### BE-04 重送加入回原席

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止加入操作重播分配新席
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小華 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000102","code":"{code}","nickname":"小華"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：201，原加入 receipt 與 youMemberId 不變。
- **必須不變**：members 仍恰好小明、小華兩席。
- **預期 Red**：重送變成 ROOM_FULL。
- **需求依據**：FR-016

#### BE-05 第三人不能入滿房

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止滿房出現第三席
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小美 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000105","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：409，code=ROOM_FULL。
- **必須不變**：Store.members 仍恰好原兩席。
- **預期 Red**：201 或可讀到第三個席位。
- **需求依據**：FR-002、US1-2

#### BE-06 未知房碼不能加入

- **類型**：TDD Slice
- **介面／seam**：B1／join
- **意圖**：防止不存在的房碼使訪客入房
- **前置條件**：環境「資料庫」、「時間」
- **輸入**：小美 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000106","code":"MISS66","nickname":"小美"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：404，code=ROOM_NOT_FOUND。
- **必須不變**：無，原本沒有房間。
- **預期 Red**：201 並傳回 room。
- **需求依據**：FR-002、US1-2

#### BE-07 準備屬於單一席位

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止只有一人準備就開局
- **前置條件**：Fixture「HTTP 雙席等候」
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：200，status=waiting，game=null，只有小明 ready=true。
- **必須不變**：原兩席保留。
- **預期 Red**：room.game 有值。
- **需求依據**：FR-003、US1-3

#### BE-08 雙方準備開一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止第二位準備未建立一致空盤
- **前置條件**：Fixture「HTTP 小明已準備」；環境「先手」，分別固定小明、小華獨立執行。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：200，status=playing，棋盤 6 列各 7 空格，moveCount=0、turnNumber=1；firstMemberId 與 currentMemberId 為此列指定席。
- **必須不變**：原雙席保留。
- **預期 Red**：先手忽略指定結果或初始棋盤不空。
- **需求依據**：FR-003、US1-3

#### BE-09 相同準備不多開一局

- **類型**：TDD Slice
- **介面／seam**：B1／ready
- **意圖**：防止同時或重播準備更換唯一棋局
- **前置條件**：Fixture「HTTP 雙席等候」；先手固定小明。
- **輸入**：併發 小明 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000103"}` 與 小華 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000104"}`；兩回應完成後先唯讀 savedGame，再重送上述小華請求，再以新 ID 小明 送出 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000109"}`。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：兩次初始準備均 200；併發結束後首讀保存一局，先手小明、棋步空。兩次後續準備回應所見 game.id 都等於首讀棋局，且重播收據與小華原收據相同。
- **必須不變**：雙席仍是原兩位。
- **預期 Red**：併發結束後首讀沒有棋局，或後續任一回應取得不同 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-10 等候時離開清除準備

- **類型**：TDD Slice
- **介面／seam**：B3／leave、join
- **意圖**：防止補位時沿用前一席組合的準備
- **前置條件**：Fixture「HTTP 小明已準備」
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000111"}`，首讀成員後 小美 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000112","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：離開 200；首讀只見小明 ready=false；補位 201，兩席小明與小美皆未準備。
- **必須不變**：小明 ID、顏色及房碼保留。
- **預期 Red**：補位前小明仍 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-11 最後離開關閉房碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leave、join
- **意圖**：防止已關閉的空房被同房碼再次加入
- **前置條件**：Fixture「HTTP 等候房」
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000113"}`；首次讀完後 小美 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000114","code":"{code}","nickname":"小美"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`members(roomId)`
- **預期輸出**：離開 200，首讀無有效會員；以舊碼加入 404 ROOM_NOT_FOUND。
- **必須不變**：離開前無棋局，之後仍無局。
- **預期 Red**：退出後舊碼可加入。
- **需求依據**：FR-007、FR-002、US1-7

#### BE-12 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止合法落子落錯重力格
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000121","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`，其後 小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000122","gameId":"{gameId}","turnNumber":2,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：依序 200；紅／黃按原席顏色分別出現在第 1 欄底列及其上一列；moveCount 依序 1、2，currentMemberId 依序小華、小明。
- **必須不變**：game.id、firstMemberId 與原桌兩席相同。
- **預期 Red**：第二子未堆在第一子上方。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-13 錯玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止非當前玩家有棋步
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000127","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=WRONG_TURN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-14 過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止舊手數寫入新局面
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000127","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=STALE_TURN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-15 越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止越界欄成為棋步
- **前置條件**：Fixture「HTTP 空盤」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000134","gameId":"{gameId}","turnNumber":1,"columnNumber":8}`；另在乾淨空盤以第 0 欄重做。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=INVALID_COLUMN；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-16 已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止第七顆棋寫進同一欄
- **前置條件**：Fixture「HTTP 空盤」。兩人依先後落 6 手，欄序 [3,3,3,3,3,3]。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000129","gameId":"{gameId}","turnNumber":7,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=COLUMN_FULL；首次保存讀取未新增棋步。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：觀測到新棋步，或錯誤 code 不符。
- **需求依據**：FR-005、US1-5

#### BE-17 直連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 6 手，欄序 [1,2,1,2,1,2]，全程時間 t0。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000207","gameId":"{gameId}","turnNumber":7,"columnNumber":1}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=7，第 1 欄自底第 1–4 列；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-18 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 6 手，欄序 [1,7,2,7,3,6]，全程時間 t0。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000207","gameId":"{gameId}","turnNumber":7,"columnNumber":4}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=7，底列第 1–4 欄；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-19 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 17 手，欄序 [5,5,3,5,7,5,1,2,6,4,3,6,7,6,4,7,1]，全程時間 t0。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000218","gameId":"{gameId}","turnNumber":18,"columnNumber":7}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=18，最後一子連成一條右上斜線；result=connect_four、winnerMemberId=小華 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-20 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 14 手，欄序 [5,2,6,4,7,3,5,4,5,7,4,2,4,7]，全程時間 t0。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000215","gameId":"{gameId}","turnNumber":15,"columnNumber":6}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=15，最後一子連成一條右下斜線；result=connect_four、winnerMemberId=小明 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 41 手，欄序 [2,1,5,6,5,7,3,6,3,3,5,6,1,1,7,4,2,4,4,4,4,2,6,7,3,1,2,7,4,2,3,7,3,2,1,6,7,1,6,5,5]，全程時間 t0。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000242","gameId":"{gameId}","turnNumber":42,"columnNumber":5}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=42，滿盤 42 顆；result=draw、winnerMemberId=null；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-22 滿盤仍優先連四

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止最後一手產生錯誤的棋局結果
- **前置條件**：Fixture「HTTP 空盤」；從小明起依序交替送出 41 手，欄序 [5,4,3,1,5,7,7,7,2,5,2,3,7,6,5,7,2,6,3,7,3,5,4,4,1,5,3,3,1,2,6,6,1,1,4,2,1,4,6,2,6]，全程時間 t0。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000242","gameId":"{gameId}","turnNumber":42,"columnNumber":4}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，room.status=finished，moveCount=42，滿盤 42 顆且最後一子完成連四；result=connect_four、winnerMemberId=小華 原 ID；終局下一手及當前玩家為 null；首讀存檔結果同回應。
- **必須不變**：既有棋步仍保留原欄序與落點。
- **預期 Red**：最後一手的回應或保存裁定仍為 in_progress 或錯判結果。
- **需求依據**：FR-006、US1-6

#### BE-23 終局棋步拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止終局後改寫棋盤與勝方
- **前置條件**：Fixture「HTTP 小明直連四」
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000229","gameId":"{gameId}","turnNumber":8,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_FINISHED。
- **必須不變**：相同房間、棋局、棋步欄序、手數與結果；兩席最後在線仍為輸入前值
- **預期 Red**：保存變成八手或終局改判。
- **需求依據**：FR-005、FR-016、US1-5

#### BE-24 同一手併發重送只提交一次

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止同一操作增加第二顆棋
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：同時兩次 小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000230","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`；再以原 ID 重送一次。
- **觀測通道**：兩次併發各自 HTTP 回應；在第三次重送之前，以 members/moves/savedGame 唯讀首查；第三次回應後以相同唯讀方法再次查詢。
- **預期輸出**：三次 200 且 receipt 等於原收據；首讀只有一手第 1 欄，成功回應 moveCount=1、下一手小華。
- **必須不變**：原棋局、先手、席位保留。
- **預期 Red**：保存出現第二手或重送取得不同收據。
- **需求依據**：FR-016、SC-003

#### BE-25 雙席取得同一手棋

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止兩位原玩家讀到分歧棋盤
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body），小華 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：HTTP 狀態、回應欄位
- **預期輸出**：雙方 200；同房同 game.id、棋盤、moveCount=1、小華下一手；各自 youMemberId 符合其原 ID。
- **必須不變**：已保存一手及原席。
- **預期 Red**：一頁 moveCount=0 或各自 turnNumber 不同。
- **需求依據**：FR-004、US1-4

#### FE-01 兩頁同房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上房間及棋盤
- **意圖**：防止獨立頁面無法共同完成一局
- **前置條件**：環境「瀏覽器」、「先手」固定小明。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱「小明」，按「建立房間」。
  2. 小華獨立頁輸入暱稱「小華」及小明畫面房碼，按「加入房間」。
  3. 小明按「準備」，小華按「準備」。
  4. 自小明起兩頁輪流點欄 [1,2,1,2,1,2,1]；每手看到上一手確認再點。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：
  1. 看到系統房碼、小明第一席及「等待朋友加入」。
  2. 兩頁看到相同房碼，兩個不同席位。
  3. 兩頁同一空盤、0 手，小明可落子、小華等待。
  4. 每一手後兩頁手數和棋子一致、只允許下一位；第七手兩頁看到「小明獲勝」及相同棋盤，兩端各欄均不可用。
- **必須不變**：本流程開始後房碼與原席位維持。
- **預期 Red**：第七手後任一頁無勝方、不同勝方或仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊快照延遲不回復棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤同步
- **意圖**：防止晚到舊版本覆寫新棋步
- **前置條件**：Fixture「雙頁新局」；小明頁已顯示空盤及自己的回合，擱置小明頁新的 0 手同步回應。
- **輸入**：小明在自己的頁面點第 1 欄並收行棋確認，看到 1 手後先攔住所有後續同步回應，再釋放擱置的 0 手回應到小明頁面。
- **觀測通道**：公開 HTTP 回應的同房 revision 與送達順序。以行棋回應確認新版本，舊同步回應送達且其他同步仍擱置期間讀取小明頁面。
- **預期輸出**：在舊回應已到達後，小明仍看到第 1 欄底棋、1 手和「等待對手落子」。
- **必須不變**：第 1 欄棋子、當前玩家及手數維持釋放前值。
- **預期 Red**：釋放後畫面回到 0 手。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人仍可輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人模式失去本機輪替
- **前置條件**：環境「瀏覽器」。
- **輸入**：按「同機雙人」，依序點第 1、2 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：棋盤第 1、2 欄底各一顆，交替紅黃。
- **必須不變**：無，開始前沒有棋局。
- **預期 Red**：棋盤只出現一顆棋或兩顆同色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰仍可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止玩家走棋後電腦沒有回應
- **前置條件**：環境「瀏覽器」。
- **輸入**：按「人機對戰」，玩家點第 4 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：玩家第 4 欄落棋；電腦走棋期間停止輸入，完成後看到一顆電腦棋。
- **必須不變**：已落下的玩家棋保留。
- **預期 Red**：只顯示玩家一手，沒有電腦棋。
- **需求依據**：FR-017、US1-8

#### FE-05 正確顯示線上桌遊配色

- **類型**：TDD Slice
- **介面／seam**：F1、F2／棋盤
- **意圖**：防止線上棋色與畫面混淆
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明點第 1 欄，小華點第 2 欄。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：可見背景 #0B1630、紅棋 #F76472、黃棋 #FFD15C；字體順序以 system-ui 開頭並含 sans-serif；可讀出座位文字。
- **必須不變**：既有背景與字體從空盤到落子相同。
- **預期 Red**：兩棋色相同或背景改為非指定顏色。
- **需求依據**：FR-018、US1-8

#### FE-06 對手在兩秒內看到已確認的一手

- **類型**：TDD Slice
- **介面／seam**：F2、B3／雙頁同步
- **意圖**：防止已確認棋步延遲超過兩秒
- **前置條件**：Fixture「雙頁新局」；環境「本機同步」。
- **輸入**：小明點第 1 欄一次。記成功落子回應與小華首次同時可見棋步及新回合的時間。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：從小明成功回應起至小華看到第 1 欄底棋、手數 1 及「輪到你了」，耗時 ≤ 2 秒。
- **必須不變**：同一房碼及棋局。
- **預期 Red**：小華在兩秒後才看到兩項結果。
- **需求依據**：NFR-001、SC-002


### US2 離線後在期限內續局

#### DB-04 定時評估獨立保存逾時

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止沒有玩家請求時漏寫逾時
- **前置條件**：Fixture「隔離時限棋局」；棋步 [1]，小華 t26 同步，關閉 HTTP 與頁面後移至 t30。
- **輸入**：直接呼叫 `OnlineRoomStore.assessRooms(時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：首次 savedGame result=timeout，winner=小華；未以同步補寫。
- **必須不變**：棋步 [1]，最後在線仍為小明 t0、小華 t26。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-05 無請求下第二個期限到達作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.assessRooms
- **意圖**：防止兩席均到期仍等待
- **前置條件**：Fixture「隔離時限棋局」；棋步 [1]，小華 t20 同步，關閉 HTTP 與頁面。令時鐘 t30。
- **輸入**：先 `assessRooms(時鐘 t30)` 並唯讀，再 `assessRooms(時鐘 t50)` 並唯讀。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：t30 savedGame=in_progress 無勝方，t50 savedGame=void 無勝方。
- **必須不變**：[1] 與小明 t0、小華 t20 維持。
- **預期 Red**：t50 仍為 in_progress。
- **需求依據**：FR-010、US2-4

#### DB-06 sync｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-07 sync｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：Store.sync 回傳的 Room.status=paused，會員仍是小明原席；savedGame 的 result=in_progress、winner=null。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：Store.sync 回傳 playing，或首讀顯示提早終局、在線時間更新。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 sync｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 sync｜小華可返回，乙末次 t20，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／Store.sync
- **意圖**：防止 sync 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.sync(R, 小華雜湊, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。同步完成後小華末次在線 t30，原會員不變。
- **必須不變**：棋步依序仍為 [1]；小明最後在線仍是 t0。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 moves｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000310, 摘要 M310, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-11 moves｜小華有效，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小華雜湊, 00000000-0000-4000-8000-000000000311, 摘要 M311, G, 2, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。原棋步不增。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-12 moves｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000312, 摘要 M312, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-13 moves｜小華有效，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小華雜湊, 00000000-0000-4000-8000-000000000313, 摘要 M313, G, 2, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 moves｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／Store.play
- **意圖**：防止 play 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.play(R, 小明雜湊, 00000000-0000-4000-8000-000000000314, 摘要 M314, G, 3, 2, t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。原棋步不增。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-15 leave｜小明逾期，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000320, 摘要 L320, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。首讀原席位仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-16 leave｜小華有效，乙末次 t26，保存 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 timeout 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t26，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小華雜湊, 00000000-0000-4000-8000-000000000321, 摘要 L321, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=timeout、winner=小華。首讀小華已離席，裁定仍屬小華。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-17 leave｜小明逾期，乙末次 t20，保存 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 in_progress 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000322, 摘要 L322, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=in_progress、winner=null。首讀原兩席仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀提早終局、刷新不應續期的席位，或棋步多一手。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-18 leave｜小華有效，乙末次 t20，保存 resignation

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 resignation 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1]。小明最後在線 t0，小華最後在線 t20，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小華雜湊, 00000000-0000-4000-8000-000000000323, 摘要 L323, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=resignation、winner=小明。首讀小華已離席。
- **必須不變**：棋步保持欄序 [1]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-19 leave｜小明逾期，乙末次 t0，保存 void

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2、D3／Store.leave
- **意圖**：防止 leave 漏掉該席位條件所要求的 void 裁定
- **前置條件**：Fixture「隔離時限棋局」；棋步欄序 [1,2]。小明最後在線 t0，小華最後在線 t0，停用所有頁面請求。令目標操作恰於 t30 執行。
- **輸入**：直接呼叫 `OnlineRoomStore.leave(R, 小明雜湊, 00000000-0000-4000-8000-000000000324, 摘要 L324, 時鐘 t30)` 一次。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；只有本次 Store 操作執行，回傳值依公開型別可用欄位讀取。
- **預期輸出**：首次 savedGame 的 result=void、winner=null。首讀原兩席仍在。
- **必須不變**：棋步保持欄序 [1,2]；未離開席位最後在線仍為輸入前值。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-20 期限前最後一瞬可回原席

- **類型**：TDD Slice
- **介面／seam**：B3、D3／Store.sync
- **意圖**：防止把未達 30 秒當成逾時
- **前置條件**：Fixture「隔離時限棋局」；[1]，小華 t26 同步，切斷頁面並關 HTTP。
- **輸入**：在 t29.999 小明雜湊直接呼叫 `OnlineRoomStore.sync(R, 小明雜湊, 時鐘 t29.999)`。
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：首讀小明原席 lastSeenAt=t29.999；同步回傳 playing。
- **必須不變**：小華 t26、原棋步 [1] 及棋局 R/G 未改。
- **預期 Red**：小明 lastSeenAt 仍 t0 或回傳逾時終局。
- **需求依據**：FR-010、FR-011、US2-3

#### DB-21 指定落子獨立遵守 5 秒暫離門檻

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`
- **意圖**：防止落子交易依賴排程替它套用 5 秒的暫離門檻。
- **前置條件**：Fixture「隔離時限棋局」；三組資料各使用新房。小明先走第 1 欄後最後在線為 t0，小華於 t4 同步成功。關閉 HTTP context，等待其已執行的請求與排程完全停止，再把時鐘分別固定為 t4.999、t5、t5.001。
- **輸入**：各資料組由小華依序使用本案各自的原會員摘要呼叫一次 `OnlineRoomStore.play(R, 小華雜湊, 00000000-0000-4000-8000-000000000331, 摘要 M331, G, 2, 2, 案例時刻)`。
- **觀測通道**：落子返回或公開拒絕；等該次交易完成，用獨立唯讀 `moves(G)`、`savedGame(R)`、`members(R)` 首讀。此前沒有任何其他業務寫入。
- **預期輸出**：t4.999 落子成功且首讀棋步 [1,2]；t5 與 t5.001 落子遭拒且首讀兩組均只有 [1]。
- **必須不變**：小明最後在線 t0、小華最後在線 t4；原第一手、第 1 欄、棋局 G 與 in_progress 無勝方。
- **預期 Red**：僅靠排程設定暫停時，t5 或 t5.001 首讀出現第 2 手；門檻提早則 t4.999 缺少第 2 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-26 自願離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止對局離開未留下認輸裁定
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000301"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，receipt.result=resignation、winnerMemberId=小華，首讀保存同結果。
- **必須不變**：原棋步 [1]、手數 1。
- **預期 Red**：200 但首讀仍 in_progress。
- **需求依據**：FR-008、US2-1

#### BE-27 重送離開維持原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止離開重送重新裁定
- **前置條件**：Fixture「HTTP 一手」；小明已送離開（操作 00000000-0000-4000-8000-000000000301）且收到原收據。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000301"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，原 receipt，room=null；savedGame 仍為 resignation、小華勝。
- **必須不變**：唯一原勝方及棋步。
- **預期 Red**：重送改判或不回原收據。
- **需求依據**：FR-016、FR-008

#### BE-28 4.999 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t4.999。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，首讀棋步依序 [1,2]，無勝方。
- **必須不變**：小明末次在線 t0、小華 t4；第 1 步保留。
- **預期 Red**：回應為 GAME_PAUSED，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-29 5 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t5。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_PAUSED，不增加棋步。
- **必須不變**：兩席既有最後在線時間不更新；第 1 步保留。
- **預期 Red**：回應為 200，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-30 5.001 秒的落子邊界

- **類型**：TDD Slice
- **介面／seam**：B2、B3／moves
- **意圖**：防止暫離門檻在錯誤時點禁止行棋
- **前置條件**：Fixture「HTTP 一手」；小明 t0、小華 t4 同步，之後無頁面請求。固定時鐘 t5.001。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000308","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：409，code=GAME_PAUSED，不增加棋步。
- **必須不變**：兩席既有最後在線時間不更新；第 1 步保留。
- **預期 Red**：回應為 200，與該門檻應有結果不同。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### BE-31 HTTP sync｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華。同步快照 status=finished。 小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；除了具資格同步者續期與成功離開者外，仍有席位的最後在線時間保留。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-32 HTTP sync｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=in_progress，winner=null。同步快照 status=paused。 小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；除了具資格同步者續期與成功離開者外，仍有席位的最後在線時間保留。
- **預期 Red**：首次觀測缺少 in_progress 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-33 HTTP sync｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=void，winner=null。同步快照 status=finished。 小明 canAct=false。
- **必須不變**：棋步原欄序 [1,2] 保留；除了具資格同步者續期與成功離開者外，仍有席位的最後在線時間保留。
- **預期 Red**：首次觀測缺少 void 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-34 HTTP sync｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 HTTP sync 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華。同步快照 status=finished。 小華最後在線為 t30。
- **必須不變**：棋步原欄序 [1] 保留；除了具資格同步者續期與成功離開者外，仍有席位的最後在線時間保留。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-35 HTTP moves｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-36 HTTP moves｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 409 GAME_FINISHED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 409 GAME_FINISHED。
- **需求依據**：FR-010、US2-4

#### BE-37 HTTP moves｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 in_progress 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-38 HTTP moves｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 409 GAME_PAUSED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 in_progress 或回應狀態不是 409 GAME_PAUSED。
- **需求依據**：FR-010、US2-4

#### BE-39 HTTP moves｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B2／moves
- **意圖**：防止 HTTP moves 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000340","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=void，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 void 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-40 HTTP leave｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=timeout，winner=小華。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-41 HTTP leave｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t26。停用頁面請求，目標時鐘 t30。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=timeout，winner=小華，members 不再含小華有效席位。
- **必須不變**：棋步原欄序 [1] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 timeout 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-42 HTTP leave｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=in_progress，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 in_progress 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-43 HTTP leave｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]，小明最後在線 t0，小華 t20。停用頁面請求，目標時鐘 t30。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 200；首讀 result=resignation，winner=小明，members 不再含小華有效席位。
- **必須不變**：棋步原欄序 [1] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 resignation 或回應狀態不是 200。
- **需求依據**：FR-010、US2-4

#### BE-44 HTTP leave｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B3／leave
- **意圖**：防止 HTTP leave 回傳錯誤的重連裁定
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1,2]，小明最後在線 t0，小華 t0。停用頁面請求，目標時鐘 t30。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000341"}`
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`（首讀前不發其他同步；排程可能已先評估，歸因見風險）。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；首讀 result=void，winner=null。
- **必須不變**：棋步原欄序 [1,2] 保留；仍在有效席位內的會員，其最後在線時間與輸入前相同。
- **預期 Red**：首次觀測缺少 void 或回應狀態不是 403 RECONNECT_EXPIRED。
- **需求依據**：FR-010、US2-4

#### BE-45 過期末端重送同步不更新

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止 30 秒後返回重設期限
- **前置條件**：Fixture「HTTP 時限棋局」；小明 t0、小華 t26，時鐘 t30.001。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body）
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，status=finished，result=timeout，小華勝，canAct=false；首讀小明仍 t0。
- **必須不變**：一手棋與現有原席 ID。
- **預期 Red**：小明 lastSeenAt=t30.001 或 game 未終局。
- **需求依據**：FR-010、US2-4

#### BE-46 HTTP 重啟沿用原房原時間

- **類型**：TDD Slice
- **介面／seam**：B3／sync
- **意圖**：防止重啟把原席和棋局換掉
- **前置條件**：Fixture「HTTP 時限棋局」；原欄序 [1]；小明 t0、小華 t26。關閉後端並保留同一資料庫與時鐘。t29.999 重啟後，在首次玩家請求前透過唯讀 members 核對兩席時間仍為 t0/t26。
- **輸入**：在 t29.999 重啟後端，以 小明 送出 `POST /api/online/rooms/{roomId}/sync`（無 body） 返回。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200，原 room.id、youMemberId、game.id、棋步 [1]、moveCount=1、下一手小華、in_progress。
- **必須不變**：小華最後在線 t26、原先手和棋局。
- **預期 Red**：重啟後首讀的小明時間已被刷新，或原憑證同步取得未知會員、空盤或新棋局 ID。
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### BE-47 新憑證不能接管原位

- **類型**：TDD Slice
- **介面／seam**：B1、B3／join、sync
- **意圖**：防止房碼被當成原座位憑證
- **前置條件**：Fixture「HTTP 時限棋局」；小明暫離，時鐘 t10。
- **輸入**：小美 送出 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000359","code":"{code}","nickname":"小美"}`，小美以自身憑證送出 `POST /api/online/rooms/{roomId}/sync`（無 body）。
- **觀測通道**：命令 HTTP 狀態與回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：加入遭拒，不能取得小明 ID；同步 403 ROOM_FORBIDDEN。
- **必須不變**：小明原 ID 與 t0 保存值不變。
- **預期 Red**：小美取得小明原席或原盤快照。
- **需求依據**：FR-011、US2-3

#### FE-07 一手後暫離、返回及逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3／雙頁續局
- **意圖**：防止原頁重連不能續接已確認棋局
- **前置條件**：Fixture「雙頁新局」；環境「時間」。
- **輸入**：
  1. 小明點第 1 欄。
  2. 阻止小明頁面發送同步。小華於 t4 成功同步；令時鐘到 t5，讓小華下一次同步完成。
  3. 在 t29 前重整小明原頁；先讓小華同步保持在線，再放行小明首次原身分同步。
  4. 另建獨立新局並下一手，第 1 位停止頁面同步，使其末次 t0；對手於 t26 同步，在 t30 觀察裁定。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：
  1. 兩頁見 1 手，小華可落子。
  2. 小華看到「等待重連」、原盤 1 手，欄位停用。
  3. 小明原席和一手盤回來，小華仍輪到下一手。
  4. 在線存活者看到對手重連已逾時、自己獲勝且棋盤鎖定。
- **必須不變**：各組內已確認棋步與原席識別維持。
- **預期 Red**：重整取得另一席，或到期畫面仍允許落子。
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4

#### FE-08 對手看見主動離開的認輸

- **類型**：TDD Slice
- **介面／seam**：F3／離開確認
- **意圖**：防止認輸未通知對手可見結果
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：小華畫面顯示「小華獲勝。小明已認輸」，欄位鎖定。
- **必須不變**：原局盤面保留。
- **預期 Red**：小華仍可落子。
- **需求依據**：FR-008、US2-1


### US3 在同一房間交換訊息

#### BE-48 同房訊息依順序讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST/GET messages
- **意圖**：防止同樣兩筆訊息在兩席讀成不同順序
- **前置條件**：Fixture「HTTP 一手」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"你好"}`；小華 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000402","messageText":"下一手"}`；分別讀取訊息。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由案例指定的仍具會籍觀察者查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：兩次 200；兩席相同清單恰好是 (1,小明,你好)、(2,小華,下一手)，含原發訊者 ID；savedGame 原一手。
- **必須不變**：棋盤與下一手小華。
- **預期 Red**：任一席顛倒順序、漏訊息或改寫棋步。
- **需求依據**：FR-012、SC-005、US3-1

#### BE-49 服務重啟後原房訊息及終局一致

- **類型**：TDD Slice
- **介面／seam**：B4、B3、D4／GET messages、sync
- **意圖**：防止重啟只復原棋局卻遺失訊息
- **前置條件**：Fixture「HTTP 小明直連四」；環境「時間」；小華 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000411","messageText":"下次見"}`。
- **輸入**：關閉再重啟後端保留資料庫與 t0；兩席以原憑證 GET 訊息，再以 sync 讀原局。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小明、小華各以原憑證查詢；sync 回應及 首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：兩席皆 200，同樣一筆 (1,小華,下次見)，同樣保存 7 手 connect_four、小明勝。
- **必須不變**：原房、棋局、會員 ID、已確認欄序、結果與訊息順序。
- **預期 Red**：任一原席讀回空清單。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-50 純空白的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止沒有任何非空白碼位的訊息被保存。
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"  "}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=MESSAGE_BLANK；首讀仍只有原 2 則。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：HTTP 200 或清單多一則。
- **需求依據**：FR-013、US3-2

#### BE-51 99 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200；首讀多一筆第 3 則，內容逐碼位相同。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：長度合法的文字遭拒。
- **需求依據**：FR-013、US3-2

#### BE-52 100 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：200；首讀多一筆第 3 則，內容逐碼位相同。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：長度合法的文字遭拒。
- **需求依據**：FR-013、US3-2

#### BE-53 101 Unicode 碼位的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止聊天字數門檻使用錯誤字串單位
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000412","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`
- **預期輸出**：400，code=MESSAGE_TOO_LONG；首讀仍只有原 2 則。
- **必須不變**：原兩則內容與順序、原棋步。
- **預期 Red**：HTTP 200 或清單多一則。
- **需求依據**：FR-013、US3-2

#### BE-54 房外訪客不得讀取訊息

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外憑證取得聊天室權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美只有房碼及自己憑證。
- **輸入**：小美以自身憑證送出 `GET /api/online/rooms/{roomId}/messages`。
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；房外 HTTP 回應
- **預期輸出**：403，code=ROOM_FORBIDDEN，回應無訊息資料。
- **必須不變**：由小明合法 GET 首讀，原 2 則依序存在。
- **預期 Red**：房外回應含任一筆或房內新增小美訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-55 房外訪客不得傳訊

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止房外憑證取得聊天室權限
- **前置條件**：Fixture「HTTP 兩則訊息」；小美只有房碼及自己憑證。
- **輸入**：小美 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000413","messageText":"不在房"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；房外 HTTP 回應
- **預期輸出**：403，code=ROOM_FORBIDDEN，回應無訊息資料。
- **必須不變**：由小明合法 GET 首讀，原 2 則依序存在。
- **預期 Red**：房外回應含任一筆或房內新增小美訊息。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-56 同一訊息操作重送只留一則

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止重複訊息增加新的順序號
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：併發兩次 小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000414","messageText":"確認"}`，收到回應後原樣再送一次。
- **觀測通道**：併發雙回應的 HTTP 收據；第三次重送之前，小華以原憑證首次 GET /api/online/rooms/{roomId}/messages；重送後再次 GET。以 savedGame 唯讀看原棋局。
- **預期輸出**：三次 200、receipt.message 等於第 3 則同一序號；GET 恰好增加一則。
- **必須不變**：原兩則順序與原棋局。
- **預期 Red**：清單有第 4 則重複訊息。
- **需求依據**：FR-016、FR-012

#### BE-57 操作識別不能改內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST/GET messages
- **意圖**：防止使用同一操作 ID 改寫原訊息
- **前置條件**：Fixture「HTTP 兩則訊息」。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000401","messageText":"改寫"}`
- **觀測通道**：首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；HTTP 回應
- **預期輸出**：409，code=OPERATION_CONFLICT，首讀仍兩則。
- **必須不變**：首筆仍是「你好」。
- **預期 Red**：收到 200 或原文字變成「改寫」。
- **需求依據**：FR-016

#### BE-58 到期時傳訊｜小明逾期，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t26；環境「時間」 t30。停用兩頁同步。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=timeout，winner=小華。拒絕回應不得有訊息收據；小華的 GET 為 200，原訊息清單仍為空。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：回應符合狀態碼但棋局仍應裁定卻未裁定，或送訊冒充同步使時間更新。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-59 到期時傳訊｜小華有效，乙末次 t26

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t26；環境「時間」 t30。停用兩頁同步。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 200；savedGame result=timeout，winner=小華。receipt.message.senderMemberId 為小華原 ID。小華 GET 恰好一則，sequenceNumber=1、nickname=小華、messageText=到期檢查。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：回應符合狀態碼但棋局仍應裁定卻未裁定，或送訊冒充同步使時間更新。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-60 到期時傳訊｜小明逾期，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t20；環境「時間」 t30。停用兩頁同步。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=in_progress，winner=null。拒絕回應不得有訊息收據；小華的 GET 為 200，原訊息清單仍為空。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：回應符合狀態碼但棋局仍應裁定卻未裁定，或送訊冒充同步使時間更新。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-61 到期時傳訊｜小華有效，乙末次 t20

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t20；環境「時間」 t30。停用兩頁同步。
- **輸入**：小華 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`；首次 `GET /api/online/rooms/{roomId}/messages`，由小華以原憑證查詢；同步不得作首次讀取。
- **預期輸出**：HTTP 200；savedGame result=in_progress，winner=null。receipt.message.senderMemberId 為小華原 ID。小華 GET 恰好一則，sequenceNumber=1、nickname=小華、messageText=到期檢查。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：回應符合狀態碼但棋局仍應裁定卻未裁定，或送訊冒充同步使時間更新。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### BE-62 到期時傳訊｜小明逾期，乙末次 t0

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／POST/GET messages
- **意圖**：防止送訊時套用錯誤期限與棋局結果
- **前置條件**：Fixture「HTTP 時限棋局」；已有棋步 [1]，小明最後在線 t0、小華 t0；環境「時間」 t30。停用兩頁同步。
- **輸入**：小明 送出 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000420","messageText":"到期檢查"}`
- **觀測通道**：命令 HTTP 回應；首次獨立唯讀 `OnlineRoomStore.savedGame(roomId)`、`moves(gameId)`、`members(roomId)`。
- **預期輸出**：HTTP 403 RECONNECT_EXPIRED；savedGame result=void，winner=null。拒絕回應不含訊息收據。
- **必須不變**：原棋步 [1]、原兩席最後在線值保留。
- **預期 Red**：回應符合狀態碼但棋局仍應裁定卻未裁定，或送訊冒充同步使時間更新。
- **需求依據**：FR-010、FR-012、FR-016、US2-4

#### FE-09 雙頁訊息、房外限制與重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／聊天與原頁重整
- **意圖**：防止房內兩頁和原頁重整後訊息不一致
- **前置條件**：Fixture「雙頁新局」；小明已落第 1 欄，環境「瀏覽器」另開第三個獨立情境。
- **輸入**：
  1. 小明在聊天室填「你好」並送出，小華看到後填「下一手」並送出。
  2. 小明重整原頁後返回。
  3. 第三頁小美只有相同房碼、無原房席憑證，嘗試加入及讀取聊天。
- **觀測通道**：三頁的聊天室可見內容、原席顯示、回合文字與棋盤。
- **預期輸出**：
  1. 兩頁同樣順序顯示小明「你好」及小華「下一手」。
  2. 重整頁仍顯示同順序與發訊者，已確認一手、小華回合。
  3. 第三頁沒有房內聊天室及 0 則訊息，也取不到原座位。
- **必須不變**：棋盤與回合全程保持，原房席位保持。
- **預期 Red**：重整後少一則、倒序或第三頁看到內容。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-10 標記字元只顯示文字

- **類型**：TDD Slice
- **介面／seam**：F4／訊息清單
- **意圖**：防止將含標記訊息當成 HTML
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明在訊息欄輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：小華頁面聊天訊息的可見文字及公開 DOM，並讀棋盤與回合。
- **預期輸出**：小華畫面顯示整個原字串 `<b>將軍</b>`，訊息內容為文字且無由原字串建立的 b 元素。
- **必須不變**：棋盤仍空，先手與當前回合保留。
- **預期 Red**：小華只看到粗體「將軍」。
- **需求依據**：FR-014、US3-3

#### FE-11 空白聊天保留清單

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止空白草稿遭拒後清空。
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明輸入兩個空格，按送出。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：顯示「請輸入訊息」，保留原草稿。
- **必須不變**：原清單無新訊息。
- **預期 Red**：送出遭拒後，輸入欄不再保留兩個空格。
- **需求依據**：FR-013、US3-2

#### FE-12 超長聊天提示上限

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止超長訊息沒有錯誤回饋
- **前置條件**：Fixture「雙頁新局」。
- **輸入**：小明輸入 101 個「好」，按送出。
- **觀測通道**：兩頁可見文字、棋子或可操作控制項（按案例所述）
- **預期輸出**：顯示「訊息最多 100 字」，保留草稿。
- **必須不變**：原清單無新訊息。
- **預期 Red**：送出後沒有顯示「訊息最多 100 字」。
- **需求依據**：FR-013、US3-2


## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙頁 ≤ 2 秒可見 | 前端 TDD Slice | FE-06 | 每次有效落子有可直接斷言的硬門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-03、FE-01 |
| FR-002 | US1 | DB-02、BE-05、BE-06、BE-11 |
| FR-003 | US1 | BE-07、BE-08、BE-09、FE-01 |
| FR-004 | US1 | BE-12、BE-25、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-12、BE-13、BE-14、BE-15、BE-16、BE-23、DB-21、BE-28、BE-29、BE-30 |
| FR-006 | US1 | BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、FE-01 |
| FR-007 | US1 | BE-10、BE-11 |
| FR-008 | US2 | BE-26、BE-27、FE-08 |
| FR-009 | US2 | DB-21、BE-28、BE-29、BE-30、FE-07 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、FE-07、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-011 | US2 | DB-20、BE-46、BE-47、FE-07 |
| FR-012 | US3 | BE-48、BE-49、BE-56、BE-58、BE-59、BE-60、BE-61、BE-62、FE-09 |
| FR-013 | US3 | BE-50、BE-51、BE-52、BE-53、BE-54、BE-55、FE-09、FE-11、FE-12 |
| FR-014 | US3 | FE-10 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、BE-46、BE-49、FE-09 |
| FR-016 | US1、US2、US3 | DB-02、BE-02、BE-04、BE-09、BE-23、BE-24、BE-27、BE-56、BE-57、BE-58、BE-59、BE-60、BE-61、BE-62 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-24 |
| SC-004 | US2、US3 | BE-46、FE-07、BE-49、FE-09 |
| SC-005 | US3 | BE-48、BE-54、BE-55、FE-09 |

- FR-002、FR-005、FR-007、FR-016 的細部拒絕及交易組合由後端穩定控制，瀏覽器控制項會阻止部分重現。FR-014 的文字節點、FR-017 的模式和 FR-018 的配色由前端觀測，後端沒有 DOM。FR-013 以 HTTP 和畫面分別驗證權限與錯誤提示。

- 只在後端重現的 SC-003 用可控制的 HTTP 併發及首次 Store 唯讀觀測；UI 停用會擋住第二個合法點擊。只在前端驗證的 SC-001、SC-002、NFR-001 需要獨立頁面的實際呈現與操作；後端不能觀測畫面與呈現時點。

## 風險與未涵蓋

- 排程參考每 1 秒在 online profile 呼叫服務。測試環境證明可固定業務時鐘及停啟 HTTP，但沒有已證明的獨立停排程控制、實際順序事件或寫入來源觀察。直接 Store 下進行期限歸因，HTTP 保留接線與真實身分整合驗證；HTTP 中拒絕後終局同樣正確時，不代表一定由該請求率先保存。
- 聊天沒有已確認的公開 Store/Service 命令；GET 只觀察訊息。首次讀裁定使用已確認唯讀 savedGame，訊息使用 GET。排程可能先裁定；聊天觸發裁定的單一寫入歸因尚未證明。雙到期時若合約拒絕兩席 GET，沒有可證明的獨立訊息唯讀入口；該案僅能檢查拒絕、回應無訊息、原盤及裁定。
- 保存失敗與請求同時起跑不證明取得鎖的先後。資料規劃有回滾要求，資料來源沒有可驗證的故障注入點與實際先後訊號。以競爭的不變量為證據，精確故障切點、排序與回滾歸因尚未驗證。
- OnlineRoomService、OnlineRoomStore 與 OnlineRoom 僅有參考宣告及三種唯讀摘錄。執行能力須完成對應 seam；線上接線與安全錯誤碼以最新 REST 合約為準。參考摘錄欠缺本需求的完整訊息介面、實作及測試環境真實接線。既有 AI 的策略細節未提供，僅以 O5 可落子及電腦回合驗證 FR-017。
- API 錯誤 message 只斷言繁體中文可理解。本文的逐字畫面期待只取 ui/plan.md；合約未定義的裝飾、錯誤文字及同時請求的優勝者不固定。


- `savedGame` 只讀棋局結果及棋步，`members` 只讀有效席位與時間。DB-12／13／17、BE-37／38／42／60／61 可排除錯誤終局、行棋、釋位或續期；要檢查目標操作是否確實保存 paused，仍需一個不執行評估的房狀態讀取，或可確認提交者及順序的事件。DB-07 與 BE-32 額外驗證同步返回的 paused。
- 公開 Service 宣告存在 sync/play/leave 但建構依賴與交易接線未齊。無法證明以現有參考建立同資料源、不啟動排程的 Service，或直接照用 HTTP 的完整授權。Store 的公開命令接受同一會員雜湊與時間，並由獨立資料源讀取提交結果，故選作較小的交易邊界。
- FE-02 需要對手頁真的存在可以交錯的房間回應。若正式頁把落子與尚未送達的同步串成人為無法交錯的流程，應保留正常同步流程，並記錄目前缺少能重現舊回應的公開入口。
