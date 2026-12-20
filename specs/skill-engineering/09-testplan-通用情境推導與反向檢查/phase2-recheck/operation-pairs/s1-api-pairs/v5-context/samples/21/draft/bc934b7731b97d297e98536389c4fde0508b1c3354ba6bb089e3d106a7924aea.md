# 四子棋線上雙人對戰測試規劃

Phase 2 步驟 5 首次完整規劃。路徑以 `project/` 為根。規格與設計皆位於 `specs/001-connect-four-online/`，下文的 `spec.md`、`plan.md`、`research.md`、`techstack.md`、`contracts/openapi.yaml`、`data/data-model.dbml`、`ui/plan.md` 皆相對於該功能目錄。案例標題首欄是開發順序，次欄是 [selected.md](selected.md) 的對應 ID。

## 測試範疇

涵蓋房碼訪客、房內身分、行棋、同步、終局、逾時、離開、收據、聊天、重啟及既有模式。對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管及歷史清單依 spec Out of Scope 排除。所有 FR、NFR、SC 均有案例，公開證據不足的部分效果見風險。

固定合約 `info.description` 的共用交易語意。合法受影響請求在回應前須保存期限裁定，即使拒絕或回原收據。正好 30 秒生效，暫停中的未逾期玩家仍具會籍，僅同步能續期。已裁定的合資格離開僅釋席，未裁定的合資格離開判認輸。共用規則來源為 FR-008～011、FR-016、合約 moves／sync／leave／messages 與 D1～D4。重播收據比對原結果，快照比對當前狀態。多個拒絕條件同時成立而合約未指定順序時，只斷言拒絕及必要的保存副作用。獨立變動角色、時間、有效會籍、當前手與命令種類，避免先被另一條件擋住。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
|---|---|---|---|---|---|
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2、§3.3 O2、§3.4、§4–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§3.4、§4–5 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom，data/data-model.dbml D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml D1 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml D2 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml D3 | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml D4 | US3 | 後端 |

## 測試組

| 組 | 介面 | 層級與命令 | 來源 |
|---|---|---|---|
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL，`mvn -f connect-four/backend/pom.xml verify` | research.md §3–4、techstack.md |
| 瀏覽器 | F1–F4 | Playwright Chromium，`npm --prefix connect-four/frontend run test:e2e` | research.md §4、techstack.md |

延遲的快照使用公開畫面輸入和 HTTP 回應交付順序。若待建前端公開穩定的快照入口，可以用 research.md §4 的 `npm --prefix connect-four/frontend test` 做同一 F2 行為的較小測試。F1～F4 仍歸瀏覽器組。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
|---|---|---|---|
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房、身分、起局、棋步及唯讀持久化觀測 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的房、原角色、棋步與同房快照 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用會籍、棋局、終局與時間控制，驗聊天對期限的影響 |

## Seams

| 公開入口 | 介面 | 能抓到 | 抓不到、候選取捨及最早可用 |
|---|---|---|---|
| Store.registerRoom／joinRoom／ready／leave，members、savedGame | D1、D2 | 席位交易、收據、補位與唯一棋局 | HTTP 狀態及畫面；createRoom／addMember／createGame 只做直接前置或寫入原語，無准入等價依據。連線及遷移就緒後從 D01 起。research.md §3 與 Store 摘錄。 |
| Store.play／leave／sync／assessRooms(Clock)，members／savedGame／moves | D1–D3 | 第一個寫入者提交的棋步、裁定、席位及在線時間 | 不驗 HTTP 路由。直接建構 Store，沒有 HTTP context 或排程。讀取端僅 SELECT，不能觸發裁定。addMove 只做資料前置。Store 交易用例自 D04 起，期限隔離自 US2 C36 起。research.md §3–4 與 Store 摘錄。 |
| OnlineRoom.play／resign／finish／snapshot／evaluate／checkIn／away／expired | B2、B3 的領域候選 | 重力、連四與時間計算 | 沒有認證、鎖、收據或提交。finish 是已知結果寫入，不能替代觸發操作；保留同效果的公開 Store/HTTP 案，領域單測不重跑。research.md §3。 |
| POST rooms／join／ready，POST moves，POST leave／sync；Service.create／join／ready／play／leave／sync | B1–B3 | HTTP schema、Bearer、錯誤碼、快照與實際接線 | Service 不提供 HTTP 映射。同步含寫入，不能作被拒操作的首個存證。HTTP 自 C01 起待接線。定時來源由參考排程宣告證明，呼叫 Service.assessRooms，有排程接線仍待查；可手動執行 Store.assessRooms 隔離。 |
| POST／GET messages | B4、D4 | 法定會籍、原文、收據、序號、持久化往返 | GET 只取訊息，須等端點上線且先驗 C66；過期或已離席讀取受限制。沒有可確認的等價 Service／Store 聊天入口。對期限以 Store 唯讀首讀，再由仍有權讀取的席查看 GET，必要時用先存證後的授權觀測。 |
| 模式選單、兩個正式頁面、狀態文字、棋盤欄與聊天 | F1–F4 | 可操作性、席位視角、晚到回應、重整、純文字 | 無法獨立證明裁定寫入者或交易內順序。正式畫面與真 HTTP 接好後各自從 J1～J3 起。ui/plan.md §3–5。 |

## 測試資料與環境

- **資料庫**：各案例與每組參數開始前使用獨立 MySQL 8.4 InnoDB `connect_four_test`，以 Flyway 建空庫，結束後銷毀。重啟案例保留該次同一資料庫。研究 §3–4 與本地測試環境摘錄證明連線、重啟、時鐘註冊入口。第一次讀取以獨立連線呼叫 Store 公開查詢。
- **時間**：T = 2026-12-13T00:00:00Z。非時間個案固定 T。只有同步更新 lastSeenAt。直接 Store 案以指定 Instant 或固定 UTC Clock 遞移，Clock 值寫為 T+n。到期首讀從設前置後直到觀測完成均無其他玩家流量，不啟動排程。HTTP 案須先證明同一合約路由接同一時鐘、測試環境可停用排程且保留其他業務接線；固定時鐘後推進並不隔離排程。需要顯示的瀏覽器可等待事件，精準門檻仍由 Store 與受控 HTTP 驗證。
- **亂數**：接入可控首手來源時固定先手小明，C11 另外走小華先手分支。畫面未固定先手時由開局宣告取 P（先手）與 Q（另一位），後續輸入依角色，預期不分支。
- **憑證與資料重置**：每案例有小明 A、小華 B、小美 X 及必要時小林 Y 各自獨立有效測試 Bearer，高熵原憑證由該分頁或測試建立。直接 Store 的 `hA` 等為各憑證的 32 位元組雜湊。房碼 R.code、房 ID R.id、棋局 ID G、席位 A.id／B.id 均取本案前置或首次回應。HTTP 遺失回應表示首次傳送已提交但呼叫端丟棄回應。
- **交易及併發**：由兩個獨立呼叫端同時提交兩請求，以共同釋放點要求重疊提交，不以此推定鎖順序。兩個已知先後以第一個提交結果返回及首讀為第二個操作前提。各時間矩陣試驗不復用曾被另一角色命令更新的房。
- **畫面**：Playwright Chromium 各玩家獨立 BrowserContext，服務為 8194、5194，開發服務為 8193、5193。J2 隔離 A 的全站網路直到返回，受控時鐘及分頁重整須在正式接線後驗證。C32 兩頁前景且連線，無額外延遲，在同一單調時計上記兩個畫面事件。
- **故障**：透過 Store 公開 JDBC Connections 在命令當次提供不可用連線，首讀及重試前恢復。若環境能在公開連線邊界控制提交前故障，可檢核真正中途回滾，所需能力見風險。

### Fixtures

| 名稱 | 內容與建立方式 | 最早可用 |
|---|---|---|
| S1 單席 | 空庫於 T 呼叫 registerRoom，暱稱小明、邀請碼 K7M4PX、hA、鍵 k01。Store 直接入參的 UUID 由測試端分配。 | US1 D01 後 |
| S2 雙席 | S1，以 hB、小華、K7M4PX、鍵 k02 呼叫 joinRoom。 | US1 D02 後 |
| S3 空局 | S2，T 依 A、B 順序 ready(k03、k04)，固定 A 或案指明的 B 先手。 | US1 D03 後 |
| S4 一手 | S3，先手 play(k05,G,1,1,T)。 | US1 D04 後 |
| S5 終局 | S3，依次落 1,2,1,2,1,2,1，鍵 k31～k37，T 固定。 | US1 C25 後 |
| S6 六手待勝 | S3，以各當前席、鍵 k31～k36 及正確手數落 1,2,1,2,1,2。 | US1 D04 後 |
| H1 單席 | A POST rooms，`{operationId:k01,nickname:"小明"}`，保留回應房碼與識別。 | US1 C01 後 |
| H2 雙席 | H1，B POST join，`{operationId:k02,nickname:"小華",code:R.code}`。 | US1 C03 後 |
| H3 空局 | H2，A、B POST ready，各用 k03、k04。固定 A 先手。 | US1 C11 後 |
| H4 一手 | H3，A POST moves `{operationId:k05,gameId:G,turnNumber:1,columnNumber:1}`。 | US1 C14 後 |
| H5 時間局 | H3 或指明的 H4，T 時兩席最後在線均為 T；以 C39/C46 的同步前提安排另一席最後在線。每組重建。 | US2 H46 後 |
| S7 時間局 | S3 或指明的 S4，T 時兩席最後在線均為 T；依各案指定在 T+25.001、T+20 或 T+29.999 秒用原憑證同步 B。個案指定的時間優先。 | US2 C39 後，需同步建立時依 C41 或 C46 已確認觀測 |
| H6 對話 | H4，A POST messages `{operationId:k06,messageText:"你好"}`，B 以 k07 送「換你」。 | US3 C66 後 |
| V1 開局雙頁 | 兩個新頁從「線上雙人」進入，以小明「建立房間」、小華輸入返回的房碼「加入房間」，各點「準備」。 | US1 J1 後 |

## 測試案例

**比對方式**：等於為值相等，JSON 物件欄位按名稱深比較，陣列按順序逐項比較。恰一／零為數量 1／0。相同收據比較完整原收據及 HTTP 原狀態，room 分開比較。隱私斷言比較整個回應不得含房快照、既有訊息、憑證。拒絕指目標操作未生效且有合約拒絕回應；只有來源確定才斷言數字與代碼。棋局不變時比棋局 ID、順序、盤、手數及結果；有裁定時盤和棋步不變，結果／勝方／下一手另按預期比較。成員不變比原成員集合、席位、ready、已列最後在線。持久化期望使用先回應後唯讀首筆已提交資料。UI 顏色比較計算後 RGB 等同指定色碼，空盤為 42 個空值。所有 ID 用來源回傳值，測試輸入鍵例 `kNN` = UUID `10000000-0000-4000-8000-0000000000NN`，NN 為兩位十進位字串；錯誤棋局 ID `20000000-0000-4000-8000-000000000099`。Store 的 requestHash 對每組目標與本段具體輸入固定為一致的 32 位元組摘要，不同語意改摘要。棋譜皆首手起交替，各步同時使用該局 ID、手數、欄及新的 k 鍵。

