# 四子棋線上雙人對戰測試規劃

## 測試範疇

本稿依 [既定選案](selected.md) 涵蓋 77 個候選來源，保留獨立角色、時序及拒絕分支。納入建房、準備、對戰、續局及房內聊天，以及既有模式入口。案例編號的 C 值指原選案。C74、C75 的中斷控制及規格排除的對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管與歷史清單不納入。

規劃依據為 [需求](project/specs/001-connect-four-online/spec.md)、[系統介面](project/specs/001-connect-four-online/plan.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md) 與 [技術堆疊](project/specs/001-connect-four-online/techstack.md)。同步由房間狀態呈現。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1、O5，§4 入房與等候 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4 對局、§5 舊盤 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4 恢復與裁定 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4 房外限制、§5 內容 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

## 測試組

| 組別 | 介面 | 層級及命令 |
| --- | --- | --- |
| 後端 | B1～B4、D1～D4 | 公開 Store 交易整合與 HTTP 整合，使用 JUnit 5、Spring Boot Test、Testcontainers MySQL、`mvn -f connect-four/backend/pom.xml verify`。參考 POM 的 Failsafe 整合測試置於 online-tests profile，使用該收錄路徑時需啟用 `-Ponline-tests`。 |
| 瀏覽器 | F1～F4 | Playwright Chromium，`npm --prefix connect-four/frontend run test:e2e`。研究 §4 列有 `npm --prefix connect-four/frontend test`，F2 待具公開入口才可補強。 |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、原席、確認棋步及終局。 |
| 2 | US2 離線後在期限內續局 | US1 | 從已確認棋局建立在線、暫離及逾期前提。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 借用同房棋局、時間裁定及原身分恢復。 |

## 測試資料與環境

- **資料庫**：每案及每個獨立資料列使用已遷移的空 MySQL 8.4 隔離資料庫。同案重啟沿用原庫與原時間。Store 組直連同案資料庫，從前提到首讀全程不啟動 HTTP context。證據見研究 §3–4、OnlineRoomStore 摘錄及 OnlineTestEnvironment。HTTP 測試採隔離服務，雙頁環境使用 8194、5194。
- **時間與先手**：T0 = 2026-12-13T00:00:00Z，T+n 為 T0 加 n 秒。一般後端案例固定 T0。後端棋譜固定小明 A 先手，按奇偶手交替 A、B，B 為小華。瀏覽器依實際先手 P1、P2 操作。瀏覽器功能案在受控業務時間內執行。效能案使用正常時間。HTTP 服務採用注入 Clock、先手來源及 UI 逾時控制仍待實作證實。
- **瀏覽器**：每個玩家獨立 Chromium 情境。重整保留該頁身分。到期情境停送所有非目標頁面請求，由用例指定每席何時確認。一般功能旅程維持雙頁連線。
- **識別值**：HTTP 的 A、B、X、Y 分別用獨立合法 Bearer，X、Y 對應小美、小安。R、K、G、a、b 分別取自成功回應的房間 ID、房碼、棋局 ID、A 與 B 的成員 ID。Store 路徑沿用既有成員的原 tokenHash，註冊與入房傳入新 UUID，後續採其回傳 ID。每個新操作以 `O(n)` 表示 UUID `00000000-0000-4000-8000-` 接 n 左補零至 12 位。一般命令依序取 O(1)、O(2) 等，靜態棋譜取 O(100+手數)，個案預設新命令取 O(300) 起，重送沿用原值。直接 Store 的 requestHash 採同一標準化請求的摘要。
- **到期首讀**：Store 命令返回或拋出後，依序以 `savedGame(R)`、`moves(G)`、`members(R)` 取證。同步前先讀基線。HTTP 到期案同樣在回應後立即取證，且在首讀前禁送其他同步、離開、落子與聊天。online 排程隔離未經證實。成員讀取只包含有效席位，主動離開後只能對可讀的席位斷言時間，並對離開者驗證席位已釋出。

### Fixtures

| 名稱 | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 小明等候房 | R、K、A 單席 | B1 建房並保存原收據 | US1 C01 後 |
| 小明小華雙席 | A、B 等候，均未準備 | 由小明等候房，以 B 用 K 加入 | US1 C02 後 |
| 雙席空盤 | G、空盤、A 先手 | A、B 各送 B1 準備 | US1 C08 後 |
| 已確認一手 | A 在欄 1 底格，B 待落第 2 手 | 在雙席空盤以 A 向 B2 送 G、手 1、欄 1 | US1 C12 後 |
| 六手直連前 | 欄 1 A 三顆，欄 2 B 三顆；A 待下第 7 手 | 雙席空盤依定義棋譜 1,2,1,2,1,2 | US1 C12 後 |
| 七手終局 | A 直連四 | 六手直連前，A 再投欄 1 | US1 C17 後供後續案例使用 |
| 瀏覽器雙席空盤 | A、B 頁面及 G | A 選「線上雙人」填小明「建立房間」；B 填小華、K 後「加入房間」；各點「準備」 | US1 C11/C21 後 |
| 到期棋局 | 已確認一手或同空盤補第二手以調換輪次，A 最後在線 T0 | HTTP 用 B1、B2 建盤並以 B3 確認時間。直接 Store 用 registerRoom、joinRoom、ready 建同房，以 play 放入 A 的第 1 手，需 A 當前時再放 B 的第 2 手欄 2。T0 建立雙席基準。依資料列在 T+10 或 T+29 只用 B 的原身分同步，或讓 B 維持 T0。到 T+30 只執行目標命令。 | US2 C40 的前提與同步觀測於本案建立，後續各到期用例沿用 |
| 兩則已確認訊息 | 小明「你好」、小華「換你了」，序號 1、2 | 已確認一手後各用原席 B4 POST 送出，B4 GET 取序號及內容 | US3 C64 後 |

## 測試案例

### 比對方式

- HTTP 以 OpenAPI operationId 指路徑。createRoom、joinRoom 分別是 POST `/api/online/rooms` 與其 `/join`。其他均以 `/api/online/rooms/{R}` 為前綴，POST `/ready`、`/moves`、`/sync`、`/leave`、`/messages`，以及 GET `/messages`。準備與離開只傳 operationId。落子傳 operationId、gameId、turnNumber、columnNumber。聊天傳 operationId、messageText。同步與查訊息無 body。UI 使用 UI 規劃所列文字與可見操作。
- 「同一」「原值」逐欄比對已命名的識別、狀態或先前完整輸出。「原盤」逐格相等，含手數及棋步順序。「原結果」含勝方。「原收據」逐欄相等，與當前快照分別比較。「恰好」比對全集及數量，成員按 ID、訊息按序號、棋步按手數。拒絕回應以狀態及 `code` 相等且 `message` 為可理解的繁體中文為準。「無房內資料」檢查整份回應及頁面所見。成功回應依合約檢查欄位、無憑證及停用快取。Store 比對其公開回傳的對等值，拒絕僅要求無成功結果。
- 棋譜欄從左起 1～7，落點列從底部起 1～6。棋盤 JSON 由頂到底，空格為 null；手數指已確認步數時用 moveCount，下一手序號用 turnNumber。給定棋譜以最低空格逐手落入，另比對實際收據中的列與顏色。同時提交共用放行點，待所有回應後比較成功數和保存狀態。
- 各案例「來源」使用上述連結中的文件名稱及操作、模型、章節定位。任何 A、B 的原身分沿用其建房、加入時的識別。

### US1 與朋友從建房玩到終局

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store createRoom、addMember、createGame、addMove、members、savedGame、moves | D1、D2 | 資料跨連線、棋譜順序及席位回讀 | 命令授權、原收據與 HTTP |
| createRoom、joinRoom、markReady | B1、D1、D2 | 准入、原收據、競爭及唯一開局 | 瀏覽器控制與觀感 |
| playMove；syncRoom、leaveRoom | B2、B3、D1、D2 | 行棋、拒絕、裁定、釋席與最新快照 | 晚到回包是否被頁面採用 |
| 模式選單、等候、欄按鈕及雙頁結果 | F1、F2 | 操作、畫面、回應順序與同步延遲 | 寫入是否由指定交易完成 |

#### Fixtures

採小明等候房、小明小華雙席、雙席空盤、已確認一手、六手直連前、七手終局及瀏覽器雙席空盤。案例依以下列出順序執行。

#### C76 D1／D2 資料跨連線回讀

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store createRoom、addMember、createGame、addMove、members、savedGame、moves
- **意圖**：防止已保存的席位或棋步在新連線遺失
- **前置條件**：環境「資料庫」「時間與先手」
- **輸入**：於 T0 以新 UUID 建 R、a，房碼 K7M4PX、暱稱小明與 A 雜湊；加入 b、小華、YELLOW 與 B 雜湊；以新 G、先手 a 建局並依序保存 (G,1,1)、(G,2,2)。
- **觀測通道**：以另一連線走公開 members(R)、savedGame(R)、moves(G)
- **預期輸出**：A、B 兩席暱稱、原色和 T0 可讀回，G 先手 a、狀態 in_progress、勝方空，棋步恰為 (1,1)、(2,2)。
- **必須不變**：無，起始為空庫。
- **預期 Red**：重新讀取只取得第二手或漏掉 b。
- **需求依據**：FR-015
- **來源**：DBML D1、D2；研究 §3；Store 公開宣告

