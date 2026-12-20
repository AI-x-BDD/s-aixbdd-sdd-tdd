# 四子棋線上雙人對戰測試規劃初稿

## 測試範疇

規劃涵蓋建房至終局、離線續局及裁定、房內訊息，以及既有同機雙人與人機模式的基本流程。案例沿用 [固定選案](selected.md)。斷言和能力來源為 [產品規格](project/specs/001-connect-four-online/spec.md)、[系統分析](project/specs/001-connect-four-online/plan.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI 規劃](project/specs/001-connect-four-online/ui/plan.md)、[技術研究](project/specs/001-connect-four-online/research.md) 及 [技術堆疊](project/specs/001-connect-four-online/techstack.md)。案例的來源欄使用這些簡稱。

依規格範圍排除對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史對局清單。FR-017 的既有電腦策略細節缺少本地斷言來源，案例驗證可進入及完成各模式可觀測的落子流程。

## 開發順序

| 順序 | 故事 | 依賴 | 原因 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立原房、原席、準備和可恢復的棋局 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 期限、離房、重啟需有原席及已確認的一手盤 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 聊天與原頁恢復沿用房內身分、盤面及期限 |

各故事依資料庫、後端、唯一雙頁旅程、前端排列。案例保留選案 ID，表列順序即開發順序。C40 與 C41 同屬一條旅程及其量測。C195 為依賴 US2 的期限競合資料測試，在 US2 資料區收尾。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI O1、O5、§2、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI O2、§2、§3.4、§4 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI O3、§4–5 | US2 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom / joinRoom / markReady | US1 | JVM |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove | US1、US2 | JVM |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom / leaveRoom | US1、US2 | JVM |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage / listMessages | US3 | JVM |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | JVM |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2 | JVM |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2 | JVM |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | JVM |

