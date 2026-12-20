# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：同目錄的 `spec.md`、`plan.md`、`techstack.md`、`research.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md`。覆蓋准入、行棋、重連、裁定、聊天與既有模式入口。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，依 spec 的 Out of Scope 排除。
  - 已編號需求均安排案例。個別觀測限制記於風險段落。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、準備、行棋提供其他故事共同前提。 |
| 2 | US2 離線後在期限內續局 | US1 | 以已有原身分及一手棋局核對離開和時間裁定。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用已驗證的有盤房間與原身分同步，查訊息續接及逾時互動。 |

- US1 提供可重建棋局，US2 提供可控續局，US3 延用兩者以檢查聊天恢復與期限交互作用。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4 模式與等候 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§4 回合與終局、§5 舊盤 | US1 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4 恢復與裁定 | US2 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§5 聊天 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify` |
| 前端 | F1、F2、F3、F4 | 雙頁 Playwright Chromium | `npm --prefix connect-four/frontend run test:e2e` |

層級與命令取自 research.md §1、§4。資料與端點須在相應 seam 的首個案例完成後供 Fixture 使用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1 與朋友從建房玩到終局

| 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- |
| F1／模式選單、建房、加入及準備（UI §3–5） | 入房與等待、原模式入口、提示和配色 | 無法單獨定位交易及授權錯誤 |
| F2／落子欄、棋盤、回合和終局（UI §3–5） | 可落子限制、回合一致、晚到回應、鎖盤 | 無法區分首次落盤和其後其他回應修復 |
| B1、B2、B3／OpenAPI createRoom、joinRoom、markReady、playMove、syncRoom、leaveRoom | 授權、狀態碼、快照、收據、輪序 | sync 本身可更新狀態，無法單獨取證首次保存 |
| D1、D2／Store registerRoom、joinRoom、members、moves、savedGame（research §3） | 有效席、並行准入、保存棋步和結果 | 感知不到 HTTP 路由和顯示 |

### US2 離線後在期限內續局

| 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- |
| B2、B3／OpenAPI playMove、syncRoom、leaveRoom | 原身分、期限回應、等待及勝負，跨重啟接線 | 單看回應與首讀可能無法判定是命令或排程先寫 |
| D2、D3／Store savedGame、members、moves、sync、play、leave、assessRooms（research §3） | 已保存棋步結果、期限與命令交易效果 | 無 HTTP 憑證轉換；只讀入口不執行裁定，沒有只讀房 status |
| F3／離房、隔離及重整（UI §3–5） | 等待重連、原位恢復、勝負與鎖欄 | 畫面無法證明寫入者或 transaction commit 時點 |


- **可控制且只讀首觀測**：參考測試環境用同一 MySQL 並能啟停 HTTP context，Store 公開建構子接受連線來源。以 HTTP context 完成資料遷移後關閉，再用新資料庫狀態及直接 Store 操作建立前提；操作及首讀期間維持 HTTP context 關閉，無 online 排程與瀏覽器。Clock／now 由公開參數提供。保持原成員 tokenHash、操作 ID、目標、棋局與輪次，對照 DB-05。此隔離證明相同會員與資料交易的歸因，HTTP 與 Store 的實際接線及 Bearer 驗證仍由 BE、FE 案各自檢查。摘錄未確認直接服務建構／排除排程的接線，也未證實可在 HTTP context 內停用排程，不能將其列為現成等價入口。
- **動作候選**：F2/F3/F4 能發真 HTTP 但前景同步及排程會介入；B2/B3/B4 有合約但 online 測試 context 仍可能有排程；Service play/sync/leave 宣告帶 authorization，缺直接建構與隔離證據。Store play/sync/leave 接受會員 tokenHash，適合驗相同角色在直接持久化邊界的寫入。Domain play/resign/finish/evaluate/checkIn/away/expired 僅能算盤面、結果或期限，缺會員驗證與同一保存交易；低階 addMove/createGame 亦不能取代授權命令。Store assessRooms 可獨立觸發時間裁定，online scheduler 呼叫 Service assessRooms，但都不帶原命令的角色與輸入。savedGame、moves、members 只供首讀；GET messages 只觀測訊息，不提供棋局裁定。以下逐情境核對，以對應案例的前置與首讀為準。

| 反查情境 | 讓原斷言仍通過的最小錯誤／可能干擾 | 選用及可辨識斷言 |
| --- | --- | --- |
| 尚未 5 秒、滿 5 秒、有效者恢復 | 落子誤續期；或排程先暫停讓命令漏檢仍回正確拒絕。HTTP sync 可自行先暫停或重設最後在線。 | BE-20 首讀 members，DB-06 在無排程情境驗 Store play 的 4.999/5 秒分支。BE-21 保留 HTTP 和等待狀態。同步自身能寫入，第一個只讀仍走 members。 |
| 原席 29.999 秒返回／服務重啟 | 重啟後把原時間改到現在，暫時仍返回原席；背景和其他同步可能使狀態回復。 | BE-22 補重啟後、原席同步前先讀兩個時間與棋局；保持無其他客戶端同步。DB-07 在 T₀+29.999s 以 Store sync 直接續期；域 checkIn 無持久化。 |
| 超過期限者讀等待 | 同步把 expired 的時間推到現在，回應複製舊 paused；請求後另一個 sync 掩蓋。 | BE-24 及 DB-07 比對原時間及 in_progress，前者驗 HTTP paused 及 canAct。 |
| 仍有效且離線者返回 | 定時評估在小華未回來時不能判其勝；若其先誤續期且排程補勝，最終看似成功。 | DB-07 以小華原身分由 Store sync 首次執行後讀 savedGame、members；BE-25 保留真回應和過期者稍後返回。 |
| 兩席到期同步 | sync 回 void 但不保存，排程補寫；小明已逾時不能用另一個人代替。 | DB-07 的雙到期行比對 void 持久讀，BE-26 驗原席 HTTP 回應及無續期。 |
| 到期當前席落子／在線當前席落子 | 兩種角色應分別拒絕到期與終局；若 play 自身漏判，sync、leave、chat 或排程可補 timeout。 | DB-08 分別使用到期小華、在線小華，保有合法第 2 手；savedGame 第一讀必須 timeout 且勝方正確，moves 無第 2 手。BE-28／29 保留兩種碼。 |
| 雙到期落子／一方到期仍等待的兩種發起者 | 雙到期漏寫 void 可被排程補；待續小華誤被當作返回可被後續同步掩蓋，到期小華仍可能偷偷更新時間。 | DB-08 中雙到期首讀 void，兩個等待行斷言 in_progress、兩席時間與無新棋步；Store 尚無只讀 status。BE-34–36 分角色比對拒絕原因。 |
| 到期者離房／在線者離房 | 到期者可能被錯移除但仍回 403；在線者離房可能用 resignation 蓋 timeout；排程或其他命令先寫 timeout 掩蓋先後。 | DB-09 分角色首讀 members 與 savedGame，比對 timeout 的勝方與對應有效席。BE-30／31 保留 HTTP。已裁定後再離開的不可改判由 BE-39 保護。 |
| 到期者離房仍等待／尚有資格的離線者認輸／雙到期離房 | 把等待誤作認輸、正當離房誤作返回或遺失作廢；另一路同步可能裁定。 | DB-09 三行獨立房、無背景。比對在席人、勝方及 in_progress／resignation／void；BE-32／33／37 分開看回應。主動離席者的原時間無公開讀法。 |
| 到期的發訊者，對手在線／仍待續／雙方到期 | POST 可能僅回 403 且漏保存，或偷偷新增訊息；排程可補 timeout／void，其他命令亦會裁定。 | BE-46／48／47 首讀保存、原席時間及唯讀 GET 列表；判別偷偷追加，保留「由 POST 自身保存」的歸因缺口。 |
| 在線或待續原席發訊息 | 已在線者可在終局合法聊天，若命令漏判仍可能由排程補勝；待續者若被誤續期，結果將從等待翻成勝負。 | BE-47／46 查 receipt、GET 列表、savedGame 及兩席未變的時間。不同角色使用各自合法前提。B4 無已證實等價 Store 命令，GET 不能執行原目標寫入，保持 HTTP 範圍與歸因限制。 |
| 操作收據、已存在終局與晚到回應 | 重試改用當前結果當收據，或終局被時效覆蓋後頁面依快取仍顯示原勝；新快照可修復短暫回退。 | BE-07、BE-18、BE-45 查 receipt 全欄；BE-38 在另一手後驗原收據加當前 snapshot；BE-39 首讀終局保持；FE-02 在新快照前觀測舊回應後畫面。 |
| 聊天拒絕與等候釋位 | 只看拒絕，後續合法寫入遺漏了副作用；新人加入可能補清準備。 | BE-41–42 讀原列表，BE-18 在補位前先讀小明準備。BE-40 額外在 GET 後、同步前讀最後在線。 |
| 准入容量、重複準備、合法／非法棋步、連四／和局、純文字、既有模式與同步時間 | 最小差異分別是多席、重建棋局、錯棋格、拒絕但有棋步、過早終局、富文字或尚未輪替即計時。 | DB-02 的 members、BE-05 的 savedGame、BE-06–17 的回應與棋步、FE-09 的字面及節點、FE-03 首輪、NV-01 同時看落點與回合。這些前提下沿用原案。 |


### US3 在同一房間交換訊息

| 公開 seam | 能抓到 | 抓不到 |
| --- | --- | --- |
| B4、D4／OpenAPI POST／GET messages、同庫重啟 | 發訊者權限、拒絕文案、持久訊息及重送順序 | 依現有參考無個別聊天 Store seam，無法排除排程先裁定 |
| F4／聊天室輸入與文字呈現（UI §3–5） | 原文及暱稱、房外不可見、重整順序 | 有效期交易、寫入來源與保留需由後端觀察 |

## 測試資料與環境

### 環境

- **隔離資料**：每個案例重建獨立 MySQL 8.4 InnoDB，套用 Flyway。重啟案例保留同一資料庫及原身分。HTTP 測試使用隔離服務，前端服務 5194、後端 8194。參考的 HTTP 測試環境另使用動態連接埠及 `connect_four_test`。
- **時間**：T₀ 固定為 2026-12-13T00:00:00Z。以業務 Clock 前推到各案例時點，使用同一時間源。依 research.md §3–4 的時鐘與接線規劃；每個時間敏感案例明示時鐘位置。
- **先手**：可控抽籤固定小明；BE-05 的並行組再以小華為固定先手，兩席都應讀到該次固定值。research.md §3–4 的注入入口需於實作時確認。
- **前景雙頁**：小明、小華及必要的小美各用獨立 Chromium 情境；原頁重整保留其分頁身分。NFR 不注入額外延遲。競合及斷線控制依案例前提。
- **參數**：R、K、G、會員識別與席色均由首次建立、加入與準備回應擷取；Rd、A、B、C 為固定測試輸入 UUID，末尾分別為 0100、0101、0102、0103，其餘位元為零。o1–o99 代表末尾為對應十進位數字的完整測試 UUID，其餘位元為零；hA–hC 為依序填充 0x01–0x03 的 32 bytes，q1–q99 為重複填充其編號 byte 的 32 bytes。API body 的符號在送出前展開成原生成值與合法 UUID。小美使用另一分頁所產生的有效身分。
- **只讀證據**：Store 的 `members` 讀有效席及最後在線，`moves` 讀手數與欄，`savedGame` 讀保存結果及勝方。研究 §3 與 `reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt` 有只讀實作，HTTP sync 則可寫入在線及裁定。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 一席 Store 房 | Rd、A，小明 | T₀ 以 DB-01 的公開操作建立 | US1 DB-01 後 |
| 一席 HTTP 房 | 小明、R、K | BE-01 的 createRoom 送一次 | US1 BE-01 後 |
| 雙席 HTTP 房 | 小明、小華各佔一席 | 從一席 HTTP 房由小華用 K 送 BE-02 的 joinRoom | US1 BE-02 後 |
| 空盤 HTTP 棋局 | 原房與兩席、G、小明先手 | 在雙席 HTTP 房於 T₀ 依 BE-05 由兩席準備 | US1 BE-05 後 |
| 一手 HTTP 棋局 | 小明在第 1 欄底列，輪到小華 | 空盤 HTTP 棋局於 T₀ 執行 BE-06 第一手 | US1 BE-06 後 |
| 七手已確認終局 | 小明直連四 | 空盤 HTTP 棋局按 BE-13 完成 7 手 | US1 BE-13 後 |
| 雙頁一手 | 小明、小華各有可見同一手 | 完成 FE-01 步驟 1、2 並走步驟 3 第一手 | US1 FE-01 後 |
| 在線當前席 | 小華當前、小明最後確認 T₀ | 一手 HTTP 棋局，僅小華同步到目標時間前 1 秒（每秒同步，最後一次分別為 T₀+4s 或 T₀+29s） | US2 DB-03 後，HTTP sync 由 US1 FE-01 驗證 |
| 到期當前席 | 小華當前且最後確認 T₀ | 一手 HTTP 棋局，僅小明每秒同步至 T₀+29s | US2 DB-03 後，HTTP sync 由 US1 FE-01 驗證 |
| 錯開期限 | 小明 T₀，小華 T₀+10s | 一手 HTTP 棋局，小華於 T₀+10s 以原身分同步後兩席均停止同步 | US2 DB-03 後，HTTP sync 由 US1 FE-01 驗證 |
| 無排程 Store 一手棋局 | Rd，Gd、A 小明與 B 小華，A 在欄 1、輪到 B | 以 DB-05 的公開命令建立；先停止 HTTP context 後才建立房間，保留新 MySQL | US2 DB-05 後 |
| 有一則訊息的棋局 | 原棋局、原席、序號 1「<b>將軍</b>」 | 一手 HTTP 棋局執行 BE-40 的小明送出步驟 | US3 BE-40 後 |

兩條對映斜線均在第 13 手才連四，末格勝負序列在第 42 手首度連四，和局序列 42 手均無連四。以重力與雙方四個方向逐手驗算。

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

- 「等於／同一／不變／深等」指比較指示欄位原值；完整物件逐欄比對，陣列保序。「恰好」指項目及數量完全一致，未指定順序的成員按 ID 比較。棋盤為頂至底陣列，落點列由底向上 1–6，欄由左向右 1–7。原盤可用已保存欄序與先手重播比對。
- 「無／不含」指快照欄明定 null 時比對 null，拒絕回應比對整份回應沒有房內內容；合法序號依數值排序。錯誤碼與 HTTP 狀態精確相等，通用錯誤文案依合約為可理解的繁體中文。UI 精確比對所引文字及欄按鈕狀態。時間門檻含等於，未滿以案例指定毫秒對照。

### US1 與朋友從建房玩到終局

#### DB-01 建房保存原席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`members`
- **意圖**：防止已確認建房遺漏建房者的席位
- **前置條件**：環境「隔離資料」與「時間」
- **輸入**：registerRoom(Rd, CODE01, A, 小明, hA, o1, q1, T₀)，原參數再送一次
- **觀測通道**：兩次回傳及 members(Rd)
- **預期輸出**：同一房與原會員 A；有效席恰好一席，小明、red、未準備，最後在線 T₀
- **必須不變**：第二次確認前的一席身分及顏色不變
- **預期 Red**：重送取得不同房或 members 為空
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 同房唯一空席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`members`
- **意圖**：防止競爭同一空席時新增兩席
- **前置條件**：Fixture「一席 Store 房」
- **輸入**：同時 joinRoom(CODE01, B, 小華, hB, o2, q2, T₀) 與 joinRoom(CODE01, C, 小美, hC, o3, q3, T₀)
- **觀測通道**：兩個操作結果；members(Rd)
- **預期輸出**：恰好一位成功，成功會員佔原來的空席，members 恰好兩席
- **必須不變**：建房者 A 的席與暱稱不變
- **預期 Red**：兩筆加入皆成功
- **需求依據**：FR-002、FR-016

#### BE-01 建房回原收據

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止重送建房另建新房
- **前置條件**：環境「隔離資料」與「時間」
- **輸入**：小明送 `{"operationId": "o1", "nickname": "小明"}` 兩次
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次 201，原 receipt 深等，回應 room 為 R，只有小明一席、waiting、game=null，code=K
- **必須不變**：第二次回應前的小明會員識別及房碼不變
- **預期 Red**：重送回另一個 room.id
- **需求依據**：FR-001、FR-016

#### BE-02 入房重送保留席位

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止重送加入重新分配席位
- **前置條件**：Fixture「一席 HTTP 房」
- **輸入**：小華用原憑證送 `{"operationId": "o2", "code": "K", "nickname": "小華"}` 兩次
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：兩次 201，原 receipt 深等；room=R，兩席恰好是小明與小華，各具不同顏色
- **必須不變**：建房者的會員識別、席位和房碼不變
- **預期 Red**：同操作第二次回 ROOM_FULL
- **需求依據**：FR-001、FR-002、FR-016

#### BE-03 第三人不得進滿房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止無可用席位的房碼被受理
- **前置條件**：Fixture「雙席 HTTP 房」
- **輸入**：小美送 `{"operationId": "o3", "code": "K", "nickname": "小美"}`
- **觀測通道**：HTTP 回應及 members(R)
- **預期輸出**：409 ROOM_FULL，message 為可理解的繁體中文，回應無房間快照
- **必須不變**：R 的成員識別、席位和準備狀態不變
- **預期 Red**：201 並分配席位
- **需求依據**：FR-002、US1-2

#### BE-04 未知房碼不得加入

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止無可用席位的房碼被受理
- **前置條件**：Fixture「一席 HTTP 房」
- **輸入**：小美送 `{"operationId": "o3", "code": "MISSING99", "nickname": "小美"}`
- **觀測通道**：HTTP 回應及 members(R)
- **預期輸出**：404 ROOM_NOT_FOUND，message 為可理解的繁體中文，回應無房間快照
- **必須不變**：R 的成員識別、席位和準備狀態不變
- **預期 Red**：201 並分配席位
- **需求依據**：FR-002、US1-2

#### BE-05 準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／`POST /api/online/rooms/{roomId}/ready`、savedGame
- **意圖**：防止兩人準備後的重送另開一局
- **前置條件**：Fixture「雙席 HTTP 房」
- **輸入**：小明送 `{"operationId": "o4"}`，小華送 `{"operationId": "o5"}`；小華重送 o5 並再送 `{"operationId": "o6"}`；另一份房間由兩席同時準備；並行房固定注入小華先手。
- **觀測通道**：操作回應及 savedGame(R)
- **預期輸出**：第一次單席準備保持 waiting、game=null；第二席準備後 playing，42 格 null，moveCount=0、turnNumber=1，兩席收到相同 G 與注入先手；o5 收據不變；並行分支完成後同樣只保存一局；依序房先手小明，並行房先手小華。
- **必須不變**：開局後 G、先手和空盤維持
- **預期 Red**：後續準備改變 G 或只一席準備即開局
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 合法手依重力換回合

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法落點未遵守重力與輪替
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：依當前席送 `{"operationId": "o7", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`、`{"operationId": "o8", "gameId": "G", "turnNumber": 2, "columnNumber": 1}`
- **觀測通道**：操作回應、moves(G)
- **預期輸出**：兩次 200；依序 rowNumber=1、2，columnNumber=1，棋子依序對應小明與小華；moveCount=1、2，turnNumber=2、3，currentMemberId 依序是小華、小明
- **必須不變**：第二手後第一手格仍由小明佔有
- **預期 Red**：第二顆棋回報 rowNumber=3
- **需求依據**：FR-004、FR-005

#### BE-07 同手並送只計一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、moves
- **意圖**：防止同一操作同時提交造成兩手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：小明兩條請求同時送 `{"operationId": "o7", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`；完成後用相同 o7 把 columnNumber 改成 2
- **觀測通道**：兩次回應與 moves(G)，衝突回應前後首讀
- **預期輸出**：兩次 200、receipt 深等；moves 恰好一手第 1 欄，只換手至小華一次；改欄回 409 OPERATION_CONFLICT
- **必須不變**：衝突前的唯一棋步及回合不變
- **預期 Red**：兩筆棋步或重送回 STALE_TURN
- **需求依據**：SC-003、FR-016

#### BE-08 拒絕錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不符行棋資格的請求落子
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：小華 送 `{"operationId": "o10", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`；若列兩個欄值則各用獨立房，columnNumber 為單一整數
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 WRONG_TURN，不增加已確認棋步
- **必須不變**：原棋盤、已確認棋步及手數、勝方和結果不變
- **預期 Red**：200 並增一手
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不符行棋資格的請求落子
- **前置條件**：Fixture「一手 HTTP 棋局」
- **輸入**：小華 送 `{"operationId": "o10", "gameId": "G", "turnNumber": 1, "columnNumber": 1}`；若列兩個欄值則各用獨立房，columnNumber 為單一整數
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 STALE_TURN，不增加已確認棋步
- **必須不變**：原棋盤、已確認棋步及手數、勝方和結果不變
- **預期 Red**：200 並增一手
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不符行棋資格的請求落子
- **前置條件**：Fixture「空盤 HTTP 棋局」；兩席在 T₀ 交替走欄 3 六次
- **輸入**：小明 送 `{"operationId": "o10", "gameId": "G", "turnNumber": 7, "columnNumber": 3}`；若列兩個欄值則各用獨立房，columnNumber 為單一整數
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 COLUMN_FULL，不增加已確認棋步
- **必須不變**：原棋盤、已確認棋步及手數、勝方和結果不變
- **預期 Red**：200 並增一手
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止不符行棋資格的請求落子
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：小明以原憑證，分別送 `{"operationId": "o10", "gameId": "G", "turnNumber": 1, "columnNumber": 0}` 或 `{"operationId": "o10", "gameId": "G", "turnNumber": 1, "columnNumber": 8}`；各用獨立房。
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：400 INVALID_COLUMN，不增加已確認棋步
- **必須不變**：原棋盤、已確認棋步及手數、勝方和結果不變
- **預期 Red**：200 並增一手
- **需求依據**：FR-005、US1-5

#### BE-12 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止終局規則誤判最後一手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：兩席自第 1 手依序送欄 1,1,2,2,3,3,4，每手帶 G、正確手數與新操作 ID，時間固定 T₀
- **觀測通道**：每手 HTTP 回應，最後立刻 savedGame(R)
- **預期輸出**：前 6 手是 in_progress；第 7 手 200，moveCount=7，room.status=finished，currentMemberId=null，turnNumber=null，result=connect_four，winnerMemberId=小明的會員識別；保存同結果與勝方
- **必須不變**：末手前已落棋子位置與顏色不變
- **預期 Red**：最後一手回應仍 in_progress，或保存結果／勝方與回應不同
- **需求依據**：FR-006、US1-6

#### BE-13 直連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止終局規則誤判最後一手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：兩席自第 1 手依序送欄 1,2,1,2,1,2,1，每手帶 G、正確手數與新操作 ID，時間固定 T₀
- **觀測通道**：每手 HTTP 回應，最後立刻 savedGame(R)；在 T₀+1s 於同房由兩原席各同步一次
- **預期輸出**：前 6 手是 in_progress；第 7 手 200，moveCount=7，room.status=finished，currentMemberId=null，turnNumber=null，result=connect_four，winnerMemberId=小明的會員識別；保存同結果與勝方；兩次同房同步皆回 200、同一 G、勝方為小明且 turnNumber=null。
- **必須不變**：末手前已落棋子位置與顏色不變
- **預期 Red**：最後一手回應仍 in_progress，或保存結果／勝方與回應不同
- **需求依據**：FR-006、US1-6

#### BE-14 兩條斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止終局規則誤判最後一手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：兩席自第 1 手依序送欄 1,2,2,3,7,3,3,4,7,4,6,4,4；再以每欄映成 8−欄重跑，每手帶 G、正確手數與新操作 ID，時間固定 T₀
- **觀測通道**：每手 HTTP 回應，最後立刻 savedGame(R)
- **預期輸出**：前 12 手是 in_progress；第 13 手 200，moveCount=13，room.status=finished，currentMemberId=null，turnNumber=null，result=connect_four，winnerMemberId=小明的會員識別；保存同結果與勝方
- **必須不變**：末手前已落棋子位置與顏色不變
- **預期 Red**：最後一手回應仍 in_progress，或保存結果／勝方與回應不同
- **需求依據**：FR-006、US1-6

#### BE-15 末格連四優先於和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止終局規則誤判最後一手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：兩席自第 1 手依序送欄 4,1,3,6,3,5,5,4,1,5,6,6,2,4,7,2,2,7,7,2,3,3,4,4,3,1,7,6,5,3,7,6,4,2,6,7,2,5,5,1,1,1，每手帶 G、正確手數與新操作 ID，時間固定 T₀
- **觀測通道**：每手 HTTP 回應，最後立刻 savedGame(R)
- **預期輸出**：前 41 手是 in_progress；第 42 手 200，moveCount=42，room.status=finished，currentMemberId=null，turnNumber=null，result=connect_four，winnerMemberId=小華的會員識別；保存同結果與勝方
- **必須不變**：末手前已落棋子位置與顏色不變
- **預期 Red**：最後一手回應仍 in_progress，或保存結果／勝方與回應不同
- **需求依據**：FR-006、US1-6

#### BE-16 滿盤無連四判和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止終局規則誤判最後一手
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：兩席自第 1 手依序送欄 1,7,3,4,2,3,3,5,7,3,3,7,4,4,2,1,3,4,5,4,2,2,5,2,6,6,5,2,6,6,4,7,6,5,7,1,1,6,1,7,1,5，每手帶 G、正確手數與新操作 ID，時間固定 T₀
- **觀測通道**：每手 HTTP 回應，最後立刻 savedGame(R)
- **預期輸出**：前 41 手是 in_progress；第 42 手 200，moveCount=42，room.status=finished，currentMemberId=null，turnNumber=null，result=draw，winnerMemberId=null；保存同結果與勝方
- **必須不變**：末手前已落棋子位置與顏色不變
- **預期 Red**：最後一手回應仍 in_progress，或保存結果／勝方與回應不同
- **需求依據**：FR-006、US1-6

#### BE-17 終局禁止後續落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、savedGame
- **意圖**：防止結束後多寫一手
- **前置條件**：Fixture「七手已確認終局」
- **輸入**：原輪替下一席小華送 `{"operationId": "o22", "gameId": "G", "turnNumber": 8, "columnNumber": 2}`
- **觀測通道**：HTTP 回應與 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原棋盤、已確認棋步及手數與 connect_four、小明勝不變
- **預期 Red**：200 或多一手
- **需求依據**：FR-005、FR-016、US1-5

#### BE-18 等候離開後可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／`POST /api/online/rooms/{roomId}/leave`、members、`POST /api/online/rooms/join`
- **意圖**：防止釋位後留下原準備狀態
- **前置條件**：Fixture「雙席 HTTP 房」；小明先準備 `{"operationId": "o4"}`
- **輸入**：小華送 `{"operationId": "o9"}` 離開；首讀後重送 o9；小美送 `{"operationId": "o11", "code": "K", "nickname": "小美"}`
- **觀測通道**：離開回應，補位前 members(R)，新加入回應
- **預期輸出**：離開 200、room=null，重送收據深等；補位前只有小明且 ready=false；小美 201 並獲空席
- **必須不變**：小明會員識別與席色不變
- **預期 Red**：首讀小明 ready=true 或小美遇滿房
- **需求依據**：FR-007、FR-016、US1-7

#### BE-19 最後一席離開關房

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止最後一席離開後舊碼仍可入房
- **前置條件**：Fixture「一席 HTTP 房」
- **輸入**：小明送 `{"operationId": "o9"}`；小美送 `{"operationId": "o11", "code": "K", "nickname": "小美"}`
- **觀測通道**：離開回應、members(R)、加入回應
- **預期輸出**：200；有效席為空；舊碼入房 404 ROOM_NOT_FOUND
- **必須不變**：原房沒有已開始棋局
- **預期 Red**：舊碼入房 201
- **需求依據**：FR-007、US1-7

#### FE-01 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人及雙頁棋盤
- **意圖**：防止兩頁勝方不同
- **前置條件**：環境「前景雙頁」、時間 T₀、首手小明
- **輸入**：
  1. 小明由「線上雙人」輸入暱稱並按「建立房間」；小華在另一情境以暱稱與回傳房碼按「加入房間」。
  2. 小明按「準備」，再由小華按「準備」。
  3. 小明與小華輪流選欄 1,2,1,2,1,2,1。每次等兩頁看到同一確認手數才下下一手。
- **觀測通道**：各頁可見的房碼、席位、棋盤、回合、結果與相關操作提示
- **預期輸出**：
  1. 兩頁看同一房碼與同一對暱稱、各自識別不同席位。
  2. 小明單獨準備後仍等候。兩人準備後均為同一個 7×6 空盤，小明見「輪到你了」，小華見「等待對手落子」且各欄不可用。
  3. 第 1–6 手雙頁盤、已確認手數及回合相同，只允許當前玩家選可用欄；第 7 手第 1 欄自底四顆小明棋，第 2 欄自底三顆小華棋，雙頁「小明獲勝」且所有欄停用。
- **必須不變**：兩頁房碼與席位在開局、落子間不變
- **預期 Red**：兩頁勝方不同。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-4

#### FE-02 舊快照晚到

- **類型**：TDD Slice
- **介面／seam**：F2／對局棋盤
- **意圖**：防止晚到舊狀態回退畫面
- **前置條件**：Fixture「雙頁一手」
- **輸入**：先送達同房較高 revision 的第 2 手（小華第 2 欄），再送達已擷取的第 1 手較低 revision；舊回應套用後、任何後續新快照前觀測
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：兩頁維持已確認 2 手、小明回合、第 2 欄底部小華棋
- **必須不變**：第 1 欄小明棋及自身席位不變
- **預期 Red**：手數回退到 1、小華回合
- **需求依據**：FR-004、US1-4

#### FE-03 既有模式可走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止線上入口影響原模式走棋
- **前置條件**：環境「前景雙頁」
- **輸入**：兩次獨立執行，選「同機雙人」後依序落欄 1、2；選「人機對戰」後玩家落欄 1，等電腦完成一手
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：同機看得到兩色輪替與各欄一顆；人機看得到玩家與電腦席位，電腦走棋期間停止輸入且完成後增加一顆
- **必須不變**：模式內已確認玩家棋子維持原位置
- **預期 Red**：其中一個入口無法完成對局首輪
- **需求依據**：FR-017、US1-8

#### FE-04 線上外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定視覺樣式
- **前置條件**：Fixture「雙頁一手」；再由小華落欄 2
- **輸入**：在兩頁檢視房間背景、紅黃棋與文字樣式
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C，字體堆疊 system-ui、-apple-system、BlinkMacSystemFont、sans-serif
- **必須不變**：房碼與原第一手位置不變
- **預期 Red**：背景與 UI §2 色碼不同
- **需求依據**：FR-018、US1-8

#### FE-05 房滿及失效房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人入房表單
- **意圖**：防止拒絕加入只顯示一般連線錯誤
- **前置條件**：環境「前景雙頁」；一個房由兩席佔滿，另一房由最後一席離開關閉，記錄兩個系統回傳房碼
- **輸入**：小美逐次填暱稱「小美」及滿房、已關房的真房碼，按「加入房間」
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：依序顯示「房間已滿」、「找不到房間，或房碼已失效」，留在入房表單
- **必須不變**：兩次輸入前小美沒有該房席位，拒絕後仍無席位
- **預期 Red**：兩次只顯示連線失敗，無法區分房滿及房碼失效
- **需求依據**：FR-002、US1-2

#### NV-01 對手兩秒內看到落子與輪替

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／雙頁對局
- **意圖**：防止正常前景下同步超過兩秒
- **前置條件**：環境「前景雙頁」；兩席連線，無延遲注入
- **量測步驟**：開 3 個隔離房各走 6 手，欄 1、2 交替。用同一單調時計記錄每手成功確認回應與對手頁能同時讀到該手及新回合時點，合計 18 次
- **觀測通道**：成功確認回應時間及對手頁 DOM 兩項皆可見時間
- **通過門檻**：18 次各 ≤ 2 秒
- **執行時機**：US1 前端案例完成後；發行前重跑
- **需求依據**：NFR-001、SC-002

### US2 離線後在期限內續局

#### DB-03 同步保存原在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、members
- **意圖**：防止同步未保存在線確認時間
- **前置條件**：Fixture「一席 Store 房」
- **輸入**：以 hA 執行 sync(Rd,hA,固定 T₀+1s 的 Clock)
- **觀測通道**：回傳的成員與 members(Rd)
- **預期輸出**：原會員 A 保留，lastSeenAt=T₀+1s
- **必須不變**：A 的暱稱與席色仍相同
- **預期 Red**：lastSeenAt 仍 T₀
- **需求依據**：FR-010、FR-015

#### DB-04 保存一手供服務重啟讀取

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.savedGame`、moves
- **意圖**：防止已確認棋步只存在服務程序中
- **前置條件**：Fixture「一手 HTTP 棋局」；停止 HTTP，保留原隔離資料庫
- **輸入**：以同資料庫的新 Store 讀 savedGame(R) 與 moves(G)
- **觀測通道**：公開回傳
- **預期輸出**：G、firstMemberId 小明、唯一棋步手數 1 欄 1、in_progress、勝方 null
- **必須不變**：關閉前確認的原局識別與棋步
- **預期 Red**：新 Store 讀回空棋步
- **需求依據**：FR-015

#### DB-05 隔離建立一手保存棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store registerRoom、joinRoom、ready、play、savedGame
- **意圖**：防止直接公開交易落子後未保存可重建棋步
- **前置條件**：環境「隔離資料」與「時間」；初始遷移完成後關閉 HTTP context，直到首讀完成；原 MySQL 保留
- **輸入**：T₀ 依序 registerRoom(Rd,CODE01,A,小明,hA,o1,q1,T₀)、joinRoom(CODE01,B,小華,hB,o2,q2,T₀)、ready(Rd,hA,o4,q4,T₀,小明先手)、ready(Rd,hB,o5,q5,T₀,小明先手)。從 ready 回傳讀局 Gd；play(Rd,hA,o7,q7,Gd,1,1,T₀)
- **觀測通道**：play 回傳、savedGame(Rd)、moves(Gd)、members(Rd)
- **預期輸出**：Gd 仍為同局，恰好保存手數 1、欄 1，in_progress、勝方 null；小明與小華最後在線皆 T₀
- **必須不變**：原雙席識別、先手與確認時間不變
- **預期 Red**：play 回確認但只讀回零手
- **需求依據**：FR-005、FR-015、FR-016

#### DB-06 Store 落子按五秒門檻拒絕

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play
- **意圖**：防止前景同步或排程替代落子的暫停檢查
- **前置條件**：Fixture「無排程 Store 一手棋局」；各房僅執行本行的同步前提與目標命令，目標前後沒有額外 sync、assessRooms、HTTP context、其他操作者。前提同步用指定 Clock 與對應 h。
- **輸入**：各用獨立房；B 固定 T₀+4s 同步，然後 play(Rd,hB,o25,q25,Gd,2,2,now)，now 分別為 T₀+4.999s、T₀+5s、T₀+5.001s。
- **觀測通道**：目標公開回傳／拒絕，先用 savedGame(Rd)、moves(Gd)、members(Rd) 只讀已提交狀態，再允許任何後續命令。
- **預期輸出**：4.999s 成功多一手，5s 與 5.001s 拒絕且仍一手；兩席最後在線仍是 A=T₀、B=T₀+4s。
- **必須不變**：原 Gd、先手與欄 1 的已確認棋步保持。
- **預期 Red**：在 5s 讀到第 2 手。
- **需求依據**：FR-009、FR-010

#### DB-07 Store 同步依原期限保存結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync
- **意圖**：防止同步的應有裁定需由排程補寫
- **前置條件**：Fixture「無排程 Store 一手棋局」；各房僅執行本行的同步前提與目標命令，目標前後沒有額外 sync、assessRooms、HTTP context、其他操作者。前提同步用指定 Clock 與對應 h。
- **輸入**：逐行使用隔離房；目標呼叫為 sync(Rd,行內 h,固定指定時點的 Clock)。
  1. B 在 T₀+29s 同步，A 於 T₀+29.999s 同步，用 hA。
  2. B 在 T₀+10s 同步，A 於 T₀+30s 同步，用 hA。
  3. B 在 T₀+10s 同步，B 於 T₀+30s 同步，用 hB。
  4. 兩位最後在線為 T₀，A 於 T₀+30s 同步，用 hA。
  5. 同第 4 行，改為 T₀+30.001s。
- **觀測通道**：目標公開回傳／拒絕，先用 savedGame(Rd)、moves(Gd)、members(Rd) 只讀已提交狀態，再允許任何後續命令。
- **預期輸出**：第 1 行 playing、保存 in_progress、A 的時間 T₀+29.999s；第 2 行 paused、保存 in_progress、A 時間仍 T₀；第 3 行保存 timeout、勝方 B、B 時間 T₀+30s，A 時間仍 T₀；第 4、5 行保存 void、勝方 null、兩席時間 T₀。
- **必須不變**：原 Gd、先手與欄 1 的已確認棋步保持。
- **預期 Red**：第 3 行回應可顯示 timeout，但首次保存讀到 in_progress；第 4 行首次保存讀不到 void 也失敗。
- **需求依據**：FR-010、FR-011

#### DB-08 Store 落子拒絕仍保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play
- **意圖**：防止拒絕落子路徑跳過期限裁定交易
- **前置條件**：Fixture「無排程 Store 一手棋局」；各房僅執行本行的同步前提與目標命令，目標前後沒有額外 sync、assessRooms、HTTP context、其他操作者。前提同步用指定 Clock 與對應 h。
- **輸入**：逐行重建；原當前席 B 用 play(Rd,hB,o25,q25,Gd,2,2,T₀+30s)。
  1. A 同步至 T₀+29s，B 最後確認 T₀。
  2. B 同步至 T₀+29s，A 最後確認 T₀。
  3. 兩席最後確認 T₀。
  4. A 最後確認 T₀+10s，B 為 T₀。
  5. B 最後確認 T₀+10s，A 為 T₀。
- **觀測通道**：目標公開回傳／拒絕，先用 savedGame(Rd)、moves(Gd)、members(Rd) 只讀已提交狀態，再允許任何後續命令。
- **預期輸出**：五行均拒絕且沒有第 2 手。第 1 行首次保存 timeout、A 勝；第 2 行 timeout、B 勝；第 3 行 void、無勝方；第 4、5 行 in_progress、無勝方，B 未被視為返回。所有仍在席者的時間等於目標呼叫前。
- **必須不變**：原 Gd、先手與欄 1 的已確認棋步保持。
- **預期 Red**：第 1 或第 2 行雖拒絕，但只讀仍為 in_progress；第 3 行沒有 void，或第 5 行 B 的時間被刷新。
- **需求依據**：FR-010、FR-016

#### DB-09 Store 離房按期限保存裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave
- **意圖**：防止離房先於必要的到期裁定改寫業務結果
- **前置條件**：Fixture「無排程 Store 一手棋局」；各房僅執行本行的同步前提與目標命令，目標前後沒有額外 sync、assessRooms、HTTP context、其他操作者。前提同步用指定 Clock 與對應 h。
- **輸入**：逐行重建；目標 leave(Rd,行內 h,o25,q25,固定 T₀+30s 的 Clock)。
  1. A 同步至 T₀+29s，B 最後確認 T₀，以 hB 離開。
  2. B 同步至 T₀+29s，A 最後確認 T₀，以 hB 離開。
  3. B 最後確認 T₀+10s，A 為 T₀，以 hA 離開。
  4. 與第 3 行同前提，以 hB 離開。
  5. 兩席最後確認 T₀，以 hB 離開。
- **觀測通道**：目標公開回傳／拒絕，先用 savedGame(Rd)、moves(Gd)、members(Rd) 只讀已提交狀態，再允許任何後續命令。
- **預期輸出**：第 1 行拒絕、timeout、A 勝、兩席仍在。第 2 行成功、timeout、B 勝、只餘 A。第 3 行拒絕、in_progress、無勝方、兩席仍在。第 4 行成功、resignation、A 勝、只餘 A。第 5 行拒絕、void、無勝方、兩席仍在。首次 savedGame 與上述保存值相符；仍在席者 lastSeenAt 不變。
- **必須不變**：原 Gd、先手與欄 1 的已確認棋步保持。
- **預期 Red**：第 1 行回拒絕卻未保存 timeout；第 2 行 B 被誤判認輸，或第 5 行未保存 void。
- **需求依據**：FR-008、FR-010、FR-016

#### BE-20 未到暫離門檻仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止未滿五秒便鎖盤
- **前置條件**：Fixture「一手 HTTP 棋局」；兩席最後同步 T₀
- **輸入**：T₀+4.999s 當前小華送 `{"operationId": "o23", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：HTTP 回應，立即 members(R)
- **預期輸出**：200，moveCount=2，小明下一手；小明、小華 lastSeenAt 均為 T₀
- **必須不變**：首手及原在線時間維持
- **預期 Red**：GAME_PAUSED 或小華的 lastSeenAt 變成 T₀+4.999s
- **需求依據**：FR-009、FR-010

#### BE-21 到五秒拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止對手已暫離時仍能落子
- **前置條件**：Fixture「在線當前席」；目標時間 T₀+5s
- **輸入**：小華先送 `{"operationId": "o23", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`，讀保存值後由小華同步
- **觀測通道**：HTTP 拒絕、moves(G)，其後同步快照
- **預期輸出**：409 GAME_PAUSED；同步狀態 paused，小明 away；moveCount=1
- **必須不變**：原棋盤、已確認棋步及手數與未裁定結果不變
- **預期 Red**：200 並新增第 2 手
- **需求依據**：FR-009、US2-2

#### BE-22 原身分跨重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、members
- **意圖**：防止重啟遺失期限內原會員身分
- **前置條件**：Fixture「一手 HTTP 棋局」；小華在 T₀+29s 同步，關閉 HTTP 後在 T₀+29.999s 重啟同庫
- **輸入**：小明以原憑證同步
- **觀測通道**：重啟後且尚無客戶端同步時先用 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)` 比對原資料；小明同步後 第一次同步快照與 members(R)
- **預期輸出**：首讀時兩席 lastSeenAt 仍為 T₀、T₀+29s，棋局仍為 G 及一手。200，playing、youMemberId 為原小明，原席位，canAct=true，game.id=G，moveCount=1，turnNumber=2，currentMemberId=小華；小明在線更新至 T₀+29.999s
- **必須不變**：原棋盤、已確認棋步及手數、結果 in_progress 與小華最後在線不變
- **預期 Red**：取得不同席位或 moveCount=0
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-23 房碼不能替代舊席憑證

- **類型**：TDD Slice
- **介面／seam**：B1、B3／`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外身分取回原座位
- **前置條件**：Fixture「一手 HTTP 棋局」
- **輸入**：小美有 K，以小美憑證送 `{"operationId": "o21", "code": "K", "nickname": "小明"}` 並向 R 同步
- **觀測通道**：加入與同步回應；members(R)
- **預期輸出**：加入拒絕並無原席收據；同步 403 ROOM_FORBIDDEN，無快照
- **必須不變**：兩個原會員識別與席位不變
- **預期 Red**：小美為原小明會員並得到盤面
- **需求依據**：FR-011、FR-016、US2-3

#### BE-24 一方到期另一方仍離線等待

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、members、savedGame
- **意圖**：防止到期席返回自行續期
- **前置條件**：Fixture「錯開期限」；T₀+30s 小華最後在線 T₀+10s，仍離線
- **輸入**：小明以原憑證同步，之後不發其他請求
- **觀測通道**：首次 HTTP 回應，members(R) 與 savedGame(R)
- **預期輸出**：200，paused、canAct=false，小明 expired、小華 away；保存 result=in_progress、winner=null，小明 lastSeenAt=T₀
- **必須不變**：原棋盤、已確認棋步及手數與雙方原期限不變
- **預期 Red**：小明 presence=online 或結果提前判勝／作廢
- **需求依據**：FR-010、US2-4

#### BE-25 仍可續局的對手返回獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、savedGame
- **意圖**：防止仍具資格的對手返回後漏判勝
- **前置條件**：Fixture「錯開期限」；T₀+30s，小明已到期而小華原最後確認在 T₀+10s
- **輸入**：小華用原憑證同步；讀取保存裁定；小明隨後返回
- **觀測通道**：兩次 HTTP 回應，首次回應後 savedGame(R) 與 members(R)
- **預期輸出**：小華 200，finished、timeout、小華勝，保存同結果；小明 200、canAct=false、同終局且 lastSeenAt=T₀
- **必須不變**：原棋盤、已確認棋步及手數及小明期限不變；首次確定終局此後不變
- **預期 Red**：小華回來仍 paused，或小明回來後改判
- **需求依據**：FR-010、FR-016、US2-4

#### BE-26 兩席到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、savedGame
- **意圖**：防止雙方皆到期時錯判其中一位勝
- **前置條件**：Fixture「一手 HTTP 棋局」；兩席及其最後同步均在 T₀
- **輸入**：T₀+30s 小明以原憑證同步
- **觀測通道**：HTTP 回應，savedGame(R)、members(R)
- **預期輸出**：200，finished、void、勝方 null、canAct=false；保存同裁定，兩席 lastSeenAt=T₀
- **必須不變**：原棋盤、已確認棋步及手數與原期限不變
- **預期 Red**：回 in_progress 或任何一位勝
- **需求依據**：FR-010、US2-4

#### BE-27 有效成員主動離房認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、savedGame
- **意圖**：防止有效成員離房未保存對手勝
- **前置條件**：Fixture「一手 HTTP 棋局」；分支在 T₀+1s，以及兩席皆未到期而已暫離的 T₀+6s
- **輸入**：小明送 `{"operationId": "o24"}`，讀結果後再重送相同請求
- **觀測通道**：原回應、首個 savedGame(R)、重送回應
- **預期輸出**：兩分支 200、room=null；保存 resignation、小華勝；重送同一收據
- **必須不變**：原棋盤、已確認棋步及手數，原終局在重送後不變
- **預期 Red**：保存 in_progress 或變成 timeout
- **需求依據**：FR-008、FR-016、US2-1

#### BE-28 到期原當前席的落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「到期當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout、小明勝；仍有兩席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-29 在線當前席遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「在線當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 GAME_FINISHED；已保存 timeout、小華勝；仍有兩席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-30 到期者離房不可認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「到期當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout、小明勝；仍有兩席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-31 在線者離房先保留逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「在線當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：200，room=null；已保存 timeout、小華勝；只餘小明有效席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-32 到期者離房時對手仍暫離

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「錯開期限」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小明 以原憑證首次送 `{"operationId": "o25"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 in_progress、勝方 null；仍有兩席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-33 待續席主動離房仍認輸

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「錯開期限」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：200，room=null；已保存 resignation、小明勝；只餘小明有效席
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-34 雙到期仍須保存作廢

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「一手 HTTP 棋局」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 void、勝方 null；兩席仍有原會籍
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-35 到期者落子時對手仍暫離

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「一手 HTTP 棋局」；小明在 T₀+10s 同步一次；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 in_progress、勝方 null；兩席仍有原會籍
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-36 待續席落子不得當作返回

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「錯開期限」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：409 GAME_PAUSED；已保存 in_progress、勝方 null；兩席仍有原會籍
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-37 雙到期離房仍須保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/leave`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「一手 HTTP 棋局」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o25"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 void、勝方 null；兩席仍有原會籍
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-38 重取舊棋步收據與新盤

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止舊操作重送拿新手取代原收據
- **前置條件**：Fixture「空盤 HTTP 棋局」
- **輸入**：小明送 `{"operationId": "o7", "gameId": "G", "turnNumber": 1, "columnNumber": 1}` 並記其收據，在交付給發起頁前丟棄回應；小華送 `{"operationId": "o8", "gameId": "G", "turnNumber": 2, "columnNumber": 2}`；小明重送 o7 原請求
- **觀測通道**：首次與重送 HTTP 回應、moves(G)
- **預期輸出**：重送 200，收據深等且 move.turnNumber=1；room.game.moveCount=2，moves(G) 恰好兩手
- **必須不變**：已有兩顆棋、手數及下一輪小明維持
- **預期 Red**：舊收據變成第 2 手或變成三手
- **需求依據**：FR-016

#### BE-39 既有終局不因離房改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、savedGame
- **意圖**：防止後續離開以認輸覆蓋已保存的勝負
- **前置條件**：Fixture「七手已確認終局」；T₀+1s
- **輸入**：勝方小明送 `{"operationId": "o51"}` 離開
- **觀測通道**：HTTP 回應，首次 savedGame(R)
- **預期輸出**：200、room=null；結果仍 connect_four、勝方為小明
- **必須不變**：原棋盤、已確認棋步及手數
- **預期 Red**：savedGame 變成 resignation、小華勝
- **需求依據**：FR-008、FR-016

#### FE-06 隔離網路後重連或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／雙頁續局
- **意圖**：防止小明逾時遲回後仍可下棋
- **前置條件**：Fixture「雙頁一手」；每組新開獨立房，當前小華
- **輸入**：
  1. 切斷小明分頁的連線，小華保持前景；事先在 T₀+4s 讓小華同步，推至 T₀+5s 並由小華同步。嘗試欄 2。
  2. 分支甲維持小華在線，在 T₀+29.999s 讓小明原分頁恢復連線並重整。
  3. 分支乙維持小華在線，至 T₀+30s 仍隔離小明；看見結果後再讓小明原分頁重整。
- **觀測通道**：各頁可見的房碼、席位、棋盤、回合、結果與相關操作提示
- **預期輸出**：
  1. 小華畫面為「等待重連」，各落子欄停用，已確認 1 手。
  2. 小明見原座位、原 1 手位置與原房碼；兩頁恢復同盤及小華回合。
  3. 小華為逾時勝方且棋盤鎖定；小明遲回只見相同裁定、無操作資格。
- **必須不變**：原棋盤、已確認棋步及手數直到再次合法落子
- **預期 Red**：小明逾時遲回後仍可下棋。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3

#### FE-07 認輸結果雙頁路徑

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止對手看不到認輸勝利
- **前置條件**：Fixture「雙頁一手」；兩席仍在線
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，落子欄全停用
- **必須不變**：原棋盤、已確認棋步及手數
- **預期 Red**：小華仍見可落子的對局
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### BE-40 房內純文字有序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重啟遺失已確認房內文字或順序
- **前置條件**：Fixture「一手 HTTP 棋局」
- **輸入**：小明送 `{"operationId": "o31", "messageText": "<b>將軍</b>"}`、小華送 `{"operationId": "o32", "messageText": "😀×100"}`（送出前，將 messageText 代換為 100 個 😀）；結束服務並以同庫重新啟動，在 T₀+4s 先讓兩席 GET，讀 members(R)，再由兩席同步
- **觀測通道**：兩次送出回應；重啟後兩席 GET 與 sync
- **預期輸出**：兩次 200，兩席均依序讀到序號 1、2、對應原暱稱與逐碼位相同文字；原房、原席、原 G、moveCount=1、原盤及原輪次；GET 後同步前兩席 lastSeenAt 仍 T₀。
- **必須不變**：原棋盤、已確認棋步及手數及原輪替維持
- **預期 Red**：第二筆遭上限拒絕，或重啟後順序變動
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-41 房外不能讀

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合資格的聊天室操作被受理
- **前置條件**：Fixture「有一則訊息的棋局」
- **輸入**：小美 用自己憑證 讀 R 無 body
- **觀測通道**：HTTP 回應，之後小明 GET `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 ROOM_FORBIDDEN，回應無任何房內訊息且 message 為可理解的繁體中文
- **必須不變**：原列表深等及原盤手數不變
- **預期 Red**：200 或外部回應帶有原訊息
- **需求依據**：FR-013、US3-2

#### BE-42 房外不能寫

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合資格的聊天室操作被受理
- **前置條件**：Fixture「有一則訊息的棋局」
- **輸入**：小美 用自己憑證 送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：HTTP 回應，之後小明 GET `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 ROOM_FORBIDDEN，回應無任何房內訊息且 message 為可理解的繁體中文
- **必須不變**：原列表深等及原盤手數不變
- **預期 Red**：200 或外部回應帶有原訊息
- **需求依據**：FR-013、US3-2

#### BE-43 空白訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合資格的聊天室操作被受理
- **前置條件**：Fixture「有一則訊息的棋局」
- **輸入**：小明 用自己憑證 送 `{"operationId": "o33", "messageText": "  "}`
- **觀測通道**：HTTP 回應，之後小明 GET `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：400 MESSAGE_BLANK，回應無任何房內訊息且 message 為可理解的繁體中文
- **必須不變**：原列表深等及原盤手數不變
- **預期 Red**：200 或外部回應帶有原訊息
- **需求依據**：FR-013、US3-2

#### BE-44 超限訊息遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合資格的聊天室操作被受理
- **前置條件**：Fixture「有一則訊息的棋局」
- **輸入**：小明 用自己憑證 送 `{"operationId": "o33", "messageText": "😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`
- **觀測通道**：HTTP 回應，之後小明 GET `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：400 MESSAGE_TOO_LONG，回應無任何房內訊息且 message 為可理解的繁體中文
- **必須不變**：原列表深等及原盤手數不變
- **預期 Red**：200 或外部回應帶有原訊息
- **需求依據**：FR-013、US3-2

#### BE-45 重送聊天不重複新增

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一訊息重送新增第二筆
- **前置條件**：Fixture「有一則訊息的棋局」
- **輸入**：小華同時送兩次 `{"operationId": "o32", "messageText": "好"}`；收到後重送原封請求
- **觀測通道**：三個回應、兩席訊息列表
- **預期輸出**：200 三次且 receipt 深等，序號為 2；列表恰好序號 1、2
- **必須不變**：序號 1 原文與棋盤回合保持
- **預期 Red**：列表出現序號 3
- **需求依據**：FR-012、FR-016

#### BE-46 到期者不能發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「到期當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`；其後由仍有會籍的原席讀 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 timeout、小明勝；仍有兩席；GET 訊息仍為空。
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-47 在線者可在逾時終局發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「在線當前席」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`；其後由仍有會籍的原席讀 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：200，receipt.message 為小華的序號 1「好」；已保存 timeout、小華勝；仍有兩席；GET 恰好保留小華序號 1「好」。
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-48 待續席發訊息不視為回來

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「錯開期限」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`；其後由仍有會籍的原席讀 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：200，receipt.message 為小華的序號 1「好」；已保存 in_progress、勝方 null；仍有兩席；GET 恰好保留小華序號 1「好」。
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-49 雙到期發訊息仍須作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「一手 HTTP 棋局」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小華 以原憑證首次送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`；其後由仍有會籍的原席讀 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 void、勝方 null；仍有兩席；GET 訊息仍為空。
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### BE-50 到期者發訊息時仍等待對手

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、savedGame、members
- **意圖**：防止期限與業務操作衝突時留下錯誤裁定
- **前置條件**：Fixture「錯開期限」；有效業務時間恰好 T₀+30s，目標請求與首次只讀之間不發 sync
- **輸入**：小明 以原憑證首次送 `{"operationId": "o33", "messageText": "好"}`
- **觀測通道**：目標 HTTP 回應，立即 `OnlineRoomStore.savedGame(R)`、`moves(G)`、`members(R)`；其後由仍有會籍的原席讀 `GET /api/online/rooms/{roomId}/messages`
- **預期輸出**：403 RECONNECT_EXPIRED；已保存 in_progress、勝方 null；仍有兩席；GET 訊息仍為空。
- **必須不變**：原棋盤、已確認棋步及手數；仍在有效席位的成員 lastSeenAt 保持前值
- **預期 Red**：HTTP 可能符合，但首次 savedGame 讀到舊結果或錯誤勝方；仍在席者在線時間改變亦失敗
- **需求依據**：FR-010、FR-016

#### FE-08 兩席聊天與房外限制

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4／房內聊天與訪客
- **意圖**：防止重整後聊天順序顛倒或房外可見原文
- **前置條件**：Fixture「雙頁一手」；房外小美為第三個獨立情境
- **輸入**：
  1. 小明在聊天框輸入「你好」並傳送。
  2. 小華傳送「收到」，再用小華原頁重整。
  3. 小美持有原房碼，在沒有會員的頁面嘗試讀取及傳送「旁觀」；小美以自身身分向該房的 messages 讀寫。
- **觀測通道**：各頁可見的房碼、席位、棋盤、回合、結果與相關操作提示
- **預期輸出**：
  1. 兩頁都看見小明與「你好」各一次。
  2. 兩頁依序看見小明「你好」、小華「收到」，原棋盤與下一輪仍相同。
  3. 小美看到零則該房訊息，未進入聊天室；房外讀寫拒絕，兩席原訊息完整且無「旁觀」。
- **必須不變**：原棋盤、已確認棋步及手數、回合、兩位成員席位
- **預期 Red**：重整後聊天順序顛倒或房外可見原文。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2

#### FE-09 聊天標記按文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天室把玩家輸入解讀為標記
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明輸入並傳送 `<b>將軍</b>`
- **觀測通道**：畫面文字、欄位可用狀態、可見棋盤或公開樣式
- **預期輸出**：小華看到含所有標記字元的原字串，訊息內未生成 b 元素
- **必須不變**：原棋盤及回合不變
- **預期 Red**：只顯示粗體「將軍」
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機前景雙頁兩秒內同步 | NFR 驗證 | NV-01 | 逐手量測成功確認到對手頁出現落點及新回合 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-03、BE-04、FE-05 |
| FR-003 | US1 | BE-05、FE-01 |
| FR-004 | US1 | BE-06、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-06、BE-08、BE-09、BE-10、BE-11、BE-17、FE-01、DB-05 |
| FR-006 | US1 | BE-12、BE-13、BE-14、BE-15、BE-16、FE-01 |
| FR-007 | US1 | BE-18、BE-19 |
| FR-008 | US2 | BE-27、FE-07、DB-09、BE-39 |
| FR-009 | US2 | BE-20、BE-21、FE-06、DB-06 |
| FR-010 | US2、US3 | DB-03、BE-20、BE-22、BE-24、BE-25、BE-26、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、FE-06、BE-46、BE-47、BE-48、BE-49、BE-50、DB-06、DB-07、DB-08、DB-09 |
| FR-011 | US2 | BE-22、BE-23、FE-06、DB-07 |
| FR-012 | US3 | BE-40、BE-45、FE-08 |
| FR-013 | US3 | BE-41、BE-42、BE-43、BE-44、FE-08 |
| FR-014 | US3 | FE-09 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、DB-04、BE-22、BE-40、FE-08、DB-05 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、BE-01、BE-02、BE-05、BE-07、BE-17、BE-18、BE-23、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、DB-05、DB-08、DB-09、BE-38、BE-39 |
| FR-017 | US1 | FE-03 |
| FR-018 | US1 | FE-04 |
| NFR-001 | US1 | NV-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | NV-01 |
| SC-003 | US1 | BE-07 |
| SC-004 | US3 | BE-40 |
| SC-005 | US3 | FE-08 |
| US1-1 | US1 | FE-01 |
| US1-2 | US1 | BE-03、BE-04、FE-05 |
| US1-3 | US1 | BE-05 |
| US1-4 | US1 | FE-01、FE-02 |
| US1-5 | US1 | BE-08、BE-09、BE-10、BE-11、BE-17 |
| US1-6 | US1 | BE-12、BE-13、BE-14、BE-15、BE-16 |
| US1-7 | US1 | BE-18、BE-19 |
| US1-8 | US1 | FE-03、FE-04 |
| US2-1 | US2 | BE-27、FE-07 |
| US2-2 | US2 | BE-21、FE-06 |
| US2-3 | US2 | BE-22、BE-23、FE-06 |
| US2-4 | US2 | BE-24、BE-25、BE-26 |
| US3-1 | US3 | BE-40、FE-08 |
| US3-2 | US3 | BE-41、BE-42、BE-43、BE-44、FE-08 |
| US3-3 | US3 | FE-09 |

FR-017、FR-018 驗畫面與原模式操作，後端案無從讀取。NFR-001、SC-001、SC-002、SC-005 讀真瀏覽器可見結果，單端 HTTP 無法取代。SC-003 與 FR-016 主要由後端驗同時請求及保存，UI 的停用按鈕無法直接製造該競爭。SC-004 的完整盤與聊天重啟比對在後端，FE-06 驗使用者可見續局。其他單組的驗收分支以承擔該效果的公開邊界為準。

## 風險與未涵蓋

- 參考目錄僅有摘錄，未執行 Java、Vue、MySQL 或 Chromium 驗收。測試服務與正式接線須依實作驗證。依據為 research.md §1–4、techstack.md 及 OpenAPI。
- 定時排程可能在 HTTP 回應與首讀前完成同一裁定。凍結業務時計無法停用排程。HTTP 案例仍可驗證傳輸、授權、回應、可觀察結果；對單一命令寫入者的證據以可隔離公開交易或明確的時序控制為準。
- 線上環境沒有規劃用來誘發指定交易中途錯誤的公開入口；用真 MySQL 驗證公開命令提交後不分離保存與收據，保留精準故障點覆蓋缺口。既有同機與人機的完整規則未在提供的摘錄中，FE-03 驗入口及可見首輪。
- 公開只讀 members 過濾主動離開者，無法直接讀該席離開後的 lastSeenAt。保留其他仍在席者的時間與裁定／離開結果。指定隱藏欄位、內部方法或 SQL 取證均不適用。

- BE-28–37、BE-46–48 的 HTTP 首讀可能已由排程先寫。DB-06–09 隔離可直接控制的 Store 行棋、同步、離房；儲存 seam 無法驗證 HTTP 拒絕碼及接線。BE-46–48 缺獨立帶原身分的聊天交易，無法確認 POST 自身在回應前保存裁定，回應、GET、原在線及保存結果照常驗收。純等待的 Room status 亦無獨立只讀 Store 路徑，需由原 HTTP sync 的可見快照驗證。
- 排程與同步遇到資料存取失敗與跨命令的精確提交交錯，缺乏事件暫停或獨立寫入來源證據。最終裁定與時間可驗；無法把並行開始當成提交順序。過期與既有終局的重送交互作用只驗有明確合約的原收據與新快照分離，沒有沿用未文件化的錯誤優先序。