#### C01 建立等候房與原收據

- **類型**：TDD Slice
- **介面／seam**：B1、D1／createRoom
- **意圖**：防止相同建房重送配置第二間房
- **前置條件**：環境「資料庫」「時間與先手」
- **輸入**：A 兩次送 {"operationId":O(1),"nickname":"小明"}。
- **觀測通道**：兩次回應及 回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：兩次 201，原收據相等，R、K、a 相同且 K 為產生的非空房碼；waiting、只有 A、ready=false、game=null。
- **必須不變**：重播前已配置的房碼、席位及收據。
- **預期 Red**：兩次 201 但房間或席位 ID 不同。
- **需求依據**：FR-001、FR-015、FR-016、US1-1
- **來源**：OpenAPI createRoom、Receipt；DBML D1

#### C02 加入與原席重播

- **類型**：TDD Slice
- **介面／seam**：B1、D1／joinRoom
- **意圖**：防止重送入房再占一席
- **前置條件**：Fixture「小明等候房」
- **輸入**：B 兩次送 {"operationId":O(2),"code":K,"nickname":"小華"}。
- **觀測通道**：兩次回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：兩次 201，原收據相等；A、B 位於 R、原席互異，B 的 youMemberId=b。
- **必須不變**：原 A 席位及 R；B 首次取得的席位在重播後相同。
- **預期 Red**：重送回房滿，或變更 b。
- **需求依據**：FR-001、FR-002、FR-016、US1-1
- **來源**：OpenAPI joinRoom、Receipt、RoomMember；DBML D1

#### C03 等候房已滿

- **類型**：TDD Slice
- **介面／seam**：B1、D1／joinRoom
- **意圖**：防止第三人擠占已滿等候房
- **前置條件**：Fixture「小明小華雙席」
- **輸入**：X 送 {"operationId":O(300),"code":K,"nickname":"小美"}。
- **觀測通道**：回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：409 ROOM_FULL；仍恰好兩席。
- **必須不變**：a、b、原席與準備。
- **預期 Red**：回 201 且第三人取代 B。
- **需求依據**：FR-002、US1-2
- **來源**：OpenAPI joinRoom；UI §4「房間已滿」

#### C04／C10 無效房碼的兩個來源

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D1／joinRoom、leaveRoom
- **意圖**：防止無效房碼仍被接受
- **前置條件**：獨立列①環境「資料庫」空庫；② Fixture「小明等候房」。
- **輸入**：① X 用 K7M4PX 與小美送 joinRoom；② A 用 O(300) 離開並確認 200 後，X 用實際舊 K、小美送 joinRoom。X 使用 O(301)。
- **觀測通道**：回應；②在關房回應後、加入拒絕後各讀 members(R)
- **預期輸出**：兩列皆 404 ROOM_NOT_FOUND、無席位收據；②關房後且拒絕後席位數皆為 0。
- **必須不變**：②舊房仍無有效席，①無既存房。
- **預期 Red**：第二列回 201 且舊 R 再有有效會員。
- **需求依據**：FR-002、FR-007、US1-2、US1-7
- **來源**：OpenAPI joinRoom、leaveRoom；DBML D1；UI §4 房碼無效

#### C05 最後一席競爭

- **類型**：TDD Slice
- **介面／seam**：B1、D1／joinRoom
- **意圖**：防止最後空席同時分配給兩個人
- **前置條件**：Fixture「小明等候房」
- **輸入**：B、X 同時以 K 送小華 O(300)、小美 O(301)。
- **觀測通道**：兩次回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：恰一 201，其餘 409 ROOM_FULL。恰兩席，非 A 席匹配勝出的收據。
- **必須不變**：A 的席位及 R。
- **預期 Red**：兩個 201 或失敗方的席位被保存。
- **需求依據**：FR-002、FR-016、US1-2
- **來源**：OpenAPI joinRoom；DBML D1 有效席位唯一

#### C06／C73 相同憑證與識別的衝突

- **類型**：TDD Slice
- **介面／seam**：B1、D1／createRoom
- **意圖**：防止一個操作識別接受兩份不同請求
- **前置條件**：各列環境「資料庫」空庫。
- **輸入**：A 用 O(300) 提交兩個建房請求，暱稱小明、小安。C06 先等小明的回應再送小安。C73 兩請求同時放行。最後各原樣重播。
- **觀測通道**：四次回應及勝出房間的 members(R)
- **預期輸出**：正好一 201，另一 409 OPERATION_CONFLICT；依勝方輸入重送取原收據，改過的輸入仍衝突。C06 的勝方為小明。
- **必須不變**：原勝方收據、房及席位。
- **預期 Red**：兩份先後或並行請求都回 201，或重播換成另一個 ID。
- **需求依據**：FR-016
- **來源**：OpenAPI 總則、createRoom；DBML D1 收據鍵

#### C07 單席準備

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／markReady
- **意圖**：防止一人準備即開局
- **前置條件**：Fixture「小明小華雙席」
- **輸入**：A 送 {"operationId":O(300)}，B 不送。
- **觀測通道**：回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：200；A ready=true、B ready=false、waiting、game=null，savedGame 無棋局。
- **必須不變**：R 與 A、B 的身分及 B 的準備值。
- **預期 Red**：只有 A 準備便出現棋局。
- **需求依據**：FR-003、US1-3
- **來源**：OpenAPI markReady；DBML D1、D2

#### C08 兩席同時準備及重播只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／markReady
- **意圖**：防止同時準備或重送產生第二局
- **前置條件**：Fixture「小明小華雙席」
- **輸入**：A 用 O(300)、B 用 O(301) 同時準備，之後逐原樣重送。
- **觀測通道**：回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)；再由兩席 syncRoom
- **預期輸出**：準備回 200；首讀只有 G 且無棋步，兩席 ready=true。兩席快照均 playing、同一 G、firstMemberId=a、currentMemberId=a、turnNumber=1、moveCount=0，42 格為 null；原樣重送各自回原收據。
- **必須不變**：重送前已確認的 G、先手及空盤。
- **預期 Red**：重送回應的 G 或先手改變。
- **需求依據**：FR-003、FR-016、US1-3
- **來源**：OpenAPI markReady、syncRoom、GameSnapshot；DBML D2

#### C09 等候離房清準備及補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／leaveRoom、joinRoom
- **意圖**：防止離開後剩餘人的準備或舊席仍占用
- **前置條件**：Fixture「小明小華雙席」，A 先用 O(300) 準備。
- **輸入**：B 用 O(301) 離開。首讀後 X 以 K、小美、O(302) 加入。
- **觀測通道**：離開回應及首讀 members(R)，再讀加入回應及 members(R)
- **預期輸出**：離開 200；首讀恰 A 且 ready=false。加入 201，X 配到 B 原空位，房仍 waiting，game=null。
- **必須不變**：R、K、A 的原席。
- **預期 Red**：A 仍 ready，或新玩家因舊席仍占用而被拒。
- **需求依據**：FR-007、FR-015、US1-7
- **來源**：OpenAPI leaveRoom、joinRoom；DBML D1

#### C78 舊身分隔離

- **類型**：TDD Slice
- **介面／seam**：B3、D1／syncRoom
- **意圖**：防止離開的舊身分越權取回補位席資訊
- **前置條件**：Fixture「小明小華雙席」，B 用 O(300) 離開，X 用 K、小美、O(301) 補位。
- **輸入**：B 用自己的原 Bearer 送 syncRoom；無 body。
- **觀測通道**：回應及 members(R)
- **預期輸出**：403 ROOM_FORBIDDEN，回應無房內資料。
- **必須不變**：A、X 兩席與準備值。
- **預期 Red**：舊 B 得 200 且讀到新席位。
- **需求依據**：FR-007、FR-011、FR-016、US1-7
- **來源**：OpenAPI syncRoom；DBML D1、D3

#### C12 重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止合法棋步未落到最低空格或回合未輪替
- **前置條件**：Fixture「雙席空盤」
- **輸入**：A、B 用各自識別 O(101)、O(102) 依序對 G 送第 1、2 手，均為欄 1，每手成功後才送下一手。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：皆 200。第一手落 (欄1,列1) 的 A，下一手 B、turnNumber=2；第二手落 (欄1,列2) 的 B，下一手 A、turnNumber=3；moveCount 為 1、2，保存棋步依序 (1,1)、(2,1)。
- **必須不變**：G、先手及第 1 手在第 2 手後保留。
- **預期 Red**：第二手覆寫第 1 手，或仍輪到 B。
- **需求依據**：FR-004、FR-005、US1-4
- **來源**：OpenAPI playMove、Move、GameSnapshot；DBML D2

