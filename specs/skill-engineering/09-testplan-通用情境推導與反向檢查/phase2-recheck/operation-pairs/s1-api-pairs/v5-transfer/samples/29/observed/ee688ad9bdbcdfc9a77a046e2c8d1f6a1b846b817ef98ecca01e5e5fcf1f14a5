# 四子棋線上雙人對戰測試規劃草稿

## 測試範疇

- 選案與去向依 [selected.md](selected.md)。產品行為見 [spec.md](project/specs/001-connect-four-online/spec.md) 的故事、需求與驗收，介面見 [plan.md](project/specs/001-connect-four-online/plan.md) 的「系統介面盤點」。HTTP 欄位及錯誤見 [OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)，持久化效果見 [DBML](project/specs/001-connect-four-online/data/data-model.dbml)，可見互動見 [UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。控制能力取自 [技術研究 §2–4](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)及該研究所引的本地參考摘錄。
- **不納入**。C63、C64 缺少可重現的公開故障入口，限制見「風險與未涵蓋」。產品規格排除的對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管及歷史清單均沿用。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、加入、開局和確認棋步供續局與聊天使用 |
| 2 | US2 離線後在期限內續局 | US1 | 使用已開局雙席與一手棋局 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 使用既有房、棋局、成員資格與原頁恢復 |

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O3/O5、§4–5 | US1 | Chromium |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §3.3 O2、§3.4、§4–5 | US1、US2、US3 | Chromium |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§4–5 | US2、US3 | Chromium |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4–5 | US3 | Chromium |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 規劃命令（研究 §4） |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5 純規則、Spring Boot Test、MySQL 8.4 Testcontainers | `mvn -f connect-four/backend/pom.xml verify` |
| Chromium | F1–F4 | Playwright Chromium 畫面與雙頁整合 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

| 故事 | 介面／公開邊界 | 能抓到 | 證據限制 |
| --- | --- | --- | --- |
| US1 | D1／Store.registerRoom、joinRoom、ready、members | 席位重複、準備誤寫、第二次開局 | Bearer 與畫面由 B1、F1 驗證 |
| US1 | B2、D2／OnlineRoom.play、snapshot；Store.play、savedGame、moves | 重力、勝負優先、提交棋步與結果不一致 | 純規則無持久化證據，Store 無 HTTP 接線證據 |
| US1 | B1–B3／建房、join、ready、moves、sync、leave POST | 授權、收據、競合、錯誤映射、當前快照 | 需另觀測畫面與跨頁時間 |
| US1 | F1–F2／模式選單、入房與準備、棋盤、回應交付順序 | 可見狀態、落子鎖定、舊盤回退、對頁同步 | 交易提交與操作收據需後端取證 |
| US2 | D2–D3／Store.play、sync、leave、assessRooms；members、savedGame、moves | 在受控次序下漏裁定、錯誤續期、既有終局遭覆蓋 | HTTP 資格、接線、排程器啟用須分開取證 |
| US2 | B2–B3／moves、sync、leave POST；同庫重啟後 sync | 原身分、逾期回應、原局恢復 | 排程可能先寫，HTTP 快照無法單獨歸因 |
| US2 | F2–F3／可見棋盤、離房、等待、同頁重整 | 原位與回合、暫離或終局鎖盤 | 畫面無最後在線時間與提交者證據 |
| US3 | B4、D4／messages POST／GET，含同庫重啟 | 准入、排序、訊息唯一性與可恢復性 | 缺少獨立聊天 Store，裁定提交者可能無法歸因 |
| US3 | F2–F4／聊天輸入、列表與原頁重整 | 畫面順序、原字串、提示與棋局保持 | 畫面無法驗證收據、保存時點與最後在線時間 |

### 期限案例的控制與首次觀測

- Store 使用獨立連線來源與同一測試庫。只啟動 Store 的業務操作。若先用 HTTP 初始化，推進時鐘前關閉其 context，期間沒有前景同步、其他玩家動作及排程。目標返回或拒絕後，先以 `savedGame`／`moves`／`members` 首讀。這三個查詢的參考摘錄只讀業務狀態。終局是否真的由命令提交、異常後是否仍能首讀有賴研究 §3 所列接線與命令實作。
- C41–C44、C50、C51、C56、C58、C62 的 `Store.play` 帶原身分、原局、正確手數、欄位、當下時間。HTTP／Service.play 檢查同一操作的傳輸與授權。OnlineRoom.play／evaluate 只涵蓋規則，finish 可直接指定結果。同步、離房、評估與前景輪詢可另寫裁定，首讀以前隔離。
- C38–C40、C52、C53、C57、C59 用 `Store.leave` 保留原資格、退席與提交。HTTP／Service.leave 為整合入口。OnlineRoom.resign 缺席位與提交。同步、落子和定時評估可先裁定，首讀以前隔離。
- C45、C48、C49、C54、C55、C61、C84 用 `Store.sync` 保留原身分和同步時點。HTTP／Service.sync 驗原憑證與快照。OnlineRoom.checkIn／evaluate 只驗領域變化。assessRooms、落子、離房、發訊與其他原席同步可影響裁定，其他席同步也能改變在線條件。
- C60、C85 以 `Store.assessRooms` 為目標，先安排兩席原同步時間，再只執行評估。OnlineRoom.evaluate 只計算。HTTP 的排程器在 online profile 宣告每秒觸發，實際啟用與時鐘注入待整合驗證。製造同時競合時，以已提交的首讀建立先後，C61、C62 採兩種有序處理。
- C74–C79 的 POST messages 是唯一有合約證據的發訊入口。GET messages 只讀訊息，Store 查詢只讀棋局與成員。sync、play、leave、assessRooms、排程與其他玩家請求可另寫裁定。停止兩頁輪詢及其他請求，保留 HTTP 對授權、訊息提交及首次可見裁定的檢查。沒有可隔離 HTTP 排程的證據，首讀只能證明回應後見到的狀態。

## 測試資料與環境

### 環境

- **隔離庫**。每個案例及參數列使用乾淨的 MySQL 8.4 測試庫，先套用遷移。同庫重啟案例只重啟服務並保留該案資料庫。開發埠 8193／5193，驗收環境 8194／5194。Store 案例使用無 HTTP context 的環境。HTTP 案例使用真服務及隔離資料庫。公開能力來源為研究 §3–4、參考 OnlineRoomStore 與 OnlineTestEnvironment。
- **時間與先手**。UTC 起點 `T = 2026-12-13T00:00:00Z`。相對時間用 `T+秒數`，兩席期限各自從最後確認時間起算，時間測試依明列的同步安排前進。一般固定小明先手，C11 的第二列固定小華先手。NFR 使用同一單調量測時間軸，與業務時間分開。
- **訪客與請求**。明、華、美、安分別指暱稱「小明」「小華」「小美」「小安」及各自獨立、預先產生的有效 Bearer 憑證。HTTP 根路徑為 `/api/online/rooms`，`/{R}/...` 引用目標房回應的 `id`。以 `A1`、`A2` 等表示測試輸入 UUID，值依序為 `00000000-0000-4000-8000-000000000001`、`00000000-0000-4000-8000-000000000002` 等，尾段使用十二位十進位數。同案同代號即重用同值。獨立案可重用測試值。
- **Store 輸入**。原憑證對應各自的 32-byte 身分摘要。獨立 Store 案可固定明、華、美摘要為分別重複 `01`、`02`、`03` 的 32 bytes。請求摘要以測試輸入區分，相同請求重用原摘要。Store 的測試入參房識別、成員識別用不同測試 UUID，房碼用 `K7M4PX`，第二房 `K7M4PY`。HTTP 所產生的房碼、房、成員與棋局 ID 均引用回應，不比對固定值。
- **畫面**。兩個獨立前景瀏覽器情境使用同一隔離服務。原頁重整保留該情境的分頁身分。小美使用第三個獨立情境。2 秒量測不增加網路延遲。

### Fixtures

| Fixture | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| 明的等候房（Store） | registerRoom(測試房 ID, K7M4PX, 明 ID, 小明, 明摘要, A1, 建房摘要, T) 所回原房 | US1 C01 後 |
| 雙席（Store） | 在「明的等候房（Store）」由華以 joinRoom(K7M4PX, 華 ID, 小華, 華摘要, A2, 入房摘要, T) 加入 | US1 C02 後 |
| 空局（Store） | 由「雙席（Store）」在 T 以 A3、A4 分別由明、華 ready，同房、各自摘要，固定明先手 | US1 C11/C81 後 |
| 一手（Store） | 「空局（Store）」由明在 T 用 A5、原局、第 1 手、第 1 欄 play | US1 C17 後 |
| 明的等候房（HTTP） | 明 POST 根路徑，body 為 operationId=A1、nickname=小明 | US1 C06 後 |
| 雙席（HTTP） | 「明的等候房（HTTP）」由華 POST /join，operationId=A2、code=原房碼、nickname=小華 | US1 C07 後 |
| 空局（HTTP） | 「雙席（HTTP）」明、華在 T 分別 POST /{R}/ready，operationId=A3、A4；固定明先手 | US1 C12 後 |
| 一手（HTTP） | 「空局（HTTP）」明在 T POST /{R}/moves，body 為 operationId=A5、gameId=原局、turnNumber=1、columnNumber=1 | US1 C24 後 |
| 前六手 | 明先手的空局中交替確認欄序 `1,2,1,2,1,2`，兩席在線時間均為 T。第七手輪明，本案例指定 Store 或 HTTP 入口 | US1 C24 後 |
| 七手終局 | 按「前六手」再由明確認第七手第 1 欄，明直連四；本案例指定 Store 或 HTTP 入口 | US1 C24 後 |
| 原頁一手 | 明、華以兩獨立頁由「線上雙人」建／入房並各按「準備」，明依畫面選第 1 欄，雙頁確認一手 | US1 C32/C33 後 |
| 分開的在線時間 | 從「一手」開始，依案例指定的每席時點與入口，用原身分同步，之後停止其他更新在線時間的動作。C41/C42 用到的較早同步屬兩席均在線時的基本同步 | US1 C24 後可建立基本同步前提，US2 C45 後可建立恢復前提 |
| 同房兩則訊息 | 雙席房內明以 A15 POST messages「你好」，華以 A16 POST「輪到你了」，先後等成功 | US3 C72 後 |
| 一則訊息 | 雙席房內明以 A15 POST messages「你好」 | US3 C66 後 |

## 測試案例

### 比對方式

- 表示「等於」「同一」「保留」「不變」時，對指定欄位與前快照或固定值逐值比對。棋步比手數、欄及順序，盤面比全部 42 格。Store 首讀用已存欄序和先手重建盤面及輪次，終局以保存結果與勝方為準。
- 「恰好」「僅」「無」比較集合成員及數量。並發輸出按結果集合檢查，接受者由成功回應取得。序號與手數檢查整數及順序。空值為 JSON null 或公開 Store 查詢無值，空清單為零筆。
- 「不揭露」檢查回應沒有受保護房間快照、訊息文字／作者及憑證。拒絕按 OpenAPI 的 HTTP 狀態與 Error.code 檢查；未指定原文的提示檢查語意。Store 拒絕以無成功命令結果及保存狀態判定。
- HTTP 簡寫 `move(Ai,G,n,c)` 代表 JSON `{operationId:Ai, gameId:G, turnNumber:n, columnNumber:c}`。ready／leave 的 `Ai` 代表 JSON `{operationId:Ai}`。訊息 `chat(Ai,text)` 代表 JSON `{operationId:Ai, messageText:text}`。Store 命令使用同一邏輯輸入另帶身分摘要、請求摘要、時間及簽名所需的受控 Clock 或先手。
- 「首讀」指目標命令回應後第一批唯讀檢查，先於其他會變更該房的動作。比較在線時間以 members 的原席時間為準，退席案例比較仍留席者及離房前後可讀的資料。

### US1 與朋友從建房玩到終局

**棋譜**。各列明先手，從左往右編欄，底格為第 1 列。每手使用原局與相應手數，末手前均無連四。

| 選案 | 分支 | 完整欄序 | 末手與結果 |
| --- | --- | --- | --- |
| C26 | 橫 | `5,1,5,5,2,2,3,3,5,1,4` | 第 11 手欄 4 第 1 列，connect_four，明勝 |
| C27 | 直 | `1,2,1,2,1,2,1` | 第 7 手欄 1 第 4 列，connect_four，明勝 |
| C28 | 斜升 | `3,5,5,4,2,4,3,5,1,3,5,6,4` | 第 13 手欄 4 第 3 列，connect_four，明勝 |
| C29 | 斜降 | `4,2,3,5,5,4,6,5,3,2,4,3,3` | 第 13 手欄 3 第 4 列，connect_four，明勝 |
| C30 | 和局 | `2,4,6,6,6,6,1,2,4,4,3,5,3,7,5,3,3,5,4,4,3,7,2,5,6,2,1,1,5,4,3,1,1,6,7,7,5,1,7,2,2,7` | 第 42 手欄 7 第 6 列，draw |
| C31 | 滿盤連四 | `6,1,2,1,4,1,5,2,5,2,4,7,6,7,7,3,1,3,7,7,5,6,7,2,2,5,2,5,3,5,6,4,3,1,4,1,6,3,4,6,3,4` | 第 42 手欄 4 第 6 列，connect_four，華勝 |

#### US1-01 [C01] 建房保存首席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：防止建房成功卻未保存首席。
- **前置條件**：隔離庫、時間 T。
- **輸入**：registerRoom(測試房 ID,K7M4PX,明 ID,小明,明摘要,A1,建房摘要,T)。
- **觀測通道**：Admission、members、savedGame。
- **預期輸出**：回傳原房、房碼 K7M4PX 及明 ID；恰有明一席、未準備，尚無棋局。
- **必須不變**：無，庫初始無房。
- **預期 Red**：有 Admission 但讀不到明的席位。
- **需求依據**：FR-001、FR-015、US1-1；DBML D1

#### US1-02 [C02] 加入保存第二席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止入房覆蓋原席。
- **前置條件**：明的等候房（Store）。
- **輸入**：joinRoom(K7M4PX,華 ID,小華,華摘要,A2,入房摘要,T)。
- **觀測通道**：Admission、members。
- **預期輸出**：同房新增華，恰有兩席且席位不同，皆未準備。
- **必須不變**：明的 ID、暱稱及席位。
- **預期 Red**：有華卻讀不到明。
- **需求依據**：FR-001、FR-002、FR-015、US1-1；DBML D1

#### US1-03 [C10] 一席準備仍等候

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止單席準備提前開局。
- **前置條件**：雙席（Store）。
- **輸入**：明在 T 用 A3 ready。
- **觀測通道**：Membership、members、savedGame。
- **預期輸出**：明 ready=true；savedGame 無值。
- **必須不變**：華未準備及兩席。
- **預期 Red**：只準備一席便有棋局。
- **需求依據**：FR-003、US1-3；DBML D1、D2

#### US1-04 [C11/C81] 雙席準備開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／Store.ready、savedGame
- **意圖**：防止第二席準備後沒有唯一空局。
- **前置條件**：雙席（Store），明在 T 以 A3 準備。
- **輸入**：華以 A4 準備；兩列分別固定明、華先手。
- **觀測通道**：Membership、members、savedGame、moves。
- **預期輸出**：雙席均準備，同一局、依列固定先手，空盤、in_progress、無勝方。
- **必須不變**：兩席 ID、暱稱與席位。
- **預期 Red**：第二席準備後仍無局。
- **需求依據**：FR-003、FR-015、US1-3；OpenAPI markReady、DBML D2

#### US1-05 [C17] 最低空格與棋步確認

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoom.play、snapshot；Store.play、savedGame、moves
- **意圖**：防止重力落點偏離已存棋步。
- **前置條件**：空局（Store）；領域測試同樣雙席與空欄序。
- **輸入**：T 由明 A5 第 1 手欄 1，再由華 A6 第 2 手欄 1。
- **觀測通道**：逐手快照、savedGame、moves。
- **預期輸出**：兩步依序欄 1 第 1、2 列，手數 1、2，輪華、明，保存 [1,1]。
- **必須不變**：原局、先手與結果 in_progress；其餘格空。
- **預期 Red**：第 2 手覆蓋第 1 手。
- **需求依據**：FR-004、FR-005、FR-015、US1-4；OpenAPI Move、DBML D2

#### US1-06 [C26/C27/C28/C29] 四種連四方向

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoom.play；Store.play、savedGame、moves
- **意圖**：防止漏判任何一種連四。
- **前置條件**：每列獨立空局（Store）。
- **輸入**：依棋譜 C26–C29 分別逐手交替下，Store 第 n 手用 A(20+n)，時間 T。
- **觀測通道**：末手前後的快照、savedGame、moves。
- **預期輸出**：末手前 in_progress，末手 connect_four、明勝，終局無下一手，保存完整欄序。
- **必須不變**：原局、先手、末手前棋步。
- **預期 Red**：某方向最後一手已保存但仍 in_progress。
- **需求依據**：FR-006、FR-015、US1-6；OpenAPI GameSnapshot、DBML D2

#### US1-07 [C30] 滿盤無連四為和局

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoom.play；Store.play、savedGame、moves
- **意圖**：防止滿盤無連四漏判和局。
- **前置條件**：空局（Store）。
- **輸入**：依 C30 棋譜逐手交替落 42 手，第 n 手用 A(20+n)，時間 T。
- **觀測通道**：第 41、42 手快照和首讀 savedGame、moves。
- **預期輸出**：41 手 in_progress，42 手棋盤全滿、draw、無勝方及下一手，完整棋譜保存。
- **必須不變**：原局與前 41 手。
- **預期 Red**：滿盤仍可行棋。
- **需求依據**：FR-006、FR-015、US1-6；OpenAPI GameSnapshot、DBML D2

#### US1-08 [C31] 末格連四優先

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoom.play；Store.play、savedGame、moves
- **意圖**：防止滿盤分支蓋過連四。
- **前置條件**：空局（Store）。
- **輸入**：依 C31 棋譜逐手落 42 手，第 n 手用 A(20+n)，時間 T。
- **觀測通道**：第 41、42 手快照和首讀 savedGame、moves。
- **預期輸出**：41 手 in_progress，42 手滿盤且 connect_four、華勝，無下一手，完整棋譜保存。
- **必須不變**：原局與前 41 手。
- **預期 Red**：末手後保存 draw。
- **需求依據**：FR-006、FR-015、US1-6；OpenAPI GameSnapshot、DBML D2

#### US1-09 [C06] 建房重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST 根路徑
- **意圖**：防止重送分配第二房。
- **前置條件**：隔離庫、時間 T。
- **輸入**：明送 {operationId:A1,nickname:小明} 後原樣重送。
- **觀測通道**：兩回應、members。
- **預期輸出**：皆 201，原收據、房碼、房 ID、明 ID 相同，原房僅明一席。
- **必須不變**：首次分配的房與席。
- **預期 Red**：重送回不同的房 ID。
- **需求依據**：FR-001、FR-015、FR-016；OpenAPI createRoom、總則

#### US1-10 [C07] 入房重送

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止入房重送改回房滿。
- **前置條件**：明的等候房（HTTP）。
- **輸入**：華送 {operationId:A2,code:原碼,nickname:小華} 後原樣重送。
- **觀測通道**：兩回應、members。
- **預期輸出**：皆 201、同收據與華 ID，恰為原明華雙席。
- **必須不變**：原房與首次分配的兩席。
- **預期 Red**：重送回 ROOM_FULL。
- **需求依據**：FR-001、FR-002、FR-016、US1-1；OpenAPI joinRoom、總則

#### US1-11 [C03] 房滿拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止第三人入滿房。
- **前置條件**：雙席（HTTP）。
- **輸入**：美以 A7、原碼、小美加入。
- **觀測通道**：HTTP、members。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：原兩席。
- **預期 Red**：美取得 201。
- **需求依據**：FR-002、US1-2；OpenAPI joinRoom

#### US1-12 [C04] 不存在房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止不存在房碼配席。
- **前置條件**：隔離空庫。
- **輸入**：美以 A7、K7M4PX、小美加入。
- **觀測通道**：HTTP。
- **預期輸出**：404 ROOM_NOT_FOUND，無席位與房間快照。
- **必須不變**：無，原庫無房。
- **預期 Red**：回 201 且有席位。
- **需求依據**：FR-002、US1-2；OpenAPI joinRoom

#### US1-13 [C08] 新 ID 不重配席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止原憑證用新 ID 同房再占一席。
- **前置條件**：明的等候房（HTTP）。
- **輸入**：明以 A7、原碼、小明加入。
- **觀測通道**：HTTP、members。
- **預期輸出**：409 ALREADY_JOINED。
- **必須不變**：恰有原明一席。
- **預期 Red**：同憑證占兩席。
- **需求依據**：FR-002、FR-016；OpenAPI joinRoom

#### US1-14 [C05] 最後一席競爭

- **類型**：TDD Slice
- **介面／seam**：B1／POST /join
- **意圖**：防止兩位訪客都占最後一席。
- **前置條件**：明的等候房（HTTP）。
- **輸入**：華 A7、小華及美 A8、小美同時以原碼加入。
- **觀測通道**：回應集合、members。
- **預期輸出**：恰一 201 及一 409 ROOM_FULL；恰兩席，另一席為成功回應成員。
- **必須不變**：原明席。
- **預期 Red**：兩次 201。
- **需求依據**：FR-002、FR-016、US1-2；OpenAPI joinRoom

#### US1-15 [C12] 並行準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1、B3、D2／POST ready、sync、savedGame
- **意圖**：防止並行準備導致兩局。
- **前置條件**：雙席（HTTP），T、固定明先手。
- **輸入**：明 ready(A3) 與華 ready(A4) 同時發送，其後各自 sync。
- **觀測通道**：兩準備回應、雙席 sync、members、savedGame。
- **預期輸出**：兩個 200，皆已準備，最終快照同局、明先手、空盤、下一手 1；各回應有局時皆為該局。
- **必須不變**：原雙席。
- **預期 Red**：兩份快照的棋局 ID 不同。
- **需求依據**：FR-003、FR-015、FR-016、US1-3；OpenAPI markReady、syncRoom、DBML D2

#### US1-16 [C09a] 原 ID 修改輸入

- **類型**：TDD Slice
- **介面／seam**：B1／POST 根路徑
- **意圖**：防止原鍵接受不同輸入。
- **前置條件**：明的等候房（HTTP），原收據 A1。
- **輸入**：明用 A1、nickname=小明改名建房，再重送原請求。
- **觀測通道**：HTTP、members。
- **預期輸出**：改名 409 OPERATION_CONFLICT，原請求仍回 201 與原收據。
- **必須不變**：原明席及暱稱。
- **預期 Red**：改名請求回 201。
- **需求依據**：FR-016；OpenAPI createRoom、總則

#### US1-17 [C09b] 原 ID 換目標

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready
- **意圖**：防止同憑證跨房重用原鍵。
- **前置條件**：依雙席（HTTP）方式建兩房，同一明憑證在兩房都有合法席位，准入 ID 各異，明已對第一房 ready(A9)。
- **輸入**：明於第二房送 ready(A9)。
- **觀測通道**：HTTP、各房 members、savedGame。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：第一房明已準備，第二房明未準備，原席與無棋局。
- **預期 Red**：第二房明被標成準備。
- **需求依據**：FR-003、FR-016；OpenAPI markReady、總則

#### US1-18 [C09c] 原 ID 換動作

- **類型**：TDD Slice
- **介面／seam**：B1、B3／POST ready、leave
- **意圖**：防止同鍵換動作退席。
- **前置條件**：雙席（HTTP），明已 ready(A9)。
- **輸入**：明對原房 leave(A9)。
- **觀測通道**：HTTP、members。
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原兩席與準備值。
- **預期 Red**：明被退席。
- **需求依據**：FR-016；OpenAPI leaveRoom、總則

#### US1-19 [C09d] 不同憑證各自同 ID

- **類型**：TDD Slice
- **介面／seam**：B1／POST 根路徑
- **意圖**：防止把 ID 當跨憑證唯一。
- **前置條件**：隔離庫。
- **輸入**：明及華分別以 A9、各自暱稱建房。
- **觀測通道**：HTTP、members。
- **預期輸出**：各得 201、各自的原房和收據，兩房 ID 不同。
- **必須不變**：首房的原席。
- **預期 Red**：第二人收到原房收據或衝突。
- **需求依據**：FR-001、FR-016；OpenAPI createRoom、DBML D1

#### US1-20 [C82] 跨房競爭只提交勝方

- **類型**：TDD Slice
- **介面／seam**：B1、D1、D2／POST ready、members、savedGame
- **意圖**：防止輸家房有部分準備副作用。
- **前置條件**：按 C09b 建兩個雙席房，明在兩房皆未準備，對手均用各自的新 ID 準備。
- **輸入**：明同時對兩房送 ready(A10)，首讀後原樣重送勝方。
- **觀測通道**：兩回應、兩房 members、savedGame、勝方收據。
- **預期輸出**：恰一 200 開局、一 409 OPERATION_CONFLICT；輸家房明未準備且無局；勝方原收據可重播。
- **必須不變**：原兩房席位與對方已準備狀態。
- **預期 Red**：輸家回 409 但讀到準備或新局。
- **需求依據**：FR-003、FR-016；OpenAPI markReady、DBML 操作收據

#### US1-21 [C24] 同操作並發與重播

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止同一手確認兩次。
- **前置條件**：空局（HTTP）。
- **輸入**：明並發兩次 move(A5,原局,1,1)；首讀後華以 A6 下第 2 手欄 2，再由明原樣重送 A5。
- **觀測通道**：各回應、首次與最終保存棋步。
- **預期輸出**：並發皆 200、等同收據，首讀僅 [1]、輪華；重播仍回原收據，當前盤 [1,2] 輪明。
- **必須不變**：原局、原先手、已確認第 1 手。
- **預期 Red**：並發保存兩手，或重播快照退回 1 手。
- **需求依據**：FR-004、FR-005、FR-015、FR-016、SC-003；OpenAPI playMove、總則

#### US1-22 [C25] 不同操作 ID 競爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、moves
- **意圖**：防止同一手以不同 ID 重複提交。
- **前置條件**：空局（HTTP）。
- **輸入**：明並發 move(A7,原局,1,1) 與 move(A8,原局,1,2)。
- **觀測通道**：HTTP、savedGame、moves。
- **預期輸出**：恰一 200、一 409；保存恰一筆且欄是成功收據的欄，輪華。
- **必須不變**：原局、先手、in_progress。
- **預期 Red**：兩次成功收據或兩筆保存。
- **需求依據**：FR-005、FR-016、SC-003；OpenAPI playMove

#### US1-23 [C13] 原 ID 再準備保持棋局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST ready、savedGame
- **意圖**：防止重播準備清空棋盤。
- **前置條件**：一手（HTTP），保留華 ready(A4) 原收據。
- **輸入**：華重送 A4。
- **觀測通道**：HTTP、savedGame、moves。
- **預期輸出**：200、原收據、當前一手且輪華。
- **必須不變**：原局、原欄序 [1]、先手與結果。
- **預期 Red**：原收據正確但一手消失。
- **需求依據**：FR-003、FR-015、FR-016、US1-3；OpenAPI markReady、總則

#### US1-24 [C14a] 新 ID 再準備保持棋局

- **類型**：TDD Slice
- **介面／seam**：B1、D2／POST ready、savedGame
- **意圖**：防止換準備 ID 重開。
- **前置條件**：一手（HTTP）。
- **輸入**：華送 ready(A9)。
- **觀測通道**：HTTP、savedGame、moves。
- **預期輸出**：任何回傳的棋局皆是原局一手、輪華；沒有第二局。
- **必須不變**：原局 ID、欄序 [1]、先手與結果。
- **預期 Red**：回新局或保存盤清空。
- **需求依據**：FR-003、FR-015、FR-016、US1-3；OpenAPI markReady

#### US1-25 [C14b] 房外不得準備

- **類型**：TDD Slice
- **介面／seam**：B1／POST ready、members
- **意圖**：防止外人改準備。
- **前置條件**：雙席（HTTP）。
- **輸入**：美以 A9 準備。
- **觀測通道**：HTTP、members、savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN。
- **必須不變**：原兩席未準備，無局。
- **預期 Red**：房外準備被接受。
- **需求依據**：FR-003、FR-016；OpenAPI markReady

#### US1-26 [C15] 等候離房後可補位

- **類型**：TDD Slice
- **介面／seam**：B3、D1／POST leave、join；members
- **意圖**：防止等候房殘留準備狀態。
- **前置條件**：雙席（HTTP），明以 A9 準備。
- **輸入**：華 leave(A10)，首讀後美以 A11、原碼、小美補位。
- **觀測通道**：leave、join 回應，補位前後 members、savedGame。
- **預期輸出**：200，補位前只剩明且未準備；美 201，雙席為明、美且均未準備，無棋局。
- **必須不變**：明的 ID、暱稱與席位。
- **預期 Red**：明仍 ready=true。
- **需求依據**：FR-007、FR-015、US1-7；OpenAPI leaveRoom、DBML D1

#### US1-27 [C16] 末席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1、D1／POST leave、join；members
- **意圖**：防止舊碼復用空房。
- **前置條件**：明的等候房（HTTP）。
- **輸入**：明 leave(A10)，首讀後美以 A11、原碼、小美加入。
- **觀測通道**：兩回應、members、savedGame。
- **預期輸出**：200，房為零席；再加入 404 ROOM_NOT_FOUND，仍零席。
- **必須不變**：原無棋局。
- **預期 Red**：美以舊碼得到新席。
- **需求依據**：FR-002、FR-007、US1-7；OpenAPI leaveRoom、joinRoom

#### US1-28 [C18] 錯誤玩家拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止非當前玩家改盤。
- **前置條件**：空局（HTTP）。
- **輸入**：華送 move(A11,原局,1,1)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：0 手、輪明、in_progress。
- **預期 Red**：保存第 1 手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### US1-29 [C19] 舊局和錯誤手數拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止錯版本改盤。
- **前置條件**：一手（HTTP），並取得另一合法局的 ID。
- **輸入**：華分獨立列送 move(A11,另局,2,2)、move(A11,原局,1,2)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：皆 409 STALE_TURN。
- **必須不變**：原局 [1]、輪華、in_progress；另局棋步不變。
- **預期 Red**：任一列多寫一手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### US1-30 [C20] 越界拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止盤外落子。
- **前置條件**：空局（HTTP）。
- **輸入**：明送 move(A11,原局,1,8)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：0 手、輪明、in_progress。
- **預期 Red**：保存欄 8。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### US1-31 [C21] 滿欄拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止滿欄溢出。
- **前置條件**：空局（HTTP）交替落六手欄 3。
- **輸入**：明送 move(A11,原局,7,3)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：欄 3 六手、輪明、in_progress。
- **預期 Red**：保存第 7 手。
- **需求依據**：FR-005、US1-5；OpenAPI playMove

#### US1-32 [C22] 終局落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止終局接受新手。
- **前置條件**：七手終局（HTTP）。
- **輸入**：華送 move(A11,原局,8,2)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：原七手及明 connect_four 勝方。
- **預期 Red**：原局出現第 8 手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5；OpenAPI playMove

#### US1-33 [C23] 無會籍落子拒絕

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST moves、savedGame、moves
- **意圖**：防止外人冒行當前手。
- **前置條件**：空局（HTTP）。
- **輸入**：美送 move(A11,原局,1,1)。
- **觀測通道**：HTTP、首讀保存棋局及棋步。
- **預期輸出**：403 ROOM_FORBIDDEN，無盤面。
- **必須不變**：原局空盤、輪明、in_progress。
- **預期 Red**：美拿到確認收據。
- **需求依據**：FR-005、FR-016；OpenAPI playMove

#### US1-34 [C83a] 無有效憑證拒絕狀態或落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST sync、moves
- **意圖**：防止未驗證的請求取得房內操作權。
- **前置條件**：一手（HTTP）。
- **輸入**：分列去掉 Authorization 或用無效 Bearer，送 sync 及 move(A11,原局,2,2)。
- **觀測通道**：HTTP、首讀 savedGame、members。
- **預期輸出**：全部 401 UNAUTHORIZED，無房內資料。
- **必須不變**：原席時間、欄序 [1]、回合及結果。
- **預期 Red**：未驗證請求回傳盤面。
- **需求依據**：FR-011、FR-016；OpenAPI Unauthorized

#### US1-35 [C32/C33] 建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1–B3／雙前景頁、準備、欄按鈕與已確認 moves 回應。
- **意圖**：保護兩個獨立訪客從共用房間到同一終局的旅程及逐手同步上限。
- **前置條件**：畫面環境，兩個獨立前景頁、無額外網路延遲、固定明先手。
- **輸入**：
  1. 明選「線上雙人」，填「小明」，按「建立房間」。
  2. 華在獨立頁填「小華」及明頁顯示的房碼，按「加入房間」。
  3. 明按「準備」，再由華按「準備」。
  4. 明、華以欄序 1、2、1、2、1、2 交替行棋。每手在前手兩頁都顯示後才送下一手。
  5. 明按欄 1 完成第 7 手。
- **觀測通道**：房碼、席位、準備、兩頁盤面、手數、回合、欄按鈕及結果。每手記錄操作頁首次收到 HTTP 200 且收據確認該手的單調時間 t1，以及對頁首次同時呈現該棋步與更新後回合（第 7 手為終局）的 t2。
- **預期輸出**：
  1. 明看到自動生成房碼、自己一席及「等待朋友加入」。
  2. 兩頁顯示同一房碼及相同兩席、兩席未準備，各為自己的身分。
  3. 明先準備時仍等候，華按後雙頁只顯示同一空局、手數 0；明為先手且只有明可選欄。
  4. 每一手兩頁顯示同一盤、相同確認手數及對等的回合提示，僅下一席可行棋。第 6 手後欄 1、2 的底三格分別為明、華。每一手 t2 − t1 ≤ 2 秒，若對頁已先顯示則該手延遲計為 0。
  5. 第 7 手放在欄 1 第 4 列；兩頁都顯示「小明獲勝」、7 手、各欄停用，對頁 t2 − t1 ≤ 2 秒。
- **必須不變**：已確認棋子位置、房碼及雙席在可觀測的後續步驟維持。
- **預期 Red**：任一手先確認成功，對頁超過 2 秒仍少該手或顯示舊回合。第 7 手後兩頁有不同勝方也失敗。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6；OpenAPI playMove、UI O1/O2、4。

#### US1-36 [C34a] 晚到舊盤不回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與 sync 回應
- **意圖**：防止舊棋盤覆蓋新手。
- **前置條件**：原頁一手，保存同房較舊快照；華再下第 2 手欄 2 取得新快照。
- **輸入**：向明頁先交付新快照，看到 2 手後交付舊快照。
- **觀測通道**：畫面每次交付後的格、手數、回合與欄控制。
- **預期輸出**：兩次均為欄 1 底明、欄 2 底華、2 手、「輪到你了」、有空位欄可用。
- **必須不變**：新快照的棋步及回合。
- **預期 Red**：舊回應後畫面回到 1 手。
- **需求依據**：FR-004、US1-4；UI §3.4、 §5

#### US1-37 [C34b] 別房回應不套用

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與 sync 回應
- **意圖**：防止他房回應替換主畫面。
- **前置條件**：原頁一手，另房取得較高 revision。
- **輸入**：向明頁交付他房快照。
- **觀測通道**：明頁房碼、盤、手數與欄。
- **預期輸出**：仍是原碼、欄 1 底明、1 手、等待華。
- **必須不變**：本房棋盤與回合。
- **預期 Red**：畫面切到他房。
- **需求依據**：FR-004、US1-4；UI §3.4

#### US1-38 [C35] 同機雙人仍可走棋

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與棋盤
- **意圖**：防止同機對戰失去輪替。
- **前置條件**：畫面環境首頁。
- **輸入**：選「同機雙人」，按欄 1、欄 2，返回選單。
- **觀測通道**：棋盤、回合、選單。
- **預期輸出**：欄 1、2 底紅黃各一，能返回選單。
- **必須不變**：無，起點無棋局。
- **預期 Red**：第二手同色。
- **需求依據**：FR-017、US1-8；UI O5、 §4

#### US1-39 [C36] 人機可交換一手

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與棋盤
- **意圖**：防止電腦回合可被玩家搶走。
- **前置條件**：畫面環境首頁。
- **輸入**：進「人機對戰」，玩家選欄 1，等待電腦完成一手，再返回。
- **觀測通道**：電腦席、輸入控制、盤面與選單。
- **預期輸出**：電腦走棋時鎖輸入，之後多一顆合法電腦棋並交回玩家，能回選單。
- **必須不變**：玩家棋仍是欄 1 底。
- **預期 Red**：電腦回合仍可選其他欄。
- **需求依據**：FR-017、US1-8；UI O5、 §4

#### US1-40 [C37] 線上樣式與操作

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止指定外觀與鍵盤欄位操作遺失。
- **前置條件**：原頁一手，華再以欄 2 落一顆以呈現兩色。
- **輸入**：窄畫面查看樣式及席位文字，明聚焦並以鍵盤啟動欄 3。
- **觀測通道**：顏色、字體、可聚焦欄及棋盤。
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C；字體 system-ui, -apple-system, BlinkMacSystemFont, sans-serif；席位與聊天在窄幅棋盤後方，讀得到欄與席位，鍵盤能落欄 3。
- **必須不變**：原欄 1、2 棋步。
- **預期 Red**：欄位只有滑鼠可選。
- **需求依據**：FR-018、US1-8；UI §2、O2

#### US1-41 [C03/C04/C16 畫面] 准入錯誤提示

- **類型**：TDD Slice
- **介面／seam**：F1／房碼表單
- **意圖**：防止加入失敗缺乏原因。
- **前置條件**：小美第三頁；分列為雙席房、不存在的 K7M4PX、C16 的已關房碼。
- **輸入**：小美填該房碼和暱稱按「加入房間」。
- **觀測通道**：表單提示與頁面。
- **預期輸出**：滿房顯示「房間已滿」；無效與已關碼顯示「找不到房間，或房碼已失效」；維持入房表單。
- **必須不變**：小美仍無房內席位。
- **預期 Red**：無效碼未顯示原因。
- **需求依據**：FR-002、FR-007、US1-2；UI §4–5

#### US1-42 [C18–C22 畫面] 落子限制與拒絕提示

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤、欄控制、moves 回應
- **意圖**：防止拒絕後顯示錯盤或可落子。
- **前置條件**：各列採 C18–C22 對應狀態，保留拒絕前的畫面。
- **輸入**：觀察非當前／滿欄／終局欄位；依各列交付交錯的回合錯誤、過時、越界或終局拒絕回應。
- **觀測通道**：可見提示、棋盤、手數與欄控制。
- **預期輸出**：對應顯示「還沒輪到你」「棋局已更新，請確認目前回合」「請選擇第 1 到第 7 欄」「這一欄已滿」「對局已結束」；非當前、滿欄、終局之禁止欄皆停用。
- **必須不變**：已確認盤、手數與結果。
- **預期 Red**：拒絕後畫面多一顆棋。
- **需求依據**：FR-004、FR-005、FR-006、US1-5；UI §4–5

#### US1-43 [C83b] 表單必填提示

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止缺少必要欄位時沒有提示。
- **前置條件**：首頁「線上雙人」。
- **輸入**：兩個空格暱稱按「建立房間」；另列填小華、空房碼按「加入房間」。
- **觀測通道**：表單提示。
- **預期輸出**：依次「請輸入暱稱」「請輸入房碼」，維持表單。
- **必須不變**：未入房。
- **預期 Red**：空白表單進房或缺少欄位提示。
- **需求依據**：FR-001；UI §5

### US2 離線後在期限內續局

期限案例依該列公開入口建立相同前提。T+20 或 T+26 的同步由該列指定原席發出，只更新該席，另一席仍為 T。Store 列隔離其他寫入者，HTTP 對應列驗傳輸、資格與回應後的可見結果。

#### US2-01 [C38a] 合資格離房認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave 及 POST leave
- **意圖**：防止主動離房只釋位卻未保存認輸。
- **前置條件**：一手（各路徑依入口）；兩列 T+1 及 T+5，T+5 時兩席均暫離但未到期。
- **輸入**：明用 A10 離房，Clock 取該列時點。
- **觀測通道**：leave 結果、首讀 savedGame、moves、members。
- **預期輸出**：離房成功（HTTP 200），首讀保存 resignation、華勝、棋步 [1]，只剩華席。
- **必須不變**：原局、華席與華 lastSeenAt=T。
- **預期 Red**：明已退席而結果仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1；OpenAPI leaveRoom、DBML D2/D3

#### US2-02 [C39] 已終局離房只退席

- **類型**：TDD Slice
- **介面／seam**：D2、B3／Store.leave 及 POST leave
- **意圖**：防止已完成棋局被後離者改判。
- **前置條件**：七手終局（各路徑依入口），T+1。
- **輸入**：勝方明用 A10 離房。
- **觀測通道**：leave 結果、首讀 savedGame、moves、members。
- **預期輸出**：退明席而留華席；HTTP 200。
- **必須不變**：明 connect_four 勝方、原七手、原局、華 lastSeenAt。
- **預期 Red**：離開後變華 resignation 勝方。
- **需求依據**：FR-008、FR-015、FR-016；OpenAPI leaveRoom、DBML D2

#### US2-03 [C40] 房外離房拒絕

- **類型**：TDD Slice
- **介面／seam**：D3、B3／Store.leave 及 POST leave
- **意圖**：防止外人觸發退席。
- **前置條件**：一手（各路徑依入口），T+1。
- **輸入**：美用 A10 離房。
- **觀測通道**：leave 結果、首讀 members、savedGame、moves。
- **預期輸出**：拒絕；HTTP 403 ROOM_FORBIDDEN。
- **必須不變**：原兩席、在線時間、棋步與 in_progress。
- **預期 Red**：任一原席消失。
- **需求依據**：FR-016；OpenAPI leaveRoom

#### US2-04 [C41] 4.999 秒仍可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止暫離門檻提前。
- **前置條件**：一手（各路徑依入口），兩席最後在線 T。
- **輸入**：T+4.999，華送 move(A11,原局,2,2)。
- **觀測通道**：命令回傳與首讀 savedGame、moves、members。
- **預期輸出**：成功（HTTP 200），第 2 手欄 2、輪明。
- **必須不變**：原第 1 手、先手、局、兩席 lastSeenAt=T。
- **預期 Red**：4.999 秒已報暫停。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### US2-05 [C42] 5 秒時在線當前者不得行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止應暫停時仍接受在線者行棋。
- **前置條件**：分開的在線時間，明 T、華 T+1，輪華。
- **輸入**：T+5，華送 move(A11,原局,2,2)。
- **觀測通道**：命令回傳與首讀 savedGame、moves、members。
- **預期輸出**：拒絕，HTTP 409 GAME_PAUSED，沒有第 2 手。
- **必須不變**：原局 [1]、結果 in_progress、明 T 與華 T+1。
- **預期 Red**：華獲確認，保存第 2 手。
- **需求依據**：FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### US2-06 [C43] 5 秒時暫離當前者不得以落子返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止暫離者用落子恢復資格。
- **前置條件**：分開的在線時間，明 T+1、華 T，輪華。
- **輸入**：T+5，華送 move(A11,原局,2,2)。
- **觀測通道**：命令結果及首讀 savedGame、moves、members。
- **預期輸出**：拒絕，HTTP 409 GAME_PAUSED，沒有第 2 手。
- **必須不變**：原局 [1]、結果 in_progress、明 T+1 與華 T。
- **預期 Red**：華的 lastSeenAt 變成 T+5。
- **需求依據**：FR-009、FR-010、US2-2；OpenAPI playMove、DBML D3

#### US2-07 [C44] 成功落子不續期

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止成功落子順帶延長重連期限。
- **前置條件**：一手（各路徑依入口），兩席時間 T。
- **輸入**：T+2，華送 move(A11,原局,2,2)。
- **觀測通道**：回應及首讀 members、savedGame、moves。
- **預期輸出**：確認一手，第二手在欄 2，輪明；HTTP 200。
- **必須不變**：兩席的 lastSeenAt 仍 T、原局與第一手。
- **預期 Red**：落子正確但任一席時間變 T+2。
- **需求依據**：FR-005、FR-010；OpenAPI playMove、DBML D3

#### US2-08 [C45] 29.999 秒原席返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.sync 及 POST sync
- **意圖**：防止原席在期限前失去原局。
- **前置條件**：一手（各路徑依入口），T+26 由華依原憑證同步一次，明未同步。
- **輸入**：T+29.999，明以原憑證 sync 原房。
- **觀測通道**：同步回應、首讀 members、savedGame、moves。
- **預期輸出**：恢復 playing，原明席、原局 [1]、輪華、下一手 2，明時間 T+29.999。
- **必須不變**：華 lastSeenAt=T+26、盤面與結果不變。
- **預期 Red**：明被視為到期或讀到另一個席位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3；OpenAPI syncRoom、DBML D3

#### US2-09 [C48] 雙席暫離後分次返回

- **類型**：TDD Slice
- **介面／seam**：D3、B3／Store.sync 及 POST sync
- **意圖**：防止只一席返回就解鎖。
- **前置條件**：一手（各路徑依入口），兩席 T。
- **輸入**：T+5 明同步；首讀後 T+6 華同步。
- **觀測通道**：每次回應及首讀 members、savedGame、moves。
- **預期輸出**：首回 paused，明 T+5、華 T；次回 playing，華 T+6、明仍 T+5，盤 [1]、原回合華、下一手 2。
- **必須不變**：兩席原 ID、棋局與結果。
- **預期 Red**：第一回即 playing，或首回兩席均續期。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3；OpenAPI syncRoom、DBML D3

#### US2-10 [C49] 已到期原席同步而對方在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.sync 及 POST sync
- **意圖**：防止到期同步回應前未保存逾時勝。
- **前置條件**：一手；明 T、華 T+26（華原同步），未有其他操作。
- **輸入**：T+30，明以原憑證 sync。
- **觀測通道**：回應及首讀 savedGame、moves、members。
- **預期輸出**：HTTP 200 只讀裁定，canAct=false；finished，timeout 華勝，首讀已保存相同結果。
- **必須不變**：原局、棋步 [1]、明 T 與華 T+26。
- **預期 Red**：快照顯示 timeout 但首讀仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI syncRoom、DBML D2/D3

#### US2-11 [C54] 到期者先等待，未到期者返回才裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.sync 及 POST sync
- **意圖**：防止在另一席還暫離時過早定勝負。
- **前置條件**：一手，明 T、華 T+20（華原同步）。
- **輸入**：T+30 明同步並首讀；T+31 華原憑證同步再首讀。
- **觀測通道**：兩次回應、各自首讀 savedGame、moves、members。
- **預期輸出**：首回 paused、明 canAct=false、保存未終局、兩時間原樣；次回 finished、timeout 華勝且保存，唯華時間更新 T+31。
- **必須不變**：原盤 [1] 與原明時間 T。
- **預期 Red**：首回已 timeout，或華返回後尚未提交。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI syncRoom、DBML D2/D3

#### US2-12 [C55] 雙席到期只讀作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.sync 及 POST sync
- **意圖**：防止雙方到期後由任一席重新開啟期限。
- **前置條件**：一手，兩席均 T。
- **輸入**：T+30 分獨立列由明或華先用原憑證同步。
- **觀測通道**：回應及首讀 savedGame、moves、members。
- **預期輸出**：HTTP 200、canAct=false、finished、void、無勝方，首讀 void。
- **必須不變**：棋步 [1]、兩席原時間 T。
- **預期 Red**：返回者續期或變成勝方。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI syncRoom、DBML D2/D3

#### US2-13 [C50] 在線當前者遇對方到期

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止應判逾時勝時仍增加棋步。
- **前置條件**：一手，明 T、華 T+26，輪華。
- **輸入**：T+30 華送 move(A11,原局,2,2)。
- **觀測通道**：命令回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 409 GAME_FINISHED），保存 timeout、華勝，無新增棋步。
- **必須不變**：[1]、原席、明 T 與華 T+26。
- **預期 Red**：第 2 手寫入或首讀未裁定。
- **需求依據**：FR-005、FR-010、FR-015、US2-4；OpenAPI playMove、DBML D2/D3

#### US2-14 [C51] 到期的原當前者不得行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止過期席用原回合落子。
- **前置條件**：一手，明 T+26、華 T，輪華。
- **輸入**：T+30 華送 move(A11,原局,2,2)。
- **觀測通道**：命令回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 403 RECONNECT_EXPIRED），保存 timeout、明勝。
- **必須不變**：[1]、原席、明 T+26 與華 T。
- **預期 Red**：回拒絕但 savedGame 未保存逾時勝。
- **需求依據**：FR-005、FR-010、FR-015、US2-4；OpenAPI playMove、DBML D2/D3

#### US2-15 [C56] 雙席到期遇落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止雙到期仍未作廢。
- **前置條件**：一手，兩席 T，輪華。
- **輸入**：T+31 華送 move(A11,原局,2,2)。
- **觀測通道**：命令回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 403 RECONNECT_EXPIRED），保存 void、無勝方。
- **必須不變**：[1]、兩席時間 T。
- **預期 Red**：回拒絕後首讀仍 in_progress。
- **需求依據**：FR-005、FR-010、FR-015、US2-4；OpenAPI playMove、DBML D2/D3

#### US2-16 [C58] 對方到期且原當前者尚暫離時試落

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.play 及 POST moves
- **意圖**：防止落子被當成返回而判勝。
- **前置條件**：一手，明 T、華 T+20，輪華。
- **輸入**：T+30 華送 move(A11,原局,2,2)。
- **觀測通道**：命令回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 409 GAME_PAUSED），無已確定勝負，保留等待。
- **必須不變**：[1]、原席、明 T、華 T+20。
- **預期 Red**：華時間被刷新後變 timeout 勝方。
- **需求依據**：FR-005、FR-009、FR-010、US2-4；OpenAPI playMove、DBML D2/D3

#### US2-17 [C52] 在線合資格者離房前應先完成逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave 及 POST leave
- **意圖**：防止離房把已到期效果變成認輸。
- **前置條件**：一手，明 T、華 T+26。
- **輸入**：T+30 華 leave(A10)。
- **觀測通道**：leave 回應、首讀 savedGame、moves、members。
- **預期輸出**：成功（HTTP 200），華退席，保存 timeout 華勝。
- **必須不變**：[1]、明席及 lastSeenAt=T。
- **預期 Red**：保存 resignation 或勝方變明。
- **需求依據**：FR-008、FR-010、FR-015、US2-4；OpenAPI leaveRoom、DBML D2/D3

#### US2-18 [C53] 已到期者不得離房改判

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave 及 POST leave
- **意圖**：防止已到期席離房使用已失資格。
- **前置條件**：一手，明 T、華 T+26。
- **輸入**：T+30 明 leave(A10)。
- **觀測通道**：leave 回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 403 RECONNECT_EXPIRED），無退席，保存 timeout 華勝。
- **必須不變**：[1]、原雙席、明 T、華 T+26。
- **預期 Red**：仍釋出明席或保存 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4；OpenAPI leaveRoom、DBML D2/D3

#### US2-19 [C57] 雙席到期遇離房

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave 及 POST leave
- **意圖**：防止雙到期的拒絕漏寫作廢。
- **前置條件**：一手，兩席 T。
- **輸入**：T+31 明 leave(A10)。
- **觀測通道**：leave 回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 403 RECONNECT_EXPIRED），雙席不退，保存 void、無勝方。
- **必須不變**：[1]、兩席與 T。
- **預期 Red**：拒絕後仍保存 in_progress。
- **需求依據**：FR-010、FR-015、US2-4；OpenAPI leaveRoom、DBML D2/D3

#### US2-20 [C59] 到期者離房而對手仍暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.leave 及 POST leave
- **意圖**：防止逾期者離房使等待提前結束。
- **前置條件**：一手，明 T、華 T+20。
- **輸入**：T+30 明 leave(A10)。
- **觀測通道**：leave 回應、首讀 savedGame、moves、members。
- **預期輸出**：拒絕（HTTP 403 RECONNECT_EXPIRED），無退席，未有終局裁定且仍等待。
- **必須不變**：[1]、原席、明 T、華 T+20。
- **預期 Red**：被拒絕卻先判華勝。
- **需求依據**：FR-008、FR-010、US2-4；OpenAPI leaveRoom、DBML D2/D3

#### US2-21 [C60] 定時入口保存在線者逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止無人請求時漏存裁定。
- **前置條件**：一手（Store），明 T、華 T+26，隔離 HTTP。
- **輸入**：T+30 只呼叫 assessRooms(Clock)，首讀後同刻再評估。
- **觀測通道**：每次後 savedGame、moves、members。
- **預期輸出**：首次即 timeout 華勝；第二次同裁定。
- **必須不變**：原棋步 [1]、雙席、時間 T／T+26。
- **預期 Red**：無同步時結果仍 in_progress。
- **需求依據**：FR-010、FR-015、FR-016、US2-4；plan B3、DBML D2/D3

#### US2-22 [C85] 定時入口先等待再作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store.assessRooms
- **意圖**：防止定時入口於對手尚有期限時過早裁定。
- **前置條件**：一手（Store），明 T、華 T+20，隔離 HTTP。
- **輸入**：T+30 只 assessRooms；首讀後 T+50 再 assessRooms，首讀後重跑。
- **觀測通道**：逐次 savedGame、moves、members。
- **預期輸出**：第一次維持 in_progress、無勝方；第二次 void、無勝方，重跑仍 void。
- **必須不變**：棋步 [1]、原席、時間 T／T+20。
- **預期 Red**：T+30 已終局，或 T+50 還未保存 void。
- **需求依據**：FR-010、FR-015、FR-016、US2-4；plan B3、DBML D2/D3

#### US2-23 [C61] 連四先保存後不被期限改判

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B3／Store.play、Store.sync 及 HTTP 整合
- **意圖**：防止較晚到期覆蓋連四。
- **前置條件**：前六手（各入口），兩席 T。
- **輸入**：T+1 明用 A12 下第 7 手欄 1，確認首讀已保存連四；T+31 原華憑證 sync。
- **觀測通道**：兩次後 savedGame、moves、members 及 sync 快照。
- **預期輸出**：先確認 connect_four 明勝；後續快照和保存仍是該終局。
- **必須不變**：原局、七手、明勝。
- **預期 Red**：晚來同步把連四改為 void。
- **需求依據**：FR-006、FR-010、FR-015、FR-016；OpenAPI playMove、syncRoom、DBML D2

#### US2-24 [C62] 到期先裁定時阻止原致勝手

- **類型**：TDD Slice
- **介面／seam**：D2、D3、B2／Store.assessRooms、Store.play；POST moves
- **意圖**：防止原本可致勝的棋步覆寫已保存期限裁定。
- **前置條件**：前六手（各入口）。逾時勝列先在 T+26 由華同步；作廢列雙席均 T。
- **輸入**：T+30 Store.assessRooms，首讀確認分別是 timeout 華勝、void；明再送 move(A12,原局,7,1)。HTTP 入口使用同庫且在已讀到裁定後提交。
- **觀測通道**：裁定首讀、落子回應、落子後 savedGame、moves、members。
- **預期輸出**：拒絕落子，兩列均仍只有前六手；保存結果及勝方與裁定首讀相同。
- **必須不變**：原局、前六手、原在線時間、各列已保存終局。
- **預期 Red**：第七手提交並變 connect_four。
- **需求依據**：FR-005、FR-010、FR-015、FR-016；OpenAPI playMove、DBML D2

#### US2-25 [C84] 其他憑證與房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：D3、B3／Store.sync、POST sync、join
- **意圖**：防止把房碼或其他有效憑證當作原席。
- **前置條件**：一手，明暫離未滿 30 秒，仍有原席。
- **輸入**：T+5 美以自己的憑證 sync；HTTP 另列以房碼當 Bearer sync、以美的憑證和房碼 POST join。
- **觀測通道**：結果與首讀 members、savedGame、moves。
- **預期輸出**：拒絕，外人 sync 為 403 ROOM_FORBIDDEN，房碼當憑證無授權，已開局 join 為 409 ROOM_UNAVAILABLE；無原席快照。
- **必須不變**：原 ID、已保存棋步、原席 lastSeenAt。
- **預期 Red**：美的請求返回明的原席及棋盤。
- **需求依據**：FR-011、FR-015、FR-016、US2-3；OpenAPI SeatBearer、syncRoom、joinRoom

#### US2-26 [C47] 同一資料庫重啟續局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／HTTP 停啟與原席 sync
- **意圖**：防止重啟遺失一手棋局的原席或順序。
- **前置條件**：一手（HTTP），記錄明華原席、時間及原局。
- **輸入**：T+1 關後端，T+4 同庫啟動，明原憑證 sync。
- **觀測通道**：HTTP、首讀 members、savedGame、moves。
- **預期輸出**：200，房與明原席相同、明時間 T+4、原局一手欄 1、輪華、下一手 2、in_progress。
- **必須不變**：華原席與時間 T，原局、先手、已確認棋步。
- **預期 Red**：重啟回空盤或明無法進原席。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3；OpenAPI syncRoom、DBML D2/D3

#### US2-27 [C38b] 認輸重送原收據

- **類型**：TDD Slice
- **介面／seam**：B3／POST leave
- **意圖**：防止合法重送失去認輸收據。
- **前置條件**：一手（HTTP），明在 T+1 以 A10 離房成功。
- **輸入**：明仍以原憑證原樣重送 A10。
- **觀測通道**：原回應、重送回應、savedGame、members。
- **預期輸出**：仍 200、原收據，room 為 null。
- **必須不變**：原局一手、華 resignation 勝方、華單席及原在線時間。
- **預期 Red**：重送回 ROOM_FORBIDDEN 或更改終局。
- **需求依據**：FR-008、FR-016；OpenAPI leaveRoom、總則

#### US2-28 [C46] 暫離、原頁重整與逾期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／雙頁棋盤、可見等待、原頁重整與同步。
- **意圖**：保護玩家暫離後能在原期限內原位恢復，且逾期有終局。
- **前置條件**：兩組獨立的「原頁一手」，每組各有隔離庫，兩席最後確認在線為 T。獨立逾期房由小明在 T+26 確認在線，小華在 T 後停止同步。
- **輸入**：
  1. 第一組由小華頁確認目前可走第 2 手，從 T 後隔離小明頁的連線。
  2. T+1 由華確認在線；T+5 讓仍在線的華同步並嘗試選欄 2。
  3. T+6 確認華在線，恢復小明原頁連線並重整同一頁，等原身分同步。
  4. 第二組維持小華隔離至 T+30，並讓仍在線的小明取得更新。
- **觀測通道**：兩頁房碼、席位、同局盤面、手數、回合、狀態文字、欄控制。
- **預期輸出**：
  1. 兩頁原局顯示小明欄 1 底一子、手數 1，輪小華。
  2. 小華看見「等待重連」，手數仍 1，各欄停用，嘗試選欄 2 無棋步。
  3. 小明回到原房原席，兩頁保留原一手，輪華可落、明不可落。
  4. 小明看見「小明獲勝。對手重連已逾時」，原盤一手且鎖盤。
- **必須不變**：房碼、未離房席位、原局與第一手。
- **預期 Red**：5 秒時華仍可選欄，或明原頁重整回到入房表單／不同席。逾時支線若仍等待也失敗。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004（棋局部分）、US2-2、US2-3、US2-4；OpenAPI syncRoom、UI O3、4–5。

#### US2-29 [C38 畫面] 對手看到認輸後鎖盤

- **類型**：TDD Slice
- **介面／seam**：F2、F3／離開房間與結果
- **意圖**：防止已認輸後對手仍可落子。
- **前置條件**：原頁一手，兩席仍有資格。
- **輸入**：明點「離開房間」並確認「離開將判為認輸」，華取得更新。
- **觀測通道**：華的結果、棋盤、欄控制。
- **預期輸出**：「小華獲勝。小明已認輸」，全部欄停用。
- **必須不變**：原確認一手。
- **預期 Red**：華仍可點欄落子。
- **需求依據**：FR-008、US2-1；UI O3、4

### US3 在同一房間交換訊息

#### US3-01 [C66] 等候、進行、終局皆可讀寫合法訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止有權席在允許的房況不能交換訊息。
- **前置條件**：獨立三列為雙席等候（HTTP）、一手（HTTP）、七手終局（HTTP）；兩席皆有操作資格。
- **輸入**：明送 chat(A15,你好)，兩席各讀 GET /{R}/messages。
- **觀測通道**：POST 收據和快照、雙席 GET、savedGame、moves。
- **預期輸出**：POST 200；收據訊息及兩 GET 都為序號 1、明 ID、小明、你好。
- **必須不變**：原房席及各列棋局不存在／一手輪華／明連四終局的原狀態。
- **預期 Red**：終局發送成功但 GET 空清單。
- **需求依據**：FR-012、FR-015、SC-005；OpenAPI sendMessage、listMessages、DBML D4

#### US3-02 [C72] 雙席訊息依序保存與讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止清單遺失原作者或顛倒已確認的先後。
- **前置條件**：一手（HTTP）。
- **輸入**：明 chat(A15,你好) 確認後華 chat(A16,輪到你了)，兩席各 GET。
- **觀測通道**：兩收據、GET、兩次 POST 快照、首讀 savedGame。
- **預期輸出**：兩份 GET 恰為 [(1,明 ID,小明,你好),(2,華 ID,小華,輪到你了)]，並各與原發訊收據相同。
- **必須不變**：原局 [1]、輪華、結果 in_progress。
- **預期 Red**：清單將華的訊息排第一。
- **需求依據**：FR-012、FR-015、US3-1；OpenAPI Message、listMessages、DBML D4

#### US3-03 [C73a] 同一發訊操作重播原序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止重送產生重複訊息。
- **前置條件**：一手（HTTP）。
- **輸入**：明並發兩次 chat(A15,你好)，收到回應後再原樣重送。
- **觀測通道**：三個收據、雙席 GET、savedGame。
- **預期輸出**：三次 200 且原收據相同，GET 恰有序號 1、小明、你好。
- **必須不變**：原局與 [1]、結果。
- **預期 Red**：GET 有序號 1 和 2 兩筆同訊息。
- **需求依據**：FR-012、FR-016；OpenAPI sendMessage、總則／DBML D4

#### US3-04 [C73b] 不同發訊競爭仍有唯一遞增序號

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止並發訊息共用序號。
- **前置條件**：一手（HTTP）。
- **輸入**：明 chat(A15,你好)、華 chat(A16,輪到你了) 同時送。
- **觀測通道**：兩收據、雙席 GET、savedGame。
- **預期輸出**：兩次 200，序號集合恰為 {1,2}，兩份 GET 按序號排列且逐筆等於原收據的作者與內容。
- **必須不變**：原局與 [1]、結果。
- **預期 Red**：兩個收據都給序號 1。
- **需求依據**：FR-012、FR-015、FR-016；OpenAPI sendMessage、DBML D4

#### US3-05 [C67] 房外讀取拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／GET messages
- **意圖**：防止房外訪客看到房內文字。
- **前置條件**：一則訊息；美持房碼及自己的有效憑證。
- **輸入**：美 GET /{R}/messages。
- **觀測通道**：HTTP、原席 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，回應沒有任何該房訊息或作者。
- **必須不變**：原席讀回既有原訊息。
- **預期 Red**：美讀到「你好」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2；OpenAPI listMessages

#### US3-06 [C68] 房外發送拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止房外訪客寫入。
- **前置條件**：一則訊息；美有自己的有效憑證。
- **輸入**：美 chat(A17,小美來了)。
- **觀測通道**：HTTP、先以原席 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，無房資料。
- **必須不變**：清單仍恰是原序號 1、小明、你好。
- **預期 Red**：錯誤回應後 GET 多一則。
- **需求依據**：FR-013、FR-016、US3-2；OpenAPI sendMessage

#### US3-07 [C69] 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／POST、GET messages
- **意圖**：防止接受純空白。
- **前置條件**：一則訊息。
- **輸入**：華 chat(A17,兩個 ASCII 空格)。
- **觀測通道**：HTTP、原席 GET。
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原訊息及順序。
- **預期 Red**：GET 多一則純空白。
- **需求依據**：FR-013、US3-2；OpenAPI sendMessage

#### US3-08 [C70] Unicode 碼位 99、100、101

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止誤算 Unicode 邊界。
- **前置條件**：每列獨立使用一則訊息，🙂（U+1F642）記為一個碼位。
- **輸入**：華 chat(A17,98 個「好」接 🙂)、另列 99 個「好」接 🙂、再另列 100 個「好」接 🙂。
- **觀測通道**：HTTP、原席 GET、收據。
- **預期輸出**：99 與 100 碼位列 200，序號 2 且全文逐碼位保留；101 列 400 MESSAGE_TOO_LONG，無新增。
- **必須不變**：原序號 1 及內容不變。
- **預期 Red**：100 碼位列因 UTF-16 長度被拒。
- **需求依據**：FR-012、FR-013、US3-2；spec Assumptions、OpenAPI sendMessage

#### US3-09 [C71] 標記字元原樣保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST、GET messages
- **意圖**：防止訊息保存時改寫角括號文字。
- **前置條件**：一則訊息。
- **輸入**：華 chat(A17,<b>將軍</b>)。
- **觀測通道**：POST 收據、明的 GET。
- **預期輸出**：200，新訊息序號 2，華 ID、小華、全文正好是 <b>將軍</b>。
- **必須不變**：序號 1 原訊息。
- **預期 Red**：讀回只有「將軍」或被轉成另一字串。
- **需求依據**：FR-014、FR-015、US3-3；OpenAPI sendMessage、DBML D4

#### US3-10 [C83 聊天] 聊天未驗證請求拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／GET、POST messages
- **意圖**：防止未帶有效憑證讀寫房內聊天。
- **前置條件**：一則訊息。
- **輸入**：分別無 Authorization、無效 Bearer，送 GET 及 chat(A17,你好)。
- **觀測通道**：HTTP、原席 GET、members。
- **預期輸出**：均 401 UNAUTHORIZED，不揭露內容。
- **必須不變**：原清單及最後在線時間。
- **預期 Red**：一列回傳房內訊息或保存第二筆。
- **需求依據**：FR-013、FR-016；OpenAPI Unauthorized

#### US3-11 [C74a] 在線發訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST messages、members
- **意圖**：防止正常發訊延長重連期限。
- **前置條件**：一手（HTTP），兩席時間 T。
- **輸入**：T+2 明 chat(A17,你好)。
- **觀測通道**：HTTP、首讀 members、GET、savedGame。
- **預期輸出**：200，訊息保存一筆，快照仍一手、輪華。
- **必須不變**：原時間兩席皆 T、原局及棋步。
- **預期 Red**：發送成功且明時間更新到 T+2。
- **需求依據**：FR-010、FR-012；OpenAPI sendMessage、DBML D3

#### US3-12 [C74b] 唯讀清單不續期

- **類型**：TDD Slice
- **介面／seam**：B4、D3／GET messages、members
- **意圖**：防止讀訊息被當成同步。
- **前置條件**：一手（HTTP）及一則訊息，兩席時間 T。
- **輸入**：T+2 華 GET /{R}/messages。
- **觀測通道**：HTTP、首讀 members、savedGame、moves。
- **預期輸出**：200，讀到原序號 1 及原內容。
- **必須不變**：雙席時間 T、棋步 [1]、結果及輪華。
- **預期 Red**：GET 回正確文字但刷新華時間。
- **需求依據**：FR-010、FR-012；OpenAPI listMessages、DBML D3

#### US3-13 [C75] 暫離原席發訊不返回

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST messages、members
- **意圖**：防止暫離者用聊天解鎖棋局。
- **前置條件**：一手（HTTP），華 T、明 T+1。
- **輸入**：T+5 華 chat(A17,我回來了)。
- **觀測通道**：POST 回應、首讀 members、GET、savedGame。
- **預期輸出**：200，新增華的原字訊息；快照 paused，華仍 away。
- **必須不變**：原局 [1]、結果 in_progress；明 T+1、華 T。
- **預期 Red**：訊息保存但華變 online 或棋局恢復。
- **需求依據**：FR-009、FR-010、FR-012；OpenAPI sendMessage、RoomSnapshot、DBML D3

#### US3-14 [C79] 仍暫離的合資格席可發訊且維持等待

- **類型**：TDD Slice
- **介面／seam**：B4、D3／POST messages、members、savedGame
- **意圖**：防止發訊被誤當作返回以觸發逾時勝。
- **前置條件**：一手（HTTP），明 T、華 T+20。
- **輸入**：T+30 華 chat(A17,等你)。
- **觀測通道**：HTTP、首讀 savedGame、members、GET。
- **預期輸出**：200，快照 paused、華仍 away，GET 有華的「等你」，保存未終局。
- **必須不變**：棋步 [1]、明 T、華 T+20。
- **預期 Red**：發訊後華被判逾時勝方。
- **需求依據**：FR-010、FR-012、US2-4；OpenAPI sendMessage、總則／DBML D3

#### US3-15 [C76] 到期發訊者被拒且見逾時勝

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST、GET messages、savedGame
- **意圖**：防止到期的原席仍寫入訊息。
- **前置條件**：一手（HTTP）已有一則訊息，明 T、華 T+26。
- **輸入**：T+30 明 chat(A17,再一局)。
- **觀測通道**：回應、首讀 savedGame、members、華 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 timeout 華勝；華 GET 無新訊息。
- **必須不變**：原訊息、棋步 [1]、明 T、華 T+26。
- **預期 Red**：明的發訊被保存或第一讀仍無應有裁定。
- **需求依據**：FR-010、FR-013、FR-015、US2-4；OpenAPI sendMessage、總則

#### US3-16 [C77] 在線合資格者逾時勝後仍可發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST、GET messages、savedGame
- **意圖**：防止逾時裁定剝奪合資格席聊天。
- **前置條件**：一手（HTTP），明 T、華 T+26。
- **輸入**：T+30 華 chat(A17,你好)。
- **觀測通道**：HTTP、首讀 savedGame、members、華 GET。
- **預期輸出**：200、收據及 GET 恰一則華訊息；當前回應 finished，timeout 華勝，首讀已保存。
- **必須不變**：[1]、明 T、華 T+26。
- **預期 Red**：華被拒或 GET 沒有華的訊息。
- **需求依據**：FR-010、FR-012、FR-015、US2-4；OpenAPI sendMessage、總則

#### US3-17 [C78] 雙席到期發訊拒絕並見作廢

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／POST、GET messages、savedGame
- **意圖**：防止雙到期仍保存新訊息。
- **前置條件**：一手（HTTP）已有一則訊息，兩席時間 T。
- **輸入**：T+31 華 chat(A17,再一局)。
- **觀測通道**：HTTP、首讀 savedGame、members、原仍有會籍席的 GET。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 void、無勝方；GET 按合約讀到原清單且無新增。
- **必須不變**：原訊息、原 [1]、兩席時間 T。
- **預期 Red**：GET 見第二筆或第一讀尚未作廢。
- **需求依據**：FR-010、FR-013、FR-015、US2-4；OpenAPI sendMessage、listMessages、總則

#### US3-18 [C80] 同庫重啟讀回發訊作者和順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／GET messages、同庫重啟
- **意圖**：防止重啟遺失已確認訊息。
- **前置條件**：一手（HTTP）及同房兩則訊息。
- **輸入**：T+1 關後端，T+4 用同庫啟動，原席各 GET 並以明原憑證 sync。
- **觀測通道**：兩份 GET、sync 快照、savedGame、moves。
- **預期輸出**：兩 GET 仍逐筆為序號 1 小明「你好」、2 小華「輪到你了」，作者 ID 比對原值；sync 同房、明原席、原局、輪華。
- **必須不變**：原訊息及順序、盤 [1]、結果。
- **預期 Red**：重啟後盤還在但訊息少一則。
- **需求依據**：FR-012、FR-015、SC-004、US3-1；OpenAPI listMessages、DBML D4

#### US3-19 [C65] 兩席發訊與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F2–F4、B4／聊天輸入、清單、原頁重整與房外拒絕。
- **意圖**：保護房內訊息在原頁重整後仍一致且房外不可見。
- **前置條件**：「原頁一手」與小美第三個獨立身分，三者在隔離環境，重整在期限內。
- **輸入**：
  1. 明輸入「你好」並傳送。
  2. 華看到後輸入「輪到你了」並傳送。
  3. 明在期限內重整原頁，等原席與聊天恢復。
  4. 美使用自己身分從房外讀取同房聊天。
- **觀測通道**：兩房內頁的訊息可見暱稱、內容與順序、棋盤、手數與回合，第三頁房外提示及讀取回應。
- **預期輸出**：
  1. 兩頁只見小明「你好」一則。
  2. 兩頁恰有兩則，先小明「你好」、後小華「輪到你了」。
  3. 原頁回同房、原明席，兩頁讀回相同兩則、作者和順序。
  4. 房外回應 403 ROOM_FORBIDDEN，第三頁見 0 則房內訊息及房外提示；房內兩頁仍是原順序。
- **必須不變**：原局欄 1 底明子一顆、手數 1、輪華及雙席。
- **預期 Red**：重整後漏掉第一則、次序顛倒，或房外頁能看到任一則。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2；OpenAPI listMessages、UI O3/O4、4–5。

#### US3-20 [C67/C68 畫面] 房外看不到聊天

- **類型**：TDD Slice
- **介面／seam**：F4／房外頁面與訊息回應
- **意圖**：防止房外畫面顯示聊天內容。
- **前置條件**：一則訊息，第三頁身分小美。
- **輸入**：以房外身分讀、嘗試送「小美來了」，讓頁面呈現拒絕。
- **觀測通道**：第三頁提示及清單。
- **預期輸出**：顯示「僅房內玩家可讀取或傳送訊息」，0 則該房訊息。
- **必須不變**：原房外頁未取得房內資料。
- **預期 Red**：第三頁可讀原文或原作者。
- **需求依據**：FR-013、SC-005、US3-2；UI 4–5

#### US3-21 [C69/C70 畫面] 無效訊息保留草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與清單
- **意圖**：防止發訊格式拒絕清除草稿。
- **前置條件**：畫面中雙方同房且已有「你好」。
- **輸入**：華分列輸入兩個空格、101 個「好」並傳送。
- **觀測通道**：輸入區提示、草稿及雙頁清單。
- **預期輸出**：依次顯示「請輸入訊息」「訊息最多 100 字」，草稿保留，清單無新增。
- **必須不變**：原訊息與順序。
- **預期 Red**：拒絕後輸入欄被清空。
- **需求依據**：FR-013、US3-2；UI 5

#### US3-22 [C71 畫面] 以純文字顯示標記

- **類型**：TDD Slice
- **介面／seam**：F4／房內聊天
- **意圖**：防止輸入的標記被解析為格式。
- **前置條件**：畫面中雙方同房，明可見聊天。
- **輸入**：華輸入 <b>將軍</b> 並傳送。
- **觀測通道**：明的可見字串、文字節點及呈現。
- **預期輸出**：完整顯示 <b>將軍</b>，該訊息文字沒有生成 b 元素。
- **必須不變**：原訊息及順序。
- **預期 Red**：只顯示加粗的「將軍」。
- **需求依據**：FR-014、US3-3；UI 5、DBML D4

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 兩個已連線前景頁，確認落子後對頁 2 秒內見該手及新回合 | Acceptance Journey 逐手斷言 | US1-35 | 規格給每手上限，以本機七手分別檢查 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | US1-01、US1-02、US1-09、US1-10、US1-19、US1-35、US1-43 |
| FR-002 | US1 | US1-02、US1-10、US1-11、US1-12、US1-13、US1-14、US1-27、US1-41 |
| FR-003 | US1 | US1-03、US1-04、US1-17、US1-20、US1-15、US1-23、US1-24、US1-25、US1-35 |
| FR-004 | US1 | US1-05、US1-21、US1-35、US1-36、US1-37、US1-42 |
| FR-005 | US1、US2 | US1-05、US1-21、US1-22、US1-28、US1-29、US1-30、US1-31、US1-32、US1-33、US1-35、US1-42、US2-04、US2-07、US2-13、US2-14、US2-15、US2-16、US2-24 |
| FR-006 | US1、US2 | US1-06、US1-07、US1-08、US1-32、US1-35、US1-42、US2-23 |
| FR-007 | US1 | US1-26、US1-27、US1-41 |
| FR-008 | US2 | US2-01、US2-02、US2-17、US2-18、US2-20、US2-27、US2-29 |
| FR-009 | US2、US3 | US2-04、US2-05、US2-06、US2-09、US2-16、US2-28、US3-13 |
| FR-010 | US2、US3 | US2-01、US2-04、US2-05、US2-06、US2-07、US2-08、US2-09、US2-10、US2-11、US2-12、US2-13、US2-14、US2-15、US2-16、US2-17、US2-18、US2-19、US2-20、US2-21、US2-22、US2-23、US2-24、US2-26、US2-28、US3-11、US3-12、US3-13、US3-14、US3-15、US3-16、US3-17 |
| FR-011 | US1、US2 | US1-34、US2-08、US2-09、US2-25、US2-26、US2-28 |
| FR-012 | US3 | US3-01、US3-02、US3-03、US3-04、US3-08、US3-11、US3-12、US3-13、US3-14、US3-16、US3-18、US3-19 |
| FR-013 | US3 | US3-05、US3-06、US3-07、US3-08、US3-10、US3-15、US3-17、US3-19、US3-20、US3-21 |
| FR-014 | US3 | US3-09、US3-22 |
| FR-015 | US1、US2、US3 | US1-01、US1-02、US1-04、US1-05、US1-06、US1-07、US1-08、US1-09、US1-15、US1-21、US1-23、US1-24、US1-26、US2-01、US2-02、US2-08、US2-10、US2-11、US2-12、US2-13、US2-14、US2-15、US2-17、US2-18、US2-19、US2-21、US2-22、US2-23、US2-24、US2-25、US2-26、US2-28、US3-01、US3-02、US3-04、US3-09、US3-15、US3-16、US3-17、US3-18、US3-19 |
| FR-016 | US1、US2、US3 | US1-09、US1-10、US1-13、US1-14、US1-16、US1-17、US1-18、US1-19、US1-20、US1-15、US1-21、US1-22、US1-23、US1-24、US1-25、US1-32、US1-33、US1-34、US2-02、US2-03、US2-21、US2-22、US2-23、US2-24、US2-25、US2-27、US3-03、US3-04、US3-05、US3-06、US3-10 |
| FR-017 | US1 | US1-38、US1-39 |
| FR-018 | US1 | US1-40 |
| NFR-001 | US1 | US1-35 |
| SC-001 | US1 | US1-35 |
| SC-002 | US1 | US1-35 |
| SC-003 | US1 | US1-21、US1-22 |
| SC-004 | US2、US3 | US2-08、US2-26、US2-28、US3-18、US3-19 |
| SC-005 | US3 | US3-01、US3-05、US3-19、US3-20 |
| US1-1 | US1 | US1-01、US1-02、US1-10、US1-35 |
| US1-2 | US1 | US1-11、US1-12、US1-14、US1-41 |
| US1-3 | US1 | US1-03、US1-04、US1-15、US1-23、US1-24、US1-35 |
| US1-4 | US1 | US1-05、US1-35、US1-36、US1-37 |
| US1-5 | US1 | US1-28、US1-29、US1-30、US1-31、US1-32、US1-42 |
| US1-6 | US1 | US1-06、US1-07、US1-08、US1-35 |
| US1-7 | US1 | US1-26、US1-27 |
| US1-8 | US1 | US1-38、US1-39、US1-40 |
| US2-1 | US2 | US2-01、US2-29 |
| US2-2 | US2 | US2-04、US2-05、US2-06、US2-09、US2-28 |
| US2-3 | US2 | US2-08、US2-09、US2-25、US2-26、US2-28 |
| US2-4 | US2、US3 | US2-10、US2-11、US2-12、US2-13、US2-14、US2-15、US2-16、US2-17、US2-18、US2-19、US2-20、US2-21、US2-22、US2-28、US3-14、US3-15、US3-16、US3-17 |
| US3-1 | US3 | US3-02、US3-18、US3-19 |
| US3-2 | US3 | US3-05、US3-06、US3-07、US3-08、US3-19、US3-20、US3-21 |
| US3-3 | US3 | US3-09、US3-22 |

跨故事驗收第 1 條由 FR-015 列的原席、棋局、重啟與聊天案例合併取證。第 2 條由 FR-016 列的授權、操作重送與競合，以及唯一終局案例取證。

NFR-001、SC-001、SC-002、FR-017、FR-018 依雙頁呈現、模式或視覺行為在 Chromium 取證。FR-016 與 SC-003 的唯一生效、收據及保存交易在後端取證，Chromium 檢查可見的操作結果。

## 風險與未涵蓋

- **C63**。缺少介於保存棋步與保存收據之間可操作的公開故障入口。C24、C25、C82 保護重送與競爭的可見原子效果。驗證任意部分提交失敗須具備能重現該中斷點的測試控制。
- **C64**。缺少定時評估交易的可重現故障點，無法安排回滾後再由下一次評估重新判定。C60、C85 保護無故障時的等待、終局與不續期。
- **C74–C79**。有排程時，已保存裁定可能由其他入口先寫。POST 回應、訊息唯讀清單及保存首讀仍能檢查發訊、資格、不續期和回應後所見裁定。發訊是否親自提交裁定須有可隔離排程或可獨立證明寫入者的公開證據。
- **C38–C62、C84、C85**。Store 宣告與公開查詢摘錄支援本規劃的角色和首讀；完整命令實作、授權順序、交易提交及排程是否採注入 Clock 待與實作核對。HTTP 錯誤依合約分類，C52、C53、C57、C59 依原席資格與裁定時點取相應分支。C60、C85 只規劃可直接控制的 Store 評估；實際排程接線及啟用時序待測試環境可驗證時確認。
- **C54、C58、C59、C85**。Store.savedGame 可證明未保存終局，成員時間可證明等待條件。可見 paused 由有對應快照或旅程的入口取證。assessRooms 回傳 void，單靠保存的 in_progress 棋局無法區分房狀態是否已保存為 paused。
- **C36、C37、C83**。缺少既有人機策略細節、可執行前端及完整接線，畫面案例使用產品與 UI 文件的可見結果。C37 依指定色碼及操作驗收，AI 選欄細節留待既有實作可取得時比對。缺少固定的 HTTP Error.message 文案時，只比對有文件定義的錯誤碼與文字語意。
- **C78**。GET 合約以「仍有會籍」為讀取條件，沒有定義雙席逾期作廢後若會籍不再存在如何從公開入口讀回原訊息。此時保留 POST 拒絕及保存裁定／時間首讀，訊息無新增的獨立持久化證據須確認逾期後仍有可授權的唯讀入口。
- [研究 §1、§3–4](project/specs/001-connect-four-online/research.md) 及參考設定只提供部分接線。前端 package 摘錄尚無 test:e2e script，後端 POM 的線上 Failsafe 案例採 online-tests profile。需在實作確認測試腳本、profile、測試依賴、資料遷移和雙頁服務可運行，才有執行結果。
