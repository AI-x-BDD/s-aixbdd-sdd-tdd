# 四子棋線上雙人對戰｜測試規劃

本文件是 Phase 2 步驟 5 的規劃產物。案例皆待實作。路徑以 `project/` 為根。來源索引與完整公開候選見同層 [candidates.md](candidates.md)；下文逐列列明選用案例或排除依據。

## 測試範疇

納入真 MySQL 的資料存取與競合、REST 授權與操作重送、雙頁操作與原位恢復、舊回應、防止房外聊天存取及隔離本機延遲量測。FR-005 的拒絕保留原棋步與手數；FR-010 與合約 `info.description` 要求適用命令即使被拒，也要在回應前保存應有期限裁定。已終局時維持原裁定。只有同步可更新操作者在線時間。

不納入 spec.md「Out of Scope」的技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單，這些項目不在首版。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立合法雙席、棋局、已確認的棋步與雙頁操作。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用其建房、準備、一手棋及雙頁路徑，加入期限與離房控制。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用雙席及先前的同步、離房、逾期與重啟情境驗證訊息權限和保存。 |

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源（目標 spec 下） | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §2–5、O1/O5 | US1 | 瀏覽器驗收 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5、O2 | US1、US2 | 瀏覽器驗收 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3–5、O3 | US2、US3 | 瀏覽器驗收 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3–5、O4 | US3 | 瀏覽器驗收 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom/joinRoom/markReady | US1–US3 | 後端驗證 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端驗證 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom/leaveRoom、info.description | US1–US3 | 後端驗證 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage/listMessages、MessageList | US3 | 後端驗證 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1、Project Note | US1–US3 | 後端驗證 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2、Project Note | US1–US3 | 後端驗證 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3、last_seen_at | US2、US3 | 後端驗證 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4、sequence_number | US3 | 後端驗證 |

## 測試組

| 測試組 | 介面 | 層級、工具與執行命令 |
| --- | --- | --- |
| 後端驗證 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4；`mvn -f connect-four/backend/pom.xml verify`。D4 透過 HTTP GET 及同庫重啟保護持久結果。 |
| 瀏覽器驗收 | F1–F4 | Playwright Chromium；`npm --prefix connect-four/frontend run test:e2e`。狀態入口有正式公開宣告後可用 research.md §4 的 `npm --prefix connect-four/frontend test` 輔助開發，兩個延遲回應案例以可見畫面斷言。 |

來源為 `specs/001-connect-four-online/research.md` §§2–4 與 `techstack.md`。命令以專案根為起點。

## Seams

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 真頁面模式、入房表單、準備 | F1 | 原模式入口與輪替、缺欄、等候狀態及房滿提示 | 交易與收據 |
| 真頁面確認落子、棋盤與回合 | F2 | 非當前席可操作、低版本還原盤面、顯示錯誤 | 伺服器保存與背景歸因 |
| 真頁面離開、隔離、原頁重整 | F3 | 未鎖盤、錯誤認輸結果、重整掉座 | 哪個寫入者先提交 |
| 真頁面聊天 | F4 | 順序、隔離提示、文字節點與錯誤回饋 | 交易中斷點與座位雜湊 |
| createRoom / joinRoom / markReady 的 POST | B1 | 准入與準備狀態、HTTP 授權與收據重送 | 視覺和請求前的資料行為 |
| playMove 的 POST | B2 | 匹配手數、重力、非法落子、落子收據與期限效果 | 頁面狀態；沒有順序證據時的裁定寫入者 |
| syncRoom / leaveRoom 的 POST | B3 | 實際憑證映射、快照、離房和期限效果 | 已保存暫停的獨立唯讀證明 |
| sendMessage POST / listMessages GET | B4、D4 | 會籍、原文、順序、保存後首讀 | D4 直接存取與交易中途失敗點 |
| OnlineRoomStore.registerRoom/joinRoom/ready/leave，members | D1 | 隔離連線下的提交、空席、準備與成員保存 | Bearer 路由、回應格式、直接讀取收據 |
| OnlineRoomStore.play，moves/savedGame | D2 | 新棋步、提交後首讀的勝方及結果 | 直接讀取房間狀態或 UI |
| OnlineRoomStore.sync/assessRooms，members/savedGame | D2/D3、B3 | 有資格的原席更新、到期終局與有效席位時間、獨立評估 | 排程啟用及已離席時間、只有 paused 的資料寫入 |

候選鏈沿用 candidates.md「共用前提與公開候選」。Service 具名方法保留 Bearer 入參但現有摘錄不足以證立注入時鐘和隔離。領域 play/checkIn/evaluate/resign 可驗計算部分，沒有保存、請求收據及完整房間授權。createRoom/addMember/createGame/addMove 是資料寫入候選，不能代替命令交易。D2/D3 首讀是觀測。B3 同步可能寫入，不可在首讀前用作取證。定時觸發由參考程式確認，獨立評估採具名 Store 方法。可用時點見下方環境與 Fixtures。

## 測試資料與環境

- **獨立 Store**：每案新 MySQL 8.4 隔離容器 `connect_four_test`，建好該版遷移後以獨立連線提供給 Store。Store 寫入和唯讀 seam 在對應實作與遷移後可用；這個環境不啟動 HTTP context。參考 `research.md` §§3–4 的 `Connections` 及 test environment。每個資料組重建空資料庫或獨立房，跨房情境依規劃共用同一隔離庫。
- **HTTP**：獨立 MySQL、遷移及測試 HTTP 啟動後可用。固定測試配置採後端 8194、前端 5194；若跟隨參考測試環境選動態端口，前端對應同一個隔離測試服務。每案用新的隔離資料及身分。
- **時間**：UTC T0=`2026-12-13T00:00:00Z`。非期限案固定於建立局後的 T0；期限組依微秒推進。表中的 0 秒代表對手持續在線，以目標前最後一個自然可達時點同步保持年齡小於 5 秒。時間取證比對先前首讀的確切 UTC 值。5 秒和 30 秒門檻含等號。
- **期限**：兩席在 T0 建立並下一手，必要時交換先手以使後續操作者有回合資格。到目標 T0+30 秒前，B 未到期組可在接近目標時續期；設配對 10/30 時只讓仍合資格的 A 在 T0+20 秒同步，並以 members 確認基線。30/40 組於 T0+10 秒最後確認 A、於 T0+40 秒評估。除明列輪詢或同步，不加入其他請求。首次有效讀值依候選直接走 savedGame、moves、members 與有權的 B4 GET。
- **先手**：通常固定 A，雙分支時每個新房各控制 A 與 B。參考環境只摘錄固定第一席；切換到 B 的接線仍屬待開發能力。取回 seat、member ID 與房間 ID 比對，勿將例示房碼或角色當作服務生成規則。
- **雙頁**：各自獨立 Chromium BrowserContext；A 小明、B 小華，C 小美只用於房外測試。每次使用新分頁資料。正式畫面與真 API 皆到位後可執行。
- **隔離回應**：以 HTTP 回應的交付順序做控制，先由頁面呈現新版再交付舊版本／他房回應。只有能控制並證明交付順序時聲稱此競態可重現。
- **同庫重啟**：測試服務關閉再重開且接同一 MySQL。使用原分頁或原 Bearer，保留 Clock 的同一業務時間基準。
- **雙頁延遲**：本機兩前景頁、同服務、無額外網路延遲、真實前景輪詢，量測同一單調計時來源。不可用固定等待代替觀測。

- **識別與請求**：A、B、C 的高熵 Bearer 均由獨立分頁預先產生；在 HTTP 操作中明列的 A、B、C 即該分頁憑證。 R、G、K、MA、MB 為建立回應／開局快照的房間、棋局、房碼、A 與 B 會員識別。 O1、O2…為各案選用的 UUID。例如 O1=`00000000-0000-4000-8000-000000000001`，尾碼按編號換值；每個「新 O」取尚未使用的同格式 UUID。Store 專用 R/MA 是呼叫端入參，其他 API 自產識別由成功回應取得。Store tokenHash 由該角色憑證得出，requestHash 依合約和 D1 對原目標、動作、正規化輸入建立。簡寫 `…` 為 `/api/online/rooms/{R}`。所有 body 範例中的符號替換成上述實值後以 JSON 送出。

## Fixtures

| Fixture | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| Store 單席等候房 | 以 registerRoom 使用 K7M4PX、獨立 R/MA、小明、A 雜湊、O1、建房摘要與 T0。 | US1-DB-01 之後 |
| Store 雙席等候房 | Store 單席等候房上由 B joinRoom(K7M4PX, MB, 小華, B 雜湊, O2, 加入摘要, T0)。 | US1-DB-02 之後 |
| Store 空局 | Store 雙席各以 O4、O5 ready(R, 原雜湊, 操作 ID, 原摘要, T0, A 或 B 先手來源)。 | US1-DB-04 之後 |
| Store 一手局 | Store 空局由指定先手以 play(R, 原雜湊, O8, 落子摘要, G, 1, 3, T0) 建立，讀回原一手。Store 獨立 setup 需先由 play 保存一手讀回通過。 | US2-DB-01 之後 |
| 單席等候房 | A 以 O1、小明 POST /api/online/rooms，保存回傳 R、K、MA。 | US1-BE-01 之後 |
| 雙席等候房 | 在單席等候房以 B 的 O2、小華、K POST /api/online/rooms/join，保存 MB。 | US1-BE-02 之後 |
| A 已準備房 | 在雙席等候房由 A POST …/ready {operationId:O4}。 | US1-BE-03 之後 |
| HTTP 空局 | A 已準備房由 B POST …/ready {operationId:O5}；取得 G，以指定席先手。 | US1-BE-04 之後 |
| HTTP 一手局 | HTTP 空局由指定先手 POST …/moves {operationId:O8, gameId:G,turnNumber:1,columnNumber:3}。 | US1-BE-05 之後 |
| HTTP 七手直勝局 | HTTP 空局另以同具資格的兩席 A、B 交替 POST …/moves 七次，每手新 ID、G、1 至 7 手與欄序 1,2,1,2,1,2,1。 | US1-BE-06 之後 |
| 雙頁一手局 | 依 US1 雙頁旅程建房並準備，以指定先手點欄 3；確認雙頁同一手後開始下一案例。 | US1-AJ-01 之後 |
| 有一則訊息的房 | HTTP 一手局由 A POST …/messages {operationId:O9,messageText:"你好"}；B GET 同一個訊息列表，保存原收據。 | US3-BE-01 之後 |

## 測試案例

### 比對方式

`=` 與「原值、相同」比較指定欄位的值或明列的欄位集合；「保持」與動作前公開讀值比對。「恰」、「只」比較完整集合與長度，訊息及棋步也比對順序及身分。原盤比對 42 格依頂到下、從左到右的內容；棋步欄自左到右、列由底而上。「非空」要求值存在且有內容。「無／不含」要求欄位為 null、列表為空，或指定資料未出現在回應／畫面，按該案欄位與情境判定。「可用」確認按鈕能取得焦點並接受合法操作；「停用」確認不觸發落子。「≤」包含界線。「結果/勝方/手數」為逐欄比對，空勝方為 null，A、B 對應原會員 ID。競爭的可接受結果必須整組一致，個別欄位不能從不同結果拼湊。

### US1

#### US1-DB-01 建房提交原席與收據