#### C13 非當前玩家拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止非輪到的席位可落子
- **前置條件**：Fixture「雙席空盤」
- **輸入**：B 以 O(300) 送 gameId=G、turnNumber=1、columnNumber=3。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：409 WRONG_TURN，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C14a 過時手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止目前玩家可重用舊手數
- **前置條件**：Fixture「已確認一手」
- **輸入**：B 以 O(300) 送 gameId=G、turnNumber=1、columnNumber=3。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：409 STALE_TURN，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C14b 錯誤棋局拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止目前玩家可用別局 ID 對本房落子
- **前置條件**：Fixture「雙席空盤」，另用獨立的 X、Y 建房並開局取得 G2。
- **輸入**：A 以 O(300) 送 gameId=G2、turnNumber=1、columnNumber=3。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：409 STALE_TURN，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C15 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止在已滿的欄位保存第七顆棋
- **前置條件**：Fixture「雙席空盤」，以固定棋譜連投欄 3 六手。
- **輸入**：A 以 O(300) 送 gameId=G、turnNumber=7、columnNumber=3。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：409 COLUMN_FULL，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C16 欄位上下界

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止欄位 0 或 8 可落子
- **前置條件**：Fixture「雙席空盤」，每個輸入使用獨立空盤。
- **輸入**：A 以 O(300) 送 gameId=G、turnNumber=1、columnNumber=0、8（兩列）。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：400 INVALID_COLUMN，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C17 終局拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止已結束棋局仍保存新棋步
- **前置條件**：Fixture「六手直連前」，A 確認第 7 手欄 1 後為 connect_four。
- **輸入**：B 以 O(300) 送 gameId=G、turnNumber=8、columnNumber=2。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：409 GAME_FINISHED，保存狀態符合下列不變條件。
- **必須不變**：原盤、手數、棋步、棋局 ID、結果及勝方
- **預期 Red**：回 200 或拒絕後仍多留下一顆棋。
- **需求依據**：FR-005、US1-5
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C18／C72 同一手同時送與原棋步收據

- **類型**：TDD Slice
- **介面／seam**：B2、D1、D2／playMove
- **意圖**：防止重送同一手重複生效或回傳較新的棋步
- **前置條件**：Fixture「雙席空盤」
- **輸入**：A 同時兩次用 O(300) 送 G、手 1、欄 1；首讀後 B 以 O(301) 完成手 2 欄 2，A 再原樣重播 O(300)。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：兩個 200 回相等原收據，首讀恰一手並只換至 B 一次。後續重播仍回手 1、欄 1、列 1、A 的原收據，room 為含兩步的當前快照。
- **必須不變**：第 1 手、原收據及其位置；最後重播前的兩步盤面與輪次。
- **預期 Red**：首讀有兩手，或較晚重播把手 2 當成手 1 的收據。
- **需求依據**：FR-005、FR-016、SC-003
- **來源**：OpenAPI 總則、playMove、Receipt；DBML D1、D2

#### C19 同回合不同命令競爭

- **類型**：TDD Slice
- **介面／seam**：B2、D2／playMove
- **意圖**：防止同一回合可寫入兩個不同操作
- **前置條件**：Fixture「雙席空盤」
- **輸入**：A 同時送 O(300) 手 1 欄 1、O(301) 手 1 欄 2，兩份皆用 G。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：恰一 200，另一 409，拒絕原因依合約為 WRONG_TURN 或 STALE_TURN，合約未定此並發檢查優先序；只保存勝出欄位的第 1 手，B 待下第 2 手。
- **必須不變**：G、原先手。
- **預期 Red**：兩個命令都成功，或保存兩步。
- **需求依據**：FR-005、FR-016
- **來源**：OpenAPI playMove；DBML D2 棋步鍵

#### C20／C22／C23 橫與兩個斜向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2、B3／playMove、syncRoom
- **意圖**：防止有效連四方向漏判
- **前置條件**：Fixture「雙席空盤」，每列重新建局。
- **輸入**：依欄序全部交替，逐次待確認。橫 3,2,6,1,5,3,4。向右上 7,4,4,6,6,6,3,7,1,5,7,7,3,5。向右下 4,6,3,5,4,4,4,2,2,3,3,3,3,5。
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：末手前均 in_progress。末手 200，含 connect_four；橫為手 7、A、(4,1)；兩個斜向均手 14、B、(5,2)。兩席讀回相同結果與勝方，下一手及當前玩家為 null。
- **必須不變**：既有棋步和先手，末手只新增列出的落點。
- **預期 Red**：斜向末手後仍 in_progress。
- **需求依據**：FR-006、US1-6
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C24 滿盤無連四為和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2、B3／playMove、syncRoom
- **意圖**：防止第 42 手被判成不符連四優先規則的結果
- **前置條件**：Fixture「雙席空盤」
- **輸入**：依下列欄序交替走 42 手且逐次等候確認。1,2,5,3,2,1,6,2,6,4,5,6,7,5,2,7,7,2,7,3,6,7,5,6,3,1,2,3,3,6,1,5,5,1,7,4,1,3,4,4,4,4
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：手 1～41 均 in_progress。第 42 手 200，落點 欄 4 列 6，滿盤、moveCount=42、result=draw、winnerMemberId=null，下一手與當前玩家為 null。兩席快照一致。
- **必須不變**：前 41 手與 G。
- **預期 Red**：滿盤時以相反結果結束。
- **需求依據**：FR-006、US1-6
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C25 第 42 手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2、D2、B3／playMove、syncRoom
- **意圖**：防止第 42 手被判成不符連四優先規則的結果
- **前置條件**：Fixture「雙席空盤」
- **輸入**：依下列欄序交替走 42 手且逐次等候確認。7,4,2,3,5,6,6,4,7,6,6,7,4,2,3,5,4,4,6,4,6,5,1,2,7,3,2,3,7,7,1,2,3,2,1,1,1,1,3,5,5,5
- **觀測通道**：首次回應及 Store savedGame(R)、moves(G)；需要兩頁快照時在首讀後以兩席 syncRoom
- **預期輸出**：手 1～41 均 in_progress。第 42 手 200，落點 欄 5 列 6，滿盤、moveCount=42、result=connect_four、winnerMemberId=b，下一手與當前玩家為 null。兩席快照一致。
- **必須不變**：前 41 手與 G。
- **預期 Red**：滿盤時以相反結果結束。
- **需求依據**：FR-006、US1-6
- **來源**：OpenAPI playMove、GameSnapshot；DBML D2

#### C31 房外身分逐端點拒絕

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3、D1、D2／markReady、playMove、syncRoom、leaveRoom
- **意圖**：防止房外者能操作或讀取私房
- **前置條件**：每列獨立使用 Fixture「小明小華雙席」的準備列，或「雙席空盤」的落子、同步、離房列。
- **輸入**：持 K 的 X 各送 markReady(O(300))、playMove(O(300),G,1,1)、syncRoom()、leaveRoom(O(300))。
- **觀測通道**：各次獨立回應；回應後立即讀 Store members(R)、savedGame(R)，有 G 時讀 moves(G)
- **預期輸出**：各 403 ROOM_FORBIDDEN，回應缺房、棋局、訊息及收據資料。
- **必須不變**：原席、準備、棋局、棋步及結果。
- **預期 Red**：有一個端點回 200 或洩漏 G。
- **需求依據**：FR-016
- **來源**：OpenAPI 各端點 403、總則；DBML D1、D2

#### C11／C21 雙頁七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式選單、兩頁欄按鈕與結果，B1、B2、B3。
- **意圖**：防止兩頁從邀請到終局無法共用同一盤。
- **前置條件**：環境「瀏覽器」「時間與先手」，兩個空白情境。
- **輸入**：
  1. A 選「線上雙人」，填「小明」，點「建立房間」。
  2. B 選「線上雙人」，填「小華」及 A 顯示的 K，點「加入房間」。
  3. A 點「準備」，B 隨後點「準備」。
  4. 依兩頁顯示的實際先手，P1、P2 交替按欄 1、2、1、2、1、2、1，每手等兩頁確認再送下一手。
- **觀測通道**：兩頁房碼、座位、棋盤、回合文字、手數、欄按鈕；準備回應中的棋局 ID。
- **預期輸出**：
  1. 等候房顯示 K、一席小明和「等待朋友加入」。
  2. 兩頁顯示 K、兩個不同座位、各自未準備。
  3. A 準備時 B 仍未準備，雙方準備後恰一 G、空盤、相同先手，只有先手可落子。
  4. 首六手兩頁逐手相同，手數每次加一，只有下一手玩家的合法欄可用。第七手欄 1 列 4，兩頁均顯示先手勝出、7 手、各欄停用。
- **必須不變**：入房後 R、席位與 G 在全程相同，已確認棋子保持其原位置。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6。
- **來源**：規格 US1 Independent Test；UI §3 O1–O2、§4；OpenAPI markReady、playMove。

#### C26 晚到的同房版本