**端點簡寫**：rooms = `/api/online/rooms`，join = `/api/online/rooms/join`。其餘 ready、moves、sync、leave、messages 是 `/api/online/rooms/{R.id}/<末段>`。命令除 GET 外均為 POST。起始回合 turnNumber=1、moveCount=0。棋步格式 `play(actor,k,G,手,欄,時間)` 對應 Store 的 roomId、tokenHash、operationId、requestHash、gameId、turn、column、now；HTTP JSON 使用 operationId、gameId、turnNumber、columnNumber。


## US1 與朋友從建房玩到終局

### 資料庫 TDD Slice

#### 001 D01 驗證新房提交第一席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：驗證新房提交第一席
- **前置條件**：資料庫、時間
- **輸入**：registerRoom(R.id,K7M4PX,A.id,小明,hA,k01,建房摘要,T)
- **觀測通道**：回傳房及 members(R.id)
- **預期輸出**：一個 waiting 房，房碼 K7M4PX，members 恰為 A、ready=false、lastSeenAt=T
- **必須不變**：無，空庫
- **預期 Red**：members 空清單
- **需求依據**：FR-001、FR-015

#### 002 D02 驗證補位交易的成員保存

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：驗證補位交易的成員保存
- **前置條件**：S1 單席
- **輸入**：joinRoom(K7M4PX,B.id,小華,hB,k02,加入摘要,T)
- **觀測通道**：回傳與 members(R.id)
- **預期輸出**：同房兩個不同有效席，新增的是 B
- **必須不變**：A 的席位、暱稱及時間
- **預期 Red**：回應成功但只讀到 A
- **需求依據**：FR-001、FR-015

#### 003 C06 防止兩人搶到同一空席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止兩人搶到同一空席
- **前置條件**：S1 單席
- **輸入**：B 與 X 同時 joinRoom(K7M4PX,各自 ID,小華／小美,hB／hX,k02／k08,各自摘要,T)
- **觀測通道**：兩個回傳及 members
- **預期輸出**：恰一成功，共兩席，第二席等於勝方
- **必須不變**：A 原席
- **預期 Red**：三個會員或兩個成功
- **需求依據**：FR-002、FR-016

#### 004 D03 驗證第二席準備提交一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame、members
- **意圖**：驗證第二席準備提交一局
- **前置條件**：S2 雙席
- **輸入**：A k03、B k04 依序 ready(R.id,各自雜湊,鍵,摘要,T,A 先手)
- **觀測通道**：兩個回傳、members、savedGame
- **預期輸出**：首次只有 A ready 且 savedGame 空；第二次雙方 ready，savedGame 一局、A 先手、零棋步、in_progress
- **必須不變**：原席位及暱稱
- **預期 Red**：只準備一人即有棋局或雙準備後無保存
- **需求依據**：FR-003、FR-015、US1-3

#### 005 C11b 防止並行準備產生不同棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止並行準備產生不同棋局
- **前置條件**：S2 雙席
- **輸入**：A k03、B k04 同時 ready，固定 B 首手
- **觀測通道**：兩回傳、members、savedGame
- **預期輸出**：兩席均 ready，完成開局的回傳及任何已含棋局的回傳使用同一 G，唯一存局且 B 先手、無棋步
- **必須不變**：原座位
- **預期 Red**：兩個已開局回傳含不同棋局 ID
- **需求依據**：FR-003、FR-016、US1-3

#### 006 D04 驗證首步已提交

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame、moves
- **意圖**：驗證首步已提交
- **前置條件**：S3 空局
- **輸入**：play(A,k05,G,1,1,T)
- **觀測通道**：回傳、savedGame、moves(G)
- **預期輸出**：棋步恰為 (1,1)，保存 G 且結果 in_progress，回傳為 B 回合
- **必須不變**：先手與勝方 null
- **預期 Red**：成功但唯讀棋步空
- **需求依據**：FR-004、FR-005、FR-015

#### 007 C25 防止漏判直四

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame
- **意圖**：防止漏判直四
- **前置條件**：S6 六手待勝
- **輸入**：play(A,k37,G,7,1,T)
- **觀測通道**：play 回傳、savedGame、moves
- **預期輸出**：恰七手、位置 (1,4)，connect_four、A.id 獲勝，無下一手
- **必須不變**：前六手、G
- **預期 Red**：第七步已保存但結果 in_progress
- **需求依據**：FR-006、US1-6

#### 008 C26 防止漏判橫四

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame
- **意圖**：防止漏判橫四
- **前置條件**：S3 空局，依 1,1,2,2,3,3 下前六手
- **輸入**：play(A,k37,G,7,4,T)
- **觀測通道**：回傳及 savedGame
- **預期輸出**：connect_four 且 A.id 勝，無下一手
- **必須不變**：前六手、G
- **預期 Red**：七手後仍 in_progress
- **需求依據**：FR-006、US1-6

#### 009 C27 防止漏判任一斜向連四

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame
- **意圖**：防止漏判任一斜向連四
- **前置條件**：S3 空局，各走所列前綴
- **輸入**：各自完成 5,2,3,3,4,7,4,3,7,7,5,4,5,5 的第 14 手（B），以及 2,7,4,2,1,3,4,3,5,4,7,2,2,2,3 的第 15 手（A）
- **觀測通道**：回傳及 savedGame
- **預期輸出**：每組最後一步為 connect_four；勝方分別 B.id、A.id，無下一手
- **必須不變**：各組原棋步、G
- **預期 Red**：其中一個方向的最後手仍 in_progress
- **需求依據**：FR-006、US1-6

#### 010 C28 防止無連四滿盤漏判和局

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame
- **意圖**：防止無連四滿盤漏判和局
- **前置條件**：S3 空局，先下 2,5,1,5,3,4,1,6,2,3,7,6,3,5,3,7,2,1,4,1,3,2,2,1,6,6,7,6,7,4,6,4,1,4,7,2,5,5,5,3,4
- **輸入**：play(B,k72,G,42,7,T)
- **觀測通道**：回傳及 savedGame
- **預期輸出**：42 手、draw、winner=null、無下一手
- **必須不變**：前 41 手、G
- **預期 Red**：42 手仍 in_progress
- **需求依據**：FR-006、US1-6

#### 011 C29 防止最後一手的連四被滿盤和局蓋過

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、savedGame
- **意圖**：防止最後一手的連四被滿盤和局蓋過
- **前置條件**：S3 空局，先下 4,2,5,7,3,7,7,5,4,4,4,7,2,7,1,6,7,2,3,2,2,2,4,6,6,3,5,1,5,4,5,6,3,5,1,6,6,3,1,1,1
- **輸入**：play(B,k72,G,42,3,T)
- **觀測通道**：回傳及 savedGame
- **預期輸出**：42 手、connect_four、B.id 勝、無下一手
- **必須不變**：前 41 手、G
- **預期 Red**：保存 draw 且無勝者
- **需求依據**：FR-006、US1-6

#### 012 C78 防止同一操作鍵跨房雙提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、members、savedGame
- **意圖**：防止同一操作鍵跨房雙提交
- **前置條件**：兩個 S3，A 同憑證，各為當前席，兩房使用不同 ID 與邀請碼 K7M4PX、Q3B8XZ
- **輸入**：A 同時送 play(k08,各自 G,1,各房欄 1／2,T)，同鍵不同摘要
- **觀測通道**：兩回傳與兩房唯讀首讀
- **預期輸出**：恰一操作成功，只有勝方房增一手，敗方無新棋步
- **必須不變**：敗方房原棋局、兩房席位及時間
- **預期 Red**：兩房各增加一手，即使其中一個回應衝突
- **需求依據**：FR-016、SC-003

### 後端 TDD Slice

#### 013 C01 驗證建房回傳系統房碼和首席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、D1 members
- **意圖**：驗證建房回傳系統房碼和首席
- **前置條件**：資料庫，A 新 Bearer
- **輸入**：A {operationId:k01,nickname:"小明"}
- **觀測通道**：HTTP 回應及 members
- **預期輸出**：201，room.code 非空、room.status=waiting，新 A.id 對應唯一正式席，收據同房同席，無憑證外洩
- **必須不變**：無，空庫
- **預期 Red**：201 但無 room.code 或席位
- **需求依據**：FR-001、FR-015、US1-1

#### 014 C02 防止同一建房請求產生第二個房間

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、D1 members
- **意圖**：防止同一建房請求產生第二個房間
- **前置條件**：資料庫及時間
- **輸入**：A 送兩次 {operationId:k01,nickname:"小明"}，各重建測重疊與首回應丟失
- **觀測通道**：兩次 HTTP 及兩個回傳所指房的 members
- **預期輸出**：原 201 與整個收據相同，房碼／房／席均相同
- **必須不變**：首次提交的原席
- **預期 Red**：第二個回應指另一房或成員
- **需求依據**：FR-016

#### 015 C03 驗證房碼只分配同房空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join、D1 members
- **意圖**：驗證房碼只分配同房空席
- **前置條件**：H1 單席
- **輸入**：B {operationId:k02,nickname:"小華",code:R.code}
- **觀測通道**：HTTP 及 members
- **預期輸出**：201，room.id=R.id、youMemberId=B.id，兩有效席不同
- **必須不變**：A 原席
- **預期 Red**：B 成為 A 原席或落在不同房
- **需求依據**：FR-001、US1-1

#### 016 C04 防止已滿等候房增加第三席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join、D1 members
- **意圖**：防止已滿等候房增加第三席
- **前置條件**：H2 雙席
- **輸入**：X {operationId:k08,nickname:"小美",code:R.code}
- **觀測通道**：HTTP、members
- **預期輸出**：409 ROOM_FULL
- **必須不變**：原雙席、無 X
- **預期 Red**：第三人 201 或 members 含 X
- **需求依據**：FR-002、US1-2

#### 017 C10 防止單方準備就開局

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、D1、D2
- **意圖**：防止單方準備就開局
- **前置條件**：H2 雙席
- **輸入**：A {operationId:k03}
- **觀測通道**：HTTP、members、savedGame
- **預期輸出**：200，僅 A ready，room.game=null，無 savedGame
- **必須不變**：B ready=false、原席
- **預期 Red**：一人準備後已有棋局
- **需求依據**：FR-003、US1-3

#### 018 C11 驗證第二席準備時回傳唯一空局

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、D2 savedGame
- **意圖**：驗證第二席準備時回傳唯一空局
- **前置條件**：H2 雙席，A 用 k03 準備
- **輸入**：B {operationId:k04}；A 以原 k03 重送從 room 讀當前快照
- **觀測通道**：兩方 HTTP 及 savedGame
- **預期輸出**：兩邊 room.game.id 同 G，空盤、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 同為固定的 A（另組固定 B）
- **必須不變**：原席
- **預期 Red**：兩方快照先手或棋局不同
- **需求依據**：FR-003、US1-3

#### 019 C12 防止同鍵準備重播失去原收據

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、D2 savedGame
- **意圖**：防止同鍵準備重播失去原收據
- **前置條件**：H3 空局，保存 B 的 k04 準備回應
- **輸入**：B {operationId:k04}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：200 且 B 原收據，room.game.id=G
- **必須不變**：G、先手、原棋步
- **預期 Red**：重送回不同收據或棋局
- **需求依據**：FR-003、FR-016

