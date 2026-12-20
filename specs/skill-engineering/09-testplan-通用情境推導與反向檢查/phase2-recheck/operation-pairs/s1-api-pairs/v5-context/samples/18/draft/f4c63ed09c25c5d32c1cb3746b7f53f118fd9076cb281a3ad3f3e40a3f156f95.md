# 四子棋線上雙人對戰測試規劃初稿

Phase 2 步驟 5。候選與來源見 [選案](selected.md)。斷言依 [規格](project/specs/001-connect-four-online/spec.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 及 [UI](project/specs/001-connect-four-online/ui/plan.md)。測試能力依 [研究](project/specs/001-connect-four-online/research.md) §2–4 和 [技術堆疊](project/specs/001-connect-four-online/techstack.md)。案例是待執行規劃。

## 測試範疇

驗證房間、座位與準備、棋步與終局、同步與離席、時間與重連、收據重播、訊息、持久化，以及既有模式的公開操作。對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單均在 spec 的產品範圍外。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §2–5 O1/O5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2–5 O2 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3–5 O3 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3–5 O4 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI rooms、join、ready | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI moves、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI sync、leave、DBML D3 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI messages、MessageList | US2、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages、OpenAPI messages | US2、US3 | 後端 |

## 測試組

| 組 | 執行層級與命令（research §4） |
| --- | --- |
| 後端 | JUnit 5、Spring Boot Test、Testcontainers MySQL 與 JaCoCo。 `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | Playwright Chromium 雙頁及獨立身分。 `npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房、席及合法行棋 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要合法原席和已確認棋步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 重用雙席、三種房態及恢復 |

## 環境

- **資料庫**：每案新建隔離 MySQL 8.4 `connect_four_test`，跑正式遷移。重啟組保留原庫與原憑證。Store 組只啟動資料庫，無 HTTP、排程與其他寫入者。
- **時間**：起點 t0 為 2026-12-13T00:00:00Z。無時間分支固定 t0，有時間分支依案例推進。設 A 最後確認於 t0。B 在線組於 +26s 同步，暫離組於 +20s 同步，雙逾期組兩人都維持 t0。觸發前記錄原盤、時間與席位。
- **身分與先手**：A 小明、B 小華、C 小美、D 小安用不同 Bearer。D.ready 固定每組指定先手。HTTP 以回應識別先手，需維持特定輪次的案例，用先手與後手對應 A/B 所需角色及時間；瀏覽器按可見回合決定操作人。
- **瀏覽器**：隔離埠 5194/8194，頁面 A/B/C 使用獨立身分。延遲案例精準控制回應交付次序。期限案例隔離指定頁同步。2 秒驗收用連線前景頁、同一單調時鐘及無額外延遲。
- **首讀**：目標命令後先讀 D.savedGame(r)、D.members(r)、D.moves(g) 各案適用結果。正式 HTTP 測試可觀察命令回應；不得先 sync 再取裁定歸因證據。B4 GET 只讀訊息。HTTP 內建排程控制未經查證。

## 測試案例與比對方式

「同／不變」逐欄等於操作前觀測。「恰」指列出的資料及數量完全相符，序號清單依升序。「無新增」比較操作前後的同一資料集合。「首手」「原輪」「勝方」都指同案房回應識別綁定的席位。所有回傳的 r、k、g、memberId 分別取實際房、房碼、棋局與席位識別。無明定文案時只驗可觀察效果。

S=OnlineRoomService、D=OnlineRoomStore、R=OnlineRoom。HTTP rooms 指 `/api/online/rooms`，建房 POST rooms、加入 POST rooms/join；其他 POST 為 rooms/{r}/操作，GET messages 例外。建房輸入 (操作鍵,暱稱)，加入 (鍵,房碼,暱稱)，落子 (鍵,g,手,欄)，聊天 (鍵,正文)，準備與離開僅鍵，sync/GET 無 body。鍵 a01/b01 等用固定 UUID `aaaaaaaa-0000-4000-8000-000000000001`（B/C/D 改第一組為 b/c/d 重複八次，最末 12 位為標籤尾碼）；各案隔離，同案新鍵依列值。D 以固定樣本房碼 ROOMA1、A/B/C/D 各自 UUID、憑證摘要、對應輸入的請求摘要與 t0 呼叫，時間分支以列示 Clock 或 Instant。

## US1 與朋友從建房玩到終局

### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D.createRoom/addMember/members | D1 | 原席保存與讀回 | HTTP 授權、重播 |
| D.ready/createGame/addMove/moves/savedGame | D1/D2 | 先手、棋局唯一性、棋步重建 | HTTP 及畫面 |
| POST rooms/join/ready，S.create/join/ready，D.registerRoom/joinRoom/ready | B1 | 准入、資格、重送 | 標籤與提示 |
| POST moves，S.play、D.play、R.play/snapshot | B2 | 行棋、決勝、收據 | R 不證明提交或授權 |
| POST leave/sync，S.leave/sync、D.leave/sync | B3 | 離席與復原 | 刷新可能另寫狀態 |
| 建房、加入、準備、回合與結果 | F1/F2 | 可操作性、舊回應、視覺 | 交易寫入順序 |

### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| Store 單席 | D.createRoom(r,ROOMA1,A.id,小明,A摘要,t0) | US1 D01 後 |
| Store 等候 | Store 單席，以 D.addMember(r,B.id,小華,YELLOW,B摘要,t0) 加 B | US1 D02 後 |
| Store 空局 | Store 等候，以 D.ready 依序以 a02/b02 準備，指定先手 | US1 D03 後 |
| HTTP 單席 | A POST rooms (a01,小明)，記 r/k/A.id | US1 B01 後 |
| HTTP 等候 | HTTP 單席，B join (b01,k,小華) | US1 B05 後 |
| HTTP 空局 | HTTP 等候，A ready a02、B ready b02，記 g/先手 | US1 B16 後 |
| HTTP 一手 | HTTP 空局，先手用 a19 或 b19 走 (g,1,1) | US1 B19 後 |
| HTTP 直四 | HTTP 空局，交替 1,2,1,2,1,2,1，各用新鍵 | US1 B26 後 |
| 雙頁棋局 | A 建房，小華依畫面房碼加入，依序按「準備」 | US1 J01 後 |

#### D01 建房保存原席

- **類型**：TDD Slice
- **介面／seam**：D1/D2／OnlineRoomStore
- **意圖**：防止「建房保存原席」所述行為失效。
- **前置條件**：資料庫與時間
- **輸入**：D.createRoom(r,ROOMA1,A.id,小明,A摘要,t0)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：members 恰一 A，小明、未準備、lastSeenAt=t0
- **必須不變**：無既有房資料
- **預期 Red**：members 空
- **需求依據**：FR-001、FR-015（選案 C01，F1、B1 create、S.create、D.registerRoom；D.createRoom 只驗持久化，members 首讀。FR-001/015）

#### D02 加入保存不同第二席

- **類型**：TDD Slice
- **介面／seam**：D1/D2／OnlineRoomStore
- **意圖**：防止「加入保存不同第二席」所述行為失效。
- **前置條件**：Store 單席
- **輸入**：D.addMember(r,B.id,小華,YELLOW,B摘要,t0)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：回 true，恰有 A、B 且席位不同
- **必須不變**：A 原席
- **預期 Red**：成功但只讀一席
- **需求依據**：FR-001、FR-002、FR-015（選案 C05，F1、B1 join、S.join、D.joinRoom；D.addMember 只證保存，members 首讀。FR-001）

#### D03 雙準備採指定先手

- **類型**：TDD Slice
- **介面／seam**：D1/D2／OnlineRoomStore
- **意圖**：防止「雙準備採指定先手」所述行為失效。
- **前置條件**：Store 等候，每組重建
- **輸入**：D.ready(r,A摘要,a02,摘要,t0,先手來源)，B 用 b02 再準備；分別指定 A、B
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：savedGame 一局、空盤、in_progress，先手等於所指定席
- **必須不變**：原兩席
- **預期 Red**：指定 B 卻讀到 A 先手
- **需求依據**：FR-003（選案 C16，F1、B1 ready、S.ready、D.ready；D.createGame 僅直接存取。FR-003）

#### D04 棋步可依手數順序讀回

- **類型**：TDD Slice
- **介面／seam**：D1/D2／OnlineRoomStore
- **意圖**：防止「棋步可依手數順序讀回」所述行為失效。
- **前置條件**：Store 空局
- **輸入**：D.addMove(g,1,1)、D.addMove(g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：moves 與 savedGame.moves 恰 (1,1),(2,2)
- **必須不變**：g 與先手
- **預期 Red**：返回倒序
- **需求依據**：FR-015（選案 C19，F2、B2 moves、S.play、D.play、R.play；D.addMove 只驗順序保存。FR-004/005）

#### D36 棋步和收據同步回滾

- **類型**：TDD Slice
- **介面／seam**：D1/D2／OnlineRoomStore
- **意圖**：防止「棋步和收據同步回滾」所述行為失效。
- **前置條件**：Store 空局，A 先手；待證實提交前中斷窗口
- **輸入**：在 D.play(r,A摘要,a03,摘要,g,1,1,t0) 提交前中斷；首讀後以原鍵重送
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：首讀無步；其後重送提交恰一 (1,1)，原鍵能重播同一結果
- **必須不變**：初讀 g、先手及空局
- **預期 Red**：首讀已有棋步，或重送回成功但仍無步
- **需求依據**：FR-015、FR-016（選案 C36，B2、S.play、D.play、moves/savedGame 首讀。D1/D2、FR-015/016）

#### B01 建房回原始有效席位

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「建房回原始有效席位」所述行為失效。
- **前置條件**：資料庫、時間與新憑證
- **輸入**：A 建房 (a01,小明)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：201，waiting，取得 r/k，members 恰 A，room.youMemberId=receipt.memberId，game=null
- **必須不變**：無既有房資料
- **預期 Red**：回應席位不同於保存原席
- **需求依據**：FR-001、FR-015、US1-1（選案 C01，F1、B1 create、S.create、D.registerRoom；D.createRoom 只驗持久化，members 首讀。FR-001/015）

#### B02 建房同鍵重播

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「建房同鍵重播」所述行為失效。
- **前置條件**：HTTP 單席，首個回應已提交但客戶端丟失
- **輸入**：重送 A (a01,小明)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：201，原房、原收據及原席
- **必須不變**：原房碼與 A 席
- **預期 Red**：產生新房碼
- **需求依據**：FR-016（選案 C02，B1 create、S.create、D.registerRoom。FR-016）

#### B03a 相同鍵不同暱稱衝突

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「相同鍵不同暱稱衝突」所述行為失效。
- **前置條件**：資料庫、新 A
- **輸入**：A 重疊建房 (a01,小明) 與 (a01,阿明)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：一個 201 與一個 409 OPERATION_CONFLICT，勝方會員一筆
- **必須不變**：無既有房資料
- **預期 Red**：兩次都 201
- **需求依據**：FR-016（選案 C03，B1 create/join、S.create/join、D.registerRoom/joinRoom；members 首讀。FR-016、D1）

#### B05 房碼定位不同第二席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「房碼定位不同第二席」所述行為失效。
- **前置條件**：HTTP 單席
- **輸入**：B join (b01,k,小華)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：201，r/k 相同，B 取得不同席
- **必須不變**：A 原席
- **預期 Red**：新房或沿用 A 席
- **需求依據**：FR-001、US1-1（選案 C05，F1、B1 join、S.join、D.joinRoom；D.addMember 只證保存，members 首讀。FR-001）

#### B03b 相同鍵跨動作衝突

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「相同鍵跨動作衝突」所述行為失效。
- **前置條件**：HTTP 單席、新 C
- **輸入**：C 重疊建房 (c03,小美) 與 join (c03,k,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：恰一個 201，另一個 409 OPERATION_CONFLICT
- **必須不變**：A 原席
- **預期 Red**：兩種動作都生效
- **需求依據**：FR-016（選案 C03，B1 create/join、S.create/join、D.registerRoom/joinRoom；members 首讀。FR-016、D1）

#### B03c 相同鍵跨目標衝突

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「相同鍵跨目標衝突」所述行為失效。
- **前置條件**：HTTP 單席；C 建另一房取 k2
- **輸入**：D 以 d03 重疊 join k、k2，暱稱小安
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：恰一個 201 與一個 409 OPERATION_CONFLICT，兩房合計只多一 D
- **必須不變**：A/C 原席
- **預期 Red**：D 同鍵在兩房各有一席
- **需求依據**：FR-016（選案 C03，B1 create/join、S.create/join、D.registerRoom/joinRoom；members 首讀。FR-016、D1）

#### B06 等候房滿拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「等候房滿拒絕」所述行為失效。
- **前置條件**：HTTP 等候
- **輸入**：C join (c06,k,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 ROOM_FULL
- **必須不變**：A/B 原席
- **預期 Red**：第三席被加入
- **需求依據**：FR-002、US1-2（選案 C06，F1、B1 join、S.join、D.joinRoom。FR-002）

#### B07 查無房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「查無房碼拒絕」所述行為失效。
- **前置條件**：HTTP 單席；預留資料庫未分配的同格式碼 NOEXIST
- **輸入**：C join (c07,NOEXIST,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：A 原房
- **預期 Red**：查無碼被接受
- **需求依據**：FR-002、US1-2（選案 C07，F1、B1 join、S.join、D.joinRoom。FR-002/007）

#### B08 只分配一個最後空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「只分配一個最後空席」所述行為失效。
- **前置條件**：HTTP 單席
- **輸入**：B join (b08,k,小華) 與 C join (c08,k,小美) 重疊
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：只一個 201，另一個 409 ROOM_FULL；members 恰 A 和勝方
- **必須不變**：A 原席
- **預期 Red**：兩個 201
- **需求依據**：FR-002、FR-016（選案 C08，B1 join、S.join、D.joinRoom；D.addMember 只驗唯一席，members 首讀。FR-002/016）

#### B09 加入同鍵重播原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「加入同鍵重播原席」所述行為失效。
- **前置條件**：HTTP 等候；B 首個 201 已提交但遺失
- **輸入**：B 再 join (b01,k,小華)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：201，原收據、原席
- **必須不變**：兩席不增
- **預期 Red**：B id 或座位不同
- **需求依據**：FR-016（選案 C09，B1 join、S.join、D.joinRoom。FR-016）

#### B10 新鍵不能重複加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「新鍵不能重複加入」所述行為失效。
- **前置條件**：HTTP 等候
- **輸入**：B join (b10,k,小華)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 ALREADY_JOINED
- **必須不變**：兩席不變
- **預期 Red**：再次加入成功
- **需求依據**：FR-016（選案 C10，B1 join、S.join、D.joinRoom。OpenAPI ALREADY_JOINED、FR-016）

#### B15 只記錄按準備的席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「只記錄按準備的席」所述行為失效。
- **前置條件**：HTTP 等候
- **輸入**：A ready a02
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，只有 A ready；waiting；無局
- **必須不變**：B.ready=false
- **預期 Red**：一位 ready 就開局
- **需求依據**：FR-003、US1-3（選案 C15，F1、B1 ready、S.ready、D.ready、members/savedGame 首讀。FR-003）

#### B16 第二席準備只開一局空盤

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「第二席準備只開一局空盤」所述行為失效。
- **前置條件**：HTTP 等候，A 已 ready a02
- **輸入**：B ready b02
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，playing，一局 42 空格、0 手、turnNumber=1，currentMemberId=firstMemberId 且是原席
- **必須不變**：兩原席
- **預期 Red**：回應先手非原席
- **需求依據**：FR-003、US1-3（選案 C16，F1、B1 ready、S.ready、D.ready；D.createGame 僅直接存取。FR-003）

#### B17a 同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「同時準備只開一局」所述行為失效。
- **前置條件**：HTTP 等候
- **輸入**：A ready a02、B ready b02 重疊
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：兩人準備，只一 g；各回應中非空 g 均等於首讀 g
- **必須不變**：兩原席
- **預期 Red**：兩個開局 id
- **需求依據**：FR-003、FR-016、US1-3（選案 C17，B1 ready、S.ready、D.ready、savedGame 首讀。FR-003/016）

#### B17b 重複準備不開新局

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「重複準備不開新局」所述行為失效。
- **前置條件**：HTTP 空局
- **輸入**：A ready a02 重送，再 ready a17
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：原鍵回原收據，新鍵不換 g
- **必須不變**：g、先手與空局
- **預期 Red**：g 變更
- **需求依據**：FR-003、FR-016（選案 C17，B1 ready、S.ready、D.ready、savedGame 首讀。FR-003/016）

#### B18 房外準備遭拒

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms、join、ready（按輸入）
- **意圖**：防止「房外準備遭拒」所述行為失效。
- **前置條件**：HTTP 等候
- **輸入**：C ready c18
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：雙席未準備
- **預期 Red**：C 能改 ready
- **需求依據**：FR-016（選案 C18，B1 ready、S.ready、D.ready。FR-016）

#### B12a 等候離席清準備

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、sync；B1／POST join
- **意圖**：防止「等候離席清準備」所述行為失效。
- **前置條件**：HTTP 等候，A ready a02
- **輸入**：B leave b12
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，members 恰 A 且 A.ready=false
- **必須不變**：A 原席
- **預期 Red**：A.ready 仍 true
- **需求依據**：FR-007、US1-7（選案 C12，F1、B3 leave、S.leave、D.leave；B1 join、members 首讀。FR-007）

#### B12b 等候離席釋出補位

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、sync；B1／POST join
- **意圖**：防止「等候離席釋出補位」所述行為失效。
- **前置條件**：HTTP 等候，B leave b12
- **輸入**：C join (c12,k,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：201，C 取得原房空席
- **必須不變**：A 原席及房碼
- **預期 Red**：回 ROOM_FULL
- **需求依據**：FR-007、US1-7（選案 C12，F1、B3 leave、S.leave、D.leave；B1 join、members 首讀。FR-007）

#### B13 空房舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、sync；B1／POST join
- **意圖**：防止「空房舊碼失效」所述行為失效。
- **前置條件**：HTTP 單席
- **輸入**：A leave a13，C join (c13,k,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND、members 空
- **必須不變**：無剩餘原席
- **預期 Red**：C 能用舊碼入房
- **需求依據**：FR-002、FR-007、US1-7（選案 C13，B3 leave、B1 join、S.leave/join、D.leave/joinRoom。FR-007）

#### B14a 離開原鍵重播且無房快照

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、sync；B1／POST join
- **意圖**：防止「離開原鍵重播且無房快照」所述行為失效。
- **前置條件**：HTTP 等候，B leave b12 已成功
- **輸入**：B leave b12
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，receipt 同首次，room=null
- **必須不變**：A 仍在、B 缺席
- **預期 Red**：回出可操作快照
- **需求依據**：FR-007、FR-016（選案 C14，B3 leave/sync、S.leave/sync、D.leave/sync。FR-007/016）

#### B14b 舊席身分不能讀回房間

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave、sync；B1／POST join
- **意圖**：防止「舊席身分不能讀回房間」所述行為失效。
- **前置條件**：HTTP 等候，B leave b12 已成功
- **輸入**：B sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：A 仍在、B 缺席
- **預期 Red**：B 讀到房快照
- **需求依據**：FR-007、FR-016（選案 C14，B3 leave/sync、S.leave/sync、D.leave/sync。FR-007/016）

#### B19 合法落子入最低空位

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「合法落子入最低空位」所述行為失效。
- **前置條件**：HTTP 空局；各組欄 3 已有 0、1、5 顆（輪流送同欄）
- **輸入**：現輪送 (a/b19,g,1/2/6,3)，按各組取對應手
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，rowNumber=1/2/6，moveCount 增 1 並換手
- **必須不變**：前綴棋步
- **預期 Red**：第六顆被拒或錯列
- **需求依據**：FR-004、FR-005、US1-4（選案 C19，F2、B2 moves、S.play、D.play、R.play；D.addMove 只驗順序保存。FR-004/005）

#### B20 同鍵同手只生效一次

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「同鍵同手只生效一次」所述行為失效。
- **前置條件**：HTTP 空局，各組重建
- **輸入**：先手同鍵 a/b20 重疊兩次 (g,1,1)；另組完成但丟回應才原樣重送
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：兩個 200、receipt 相同；恰一手、只換手一次
- **必須不變**：先手與 g
- **預期 Red**：兩個棋步或額外換手
- **需求依據**：FR-016、SC-003（選案 C20，B2 moves、S.play、D.play、moves 首讀。FR-016、SC-003）

#### B21 不同鍵同手不可各自寫入

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「不同鍵同手不可各自寫入」所述行為失效。
- **前置條件**：HTTP 空局
- **輸入**：先手同時以 a/b21、a/b31 分別送 (g,1,1)、(g,1,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：只一個 200，另一 409；恰存成功欄
- **必須不變**：g 與先手
- **預期 Red**：兩個成功
- **需求依據**：FR-005、FR-016（選案 C21，B2 moves、S.play、D.play、moves 首讀。FR-005/016）

#### B22 非原輪拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「非原輪拒絕」所述行為失效。
- **前置條件**：HTTP 空局
- **輸入**：後手送 (a/b22,g,1,1)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 WRONG_TURN
- **必須不變**：盤、0 手及結果
- **預期 Red**：後手落成第 1 手
- **需求依據**：FR-005、US1-5（選案 C22，F2、B2 moves、S.play、D.play、R.play。FR-005）

#### B23a 舊手拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「舊手拒絕」所述行為失效。
- **前置條件**：HTTP 一手
- **輸入**：現輪送 (a/b23,g,1,4)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 STALE_TURN
- **必須不變**：棋步、手數、結果
- **預期 Red**：增加一手
- **需求依據**：FR-005、US1-5（選案 C23，B2 moves、S.play、D.play；R.play 只驗手數。FR-005、OpenAPI）

#### B23b 舊局或其他局識別拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「舊局或其他局識別拒絕」所述行為失效。
- **前置條件**：HTTP 一手，另取獨立局 g2
- **輸入**：現輪送 (a/b23,g2,2,4)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 STALE_TURN
- **必須不變**：原局棋步、手數、結果
- **預期 Red**：原局被寫入
- **需求依據**：FR-005、US1-5（選案 C23，B2 moves、S.play、D.play；R.play 只驗手數。FR-005、OpenAPI）

#### B24 滿六顆才拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「滿六顆才拒絕」所述行為失效。
- **前置條件**：HTTP 空局，交替填欄 3 六顆
- **輸入**：現輪送 (a/b24,g,7,3)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：六手及結果
- **預期 Red**：第七顆擠入欄 3
- **需求依據**：FR-005、US1-5（選案 C24，F2、B2 moves、S.play、D.play、R.play。FR-005、UI §5）

#### B25 欄位越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「欄位越界拒絕」所述行為失效。
- **前置條件**：HTTP 空局，每組新房
- **輸入**：原輪送 (a/b25,g,1,0) 或 (a/b25,g,1,8)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：空盤手數結果
- **預期 Red**：接受欄 0 或 8
- **需求依據**：FR-005、US1-5（選案 C25，B2 moves、S.play、D.play、R.play、F2。FR-005）

#### B26 終局後新落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「終局後新落子拒絕」所述行為失效。
- **前置條件**：HTTP 空局，交替 1,2,1,2,1,2,1 至直四
- **輸入**：後手送 (a/b26,g,8,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：原七手、connect_four、原勝方
- **預期 Red**：有第八手
- **需求依據**：FR-005、FR-006、US1-5（選案 C26，B2 moves、S.play、D.play、R.play、F2。FR-005/006）

#### B27 房外行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「房外行棋拒絕」所述行為失效。
- **前置條件**：HTTP 空局
- **輸入**：C 送 (c27,g,1,1)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 ROOM_FORBIDDEN
- **必須不變**：空盤與棋局
- **預期 Red**：C 下成第一手
- **需求依據**：FR-016（選案 C27，B2 moves、S.play、D.play。FR-016）

#### B32h 水平連四

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves
- **意圖**：防止「水平連四」所述行為失效。
- **前置條件**：HTTP 空局，前綴欄 [1, 1, 2, 2, 3, 3] 由先手起輪流提交，每手新鍵
- **輸入**：現輪送新鍵 (g,7,4)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、7 手、connect_four、winnerMemberId=先手，下一手與行棋者 null，首讀同結果
- **必須不變**：前綴棋步
- **預期 Red**：回 in_progress 或保存出不同的終局
- **需求依據**：FR-006、US1-6（選案 C32，R.play/snapshot、B2、S.play、D.play、savedGame 首讀。FR-006）

#### B32a 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves
- **意圖**：防止「右上斜連四」所述行為失效。
- **前置條件**：HTTP 空局，前綴欄 [5, 3, 6, 6, 2, 6, 2, 7, 2, 5, 4, 4, 7, 2, 2, 5, 3, 4, 6, 5, 5, 6, 6, 5, 4, 2, 7, 7, 4, 4, 7, 1, 1, 1, 7, 1, 1, 1] 由先手起輪流提交，每手新鍵
- **輸入**：現輪送新鍵 (g,39,3)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、39 手、connect_four、winnerMemberId=先手，下一手與行棋者 null，首讀同結果
- **必須不變**：前綴棋步
- **預期 Red**：回 in_progress 或保存出不同的終局
- **需求依據**：FR-006、US1-6（選案 C32，R.play/snapshot、B2、S.play、D.play、savedGame 首讀。FR-006）

#### B32b 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves
- **意圖**：防止「右下斜連四」所述行為失效。
- **前置條件**：HTTP 空局，前綴欄 [5, 7, 3, 5, 1, 5, 6, 7, 2, 3, 1, 4, 4, 6, 2, 1, 4, 1, 5, 3, 1, 1, 3, 7, 7, 6, 6, 3, 6, 3, 5, 7, 6, 7, 5] 由先手起輪流提交，每手新鍵
- **輸入**：現輪送新鍵 (g,36,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、36 手、connect_four、winnerMemberId=後手，下一手與行棋者 null，首讀同結果
- **必須不變**：前綴棋步
- **預期 Red**：回 in_progress 或保存出不同的終局
- **需求依據**：FR-006、US1-6（選案 C32，R.play/snapshot、B2、S.play、D.play、savedGame 首讀。FR-006）

#### B33 滿盤無連四和局

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves
- **意圖**：防止「滿盤無連四和局」所述行為失效。
- **前置條件**：HTTP 空局，前綴欄 [2, 7, 7, 7, 4, 1, 5, 1, 5, 7, 4, 6, 1, 1, 7, 3, 5, 5, 5, 7, 5, 2, 3, 6, 1, 2, 1, 3, 6, 4, 3, 2, 3, 6, 2, 3, 6, 2, 4, 4, 6] 由先手起輪流提交，每手新鍵
- **輸入**：現輪送新鍵 (g,42,4)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、42 手、draw、winnerMemberId=null，下一手與行棋者 null，首讀同結果
- **必須不變**：前綴棋步
- **預期 Red**：回 in_progress 或保存出不同的終局
- **需求依據**：FR-006、US1-6（選案 C33，R.play/snapshot、B2、S.play、D.play。FR-006）

#### B34 第 42 手連四優先

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves
- **意圖**：防止「第 42 手連四優先」所述行為失效。
- **前置條件**：HTTP 空局，前綴欄 [1, 6, 1, 7, 4, 3, 4, 5, 2, 6, 1, 1, 7, 6, 4, 1, 7, 7, 5, 1, 6, 7, 3, 7, 3, 4, 6, 2, 5, 6, 3, 5, 5, 3, 3, 5, 4, 2, 2, 2, 2] 由先手起輪流提交，每手新鍵
- **輸入**：現輪送新鍵 (g,42,4)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、42 手、connect_four、winnerMemberId=後手，下一手與行棋者 null，首讀同結果
- **必須不變**：前綴棋步
- **預期 Red**：回 in_progress 或保存出不同的終局
- **需求依據**：FR-006、US1-6（選案 C34，R.play/snapshot、B2、S.play、D.play。FR-006）

#### B35a 連四先完成保留勝負

- **類型**：TDD Slice
- **介面／seam**：B2/B3／POST moves、leave
- **意圖**：防止「連四先完成保留勝負」所述行為失效。
- **前置條件**：HTTP 空局，先完成 1,2,1,2,1,2
- **輸入**：先手成功送 (a/b35,g,7,1)，其後對手 leave a/b36
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：保存七手 connect_four 且離席成功
- **必須不變**：原七手及勝方
- **預期 Red**：離席覆寫成 resignation
- **需求依據**：FR-006、FR-016（選案 C35，B2/B3、S.play/leave、D.play/leave、R.play/resign。FR-006/008/016）

#### B35b 離開先完成保留認輸

- **類型**：TDD Slice
- **介面／seam**：B2/B3／POST moves、leave
- **意圖**：防止「離開先完成保留認輸」所述行為失效。
- **前置條件**：HTTP 空局，先完成 1,2,1,2,1,2
- **輸入**：後手先 leave a/b36，先手再送 (a/b35,g,7,1)；另組兩請求重疊
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：先離組 409 GAME_FINISHED，六手、resignation、先手勝；重疊只容許六手認輸或七手連四，各對應單一終局
- **必須不變**：前六手
- **預期 Red**：明確先離仍增加第七手
- **需求依據**：FR-005、FR-008、FR-016（選案 C35，B2/B3、S.play/leave、D.play/leave、R.play/resign。FR-006/008/016）

#### J01 雙頁至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2、B1–B3
- **前置條件**：瀏覽器新 A/B
- **步驟**：
  1. A 選「線上雙人」，暱稱小明，按「建立房間」。
  2. B 以顯示的房碼、暱稱小華按「加入房間」。
  3. 兩頁依序按「準備」。
  4. 先手按欄 1，後手按欄 2，交替六手，每手等待確認。
  5. 先手按欄 1。
- **觀測通道**：各頁相應的原房、席位、手數、棋盤及畫面提示。
- **預期輸出**：
  1. A 看見房碼及「等待朋友加入」。
  2. 兩頁同房、各有原座。
  3. 雙頁空盤及一致先手，非當前者欄位停用。
  4. 每手最低可用列，雙頁手數與回合同步。
  5. 兩頁同見先手勝、七手及鎖盤。
- **必須不變**：入房後的房碼及兩席
- **需求依據**：FR-001、FR-003、FR-004、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6（C31）

#### F04a 空白暱稱提示

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「空白暱稱提示」所述行為失效。
- **前置條件**：新線上頁
- **輸入**：輸入兩空格，按「建立房間」
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「請輸入暱稱」
- **必須不變**：原頁留在表單
- **預期 Red**：無提示且進房
- **需求依據**：FR-001（選案 C04，F1、B1 create/join。UI §5、FR-001）

#### F04b 空房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「空房碼提示」所述行為失效。
- **前置條件**：新線上頁
- **輸入**：小華，房碼空白，按「加入房間」
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「請輸入房碼」
- **必須不變**：原表單
- **預期 Red**：錯誤放行
- **需求依據**：FR-001（選案 C04，F1、B1 create/join。UI §5、FR-001）

#### F06 房滿提示

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「房滿提示」所述行為失效。
- **前置條件**：HTTP 等候，C 新線上頁
- **輸入**：小美、k，按「加入房間」
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「房間已滿」
- **必須不變**：原兩席
- **預期 Red**：C 進房
- **需求依據**：FR-002、US1-2（選案 C06，F1、B1 join、S.join、D.joinRoom。FR-002）

#### F07 關閉房碼提示

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「關閉房碼提示」所述行為失效。
- **前置條件**：HTTP 單席已最後離開
- **輸入**：C 填小美與 k 並加入
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「找不到房間，或房碼已失效」
- **必須不變**：無既有 C 房
- **預期 Red**：C 進舊房
- **需求依據**：FR-002、FR-007（選案 C07，F1、B1 join、S.join、D.joinRoom。FR-002/007）

#### F28a 落子確認前保留原盤

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「落子確認前保留原盤」所述行為失效。
- **前置條件**：雙頁棋局
- **輸入**：先手按欄 1，暫扣該頁寫回應及 sync
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「確認落子中…」、0 手、欄停用，交付成功後才見一手
- **必須不變**：確認前空盤
- **預期 Red**：提交未確認即見新盤
- **需求依據**：FR-004、FR-016（選案 C28，F2、B2 moves、B3 sync、瀏覽器可控回應。FR-004、UI §3.4–5）

#### F28b 同房舊版本不得回退

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「同房舊版本不得回退」所述行為失效。
- **前置條件**：雙頁棋局，留住後手零手 sync 回應
- **輸入**：先手按欄 1；先交付後手新版，後交付舊版
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：後手仍見一手和「輪到你了」
- **必須不變**：新確認棋盤與回合
- **預期 Red**：回到零手
- **需求依據**：FR-004、US1-4（選案 C28，F2、B2 moves、B3 sync、瀏覽器可控回應。FR-004、UI §3.4–5）

#### F29 舊房回應不得覆蓋新房

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「舊房回應不得覆蓋新房」所述行為失效。
- **前置條件**：雙頁棋局，暫留 A 舊房 sync 回覆
- **輸入**：A 離開並確認認輸，重建房，放行舊回覆
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：新房碼及「等待朋友加入」
- **必須不變**：新房及新席位
- **預期 Red**：顯示舊房棋盤
- **需求依據**：FR-004（選案 C29，F1/F2、B3 sync。UI §3.4）

#### F30 前景雙頁同步時限

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「前景雙頁同步時限」所述行為失效。
- **前置條件**：雙頁棋局，兩頁前景，真服務，無人工延遲
- **輸入**：先手欄 1，記成功確認到後手頁同見一手與新回合
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：同一時鐘經時 ≤2000 ms；若對手先顯示則為 0 ms
- **必須不變**：兩原席與原房
- **預期 Red**：2000 ms 時仍是零手或舊回合
- **需求依據**：NFR-001、SC-002、US1-4（選案 C30，F2、B2/B3。NFR-001、SC-002）

#### F76 同機雙人保持輪替

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「同機雙人保持輪替」所述行為失效。
- **前置條件**：模式選單
- **輸入**：選「同機雙人」，按欄 1、欄 2
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：底列紅黃各一，輪替成立
- **必須不變**：棋盤尺寸
- **預期 Red**：兩顆同顏色
- **需求依據**：FR-017、US1-8（選案 C76，F1。FR-017）

#### F77 保留人機電腦回合

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「保留人機電腦回合」所述行為失效。
- **前置條件**：模式選單
- **輸入**：選「人機對戰」，人按欄 1
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：有電腦席，電腦走棋期間欄停用，完成後共兩顆
- **必須不變**：兩席
- **預期 Red**：電腦未完成時人可連下
- **需求依據**：FR-017、US1-8（選案 C77，F1。FR-017、UI §4）

#### F78 線上視覺款式

- **類型**：TDD Slice
- **介面／seam**：F1/F2／對應頁面
- **意圖**：防止「線上視覺款式」所述行為失效。
- **前置條件**：雙頁棋局
- **輸入**：先手欄 1、後手欄 2，比對畫面樣式
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：深藍 #0B1630、棋盤 #15294B、紅 #F76472 黃 #FFD15C、系統 sans-serif，可讀席與欄
- **必須不變**：原兩席標示
- **預期 Red**：兩色相同或缺指定背景
- **需求依據**：FR-018、US1-8（選案 C78，F1/F2。FR-018、UI §2）

## US2 離線後在期限內續局

### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D.sync/play/leave、D.assessRooms | D1–D3／B2、B3 | 直接公開交易入口，可在無排程下核對首讀 | HTTP 授權與排程接線 |
| R.away/expired/evaluate/checkIn/play/resign | B2/B3 | 純時間及棋局規則 | 交易提交、憑證及歷史資料 |
| POST moves/leave/sync、S.play/leave/sync | B2/B3 | 實際回應、原身分授權、整合結果 | 啟用排程可能先完成裁定 |
| POST/GET messages | B4/D3/D4 | 逾時聊天與原訊息 | 缺可確認的公開聊天 Store |
| 等待重連、原頁恢復、離開 | F3 | 顯示與鎖盤 | 毫秒順序及寫入者 |

### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| 時限局 | Store 空局或 HTTP 一手。A/B 在 t0 同步；Store 局以 D.play 由先手在欄 1 下第 1 手（選原輪 A 或 B） | Store D43/D48；HTTP B40/B48，首次同步僅於所指案例內按公共命令執行 |
| 在線對手 | 時限局，B 於 +26s 同步，A 維持 t0 | D48 或 B48 後 |
| 暫離對手 | 時限局，B 於 +20s 同步，A 維持 t0 | D49 或 B49 後 |
| 同時到期 | 時限局，兩席從 t0 起無同步 | 時限局可用後 |
| 逾期等待 | 暫離對手，A 在 +30s 原身分同步並已確認 paused | D49 或 B49 後 |

#### D43 合法棋步不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2/D3／D.play
- **意圖**：防止「合法棋步不確認在線」所述行為失效。
- **前置條件**：Store 空局 A 先手，讀兩席 t0
- **輸入**：D.play(r,A摘要,a43,摘要,g,1,1,t0+4s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：提交第 1 手，lastSeenAt 仍是 t0
- **必須不變**：兩時間與兩席
- **預期 Red**：A 的 lastSeenAt 變成 +4s
- **需求依據**：FR-005、FR-010（選案 C43，B2/B4、S.play、D.play；members 首讀。FR-010/012）

#### D48 A 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.sync
- **意圖**：防止「A 同步於期限分支的結果」所述行為失效。
- **前置條件**：Store 時限局；B 在 +26s 同步，在首次目標同步前讀兩席時間
- **輸入**：D.sync(r,A摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：B 超時勝；A.lastSeenAt=t0
- **必須不變**：既有棋步與兩席時間
- **預期 Red**：讀到 in_progress 或 A 時間刷新
- **需求依據**：FR-010、US2-4（選案 C48，B3 sync、S.sync、D.sync、R.checkIn/evaluate；D.assessRooms 另可寫；savedGame/members 首讀。FR-010）

#### D49 A 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.sync
- **意圖**：防止「A 同步於期限分支的結果」所述行為失效。
- **前置條件**：Store 時限局；B 在 +20s 同步，在首次目標同步前讀兩席時間
- **輸入**：D.sync(r,A摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：仍 paused、in_progress、A 未續期
- **必須不變**：既有棋步與兩席時間
- **預期 Red**：提前作廢或 A 續期
- **需求依據**：FR-010、US2-4（選案 C49，B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010）

#### D50 B 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.sync
- **意圖**：防止「B 同步於期限分支的結果」所述行為失效。
- **前置條件**：Store 逾期等待
- **輸入**：D.sync(r,B摘要,Clock=+30.001s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：保存 timeout，B 勝
- **必須不變**：既有棋步和 A 最後在線
- **預期 Red**：B 返回後仍等待
- **需求依據**：FR-010、US2-4（選案 C50，B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010）

#### D52 A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／D.play
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：Store 在線對手，原輪 A
- **輸入**：D.play(r,A摘要,a52,摘要,g,2,2,t0+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 timeout、B 勝
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕但首次讀到 in_progress
- **需求依據**：FR-005、FR-010、US2-4（選案 C52，B2、S.play、D.play、R.evaluate/play；sync/assessRooms 另可寫，savedGame/members/moves 首讀。FR-005/010、OpenAPI info/moves）

#### D53 B 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／D.play
- **意圖**：防止「B 落子於期限分支的結果」所述行為失效。
- **前置條件**：Store 在線對手，原輪 B
- **輸入**：D.play(r,B摘要,b52,摘要,g,2,2,t0+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 timeout、B 勝
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：保存第二手
- **需求依據**：FR-005、FR-010、US2-4（選案 C53，同 C52 入口，原輪和角色分開。FR-005/010）

#### D54 A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：Store 在線對手
- **輸入**：D.leave(r,A摘要,a54,摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕並保存 timeout、B 勝，A 留席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：逾期者離席，或首次讀到 in_progress
- **需求依據**：FR-008、FR-010、US2-4（選案 C54，B3 leave、S.leave、D.leave、R.evaluate/resign；sync/assessRooms 另可寫，savedGame/members 首讀。FR-008/010、OpenAPI）

#### D55 B 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.leave
- **意圖**：防止「B 離席於期限分支的結果」所述行為失效。
- **前置條件**：Store 在線對手
- **輸入**：D.leave(r,B摘要,b54,摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：保存 timeout、B 勝，B 離席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：改判 A 獲勝
- **需求依據**：FR-008、FR-010、US2-4（選案 C55，同 C54 入口，成功離席分開。FR-008/010、OpenAPI）

#### D58a A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／D.play
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：Store 同時到期，原輪 A
- **輸入**：D.play(r,A摘要,a52,摘要,g,2,2,t0+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 void
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕但仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4（選案 C58，B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info）

#### D58b A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：Store 同時到期
- **輸入**：D.leave(r,A摘要,a54,摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 void，A 仍在席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：保存 resignation 或移除 A 席
- **需求依據**：FR-008、FR-010、US2-4（選案 C58，B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info）

#### D59a A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／D.play
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：Store 暫離對手，原輪 A
- **輸入**：D.play(r,A摘要,a52,摘要,g,2,2,t0+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕，仍 in_progress，A 未續期
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：A 時間刷新
- **需求依據**：FR-005、FR-010、US2-4（選案 C59，同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info）

#### D59b A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：Store 暫離對手
- **輸入**：D.leave(r,A摘要,a54,摘要,Clock=+30s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕，仍 in_progress，A 留席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：提前終局或釋放 A 席
- **需求依據**：FR-008、FR-010、US2-4（選案 C59，同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info）

#### D60a B 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／D.play
- **意圖**：防止「B 落子於期限分支的結果」所述行為失效。
- **前置條件**：Store 逾期等待，原輪 B
- **輸入**：D.play(r,B摘要,b52,摘要,g,2,2,t0+30.001s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕，仍 in_progress，未落子或續期
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：B 因落子恢復
- **需求依據**：FR-005、FR-010、US2-4（選案 C60，同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages）

#### D60c B 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.leave
- **意圖**：防止「B 離席於期限分支的結果」所述行為失效。
- **前置條件**：Store 逾期等待
- **輸入**：D.leave(r,B摘要,b54,摘要,Clock=+30.001s)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：正常離席、resignation、A 勝
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：將 B 離開當成返回而判 timeout B 勝
- **需求依據**：FR-008、FR-010、US2-4（選案 C60，同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages）

#### D61a 單獨評估 5 秒門檻

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「單獨評估 5 秒門檻」所述行為失效。
- **前置條件**：Store 時限局，B +4s sync
- **輸入**：Clock=+5s，只呼叫 D.assessRooms
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：不裁成終局；若具唯讀房態須為 paused
- **必須不變**：一手與兩時間
- **預期 Red**：未到期已判終局
- **需求依據**：FR-009、FR-010（選案 C61，D.assessRooms、R.evaluate；同步和相關命令也可寫，members/savedGame 首讀。plan B3、FR-009/010）

#### D61b 單獨評估逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「單獨評估逾時勝」所述行為失效。
- **前置條件**：Store 在線對手
- **輸入**：Clock=+30s，只呼叫 D.assessRooms
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：保存 timeout、B 勝
- **必須不變**：一手與兩時間
- **預期 Red**：仍 in_progress
- **需求依據**：FR-010、FR-015（選案 C61，D.assessRooms、R.evaluate；同步和相關命令也可寫，members/savedGame 首讀。plan B3、FR-009/010）

#### D61c 單獨評估等待狀態

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「單獨評估等待狀態」所述行為失效。
- **前置條件**：Store 暫離對手
- **輸入**：Clock=+30s，只呼叫 D.assessRooms
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：in_progress；若具唯讀房態須為 paused
- **必須不變**：一手與兩時間
- **預期 Red**：提前作廢或判勝
- **需求依據**：FR-010（選案 C61，D.assessRooms、R.evaluate；同步和相關命令也可寫，members/savedGame 首讀。plan B3、FR-009/010）

#### D61d 單獨評估最後一席到期

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「單獨評估最後一席到期」所述行為失效。
- **前置條件**：Store 同時到期，另組為逾期等待
- **輸入**：分別在 +30s 或 +50s 只評估一次
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：保存 void，winner=null
- **必須不變**：已確認棋步及兩時間
- **預期 Red**：仍等待或判某方勝
- **需求依據**：FR-010、FR-015（選案 C61，D.assessRooms、R.evaluate；同步和相關命令也可寫，members/savedGame 首讀。plan B3、FR-009/010）

#### D44 失敗回滾後可依原時間重判

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「失敗回滾後可依原時間重判」所述行為失效。
- **前置條件**：Store 在線對手，待證實提交前故障窗口
- **輸入**：在 +30s D.assessRooms 提交前中斷；先讀，再以同時點重判
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：第一次仍 in_progress；第二次才保存 timeout、B 勝
- **必須不變**：一手與兩席原時間
- **預期 Red**：第一次錯誤已有部分保存或重判無法裁定
- **需求依據**：FR-010、FR-015、plan B3（選案 C44，D.assessRooms、members/savedGame；排程另可寫。plan B3、FR-010/015）

#### D62 評估不得覆寫確定結果

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／D.assessRooms
- **意圖**：防止「評估不得覆寫確定結果」所述行為失效。
- **前置條件**：Store 空局，D.play 交替 1,2,1,2,1,2,1 形成直四
- **輸入**：Clock=+30s 評估
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：原 connect_four、原勝方
- **必須不變**：原七手及勝方
- **預期 Red**：改判 timeout 或 void
- **需求依據**：FR-006、FR-010、FR-016（選案 C62，B3、S.sync、D.sync/assessRooms、R.evaluate；savedGame 首讀。FR-006/010/016）

#### B37 同庫重啟保留已確認終局

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「同庫重啟保留已確認終局」所述行為失效。
- **前置條件**：HTTP 直四，原憑證且原庫
- **輸入**：停啟 HTTP，A sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，同 r/g/席、七手、connect_four 及勝方
- **必須不變**：原盤與勝方
- **預期 Red**：返回空盤
- **需求依據**：FR-015（選案 C37，F3、B3 sync、S.sync、D.sync、savedGame 首讀。FR-011/015/016）

#### B38 仍有資格主動離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「仍有資格主動離開判認輸」所述行為失效。
- **前置條件**：HTTP 空局一組 t0，另組一席已 5 秒未確認但兩席仍未過期
- **輸入**：A leave a38；首讀後 B sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，首讀 resignation、B 勝，B 見 finished
- **必須不變**：已確認棋步
- **預期 Red**：離席無勝方
- **需求依據**：FR-008、US2-1（選案 C38，F3、B3 leave、S.leave、D.leave、R.resign。FR-008、OpenAPI）

#### B39a 雙方先後離席仍保留終局

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「雙方先後離席仍保留終局」所述行為失效。
- **前置條件**：HTTP 直四
- **輸入**：A leave a39 再 B leave b39，各作首讀
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：兩次 200 且維持連四結果
- **必須不變**：七手、結果與勝方
- **預期 Red**：最後離席覆蓋結果
- **需求依據**：FR-008、FR-015、FR-016（選案 C39，B3 leave、S.leave、D.leave、savedGame 首讀。FR-008/016）

#### B39b 終局離席重播

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「終局離席重播」所述行為失效。
- **前置條件**：HTTP 直四，A 已 leave a39
- **輸入**：A 重送 a39
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，原收據，room=null
- **必須不變**：終局
- **預期 Red**：收據被改寫
- **需求依據**：FR-016（選案 C39，B3 leave、S.leave、D.leave、savedGame 首讀。FR-008/016）

#### B40 5 秒前仍可落子

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「5 秒前仍可落子」所述行為失效。
- **前置條件**：HTTP 空局原輪 B，B +4s sync，A 時間 t0
- **輸入**：B +4.999s 送 (b40,g,1,1)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200 欄 1 底列，手數 1，換 A
- **必須不變**：原席及先手
- **預期 Red**：回 GAME_PAUSED
- **需求依據**：FR-005、FR-009、US2-2（選案 C40，B2、S.play、D.play、R.away/evaluate。FR-009）

#### B41 5 秒起拒絕在線者落子

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「5 秒起拒絕在線者落子」所述行為失效。
- **前置條件**：HTTP 空局原輪 B，B +4s sync，A 時間 t0
- **輸入**：分組於 +5.000s、+5.001s B 送 (b41,g,1,1)，首讀後 B sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 GAME_PAUSED，零手；後續快照 paused
- **必須不變**：空盤及 in_progress
- **預期 Red**：接受落子
- **需求依據**：FR-005、FR-009、US2-2（選案 C41，F3、B2、S.play、D.play；R.evaluate 判定，sync/assessRooms 另可寫。FR-009）

#### B42a 暫離者落子不算返回

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「暫離者落子不算返回」所述行為失效。
- **前置條件**：HTTP 空局原輪 A，B +4s sync
- **輸入**：A +5s (a42,g,1,1)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 GAME_PAUSED，A 時間未改，無新棋
- **必須不變**：空盤及時間
- **預期 Red**：A 續期或新增棋步
- **需求依據**：FR-005、FR-009、FR-010（選案 C42，B2/B3/B4、S.play/leave、D.play/leave；members 首讀。FR-008–010/012）

#### B42b 暫離者合法傳訊不續期

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「暫離者合法傳訊不續期」所述行為失效。
- **前置條件**：HTTP 空局，A 5 秒未同步，B +4s sync
- **輸入**：A +5s POST messages (a42,你好)，首讀成員後 B GET
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，增加一則「你好」，A 時間 t0
- **必須不變**：兩時間與棋盤
- **預期 Red**：A 傳完變在線
- **需求依據**：FR-010、FR-012（選案 C42，B2/B3/B4、S.play/leave、D.play/leave；members 首讀。FR-008–010/012）

#### B43 在線合法傳訊不續期

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「在線合法傳訊不續期」所述行為失效。
- **前置條件**：HTTP 空局，A/B 時間 t0
- **輸入**：A +4s POST messages (a43,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，訊息一則，兩時間 t0
- **必須不變**：兩時間與棋盤
- **預期 Red**：A 時間成 +4s
- **需求依據**：FR-010、FR-012（選案 C43，B2/B4、S.play、D.play；members 首讀。FR-010/012）

#### B45 29.999 秒可續原局

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「29.999 秒可續原局」所述行為失效。
- **前置條件**：HTTP 時限局，B +26s sync
- **輸入**：原 A +29.999s sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，playing、canAct=true、原席、一手及原下一位，A 時間更新
- **必須不變**：原房、席、棋步、輪替
- **預期 Red**：到期前被拒
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-3（選案 C45，F3、B3 sync、S.sync、D.sync、R.checkIn。FR-009–011、SC-004）

#### B46 兩席暫離時一人同步仍等待

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「兩席暫離時一人同步仍等待」所述行為失效。
- **前置條件**：HTTP 時限局，皆以 t0 為最後在線
- **輸入**：A +6s sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，paused；A online，B away
- **必須不變**：一手棋與 B 時間
- **預期 Red**：單人同步即恢復 playing
- **需求依據**：FR-009、FR-010、US2-2（選案 C46，B3 sync、S.sync、D.sync、R.checkIn。FR-009/010）

#### B47a 同庫重啟期限內回原席

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「同庫重啟期限內回原席」所述行為失效。
- **前置條件**：HTTP 時限局，B +26s sync 後停 HTTP
- **輸入**：同庫 +29.999s 啟動，A sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，原 r/A/g、一手、原下一位及 playing
- **必須不變**：r、g、原步
- **預期 Red**：重啟後只有空盤
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3（選案 C47，F3、B3 sync、S.sync、D.sync、members/savedGame 首讀。FR-010/011/015）

#### B47b 同庫重啟到期不延長

- **類型**：TDD Slice
- **介面／seam**：B2/B3/B4／按輸入的 HTTP 端點
- **意圖**：防止「同庫重啟到期不延長」所述行為失效。
- **前置條件**：HTTP 時限局，B +26s sync 後停 HTTP
- **輸入**：同庫 +30s 啟動，A sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，canAct=false、finished、timeout、B 勝
- **必須不變**：一手及 A 時間
- **預期 Red**：重啟讓 A 重新有資格
- **需求依據**：FR-010、FR-011、FR-015、US2-4（選案 C47，F3、B3 sync、S.sync、D.sync、members/savedGame 首讀。FR-010/011/015）

#### B48 A 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止「A 同步於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 時限局；B 在 +26s 同步，在首次目標同步前讀兩席時間
- **輸入**：A 在 +30s 首先 POST sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished，canAct=false、timeout、B 勝
- **必須不變**：既有棋步與兩席時間
- **預期 Red**：讀到 in_progress 或 A 時間刷新
- **需求依據**：FR-010、US2-4（選案 C48，B3 sync、S.sync、D.sync、R.checkIn/evaluate；D.assessRooms 另可寫；savedGame/members 首讀。FR-010）

#### B49 A 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止「A 同步於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 時限局；B 在 +20s 同步，在首次目標同步前讀兩席時間
- **輸入**：A 在 +30s 首先 POST sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，paused，A expired、B away、canAct=false
- **必須不變**：既有棋步與兩席時間
- **預期 Red**：提前作廢或 A 續期
- **需求依據**：FR-010、US2-4（選案 C49，B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010）

#### B50 B 同步於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST sync
- **意圖**：防止「B 同步於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 逾期等待
- **輸入**：B 在 +30.001s 首先 POST sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、timeout、B 勝
- **必須不變**：既有棋步和 A 最後在線
- **預期 Red**：B 返回後仍等待
- **需求依據**：FR-010、US2-4（選案 C50，B3 sync、S.sync、D.sync、R.checkIn、savedGame/members 首讀。FR-010）

#### B52 A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手，原輪 A
- **輸入**：A 在 +30s 首先 POST moves (a52,g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝，無新步
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕但首次讀到 in_progress
- **需求依據**：FR-005、FR-010、US2-4（選案 C52，B2、S.play、D.play、R.evaluate/play；sync/assessRooms 另可寫，savedGame/members/moves 首讀。FR-005/010、OpenAPI info/moves）

#### B53 B 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「B 落子於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手，原輪 B
- **輸入**：B 在 +30s 首先 POST moves (b52,g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 GAME_FINISHED；保存 timeout、B 勝，無新步
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：保存第二手
- **需求依據**：FR-005、FR-010、US2-4（選案 C53，同 C52 入口，原輪和角色分開。FR-005/010）

#### B54 A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手
- **輸入**：A 在 +30s 首先 POST leave (a54)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝，A 留席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：逾期者離席，或首次讀到 in_progress
- **需求依據**：FR-008、FR-010、US2-4（選案 C54，B3 leave、S.leave、D.leave、R.evaluate/resign；sync/assessRooms 另可寫，savedGame/members 首讀。FR-008/010、OpenAPI）

#### B55 B 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止「B 離席於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手
- **輸入**：B 在 +30s 首先 POST leave (b54)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200；保存 timeout、B 勝，B 離席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：改判 A 獲勝
- **需求依據**：FR-008、FR-010、US2-4（選案 C55，同 C54 入口，成功離席分開。FR-008/010、OpenAPI）

#### B56 A 發訊息於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止「A 發訊息於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手
- **輸入**：A 在 +30s 首先 POST messages (a56,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves，有可讀會員時，再 GET messages
- **預期輸出**：403 RECONNECT_EXPIRED；保存 timeout、B 勝；原清單不增
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕後仍未裁定，或清單新增
- **需求依據**：FR-012、FR-010、US2-4（選案 C56，B4 POST、GET 讀訊息，savedGame/members 首讀；sync/assessRooms 另可寫。FR-010/012/016、OpenAPI）

#### B57 B 發訊息於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止「B 發訊息於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 在線對手
- **輸入**：B 在 +30s 首先 POST messages (b56,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves，有可讀會員時，再 GET messages
- **預期輸出**：200，新增一筆 B 的「你好」，保存 timeout、B 勝
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：聊天成功但首讀未裁定
- **需求依據**：FR-012、FR-010、US2-4（選案 C57，B4 POST/GET、savedGame/members 首讀；sync/assessRooms 另可寫。FR-010/012、OpenAPI、spec 入房前提）

#### B58a A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 同時到期，原輪 A
- **輸入**：A 在 +30s 首先 POST moves (a52,g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 void，winnerMemberId=null
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕但仍 in_progress
- **需求依據**：FR-005、FR-010、US2-4（選案 C58，B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info）

#### B58b A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 同時到期
- **輸入**：A 在 +30s 首先 POST leave (a54)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕且保存 void，A 仍在席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：保存 resignation 或移除 A 席
- **需求依據**：FR-008、FR-010、US2-4（選案 C58，B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info）

#### B58c A 發訊息於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止「A 發訊息於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 同時到期
- **輸入**：A 在 +30s 首先 POST messages (a56,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves，有可讀會員時，再 GET messages
- **預期輸出**：拒絕且保存 void，無訊息收據
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：拒絕但仍 in_progress
- **需求依據**：FR-012、FR-010、US2-4（選案 C58，B2/B3/B4、S.play/leave、D.play/leave、R.evaluate；savedGame/members 首讀。FR-010、OpenAPI info）

#### B59a A 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「A 落子於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 暫離對手，原輪 A
- **輸入**：A 在 +30s 首先 POST moves (a52,g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕，仍 in_progress，無新步
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：A 時間刷新
- **需求依據**：FR-005、FR-010、US2-4（選案 C59，同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info）

#### B59b A 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止「A 離席於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 暫離對手
- **輸入**：A 在 +30s 首先 POST leave (a54)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：拒絕，仍 in_progress，A 留席
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：提前終局或釋放 A 席
- **需求依據**：FR-008、FR-010、US2-4（選案 C59，同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info）

#### B59c A 發訊息於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止「A 發訊息於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 暫離對手
- **輸入**：A 在 +30s 首先 POST messages (a56,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves，有可讀會員時，再 GET messages
- **預期輸出**：拒絕，不續期，原清單不增且仍等待
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：A 續期或出現新訊息
- **需求依據**：FR-012、FR-010、US2-4（選案 C59，同 C58 入口，加 moves/GET messages 首讀。FR-010、OpenAPI info）

#### B60a B 落子於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B2／POST moves
- **意圖**：防止「B 落子於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 逾期等待，原輪 B
- **輸入**：B 在 +30.001s 首先 POST moves (b52,g,2,2)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 GAME_PAUSED，無新步且不續期
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：B 因落子恢復
- **需求依據**：FR-005、FR-010、US2-4（選案 C60，同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages）

#### B60b B 發訊息於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B4／POST messages
- **意圖**：防止「B 發訊息於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 逾期等待
- **輸入**：B 在 +30.001s 首先 POST messages (b56,你好)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves，有可讀會員時，再 GET messages
- **預期輸出**：200，新增 B 原文一筆，仍等待，B 時間維持 +20s
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：B 被視為返回而獲勝
- **需求依據**：FR-012、FR-010、US2-4（選案 C60，同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages）

#### B60c B 離席於期限分支的結果

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止「B 離席於期限分支的結果」所述行為失效。
- **前置條件**：HTTP 逾期等待
- **輸入**：B 在 +30.001s 首先 POST leave (b54)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，正常離席，保存 resignation、A 勝
- **必須不變**：既有棋步、仍在席者的時間
- **預期 Red**：將 B 離開當成返回而判 timeout B 勝
- **需求依據**：FR-008、FR-010、US2-4（選案 C60，同 C59 入口，R.resign；savedGame/members 首讀。FR-008–010/012、OpenAPI leave/messages）

#### B51 兩席均到期作廢

- **類型**：TDD Slice
- **介面／seam**：B1/B3／POST join、sync
- **意圖**：防止「兩席均到期作廢」所述行為失效。
- **前置條件**：HTTP 同時到期或 HTTP 逾期等待
- **輸入**：同時組 A +30s sync；錯開組 B +50s sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，finished、void、winnerMemberId=null
- **必須不變**：原步與兩最後時間
- **預期 Red**：仍等待或裁定勝方
- **需求依據**：FR-010、FR-016、US2-4（選案 C51，B3 sync、S.sync、D.sync/assessRooms、R.evaluate/checkIn、savedGame/members 首讀。FR-010/016）

#### B62 到期同步保留連四

- **類型**：TDD Slice
- **介面／seam**：B1/B3／POST join、sync
- **意圖**：防止「到期同步保留連四」所述行為失效。
- **前置條件**：HTTP 直四
- **輸入**：A +30s、B +30.001s 各 sync
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：200，原終局結果與勝方
- **必須不變**：七手、原結果
- **預期 Red**：改判 timeout
- **需求依據**：FR-006、FR-010、FR-016（選案 C62，B3、S.sync、D.sync/assessRooms、R.evaluate；savedGame 首讀。FR-006/010/016）

#### B63a 暫停或終局不能用房碼接管

- **類型**：TDD Slice
- **介面／seam**：B1/B3／POST join、sync
- **意圖**：防止「暫停或終局不能用房碼接管」所述行為失效。
- **前置條件**：HTTP 時限局達 5 秒已暫停，另組 HTTP 直四
- **輸入**：C join (c63,k,小美)
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：409 ROOM_UNAVAILABLE
- **必須不變**：原席與棋局
- **預期 Red**：C 取得原席
- **需求依據**：FR-011、FR-016、US2-3（選案 C63，F3、B1/B3、S.join/sync、D.joinRoom/sync。FR-011/016）

#### B63b 房外憑證不能恢復

- **類型**：TDD Slice
- **介面／seam**：B1/B3／POST join、sync
- **意圖**：防止「房外憑證不能恢復」所述行為失效。
- **前置條件**：HTTP 一手；C 只有房碼及新 Bearer
- **輸入**：C sync r
- **觀測通道**：命令回應，然後從獨立連線依案首讀 members、savedGame 或 moves
- **預期輸出**：403 ROOM_FORBIDDEN，無房內盤面
- **必須不變**：原席與棋局
- **預期 Red**：C 可讀原盤
- **需求依據**：FR-011、FR-016、US2-3（選案 C63，F3、B1/B3、S.join/sync、D.joinRoom/sync。FR-011/016）

#### J02 隔離一頁後續局或逾時

- **類型**：Acceptance Journey
- **介面／seam**：F2/F3、B2/B3
- **前置條件**：雙頁棋局；各時間情境用新房
- **步驟**：
  1. 先手下欄 1，確認兩頁都看見第一手。
  2. 隔離 A；B +4s 同步。到 +5s 在 B 嘗試欄 2。
  3. 未到期組保持 B 在線，A +29.999s 原頁重整並同步。
  4. 逾時組保持 B 在線，A +30s 才回；另組兩席均於 +30s 到期。
- **觀測通道**：各頁相應的原房、席位、手數、棋盤及畫面提示。
- **預期輸出**：
  1. 一手棋與原輪次一致。
  2. B 見「等待重連」，欄停用。
  3. A 回原席，雙頁原盤及原回合，當前者可落子。
  4. 前組 B 超時勝；另組顯示「對局作廢。雙方重連均已逾時」；都鎖盤。
- **必須不變**：已確認一手與房、席識別
- **需求依據**：FR-009、FR-010、FR-011、SC-004、US2-2、US2-3、US2-4（C45）

#### F38 對手看到認輸結果

- **類型**：TDD Slice
- **介面／seam**：F3／離開操作
- **意圖**：防止「對手看到認輸結果」所述行為失效。
- **前置條件**：雙頁棋局
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：小華見「小華獲勝。小明已認輸」，欄停用
- **必須不變**：已確認盤
- **預期 Red**：仍可落子
- **需求依據**：FR-008、US2-1（選案 C38，F3、B3 leave、S.leave、D.leave、R.resign。FR-008、OpenAPI）

## US3 在同一房間交換訊息

### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| POST/GET messages | B4/D1/D4 | 權限、序號、內容、重播及恢復 | 無證實的直接聊天 Store、精準中斷窗口 |
| D.members/savedGame；POST sync | D2/D3、B3 | 聊天與在線/棋盤互不干擾，恢復原盤 | sync 不是唯讀 |
| 聊天輸入、清單、同頁重整 | F4/F3 | 真正顯示、房外提示及恢復 | 交易順序 |

### Fixtures

| 名稱 | 建立方式與內容 | 最早可用 |
| --- | --- | --- |
| 兩則訊息 | HTTP 一手，A POST (a64,你好)，B POST (b64,收到) | US3 B64 後 |
| 雙頁兩則 | 雙頁棋局，小明傳你好，小華傳收到 | US3 J03 後 |

#### B64 三房態原席皆可聊天

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「三房態原席皆可聊天」所述行為失效。
- **前置條件**：HTTP 等候、一手、直四各一組
- **輸入**：A (a64,你好)，B (b64,收到)，雙方 GET
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：成功，兩席恰見順序 1 小明「你好」、2 小華「收到」及對應原席
- **必須不變**：原棋盤、輪次與終局
- **預期 Red**：終局合法成員被拒或順序不同
- **需求依據**：FR-012、FR-015、US3-1（選案 C64，F4、B4 POST/GET；B3 sync 留整合。FR-012–015、入房前提）

#### B65 Unicode 邊界保留原文

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「Unicode 邊界保留原文」所述行為失效。
- **前置條件**：HTTP 等候，各組重建
- **輸入**：A (a65,好)、(a65,99 個好)、(a65,100 個好)、(a65,99 個好後接 😀)，各自獨立
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：各 200 且原樣一筆；最後組 100 碼位
- **必須不變**：A/B 原席
- **預期 Red**：補充平面字組被當 101 字拒絕
- **需求依據**：FR-012、FR-013（選案 C65，F4、B4 POST/GET。FR-013、OpenAPI）

#### B66a 超長拒絕

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「超長拒絕」所述行為失效。
- **前置條件**：兩則訊息
- **輸入**：A (a66,101 個好)
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：400 MESSAGE_TOO_LONG
- **必須不變**：原兩則及手數
- **預期 Red**：清單多第三則
- **需求依據**：FR-013、US3-2（選案 C66，F4、B4 POST/GET。FR-013）

#### B66b 純白及空字串拒絕

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「純白及空字串拒絕」所述行為失效。
- **前置條件**：兩則訊息；各組重建
- **輸入**：A (a66,兩空格)，另一組 (a66,空字串)
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：兩空格 400 MESSAGE_BLANK；空字串遭拒，不指定格式和內容檢驗優先序
- **必須不變**：原兩則與順序
- **預期 Red**：清單新增空白
- **需求依據**：FR-013、US3-2（選案 C66，F4、B4 POST/GET。FR-013）

#### B67a 房外不能讀信

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「房外不能讀信」所述行為失效。
- **前置條件**：兩則訊息；C 只有 k、D 持另一房身分
- **輸入**：C/D 各 GET 目標 r
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：403 ROOM_FORBIDDEN 且零則該房訊息
- **必須不變**：原清單
- **預期 Red**：任一原文顯示給 C/D
- **需求依據**：FR-013、FR-016、SC-005、US3-2（選案 C67，B4 GET/POST、F4、B3 sync（其他房狀態）。FR-013/016、SC-005）

#### B67b 房外不能寫信

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「房外不能寫信」所述行為失效。
- **前置條件**：兩則訊息；C 只有 k、D 持另一房身分
- **輸入**：C (c67,外人) 與 D (d67,外房) POST 到 r
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：403 ROOM_FORBIDDEN，A GET 恰原兩則
- **必須不變**：原清單與順序
- **預期 Red**：房內新增外人文字
- **需求依據**：FR-013、FR-016、US3-2（選案 C67，B4 GET/POST、F4、B3 sync（其他房狀態）。FR-013/016、SC-005）

#### B68 並發傳訊共用順序

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「並發傳訊共用順序」所述行為失效。
- **前置條件**：HTTP 一手
- **輸入**：A (a68,你好)、B (b68,收到) 重疊
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：兩個 200 且各一筆，兩席 GET 同序號 1、2，收據對應原文與原人
- **必須不變**：已確認棋步及回合
- **預期 Red**：缺一項或序號同值
- **需求依據**：FR-012、FR-016（選案 C68，B4 POST/GET。FR-012/016、D4）

#### B69 同鍵發訊只提交一次

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「同鍵發訊只提交一次」所述行為失效。
- **前置條件**：HTTP 一手，兩組重建
- **輸入**：A (a69,你好) 重疊兩次；另一組先讓請求成功但丟回應再重送
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：兩個 200、原 receipt 相同，恰一筆 sequenceNumber=1
- **必須不變**：原棋盤與回合
- **預期 Red**：同收據但清單有兩筆
- **需求依據**：FR-016（選案 C69，B4 POST/GET。FR-016）

#### B70 原鍵改正文衝突

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「原鍵改正文衝突」所述行為失效。
- **前置條件**：兩則訊息
- **輸入**：A (a64,改寫)
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原兩則及序號
- **預期 Red**：原文被改寫
- **需求依據**：FR-016（選案 C70，B4 POST/GET。FR-016）

#### B71 讀訊息不續期

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「讀訊息不續期」所述行為失效。
- **前置條件**：兩則訊息，A/B 時間 t0
- **輸入**：+4s 由 A GET
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：200，原清單，兩時間仍 t0，棋盤與結果不變
- **必須不變**：原清單、時間及棋局
- **預期 Red**：A 的時間更新為 +4s
- **需求依據**：FR-010、FR-012（選案 C71，B4 GET、members/savedGame 首讀。FR-010/012/015）

#### B74 重啟同庫恢復終局和訊息

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「重啟同庫恢復終局和訊息」所述行為失效。
- **前置條件**：HTTP 直四；A (a64,你好)、B (b64,收到)，保留序號
- **輸入**：停啟 HTTP、同庫，以 A 原憑證 GET 後 sync
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：原序號與文字、暱稱，原七手、g、終局與勝者
- **必須不變**：已確認房、席、盤、結果及訊息
- **預期 Red**：重啟後只讀到一則
- **需求依據**：FR-015、US3-1（選案 C74，B4 GET、B3 sync、F3/F4、savedGame 首讀。FR-015）

#### B75 訊息和收據提交前回滾

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止「訊息和收據提交前回滾」所述行為失效。
- **前置條件**：HTTP 一手，待證實提交前中斷入口
- **輸入**：A POST (a75,你好) 提交前中斷；恢復 GET，原鍵重送
- **觀測通道**：命令回應、兩席合法 GET；涉及盤或時間則先讀 D.savedGame、D.members
- **預期輸出**：首讀清單空，重送後恰一則，收據對應同序
- **必須不變**：原棋步及回合
- **預期 Red**：首讀已有訊息或重送成功卻無資料
- **需求依據**：FR-015、FR-016（選案 C75，B4 POST/GET；無可確認的聊天 Store 指令。D1/D4、FR-015/016）

#### J03 雙頁聊天、第三頁隔離與同頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F3/F4、B3/B4
- **前置條件**：雙頁棋局，先確認欄 1 第一手；第三個新情境 C
- **步驟**：
  1. A 傳「你好」。
  2. B 傳「收到」。
  3. C 只有房碼，用另身分試讀寫房內聊天。
  4. A 重整原頁並待恢復。
- **觀測通道**：各頁相應的原房、席位、手數、棋盤及畫面提示。
- **預期輸出**：
  1. 兩席見小明「你好」。
  2. 兩席同見小明「你好」、小華「收到」。
  3. C 無該房訊息且顯示房外限制，原兩頁無 C 寫入。
  4. A 同座、同盤、同回合，順序、暱稱及文字維持。
- **必須不變**：原第一手與下一位
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2（C72）

#### F66 無效訊息提示並保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止「無效訊息提示並保留草稿」所述行為失效。
- **前置條件**：雙頁兩則
- **輸入**：A 分別送兩空格與 101 個好
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：「請輸入訊息」及「訊息最多 100 字」，原草稿留存
- **必須不變**：清單與次序
- **預期 Red**：超長訊息顯示在 B 清單
- **需求依據**：FR-013、US3-2（選案 C66，F4、B4 POST/GET。FR-013）

#### F73 標記字元原樣呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天
- **意圖**：防止「標記字元原樣呈現」所述行為失效。
- **前置條件**：雙頁棋局
- **輸入**：A 送 <b>將軍</b>
- **觀測通道**：使用者可見文字、棋盤、控制可用性
- **預期輸出**：B 看到包含尖括號的完整原文及小明
- **必須不變**：盤與回合
- **預期 Red**：B 只看到格式化的「將軍」
- **需求依據**：FR-014、US3-3（選案 C73，F4、B4。FR-014）

## NFR 涵蓋

| NFR | 案例 | 驗證方式 |
| --- | --- | --- |
| NFR-001 | F30 | 本機前景雙頁每次門檻可直接斷言。操作一次欄 1，確認成功到對手見棋步及新回合 ≤2000 ms。規格未另定統計比例。 |

## 需求涵蓋

| 需求 | 案例 |
| --- | --- |
| FR-001 | D01/D02、B01/B05、F04a/b、J01 |
| FR-002 | B06–B08/B13、F06/F07 |
| FR-003 | D03、B15–B17、J01 |
| FR-004 | B19、F28a/b/F29、J01 |
| FR-005 | B19/B21–B26、B40/B41/B42a、D52/D53、B52/B53 |
| FR-006 | B26/B32h/a/b/B33/B34/B35a、D62/B62、J01 |
| FR-007 | B12a/b/B13/B14a/b、F07 |
| FR-008 | B35b/B38/B39a、D54/D55/D60c、B54/B55/B60c、F38 |
| FR-009 | B40/B41/B42a/B45/B46、D61a（只讀保存限制見下）、J02 |
| FR-010 | D43、D48–D62 時限案例、B41–B62 時限案例、B71、J02 |
| FR-011 | B45/B47a/b/B63a/b、J02 |
| FR-012 | B42b/B43/B56/B57/B58c/B59c/B60b、B64/B65/B68/B71、J03 |
| FR-013 | B65/B66a/b/B67a/b、F66、J03 |
| FR-014 | F73 |
| FR-015 | D01/D02/D04/D36/D44、B37/B39a/B47a/b/B64/B74/B75、J03 |
| FR-016 | B02/B03a–c/B08–B10/B14a/b/B17a/b/B18/B20/B21/B27/B35a/b/B39a/b/B51/B62/B63a/b/B67a/b/B68–B70/B75、D36/D62、F28a |
| FR-017 | F76/F77 |
| FR-018 | F78 |
| NFR-001、SC-002 | F30 |
| SC-001 | J01 |
| SC-003 | B20 |
| SC-004 | B45/B47a（席及盤）、J03（原席、盤及訊息） |
| SC-005 | B67a、J03 |

驗收情境對應已在案例需求依據標示。B20 的重疊同鍵以 HTTP 直接造作，以穩定保留相同 operationId；瀏覽器驗可見回合鎖定。FR-014/017/018、NFR-001、SC-001/002 由真畫面檢視或量測；只檢查 HTTP 不足以判斷呈現效果。D36、D44、B75 的提交前故障覆蓋須待能力成立。

## 風險與未涵蓋

- **候選缺字**。[候選原文](candidates.md) 箭頭後的方框為原檔字元。以合約還原可斷言的結果。C24 的五顆是第六顆可落的前提，已有六顆才滿欄。C11 和 C63 共用 B63a。
- **逾時寫入者**。OpenAPI info 明定請求回應前須保存應有裁定。HTTP 的 online context 有每秒排程宣告，未證實可停用或能獨立確認寫入者。B41、B47–B62、J02 保護整合結果；具等效公開 Store 命令的案例以獨立資料庫及只讀首證保護隔離下的效果。Service 僅有簽名與未驗證接線；純領域結果沒有 Bearer、交易及完整副作用證據。
- **訂正待觀測效果**。D.members、moves、savedGame 能證明原時間、棋步及終局，不能唯讀取得 room.status。D59/D61a/c 的已保存 paused 未有獨立公開證據。後續 sync 可取得可見房態，但可自行補做評估。B4 缺對等公開 Store 命令；同時到期拒絕後若無仍可讀訊息的原席，B58c 只保護拒絕、無成功收據及裁定。
- **同庫重啟和競態**。HTTP 使用業務時鐘的接線尚未實測。B35 的真正重疊案例只驗合法結果集合；要證明先後需可控處理事件。D36、D44、B75 需可驗證的提交前故障窗口，丟棄已提交回應只對應 B20/B69。D44 依 plan B3 的逐房回滾與重判。
- **可執行性與既有模式**。參考摘錄不含完整應用、真實接線、可驗聊天室直接交易或既有 AI 規則細節；F76/F77 的主張以入口、輪替及可見電腦行為為限。須於實作後使用所列隔離環境執行。