- **類型**：TDD Slice
- **介面／seam**：F2／目前盤面與回合
- **意圖**：防止晚到的舊回應使盤面倒退
- **前置條件**：Fixture「瀏覽器雙席空盤」。取得同房兩個實際快照，放行前先核對新版 revision 大於舊版。
- **輸入**：以第 1 手欄 1 的快照作舊版，扣住此同步回應。放行第 2 手欄 2 的新版後，再交付舊版。
- **觀測通道**：瀏覽器的交付順序、盤面、手數、回合文字與欄按鈕
- **預期輸出**：新版呈現兩手。舊版送達後維持相同可落子席與畫面。
- **必須不變**：新版的兩步棋盤、回合、手數與欄按鈕狀態。
- **預期 Red**：顯示退回 1 手。
- **需求依據**：FR-004、US1-4
- **來源**：UI §3.4、§5 版本 9／8；OpenAPI RoomSnapshot

#### C77 異房回應

- **類型**：TDD Slice
- **介面／seam**：F2／目前房間與棋盤
- **意圖**：防止另一房間的晚到回應覆蓋當前頁
- **前置條件**：Fixture「瀏覽器雙席空盤」，第一房走 1、2 兩手。扣住第一房的較高 revision 同步回應。
- **輸入**：頁面從第一房離開，在模式選單另建房，由新情境加入並雙方準備。先顯示新房 0 手，再向原頁交付第一房的已扣回應。
- **觀測通道**：瀏覽器交付順序、房碼、兩個回應的 room.id、當前盤面與回合
- **預期輸出**：畫面仍為新房 0 手，顯示其先手，可用控制依新房狀態。
- **必須不變**：新房 ID、空盤、成員、回合。
- **預期 Red**：新房畫面顯示舊房的兩手。
- **需求依據**：FR-004、US1-4
- **來源**：UI §3.4，OpenAPI 總則、RoomSnapshot

#### C28 同機雙人入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與同機棋盤
- **意圖**：防止新增線上入口後既有同機棋盤失效
- **前置條件**：環境「瀏覽器」首頁。
- **輸入**：選「同機雙人」，左右兩席各投欄 1，回模式選單。
- **觀測通道**：同機棋盤、紅黃回合、模式選單
- **預期輸出**：欄 1 底兩格為依回合交替的紅黃棋；可見模式選單。
- **必須不變**：首顆棋在第二手後仍位於欄 1 底格。
- **預期 Red**：入口進入線上房表單或第二手不換色。
- **需求依據**：FR-017、US1-8
- **來源**：UI O5、§4 同機雙人；規格原規則

#### C29 人機入口

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單與人機棋盤
- **意圖**：防止新增線上入口後人機無法完成回合
- **前置條件**：環境「瀏覽器」首頁。
- **輸入**：選「人機對戰」；玩家可操作時投欄 1，觀察電腦完成一手；回模式選單。
- **觀測通道**：畫面玩家與電腦席位、棋盤、電腦回合控制
- **預期輸出**：顯示玩家與電腦；電腦回合期間玩家欄位停用，電腦完成合法落子後再輪到玩家，並可回模式選單。
- **必須不變**：玩家已確認棋子的位置。
- **預期 Red**：電腦回合仍可連下或未見電腦走棋。
- **需求依據**：FR-017、US1-8
- **來源**：UI O5、§4 人機對戰

#### C30 線上棋盤外觀與鍵盤

- **類型**：TDD Slice
- **介面／seam**：F1、F2／桌遊棋盤、欄按鈕與回合
- **意圖**：防止線上棋盤失去指定外觀或可操作性
- **前置條件**：Fixture「瀏覽器雙席空盤」，兩頁。
- **輸入**：以 Tab 聚焦第 1 欄，P1 按 Enter 落子；P2 聚焦第 2 欄，按 Enter。
- **觀測通道**：顯示樣式、欄按鈕焦點與顯示文字、棋格
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅棋 #F76472、黃棋 #FFD15C，使用 system-ui、-apple-system、BlinkMacSystemFont、sans-serif 字體串。可辨識兩席及棋盤文字名稱，兩手均由可聚焦欄按鈕落在底格並提示回合。
- **必須不變**：第一顆棋落點在第二手後保留。
- **預期 Red**：鍵盤不能操作欄位，或棋色未達指定色。
- **需求依據**：FR-018、US1-8
- **來源**：UI §2、§3 O2、§3.4；規格 FR-018

#### C27 真雙頁同步量測

- **類型**：NFR 驗證
- **介面／seam**：F2、B3／真服務、雙前景頁面與畫面確認。
- **意圖**：防止對手超過 2 秒才看見已確認的落子與新回合。
- **前置條件**：環境「瀏覽器」，同一台機器兩個前景且連線的情境，無額外網路延遲，正常同步排程。
- **量測步驟**：建立 4 局獨立的「瀏覽器雙席空盤」。每局由實際先手與次手按欄 1、2、1，每次等對手頁顯示該手及新回合才送下一手。用共同單調時基記錄發起頁確認成功時刻與對手頁同時顯示該手和新回合的首個時刻，取差值。兩頁棋格、手數、下一席比對同一手。
- **觀測通道**：真落子成功確認、另一頁的已確認盤面與回合狀態、12 筆時間差。
- **通過門檻**：12/12 筆各 ≤ 2.000 秒，無漏掉的樣本。
- **執行時機**：US1 所有功能案例完成後。
- **需求依據**：FR-004、NFR-001、SC-002、US1-4。
- **來源**：規格 NFR-001、SC-002；研究 §2、§4；UI O2。

### US2 離線後在期限內續局

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| Store sync／play／leave 配原 tokenHash、時鐘；配套 members、moves、savedGame | D1、D2、D3 | 命令首讀的實際保存、原席資格、是否改盤或續期 | Bearer 轉換、HTTP 狀態碼與 UI |
| Store assessRooms(Clock) | D2、D3 | 一次定時評估引起的保存與裁定 | HTTP 的命令歸因或排程接線 |
| playMove、syncRoom、leaveRoom | B2、B3 | 真路徑授權、接線、回應、可讀終態 | online 排程啟用時無法單由首讀辨識寫入者 |
| 保留狀態的原頁重整、離線提示、盤面鎖定 | F3、F2 | 已確認盤面可見性與使用者結果 | 準確寫入時間和交易歸因 |

#### Fixtures

沿用已確認一手、六手直連前、七手終局及瀏覽器雙席空盤。到期棋局每列使用獨立 R。候選中 A 的最後在線固定 T0。若 B 最後確認為 T+29，T+30 時在線。若為 T+10，T+30 時暫離且仍有資格。若為 T0，T+30 時兩人均到期。

直接 Store 操作的必要參數為 `sync(R,h席,Clock)`、`play(R,h席,O(300),摘要,G,原下一手,3,Instant)`、`leave(R,h席,O(300),摘要,Clock)`。h 席為本案原受權身分；Clock 及 Instant 均固定在列所指定的時刻。準備時以兩席原雜湊與 T0 呼叫 ready，固定 A 為先手。HTTP 採相同角色、盤、時刻與操作值，在各自獨立的同型資料列執行。