#### 020 C12b 防止新鍵重按準備開第二局

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、D2 savedGame
- **意圖**：防止新鍵重按準備開第二局
- **前置條件**：H3 空局
- **輸入**：B {operationId:k08}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：room 如回傳棋局，其 ID 為 G，存局仍唯一 G
- **必須不變**：先手、空盤與原席
- **預期 Red**：同房棋局 ID 被替換
- **需求依據**：FR-003、FR-016

#### 021 C13 防止房外身分改準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、D1、D2
- **意圖**：防止房外身分改準備
- **前置條件**：H2 雙席
- **輸入**：X {operationId:k08}
- **觀測通道**：HTTP、members、savedGame
- **預期輸出**：拒絕且無 room 快照
- **必須不變**：雙席 ready=false，無棋局
- **預期 Red**：回傳成功或成員 ready 被改
- **需求依據**：FR-016

#### 022 C14 驗證非空欄最低空格落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：驗證非空欄最低空格落子
- **前置條件**：H3 空局，A 第 1 手欄 1、B 第 2 手欄 2 先提交
- **輸入**：A {operationId:k08,gameId:G,turnNumber:3,columnNumber:1}
- **觀測通道**：HTTP 快照、收據和 savedGame
- **預期輸出**：200，lastMove=(3,1,2,A 的棋色)，moveCount=3，currentMemberId=B.id、turnNumber=4，只新增第 3 手
- **必須不變**：原兩手、先手
- **預期 Red**：棋子落頂列或 moveCount 只讀到 2
- **需求依據**：FR-004、FR-005、US1-4