- **類型**：TDD Slice
- **介面／seam**：D1 registerRoom/members、D2 savedGame
- **意圖**：防止以下錯誤。第二次回另一個會員識別，或首讀找不到 MA。
- **前置條件**：環境「獨立 Store」與「時間」
- **輸入**：A 以小明、測試傳入房碼 K7M4PX、呼叫端 UUID R/MA、A 雜湊、O1、建房摘要、T0 呼叫 registerRoom；再以相同七個參數呼叫一次。
- **觀測通道**：兩次 Admission；各次回傳後先讀 members(R) 與 savedGame(R)
- **預期輸出**：兩次回原 Admission 的 R、MA 及操作結果。members(R) 恰有小明、MA、未準備、T0，savedGame(R) 為空。
- **必須不變**：無。建立前沒有既有房間資料。
- **預期 Red**：第二次回另一個會員識別，或首讀找不到 MA。
- **需求依據**：FR-001 FR-015 FR-016
- **選擇依據**：[第 43 列](candidates.md#L43)、[第 165 列](candidates.md#L165)。

#### US1-DB-02 最後一個空席只確認一次

- **類型**：TDD Slice
- **介面／seam**：D1 joinRoom/members
- **意圖**：防止以下錯誤。兩個 Admission 均表示成功，或保存讀值包含兩名新訪客。
- **前置條件**：Fixture「Store 單席等候房」
- **輸入**：B 小華和 C 小美各以自己的會員 UUID、雜湊、O2/O3 與各自入房摘要，對 K7M4PX 送 joinRoom；重疊提交。
- **觀測通道**：各 Join 結果；獨立連線先讀 members(R)
- **預期輸出**：只有一個 Admission 成功；有效席位恰為 MA 與該 Admission 的會員。
- **必須不變**：A 的會員、暱稱及準備保持。
- **預期 Red**：兩個 Admission 均表示成功，或保存讀值包含兩名新訪客。
- **需求依據**：FR-002 FR-016
- **選擇依據**：[第 52 列](candidates.md#L52)。

#### US1-DB-03 單席準備不開局

- **類型**：TDD Slice
- **介面／seam**：D1 ready/members、D2 savedGame
- **意圖**：防止以下錯誤。只一席準備就已可讀到棋局。
- **前置條件**：Fixture「Store 雙席等候房」
- **輸入**：A 用自身雜湊、O4、準備摘要、T0，先手來源選 A，呼叫 ready(R, …)。
- **觀測通道**：獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：members 只有 A 為已準備。savedGame 為空。
- **必須不變**：兩個會員 ID、暱稱與顏色保持。
- **預期 Red**：只一席準備就已可讀到棋局。
- **需求依據**：FR-003
- **選擇依據**：[第 53 列](candidates.md#L53)。

#### US1-DB-04 第二席準備只保存一局

- **類型**：TDD Slice
- **介面／seam**：D1 ready、D2 savedGame
- **意圖**：防止以下錯誤。重送後 G 改變，或讀到非指定先手。
- **前置條件**：Fixture「Store 雙席等候房」
- **輸入**：先以 A 已準備、B 送 O5 建立單次；另雙席俱未準備時重疊送 A O4/B O5；各分支控制先手選 A 與選 B。成功後用 O5 重送，再以新 O6 準備。
- **觀測通道**：獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：每次房內讀回同一 G、指定先手及零手。O5 的操作結果重播一致。
- **必須不變**：房間及原兩會員識別保持。
- **預期 Red**：重送後 G 改變，或讀到非指定先手。
- **需求依據**：FR-003 FR-015 FR-016
- **選擇依據**：[第 54 列](candidates.md#L54)、[第 55 列](candidates.md#L55)、[第 167 列](candidates.md#L167)。

#### US1-BE-01 建立可邀請的等候房

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom
- **意圖**：防止以下錯誤。回應沒有可供 B 加入的房碼，或 A 未取得席位。
- **前置條件**：環境「HTTP」
- **輸入**：A POST /api/online/rooms，{operationId:O1,nickname:"小明"}。
- **觀測通道**：HTTP 回應與 headers
- **預期輸出**：201，room.status=waiting、room.code 非空、room.youMemberId=MA，members 恰有未準備的 MA，game=null。
- **必須不變**：無。建立前沒有既有房間資料。
- **預期 Red**：回應沒有可供 B 加入的房碼，或 A 未取得席位。
- **需求依據**：FR-001 US1-1
- **選擇依據**：[第 43 列](candidates.md#L43)。

#### US1-BE-02 加入原房的另一席

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。B 回到另一房，或兩席分到同一色。
- **前置條件**：Fixture「單席等候房」
- **輸入**：B POST /api/online/rooms/join，{operationId:O2,code:K,nickname:"小華"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：201，同一 R/K，恰有 MA 與 MB，各席顏色不同；members 首讀可見小明與小華。
- **必須不變**：MA 的原 ID、暱稱與席色保持。
- **預期 Red**：B 回到另一房，或兩席分到同一色。
- **需求依據**：FR-001 FR-002 US1-1
- **選擇依據**：[第 44 列](candidates.md#L44)。

#### US1-BE-03 一席準備只公開該席狀態

- **類型**：TDD Slice
- **介面／seam**：B1 markReady
- **意圖**：防止以下錯誤。只一人準備就回傳棋局。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A POST …/ready {operationId:O4}。
- **觀測通道**：HTTP 回應與 headers
- **預期輸出**：200 且 A.ready=true、B.ready=false、room.game=null。
- **必須不變**：原房及兩席身分。
- **預期 Red**：只一人準備就回傳棋局。
- **需求依據**：FR-003
- **選擇依據**：[第 53 列](candidates.md#L53)。

#### US1-BE-04 第二席準備才公開唯一空局

- **類型**：TDD Slice
- **介面／seam**：B1 markReady、D2 savedGame
- **意圖**：防止以下錯誤。第二席準備後沒有空局，或再次準備把 G 換掉。
- **前置條件**：Fixture「A 已準備房」
- **輸入**：B POST …/ready {operationId:O5}；以獨立房控制各席當先手。已開局後 A 以 O6 再準備。
- **觀測通道**：HTTP 回應與 headers；各次首讀 獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：開局回 200，42 格全空、moveCount=0、下一手 1、firstMemberId 與 currentMemberId 為指定先手。再準備不另建棋局。
- **必須不變**：同房、兩席、再準備前已開立的 G 與原先手。
- **預期 Red**：第二席準備後沒有空局，或再次準備把 G 換掉。
- **需求依據**：FR-003 US1-3
- **選擇依據**：[第 54 列](candidates.md#L54)、[第 55 列](candidates.md#L55)。

#### US1-BE-05 合法落子依重力且只換手一次

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D2 moves/savedGame
- **意圖**：防止以下錯誤。第二手回列 1，或對手沒有取得下個回合。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 第 1 手欄 3，B 第 2 手同欄。另兩個新空局分由 A 第 1 手送欄 1、7。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：各 200。欄 3 的落點列為 1、2，色為 A、B，手數依序 1、2；輪到 B、A。欄 1 與 7 的落點各為底列。
- **必須不變**：第二手後第一手的欄、列及色保持；原 G 和先手保持。
- **預期 Red**：第二手回列 1，或對手沒有取得下個回合。
- **需求依據**：FR-004 FR-005 US1-4
- **選擇依據**：[第 58 列](candidates.md#L58)、[第 63 列](candidates.md#L63)。

#### US1-BE-06 第七手直向四子才保存連四

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D2 savedGame
- **意圖**：防止以下錯誤。只下到第 6 手便終局，或第 7 手後仍可落子。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A/B 交替依序 POST …/moves，欄序 1,2,1,2,1,2,1，每手不同操作 ID、同 G、手數 1 到 7。第 6 手後先讀再送第 7 手。
- **觀測通道**：HTTP 回應與 headers；第 6、7 手各自 獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：第 6 手後仍 in_progress；第 7 手為欄 1 列 4，connect_four、A 勝，終局回合欄位為 null。
- **必須不變**：前六手的順序、欄位與 G。
- **預期 Red**：只下到第 6 手便終局，或第 7 手後仍可落子。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 65 列](candidates.md#L65)。

#### US1-BE-07 空白暱稱不得建房

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201 並已取得房碼。
- **前置條件**：環境「HTTP」
- **輸入**：A 建房 {operationId:O1,nickname:"  "}。
- **觀測通道**：HTTP 回應與 headers
- **預期輸出**：400 INVALID_NICKNAME，提示暱稱。
- **必須不變**：無。建立前沒有既有房間資料。
- **預期 Red**：201 並已取得房碼。
- **需求依據**：FR-001
- **選擇依據**：[第 45 列](candidates.md#L45)。

#### US1-BE-08 空白暱稱不得入房

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201，空白暱稱占位。
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 加入 {operationId:O2,code:K,nickname:"  "}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：400 INVALID_NICKNAME，提示暱稱。
- **必須不變**：仍僅 A。
- **預期 Red**：201，空白暱稱占位。
- **需求依據**：FR-001
- **選擇依據**：[第 45 列](candidates.md#L45)。

#### US1-BE-09 空白房碼不得入房

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201 並取得新席。
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 加入 {operationId:O2,code:"",nickname:"小華"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：400，INVALID_ROOM_CODE 或 INVALID_REQUEST，無可用房碼。
- **必須不變**：仍僅 A。
- **預期 Red**：201 並取得新席。
- **需求依據**：FR-001
- **選擇依據**：[第 46 列](candidates.md#L46)。

#### US1-BE-10 未分配房碼不得入房

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201 並回一個會員 ID。
- **前置條件**：環境「HTTP」的空資料庫
- **輸入**：C 加入 {operationId:O3,code:"K7M4PX",nickname:"小美"}。
- **觀測通道**：HTTP 回應與 headers
- **預期輸出**：404 ROOM_NOT_FOUND。
- **必須不變**：空資料庫中無既有房。
- **預期 Red**：201 並回一個會員 ID。
- **需求依據**：FR-002 US1-2
- **選擇依據**：[第 47 列](candidates.md#L47)。

#### US1-BE-11 房滿不得占第三席

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201，或 MA/MB 遭替換。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：C 加入 {operationId:O3,code:K,nickname:"小美"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：原席恰為 MA、MB。
- **預期 Red**：201，或 MA/MB 遭替換。
- **需求依據**：FR-002 US1-2
- **選擇依據**：[第 49 列](candidates.md#L49)。

#### US1-BE-12 同憑證的新加入命令不得再占席

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom 或 joinRoom（依輸入）
- **意圖**：防止以下錯誤。201 並以新會員 ID 確認。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：B 加入 {operationId:O7,code:K,nickname:"小華"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：409 ALREADY_JOINED。
- **必須不變**：原 MB 與原席保持。
- **預期 Red**：201 並以新會員 ID 確認。
- **需求依據**：FR-016
- **選擇依據**：[第 51 列](candidates.md#L51)。

#### US1-BE-13 兩名訪客不得同時取得末席

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。兩個 HTTP 呼叫都回 201，或任一覆蓋 MA。
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 小華用 O2 與 C 小美用 O3，同時 POST /join，各用同一 K 與自己的 Bearer。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：恰一個 201，另一個 409 ROOM_FULL；members 恰為 MA 與成功方。
- **必須不變**：MA 的 ID、暱稱及席色保持。
- **預期 Red**：兩個 HTTP 呼叫都回 201，或任一覆蓋 MA。
- **需求依據**：FR-002 FR-016
- **選擇依據**：[第 52 列](candidates.md#L52)。

#### US1-BE-14 等候房離開後釋席並可補位

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom、B1 joinRoom、D1 members
- **意圖**：防止以下錯誤。C 入房前仍有 B，或 A 的 ready 仍為 true。
- **前置條件**：Fixture「A 已準備房」
- **輸入**：B POST …/leave {operationId:O7}；先讀 members；C POST /join {operationId:O8,code:K,nickname:"小美"}。
- **觀測通道**：HTTP 回應與 headers；每次回應後 獨立連線先讀 members(R)
- **預期輸出**：離房回 200 且 room=null；首讀僅 A 且未準備。C 回 201，與 A 同房且獲原空席。
- **必須不變**：原 R/K、A 的會員 ID、暱稱和座色。
- **預期 Red**：C 入房前仍有 B，或 A 的 ready 仍為 true。
- **需求依據**：FR-007 US1-7
- **選擇依據**：[第 56 列](candidates.md#L56)。

#### US1-BE-15 最後一席離開後舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom、B1 joinRoom、D1 members
- **意圖**：防止以下錯誤。重用原 K 後收到 201。
- **前置條件**：Fixture「單席等候房」
- **輸入**：A POST …/leave {operationId:O7}；B POST /join {operationId:O2,code:K,nickname:"小華"}。
- **觀測通道**：HTTP 回應與 headers；離房回應後 獨立連線先讀 members(R)
- **預期輸出**：離房 200、room=null，members 空；加入回 404 ROOM_NOT_FOUND。
- **必須不變**：已持有的邀請值 K 用於後續請求。
- **預期 Red**：重用原 K 後收到 201。
- **需求依據**：FR-002 FR-007 US1-7
- **選擇依據**：[第 48 列](candidates.md#L48)、[第 57 列](candidates.md#L57)。

#### US1-BE-16 非當前席不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。B 第 1 手被接受。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 WRONG_TURN；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：B 第 1 手被接受。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 59 列](candidates.md#L59)。

#### US1-BE-17 舊手數不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。盤面增加第 2 手。
- **前置條件**：Fixture「HTTP 一手局」
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 STALE_TURN；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：盤面增加第 2 手。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 60 列](candidates.md#L60)。

#### US1-BE-18 外局識別不能落在本房

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。任一局出現第 1 手。
- **前置條件**：從 Fixture「HTTP 空局」建立；附加前提為HTTP 空局與另一獨立空局。
- **輸入**：A POST …/moves {operationId:新 O,gameId:另一局 G,turnNumber:1,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 STALE_TURN；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：任一局出現第 1 手。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 61 列](candidates.md#L61)。

#### US1-BE-19 滿欄不得加入第七顆棋

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。讀到第 7 手欄 3。
- **前置條件**：從 Fixture「HTTP 空局」建立；附加前提為HTTP 空局，交替下欄 3 六手。
- **輸入**：A POST …/moves {operationId:新 O,gameId:G,turnNumber:7,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 COLUMN_FULL；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：讀到第 7 手欄 3。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 62 列](candidates.md#L62)。

#### US1-BE-20 封閉欄界線之外的落子

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。有一個越界請求回 200。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A POST …/moves {operationId:新 O,gameId:G,turnNumber:1,columnNumber:0、8（各在獨立房）}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：400 INVALID_COLUMN 或 INVALID_REQUEST；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：有一個越界請求回 200。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 63 列](candidates.md#L63)。

#### US1-BE-21 未開局不得落子

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。等候房出現棋局或棋步。
- **前置條件**：從 Fixture「雙席等候房」建立；附加前提為雙席等候房與另一獨立空局。
- **輸入**：A POST …/moves {operationId:新 O,gameId:另一局 G,turnNumber:1,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 GAME_UNAVAILABLE 或 STALE_TURN；回應拒絕該手。
- **必須不變**：原房無棋局，另一局仍空盤。
- **預期 Red**：等候房出現棋局或棋步。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 64 列](candidates.md#L64)。

#### US1-BE-22 終局後不得再落子

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 保存讀取
- **意圖**：防止以下錯誤。保存第 8 手。
- **前置條件**：Fixture「HTTP 七手直勝局」
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:8,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：409 GAME_FINISHED；回應拒絕該手。
- **必須不變**：原棋步、棋局 ID、先手及原結果；涉及第二房時該局也不變。
- **預期 Red**：保存第 8 手。
- **需求依據**：FR-005 US1-5
- **選擇依據**：[第 64 列](candidates.md#L64)。

#### US1-BE-23 橫連四的最後一手

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 savedGame
- **意圖**：防止以下錯誤。最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 先手，A/B 交替送新 ID，棋序為 2,5,4,2,3,7,1；依序送至倒數一手並保存，最後送下一手。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：倒數一手已確認且 in_progress。最後一手 200，第 7 手 A，底列欄 1–4；末手手數等於序列長度，currentMemberId 與 turnNumber 均為 null；勝局結果為 connect_four。
- **必須不變**：既有前綴棋步、先手與身份保持。
- **預期 Red**：最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 66 列](candidates.md#L66)、[第 78 列](candidates.md#L78)。

#### US1-BE-24 右上斜連四的最後一手

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 savedGame
- **意圖**：防止以下錯誤。最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 先手，A/B 交替送新 ID，棋序為 6,6,1,7,7,7,4,5,6,3,5,3,7；依序送至倒數一手並保存，最後送下一手。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：倒數一手已確認且 in_progress。最後一手 200，第 13 手 A，最後落欄 7 列 4；末手手數等於序列長度，currentMemberId 與 turnNumber 均為 null；勝局結果為 connect_four。
- **必須不變**：既有前綴棋步、先手與身份保持。
- **預期 Red**：最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 66 列](candidates.md#L66)、[第 79 列](candidates.md#L79)。

#### US1-BE-25 右下斜連四的最後一手

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 savedGame
- **意圖**：防止以下錯誤。最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 先手，A/B 交替送新 ID，棋序為 5,2,6,7,2,3,2,3,2,4,3,3,4；依序送至倒數一手並保存，最後送下一手。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：倒數一手已確認且 in_progress。最後一手 200，第 13 手 A，最後落欄 4 列 2；末手手數等於序列長度，currentMemberId 與 turnNumber 均為 null；勝局結果為 connect_four。
- **必須不變**：既有前綴棋步、先手與身份保持。
- **預期 Red**：最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 66 列](candidates.md#L66)、[第 80 列](candidates.md#L80)。

#### US1-BE-26 滿盤和局的最後一手

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 savedGame
- **意圖**：防止以下錯誤。最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 先手，A/B 交替送新 ID，棋序為 2,6,5,2,3,4,7,3,2,2,3,3,4,3,5,7,2,4,7,3,2,5,5,7,7,7,1,1,4,6,6,5,1,1,1,6,6,6,5,1,4,4；依序送至倒數一手並保存，最後送下一手。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：倒數一手已確認且 in_progress。最後一手 200，第 42 手，draw，勝方空；末手手數等於序列長度，currentMemberId 與 turnNumber 均為 null；勝局結果為 connect_four。
- **必須不變**：既有前綴棋步、先手與身份保持。
- **預期 Red**：最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 66 列](candidates.md#L66)、[第 81 列](candidates.md#L81)。

#### US1-BE-27 滿盤同時連四的最後一手

- **類型**：TDD Slice
- **介面／seam**：B2 playMove／D2 savedGame
- **意圖**：防止以下錯誤。最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 先手，A/B 交替送新 ID，棋序為 1,4,2,5,7,5,7,2,5,4,2,5,1,7,6,1,1,7,2,6,6,3,3,7,2,3,4,2,3,1,6,1,6,6,3,3,5,4,7,4,5,4；依序送至倒數一手並保存，最後送下一手。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：倒數一手已確認且 in_progress。最後一手 200，第 42 手 B，connect_four，最後落欄 4 列 6；末手手數等於序列長度，currentMemberId 與 turnNumber 均為 null；勝局結果為 connect_four。
- **必須不變**：既有前綴棋步、先手與身份保持。
- **預期 Red**：最後一手後仍 in_progress，或棋序的指定勝負被改成其他結果。
- **需求依據**：FR-006 US1-6
- **選擇依據**：[第 66 列](candidates.md#L66)、[第 82 列](candidates.md#L82)。

#### US1-BE-28 開局與終局不再分配舊位

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。201，C 取得房內座位。
- **前置條件**：Fixture「HTTP 空局」及「HTTP 七手直勝局」各一房
- **輸入**：C 各用原房碼送 {operationId:新 O,code:K,nickname:"小美"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：均拒絕，409 ROOM_UNAVAILABLE 或 ROOM_FULL（兩席仍滿時）；不給 C 原席。
- **必須不變**：MA、MB、原棋步與結果保持。
- **預期 Red**：201，C 取得房內座位。
- **需求依據**：FR-002 FR-011
- **選擇依據**：[第 50 列](candidates.md#L50)。

#### US1-BE-29 建房命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：環境「HTTP」
- **輸入**：A POST /api/online/rooms {operationId:O9,nickname:"小明"}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：兩次已完成結果均為 201，重送原收據的原操作欄位相等；原 R、MA 與房碼。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016
- **選擇依據**：[第 165 列](candidates.md#L165)。

#### US1-BE-30 建房提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B1 createRoom
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：環境「HTTP」；環境「同庫重啟」
- **輸入**：A POST /api/online/rooms {operationId:O9,nickname:"小明"}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：回原 201 與原收據，原 R、MA 與房碼。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US1-BE-31 加入命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：Fixture「單席等候房」
- **輸入**：B POST /api/online/rooms/join {operationId:O9,code:K,nickname:"小華"}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：兩次已完成結果均為 201，重送原收據的原操作欄位相等；原 R、MB 與僅一次入房。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016
- **選擇依據**：[第 166 列](candidates.md#L166)。

#### US1-BE-32 加入提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：Fixture「單席等候房」；環境「同庫重啟」
- **輸入**：B POST /api/online/rooms/join {operationId:O9,code:K,nickname:"小華"}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：回原 201 與原收據，原 R、MB 與僅一次入房。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US1-BE-33 準備命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B1 markReady
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：Fixture「A 已準備房」
- **輸入**：B POST …/ready {operationId:O9}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：兩次已完成結果均為 200，重送原收據的原操作欄位相等；同一 G 與先手。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016
- **選擇依據**：[第 167 列](candidates.md#L167)。

#### US1-BE-34 準備提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B1 markReady
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：Fixture「A 已準備房」；環境「同庫重啟」
- **輸入**：B POST …/ready {operationId:O9}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：回原 200 與原收據，同一 G 與先手。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US1-BE-35 落子命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A POST …/moves {operationId:O9,gameId:G,turnNumber:1,columnNumber:3}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：兩次已完成結果均為 200，重送原收據的原操作欄位相等；只保存第 1 手欄 3、換手一次。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016 SC-003
- **選擇依據**：[第 168 列](candidates.md#L168)。

#### US1-BE-36 落子提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：Fixture「HTTP 空局」；環境「同庫重啟」
- **輸入**：A POST …/moves {operationId:O9,gameId:G,turnNumber:1,columnNumber:3}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：回原 200 與原收據，只保存第 1 手欄 3、換手一次。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US1-BE-37 落子成功晚重送保留原步並回當前盤

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。收據變成第 2 手或保存第 3 手。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：A 送 O9 第 1 手欄 3 並丟棄已提交回應；B 用 O10 確認第 2 手欄 4；A 重送 O9 原請求。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：200，收據仍為第 1 手欄 3，room 最新棋步有兩手、下一手 A。
- **必須不變**：第一、二手的識別及位置。
- **預期 Red**：收據變成第 2 手或保存第 3 手。
- **需求依據**：FR-004 FR-015 FR-016
- **選擇依據**：[第 169 列](candidates.md#L169)。

#### US1-BE-38 同一席對單一手數的不同操作只能提交其一

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。兩筆成功，或後續欄位覆蓋第一筆。
- **前置條件**：Fixture「HTTP 空局」；A 為先手
- **輸入**：A 以 O9 和 O10 同時送第 1 手欄 3、4；另各房在首筆確認後才送另一筆，各測順序。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：恰一個 200；另 409 WRONG_TURN 或 STALE_TURN，首讀只有已確認的一手；有先後證據時必須與該次第一個命令相符。
- **必須不變**：原棋局 ID、先手，已完成的第一筆。
- **預期 Red**：兩筆成功，或後續欄位覆蓋第一筆。
- **需求依據**：FR-005 FR-016
- **選擇依據**：[第 170 列](candidates.md#L170)。

#### US1-BE-39 重播落子的原拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。第二次換成 STALE_TURN 或正式接受。
- **前置條件**：Fixture「HTTP 空局」
- **輸入**：B 以 O9 送第 1 手欄 3 被拒；A 以 O10 下第 1 手欄 4；B 重送 O9。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：兩次皆 409 WRONG_TURN。
- **必須不變**：A 的第一手；沒有 B 的新棋步。
- **預期 Red**：第二次換成 STALE_TURN 或正式接受。
- **需求依據**：FR-005 FR-016
- **選擇依據**：[第 174 列](candidates.md#L174)。

#### US1-BE-40 重播加入的原拒絕

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom
- **意圖**：防止以下錯誤。第二次回 201。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：C 以 O9 加入房滿房被拒；B 正常離房，C 重送同一 O9。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 members(R)
- **預期輸出**：兩次皆 409 ROOM_FULL。
- **必須不變**：C 重送前空出的席仍空。
- **預期 Red**：第二次回 201。
- **需求依據**：FR-002 FR-016
- **選擇依據**：[第 174 列](candidates.md#L174)。

#### US1-BE-41 同一操作 ID 改欄位應衝突

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、B3 leaveRoom
- **意圖**：防止以下錯誤。重用 O9 的另一個合法目標也確認成功。
- **前置條件**：Fixture「HTTP 空局」；A 以 O9 完成欄 3 第 1 手，另一房 A 為先手
- **輸入**：A 對原 R、G 改為欄 4，仍用第 1 手 O9。另各自讓兩筆初次使用同一鍵重疊。
- **觀測通道**：HTTP 回應與 headers；兩房 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：順序組回 409 OPERATION_CONFLICT；重疊最多一方提交，第二方不留業務效果。
- **必須不變**：已接受交易的原收據、未取得鍵的操作不改兩房狀態。
- **預期 Red**：重用 O9 的另一個合法目標也確認成功。
- **需求依據**：FR-016
- **選擇依據**：欄位變更在順序組與過時條件重疊，精確錯誤映射依合約的操作衝突規則；重疊組保留仍可競爭的情境。 [第 175 列](candidates.md#L175)。

#### US1-BE-42 同一操作 ID 改目標應衝突

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、B3 leaveRoom
- **意圖**：防止以下錯誤。重用 O9 的另一個合法目標也確認成功。
- **前置條件**：Fixture「HTTP 空局」；A 以 O9 完成欄 3 第 1 手，另一房 A 為先手
- **輸入**：A 以另一房的 G 和 R、同樣第 1 手欄 3、同 O9。另各自讓兩筆初次使用同一鍵重疊。
- **觀測通道**：HTTP 回應與 headers；兩房 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：順序組回 409 OPERATION_CONFLICT；重疊最多一方提交，第二方不留業務效果。
- **必須不變**：已接受交易的原收據、未取得鍵的操作不改兩房狀態。
- **預期 Red**：重用 O9 的另一個合法目標也確認成功。
- **需求依據**：FR-016
- **選擇依據**：欄位變更在順序組與過時條件重疊，精確錯誤映射依合約的操作衝突規則；重疊組保留仍可競爭的情境。 [第 175 列](candidates.md#L175)。

#### US1-BE-43 同一操作 ID 改命令應衝突

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、B3 leaveRoom
- **意圖**：防止以下錯誤。重用 O9 的另一個合法目標也確認成功。
- **前置條件**：Fixture「HTTP 空局」；A 以 O9 完成欄 3 第 1 手，另一房 A 為先手
- **輸入**：A 改以 O9 送有效的 …/leave {operationId:O9}。另各自讓兩筆初次使用同一鍵重疊。
- **觀測通道**：HTTP 回應與 headers；兩房 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：順序組回 409 OPERATION_CONFLICT；重疊最多一方提交，第二方不留業務效果。
- **必須不變**：已接受交易的原收據、未取得鍵的操作不改兩房狀態。
- **預期 Red**：重用 O9 的另一個合法目標也確認成功。
- **需求依據**：FR-016
- **選擇依據**：欄位變更在順序組與過時條件重疊，精確錯誤映射依合約的操作衝突規則；重疊組保留仍可競爭的情境。 [第 175 列](candidates.md#L175)。

#### US1-BE-44 兩房同時爭同一收據鍵

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D1/D2
- **意圖**：防止以下錯誤。兩房各有第 1 手，或雙建房均回 201。
- **前置條件**：Fixture「HTTP 空局」兩房，共用同一 A Bearer，各自為先手
- **輸入**：兩房各用 O9 送第 1 手欄 3；另以相同 A、O9 在新資料庫並行 POST /api/online/rooms，小明與改名後小林分別建房。
- **觀測通道**：HTTP 回應與 headers；兩房 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：各組恰一成功；另一 409 OPERATION_CONFLICT；兩房首讀只有成功方有第 1 手；建房重送兩原請求仍各自回原成功和衝突。
- **必須不變**：兩房各自 ID，敗方既有棋盤保持空。
- **預期 Red**：兩房各有第 1 手，或雙建房均回 201。
- **需求依據**：FR-016
- **選擇依據**：建房敗方孤立房的獨立枚舉無公開入口，見 R6。 [第 180 列](candidates.md#L180)。

#### US1-BE-45 同操作 ID 可分屬不同憑證

- **類型**：TDD Slice
- **介面／seam**：B1 markReady
- **意圖**：防止以下錯誤。B 讀到 A 的收據，且未準備第二席。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A、B 都在各自 Bearer 下送 …/ready {operationId:O9}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：各 200、各自 memberId 的收據，第二席完成才開一局。
- **必須不變**：兩原會員識別與房碼。
- **預期 Red**：B 讀到 A 的收據，且未準備第二席。
- **需求依據**：FR-003 FR-016
- **選擇依據**：[第 176 列](candidates.md#L176)。

#### US1-BE-46 準備拒絕無權身分

- **類型**：TDD Slice
- **介面／seam**：B1 markReady
- **意圖**：防止以下錯誤。房外身分收到房間或擁有一筆已確認命令。
- **前置條件**：Fixture「A 已準備房」；另連到同房已離席的舊憑證與自己有獨立身分的 C。落子固定真 G 與當前手數，仍有效另一原席為當前席。
- **輸入**：對 …/ready 分別用缺失 Bearer、C 原 Bearer、已離席者舊 Bearer；送 {operationId:O9}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：依序為 401 UNAUTHORIZED、兩種 403 房內授權拒絕。拒絕不含房間快照、原棋或聊天。
- **必須不變**：原有效席位、原棋步與原結果；發訊組的原訊息序不變。
- **預期 Red**：房外身分收到房間或擁有一筆已確認命令。
- **需求依據**：FR-011 FR-016
- **選擇依據**：[第 177 列](candidates.md#L177)。

#### US1-BE-47 落子拒絕無權身分

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。房外身分收到房間或擁有一筆已確認命令。
- **前置條件**：Fixture「HTTP 空局」；另連到同房已離席的舊憑證與自己有獨立身分的 C。落子固定真 G 與當前手數，仍有效另一原席為當前席。
- **輸入**：對 …/moves 分別用缺失 Bearer、C 原 Bearer、已離席者舊 Bearer；送 {operationId:O9,gameId:G,turnNumber:1,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：依序為 401 UNAUTHORIZED、兩種 403 房內授權拒絕。拒絕不含房間快照、原棋或聊天。
- **必須不變**：原有效席位、原棋步與原結果；發訊組的原訊息序不變。
- **預期 Red**：房外身分收到房間或擁有一筆已確認命令。
- **需求依據**：FR-011 FR-016
- **選擇依據**：[第 177 列](candidates.md#L177)。

#### US1-BE-48 線上回應禁用快取並保護憑證

- **類型**：TDD Slice
- **介面／seam**：B1–B4 的 HTTP 回應
- **意圖**：防止以下錯誤。成功或拒絕回應含任一發送端 Bearer，或回應允許快取。
- **前置條件**：環境「HTTP」；於各命令具備對應合法房及房外 Bearer
- **輸入**：用前述 B1–B4 路徑及各命令具體有效 body 送成功、相同 ID 重送、同步、聊天 GET 與缺 Bearer 的拒絕。
- **觀測通道**：HTTP 回應與 headers
- **預期輸出**：所有回應皆禁用快取，body 與 headers 都不回傳測試 Bearer；無權拒絕只有錯誤資料與可理解提示。
- **必須不變**：各重送前已確認的原收據或原業務結果。
- **預期 Red**：成功或拒絕回應含任一發送端 Bearer，或回應允許快取。
- **需求依據**：FR-011 FR-013 FR-016
- **選擇依據**：[第 181 列](candidates.md#L181)。

#### US1-BE-49 開局後重送原加入取得原會員

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom、D1 members
- **意圖**：防止以下錯誤。因房已開變成 409 ROOM_UNAVAILABLE，或配置新會員。
- **前置條件**：Fixture「HTTP 空局」；保存 B 入房原 O2 與 K
- **輸入**：B 重送 POST /api/online/rooms/join {operationId:O2,code:K,nickname:"小華"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：201 原收據、原 MB，成功快照可含已建立 G。
- **必須不變**：原兩個席位及既有 G。
- **預期 Red**：因房已開變成 409 ROOM_UNAVAILABLE，或配置新會員。
- **需求依據**：FR-001 FR-003 FR-016
- **選擇依據**：[第 166 列](candidates.md#L166)。

#### US1-AJ-01 雙頁建房、同局準備並七手直勝

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2、B1/B2/B3
- **意圖**：雙頁建房、同局準備並七手直勝。
- **前置條件**：環境「雙頁」與「時間」，先手指定 A
- **輸入**：
  1. A 選「線上雙人」，輸入「小明」，按「建立房間」；B 同一路徑以「小華」與畫面房碼按「加入房間」。
  2. A、B 依序按「準備」。
  3. A 與 B 交替依序按欄 1、2、1、2、1、2。
  4. A 按欄 1 完成第 7 手。
- **觀測通道**：各步的真實 HTTP 與使用者頁面可見狀態
- **預期輸出**：
  1. 兩頁同 K，各顯示小明與小華的座位。
  2. 兩頁同 G、空盤與 A 先手，僅 A 可落子。
  3. 逐手比較兩頁棋盤及已確認手數；第 6 手後仍為 A 回合。
  4. 兩頁同為第 7 手、A 勝且所有落子欄停用。
- **必須不變**：依各步的逐項輸出比對既有房間、順序或盤面。
- **需求依據**：FR-001 FR-003 FR-004 FR-005 FR-006 US1-1 US1-3 US1-4 US1-6 SC-001
- **選擇依據**：[第 65 列](candidates.md#L65)。

#### US1-FE-01 空白暱稱顯示欄位提示

- **類型**：TDD Slice
- **介面／seam**：F1
- **意圖**：防止以下錯誤。進入等候畫面。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：暱稱輸入兩個空格後按「建立房間」；另以有效 K 按「加入房間」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：顯示「請輸入暱稱」，停留入房表單。
- **必須不變**：房碼輸入值。
- **預期 Red**：進入等候畫面。
- **需求依據**：FR-001
- **選擇依據**：[第 45 列](candidates.md#L45)。

#### US1-FE-02 缺房碼顯示提示

- **類型**：TDD Slice
- **介面／seam**：F1
- **意圖**：防止以下錯誤。未提示缺房碼。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：填「小華」，房碼留空，按「加入房間」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：顯示「請輸入房碼」。
- **必須不變**：暱稱仍為小華。
- **預期 Red**：未提示缺房碼。
- **需求依據**：FR-001
- **選擇依據**：[第 46 列](candidates.md#L46)。

#### US1-FE-03 無法加入的原因可見

- **類型**：TDD Slice
- **介面／seam**：F1
- **意圖**：防止以下錯誤。房滿與無效碼均沒有對應提示。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：C 用雙席等候房 K、已關閉房的 K 各按「加入房間」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：各顯示「房間已滿」、「找不到房間，或房碼已失效」。
- **必須不變**：原等候房的兩席。
- **預期 Red**：房滿與無效碼均沒有對應提示。
- **需求依據**：FR-002 US1-2
- **選擇依據**：[第 49 列](candidates.md#L49)。

#### US1-FE-04 同房低版本不得還原舊盤

- **類型**：TDD Slice
- **介面／seam**：F2
- **意圖**：防止以下錯誤。畫面退回一手或改到 B 回合。
- **前置條件**：環境「隔離回應」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：先交付同房 revision 9 的兩手（3、3），確認輪到 A；再交付 revision 8 的一手（3）。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：仍顯示兩手且僅 A 可按欄 3。
- **必須不變**：revision 9 的盤面、手數及回合。
- **預期 Red**：畫面退回一手或改到 B 回合。
- **需求依據**：FR-004 US1-4
- **選擇依據**：[第 67 列](candidates.md#L67)。

#### US1-FE-05 前一房的回應不得切回舊房

- **類型**：TDD Slice
- **介面／seam**：F1/F2
- **意圖**：防止以下錯誤。舊房兩手棋出現在目前頁。
- **前置條件**：環境「隔離回應」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：切到目前 K、R 的空局 revision 2，再交付舊房 revision 9 的兩手快照。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：目前房碼與空盤保留。
- **必須不變**：目前房間及其空局。
- **預期 Red**：舊房兩手棋出現在目前頁。
- **需求依據**：FR-004
- **選擇依據**：[第 68 列](candidates.md#L68)。

#### US1-FE-06 同機雙人維持基本玩法

- **類型**：TDD Slice
- **介面／seam**：F1/F2
- **意圖**：防止以下錯誤。第二手仍下第一方顏色。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：按「同機雙人」，依序落欄 1、2，再回模式選單。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：底列欄 1、2 異色輪替，可回模式選單。
- **必須不變**：第一枚棋在第二手後留於欄 1。
- **預期 Red**：第二手仍下第一方顏色。
- **需求依據**：FR-017 US1-8
- **選擇依據**：[第 69 列](candidates.md#L69)。

#### US1-FE-07 人機對戰讓電腦完成一手

- **類型**：TDD Slice
- **介面／seam**：F1/F2
- **意圖**：防止以下錯誤。電腦回合仍能代電腦落子。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：按「人機對戰」，選欄 1，等待電腦走棋完成，再回模式選單。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：顯示兩個席位，電腦回合停用輸入，完成後回到玩家回合，模式選單可達。
- **必須不變**：玩家第 1 手保持。
- **預期 Red**：電腦回合仍能代電腦落子。
- **需求依據**：FR-017 US1-8
- **選擇依據**：[第 70 列](candidates.md#L70)。

#### US1-FE-08 線上畫面保有指定樣式與可操作欄

- **類型**：TDD Slice
- **介面／seam**：F1/F2
- **意圖**：防止以下錯誤。窄版焦點無法到達合法欄，或缺指定棋色。
- **前置條件**：環境「雙頁」；若需要房間，以真實公開操作或該環境指定回應建立。
- **輸入**：在空局分別令視窗為 1280×800 與 390×844，以鍵盤聚焦欄 1；依 A/B 順序各下欄 1、2。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：背景 #0B1630，棋色 #F76472/#FFD15C，使用 UI §2 字族；語意可聚焦欄位與回合提示，窄版座位、聊天在棋盤後。
- **必須不變**：切換視窗時同房同盤同回合。
- **預期 Red**：窄版焦點無法到達合法欄，或缺指定棋色。
- **需求依據**：FR-018 US1-8
- **選擇依據**：[第 71 列](candidates.md#L71)。

#### US1-NV-01 本機每手確認後兩秒內同步

- **類型**：NFR 驗證
- **介面／seam**：F2、B2/B3
- **意圖**：防止本機對手頁面未在門檻內顯示已確認落子與回合。
- **前置條件**：環境「雙頁延遲」；兩人在線，A 先手，各輪新建同房空局。
- **量測步驟**：10 局皆依序操作欄 1、2、1、2、1、2 共 60 手。對每手從落子成功回應被提交頁確認起，到對手頁同時出現該手與新回合為止，使用同一單調時計記錄。
- **觀測通道**：B2 成功確認與對手頁可見棋子、手數、回合。
- **通過門檻**：60 筆每筆 ≤ 2 秒；對手缺任一項或超時即失敗。
- **執行時機**：US1 的雙頁旅程與前端案例完成後；驗收環境備妥後執行。
- **需求依據**：NFR-001 SC-002
- **選擇依據**：[第 72 列](candidates.md#L72)。

### US2

#### US2-DB-01 Store 可保存指定先手的一手

- **類型**：TDD Slice
- **介面／seam**：D1/D2 play、moves/savedGame
- **意圖**：防止以下錯誤。回應成功但獨立連線讀不到第 1 手。
- **前置條件**：Fixture「Store 空局」
- **輸入**：指定席以 R、原憑證雜湊、O8、落子摘要、G、第 1 手、欄 3 與 T0 呼叫 play。
- **觀測通道**：獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：回傳已落欄 3 底列、手數 1；首讀恰一筆 turn=1、column=3，仍 in_progress。
- **必須不變**：原 G、先手及兩席時間。
- **預期 Red**：回應成功但獨立連線讀不到第 1 手。
- **需求依據**：FR-005 FR-015
- **選擇依據**：[第 58 列](candidates.md#L58)。

#### US2-DB-02 獨立評估依時間保存裁定

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3 assessRooms(Clock)
- **意圖**：防止以下錯誤。0/30 下評估後仍讀到 in_progress，或 10/30 提前判 A 勝。
- **前置條件**：Fixture「Store 一手局」與環境「期限」
- **輸入**：由 Store 單獨評估，依下方資料組固定 A/B 年齡；每組首次 assessRooms 後獨立連線首讀。
- **觀測通道**：獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A/B 年齡 0/4.999999、0/5、0/5.000001、10/30 秒均無終局，0/30、0/30.000001 為 timeout、A 勝；30/30、30/40 為 void 且無勝方。原終局種類各自維持。
- **必須不變**：同房棋序與兩席 lastSeenAt。
- **預期 Red**：0/30 下評估後仍讀到 in_progress，或 10/30 提前判 A 勝。
- **需求依據**：FR-009 FR-010 FR-015 FR-016
- **選擇依據**：無公開唯讀房間 status。5 秒三組僅保護無提前終局及未續期，暫停轉換由具回應的同步與拒絕落子案例驗證。 [第 92 列](candidates.md#L92)、[第 98 列](candidates.md#L98)、[第 101 列](candidates.md#L101)、[第 104 列](candidates.md#L104)、[第 105 列](candidates.md#L105)。

#### US2-DB-03 獨立同步保存有資格者的返回

- **類型**：TDD Slice
- **介面／seam**：D2/D3 sync(R,tokenHash,Clock)
- **意圖**：防止以下錯誤。B 存留舊時間，或在 A 尚暫離時回 playing。
- **前置條件**：Fixture「Store 一手局」與環境「期限」
- **輸入**：B 年齡 29.999999，A 年齡分別 0、10。B 以原雜湊同步；對 10/29.999999 組，先讀再由 A 同步。另測 A 年齡 10、B 年齡 30 時由 A 同步。對 0/29.999999 組在讀到 B 已續期後推至原門檻並評估。
- **觀測通道**：sync 的 Membership/Room；各次回應後 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 時間更新到同步的固定時刻；A 在線組為 playing，A 暫離組首返為 paused、次返才 playing。逾期 B 組由 A 同步保存 timeout、A 勝。B 在原門檻前已續期組後續評估仍 in_progress。
- **必須不變**：初次 B 返回時 A 原時間保持；逾期 B 組保持 B 原時間；各組原棋序。
- **預期 Red**：B 存留舊時間，或在 A 尚暫離時回 playing。
- **需求依據**：FR-009 FR-010 FR-011 FR-015
- **選擇依據**：[第 95 列](candidates.md#L95)、[第 96 列](candidates.md#L96)、[第 103 列](candidates.md#L103)、[第 139 列](candidates.md#L139)。

#### US2-DB-04 已逾期者同步只讀且可先完成應有裁定

- **類型**：TDD Slice
- **介面／seam**：D2/D3 sync、assessRooms
- **意圖**：防止以下錯誤。B 的時間被改成現在，或第一個 0/30 的回傳後仍讀到 in_progress。
- **前置條件**：Fixture「Store 一手局」與環境「期限」
- **輸入**：各新房由 B 原雜湊在 A/B 為 0/30、0/30.000001、10/30、30/30 秒同步，另換 A 同步 30/30。對 0/30 先評估並首讀後，才讓 B 再同步。
- **觀測通道**：sync 的 Membership/Room；各次回應後 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：前兩組保存 timeout、A 勝；第三組回 paused 且保存 in_progress；雙逾期組保存 void、無勝方；先評估組終局照舊。
- **必須不變**：原兩席 lastSeenAt 和原棋序。
- **預期 Red**：B 的時間被改成現在，或第一個 0/30 的回傳後仍讀到 in_progress。
- **需求依據**：FR-010 FR-011 FR-015
- **選擇依據**：[第 99 列](candidates.md#L99)、[第 102 列](candidates.md#L102)、[第 104 列](candidates.md#L104)、[第 140 列](candidates.md#L140)。

#### US2-DB-05 落子遇對手到期，操作者在線的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 0/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席；該房無 HTTP 或排程 context。
- **輸入**：A 以 R、原憑證雜湊、新 O、原請求摘要、gameId=G, turn=2, column=3, now=T0+30秒 直呼 Store play。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-009 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 115 列](candidates.md#L115)。

#### US2-DB-06 落子遇本人到期，對手在線的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 0/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、gameId=G, turn=2, column=3, now=T0+30秒 直呼 Store play。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 116 列](candidates.md#L116)。

#### US2-DB-07 落子遇對手到期，操作者暫離可回的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 10/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席；該房無 HTTP 或排程 context。
- **輸入**：A 以 R、原憑證雜湊、新 O、原請求摘要、gameId=G, turn=2, column=3, now=T0+30秒 直呼 Store play。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-005 FR-009 FR-010
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 117 列](candidates.md#L117)。

#### US2-DB-08 落子遇本人到期，對手暫離可回的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 10/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、gameId=G, turn=2, column=3, now=T0+30秒 直呼 Store play。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-005 FR-010
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 118 列](candidates.md#L118)。

#### US2-DB-09 落子遇兩人皆到期的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 30/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、gameId=G, turn=2, column=3, now=T0+30秒 直呼 Store play。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 void/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 119 列](candidates.md#L119)。

#### US2-DB-10 離房遇對手到期，操作者在線的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 leave、members/savedGame
- **意圖**：防止以下錯誤。首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 0/30 秒；該房無 HTTP 或排程 context。
- **輸入**：A 以 R、原憑證雜湊、新 O、原請求摘要、Clock=T0+30秒 直呼 Store leave。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A 成功離席；勝方為 A。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 120 列](candidates.md#L120)。

#### US2-DB-11 離房遇本人到期，對手在線的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 leave、members/savedGame
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 0/30 秒；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、Clock=T0+30秒 直呼 Store leave。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 121 列](candidates.md#L121)。

#### US2-DB-12 離房遇對手到期，操作者暫離可回的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 leave、members/savedGame
- **意圖**：防止以下錯誤。首讀的裁定不同於 resignation/B，或命令效果與預期相反。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 10/30 秒；該房無 HTTP 或排程 context。
- **輸入**：A 以 R、原憑證雜湊、新 O、原請求摘要、Clock=T0+30秒 直呼 Store leave。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A 成功離席；勝方為 B。回應後首讀應為 resignation/B。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 resignation/B，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 122 列](candidates.md#L122)。

#### US2-DB-13 離房遇本人到期，對手暫離可回的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 leave、members/savedGame
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 10/30 秒；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、Clock=T0+30秒 直呼 Store leave。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 123 列](candidates.md#L123)。

#### US2-DB-14 離房遇兩人皆到期的隔離保存

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 leave、members/savedGame
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「Store 一手局」與環境「期限」；A/B 年齡 30/30 秒；該房無 HTTP 或排程 context。
- **輸入**：B 以 R、原憑證雜湊、新 O、原請求摘要、Clock=T0+30秒 直呼 Store leave。
- **觀測通道**：Store 回傳或公開拒絕；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 void/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：獨立 Store 隔離候選。實作需保有同房資格、回合、期限評估及原交易提交。 [第 124 列](candidates.md#L124)。

#### US2-DB-15 五秒生效後獨立 Store 的第一手拒絕

- **類型**：TDD Slice
- **介面／seam**：D2/D3 play、members/savedGame
- **意圖**：防止以下錯誤。恰五秒而尚未評估時仍保存第 2 手。
- **前置條件**：Fixture「Store 一手局」；B 先手下欄 3，A 當前手；A 在線、B 年齡在各房為 4.999999、5、5.000001 秒。無已啟動 HTTP 或獨立評估。
- **輸入**：以 R、A 雜湊、O9、對應摘要、G、2、3、各自時間直呼 play；回應或拒絕後首讀。
- **觀測通道**：獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：4.999999 秒保存新一手於欄 3，恰 5 與超過 5 秒均拒絕，維持一手與 in_progress。
- **必須不變**：原第 1 手、兩席最後確認在線時間及先手。
- **預期 Red**：恰五秒而尚未評估時仍保存第 2 手。
- **需求依據**：FR-005 FR-009 FR-010
- **選擇依據**：隔離選案。保留 HTTP 案驗請求、授權及 GAME_PAUSED 映射；這案只主張公開 Store 拒絕與首讀的可見結果。 [第 94 列](candidates.md#L94)。

#### US2-BE-01 同步在恰五秒顯示暫停

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3 保存讀取
- **意圖**：防止以下錯誤。恰 5 秒仍為 playing，或 B 時間被更新。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；B 年齡分別 4.999999、5、5.000001 秒，A 在線
- **輸入**：A 以原憑證 POST …/sync，無 body。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200；依序 playing、paused、paused，B 的 presence 為 online、away、away。棋局皆 in_progress，A 更新至目前。
- **必須不變**：原 R、會員識別、棋序及未同步席的 lastSeenAt。
- **預期 Red**：恰 5 秒仍為 playing，或 B 時間被更新。
- **需求依據**：FR-009 FR-010 US2-2
- **選擇依據**：[第 93 列](candidates.md#L93)。

#### US2-BE-02 落子遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-009 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 115 列](candidates.md#L115)。

#### US2-BE-03 落子遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 116 列](candidates.md#L116)。

#### US2-BE-04 落子遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-005 FR-009 FR-010
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 117 列](candidates.md#L117)。

#### US2-BE-05 落子遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-005 FR-010
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 118 列](candidates.md#L118)。

#### US2-BE-06 落子遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 30/30 秒；讓另一席為先手下第 1 手，令本次操作者確為下一席。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：拒絕；無新棋步。回應後首讀應為 void/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-005 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 119 列](candidates.md#L119)。

#### US2-BE-07 離房遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/leave {operationId:新 O}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A 成功離席；勝方為 A。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 120 列](candidates.md#L120)。

#### US2-BE-08 離房遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/leave {operationId:新 O}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 121 列](candidates.md#L121)。

#### US2-BE-09 離房遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。首讀的裁定不同於 resignation/B，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/leave {operationId:新 O}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A 成功離席；勝方為 B。回應後首讀應為 resignation/B。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 resignation/B，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 122 列](candidates.md#L122)。

#### US2-BE-10 離房遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/leave {operationId:新 O}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-008 FR-010
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 123 列](candidates.md#L123)。

#### US2-BE-11 離房遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 30/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/leave {operationId:新 O}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒且保留原席。回應後首讀應為 void/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 124 列](candidates.md#L124)。

#### US2-BE-12 期限前返回恢復原回合

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3 保存讀取
- **意圖**：防止以下錯誤。B 在期限前被拒或遺失原棋局。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；B 年齡恰 29.999999 秒，A 年齡分別 0、10；A 年齡 10 的房先讀 B 的返回，再由 A 同步
- **輸入**：B 以原憑證 POST …/sync，無 body。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 原會員、原棋局與回合，B 更新至目前。A 在線組回 playing；A 暫離組先 paused，A 回後 playing。
- **必須不變**：原 R、會員識別、棋序及未同步席的 lastSeenAt。
- **預期 Red**：B 在期限前被拒或遺失原棋局。
- **需求依據**：FR-009 FR-010 FR-011 US2-3 SC-004
- **選擇依據**：[第 95 列](candidates.md#L95)、[第 96 列](candidates.md#L96)、[第 139 列](candidates.md#L139)。

#### US2-BE-13 逾時原席同步不可續期

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3 保存讀取
- **意圖**：防止以下錯誤。逾期憑證 canAct=true 或來訪者 lastSeenAt 被延後。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡分別 0/30、0/30.000001、10/30、30/30 秒；另兩席均 30 時改由 A 先送。在不同房驗尚未評估與已保存終局
- **輸入**：B 以原憑證 POST …/sync，無 body。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200、來訪者 canAct=false。結果分別 timeout/A、timeout/A、in_progress/空（paused）、void/空；保存結果同回應，來訪者原時間不動。
- **必須不變**：原 R、會員識別、棋序及未同步席的 lastSeenAt。
- **預期 Red**：逾期憑證 canAct=true 或來訪者 lastSeenAt 被延後。
- **需求依據**：FR-010 FR-011 US2-4
- **選擇依據**：[第 99 列](candidates.md#L99)、[第 102 列](candidates.md#L102)、[第 104 列](candidates.md#L104)、[第 140 列](candidates.md#L140)。

#### US2-BE-14 合資格同步者在對手逾時後獲勝

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3 保存讀取
- **意圖**：防止以下錯誤。只有顯示返回卻未保存 timeout，或可回的 A 沒有續期。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；B 年齡 30，A 在線或年齡 10；各先確定 A 尚有資格
- **輸入**：A 以原憑證 POST …/sync，無 body。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200、timeout/A，A 的時間更新至目前，B 不續期；兩組均讀到已存結果。
- **必須不變**：原 R、會員識別、棋序及未同步席的 lastSeenAt。
- **預期 Red**：只有顯示返回卻未保存 timeout，或可回的 A 沒有續期。
- **需求依據**：FR-010 FR-011 US2-4
- **選擇依據**：[第 100 列](candidates.md#L100)、[第 103 列](candidates.md#L103)。

#### US2-BE-15 5 秒生效後第一個落子不得通過

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D2/D3
- **意圖**：防止以下錯誤。落子回 200 並新增第 2 手。
- **前置條件**：Fixture「HTTP 一手局」；令 B 先下一手、A 下一手；B 年齡恰 5 秒，A 在線。目標在其他評估前的條件見 R1
- **輸入**：A POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：409 GAME_PAUSED；仍一手且 in_progress。
- **必須不變**：兩席 lastSeenAt、原棋序。
- **預期 Red**：落子回 200 並新增第 2 手。
- **需求依據**：FR-005 FR-009 US2-2
- **選擇依據**：[第 94 列](candidates.md#L94)。

#### US2-BE-16 合資格的主動離開提交認輸

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom、D1/D2
- **意圖**：防止以下錯誤。離房成功卻仍 in_progress 或未釋出 B。
- **前置條件**：Fixture「HTTP 一手局」；B 分別為在線及年齡 10；A 可在線或暫離但未到期
- **輸入**：B POST …/leave {operationId:新 O}，不先送 B 的同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200；先讀只有 A 留席，resignation、A 勝。
- **必須不變**：A 會員、最後在線及既有棋步。
- **預期 Red**：離房成功卻仍 in_progress 或未釋出 B。
- **需求依據**：FR-008 FR-010 US2-1
- **選擇依據**：[第 90 列](candidates.md#L90)、[第 91 列](candidates.md#L91)。

#### US2-BE-17 只有同步更新本人在線時間

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D3 members
- **意圖**：防止以下錯誤。合法落子把 A 的時間改成 T0+4 秒。
- **前置條件**：Fixture「HTTP 一手局」；B 先下第 1 手，A/B 均於 T0 確認在線
- **輸入**：固定 T0+4 秒，A POST …/moves {operationId:新 O,gameId:G,turnNumber:2,columnNumber:3}。取證前不再送同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200 且只增加第 2 手；A/B 的 lastSeenAt 為 T0。
- **必須不變**：原第一手及兩席在線時間。
- **預期 Red**：合法落子把 A 的時間改成 T0+4 秒。
- **需求依據**：FR-005 FR-010
- **選擇依據**：[第 136 列](candidates.md#L136)。

#### US2-BE-18 主動離房不續期剩餘席

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom、D3 members
- **意圖**：防止以下錯誤。B 的時間被離房寫成離房時刻。
- **前置條件**：Fixture「HTTP 一手局」；A/B 各於 T0 確認在線
- **輸入**：T0+4 秒與 T0+10 秒各自建前提；由 A 送 {operationId:新 O} 在 B 仍未到期時離開。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200；A 釋位，B 為勝方且其 lastSeenAt 為 T0。
- **必須不變**：B 的原時間、棋步。
- **預期 Red**：B 的時間被離房寫成離房時刻。
- **需求依據**：FR-008 FR-010
- **選擇依據**：成功已離席的 A 無候選唯讀時間欄，見 R3。 [第 138 列](candidates.md#L138)。

#### US2-BE-19 最後一步與認輸保持先提交的終局

- **類型**：TDD Slice
- **介面／seam**：B2 playMove＋B3 leaveRoom、D2
- **意圖**：防止以下錯誤。B 已先認輸，最後卻讀到連四或第 7 手。
- **前置條件**：Fixture「HTTP 空局」；A 先手，棋序 1,2,1,2,1,2；兩席在線
- **輸入**：各房 A 送第 7 手欄 1、B 以不同操作 ID 送 leave。依序控制 A 先回並首讀、B 先回並首讀；另同時發出兩請求。
- **觀測通道**：HTTP 回應與 headers；兩次受控順序及結束時 獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：A 先得 connect_four/A/7，B 先得 resignation/A/6。重疊只接受這兩組，棋步、各已提交回應與最後讀值一致。
- **必須不變**：原 6 手前綴。
- **預期 Red**：B 已先認輸，最後卻讀到連四或第 7 手。
- **需求依據**：FR-005 FR-006 FR-008 FR-016
- **選擇依據**：[第 142 列](candidates.md#L142)。

#### US2-BE-20 決勝手依對手期限區分三種拒絕前提

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、D2/D3
- **意圖**：防止以下錯誤。尚未評估的 30 秒前提回 200 且讀到第 7 手。
- **前置條件**：Fixture「HTTP 空局」；棋序 1,2,1,2,1,2，A 下一手，A 在線
- **輸入**：A 送第 7 手欄 1；各房 B 年齡為 0、29.999999、30（未裁定）、30（已 timeout）。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：依序 200、connect_four/A/7；拒絕、in_progress/空/6；拒絕、timeout/A/6；拒絕、原 timeout/A/6。
- **必須不變**：原 6 手、原先手、兩席在線時間。
- **預期 Red**：尚未評估的 30 秒前提回 200 且讀到第 7 手。
- **需求依據**：FR-005 FR-006 FR-009 FR-010 FR-016
- **選擇依據**：未裁定條件和 HTTP 歸因見 R1。 [第 143 列](candidates.md#L143)。

#### US2-BE-21 提前或已到期時離房採對應裁定

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom、D2/D3
- **意圖**：防止以下錯誤。B 已到期仍以 resignation/B 覆蓋期限裁定。
- **前置條件**：Fixture「HTTP 一手局」；A 在線
- **輸入**：A 發送離房；各房 B 年齡 29.999999、30 尚未評估、30 已保存 timeout。歷史時間在取證前不再同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：A 釋席，三組結果分別 resignation/B、timeout/A、原 timeout/A。
- **必須不變**：原棋序及 B 時間。
- **預期 Red**：B 已到期仍以 resignation/B 覆蓋期限裁定。
- **需求依據**：FR-008 FR-010 FR-016
- **選擇依據**：未裁定條件見 R1。 [第 144 列](candidates.md#L144)。

#### US2-BE-22 落子與離房排在同步前後各有相應效果

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、B3 leaveRoom/syncRoom
- **意圖**：防止以下錯誤。離房已完成仍可用 A 原憑證改成 timeout/A。
- **前置條件**：Fixture「HTTP 一手局」；A 下一手；A 年齡 10、B 年齡 30
- **輸入**：各房讓 A 先走第 2 手欄 3 或先離房，再嘗試以原 A 同步；另一批先由 A 同步並首讀後再送原命令。
- **觀測通道**：HTTP 回應與 headers；每個事件完成後 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：落子先遭拒並保持等待，A 後續同步成立後 timeout/A。離房先存 resignation/B，原 A 同步 403 ROOM_FORBIDDEN。同步先存 timeout/A，後續合法離房僅釋位，落子被拒。
- **必須不變**：原一手，各房 B 的在線時間。
- **預期 Red**：離房已完成仍可用 A 原憑證改成 timeout/A。
- **需求依據**：FR-005 FR-008 FR-010 FR-016
- **選擇依據**：[第 141 列](candidates.md#L141)。

#### US2-BE-23 房碼與離席舊憑證均不能取回原席

- **類型**：TDD Slice
- **介面／seam**：B1 joinRoom、B3 syncRoom、D1 members
- **意圖**：防止以下錯誤。C 取得 MB，或原 B 已離席卻收到房內快照。
- **前置條件**：Fixture「HTTP 一手局」；B 另案已主動離席
- **輸入**：C 持 K 嘗試 /join，各用無憑證、C 自己的憑證嘗試 /sync；另以離席後原 B 憑證 /sync。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：C 不取得原席，缺有效憑證 401，非會員／已離席同步 403 ROOM_FORBIDDEN，拒絕不回房內快照。
- **必須不變**：未被釋出的原席、原棋局與結果。
- **預期 Red**：C 取得 MB，或原 B 已離席卻收到房內快照。
- **需求依據**：FR-007 FR-011 FR-013 FR-016 US2-3
- **選擇依據**：[第 107 列](candidates.md#L107)、[第 154 列](candidates.md#L154)。

#### US2-BE-24 離房命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：Fixture「HTTP 一手局」；另用「雙席等候房」
- **輸入**：B POST …/leave {operationId:O9}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：兩次已完成結果均為 200，重送原收據的原操作欄位相等；僅釋位一次、room=null；對局的 resignation/A 保留。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016
- **選擇依據**：[第 171 列](candidates.md#L171)。

#### US2-BE-25 離房提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：Fixture「HTTP 一手局」；另用「雙席等候房」；環境「同庫重啟」
- **輸入**：B POST …/leave {operationId:O9}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：回原 200 與原收據，僅釋位一次、room=null；對局的 resignation/A 保留。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US2-BE-26 落子原成功收據跨期限仍一致

- **類型**：TDD Slice
- **介面／seam**：B2 playMove
- **意圖**：防止以下錯誤。到期後重送改回不同 HTTP 狀態或改寫原結果。
- **前置條件**：Fixture「HTTP 空局」；先取得首筆成功收據；在獨立房設定雙席在線、對手剛到期未評估、已裁定三組。離房重送的原操作者固定已釋席。
- **輸入**：A 重送 …/moves {operationId:O9,gameId:G,turnNumber:1,columnNumber:3}，沿用相同身分與輸入。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：同一 200 與原收據，只保存第 1 手欄 3、換手一次。仍適用期限的未裁定房須在回覆時完成並保存應有裁定；已終局保留。
- **必須不變**：原業務效果保持一次；原棋序、原訊息收據或已釋席。
- **預期 Red**：到期後重送改回不同 HTTP 狀態或改寫原結果。
- **需求依據**：FR-010 FR-016
- **選擇依據**：離房重送只驗原收據及無快照；不把已釋席者的重送當作仍在對局的命令。 [第 173 列](candidates.md#L173)。

#### US2-BE-27 離房原成功收據跨期限仍一致

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。到期後重送改回不同 HTTP 狀態或改寫原結果。
- **前置條件**：Fixture「HTTP 一手局」；另用「雙席等候房」；先取得首筆成功收據；在獨立房設定雙席在線、對手剛到期未評估、已裁定三組。離房重送的原操作者固定已釋席。
- **輸入**：B 重送 …/leave {operationId:O9}，沿用相同身分與輸入。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：同一 200 與原收據，僅釋位一次、room=null；對局的 resignation/A 保留。仍適用期限的未裁定房須在回覆時完成並保存應有裁定；已終局保留。
- **必須不變**：原業務效果保持一次；原棋序、原訊息收據或已釋席。
- **預期 Red**：到期後重送改回不同 HTTP 狀態或改寫原結果。
- **需求依據**：FR-010 FR-016
- **選擇依據**：離房重送只驗原收據及無快照；不把已釋席者的重送當作仍在對局的命令。 [第 173 列](candidates.md#L173)。

#### US2-BE-28 離房拒絕無權身分

- **類型**：TDD Slice
- **介面／seam**：B3 leaveRoom
- **意圖**：防止以下錯誤。房外身分收到房間或擁有一筆已確認命令。
- **前置條件**：Fixture「HTTP 一手局」；另連到同房已離席的舊憑證與自己有獨立身分的 C。落子固定真 G 與當前手數，仍有效另一原席為當前席。
- **輸入**：對 …/leave 分別用缺失 Bearer、C 原 Bearer、已離席者舊 Bearer；送 {operationId:O9}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：依序為 401 UNAUTHORIZED、兩種 403 房內授權拒絕。拒絕不含房間快照、原棋或聊天。
- **必須不變**：原有效席位、原棋步與原結果；發訊組的原訊息序不變。
- **預期 Red**：房外身分收到房間或擁有一筆已確認命令。
- **需求依據**：FR-011 FR-016
- **選擇依據**：[第 177 列](candidates.md#L177)。

#### US2-BE-29 同步拒絕無權身分

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom
- **意圖**：防止以下錯誤。房外身分收到房間或擁有一筆已確認命令。
- **前置條件**：Fixture「HTTP 一手局」；另連到同房已離席的舊憑證與自己有獨立身分的 C。落子固定真 G 與當前手數，仍有效另一原席為當前席。
- **輸入**：對 …/sync 分別用缺失 Bearer、C 原 Bearer、已離席者舊 Bearer；無 body。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：依序為 401 UNAUTHORIZED、兩種 403 房內授權拒絕。拒絕不含房間快照、原棋或聊天。
- **必須不變**：原有效席位、原棋步與原結果；發訊組的原訊息序不變。
- **預期 Red**：房外身分收到房間或擁有一筆已確認命令。
- **需求依據**：FR-011 FR-016
- **選擇依據**：[第 177 列](candidates.md#L177)。

#### US2-BE-30 既有終局不被期限相關命令改寫

- **類型**：TDD Slice
- **介面／seam**：B2 playMove、B3 leaveRoom/syncRoom、D2/D3
- **意圖**：防止以下錯誤。已確定連四被改為 void，或到期席獲新時間。
- **前置條件**：Fixture「HTTP 一手局」及「HTTP 七手直勝局」；建出各原終局，建立獨立副本；未主動離席者分有效席及逾期席
- **輸入**：以各席原憑證分房發 play 第下一手欄 3、leave 新 O9、sync 無 body；記錄各自的出發狀態與已裁定結果。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：合法席離房只釋位；落子不新增；sync 留原終局且逾期原席不續期。各逾期命令依各 HTTP 合約拒絕或只讀。
- **必須不變**：原棋步、原終局與原勝方。
- **預期 Red**：已確定連四被改為 void，或到期席獲新時間。
- **需求依據**：FR-006 FR-008 FR-010 FR-016
- **選擇依據**：[第 105 列](candidates.md#L105)、[第 130 列](candidates.md#L130)。

#### US2-BE-31 原先終局的逾期原席不能覆蓋裁定

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3
- **意圖**：防止以下錯誤。原和局改為 void，或 B 在終局後被續期。
- **前置條件**：Fixture「HTTP 七手直勝局」及依 US1 橫斜勝與滿盤案例建立的和局，另各房建立 resignation、timeout、void；B 未主動離席（認輸改由 A 離房）
- **輸入**：保留各終局的原結果與勝方；把 B 的年齡推到 30 秒，B 原憑證 POST …/sync，立即首讀。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：同步只讀原確定結果；可見時 canAct=false，無延後 B 的原時間。
- **必須不變**：每一房原 G、棋步、勝方及原 B 的 lastSeenAt。
- **預期 Red**：原和局改為 void，或 B 在終局後被續期。
- **需求依據**：FR-006 FR-010 FR-016
- **選擇依據**：[第 105 列](candidates.md#L105)、[第 130 列](candidates.md#L130)。

#### US2-BE-32 跨 HTTP 重啟保留原座與時間界線

- **類型**：TDD Slice
- **介面／seam**：B3 syncRoom、D2/D3
- **意圖**：防止以下錯誤。重啟把原 B 的舊期限延長，使恰 30 秒仍可行棋。
- **前置條件**：Fixture「HTTP 一手局」與環境「同庫重啟」；B 最後在線 T0，A 在觀測前仍在線
- **輸入**：重啟後分別於 T0+29.999999、T0+30 秒以 B 原 Bearer 同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：期限前回原 R、MB、G、原盤與回合且可續期；恰 30 秒仍依原 T0 判 timeout/A 且 B 不續期。
- **必須不變**：原房、會員、棋序及 A 的最後確認時間。
- **預期 Red**：重啟把原 B 的舊期限延長，使恰 30 秒仍可行棋。
- **需求依據**：FR-010 FR-011 FR-015 US2-3 US2-4 SC-004
- **選擇依據**：排程可能先裁定，這組保護到期結果與重啟期限。 [第 97 列](candidates.md#L97)、[第 106 列](candidates.md#L106)。

#### US2-AJ-01 隔離一頁後恢復原局或看到逾時裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2/F3、B2/B3
- **意圖**：隔離一頁後恢復原局或看到逾時裁定。
- **前置條件**：環境「雙頁」；以欄 3 建立 Fixture「雙頁一手局」三份獨立房
- **輸入**：
  1. 各房隔離原 B 頁的連線，令 B 上次確認在線達 5 秒；A 保持在線。
  2. 第一房 B 於 29.999999 秒恢復原分頁連線並重整。
  3. 第二房 A 保持在線，B 在恰 30 秒時以原分頁返回。
  4. 第三房兩人均不再確認在線，達雙方各 30 秒後，由原 B 取狀態。
- **觀測通道**：各步的真實 HTTP 與使用者頁面可見狀態
- **預期輸出**：
  1. A 頁顯示「等待重連」，原一手保留且停用各欄。
  2. B 看到原房、原座、原棋盤及原下一手，原回合重新開放。
  3. 同房雙頁可見逾時結果、A 勝，B 不能操作且棋盤鎖定。
  4. 看到「對局作廢。雙方重連均已逾時」，棋盤仍為原一手。
- **必須不變**：依各步的逐項輸出比對既有房間、順序或盤面。
- **需求依據**：FR-009 FR-010 FR-011 FR-015 US2-2 US2-3 US2-4 SC-004
- **選擇依據**：[第 93 列](candidates.md#L93)、[第 95 列](candidates.md#L95)、[第 99 列](candidates.md#L99)、[第 103 列](candidates.md#L103)、[第 104 列](candidates.md#L104)。

#### US2-FE-01 認輸確認與結果顯示一致

- **類型**：TDD Slice
- **介面／seam**：F3
- **意圖**：防止以下錯誤。A 仍看到可落子的棋盤。
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：B 按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：A 頁顯示 A 獲勝且 B 認輸，欄全部停用；B 離房。
- **必須不變**：A 保留已確認棋盤。
- **預期 Red**：A 仍看到可落子的棋盤。
- **需求依據**：FR-008 US2-1
- **選擇依據**：[第 90 列](candidates.md#L90)。

### US3

#### US3-BE-01 各合法房間階段保有聊天

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。終局房仍具會籍的 B 讀不到第二則。
- **前置條件**：Fixture「雙席等候房」「HTTP 一手局」「HTTP 七手直勝局」各一房
- **輸入**：A 發 {operationId:新 O,messageText:"甲"}，B 發 {operationId:新 O,messageText:"乙"}；各以原憑證 GET。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；具權原席 GET …/messages
- **預期輸出**：各 POST 回 200，雙方 GET 精確依序為 1 小明「甲」、2 小華「乙」。
- **必須不變**：房間原有棋步、回合與結果。
- **預期 Red**：終局房仍具會籍的 B 讀不到第二則。
- **需求依據**：FR-012 FR-015
- **選擇依據**：[第 151 列](candidates.md#L151)。

#### US3-BE-02 發訊遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/messages {operationId:新 O,messageText:"仍在線"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：A 發「仍在線」成功，保存一次。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 timeout/A，或命令效果與預期相反。
- **需求依據**：FR-010 FR-012 FR-015 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 125 列](candidates.md#L125)。

#### US3-BE-03 發訊遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 0/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/messages {operationId:新 O,messageText:"仍在線"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：B 被拒，沒有新訊息。回應後首讀應為 timeout/A。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-010 FR-013 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 126 列](candidates.md#L126)。

#### US3-BE-04 發訊遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：A POST …/messages {operationId:新 O,messageText:"仍在線"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：A 發「仍在線」成功，保存一次。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-010 FR-012
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 127 列](candidates.md#L127)。

#### US3-BE-05 發訊遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 10/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/messages {operationId:新 O,messageText:"仍在線"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：B 被拒，沒有新訊息。回應後首讀應為 in_progress/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：首讀的裁定不同於 in_progress/空，或命令效果與預期相反。
- **需求依據**：FR-010 FR-013
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。 [第 128 列](candidates.md#L128)。

#### US3-BE-06 發訊遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **前置條件**：Fixture「HTTP 一手局」與環境「期限」；A/B 年齡 30/30 秒。 初始尚未裁定；HTTP 寫入者控制依風險 R1。
- **輸入**：B POST …/messages {operationId:新 O,messageText:"仍在線"}。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：B 被拒，無訊息確認收據。回應後首讀應為 void/空。
- **必須不變**：既有棋序；仍可從 members 讀到的兩席時間。
- **預期 Red**：回應拒絕且首讀仍 in_progress，或已寫入新的命令效果。
- **需求依據**：FR-010 FR-013 FR-016
- **選擇依據**：保留真 HTTP 身分、回應與首讀。回應前裁定歸因須有順序證據。雙逾期時無已證明的有權訊息首讀。 [第 129 列](candidates.md#L129)。

#### US3-BE-07 房外讀取不能洩漏文字

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。C 得到「你好」。
- **前置條件**：Fixture「有一則訊息的房」，C 與另一房會員另有不同憑證
- **輸入**：GET …/messages；POST 一律送 {operationId:新 O,messageText:"外部訊息"}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：無憑證 401 UNAUTHORIZED；C 與別房會員 403 ROOM_FORBIDDEN。拒絕回應無房訊息。
- **必須不變**：A 仍讀到唯一原序號 1 小明「你好」。
- **預期 Red**：C 得到「你好」。
- **需求依據**：FR-013 SC-005 US3-2
- **選擇依據**：[第 152 列](candidates.md#L152)。

#### US3-BE-08 房外送訊不能產生房內項目

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。合法 A 首讀多出「外部訊息」。
- **前置條件**：Fixture「有一則訊息的房」，C 與另一房會員另有不同憑證
- **輸入**：POST …/messages；POST 一律送 {operationId:新 O,messageText:"外部訊息"}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：無憑證 401 UNAUTHORIZED；C 與別房原席 403 ROOM_FORBIDDEN。拒絕回應無房訊息。
- **必須不變**：A 仍讀到唯一原序號 1 小明「你好」。
- **預期 Red**：合法 A 首讀多出「外部訊息」。
- **需求依據**：FR-013 FR-016 US3-2
- **選擇依據**：[第 153 列](candidates.md#L153)。

#### US3-BE-09 主動離席後舊憑證不得讀寫

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。回到舊房的 B 讀到「你好」。
- **前置條件**：Fixture「有一則訊息的房」；B 以原權限完成離房
- **輸入**：GET 及 POST …/messages；POST 一律送 {operationId:新 O,messageText:"外部訊息"}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：原 B 回 403 ROOM_FORBIDDEN；有資格 A 的訊息首讀保持原值。拒絕回應無房訊息。
- **必須不變**：A 仍讀到唯一原序號 1 小明「你好」。
- **預期 Red**：回到舊房的 B 讀到「你好」。
- **需求依據**：FR-011 FR-013
- **選擇依據**：[第 154 列](candidates.md#L154)。

#### US3-BE-10 空白內容被拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。回 200 而記錄空白。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：A POST …/messages，兩個空格、空字串，各房獨立；有文字時 body 為 {operationId:新 O,messageText:上列值}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：400；兩空格 MESSAGE_BLANK，空字串可回 MESSAGE_BLANK 或 INVALID_REQUEST。
- **必須不變**：原第 1 筆序號、暱稱與原文和原棋步。
- **預期 Red**：回 200 而記錄空白。
- **需求依據**：FR-013 US3-2
- **選擇依據**：[第 155 列](candidates.md#L155)。

#### US3-BE-11 缺文字欄位被拒絕

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。回 200 並保存缺內容訊息。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：A POST …/messages，只帶 {operationId:新 O}；有文字時 body 為 {operationId:新 O,messageText:上列值}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：400 INVALID_REQUEST。
- **必須不變**：原第 1 筆序號、暱稱與原文和原棋步。
- **預期 Red**：回 200 並保存缺內容訊息。
- **需求依據**：FR-013 US3-2
- **選擇依據**：[第 155 列](candidates.md#L155)。

#### US3-BE-12 仍在碼位上限的訊息可確認

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。100 個 😀 得到超長拒絕。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：A POST …/messages，99 個「好」、100 個「好」、100 個「😀」各房獨立；有文字時 body 為 {operationId:新 O,messageText:上列值}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：200，收據與 GET 第 2 則文字逐碼位等於原輸入。
- **必須不變**：原第 1 筆序號、暱稱與原文和原棋步。
- **預期 Red**：100 個 😀 得到超長拒絕。
- **需求依據**：FR-013 US3-2
- **選擇依據**：[第 156 列](candidates.md#L156)。

#### US3-BE-13 超出 100 碼位不得入列

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。截斷成 100 個字後保存。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：A POST …/messages，101 個「好」；有文字時 body 為 {operationId:新 O,messageText:上列值}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages；獨立連線先讀 savedGame(R) 與 moves(G)
- **預期輸出**：400 MESSAGE_TOO_LONG，列表長度仍為 1。
- **必須不變**：原第 1 筆序號、暱稱與原文和原棋步。
- **預期 Red**：截斷成 100 個字後保存。
- **需求依據**：FR-013 US3-2
- **選擇依據**：[第 156 列](candidates.md#L156)。

#### US3-BE-14 標記與首尾空格按原文保存

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。GET 的第 2 筆已移除空格或標記字元。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：A POST …/messages {operationId:新 O,messageText:" <b>將軍</b> "}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：200，收據 message 及 B 的 GET 都有序號 2、小明、原字串含頭尾一個空格。
- **必須不變**：原第 1 筆。
- **預期 Red**：GET 的第 2 筆已移除空格或標記字元。
- **需求依據**：FR-012 FR-014 US3-3
- **選擇依據**：[第 157 列](candidates.md#L157)。

#### US3-BE-15 不同身分的並行訊息共用一致序號

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。其中一位收到另一人的收據，或兩訊息共用同一序號。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A 與 B 各用自己的 Bearer，同一 UUID O9，分別送「甲」和「乙」；另在獨立房控制 A 先回、B 先回後才送另一個。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：兩回應各 200，收據的發訊會員及內容對應原權限，訊息列表恰 1、2，雙方順序一致。受控兩組分別甲先與乙先。
- **必須不變**：原房、兩席及未開局狀態。
- **預期 Red**：其中一位收到另一人的收據，或兩訊息共用同一序號。
- **需求依據**：FR-012 FR-015 FR-016
- **選擇依據**：[第 158 列](candidates.md#L158)、[第 176 列](candidates.md#L176)。

#### US3-BE-16 重啟後保存棋步終局及訊息原序

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。新服務的 GET 從空列表開始或序號重置。
- **前置條件**：Fixture「有一則訊息的房」；以 1,2,1,2,1,2,1 結束對局；環境「同庫重啟」
- **輸入**：B 送第 2 則「輪到你了」，確認後停止 HTTP 並連同原 MySQL 重啟。期限前原 B 首讀 GET，再以原 B 同步。
- **觀測通道**：HTTP 回應與 headers；重啟後先 具權原席 GET …/messages 與 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)，再同步
- **預期輸出**：兩筆依序為小明「你好」、小華「輪到你了」，序號 1、2，原房、座席、七手及 connect_four/A 原值。
- **必須不變**：終局與其最後一手位置保持。
- **預期 Red**：新服務的 GET 從空列表開始或序號重置。
- **需求依據**：FR-011 FR-012 FR-015 US3-1 SC-004
- **選擇依據**：[第 97 列](candidates.md#L97)、[第 159 列](candidates.md#L159)。

#### US3-BE-17 發訊與返回的先後各保留應有效果

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。A 未同步就因發訊續期並變成 timeout/A。
- **前置條件**：Fixture「有一則訊息的房」；A/B 年齡 10/30
- **輸入**：首房 A 先發 {operationId:新 O,messageText:"甲"}，首讀再同步；另房 A 先同步並首讀，再發「甲」。
- **觀測通道**：HTTP 回應與 headers；各事件後 獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：首房先多一則但 A 年齡不變且 in_progress，後由 A 同步才保存 timeout/A；另房先存 timeout/A，再發不改判。
- **必須不變**：原棋序、B 最後在線時間及原第 1 則。
- **預期 Red**：A 未同步就因發訊續期並變成 timeout/A。
- **需求依據**：FR-010 FR-012 FR-016
- **選擇依據**：[第 141 列](candidates.md#L141)。

#### US3-BE-18 發訊命令重送只重播原結果

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。重送後新增第二個業務效果，或回傳不同原收據。
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A POST …/messages {operationId:O9,messageText:"甲"}；各自驗首次成功後重送、兩次並行、首次提交後呼叫端丟棄回應再重送。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：兩次已完成結果均為 200，重送原收據的原操作欄位相等；唯一第 1 則「甲」，原序號與會員。
- **必須不變**：首筆已確認結果與原操作 ID。
- **預期 Red**：重送後新增第二個業務效果，或回傳不同原收據。
- **需求依據**：FR-016
- **選擇依據**：[第 172 列](candidates.md#L172)。

#### US3-BE-19 發訊提交後重啟可重播

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。重送得到新的收據或剛確認的業務記錄不見。
- **前置條件**：Fixture「雙席等候房」；環境「同庫重啟」
- **輸入**：A POST …/messages {operationId:O9,messageText:"甲"}；首筆提交後丟棄已確認回應，停服務並同庫重啟，在原席資格內用相同身分原請求重送。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：回原 200 與原收據，唯一第 1 則「甲」，原序號與會員。
- **必須不變**：重啟前已提交的業務狀態與識別。
- **預期 Red**：重送得到新的收據或剛確認的業務記錄不見。
- **需求依據**：FR-015 FR-016
- **選擇依據**：丟棄客戶端回應以重現應用收據重播。中斷輸出傳輸前後的精確失敗點見 R6。 [第 178 列](candidates.md#L178)。

#### US3-BE-20 發訊原成功收據跨期限仍一致

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。到期後重送改回不同 HTTP 狀態或改寫原結果。
- **前置條件**：Fixture「雙席等候房」；先取得首筆成功收據；在獨立房設定雙席在線、對手剛到期未評估、已裁定三組。離房重送的原操作者固定已釋席。
- **輸入**：A 重送 …/messages {operationId:O9,messageText:"甲"}，沿用相同身分與輸入。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：同一 200 與原收據，唯一第 1 則「甲」，原序號與會員。仍適用期限的未裁定房須在回覆時完成並保存應有裁定；已終局保留。
- **必須不變**：原業務效果保持一次；原棋序、原訊息收據或已釋席。
- **預期 Red**：到期後重送改回不同 HTTP 狀態或改寫原結果。
- **需求依據**：FR-010 FR-016
- **選擇依據**：離房重送只驗原收據及無快照；不把已釋席者的重送當作仍在對局的命令。 [第 173 列](candidates.md#L173)。

#### US3-BE-21 發訊拒絕無權身分

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage
- **意圖**：防止以下錯誤。房外身分收到房間或擁有一筆已確認命令。
- **前置條件**：Fixture「雙席等候房」；另連到同房已離席的舊憑證與自己有獨立身分的 C。落子固定真 G 與當前手數，仍有效另一原席為當前席。
- **輸入**：對 …/messages 分別用缺失 Bearer、C 原 Bearer、已離席者舊 Bearer；送 {operationId:O9,messageText:"甲"}。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：依序為 401 UNAUTHORIZED、兩種 403 房內授權拒絕。拒絕不含房間快照、原棋或聊天。
- **必須不變**：原有效席位、原棋步與原結果；發訊組的原訊息序不變。
- **預期 Red**：房外身分收到房間或擁有一筆已確認命令。
- **需求依據**：FR-011 FR-016 FR-013
- **選擇依據**：[第 177 列](candidates.md#L177)。

#### US3-BE-22 既有終局僅允許仍具資格者新增聊天

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。聊天把終局改回 in_progress 或逾期請求產生成功收據。
- **前置條件**：Fixture「有一則訊息的房」；將期限房先裁定 timeout/A；另以雙方到期建立 void
- **輸入**：有效 A 送 {operationId:新 O,messageText:"甲"}；獨立房有效期已過的 B 或 void 原席同樣送。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；有權前提才 具權原席 GET …/messages
- **預期輸出**：有資格 A 回 200、只多一則；逾期原席被拒。首讀保持已裁定 timeout/A 或 void。
- **必須不變**：已確定結果、棋序、原訊息及仍可讀席位的原時間。
- **預期 Red**：聊天把終局改回 in_progress 或逾期請求產生成功收據。
- **需求依據**：FR-010 FR-012 FR-013 FR-016
- **選擇依據**：[第 130 列](candidates.md#L130)。

#### US3-BE-23 GET 訊息不更新在線

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。單純 GET 把 A 的時間改成 T0+4 秒。
- **前置條件**：Fixture「有一則訊息的房」；A/B 最後在線皆 T0
- **輸入**：T0+4 秒由 A GET …/messages；首次取證前不發任何頁面輪詢或同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)
- **預期輸出**：200，仍為序號 1、小明「你好」；members 的 A 時間仍為 T0。
- **必須不變**：原序號、內容、棋序及兩席最後在線時間。
- **預期 Red**：單純 GET 把 A 的時間改成 T0+4 秒。
- **需求依據**：FR-010 FR-012
- **選擇依據**：[第 137 列](candidates.md#L137)。

#### US3-BE-24 已有後續訊息時重送首筆保留原序號

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。A 收據被回成第 2 則，或新增第 3 則。
- **前置條件**：Fixture「有一則訊息的房」
- **輸入**：B 以 O10 發「乙」，取得序號 2；A 重送 Fixture 原 O9 的「你好」。
- **觀測通道**：HTTP 回應與 headers；具權原席 GET …/messages
- **預期輸出**：200，原收據仍為序號 1、小明「你好」；GET 恰為原序號 1 及序號 2 小華「乙」。
- **必須不變**：B 已確認的第 2 則內容、序號、會員。
- **預期 Red**：A 收據被回成第 2 則，或新增第 3 則。
- **需求依據**：FR-012 FR-015 FR-016
- **選擇依據**：[第 172 列](candidates.md#L172)。

#### US3-BE-25 發訊不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4 sendMessage/listMessages，必要時 D2/D3 保存讀取
- **意圖**：防止以下錯誤。發訊後 A 的 lastSeenAt 變為 T0+4 秒。
- **前置條件**：Fixture「有一則訊息的房」；A/B 最後在線皆 T0
- **輸入**：T0+4 秒由 A POST {operationId:新 O,messageText:"甲"}，過程中不再送同步。
- **觀測通道**：HTTP 回應與 headers；獨立連線先讀 savedGame(R) 與 moves(G)；獨立連線先讀 members(R)；具權原席 GET …/messages
- **預期輸出**：新增序號 2 且 A 時間仍 T0。
- **必須不變**：原棋序、回合、第 1 則及 B 時間。
- **預期 Red**：發訊後 A 的 lastSeenAt 變為 T0+4 秒。
- **需求依據**：FR-010 FR-012
- **選擇依據**：[第 137 列](candidates.md#L137)。

#### US3-AJ-01 兩位房內玩家聊天、重整及房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B3/B4
- **意圖**：兩位房內玩家聊天、重整及房外隔離。
- **前置條件**：環境「雙頁」外加 C 的獨立頁；Fixture「雙頁一手局」
- **輸入**：
  1. A 在聊天輸入「你好」並按「傳送」。
  2. B 在聊天輸入「輪到你了」並按「傳送」。
  3. B 原頁重整後恢復原席。
  4. C 以自己的分頁身分及 K 嘗試取得聊天，驗證伺服器拒絕時的畫面。
- **觀測通道**：各步的真實 HTTP 與使用者頁面可見狀態
- **預期輸出**：
  1. 兩頁都有第 1 筆，小明「你好」。
  2. 兩頁均依序為小明「你好」、小華「輪到你了」，棋盤與下一手原值。
  3. 兩則仍同順序、成員與內容；原盤及回合相同。
  4. C 顯示「僅房內玩家可讀取或傳送訊息」且看到 0 則該房訊息；A、B 仍各見兩則。
- **必須不變**：依各步的逐項輸出比對既有房間、順序或盤面。
- **需求依據**：FR-012 FR-013 FR-015 US3-1 US3-2 SC-004 SC-005
- **選擇依據**：[第 150 列](candidates.md#L150)。

#### US3-FE-01 標記字串只作文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4
- **意圖**：防止以下錯誤。畫面只顯示粗體「將軍」而吞掉標記。
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：A 輸入「 <b>將軍</b> 」並按「傳送」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：B 的聊天文字節點保留原字串，訊息區沒有因此產生 b 元素。
- **必須不變**：原盤、回合與既有聊天序列。
- **預期 Red**：畫面只顯示粗體「將軍」而吞掉標記。
- **需求依據**：FR-012 FR-014 US3-3
- **選擇依據**：[第 157 列](candidates.md#L157)。

#### US3-FE-02 聊天欄保留被拒的輸入草稿

- **類型**：TDD Slice
- **介面／seam**：F4
- **意圖**：防止以下錯誤。不提示輸入錯誤或清空草稿。
- **前置條件**：Fixture「雙頁一手局」
- **輸入**：A 分別輸入兩空格及 101 個「好」後按「傳送」。
- **觀測通道**：頁面可見文字、棋盤與控制狀態
- **預期輸出**：依序顯示「請輸入訊息」、「訊息最多 100 字」，草稿仍在。
- **必須不變**：訊息列表、盤面及回合。
- **預期 Red**：不提示輸入錯誤或清空草稿。
- **需求依據**：FR-013 US3-2
- **選擇依據**：[第 155 列](candidates.md#L155)、[第 156 列](candidates.md#L156)。

## 需求涵蓋

| 需求／驗收情境 | 案例 |
| --- | --- |
| FR-001 | US1-DB-01、US1-BE-01、US1-BE-02、US1-BE-07、US1-BE-08、US1-BE-09、US1-BE-49、US1-AJ-01、US1-FE-01、US1-FE-02 |
| FR-002 | US1-DB-02、US1-BE-02、US1-BE-10、US1-BE-11、US1-BE-13、US1-BE-15、US1-BE-28、US1-BE-40、US1-FE-03 |
| FR-003 | US1-DB-03、US1-DB-04、US1-BE-03、US1-BE-04、US1-BE-45、US1-BE-49、US1-AJ-01 |
| FR-004 | US1-BE-05、US1-BE-37、US1-AJ-01、US1-FE-04、US1-FE-05 |
| FR-005 | US1-BE-05、US1-BE-16、US1-BE-17、US1-BE-18、US1-BE-19、US1-BE-20、US1-BE-21、US1-BE-22、US1-BE-38、US1-BE-39、US1-AJ-01、US2-DB-01、US2-DB-05、US2-DB-06、US2-DB-07、US2-DB-08、US2-DB-09、US2-DB-15、US2-BE-02、US2-BE-03、US2-BE-04、US2-BE-05、US2-BE-06、US2-BE-15、US2-BE-17、US2-BE-19、US2-BE-20、US2-BE-22 |
| FR-006 | US1-BE-06、US1-BE-23、US1-BE-24、US1-BE-25、US1-BE-26、US1-BE-27、US1-AJ-01、US2-BE-19、US2-BE-20、US2-BE-30、US2-BE-31 |
| FR-007 | US1-BE-14、US1-BE-15、US2-BE-23 |
| FR-008 | US2-DB-10、US2-DB-11、US2-DB-12、US2-DB-13、US2-DB-14、US2-BE-07、US2-BE-08、US2-BE-09、US2-BE-10、US2-BE-11、US2-BE-16、US2-BE-18、US2-BE-19、US2-BE-21、US2-BE-22、US2-BE-30、US2-FE-01 |
| FR-009 | US2-DB-02、US2-DB-03、US2-DB-05、US2-DB-07、US2-DB-15、US2-BE-01、US2-BE-02、US2-BE-04、US2-BE-12、US2-BE-15、US2-BE-20、US2-AJ-01 |
| FR-010 | US2-DB-02、US2-DB-03、US2-DB-04、US2-DB-05、US2-DB-06、US2-DB-07、US2-DB-08、US2-DB-09、US2-DB-10、US2-DB-11、US2-DB-12、US2-DB-13、US2-DB-14、US2-DB-15、US2-BE-01、US2-BE-02、US2-BE-03、US2-BE-04、US2-BE-05、US2-BE-06、US2-BE-07、US2-BE-08、US2-BE-09、US2-BE-10、US2-BE-11、US2-BE-12、US2-BE-13、US2-BE-14、US2-BE-16、US2-BE-17、US2-BE-18、US2-BE-20、US2-BE-21、US2-BE-22、US2-BE-26、US2-BE-27、US2-BE-30、US2-BE-31、US2-BE-32、US2-AJ-01、US3-BE-02、US3-BE-03、US3-BE-04、US3-BE-05、US3-BE-06、US3-BE-17、US3-BE-20、US3-BE-22、US3-BE-23、US3-BE-25 |
| FR-011 | US1-BE-28、US1-BE-46、US1-BE-47、US1-BE-48、US2-DB-03、US2-DB-04、US2-BE-12、US2-BE-13、US2-BE-14、US2-BE-23、US2-BE-28、US2-BE-29、US2-BE-32、US2-AJ-01、US3-BE-09、US3-BE-16、US3-BE-21 |
| FR-012 | US3-BE-01、US3-BE-02、US3-BE-04、US3-BE-14、US3-BE-15、US3-BE-16、US3-BE-17、US3-BE-22、US3-BE-23、US3-BE-24、US3-BE-25、US3-AJ-01、US3-FE-01 |
| FR-013 | US1-BE-48、US2-BE-23、US3-BE-03、US3-BE-05、US3-BE-06、US3-BE-07、US3-BE-08、US3-BE-09、US3-BE-10、US3-BE-11、US3-BE-12、US3-BE-13、US3-BE-21、US3-BE-22、US3-AJ-01、US3-FE-02 |
| FR-014 | US3-BE-14、US3-FE-01 |
| FR-015 | US1-DB-01、US1-DB-04、US1-BE-30、US1-BE-32、US1-BE-34、US1-BE-36、US1-BE-37、US2-DB-01、US2-DB-02、US2-DB-03、US2-DB-04、US2-BE-25、US2-BE-32、US2-AJ-01、US3-BE-01、US3-BE-02、US3-BE-15、US3-BE-16、US3-BE-19、US3-BE-24、US3-AJ-01 |
| FR-016 | US1-DB-01、US1-DB-02、US1-DB-04、US1-BE-12、US1-BE-13、US1-BE-29、US1-BE-30、US1-BE-31、US1-BE-32、US1-BE-33、US1-BE-34、US1-BE-35、US1-BE-36、US1-BE-37、US1-BE-38、US1-BE-39、US1-BE-40、US1-BE-41、US1-BE-42、US1-BE-43、US1-BE-44、US1-BE-45、US1-BE-46、US1-BE-47、US1-BE-48、US1-BE-49、US2-DB-02、US2-DB-05、US2-DB-06、US2-DB-09、US2-DB-10、US2-DB-11、US2-DB-12、US2-DB-14、US2-BE-02、US2-BE-03、US2-BE-06、US2-BE-07、US2-BE-08、US2-BE-09、US2-BE-11、US2-BE-19、US2-BE-20、US2-BE-21、US2-BE-22、US2-BE-23、US2-BE-24、US2-BE-25、US2-BE-26、US2-BE-27、US2-BE-28、US2-BE-29、US2-BE-30、US2-BE-31、US3-BE-02、US3-BE-03、US3-BE-06、US3-BE-08、US3-BE-15、US3-BE-17、US3-BE-18、US3-BE-19、US3-BE-20、US3-BE-21、US3-BE-22、US3-BE-24 |
| FR-017 | US1-FE-06、US1-FE-07 |
| FR-018 | US1-FE-08 |
| NFR-001 | US1-NV-01 |
| SC-001 | US1-AJ-01 |
| SC-002 | US1-NV-01 |
| SC-003 | US1-BE-35 |
| SC-004 | US2-BE-12、US2-BE-32、US2-AJ-01、US3-BE-16、US3-AJ-01 |
| SC-005 | US3-BE-07、US3-AJ-01 |
| US1-1 | US1-BE-01、US1-BE-02、US1-AJ-01 |
| US1-2 | US1-BE-10、US1-BE-11、US1-FE-03 |
| US1-3 | US1-BE-04、US1-AJ-01 |
| US1-4 | US1-BE-05、US1-AJ-01、US1-FE-04 |
| US1-5 | US1-BE-16、US1-BE-17、US1-BE-18、US1-BE-19、US1-BE-20、US1-BE-21、US1-BE-22 |
| US1-6 | US1-BE-06、US1-BE-23、US1-BE-24、US1-BE-25、US1-BE-26、US1-BE-27、US1-AJ-01 |
| US1-7 | US1-BE-14、US1-BE-15 |
| US1-8 | US1-FE-06、US1-FE-07、US1-FE-08 |
| US2-1 | US2-BE-16、US2-FE-01 |
| US2-2 | US2-BE-01、US2-BE-15、US2-AJ-01 |
| US2-3 | US2-BE-12、US2-BE-23、US2-BE-32、US2-AJ-01 |
| US2-4 | US2-BE-13、US2-BE-14、US2-BE-32、US2-AJ-01 |
| US3-1 | US3-BE-16、US3-AJ-01 |
| US3-2 | US3-BE-07、US3-BE-08、US3-BE-10、US3-BE-11、US3-BE-12、US3-BE-13、US3-AJ-01、US3-FE-02 |
| US3-3 | US3-BE-14、US3-FE-01 |

FR-017、FR-018 由瀏覽器驗證，後端沒有模式入口及 CSS。SC-001 的雙頁驗收、NFR-001/SC-002 的瀏覽器同步時間由瀏覽器驗證，個別 HTTP 回應不能證明對手頁面可見結果。SC-003 由後端驗重疊提交與持久棋序；頁面停用控制本身會阻擋第二個實際請求。

## NFR 涵蓋

| NFR | 涵蓋方式 | 案例 | 門檻 |
| --- | --- | --- | --- |
| NFR-001 | NFR 驗證，真 HTTP 和兩前景分頁多次量測 | US1-NV-01 | 60 次皆不超過 2 秒 |

## 風險與未涵蓋

- **R1，目標命令與定時裁定歸因**。原候選保留真 HTTP 檢驗傳輸、Bearer、接線、回應與首讀，及無 HTTP context 的 Store 獨立候選檢驗同房資格、交易及期限效果。摘錄只證立 Store 簽名、連線注入及唯讀結果欄位，實際寫法與授權需隨實作驗證。HTTP 仍缺可證先後的排程控制或寫入證據，受影響的是首次命令要求自行提交裁定的路徑，尤其 B4 沒有具名等效寫入 seam。
- **R2，背景暫停、啟用與接線**。B3 獨立評估直查結果與最後在線。沒有不改寫的已保存 `room.status` 讀取，五秒時僅能由同步回應、合法席落子拒絕及畫面觀察暫停；不能用它們認定定時處理已持久化 paused。摘錄的定時觸發屬能力證據，待驗實際 profile、時鐘與提交。
- **R3，已離席時間**。D3 members 只讀仍有有效席位者。A 成功離席後沒有可確認的 lastSeenAt 唯讀；保留離席、勝負、對手時間及拒絕分支有原有效席時的時間斷言。
- **R4，逾時聊天會籍**。雙方都逾期且無已證明的合資格 GET 見證時，保留拒絕、未確認收據、作廢、棋步及可讀時間。不能以同步可讀裁定推定 B4 GET 可讀列表，也不能由拒絕推定沒有隱藏訊息寫入。B4 GET 會籍的細部錯誤映射依合約可確定範圍。
- **R5，錯誤優先與歷史規則**。針對不同時符合多個拒絕條件的前提，依各路由明文收窄到有依據的狀態和拒絕集合；無單一優先的通用順序。未提供原人機棋力及逐欄策略，FR-017 驗模式入口、走棋與操作時機。
- **R6，交易中途失敗及收據唯讀**。Connections 只有隔離連線來源，尚無可指定中斷點的證據、公開唯讀收據查詢或可枚舉孤立建立房的介面。用原權限重送驗操作收據，且由可讀資料驗交易競爭可見結果。建房、加入、準備、最後一手、離房、到期評估及發訊的精確部分寫入失敗情境留待可控制的測試能力，回應丟棄案例的主張限於已提交後重送。
- **R7，正式介面能力**。專案只有規格和參考摘錄；時鐘／首手接線、重啟、無額外請求的控制、較舊回應的可控交付及執行命令均未在正式應用驗證。領域、服務、Store、HTTP 和頁面選用結果只建立測試設計範圍。
- **R8，整合範圍**。同機發送建立重疊或競爭，不能證明進入交易的先後。受控的兩種順序各等待第一筆完成並做有效首讀再送另一筆；原 journey 用真頁驗整合。US3 房外頁需能在 UI 驗證合約拒絕狀態，若沒有直接可達的房外聊天操作，畫面只驗顯示零筆；實際讀寫拒絕由 B4 測。
 
## 候選對照

| 原候選（candidates.md） | 選用案例或排除依據 |
| --- | --- |
| 第 43 列，房主建房 | US1-DB-01、US1-BE-01 |
| 第 44 列，合法加入 | US1-BE-02 |
| 第 45 列，空白暱稱 | US1-BE-07、US1-BE-08、US1-FE-01 |
| 第 46 列，缺房碼 | US1-BE-09、US1-FE-02 |
| 第 47 列，未知房碼 | US1-BE-10 |
| 第 48 列，關房碼 | US1-BE-15 |
| 第 49 列，房滿 | US1-BE-11、US1-FE-03 |
| 第 50 列，開局與終局拒絕加入 | US1-BE-28 |
| 第 51 列，同憑證另送加入 | US1-BE-12 |
| 第 52 列，兩訪客爭最後一席 | US1-DB-02、US1-BE-13 |
| 第 53 列，單席準備 | US1-DB-03、US1-BE-03 |
| 第 54 列，第二席準備 | US1-DB-04、US1-BE-04 |
| 第 55 列，同時準備與開局後再次準備 | US1-DB-04、US1-BE-04 |
| 第 56 列，等候房補位 | US1-BE-14 |
| 第 57 列，最後一席離開 | US1-BE-15 |
| 第 58 列，正常落子及換手 | US1-BE-05、US2-DB-01 |
| 第 59 列，非當前席 | US1-BE-16 |
| 第 60 列，已過時手數 | US1-BE-17 |
| 第 61 列，錯棋局識別 | US1-BE-18 |
| 第 62 列，滿欄 | US1-BE-19 |
| 第 63 列，欄位界線 | US1-BE-05、US1-BE-20 |
| 第 64 列，未開局、已終局落子 | US1-BE-21、US1-BE-22 |
| 第 65 列，七手直連四完整旅程 | US1-BE-06、US1-AJ-01 |
| 第 66 列，橫勝、兩方向斜勝、滿盤 | US1-BE-23、US1-BE-24、US1-BE-25、US1-BE-26、US1-BE-27 |
| 第 67 列，較舊回應晚到 | US1-FE-04 |
| 第 68 列，另一房回應晚到 | US1-FE-05 |
| 第 69 列，同機雙人 | US1-FE-06 |
| 第 70 列，人機 | US1-FE-07 |
| 第 71 列，線上視覺與操作 | US1-FE-08 |
| 第 72 列，本機確認後同步 | US1-NV-01 |
| 第 78 列，橫連四 | US1-BE-23 |
| 第 79 列，右上斜連四 | US1-BE-24 |
| 第 80 列，右下斜連四 | US1-BE-25 |
| 第 81 列，滿盤和局 | US1-BE-26 |
| 第 82 列，滿盤同時連四 | US1-BE-27 |
| 第 90 列，主動認輸 | US2-BE-16、US2-FE-01 |
| 第 91 列，暫停中合資格者離房 | US2-BE-16 |
| 第 92 列，5 秒邊界的背景評估 | US2-DB-02 |
| 第 93 列，5 秒邊界的在線同步 | US2-BE-01、US2-AJ-01 |
| 第 94 列，未經暫停處理即落子 | US2-BE-15、US2-DB-15 |
| 第 95 列，30 秒前本人返回 | US2-DB-03、US2-BE-12、US2-AJ-01 |
| 第 96 列，30 秒前回來但另一人仍暫離 | US2-DB-03、US2-BE-12 |
| 第 97 列，早於 30 秒重啟返回 | US2-BE-32、US3-BE-16 |
| 第 98 列，背景先見對手在線 | US2-DB-02 |
| 第 99 列，逾期本人同步，對手在線 | US2-DB-04、US2-BE-13、US2-AJ-01 |
| 第 100 列，在線者同步，對手逾期 | US2-BE-14 |
| 第 101 列，一過期、另一仍可回，先做定時評估 | US2-DB-02 |
| 第 102 列，一過期、另一仍可回，先由逾期者返 | US2-DB-04、US2-BE-13 |
| 第 103 列，一過期、另一仍可回，合資格側返回 | US2-DB-03、US2-BE-14、US2-AJ-01 |
| 第 104 列，一過期、另一也過期 | US2-DB-02、US2-DB-04、US2-BE-13、US2-AJ-01 |
| 第 105 列，終局後逾時或原席返回 | US2-DB-02、US2-BE-30、US2-BE-31 |
| 第 106 列，重啟後逾時不展延 | US2-BE-32 |
| 第 107 列，房碼接管與離席舊憑證 | US2-BE-23 |
| 第 115 列，落子遇對手到期，操作者在線 | US2-DB-05、US2-BE-02 |
| 第 116 列，落子遇本人到期，對手在線 | US2-DB-06、US2-BE-03 |
| 第 117 列，落子遇對手到期，操作者暫離可回 | US2-DB-07、US2-BE-04 |
| 第 118 列，落子遇本人到期，對手暫離可回 | US2-DB-08、US2-BE-05 |
| 第 119 列，落子遇兩人皆到期 | US2-DB-09、US2-BE-06 |
| 第 120 列，離房遇對手到期，操作者在線 | US2-DB-10、US2-BE-07 |
| 第 121 列，離房遇本人到期，對手在線 | US2-DB-11、US2-BE-08 |
| 第 122 列，離房遇對手到期，操作者暫離可回 | US2-DB-12、US2-BE-09 |
| 第 123 列，離房遇本人到期，對手暫離可回 | US2-DB-13、US2-BE-10 |
| 第 124 列，離房遇兩人皆到期 | US2-DB-14、US2-BE-11 |
| 第 125 列，發訊遇對手到期，操作者在線 | US3-BE-02 |
| 第 126 列，發訊遇本人到期，對手在線 | US3-BE-03 |
| 第 127 列，發訊遇對手到期，操作者暫離可回 | US3-BE-04 |
| 第 128 列，發訊遇本人到期，對手暫離可回 | US3-BE-05 |
| 第 129 列，發訊遇兩人皆到期 | US3-BE-06 |
| 第 130 列，首次期限命令前已終局 | US2-BE-30、US3-BE-22、US2-BE-31 |
| 第 136 列，落子不確認在線 | US2-BE-17 |
| 第 137 列，發訊不確認在線 | US3-BE-25、US3-BE-23 |
| 第 138 列，離房不確認在線 | US2-BE-18 |
| 第 139 列，回來先於到期 | US2-DB-03、US2-BE-12 |
| 第 140 列，到期先於回來 | US2-DB-04、US2-BE-13 |
| 第 141 列，過期後另一方的非同步命令早於其返回 | US2-BE-22、US3-BE-17 |
| 第 142 列，最終落子與主動認輸競爭 | US2-BE-19 |
| 第 143 列，連四可提交時點與對手到期 | US2-BE-20 |
| 第 144 列，認輸先於到期或到期先於認輸 | US2-BE-21 |
| 第 150 列，雙頁聊天完整旅程 | US3-AJ-01 |
| 第 151 列，等候、對局和終局聊天 | US3-BE-01 |
| 第 152 列，房外讀取 | US3-BE-07 |
| 第 153 列，房外寫入 | US3-BE-08 |
| 第 154 列，會員身分與有效席位 | US2-BE-23、US3-BE-09 |
| 第 155 列，空白和缺少文字 | US3-BE-10、US3-BE-11、US3-FE-02 |
| 第 156 列，99、100、101 碼位 | US3-BE-12、US3-BE-13、US3-FE-02 |
| 第 157 列，標記符號及原始空格 | US3-BE-14、US3-FE-01 |
| 第 158 列，兩成員同時發訊 | US3-BE-15 |
| 第 159 列，重啟保留訊息和終局 | US3-BE-16 |
| 第 165 列，建房同 ID 重送 | US1-DB-01、US1-BE-29 |
| 第 166 列，加入同 ID 重送 | US1-BE-31、US1-BE-49 |
| 第 167 列，準備同 ID 重送 | US1-DB-04、US1-BE-33 |
| 第 168 列，同一手同時提交 | US1-BE-35 |
| 第 169 列，落子成功回應遺失，之後才重送 | US1-BE-37 |
| 第 170 列，同一玩家兩個 ID 爭同一手 | US1-BE-38 |
| 第 171 列，離房同 ID 重送 | US2-BE-24 |
| 第 172 列，聊天同 ID 重送 | US3-BE-18、US3-BE-24 |
| 第 173 列，原成功命令在期限邊界重送 | US2-BE-26、US2-BE-27、US3-BE-20 |
| 第 174 列，重播原拒絕 | US1-BE-39、US1-BE-40 |
| 第 175 列，同 ID 改輸入／目標／動作 | US1-BE-41、US1-BE-42、US1-BE-43 |
| 第 176 列，相同 ID 不同憑證 | US3-BE-15、US1-BE-45 |
| 第 177 列，無效／房外身分操作 | US1-BE-46、US1-BE-47、US2-BE-28、US3-BE-21、US2-BE-29 |
| 第 178 列，回應中斷與重啟後重送 | US1-BE-30、US1-BE-32、US1-BE-34、US1-BE-36、US2-BE-25、US3-BE-19 |
| 第 179 列，部分寫入後交易失敗 | R6。部分寫入後精準中斷須先有可指定的交易失敗點及首讀；隔離連線能力只供建立獨立資料來源。保留回應遺失、原收據重播、競爭敗方可見回滾。 |
| 第 180 列，跨房收據鍵競爭 | US1-BE-44 |
| 第 181 列，成功／拒絕回應的傳輸保護 | US1-BE-48 |

逐項核對補入 US1-BE-49、US2-DB-15、US2-BE-31、US3-BE-23、US3-BE-24。交易精確中途失敗仍依 R6 排除。