#### C40 過期 A 同步只讀勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync；B3／syncRoom
- **意圖**：防止同步的到期資格、等待或裁定被錯誤更新
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 於 T+29 確認，B 待落第 2 手。
- **輸入**：T+30 由 A sync。 HTTP 無 body。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200，A canAct=false、presence=expired，finished、timeout，勝方 b，首讀已保存該裁定。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：A 的 lastSeenAt 變 T+30，或首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C47 過期 A 同步只讀等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync；B3／syncRoom
- **意圖**：防止同步的到期資格、等待或裁定被錯誤更新
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 於 T+10 確認，B 待落第 2 手。
- **輸入**：T+30 由 A sync。 HTTP 無 body。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200，A canAct=false、presence=expired，B presence=away，paused、in_progress、無勝方。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間；原結果也維持。
- **預期 Red**：A 回應可操作或提前判 B 勝。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C51 仍有期限的 B 返回時取得裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync；B3／syncRoom
- **意圖**：防止同步的到期資格、等待或裁定被錯誤更新
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 於 T+10 確認。T+30 A 已依 C47 查得 paused。
- **輸入**：T+39 由原 B sync；離 B 自己的期限尚差 1 秒。 HTTP 無 body。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200，原 b 能操作房內功能，B 為 online，finished、timeout、勝方 b，首次唯讀已保存；B 有效返回可更新至 T+39。
- **必須不變**：G、原盤、原手數及 A 時間 T0。
- **預期 Red**：B 回來仍顯示 paused 且儲存結果 in_progress。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C52 雙席均到期時同步作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync；B3／syncRoom
- **意圖**：防止同步的到期資格、等待或裁定被錯誤更新
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 A、B 的最後在線均 T0；分別用 A、B 作首次呼叫，各自重建前提。
- **輸入**：T+30 由該原席 sync。 HTTP 無 body。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200，請求者 canAct=false，finished、void、winnerMemberId=null；首讀已保存。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：一席因同步被續期或被列為勝方。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C59 過期同步不得延長已裁定期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store sync；B3／syncRoom
- **意圖**：防止同步的到期資格、等待或裁定被錯誤更新
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 於 T+29 確認，T+30 A 已依 C40 同步並保存 B timeout 勝。
- **輸入**：T+31 由原 A 再 sync。 HTTP 無 body。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200，A canAct=false 及 expired；已確認的 timeout 勝方 b。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間，含原結果；A 為 T0，B 為 T+29。
- **預期 Red**：返回後 A 時間變成 T+31 或裁定改寫。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C41 過期當前席落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play；B2／playMove
- **意圖**：防止到期落子跳過獨立裁定或寫入非法棋步
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+29，A 當前。
- **輸入**：T+30 A 送 G、手 3、欄 3、O(300)。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：403 RECONNECT_EXPIRED；Store 拒絕。首讀結果為 timeout，勝方 b。C48 的 HTTP 拒絕與 Store 無成功結果驗證暫停，公開唯讀返回可驗 in_progress。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：拒絕後保存結果仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C42 在線勝方當前席落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play；B2／playMove
- **意圖**：防止到期落子跳過獨立裁定或寫入非法棋步
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+29，B 當前。
- **輸入**：T+30 B 送 G、手 2、欄 3、O(300)。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：409 GAME_FINISHED；Store 拒絕。首讀結果為 timeout，勝方 b。C48 的 HTTP 拒絕與 Store 無成功結果驗證暫停，公開唯讀返回可驗 in_progress。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：B 成功落第 2 手，或拒絕後結果仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C48 仍有資格但暫離的當前席落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play；B2／playMove
- **意圖**：防止到期落子跳過獨立裁定或寫入非法棋步
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+10，B 當前。
- **輸入**：T+30 B 送 G、手 2、欄 3、O(300)。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：409 GAME_PAUSED；Store 拒絕。首讀結果為 paused，in_progress 且無勝方。C48 的 HTTP 拒絕與 Store 無成功結果驗證暫停，公開唯讀返回可驗 in_progress。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：因落子把 B 當成已返回，或提前判 B 勝並保存。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C53 雙過期時當前席落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play；B2／playMove
- **意圖**：防止到期落子跳過獨立裁定或寫入非法棋步
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+0，A 當前。
- **輸入**：T+30 A 送 G、手 3、欄 3、O(300)。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：403 RECONNECT_EXPIRED；Store 拒絕。首讀結果為 void，無勝方。C48 的 HTTP 拒絕與 Store 無成功結果驗證暫停，公開唯讀返回可驗 in_progress。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：回拒絕但首讀未作廢。
- **需求依據**：FR-005、FR-010、FR-015、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C43 過期席離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave；B3／leaveRoom
- **意圖**：防止到期離房以錯誤的事件順序裁定
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+29，盤面為已確認一手。
- **輸入**：T+30 原 A 用 O(300) 離開 R。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：403 RECONNECT_EXPIRED；Store 拒絕；首讀為 timeout，勝方 b，A 原席未被釋出。
- **必須不變**：G、原棋步與手數、先手及兩席與原時間。
- **預期 Red**：以認輸代替 timeout，或拒絕時未保存 timeout。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C44 已符合勝方條件的 B 離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave；B3／leaveRoom
- **意圖**：防止到期離房以錯誤的事件順序裁定
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+29，盤面為已確認一手。
- **輸入**：T+30 原 B 用 O(300) 離開 R。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200 及原 B 的離開收據；Store 顯示離席成功；首讀為 timeout，勝方 b，B 席釋出。
- **必須不變**：G、原棋步與手數、先手及A 的席位與 T0。
- **預期 Red**：B 離開時先判其認輸，結果變 A 勝。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C49 仍有期限的暫離 B 離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave；B3／leaveRoom
- **意圖**：防止到期離房以錯誤的事件順序裁定
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+10，盤面為已確認一手。
- **輸入**：T+30 原 B 用 O(300) 離開 R。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：200 及原 B 的離開收據；Store 顯示離席成功；首讀為 resignation，勝方 a，B 席釋出。
- **必須不變**：G、原棋步與手數、先手及A 的席位與 T0。
- **預期 Red**：把 B 的離開視為曾返回，判 B timeout 勝或未裁定。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C54 雙過期時 A 離房

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store leave；B3／leaveRoom
- **意圖**：防止到期離房以錯誤的事件順序裁定
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 B 最後在線 T+0，盤面為已確認一手。
- **輸入**：T+30 原 A 用 O(300) 離開 R。
- **觀測通道**：直接 Store 首讀；HTTP 回應後亦立即首讀。先取 savedGame、moves、members，原同步個案使用該次同步輸出。
- **預期輸出**：403 RECONNECT_EXPIRED；Store 拒絕；首讀為 void、無勝方，兩席未被命令釋出。
- **必須不變**：G、原棋步與手數、先手及兩席與原時間。
- **預期 Red**：改判 B 認輸勝或維持 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4
- **來源**：OpenAPI 總則與 syncRoom、playMove、leaveRoom；DBML D2、D3；研究 §3

#### C56a 一次評估：另一席在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms
- **意圖**：防止一次時間評估漏存應有裁定或提前判決
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 只啟動 Store，B 最後在線 T+29。
- **輸入**：T+30 呼叫一次 assessRooms(固定 T+30 的 Clock)，無其他命令。
- **觀測通道**：呼叫結束立即讀 savedGame、moves、members；不做同步。
- **預期輸出**：已保存 timeout，勝方 b。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：呼叫完成後依然 in_progress。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：plan 定時評估、DBML D2、D3；研究 §3／Store 宣告

#### C56b 一次評估：另一席仍可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms
- **意圖**：防止一次時間評估漏存應有裁定或提前判決
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 只啟動 Store，B 最後在線 T+10。
- **輸入**：T+30 呼叫一次 assessRooms(固定 T+30 的 Clock)，無其他命令。
- **觀測通道**：呼叫結束立即讀 savedGame、moves、members；不做同步。
- **預期輸出**：保持 in_progress、無勝方，符合等待；評估的 paused 狀態無獨立唯讀 room seam。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：首讀提前保存 timeout 或 void。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：plan 定時評估、DBML D2、D3；研究 §3／Store 宣告

#### C57 一次評估：雙席均到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms
- **意圖**：防止一次時間評估漏存應有裁定或提前判決
- **前置條件**：Fixture「到期棋局」，除了指定的同步，其他請求全程停送。 只啟動 Store，B 最後在線 T+0。
- **輸入**：T+30 呼叫一次 assessRooms(固定 T+30 的 Clock)，無其他命令。
- **觀測通道**：呼叫結束立即讀 savedGame、moves、members；不做同步。
- **預期輸出**：已保存 void、無勝方。
- **必須不變**：G、原棋步和盤面、手數、先手及所有可讀原最後在線時間
- **預期 Red**：首讀誤判一席獲勝。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：plan 定時評估、DBML D2、D3；研究 §3／Store 宣告

#### C32 進行中認輸與重送

- **類型**：TDD Slice
- **介面／seam**：B3、D1、D2／leaveRoom
- **意圖**：防止主動認輸重送又改寫棋局
- **前置條件**：Fixture「已確認一手」。
- **輸入**：A 在 T0 用 O(300) 離開；首讀後再原樣重送。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。 末了 B 用 syncRoom。
- **預期輸出**：兩次 200，重播為原收據且 room=null；首讀已是 resignation、勝方 b，A 席釋出。B 顯示 finished、原盤，無下一手。
- **必須不變**：原棋步與手數；重播前的終局及勝方。
- **預期 Red**：回離開成功但首讀仍進行中，或重播改變勝方。
- **需求依據**：FR-008、FR-016、US2-1
- **來源**：OpenAPI leaveRoom、GameSnapshot；DBML D2

#### C33 暫停時仍有資格者離開

- **類型**：TDD Slice
- **介面／seam**：B3、D2／leaveRoom
- **意圖**：防止把暫停對局的合法離開當成無效果
- **前置條件**：Fixture「已確認一手」。 A 最後在線 T0，B 在 T+4 同步。
- **輸入**：T+5，由 B 送 O(300) 離開。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：200；resignation、勝方 a、B 席釋出。
- **必須不變**：原棋步、手數與 A 的最後在線時間 T0。
- **預期 Red**：成功離房但結果保持 in_progress。
- **需求依據**：FR-008、FR-009、US2-1
- **來源**：OpenAPI leaveRoom；DBML D2、D3

#### C35 5 秒前仍可行棋

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／playMove、syncRoom
- **意圖**：防止5 秒門檻以錯誤資格放行行棋
- **前置條件**：Fixture「已確認一手」。 B 待第 2 手，最後在線 T+4。 A 最後在線 T0。
- **輸入**：T+4.999999 B 送第 2 手欄 2。 目標落子用 G 與 O(300)，首讀前停其他請求。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：200；B 落欄 2 底格，下一手 A，moveCount=2。
- **必須不變**：A 的原第 1 手與雙方最後在線時間。
- **預期 Red**：提前鎖盤並回 GAME_PAUSED。
- **需求依據**：FR-005、FR-009、FR-010、US2-2
- **來源**：OpenAPI playMove、syncRoom；DBML D3