| 測試組 | 涵蓋介面 | 測試層級 | 規劃命令 |
| --- | --- | --- | --- |
| JVM | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify`。若依參考 POM 將 HTTP 整合案例放入 Failsafe 的 `online-tests` profile，執行時加 `-Ponline-tests`。 |
| 瀏覽器 | F1–F4 | Playwright Chromium，雙頁使用真 HTTP | `npm --prefix connect-four/frontend run test:e2e` |

測試命令來自 research §4。參考 POM 的 Failsafe profile 與參考前端設定的可用 scripts 僅為現有接線證據，待測應用及前端驗收命令由開發接妥後執行。

## Seams

| 介面 | 公開操作 | 能抓到 | 觀測限制 |
| --- | --- | --- | --- |
| D1 | Store.registerRoom / joinRoom / ready / leave；members | 原房席、搶位、準備、離房交易及收據 | 原 Bearer 解析、房碼實際可加入及 HTTP 映射交由 B1/B3 |
| D2 | Store.ready / play / leave / sync / assessRooms；savedGame、moves | 原子保存棋步與終局、唯一裁定、可重建盤面 | 讀回原局不提供各席 HTTP 可操作狀態 |
| D3 | Store.sync / assessRooms，及受期限約束的 Store.play / leave；members、savedGame、moves | 邊界精度、先評估原在線、時間不誤寫、隔離時可歸因的保存 | 僅靠 SELECT 無法直接證明房間狀態已提交為 paused，離房後釋出的原席無法由 members 讀時間 |
| D4 | B4 POST／GET、同庫重啟 | 讀回原文、原順序及發訊者 | 研究未宣告專用 Store 入口 |
| B1 | POST /api/online/rooms、/join、/{roomId}/ready | 真憑證、房碼、空席、兩席準備、重送及狀態碼 | 可靠視覺與雙頁同步交由 F1/F2 |
| B2 | POST /api/online/rooms/{roomId}/moves | 行棋授權、重力、回合、拒絕、收據、終局 | HTTP 排程可能先裁定期限；有限時效的歸因由對應 Store 案互補 |
| B3 | POST /api/online/rooms/{roomId}/sync、/leave | 真實授權、原位、離房、逾時快照及重啟 | 同步可更新在線及裁定，不能當另一命令的首次唯讀 |
| B4 | POST、GET /api/online/rooms/{roomId}/messages | 真授權、Unicode 輸入、重送、順序、訊息與棋局互不干擾 | GET 可唯讀訊息；排程與 POST 可能各自保存裁定 |
| F1 | 模式選單、房間表單與等候 | 本機模式入口、建房加入、準備、拒絕文案 | HTTP 授權或交易寫入歸因 |
| F2 | 棋盤、欄按鈕、手數與結果 | 跨頁同步、忽略舊版與別房、輸入鎖盤、2 秒門檻 | 資料庫提交來源 |
| F3 | 原頁重整、等待提示與離房確認 | 回原席、盤面及鎖盤、逾時／認輸可見結果 | 哪個後端操作保存結果 |
| F4 | 聊天區、清單及房外錯誤 | 純文字節點、暱稱、次序、草稿和房外不可見 | 訊息提交交易與房外 UI 接線依實作 |

`Store` 代表 `OnlineRoomStore`。公開方法、唯讀摘錄、可控時鐘及先手來源依 research §3–4。待遷移及 Store 接線後可執行 D1–D3，待對應 HTTP 接線後可執行 B1–B4、D4。瀏覽器旅程依賴對應公開頁面與服務；晚到回應需能控制公開同步回應的到達順序。

## 測試資料與環境

- **隔離資料庫**：每個案例及獨立分支使用新的 MySQL 8.4 InnoDB 測試庫並完成遷移。重啟分支沿用該案例原庫。Store 隔離案只啟動 MySQL，以公開連線來源建立 Store，無 HTTP、其他分頁及排程。HTTP 跨重啟沿用同一資料庫與時鐘。隔離測試服務規劃埠為後端 8194、前端 5194。
- **時間**：t0 為 `2026-12-13T00:00:00Z`。不測時間的案例凍結在 t0。截止情境先在 t0 建局，再依前置於 t0+4s、t0+10s 或 t0+29s 只讓指定一席同步。t0+29s 分支先在 t0+10s 更新同一席以保持回席資格。使用同一時鐘推進至指定微秒，時間不得倒退。若安排 HTTP 案例先於服務啟動用 Store 建立基線，沿用同一庫、同一原憑證和資料；HTTP 的排程仍可能在首個請求前寫入。期限測試停用無關分頁的同步，遵守案例指定的首次讀取。
- **身分與輸入記號**：小明、小華、小美有各自高熵分頁憑證。HTTP 以原 Bearer 送出，Store 以同一憑證所對應的 32 位元組 H 值。R、K、G、會員 ID 與席色由公開回應取值。Store 建房的 R₀、M₀ 與房碼 K7M4PX 是呼叫方分配的輸入。UUID 變數 O 對應各案例首次產生的合法 UUID，同標籤重播同值，不同標籤各產生一值。Q 為請求的 32 位元組摘要，同一目標及同一輸入重播同摘要。G舊為先於案例固定、與 G 不同的合法 UUID。本文物件值以變數記號標記，送出時用實值與 JSON 字串。HTTP 路徑的 R 由對應回應代入。
- **先手**：需固定方向或角色時選定抽籤結果，依回應實際會員 ID 確認先手。雙分支案例各用獨立資料庫，先手來源分別選兩席。其餘案例由回應認出先後手，不以顏色推定先手。
- **瀏覽器**：原頁重整保留原頁憑證。各玩家用獨立 Chromium 情境。同步量測的兩頁保持前景、連線、時鐘同基準，本機無額外延遲；在同一單調時基量回應與畫面，不用固定等待判定成功。
- **唯讀**：`members(R)` 回有效席、暱稱、準備及最後在線，`savedGame(R)` 回棋局、先手、棋步、結果及勝方，`moves(G)` 回有序棋步，未建立 G 時讀空的 savedGame 即止。GET messages 依會籍讀清單。先保存可比較的基線，目標命令完成後立即讀取，再進行任何會續期或補裁的動作。Store 無跨方法共享讀取快照的宣告，HTTP 中只對可確定的觀測值斷言。

### Fixtures

| Fixture | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| 小明的單席房 | Store 用 C01 的 registerRoom 入參；HTTP 小明以自己的 Bearer，暱稱小明 POST rooms，取 R、K 與原席。 | US1 Store C01、HTTP C05 後 |
| 小明小華等候房 | 從單席房用小華原憑證及暱稱、K，Store joinRoom 或 HTTP POST rooms/join 加入。準備初始為 false。 | US1 Store C02、HTTP C07 後 |
| 雙席空盤 | 從等候房以小明、小華各自原憑證及不同操作 ID 依序 ready；觀察唯一空局 G、先手。雙頁由原頁各點「準備」。 | US1 Store C10、HTTP C12、雙頁 C40 後 |
| 一手盤 | 從雙席空盤，讓指定先手用新操作 ID 提交 G、第 1 手、欄 1。雙頁點先手的欄 1 並等待確認；首手後輪到另一席。 | US1 Store C16、HTTP C18、雙頁 C40 後 |
| 一手盤與首則訊息 | 從一手盤由小明以 O77a 送「先來」，GET 確認第一則與原發訊者。 | US3 C77 後 |
| 期限盤 | 從一手盤出發，兩席起始 t0，依「時間」只用原身分同步相應席，將小華最後確認在線置於案例指定相對時間；最後以唯讀確認兩席時間，再推進至目標時點。各案所述期限 Fixture 為此建立方式。首個直接同步或評估案可在該案用相應公開操作安排前置。 | US2 讀取及同步 C47 後；C47 的第一次同步隨本案建立 |

## 測試案例

### 比對方式

- 「等於」「維持」比對值及型別；「原」指輸入前建立的基線。UUID 比對為同一識別，時間比對為同一 UTC 時點及指定微秒。按順序比較清單全部項目；「恰一」「恰有」另比對筆數。不同座位但未指定顏色時，比對成員對應關係與集合。
- 收據深相等逐欄比對兩份收據；當前房間快照另比對。拒絕比較 HTTP 狀態及 `code`，無合約文案時依可觀察行為。面板提示比對可見文字，無固定原文時核對人名、原因與操作狀態。未揭露訊息指 payload 與畫面均沒有該房訊息。
- 棋步以先手及欄序重建棋色、最低空格與手數，列 1 從底開始，HTTP 陣列第 0 列為頂列。終局不以可照常輪到的角色判定可落子；回合欄位與實際可用的欄位分別驗證。純文字按原 Unicode 碼位比對，不裁剪或解析標記。
- 重疊案例驗合法結果集合，不以回應先後證明提交順序。無後續寫入時的 Store 首讀用於斷言命令完成時的保存結果。HTTP 組的相同結果可能由排程寫入，依風險欄限定證據。

### US1 與朋友從建房玩到終局

#### C01 建房重送只保留原席（D01）

- **類型** TDD Slice
- **介面／seam** D1／Store.registerRoom；Store.members(R)
- **意圖** 防止下述錯誤發生。第二次回不同房或多出有效席。
- **前置條件** 環境「隔離資料庫、時間、身分」；Store 層獨立
- **輸入** registerRoom(R₀, K7M4PX, M₀, 小明, H明, O1, Q1, t0) 兩次
- **觀測通道** 兩次 Admission／receipt、Store.members(R)
- **預期輸出** 首次 Admission 的房與會員為 R₀/M₀；第二次同房同席且收據深相等；R₀ 恰一有效席小明
- **必須不變** 首次配置的房碼、會員、座位均保留
- **預期 Red** 第二次回不同房或多出有效席
- **需求依據** FR-001、FR-015、FR-016
- **斷言來源** DBML d1_room_membership、research §3

#### C02 搶最後一席只提交一次（D01）

- **類型** TDD Slice
- **介面／seam** D1／Store.joinRoom；Store.members(R)
- **意圖** 防止下述錯誤發生。兩方都取得成功 Admission。
- **前置條件** Fixture「小明的單席房」（Store）
- **輸入** 小華、小美各以 K7M4PX、自己的會員 UUID、暱稱、H、O2a/O2b、相應 Q、t0 重疊 joinRoom；重送贏家的原參數
- **觀測通道** Admission、公開拒絕、Store.members(R)
- **預期輸出** 恰一個加入成功且分配尚未使用的席；重送同房同席且收據相同；有效席恰為小明與贏家
- **必須不變** 小明的會員 ID 與原座
- **預期 Red** 兩方都取得成功 Admission
- **需求依據** FR-002、FR-015、FR-016
- **斷言來源** DBML d1_room_membership、research §3

#### C10 第二席準備只建立一局（D02）

- **類型** TDD Slice
- **介面／seam** D1、D2／Store.ready；Store.members(R)；Store.savedGame(R)
- **意圖** 防止下述錯誤發生。第二席重送回另一個 G。
- **前置條件** Fixture「小明小華等候房」（Store）；獨立重建兩次，先手來源分別選小明、小華
- **輸入** 小明 ready(R,H明,O10a,Q10a,t0,先手來源)；小華 ready(R,H華,O10b,Q10b,t0,同來源) 並重送
- **觀測通道** 各次 Membership／receipt、Store.members(R)、Store.savedGame(R)
- **預期輸出** 第一席準備後只有本人 ready=true 且無保存棋局；第二席後雙席 ready=true、恰一局 G、零棋步、in_progress、winner=null；兩次重建先手分別為指定會員；重送同 G 同收據
- **必須不變** 第二席首次完成後的先手和 G
- **預期 Red** 第二席重送回另一個 G
- **需求依據** FR-003、FR-015、FR-016、US1-3
- **斷言來源** DBML d2_game／d1_room_membership、research §3

#### C14 等候房離開原子釋位清準備（D03）

- **類型** TDD Slice
- **介面／seam** D1／Store.leave；Store.members(R)
- **意圖** 防止下述錯誤發生。只釋位但小明仍 ready=true。
- **前置條件** Fixture「小明小華等候房」（Store）；小明以 ready(R,H明,O14r,Q14r,t0,先手來源) 準備
- **輸入** 小華 leave(R,H華,O14,Q14,Clock=t0)
- **觀測通道** Membership／receipt、Store.members(R)、Store.savedGame(R)
- **預期輸出** 有效成員恰小明一人、ready=false；原房仍等候
- **必須不變** 小明的會員 ID、暱稱、座位；無已建立的棋局
- **預期 Red** 只釋位但小明仍 ready=true
- **需求依據** FR-007、FR-015、FR-016、US1-7
- **斷言來源** DBML d1_room_membership、research §3

#### C16 確認終局棋步與收據一起提交（D04）

- **類型** TDD Slice
- **介面／seam** D1、D2／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。有第 7 手及收據但保存 result=in_progress。
- **前置條件** Fixture「雙席空盤」（Store）；先以同一 play 依序落欄 1,2,1,2,1,2，固定 t0
- **輸入** 先手 play(R,H先,O16,Q16,G,7,1,t0) 兩個重疊同請求
- **觀測通道** 兩次 Played／receipt；返回後先 Store.savedGame(R) 與 Store.moves(G)
- **預期輸出** 兩份 receipt 深相等；第 7 手欄 1 底起第 4 列；保存 G 恰 7 手、result=connect_four、winner=先手
- **必須不變** 原 6 手、先手與 G
- **預期 Red** 有第 7 手及收據但保存 result=in_progress
- **需求依據** FR-005、FR-006、FR-015、FR-016、SC-003
- **斷言來源** DBML d2_game／d1_room_membership、research §3

#### C05 建立成功分配系統房碼（B01）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms
- **意圖** 防止下述錯誤發生。201 回傳空房碼。
- **前置條件** 環境「隔離資料庫、時間、身分」
- **輸入** 小明 Bearer，{operationId: O5, nickname: 小明}
- **觀測通道** HTTP 狀態、CommandResponse、Store.members(R)
- **預期輸出** 201；room.status=waiting，room.code 為 1–32 字元，room.youMemberId 等於 receipt.memberId；恰一有效席小明；回應無原憑證
- **必須不變** 無（新房）
- **預期 Red** 201 回傳空房碼
- **需求依據** FR-001、FR-015、US1-1
- **斷言來源** OpenAPI createRoom、SeatBearer

#### C06 建房重送回原收據（B01）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms
- **意圖** 防止下述錯誤發生。重送回新的會員 ID。
- **前置條件** Fixture「小明的單席房」（HTTP，以 O6 建立）
- **輸入** 小明以 O6 重送相同暱稱，再以 O6 將暱稱改為小美
- **觀測通道** HTTP、Store.members(R)
- **預期輸出** 相同請求回 201 且原房、原席與原收據深相等；不同輸入為 409 OPERATION_CONFLICT
- **必須不變** 原有效席、名稱及房碼
- **預期 Red** 重送回新的會員 ID
- **需求依據** FR-001、FR-016
- **斷言來源** OpenAPI createRoom、SeatBearer

#### C07 房碼邀請分配同房空席（B01）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms/join
- **意圖** 防止下述錯誤發生。新成員得到不同 R。
- **前置條件** Fixture「小明的單席房」（HTTP）
- **輸入** 小華 Bearer，{operationId: O7, code: K, nickname: 小華}，原封重送一次
- **觀測通道** HTTP、Store.members(R)
- **預期輸出** 均為 201；同一 R；youMemberId 為小華且異於小明，原收據深相等；恰有兩個不同席位
- **必須不變** 原小明席
- **預期 Red** 新成員得到不同 R
- **需求依據** FR-001、FR-002、FR-016、US1-1
- **斷言來源** OpenAPI joinRoom、SeatBearer

#### C08 滿房拒絕第三人（B01）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms/join
- **意圖** 防止下述錯誤發生。201 且小美出現在有效席。
- **前置條件** Fixture「小明小華等候房」（HTTP）
- **輸入** 小美 Bearer，{operationId: O8, code: K, nickname: 小美}
- **觀測通道** HTTP、Store.members(R)
- **預期輸出** 409，code=ROOM_FULL
- **必須不變** 席位仍恰為小明與小華
- **預期 Red** 201 且小美出現在有效席
- **需求依據** FR-002、US1-2
- **斷言來源** OpenAPI joinRoom、SeatBearer

#### C09 未知房碼拒絕加入（B01）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms/join
- **意圖** 防止下述錯誤發生。201 且取得非請求房的席位。
- **前置條件** Fixture「小明的單席房」（HTTP）；測試庫確認未分配 NOJOIN09
- **輸入** 小華 Bearer，{operationId: O9, code: NOJOIN09, nickname: 小華}
- **觀測通道** HTTP、Store.members(R)
- **預期輸出** 404，code=ROOM_NOT_FOUND
- **必須不變** 小明原房仍恰一席
- **預期 Red** 201 且取得非請求房的席位
- **需求依據** FR-002、US1-2
- **斷言來源** OpenAPI joinRoom、SeatBearer

#### C12 雙席重疊準備只開同一空局（B02）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms/{R}/ready
- **意圖** 防止下述錯誤發生。兩位原席取得不同棋局。
- **前置條件** Fixture「小明小華等候房」（HTTP）；兩席未準備
- **輸入** 小明與小華各送 {operationId: O12a}／{operationId: O12b}，同步放行；各重送原請求一次
- **觀測通道** 四次 HTTP 回應及各回應完成後 Store.savedGame(R)
- **預期輸出** 各原請求及重送均 200，兩份原收據各自深相等；兩者完成後恰同一 G、空 6×7 盤、turnNumber=1，firstMemberId 為其中一席；重送的當前快照同先手
- **必須不變** 兩個原席及已建局識別
- **預期 Red** 兩位原席取得不同棋局
- **需求依據** FR-003、FR-015、FR-016、US1-3
- **斷言來源** OpenAPI markReady / RoomSnapshot

#### C13 房外不能代按準備（B02）

- **類型** TDD Slice
- **介面／seam** B1／POST /api/online/rooms/{R}/ready
- **意圖** 防止下述錯誤發生。小明被標記已準備。
- **前置條件** Fixture「小明小華等候房」（HTTP）
- **輸入** 小美 Bearer，{operationId: O13}
- **觀測通道** HTTP、Store.members(R)、Store.savedGame(R)
- **預期輸出** 403，code=ROOM_FORBIDDEN
- **必須不變** 雙方 ready=false，棋局仍空缺
- **預期 Red** 小明被標記已準備
- **需求依據** FR-003、FR-016
- **斷言來源** OpenAPI markReady / RoomSnapshot

#### C15 等候房的離開決定房碼生命週期（B03）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave；POST /api/online/rooms/join
- **意圖** 防止下述錯誤發生。最後一人離開後 K 仍可加入。
- **前置條件** Fixture「小明小華等候房」（HTTP）；小明已按 B1 準備
- **輸入** 小華先送 {operationId: O15a} 並原封重送；小美以 K 加入後離開；小明送 {operationId: O15b}；新訪客用 K 嘗試加入
- **觀測通道** 各 HTTP 回應、Store.members(R)、Store.savedGame(R)
- **預期輸出** 首次離開 200、原封重送同收據且 room=null；小明留原席且 ready=false；小美 201 且補原空席；最後離開後無有效席，舊 K 為 404 ROOM_NOT_FOUND
- **必須不變** 小明至本人離開前的席位；整段無棋局
- **預期 Red** 最後一人離開後 K 仍可加入
- **需求依據** FR-002、FR-007、FR-016、US1-7
- **斷言來源** OpenAPI leaveRoom / joinRoom

#### C18 合法棋依最低空格與輪次確認（B04）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。第 3 顆浮在底起第 4 列。
- **前置條件** Fixture「雙席空盤」（HTTP）；以本操作依次落欄 1、1 建立兩手
- **輸入** 先手 {operationId: O18, gameId: G, turnNumber: 3, columnNumber: 1}
- **觀測通道** HTTP receipt.move、room.game、Store.moves(G)
- **預期輸出** 200；第 3 手於欄 1 底起第 3 列、顏色為先手席；board[3][0] 為先手席；moveCount=3，currentMemberId=後手、turnNumber=4
- **必須不變** 原兩棋及 G；結果 in_progress
- **預期 Red** 第 3 顆浮在底起第 4 列
- **需求依據** FR-004、FR-005、FR-015、US1-4
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C19 拒絕錯玩家的落子（B05a）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。先手連走使棋步增加到 2。
- **前置條件** Fixture「一手盤」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 先手 Bearer，{operationId: O19, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=WRONG_TURN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 先手連走使棋步增加到 2
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C20 拒絕舊棋局 ID的落子（B05b）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。舊棋局 ID 照樣新增第 2 手。
- **前置條件** Fixture「一手盤」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 後手 Bearer，{operationId: O20, gameId: G舊, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=STALE_TURN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 舊棋局 ID 照樣新增第 2 手
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C21 拒絕舊手數的落子（B05b）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。手數 1 的輸入加入新棋。
- **前置條件** Fixture「一手盤」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 後手 Bearer，{operationId: O21, gameId: G, turnNumber: 1, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=STALE_TURN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 手數 1 的輸入加入新棋
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C22 拒絕滿欄的落子（B05c）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。第 3 欄寫入第 7 顆。
- **前置條件** Fixture「雙席空盤」；先交替落欄 3 六次；使用 HTTP 欄序前綴建立，兩席保持 t0；先以唯讀保存基線
- **輸入** 先手 Bearer，{operationId: O22, gameId: G, turnNumber: 7, columnNumber: 3}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=COLUMN_FULL
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 第 3 欄寫入第 7 顆
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C23 拒絕欄越界的落子（B05d）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。欄 8 出現在保存棋步。
- **前置條件** Fixture「一手盤」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 後手 Bearer，{operationId: O23, gameId: G, turnNumber: 2, columnNumber: 8}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 400，code=INVALID_COLUMN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 欄 8 出現在保存棋步
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C24 拒絕已終局的落子（B05e）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。保存棋步增加到 8。
- **前置條件** Fixture「雙席空盤」；以 1,2,1,2,1,2,1 建立七手終局；使用 HTTP 欄序前綴建立，兩席保持 t0；先以唯讀保存基線
- **輸入** 後手 Bearer，{operationId: O24, gameId: G, turnNumber: 8, columnNumber: 3}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=GAME_FINISHED
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 保存棋步增加到 8
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C25 拒絕無房內授權的落子（B05f）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。房外憑證新增第 2 手。
- **前置條件** Fixture「一手盤」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 小美 Bearer，{operationId: O25, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403，code=ROOM_FORBIDDEN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、結果及勝方；無棋局時仍無棋局
- **預期 Red** 房外憑證新增第 2 手
- **需求依據** FR-005、US1-5、FR-016
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C26 拒絕未開局的落子（B05g）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。等候房出現棋局或棋步。
- **前置條件** Fixture「小明小華等候房」（HTTP）；兩席保持 t0；先以唯讀保存基線
- **輸入** 小明 Bearer，{operationId: O26, gameId: G舊, turnNumber: 1, columnNumber: 1}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409，code=GAME_UNAVAILABLE
- **必須不變** 原等候房的兩席與準備狀態；仍無棋局
- **預期 Red** 等候房出現棋局或棋步
- **需求依據** FR-005、US1-5
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C27 重疊同一步只換一次手（B04）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。重送後保存兩顆棋，且回合多推進一次。
- **前置條件** Fixture「雙席空盤」（HTTP）
- **輸入** 先手重疊送兩次 {operationId: O27, gameId: G, turnNumber: 1, columnNumber: 1}
- **觀測通道** 兩個 HTTP 回應、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩個 200，原收據深相等且 move 指欄 1 底列；回應盤只有一枚先手棋，turnNumber=2，currentMemberId=後手；唯一持久棋步 (1,1)
- **必須不變** 原 G、先手和 in_progress
- **預期 Red** 重送後保存兩顆棋，且回合多推進一次
- **需求依據** FR-004、FR-005、FR-016、SC-003
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C28 裁定直連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 draw。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 1,2,1,2,1,2；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O28, gameId: G, turnNumber: 7, columnNumber: 1}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 1 底起第 4 列；恰 7 筆，結果 connect_four、勝方 先手；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 draw
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C30 裁定橫連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 draw。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 1,1,2,2,3,3；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O30, gameId: G, turnNumber: 7, columnNumber: 4}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 4 底起第 1 列；恰 7 筆，結果 connect_four、勝方 先手；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 draw
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C32 裁定向右上斜連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 draw。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 7,2,5,4,2,5,3,6,6,3,4,6,6,4,1,6；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O32, gameId: G, turnNumber: 17, columnNumber: 5}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 5 底起第 3 列；恰 17 筆，結果 connect_four、勝方 先手；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 draw
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C34 裁定向右下斜連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 draw。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 6,5,1,3,3,4,5,3,1,4,3,1；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O34, gameId: G, turnNumber: 13, columnNumber: 4}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 4 底起第 3 列；恰 13 筆，結果 connect_four、勝方 先手；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 draw
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C36 裁定滿盤無連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 in_progress。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 5,2,1,7,3,5,4,1,4,2,4,6,1,4,5,5,7,2,6,7,7,4,5,1,1,3,7,5,6,1,2,3,3,6,2,7,4,3,3,6,2；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O36, gameId: G, turnNumber: 42, columnNumber: 6}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 6 底起第 6 列；恰 42 筆，結果 draw、勝方 null；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 in_progress
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C38 裁定末手滿盤同時連四（B06）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。末手後保存為 draw。
- **前置條件** Fixture「雙席空盤」（HTTP）；先後手交替確認前綴欄序 7,6,5,5,1,1,5,1,7,7,6,5,7,1,4,2,5,7,2,2,6,3,3,6,6,2,7,4,3,5,3,3,1,2,2,1,3,4,6,4,4；每一前綴讀回 in_progress
- **輸入** 當前席 Bearer，{operationId: O38, gameId: G, turnNumber: 42, columnNumber: 4}；收到確認後重送原請求
- **觀測通道** HTTP receipt 與 room.game、Store.savedGame(R)、Store.moves(G)
- **預期輸出** 兩次 200 且原收據深相等；末手在欄 4 底起第 6 列；恰 42 筆，結果 connect_four、勝方 後手；終局 currentMemberId=null、turnNumber=null
- **必須不變** 前綴棋步、先手、G；重送前已確認的末手與結果
- **預期 Red** 末手後保存為 draw
- **需求依據** FR-005、FR-006、FR-015、FR-016、US1-6
- **斷言來源** OpenAPI playMove / GameSnapshot、DBML d2_game

#### C40／C41 雙頁完成七手直連四（J01）

- **類型** Acceptance Journey
- **介面／seam** F1、F2／模式選單 → 等候 → 棋盤
- **意圖** 防止下述錯誤發生。第 1 手後對手同時看到棋子及新回合耗時 2,001 毫秒，違反 2 秒門檻。
- **前置條件** 環境「隔離資料庫、時間、身分」；兩個獨立前景 Chromium 情境，無額外網路延遲
- **輸入** 
  1. 小明選「線上雙人」，填「暱稱」小明，點「建立房間」。
  2. 小華選「線上雙人」，填「暱稱」小華與小明頁的「房碼」K，點「加入房間」。
  3. 兩頁各點「準備」。
  4. 依先手、後手交替操作欄 1,2,1,2,1,2，每手確認並在雙頁看到該手後才繼續。取第 1 手送出者落子成功回應收到時間到對手畫面同時顯示第 1 顆及新回合的時間差。
  5. 先手點欄 1 完成第 7 手。
- **觀測通道** 雙頁對局文字、各欄可用狀態、逐格棋色、落子成功回應時間、對手畫面出現時間
- **預期輸出** 
  1. 顯示 K、小明及「等待朋友加入」。
  2. 兩頁同 K、同一對紅黃席，各識別原席。
  3. 同一局 6×7 空盤與同一先手。
  4. 每手兩頁棋色、位置及已確認手數一致；只有下一手玩家可選合法欄。第 1 手時間差 ≤2,000 毫秒。
  5. 兩頁皆有 7 顆，第 1 欄底起四格為先手；同一位先手獲勝，全部欄停用。
- **必須不變** 房碼、原席、已確認各手的位置與顏色
- **預期 Red** 第 1 手後對手同時看到棋子及新回合耗時 2,001 毫秒，違反 2 秒門檻
- **需求依據** FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6
- **斷言來源** UI §2–5、OpenAPI playMove / syncRoom

#### C42 較舊同房回應不回退棋盤（F01）

- **類型** TDD Slice
- **介面／seam** F2／原房棋盤與同步回應
- **意圖** 防止下述錯誤發生。舊回應使手數由 2 退為 1。
- **前置條件** Fixture「一手盤」（HTTP）；現有舊回應 revision r 含 1 手
- **輸入** 暫緩原房 r 的同步回應；後手在欄 2 確認第 2 手；先交付同房更新快照，再交付 r
- **觀測通道** 盤面、手數、回合文字、欄按鈕
- **預期輸出** 保持第 2 手後的盤面；先手見「輪到你了」且合法欄可用；後手欄停用
- **必須不變** 交付舊回應前已顯示的第 2 顆及兩頁回合
- **預期 Red** 舊回應使手數由 2 退為 1
- **需求依據** FR-004、US1-4
- **斷言來源** UI §2–5

#### C43 別房回應不取代當前盤（F01）

- **類型** TDD Slice
- **介面／seam** F2／原房棋盤與同步回應
- **意圖** 防止下述錯誤發生。畫面換成別房盤格。
- **前置條件** Fixture「一手盤」（HTTP）；另建獨立房並取得其合法快照，別房 revision 較高
- **輸入** 當前小明或小華頁先顯示 R，再交付別房的同步回應
- **觀測通道** 顯示的房碼、盤格、已確認手數、回合文字與欄按鈕
- **預期輸出** 畫面仍為 R 的一手盤，行棋權仍屬原後手
- **必須不變** 原 K、原先後手、盤格與手數
- **預期 Red** 畫面換成別房盤格
- **需求依據** FR-004、US1-4
- **斷言來源** UI §2–5

#### C44 既有兩種模式可從選單繼續對戰（F02）

- **類型** TDD Slice
- **介面／seam** F1／模式選單與既有棋盤
- **意圖** 防止下述錯誤發生。點「人機對戰」後無電腦席。
- **前置條件** 環境「隔離資料庫、時間、身分」
- **輸入** 選「同機雙人」，落欄 1、2，回模式選單；選「人機對戰」，玩家落欄 1
- **觀測通道** 入口、席位、棋色、行棋與輸入狀態
- **預期輸出** 同機兩欄各一顆且紅黃輪替；人機有玩家及電腦席，玩家落子生效，電腦走棋期間停止輸入並完成走棋
- **必須不變** 無（各模式新局）
- **預期 Red** 點「人機對戰」後無電腦席
- **需求依據** FR-017、US1-8
- **斷言來源** UI §2–5

#### C45 線上配色及桌遊操作可辨識（F02）

- **類型** TDD Slice
- **介面／seam** F1、F2／線上房間與棋盤
- **意圖** 防止下述錯誤發生。紅黃只有色塊且沒有座位文字。
- **前置條件** Fixture「雙席空盤」（HTTP）；由兩個原頁面觀察
- **輸入** 先手聚焦欄 1 並以鍵盤落子；後手按欄 2
- **觀測通道** 渲染色彩、字體、文字座位與棋色、可聚焦欄按鈕
- **預期輸出** 背景 #0B1630、盤面 #15294B、紅黃棋 #F76472／#FFD15C、font-family 含系統字體與 sans-serif；座位與盤格有可讀文字，當前玩家可鍵盤操作
- **必須不變** 房碼、原席和已確認棋色
- **預期 Red** 紅黃只有色塊且沒有座位文字
- **需求依據** FR-018、US1-8
- **斷言來源** UI §2–5

#### C46 加入拒絕顯示對應原因（F03）

- **類型** TDD Slice
- **介面／seam** F1／加入房間的表單
- **意圖** 防止下述錯誤發生。兩種拒絕都顯示「房間已滿」。
- **前置條件** Fixture「小明小華等候房」（HTTP）；另備不存在的 NOJOIN46
- **輸入** 小美在「線上雙人」填暱稱及 K 後點「加入房間」；以 NOJOIN46 再點一次
- **觀測通道** 入房表單錯誤區、房內原頁
- **預期輸出** 依序顯示「房間已滿」、「找不到房間，或房碼已失效」，小美留在入房表單
- **必須不變** 原房雙席
- **預期 Red** 兩種拒絕都顯示「房間已滿」
- **需求依據** FR-002、US1-2
- **斷言來源** UI §2–5

### US2 離線後在期限內續局

#### C47 同步以更新前的 5 秒判斷暫離（D05）

- **類型** TDD Slice
- **介面／seam** D3／Store.sync(R,原憑證摘要,Clock)；Store.members(R)
- **意圖** 防止下述錯誤發生。恰 5s 快照仍 playing。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小華使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 各重建一次，在 t0+4.999999s／t0+5s 由小華 sync，先記兩席原時間
- **觀測通道** Membership.room、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 門檻前 playing，小明尚在線；恰 5s paused，小明依原時間暫離；小華時間分別更新為 t0+4.999999s／t0+5s
- **必須不變** 小明原時間、棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、result=in_progress、winner=null
- **預期 Red** 恰 5s 快照仍 playing
- **需求依據** FR-009、FR-010、US2-2
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C48 期限精確到微秒且只續有效原席（D05）

- **類型** TDD Slice
- **介面／seam** D3／Store.sync(R,原憑證摘要,Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。達 30s 的小明被改寫 lastSeenAt 為當前時間。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 各重建一次，在 t0+29.999999s 與 t0+30s 由小明 sync
- **觀測通道** Membership.room、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 前者恢復 playing 且小明時間為 t0+29.999999s；後者可讀 finished、timeout、小華勝，小明仍為 t0；前後各用相同 R/G/原席
- **必須不變** 小華 t0+29s、棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 達 30s 的小明被改寫 lastSeenAt 為當前時間
- **需求依據** FR-010、FR-011、FR-015、US2-3、US2-4
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C49 定時評估 未達 5 秒仍維持原局（D06）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.assessRooms(Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。棋局被提早裁定。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+0s；原席使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 在 t0+4.999999s 執行 assessRooms(Clock) 一次；開始與結束皆固定在該時間
- **觀測通道** 評估返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 首次唯讀 savedGame.result=in_progress、winner=null；可確認未終局，狀態顯示由同步與畫面案例補足
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 棋局被提早裁定
- **需求依據** FR-009、FR-010、FR-015、US2-2
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C50 定時評估 達 5 秒只暫停，不裁成終局（D06）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.assessRooms(Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。無到期席卻保存 timeout。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；原席使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 在 t0+5s 執行 assessRooms(Clock) 一次；開始與結束皆固定在該時間
- **觀測通道** 評估返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 首次唯讀 savedGame.result=in_progress、winner=null；可確認未終局，狀態顯示由同步與畫面案例補足
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 無到期席卻保存 timeout
- **需求依據** FR-009、FR-010、FR-015、US2-2
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C51 定時評估 在線對手於期限到達時獲勝（D06）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.assessRooms(Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。期限到達仍保存 in_progress。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；原席使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 在 t0+30s 執行 assessRooms(Clock) 一次；開始與結束皆固定在該時間
- **觀測通道** 評估返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 首次唯讀 savedGame.result=timeout、winner=小華；房間棋局已保存裁定
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 期限到達仍保存 in_progress
- **需求依據** FR-009、FR-010、FR-015、US2-4
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C52 定時評估 另一席離線但可返回時延後終局（D06）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.assessRooms(Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。另一席尚離線即保存 timeout。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+10s；原席使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 在 t0+30s 執行 assessRooms(Clock) 一次；開始與結束皆固定在該時間
- **觀測通道** 評估返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 首次唯讀 savedGame.result=in_progress、winner=null；可確認未終局，狀態顯示由同步與畫面案例補足
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 另一席尚離線即保存 timeout
- **需求依據** FR-009、FR-010、FR-015、US2-4
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C53 定時評估 雙方同時到期作廢（D06）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.assessRooms(Clock)；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。任一席被指定為勝方。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+0s；原席使用原身分；時間與首讀依環境控制；只啟動已遷移的隔離 MySQL，前提建立後無其他寫入者
- **輸入** 在 t0+30s 執行 assessRooms(Clock) 一次；開始與結束皆固定在該時間
- **觀測通道** 評估返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 首次唯讀 savedGame.result=void、winner=null；房間棋局已保存裁定
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 任一席被指定為勝方
- **需求依據** FR-009、FR-010、FR-015、US2-4
- **斷言來源** DBML d3_presence、d2_game、research §3–4

#### C90 落子的獨立交易（小明，小華最後在線 +29 秒）（U2落子x）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令已拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.play(R,H原,O90,Q90,G,2,2,t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令已拒絕，卻讀到 in_progress，裁定漏存
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C95 離開的獨立交易（小明，小華最後在線 +29 秒）（U2離開x）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.leave；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令已拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.leave(R,H原,O95,Q95,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令已拒絕，卻讀到 in_progress，裁定漏存
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C100 同步的獨立交易（小明，小華最後在線 +29 秒）（U2同步x）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.sync；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.sync(R,H原,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** Membership.room 同 R，狀態 finished；保存結果 timeout，勝方 小華；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C108 落子的獨立交易（小華，小華最後在線 +29 秒）（U2落子o）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令已拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；以另一席先手建立一手盤，使 小華 是第 2 手玩家；逐步建立在線時間時不交付目標命令（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.play(R,H原,O108,Q108,G,2,2,t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令已拒絕，卻讀到 in_progress，裁定漏存
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C113 離開的獨立交易（小華，小華最後在線 +29 秒）（U2離開o）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.leave；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.leave(R,H原,O113,Q113,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 成功 Membership／receipt，唯讀只餘小明原席；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華原席已釋出，其時間無法由 members 讀取
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C118 同步的獨立交易（小華，小華最後在線 +29 秒）（U2同步o）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.sync；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.sync(R,H原,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** Membership.room 同 R，狀態 finished；保存結果 timeout，勝方 小華；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華更新到 t0+30s
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C126 落子的獨立交易（小明，小華最後在線 +10 秒）（U2落子w）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令寫入棋步、釋出原席或誤判終局。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.play(R,H原,O126,Q126,G,2,2,t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；只斷言未裁成終局
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令寫入棋步、釋出原席或誤判終局
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C132 離開的獨立交易（小明，小華最後在線 +10 秒）（U2離開w）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.leave；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令寫入棋步、釋出原席或誤判終局。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.leave(R,H原,O132,Q132,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；只斷言未裁成終局
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令寫入棋步、釋出原席或誤判終局
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C138 同步的獨立交易（小明，小華最後在線 +10 秒）（U2同步w）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.sync；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。回傳非 paused。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.sync(R,H原,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** Membership.room 同 R，狀態 paused；保存結果 in_progress，勝方 null；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回傳非 paused，或續了到期席
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C147 落子的獨立交易（小華，小華最後在線 +10 秒）（U2落子a）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令寫入棋步、釋出原席或誤判終局。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；以另一席先手建立一手盤，使 小華 是第 2 手玩家；逐步建立在線時間時不交付目標命令（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.play(R,H原,O147,Q147,G,2,2,t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；只斷言未裁成終局
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令寫入棋步、釋出原席或誤判終局
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C153 離開的獨立交易（小華，小華最後在線 +10 秒）（U2離開a）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.leave；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 resignation。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.leave(R,H原,O153,Q153,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 成功 Membership／receipt，唯讀只餘小明原席；首次唯讀 savedGame.result=resignation、winner=小明；小明 t0 不變；小華原席已釋出，其時間無法由 members 讀取
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 resignation
- **需求依據** FR-010、FR-015、FR-016、US2-4、FR-008
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C159 同步的獨立交易（小華，小華最後在線 +10 秒）（U2同步a）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.sync；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小華 直接呼叫 Store.sync(R,H原,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** Membership.room 同 R，狀態 finished；保存結果 timeout，勝方 小華；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華更新到 t0+30s
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C168 落子的獨立交易（小明，小華最後在線 +0 秒）（U2落子v）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.play；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令已拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.play(R,H原,O168,Q168,G,2,2,t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令已拒絕，卻讀到 in_progress，裁定漏存
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C173 離開的獨立交易（小明，小華最後在線 +0 秒）（U2離開v）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.leave；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。命令已拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.leave(R,H原,O173,Q173,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** 公開結果無成功棋步或離房收據；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 命令已拒絕，卻讀到 in_progress，裁定漏存
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C178 同步的獨立交易（小明，小華最後在線 +0 秒）（U2同步v）

- **類型** TDD Slice
- **介面／seam** D1、D2、D3／Store.sync；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。方法返回後仍未提交 void。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；任取固定小明先手；目標命令前不同步（Store）；獨立 MySQL 停用 HTTP 與排程；先用同一唯讀通道記基線
- **輸入** 小明 直接呼叫 Store.sync(R,H原,Clock=t0+30s)
- **觀測通道** 方法返回或拒絕後立刻 Store.savedGame(R)、Store.moves(G)、Store.members(R)；首讀前沒有其他寫入者
- **預期輸出** Membership.room 同 R，狀態 finished；保存結果 void，勝方 null；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 方法返回後仍未提交 void
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C195 評估與仍有效的原席返回只保存一個終局（R02）

- **類型** TDD Slice
- **介面／seam** D2、D3／Store.sync；Store.assessRooms；Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **意圖** 防止下述錯誤發生。返回後仍保持 in_progress 或被作廢。
- **前置條件** Fixture「一手盤」（Store）；小明 t0、小華 t0+10s；MySQL 獨立、無 HTTP 與定時寫入
- **輸入** t0+30s 重疊呼叫 sync(R,H華,Clock) 與 assessRooms(Clock)
- **觀測通道** 待兩命令結束，先看同步回傳再唯讀 Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 同步快照及保存結果皆 timeout、小華勝，原盤仍一手；小明 t0，小華更新到 t0+30s；以互斥結果取證
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、小明最後在線
- **預期 Red** 返回後仍保持 in_progress 或被作廢
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4、research §3–4

#### C56 進行中離開判認輸（B07）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離房只釋位而 savedGame 維持 in_progress。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+0s；小明使用原身分；時間與首讀依環境控制（HTTP）；現在 t0；記原盤及成員
- **輸入** 小明 Bearer，{operationId: O56}
- **觀測通道** HTTP、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200、原發起席釋出；保存 resignation、小華獲勝；其餘原席仍可讀
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、未離開的一席及其最後在線時間
- **預期 Red** 離房只釋位而 savedGame 維持 in_progress
- **需求依據** FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源** OpenAPI 全域期限規則 / leaveRoom

#### C58 暫停中仍合資格的離線者認輸（B07）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離房只釋位而 savedGame 維持 in_progress。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小明使用原身分；時間與首讀依環境控制（HTTP）；現在 t0+5s；記原盤及成員
- **輸入** 小明 Bearer，{operationId: O58}
- **觀測通道** HTTP、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200、原發起席釋出；保存 resignation、小華獲勝；其餘原席仍可讀
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、未離開的一席及其最後在線時間
- **預期 Red** 離房只釋位而 savedGame 維持 in_progress
- **需求依據** FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源** OpenAPI 全域期限規則 / leaveRoom

#### C60 暫停中在線對手認輸（B07）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離房只釋位而 savedGame 維持 in_progress。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小華使用原身分；時間與首讀依環境控制（HTTP）；現在 t0+5s；記原盤及成員
- **輸入** 小華 Bearer，{operationId: O60}；再原封重送
- **觀測通道** HTTP、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200、原發起席釋出；保存 resignation、小明獲勝；重送 200、同原收據且 room=null
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、未離開的一席及其最後在線時間
- **預期 Red** 離房只釋位而 savedGame 維持 in_progress
- **需求依據** FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源** OpenAPI 全域期限規則 / leaveRoom

#### C62 終局後離房只釋位（B07）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離開覆蓋原連四勝方。
- **前置條件** Fixture「雙席空盤」；用 1,2,1,2,1,2,1 建立連四（HTTP）；現在 t0；記原連四已提交
- **輸入** 小明 Bearer，{operationId: O62}
- **觀測通道** HTTP、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200、原發起席釋出；保存 原 connect_four 與原勝方；其餘原席仍可讀
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、未離開的一席及其最後在線時間、原結果與原勝方
- **預期 Red** 離開覆蓋原連四勝方
- **需求依據** FR-008、FR-010、FR-015、FR-016、US2-1
- **斷言來源** OpenAPI 全域期限規則 / leaveRoom

#### C64 對手離線 4.999999 秒時的行棋判定（B08）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。門檻前錯誤回 GAME_PAUSED。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小華使用原身分；時間與首讀依環境控制（HTTP，小明先手）
- **輸入** 固定 t0+4.999999s，小華 Bearer 送 {operationId: O64, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；增加第 2 手，欄 2 底列，換為小明
- **必須不變** 原第 1 手、G、兩席時間
- **預期 Red** 門檻前錯誤回 GAME_PAUSED
- **需求依據** FR-005、FR-009、FR-010、US2-2
- **斷言來源** OpenAPI 全域期限規則 / playMove

#### C65 對手離線 5 秒時的行棋判定（B08）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。恰 5 秒仍增加第 2 手。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小華使用原身分；時間與首讀依環境控制（HTTP，小明先手）
- **輸入** 固定 t0+5s，小華 Bearer 送 {operationId: O65, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_PAUSED；維持一手和 in_progress、winner=null
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 恰 5 秒仍增加第 2 手
- **需求依據** FR-005、FR-009、FR-010、US2-2
- **斷言來源** OpenAPI 全域期限規則 / playMove

#### C66 對手離線 5.000001 秒時的行棋判定（B08）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。過門檻仍回 200 並增加棋步。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+4s；小華使用原身分；時間與首讀依環境控制（HTTP，小明先手）
- **輸入** 固定 t0+5.000001s，小華 Bearer 送 {operationId: O66, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_PAUSED；維持一手和 in_progress、winner=null
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 過門檻仍回 200 並增加棋步
- **需求依據** FR-005、FR-009、FR-010、US2-2
- **斷言來源** OpenAPI 全域期限規則 / playMove

#### C67 門檻前原身分回座（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。小明於門檻前被鎖住。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制（HTTP）；無其他分頁續期
- **輸入** 固定 t0+29.999999s，小明原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；playing、canAct=true，同 R/G/小明 ID 與原席，turnNumber=2；小明更新為當前時間，小華時間原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 小明於門檻前被鎖住
- **需求依據** FR-010、FR-011、FR-015、US2-3
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C68 恰到期原身分只能讀裁定（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。小明復權或截止時間被延長。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制（HTTP）；無其他分頁續期
- **輸入** 固定 t0+30s，小明原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；finished、canAct=false、timeout、小華勝；終局 turnNumber=null；兩席時間原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 小明復權或截止時間被延長
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C69 過期原身分回來不改結果（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。回應可操作或改判。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制（HTTP）；先在恰 30 秒用小明取得原裁定；無其他分頁續期
- **輸入** 固定 t0+30.000001s，小明原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；finished、canAct=false、timeout、小華勝；兩席時間原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數；原裁定與勝方
- **預期 Red** 回應可操作或改判
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C70 對手尚可返回時先等待（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。提前回傳 timeout。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+10s；小明使用原身分；時間與首讀依環境控制（HTTP）；無其他分頁續期
- **輸入** 固定 t0+30s，小明原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；paused、canAct=false、in_progress、無勝方；兩席時間原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 提前回傳 timeout
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C71 仍有資格的對手返回後取得勝利（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。返回後仍維持 paused。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+10s；小華使用原身分；時間與首讀依環境控制（HTTP）；先在 t0+30s 由小明讀到 paused；無其他分頁續期
- **輸入** 固定 t0+30s，小華原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；finished、timeout、小華勝；僅小華可續至當前時間，小明原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 返回後仍維持 paused
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C72 雙方均到期回傳作廢（B09）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。雙方到期仍指定勝方。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+0s；小明使用原身分；時間與首讀依環境控制（HTTP）；無其他分頁續期
- **輸入** 固定 t0+30s，小明原 Bearer POST sync，無 body
- **觀測通道** HTTP RoomSnapshot → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200；同 R、G、本人 ID 與席；finished、canAct=false、void、無勝方；兩席時間原值
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 雙方到期仍指定勝方
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom

#### C73 重啟後原期限內續局（B10）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。原憑證被分到新席。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制（HTTP）；停舊服務保留該庫、原憑證與時間。t0+29s 停服務
- **輸入** 在同庫重新啟動 HTTP，維持 t0+29.999999s；小明以原 Bearer POST sync；另以持有房碼的小美 Bearer POST 同一路徑
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；原房原席原 G、playing，保留一手及第 2 手的原輪次；房外 sync 403 ROOM_FORBIDDEN
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、原席及未返回席時間；已確定的終局若存在保持原值
- **預期 Red** 原憑證被分到新席
- **需求依據** FR-010、FR-011、FR-015、US2-3
- **斷言來源** OpenAPI 全域期限規則 / syncRoom、research §3–4

#### C74 重啟後維持原截止與終局（B10）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。重新啟動後小明被續期。
- **前置條件** Fixture「一手盤」；小明 lastSeen=t0，小華 lastSeen=t0+29s；小明使用原身分；時間與首讀依環境控制（HTTP）；停舊服務保留該庫、原憑證與時間。先於 t0+30s 由小明取得並以唯讀確認 timeout，再停服務
- **輸入** 在同庫重新啟動 HTTP，維持 t0+30s；小明以原 Bearer POST sync
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；finished、canAct=false、原小華 timeout 勝、已落一手；小明最後在線仍 t0
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、原席及未返回席時間；已確定的終局若存在保持原值
- **預期 Red** 重新啟動後小明被續期
- **需求依據** FR-010、FR-011、FR-015、US2-4
- **斷言來源** OpenAPI 全域期限規則 / syncRoom、research §3–4

#### C89 落子的 30 秒資格／裁定（小明，小華最後在線 +29 秒）（U2落子x）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O89, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C90 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 timeout 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C94 離開的 30 秒資格／裁定（小明，小華最後在線 +29 秒）（U2離開x）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O94}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C95 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 timeout 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C99 同步的 30 秒資格／裁定（小明，小華最後在線 +29 秒）（U2同步x）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。逾期原席 canAct=true。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，無 body
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；同房同原席可讀、status=finished、canAct=false、盤面保留；result=timeout、winnerMemberId=小華；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C100 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 逾期原席 canAct=true
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C107 落子的 30 秒資格／裁定（小華，小華最後在線 +29 秒）（U2落子o）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；以另一席先手建立一手盤，使 小華 是第 2 手玩家；逐步建立在線時間時不交付目標命令（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，{operationId: O107, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_FINISHED；首次唯讀 savedGame.result=timeout、winner=小華；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C108 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 timeout 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C112 離開的 30 秒資格／裁定（小華，小華最後在線 +29 秒）（U2離開o）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離開覆寫應保存的 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，{operationId: O112}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；本次離房成功，釋出小華原有效席；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華原席已釋出，其時間無法由 members 讀取；HTTP 側排程可能先保存，命令的獨立歸因由 C113 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 離開覆寫應保存的 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C117 同步的 30 秒資格／裁定（小華，小華最後在線 +29 秒）（U2同步o）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。合資格同步返回後未保存 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，無 body
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；同房同原席可讀、status=finished、canAct=true、盤面保留；result=timeout、winnerMemberId=小華；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華更新到 t0+30s；HTTP 側排程可能先保存，命令的獨立歸因由 C118 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 合資格同步返回後未保存 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C125 落子的 30 秒資格／裁定（小明，小華最後在線 +10 秒）（U2落子w）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O125, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；唯讀未證房間已保存 paused
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 in_progress 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C131 離開的 30 秒資格／裁定（小明，小華最後在線 +10 秒）（U2離開w）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O131}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；唯讀未證房間已保存 paused
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 in_progress 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C137 同步的 30 秒資格／裁定（小明，小華最後在線 +10 秒）（U2同步w）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。逾期原席 canAct=true。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，無 body
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；同房同原席可讀、status=paused、canAct=false、盤面保留；result=in_progress、winnerMemberId=null；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；唯讀未證房間已保存 paused
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 逾期原席 canAct=true
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C146 落子的 30 秒資格／裁定（小華，小華最後在線 +10 秒）（U2落子a）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；以另一席先手建立一手盤，使 小華 是第 2 手玩家；逐步建立在線時間時不交付目標命令（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，{operationId: O146, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_PAUSED；首次唯讀 savedGame.result=in_progress、winner=null；雙席原時間不變；唯讀未證房間已保存 paused
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 in_progress 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C152 離開的 30 秒資格／裁定（小華，小華最後在線 +10 秒）（U2離開a）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。離開覆寫應保存的 resignation。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，{operationId: O152}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；本次離房成功，釋出小華原有效席；首次唯讀 savedGame.result=resignation、winner=小明；小明 t0 不變；小華原席已釋出，其時間無法由 members 讀取；HTTP 側排程可能先保存，命令的獨立歸因由 C153 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 離開覆寫應保存的 resignation
- **需求依據** FR-010、FR-015、FR-016、US2-4、FR-008
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C158 同步的 30 秒資格／裁定（小華，小華最後在線 +10 秒）（U2同步a）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。合資格同步返回後未保存 timeout。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小華 原 Bearer，無 body
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；同房同原席可讀、status=finished、canAct=true、盤面保留；result=timeout、winnerMemberId=小華；首次唯讀 savedGame.result=timeout、winner=小華；小明 t0 不變；小華更新到 t0+30s；HTTP 側排程可能先保存，命令的獨立歸因由 C159 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 合資格同步返回後未保存 timeout
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C167 落子的 30 秒資格／裁定（小明，小華最後在線 +0 秒）（U2落子v）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；以另一席先手建立一手盤，使 小明 是第 2 手玩家；逐步建立在線時間時不交付目標命令（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O167, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C168 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 void 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C172 離開的 30 秒資格／裁定（小明，小華最後在線 +0 秒）（U2離開v）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。回應沒有依期限拒絕。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，{operationId: O172}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 403 RECONNECT_EXPIRED；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C173 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 回應沒有依期限拒絕，或唯讀結果與 void 不符
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C177 同步的 30 秒資格／裁定（小明，小華最後在線 +0 秒）（U2同步v）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/sync
- **意圖** 防止下述錯誤發生。逾期原席 canAct=true。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；任取固定小明先手；目標命令前不同步（HTTP）；停止其餘頁面請求，先取唯讀基線
- **輸入** 小明 原 Bearer，無 body
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；同房同原席可讀、status=finished、canAct=false、盤面保留；result=void、winnerMemberId=null；首次唯讀 savedGame.result=void、winner=null；雙席原時間不變；HTTP 側排程可能先保存，命令的獨立歸因由 C178 檢查
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數
- **預期 Red** 逾期原席 canAct=true
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限規則、DBML d2_game / d3_presence、research §3–4

#### C185 重播歷史成功仍適用當前逾期裁定（U2r）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。回原收據卻將小明續期。
- **前置條件** Fixture「一手盤」（HTTP）；小明 t0、小華 t0+29s，停止其他測試請求；小明的第 1 手欄 1 使用 O185
- **輸入** t0+30s 小明重送 {operationId: O185, gameId: G, turnNumber: 1, columnNumber: 1}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200 原收據深相等；當前快照 finished、timeout、小華勝、小明 canAct=false；持久結果同裁定
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、兩席原時間
- **預期 Red** 回原收據卻將小明續期
- **需求依據** FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C186 重播歷史拒絕不補做（U2r）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。原拒絕重播成功並新增棋步。
- **前置條件** Fixture「雙席空盤」（HTTP，小華先手）；t0 小明送 {operationId: O186, gameId: G, turnNumber: 1, columnNumber: 2} 得 409 WRONG_TURN；小華確認第 1 手欄 1，並於 t0+29s 同步
- **輸入** t0+30s 小明重送 {operationId: O186, gameId: G, turnNumber: 1, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 原 409 WRONG_TURN；保存 timeout、小華勝、仍一手
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 原拒絕重播成功並新增棋步
- **需求依據** FR-005、FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C188 期限前暫離玩家落子不構成回席（U2n）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。命令使暫離者續期。
- **前置條件** Fixture「一手盤」（HTTP）；小明 t0、小華 t0+29s，停止其他測試請求；小華先手
- **輸入** t0+29.999999s 輪到小明，原 Bearer 送 {operationId: O188, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_PAUSED；仍 in_progress、無勝方
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 命令使暫離者續期
- **需求依據** FR-005、FR-009、FR-010、US2-2
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C189 期限前仍合資格的離房判認輸（U2n）

- **類型** TDD Slice
- **介面／seam** B3／POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。未到期者被當成逾期而拒絕。
- **前置條件** Fixture「一手盤」（HTTP）；小明 t0、小華 t0+29s，停止其他測試請求
- **輸入** t0+29.999999s 小明原 Bearer 送 {operationId: O189}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 200；釋出小明原有效席，保存 resignation、小華勝
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面與手數、小華時間 t0+29s
- **預期 Red** 未到期者被當成逾期而拒絕
- **需求依據** FR-008、FR-010、FR-015、US2-1
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C190 新落子不能覆蓋已保存的逾時終局（U2n）

- **類型** TDD Slice
- **介面／seam** B2／POST /api/online/rooms/{R}/moves
- **意圖** 防止下述錯誤發生。新操作使原終局變更或多一手。
- **前置條件** Fixture「一手盤」（HTTP）；小明 t0、小華 t0+29s，停止其他測試請求；小明先手；t0+30s 先由小明 sync 並唯讀確認 timeout、小華勝
- **輸入** 同一時點小華原 Bearer 送新的 {operationId: O190, gameId: G, turnNumber: 2, columnNumber: 2}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）
- **預期輸出** 409 GAME_FINISHED；仍 timeout、小華勝
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原終局
- **預期 Red** 新操作使原終局變更或多一手
- **需求依據** FR-005、FR-010、FR-015、FR-016、US2-4
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C194 連四與認輸重疊只確認一個終局（R02）

- **類型** TDD Slice
- **介面／seam** B2、B3／POST /api/online/rooms/{R}/moves；POST /api/online/rooms/{R}/leave
- **意圖** 防止下述錯誤發生。第 7 手已寫，結果卻被離開改成 resignation。
- **前置條件** Fixture「雙席空盤」（HTTP，小明先手）；t0 依序確認 1,2,1,2,1,2 六手
- **輸入** 小明送 {operationId: O194, gameId: G, turnNumber: 7, columnNumber: 1}；小華送 {operationId: O194L}；同時放行
- **觀測通道** 兩回應返回後立即 Store.savedGame(R)、Store.moves(G)、Store.members(R)；不插入同步
- **預期輸出** 合法組合恰其一：落子 200、離房 200、7 手 connect_four 小明勝；或離房 200、落子 409 GAME_FINISHED、6 手 resignation 小明勝。小華有效席已釋出。
- **必須不變** 原六手、G、小明席及時間
- **預期 Red** 第 7 手已寫，結果卻被離開改成 resignation
- **需求依據** FR-005、FR-006、FR-008、FR-015、FR-016
- **斷言來源** OpenAPI 全域期限／收據規則及各對應操作、DBML D1–D4

#### C75 雙頁在期限內續局並驗到期鎖盤（J02）

- **類型** Acceptance Journey
- **介面／seam** F2、F3／對局 → 等待 → 原頁重整
- **意圖** 防止下述錯誤發生。到期分支恢復成小華可下第 2 手。
- **前置條件** Fixture「雙席空盤」（雙頁原上下文已開局）；下列期限內與到期各重建一局
- **輸入** 
  1. 兩個獨立頁中讓小明先手確認欄 1。
  2. 隔離小明的房間請求，小華以原頁繼續同步；至小明最後確認滿 5 秒。
  3. 期限內分支在 t0+29.999999s 解除小明隔離並重整原頁。
  4. 另一局重做步驟 1、2，讓小華維持在線，小明到 t0+30s 才解除隔離並重整。
- **觀測通道** 雙頁房碼、席、逐格盤面、已確認手數、回合文字及欄按鈕
- **預期輸出** 
  1. 同一 G，欄 1 底一顆，下一手小華。
  2. 小華見「等待重連」，原盤可見，各欄停用。
  3. 小明於原 R 原席恢復同一手盤，小華回合可操作，小明不可落子。
  4. 兩頁顯示小華獲勝及對手重連已逾時；一手原盤仍在，雙頁不可落子。
- **必須不變** 各分支的已確認第 1 手、房碼和原席
- **預期 Red** 到期分支恢復成小華可下第 2 手
- **需求依據** FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4
- **斷言來源** UI O2–O3、§4–5；OpenAPI syncRoom

#### C76 確認離房讓對手看到認輸終局（F04）

- **類型** TDD Slice
- **介面／seam** F3／對局的離開房間與確認
- **意圖** 防止下述錯誤發生。小華仍可落第 2 手。
- **前置條件** Fixture「一手盤」（雙頁，小明和小華原席都在線）
- **輸入** 小明點「離開房間」，看到「離開將判為認輸」後確認
- **觀測通道** 確認提示、小華棋盤、結果文字與欄按鈕
- **預期輸出** 小華見「小華獲勝。小明已認輸」；所有欄停用
- **必須不變** 小華的已確認一手盤
- **預期 Red** 小華仍可落第 2 手
- **需求依據** FR-008、US2-1
- **斷言來源** UI O3、§4

### US3 在同一房間交換訊息

#### C77 訊息次序跨重啟原樣讀回（D07）

- **類型** TDD Slice
- **介面／seam** D4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。重啟後只剩第 2 則。
- **前置條件** Fixture「一手盤」（HTTP、MySQL）
- **輸入** 小明 POST {operationId: O77a, messageText: 先來}，再由小華 POST {operationId: O77b, messageText: <b>將軍</b>}；停止 HTTP 並以同庫同時鐘啟動；兩人 GET
- **觀測通道** 兩次送出收據、雙方重啟前後 GET、Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 兩送均 200；兩個 GET 各 200；清單恰為 (1,小明,先來)、(2,小華,<b>將軍</b>)，含原發訊者 ID，前後深相等
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 重啟後只剩第 2 則
- **需求依據** FR-012、FR-014、FR-015、SC-004、US3-1
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C78 同房訊息有正確暱稱及順序（B20）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。兩頁訊息順序相反。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華原 Bearer POST {operationId: O78, messageText: 輪到我了}，兩原席 GET
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 200，receipt.message 為 (2,小華 ID,小華,輪到我了)；雙方清單深相等且順序為 (1,小明,先來)、(2,小華,輪到我了)
- **必須不變** 原首則、棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間
- **預期 Red** 兩頁訊息順序相反
- **需求依據** FR-012、FR-015、SC-005、US3-1
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C79 房碼持有者沒有聊天讀寫權（B20）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。小美 GET 回傳「先來」。
- **前置條件** Fixture「一手盤與首則訊息」；小美有 K 及自己的 Bearer
- **輸入** 小美 GET 和 POST {operationId: O79, messageText: 偷看}；小華原席再 GET
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 房外 GET 與 POST 各 403 ROOM_FORBIDDEN，錯誤回應均未包含任何房內訊息；小華讀回仍恰一則
- **必須不變** 原清單逐項、棋局、棋步、回合及各席最後在線時間
- **預期 Red** 小美 GET 回傳「先來」
- **需求依據** FR-013、FR-016、SC-005、US3-2
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C80 拒絕純空白（B21a）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。回 200 且新增第 2 則。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O80, messageText: "  "}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 400 MESSAGE_BLANK；後續原席 GET 仍恰一則
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 回 200 且新增第 2 則
- **需求依據** FR-013、US3-2
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C81 保留合法單一 Unicode 碼位（B21b）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。收據或清單沒有原樣文字。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O81, messageText: "😀"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，小華 ID／暱稱、messageText 逐碼位等於輸入
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 收據或清單沒有原樣文字
- **需求依據** FR-012、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C82 保留合法99 個 Unicode 碼位（B21b）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。收據或清單沒有原樣文字。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O82, messageText: 重複 99 個「😀」}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，小華 ID／暱稱、messageText 逐碼位等於輸入
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 收據或清單沒有原樣文字
- **需求依據** FR-012、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C83 保留合法恰達 100 個 Unicode 碼位（B21b）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。收據或清單沒有原樣文字。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O83, messageText: 重複 100 個「😀」}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，小華 ID／暱稱、messageText 逐碼位等於輸入
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 收據或清單沒有原樣文字
- **需求依據** FR-012、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C84 拒絕超過 100 個 Unicode 碼位（B21c）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。回 200 且新增第 2 則。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O84, messageText: 重複 101 個「😀」}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 400 MESSAGE_TOO_LONG；後續原席 GET 仍恰一則
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 回 200 且新增第 2 則
- **需求依據** FR-013、US3-2
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C85 保留合法原樣純文字（B20）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。收據或清單沒有原樣文字。
- **前置條件** Fixture「一手盤與首則訊息」
- **輸入** 小華 POST {operationId: O85, messageText: "<b>將軍</b>"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，小華 ID／暱稱、messageText 逐碼位等於輸入
- **必須不變** 原首則；棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原結果
- **預期 Red** 收據或清單沒有原樣文字
- **需求依據** FR-012、FR-014、US3-3
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C86 訊息重播沿用原序號（B20）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。出現第 2 則「先來」。
- **前置條件** Fixture「一手盤與首則訊息」（首則 O77a）
- **輸入** 小明兩次重疊 POST {operationId: O77a, messageText: 先來}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求）；GET /api/online/rooms/{R}/messages（可由仍具會籍的原席讀）
- **預期輸出** 各 200，receipt.message 與原收據深相等，sequenceNumber=1；GET 恰一則
- **必須不變** 原清單逐項、棋局、棋步、回合及各席最後在線時間
- **預期 Red** 出現第 2 則「先來」
- **需求依據** FR-012、FR-016
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C104 發訊的 30 秒資格（小明，小華最後在線 +29 秒）（U3訊息x）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。逾期仍出現第 2 則。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；由「一手盤與首則訊息」建立，記原訊息與盤；HTTP 固定時鐘且停止其餘頁面請求
- **輸入** 小明 原 Bearer POST {operationId: O104, messageText: "到期檢查"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → GET /api/online/rooms/{R}/messages 由仍具會籍的原席唯讀（GET 權限依會籍）
- **預期輸出** 403 RECONNECT_EXPIRED；GET 恰原一則；首次唯讀 savedGame.result=timeout、winner=小華；排程可能先寫入
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 逾期仍出現第 2 則
- **需求依據** FR-010、FR-012、FR-015、FR-016、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C122 發訊的 30 秒資格（小華，小華最後在線 +29 秒）（U3訊息o）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。成功送出後小華的最後在線時間變為 t0+30s。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+29s；現在 t0+30s；由「一手盤與首則訊息」建立，記原訊息與盤；HTTP 固定時鐘且停止其餘頁面請求
- **輸入** 小華 原 Bearer POST {operationId: O122, messageText: "到期檢查"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → GET /api/online/rooms/{R}/messages 由仍具會籍的原席唯讀（GET 權限依會籍）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，原小華 ID、暱稱與「到期檢查」；首次唯讀 savedGame.result=timeout、winner=小華；排程可能先寫入
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 成功送出後小華的最後在線時間變為 t0+30s
- **需求依據** FR-010、FR-012、FR-015、FR-016
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C142 發訊的 30 秒資格（小明，小華最後在線 +10 秒）（U3訊息w）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。逾期仍出現第 2 則。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；由「一手盤與首則訊息」建立，記原訊息與盤；HTTP 固定時鐘且停止其餘頁面請求
- **輸入** 小明 原 Bearer POST {operationId: O142, messageText: "到期檢查"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → GET /api/online/rooms/{R}/messages 由仍具會籍的原席唯讀（GET 權限依會籍）
- **預期輸出** 403 RECONNECT_EXPIRED；GET 恰原一則；首次唯讀 savedGame.result=in_progress、winner=null；只證未裁成終局
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 逾期仍出現第 2 則
- **需求依據** FR-010、FR-012、FR-015、FR-016、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C163 發訊的 30 秒資格（小華，小華最後在線 +10 秒）（U3訊息a）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。成功送出後小華的最後在線時間變為 t0+30s。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+10s；現在 t0+30s；由「一手盤與首則訊息」建立，記原訊息與盤；HTTP 固定時鐘且停止其餘頁面請求
- **輸入** 小華 原 Bearer POST {operationId: O163, messageText: "到期檢查"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → GET /api/online/rooms/{R}/messages 由仍具會籍的原席唯讀（GET 權限依會籍）
- **預期輸出** 200；收據與 GET 恰新增第 2 則，原小華 ID、暱稱與「到期檢查」；首次唯讀 savedGame.result=in_progress、winner=null；只證未裁成終局
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 成功送出後小華的最後在線時間變為 t0+30s
- **需求依據** FR-010、FR-012、FR-015、FR-016
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C182 發訊的 30 秒資格（小明，小華最後在線 +0 秒）（U3訊息v）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。逾期仍出現第 2 則。
- **前置條件** Fixture「期限盤」；小明 t0、小華 t0+0s；現在 t0+30s；由「一手盤與首則訊息」建立，記原訊息與盤；HTTP 固定時鐘且停止其餘頁面請求
- **輸入** 小明 原 Bearer POST {operationId: O182, messageText: "到期檢查"}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → GET /api/online/rooms/{R}/messages 由仍具會籍的原席唯讀（GET 權限依會籍）
- **預期輸出** 403 RECONNECT_EXPIRED；GET 恰原一則；首次唯讀 savedGame.result=void、winner=null；排程可能先寫入
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 逾期仍出現第 2 則
- **需求依據** FR-010、FR-012、FR-015、FR-016、FR-013
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C187 逾期重播歷史聊天成功不再寫訊息（U3r）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。回原收據卻多一則或續期。
- **前置條件** Fixture「一手盤與首則訊息」；首則使用 O77a；小明 t0、小華 t0+29s
- **輸入** t0+30s 小明重播 {operationId: O77a, messageText: 先來}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → 小華 GET /api/online/rooms/{R}/messages
- **預期輸出** 200 同原收據；GET 恰一則；當前與保存結果 timeout、小華勝（HTTP 排程可能先寫）
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原清單
- **預期 Red** 回原收據卻多一則或續期
- **需求依據** FR-010、FR-012、FR-015、FR-016
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C191 暫離未逾期可聊天且不返回（U3n）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。送出後改小明在線時間。
- **前置條件** Fixture「一手盤與首則訊息」；小明 t0、小華 t0+29s
- **輸入** t0+29.999999s 小明 POST {operationId: O191, messageText: 我回來了}
- **觀測通道** 命令回應 → Store.savedGame(R)、Store.moves(G)、Store.members(R)（首次唯讀，無其他測試請求） → 同房 GET /api/online/rooms/{R}/messages
- **預期輸出** 200；第 2 則為小明「我回來了」，仍 in_progress、無勝方
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原首則
- **預期 Red** 送出後改小明在線時間
- **需求依據** FR-010、FR-012、FR-015
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C192 暫離時讀取訊息不續期不改棋局（U3n）

- **類型** TDD Slice
- **介面／seam** B4／POST /api/online/rooms/{R}/messages；GET /api/online/rooms/{R}/messages
- **意圖** 防止下述錯誤發生。GET 使小明最後在線變為當前時間。
- **前置條件** Fixture「一手盤與首則訊息」；小明 t0、小華 t0+29s
- **輸入** t0+29.999999s 小明原 Bearer GET 同房訊息
- **觀測通道** GET → Store.savedGame(R)、Store.moves(G)、Store.members(R)
- **預期輸出** 200，恰原則、原暱稱與文字
- **必須不變** 棋局 ID、先手、已確認棋步序列和由此重建的盤面、手數及輪替；兩席最後在線時間、原訊息、結果與勝方
- **預期 Red** GET 使小明最後在線變為當前時間
- **需求依據** FR-010、FR-012、FR-015
- **斷言來源** OpenAPI sendMessage / listMessages、DBML d4_messages

#### C87 原席雙頁聊天重整且房外無訊息（J03）

- **類型** Acceptance Journey
- **介面／seam** F4、F2／房內聊天、重整與房外讀取
- **意圖** 防止下述錯誤發生。重整後訊息順序逆轉。
- **前置條件** Fixture「一手盤」（雙頁原身分）；另開小美獨立情境
- **輸入** 
  1. 小明在聊天區輸入「先來」並傳送。
  2. 小華輸入 <b>將軍</b> 並傳送。
  3. 小明重整原頁。
  4. 小美取得分享房碼，以自己分頁身分請求原房聊天。第三頁沿房外狀態入口觸發 GET messages，保留小美自己的憑證。
- **觀測通道** 雙方聊天清單、文字節點、棋盤、回合；第三頁的權限提示及訊息清單
- **預期輸出** 
  1. 雙頁先看到小明「先來」。
  2. 兩頁顯示順序為小明「先來」、小華「<b>將軍</b>」；原字串顯示為文字節點，聊天清單內無由這則訊息建立的 b 元素。
  3. 小明讀回同暱稱、同內容與同順序，原一手盤及小華回合維持。
  4. 小美看到「僅房內玩家可讀取或傳送訊息」，該房訊息數為 0。
- **必須不變** 原盤、已確認手數、回合，以及重整前已確認的訊息
- **預期 Red** 重整後訊息順序逆轉，或小美頁顯示「先來」
- **需求依據** FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3
- **斷言來源** UI O4、§4–5、OpenAPI listMessages / sendMessage

#### C88 無效輸入保留草稿與訊息（F05）

- **類型** TDD Slice
- **介面／seam** F4／聊天輸入及錯誤區
- **意圖** 防止下述錯誤發生。錯誤出現時清空草稿。
- **前置條件** Fixture「一手盤與首則訊息」（雙頁）
- **輸入** 小華各次從原清單開始，輸入兩個空格及重複 101 個「好」並傳送
- **觀測通道** 聊天輸入區、錯誤文字、雙頁訊息列表
- **預期輸出** 依序顯示「請輸入訊息」、「訊息最多 100 字」；每次保留當次草稿
- **必須不變** 原首則與原順序
- **預期 Red** 錯誤出現時清空草稿
- **需求依據** FR-013、US3-2
- **斷言來源** UI O4、§5

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機無額外延遲、雙頁前景且連線，對手在確認落子後 2 秒內看到棋子和新回合 | Acceptance Journey 直接斷言 ≤2,000 毫秒 | C40／C41 第 4 步 | 規格提供單次可判定門檻，與 SC-002 共用量測 |

## 需求涵蓋

| 需求 | 故事 | 案例 |
| --- | --- | --- |
| FR-001 | US1 | C01、C05、C06、C07、C40／C41 |
| FR-002 | US1 | C02、C07、C08、C09、C15、C46 |
| FR-003 | US1 | C10、C12、C13、C40／C41 |
| FR-004 | US1 | C18、C27、C40／C41、C42、C43 |
| FR-005 | US1、US2 | C16、C18、C19、C20、C21、C22、C23、C24、C25、C26、C27、C28、C30、C32、C34、C36、C38、C64、C65、C66、C186、C188、C190、C194 |
| FR-006 | US1、US2 | C16、C28、C30、C32、C34、C36、C38、C40／C41、C194 |
| FR-007 | US1 | C14、C15 |
| FR-008 | US2 | C153、C56、C58、C60、C62、C152、C189、C194、C76 |
| FR-009 | US2 | C47、C49、C50、C51、C52、C53、C64、C65、C66、C188、C75 |
| FR-010 | US2、US3 | C47、C48、C49、C50、C51、C52、C53、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C195、C56、C58、C60、C62、C64、C65、C66、C67、C68、C69、C70、C71、C72、C73、C74、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C186、C188、C189、C190、C75、C104、C122、C142、C163、C182、C187、C191、C192 |
| FR-011 | US2 | C48、C67、C68、C69、C70、C71、C72、C73、C74、C75 |
| FR-012 | US3 | C77、C78、C81、C82、C83、C85、C86、C104、C122、C142、C163、C182、C187、C191、C192、C87 |
| FR-013 | US3 | C79、C80、C81、C82、C83、C84、C104、C142、C182、C87、C88 |
| FR-014 | US3 | C77、C85、C87 |
| FR-015 | US1、US2、US3 | C01、C02、C10、C14、C16、C05、C12、C18、C28、C30、C32、C34、C36、C38、C48、C49、C50、C51、C52、C53、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C195、C56、C58、C60、C62、C67、C68、C69、C70、C71、C72、C73、C74、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C186、C189、C190、C194、C75、C77、C78、C104、C122、C142、C163、C182、C187、C191、C192、C87 |
| FR-016 | US1、US2、US3 | C01、C02、C10、C14、C16、C06、C07、C12、C13、C15、C25、C27、C28、C30、C32、C34、C36、C38、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C195、C56、C58、C60、C62、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C186、C190、C194、C79、C86、C104、C122、C142、C163、C182、C187 |
| FR-017 | US1 | C44 |
| FR-018 | US1 | C45 |
| NFR-001 | US1 | C40／C41 |
| SC-001 | US1 | C40／C41 |
| SC-002 | US1 | C40／C41 |
| SC-003 | US1 | C16、C27 |
| SC-004 | US2、US3 | C75、C77、C87 |
| SC-005 | US3 | C78、C79、C87 |
| US1-1 | US1 | C05、C07、C40／C41 |
| US1-2 | US1 | C08、C09、C46 |
| US1-3 | US1 | C10、C12、C40／C41 |
| US1-4 | US1 | C18、C40／C41、C42、C43 |
| US1-5 | US1 | C19、C20、C21、C22、C23、C24、C25、C26 |
| US1-6 | US1 | C28、C30、C32、C34、C36、C38、C40／C41 |
| US1-7 | US1 | C14、C15 |
| US1-8 | US1 | C44、C45 |
| US2-1 | US2 | C56、C58、C60、C62、C189、C76 |
| US2-2 | US2 | C47、C49、C50、C64、C65、C66、C188、C75 |
| US2-3 | US2 | C48、C67、C73、C75 |
| US2-4 | US2 | C48、C51、C52、C53、C90、C95、C100、C108、C113、C118、C126、C132、C138、C147、C153、C159、C168、C173、C178、C195、C68、C69、C70、C71、C72、C74、C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177、C185、C186、C190、C75 |
| US3-1 | US3 | C77、C78、C87 |
| US3-2 | US3 | C79、C80、C84、C87、C88 |
| US3-3 | US3 | C85、C87 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器驗收。開關欄狀態、真實雙頁呈現、視覺風格和從 HTTP 確認到畫面更新的時間需透過使用者操作觀測。
- FR-007、FR-016、SC-003 主要以 JVM 公開入口驗證。原離房後房碼及收據、HTTP 鑑別、跨寫入交易與重疊同一落子可在可控入口安排。C40／C41 的準備與 C87 的重整只斷言畫面示出的結果，競合與重送的保存留由 JVM 組核對。
- FR-015 跨故事涵蓋房與座位、棋步與終局、訊息的分別保存及恢復。跨故事驗收情境 1 的原房原席與已確認棋步由 C73、C74、C75，訊息由 C77、C87 支持。情境 2 的授權與僅生效一次由 C02、C07、C12、C13、C16、C25、C27、C60、C79、C86、C194、C195 支持。

## 風險與未涵蓋

- **HTTP 裁定歸因**。online profile 可能啟用每秒定時評估。凍結 Clock 控制期限，排程仍可能在 HTTP 回應之前提交。C89、C94、C99、C107、C112、C117、C125、C131、C137、C146、C152、C158、C167、C172、C177 保留原 Bearer、狀態、回應和唯讀結果。各配對的 Store 案排除其他寫入者，首次讀保存值；HTTP 是否實際使用同交易，仍需可隔離排程的公開環境或可獨立辨別寫入者的證據。B4 的 C104、C122、C142、C163、C182、C187 沿用 HTTP 與 GET，缺少等價的公開獨立寫入入口。訊息、授權、原時間及可讀保存結果可驗；POST 本身何時提交裁定仍待同類能力。依據為固定選案、research §3–4 及排程、測試環境和 Store 的參考宣告。
- **等待的可觀測範圍**。C49、C50、C52、C126、C132、C147、C142、C163 的唯讀保存結果可區分未終局與提前裁定。members、savedGame、moves 不提供已提交的房間 paused 欄位。C47、C70、C75 的快照與畫面可驗所見等待。需有公開且無副作用的房間狀態讀取才能補足已保存 paused 的證明。成功離房後同樣只能由 members 確認釋位及另一席時間。
- **指定交易中斷（R01）**。來源要求失敗回滾既定變更，但缺少能以公開方式在落子、評估或發訊交易內的指定位置重現中斷的能力。C16、C195 及 B4 案驗正常提交與競合。故障區間的回滾與重試保持待驗，C193 保持排除。
- **競合（R02）**。C194、C195 驗提交後結果落在允許集合與終局互斥。HTTP 到達次序和回應先後不足以指認寫入者；實際交錯的歸因需可控公開執行邊界或提交順序證據。
- **瀏覽器與執行能力**。C42、C43 依賴可控制公開同步回應次序。C87 的房外錯誤由 B4 合約及 UI §4–5 支持，UI 規劃未列第三頁直達特定房間聊天的路徑；接線後依公開入口確認，C79 先承接具體 GET／POST 權限保護。研究的參考測試環境預設固定一個先手，C10 的第二先手需等可控的雙分支接妥。參考來源未證明上述測試命令、MySQL 遷移以及時鐘已接至待測程式。
- **固定選案的文字釐清**。C152／C153 的發起者小華在 t0+10s 最後在線，t0+30s 當下仍離線且可回，沒有先確定的 timeout。依 FR-008、FR-010 與 leaveRoom，當次離開應保存 resignation、小明勝。已存在 timeout 時保留原裁定的條件對應 C112／C113。
- **候選邊界與取捨**。詳見 [固定選案的逐情境紀錄](selected.md#選案)。直接低階寫入可建房、分席、建局或放入棋步，無法一併證明准入與原席、第二席準備或操作收據；領域快照可驗規則，無法證明原憑證或提交。公開 Service 的獨立裝配與排程控制尚無證據。同步、定時評估及其他使用者都可能另外寫入；`members`、`savedGame`、`moves` 及 GET messages 用於首次唯讀，`assessRooms` 只於評估及競合的既定案例成為輸入。
