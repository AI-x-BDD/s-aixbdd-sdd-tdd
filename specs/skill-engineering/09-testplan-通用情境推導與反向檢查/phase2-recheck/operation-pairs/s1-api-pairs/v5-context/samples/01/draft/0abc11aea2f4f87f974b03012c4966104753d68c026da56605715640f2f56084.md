# 四子棋線上雙人對戰｜Phase 2 步驟 5 測試規劃草稿

依 [已凍結選案](selected.md) 轉寫。規劃依據為 [規格](project/specs/001-connect-four-online/spec.md)、[介面盤點](project/specs/001-connect-four-online/plan.md)、[HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[研究](project/specs/001-connect-four-online/research.md)及[技術堆疊](project/specs/001-connect-four-online/techstack.md)。房內對局命令即使遭拒，也須在回應前保存應有的期限裁定。只有同步可續期。具資格的離線原席仍可依合約離房或送訊。

## 測試範疇

- 納入房碼准入、開局與行棋、房間同步與裁定、原席恢復、房內訊息及既有模式入口。
- 不納入對戰技能、公開配對、會員、排行、同房再戰、單方重開、跨裝置接管及歷史清單，均在規格範疇外。可觀測性與故障注入限制見風險段。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立兩席、開局、棋步及終局的公開建置路徑 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 續局與裁定沿用已確認的對局及棋步 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用同房身分與盤面驗證聊天，沿用期限及重啟環境 |

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §2–5、O1/O5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2–5、O2 | US1 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3–5、O3 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3–5、O4 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | 合約 createRoom/joinRoom/markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | 合約 playMove、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | 合約 syncRoom/leaveRoom；DBML online_room_presence | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | 合約 sendMessage/listMessages、MessageList | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML online_rooms、online_room_members、online_operation_receipts | US1～US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML online_games、online_moves | US1～US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML online_room_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML online_messages；合約 sendMessage/listMessages | US3 | 後端 |

## 測試組

| 組別 | 介面 | 層級與工具 | 專案根指令及能力 |
| --- | --- | --- | --- |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL | `mvn -f connect-four/backend/pom.xml verify`（研究 §4、plan Source Code）；需待應用、遷移與正式接線可用 |
| 瀏覽器 | F1–F4 | Playwright Chromium、獨立 BrowserContext | `npm --prefix connect-four/frontend run test:e2e`（研究 §4）；待應用與測試腳本建置，參考 package.json 目前只有 dev、build |

## Seams

| 介面 | 公開操作及最早可用 | 可抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | Store `registerRoom/joinRoom/ready/leave`；`members` 唯讀。D01 起按案例啟用 | 席位重複、準備與釋位錯誤、重複提交 | HTTP 授權與錯誤格式 |
| D2 | Store `ready/play/leave`；`savedGame/moves` 唯讀。D03、D07 起 | 棋步重複、錯誤盤面、裁定被覆蓋、提交差異 | 兩頁是否顯示、HTTP 路由 |
| D3 | Store `sync/play/leave/assessRooms`；`members` 唯讀時間、`savedGame` 唯讀終局。D12 起 | 錯誤續期、終局漏存、非續期操作改時戳 | 5 秒後首讀保存的房間狀態、排程接線 |
| B1 | POST rooms、rooms/join、ready。B01 起 | HTTP 准入、準備、收據重播 | 分頁畫面 |
| B2 | POST moves。B12 起 | 行棋與錯誤碼、回傳棋局及收據 | 定時評估與命令的提交歸因 |
| B3 | POST sync、leave。B07 起驗拒絕，B10 起驗離房，B20 起驗有效同步；online 背景評估 B26 起 | HTTP 原席續局、離房收據、可見的背景收斂 | 排程啟用的精確寫入先後 |
| B4、D4 | POST/GET messages；B31 起驗授權，B32 起驗有權讀取 | 聊天收據、保存、順序及房外隔離 | 缺公開訊息 Store；雙逾期拒絕後無可證明筆數的獨立首讀 |
| F1、F2 | 「線上雙人」「建立房間」「加入房間」「準備」、欄按鈕、手數及終局。J01 起 | 同房、兩頁共享回合、舊回應與模式回歸 | 實際交易寫入者 |
| F3 | 「離開房間」、等待重連及同頁重整。J02 起 | 警告、暫停、原位續局及終局文字 | 最後在線原值 |
| F4 | 聊天輸入、「傳送」、訊息清單。J03 起 | 純文字、順序、重整與使用者提示 | 交易提交點 |

Store 獨立執行可排除 Spring scheduler、瀏覽器同步與第二位玩家的未安排動作。依研究 §3–4、Store 宣告與讀取摘錄，`members/moves/savedGame` 以 SELECT 觀測。Service 公開的 create/join/ready/play/leave/sync 可執行相應操作，但完整接線與隔離能力未證；保留 HTTP 案例驗證傳輸和授權。Domain 的 play/resign/finish/evaluate/checkIn 可產生記憶體結果，無提交與實際身分驗證。Store 的 createRoom/addMember/createGame/addMove 是其他資料寫入路徑，缺本案需要的原身分、操作收據或房間狀態判定，故用已選入的命令建置及提交。詳見各案例與風險。

## 測試資料與環境

- **資料庫**：每案使用獨立 MySQL 8.4，先完成 Flyway 遷移。直接 Store 案使用同一隔離庫的公開連線來源，期間停用 HTTP context 與其他寫入者。重啟案例僅替換服務，保留同庫及原分頁憑證。
- **時間**：T0 = 2026-12-13T00:00:00Z。時鐘按輸入推至標定時點，讀完首讀再推進。D 組以公開參數傳入時間。HTTP 固定同一業務時鐘，需驗證線上組件採用它。背景 scheduler 按牆鐘執行，凍結業務時鐘無法阻止它寫入。J02 停止指定頁面的連線，其他頁面也只允許案例安排的同步。N01 使用實際單調時間量測，不加入測試網路延遲。
- **身分與輸入**：小明 M、小華 H、小美 X 使用三個獨立分頁 Bearer。Store 用對應的三組 32 位元組雜湊（各組分別填 01、02、03 十六進位），請求摘要由同一組正規化輸入產生。每次新命令用該案獨立 UUID；「原 ID」重用第一次請求的 UUID。HTTP 房碼 K、房間 R、棋局 G、個別會員 ID 與座色均取自首次成功回應。Store `registerRoom` 的 R、M 與 `joinRoom` 的 H/X 用當案分配的固定且互異 UUID，傳入房碼 `K7M4PX`；Store 開局後取回 G。
- **先手**：Store 的 firstSeat 固定為 0 或 1，分別對應小明、小華。HTTP 參考環境固定為 0，B08–09 採固定小明；瀏覽器可由開局回合識別先手，依先手／次手交替，勝方隨之固定為先手。
- **時序**：競爭案使請求一起放行，待兩邊回應再讀最終狀態；先後案等第一命令回應並唯讀確認後才送第二命令。瀏覽器用兩個或三個獨立情境。僅前端時序案例對同步回應做指定順序交付。實測埠 5194/8194。
- **盤面資料**：下列欄序均自第一手起兩人交替。直連四 `1,2,1,2,1,2,1`，橫連四 `1,1,2,2,3,3,4`，右上斜 `1,2,2,3,3,4,3,4,7,4,4`，右下斜 `7,6,6,5,5,4,5,4,1,4,4`。滿欄前綴為六次 3。滿盤和局欄序 `7,5,4,7,4,3,2,5,4,5,7,4,5,6,5,7,4,7,6,7,1,6,5,6,6,3,2,3,3,2,1,4,6,3,3,2,1,2,2,1,1,1`。滿盤連四欄序 `4,6,2,2,3,7,4,4,4,7,6,2,7,7,4,6,4,6,6,2,6,3,3,7,3,5,3,1,7,3,5,5,2,2,1,5,1,5,1,1,1,5`，末手次手於第 5 欄第 3–6 列垂直連四。

### Fixtures

| 名稱 | 內容與公開建立方式 | 最早可用 |
| --- | --- | --- |
| Store 一席 | T0 用 registerRoom 註冊 M「小明」與 K7M4PX | US1 D01 完成後 |
| Store 雙席 | 「Store 一席」以 joinRoom 加 H「小華」，使用原回傳房碼 | US1 D01 完成後 |
| Store 空盤 | 「Store 雙席」依序 ready(M)、ready(H)，時刻 T0，選小明先手 | US1 D04 完成後 |
| Store 一手 | 「Store 空盤」小明在 T0 play(G,1,1)，輪小華第 2 手 | US1 D07 完成後 |
| HTTP 一席 | 小明 POST rooms，`{"operationId":新 ID,"nickname":"小明"}` | US1 B01 完成後 |
| HTTP 雙席 | 「HTTP 一席」由小華 POST rooms/join，`{"operationId":新 ID,"code":K,"nickname":"小華"}` | US1 B02 完成後 |
| HTTP 空盤 | 「HTTP 雙席」以 M/H 依序 POST ready，body 各帶自己的新 operationId | US1 B08 完成後 |
| HTTP 直線六手 | 「HTTP 空盤」在 T0 依序 POST moves，手數 1–6、欄 `1,2,1,2,1,2` | US1 B12 完成後 |
| HTTP 一手 | 「HTTP 空盤」時刻 T0 小明 POST moves，第 1 手第 1 欄 | US1 B12 完成後 |
| 雙頁開局 | 小明建立房間、小華用回傳房碼加入，按「準備」一次，從可用欄確認先手 | US1 J01 完成後 |
| 雙頁一手 | 「雙頁開局」由先手按第 1 欄，兩頁均顯示 1 手 | US1 J01 完成後 |
| Store 時間分布 | 「Store 空盤」或「Store 一手」在 T0 起步；指定新時間的原席單獨 sync。要留下 T0 的席不呼叫 sync | US2 D13 完成後 |
| HTTP 時間分布 | 「HTTP 空盤」或「HTTP 一手」在 T0 起步；指定新時間的原席單獨 POST sync。要留下 T0 的席無後續同步請求 | US2 B20 完成後 |
| 雙訊息 | 「HTTP 一手」M 送「你好」、H 送「開始吧」；各用新 ID，序號 1、2 | US3 B32 完成後 |

## 測試案例

**比對方式**：「等於／維持／同一」逐值比對指定欄位，盤面按頂至底、左至右比對；收據逐欄比對但快照取當前版本。「只有／恰好」需元素及筆數相等，座位不計清單順序，棋步和訊息按手數及序號比序。「無／空」指 null 或空清單，依所指欄位型別；「不含／無外洩」檢查整份回應無房內快照、訊息、成員資料及原 Bearer。「拒絕」指命令未執行並出現該案狀態或錯誤；期限裁定另按該案預期比對。「保存」指命令回應後即從公開讀取讀到指定值。「鎖定」指各落子欄不可操作。「拒絕後盤面不變」比同局 ID、格值、已確認手數與棋步逐值。畫面文字按文案比對，顏色以計算樣式等值。HTTP 路徑簡寫相對 `/api/online/rooms`；未註明 GET 則為 POST。ready/leave body 為 `{operationId}`，落子為 `{operationId,gameId,turnNumber,columnNumber}`，訊息為 `{operationId,messageText}`，sync 無 body，GET 不帶 body。Store 命令均用原席雜湊、當次 UUID 與對應請求摘要，時間為 T0 或案例時點，sync/leave/assessRooms 用對應 Clock。

### US1 與朋友從建房玩到終局

#### 01 · D01 建房後使用回傳碼占用另一席

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、joinRoom、members
- **意圖**：防止建房後使用回傳碼占用另一席規則失效。
- **前置條件**：環境「資料庫」「身分與輸入」，空庫
- **輸入**：T0 registerRoom(R,K7M4PX,M,小明)，H 以回傳碼 joinRoom(K,H,小華)
- **觀測通道**：兩次 Admission、members(R)
- **預期輸出**：同一 R；M/H 恰占兩個相異席位，暱稱分別正確
- **必須不變**：加入前的 M 身分和座位
- **預期 Red**：H 指到另一房，或兩席同座
- **需求依據**：FR-001、US1-1

#### 02 · D02 一個空席只能確認一次入房

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止一個空席只能確認一次入房規則失效。
- **前置條件**：Fixture「Store 一席」
- **輸入**：T0 H/X 使用同碼、各自新 ID 同時加入，暱稱小華／小美
- **觀測通道**：兩個命令結果，兩者返回後 members(R)
- **預期輸出**：恰一成功、恰一被拒，R 恰兩席，新增席為成功者
- **必須不變**：M 的 ID、暱稱、座色
- **預期 Red**：H/X 均取得有效席，或均遭拒
- **需求依據**：FR-002、FR-016

#### 03 · D03 單席準備保持等候

- **類型**：TDD Slice
- **介面／seam**：D1/D2／ready、members、savedGame
- **意圖**：防止單席準備保持等候規則失效。
- **前置條件**：Fixture「Store 雙席」
- **輸入**：T0 ready(M,firstSeat=0)
- **觀測通道**：Membership、members(R)、savedGame(R)
- **預期輸出**：M ready=true，H ready=false，房間 waiting，savedGame 空
- **必須不變**：原兩席與座色
- **預期 Red**：M 一準備即有棋局
- **需求依據**：FR-003

#### 04 · D04 第二席準備只確認同一場空盤

- **類型**：TDD Slice
- **介面／seam**：D1/D2／ready、savedGame、moves
- **意圖**：防止第二席準備只確認同一場空盤規則失效。
- **前置條件**：Fixture「Store 雙席」，各子例重置
- **輸入**：T0 先 M 後 H，或兩席同時 ready；H 以原 ID 與另一新 ID 各重按；每種安排分別固定 firstSeat=0、1
- **觀測通道**：命令回傳、savedGame(R)、moves(G)
- **預期輸出**：每次只同一 G、棋步空；0 讀到 M 先手，1 讀到 H 先手；首次成功收據可用原 ID 取回；新 ID 後續準備維持原 G
- **必須不變**：原席位；重按前已確認的開局
- **預期 Red**：重按令 game ID 或先手改變，或任一次選籤結果無效
- **需求依據**：FR-003、FR-016、US1-3

#### 05 · D05 等候離開清除剩餘席準備並釋位

- **類型**：TDD Slice
- **介面／seam**：D1／leave、members、joinRoom
- **意圖**：防止等候離開清除剩餘席準備並釋位規則失效。
- **前置條件**：Fixture「Store 雙席」，T0 M ready
- **輸入**：H leave(R)，先 members(R)，X 用 K 加入，再 members(R)
- **觀測通道**：leave、joinRoom 與兩次 members
- **預期輸出**：首次恰一席 M 且 ready=false；X 占原 H 座色，兩席皆未準備
- **必須不變**：M 的 ID、座色和暱稱
- **預期 Red**：M 仍 ready=true，或 X 無法補位
- **需求依據**：FR-007、US1-7

#### 06 · D06 末席離開使舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：D1／leave、joinRoom、members
- **意圖**：防止末席離開使舊房碼失效規則失效。
- **前置條件**：Fixture「Store 一席」
- **輸入**：M leave(R) 後，同憑證同 ID 重送，X 再以 K 嘗試加入
- **觀測通道**：兩次 leave 的收據、首次 members(R)、joinRoom 結果
- **預期輸出**：原離房收據相同；R 成員清空，X 未入房
- **必須不變**：已確認的離房收據
- **預期 Red**：X 以 K 取得有效席，或重送產生不同結果
- **需求依據**：FR-007、FR-016、US1-7

#### 07 · D07 合法行棋只保存對應的重力落點和換手

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、moves、savedGame、members
- **意圖**：防止合法行棋只保存對應的重力落點和換手規則失效。
- **前置條件**：Fixture「Store 空盤」
- **輸入**：M 第 1 手欄 1、H 第 2 手欄 7、M 第 3 手欄 1；T0+1、+2、+3 秒，依序首讀
- **觀測通道**：每手 Played、moves(G)、savedGame(R)、members(R)
- **預期輸出**：按序第 (欄,列)=(1,1)、(7,1)、(1,2)，下一席 H/M/H；moves 恰 (1,1)、(2,7)、(3,1)
- **必須不變**：每步已有格值、先手及兩席 lastSeenAt=T0
- **預期 Red**：第三手落在第 1 列，或合法落子使 lastSeenAt 增加
- **需求依據**：FR-004、FR-005、FR-010

#### 08 · D08 不符合行棋前提不得保存棋步

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止不符合行棋前提不得保存棋步規則失效。
- **前置條件**：Fixture「Store 空盤」，各子例重置並取前值
- **輸入**：分別用 H 第 1 手欄 1、M 第 2 手欄 1、M 第 1 手欄 0/8、M 不同棋局 UUID 第 1 手欄 1；滿欄子例依序下六手欄 3 再 M 第 7 手欄 3
- **觀測通道**：play 失敗與首次 moves、savedGame
- **預期輸出**：每個輸入都拒絕，無新棋步
- **必須不變**：原棋局、棋步、結果與勝方
- **預期 Red**：回拒絕而 moves 多一手
- **需求依據**：FR-005、US1-5

#### 09 · D09 同 ID 並發行棋僅生效一手

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止同 ID 並發行棋僅生效一手規則失效。
- **前置條件**：Fixture「Store 空盤」
- **輸入**：M 同一 ID 與摘要並發 play(G,1,1)
- **觀測通道**：兩筆 Played、moves(G)、savedGame(R)
- **預期輸出**：原棋步收據相同，恰一筆第 1 手欄 1，快照輪 H
- **必須不變**：原先手與棋局 ID
- **預期 Red**：同 ID 產生兩筆棋步或兩份不同收據
- **需求依據**：FR-005、FR-016、SC-003

#### 10 · D10 不同 ID 競爭同手不能覆蓋

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止不同 ID 競爭同手不能覆蓋規則失效。
- **前置條件**：Fixture「Store 空盤」
- **輸入**：M 以不同 ID 並發 play(G,1,1) 與 play(G,1,7)
- **觀測通道**：兩筆回應、moves(G)、savedGame(R)
- **預期輸出**：恰一成功，恰一筆與勝方命令欄相符的第 1 手，輪 H
- **必須不變**：先手與棋局 ID
- **預期 Red**：兩邊均確認，同一手被覆寫或增加第 2 手
- **需求依據**：FR-005、FR-016

#### 11 · D11 勝負競合只保留首個已確認終局

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、leave、savedGame、moves
- **意圖**：防止勝負競合只保留首個已確認終局規則失效。
- **前置條件**：Fixture「Store 空盤」，依直線前六手建盤；時刻 T0，兩席在線
- **輸入**：M 第 7 手欄 1 與 H leave；分為先落子、先離開、並發三輪；前兩輪在第二命令前先讀 savedGame
- **觀測通道**：命令結果與每階段首次 savedGame、moves
- **預期輸出**：先落子：connect_four/M/7 手且後續離房不改；先離房：resignation/M/6 手，後落子拒絕；並發：只允許上述任一完整結果，棋步須對應該結果
- **必須不變**：前六手、棋局與先手；順序輪第一命令已確認終局
- **預期 Red**：讀到 resignation 與 7 手，或第二命令覆寫已確認結果
- **需求依據**：FR-006、FR-008、FR-016

#### 12 · B01 建房回傳可分享房碼和原席

- **類型**：TDD Slice
- **介面／seam**：B1／POST rooms
- **意圖**：防止建房回傳可分享房碼和原席規則失效。
- **前置條件**：環境「資料庫」「身分與輸入」，空庫
- **輸入**：M 建房，nickname=小明
- **觀測通道**：HTTP CommandResponse
- **預期輸出**：201，room 為 waiting，code 非空，youMemberId 等於唯一房內小明的 id
- **必須不變**：無，原本沒有房間
- **預期 Red**：201 但無房碼，或原席無法識別
- **需求依據**：FR-001、US1-1

#### 13 · B02 輸入房碼進入同一房的空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST join
- **意圖**：防止輸入房碼進入同一房的空席規則失效。
- **前置條件**：Fixture「HTTP 一席」
- **輸入**：H 送 code=K、nickname=小華
- **觀測通道**：HTTP CommandResponse
- **預期輸出**：201，room.id=R、code=K，youMemberId 為小華，兩席顏色相異
- **必須不變**：M 原 ID、暱稱、座色
- **預期 Red**：201 卻新建房或覆蓋小明
- **需求依據**：FR-001、US1-1

#### 14 · B03 房滿拒絕第三個身分

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST join、members
- **意圖**：防止房滿拒絕第三個身分規則失效。
- **前置條件**：Fixture「HTTP 雙席」
- **輸入**：X 送 code=K、nickname=小美
- **觀測通道**：HTTP 回應、members(R)
- **預期輸出**：409 ROOM_FULL
- **必須不變**：恰小明與小華原兩席
- **預期 Red**：201 或房中多一席
- **需求依據**：FR-002、US1-2

#### 15 · B04 未知房碼回應找不到房間

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST join、members
- **意圖**：防止未知房碼回應找不到房間規則失效。
- **前置條件**：Fixture「HTTP 一席」，隔離庫僅有 K
- **輸入**：X 使用必與 K 不同的房碼（先取 UNKNOWN，若與 K 相同取 UNKNOWN2）入房，nickname=小美
- **觀測通道**：HTTP 回應、members(R)
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：既有 K 的 M 席
- **預期 Red**：201 並分配席位
- **需求依據**：FR-002、US1-2

#### 16 · B05 首次准入回應遺失後重送取得原席

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST rooms、POST join、members
- **意圖**：防止首次准入回應遺失後重送取得原席規則失效。
- **前置條件**：「資料庫」與 Fixture「HTTP 一席」分別供建房及加入子例
- **輸入**：M 建房 nickname=小明；另案 H 加入 code=K、nickname=小華。各在首次服務端已回應後中斷交付，原 Bearer、body、ID 重送
- **觀測通道**：服務端原回應、重送 HTTP、members
- **預期輸出**：兩次均 201，原收據與房間及會員 ID 相同；各案恰有應有的 1 或 2 席
- **必須不變**：首次已確認的房與席
- **預期 Red**：原 ID 重送回新房或新會員
- **需求依據**：FR-001、FR-016

#### 17 · B06 原憑證與 ID 綁定原動作目標及輸入

- **類型**：TDD Slice
- **介面／seam**：B1–B4／帶收據命令的共用規則
- **意圖**：防止原憑證與 ID 綁定原動作目標及輸入規則失效。
- **前置條件**：Fixture「HTTP 一席」，記住建房 ID；另建第二間已知房碼
- **輸入**：M 用原 ID 再建房 nickname=小美、對第二房以該 ID join，並以同原 ID 對原房 ready/leave/moves/messages；各子例由相同原狀獨立執行。目標差異子例先成功 join 第二房，再用該 join ID 改為原房碼、暱稱不變
- **觀測通道**：先以 B1 比對原 ID 再建房 nickname=小美、同 ID 對第二房 join。另案成功 join 第二房後再用該 join ID 改為原房碼，暱稱不變。各帶收據的受保護命令就緒後，再將原建房 ID 改作對原房 ready/leave/moves/messages，依各端點送具體 body：ready/leave 只帶 ID，moves 帶實際 G、第 1 手、欄 1，messages 帶「你好」。各子例獨立重建合法原身分及操作所需房態。
- **預期輸出**：409 OPERATION_CONFLICT、無替代收據；已查的席位不變
- **必須不變**：原席、暱稱及已確認的原收據
- **預期 Red**：重用 ID 成功取得新收據或改動原席
- **需求依據**：FR-016

#### 18 · B07 受保護房間命令拒絕外部身分

- **類型**：TDD Slice
- **介面／seam**：B1/B2/B3／ready、moves、sync、leave
- **意圖**：防止受保護房間命令拒絕外部身分規則失效。
- **前置條件**：Fixture「HTTP 雙席」；moves 用格式正確的 UUID、turnNumber=1、columnNumber=1
- **輸入**：各路徑分別由 X 以 R 送出、以及缺 Bearer 送出；ready/leave 帶新 ID，sync 無 body
- **觀測通道**：HTTP 回應、members(R)、savedGame(R)
- **預期輸出**：X 各為 403 ROOM_FORBIDDEN；缺憑證各為 401 UNAUTHORIZED；無外洩
- **必須不變**：原兩席準備狀態及無棋局
- **預期 Red**：外部 sync 回 200 並帶 room，或外部 leave 釋出原席
- **需求依據**：FR-016

#### 19 · B08 兩席各自準備才能回傳同一新棋局

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST ready、savedGame
- **意圖**：防止兩席各自準備才能回傳同一新棋局規則失效。
- **前置條件**：Fixture「HTTP 雙席」，固定 M 先手
- **輸入**：M ready 後首讀；H ready 後首讀
- **觀測通道**：兩次 HTTP、savedGame(R)
- **預期輸出**：兩回 200；第一次 waiting 且 game=null；第二次 playing，有一盤 42 個 null、moveCount=0、firstMemberId=currentMemberId=M、turnNumber=1，保存同 G
- **必須不變**：原兩席與房 ID
- **預期 Red**：單席開局，或雙席時回非空盤
- **需求依據**：FR-003、US1-3

#### 20 · B09 重按和同時準備保留唯一開局

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST ready、savedGame
- **意圖**：防止重按和同時準備保留唯一開局規則失效。
- **前置條件**：Fixture「HTTP 雙席」，各安排重置，固定 M 先手
- **輸入**：M/H 同時送；回應後 H 原 ID 重送，再以新 ID 重按
- **觀測通道**：原與重播 HTTP、savedGame(R)
- **預期輸出**：原 ID 回 200 與原收據；新 ID 不重開，當前成功快照及保存指同一 G；M 先手、0 手
- **必須不變**：併發後首個已確認 G、先手及空盤
- **預期 Red**：重送回不同 G、重選先手
- **需求依據**：FR-003、FR-016、US1-3

#### 21 · B10 等候房離開後清準備再補位

- **類型**：TDD Slice
- **介面／seam**：B3/B1/D1／POST leave、join、members
- **意圖**：防止等候房離開後清準備再補位規則失效。
- **前置條件**：Fixture「HTTP 雙席」，M 已以 ready 準備
- **輸入**：H leave，唯讀 members 後 X 以 code=K、nickname=小美 join
- **觀測通道**：HTTP 與 members 首讀
- **預期輸出**：leave 200；只剩 M 且 ready=false；join 201，X 占 H 原座色
- **必須不變**：M 的 ID 與座色
- **預期 Red**：M 未清 ready，或 X 被拒補位
- **需求依據**：FR-007、US1-7

#### 22 · B11 末席關房後重送原收據且舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3/B1／POST leave、join
- **意圖**：防止末席關房後重送原收據且舊碼失效規則失效。
- **前置條件**：Fixture「HTTP 一席」
- **輸入**：M leave，重送原 leave；X 用 K 加入，nickname=小美
- **觀測通道**：HTTP leave、join
- **預期輸出**：兩次 leave 為 200，重送 room=null 且收據逐欄相同；join 為 404 ROOM_NOT_FOUND
- **必須不變**：首次離房收據
- **預期 Red**：重送建立另一離房結果，或舊碼仍能入房
- **需求依據**：FR-002、FR-007、FR-016、US1-2、US1-7

#### 23 · B12 合法落子回傳最低空格與新回合

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、moves
- **意圖**：防止合法落子回傳最低空格與新回合規則失效。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：M 第 1 手欄 1、H 第 2 手欄 7、M 第 3 手欄 1，逐手確認
- **觀測通道**：HTTP room.game、receipt.move、Store moves(G)
- **預期輸出**：各為 200，落點 (1,1)/(7,1)/(1,2)，moveCount 1/2/3，currentMemberId H/M/H，下一手數 2/3/4；持久棋步與輸入相符
- **必須不變**：各手前已有棋子與 G
- **預期 Red**：第三手覆蓋底格或回傳仍輪 M
- **需求依據**：FR-004、FR-005

#### 24 · B13 錯誤行棋者被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止錯誤行棋者被拒絕規則失效。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：H 送 G、第 1 手、欄 1
- **觀測通道**：HTTP 及首次 savedGame
- **預期輸出**：409 WRONG_TURN
- **必須不變**：棋步空、原 G、in_progress、無勝方
- **預期 Red**：200，或讀到第 1 手
- **需求依據**：FR-005、US1-5

#### 25 · B14 過時的棋局或手數識別被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止過時的棋局或手數識別被拒絕規則失效。
- **前置條件**：Fixture「HTTP 一手」，每組新案
- **輸入**：H 用當前 G、第 1 手欄 7；另案 H 用另一間有效房的棋局 UUID、第 2 手欄 7
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：兩組均 409 STALE_TURN
- **必須不變**：原局只保存第 1 手欄 1，結果 in_progress
- **預期 Red**：舊局 ID 與手數仍有一筆落子被保存
- **需求依據**：FR-005、US1-5

#### 26 · B15 滿欄不可再加棋子

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止滿欄不可再加棋子規則失效。
- **前置條件**：Fixture「HTTP 空盤」，六次交替走欄 3
- **輸入**：M 第 7 手欄 3
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：第 3 欄六手及結果原值
- **預期 Red**：200，或保存第 7 手
- **需求依據**：FR-005、US1-5

#### 27 · B16 棋盤邊界以外的欄被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止棋盤邊界以外的欄被拒絕規則失效。
- **前置條件**：Fixture「HTTP 空盤」，每組新案
- **輸入**：M 第 1 手欄 0 或欄 8
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：棋步空、G、in_progress
- **預期 Red**：越界欄被保存為 0 或 8
- **需求依據**：FR-005、US1-5

#### 28 · B17 未開局及終局狀態禁止新增棋步

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止未開局及終局狀態禁止新增棋步規則失效。
- **前置條件**：Fixture「HTTP 雙席」未開局；另案「HTTP 直線六手」再由 M 下第 7 手欄 1
- **輸入**：前者 M 用未分配 UUID 模擬 G、第 1 手欄 1；後者 H 用實際 G、第 8 手欄 2
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：前者 409 GAME_UNAVAILABLE，後者 409 GAME_FINISHED
- **必須不變**：前者無棋局；後者 connect_four/M/7 手
- **預期 Red**：未開局即建立落子，或勝方後又新增第 8 手
- **需求依據**：FR-005、FR-006、US1-5

#### 29 · B18 同一手的併發 HTTP 請求只有一筆確認

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、moves、savedGame
- **意圖**：防止同一手的併發 HTTP 請求只有一筆確認規則失效。
- **前置條件**：Fixture「HTTP 空盤」，每組新案
- **輸入**：同 ID 子例 M 兩次並發 G/1/1；不同 ID 子例 M 並發 G/1/1 與 G/1/7
- **觀測通道**：兩個 HTTP 結果、moves、savedGame
- **預期輸出**：同 ID 各 200、收據相同、恰一手欄 1；不同 ID 恰一 200、另一拒絕、唯一手與成功者相符；成功快照皆輪 H
- **必須不變**：G 與 M 先手
- **預期 Red**：同手兩次生效，或確認後還是 M 回合
- **需求依據**：FR-005、FR-016、SC-003

#### 30 · B19a 四種連線方向均確認先手獲勝

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止四種連線方向均確認先手獲勝規則失效。
- **前置條件**：Fixture「HTTP 空盤」，盤面資料四條連四序列各一局
- **輸入**：依序送各欄，最後第 7／7／11／11 手為 M
- **觀測通道**：逐手 HTTP、最後保存首讀
- **預期輸出**：終手前 in_progress；終手均 200、connect_four、winnerMemberId=M、下一手/當前席 null；保存手數 7／7／11／11
- **必須不變**：最後一手前先前所有格值
- **預期 Red**：斜向第 11 手後仍 in_progress
- **需求依據**：FR-006、US1-6

#### 31 · B19b 滿盤無連四才確認和局

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止滿盤無連四才確認和局規則失效。
- **前置條件**：Fixture「HTTP 空盤」，滿盤和局序列
- **輸入**：輪流下前 41 手後，H 第 42 手欄 1
- **觀測通道**：終手前後 HTTP、終手 savedGame 首讀
- **預期輸出**：第 41 手 in_progress，第 42 手 200、moveCount=42、無空格、draw、勝方與下一手 null，保存 draw
- **必須不變**：前 41 手
- **預期 Red**：第 42 手仍 in_progress，或任一方被判勝
- **需求依據**：FR-006、US1-6

#### 32 · B19c 第 42 手連四優先於和局

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST moves、savedGame
- **意圖**：防止第 42 手連四優先於和局規則失效。
- **前置條件**：Fixture「HTTP 空盤」，滿盤連四序列
- **輸入**：下前 41 手後，H 第 42 手欄 5
- **觀測通道**：終手前後 HTTP、終手 savedGame 首讀
- **預期輸出**：第 41 手 in_progress，第 42 手 200、moveCount=42、無空格，connect_four/H，保存等值
- **必須不變**：前 41 手
- **預期 Red**：滿盤結果回 draw
- **需求依據**：FR-006、US1-6


#### 33 · J01 從邀請到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2、B1/B2/B3／兩頁使用者操作及同步
- **意圖**：防止兩位朋友無法在同房完成同一盤棋。
- **前置條件**：環境「資料庫」「時序」「身分與輸入」，小明與小華用獨立頁面。
- **輸入**：
  1. 兩頁選「線上雙人」。小明輸入「小明」按「建立房間」；小華輸入「小華」和顯示的 K，按「加入房間」。
  2. 小明按「準備」，再由小華按「準備」。重送小華這次已確認的準備請求。
  3. 按畫面回合，由先手／次手逐手下欄 1、2、1、2、1、2，單手確認後才下下一手。
  4. 先手按第 1 欄下第 7 手。
- **觀測通道**：兩頁房碼、座位、棋盤、回合文字、手數、每欄可用性與終局提示；準備回應 G。
- **預期輸出**：
  1. 同碼同房、小明和小華各一相異席位。
  2. 單席準備時仍等候；兩席準備後兩頁同一 G、0 手空盤、同一人先手；重送後仍是原 G。
  3. 每手兩頁有同樣的盤面、手數與下一位行棋者。等待者欄位停用，輪到者可選未滿欄。
  4. 兩頁顯示先手獲勝、7 手、欄 1 的底部四格皆為先手顏色，兩頁均鎖盤。
- **必須不變**：兩頁各自的身分、房碼與開局後棋局 ID。
- **預期 Red**：重送顯示第二棋局，或第 7 手後兩頁顯示不同勝方。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、FR-016、SC-001、US1-1、US1-3、US1-4、US1-6。

#### 34 · F01 兩空格暱稱顯示缺少提示

- **類型**：TDD Slice
- **介面／seam**：F1／建房表單
- **意圖**：防止兩空格暱稱顯示缺少提示規則失效。
- **前置條件**：環境「時序」，新分頁進入線上雙人
- **輸入**：暱稱輸入兩個 ASCII 空格，按建立房間
- **觀測通道**：欄位下方與房間畫面
- **預期輸出**：顯示「請輸入暱稱」，仍是入房表單
- **必須不變**：原本未加入任何房間
- **預期 Red**：畫面進入等候房或不顯示缺少暱稱提示
- **需求依據**：FR-001

#### 35 · F02 空房碼顯示缺少提示

- **類型**：TDD Slice
- **介面／seam**：F1／加入表單
- **意圖**：防止空房碼顯示缺少提示規則失效。
- **前置條件**：環境「時序」，新分頁進入線上雙人
- **輸入**：暱稱小華、房碼留空，按加入房間
- **觀測通道**：房碼欄與畫面
- **預期輸出**：「請輸入房碼」，仍是入房表單
- **必須不變**：暱稱小華及未入房狀態
- **預期 Red**：畫面發出成功入房提示
- **需求依據**：FR-001

#### 36 · F03 同房舊版本晚到不能回退棋盤

- **類型**：TDD Slice
- **介面／seam**：F2／已開局棋盤與 sync 回應交付
- **意圖**：防止同房舊版本晚到不能回退棋盤規則失效。
- **前置條件**：Fixture「雙頁開局」，手數送到恰可區分的兩個真實快照
- **輸入**：持住同房 revision 8 的首手快照（欄 1、手數 1、次手回合），先交付 revision 9 的第二手快照（欄 7、手數 2、先手回合），再放行 8。若服務產生其他版本號，保留真實快照內容，於回應交付時固定版本刺激為 8/9
- **觀測通道**：第二份與晚到回應各交付後的盤面、手數與欄位狀態
- **預期輸出**：放行 8 後仍兩手（底格欄 1/7），先手回合；按本頁身分只開放當前席
- **必須不變**：revision 9 已呈現的兩格、手數、操作資格
- **預期 Red**：畫面回成一手或錯開次手操作
- **需求依據**：FR-004、US1-4

#### 37 · F04 其他房間的較高版本不覆蓋目前房

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與 sync 回應交付
- **意圖**：防止其他房間的較高版本不覆蓋目前房規則失效。
- **前置條件**：Fixture「雙頁一手」，另建立有效異房 S
- **輸入**：先呈現 R 原快照，再在 R 的另一次待完成回應上交付 S 的較高 revision 快照，S 在不同欄已走兩手
- **觀測通道**：目前房碼、盤面、手數、回合與按鈕
- **預期輸出**：仍顯示 R 的原 1 手欄 1 與原行棋者
- **必須不變**：R 的房碼與席位
- **預期 Red**：異房兩手盤面覆蓋 R
- **需求依據**：FR-004、US1-4

#### 38 · F05 同機雙人仍可交替落子

- **類型**：TDD Slice
- **介面／seam**：F1／同機雙人入口與棋盤
- **意圖**：防止同機雙人仍可交替落子規則失效。
- **前置條件**：環境「時序」，新首頁
- **輸入**：按同機雙人，依序選欄 1、2，再返回模式選單
- **觀測通道**：同機棋盤、回合、選單
- **預期輸出**：欄 1、2 的底格有不同色棋子，兩手後輪到第一個顏色，能回模式選單
- **必須不變**：無，開始前僅模式選單
- **預期 Red**：第二手未換色或無法回選單
- **需求依據**：FR-017、US1-8

#### 39 · F06 人機模式仍有電腦回合

- **類型**：TDD Slice
- **介面／seam**：F1／人機對戰與棋盤
- **意圖**：防止人機模式仍有電腦回合規則失效。
- **前置條件**：環境「時序」，新首頁
- **輸入**：按人機對戰，玩家獲允許時選欄 1，再返回模式選單
- **觀測通道**：座位、行棋狀態與盤面
- **預期輸出**：有玩家／電腦席；玩家落子確認後電腦增加一顆不同色棋，電腦走棋期間欄位停用；可回選單
- **必須不變**：玩家已落棋子的座標與顏色
- **預期 Red**：電腦回合只有玩家仍可走棋，或始終沒有電腦棋子
- **需求依據**：FR-017、US1-8

#### 40 · F07 線上棋盤呈現指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1/F2／模式選單與棋盤樣式
- **意圖**：防止線上棋盤呈現指定配色與字體規則失效。
- **前置條件**：Fixture「雙頁開局」
- **輸入**：先手第 1 欄、次手第 7 欄；查看兩頁線上棋盤
- **觀測通道**：畫面與可見元素的計算樣式
- **預期輸出**：背景 #0B1630、面板與棋盤 #15294B、紅 #F76472、黃 #FFD15C；字體 system-ui 字族序列帶 sans-serif，兩席與棋色有文字名稱
- **必須不變**：雙席與棋局
- **預期 Red**：棋子同色，或線上版未採深藍背景
- **需求依據**：FR-018、US1-8


#### 41 · N01 對手在確認後 2 秒內看到棋步與回合

- **類型**：NFR 驗證
- **介面／seam**：F2、B2/B3／落子成功回應及對手畫面
- **意圖**：防止線上同步超過本機 2 秒門檻。
- **前置條件**：環境「時序」「時間」，每局重建 Fixture「雙頁開局」。兩頁皆連線、前景狀態、無額外網路延遲。
- **量測步驟**：三局各六手，先手與次手輪流走欄 1、2、1、2、1、2。每次以落子成功確認事件為起點，至對手頁同時顯示該手棋子及新回合時停止，以同一單調時間基準記錄，再下下一手。
- **觀測通道**：成功回應及對手可見盤面、手數、回合轉換的時間。
- **通過門檻**：18 次有效樣本各為 0–2000 ms；任何一次超過 2000 ms 或 2 秒內僅更新其一即失敗。
- **執行時機**：US1 J01 及 F03–04 完成後，於本機隔離測試環境執行。
- **需求依據**：FR-004、NFR-001、SC-002、US1-4。

### US2 離線後在期限內續局

#### 42 · D12 滿五秒暫離即阻止行棋

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、sync、members、moves、savedGame
- **意圖**：防止滿五秒暫離即阻止行棋規則失效。
- **前置條件**：Fixture「Store 一手」，M=T0，H 於 T0+4.500 秒單獨 sync；每組重置
- **輸入**：輪到 H 的第 2 手欄 7，分別令 play 時點 T0+4.999 秒與 T0+5.000 秒
- **觀測通道**：play 回傳與首次 moves、members、savedGame
- **預期輸出**：4.999 秒接受第 2 手；5.000 秒拒絕且只有原第 1 手，無終局；不先用 sync 取證
- **必須不變**：兩案 M=T0、H=T0+4.500 秒，前一手與原 G
- **預期 Red**：5.000 秒仍保存第 2 手，或 4.999 秒開始拒絕
- **需求依據**：FR-009、FR-010、US2-2

#### 43 · D13 期限前原席返回只續自己的期限

- **類型**：TDD Slice
- **介面／seam**：D2/D3／sync、members、savedGame
- **意圖**：防止期限前原席返回只續自己的期限規則失效。
- **前置條件**：Fixture「Store 一手」，M=T0；H 於 T0+26 秒 sync 以保持未到期；獨立 Store
- **輸入**：M 於 T0+29.999 秒以原憑證 sync
- **觀測通道**：Membership、立即 members、savedGame
- **預期輸出**：原 M 席返回，room playing，M 時戳等於 T0+29.999 秒，H 仍 T0+26 秒；G 與第 1 手可讀回
- **必須不變**：原位、原第 1 手、H 時間
- **預期 Red**：M 被判過期，或 H 時戳也變成 29.999 秒
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### 44 · D14 到期原席返回僅讀已裁定勝負

- **類型**：TDD Slice
- **介面／seam**：D2/D3／sync、savedGame、members
- **意圖**：防止到期原席返回僅讀已裁定勝負規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+26 秒
- **輸入**：M 於 T0+30 秒 sync
- **觀測通道**：Membership 回傳、立即 savedGame、members
- **預期輸出**：finished，timeout，H 獲勝；M 查回裁定且 lastSeenAt=T0
- **必須不變**：原 G、第 1 手、H 在線時刻
- **預期 Red**：M 時戳續期，或 savedGame 仍 in_progress
- **需求依據**：FR-010、US2-4

#### 45 · D15 一席到期且對手離線未到期時繼續等待

- **類型**：TDD Slice
- **介面／seam**：D2/D3／sync、savedGame、members
- **意圖**：防止一席到期且對手離線未到期時繼續等待規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+10 秒
- **輸入**：M 於 T0+30 秒 sync
- **觀測通道**：回傳房狀態、立即 savedGame、members
- **預期輸出**：paused，盤仍 in_progress，無勝方；M 返回只讀
- **必須不變**：M=T0、H=T0+10 秒及原第 1 手
- **預期 Red**：立刻判 H 獲勝，或 M 時戳被更新
- **需求依據**：FR-010、US2-4

#### 46 · D16 等待後未到期的對手返回即保存其勝局

- **類型**：TDD Slice
- **介面／seam**：D2/D3／sync、members、savedGame
- **意圖**：防止等待後未到期的對手返回即保存其勝局規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+10 秒；T0+30 秒由 M sync 先確認 D15 的等待
- **輸入**：H 於 T0+32 秒 sync
- **觀測通道**：回傳、立即 savedGame 和 members
- **預期輸出**：finished、timeout/H；H 時戳 T0+32 秒
- **必須不變**：M=T0、原 G 與棋步
- **預期 Red**：H 回來後仍等待，或作廢
- **需求依據**：FR-010、US2-4

#### 47 · D17 等待後雙方達到期限即保存作廢

- **類型**：TDD Slice
- **介面／seam**：D2/D3／sync、members、savedGame
- **意圖**：防止等待後雙方達到期限即保存作廢規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+10 秒；T0+30 秒 M sync 形成等待
- **輸入**：H 於 T0+40 秒 sync
- **觀測通道**：回傳、立即 savedGame 和 members
- **預期輸出**：finished、void、勝方 null；H 無法續期
- **必須不變**：M=T0、H=T0+10 秒、原 G 與第 1 手
- **預期 Red**：H 在其第 30 秒仍勝出或被續期
- **需求依據**：FR-010、US2-4

#### 48 · D18 獨立時間評估提交應有的期限結果

- **類型**：TDD Slice
- **介面／seam**：D2/D3／assessRooms、savedGame、members、play
- **意圖**：防止獨立時間評估提交應有的期限結果規則失效。
- **前置條件**：Fixture「Store 時間分布」各用一手盤；M=T0，H 在 5 秒子例於 +4.500 秒 sync、逾時勝子例於 +26 秒 sync、作廢子例仍 T0
- **輸入**：分別於 T0+5 秒或 +30 秒執行 assessRooms；5 秒案首讀完結果與時間後 H play(G,2,7)
- **觀測通道**：評估返回後首次 savedGame、members；5 秒案再查 play 結果
- **預期輸出**：5 秒原局仍 in_progress，H 落子被拒；30 秒勝例保存 timeout/H，雙到期保存 void/null
- **必須不變**：各案原第 1 手及兩席在線時戳
- **預期 Red**：評估後首讀 timeout/void 案仍 in_progress；或 5 秒後 H 可下棋
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### 49 · D19 終局在離房同步評估之後保持

- **類型**：TDD Slice
- **介面／seam**：D2/D3／leave、sync、assessRooms、savedGame
- **意圖**：防止終局在離房同步評估之後保持規則失效。
- **前置條件**：Fixture「Store 空盤」走直線七手，保存 connect_four/M；各分支重建
- **輸入**：原 H 於 T0+1 秒離開；或原 M 於 T0+30 秒 sync；或 T0+30 秒評估；各案只做一種後續操作
- **觀測通道**：每案操作後第一次 savedGame，與輸入前比對
- **預期輸出**：仍同一 G，connect_four/M，七手
- **必須不變**：終局型別、勝方、手數與棋步
- **預期 Red**：讀到 resignation、timeout 或 void
- **需求依據**：FR-006、FR-016

#### 50 · D20 逾期當前席的落子觸發對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、savedGame、moves、members
- **意圖**：防止逾期當前席的落子觸發對手逾時勝規則失效。
- **前置條件**：Fixture「Store 時間分布」，Store 空盤；M=T0，H=T0+26 秒；不啟用背景。
- **輸入**：T0+30 秒由 M，G/1/1 play，使用原憑證與新 ID。
- **觀測通道**：play 拒絕後立即 savedGame/moves/members，期間無 sync、leave、chat 或第二次評估。
- **預期輸出**：拒絕，savedGame 為 timeout/H
- **必須不變**：兩席原 lastSeenAt 與原棋步、棋局 ID。
- **預期 Red**：in_progress 或新增棋步
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### 51 · D21 在線當前席不得在已獲逾時勝後落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、savedGame、moves、members
- **意圖**：防止在線當前席不得在已獲逾時勝後落子規則失效。
- **前置條件**：Fixture「Store 時間分布」，Store 一手；M=T0，H=T0+26 秒；不啟用背景。
- **輸入**：T0+30 秒由 H，G/2/7 play，使用原憑證與新 ID。
- **觀測通道**：play 拒絕後立即 savedGame/moves/members，期間無 sync、leave、chat 或第二次評估。
- **預期輸出**：拒絕，savedGame 為 timeout/H
- **必須不變**：兩席原 lastSeenAt 與原棋步、棋局 ID。
- **預期 Red**：第 2 手被接受或漏存勝局
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### 52 · D22 逾期當前席落子時保留未到期對手的等待

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、savedGame、moves、members
- **意圖**：防止逾期當前席落子時保留未到期對手的等待規則失效。
- **前置條件**：Fixture「Store 時間分布」，Store 空盤；M=T0，H=T0+10 秒；不啟用背景。
- **輸入**：T0+30 秒由 M，G/1/1 play，使用原憑證與新 ID。
- **觀測通道**：play 拒絕後立即 savedGame/moves/members，期間無 sync、leave、chat 或第二次評估。
- **預期輸出**：拒絕，savedGame 為 in_progress/無勝方。等待可見結果由 D15/B27c 取證
- **必須不變**：兩席原 lastSeenAt 與原棋步、棋局 ID。
- **預期 Red**：誤存 timeout/H 或寫入第 1 手
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### 53 · D23 雙逾期的落子按作廢保存

- **類型**：TDD Slice
- **介面／seam**：D2/D3／play、savedGame、moves、members
- **意圖**：防止雙逾期的落子按作廢保存規則失效。
- **前置條件**：Fixture「Store 時間分布」，Store 一手；M=H=T0；不啟用背景。
- **輸入**：T0+30 秒由 H，G/2/7 play，使用原憑證與新 ID。
- **觀測通道**：play 拒絕後立即 savedGame/moves/members，期間無 sync、leave、chat 或第二次評估。
- **預期輸出**：拒絕，savedGame 為 void/無勝方
- **必須不變**：兩席原 lastSeenAt 與原棋步、棋局 ID。
- **預期 Red**：仍 in_progress 或新增一手
- **需求依據**：FR-005、FR-009、FR-010、US2-4

#### 54 · D24 逾期席離開應先保存對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：D2/D3／leave、savedGame、members
- **意圖**：防止逾期席離開應先保存對手逾時勝規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+26 秒；不啟用背景。
- **輸入**：T0+30 秒 M 以原憑證、新 ID、該時刻 Clock 呼叫 leave(R)。
- **觀測通道**：回傳後立即 savedGame 與 members，在任何續期或評估前。
- **預期輸出**：拒絕，timeout/H；兩席仍可由 members 讀到
- **必須不變**：原棋步及仍可讀的原席位時戳。
- **預期 Red**：寫成 resignation 或 M 被釋位
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 55 · D25 逾期席離開不能終止對手的等待

- **類型**：TDD Slice
- **介面／seam**：D2/D3／leave、savedGame、members
- **意圖**：防止逾期席離開不能終止對手的等待規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+10 秒；不啟用背景。
- **輸入**：T0+30 秒 M 以原憑證、新 ID、該時刻 Clock 呼叫 leave(R)。
- **觀測通道**：回傳後立即 savedGame 與 members，在任何續期或評估前。
- **預期輸出**：拒絕，in_progress/null；兩席仍有效，等待可見結果見 B28b
- **必須不變**：原棋步及仍可讀的原席位時戳。
- **預期 Red**：誤判 H 勝或 M 席被釋出
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 56 · D26 離線未到期原席仍可離開及認輸

- **類型**：TDD Slice
- **介面／seam**：D2/D3／leave、savedGame、members
- **意圖**：防止離線未到期原席仍可離開及認輸規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=T0，H=T0+10 秒；不啟用背景。
- **輸入**：T0+30 秒 H 以原憑證、新 ID、該時刻 Clock 呼叫 leave(R)。
- **觀測通道**：回傳後立即 savedGame 與 members，在任何續期或評估前。
- **預期輸出**：確認離開並釋出 H，resignation/M；M 仍有原時戳
- **必須不變**：原棋步及仍可讀的原席位時戳。
- **預期 Red**：拒絕合格 H 或以返回使 H 逾時獲勝
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 57 · D27 雙逾期的離開按作廢保存

- **類型**：TDD Slice
- **介面／seam**：D2/D3／leave、savedGame、members
- **意圖**：防止雙逾期的離開按作廢保存規則失效。
- **前置條件**：Fixture「Store 時間分布」用一手盤，M=H=T0；不啟用背景。
- **輸入**：T0+30 秒 M 以原憑證、新 ID、該時刻 Clock 呼叫 leave(R)。
- **觀測通道**：回傳後立即 savedGame 與 members，在任何續期或評估前。
- **預期輸出**：拒絕，void/null；兩席保留
- **必須不變**：原棋步及仍可讀的原席位時戳。
- **預期 Red**：仍 in_progress、誤存 resignation 或刪除 M
- **需求依據**：FR-008、FR-010、FR-016、US2-4


#### 58 · B20 精確五秒門檻從可下切至等待

- **類型**：TDD Slice
- **介面／seam**：B2/B3/D2／POST sync、moves、savedGame
- **意圖**：防止精確五秒門檻從可下切至等待規則失效。
- **前置條件**：Fixture「HTTP 一手」，H 於 +4.500 秒 sync，M 留 T0；各組獨立
- **輸入**：H 第 2 手欄 7，於 +4.999 秒及 +5.000 秒各送一案；拒絕後先讀 savedGame，再由 H sync
- **觀測通道**：落子回應、savedGame 首讀、sync
- **預期輸出**：4.999 秒 200 且 2 手；5 秒 409 GAME_PAUSED，僅 1 手，其後 sync 顯示 paused、M presence=away
- **必須不變**：前一手；5 秒組保存仍 in_progress
- **預期 Red**：5 秒的合法請求增加第 2 手
- **需求依據**：FR-009、US2-2

#### 59 · B21 期限前同步原席恢復行棋權

- **類型**：TDD Slice
- **介面／seam**：B3/D3／POST sync、members
- **意圖**：防止期限前同步原席恢復行棋權規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤；M=T0、H=T0+26 秒
- **輸入**：M 以原 Bearer 於 T0+29.999 秒 POST sync
- **觀測通道**：HTTP 快照及 members 首讀
- **預期輸出**：200，R/G、原 M、playing、canAct=true，moveCount=1，原欄 1 底格仍在，盤面輪 H 第 2 手；僅 M 時戳變為 +29.999 秒
- **必須不變**：H=T0+26 秒、原席位及盤面
- **預期 Red**：進入 timeout，或兩人時戳一起刷新
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### 60 · B22 服務重啟後原席仍從同庫續局

- **類型**：TDD Slice
- **介面／seam**：B1/B2/B3／POST join、sync、moves
- **意圖**：防止服務重啟後原席仍從同庫續局規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤，M=T0，H=+26 秒
- **輸入**：保留資料庫，停止並重新啟動服務；+29.999 秒 M 用原 Bearer 同步。X 只持房碼 K 嘗試 join，再以 X Bearer 對 R sync；各路隔開
- **觀測通道**：重啟後 HTTP 快照及 X 的兩個介面回應
- **預期輸出**：M 取得原 R、G、同一 M、原手數與欄 1 底格，輪 H 第 2 手；X 的 join 409 ROOM_UNAVAILABLE，sync 403 ROOM_FORBIDDEN，無原房狀態
- **必須不變**：原席位、房間、盤面/回合，H 的時間
- **預期 Red**：重啟開新局，或持碼者取得舊席
- **需求依據**：FR-011、FR-015、US2-3

#### 61 · B23 具資格原席離開確認對手認輸勝

- **類型**：TDD Slice
- **介面／seam**：B3/D2／POST leave、savedGame
- **意圖**：防止具資格原席離開確認對手認輸勝規則失效。
- **前置條件**：Fixture「HTTP 一手」；正常案在 +1 秒；暫停案 M 留 T0、H 在 +4.500 秒 sync，+5 秒由 H sync 確認 paused
- **輸入**：M 按原憑證送 leave；正常 +1 秒、暫停 +5 秒
- **觀測通道**：HTTP、savedGame 首讀
- **預期輸出**：均 200，保存 resignation/H、1 手，離開結束後無新手
- **必須不變**：原 G、第 1 手
- **預期 Red**：暫停中的 M 被誤拒，或結果仍 in_progress
- **需求依據**：FR-008、US2-1

#### 62 · B24 已確認終局的同步和離開不能改判

- **類型**：TDD Slice
- **介面／seam**：B3/D2／POST sync、leave、savedGame
- **意圖**：防止已確認終局的同步和離開不能改判規則失效。
- **前置條件**：Fixture「HTTP 直線六手」，M 第 7 手欄 1 先確認 connect_four
- **輸入**：H 於 +1 秒 leave；另案 M 於 +30 秒 sync
- **觀測通道**：對應 HTTP、savedGame 首讀
- **預期輸出**：H leave 成功；M sync 200 回 finished、connect_four/M；兩輪保存都同原終局
- **必須不變**：七手、G、勝方、結果
- **預期 Red**：leave 改寫成 resignation，或 sync 改成 void
- **需求依據**：FR-006、FR-016

#### 63 · B25 同步回傳期限三態與過期原席的只讀資格

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST sync、members、savedGame
- **意圖**：防止同步回傳期限三態與過期原席的只讀資格規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤。M=T0；H 分別為 +26、+10 或 T0 秒
- **輸入**：M 在 +30 秒 sync；+10 秒子例從等待另分 H 於 +32 秒 sync 或 H 於 +40 秒 sync
- **觀測通道**：每個 HTTP 回應與每步立即保存首讀
- **預期輸出**：M 均 200、canAct=false 且不續期；依序含 finished/timeout/H、paused/in_progress/null、finished/void/null；等待後 H 於 +32 秒返回保存 timeout/H，於 +40 秒返回保存 void/null
- **必須不變**：M 均 200、canAct=false 且不續期。H=+26 秒時 finished/timeout/H，H=+10 秒時 paused/in_progress/null，H=T0 時 finished/void/null。等待分支於 +32 秒由 H 返回保存 timeout/H，於 +40 秒由 H 返回保存 void/null。
- **預期 Red**：逾期 M 可操作，或本應等待時即判 H 勝
- **需求依據**：FR-010、US2-4

#### 64 · B26 無客戶端寫入時定時工作推進到期裁定

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／定時評估連接、savedGame、members、F3
- **意圖**：防止無客戶端寫入時定時工作推進到期裁定規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤。M=T0；H 分別為 +4.500、+26 秒或 T0，無前景同步
- **輸入**：推到 +5 或 +30 秒，停止所有客戶端寫入；觀察排程後結果。5 秒案完成初讀後才讓 H 觀察並試第 2 手欄 7
- **觀測通道**：到期以 savedGame 唯讀等待狀態事件，members 比對；5 秒保留 UI 暫停與 B20 行棋觀察
- **預期輸出**：到期兩案從唯讀得到 timeout/H 或 void/null；5 秒案顯示等待且拒絕落子，持久暫停首讀見風險
- **必須不變**：原棋步、兩席在線時戳
- **預期 Red**：無客戶端寫入時終局一直未保存，或 5 秒後仍可下棋
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### 65 · B27a 逾期當前席的落子觸發對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST moves、savedGame、members
- **意圖**：防止逾期當前席的落子觸發對手逾時勝規則失效。
- **前置條件**：Fixture「HTTP 時間分布」，空盤，M=T0、H=+26 秒；段內不發其他命令。
- **輸入**：T0+30 秒 M POST moves，gameId=G、turnNumber=1、columnNumber=1，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後先 savedGame/members，才可同步；獨立歸因依對應 Store 案。
- **預期輸出**：403 RECONNECT_EXPIRED，首次保存讀到 timeout/H。
- **必須不變**：棋步保持原值，兩人的 lastSeenAt 皆維持原值。
- **預期 Red**：HTTP 接受新棋步，或首讀裁定與該時間分布不符。
- **需求依據**：FR-005、FR-010、US2-4

#### 66 · B27b 在線當前席不得在已獲逾時勝後落子

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST moves、savedGame、members
- **意圖**：防止在線當前席不得在已獲逾時勝後落子規則失效。
- **前置條件**：Fixture「HTTP 時間分布」，一手盤，M=T0、H=+26 秒；段內不發其他命令。
- **輸入**：T0+30 秒 H POST moves，gameId=G、turnNumber=2、columnNumber=7，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後先 savedGame/members，才可同步；獨立歸因依對應 Store 案。
- **預期輸出**：409 GAME_FINISHED，首次保存讀到 timeout/H。
- **必須不變**：棋步保持原值，兩人的 lastSeenAt 皆維持原值。
- **預期 Red**：HTTP 接受新棋步，或首讀裁定與該時間分布不符。
- **需求依據**：FR-005、FR-010、US2-4

#### 67 · B27c 逾期當前席落子時保留未到期對手的等待

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST moves、savedGame、members
- **意圖**：防止逾期當前席落子時保留未到期對手的等待規則失效。
- **前置條件**：Fixture「HTTP 時間分布」，空盤，M=T0、H=+10 秒；段內不發其他命令。
- **輸入**：T0+30 秒 M POST moves，gameId=G、turnNumber=1、columnNumber=1，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後先 savedGame/members，才可同步；獨立歸因依對應 Store 案。
- **預期輸出**：403 RECONNECT_EXPIRED，首次保存讀到 in_progress/null，若後續由逾期 M 查同步畫面則為 paused。
- **必須不變**：棋步保持原值，兩人的 lastSeenAt 皆維持原值。
- **預期 Red**：HTTP 接受新棋步，或首讀裁定與該時間分布不符。
- **需求依據**：FR-005、FR-010、US2-4

#### 68 · B27d 雙逾期的落子按作廢保存

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST moves、savedGame、members
- **意圖**：防止雙逾期的落子按作廢保存規則失效。
- **前置條件**：Fixture「HTTP 時間分布」，一手盤，M=H=T0；段內不發其他命令。
- **輸入**：T0+30 秒 H POST moves，gameId=G、turnNumber=2、columnNumber=7，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後先 savedGame/members，才可同步；獨立歸因依對應 Store 案。
- **預期輸出**：403 RECONNECT_EXPIRED，首次保存讀到 void/null。
- **必須不變**：棋步保持原值，兩人的 lastSeenAt 皆維持原值。
- **預期 Red**：HTTP 接受新棋步，或首讀裁定與該時間分布不符。
- **需求依據**：FR-005、FR-010、US2-4

#### 69 · B28a 逾期席離開應先保存對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST leave、savedGame、members
- **意圖**：防止逾期席離開應先保存對手逾時勝規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤，M=T0，H=+26 秒；無其他客戶端命令。
- **輸入**：+30 秒 M 送 leave，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後立即 savedGame 和 members；如需畫面則排在首讀之後。
- **預期輸出**：403 RECONNECT_EXPIRED；timeout/H，M 仍有有效席。
- **必須不變**：原 G、第 1 手及仍可獨立讀到的時戳。
- **預期 Red**：錯把過期席的請求判為認輸，或合格席離開後仍不保存勝局。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 70 · B28b 逾期席離開不能終止對手的等待

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST leave、savedGame、members
- **意圖**：防止逾期席離開不能終止對手的等待規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤，M=T0，H=+10 秒；無其他客戶端命令。
- **輸入**：+30 秒 M 送 leave，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後立即 savedGame 和 members；如需畫面則排在首讀之後。
- **預期輸出**：403 RECONNECT_EXPIRED；in_progress/null，M 仍有席；其後 M 查詢顯示 paused。
- **必須不變**：原 G、第 1 手及仍可獨立讀到的時戳。
- **預期 Red**：錯把過期席的請求判為認輸，或合格席離開後仍不保存勝局。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 71 · B28c 離線未到期原席仍可離開及認輸

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST leave、savedGame、members
- **意圖**：防止離線未到期原席仍可離開及認輸規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤，M=T0，H=+10 秒；無其他客戶端命令。
- **輸入**：+30 秒 H 送 leave，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後立即 savedGame 和 members；如需畫面則排在首讀之後。
- **預期輸出**：200；resignation/M，H 不在 members。
- **必須不變**：原 G、第 1 手及仍可獨立讀到的時戳。
- **預期 Red**：錯把過期席的請求判為認輸，或合格席離開後仍不保存勝局。
- **需求依據**：FR-008、FR-010、FR-016、US2-4

#### 72 · B28d 雙逾期的離開按作廢保存

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST leave、savedGame、members
- **意圖**：防止雙逾期的離開按作廢保存規則失效。
- **前置條件**：Fixture「HTTP 時間分布」用一手盤，M=H=T0；無其他客戶端命令。
- **輸入**：+30 秒 M 送 leave，原 Bearer、新 ID。
- **觀測通道**：HTTP 回應後立即 savedGame 和 members；如需畫面則排在首讀之後。
- **預期輸出**：403 RECONNECT_EXPIRED；void/null，M 仍有席。
- **必須不變**：原 G、第 1 手及仍可獨立讀到的時戳。
- **預期 Red**：錯把過期席的請求判為認輸，或合格席離開後仍不保存勝局。
- **需求依據**：FR-008、FR-010、FR-016、US2-4


#### 73 · J02 一手後斷線、重連與到期

- **類型**：Acceptance Journey
- **介面／seam**：F2/F3、B3／盤面、重整、離開與同步
- **意圖**：防止玩家失去原位或看到錯誤的等待及逾期結果。
- **前置條件**：Fixture「雙頁一手」；固定由小明先手。每條結局從獨立同樣的一手房開始。指定斷線與時間透過「環境」控制。
- **輸入**：
  1. 保留兩頁一手盤，停止小明連線；+4.500 秒讓小華單獨同步，+5 秒讓小華觀察並嘗試走第 2 手。
  2. 期限前返回房：+26 秒小華同步，+29.999 秒恢復小明連線並重整原頁。
  3. 逾時勝房：+26 秒小華同步，+30 秒前小明維持斷線，+30 秒由小華查看；再讓小明重整。
  4. 雙逾時房：兩人自 T0 都不再同步，+30 秒恢復兩頁查看。
  5. 認輸房：先手下一手後按「離開房間」，確認「離開將判為認輸」，另一頁查看。
- **觀測通道**：兩頁房碼、座位、棋盤、手數、回合、狀態文字及各欄可操作性。
- **預期輸出**：
  1. 小華看到「等待重連」、盤面仍一手，欄位停用。
  2. 小明回到同房同席；兩頁保留一手，僅小華可下第 2 手。
  3. 小華為勝方，顯示對手重連逾時並鎖盤；逾時小明重整後看見同一裁定。
  4. 兩頁顯示「對局作廢。雙方重連均已逾時」並鎖盤。
  5. 小華看到「小華獲勝。小明已認輸」並鎖盤。
- **必須不變**：各分支的原房、原棋局與首手棋步；有效返回時小明原身分及座色。
- **預期 Red**：5 秒仍可行棋，期限內重整回空盤，或雙逾時仍可操作。
- **需求依據**：FR-008、FR-009、FR-010、FR-011、FR-015、US2-1、US2-2、US2-3、US2-4。

### US3 在同一房間交換訊息

#### 74 · B31 房外身分不能讀寫房內聊天

- **類型**：TDD Slice
- **介面／seam**：B4／GET/POST messages
- **意圖**：防止房外身分不能讀寫房內聊天規則失效。
- **前置條件**：Fixture「HTTP 一手」。若需帶既有訊息，先完成 B32 後重跑本案有資料子例
- **輸入**：X 用 R GET、POST messageText=旁觀；缺 Bearer 各再送一次
- **觀測通道**：HTTP 回應；有資料子例由 M GET 讀回原清單
- **預期輸出**：X 各 403 ROOM_FORBIDDEN，缺 Bearer 各 401 UNAUTHORIZED；任何拒絕均無訊息內容
- **必須不變**：有資料子例既有訊息清單；原棋步
- **預期 Red**：X GET 回傳原訊息，或 X 的「旁觀」出現在房內
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### 75 · B32 有權雙席按房內序號提交及讀回

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D4／POST/GET messages、savedGame
- **意圖**：防止有權雙席按房內序號提交及讀回規則失效。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：M 送「你好」，H 送「開始吧」，兩席各 GET；POST 使用各自的新 ID
- **觀測通道**：兩次 HTTP 收據、兩份 GET 與 savedGame 首讀
- **預期輸出**：兩次 POST/GET 200；原發訊者 ID、暱稱小明/小華與文字精確相同，序號 1、2 依序；盤面、手數和輪替保留
- **必須不變**：原一手棋盤、G、輪 H
- **預期 Red**：兩席讀到相反順序，或發訊後輪到 M
- **需求依據**：FR-012、FR-015、US3-1

#### 76 · B33 純空白訊息被拒絕

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止純空白訊息被拒絕規則失效。
- **前置條件**：Fixture「雙訊息」
- **輸入**：M 送兩個 ASCII 空格
- **觀測通道**：POST、立即由 H GET
- **預期輸出**：400 MESSAGE_BLANK；訊息仍恰好序號 1、2
- **必須不變**：原清單順序、發訊者及文字
- **預期 Red**：回 400 卻多一筆空白訊息
- **需求依據**：FR-013、US3-2

#### 77 · B34 超過一百碼位的訊息被拒絕

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止超過一百碼位的訊息被拒絕規則失效。
- **前置條件**：Fixture「雙訊息」
- **輸入**：M 送 101 個「好」
- **觀測通道**：POST、立即由 H GET
- **預期輸出**：400 MESSAGE_TOO_LONG；訊息仍恰好序號 1、2
- **必須不變**：原兩筆與順序
- **預期 Red**：接受後截斷為 100 字或原樣保存 101 字
- **需求依據**：FR-013、US3-2

#### 78 · B35 合法訊息以碼位驗算且保留原文字

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止合法訊息以碼位驗算且保留原文字規則失效。
- **前置條件**：Fixture「HTTP 一手」，逐組重置
- **輸入**：M 送 1 個「😀」、99 個「好」、99 個「好」加一個「😀」；最後是 100 碼位、101 UTF-16 code units
- **觀測通道**：POST 收據、H 的 GET
- **預期輸出**：每案 200、恰一訊息序號 1，保留全部碼位，不截斷、不重編碼
- **必須不變**：原一手盤、輪次
- **預期 Red**：拒絕 100 碼位子例，或讀回的 😀 缺失
- **需求依據**：FR-012、FR-013

#### 79 · B36 帶標記的文字原樣讀回

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止帶標記的文字原樣讀回規則失效。
- **前置條件**：Fixture「雙訊息」
- **輸入**：M 送「<b>將軍</b>」，H GET
- **觀測通道**：POST 收據、GET 清單
- **預期輸出**：200，序號 3 的 messageText 按原碼位等於「<b>將軍</b>」，發訊人小明
- **必須不變**：前兩筆
- **預期 Red**：字串只存「將軍」或存成 HTML entity 文字
- **需求依據**：FR-012、FR-014、US3-3

#### 80 · B37 原操作 ID 並發時只保存一則訊息

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止原操作 ID 並發時只保存一則訊息規則失效。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：M 並發兩次送「你好」，原 Bearer、原 ID 相同
- **觀測通道**：兩次 POST、H GET
- **預期輸出**：均 200、收據與序號相同，列表只一筆，序號 1
- **必須不變**：盤面與回合
- **預期 Red**：列表出現兩筆「你好」
- **需求依據**：FR-012、FR-016

#### 81 · B38 不同席並發的序號唯一且讀回有序

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST/GET messages
- **意圖**：防止不同席並發的序號唯一且讀回有序規則失效。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：M/H 各用新 ID 並發送「你好」／「開始吧」
- **觀測通道**：兩個 POST 收據、兩席 GET
- **預期輸出**：兩筆均成功、序號集合恰 {1,2}；兩份清單恰按序號升序且人名、文字對應正確
- **必須不變**：原棋局、手數、回合
- **預期 Red**：兩則共用序號 1，或兩份 GET 排序不同
- **需求依據**：FR-012、FR-016

#### 82 · B39 服務重啟持久保留完成棋局及聊天

- **類型**：TDD Slice
- **介面／seam**：B3/B4/D2/D4／POST sync、GET messages、savedGame
- **意圖**：防止服務重啟持久保留完成棋局及聊天規則失效。
- **前置條件**：Fixture「雙訊息」，再交替走直線剩餘第 2–7 手至 connect_four/M，所有動作在 T0；原分頁身分留存
- **輸入**：同庫重啟服務，業務時間 +2 秒，M/H 原憑證各同步並 GET
- **觀測通道**：兩席 HTTP、savedGame
- **預期輸出**：原座、R、G，7 手與原落點、connect_four/M；已保存序號 1、2、姓名與原字串相同
- **必須不變**：完整已確認棋局、座位與訊息順序
- **預期 Red**：重啟後訊息清空或終局仍 in_progress
- **需求依據**：FR-015、SC-004、US3-1

#### 83 · B40 逾期席送訊時保存在線對手逾時勝

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST messages、savedGame、members、合法 GET（適用時）
- **意圖**：防止逾期席送訊時保存在線對手逾時勝規則失效。
- **前置條件**：Fixture「雙訊息」，以原身分同步建立時間分布 M=T0、H=+26 秒。不開前景自動同步。
- **輸入**：T0+30 秒由 M 帶原憑證、新 ID 送 messageText=「仍在」。
- **觀測通道**：POST 回應後立即 savedGame、members，適用時由 H GET；觀測前無其他客戶端寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀棋局為 timeout/H。H 首次合法 GET 只見原雙訊息。
- **必須不變**：原手數及棋步、兩席時戳；可有權讀取時，原兩筆文字與順序。
- **預期 Red**：H 讀到第 3 筆，或保存仍 in_progress
- **需求依據**：FR-010、FR-012、FR-013

#### 84 · B41 在線席送訊時保留應有的逾時勝局

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST messages、savedGame、members、合法 GET（適用時）
- **意圖**：防止在線席送訊時保留應有的逾時勝局規則失效。
- **前置條件**：Fixture「雙訊息」，以原身分同步建立時間分布 M=T0、H=+26 秒。不開前景自動同步。
- **輸入**：T0+30 秒由 H 帶原憑證、新 ID 送 messageText=「仍在」。
- **觀測通道**：POST 回應後立即 savedGame、members，適用時由 H GET；觀測前無其他客戶端寫入。
- **預期輸出**：200；首次唯讀棋局為 timeout/H。收據序號 3、原文「仍在」，H GET 恰讀回 1–3。
- **必須不變**：原手數及棋步、兩席時戳；可有權讀取時，原兩筆文字與順序。
- **預期 Red**：回應成功但首讀終局仍 in_progress，或新訊息遺失
- **需求依據**：FR-010、FR-012、FR-013

#### 85 · B42 逾期席送訊時維持對手的等待資格

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST messages、savedGame、members、合法 GET（適用時）
- **意圖**：防止逾期席送訊時維持對手的等待資格規則失效。
- **前置條件**：Fixture「雙訊息」，以原身分同步建立時間分布 M=T0、H=+10 秒。不開前景自動同步。
- **輸入**：T0+30 秒由 M 帶原憑證、新 ID 送 messageText=「仍在」。
- **觀測通道**：POST 回應後立即 savedGame、members，適用時由 H GET；觀測前無其他客戶端寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀棋局為 in_progress/null。H 依原會籍 GET 應只有原雙訊息；若另由 M sync 查畫面須在唯讀首讀後，預期 paused。
- **必須不變**：原手數及棋步、兩席時戳；可有權讀取時，原兩筆文字與順序。
- **預期 Red**：H 讀到第 3 筆，或誤判 timeout/H
- **需求依據**：FR-010、FR-012、FR-013

#### 86 · B43 離線未到期原席可在等待中提交聊天

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST messages、savedGame、members、合法 GET（適用時）
- **意圖**：防止離線未到期原席可在等待中提交聊天規則失效。
- **前置條件**：Fixture「雙訊息」，以原身分同步建立時間分布 M=T0、H=+10 秒。不開前景自動同步。
- **輸入**：T0+30 秒由 H 帶原憑證、新 ID 送 messageText=「仍在」。
- **觀測通道**：POST 回應後立即 savedGame、members，適用時由 H GET；觀測前無其他客戶端寫入。
- **預期輸出**：200；首次唯讀棋局為 in_progress/null；回應 room.status=paused。原文字、H 暱稱與序號 3；GET 依序僅 1、2、3。
- **必須不變**：原手數及棋步、兩席時戳；可有權讀取時，原兩筆文字與順序。
- **預期 Red**：送訊視為返回，寫成 timeout/H 或拒絕 H
- **需求依據**：FR-010、FR-012、FR-013

#### 87 · B44 雙席逾期的送訊仍應保存作廢

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST messages、savedGame、members、合法 GET（適用時）
- **意圖**：防止雙席逾期的送訊仍應保存作廢規則失效。
- **前置條件**：Fixture「雙訊息」，以原身分同步建立時間分布 M=H=T0。不開前景自動同步。
- **輸入**：T0+30 秒由 M 帶原憑證、新 ID 送 messageText=「仍在」。
- **觀測通道**：POST 回應後立即 savedGame、members，適用時由 H GET；觀測前無其他客戶端寫入。
- **預期輸出**：403 RECONNECT_EXPIRED；首次唯讀棋局為 void/null。雙席均無可證明訊息筆數的有權獨立首讀，保留 R4。
- **必須不變**：原手數及棋步、兩席時戳；可有權讀取時，原兩筆文字與順序。
- **預期 Red**：HTTP 接受該操作，或保存仍 in_progress
- **需求依據**：FR-010、FR-012、FR-013

#### 88 · B45 合法落子不續期

- **類型**：TDD Slice
- **介面／seam**：B2/D3／POST moves、members
- **意圖**：防止合法落子不續期規則失效。
- **前置條件**：Fixture「HTTP 空盤」
- **輸入**：T0+1 秒 M 送 G、第 1 手欄 1
- **觀測通道**：HTTP、members(R) 立即首讀
- **預期輸出**：200、保存第 1 手且輪 H，兩人仍 T0
- **必須不變**：M 及 H 原 lastSeenAt
- **預期 Red**：M 的時戳被刷新到 +1 秒
- **需求依據**：FR-005、FR-010

#### 89 · B46 離房不更新仍可觀測的對手期限

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST leave、members、savedGame
- **意圖**：防止離房不更新仍可觀測的對手期限規則失效。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0+1 秒 M 以原 Bearer、新 ID leave
- **觀測通道**：HTTP、立即 members/savedGame
- **預期輸出**：200，resignation/H；members 僅 H，H 的時間為 T0
- **必須不變**：H 的原 lastSeenAt、原第 1 手
- **預期 Red**：離房成功但 H 時戳更新
- **需求依據**：FR-008、FR-010

#### 90 · B47 合法送訊不續期

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3／POST messages、members、savedGame
- **意圖**：防止合法送訊不續期規則失效。
- **前置條件**：Fixture「HTTP 一手」
- **輸入**：T0+1 秒 H 送 messageText=你好、新 ID
- **觀測通道**：POST、立即 members/savedGame
- **預期輸出**：200，收據序號 1，棋局仍 in_progress，兩席為 T0
- **必須不變**：原盤面、輪次、兩人時戳
- **預期 Red**：送訊後 H 的時戳變為 +1 秒
- **需求依據**：FR-010、FR-012

#### 91 · B48 讀訊不續期也不改棋局

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3／GET messages、members、savedGame
- **意圖**：防止讀訊不續期也不改棋局規則失效。
- **前置條件**：Fixture「雙訊息」
- **輸入**：T0+1 秒 H GET messages
- **觀測通道**：GET、立即 members/savedGame
- **預期輸出**：200 且清單仍序號 1、2；時間為 T0，棋局仍 in_progress
- **必須不變**：內容、順序、原棋步與雙席時戳
- **預期 Red**：GET 後 H 時戳更新
- **需求依據**：FR-010、FR-012


#### 92 · J03 兩席交換訊息並驗證重整及訪客隔離

- **類型**：Acceptance Journey
- **介面／seam**：F3/F4、B3/B4／原頁房內聊天及重整
- **意圖**：防止只有一頁能讀到訊息、重整失序或房外看到房內資料。
- **前置條件**：Fixture「雙頁一手」，小美為第三個獨立情境，知道房碼但無原憑證。
- **輸入**：
  1. 小明輸入「你好」按「傳送」，等待兩頁均顯示再由小華輸入「開始吧」按「傳送」。
  2. 小明於未到期時重整同一頁，兩頁重新觀察。
  3. 小美對已知房間以自己的 Bearer 嘗試讀訊及送「旁觀」，看其頁面與回應。
- **觀測通道**：三頁聊天清單、兩房內頁手數／回合、房外請求回應。
- **預期輸出**：
  1. 兩房內頁依序呈現小明「你好」、小華「開始吧」，一手盤與原回合保留。
  2. 小明同一座位、房碼、棋步與手數恢復；兩頁清單的順序、姓名與文字一致。
  3. 小美看到 0 筆與限制提示「僅房內玩家可讀取或傳送訊息」；其回應無外洩；原兩頁沒新增「旁觀」。
- **必須不變**：原房內兩席、原棋步與回合；第 3 步前已確認的兩筆訊息。
- **預期 Red**：重整後清單逆序或清空，或小美看見至少一筆房內訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2。

#### 93 · F08 無效聊天文字顯示對應錯誤

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入與清單
- **意圖**：防止無效聊天文字顯示對應錯誤規則失效。
- **前置條件**：Fixture「雙頁一手」，先由小明送「你好」確認 1 筆
- **輸入**：小華分別輸入兩空格、101 個「好」後按傳送，各子例重置
- **觀測通道**：輸入區提示、原草稿及雙頁清單
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」；保留輸入及原清單
- **必須不變**：小明「你好」與原一手盤
- **預期 Red**：清單新增第二筆，或錯誤後原草稿消失
- **需求依據**：FR-013、US3-2

#### 94 · F09 帶標記訊息只呈現原樣純文字

- **類型**：TDD Slice
- **介面／seam**：F4／訊息清單中單一文字節點
- **意圖**：防止帶標記訊息只呈現原樣純文字規則失效。
- **前置條件**：Fixture「雙頁一手」
- **輸入**：小明輸入「<b>將軍</b>」按傳送
- **觀測通道**：小華頁的可見字串及訊息項目結構
- **預期輸出**：顯示字面「<b>將軍</b>」，該訊息沒有由內容產生的 b 元素
- **必須不變**：原盤面與回合
- **預期 Red**：只呈現粗體「將軍」
- **需求依據**：FR-014、US3-3

#### 95 · F10 持碼訪客的聊天限制可見且無資料

- **類型**：TDD Slice
- **介面／seam**：F3/F4／房外限制提示與清單
- **意圖**：防止持碼訪客的聊天限制可見且無資料規則失效。
- **前置條件**：Fixture「雙頁一手」，M 已送「你好」。X 為獨立房外頁
- **輸入**：小美填已知 K 嘗試讀取或傳送「旁觀」至該房的聊天入口；依 B31 驗證請求，UI 觀察房外限制
- **觀測通道**：X 的畫面與房內兩頁清單
- **預期輸出**：X 顯示「僅房內玩家可讀取或傳送訊息」、0 則該房訊息；房內無「旁觀」
- **必須不變**：房內仍只有小明的「你好」
- **預期 Red**：房外畫面顯示房內文字，或其送訊抵達兩頁
- **需求依據**：FR-013、SC-005、US3-2


## NFR 涵蓋

| 需求 | 驗證方式 | 案例 |
| --- | --- | --- |
| NFR-001、SC-002 | 隔離本機雙頁量測自落子確認成功至對手顯示該步及新回合，18 次均不得超過 2 秒 | N01 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 建房與按碼入房 | US1 | D01、B01–02、B05、J01、F01–02 |
| FR-002 拒絕無效房碼與房滿 | US1 | D02、B03–04、B11 |
| FR-003 兩席準備唯一空盤 | US1 | D03–04、B08–09、J01 |
| FR-004 同步盤面與拒絕舊版 | US1 | D07、B12、J01、F03–04、N01 |
| FR-005 合法走棋及拒絕不合法的手 | US1、US2 | D07–10、D20–23、B12–18、B27a–d |
| FR-006 連四、和局及鎖盤 | US1、US2 | D11、B17、B19a–c、J01、D19、B24 |
| FR-007 等候離開清準備與房碼失效 | US1 | D05–06、B10–11 |
| FR-008 離開判認輸 | US1、US2、US3 | D11、D24–27、B23、B28a–d、J02、B46 |
| FR-009 五秒暫離 | US2 | D12、D18、D20–23、B20、B26、J02 |
| FR-010 期限裁定與同步唯一續期 | US1～US3 | D07、D12–18、D20–27、B21、B25–28、J02、B40–48 |
| FR-011 原身分續局與禁止接管 | US2 | D13、B21–22、J02 |
| FR-012 聊天與一致順序、盤面保留 | US3 | B32、B35–38、B40–44、B47–48、J03 |
| FR-013 房外與不合法內容拒絕 | US3 | B31、B33–35、B40–44、J03、F08、F10 |
| FR-014 純文字呈現 | US3 | B36、F09 |
| FR-015 已確認狀態可恢復 | US2、US3 | D13、B21–22、J02、B32、B39、J03 |
| FR-016 身分、收據、競合與終局唯一 | US1～US3 | D02、D04、D06、D09–11、B05–07、B09、B11、B18、J01、D19、D24–27、B24、B28a–d、B31、B37–38 |
| FR-017 同機與人機 | US1 | F05–06 |
| FR-018 線上桌遊樣式 | US1 | F07 |
| NFR-001 前景對手同步 | US1 | N01 |
| SC-001 雙頁七手直連四 | US1 | J01 |
| SC-002 二秒內看到落子與回合 | US1 | N01 |
| SC-003 同手同時送兩次 | US1 | D09、B18 |
| SC-004 恢復原席、已確認棋盤與訊息 | US2、US3 | B39、J03 |
| SC-005 聊天房內可見、房外零筆 | US3 | B31、J03、F10 |

驗收情境對應：US1-1＝D01/B01/B02/J01；US1-2＝B03/B04/B11；US1-3＝D04/B08/B09/J01；US1-4＝J01/F03/F04/N01；US1-5＝D08/B13–17；US1-6＝B19a–c/J01；US1-7＝D05/D06/B10/B11；US1-8＝F05–07。US2-1＝B23/J02；US2-2＝D12/B20/J02；US2-3＝D13/B21/B22/J02；US2-4＝D14–18/B25/J02。US3-1＝B32/B39/J03；US3-2＝B31/B33/B34/J03/F08/F10；US3-3＝B36/F09。跨故事第 1 項由 B22、B39、J03 互補；第 2 項由 D02/D04/D09–11/B07/B11/B18/B31/B37–38 互補。

FR-002/005/007、SC-003 的完整拒絕、重送與競合以後端組為主，備援 UI 文案依 UI §5，凍結選案只有相應的表單或旅程入口。FR-017/018 的可操作性和樣式只由瀏覽器組觀測。SC-001、NFR-001、SC-002 需要真實雙頁畫面，後端組無法單獨證明。

## 風險與未涵蓋

- **R1／C40 房交易回滾及重新評估**。plan B3 要求部分寫入失敗時回滾，再以原 lastSeenAt 重新裁定。Store 的 Connections 能供連線，資料摘錄有交易包裝。缺可重現的公開控制點，無法把故障固定在房交易部分寫入後與提交前。候選為 Store assessRooms、同房 sync 與 B3 定時整合。當能保證故障時機時，先唯讀比對棋局與仍可讀時間，再以同一原值重跑評估。
- **R2／命令與排程寫入歸因**。B20、B23–28、B40–44 都可能先被 scheduler 評估。隔絕其他分頁和時鐘固定仍無法證明 scheduler 未先寫。D12–18、D20–27 直接走可獨立執行的 Store，原角色與業務輸入不變，用 members/moves/savedGame 首讀保護可讀保存值。觀測前不呼叫可修復同一結果的 sync、play、leave、chat 或 assessRooms。Domain 建構、play、resign、finish、evaluate、checkIn 只支援記憶體判定，無法證明提交。Service 具已公開的授權參數，啟動方式未證能排除排程；HTTP 保留路由、實際授權、序列化與可見結果。D11 重疊輪只驗兩種完整結果集合，實際先後僅依可控的兩個順序輪判定。
- **R3／等待狀態的獨立房間首讀**。D18 在第 5 秒可證棋步未變、資格門檻及可見暫停。D22、D25、B27c、B28b 可獨立查出誤落子、誤判終局或時間被改。Store 的三個公開讀取不含保存的 room.status，後續 sync 或 play 會重新評估，可能掩蓋原命令漏存 paused。B26 的 5 秒畫面與鎖盤也有同一限制。需公開唯讀房況或可辨識寫入來源的等價證據。
- **R4／聊天期限與雙到期拒絕的訊息筆數**。B40–44 保護 POST 授權、回應、可觀察的棋局與時間，原席會籍可讀取的子例以 B4 GET 取證。研究及參考宣告未提供聊天 Store 或 Service 操作。B44 缺已證實可讀雙到期訊息的獨立公開首讀，不能由拒絕回應推斷訊息筆數；不能改用查表或用 sync 修復後取證。也缺隔離 HTTP 排程或可核實寫入者的方法。B43 成功的等待與收據可見，保存 paused 同受 R3 限制。
- **R5／離開席的時戳**。D24–27、B28 與 B46 可讀仍有效席位的 lastSeenAt。members 只回有效席位，離開席舊時戳未涵蓋；待可查舊席但不續期的公開觀測。
- **R6／執行條件與 UI 落點**。目前是參考宣告與摘錄。時間注入實際接線、包裝命令、遷移與測試腳本待應用可執行後驗證。F03/F04 依研究選瀏覽器回應交付，未有可確認的 Node 匯出狀態入口。J03/F10 的房外提示依 UI 規劃，尚需應用提供可觸達的畫面路徑，B31 可獨立證明 HTTP 拒絕。F06 涵蓋既有人機入口與基本輪替，決策策略細節缺既有規格及可執行證據。
- **R7／來源完整性**。沿用同層 selected.md 中的候選編號及去向。該檔引用的 candidates.md、規格另引的需求.md、decisions.md 及 UI 雛形不在本工作目錄提供範圍。草稿以實際可讀的規劃輸入定義斷言；未檢查上述缺件可能包含的額外細節。
- **R8／回應細節**。錯誤碼使用合約對應前提；收據沒有公開的成功 outcomeCode 固定字串，故比對原收據。B06 主案先驗 B1；比對其他命令的共用收據衝突可在其正常操作完成後執行，例如 B4 完成 B32 後。Store 未定義拒絕回傳與例外的完整對照，直接案例只比較是否成功與公開結果。