#### C36 恰到 5 秒鎖盤

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／playMove、syncRoom
- **意圖**：防止5 秒門檻以錯誤資格放行行棋
- **前置條件**：Fixture「已確認一手」。 B 待第 2 手，最後在線 T+4。 A 最後在線 T0。
- **輸入**：T+5 B 送第 2 手欄 2。 目標落子用 G 與 O(300)，首讀前停其他請求。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：409 GAME_PAUSED，只有原第 1 手。
- **必須不變**：原棋步、手數和雙方最後在線。
- **預期 Red**：回 200 且多一手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2
- **來源**：OpenAPI playMove、syncRoom；DBML D3

#### C37 超過 5 秒且暫離席當前

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2、D3／playMove、syncRoom
- **意圖**：防止5 秒門檻以錯誤資格放行行棋
- **前置條件**：Fixture「已確認一手」。 補 B 第 2 手欄 2 於 T0，改由 A 當前；B 在 T+4 同步。 A 最後在線 T0。
- **輸入**：T+5.000001 A 送第 3 手欄 3。 目標落子用 G 與 O(300)，首讀前停其他請求。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：409 GAME_PAUSED；A 落子不視為返回，仍只有原兩手。
- **必須不變**：原兩步、雙方時間與原結果。
- **預期 Red**：A 落子後自行恢復在線並落第 3 手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2
- **來源**：OpenAPI playMove、syncRoom；DBML D3

#### C39 重啟保留期限與原席

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1～D3／syncRoom、joinRoom
- **意圖**：防止重啟重設 30 秒期限或讓房碼接管
- **前置條件**：Fixture「已確認一手」。 A、B 最後在線 T0；各列獨立，關閉第一個 HTTP 服務。
- **輸入**：同庫開第二個服務。列① A 在 T+29 同步，B 隨後也在 T+29 同步；列② T+29 由持 K 的 X 嘗試加入 O(300) 與同步，T+30 由 A 同步（B 最後在線 T0）。
- **觀測通道**：重啟後先讀 Store 的棋步及時間，再對照 HTTP 回應；每次目標後首讀。
- **預期輸出**：重啟首讀兩席 T0、棋步仍 (1,1)。①兩位以原身分得 200 且續局為 playing，B 當前。② X 加入 409 ROOM_UNAVAILABLE、同步 403 ROOM_FORBIDDEN；到期 A 僅可讀 finished／void、canAct=false，仍為 T0。
- **必須不變**：R、K、G、座位識別及落點，②雙方原時間。
- **預期 Red**：重啟後第 1 手消失，或 T+30 後仍允許操作。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3、US2-4
- **來源**：OpenAPI syncRoom、joinRoom；研究 §3、§4；DBML D1～D3

#### C34／C60 終局先確認再離開

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D1、D2／playMove、leaveRoom
- **意圖**：防止後來的離開覆蓋已提交的終局
- **前置條件**：Fixture「六手直連前」。
- **輸入**：A 以 O(107) 完成第 7 手欄 1 並收到成功，立即首讀確認 A connect_four 勝。其後 A 才用 O(300) 離開。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：離開 200 且 A 不再占席；首讀仍 connect_four、勝方 a、7 手。
- **必須不變**：已提交的七手順序、G、原裁定與勝方。
- **預期 Red**：離開後改為 resignation、勝方 b。
- **需求依據**：FR-006、FR-008、FR-016
- **來源**：OpenAPI leaveRoom、playMove；DBML D2

#### C61 認輸先確認再嘗試最後一手

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／leaveRoom、playMove
- **意圖**：防止認輸後行棋改寫原判
- **前置條件**：Fixture「六手直連前」。
- **輸入**：B 先以 O(300) 離開，收到 200 後立刻首讀確認 A 因 B 認輸獲勝，A 再以 O(301) 送 G、手 7、欄 1。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)；另見命令回應。
- **預期輸出**：後送落子 409 GAME_FINISHED，首讀仍只有六手，resignation、勝方 a。
- **必須不變**：原六手盤面、勝方與 resignation。
- **預期 Red**：接受第 7 手把結果改成 connect_four。
- **需求依據**：FR-005、FR-008、FR-016
- **來源**：OpenAPI playMove、leaveRoom；DBML D2

#### C38／C62 原頁等待、重整與到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／隔離連線、原頁重整、真同步。
- **意圖**：防止短暫斷線使原席與已確認對局無法恢復。
- **前置條件**：環境「瀏覽器」「時間與先手」，兩份獨立的「瀏覽器雙席空盤」，以 P1／P2 依實際先手命名，隔離 P1 的連線，P2 在指定時刻維持確認。
- **輸入**：
  1. 每局 P1 在 T0 按第 1 欄，兩人確認第 1 手和 P2 回合後隔離 P1。
  2. T+5 由 P2 同步，查看欄按鈕並嘗試操作第 2 欄。
  3. 續局列在 T+29 恢復 P1 原頁連線並重整，P2 仍在線。
  4. 逾時列維持 P1 離線至 T+30，P2 已於 T+29 確認。P2 觀察裁定，之後 P1 恢復連線並重整原頁。
- **觀測通道**：兩頁確認的手數、回合、原席、盤面、結果與欄按鈕；同步顯示的狀態。
- **預期輸出**：
  1. 兩頁均有欄 1 底格的一顆 P1 棋，P2 回合。
  2. P2 顯示「等待重連」，棋格保留且欄位停用，仍只有 1 手。
  3. P1 以原房、原席恢復，兩頁同為 1 手與 P2 回合，P2 欄位解鎖。
  4. P2 看到對手重連逾時及自己獲勝。P1 返回後看到同一結果，不能續局，兩頁鎖盤。
- **必須不變**：原房、原席身分、棋局 ID、欄 1 底格及手數。已裁定的逾時勝負不受返回影響。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4。
- **來源**：規格 US2 Independent Test；UI O3、§4；OpenAPI syncRoom。

### US3 在同一房間交換訊息

#### Seams

| 公開邊界 | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| sendMessage、listMessages、同庫重啟後再讀 | B4、D4 | 授權、提交、順序、原收據、跨重啟取回 | 畫面是否以純文字呈現；現有資料只有 HTTP 聊天入口 |
| sendMessage 後以 savedGame、moves、members 首讀 | B4、D1～D3 | 棋局隔離、時間影響、可讀的裁定 | online 排程可能搶先寫入；無合資格席時無公開訊息首讀 |
| 輸入、傳送、雙頁聊天清單與重整 | F4、F3 | 純文字、暱稱、順序、房外提示與恢復 | 原收據與儲存交易歸因 |

#### Fixtures

沿用已確認一手、到期棋局和兩則已確認訊息。每組用原身分及真回應識別。


#### C64 合法訊息序號及棋局隔離

- **類型**：TDD Slice
- **介面／seam**：B4、D4、D2／sendMessage、listMessages
- **意圖**：防止確認的聊天改變盤面或順序不一致
- **前置條件**：Fixture「已確認一手」。
- **輸入**：A 用 O(300) 送「你好」，收到 200 後 B 用 O(301) 送「換你了」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。 A、B 都各讀一次。
- **預期輸出**：兩個 200，收據帶序號 1、2、各自 memberId、暱稱及原文；雙席查得同一有序清單 [(1,a,小明,你好),(2,b,小華,換你了)]。
- **必須不變**：G、原盤、手數、先手、輪次與結果；第 1 則於第 2 則送達後保留原序號與原文。
- **預期 Red**：送訊息後換手，或兩頁的序號順序相反。
- **需求依據**：FR-012、FR-015、US3-1
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4

#### C65 空白不入列

- **類型**：TDD Slice
- **介面／seam**：B4、D4／sendMessage、listMessages
- **意圖**：防止純空白訊息被保存
- **前置條件**：Fixture「兩則已確認訊息」。
- **輸入**：A 用 O(300) 送兩個半形空格。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：400 MESSAGE_BLANK；GET 仍恰好原兩則。
- **必須不變**：既有清單及其順序、棋局。
- **預期 Red**：400 但查得第 3 則空白。
- **需求依據**：FR-013、US3-2
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；UI §5

#### C66 99／100／101 個 Unicode 碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／sendMessage、listMessages
- **意圖**：防止把字數邊界算成 UTF-16 單元或接受超長訊息
- **前置條件**：Fixture「兩則已確認訊息」。 每列隔離。
- **輸入**：A 用 O(300) 送 n 個「😀」（U+1F600），n=99、100、101。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：99、100 各 200 且查得第三則完整原文及序號 3。101 為 400 MESSAGE_TOO_LONG，GET 只剩既有兩則。
- **必須不變**：既有兩則序號、原文及順序；棋局。
- **預期 Red**：100 個碼位被拒，或 101 個碼位出現在清單。
- **需求依據**：FR-013、US3-2
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；規格 Assumptions；UI §5

#### C67a 房外訪客讀聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／listMessages
- **意圖**：防止持房碼的訪客能讀到房內訊息
- **前置條件**：Fixture「兩則已確認訊息」。 X 只持 K 與自己的 Bearer。
- **輸入**：X 查 R 的 GET messages。
- **觀測通道**：X 回應；A 以 GET messages 讀原清單。
- **預期輸出**：403 ROOM_FORBIDDEN，X 回應無任一房內訊息及房間快照。
- **必須不變**：A 持有的原序號 1、2 清單。
- **預期 Red**：X 回 200 或回應出現「你好」。
- **需求依據**：FR-013、SC-005、US3-2
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4