#### 023 C15 防止非當前玩家行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止非當前玩家行棋
- **前置條件**：H3 空局
- **輸入**：B {operationId:k08,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：409 WRONG_TURN
- **必須不變**：空局、A 當前席、無棋步
- **預期 Red**：B 200 或保存第 1 手
- **需求依據**：FR-005、US1-5

#### 024 C16 防止舊回合請求更新盤面

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止舊回合請求更新盤面
- **前置條件**：H4 一手
- **輸入**：各組 B 送 {operationId:k08,gameId:G,turnNumber:1,columnNumber:2} 及 {operationId:k08,gameId:錯誤棋局ID,turnNumber:2,columnNumber:2}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：均 409 STALE_TURN
- **必須不變**：原一手、G、in_progress
- **預期 Red**：回應 200 或新增一手
- **需求依據**：FR-005、US1-5

#### 025 C17 防止七顆棋擠進滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止七顆棋擠進滿欄
- **前置條件**：H3 空局，先依序落六手於欄 3
- **輸入**：A {operationId:k08,gameId:G,turnNumber:7,columnNumber:3}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：原六手及 in_progress
- **預期 Red**：加入第七手到欄 3
- **需求依據**：FR-005、US1-5

#### 026 C18 防止接受越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止接受越界欄
- **前置條件**：H3 空局
- **輸入**：A {operationId:k08,gameId:G,turnNumber:1,columnNumber:0}；新試驗改 columnNumber 為 8
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：空盤與未裁定
- **預期 Red**：任一 200 或新增棋步
- **需求依據**：FR-005、US1-5

#### 027 C19 防止終局後接受新落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止終局後接受新落子
- **前置條件**：S5 終局接 HTTP
- **輸入**：B {operationId:k38,gameId:G,turnNumber:8,columnNumber:2}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七手、A 的 connect_four 結果
- **預期 Red**：存在第八手或勝方變更
- **需求依據**：FR-005、FR-006、US1-5

#### 028 C20 防止房外身分下棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止房外身分下棋
- **前置條件**：H3 空局
- **輸入**：X {operationId:k08,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：403 ROOM_FORBIDDEN，無快照
- **必須不變**：空局與原席
- **預期 Red**：X 成功或落下一手
- **需求依據**：FR-016

#### 029 C21 防止同一棋步重試造成二次換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止同一棋步重試造成二次換手
- **前置條件**：H3 空局
- **輸入**：A {operationId:k05,gameId:G,turnNumber:1,columnNumber:1} 重疊；獨立再做已提交但未收首回應後重試
- **觀測通道**：兩回應及 savedGame 首讀
- **預期輸出**：200 各回同收據，一步 (1,1)，兩快照手數均為 1、B 當前
- **必須不變**：G、先手、未裁定
- **預期 Red**：兩手、第二收據與首次不同，或回合又回 A
- **需求依據**：FR-016、SC-003

#### 030 C22 防止同一回合以不同鍵雙提交

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止同一回合以不同鍵雙提交
- **前置條件**：H3 空局
- **輸入**：A 同時送 {k05,G,1,1} 與 {k08,G,1,2}，按 moves JSON 欄位
- **觀測通道**：兩回應及 savedGame
- **預期輸出**：恰一 200，僅有獲確認的那欄一手，成功快照輪到 B
- **必須不變**：G、起手及原結果
- **預期 Red**：兩個 200 或存兩手
- **需求依據**：FR-005、FR-016

#### 031 C23 防止終局手重送改寫原收據

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止終局手重送改寫原收據
- **前置條件**：S6 六手待勝接 HTTP
- **輸入**：A {operationId:k37,gameId:G,turnNumber:7,columnNumber:1} 送兩次
- **觀測通道**：原與重播回應及 savedGame
- **預期輸出**：同一原收據，connect_four、A 勝、七手
- **必須不變**：前六手及原席
- **預期 Red**：重播回傳拒絕或追加棋
- **需求依據**：FR-006、FR-016

#### 032 C24 防止等候房行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2 savedGame
- **意圖**：防止等候房行棋
- **前置條件**：H2 雙席
- **輸入**：A {operationId:k08,gameId:錯誤棋局ID,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 及 savedGame
- **預期輸出**：409 GAME_UNAVAILABLE
- **必須不變**：等候兩席，無存局
- **預期 Red**：回應成功或建立一局
- **需求依據**：FR-005

#### 033 C33 驗證等候房補位承接已清除準備的房

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST leave、POST join、D1 members
- **意圖**：驗證等候房補位承接已清除準備的房
- **前置條件**：H2 雙席，A、B 裡僅 A 以 k03 準備
- **輸入**：B POST leave {operationId:k10}，首讀後 X POST join {operationId:k11,code:R.code,nickname:"小美"}
- **觀測通道**：兩回應，leave 後及 join 後分別 members
- **預期輸出**：離開後唯 A、ready=false；補位後同房、X 有原空席、A 仍未準備
- **必須不變**：A.id 與座位，無棋局
- **預期 Red**：A 仍 ready，或原席不能補
- **需求依據**：FR-007、US1-7

#### 034 C34 防止最後一位離開後仍可用舊房碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST leave、POST join、D1 members
- **意圖**：防止最後一位離開後仍可用舊房碼
- **前置條件**：H1 單席
- **輸入**：A leave {operationId:k10}，再由 B POST join {operationId:k11,code:R.code,nickname:"小華"}
- **觀測通道**：leave 回應、首讀 members、join 回應
- **預期輸出**：離開後零席，舊碼不再加入
- **必須不變**：無其他成員或棋局
- **預期 Red**：B 取得原房新席
- **需求依據**：FR-007、US1-7

#### 035 C05 防止失效房碼被接受

- **類型**：TDD Slice
- **介面／seam**：B1／POST join、D1 members
- **意圖**：防止失效房碼被接受
- **前置條件**：資料庫沒有 ZZZ999；另組 H1 單席已用 C34 流程關閉
- **輸入**：X {operationId:k08,code:"ZZZ999",nickname:"小美"}；另組 code=已關 R.code
- **觀測通道**：HTTP，已關房 members
- **預期輸出**：均 404 ROOM_NOT_FOUND
- **必須不變**：已關房零席
- **預期 Red**：任一回 201 或分配席位
- **需求依據**：FR-002、FR-007、US1-2

#### 036 C35 防止離開重送誤刪補位的新會員

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D1 members
- **意圖**：防止離開重送誤刪補位的新會員
- **前置條件**：H2 雙席，按 C33 由 B 離開並 X 補位，保存 B k10 的回應
- **輸入**：B leave {operationId:k10}
- **觀測通道**：HTTP 及 members
- **預期輸出**：原狀態、原收據、room=null，X 保有新有效席
- **必須不變**：A／X 的席位及時間
- **預期 Red**：X 的席位消失
- **需求依據**：FR-016

#### 037 C08 防止同一操作鍵接受不同標準化請求

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST ready／leave／join、D1 members、D2 savedGame
- **意圖**：防止同一操作鍵接受不同標準化請求
- **前置條件**：各組另建兩個 H2，同一 A 原憑證在兩房都有會籍；動作組先在 R ready(k08)，房間組同樣 ready(k08)，輸入組先以 B join(k02,小華,R.code)
- **輸入**：動作組 A 在 R leave(k08)；房間組 A 在另一房 ready(k08)；輸入組 B 重送 join(k02,小華二,R.code)
- **觀測通道**：HTTP，兩房 members 及 savedGame
- **預期輸出**：各 409 OPERATION_CONFLICT，只保留原請求效果
- **必須不變**：原席位、準備結果、暱稱及未開局
- **預期 Red**：第二個操作成功，或第二房準備值變更
- **需求依據**：FR-016

#### 038 C07 防止相同入房操作回兩個會員

- **類型**：TDD Slice
- **介面／seam**：B1／POST join、D1 members
- **意圖**：防止相同入房操作回兩個會員
- **前置條件**：H1 單席
- **輸入**：B 同時兩送 {operationId:k02,code:R.code,nickname:"小華"}
- **觀測通道**：兩 HTTP 回應、members
- **預期輸出**：兩次 201 同一收據及會員，新增恰一
- **必須不變**：A 原席
- **預期 Red**：其中一回 ROOM_FULL 或回傳不同會員
- **需求依據**：FR-016

#### 039 C30 驗證同一確認棋步從雙席同步一致

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync、B2／命令快照
- **意圖**：驗證同一確認棋步從雙席同步一致
- **前置條件**：H4 一手
- **輸入**：A、B 各 POST sync（無 body）
- **觀測通道**：兩 HTTP 快照
- **預期輸出**：同 G、棋盤底列第 1 欄為 A 色、moveCount=1、currentMemberId=B.id、turnNumber=2，youMemberId 各為自己
- **必須不變**：同一棋局與原確認一手
- **預期 Red**：B 同步仍顯示空盤或 A 回合
- **需求依據**：FR-004、US1-4

#### 040 C09 防止知道房碼的新人接管開局後的房

- **類型**：TDD Slice
- **介面／seam**：B1／POST join、D1 members
- **意圖**：防止知道房碼的新人接管開局後的房
- **前置條件**：H3 空局或 S5 終局接 HTTP，各組重建
- **輸入**：X {operationId:k08,code:R.code,nickname:"小美"}
- **觀測通道**：HTTP、members
- **預期輸出**：409 ROOM_UNAVAILABLE，無 X 席
- **必須不變**：原 A、B 與各自座位
- **預期 Red**：X 入房或取代原座
- **需求依據**：FR-011、FR-016

### Acceptance Journey

#### 041 J1

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／兩個獨立 Chromium 前景頁
- **意圖**：驗證兩個訪客能從建房共玩到七手直四的同一終局。
- **前置條件**：畫面、空庫、兩個獨立分頁。
- **輸入**：
  1. 小明選「線上雙人」，輸入暱稱，點「建立房間」。
  2. 小華在另一頁選「線上雙人」，填暱稱與第一步房碼，點「加入房間」。
  3. 小明、小華各點「準備」。由開局畫面辨識先手 P、次手 Q。
  4. P、Q 交替依欄 1,2,1,2,1,2,1 點落子，每次等兩頁都看到確認狀態。
- **觀測通道**：兩頁房碼、座位、準備、棋盤、回合、手數與欄按鈕。
- **預期輸出**：
  1. 小明取得非空房碼，看到唯一有效席及「等待朋友加入」。
  2. 兩頁同房碼，恰有小明、小華兩席，彼此有不同自己座位。
  3. 同一局空盤、兩頁相同的 P，只有 P 可點合法欄。
  4. 第 1～6 手兩頁盤面、手數與回合相同，只有當前席可點。第 7 手 P 在欄 1 自底四連，兩頁顯示 P 獲勝，手數 7，兩方均不能再落子。
- **必須不變**：步驟 2 至 4 的房碼與兩個席位。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

### 前端 TDD Slice

#### 042 U04 防止第三位玩家看不到房滿原因

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間表單
- **意圖**：防止第三位玩家看不到房滿原因
- **前置條件**：J1 的獨立分頁；按 V1 的方式到雙席等候但不準備
- **輸入**：小美輸入房碼 R.code 與暱稱，按「加入房間」
- **觀測通道**：小美表單與原兩席畫面
- **預期輸出**：「房間已滿」，沒有取得等待席位
- **必須不變**：原兩頁座位
- **預期 Red**：小美看到等候區而非房滿
- **需求依據**：FR-002、US1-2

#### 043 U05 防止舊碼造成誤導的加入畫面

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間表單
- **意圖**：防止舊碼造成誤導的加入畫面
- **前置條件**：H1 單席已按 C34 關房，X 開新頁
- **輸入**：小美在「線上雙人」填舊 R.code，按「加入房間」
- **觀測通道**：小美表單
- **預期輸出**：「找不到房間，或房碼已失效」
- **必須不變**：無，X 尚無席位
- **預期 Red**：出現房間等候畫面
- **需求依據**：FR-002、FR-007、US1-2

#### 044 C31 防止同房較舊版本回退回合

- **類型**：TDD Slice
- **介面／seam**：F2／線上棋盤接收同房 HTTP 快照
- **意圖**：防止同房較舊版本回退回合
- **前置條件**：V1 開局雙頁；以客戶端正常同步請求的交付順序控制兩份合約快照
- **輸入**：先交付 R 的 revision 9，底列欄 1 為 A、moveCount=1、currentMemberId=B、turnNumber=2；後交付 R 的 revision 8，空盤、moveCount=0、currentMemberId=A、turnNumber=1
- **觀測通道**：B 畫面盤面、手數、回合、欄按鈕
- **預期輸出**：始終顯示版本 9 的一手與 B 回合，B 可下欄 2
- **必須不變**：已顯示的一手、控制與手數
- **預期 Red**：落回空盤或停用 B 的欄
- **需求依據**：FR-004、US1-4

#### 045 C31b 防止其他房間的快照覆蓋當前房

- **類型**：TDD Slice
- **介面／seam**：F2、F3／換房後線上棋盤接收晚到 HTTP 快照
- **意圖**：防止其他房間的快照覆蓋當前房
- **前置條件**：V1 開局雙頁，上一房有一筆 sync 回應尚未交付；由正常畫面離開後建立兩席新房並準備
- **輸入**：交付新房 playing 快照 revision 1、空盤、A 當前；再交付舊 R revision 9、moveCount=1、B 當前
- **觀測通道**：當前房碼、座位與盤面操控
- **預期輸出**：仍在新房，零手且只允許 A
- **必須不變**：新房座位、盤面與回合
- **預期 Red**：套用舊房棋子或使 B 可在新房下棋
- **需求依據**：FR-004、US1-4

#### 046 C74 防止同機模式失去顏色輪替

- **類型**：TDD Slice
- **介面／seam**：F1、F2／同機雙人
- **意圖**：防止同機模式失去顏色輪替
- **前置條件**：畫面，新分頁停在模式選單
- **輸入**：點「同機雙人」，依次點欄 1、2
- **觀測通道**：棋盤與回合文字
- **預期輸出**：底列 1、2 各一顆不同的紅黃棋，兩次確認後回到第一色
- **必須不變**：無，空盤啟動
- **預期 Red**：第二手不接受或連出兩顆相同顏色
- **需求依據**：FR-017、US1-8

#### 047 C75 防止人機模式等待電腦走棋時接受玩家輸入

- **類型**：TDD Slice
- **介面／seam**：F1、F2／人機對戰
- **意圖**：防止人機模式等待電腦走棋時接受玩家輸入
- **前置條件**：畫面，新分頁停在模式選單
- **輸入**：點「人機對戰」，當玩家可操作點欄 4；走棋期觀察欄控制，電腦回應後再觀察
- **觀測通道**：棋盤、欄之停用及回合
- **預期輸出**：走棋期間欄停用，電腦恰下一顆不同色合法棋，輪回玩家
- **必須不變**：玩家原確認的一顆棋
- **預期 Red**：電腦走棋期欄仍可用或電腦未應手
- **需求依據**：FR-017、US1-8

#### 048 C76 防止線上模式使用不同的棋色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房間與棋盤
- **意圖**：防止線上模式使用不同的棋色與字體
- **前置條件**：V1 開局雙頁
- **輸入**：依先手、次手分別點欄 1、2，並觀察等候頁及開局頁
- **觀測通道**：畫面的背景與棋子計算樣式、字型與欄按鈕
- **預期輸出**：背景 #0B1630，棋盤 #15294B，紅 #F76472、黃 #FFD15C，字型串 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄可聚焦、有可讀取名稱
- **必須不變**：已確認盤面
- **預期 Red**：回退顏色、字型或欄無可讀取名稱
- **需求依據**：FR-018、US1-8

#### 049 C32 防止對手在 2 秒內看不到新手與新回合

- **類型**：TDD Slice
- **介面／seam**：F2、B3／真雙頁落子與同步
- **意圖**：防止對手在 2 秒內看不到新手與新回合
- **前置條件**：V1 開局雙頁，畫面環境中兩頁均前景連線，真本機服務，無附加網路延遲
- **輸入**：先手點欄 1 一次。t0 取先手分頁收到首次確認該棋步的 HTTP 200，t1 取對手畫面同時呈現第 1 手落點及新回合的首時點；一次樣本，J1、C30 與前端切片可用後執行
- **觀測通道**：兩頁棋盤、手數、回合及同一單調時計
- **預期輸出**：對手底列欄 1 出現該棋、moveCount=1、顯示輪到對手，t1−t0 ≤ 2000 ms
- **必須不變**：G 與席位
- **預期 Red**：2001 ms 才同時出現棋子與回合
- **需求依據**：NFR-001、SC-002

## US2 離線後在期限內續局

### 資料庫 TDD Slice

#### 050 D05 驗證原身分同步只更新本席的在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、members
- **意圖**：驗證原身分同步只更新本席的在線時間
- **前置條件**：S3 空局
- **輸入**：B sync(R.id,hB,Clock=T+4s)
- **觀測通道**：回傳、members、savedGame 首讀
- **預期輸出**：room playing，B.lastSeenAt=T+4s、A.lastSeenAt=T
- **必須不變**：G、棋步與席位
- **預期 Red**：A 也續期或 B 不續期
- **需求依據**：FR-010、FR-011

#### 051 C36 防止對局離開漏記認輸

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave、savedGame、members
- **意圖**：防止對局離開漏記認輸
- **前置條件**：S4 一手
- **輸入**：A leave(R.id,hA,k10,離開摘要,Clock=T+1s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：resignation、B 勝，A 無有效席
- **必須不變**：G、原一手及 B.lastSeenAt=T
- **預期 Red**：A 離席但存局仍 in_progress
- **需求依據**：FR-008、US2-1

#### 052 C36b 防止暫離的合資格離開者未被判認輸

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave、savedGame、members
- **意圖**：防止暫離的合資格離開者未被判認輸
- **前置條件**：S4 一手，B sync(T+5s)，此時 A 已暫離，無人到期
- **輸入**：A leave(R.id,hA,k10,離開摘要,Clock=T+6s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：resignation、B 勝、A 離席
- **必須不變**：原一手及 B.lastSeenAt=T+5s
- **預期 Red**：A 被視為過期，或 B 時間變成 T+6s
- **需求依據**：FR-008、FR-010、US2-1

#### 053 C23b 防止第二個終局操作推翻已確認裁定

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.play、leave、savedGame、members
- **意圖**：防止第二個終局操作推翻已確認裁定
- **前置條件**：S6 六手待勝，各組雙席在線
- **輸入**：A play(k37,G,7,1,T) 與 B leave(R.id,hB,k10,摘要,Clock=T)，各做先完成 play、先完成 leave；另以 A leave 取代 B leave 形成不同可能勝方，再同時釋放兩操作
- **觀測通道**：先後組間隔唯讀首存局；並行組取回應和首個唯讀已提交局
- **預期輸出**：落子先則 connect_four、A 勝、七手；離開先則 resignation、離開者的對手勝、六手；並行只有這兩個完整結果之一，已接受的落子需有相應棋步
- **必須不變**：原六手、G
- **預期 Red**：離開先保存結果後仍出第 7 手，或兩次裁定不一致
- **需求依據**：FR-006、FR-008、FR-016

#### 054 C37 防止終局後合法離房改判

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.leave、savedGame、members
- **意圖**：防止終局後合法離房改判
- **前置條件**：S5 終局
- **輸入**：A leave(R.id,hA,k10,摘要,Clock=T+1s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：A 已離席，B 仍在，維持 connect_four 及 A 勝
- **必須不變**：原七手、G、B.lastSeenAt
- **預期 Red**：保存 resignation 或 B 勝
- **需求依據**：FR-008、FR-016

#### 055 C39 防止在 5 秒前提前暫停

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止在 5 秒前提前暫停
- **前置條件**：S3 空局，兩席 lastSeenAt=T，沒有同步需求
- **輸入**：A play(k05,G,1,1,T+4.999s)
- **觀測通道**：回傳、members 與 savedGame
- **預期輸出**：落子成功一手，輪到 B
- **必須不變**：兩席 lastSeenAt=T
- **預期 Red**：首手遭暫停拒絕
- **需求依據**：FR-009、FR-010

#### 056 C40 防止到達暫離門檻仍行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止到達暫離門檻仍行棋
- **前置條件**：S3 空局，A sync(T+4.999s)；另一組先於 T+5s 呼叫 A sync 確認已 paused
- **輸入**：A play(k05,G,1,1,T+5s)；第二組於 T+6s 同請求
- **觀測通道**：回傳拒絕、members、savedGame 首讀
- **預期輸出**：拒絕暫停落子，零棋步、in_progress；兩組的 A.lastSeenAt 分別 T+4.999s、T+5s
- **必須不變**：棋局、B.lastSeenAt=T
- **預期 Red**：成功新增第 1 手
- **需求依據**：FR-009、FR-010、US2-2

#### 057 C41 防止有效原席在 30 秒前不能恢復

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members
- **意圖**：防止有效原席在 30 秒前不能恢復
- **前置條件**：S4 一手，B 於 T+26s sync 保持在線，A 未續期，該回應 paused
- **輸入**：A sync(R.id,hA,Clock=T+29.999s)
- **觀測通道**：回傳及 members、savedGame
- **預期輸出**：同 A.id、G，playing，首步 (1,1)，B 當前，A.lastSeenAt=T+29.999s
- **必須不變**：原席、棋步及 B.lastSeenAt=T+26s
- **預期 Red**：A 被視為過期或回到空盤
- **需求依據**：FR-010、FR-011、SC-004、US2-3

#### 058 C42 防止暫離者靠落子續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play、members、savedGame
- **意圖**：防止暫離者靠落子續期
- **前置條件**：S3 空局，B sync(T+7s)，A 為原當前席且暫離未到期
- **輸入**：A play(k05,G,1,1,T+8s)
- **觀測通道**：拒絕、members 與 savedGame 首讀
- **預期輸出**：落子遭暫停拒絕，A.lastSeenAt=T
- **必須不變**：B 的 T+7s、原棋局與零棋步
- **預期 Red**：A.lastSeenAt 變 T+8s 或有棋步
- **需求依據**：FR-009、FR-010

#### 059 C46 防止 A 到期同步消除 B 的逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止 A 到期同步消除 B 的逾時勝
- **前置條件**：S4 一手，B sync(T+26s)，A.lastSeenAt=T
- **輸入**：A sync(R.id,hA,Clock=T+30s)
- **觀測通道**：回傳與 savedGame、members 首讀
- **預期輸出**：finished，canAct=false，timeout、B 勝，無下一手；已提交同結果
- **必須不變**：A 仍為 T、B 為 T+26s，原一手
- **預期 Red**：回應顯示 B 勝但資料庫仍未裁定，或 A 續期
- **需求依據**：FR-010、US2-4

#### 060 C47 防止 A 到期時提早判暫離的 B 獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止 A 到期時提早判暫離的 B 獲勝
- **前置條件**：S7 時間局，一手，B 於 T+20s sync
- **輸入**：A sync(R.id,hA,Clock=T+30s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：paused、canAct=false，in_progress、winner=null
- **必須不變**：原一手，A 時間 T、B 時間 T+20s
- **預期 Red**：判 timeout 或 A 時間變 T+30s
- **需求依據**：FR-010、US2-4

#### 061 C48 防止合資格的 B 返回時繼續等待

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止合資格的 B 返回時繼續等待
- **前置條件**：S7 時間局一手，依 C47 完成存證
- **輸入**：B sync(R.id,hB,Clock=T+49.999s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：finished、timeout、B 勝
- **必須不變**：A 時間 T、原一手
- **預期 Red**：B 回來後仍 in_progress
- **需求依據**：FR-010、US2-4

#### 062 C49 防止第二席剛到期時給任何一人勝利

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止第二席剛到期時給任何一人勝利
- **前置條件**：S7 一手，依 C47 讓 A 先到期且等待
- **輸入**：B sync(R.id,hB,Clock=T+50s)
- **觀測通道**：回傳、savedGame、members
- **預期輸出**：finished、void、winner=null、canAct=false
- **必須不變**：兩席原時間及一手
- **預期 Red**：B 被判贏、續期或仍未裁定
- **需求依據**：FR-010、US2-4

#### 063 C49b 防止同時到期的原席靠先提交同步獲勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止同時到期的原席靠先提交同步獲勝
- **前置條件**：S4 一手，兩席時間 T
- **輸入**：A sync(R.id,hA,Clock=T+30s)
- **觀測通道**：回傳，首讀 savedGame、members
- **預期輸出**：finished、void、winner=null、canAct=false
- **必須不變**：原一手及兩席時間 T
- **預期 Red**：A 勝或 A.lastSeenAt=T+30s
- **需求依據**：FR-010、US2-4

#### 064 C50 防止終局原席同步重開期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.sync、members、savedGame
- **意圖**：防止終局原席同步重開期限
- **前置條件**：S7 一手，按 C46 於 T+30s 得到 B timeout 勝
- **輸入**：A sync(R.id,hA,Clock=T+31s)
- **觀測通道**：回傳、savedGame、members
- **預期輸出**：返回原 G、原裁定，A canAct=false
- **必須不變**：B 勝、原棋步、A.lastSeenAt=T
- **預期 Red**：回傳已讀終局但 A.lastSeenAt 增加
- **需求依據**：FR-010、FR-011、US2-4

#### 065 C51 驗證沒有玩家請求時定時評估提交逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、savedGame、members
- **意圖**：驗證沒有玩家請求時定時評估提交逾時勝
- **前置條件**：S7 一手，B 於 T+26s sync；設好後無玩家流量
- **輸入**：assessRooms(Clock=T+30s)
- **觀測通道**：首讀 savedGame 及 members
- **預期輸出**：timeout、B.id 勝
- **必須不變**：G、原一手、兩席時間
- **預期 Red**：評估回傳後首讀仍 in_progress
- **需求依據**：FR-010、US2-4

#### 066 C51b 防止定時評估提早裁定尚未到期的對手

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止定時評估提早裁定尚未到期的對手
- **前置條件**：S7 一手，B 於 T+20s sync；之後無玩家流量
- **輸入**：assessRooms(Clock=T+30s)
- **觀測通道**：首讀 savedGame 及 members
- **預期輸出**：in_progress、winner=null
- **必須不變**：G、原一手、兩席時間
- **預期 Red**：已存 timeout 或 void
- **需求依據**：FR-010、US2-4

#### 067 C51c 驗證沒有玩家請求時定時評估提交雙到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、savedGame、members
- **意圖**：驗證沒有玩家請求時定時評估提交雙到期作廢
- **前置條件**：S4 一手，兩席時間 T；之後無玩家流量
- **輸入**：assessRooms(Clock=T+30s)；另組用 C51b 前置並在 T+50s 再評估
- **觀測通道**：首讀 savedGame 及 members
- **預期輸出**：void、winner=null
- **必須不變**：G、原一手、兩席時間
- **預期 Red**：首讀未裁定或有勝者
- **需求依據**：FR-010、US2-4

#### 068 C80 防止重啟遺失定時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止重啟遺失定時裁定
- **前置條件**：S7 一手，以 C51 呼叫評估且讀到 timeout
- **輸入**：停止原執行環境的應用連線，在既有 MySQL 重新建構 Store，時鐘保持 T+30s
- **觀測通道**：新 Store 的首筆 savedGame 和 members，任何會裁定的應用啟動前
- **預期輸出**：G、原一手及 B 的 timeout 勝完整復原
- **必須不變**：原在線時間
- **預期 Red**：首筆顯示 in_progress，之後同步才能修復
- **需求依據**：FR-010、FR-015

#### 069 C52 防止A 到期仍試圖落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止A 到期仍試圖落子
- **前置條件**：S3 空局，B 於 T+26s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：play(A,k10,G,1,1,T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，先保存 timeout、B 勝；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 070 C53 防止在線當前席在對方到期時仍能落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止在線當前席在對方到期時仍能落子
- **前置條件**：S4 一手，B 於 T+26s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：play(B,k10,G,2,2,T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，先保存 timeout、B 勝；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、席位及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 071 C54a 防止到期 A 趁暫停以原回合落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止到期 A 趁暫停以原回合落子
- **前置條件**：S3 空局，B 於 T+20s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：play(A,k10,G,1,1,T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，等待且未裁定、winner=null；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-005、FR-010、FR-016

#### 072 C54b 防止尚可重連的 B 在等待期間自行落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止尚可重連的 B 在等待期間自行落子
- **前置條件**：S4 一手，B 於 T+20s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：play(B,k10,G,2,2,T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，等待且未裁定、winner=null；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、席位及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-005、FR-010、FR-016

#### 073 C55 防止雙到期落子請求完成前漏存作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.play
- **意圖**：防止雙到期落子請求完成前漏存作廢
- **前置條件**：S3 空局，均未同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：play(A,k10,G,1,1,T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，先保存 void、無勝者；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 074 C56 防止A 到期後離席取代 B 的逾時勝

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止A 到期後離席取代 B 的逾時勝
- **前置條件**：S4 一手，B 於 T+26s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：A leave(R.id,hA,k10,離開摘要,Clock=T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕、A 不離席，先保存 timeout、B 勝；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-008、FR-010、FR-016

#### 075 C57 防止在線 B 的離開蓋過其逾時勝

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止在線 B 的離開蓋過其逾時勝
- **前置條件**：S4 一手，B 於 T+26s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：B leave(R.id,hB,k10,離開摘要,Clock=T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：允許離開，B 釋席，同一交易提交 timeout、B 勝；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、A 的有效席位及原時間
- **預期 Red**：B 已離席但保存 resignation 或原局未裁定
- **需求依據**：FR-008、FR-010、FR-016

#### 076 C58 防止到期 A 離開而提早結束等待

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止到期 A 離開而提早結束等待
- **前置條件**：S4 一手，B 於 T+20s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：A leave(R.id,hA,k10,離開摘要,Clock=T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕，等待且未裁定，A 不離席；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-008、FR-010、FR-016

#### 077 C59 防止把仍合資格的暫離 B 主動離開當成逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止把仍合資格的暫離 B 主動離開當成逾時裁定
- **前置條件**：S4 一手，B 於 T+20s 同步；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：B leave(R.id,hB,k10,離開摘要,Clock=T+30s)
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：允許離開，B 釋席，resignation、A 勝；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、A 的有效席位及原時間
- **預期 Red**：B 離席後仍等待或保存 timeout
- **需求依據**：FR-008、FR-010、FR-016

#### 078 C60 防止雙到期離開漏存作廢

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave
- **意圖**：防止雙到期離開漏存作廢
- **前置條件**：S4 一手，均未同步；另組改由 B 發起；直連隔離，呼叫前 savedGame=in_progress
- **輸入**：A leave(R.id,hA,k10,離開摘要,Clock=T+30s)；另組使用 hB
- **觀測通道**：命令結束立即用 savedGame、members 取第一筆持久結果；無後續能裁定的寫入
- **預期輸出**：拒絕且不釋席，先保存 void、無勝者；等待案用 in_progress 與資格分支證明尚未裁定
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-008、FR-010、FR-016

#### 079 C79 防止重播棋步時跳過已生效的期限裁定

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.play、savedGame、members
- **意圖**：防止重播棋步時跳過已生效的期限裁定
- **前置條件**：S4 一手，保留首個 A k05 收據，B sync(T+26s)
- **輸入**：T+30s A 重送 play(A,k05,G,1,1,T+30s)
- **觀測通道**：回應後立即以 savedGame、members 首讀
- **預期輸出**：原 k05 收據，已提交 timeout、B 勝
- **必須不變**：僅原一手、A 時間 T、B 時間 T+26s
- **預期 Red**：收據正確但存局仍 in_progress
- **需求依據**：FR-010、FR-016

### 後端 TDD Slice

#### 080 C38 防止房外身分結束原對局

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D1、D2
- **意圖**：防止房外身分結束原對局
- **前置條件**：H4 一手
- **輸入**：X POST leave {operationId:k10}
- **觀測通道**：HTTP，members、savedGame
- **預期輸出**：拒絕且無 room 快照
- **必須不變**：雙席、原一手與 in_progress
- **預期 Red**：X 200 或已釋席／裁定
- **需求依據**：FR-016

#### 081 C45 防止未具原會籍的身分取得私有快照

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止未具原會籍的身分取得私有快照
- **前置條件**：一組 H4 從 X 只取分享房碼；一組 H2 由 B 在等候時依 C33 離開，仍持原 Bearer
- **輸入**：X／B 用對應 R.id 送 POST sync（無 body）
- **觀測通道**：完整 HTTP 回應
- **預期輸出**：403 ROOM_FORBIDDEN，整份不含 room、棋局、席位與訊息
- **必須不變**：無，回應沒有授權狀態供外部操作者比較
- **預期 Red**：回入原席或回應含 room
- **需求依據**：FR-011、FR-016、US2-3

#### 082 C44 防止服務重啟遺失原房及回合

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync、D2、D3
- **意圖**：防止服務重啟遺失原房及回合
- **前置條件**：H4 一手，B sync(T+25.001s)；於 T+29.999s 重啟使用原 MySQL，時鐘沿用，A 用原 Bearer
- **輸入**：新服務 A POST sync（無 body）
- **觀測通道**：HTTP；重啟後任何業務命令前首讀 savedGame、members 保存原時間
- **預期輸出**：200，R、A.id、G 原值，A 棋 (1,1)、moveCount=1、下一手 B，playing
- **必須不變**：首讀既有一手、兩席與原時間；返回只續 A
- **預期 Red**：重啟後重新分配 A 或新時鐘導致提前逾時
- **需求依據**：FR-011、FR-015、SC-004、US2-3

#### 083 H46 防止 HTTP 同步替剛到期的原席續期

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync、D2、D3
- **意圖**：防止 HTTP 同步替剛到期的原席續期
- **前置條件**：H4 一手，B 於 T+26s POST sync，A 仍為 T；已隔離排程與其他流量
- **輸入**：T+30s A POST sync（無 body）
- **觀測通道**：HTTP 回應，立即 savedGame、members
- **預期輸出**：200、canAct=false、finished，首讀 timeout、B 勝
- **必須不變**：原一手與兩席時間
- **預期 Red**：200 但 A.lastSeenAt=T+30s 或首讀未裁定
- **需求依據**：FR-010、US2-4

#### 084 H52 防止 HTTP 接線在A 到期仍試圖落子情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 接線在A 到期仍試圖落子情境給出錯誤結果
- **前置條件**：H5 時間局用 H3，B 於 T+26s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST moves {operationId:k10,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕，先保存 timeout、B 勝
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 085 H53 防止 HTTP 接線在在線當前席在對方到期時仍能落子情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 接線在在線當前席在對方到期時仍能落子情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+26s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 B POST moves {operationId:k10,gameId:G,turnNumber:2,columnNumber:2}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：409 GAME_FINISHED；拒絕，先保存 timeout、B 勝
- **必須不變**：原一手、席位及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 086 H54a 防止 HTTP 接線在到期 A 趁暫停以原回合落子情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 接線在到期 A 趁暫停以原回合落子情境給出錯誤結果
- **前置條件**：H5 時間局用 H3，B 於 T+20s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST moves {operationId:k10,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕，等待且未裁定、winner=null
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-005、FR-010、FR-016

#### 087 H54b 防止 HTTP 接線在尚可重連的 B 在等待期間自行落子情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 接線在尚可重連的 B 在等待期間自行落子情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+20s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 B POST moves {operationId:k10,gameId:G,turnNumber:2,columnNumber:2}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：409 GAME_PAUSED；拒絕，等待且未裁定、winner=null
- **必須不變**：原一手、席位及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-005、FR-010、FR-016

#### 088 H55 防止 HTTP 接線在雙到期落子請求完成前漏存作廢情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 接線在雙到期落子請求完成前漏存作廢情境給出錯誤結果
- **前置條件**：H5 時間局用 H3，均未同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST moves {operationId:k10,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：拒絕且不洩露房內快照；拒絕，先保存 void、無勝者
- **必須不變**：仍無棋步、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-005、FR-010、FR-016

#### 089 H56 防止 HTTP 接線在A 到期後離席取代 B 的逾時勝情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D2、D3
- **意圖**：防止 HTTP 接線在A 到期後離席取代 B 的逾時勝情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+26s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST leave {operationId:k10}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕、A 不離席，先保存 timeout、B 勝
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-008、FR-010、FR-016

#### 090 H57 防止 HTTP 接線在在線 B 的離開蓋過其逾時勝情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D2、D3
- **意圖**：防止 HTTP 接線在在線 B 的離開蓋過其逾時勝情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+26s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 B POST leave {operationId:k10}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：200，有原操作收據；允許離開，B 釋席，同一交易提交 timeout、B 勝
- **必須不變**：原一手、A 的有效席位及原時間
- **預期 Red**：B 已離席但保存 resignation 或原局未裁定
- **需求依據**：FR-008、FR-010、FR-016

#### 091 H58 防止 HTTP 接線在到期 A 離開而提早結束等待情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D2、D3
- **意圖**：防止 HTTP 接線在到期 A 離開而提早結束等待情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+20s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST leave {operationId:k10}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕，等待且未裁定，A 不離席
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：未裁定前提下接受操作、擅自續期或提早得出勝負
- **需求依據**：FR-008、FR-010、FR-016

#### 092 H59 防止 HTTP 接線在把仍合資格的暫離 B 主動離開當成逾時裁定情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D2、D3
- **意圖**：防止 HTTP 接線在把仍合資格的暫離 B 主動離開當成逾時裁定情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，B 於 T+20s 同步；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 B POST leave {operationId:k10}
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：200，有原操作收據；允許離開，B 釋席，resignation、A 勝
- **必須不變**：原一手、A 的有效席位及原時間
- **預期 Red**：B 離席後仍等待或保存 timeout
- **需求依據**：FR-008、FR-010、FR-016

#### 093 H60 防止 HTTP 接線在雙到期離開漏存作廢情境給出錯誤結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、D2、D3
- **意圖**：防止 HTTP 接線在雙到期離開漏存作廢情境給出錯誤結果
- **前置條件**：H5 時間局用 H4，均未同步；另組改由 B 發起；同一業務時鐘，已證明無排程及其他頁面，首讀 in_progress
- **輸入**：T+30s 由 A POST leave {operationId:k10}；另組重建改由 B 發起
- **觀測通道**：HTTP 回應後先取 savedGame、members，再發任何同步
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕且不釋席，先保存 void、無勝者
- **必須不變**：原一手、原席及兩席時間
- **預期 Red**：命令雖拒絕，但首筆 savedGame 的結果仍為 in_progress，或目標操作生效
- **需求依據**：FR-008、FR-010、FR-016

#### 094 H79 防止 HTTP 原收據重播跳過期限保存

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves、D2、D3
- **意圖**：防止 HTTP 原收據重播跳過期限保存
- **前置條件**：H5 時間局用 H4，保存 A 首次回應，B sync(T+26s)，已證明背景隔離
- **輸入**：到 T+30s 由 A POST moves {operationId:k05,gameId:G,turnNumber:1,columnNumber:1}
- **觀測通道**：原 HTTP 與重播 HTTP 比較，隨即 savedGame、members 首讀
- **預期輸出**：原 200 與原收據；若含快照，為當前終局；首讀 timeout、B 勝
- **必須不變**：原一手及兩席時間
- **預期 Red**：只回對原收據，但 timeout 至下一次同步才保存
- **需求依據**：FR-010、FR-016

### Acceptance Journey

#### 095 J2

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／斷線、提示、重整與裁定
- **意圖**：驗證斷線暫停後原頁可續局，期限屆滿則在對手頁呈現裁定。
- **前置條件**：V1 開局雙頁，P 先手、Q 次手，受控時鐘及兩個隔離分頁各組重建。
- **輸入**：
  1. P 點欄 1，確認兩端收到第 1 手，固定兩人最後同步為 T。
  2. 隔離 P 連線。T+5s 時 Q 同步後看欄 2 並嘗試操作。
  3. 以未到期分支在 T+26s 讓 Q 同步，T+29.999s 恢復 P 連線、重整原分頁並完成該頁同步。
  4. 另用相同房況及步驟 1–2，讓 Q 在 T+26s 同步；T+30s 恢復 P 原頁，觀察兩頁。
- **觀測通道**：正式頁面在線提示、身分座位、盤面、回合、手數、操作與終局；最後在線控制取自隔離測試環境。
- **預期輸出**：
  1. 底列欄 1 恰一顆 P 的棋，雙方顯示第 1 手、輪到 Q。
  2. Q 顯示「等待重連」並停用欄位，盤面與手數不變。
  3. P 回到原房與原席，原落點與一手存留，Q 恢復為唯一可行棋者。
  4. Q 畫面顯示自己獲勝及對手重連已逾時，P 讀到相同勝方，兩頁鎖盤。
- **必須不變**：第 1 手落點、原房及原座位。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

### 前端 TDD Slice

#### 096 U36 防止認輸後對手仍看到可操作棋盤

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離開房間、對手終局
- **意圖**：防止認輸後對手仍看到可操作棋盤
- **前置條件**：V1 開局雙頁，只由 P 在欄 1 下第 1 手
- **輸入**：P 點「離開房間」，確認「離開將判為認輸」；Q 等下一次正常同步
- **觀測通道**：Q 結果提示、盤與欄
- **預期輸出**：Q 顯示自己勝、P 已認輸，各欄停用，保留第 1 手
- **必須不變**：原第 1 手
- **預期 Red**：Q 仍能點欄或畫面保持進行中
- **需求依據**：FR-008、US2-1

## US3 在同一房間交換訊息

### 資料庫 TDD Slice

#### 097 C77a 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：資料庫空庫，預分配 R.id、A.id；故障環境
- **輸入**：連線不可用時呼叫 registerRoom(R.id,K7M4PX,A.id,小明,hA,k01,建房摘要,T)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 members(R.id) 為空；重試 A 第一席及 k01 已確認
- **必須不變**：未建房時沒有既有席
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 098 C77b 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S1 單席；故障環境
- **輸入**：連線不可用時呼叫 joinRoom(K7M4PX,B.id,小華,hB,k02,加入摘要,T)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 唯 A 有效；重試 同房新增恰一個 B 席
- **必須不變**：A 原時間及席位
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 099 C77c 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、members、savedGame
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S2 雙席，A 已用 k03 準備；故障環境
- **輸入**：連線不可用時呼叫 ready(R.id,hB,k04,準備摘要,T,A 先手)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 B 未準備且 savedGame 空；重試 雙席準備且唯一空局
- **必須不變**：A 原 ready、兩席 ID
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 100 C77d 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.play、savedGame
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S3 空局；故障環境
- **輸入**：連線不可用時呼叫 play(A,k05,G,1,1,T)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 零棋步；重試 僅一手 (1,1) 以及 B 回合
- **必須不變**：G、先手及原結果
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 101 C77e 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D1–D3／Store.leave、savedGame、members
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S4 一手；故障環境
- **輸入**：連線不可用時呼叫 leave(R.id,hA,k10,離開摘要,Clock=T+1s)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 A 原席且 in_progress；重試 A 釋席且 B 以 resignation 勝
- **必須不變**：G、原一手、B 原時間
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 102 C77f 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D3／Store.sync、savedGame、members
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S4 一手；故障環境
- **輸入**：連線不可用時呼叫 sync(R.id,hB,Clock=T+4s)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 B.lastSeenAt=T；重試 B.lastSeenAt=T+4s
- **必須不變**：A 原時間與原一手
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

#### 103 C77g 防止持久化連線中斷造成可見的半套業務結果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms、savedGame、members
- **意圖**：防止持久化連線中斷造成可見的半套業務結果
- **前置條件**：S7 一手，B 於 T+26s 同步，其他流量已隔離；故障環境
- **輸入**：連線不可用時呼叫 assessRooms(Clock=T+30s)；恢復連線後先唯讀，再以相同原輸入重試一次
- **觀測通道**：第一次錯誤／失敗結果、公開查詢首讀、重試結果及再讀
- **預期輸出**：首讀 in_progress 且原盤存在；重試 timeout、B 勝
- **必須不變**：G、原一手及兩席時間
- **預期 Red**：失敗後首讀已見原請求的部分效果，或重試造成再次提交
- **需求依據**：FR-015、FR-016

### 後端 TDD Slice

#### 104 C66 防止房內合法聊天遺失原文或順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages、D2 savedGame
- **意圖**：防止房內合法聊天遺失原文或順序
- **前置條件**：三組各用 H2 雙席、H4 一手、S5 終局接 HTTP
- **輸入**：A {operationId:k06,messageText:"你好"}，B {operationId:k07,messageText:"換你"}，兩人各 GET messages
- **觀測通道**：兩次 POST、兩次 GET、savedGame 首讀
- **預期輸出**：200，兩列表完全同序 [(1,A.id,小明,你好),(2,B.id,小華,換你)]
- **必須不變**：原棋局及回合，等候房仍無棋局
- **預期 Red**：兩人讀到順序不同，或聊天改了棋步
- **需求依據**：FR-012、FR-015、US3-1、SC-005

#### 105 C43 防止暫離未到期玩家送訊息時被當成返回

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST／GET messages、members
- **意圖**：防止暫離未到期玩家送訊息時被當成返回
- **前置條件**：H5 一手，A 自 T 無同步，B 於 T+7s sync
- **輸入**：T+8s A POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應、members 及 savedGame 首讀，之後 B GET messages
- **預期輸出**：200，一筆 A 的「等等」，房維持 paused
- **必須不變**：A.lastSeenAt=T、B 時間 T+7s、原一手
- **預期 Red**：A 時間更新至 T+8s，或房恢復 playing
- **需求依據**：FR-009、FR-010、FR-012

#### 106 C67 防止服務重啟遺失已確認訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D4／GET messages、savedGame
- **意圖**：防止服務重啟遺失已確認訊息
- **前置條件**：H6 對話，兩席 lastSeenAt=T，服務於 T+1s 用同一 MySQL 重啟
- **輸入**：A、B 各 GET messages
- **觀測通道**：兩回應、savedGame／members
- **預期輸出**：兩份列表完整同序保留原 (1,小明,你好),(2,小華,換你)
- **必須不變**：G、原一手與時間
- **預期 Red**：讀得空清單、倒序或棋局變更
- **需求依據**：FR-015、SC-004、US3-1

#### 107 C68a 防止房外身分讀出聊天

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外身分讀出聊天
- **前置條件**：H6 對話
- **輸入**：X GET messages
- **觀測通道**：HTTP 完整回應
- **預期輸出**：403 ROOM_FORBIDDEN，回應不含「你好」「換你」或列表
- **必須不變**：無，X 無授權的持久狀態可比
- **預期 Red**：X 看見至少一則既有訊息
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### 108 C68b 防止房外身分寫入聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止房外身分寫入聊天
- **前置條件**：H6 對話
- **輸入**：X POST messages {operationId:k08,messageText:"我是小美"}
- **觀測通道**：錯誤回應及 A GET messages
- **預期輸出**：403 ROOM_FORBIDDEN，X 無快照
- **必須不變**：原兩則及序號不變
- **預期 Red**：A 讀到新訊息，即使 X 回 403
- **需求依據**：FR-013、FR-016、US3-2

#### 109 C68c 防止房外身分繞過聊天讀取限制

- **類型**：TDD Slice
- **介面／seam**：B3、B4／POST sync 後的完整回應
- **意圖**：防止房外身分繞過聊天讀取限制
- **前置條件**：H6 對話
- **輸入**：X POST sync 無 body
- **觀測通道**：HTTP 完整回應
- **預期輸出**：403 ROOM_FORBIDDEN，無 room、兩則內容、發送者及序號
- **必須不變**：無，X 無授權的持久狀態可比
- **預期 Red**：回應帶任一既有訊息
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### 110 C69a 防止純空白入庫

- **類型**：TDD Slice
- **介面／seam**：B4／POST／GET messages
- **意圖**：防止純空白入庫
- **前置條件**：H6 對話
- **輸入**：A {operationId:k08,messageText:"  "}，兩個 U+0020
- **觀測通道**：HTTP 後 A、B GET messages
- **預期輸出**：400 MESSAGE_BLANK
- **必須不變**：原兩則及順序
- **預期 Red**：GET 出現第 3 則空白訊息
- **需求依據**：FR-013、US3-2

#### 111 C69b 防止超過一百碼位入庫

- **類型**：TDD Slice
- **介面／seam**：B4／POST／GET messages
- **意圖**：防止超過一百碼位入庫
- **前置條件**：H6 對話
- **輸入**：A {operationId:k08,messageText:「好」重複 101 次}
- **觀測通道**：HTTP 後 A、B GET messages
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：原兩則及順序
- **預期 Red**：成功寫入第 3 則或截斷後仍入庫
- **需求依據**：FR-013、US3-2

#### 112 C70 防止合法訊息因碼位上限被誤拒或截斷

- **類型**：TDD Slice
- **介面／seam**：B4／POST／GET messages
- **意圖**：防止合法訊息因碼位上限被誤拒或截斷
- **前置條件**：H2 雙席，每組新房
- **輸入**：A k08 送三種 messageText 各一次：「好」、99 個「好」、99 個「好」接「😀」U+1F600
- **觀測通道**：HTTP 及雙席 GET
- **預期輸出**：各 200、序號 1，原文逐碼位相同
- **必須不變**：原兩席，等候無棋局
- **預期 Red**：100 碼位含表情被拒，或表情被截斷
- **需求依據**：FR-013

#### 113 C72 防止聊天重送多產生一筆序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止聊天重送多產生一筆序號
- **前置條件**：H6 對話
- **輸入**：A {operationId:k08,messageText:"收到"} 同時兩送；另組首次已提交但捨棄回應後重送
- **觀測通道**：兩 HTTP 與雙方 GET
- **預期輸出**：原 200、同收據與序號 3、只一則「收到」
- **必須不變**：原兩則內容及順序
- **預期 Red**：列表出現序號 4 的重複內容
- **需求依據**：FR-016

#### 114 C73 防止同房不同訊息並發後有分歧序列

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST／GET messages
- **意圖**：防止同房不同訊息並發後有分歧序列
- **前置條件**：H6 對話
- **輸入**：A {operationId:k08,messageText:"收到"}、B {operationId:k09,messageText:"再見"} 同時送
- **觀測通道**：兩 HTTP、兩房內 GET
- **預期輸出**：各 200，新訊息各一，序號為 3 與 4，兩人讀同一順序，回應序號對應原作者
- **必須不變**：原兩則及位置
- **預期 Red**：收據均回序號 3，或 GET 漏失一則
- **需求依據**：FR-012、FR-016

#### 115 C61 防止逾期 A 送訊息時漏存 B 的勝利

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages、savedGame、members、GET messages
- **意圖**：防止逾期 A 送訊息時漏存 B 的勝利
- **前置條件**：H5 時間局一手，A.lastSeenAt=T，B 最後同步 T+26s。空聊天，已證明至首讀沒有排程或其他能裁定命令。操作前 savedGame=in_progress
- **輸入**：T+30s A POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應完成後立即 savedGame、members，再由 B 正常 GET，空清單
- **預期輸出**：403 RECONNECT_EXPIRED，先保存 timeout、B 勝，無新增
- **必須不變**：原 G、原一手、兩席及原最後在線
- **預期 Red**：回應拒絕但首讀 in_progress，或 B 讀到「等等」
- **需求依據**：FR-010、FR-012、FR-016

#### 116 C62 防止在線 B 送訊息時略過 A 已到期的裁定

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages、savedGame、members、GET messages
- **意圖**：防止在線 B 送訊息時略過 A 已到期的裁定
- **前置條件**：H5 時間局一手，A.lastSeenAt=T，B 最後同步 T+26s。空聊天，已證明至首讀沒有排程或其他能裁定命令。操作前 savedGame=in_progress
- **輸入**：T+30s B POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應完成後立即 savedGame、members，再由 B GET 恰好一則
- **預期輸出**：200，一筆 B 的「等等」、序號 1，先保存 timeout、B 勝
- **必須不變**：原 G、原一手、兩席及原最後在線
- **預期 Red**：訊息已寫但首讀仍 in_progress
- **需求依據**：FR-010、FR-012、FR-016

#### 117 C63 防止到期 A 還能在等待時發訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages、savedGame、members、GET messages
- **意圖**：防止到期 A 還能在等待時發訊息
- **前置條件**：H5 時間局一手，A.lastSeenAt=T，B 最後同步 T+20s。空聊天，已證明至首讀沒有排程或其他能裁定命令。操作前 savedGame=in_progress
- **輸入**：T+30s A POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應完成後立即 savedGame、members，再由仍有會籍的 B GET，空清單
- **預期輸出**：403 RECONNECT_EXPIRED，未裁定、無新增
- **必須不變**：原 G、原一手、兩席及原最後在線
- **預期 Red**：B 讀到「等等」，或首讀已有勝者
- **需求依據**：FR-010、FR-012、FR-016

#### 118 C64 防止暫離未到期的 B 發訊息時重設期限

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages、savedGame、members、GET messages
- **意圖**：防止暫離未到期的 B 發訊息時重設期限
- **前置條件**：H5 時間局一手，A.lastSeenAt=T，B 最後同步 T+20s。空聊天，已證明至首讀沒有排程或其他能裁定命令。操作前 savedGame=in_progress
- **輸入**：T+30s B POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應完成後立即 savedGame、members，再由 B GET 恰好一則
- **預期輸出**：200，paused、未裁定，一筆 B 的「等等」、序號 1
- **必須不變**：原 G、原一手、兩席及原最後在線
- **預期 Red**：B 時間從 T+20s 變成 T+30s，或未返回卻變 playing
- **需求依據**：FR-010、FR-012、FR-016

#### 119 C65 防止雙到期發訊息遭拒卻漏存作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D2–D4／POST messages、savedGame、members、GET messages
- **意圖**：防止雙到期發訊息遭拒卻漏存作廢
- **前置條件**：H5 時間局一手，A.lastSeenAt=T，B.lastSeenAt=T。空聊天，已證明至首讀沒有排程或其他能裁定命令。操作前 savedGame=in_progress
- **輸入**：T+30s A POST messages {operationId:k08,messageText:"等等"}
- **觀測通道**：回應完成後立即 savedGame、members；若原席於終局仍可合法 GET 則核對空清單；否則保留回應與棋局、時間斷言並記錄缺口
- **預期輸出**：403 RECONNECT_EXPIRED，首讀 void、無勝者。回應無訊息收據，持久化未新增須有獲准唯讀出口才能判定
- **必須不變**：原 G、原一手、兩席及原最後在線
- **預期 Red**：已拒絕但首讀 in_progress；若 GET 可用，讀出「等等」
- **需求依據**：FR-010、FR-012、FR-016

### Acceptance Journey

#### 120 J3

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3、F2／三個獨立頁面的聊天與重整
- **意圖**：驗證房內雙方重整後仍按原順序讀訊息，房外頁無法讀到訊息。
- **前置條件**：V1 開局雙頁，先手在欄 1 下第 1 手，另開房外小美獨立頁。
- **輸入**：
  1. 小明在聊天輸入「你好」點「傳送」。
  2. 小華收到後輸入「<b>將軍</b>」點「傳送」。
  3. 小明在連線及期限內重新整理原頁。
  4. 小美只有房碼，選「線上雙人」填暱稱及該房碼，點「加入房間」並查看聊天可見內容。
- **觀測通道**：三頁聊天列表、作者與文字，兩房內頁棋盤、原席與回合。
- **預期輸出**：
  1. 兩頁第一則為「小明」與「你好」。
  2. 兩頁第 2 則為「小華」與逐字的「<b>將軍</b>」，按已送順序顯示。
  3. 小明回原席，恰好兩則，身分、內容及順序同第 2 步，盤面及回合保留。
  4. 小美無原席，看到零則該房訊息；原兩頁仍只有已確認兩則。
- **必須不變**：原盤、手數 1 與原棋局輪替。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

### 前端 TDD Slice

#### 121 C71 防止標記字串被解譯成 DOM 標記

- **類型**：TDD Slice
- **介面／seam**：F4／聊天顯示
- **意圖**：防止標記字串被解譯成 DOM 標記
- **前置條件**：V1 開局雙頁，聊天空白
- **輸入**：小明輸入「<b>將軍</b>」並點「傳送」
- **觀測通道**：小華聊天訊息文字及元素語意
- **預期輸出**：逐字顯示 <b>將軍</b>，訊息內容內沒有由此字串生成的 b 元素
- **必須不變**：既有棋盤及輪替
- **預期 Red**：只有粗體「將軍」，缺少原始標記文字
- **需求依據**：FR-014、US3-3

#### 122 U69a 防止純空白輸入消失且無錯誤回饋

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入錯誤
- **意圖**：防止純空白輸入消失且無錯誤回饋
- **前置條件**：V1 開局雙頁，先由小明送「你好」
- **輸入**：小華在訊息欄填兩個空格並點「傳送」
- **觀測通道**：小華草稿、錯誤文字及兩房內清單
- **預期輸出**：「請輸入訊息」，保留草稿「  」
- **必須不變**：原一則及順序
- **預期 Red**：草稿消失或列表出現空白訊息
- **需求依據**：FR-013、US3-2

#### 123 U69b 防止 101 碼位聊天被靜默接受

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入錯誤
- **意圖**：防止 101 碼位聊天被靜默接受
- **前置條件**：V1 開局雙頁，先由小明送「你好」
- **輸入**：小華貼 101 個「好」，點「傳送」
- **觀測通道**：小華草稿、錯誤文字及兩房內清單
- **預期輸出**：「訊息最多 100 字」，保留草稿
- **必須不變**：原一則及順序
- **預期 Red**：列表出現一則截斷訊息或缺少提示
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
|---|---|---|---|---|
| NFR-001 | 兩前景頁本機對手同步 ≤ 2000 ms | 可斷言的 TDD Slice | C32 | 單次可見門檻，在正常端到端路徑直接斷言。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
|---|---|---|
| FR-001 | US1 | D01、D02、C01、C03、J1 |
| FR-002 | US1 | C06、C04、C05、U04、U05 |
| FR-003 | US1 | D03、C11b、C10、C11、C12、C12b、J1 |
| FR-004 | US1 | D04、C14、C30、J1、C31、C31b |
| FR-005 | US1、US2 | D04、C14、C15、C16、C17、C18、C19、C22、C24、J1、C52、C53、C54a、C54b、C55、H52、H53、H54a、H54b、H55 |
| FR-006 | US1、US2 | C25、C26、C27、C28、C29、C19、C23、J1、C23b |
| FR-007 | US1 | C33、C34、C05、U05 |
| FR-008 | US2 | C36、C36b、C23b、C37、C56、C57、C58、C59、C60、H56、H57、H58、H59、H60、U36 |
| FR-009 | US2、US3 | C39、C40、C42、J2、C43 |
| FR-010 | US2、US3 | D05、C36b、C39、C40、C41、C42、C46、C47、C48、C49、C49b、C50、C51、C51b、C51c、C80、C52、C53、C54a、C54b、C55、C56、C57、C58、C59、C60、C79、H46、H52、H53、H54a、H54b、H55、H56、H57、H58、H59、H60、H79、J2、C43、C61、C62、C63、C64、C65 |
| FR-011 | US1、US2 | C09、D05、C41、C50、C45、C44、J2 |
| FR-012 | US3 | C66、C43、C73、C61、C62、C63、C64、C65、J3 |
| FR-013 | US3 | C68a、C68b、C68c、C69a、C69b、C70、J3、U69a、U69b |
| FR-014 | US3 | J3、C71 |
| FR-015 | US1、US2、US3 | D01、D02、D03、D04、C01、C80、C44、J2、C77a、C77b、C77c、C77d、C77e、C77f、C77g、C66、C67、J3 |
| FR-016 | US1、US2、US3 | C06、C11b、C78、C02、C12、C12b、C13、C20、C21、C22、C23、C35、C08、C07、C09、C23b、C37、C52、C53、C54a、C54b、C55、C56、C57、C58、C59、C60、C79、C38、C45、H52、H53、H54a、H54b、H55、H56、H57、H58、H59、H60、H79、C77a、C77b、C77c、C77d、C77e、C77f、C77g、C68a、C68b、C68c、C72、C73、C61、C62、C63、C64、C65 |
| FR-017 | US1 | C74、C75 |
| FR-018 | US1 | C76 |
| NFR-001 | US1 | C32 |
| SC-001 | US1 | J1 |
| SC-002 | US1 | C32 |
| SC-003 | US1 | C78、C21 |
| SC-004 | US2、US3 | C41、C44、J2、C67、J3 |
| SC-005 | US3 | C66、C68a、C68c、J3 |
| US1-1 | US1 | C01、C03、J1 |
| US1-2 | US1 | C04、C05、U04、U05 |
| US1-3 | US1 | D03、C11b、C10、C11、J1 |
| US1-4 | US1 | C14、C30、J1、C31、C31b |
| US1-5 | US1 | C15、C16、C17、C18、C19 |
| US1-6 | US1 | C25、C26、C27、C28、C29、J1 |
| US1-7 | US1 | C33、C34 |
| US1-8 | US1 | C74、C75、C76 |
| US2-1 | US2 | C36、C36b、U36 |
| US2-2 | US2 | C40、J2 |
| US2-3 | US2 | C41、C45、C44、J2 |
| US2-4 | US2 | C46、C47、C48、C49、C49b、C50、C51、C51b、C51c、H46、J2 |
| US3-1 | US3 | C66、C67、J3 |
| US3-2 | US3 | C68a、C68b、C68c、C69a、C69b、J3、U69a、U69b |
| US3-3 | US3 | J3、C71 |

NFR-001／SC-002、SC-001、FR-014、FR-017、FR-018 由瀏覽器組驗證。後端沒有對手畫面、純文字渲染、既有模式及實際樣式可供比對。FR-016／SC-003 的精準併發、權限、交易及收據由後端組驗證，瀏覽器無法控制同鍵請求或直接讀已提交結果。

## 風險與未涵蓋

- **隔離與首次存證**。C46～C65、C79、H46、H52～H60、H79 的目標操作與玩家時間狀態按案指定。可修復錯誤的同步、排程、moves、leave、messages 從最後前置到首讀一律排除。Store.play／leave／sync 和公開的 assessRooms(Clock) 能在無應用 context 時執行；members、moves、savedGame 的 SQL 摘錄為唯讀。Service 同名操作保有部分邊界但缺完整交易及獨立注入接線證據，HTTP 為接線、授權與狀態碼保護。現有 HTTP 環境啟動的是有排程宣告的 online profile，停用排程及路由實際採用時鐘均未驗證。HTTP 隔離未建立前，相關情境可驗回應與可見結果，不能歸因首位寫入者。C61～C65 聊天尤其無可確認的等價低層入口，因此需在同一 HTTP 合約接線具備隔離後才可承擔首寫斷言。
- **離席與到期後的觀測限制**。members 只回 active_seat。C36b、C57、C59 可驗裁定、離席和仍在席者的時間，無法觀察已離席者的最後在線值。C65 兩人過期時，合約未證明仍可用 GET 作已拒訊息的持久查詢。只有可用的合約唯讀觀測可排除拒絕卻新增訊息的錯誤；棋局及成員時間仍可驗。C47、C51b、C54a/b、C58、C63 的 savedGame 為 in_progress 且 winner=null 只證明沒有提早裁定；Store 摘錄沒有唯讀房狀態出口。可由回傳斷言的 paused 另驗，只有評估或拒絕結果的案未覆蓋 paused 房狀態已保存。
- **提交先後**。C23b 有兩條可證先後路徑及一次併發不變量。並發時的第一個已讀最終結果與兩回應可排除矛盾結局，不能判定某請求先取得鎖。C57／H57 驗成功離席與正確先行逾時裁定的組合，而交易內先落哪一筆 SQL 無公開證據。C62 驗回應完成前棋局保存與聊天一次，不以讀取順序推定兩次底層寫入的先後。
- **交易故障**。C77a–g 可規劃獨立連線中斷與同輸入重試，連線建立即失敗的測試無法證明半途寫入回滾。更深的驗證須有可在 SQL 已執行而提交前造成失敗的公開連線能力及可辨識故障時點；現有摘錄只證明 Connections 注入及查詢端。C02 比對兩回應指向的房，無列房介面檢查未回傳的重複房。D1 的跨房可見回滾另由 C78 取證。
- **排程與真實應用**。C51/C51b/C51c 直接驗證定時處理的公開業務入口，C80 先讀跨重啟的資料。現有排程宣告為 1 秒 fixed delay，實際註冊、路由至同一業務邏輯、Clock 及背景啟停未執行驗證。沒有固定等待替代排程呼叫證據。J1–J3 依正式頁面及真服務。reference 只是能力摘錄，UI 雛形、Docker 隔離、資料遷移、先手注入及雙前景 Playwright 尚未實跑。
- **UI 能力**。C31/C31b 須能用公開同步傳輸控制回應交付，使正確和過時快照均由正式前端接收。未證明可控制前不可宣稱已重現。C75 驗原有輪替與走棋期可見停用，原 AI 策略與精確應手欄沒有來源。C32 是本機明文門檻，未外推到廣域網路、背景頁或其他瀏覽器。
