# 四子棋線上雙人對戰測試規劃

本稿依 [已選情境](selected.md) 接續 Phase 2 步驟 5。各案例以 C 編號保留原選案對應，依故事與測試層級排列。

## 測試範疇

規劃依據另含 [技術研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md) 與 [專案限制](project/reference/constraints.md)。

- US1 涵蓋訪客准入、準備、開局、棋步與結果、等候離房、同步畫面和既有模式入口。
- US2 涵蓋認輸、暫停、原身分續局、重啟、定時裁定及與行棋、離開、同步的期限競合。
- US3 涵蓋房內純文字、排序、重整與重啟、會籍、輸入邊界與期限交互作用。
- 不納入對戰技能（使用者排除）、公開配對／會員／排行榜（首版房碼與訪客）、線上再戰／單方重開（終局後重新建房）、跨裝置接管／歷史清單（首版只支援原頁身分和該房結果）。來源為 [spec 的 Out of Scope](project/specs/001-connect-four-online/spec.md#out-of-scope)。已編號的 FR、NFR、SC 皆有對應案例，能力局部缺口見風險段。

## 待開發系統介面

斷言取自 [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml) 和 [UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。編號、名稱及端點類型沿用 [plan](project/specs/001-connect-four-online/plan.md#系統介面盤點)。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI O1、O5、§2、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI O2、§2、§3.4、§4–5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady、總則 | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot、總則 | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot、總則 | US1、US2 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages、Message、總則 | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

## 測試組

| 組別 | 介面 | 層級及工具 | 命令及來源 |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL；直接 Store 或真 REST；JaCoCo 取覆蓋資料 | `mvn -f connect-four/backend/pom.xml verify`；plan Source Code、research §3–4 |
| 瀏覽器 | F1–F4 | Playwright Chromium；實際雙頁旅程、單頁可見控制及受控 HTTP 回應 | `npm --prefix connect-four/frontend run test:e2e`；research §2、§4 |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立可讀回的房、原席、棋局與已確認棋步 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 在已有房、原席與棋步上驗證離線、裁定和恢復 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 沿用會籍、已確認棋局、原身分重整及期限處理 |

## 測試資料與環境

- **資料隔離**　每個案例及標示為獨立的資料列用空的 MySQL 8.4 `connect_four_test`，在建構應用或呼叫 Store 前完成資料遷移。重啟分支保留同一庫、同一工作時鐘及原憑證。直接 Store 使用容器連線與公開建構子，期間只開資料庫。HTTP 層啟動獨立 online context，其他頁面和請求在指定首讀前保持靜止。研究只確認測試環境宣告，隔離資料庫單獨遷移與完整接線需落地後使用。瀏覽器走隔離服務 8194／5194，HTTP 整合也可使用測試服務指派的埠。依 research §2–4 與參考環境。
- **時鐘**　固定 UTC `t0 = 2026-12-13T00:00:00Z`。US1 及未另指定的案例保持 t0 使兩席在線。期限案例在獨立房於 t0 開局，透過原身分同步建立較晚的最後確認時間，確認前置時間與原盤後才推進到目標時刻。只啟資料庫時由各 Store 命令明確使用相同時點／Clock。跨到期點前後，除了指定操作，無瀏覽器輪詢及額外同步。HTTP 排程依參考宣告可能仍可執行。J01 使用單調經過時間量測，雙頁保留正常輪詢。
- **身分與入參**　小明、小華、小美使用彼此不同的獨立高熵測試憑證；HTTP 用 Bearer，Store 用同一憑證的 tokenHash。每個新操作有唯一測試 UUID，拿到的收據用於比較。下文 `op1`、`op2` 等為當案不同的 UUID，只有明訂重播才沿用原 UUID、原輸入、原憑證與原請求摘要。Store 的摘要以公開操作、目標和下文指定的入參產生；不固定雜湊輸出。Store 准入所需房 ID、候選席 ID 由當案先產生測試 UUID；首次 registerRoom 的房碼由測試配置 `K7M4PX`，撞位的候選席 ID 各異；HTTP／UI 房碼、房 ID、成員 ID、棋局 ID 一律取前序成功回應。當案合法但未分配房碼用 `ZZ0000` 並先由隔離測試資料保證未分配。
- **先手**　具名預期小明或小華先手時，以公開結果選角色或由可控首手來源安排；需鎖定實際暱稱的案例固定指定席。C10 用獨立房分別回傳首席與次席。參考環境只展示固定一個值，另一分支須依 research §4 落地對應控制後才可執行，兩分支各有預先固定的期望。
- **重疊請求**　兩個獨立請求在共同起跑點釋放，完成後讀保存資料。重疊案例只斷言允許的結果集合；需要先後的獨立分支以第一個回應完成及唯讀取得保存狀態作為第二個請求的進入條件。
- **畫面**　每個玩家用獨立 Chromium 瀏覽器情境，重整使用原情境及分頁。控制離線時只阻送指定頁請求。晚到回應以公開 HTTP 回應先後交付，受控畫面測試在能保留同一可見畫面並控制回應順序後可用。

### Fixtures

| 名稱 | 建立方式 | 最早可用 |
| --- | --- | --- |
| 小明的單席房 | 小明以獨立憑證、暱稱「小明」建房，保存返回的房與原席。Store 採 registerRoom；HTTP 為 POST /api/online/rooms | US1 Store C01 後；HTTP C05 後 |
| 小明小華等候房 | 由單席房取得房碼，小華以自己的憑證及暱稱「小華」加入，兩席未準備，記下房與成員 ID | US1 Store C02 後；HTTP C05 後 |
| 單席已準備等候房 | 用雙席等候房，只讓小明送準備，確認仍無棋局 | US1 Store C10 後；HTTP C12 後 |
| 雙席空盤 | 等候房由兩席各送準備，保存回應的唯一棋局 ID 與先手；依個案安排指定原席或照回應判定角色 | US1 Store C10 後；HTTP C12 後；畫面 J01 後 |
| 一手盤 | 雙席空盤，先手送第 1 手第 1 欄，保存其收據、棋局與棋步。除期限表有指定外由小明先手 | US1 Store C16 後；HTTP C18 後；畫面 J01 後 |
| 六手滿欄盤 | 雙席空盤以小明先手，交替下第 3 欄六次，確認無勝方且輪小明 | US1 HTTP C18 後 |
| 七手直連四 | 雙席空盤小明先手，交替落欄 1、2、1、2、1、2、1，保存棋局與小明勝 | US1 HTTP C28 後；Store 版本於 D04 終局讀回驗證後可用 |
| 期限一手盤 | 一手盤在 t0 建立。小明／小華保留各自原憑證。依案例指定，以未到期原憑證在 t0+10 或 t0+29（及微秒邊界需要的時刻）同步，把最後確認時間調到指定時點，用 members 驗證；時間較晚者若需跨 5 秒，用提前同步維持所需的在線狀態。無另指示時起始只確認第 1 手，首個目標操作之前停止後續請求 | US2 C47 驗證 Store 時鐘與續期後；HTTP 同步前提沿用 US1 C18 的同房讀取與已落地時鐘 |
| 一手盤與首則訊息 | 一手盤中小明送出「先來」，記下回應、收據與 GET 首則（序號 1）。不同情境保留各自憑證 | US3 C77 後 |
| 雙頁原房 | 小明、小華各自從「線上雙人」透過建房、房碼加入、準備到同局；需要一手時由先手選第 1 欄 | US1 J01 後 |

## 測試案例

### 比對方式

- 相等以同型別、同欄位和值比對；收據逐欄比較，不將目前 `room` 併入歷史收據。未指定欄位只須遵守合約。拒絕比 HTTP 狀態和 `code`，訊息只依合約要求可理解的繁中；UI 規劃有定文才比畫面文案。
- 棋盤逐格比六列七欄，HTTP 陣列頂到底、左到右，棋步列號從底部數。依先手和按手數排列的欄序重建期望棋色、落點與下手；結果、勝方、棋局 ID、手數分別比對。已裁定的盤面鎖定由畫面欄按鈕或回應的終局與空回合欄位確認。
- 清單相等包含數量、順序和每筆指定欄位。恰好一次比新增筆數與原先快照；席位以成員 ID、暱稱與顏色為鍵比對，放棄席位後僅可驗剩餘有效席。時間比 UTC 微秒。空等於來源約定的 null、空清單、空棋局回查或沒有可用欄位。
- 無揭露表示回應或頁面沒有房內棋局、訊息、成員資料或原憑證；純文字要求內容逐碼位相同，瀏覽器聊天項目文字完整，標記不成為 DOM 元素。期限或效能界線依數值比較；可接受結果集合逐項比對每個結果的搭配欄位。
- 首讀一律在目標回應完成或拒絕後、下一個可寫操作前讀指定的公開查詢。即使回傳預期拒絕，仍需首讀已保存的棋步、裁定及時間；只有案例已明列的同步可以寫在線時間。
### US1 與朋友從建房玩到終局

#### Seams

| 介面 | 公開邊界 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | OnlineRoomStore.registerRoom、joinRoom、ready、leave、members | 原席、清準備、收據及席位競爭後保存 | HTTP 授權、實際產生的房碼、關房提示 |
| D2 | OnlineRoomStore.ready、play、savedGame、moves | 唯一棋局、落子與裁定讀回、同手重播 | HTTP 錯誤格式、畫面鎖盤 |
| B1 | POST /api/online/rooms、/api/online/rooms/join、/api/online/rooms/{roomId}/ready | HTTP 准入、準備、身分及重播 | 前端回饋及頁面跨房隔離 |
| B2、B3 | POST /api/online/rooms/{roomId}/moves、/sync、/leave（後兩路徑同前綴） | 真憑證行棋、同步快照、等候離房及終局 | 頁面實際顯示與延遲 |
| F1、F2 | 模式選單、建房／加入、準備、欄位按鈕與雙頁同步 | 模式、提示、回合、盤面接線及舊回應保護 | 保存狀態的寫入來源 |

D01 採用能表達操作身分及收據的 registerRoom／joinRoom。createRoom、addMember 僅保護局部席位寫入。D02 的 createGame 無準備資格與觸發行為。D04 的 addMove 只保護棋步紀錄；B06 的 OnlineRoom.play／snapshot 可算勝負，但無法證明授權、保存或原收據。參見 selected.md 對應段及 research §3。

#### 資料庫 TDD Slice

#### D01-C01 相同建房操作只建立原房與首席

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom；OnlineRoomStore.members(roomId)
- **意圖**：防止建房重送分配第二個房或成員 ID。
- **前置條件**：資料隔離，空庫、時鐘 t0
- **輸入**：呼叫兩次 registerRoom(同一候選房 ID, K7M4PX, 同一候選首席 ID, 小明, 小明 tokenHash, op1, 原摘要, t0)。
- **觀測通道**：兩次 Admission、membership.receipt；各自回傳房的 OnlineRoomStore.members(roomId)
- **預期輸出**：兩次回傳同房、同 memberId、同收據，兩次讀回都只有小明原席。
- **必須不變**：第一次已確認的原房、原席及收據在第二次後相同。
- **預期 Red**：重送回傳另一個房 ID，或 members 出現第二席。
- **需求依據**：FR-001、FR-015、FR-016；DBML D1；research.md §3

#### D01-C02 兩人競爭最後一席時只准入一次

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.joinRoom；OnlineRoomStore.members(roomId)
- **意圖**：防止兩個競爭者都取得最後一席。
- **前置條件**：小明的單席房（Store）。
- **輸入**：小華與小美並行 joinRoom(K7M4PX, 各自候選席 ID, 各自暱稱, 各自 tokenHash, op2 或 op3, 各自摘要, t0)；重送唯一成功者的原入參。
- **觀測通道**：兩次 Admission 結果及重播收據；OnlineRoomStore.members(roomId)
- **預期輸出**：恰好一個競爭者獲得 Admission；房內恰兩席，成功者的重送回原席與原收據。
- **必須不變**：小明原席與暱稱。
- **預期 Red**：兩人皆獲准或成功者重送換成新席。
- **需求依據**：FR-002、FR-016；DBML D1；research.md §3

#### D02-C10 第二席準備只提交同一盤空局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.ready；OnlineRoomStore.savedGame(roomId)
- **意圖**：防止雙席準備交易重複建立棋局。
- **前置條件**：小明小華等候房（Store），兩個獨立房分別指定小明與小華先手。
- **輸入**：小明 ready(roomId, 小明 tokenHash, op1, 摘要, t0, 指定首手來源)，首讀；小華同樣以其 tokenHash、op2、其摘要準備，首讀，再重送 op2 原入參。
- **觀測通道**：ready 回傳、OnlineRoomStore.members(roomId)；各階段 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：小明準備後僅該席 ready，無已存棋局；小華準備後兩席 ready，保存一個空局、in_progress、無勝方，先手等於該房指定原席。重播仍為同一局與收據。
- **必須不變**：兩席 ID 與顏色相同；第二席重播時已保存局 ID 不變。
- **預期 Red**：一席準備已存一局，或重播後局 ID 改變。
- **需求依據**：FR-003、FR-015、FR-016；DBML D1–D2；research.md §3–4

#### D03-C14 等候離開正確釋位與清除準備

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.leave；OnlineRoomStore.members(roomId)
- **意圖**：防止離房後仍保留已離開的有效席或準備狀態。
- **前置條件**：單席已準備等候房（Store）；另建小明的單席房。
- **輸入**：兩席房用 leave(roomId, 小華 tokenHash, op1, 摘要, t0 的 Clock)；單席房改用小明 tokenHash、op2、單席房摘要。
- **觀測通道**：leave 回傳；各房 OnlineRoomStore.members(roomId)、OnlineRoomStore.savedGame(roomId)
- **預期輸出**：兩席房只餘小明，ready=false；單席房讀回零個有效席位。
- **必須不變**：兩房仍無棋局；雙席房的小明原 ID、暱稱、顏色相同。
- **預期 Red**：小華仍是有效席，或小明留座卻仍 ready=true。
- **需求依據**：FR-007、FR-016；DBML D1；research.md §3

#### D04-C16 同一落子競爭只提交一次

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.play；OnlineRoomStore.moves(gameId)、OnlineRoomStore.savedGame(roomId)
- **意圖**：防止重複落子的收據或保存結果不一致。
- **前置條件**：雙席空盤（Store），小明先手；同一提交行為另以空盤依欄 1、2 交替六手建立終局前綴。
- **輸入**：並行兩次 play(roomId, 小明 tokenHash, op1, 原摘要, gameId, 1, 1, t0)；六手前綴的對應入參改為新 op2、摘要字節、7、1。
- **觀測通道**：兩次 Played 與收據；完成後首讀 OnlineRoomStore.moves(gameId)、OnlineRoomStore.savedGame(roomId)
- **預期輸出**：空盤組僅有 (手1,欄1)，兩收據相同，落底列且下一手為小華。末手組僅增加 (手7,欄1)，首讀同時保存 connect_four、小明勝，兩份收據為同一終局手。
- **必須不變**：同局 ID、首手和先前棋步前綴。
- **預期 Red**：兩份收據對應不同棋步，或讀回第 7 手卻仍 in_progress。
- **需求依據**：FR-005、FR-015、FR-016、SC-003；DBML D2；research.md §3

#### 後端 TDD Slice

#### B01-C05 HTTP 准入綁定兩個原憑證與同一房

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms；POST /api/online/rooms/join
- **意圖**：防止准入回應映射到錯誤的房或座位。
- **前置條件**：資料隔離，空庫；小明、小華持各自原 Bearer。
- **輸入**：小明送 {"operationId":"op1","nickname":"小明"}；小華送 {"operationId":"op2","code":"回應房碼","nickname":"小華"}。各用原憑證與原輸入重送。
- **觀測通道**：HTTP 狀態、room、receipt；OnlineRoomStore.members(roomId)
- **預期輸出**：首次及重送皆 201；系統回房碼，兩席 ID、顏色不同但房 ID 相同，youMemberId 正確。兩份各自回原收據，JSON 無憑證。
- **必須不變**：原房、兩個已分配席及其暱稱。
- **預期 Red**：後加入者得到另一房，或重播回傳新的會員 ID。
- **需求依據**：FR-001、FR-015、FR-016、US1-1；OpenAPI createRoom／joinRoom

#### B01-C06 房滿或不存在時拒絕占位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止不可使用的房碼仍能取得席位。
- **前置條件**：小明小華等候房，另有未分配碼 ZZ0000。
- **輸入**：小美先送 {"operationId":"op1","code":"回應房碼","nickname":"小美"}，獨立輸入 {"operationId":"op2","code":"ZZ0000","nickname":"小美"}。
- **觀測通道**：HTTP 狀態和 code；滿房首讀 OnlineRoomStore.members(roomId)
- **預期輸出**：滿房 409 ROOM_FULL；未分配碼 404 ROOM_NOT_FOUND。
- **必須不變**：滿房仍為原兩席，拒絕回應不含房內狀態。
- **預期 Red**：滿房返回 201 或未分配碼被當成可加入房。
- **需求依據**：FR-002、US1-2；OpenAPI joinRoom

#### B01-C07 HTTP 競爭一個有效空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止HTTP 搶位同時准入兩人。
- **前置條件**：小明的單席房（HTTP），另有小華與小美兩個原憑證。
- **輸入**：兩人分別並行提交 {"operationId":"op1","code":"回應房碼","nickname":"小華"} 和 {"operationId":"op2","code":"回應房碼","nickname":"小美"}；成功者以相同 Bearer 重送原 body。
- **觀測通道**：HTTP 狀態與收據；首讀 OnlineRoomStore.members(roomId)
- **預期輸出**：恰一個 201，另一個 409 ROOM_FULL；勝方重送 201 且原收據相同。
- **必須不變**：小明原席不變，失敗者未入房。
- **預期 Red**：兩次皆 201 或最終有第三席。
- **需求依據**：FR-002、FR-016；OpenAPI joinRoom

#### B01-C08 相同操作 ID 不接受另一請求

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms；POST /api/online/rooms/join
- **意圖**：防止操作 ID 相同卻接受不同請求。
- **前置條件**：小明的單席房（HTTP，建房為 op1）；改目標分支先由小華另建房，兩個目標由建立回應取得。
- **輸入**：各自還原，重用建房 op1 送 {"operationId":"op1","nickname":"小明改名"} 或改成 {"operationId":"op1","code":"回應房碼","nickname":"小明"}；改目標分支先讓小明以 op2 成功加入小華的房，再拿同 op2 與原暱稱加入另一個有效房碼。
- **觀測通道**：HTTP 狀態、code；原已成功房及第二目標首讀 OnlineRoomStore.members(roomId)
- **預期輸出**：每組 409 OPERATION_CONFLICT。
- **必須不變**：原先已成功操作的房與席仍相同，另一個目標無新增席。
- **預期 Red**：同 ID 換動作仍獲 201，或第二個目標新增小明席。
- **需求依據**：FR-016；OpenAPI 總則及 D1

#### B01-C09 新操作識別也不能重占自己的席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止已在房的憑證新增第二席。
- **前置條件**：小明小華等候房（HTTP），在房憑證不變。
- **輸入**：小華送 {"operationId":"op3","code":"回應房碼","nickname":"小華"}。
- **觀測通道**：HTTP 狀態、code；OnlineRoomStore.members(roomId)
- **預期輸出**：409 ALREADY_JOINED。
- **必須不變**：兩個原席、暱稱與顏色。
- **預期 Red**：在房玩家拿到新的席 ID。
- **需求依據**：FR-002、FR-016；OpenAPI joinRoom

#### B02-C12 HTTP 第二席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止重送準備更換棋局 ID。
- **前置條件**：小明小華等候房（HTTP）。
- **輸入**：小明送 {"operationId":"op1"} 並重送；小華送 {"operationId":"op2"} 並重送。
- **觀測通道**：HTTP room、receipt；每階段 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：成功為 200。小明兩次無棋局且僅小明 ready；小華準備後空盤只有一個 game.id，firstMemberId 為原兩席之一。重播同收據。
- **必須不變**：兩席仍原 ID；已開局後重播同 game.id、先手與空盤。
- **預期 Red**：小明單席準備回傳有效棋局，或小華重送換局。
- **需求依據**：FR-003、FR-016、US1-3；OpenAPI markReady

#### B02-C13 重疊準備只確認合資格兩席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止房外請求影響開局。
- **前置條件**：小明小華等候房（HTTP）；小美用自己的 Bearer。
- **輸入**：獨立房先送小美 {"operationId":"op3"}。競爭房讓小明 {"operationId":"op1"}、小華 {"operationId":"op2"} 及小明的同 op1 重疊提交。
- **觀測通道**：HTTP 狀態和收據；OnlineRoomStore.members(roomId)、OnlineRoomStore.savedGame(roomId)
- **預期輸出**：房外請求 403 ROOM_FORBIDDEN；競爭房兩席 ready，只存一個空局，op1 的兩份收據相同。
- **必須不變**：房外分支原先兩席與未開局狀態；競爭房原兩席。
- **預期 Red**：房外請求確認準備，或重疊回應與讀回出現兩個 game.id。
- **需求依據**：FR-003、FR-016；OpenAPI markReady

#### B03-C15 等候離房仍可補位且關房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave；B1／POST /api/online/rooms/join
- **意圖**：防止等候離房後仍以舊席或關房碼判定准入。
- **前置條件**：單席已準備等候房（HTTP）、另一個小明的單席房。
- **輸入**：小華送 {"operationId":"op1"} 並首讀；小美送 {"operationId":"op2","code":"回應房碼","nickname":"小美"}，小華重送 op1。另一房小明送 {"operationId":"op3"}；小美用該關閉房碼送 {"operationId":"op4","code":"已關房碼","nickname":"小美"}。
- **觀測通道**：leave／join 狀態、收據與 room；OnlineRoomStore.members(roomId)、OnlineRoomStore.savedGame(roomId)
- **預期輸出**：首讀只見小明且 ready=false；小美 201 補小華原空席；小華重送 200 且原收據、room=null；關房碼 404 ROOM_NOT_FOUND。
- **必須不變**：小明保留原席；重送無法移除新入座小美；等候階段無棋局。
- **預期 Red**：小明仍 ready=true，或已關房碼可占位。
- **需求依據**：FR-007、FR-016、US1-7；OpenAPI leaveRoom／joinRoom

#### B04-C18 同欄合法落子依重力並交替輪手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同欄落子的落點或輪次偏離棋序。
- **前置條件**：雙席空盤（HTTP），小明先手。
- **輸入**：小明 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":1}，小華 {"operationId":"op2","gameId":"gameId","turnNumber":2,"columnNumber":1}。各手先唯讀，再由兩席同步（無 body）。
- **觀測通道**：HTTP room.game；每手 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：皆 200。第 1 手底列、下一手小華；第 2 手落同欄第 2 列、下一手小明；moveCount=2。兩席讀到一致棋色、順序及輪替。
- **必須不變**：同局與先手；第二手保留第一手原格。
- **預期 Red**：第二手覆蓋底格，或兩手後仍輪小華。
- **需求依據**：FR-004、FR-005、US1-4；OpenAPI playMove／syncRoom

#### B05a-C19 錯輪落子維持原盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止非當前玩家改寫棋局。
- **前置條件**：一手盤（HTTP），輪小華。 固定 t0，出手前讀取原盤基線。
- **輸入**：小明送 {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 WRONG_TURN；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05b-C20 過時手數維持原盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤手數改寫棋局。
- **前置條件**：一手盤（HTTP），輪小華。 固定 t0，出手前讀取原盤基線。
- **輸入**：小華在獨立房各送 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":2}、{"operationId":"op1","gameId":"gameId","turnNumber":3,"columnNumber":2}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 STALE_TURN；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05b-C21 他局識別維持原盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止他局識別被當成當前棋局。
- **前置條件**：一手盤（HTTP），輪小華；另開一房取得他局 gameId。 固定 t0，出手前讀取原盤基線。
- **輸入**：小華送 {"operationId":"op1","gameId":"他局 gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 STALE_TURN；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05c-C22 已滿欄不能再落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄新增棋步。
- **前置條件**：六手滿欄盤。 固定 t0，出手前讀取原盤基線。
- **輸入**：小明送 {"operationId":"op1","gameId":"gameId","turnNumber":7,"columnNumber":3}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 COLUMN_FULL；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05d-C23 欄越界維持空盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止越界欄號仍新增棋步。
- **前置條件**：雙席空盤（HTTP），小明先手。 固定 t0，出手前讀取原盤基線。
- **輸入**：小明獨立重跑 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":0}、{"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":8}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：400 INVALID_COLUMN；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05e-C24 終局後的落子維持已確認結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後新增棋步。
- **前置條件**：七手直連四（HTTP）。 固定 t0，出手前讀取原盤基線。
- **輸入**：小華送 {"operationId":"op1","gameId":"gameId","turnNumber":8,"columnNumber":2}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 GAME_FINISHED；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05f-C25 他房憑證無權行棋

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止他房憑證可在本房落子。
- **前置條件**：一手盤（HTTP）；小美在另一房持原憑證。 固定 t0，出手前讀取原盤基線。
- **輸入**：小美送 {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：403 ROOM_FORBIDDEN；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B05g-C26 未開局不能接受落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止尚未開局即新增棋步。
- **前置條件**：小明小華等候房（HTTP），兩人未準備；另產生未分配的合法 UUID。 固定 t0，出手前讀取原盤基線。
- **輸入**：小明送 {"operationId":"op1","gameId":"未分配 UUID","turnNumber":1,"columnNumber":1}。
- **觀測通道**：HTTP 狀態、code，回應後首讀 OnlineRoomStore.savedGame(roomId)；有棋局時逐手重建。
- **預期輸出**：409 GAME_UNAVAILABLE；無新增棋步。
- **必須不變**：已存棋局、先手、棋步、盤面、結果與勝方；未開局仍讀不到局。
- **預期 Red**：回應 200，或被拒後首讀棋步多出一筆。
- **需求依據**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3

#### B04-C27 HTTP 同一手併發只推進一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止同一手併發推進棋盤兩次。
- **前置條件**：雙席空盤（HTTP），小明先手。
- **輸入**：並行兩次小明 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":1}；首讀，再以新 op2 重送同手同欄。
- **觀測通道**：HTTP 狀態、棋步收據與 room.game；OnlineRoomStore.savedGame(roomId)
- **預期輸出**：兩個 op1 都回 200、同收據；只存第 1 手第 1 欄，下一手小華。新 op2 被 409 STALE_TURN 或 WRONG_TURN 拒絕。
- **必須不變**：第二個 op1 與 op2 都不能改動已確認棋步。
- **預期 Red**：兩次成功回不同收據、輪回小明或新增第 2 手。
- **需求依據**：FR-005、FR-016、SC-003；OpenAPI playMove

#### B06-C28 直線連四裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直向四連未裁定勝方。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":1} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [1 2 1 2 1 2 1]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 6 手 in_progress；末手保存 7 手、結果 connect_four、winnerMemberId=末手玩家，終局 currentMemberId、turnNumber 為 null；連線格（欄、底起列）為 (1,1)、(1,2)、(1,3)、(1,4)；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 in_progress，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### B06-C30 橫線連四裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止橫向四連未裁定勝方。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":5} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [5 3 6 3 7 6 7 6 6 5 1 7 4]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 12 手 in_progress；末手保存 13 手、結果 connect_four、winnerMemberId=末手玩家，終局 currentMemberId、turnNumber 為 null；連線格（欄、底起列）為 (4,1)、(5,1)、(6,1)、(7,1)；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 in_progress，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### B06-C32 上升斜線連四裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止上升斜線四連未裁定勝方。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":3} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [3 6 4 5 6 5 4 7 5 6 3 5 6]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 12 手 in_progress；末手保存 13 手、結果 connect_four、winnerMemberId=末手玩家，終局 currentMemberId、turnNumber 為 null；連線格（欄、底起列）為 (3,1)、(4,2)、(5,3)、(6,4)；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 in_progress，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### B06-C34 下降斜線連四裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止下降斜線四連未裁定勝方。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":4} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [4 7 2 5 5 3 6 3 4 3 4 1 3]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 12 手 in_progress；末手保存 13 手、結果 connect_four、winnerMemberId=末手玩家，終局 currentMemberId、turnNumber 為 null；連線格（欄、底起列）為 (3,4)、(4,3)、(5,2)、(6,1)；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 in_progress，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### B06-C36 滿盤無連四裁定和局

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤無連四時未裁定和局。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":4} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [4 4 2 7 6 1 2 2 5 3 7 7 2 5 2 3 4 2 5 4 5 5 6 3 4 7 4 1 7 5 3 7 1 6 6 6 6 3 1 3 1 1]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 41 手 in_progress；末手保存 42 手、結果 draw、winnerMemberId=null，終局 currentMemberId、turnNumber 為 null；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 connect_four，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### B06-C38 滿盤末手連四優先裁定勝方

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤末手連四被判成和局。
- **前置條件**：雙席空盤（HTTP），保持 t0；按 firstMemberId 指派奇數手原憑證。
- **輸入**：兩席交替以 {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":4} 的格式逐手遞增 turnNumber 並換新操作 ID，欄序 [4 7 3 7 2 5 3 4 7 1 2 3 3 4 1 7 1 2 5 1 1 1 2 4 6 7 5 5 6 7 4 6 6 4 6 6 2 3 5 2 3 5]。末手用原 Bearer 與原 body 重送。
- **觀測通道**：每手的 HTTP room.game 與 receipt；末手及重送後首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：各手 200，前 41 手 in_progress；末手保存 42 手、結果 connect_four、winnerMemberId=末手玩家，終局 currentMemberId、turnNumber 為 null；連線格（欄、底起列）為 (4,6)、(5,6)、(6,6)、(7,6)；重播同收據。
- **必須不變**：局與先手、每一步原先已確認棋步；重播後末手、結果與勝方不變。
- **預期 Red**：末手 readback 仍為 draw，或同操作重送使終局資料改變。
- **需求依據**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove

#### Acceptance Journey

#### J01-C40/C41 從建房、雙席準備到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／線上雙人、準備及對局各欄。
- **意圖**：防止兩位訪客無法在同一房合玩至一致的終局。
- **前置條件**：資料隔離、兩個獨立且連線的前景 Chromium 情境，本機無額外延遲。兩個玩家的顯示名為小明、小華。
- **輸入**：
  1. 小明選「線上雙人」，填「小明」，按「建立房間」。
  2. 小華選「線上雙人」，填「小華」與步驟 1 顯示的房碼，按「加入房間」。
  3. 小明按「準備」，再由小華按「準備」。記下兩頁顯示的先手。
  4. 兩席依實際先手交替點欄 1、2、1、2、1、2，各手待兩頁顯示確認才進下一手。第 1 手記下發送頁收到成功回應的單調時間，再記對手頁同時出現新棋子及新回合的首個時間。
  5. 先手點第 1 欄下第 7 手，再查看兩頁各欄。
- **觀測通道**：兩頁房碼、座席、準備狀態、棋盤、手數、回合、欄按鈕與終局文字；步驟 4 的落子成功回應與對手頁可見狀態時間戳。
- **預期輸出**：
  1. 顯示系統房碼、小明席與「等待朋友加入」。
  2. 兩頁同房碼，同兩個具名原席，暫無可落子的棋盤。
  3. 一席準備後仍等候；雙席準備後同一空盤、同先手，僅先手可選有空位的欄。
  4. 第 i 手兩頁皆為 i 顆且手數 i，欄 1／2 分別依落點次序自底部堆疊、僅下手頁能落子；第 1 手回應成功到對手看到新棋子與新回合 ≤ 2.000 秒。
  5. 第 1 欄先手色四連、共七手。兩頁均顯示同一先手獲勝，雙方欄位停用。
- **必須不變**：全程兩席與房碼一致；每手保留原先已確認的棋子；第 7 手後兩頁結果一致。
- **預期 Red**：第二頁停留在零手超過 2 秒，或第 7 手後兩頁的勝方不同。
- **需求依據**：US1 Independent Test、US1-1、US1-3、US1-4、US1-6、FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002；UI O1–O2；research §2、§4。

#### 前端 TDD Slice

#### F01-C42 較舊與他房回應不能取代目前棋局

- **類型**：TDD Slice
- **介面／seam**：F2／對局頁，同步回應及欄按鈕
- **意圖**：防止晚到舊回應或他房回應取代同房畫面。
- **前置條件**：雙頁原房；本房 revision 9 畫面已確認兩手，輪小明，準備可見的原盤基線。
- **輸入**：獨立重跑：交付同房 revision 8（僅第 1 手、輪小華）；交付另一房 revision 10（空盤、輪小華）。
- **觀測通道**：頁上的棋色、手數、回合文字、欄按鈕。
- **預期輸出**：兩組皆仍顯示本房兩手、輪小明及原欄位可用性。
- **必須不變**：房碼、兩席、棋盤、已確認手數、回合與按鈕狀態。
- **預期 Red**：舊回應讓手數跳回 1，或他房回應把棋盤清空。
- **需求依據**：FR-004、US1-4；UI §3.4、§5

#### F01-C43 行棋控制只在合法且未待確認時可用

- **類型**：TDD Slice
- **介面／seam**：F2／欄按鈕
- **意圖**：防止不具落子資格時仍開放欄位。
- **前置條件**：雙頁原房，依六手滿欄盤操作，輪小明。
- **輸入**：小華檢查 7 欄。小明聚焦第 3 欄確認不可選，再用鍵盤選第 2 欄並暫扣落子成功回應。
- **觀測通道**：兩頁按鈕可用性、棋盤、手數與狀態文字。
- **預期輸出**：小華無可用欄；小明第 3 欄停用。送出第 2 欄後顯示「確認落子中…」，回應前各欄皆停用。
- **必須不變**：回應前仍六手，棋盤原格與輪次未變。
- **預期 Red**：等待確認時第 2 欄仍可用，或棋盤顯示未確認的第 7 手。
- **需求依據**：FR-004、FR-005、FR-016；UI O2、§4–5

#### F02-C44 保留既有模式入口與首手流程

- **類型**：TDD Slice
- **介面／seam**：F1／「同機雙人」「人機對戰」
- **意圖**：防止原有模式無法完成第一手。
- **前置條件**：畫面，新開兩次模式選單各獨立執行。
- **輸入**：依次選「同機雙人」與「人機對戰」，各在空盤操作第 1 欄。
- **觀測通道**：模式席位、盤面、回合及可輸入狀態。
- **預期輸出**：同機可下第 1 手且紅黃輪替；人機有電腦席位，電腦走棋期間玩家輸入停用。
- **必須不變**：無（首次進入各模式，沒有先前已確認的線上狀態）。
- **預期 Red**：人機模式無電腦席，或電腦回合仍可提交玩家棋步。
- **需求依據**：FR-017、US1-8；UI O5、§4

#### F02-C45 線上房間呈現已指定的配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房及棋盤
- **意圖**：防止線上配色與字體偏離 UI 規格。
- **前置條件**：雙頁原房，空盤、兩席在線。
- **輸入**：先手點第 1 欄，後手點第 2 欄；讀取線上背景與兩顆棋子的可見樣式。
- **觀測通道**：畫面計算後的背景色、棋子顏色與字體設定。
- **預期輸出**：背景 #0B1630；紅棋 #F76472；黃棋 #FFD15C；字體堆疊為 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：房碼、兩席及模式。
- **預期 Red**：紅黃任一棋色與指定值不符。
- **需求依據**：FR-018、US1-8；UI §2

#### F03-C46 房滿與失效房碼顯示對應提示

- **類型**：TDD Slice
- **介面／seam**：F1／「加入房間」
- **意圖**：防止畫面顯示錯誤的准入原因。
- **前置條件**：小明小華等候房（HTTP）；依 C15 關閉另一房，保存兩個原房碼。
- **輸入**：小美在獨立頁填「小美」與滿房碼，按「加入房間」；獨立重跑改填已關房碼。
- **觀測通道**：加入表單錯誤文字；房內畫面是否出現。
- **預期輸出**：分別顯示「房間已滿」與「找不到房間，或房碼已失效」。兩次仍無房內畫面。
- **必須不變**：小美維持房外。
- **預期 Red**：滿房顯示失效提示，或已關房碼進入房內畫面。
- **需求依據**：FR-002、FR-007、US1-2；UI §4–5

### US2 離線後在期限內續局

#### Seams

| 介面 | 公開邊界 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1、D2、D3 | OnlineRoomStore.sync、play、leave、members、moves、savedGame | 原席資格、隔離命令前後的棋步、結果、時鐘及續期 | HTTP Bearer 驗證；savedGame 的 in_progress 無法單獨證明房間已保存 paused |
| D2、D3 | OnlineRoomStore.assessRooms(Clock) 與 members、savedGame | 定時評估獨立提交、勝方／作廢與未續期 | online 排程啟用與觸發時刻；沒有公開唯讀房狀態證據 |
| B2、B3 | POST /api/online/rooms/{roomId}/moves、/leave、/sync（同房路徑），續局重啟沿用原 Bearer | 回應層拒絕優先序、讀取原座、暫停、恢復、認輸和保留期限 | HTTP 首讀本身無法排除背景先裁定 |
| B1 | POST /api/online/rooms/join | 房碼不能接管原席 | 原頁續局及鎖盤 |
| F2、F3 | 棋盤、等待重連、原頁重整、確認離房 | 提示、原盤、回合、原座與鎖盤 | 裁定保存的寫入來源 |

截止點的 HTTP 與 Store 案配對。HTTP 保存原憑證驗證、狀態碼及公開快照。Store 使用同原席 tokenHash、同角色、同棋局、同時點與同輸入，首讀走 SELECT 路徑以確認隔離後的提交。定時評估能寫裁定但沒有原操作者；sync 是其本身案例的目標命令，作為其他命令的觀測卻會續期或補做裁定。OnlineRoomService 的方法簽名帶 authorization，但缺少對應獨立建構和排程控制證據。OnlineRoom.evaluate、checkIn、away、expired、resign、finish 只能算領域結果；缺資料交易、原憑證及釋位保護。對應入選與排除依據見 [selected.md](selected.md) D06、B07、U2 各群組與 research §3–4。

#### 資料庫 TDD Slice

#### D05-C47 Store 同步於滿五秒切換到暫停

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止五秒門檻被截斷或延後。
- **前置條件**：一手盤（Store），小明 t0、小華先於 t0+3 同步保持在線。三個獨立房各保留同一前提。
- **輸入**：在 t0+4.999999、t0+5、t0+5.000001 秒分別由小華送 sync(roomId, 小華 tokenHash, 目標 Clock)。
- **觀測通道**：sync 回傳的原會員、room.status；前後唯讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：前者 playing，後兩者 paused；members 只更新小華到該次時刻。
- **必須不變**：小明最後在線 t0、原棋步與無勝方。
- **預期 Red**：4.999999 秒已暫停，或 5 秒仍為 playing。
- **需求依據**：FR-009、FR-010；OpenAPI syncRoom；DBML D3；research.md §3–4

#### D05-C48 Store 同步在到期前一微秒保留原席

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止有效原席在尚有一微秒時被當成逾期。
- **前置條件**：期限一手盤（Store），小明 t0、小華 t0+29。
- **輸入**：sync(roomId, 小明 tokenHash, t0+29.999999 秒的 Clock)。
- **觀測通道**：sync 回傳、首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：同房同小明 memberId、playing，members 小明 lastSeenAt 精確為 t0+29.999999 秒，原棋序仍輪小華。
- **必須不變**：原座、原局、先手、棋步與小華 t0+29 秒。
- **預期 Red**：小明仍在 t0，或回應取得的 memberId 變了。
- **需求依據**：FR-010、FR-011；OpenAPI syncRoom；DBML D3；research.md §3–4

#### D06-C49 定時評估滿五秒尚不判終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止定時評估在指定的席位期限條件下錯置裁定。
- **前置條件**：期限一手盤（Store），小明 t0、小華 t0+3，目前 t0+5。僅開資料庫，基線後沒有其他命令。
- **輸入**：只執行一次 assessRooms(目標時點 UTC Clock)。
- **觀測通道**：命令返回後，在任何同步／定時評估前首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：savedGame 仍 in_progress，winner 為 null。
- **必須不變**：兩席最後在線、原棋步和原局均固定。 定時入口與唯讀查詢未證實能觀測已提交的 paused。
- **預期 Red**：首讀已出現 timeout。
- **需求依據**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4

#### D06-C50 定時評估裁定仍在線的一席勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止定時評估在指定的席位期限條件下錯置裁定。
- **前置條件**：期限一手盤（Store），小明 t0、小華 t0+29，目前 t0+30。僅開資料庫，基線後沒有其他命令。
- **輸入**：只執行一次 assessRooms(目標時點 UTC Clock)。
- **觀測通道**：命令返回後，在任何同步／定時評估前首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：savedGame 為 timeout，winner 為小華原 ID。
- **必須不變**：兩席最後在線、原棋步和原局均固定。
- **預期 Red**：首讀仍是 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4

#### D06-C51 定時評估等待仍離線但尚可返回者

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止定時評估在指定的席位期限條件下錯置裁定。
- **前置條件**：期限一手盤（Store），小明 t0、小華 t0+10，目前 t0+30。僅開資料庫，基線後沒有其他命令。
- **輸入**：只執行一次 assessRooms(目標時點 UTC Clock)。
- **觀測通道**：命令返回後，在任何同步／定時評估前首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：savedGame 為 in_progress，winner 為 null；保留可等待小華返回或到期的局。
- **必須不變**：兩席最後在線、原棋步和原局均固定。 定時入口與唯讀查詢未證實能觀測已提交的 paused。
- **預期 Red**：首讀被寫成 timeout 或 void。
- **需求依據**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4

#### D06-C52 定時評估在兩席到期後作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止定時評估在指定的席位期限條件下錯置裁定。
- **前置條件**：期限一手盤（Store），兩席最後在線 t0，目前 t0+30。僅開資料庫，基線後沒有其他命令。
- **輸入**：只執行一次 assessRooms(目標時點 UTC Clock)。
- **觀測通道**：命令返回後，在任何同步／定時評估前首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：savedGame 為 void，winner=null。
- **必須不變**：兩席最後在線、原棋步和原局均固定。
- **預期 Red**：首讀出現勝方或仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4

#### D06-C53 終局不被後續定時評估覆蓋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.assessRooms(Clock)；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止定時評估在指定的席位期限條件下錯置裁定。
- **前置條件**：七手直連四（Store），兩席最後在線 t0，目前 t0+30。僅開資料庫，基線後沒有其他命令。
- **輸入**：只執行一次 assessRooms(目標時點 UTC Clock)。
- **觀測通道**：命令返回後，在任何同步／定時評估前首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：savedGame 為 connect_four，小明勝且七手。
- **必須不變**：兩席最後在線、原棋步和原局均固定。
- **預期 Red**：首讀變成 void。
- **需求依據**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4

#### B08-C66 Store 在對手滿五秒時阻擋在線者落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止暫停期間仍接受當前席的棋步。
- **前置條件**：期限一手盤（Store），小明 t0、小華 t0+3；目前 t0+5，輪小華。
- **輸入**：play(roomId, 小華 tokenHash, op1, 摘要, gameId, 2, 2, t0+5 秒)。
- **觀測通道**：play 拒絕及其後首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：落子被拒；只存第 1 手第 1 欄，結果仍 in_progress 且無勝方。
- **必須不變**：兩席最後在線與原局、棋步。
- **預期 Red**：首讀包含第 2 手；paused 是否已提交另見限制。
- **需求依據**：FR-009；OpenAPI playMove；research.md §3–4

#### U2落子x-C90 小明的落子遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：play(roomId, 小明 tokenHash, op1, 原請求摘要, gameId, 2, 2, t0+30 秒)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2離開x-C95 小明的離開遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：leave(roomId, 小明 tokenHash, op1, 原請求摘要, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2同步x-C100 小明的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：sync(roomId, 小明 tokenHash, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：原席可讀且不續期、保留原席身分。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2落子o-C108 小華的落子遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：play(roomId, 小華 tokenHash, op1, 原請求摘要, gameId, 2, 2, t0+30 秒)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：終局拒絕。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2離開o-C113 小華的離開遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：leave(roomId, 小華 tokenHash, op1, 原請求摘要, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：成功，釋出小華席並保留 timeout。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明原席及最後在線 t0。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2同步o-C118 小華的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：sync(roomId, 小華 tokenHash, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：同房回傳 finished；members 小華更新至 t0+30 秒。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明 ID、顏色、最後在線 t0；小華原席 ID 及顏色。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2落子w-C126 小明的落子遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：play(roomId, 小明 tokenHash, op1, 原請求摘要, gameId, 2, 2, t0+30 秒)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2離開w-C132 小明的離開遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：leave(roomId, 小明 tokenHash, op1, 原請求摘要, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2同步w-C138 小明的同步遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：sync(roomId, 小明 tokenHash, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：原席可讀，room.status=paused，不續期。savedGame.result=in_progress，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2落子a-C147 小華的落子遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：play(roomId, 小華 tokenHash, op1, 原請求摘要, gameId, 2, 2, t0+30 秒)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：暫停拒絕。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2離開a-C153 小華的離開遇重連截止點（resignation）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止截止點處理錯過 resignation 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：leave(roomId, 小華 tokenHash, op1, 原請求摘要, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：成功，釋出小華原席。savedGame.result=resignation，winner=小明。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明原席及最後在線 t0。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小明 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4；FR-008

#### U2同步a-C159 小華的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：sync(roomId, 小華 tokenHash, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：同房回傳 finished；members 小華更新至 t0+30 秒。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明 ID、顏色、最後在線 t0；小華原席 ID 及顏色。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2落子v-C168 小明的落子遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：play(roomId, 小明 tokenHash, op1, 原請求摘要, gameId, 2, 2, t0+30 秒)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2離開v-C173 小明的離開遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.leave
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：leave(roomId, 小明 tokenHash, op1, 原請求摘要, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：逾期拒絕。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2同步v-C178 小明的同步遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。僅資料庫；目標前無另個寫入者，同步及定時評估皆停至唯讀後。
- **輸入**：sync(roomId, 小明 tokenHash, t0+30 秒的 Clock)。
- **觀測通道**：目標回傳或可見拒絕；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：原席可讀且不續期，room.status=finished。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4

#### U2r-C186 Store 重播保留歷史棋步收據並確認當前截止點

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／OnlineRoomStore.play；OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **意圖**：防止到期重播用當前裁定覆蓋原收據。
- **前置條件**：期限一手盤（Store），小明 t0 的首手原收據已保存，小華最後在線 t0+29，現在 t0+30。基線後沒有其他寫入者。
- **輸入**：play(roomId, 小明原 tokenHash, 第 1 手的原 op1, 原摘要, gameId, 1, 1, t0+30 秒)。
- **觀測通道**：play 回應、首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：原棋步收據逐欄相同；savedGame 已提交 timeout，小華勝；棋步恰一筆。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：回到期拒絕取代原收據，或首讀仍 in_progress。
- **需求依據**：FR-010、FR-016；DBML D1–D3；research.md §3–4

#### 後端 TDD Slice

#### B07-C56 進行中合資格玩家離房應認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止合資格離開錯寫或覆蓋裁定。
- **前置條件**：一手盤（HTTP），兩席 t0 且仍在線，原人為小明、小華。
- **輸入**：小華以原 Bearer 送 {"operationId":"op1"}；首讀後重送相同請求。
- **觀測通道**：HTTP 狀態、收據；兩次皆首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：首次 200，釋小華席；保存 resignation、小明原席勝；重送 200、原收據且 room=null。
- **必須不變**：棋步、局 ID、先手和小明最後在線時間；終局分支保存原裁定。
- **預期 Red**：小華已釋席卻沒有應有結果，或原結果在重送後改變。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom

#### B07-C58 仍合資格的暫離玩家離房應認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止合資格離開錯寫或覆蓋裁定。
- **前置條件**：期限一手盤，小華 t0、小明 t0+3，現在 t0+5，原人為小明、小華。
- **輸入**：小華以原 Bearer 送 {"operationId":"op1"}；首讀後重送相同請求。
- **觀測通道**：HTTP 狀態、收據；兩次皆首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：首次 200，釋小華席；保存 resignation、小明原席勝；重送 200、原收據且 room=null。
- **必須不變**：棋步、局 ID、先手和小明最後在線時間；終局分支保存原裁定。
- **預期 Red**：小華已釋席卻沒有應有結果，或原結果在重送後改變。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom

#### B07-C60 合資格在線者離房時判對手勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止合資格離開錯寫或覆蓋裁定。
- **前置條件**：期限一手盤，小明 t0、小華 t0+3，現在 t0+5，原人為小明、小華。
- **輸入**：小華以原 Bearer 送 {"operationId":"op1"}；首讀後重送相同請求。
- **觀測通道**：HTTP 狀態、收據；兩次皆首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：首次 200，釋小華席；保存 resignation、小明原席勝；重送 200、原收據且 room=null。
- **必須不變**：棋步、局 ID、先手和小明最後在線時間；終局分支保存原裁定。
- **預期 Red**：小華已釋席卻沒有應有結果，或原結果在重送後改變。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom

#### B07-C62 終局後離房保留原勝負

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止合資格離開錯寫或覆蓋裁定。
- **前置條件**：七手直連四（HTTP），時鐘仍 t0，原人為小明、小華。
- **輸入**：小華以原 Bearer 送 {"operationId":"op1"}；首讀後重送相同請求。
- **觀測通道**：HTTP 狀態、收據；兩次皆首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：首次 200，釋小華席；保存 connect_four、小明原席勝；重送 200、原收據且 room=null。
- **必須不變**：棋步、局 ID、先手和小明最後在線時間；終局分支保存原裁定。
- **預期 Red**：小華已釋席卻沒有應有結果，或原結果在重送後改變。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom

#### B08-C64 HTTP 在五秒門檻暫停合法輪次

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止當前在線玩家能在對手剛達五秒時落子。
- **前置條件**：期限一手盤，小明 t0、小華 t0+3，目前 t0+5，小華當前。
- **輸入**：小華原 Bearer 送 {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 狀態和 code；首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：409 GAME_PAUSED；savedGame 仍 in_progress 且無勝方。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：200 且讀到第 2 手。
- **需求依據**：FR-009、US2-2；OpenAPI playMove

#### B08-C65 HTTP 在五秒前仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止五秒門檻在最後一微秒提前阻止合法落子。
- **前置條件**：期限一手盤，小明 t0、小華 t0+3，目前 t0+4.999999，小華當前。
- **輸入**：小華原 Bearer 送 {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP room.game；首讀 OnlineRoomStore.moves(gameId)、OnlineRoomStore.members(roomId)
- **預期輸出**：200，已存 (2,2) 且欄 2 底列為小華色，下一手輪小明。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：回 409 GAME_PAUSED，仍只有 1 手。
- **需求依據**：FR-005、FR-009；OpenAPI playMove；DBML D3

#### B09-C67 HTTP 到期前原憑證回原局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止期限內重連另分座位或棋局。
- **前置條件**：期限一手盤，小明 t0、小華 t0+29，現在 t0+29.999999。
- **輸入**：小明原 Bearer 同步，無 body。
- **觀測通道**：200 快照、首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：同房、同小明 youMemberId、同 game.id、playing，moveCount=1 且輪小華；小明續期至目前時點。
- **必須不變**：棋步、席位、局 ID、小華最後在線。
- **預期 Red**：回傳新席或空盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3；OpenAPI syncRoom

#### B09-C68 持房碼的訪客不能接管離線原席

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync；POST /api/online/rooms/join
- **意圖**：防止房碼被當作回原席的憑證。
- **前置條件**：期限一手盤，小明 t0、小華 t0+3，現在 t0+5；小美只知道房碼與目標路徑，持自己的 Bearer。
- **輸入**：小美同步（無 body），另一獨立房用原房碼送 {"operationId":"op1","code":"目標房回應房碼","nickname":"小美"}。
- **觀測通道**：HTTP 狀態、code、回應資料；首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：同步為 403 ROOM_FORBIDDEN；加入拒絕，回應不含目標盤面或原席。
- **必須不變**：小明原席、原局與原已確認棋步。
- **預期 Red**：小美得到小明 youMemberId 或房內盤面。
- **需求依據**：FR-011、FR-016、US2-3；OpenAPI syncRoom／joinRoom

#### B09-C69 30 秒整到期後只可讀裁定

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步在兩席期限的指定次序下回傳錯誤狀態。
- **前置條件**：期限一手盤；小明 t0、小華 t0+29；目前 t0+30。
- **輸入**：小明同步一次、唯讀、再以原 Bearer 同步及唯讀，最後由小華同步；各次同步皆無 body。
- **觀測通道**：每次快照與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：小明兩次 200、canAct=false、finished、timeout、小華勝；小明時間仍 t0；小華讀到原裁定。
- **必須不變**：原棋步與原局；已到期來訪者不續期。
- **預期 Red**：小明可續期或第一次回傳 playing。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI syncRoom

#### B09-C70 第一席到期後等候可返回的對手

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步在兩席期限的指定次序下回傳錯誤狀態。
- **前置條件**：期限一手盤；小明 t0、小華 t0+10。
- **輸入**：t0+30 小明先同步並唯讀；t0+39 小華原 Bearer 返回；各次同步皆無 body。
- **觀測通道**：每次快照與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：先 200、paused、小明 canAct=false、in_progress；後 200、finished、timeout、小華勝，小華 lastSeenAt=t0+39。
- **必須不變**：原棋步與原局；已到期來訪者不續期。
- **預期 Red**：第一席到期即作廢，或對手回來後仍為 paused。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### B09-C71 兩席依各自期限到期後作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步在兩席期限的指定次序下回傳錯誤狀態。
- **前置條件**：期限一手盤；小明 t0、小華 t0+10。
- **輸入**：t0+30 小明同步並唯讀；不讓小華續期，至 t0+40 讓小華同步及重送；各次同步皆無 body。
- **觀測通道**：每次快照與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：先 200、paused、in_progress；後 200、finished、void、無勝方、canAct=false；重送同結果。
- **必須不變**：原棋步與原局；已到期來訪者不續期。
- **預期 Red**：在 t0+30 已 void，或第二席到期後仍 paused。
- **需求依據**：FR-010、FR-016、US2-4；OpenAPI syncRoom

#### B09-C72 尚可返回的原席同一次同步確認逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步在兩席期限的指定次序下回傳錯誤狀態。
- **前置條件**：期限一手盤；小明 t0、小華 t0+10；目前 t0+30。
- **輸入**：只讓小華用原 Bearer 同步一次；各次同步皆無 body。
- **觀測通道**：每次快照與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：同一回應 200、finished、timeout、小華勝；首讀已保存裁定且小華 lastSeenAt=t0+30。
- **必須不變**：原棋步與原局；已到期來訪者不續期。
- **預期 Red**：回應仍 paused，之後另一請求才看見 timeout。
- **需求依據**：FR-010、US2-4；OpenAPI syncRoom

#### B10-C73 重啟仍按原截止點判定可續局資格

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止服務重啟把原期限重新起算。
- **前置條件**：兩個獨立期限一手盤，小明 t0、小華 t0+29；各在 t0+29 關閉 HTTP 再於同庫、同 Clock 啟動，不換原憑證。
- **輸入**：小明分別於 t0+29.999999 秒、t0+30 秒送一次無 body 同步。
- **觀測通道**：重啟前後原局基線、每房快照與 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：前房 200、playing、原席可恢復且仍輪小華；整秒房 200、canAct=false、timeout、小華勝，小明時間原為 t0。
- **必須不變**：同房原席、棋局 ID、唯一棋步，整秒房小明不續期。
- **預期 Red**：整秒房在重啟後仍可操作，或期限內返回換了原盤。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004；OpenAPI syncRoom；research.md §3–4

#### B10-C74 重啟終局保留已確認棋步與勝方

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止服務重啟後以空盤取代已確認終局。
- **前置條件**：七手直連四（HTTP），同一庫關閉再重啟 HTTP；保留小華原 Bearer 和時鐘。
- **輸入**：小華原 Bearer 同步一次，無 body。
- **觀測通道**：快照及首讀 OnlineRoomStore.savedGame(roomId)
- **預期輸出**：200、finished、connect_four，小明原席勝，手數 7、欄序 1、2、1、2、1、2、1；下一手欄位為 null。
- **必須不變**：原棋局、原棋步、結果、勝方。
- **預期 Red**：重啟回到 in_progress 或丟失末手。
- **需求依據**：FR-011、FR-015；OpenAPI syncRoom

#### U2落子x-C89 小明的落子遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove

#### U2離開x-C94 小明的離開遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1"}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom

#### U2同步x-C99 小明的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，無 body，只送一次。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200、原席可讀且 canAct=false、保留原席身分。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom

#### U2落子o-C107 小華的落子遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，body {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：409 GAME_FINISHED。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove

#### U2離開o-C112 小華的離開遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，body {"operationId":"op1"}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200，釋出小華席並保留 timeout。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明原席及最後在線 t0。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom

#### U2同步o-C117 小華的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+29 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，無 body，只送一次。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200、同房新快照，status=finished；members 小華更新至 t0+30 秒。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明 ID、顏色、最後在線 t0；小華原席 ID 及顏色。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom

#### U2落子w-C125 小明的落子遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove

#### U2離開w-C131 小明的離開遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1"}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom

#### U2同步w-C137 小明的同步遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，無 body，只送一次。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200、canAct=false、status=paused。savedGame.result=in_progress，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom

#### U2落子a-C146 小華的落子遇重連截止點（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止截止點處理錯過 in_progress 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，body {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：409 GAME_PAUSED。savedGame.result=in_progress，winner=null。 room.status 的已存 paused 無公開唯讀證據。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀已有終局，或仍無資格的命令卻被接受。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove

#### U2離開a-C152 小華的離開遇重連截止點（resignation）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止截止點處理錯過 resignation 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，body {"operationId":"op1"}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200，離房成功，小華原席釋出。savedGame.result=resignation，winner=小明。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明原席及最後在線 t0。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小明 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom；FR-008

#### U2同步a-C158 小華的同步遇重連截止點（timeout）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止截止點處理錯過 timeout 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+10 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小華原 Bearer，無 body，只送一次。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200、同房新快照，status=finished；members 小華更新至 t0+30 秒。savedGame.result=timeout，winner=小華。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。小明 ID、顏色、最後在線 t0；小華原席 ID 及顏色。
- **預期 Red**：首讀仍為 in_progress，或勝方與 小華 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom

#### U2落子v-C167 小明的落子遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小華先手落第 1 欄，原輪次為小明；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove

#### U2離開v-C172 小明的離開遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，body {"operationId":"op1"}。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：403 RECONNECT_EXPIRED。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom

#### U2同步v-C177 小明的同步遇重連截止點（void）

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止截止點處理錯過 void 所需的命令結果或保存狀態。
- **前置條件**：期限一手盤。小明先手落第 1 欄，原輪次為小華；原結果 in_progress。小明最後在線 t0，小華 t0+0 秒，目前 t0+30 秒。啟動隔離 HTTP，目標回應後先唯讀；無其他客戶寫入，排程歸因限制見風險。
- **輸入**：小明原 Bearer，無 body，只送一次。
- **觀測通道**：目標回傳的狀態、code 或快照；緊接首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)。
- **預期輸出**：200、canAct=false、status=finished。savedGame.result=void，winner=null。
- **必須不變**：原棋局 ID、先手及唯一 (1,1) 棋步。兩席 ID、顏色、最後在線時間。
- **預期 Red**：首讀仍為 in_progress，或勝方與 null 不同。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom

#### U2r-C185 HTTP 到期重播仍回原成功收據

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止以逾期錯誤取代歷史已確認落子收據。
- **前置條件**：期限一手盤，小明是第 1 手原操作者，最後在線 t0，小華 t0+29，現在 t0+30 秒。
- **輸入**：小明用原 Bearer 和原 body {"operationId":"op1","gameId":"gameId","turnNumber":1,"columnNumber":1}重送，op1 指第一手原操作 ID。
- **觀測通道**：HTTP 回應、已存原收據、首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：仍 200 且原收據完全相同；當前快照及首讀結果 timeout、小華勝；棋步仍一筆。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：收到 403 RECONNECT_EXPIRED 取代歷史 200，或當前結果仍未裁定。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 playMove

#### U2n-C188 到期前暫離者送落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止落子命令把暫離的當前席標成已返回。
- **前置條件**：期限一手盤，小華最後在線 t0，小明 t0+29 秒；目前 t0+29.999999 秒，當前小華。
- **輸入**：小華原 Bearer 送 {"operationId":"op1","gameId":"gameId","turnNumber":2,"columnNumber":2}。
- **觀測通道**：HTTP 回應、首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：拒絕落子；savedGame 仍一手、in_progress，兩席未續期。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：收到 200 或小華 lastSeenAt 更新為目前時點。
- **需求依據**：FR-009、FR-010；OpenAPI playMove；DBML D3

#### U2n-C189 到期前一微秒仍能主動認輸

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止仍有期限的原席遭離開命令當成逾期。
- **前置條件**：期限一手盤，小華 t0、小明 t0+29，目前 t0+29.999999 秒。
- **輸入**：小華原 Bearer 送 {"operationId":"op1"}。
- **觀測通道**：HTTP 回應和首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：200，小華有效席釋出；savedGame 為 resignation、小明勝。
- **必須不變**：原已確認棋步、局 ID、先手及仍在座席位的最後在線時間。
- **預期 Red**：回 RECONNECT_EXPIRED，或保存資料仍有小華有效座。
- **需求依據**：FR-008、FR-010；OpenAPI leaveRoom；DBML D3

#### U2n-C190 兩個逾期原席讀取既定終局

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止過期同步重寫已確認的裁定。
- **前置條件**：兩個獨立期限一手盤。第一房依 C69 先確認 timeout、小華勝，讓 C69 的最後一次小華同步在 t0+30 秒完成，再停止兩席同步至 t0+60 秒；第二房依 C71 確認 void、無勝方。兩房皆以 members 驗證兩席最後在線已滿 30 秒。
- **輸入**：小明與小華各以原 Bearer 同步一次（無 body），每次後唯讀。
- **觀測通道**：各回應及 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：皆 200、canAct=false。timeout 房一直小華勝，void 房一直無勝方；兩房各保持既定裁定。
- **必須不變**：已裁定結果、勝方、兩席最後在線與原棋步。
- **預期 Red**：timeout 被改為 void，或既定 void 出現勝方。
- **需求依據**：FR-010、FR-016；OpenAPI syncRoom

#### R02-C194 落子與離房競爭只確認一個裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves；B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止兩個競爭寫入各自更改已裁定的終局。
- **前置條件**：雙席空盤（HTTP），t0；由小明先手下 1、2、1、2、1、2，共六手，輪小明。三個獨立房重建。
- **輸入**：小明原 Bearer 送 {"operationId":"op1","gameId":"gameId","turnNumber":7,"columnNumber":1}，小華原 Bearer 送 {"operationId":"op2"} 離房。依次做重疊、先完成落子再離、先完成離再落三組。後兩組在第二請求前唯讀保存。
- **觀測通道**：各 HTTP 回應與第一、第二操作完成後的 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：落子先為 connect_four／7 手、離開先為 resignation／6 手；兩者勝方均為小明。重疊組只接受上述兩個完整組合之一；終局結果確定後不覆蓋。
- **必須不變**：先前六手與小明原席；第一個已確定終局在第二操作後保持。
- **預期 Red**：讀到 resignation 卻有第 7 手，或第一回應後的 connect_four 被改判。
- **需求依據**：FR-006、FR-008、FR-016；OpenAPI playMove／leaveRoom；DBML D1–D2

#### R02-C195 兩人重疊離房只認輸一次

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止後生效的離房反轉先裁定的勝方。
- **前置條件**：一手盤（HTTP），兩席都在線，局未終。
- **輸入**：兩席各持原 Bearer 重疊送小明 {"operationId":"op1"}、小華 {"operationId":"op2"}。
- **觀測通道**：兩份 HTTP 反映的收據／快照與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：結果為 resignation，勝方恰一原席且為首個生效的離開者的對手。若公開回應能識別哪個操作首次產生裁定，按該操作者斷言；無可辨歸因時，比對兩個可能勝方之一、唯一保存結果及任何可讀裁定彼此一致。
- **必須不變**：原棋步、局 ID 與先手。
- **預期 Red**：共同已確認的兩份裁定指向不同勝方。
- **需求依據**：FR-008、FR-016；OpenAPI leaveRoom；DBML D2

#### Acceptance Journey

#### J02-C75 原頁重整續局與兩種逾時結果

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／雙頁棋盤、等待重連與原頁重整。
- **意圖**：防止斷線後丟失原席或原盤，以及到期後仍開放落子。
- **前置條件**：雙頁原房三個獨立分支，小明先手先下第 1 欄，輪小華。以兩個原瀏覽器情境及可控業務時鐘，分支間重建資料。
- **輸入**：
  1. 三房均在 t0 隔離小明頁，小華前景在線，推進到 t0+5 秒。
  2. 續局房在 t0+29 秒讓小明原頁恢復網路並重整，小華保持在線。
  3. 單方逾時房讓小華在 t0+29 秒維持在線，小明至 t0+30 秒才恢復網路並重整。
  4. 雙方逾時房讓小華最後在 t0+10 秒同步，隨後隔離；t0+30 秒先讓到期的小明原頁恢復連線並重整以讀取等待；小華保持隔離至 t0+40 秒，再讓兩個原頁讀結果。
- **觀測通道**：兩頁暱稱與座位、盤面、手數、回合、等待／恢復／結果文字、欄按鈕。
- **預期輸出**：
  1. 各房小華頁顯示「等待重連」，一手保留，所有欄停用。
  2. 小明回原房原座，兩頁第一手位置、手數和回合相同，小華重新可選有空位的欄，小明等待對手落子。
  3. 兩頁顯示小華勝及小明重連逾時，仍一手並鎖盤。過期小明沒有可用欄位。
  4. 第一席到期而小華未返回時維持等待；兩席到期後原頁顯示「對局作廢。雙方重連均已逾時」，原盤鎖定。
- **必須不變**：原房、原座、原局及已確認的一手。讀終局不更改勝方。
- **預期 Red**：原頁重整變成空盤，或單方逾時後仍顯示小明可落子。
- **需求依據**：US2 Independent Test、US2-2、US2-3、US2-4、FR-009、FR-010、FR-011、FR-015、SC-004；UI O3、§4、§5；research §2–4。

#### 前端 TDD Slice

#### F04-C76 確認離房後對手看到獲勝與鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」及對局結果
- **意圖**：防止確認離房後仍讓對手繼續行棋。
- **前置條件**：雙頁原房，一手盤，兩個原頁在線、輪小華。
- **輸入**：小明點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：小華頁終局提示、盤面和欄位可用性。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全部欄位停用。
- **必須不變**：小華原席及已確認的第 1 欄底格。
- **預期 Red**：仍顯示「輪到你了」且欄位可用。
- **需求依據**：FR-008、US2-1；UI O3、§4

### US3 在同一房間交換訊息

#### Seams

| 介面 | 公開邊界 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| B4、D4 | POST 和 GET /api/online/rooms/{roomId}/messages，重啟前後沿用原 Bearer | 房內授權、字數、原文、排序、重送與跨重啟保存 | 目前無 B4 等價的獨立 Store 寫入或讀取方法；HTTP 背景可能先裁定 |
| D2、D3 | OnlineRoomStore.savedGame、members | 已提交的棋步、勝方、最後在線時間 | 房間持久化 paused；誰寫入逾時結果 |
| F3、F4 | 「正在恢復原座位…」、聊天輸入、傳送、原頁重整、訊息清單 | 房內外畫面隔離、原文字節點、順序、草稿與提示 | 資料庫序號配置及背景裁定的歸因 |

B4 的期限操作只有 HTTP 合約。GET 只讀訊息，不能執行送出。Store.assessRooms 和 POST sync 皆可先寫裁定，後者還可能續期；這些入口不能取代送訊息或作為首讀。直接以 savedGame、members 及 GET 讀取已保存資料。參見 [selected.md](selected.md) D07、B20、U3x／o／w／a／v 及 research §3–4。

#### 資料庫 TDD Slice

#### D07-C77 房內訊息順序和內容跨重啟保存

- **類型**：TDD Slice
- **介面／seam**：D4、B4／POST 或 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重啟後已確認的訊息遺失或重排。
- **前置條件**：一手盤（HTTP），雙席固定 t0，訊息空。
- **輸入**：小明 {"operationId":"op1","messageText":"先來"}，小華 {"operationId":"op2","messageText":"換你"}；小明用原請求重送 op1，讀取後以同庫重啟 HTTP，兩席用原 Bearer 再 GET。
- **觀測通道**：傳送回應、原收據、重啟前後 GET /api/online/rooms/{roomId}/messages；OnlineRoomStore.savedGame(roomId)
- **預期輸出**：傳送成功，重播原收據。兩席在重啟前後皆恰兩筆，序號 1 小明「先來」、序號 2 小華「換你」，發訊者各自原 ID。
- **必須不變**：原局棋步、先手、回合；重播、重啟前後原訊息逐筆相同。
- **預期 Red**：重啟後第一則消失、順序反轉，或 op1 多一筆。
- **需求依據**：FR-012、FR-015、FR-016、SC-004；OpenAPI sendMessage／listMessages；DBML D4

#### 後端 TDD Slice

#### B20-C78 同房兩位原席讀到逐字相同的訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST 或 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止傳送時改寫標記字元或擾動棋局。
- **前置條件**：一手盤（HTTP），小明先手、小華輪到下一手，訊息空。
- **輸入**：小明 {"operationId":"op1","messageText":"<b>將軍</b>"}、小華 {"operationId":"op2","messageText":"換你"}，完成後兩人分別 GET。
- **觀測通道**：送出回應及兩席 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages
- **預期輸出**：送出皆 200；GET 200，清單為 (1,小明,<b>將軍</b>)、(2,小華,換你)，senderMemberId 皆為原席。
- **必須不變**：原棋局、棋步、輪換與兩席最後在線。
- **預期 Red**：對方收到「將軍」而遺失標記字元，或棋局被聊天改動。
- **需求依據**：FR-012、FR-014、US3-1、US3-3；OpenAPI sendMessage／listMessages

#### B20-C79 房外身分不能取得或新增訊息

- **類型**：TDD Slice
- **介面／seam**：B4／POST 或 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止只有房碼的訪客能取得訊息權限。
- **前置條件**：一手盤與首則訊息；小美持目標房碼及自己 Bearer。
- **輸入**：小美 GET，另一獨立房以小美送 {"operationId":"op1","messageText":"你好"}。
- **觀測通道**：小美 HTTP 狀態、code、內容；原席用 GET /api/online/rooms/{roomId}/messages 首讀。
- **預期輸出**：兩者 403 ROOM_FORBIDDEN；錯誤回應無房內訊息或會員內容，原席仍恰見一條。
- **必須不變**：首則發送者、文字、序號及清單長度。
- **預期 Red**：小美讀到首則或成員清單多了「你好」。
- **需求依據**：FR-013、FR-016、US3-2、SC-005；OpenAPI sendMessage／listMessages

#### B21a-C80 純空白遭拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止兩個 U+0020被套用錯誤的文字長度限制。
- **前置條件**：一手盤與首則訊息，兩位原席在線；以小華原 Bearer 送出。
- **輸入**：{"operationId":"op1","messageText":"  "}。
- **觀測通道**：HTTP 狀態、code／收據；首讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：400 MESSAGE_BLANK，沒有新增訊息。
- **必須不變**：原首則仍為序號 1、小明、原樣「先來」。
- **預期 Red**：收到 200 且清單出現純空白。
- **需求依據**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage

#### B21b-C81 一碼位訊息可確認

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止一個「好」被套用錯誤的文字長度限制。
- **前置條件**：一手盤與首則訊息，兩位原席在線；以小華原 Bearer 送出。
- **輸入**：{"operationId":"op1","messageText":"好"}。
- **觀測通道**：HTTP 狀態、code／收據；首讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200，第二則是小華「好」、序號 2。
- **必須不變**：原首則仍為序號 1、小明、原樣「先來」。
- **預期 Red**：合法單一碼位被拒。
- **需求依據**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage

#### B21b-C82 上限內的補充平面字元按碼位計算

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止99 個 😀被套用錯誤的文字長度限制。
- **前置條件**：一手盤與首則訊息，兩位原席在線；以小華原 Bearer 送出。
- **輸入**：{"operationId":"op1","messageText":"😀重複99次"}（以 99 個 U+1F600 組成實際值）。
- **觀測通道**：HTTP 狀態、code／收據；首讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200，第二則恰含 99 個 U+1F600、序號 2。
- **必須不變**：原首則仍為序號 1、小明、原樣「先來」。
- **預期 Red**：回 MESSAGE_TOO_LONG 或保留的文字被截短。
- **需求依據**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage

#### B21b-C83 剛好一百個 Unicode 碼位可確認

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止100 個 😀被套用錯誤的文字長度限制。
- **前置條件**：一手盤與首則訊息，兩位原席在線；以小華原 Bearer 送出。
- **輸入**：{"operationId":"op1","messageText":"😀重複100次"}（以 100 個 U+1F600 組成實際值）。
- **觀測通道**：HTTP 狀態、code／收據；首讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200，第二則恰含 100 個 U+1F600、序號 2。
- **必須不變**：原首則仍為序號 1、小明、原樣「先來」。
- **預期 Red**：100 碼位被拒或只保存少於 100 碼位。
- **需求依據**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage

#### B21c-C84 超過一百碼位拒絕保存

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止101 個「好」被套用錯誤的文字長度限制。
- **前置條件**：一手盤與首則訊息，兩位原席在線；以小華原 Bearer 送出。
- **輸入**：{"operationId":"op1","messageText":"好重複101次"}（以 101 個 U+597D 組成實際值）。
- **觀測通道**：HTTP 狀態、code／收據；首讀 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：400 MESSAGE_TOO_LONG，沒有新增訊息。
- **必須不變**：原首則仍為序號 1、小明、原樣「先來」。
- **預期 Red**：收到 200 或首讀出現被截為 100 字的新訊息。
- **需求依據**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage

#### B20-C85 聊天並行寫入有唯一且可重播的序號

- **類型**：TDD Slice
- **介面／seam**：B4／POST 或 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止重送占用新序號，破壞同房排序。
- **前置條件**：一手盤（HTTP），固定 t0，原訊息空。
- **輸入**：並行小明 {"operationId":"op1","messageText":"先來"}、小華 {"operationId":"op2","messageText":"換你"}、小明原樣重送 op1；兩人讀清單後小明再送 {"operationId":"op3","messageText":"先來"}。
- **觀測通道**：所有 HTTP 收據、兩位原席 GET /api/online/rooms/{roomId}/messages；OnlineRoomStore.savedGame(roomId)
- **預期輸出**：前三個回應均成功，op1 兩收據相同；兩個不同訊息恰分配序號 1、2，兩席相同升冪順序。op3 成為序號 3，由小明發送相同原文。
- **必須不變**：追加 op3 前兩個序號、原文與發送者在之後保持；原棋步不受影響。
- **預期 Red**：op1 返回兩個不同序號，或 op3 被當成同一操作。
- **需求依據**：FR-012、FR-016；OpenAPI sendMessage／listMessages；DBML D4

#### B20-C86 有會籍的等待房及終局皆可聊天

- **類型**：TDD Slice
- **介面／seam**：B4／POST 或 GET /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天依棋局階段誤拒有權原席。
- **前置條件**：小明小華等候房及七手直連四兩個獨立房（HTTP），固定 t0，訊息空。
- **輸入**：各房小明用各房原 Bearer 送 {"operationId":"op1","messageText":"你好"}；小華使用該房原 Bearer GET。
- **觀測通道**：各房傳送回應、GET、OnlineRoomStore.savedGame(roomId)
- **預期輸出**：兩房 POST、GET 均 200，清單各恰一則小明「你好」。
- **必須不變**：等候房仍無棋局；終局原棋步、connect_four 和小明勝不變。
- **預期 Red**：等候或終局回應拒絕，或聊天覆蓋原終局。
- **需求依據**：FR-012、FR-015；spec Assumptions；OpenAPI sendMessage／listMessages

#### U3訊息x-C104 小明於期限交界傳送訊息（timeout）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息的原席資格或截止點效果被判錯。
- **前置條件**：一手盤與首則訊息；小明最後在線 t0、小華 t0+29 秒。現在 t0+30 秒；沒有其他客戶寫入，背景排程限制見風險。
- **輸入**：小明以原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 狀態及 code／收據，目標回應後立即首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages；清單由仍有會籍的原席讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，清單仍恰一則、同原收據的訊息。savedGame.result=timeout，winner=小華。
- **必須不變**：兩席最後在線與原棋步、原局及首則訊息。
- **預期 Red**：收到 200 或 GET 多一則。裁定首讀若不同於預期亦失敗。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；FR-012、FR-013

#### U3訊息o-C122 小華於期限交界傳送訊息（timeout）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息的原席資格或截止點效果被判錯。
- **前置條件**：一手盤與首則訊息；小明最後在線 t0、小華 t0+29 秒。現在 t0+30 秒；沒有其他客戶寫入，背景排程限制見風險。
- **輸入**：小華以原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 狀態及 code／收據，目標回應後立即首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages；清單由仍有會籍的原席讀取。
- **預期輸出**：200，僅增加序號 2，由小華原席發出「換你」。savedGame.result=timeout，winner=小華。
- **必須不變**：兩席最後在線與原棋步、原局及首則訊息。
- **預期 Red**：收到逾期拒絕，或小華 lastSeenAt 被更新。；裁定首讀若不同於預期亦失敗。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；FR-012、FR-013

#### U3訊息w-C142 小明於期限交界傳送訊息（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息的原席資格或截止點效果被判錯。
- **前置條件**：一手盤與首則訊息；小明最後在線 t0、小華 t0+10 秒。現在 t0+30 秒；沒有其他客戶寫入，背景排程限制見風險。
- **輸入**：小明以原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 狀態及 code／收據，目標回應後立即首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages；清單由仍有會籍的原席讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，清單仍恰一則、同原收據的訊息。savedGame.result=in_progress，winner=null。 此條件應維持等待；savedGame 只能查未裁定。
- **必須不變**：兩席最後在線與原棋步、原局及首則訊息。
- **預期 Red**：收到 200 或 GET 多一則。；裁定首讀若不同於預期亦失敗。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；FR-012、FR-013

#### U3訊息a-C163 小華於期限交界傳送訊息（in_progress）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息的原席資格或截止點效果被判錯。
- **前置條件**：一手盤與首則訊息；小明最後在線 t0、小華 t0+10 秒。現在 t0+30 秒；沒有其他客戶寫入，背景排程限制見風險。
- **輸入**：小華以原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 狀態及 code／收據，目標回應後立即首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages；清單由仍有會籍的原席讀取。
- **預期輸出**：200，僅增加序號 2，由小華原席發出「換你」。savedGame.result=in_progress，winner=null。 此條件應維持等待；savedGame 只能查未裁定。
- **必須不變**：兩席最後在線與原棋步、原局及首則訊息。
- **預期 Red**：收到逾期拒絕，或小華 lastSeenAt 被更新。；裁定首讀若不同於預期亦失敗。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；FR-012、FR-013

#### U3訊息v-C182 小明於期限交界傳送訊息（void）

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息的原席資格或截止點效果被判錯。
- **前置條件**：一手盤與首則訊息；小明最後在線 t0、小華 t0+0 秒。現在 t0+30 秒；沒有其他客戶寫入，背景排程限制見風險。
- **輸入**：小明以原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 狀態及 code／收據，目標回應後立即首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages；清單由仍有會籍的原席讀取。
- **預期輸出**：403 RECONNECT_EXPIRED，清單仍恰一則、同原收據的訊息。savedGame.result=void，winner=null。
- **必須不變**：兩席最後在線與原棋步、原局及首則訊息。
- **預期 Red**：收到 200 或 GET 多一則。；裁定首讀若不同於預期亦失敗。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage；FR-012、FR-013

#### U3r-C187 到期重送不取代聊天原收據

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止到期處理覆蓋先前已成功的聊天收據。
- **前置條件**：一手盤與首則訊息，小明原操作是 op1，最後在線 t0，小華 t0+29 秒；現在 t0+30 秒。
- **輸入**：小明以原 Bearer 重送 {"operationId":"op1","messageText":"先來"}。
- **觀測通道**：HTTP 收據與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200，回原 op1 收據、清單仍恰一項；當前 savedGame 為 timeout、小華勝。
- **必須不變**：兩席最後在線、原棋步與原首則。
- **預期 Red**：回 403 取代原成功，或清單新增第二筆。
- **需求依據**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 sendMessage

#### U3n-C191 到期前暫離者聊天不重新計時

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天被當作同步而更新在線期限。
- **前置條件**：一手盤與首則訊息，保持原手數；小華最後在線 t0，小明 t0+29 秒；現在 t0+29.999999 秒。
- **輸入**：小華原 Bearer 送 {"operationId":"op2","messageText":"換你"}。
- **觀測通道**：HTTP 收據與首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)、GET /api/online/rooms/{roomId}/messages
- **預期輸出**：200，清單新增序號 2、小華、原文「換你」；兩席 lastSeenAt 保持原值。
- **必須不變**：已確認棋步、回合、結果、副作用前的時間與首則。
- **預期 Red**：新訊息出現，但小華 lastSeenAt 等於送出時點。
- **需求依據**：FR-010、FR-012；OpenAPI sendMessage；DBML D3–D4

#### U3n-C192 聊天 GET 不更新在線或替對局裁定

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止讀取訊息變成會續期或裁定的寫入。
- **前置條件**：一手盤與首則訊息。小明最後在線 t0，小華 t0+29 秒；目前 t0+30，讀取者小華有會籍。先以 Store 確認若仍是未處理的 in_progress 基線，才進入可辨識裁定副作用的比較；若已由排程處理，保留 GET 和不續期觀測並記錄歸因不可判。
- **輸入**：只送小華原 Bearer GET，沒有 body，不先執行 sync 或其他命令。
- **觀測通道**：GET 回應及首讀 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)
- **預期輸出**：200，只取得原「先來」。兩席 lastSeenAt 不變。若隔離可證明應有的未處理前提且期間無其他寫入者，已存結果應仍 in_progress。
- **必須不變**：原棋步、房內清單與兩席最後在線時間；隔離可成立時亦比較原已存結果。
- **預期 Red**：小華讀訊息後 lastSeenAt 更新為 t0+30；若無他寫入，讀完才出現 timeout。
- **需求依據**：FR-010、FR-012；OpenAPI listMessages；DBML D3–D4

#### Acceptance Journey

#### J03-C87 同房聊天、原頁重整與房外隔離

- **類型**：Acceptance Journey
- **介面／seam**：F3、F4、F2／聊天清單、傳送、原頁重整及棋盤。
- **意圖**：防止房內聊天重整後失序或向房外訪客顯示。
- **前置條件**：雙頁原房，已下一手，輪小華，聊天空。小美第三個獨立瀏覽器情境只持房碼。
- **輸入**：
  1. 小明在聊天輸入 `<b>將軍</b>`，按「傳送」。
  2. 小華看到首則後輸入「換你」，按「傳送」。
  3. 小華在期限內重整原頁，等待原座位恢復，兩頁都看聊天。
  4. 小美以自己的分頁身分及房碼走 UI 規劃的房外讀寫路徑，嘗試查看及傳「你好」。
- **觀測通道**：三頁訊息清單、暱稱、純文字節點、權限提示。兩個原頁的座位、盤面、手數與輪到的人。
- **預期輸出**：
  1. 兩個原頁恰一條，小明的原字串完整顯示，聊天項沒有由該文字產生的 b 元素。
  2. 兩頁第 1 條仍是小明原字串，第 2 條為小華「換你」。
  3. 小華回原座且兩頁仍見相同兩條、同序同暱稱，原棋步和回合保持。
  4. 小美見「僅房內玩家可讀取或傳送訊息」，顯示零條該房訊息。兩個原頁無新增「你好」。
- **必須不變**：原局的第 1 手、第 1 欄底格、手數與小華回合；重整前後聊天逐項相同。
- **預期 Red**：小華重整後第二條不見，或小美可看見任何原訊息。
- **需求依據**：US3 Independent Test、US3-1、US3-2、US3-3、FR-011、FR-012、FR-013、FR-014、FR-015、SC-004、SC-005；UI O3–O4、§4–5。

#### 前端 TDD Slice

#### F05-C88 無效聊天草稿有提示且仍可修正

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入、傳送、錯誤提示
- **意圖**：防止聊天輸入錯誤時清掉使用者的草稿。
- **前置條件**：雙頁原房，其中一席已透過聊天送「先來」，兩頁可見，另一原席填草稿。
- **輸入**：獨立重跑，填兩個空格或重複 101 個「好」，按「傳送」。
- **觀測通道**：聊天輸入值、錯誤文字及清單。
- **預期輸出**：依輸入分別顯示「請輸入訊息」及「訊息最多 100 字」。
- **必須不變**：兩個原始草稿各保留，原清單都仍只有原本的「先來」。
- **預期 Red**：畫面顯示提示，但輸入框被清空或原清單變更。
- **需求依據**：FR-013、US3-2；UI §5

## NFR 涵蓋

| 需求 | 案例 | 觀測與門檻 |
| --- | --- | --- |
| NFR-001 | J01-C40/C41 第 4 步 | 本機兩個前景頁的第 1 手成功回應至對手頁同時顯示該棋步與新回合，單調時間差 ≤ 2 秒。SC-002 用同一斷言。 |

## 需求涵蓋

表中以 C 編號指向案例標題的唯一原選案對應。J01 同時包含 C40、C41。

| 需求 | 案例與斷言 |
| --- | --- |
| FR-001 | C01、C05、J01 以暱稱建房及用系統房碼加入同房 |
| FR-002 | C02、C06、C07、C09、C46 有效席位上限、滿房或無效房碼 |
| FR-003 | C10、C12、C13、J01 雙席準備只開一空局，兩頁同先手 |
| FR-004 | C18、C42、C43、J01 同盤同手數、合法方輸入、舊狀態保護 |
| FR-005 | C16、C18–C27（入選列）、C43、C65 合法重力、輪次與非法輸入不改棋步 |
| FR-006 | C28、C30、C32、C34、C36、C38、C194、J01 各向連四、末手優先、和局與鎖盤 |
| FR-007 | C14、C15、C46 釋位、清準備、補位與房碼失效 |
| FR-008 | C56、C58、C60、C62、C76、C152、C153、C189、C194、C195 認輸、保存與只裁定一次 |
| FR-009 | C47、C49、C64、C65、C66、C188、J02 五秒邊界、暫停及鎖盤 |
| FR-010 | C47–C53、C56、C58、C60、C62、C67、C69–C73、所有入選期限矩陣案例 C89–C182、C185–C192、J02、J03 期限前後、不同角色、等待與裁定、僅同步續期 |
| FR-011 | C48、C67、C68、C73、C74、J02、J03 原座返回與重啟 |
| FR-012 | C77、C78、C85、C86、C122、C163、C191、C192、J03 讀寫、暱稱、順序與盤面不變 |
| FR-013 | C79–C84、C104、C142、C182、C88、J03 會籍、提示和 Unicode 碼位邊界 |
| FR-014 | C78、J03 原樣保留與文字節點 |
| FR-015 | C01、C05、C10、C16、C50、C52、C67、C73、C74、C77、J02、J03 保存與讀回 |
| FR-016 | C02、C05、C07–C10、C12、C13、C15、C16、C27、C68、C79、C85、C185–C187、C194、C195 權限、收據、競爭與唯一裁定 |
| FR-017 | C44 模式入口及可知的基本操作 |
| FR-018 | C45 線上視覺樣式 |
| NFR-001 | J01 雙前景頁延遲門檻 |
| SC-001 | J01 同房開一局與完成七手直連四 |
| SC-002 | J01 第 1 手同步時間門檻 |
| SC-003 | C16、C27 同手並行與一次輪替 |
| SC-004 | C67、C73、C77、J02、J03 期限內原盤與訊息接續 |
| SC-005 | C79、J03 房外不揭露、房內可見 |

FR-017、FR-018 與 NFR-001／SC-001／SC-002 的直接使用者結果由瀏覽器組衡量，後端只提供基礎能力。SC-003 的同手併發與原收據需直接控制請求，瀏覽器組驗確認期間停用。快速時鐘、跨重啟及保存首讀由後端組驗證，畫面組補足可見狀態。

| 驗收情境 | 案例 |
| --- | --- |
| US1-1 | C05、J01 |
| US1-2 | C06、C46 |
| US1-3 | C12、J01 |
| US1-4 | C18、C42、J01 |
| US1-5 | C19–C26 |
| US1-6 | C28、C30、C32、C34、C36、C38、J01 |
| US1-7 | C15 |
| US1-8 | C44、C45 |
| US2-1 | C56、C58、C60、C62、C76 |
| US2-2 | C64、J02 |
| US2-3 | C67、C68、C73、J02 |
| US2-4 | C69–C72、J02 |
| US3-1 | C78、J03 |
| US3-2 | C79–C84、C88、J03 |
| US3-3 | C78、J03 |
| FR-015 跨故事驗收 | C73、C74、C77、J03 |
| FR-016 跨故事驗收 | C05、C07、C13、C27、C56、C79、C85、C194、C195 |

## 風險與未涵蓋

| 限制 | 影響與待驗能力 |
| --- | --- |
| HTTP 與背景定時評估的先後 | online 參考排程在兩個 HTTP 操作間或目標請求之前便可能呼叫寫入。固定業務時鐘可構造邊界，無法獨立歸因該次 HTTP 裁定。U2 各組以 Store 同角色、同資料、同時點和唯讀首讀保護保存結果；HTTP 案保留實際授權、公開狀態與回傳。U3 期限矩陣及 C187、C192 沒有相同條件可隔離的公開聊天寫入／讀取服務替代。要驗證命令本身於回應前保存或 GET 沒有自行裁定，需公開排程隔離或可證明實際寫入者的時序訊號。來源為 OpenAPI 總則、research §3–4 與排程參考。 |
| 已存房間暫停 | C49、C51、C66 及等待分支的 savedGame 可見 in_progress，members 可讀時間；兩者均無已存 room.status。C47、C70、C71、C137／138 和 J02 可觀察回應或畫面的暫停，需公開唯讀房狀態才能證明指定交易已持久化 paused。 |
| R01 部分提交回滾 | DBML 與 plan B3 要求同一交易完成，或失敗全回滾。公開宣告未證實可穩定注入「棋步已試寫但裁定未提交」、「評估途中失敗」或「訊息序號已分配但收據未提交」的失敗點。保留 C16、C50、C52、C77 的成功後讀回、重送與不變式；未覆蓋 C193 的指定中斷與精確回滾。 |
| R02 競爭歸因 | C194 清楚分先後的組以回應完成和首讀作為第二請求前置。C194、C195 的重疊組只檢查可接受的單一結果；如無公開收據或獨立寫入時序，單靠最終狀態無法證明哪個重疊請求先提交。固定 t0 降低逾時裁定干擾；其他寫入者若可介入，須具備獨立控制或來源證據才可歸因。 |
| 參考宣告與待開發接線 | 資料層單獨遷移、各命令的拒絕型別、HTTP 時鐘採用、反向抽籤控制與晚到回應接線尚需落地。Store 直接案例只斷言公開拒絕或結果；錯誤碼由 HTTP 合約斷言。C75 與 C87 依實際畫面接線可用後執行，UI 規劃未指定房外聊天入口的具體控制名稱或選擇器。 |
| 合約只定可接受範圍的結果 | C27 對新操作識別重送舊棋步接受 STALE_TURN 或 WRONG_TURN，OpenAPI 列兩碼但未定二者檢查優先。C68 查同步的明定錯誤、加入拒絕且無洩露；加入錯誤競合優先序未明訂。HTTP 錯誤的繁中文案按合約語意比對，只有 UI 明定文字才逐字比較。 |
| 既有規則與負載 | C44 對同機與人機只驗可確認的入口與第一手流程；本目錄無電腦策略的產品判定依據。NFR-001 依本機無額外網路延遲的驗收環境，未推論遠端、高延遲或負載環境。 |