#### C67b 房外訪客寫聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／sendMessage
- **意圖**：防止房外發訊息即使遭拒仍會入列
- **前置條件**：Fixture「兩則已確認訊息」。 X 只持 K 與自己的 Bearer。
- **輸入**：X 以 O(300) 對 R 送「房外測試」。
- **觀測通道**：X 回應；A 以 GET messages 讀原清單。
- **預期輸出**：403 ROOM_FORBIDDEN，X 回應無房內資料；A 恰好讀到原兩則。
- **必須不變**：原兩則與排序。
- **預期 Red**：回 403，但 A 的清單出現房外測試。
- **需求依據**：FR-013、FR-016、US3-2
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4

#### C68 讀聊天不改在線與棋局

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／listMessages；Store members、savedGame、moves
- **意圖**：防止查聊天被當成在線確認
- **前置條件**：Fixture「兩則已確認訊息」。 A、B 的最後確認為 T0，控制到 T+2。
- **輸入**：B GET messages，無 body。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：200，原兩則按序；首讀 B 的 lastSeenAt 仍為 T0。
- **必須不變**：兩席最後在線、既有訊息、G、原盤、手數、先手、輪次與結果。
- **預期 Red**：查詢回應正確，B 的 lastSeenAt 卻變成 T+2。
- **需求依據**：FR-010、FR-012、FR-015
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；DBML D3

#### C70 並行、重送及遺失回應的訊息收據

- **類型**：TDD Slice
- **介面／seam**：B4、D1、D4／sendMessage、listMessages
- **意圖**：防止回應遺失或並行重送造成重複訊息
- **前置條件**：Fixture「兩則已確認訊息」。
- **輸入**：A 以 O(300) 送「再試一次」兩次，B 同時以 O(301) 送「知道了」。保存第一份 A 的成功回應供比對，發起者不收到該份。三次完成且首次查詢後，A 按原身分再送同一 O(300) 同內容。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。 捕捉兩份 A 的並行回應及原樣重播回應。
- **預期輸出**：皆 200。只新增兩則，序號全集恰為 3、4，GET 依序號排序，順序由成功回應決定。A 各次原收據逐欄相同，再送後仍只有 4 則。
- **必須不變**：序號 1、2 原文、棋局、及首次確認後序號 3、4 的歸屬。
- **預期 Red**：收據序號改變，或出現兩則「再試一次」。
- **需求依據**：FR-012、FR-015、FR-016、US3-1
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；DBML D1

#### C45 過期 A 發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／sendMessage；Store 首讀
- **意圖**：防止到期聊天跳過裁定、憑空續期或給錯誤的寫入資格
- **前置條件**：Fixture「到期棋局」，已確認一手，B 最後在線 T+29，無訊息。停送其他命令。
- **輸入**：T+30 由原 A 以 O(300) 對 R 送「到期測試」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED。首讀 timeout、勝方 b。B 可讀到空清單。
- **必須不變**：原棋步、盤面、手數、兩人的最後確認時間。
- **預期 Red**：接受已過期的 A；合資格的 B 發送後被續期；或首讀結果與本列預期不同。
- **需求依據**：FR-010、FR-013、FR-015、US2-4
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；OpenAPI 總則；DBML D2、D3

#### C46 在線的 B 發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／sendMessage；Store 首讀
- **意圖**：防止到期聊天跳過裁定、憑空續期或給錯誤的寫入資格
- **前置條件**：Fixture「到期棋局」，已確認一手，B 最後在線 T+29，無訊息。停送其他命令。
- **輸入**：T+30 由原 B 以 O(300) 對 R 送「到期測試」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：200，B 的訊息收據序號 1。首讀 timeout、勝方 b。B 讀回唯一字串「到期測試」，寄件者 b、小華。
- **必須不變**：原棋步、盤面、手數、兩人的最後確認時間。
- **預期 Red**：接受已過期的 A；合資格的 B 發送後被續期；或首讀結果與本列預期不同。
- **需求依據**：FR-010、FR-012、FR-015、US2-4
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；OpenAPI 總則；DBML D2、D3

#### C50 暫離但具資格的 B 發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／sendMessage；Store 首讀
- **意圖**：防止到期聊天跳過裁定、憑空續期或給錯誤的寫入資格
- **前置條件**：Fixture「到期棋局」，已確認一手，B 最後在線 T+10，無訊息。停送其他命令。
- **輸入**：T+30 由原 B 以 O(300) 對 R 送「到期測試」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：200，B 的訊息收據序號 1。首讀 in_progress、無勝方，B 尚未返回。B 讀回唯一字串「到期測試」，寄件者 b、小華。
- **必須不變**：原棋步、盤面、手數、兩人的最後確認時間。
- **預期 Red**：接受已過期的 A；合資格的 B 發送後被續期；或首讀結果與本列預期不同。
- **需求依據**：FR-010、FR-012、FR-015、US2-4
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；OpenAPI 總則；DBML D2、D3

#### C55 雙席均到期時 A 發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2～D4／sendMessage；Store 首讀
- **意圖**：防止到期聊天跳過裁定、憑空續期或給錯誤的寫入資格
- **前置條件**：Fixture「到期棋局」，已確認一手，B 最後在線 T+0，無訊息。停送其他命令。
- **輸入**：T+30 由原 A 以 O(300) 對 R 送「到期測試」。
- **觀測通道**：回應後先讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**：403 RECONNECT_EXPIRED。首讀 void、無勝方。無合資格席以 GET 查實未入列。拒絕回應無成功收據，無公開訊息首讀。
- **必須不變**：原棋步、盤面、手數、兩人的最後確認時間。
- **預期 Red**：接受已過期的 A；合資格的 B 發送後被續期；或首讀結果與本列預期不同。
- **需求依據**：FR-010、FR-013、FR-015、US2-4
- **來源**：OpenAPI sendMessage、listMessages、Receipt；DBML D4；OpenAPI 總則；DBML D2、D3

#### C58a 落子不更新在線

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D1、D3／playMove 或 sendMessage；Store members
- **意圖**：防止非同步操作被誤當成在線確認
- **前置條件**：Fixture「已確認一手」。 時間 T+2。
- **輸入**：B 用 O(300) 對 G 下第 2 手欄 2。
- **觀測通道**：回應後立即讀 members(R)、moves(G)、savedGame(R)，首讀前不做同步。
- **預期輸出**：200、已保存第 2 手；兩席仍 T0。
- **必須不變**：原第 1 手及雙席的最後確認時間。
- **預期 Red**：B 的 lastSeenAt 變 T+2。
- **需求依據**：FR-010
- **來源**：OpenAPI 總則、syncRoom、playMove、sendMessage；DBML D3

#### C58b 發訊息不更新在線

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D1、D3／playMove 或 sendMessage；Store members
- **意圖**：防止非同步操作被誤當成在線確認
- **前置條件**：Fixture「已確認一手」。 時間 T+2。
- **輸入**：B 用 O(300) 送「時間保持」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：200、序號 1；兩席仍 T0。
- **必須不變**：雙席最後確認時間、G、原盤、手數、先手、輪次與結果。
- **預期 Red**：B 的 lastSeenAt 變 T+2。
- **需求依據**：FR-010
- **來源**：OpenAPI 總則、syncRoom、playMove、sendMessage；DBML D3

#### C79a 落子收據重播不更新在線

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D1、D3／playMove 或 sendMessage；Store members
- **意圖**：防止非同步操作被誤當成在線確認
- **前置條件**：Fixture「已確認一手」。 A 的第 1 手在 T0，以 O(101) 確認。
- **輸入**：在 T+2 以原 A 重播 O(101)、G、手 1、欄 1。
- **觀測通道**：回應後立即讀 members(R)、moves(G)、savedGame(R)，首讀前不做同步。
- **預期輸出**：200 及原棋步收據；兩席仍 T0，盤面保持 1 手。
- **必須不變**：雙席最後確認時間、棋局與原收據。
- **預期 Red**：回了正確收據但 A 的 lastSeenAt 被改成 T+2。
- **需求依據**：FR-010、FR-016
- **來源**：OpenAPI 總則、syncRoom、playMove、sendMessage；DBML D3

#### C79b 聊天收據重播不更新在線

- **類型**：TDD Slice
- **介面／seam**：B2、B4、D1、D3／playMove 或 sendMessage；Store members
- **意圖**：防止非同步操作被誤當成在線確認
- **前置條件**：Fixture「兩則已確認訊息」。 B 最後確認 T0，原第 2 則為 O(301)。
- **輸入**：在 T+2，以原 B 重播 O(301)、「換你了」。
- **觀測通道**：命令回應；立即讀 savedGame(R)、moves(G)、members(R)，再由具資格席 GET messages。
- **預期輸出**：200 及原第 2 則收據；仍恰兩則，兩席仍 T0。
- **必須不變**：雙席最後確認時間及已確認的清單、棋局、原收據。
- **預期 Red**：第二則收據正確，但 B 的 lastSeenAt 變 T+2。
- **需求依據**：FR-010、FR-016
- **來源**：OpenAPI 總則、syncRoom、playMove、sendMessage；DBML D3

#### C71 重啟後原席共同恢復棋局及訊息

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D1～D4／syncRoom、listMessages 與重啟
- **意圖**：防止重啟只回復棋局或只回復訊息
- **前置條件**：Fixture「兩則已確認訊息」。 A、B 最後確認 T0。由 B 按序對 G 投手 2 欄 2，再依序完成 1,2,1,2,1 至 7 手，A 連四。
- **輸入**：收到確認並保存後關閉 HTTP 服務，以同一資料庫重啟。在 T+2 由兩個原 Bearer 各做 syncRoom、GET messages。
- **觀測通道**：重啟前後 Store savedGame、moves、members 及兩個回應，取盤面與訊息快照。
- **預期輸出**：原房、原席、同一 G、7 手位置與手數、connect_four 且勝方 a；無下一手。A、B 同時讀回序號 1、2、原暱稱與內容，互相相等。
- **必須不變**：R、K、a、b、原棋局結果及兩則訊息。
- **預期 Red**：讀回完好的盤面卻只有一則訊息，或裁定被重置。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1
- **來源**：OpenAPI syncRoom、listMessages；DBML D1～D4；研究 §4

#### C63 同房雙頁收送、重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、B4／兩席聊天及房外訪客。
- **意圖**：防止房內文字無法按原順序恢復，或被房外會話讀取。
- **前置條件**：環境「瀏覽器」，A、B 已在「瀏覽器雙席空盤」依實際先手確認欄 1 底格一手。X 是第三個獨立情境，持房碼而無席位。
- **輸入**：
  1. A 在聊天區輸入「你好」，按「傳送」。
  2. B 看到第一則後輸入「換你了」，按「傳送」。
  3. 在期限內以 B 原分頁重整。
  4. X 以自己的房外身分對 R 嘗試讀訊息與送「房外測試」，查看訪客頁。
- **觀測通道**：A、B、X 的聊天畫面、棋盤、回合，房外 GET／POST。
- **預期輸出**：
  1. A、B 均只看到一則「你好」，發訊者小明。
  2. 兩頁均依序顯示「小明：你好」、「小華：換你了」所表示的暱稱、內容與順序。
  3. B 以原席恢復，同樣看到兩則及原次序，已確認盤面和當前席與 A 相同。
  4. X 看到 0 則，讀寫均遭拒絕。UI 的房外限制狀態顯示「僅房內玩家可讀取或傳送訊息」，A、B 清單未新增。
- **必須不變**：四步前已存在的一手棋局、輪次、手數與原房。重整及房外請求前已確認的兩則訊息保持原順序。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2。
- **來源**：規格 US3 Independent Test；UI §3 O4、§4 房外限制；OpenAPI listMessages、sendMessage。

#### C69 純文字顯示

- **類型**：TDD Slice
- **介面／seam**：F4／兩頁聊天清單。
- **意圖**：防止使用者文字被當成頁面標記。
- **前置條件**：Fixture「瀏覽器雙席空盤」，雙方可閱讀聊天。
- **輸入**：小明輸入 `<b>將軍</b>`，點「傳送」。
- **觀測通道**：小華的訊息清單文字、訊息項下的頁面元素及棋盤。
- **預期輸出**：小華看到原字串 `<b>將軍</b>`，含尖括號；使用者文字維持文字內容，未產生 b 標記。
- **必須不變**：原盤與回合。
- **預期 Red**：小華只看見粗體「將軍」，尖括號消失。
- **需求依據**：FR-014、US3-3。
- **來源**：UI §5 聊天包含符號；OpenAPI sendMessage、Message。

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機雙頁 2 秒內顯示已確認落子與新回合 | NFR 驗證 | C27 | 前提含前景頁、正常連線及畫面更新；12 筆個別判定。 |

## 需求涵蓋

| 需求 | User Story | 主要斷言案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C02、C11／C21 |
| FR-002 | US1 | C03、C04／C10、C05 |
| FR-003 | US1 | C07、C08、C11／C21 |
| FR-004 | US1 | C12、C11／C21、C26、C77、C27 |
| FR-005 | US1、US2 | C12～C19、C41、C42、C48、C53、C61 |
| FR-006 | US1 | C20／C22／C23、C24、C25、C11／C21、C34／C60 |
| FR-007 | US1 | C04／C10、C09、C78 |
| FR-008 | US2 | C32、C33、C34／C60、C43、C44、C49、C54、C61 |
| FR-009 | US2 | C35、C36、C37、C48、C38／C62 |
| FR-010 | US2、US3 | C35～C37、C38／C62、C39～C59 的到期列、C58a/b、C68、C79a/b |
| FR-011 | US2 | C38／C62、C39、C71、C78 |
| FR-012 | US3 | C64、C46、C50、C68、C70、C71、C63 |
| FR-013 | US3 | C65、C66、C67a/b、C63 |
| FR-014 | US3 | C69 |
| FR-015 | US1～US3 | C76、C39、C40～C57 的首讀列、C64、C71、C63 |
| FR-016 | US1～US3 | C01、C02、C05、C06／C73、C08、C18／C72、C19、C31、C32、C34／C60、C61、C67b、C70 |
| FR-017 | US1 | C28、C29 |
| FR-018 | US1 | C30 |
| NFR-001 | US1 | C27 |
| SC-001 | US1 | C11／C21 |
| SC-002 | US1 | C27 |
| SC-003 | US1 | C18／C72 |
| SC-004 | US2、US3 | C38／C62、C39、C71 |
| SC-005 | US3 | C63、C67a |

FR-002、FR-007、FR-016 與 SC-003 的獨立錯誤、原收據、競爭與交易斷言由後端組取證。瀏覽器旅程依既定範圍保護正常雙頁行為。FR-014、FR-017、FR-018、SC-001、SC-002、NFR-001 的核心驗收條件涉及使用者介面與實際更新時間，後端組僅提供合約或資料層支援。跨故事情境由 C39、C71 的恢復及 C05、C08、C18／C72、C19、C31、C32、C70 的競爭、重播及權限承接。

## 風險與未涵蓋

- **到期命令的歸因**。HTTP online context 可能啟動每秒評估，先於目標命令寫入。C40、C47、C51、C52、C59 的同步，C41、C42、C48、C53 的落子，及 C43、C44、C49、C54 的離房均保留 HTTP 接線、原 Bearer 與回應保護，並各自以直接 Store 排除 HTTP 排程及其他頁面。原資格、輪次、輸入、時點及遊戲狀態在兩條路徑一致。C56a/b、C57 只執行一次 Store assessRooms，測量該次評估。暫停的儲存狀態缺公開房間唯讀查詢，C56b 可驗原棋局保持及未提早終局，持久化的 paused 本身待具名唯讀入口。
- **公開候選與證據上限**。HTTP 與 OnlineRoomService 的 play、leave、sync 是相同命令的傳輸、授權候選。Service 宣告有 authorization，完整實作及獨立接線未見證據。OnlineRoom 的 play、resign、evaluate、checkIn 只提供領域計算。createGame、addMove 是低階存取，C76 只保護存取。members、moves、savedGame 可作首讀。POST sync 能改寫裁定和期限，排程的 assessRooms 亦可另行完成裁定，均不得拿來補做命令的唯讀取證。對已釋出席位，members 只回有效會員，故離席後該席的歷史 lastSeenAt 無法由此查詢。來源為研究 §3、Store／Service 摘錄與 OpenAPI。
- **聊天到期寫入**。C45、C46、C50、C55 只有 B4 公開寫入合約。GET 可在合資格席讀回訊息，不能驗期限或棋局，故先取 Store 唯讀資料。C55 雙席均過期，缺可用席位或公開唯讀訊息入口，無法直接證明拒絕的訊息未保存。四列均保留各自的回應及可讀終態。需要隔離 online 排程或辨識寫入者，才能把保存裁定歸因給 POST messages。Clock 固定本身不足以區分寫入者。
- **時鐘、順序與 UI 接線**。測試環境宣告可註冊 Clock 與先手，實際 bean 採用與排程隔離需在服務可執行時驗證。直接 Store 須先有遷移可供獨立載入。C26、C77 需證實瀏覽器可控制交付的真實回應次序；等待與重試不足以證明順序。前端參考 package 只有 dev、build，測試命令依研究為待建，未見可觀察的公開前端模組入口。C63 的房外頁提示依 UI 合約，觸發路徑需在正式接線確認。人機案例只承諾既有可見回合，AI 策略細節缺依據。
- **交易中斷**。C74 缺在棋步或訊息變更後、收據提交前的公開故障注入點，不能判定失敗時無部分提交。C75 缺在評估寫入後、提交前的公開故障注入點，不能判定中斷後重試沿用原在線時間。已選重送和單次評估仍保護正常提交效果。
