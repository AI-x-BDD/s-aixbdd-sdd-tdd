# 四子棋線上雙人對戰｜首次測試規劃

Phase 2 步驟 5。選案索引見 [selected.md](selected.md)。本文件記錄待開發案例與證據限制。

## 測試範疇

依 [規格](project/specs/001-connect-four-online/spec.md)、[系統分析](project/specs/001-connect-four-online/plan.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[技術研究](project/specs/001-connect-four-online/research.md)、[REST 合約](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml)、[畫面規劃](project/specs/001-connect-four-online/ui/plan.md)。期限以同步前存值起算。受期限影響的命令即使拒絕，也必須在回應前保存應有裁定。聊天讀取沒有續期或裁定副作用。終局固定。

不納入規格排除的技能、公開配對、會員、排行、再戰、單方重開、跨裝置接管與歷史清單。本機雙頁 2 秒門檻依 SC-002，不外推至廣域網路。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立原席位、棋局及可重建棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 重用已開局、已下一手及已終局的前提。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 重用授權席位、暫停、裁定、重整及同庫重啟。 |

每節依資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice 排列。每案重建前提。案例 ID 的數字對應主要候選，尾碼表示拆案或資料分支。

## 待開發系統介面

以下來源位置相對於 `project/specs/001-connect-four-online/`。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3.3 O1/O3/O5、§4–5 | US1～US3 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §2–5 O2、同步及落子 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3.3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3.3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1～US3 | 後端與持久化 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1～US3 | 後端與持久化 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、期限總則；data/data-model.dbml D3 | US1～US3 | 後端與持久化 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages | US3 | 後端與持久化 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1～US3 | 後端與持久化 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1～US3 | 後端與持久化 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2、US3 | 後端與持久化 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端與持久化 |

命令依研究 §4，路徑相對於專案根，在待開發目錄、測試腳本和依賴到位後使用。後端採參考 POM 的 online-tests profile 啟用 Failsafe。

| 測試組 | 層級 | 命令 |
| --- | --- | --- |
| 後端與持久化 | JUnit 5，公開規則、Spring Boot HTTP、Testcontainers MySQL 8.4、JaCoCo | `mvn -f connect-four/backend/pom.xml -Ponline-tests verify` |
| 瀏覽器 | Playwright Chromium，真服務雙頁、畫面操作與受控回應次序 | `npm --prefix connect-four/frontend run test:e2e` |

研究列 Node test runner 為狀態測試能力，前端參考未確認可直接使用的狀態匯出。F23 採公開畫面。參考 package.json 尚無 test:e2e 命令，待前端測試腳本落地。

## Seams

P 表示 `/api/online/rooms`，R 表示 `/api/online/rooms/{roomId}`。HTTP 均依合約待接線。Store 與規則的方法見 [研究 §3](project/specs/001-connect-four-online/research.md#3-持久化競態與重啟) 和其中的參考宣告，須在對應公開方法及遷移到位後才可執行。

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 選模式、建房／加入表單、等候、準備 | F1 | 入口、欄位提示、同房或候位呈現 | 獨立要求的資料提交時點 |
| 點棋欄、雙頁盤面／回合／結果 | F2 | 落子互動、不同房或較舊回應覆蓋、2 秒門檻 | 持久化寫入者 |
| 原頁重整、等待重連、確認離開 | F3 | 原頁續接、等待、失敗或結果顯示 | HTTP 終局是否由排程搶先保存 |
| 聊天輸入、送出、訊息清單 | F4 | 文字渲染、草稿提示、原頁順序 | 收據原子性與資料提交時點 |
| POST P、P/join、R/ready | B1 | HTTP 認證、准入、收據、開局 | 畫面與鍵盤 |
| POST R/moves，OnlineRoom.play/snapshot | B2 | HTTP 朝向實際席位與手數，領域 seam 單獨保護重力及勝負 | 領域操作略過認證、持久化與 HTTP |
| POST R/sync、R/leave | B3 | 原席授權、回傳期限／裁定、釋位、重啟 | 有背景寫入且無控制時的寫入歸因 |
| R/messages POST 與 GET | B4、D4 | 真庫重播、授權、文本、排序、重新啟動後讀回 | 無較小公開聊天交易可隔離 POST 的期限裁定 |
| Store.registerRoom/joinRoom/ready/leave、members | D1 | 公開交易後有效席位、準備和離開效果、准入競爭及收據 | 傳輸、Bearer 原文解析、畫面 |
| Store.play、moves、savedGame | D2 | 手數、欄、先手、結果與勝方寫入 | 前端及 HTTP 狀態碼 |
| Store.play/sync/leave/assessRooms，members/savedGame/moves 首讀 | D2、D3 | 無應用背景程序時的個別命令保存、最後在線與裁定；線上／暫離的輸入可達 | 實際 HTTP 接線，及 assessRooms 的已保存暫停狀態首讀 |
| OnlineRoom.evaluate/checkIn/play/resign/finish | B2、B3 的規則 | 可比對時點、輪次與棋局轉換 | 對真席憑證的授權或交易提交 |

Service.create/join/ready/play/sync/leave 是較小、仍收 Bearer 的候選。現有服務宣告未證實可獨立組裝與關閉排程。Store 已有以連線來源建構及真庫存取的依據，採它隔離已宣告的命令交易。Store.createRoom/addMember/createGame/addMove 是前提或低階資料操作。Controller 只依對應 HTTP 合約取證。排程摘錄在 online 設定每秒固定延遲呼叫 rooms.assessRooms()，沒有可直接操控的公開排程 seam。members/moves/savedGame 摘錄以 SELECT 讀取業務資料；sync 會續時或裁定，聊天 GET 可唯讀取證訊息。期限操作 play/sync/leave/sendMessage 和 assessRooms 都可能改寫裁定。受測命令為唯一寫入者時才按該命令歸因。

## 測試資料與環境

- **資料庫**｜每案新的 MySQL 8.4 `connect_four_test`，套用 Flyway。直接 Store 案例只啟動資料庫與資料存取，無 HTTP、排程及其他會寫入的客戶端。HTTP 重啟案例在同案保留原庫和原時鐘。瀏覽器使用新庫與獨立 Chromium context，原頁重整保留該分頁的身分。依研究 §2–4。
- **時間**｜T0 = `2026-12-13T00:00:00Z`，T+n 表示從該刻起 n 秒。非期限案例固定 T0。期限案例只推進業務時鐘。同一命令重送在同一時點，除非案例另註明。HTTP 規劃須確認所有受測命令使用受控時鐘。固定時鐘與凍結輪詢無法單獨隔離排程。
- **首手**｜Store.ready 的欄位以可控選擇分別選 A 或 B；HTTP 的參考環境指定首席，若實際接線未採該來源，非分支案例從回應選定角色。畫面旅程從已顯示的當前席讀取先手。固定起點為 A 的時序案例必須在其設置中取得 A 先手的證據。
- **線上服務**｜HTTP 獨立環境用實際啟動 URL；瀏覽器整合的 8194／5194 為研究規劃埠。時序瀏覽器案例須阻隔指定分頁的請求，其他頁只在寫明的時點同步。單次同步時間量測採同一單調時間基準。
- **輸入記號**｜A=小明、B=小華、X=小美。HTTP 帶原分頁 Bearer；無憑證案例省略。測試自備三個不同固定憑證，以 32 位元組的十六進位值分別為 `11`、`22`、`33` 各重複 32 次。Store 以各憑證 UTF-8 的 SHA-256 作 tokenHash。O(n) 為 `10000000-0000-4000-8000-` 加 n 的 12 位十進位零填字串；「新 ID」為該案未用過的最小 O(n)，從 O(100) 起分配。Store 的 requestHash 用該案固定的動作、目標、輸入字面組合的 SHA-256，同一請求沿用相同位元組，改變請求以不同摘要。這是 Store 的輸入資料，HTTP 摘要實作由 HTTP 驗證。Store 方法需要呼叫端提供的 UUID 時依序使用 O(901) 起的測試識別值；HTTP 產生的房碼／ID 從各次成功快照或收據繫結。P/join 傳 `{operationId,code,nickname}`；ready/leave 傳 `{operationId}`；落子 M(n,g,t,c) 傳 `{operationId:O(n), gameId:g, turnNumber:t, columnNumber:c}`；訊息 S(n,字串) 傳 `{operationId:O(n), messageText:字串}`。GET 與 sync 無 body。

### Fixtures

| 具名 Fixture | 具體內容與建立方式 | 最早可用 |
| --- | --- | --- |
| Store 單席 | T0 用 Store.registerRoom 建 K7M4PX，小明及其憑證，O(1)，輸入識別依環境；members 保持單席。 | US1 D01 後 |
| Store 雙席 | 在 Store 單席用 Store.joinRoom(K7M4PX,B 的識別,小華,B 憑證雜湊,O(2),對應摘要,T0)。 | US1 D05 後 |
| Store 準備單席 | 由 Store 雙席，以 A、O(3)、T0 呼叫 ready，保留 A ready。 | US1 D10a 後 |
| Store 空棋局 | 由 Store 雙席呼叫 ready，A O(3)、B O(4)，T0，第一席抽為 A，得到 G。 | US1 D10b 後 |
| HTTP 等候單席 | A POST P `{operationId:O(1),nickname:"小明"}`，從回應取房碼、房間 R 及會員。 | US1 B01 後 |
| HTTP 等候雙席 | B POST P/join `{operationId:O(2),code:該房碼,nickname:"小華"}`。 | US1 B05 後 |
| HTTP 等候一人準備 | HTTP 等候雙席，A POST R/ready O(3)。 | US1 B10a 後 |
| HTTP 空棋局 | HTTP 等候一人準備，B POST R/ready O(4)，以回應綁定 G 與先手。 | US1 B10b 後 |
| HTTP 七手前 | HTTP 空棋局由先手與次手以 O(21)–O(26)、手數 1–6 落 `[1,2,1,2,1,2]`。 | US1 B16a 後 |
| HTTP 直連四終局 | HTTP 七手前，由先手以 M(27,G,7,1) 完成。 | US1 B20a 後 |
| Store／HTTP 一手棋局 | 各自從空棋局在 T0 由 A（選定先手）M(21,G,1,1)，留底列 A 棋，輪 B 下第 2 手。Store 使用 play 的對應參數。 | US1 D16、B16a 後 |
| Store／HTTP 時間對 | 各自從空棋局或一手棋局，A 最後在線 T0，依案例選 B 最後在線 T0、T1、T4.5、T20、T26。用 B 的 sync 在指定時刻建立；初次驗證 sync 的案例以兩席 T0 或同期 T0 的公開原始建立為起點，B 的準備時間不作期限更新依據。 | Store US2 D27s 後；HTTP US2 B27s 後 |
| 瀏覽器雙席對局 | 從兩個新頁選「線上雙人」，A 暱稱小明「建立房間」，B 用畫面房碼與暱稱小華「加入房間」，各按「準備」。 | US1 J01 後 |
| 已知訊息 | HTTP 空棋局，A POST R/messages S(60,"第一手")，B POST S(61,"收到")。 | US3 B47a、B47b 後 |

### 比對方式

「等於／原值」做完整值比對；「恰一／零」做數量及成員比對；「依序」固定排列；「只」限定寫出的變更集合，其餘列在必須不變。棋盤以 6×7 格完整比對，列 1 為底列，空格為 null。「無訊息」表示整份回應沒有該房訊息內容或訊息列。操作收據比對原命令識別、操作者、業務產物及原狀態碼，room 快照另比。每個參數組各開新案環境。Store 拒絕透過公開結果／例外與唯讀取證判定，沒有可確認的型別時斷言可觀察的業務效果。HTTP 欄位及狀態碼依合約；僅有業務結果時不假定內部例外或未定文案。

### 期限斷言與首讀約定

期限案例若要檢查回應前已保存，命令一完成即以相同資料庫的獨立連線讀 `savedGame(R)`、`moves(G)`、`members(R)`，發訊另用符合資格的原席 GET 訊息。之前不輪詢 sync、不重送、不派另一個命令以補裁定。Store 案例首讀能歸因於單一公開命令。HTTP 若未能獨立控制排程或證明實際寫入者，仍檢查端點回應、收據與首讀結果，保存歸因為待驗證。終局要求保存結果、勝方及原棋；等候未裁定以保存的 `in_progress` 加該操作回傳的暫停狀態判定。對拒絕回應無快照且 Store 無獨立 room-status 只讀的案件，斷言拒絕、棋局仍未終局及期限值，暫停狀態本身由相符的同步／行棋案例互補。已經釋位的成員不在 members 回傳範圍。

## 測試案例

### US1 與朋友從建房玩到終局

#### D01 建房提交首席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.registerRoom、members
- **意圖**：防止建房回傳成功但未存首席
- **前置條件**：環境「資料庫」「時間」「輸入記號」
- **輸入**：registerRoom(O(901),K7M4PX,O(902),小明,A 雜湊,O(1),建房摘要,T0)
- **觀測通道**：回傳 admission；members(R)
- **預期輸出**：回傳房及小明識別與所給識別一致；唯讀取得恰一席小明、ready=false、lastSeenAt=T0。
- **必須不變**：無，獨立環境開始時沒有該房成果。
- **預期 Red**：回傳 admission 後 members 為空。
- **需求依據**：FR-001、FR-015、US1-1

#### D05 加入提交第二席

- **類型**：TDD Slice
- **介面／seam**：D1／Store.joinRoom、members
- **意圖**：防止加入成功後第二席未保存
- **前置條件**：Fixture「Store 單席」
- **輸入**：照 Fixture「Store 雙席」的單次 joinRoom
- **觀測通道**：加入回傳；members(R)
- **預期輸出**：取得 B 在同房的唯一空席，恰有 A、B 各一席。
- **必須不變**：A 原席、暱稱與準備值。
- **預期 Red**：回傳 B 的 admission，首次查詢仍只有 A。
- **需求依據**：FR-001、FR-002、FR-015、US1-1

#### D10a 首席準備不開局

- **類型**：TDD Slice
- **介面／seam**：D1/D2／Store.ready、members、savedGame
- **意圖**：防止第一席單獨準備即開局
- **前置條件**：Fixture「Store 雙席」
- **輸入**：ready(R,A 雜湊,O(3),準備摘要,T0,選 A)
- **觀測通道**：members(R)；savedGame(R)
- **預期輸出**：A ready=true，savedGame 無值。
- **必須不變**：B ready=false、兩席身份不變。
- **預期 Red**：第一席準備後已可讀到棋局。
- **需求依據**：FR-003、US1-3

#### D10b 後席準備保存一局

- **類型**：TDD Slice
- **介面／seam**：D1/D2／Store.ready、savedGame
- **意圖**：防止雙席準備後空棋局未提交
- **前置條件**：Fixture「Store 準備單席」
- **輸入**：ready(R,B 雜湊,O(4),準備摘要,T0,分別選 A 及 B)
- **觀測通道**：ready 回傳與 savedGame(R)
- **預期輸出**：兩組各有唯一相同棋局，保存先手等於所選成員，棋步為空且結果 in_progress。
- **必須不變**：兩席身分。
- **預期 Red**：回傳開局但 savedGame 無值。
- **需求依據**：FR-003、FR-015、US1-3

#### D13 補位前即已清準備

- **類型**：TDD Slice
- **介面／seam**：D1／Store.leave、members
- **意圖**：防止等候退出漏清另一席準備
- **前置條件**：Fixture「Store 準備單席」
- **輸入**：leave(R,B 雜湊,O(11),離開摘要,T0 的 Clock)
- **觀測通道**：第一個 members(R)，其後單獨用 X joinRoom 確認可補位
- **預期輸出**：第一次唯讀只剩 A 且 ready=false，X 隨後以新 ID 接到空席。
- **必須不變**：A 原席及暱稱。
- **預期 Red**：離開回傳成功但第一次唯讀 A 仍 ready=true。
- **需求依據**：FR-007、US1-7

#### D16 行棋提交棋步

- **類型**：TDD Slice
- **介面／seam**：D2／Store.play、moves、savedGame
- **意圖**：防止落子收到成功但棋步未保存
- **前置條件**：Fixture「Store 空棋局」
- **輸入**：play(R,A 雜湊,O(21),落子摘要,G,1,1,T0)
- **觀測通道**：回傳 Played、moves(G)、savedGame(R)
- **預期輸出**：第 1 手第 1 欄第 1 列，原局恰保存棋步 (1,1)。
- **必須不變**：同一局、先手 A、in_progress。
- **預期 Red**：回傳第一顆棋，moves(G) 為空。
- **需求依據**：FR-005、FR-015、US1-4

#### B01 HTTP 新訪客建房

- **類型**：TDD Slice
- **介面／seam**：B1／POST P
- **意圖**：防止建房回到錯誤的等候房
- **前置條件**：環境「資料庫」「輸入記號」
- **輸入**：A POST P {operationId:O(1),nickname:"小明"}
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.code 非空，status=waiting，只有小明的有效席，youMemberId=小明 ID，game=null；整份回應不含 Bearer。
- **必須不變**：無，獨立環境開始時沒有該房成果。
- **預期 Red**：201 但沒有房碼或只有其他人席位。
- **需求依據**：FR-001、US1-1

#### B02 同一建房只取得原成果

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P、members
- **意圖**：防止重送建房多建一房
- **前置條件**：環境「資料庫」「輸入記號」
- **輸入**：A 兩次 POST P 同 B01 的 body，分別用重疊送出及第一回應不交付客戶端後重試
- **觀測通道**：兩份伺服器 HTTP 回應、收據及 members
- **預期輸出**：兩次均 201，room ID、code、member ID 與原收據相等；原房恰一席。
- **必須不變**：首個已提交的房與席。
- **預期 Red**：第二回應 201 但為另一房 ID。
- **需求依據**：FR-016

#### B03a 重用操作碼的衝突

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P 或 R/ready、members
- **意圖**：防止一份操作識別套到不同請求
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：A POST P，以 O(1) 改暱稱為「小美」
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 OPERATION_CONFLICT，沒有新房或額外準備成果。
- **必須不變**：既有有效席位與操作前的準備標誌。
- **預期 Red**：重用 ID 在不同輸入或目標成功生效。
- **需求依據**：FR-016

#### B03b 重用操作碼的衝突

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P 或 R/ready、members
- **意圖**：防止一份操作識別套到不同請求
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：A POST R/ready，以建房已用的 O(1) 改動作
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 OPERATION_CONFLICT，沒有新房或額外準備成果。
- **必須不變**：既有有效席位與操作前的準備標誌。
- **預期 Red**：重用 ID 在不同輸入或目標成功生效。
- **需求依據**：FR-016

#### B03c 重用操作碼的衝突

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P 或 R/ready、members
- **意圖**：防止一份操作識別套到不同請求
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：A 分別用 O(101)、O(102) 建可授權的兩個等候房。先在第一房 A ready O(103)，再向第二房 A ready O(103)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 OPERATION_CONFLICT，沒有新房或額外準備成果。
- **必須不變**：既有有效席位與操作前的準備標誌。
- **預期 Red**：重用 ID 在不同輸入或目標成功生效。
- **需求依據**：FR-016

#### B04a 建房輸入拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST P
- **意圖**：防止不合資格的建房請求成功
- **前置條件**：環境「資料庫」「輸入記號」
- **輸入**：POST P，O(12)，暱稱「  」，有效 A Bearer
- **觀測通道**：HTTP 回應
- **預期輸出**：400 INVALID_NICKNAME；無成功收據或房間快照。 只驗回應是否拒絕，沒有辦法從拒絕回應定位可能的匿名副作用。
- **必須不變**：無，獨立環境開始時沒有該房成果。
- **預期 Red**：201 建出空白暱稱席。
- **需求依據**：FR-001、FR-016

#### B04b 建房輸入拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST P
- **意圖**：防止不合資格的建房請求成功
- **前置條件**：環境「資料庫」「輸入記號」
- **輸入**：POST P，O(12)，暱稱「小明」，無 Bearer
- **觀測通道**：HTTP 回應
- **預期輸出**：401 UNAUTHORIZED；無成功收據或房間快照。 只驗回應是否拒絕，沒有辦法從拒絕回應定位可能的匿名副作用。
- **必須不變**：無，獨立環境開始時沒有該房成果。
- **預期 Red**：201 建出未認證席。
- **需求依據**：FR-001、FR-016

#### B05 朋友取得同房空席

- **類型**：TDD Slice
- **介面／seam**：B1／POST P/join
- **意圖**：防止朋友加入錯房
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：B POST P/join {operationId:O(2),code:原房碼,nickname:"小華"}
- **觀測通道**：HTTP 回應與 members(R)
- **預期輸出**：201；同房碼同 ID，youMemberId 是小華；A/B 恰兩席。
- **必須不變**：A 原席與暱稱。
- **預期 Red**：201 但返回不同房。
- **需求依據**：FR-001、FR-002、US1-1

#### B06a 無可加入席位

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止 ROOM_FULL 的加入分配座位
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：X 使用原房碼，POST P/join，O(13)，暱稱「小美」
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 ROOM_FULL；無該房快照或新席。
- **必須不變**：原房的會員與座位。
- **預期 Red**：201 且小美取得席。
- **需求依據**：FR-002、FR-011、US1-2

#### B06b 無可加入席位

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止 ROOM_NOT_FOUND 的加入分配座位
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：X 使用隔離環境未分配的房碼 NO-SUCH-ROOM，POST P/join，O(13)，暱稱「小美」。
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：404 ROOM_NOT_FOUND；無該房快照或新席。
- **必須不變**：原房的會員與座位。
- **預期 Red**：201 且小美取得席。
- **需求依據**：FR-002、FR-011、US1-2

#### B07 競爭末席只准入一人

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止共享末席被分配兩次
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：重疊送 B O(14),小華與 X O(15),小美，均用原房碼
- **觀測通道**：HTTP 回應與 members(R)
- **預期輸出**：恰一 201、一 409 ROOM_FULL；有效席恰 A 及成功者。
- **必須不變**：A 原席。
- **預期 Red**：兩份 201 或首讀出現第三席。
- **需求依據**：FR-002、FR-016、US1-2

#### B08a 同一憑證的加入

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止同一憑證重複取得有效席
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：重疊送同一 B O(2) 加入，另組遺失回應後同 ID 重送；暱稱均為小華
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：兩份 201、同收據同席；members 中 B 恰一席。
- **必須不變**：A 原席。
- **預期 Red**：第二份改給另一席。
- **需求依據**：FR-016、FR-002

#### B08b 同一憑證的加入

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止同一憑證重複取得有效席
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：B 已以 O(2) 加入，再以 O(16) 用相同房碼及暱稱加入；暱稱均為小華
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 ALREADY_JOINED；members 中 B 恰一席。
- **必須不變**：A 原席。
- **預期 Red**：201 且變更原席識別。
- **需求依據**：FR-016、FR-002

#### B09 空白房碼拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／POST P/join
- **意圖**：防止缺房碼的加入被當成有效請求
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：B POST P/join {operationId:O(17),code:"",nickname:"小華"}
- **觀測通道**：HTTP 回應與 members(R) 首讀。
- **預期輸出**：400，代碼符合契約的欄位或格式錯誤，且無房間與席位。
- **必須不變**：原房有效席保持；由獨立 members(R) 首讀。
- **預期 Red**：201 且取得席。
- **需求依據**：FR-001、FR-002

#### B10a 首位準備仍等候

- **類型**：TDD Slice
- **介面／seam**：B1/D1/D2／POST R/ready
- **意圖**：防止只一位準備即可開局
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：A POST R/ready O(3)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200、waiting、game=null；A ready=true、B ready=false。
- **必須不變**：兩席識別與原配置。
- **預期 Red**：首位準備取得 playing 或棋局。
- **需求依據**：FR-003、US1-3

#### B10b 後位準備返回同一空盤

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST R/ready
- **意圖**：防止後位準備未產生合法的唯一開局
- **前置條件**：Fixture「HTTP 等候一人準備」
- **輸入**：B POST R/ready O(4)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200、playing，盤面 42 格皆空，moveCount=0、turnNumber=1，currentMemberId=firstMemberId 且為 A/B 之一；保存棋局 ID 相同。
- **必須不變**：房 ID 與兩席識別。
- **預期 Red**：雙方已準備但仍 waiting 或已存棋局 ID 和回傳不同。
- **需求依據**：FR-003、FR-015、US1-3

#### B11a 多次準備只生一局

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST R/ready、savedGame
- **意圖**：防止準備額外開局
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：重疊送 A O(3) 及 B O(4) 準備
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：兩份有效準備成果；保存棋局恰一局，回應若帶棋局均同 ID。
- **必須不變**：原房與兩席，已有棋局時該局 ID、先手及空盤。
- **預期 Red**：兩份回應帶不同棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### B11b 多次準備只生一局

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST R/ready、savedGame
- **意圖**：防止準備額外開局
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：B 重送 O(4)；另一組首次開局回應不交給客戶端後重試
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200，回原準備收據及同一棋局。
- **必須不變**：原房與兩席，已有棋局時該局 ID、先手及空盤。
- **預期 Red**：同 ID 再開另一局。
- **需求依據**：FR-003、FR-016、US1-3

#### B11c 多次準備只生一局

- **類型**：TDD Slice
- **介面／seam**：B1/D2／POST R/ready、savedGame
- **意圖**：防止準備額外開局
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：B 用 O(19) 發新準備
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：成功或依狀態拒絕；首讀仍同一空棋局。
- **必須不變**：原房與兩席，已有棋局時該局 ID、先手及空盤。
- **預期 Red**：新 ID 替換已開棋局。
- **需求依據**：FR-003、FR-016、US1-3

#### B12 房外不得準備

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST R/ready、members
- **意圖**：防止房外替玩家準備
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：X 對真 R POST R/ready O(20)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：403 ROOM_FORBIDDEN；沒有任何一席變為 ready。
- **必須不變**：兩席與原準備狀態。
- **預期 Red**：403 但某席 ready=true。
- **需求依據**：FR-016

#### B13 等候離開後可補位

- **類型**：TDD Slice
- **介面／seam**：B3/B1/D1／POST R/leave、P/join、members
- **意圖**：防止等候離席後房間仍滿
- **前置條件**：Fixture「HTTP 等候一人準備」
- **輸入**：B POST R/leave O(11)，唯讀後 X POST P/join O(12)、原房碼、暱稱小美
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：離開 200；首次讀 A ready=false 且只有 A；之後 201，X 取同房空席。
- **必須不變**：A 原席和暱稱。
- **預期 Red**：離開成功但舊 B 仍占席，X 得 409 ROOM_FULL。
- **需求依據**：FR-007、US1-7

#### B14 最後離席使舊碼失效

- **類型**：TDD Slice
- **介面／seam**：B3/B1／POST R/leave、P/join
- **意圖**：防止空房舊碼重新可入
- **前置條件**：Fixture「HTTP 等候單席」
- **輸入**：A POST R/leave O(11)，X POST P/join O(12)、原房碼、暱稱小美
- **觀測通道**：HTTP 離開、加入回應；members(R)
- **預期輸出**：離開 200，空席清單；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，唯一有效席位依操作釋出且無棋局。
- **預期 Red**：加入返回 201。
- **需求依據**：FR-007、FR-002、US1-7

#### B15a 等候離房認證與重播

- **類型**：TDD Slice
- **介面／seam**：B3/D1／POST R/leave、members
- **意圖**：防止重播離開暴露快照
- **前置條件**：Fixture「HTTP 等候一人準備」
- **輸入**：B 先離開 O(11)，再以同 ID 原樣離開；另一組首回應遺失後重試
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：重送 200、原收據、room=null。
- **必須不變**：A 有效席，重送前的原離開收據。
- **預期 Red**：重送產生不同收據或房間快照。
- **需求依據**：FR-016

#### B15b 等候離房認證與重播

- **類型**：TDD Slice
- **介面／seam**：B3/D1／POST R/leave、members
- **意圖**：防止房外釋出有效席
- **前置條件**：Fixture「HTTP 等候一人準備」
- **輸入**：X POST R/leave O(11)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：403 ROOM_FORBIDDEN；A/B 仍在。
- **必須不變**：原有效席與準備狀態。
- **預期 Red**：403 但已釋出一席。
- **需求依據**：FR-016

#### B16a 行棋確認重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves
- **意圖**：防止落子未確認到該欄最低空位
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手 POST R/moves M(21,G,1,1)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200；move 及盤面第 1 欄第 1 列是 先手 色，moveCount=1，新回合是對方且 turnNumber=2；首讀對應棋步。
- **必須不變**：所有非目標格，result=in_progress。
- **預期 Red**：回傳 200 但落到第 2 列。
- **需求依據**：FR-004、FR-005、US1-4

#### B16b 行棋確認重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves
- **意圖**：防止落子未確認到該欄最低空位
- **前置條件**：Fixture「HTTP 空棋局」；先手以 M(21,G,1,1) 建立底棋。
- **輸入**：次手 POST R/moves M(22,G,2,1)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200；move 及盤面第 1 欄第 2 列是 次手 色，moveCount=2，新回合是對方且 turnNumber=3；首讀對應棋步。
- **必須不變**：所有非目標格，result=in_progress。
- **預期 Red**：回傳 200 但落到第 3 列。
- **需求依據**：FR-004、FR-005、US1-4

#### B06c 無可加入席位

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止 ROOM_UNAVAILABLE 的加入分配座位
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：X 使用原房碼，POST P/join，O(13)，暱稱「小美」
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 ROOM_UNAVAILABLE；無該房快照或新席。
- **必須不變**：原房的會員與座位。
- **預期 Red**：201 且小美取得席。
- **需求依據**：FR-002、FR-011、US1-2

#### B17a 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：次手 POST R/moves M(30,G,1,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 WRONG_TURN，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17b 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手 POST R/moves M(30,G,2,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 STALE_TURN，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17c 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手 POST R/moves M(30,O(999),1,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 STALE_TURN，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17d 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」；依序在第 3 欄走 6 手，M(21…26,G,1…6,3)。
- **輸入**：先手 POST R/moves M(30,G,7,3)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 COLUMN_FULL，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17e 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手 POST R/moves M(30,G,1,c)，c 各取 0、8
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：400 INVALID_COLUMN 或契約格式拒絕，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17f 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：X POST R/moves M(30,G,1,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：403 ROOM_FORBIDDEN，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B17g 不合法行棋拒絕

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves、savedGame
- **意圖**：防止此無效條件新增棋步
- **前置條件**：Fixture「HTTP 等候雙席」
- **輸入**：A POST R/moves M(30,O(999),1,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 GAME_UNAVAILABLE，無新增棋步。
- **必須不變**：原局盤面、手數、結果；等候房仍無棋局。
- **預期 Red**：回應成功或首讀多一手。
- **需求依據**：FR-005、FR-016、US1-5

#### B18 同一手只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves
- **意圖**：防止相同落子命令重複生效
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手送兩份 M(31,G,1,1)，分重疊與首次回應遺失後重試
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：兩份 200 回同一原收據，棋步恰 [(1,1)]，且房內目前是次手下第 2 手。
- **必須不變**：同局及其他 41 格。
- **預期 Red**：兩份成功但增加至 2 手。
- **需求依據**：FR-016、SC-003

#### B19 兩個新命令爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、moves
- **意圖**：防止兩個不同操作都確認第 1 手
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：先手重疊送 M(31,G,1,1) 與 M(32,G,1,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：恰一 200、一 409（手數已變或已輪對手）；唯讀恰一棋步，欄與勝出命令一致。
- **必須不變**：其他格及 in_progress 結果。
- **預期 Red**：兩個收據都確認第 1 手。
- **需求依據**：FR-005、FR-016

#### B20a 七手直連四已提交

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、savedGame
- **意圖**：防止連四未保存終局
- **前置條件**：Fixture「HTTP 七手前」
- **輸入**：先手 POST R/moves M(27,G,7,1)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：200 且第 7 手在欄 1 列 4；保存 connect_four、winner=先手、恰七手；終局回合與下一手為 null。
- **必須不變**：前六手。
- **預期 Red**：200 且首讀 in_progress。
- **需求依據**：FR-006、FR-015、US1-6

#### B06d 無可加入席位

- **類型**：TDD Slice
- **介面／seam**：B1/D1／POST P/join、members
- **意圖**：防止 ROOM_UNAVAILABLE 的加入分配座位
- **前置條件**：Fixture「HTTP 直連四終局」
- **輸入**：X 使用原房碼，POST P/join，O(13)，暱稱「小美」
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 ROOM_UNAVAILABLE；無該房快照或新席。
- **必須不變**：原房的會員與座位。
- **預期 Red**：201 且小美取得席。
- **需求依據**：FR-002、FR-011、US1-2

#### B20b 已裁定拒絕新落子

- **類型**：TDD Slice
- **介面／seam**：B2/D2／POST R/moves、savedGame
- **意圖**：防止終局後仍可新增棋步
- **前置條件**：Fixture「HTTP 直連四終局」
- **輸入**：次手 POST R/moves M(28,G,8,2)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：409 GAME_FINISHED；仍恰七手。
- **必須不變**：勝方、盤面、手數。
- **預期 Red**：200 且保存第 8 手。
- **需求依據**：FR-005、FR-006、US1-5

#### B20c 行棋終局與離開互斥

- **類型**：TDD Slice
- **介面／seam**：B2/B3/D2／POST R/moves、R/leave、savedGame
- **意圖**：防止後到動作覆寫先確認的終局
- **前置條件**：Fixture「HTTP 七手前」
- **輸入**：先手 M(27,G,7,1) 完整回應後，先手 POST R/leave O(40)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：終局先是 connect_four、先手勝。離開可成功且首讀仍該裁定、7 手。
- **必須不變**：前六手與棋局 ID。
- **預期 Red**：離開後結果改成 resignation 或次手勝。
- **需求依據**：FR-005、FR-006、FR-008、FR-016

#### B20d 行棋終局與離開互斥

- **類型**：TDD Slice
- **介面／seam**：B2/B3/D2／POST R/moves、R/leave、savedGame
- **意圖**：防止後到動作覆寫先確認的終局
- **前置條件**：Fixture「HTTP 七手前」
- **輸入**：次手 POST R/leave O(40) 完整回應後，仍有席且原本輪到第 7 手的先手送 M(27,G,7,1)。
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：已有 resignation、先手勝、6 手；先手合法欄位的落子被 GAME_FINISHED 拒絕。
- **必須不變**：前六手與棋局 ID。
- **預期 Red**：落子進入已裁定棋局。
- **需求依據**：FR-005、FR-006、FR-008、FR-016

#### B20e 行棋終局與離開互斥

- **類型**：TDD Slice
- **介面／seam**：B2/B3/D2／POST R/moves、R/leave、savedGame
- **意圖**：防止後到動作覆寫先確認的終局
- **前置條件**：Fixture「HTTP 七手前」
- **輸入**：同一先手重疊送 M(27,G,7,1) 與 POST R/leave O(40)
- **觀測通道**：HTTP 回應；獨立 Store 首讀
- **預期輸出**：唯一可保存的狀態為 connect_four、先手勝、7 手，或 resignation、次手勝、6 手；各成功收據與有效順序相容。
- **必須不變**：前六手與棋局 ID。
- **預期 Red**：兩命令各成功裁出不同終局。
- **需求依據**：FR-005、FR-006、FR-008、FR-016

#### B22a 橫向結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止橫向最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [1,7,2,7,3,6]，公開 snapshot 的 moveCount=6 且 in_progress。
- **輸入**：由 A 對領域棋局 play(其 ID,7,4)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 7，最近欄 4、列 1，結果 connect_four，勝方 A；下一手與當前玩家 null。
- **必須不變**：前 6 手所占格及先手 A。
- **預期 Red**：最後結果為 in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### B22b 直向結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止直向最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [1,2,1,2,1,2]，公開 snapshot 的 moveCount=6 且 in_progress。
- **輸入**：由 A 對領域棋局 play(其 ID,7,1)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 7，最近欄 1、列 4，結果 connect_four，勝方 A；下一手與當前玩家 null。
- **必須不變**：前 6 手所占格及先手 A。
- **預期 Red**：最後結果為 in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### B22c 右上斜向結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止右上斜向最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [4,6,5,3,6,5,6,4,1,6,3]，公開 snapshot 的 moveCount=11 且 in_progress。
- **輸入**：由 B 對領域棋局 play(其 ID,12,5)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 12，最近欄 5、列 3，結果 connect_four，勝方 B；下一手與當前玩家 null。
- **必須不變**：前 11 手所占格及先手 A。
- **預期 Red**：最後結果為 in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### B22d 右下斜向結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止右下斜向最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [6,5,7,5,4,4,5,3,5,4,4,1]，公開 snapshot 的 moveCount=12 且 in_progress。
- **輸入**：由 A 對領域棋局 play(其 ID,13,6)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 13，最近欄 6、列 2，結果 connect_four，勝方 A；下一手與當前玩家 null。
- **必須不變**：前 12 手所占格及先手 A。
- **預期 Red**：最後結果為 in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### B22e 滿盤無連四結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤無連四最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [6,4,6,2,1,1,3,7,3,5,7,2,5,4,4,3,2,7,1,7,4,5,4,6,7,1,2,2,5,6,1,6,7,4,2,3,3,1,6,3,5]，公開 snapshot 的 moveCount=41 且 in_progress。
- **輸入**：由 B 對領域棋局 play(其 ID,42,5)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 42，最近欄 5、列 6，結果 draw，勝方 null；下一手與當前玩家 null。
- **必須不變**：前 41 手所占格及先手 A。
- **預期 Red**：最後結果為 connect_four。
- **需求依據**：FR-006、US1-6

#### B22f 滿盤連四結束規則

- **類型**：TDD Slice
- **介面／seam**：B2／OnlineRoom.play、snapshot
- **意圖**：防止滿盤連四最後一手得出錯誤結果
- **前置條件**：環境「輸入記號」；以 O(901) 為局 ID，A=Side(O(902),red)、B=Side(O(903),yellow)，構造欄序列 [4,2,7,7,7,5,5,5,1,4,3,3,7,4,7,4,5,7,3,2,6,3,2,5,6,3,2,5,1,2,4,3,1,6,2,6,4,6,6,1,1]，公開 snapshot 的 moveCount=41 且 in_progress。
- **輸入**：由 B 對領域棋局 play(其 ID,42,1)
- **觀測通道**：play 回傳、公開 snapshot
- **預期輸出**：手數 42，最近欄 1、列 6，結果 connect_four，勝方 B；下一手與當前玩家 null。
- **必須不變**：前 41 手所占格及先手 A。
- **預期 Red**：最後結果為 in_progress 或 draw。
- **需求依據**：FR-006、US1-6

#### J01 以兩個獨立頁面完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2/B1/B2/B3／首頁建房、準備、棋盤
- **意圖**：防止雙頁無法完成同一場房碼棋局
- **前置條件**：環境「線上服務」「資料庫」與新雙頁，均為前景、無額外網路延遲。
- **輸入**

  1. A 選「線上雙人」，輸入「小明」，按「建立房間」。
  2. B 選同模式，輸入「小華」及 A 畫面房碼，按「加入房間」。
  3. A 按「準備」，B 按「準備」。認出畫面顯示的先手。
  4. 先手按第 1 欄，記錄確認時間；對手頁第一次同時顯示此手與新回合時記時間。由次手在欄 2 落子。
  5. 從第 3 手起按欄序 1、2、1、2、1，交替完成到第 7 手。
- **觀測通道**：兩頁房碼、席、盤格、手數、回合、結果文字和欄位可用性；單調時間差。
- **預期輸出**

  1. A 看到房碼、小明席與「等待朋友加入」。
  2. 兩頁顯示同一房碼、兩席及各自姓名。
  3. 兩頁顯示同一空盤與先手，只有先手能下。
  4. 對手在確認後 2 秒內見第 1 手及自己當前回合；第 2 手確認後兩頁見欄 1、2 底格與第 3 手輪先手。
  5. 兩頁顯示同一勝方（先手）、第 7 手、欄 1 底四格同色，七欄均停用。
- **必須不變**：房碼、原席與同一局；已確認的棋格逐手保留。
- **預期 Red**：第 7 手後只有一頁顯示勝方，另一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### F04a 入房表單錯誤

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房表單漏顯示此錯誤
- **前置條件**：環境「線上服務」，新頁線上雙人表單
- **輸入**：暱稱填兩個空格，按「建立房間」
- **觀測通道**：表單下方及目前畫面
- **預期輸出**：顯示「請輸入暱稱」且仍在入房表單。
- **必須不變**：原表單模式和輸入。
- **預期 Red**：畫面進入等候。
- **需求依據**：FR-001

#### F06b 入房表單錯誤

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房表單漏顯示此錯誤
- **前置條件**：Fixture「瀏覽器雙席對局」另開未入房 X；使用新等候房中的兩席（只完成 Fixture 入房部分）
- **輸入**：X 暱稱小美、原房碼，按「加入房間」
- **觀測通道**：表單下方及目前畫面
- **預期輸出**：顯示「房間已滿」。
- **必須不變**：兩個原頁的席位。
- **預期 Red**：畫面安置第三席。
- **需求依據**：FR-002、US1-2

#### F06c 入房表單錯誤

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房表單漏顯示此錯誤
- **前置條件**：環境「線上服務」；唯一席於等候離開，保存其畫面房碼，新 X 頁
- **輸入**：X 暱稱小美、保存房碼，按「加入房間」
- **觀測通道**：表單下方及目前畫面
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：原表單模式和輸入。
- **預期 Red**：新頁進入舊房。
- **需求依據**：FR-002、US1-2

#### F06d 入房表單錯誤

- **類型**：TDD Slice
- **介面／seam**：F1／線上雙人表單
- **意圖**：防止入房表單漏顯示此錯誤
- **前置條件**：環境「線上服務」，新頁線上雙人表單
- **輸入**：暱稱小華，房碼留空，按「加入房間」
- **觀測通道**：表單下方及目前畫面
- **預期輸出**：顯示「請輸入房碼」。
- **必須不變**：原表單模式和輸入。
- **預期 Red**：直接送入錯誤房。
- **需求依據**：FR-001

#### F17 滿欄控制停用

- **類型**：TDD Slice
- **介面／seam**：F2／棋欄按鈕
- **意圖**：防止合法輪到的人可點滿欄
- **前置條件**：Fixture「瀏覽器雙席對局」；雙頁輪流下第 3 欄 6 手
- **輸入**：先手嘗試點第 3 欄
- **觀測通道**：棋欄控制及兩頁盤面
- **預期輸出**：第 3 欄停用並顯示「這一欄已滿」；第 1 欄仍可用。
- **必須不變**：原六顆與第 7 手。
- **預期 Red**：第 3 欄可用。
- **需求依據**：FR-004、FR-005、US1-5

#### F23a 遲到快照不能覆蓋同房新盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與回合的公開渲染
- **意圖**：防止同房 revision 8改寫已確認畫面
- **前置條件**：Fixture「瀏覽器雙席對局」；以合約快照交付目前同房 rev 9，欄 1/2 各有一手，當前為先手下第 3 手
- **輸入**：交付原席同步的回應 同房 revision 8：少第 2 棋、顯示次手下第 2 手；異房使用另一房 ID 和房碼
- **觀測通道**：畫面房碼、盤面、手數及可用棋欄
- **預期輸出**：保持 rev 9 對應的兩手及先手行棋。
- **必須不變**：房碼、現盤、回合、手數。
- **預期 Red**：畫面退回 1 手、次手可下。
- **需求依據**：FR-004、US1-4

#### F23b 遲到快照不能覆蓋同房新盤

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤與回合的公開渲染
- **意圖**：防止其他房 revision 10改寫已確認畫面
- **前置條件**：Fixture「瀏覽器雙席對局」；以合約快照交付目前同房 rev 9，欄 1/2 各有一手，當前為先手下第 3 手
- **輸入**：交付原席同步的回應 其他房 revision 10：少第 2 棋、顯示次手下第 2 手；異房使用另一房 ID 和房碼
- **觀測通道**：畫面房碼、盤面、手數及可用棋欄
- **預期輸出**：保持 rev 9 對應的兩手及先手行棋。
- **必須不變**：房碼、現盤、回合、手數。
- **預期 Red**：畫面退回 1 手、次手可下。
- **需求依據**：FR-004、US1-4

#### F25a 同機雙人仍輪替

- **類型**：TDD Slice
- **介面／seam**：F1／模式入口與同機棋盤
- **意圖**：防止同機入口無法完成紅黃輪流
- **前置條件**：環境「線上服務」新首頁
- **輸入**：點「同機雙人」；點欄 1 再欄 2
- **觀測通道**：同機畫面
- **預期輸出**：底列欄 1 紅、欄 2 黃，輪回紅方。
- **必須不變**：其他格空。
- **預期 Red**：兩顆同色。
- **需求依據**：FR-017、US1-8

#### F25b 人機回合阻止玩家輸入

- **類型**：TDD Slice
- **介面／seam**：F1／人機模式棋盤
- **意圖**：防止電腦走棋期間玩家可再落子
- **前置條件**：環境「線上服務」新首頁
- **輸入**：點「人機對戰」，玩家落第 1 欄，於電腦回合嘗試落第 2 欄
- **觀測通道**：棋盤、回合文字與欄控制
- **預期輸出**：玩家一手後電腦回合的欄控制停用；電腦確認後見兩顆不同席棋並回到玩家。
- **必須不變**：首手位置與其他未占格。
- **預期 Red**：電腦回合欄控制仍可用。
- **需求依據**：FR-017、US1-8

#### F26 線上棋盤配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1/F2／線上畫面
- **意圖**：防止線上模式套錯桌遊樣式
- **前置條件**：Fixture「瀏覽器雙席對局」
- **輸入**：先手在欄 1、次手欄 2 各下一手
- **觀測通道**：畫面及渲染的樣式值
- **預期輸出**：背景 #0B1630；紅棋 #F76472、黃棋 #FFD15C，文字使用 UI §2 的 system-ui, -apple-system, BlinkMacSystemFont, sans-serif 字族。
- **必須不變**：房與席識別。
- **預期 Red**：線上背景或棋色為不同值。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局

#### D27s 同步跨過 5 秒門檻

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止同步把恰達 5 秒的原席當成在線
- **前置條件**：Fixture「Store 空棋局」；A/B 建立時確認在線 T0，沒有其他請求。
- **輸入**：分三個獨立案，B 依序各以單次 sync(R,B 雜湊,該案 Clock)，時鐘分別固定 T+4.999、T+5、T+5.001。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：狀態依三個時點分別為 playing、paused、paused；B 最後在線等於本案時刻，A 保持 T0。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：T+5 仍為 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### D27p 仍在線的合法 B 落子遇到對手暫離

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止對手剛暫離後仍接受合法回合的落子
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+4.5 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：B 分別以 play(R,B 雜湊,O(70),落子摘要,G,2,2,該時刻)，測試 T+4.999、T+5、T+5.001，三個獨立房。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：在 T+4.999 落第 2 手第 2 欄底格；T+5 與 T+5.001 命令拒絕，首讀仍只第 1 手；B 保持 T+4.5，A 保持 T0。
- **必須不變**：除門檻前新增棋子外，原盤格、棋局 ID 與在線時間不變。
- **預期 Red**：恰 T+5 仍確認第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### D28a 在 30 秒之前用原席返回（A（B 在線））

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止未到期原席返回遭誤判
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+29.999，A 使用原雜湊呼叫 sync(R,其雜湊,T+29.999 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：恢復 playing；A 的有效席仍原來的，A.lastSeen=T+29.999，B 時間未更新。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 在未達期限時被當成逾期。
- **需求依據**：FR-010、FR-011、US2-3

#### D28b 在 30 秒之前用原席返回（A（B 暫離））

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止僅一方在線時提前復局
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+29.999，A 使用原雜湊呼叫 sync(R,其雜湊,T+29.999 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：維持 paused；A 的有效席仍原來的，A.lastSeen=T+29.999，B 時間未更新。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 仍暫離卻回到 playing。
- **需求依據**：FR-010、FR-011、US2-3

#### D31a A 到期而 B 在線的同步裁定（A）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止確認到期的同步漏存逾時勝
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 使用原雜湊呼叫 sync(R,其雜湊,T+30 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=timeout、winner=B；A 最後在線仍為 T0；A 可讀且 HTTP canAct=false；B 最後在線仍為 T+26；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應顯示逾時但首次 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D31b A 到期而 B 在線的同步裁定（B）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止確認到期的同步漏存逾時勝
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 使用原雜湊呼叫 sync(R,其雜湊,T+30 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=timeout、winner=B；A 最後在線仍為 T0；B 仍具資格且本次同步後最後在線為 T+30；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應顯示逾時但首次 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D32 到期 A 回來而 B 仍暫離

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止到期者的同步改變仍應等待的資格或結果
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：A 呼叫 sync(R,A 雜湊,該案 Clock)，各開一案在 T+30、T+30.001。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：paused，棋局保存為 in_progress、winner=null；A 可讀，HTTP canAct=false；A=T0、B=T+20。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 時間被續到回應時刻，或棋局提早裁定。
- **需求依據**：FR-010、FR-015、US2-4

#### D33 B 返回後成為逾時勝方

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止可續局的 B 已回來卻沒有即時寫入逾時勝
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止；T+30 用 savedGame 確認仍 in_progress，至待測同步前無其他寫入。
- **輸入**：T+31，B 使用原雜湊呼叫 sync(R,其雜湊,T+31 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=timeout、winner=B；B 時間更新至 T+31、A 最後在線仍為 T0；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 時間已續到 T+31，但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D34a 雙到期的同步裁定（A 同時到期）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止最後一位期限到達後未即時保存作廢
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A 使用原雜湊呼叫 sync(R,其雜湊,T+30 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=void、winner=null；兩人的最後在線均保留原值；原席可讀不可恢復操作；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：同步仍回 paused 或首次 savedGame 未作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### D34b 雙到期的同步裁定（B 隨後到期）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止最後一位期限到達後未即時保存作廢
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+1 以原身分同步，此後其餘命令與客戶端輪詢停止；T+30 以 A sync 證明 paused 且不續期，重新停止其他請求。
- **輸入**：T+31，B 使用原雜湊呼叫 sync(R,其雜湊,T+31 的 Clock)，只呼叫一次。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=void、winner=null；兩人的最後在線均保留原值；原席可讀不可恢復操作；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：同步仍回 paused 或首次 savedGame 未作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### D34c 雙到期裁定後返回保持作廢

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.sync、savedGame/members
- **意圖**：防止已作廢棋局被到期身分重啟
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。 T+30 先由 A 同步，首讀已保存 void，之後無其他請求。
- **輸入**：T+31 由 B 帶原憑證雜湊呼叫 sync(R,B 雜湊,T+31 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：同一作廢局、勝方 null，沒有重新開始期限。
- **必須不變**：兩人的原在線戳、原棋、手數與結果。
- **預期 Red**：回應可行棋或 B 的期限重設。
- **需求依據**：FR-010、FR-015、US2-4

#### D35 到期時原輪到的合法落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「Store 空棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,1,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，保存同一棋局 result=timeout、winner=B；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D36 到期時原輪到的合法落子

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,2,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，保存同一棋局 result=timeout、winner=B；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D37a 到期時原輪到的合法落子（A）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止仍在等待的合法回合被誤接受
- **前置條件**：Fixture「Store 空棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,1,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，棋局保存為 in_progress、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：沒有到期裁定可存但命令新增了合法欄位的一棋。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D37b 到期時原輪到的合法落子（B）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止仍在等待的合法回合被誤接受
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,2,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，棋局保存為 in_progress、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：沒有到期裁定可存但命令新增了合法欄位的一棋。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D38a 到期時原輪到的合法落子（A）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「Store 空棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,1,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，保存同一棋局 result=void、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D38b 到期時原輪到的合法落子（B）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.play、moves/savedGame/members
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，B 呼叫 play(R,其雜湊,O(70),對應落子摘要,G,2,2,T+30)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：命令拒絕，保存同一棋局 result=void、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### D39a 未到期成員主動認輸（A 在線）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止仍具資格的玩家離房後未保存認輸
- **前置條件**：Fixture「Store 一手棋局」；雙方最後在線都為 T0。
- **輸入**：T+1，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+1 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存 resignation、winner=B；A 已釋席，B 仍具原席且在線戳保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開後首次讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### D39b 未到期成員主動認輸（A 暫離）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止仍具資格的玩家離房後未保存認輸
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+4.5 以原身分同步，此後其餘命令與客戶端輪詢停止；已知 A 在 T+5 起暫離。
- **輸入**：T+6，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+6 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存 resignation、winner=B；A 已釋席，B 仍具原席且在線戳保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開後首次讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### D40a A 到期且 B 在線時的離房（A）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止期限逾時結果被離房漏存或覆寫
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：命令拒絕，保存同一棋局 result=timeout、winner=B；兩席仍存在，A 未續期。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應已拒絕或已離開，首讀仍 in_progress 或改成 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### D40b A 到期且 B 在線時的離房（B）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止期限逾時結果被離房漏存或覆寫
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=timeout、winner=B；B 釋出有效席，A 仍為原席且未續期。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應已拒絕或已離開，首讀仍 in_progress 或改成 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### D41 A 到期且 B 暫離，A 無權離開

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止到期 A 能在尚未裁定時釋位
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：命令拒絕，棋局保存為 in_progress、winner=null；A/B 有效席不動，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 的席位消失。
- **需求依據**：FR-010、FR-015、US2-4

#### D42 A 到期且 B 暫離，B 仍可認輸

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止仍有資格的 B 主動離場被誤作逾時勝
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存 resignation、winner=A；B 釋位，A 時間 T0。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 仍符合離房資格卻被拒，或保存為 B 逾時勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### D43a 兩席到期後離開仍作廢（A）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止雙到期時拒絕離房卻漏存作廢
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：命令拒絕，保存同一棋局 result=void、winner=null；沒有釋位，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開拒絕但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D43b 兩席到期後離開仍作廢（B）

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止雙到期時拒絕離房卻漏存作廢
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，B 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+30 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：命令拒絕，保存同一棋局 result=void、winner=null；沒有釋位，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開拒絕但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### D44a 已有連四終局只釋位

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止終局離房再次裁定
- **前置條件**：Fixture「Store 空棋局」；依次把欄 [1,2,1,2,1,2,1] 送 Store.play，從 O(21) 起且固定 T0，自 A 交替。；已保存 connect_four、勝方是先手 A。
- **輸入**：T+1，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+1 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：A 釋位，保存 connect_four、原勝方、7 手。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：結果改成 resignation。
- **需求依據**：FR-008、FR-016、US2-1

#### D44b 離房重送原結果

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.leave、savedGame/members
- **意圖**：防止認輸重送失去原有收據
- **前置條件**：Fixture「Store 一手棋局」；先在 T+1 以 A、O(71) 成功離房並保存首次回傳。；已認輸且 A 已釋位。
- **輸入**：T+1，A 呼叫 leave(R,其雜湊,O(71),對應離房摘要,T+1 的 Clock)。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：回首次離開收據；同一局、同一 resignation、同勝方。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：重送被視為新離房，回不同收據。
- **需求依據**：FR-008、FR-016

#### D45a 無客戶端請求的獨立期限評估

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.assessRooms、savedGame/members
- **意圖**：防止無客戶端時的獨立評估在此期限條件保存錯誤結果
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+4.5 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：將時間移至 T+5；以該時刻 Clock 執行一次 assessRooms。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：棋局保存為 in_progress、winner=null；所有最後在線不變。
- **必須不變**：原盤、手數、有效席位及兩人的原在線戳。
- **預期 Red**：評估錯把 5 秒當終局，savedGame 變 timeout。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### D45b 無客戶端請求的獨立期限評估

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.assessRooms、savedGame/members
- **意圖**：防止無客戶端時的獨立評估在此期限條件保存錯誤結果
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：將時間移至 T+30；以該時刻 Clock 執行一次 assessRooms。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=timeout、winner=B，兩人最後在線不變。
- **必須不變**：原盤、手數、有效席位及兩人的原在線戳。
- **預期 Red**：唯一評估已完成但首次 savedGame 仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### D45c 無客戶端請求的獨立期限評估

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.assessRooms、savedGame/members
- **意圖**：防止無客戶端時的獨立評估在此期限條件保存錯誤結果
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：將時間移至 T+30；以該時刻 Clock 執行一次 assessRooms。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：棋局保存為 in_progress、winner=null；A/B 時間不變。
- **必須不變**：原盤、手數、有效席位及兩人的原在線戳。
- **預期 Red**：B 未到期且暫離，評估卻保存 timeout 或 void。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### D45d 無客戶端請求的獨立期限評估

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.assessRooms、savedGame/members
- **意圖**：防止無客戶端時的獨立評估在此期限條件保存錯誤結果
- **前置條件**：Fixture「Store 一手棋局」；A 最後在線 T0；B 於 T+1 以原身分同步，此後其餘命令與客戶端輪詢停止；可於 T+30 先跑一次獨立評估並查仍未終局。
- **輸入**：將時間移至 T+31；以該時刻 Clock 執行一次 assessRooms。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=void、winner=null，兩人最後在線不變。
- **必須不變**：原盤、手數、有效席位及兩人的原在線戳。
- **預期 Red**：第二位到期後仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### D45e 無客戶端請求的獨立期限評估

- **類型**：TDD Slice
- **介面／seam**：D2/D3／Store.assessRooms、savedGame/members
- **意圖**：防止無客戶端時的獨立評估在此期限條件保存錯誤結果
- **前置條件**：Fixture「Store 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：將時間移至 T+30；以該時刻 Clock 執行一次 assessRooms。
- **觀測通道**：命令公開回傳／例外；依期限首讀約定讀 savedGame、members
- **預期輸出**：保存同一棋局 result=void、winner=null，兩人最後在線不變。
- **必須不變**：原盤、手數、有效席位及兩人的原在線戳。
- **預期 Red**：兩席恰到期時仍 in_progress。
- **需求依據**：FR-009、FR-010、FR-015、US2-4

#### B27s 同步跨過 5 秒門檻

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止同步把恰達 5 秒的原席當成在線
- **前置條件**：Fixture「HTTP 空棋局」；A/B 建立時確認在線 T0，沒有其他請求。
- **輸入**：分三個獨立案，B 帶 Bearer 在 T+4.999、T+5、T+5.001 各送一次 POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，狀態依三個時點分別為 playing、paused、paused；B 最後在線等於本案時刻，A 保持 T0。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：T+5 仍為 playing。
- **需求依據**：FR-009、FR-010、US2-2

#### B27p 仍在線的合法 B 落子遇到對手暫離

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止對手剛暫離後仍接受合法回合的落子
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+4.5 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：B 分別 POST R/moves M(70,G,2,2)，測試 T+4.999、T+5、T+5.001，三個獨立房。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：200，在 T+4.999 落第 2 手第 2 欄底格；T+5 與 T+5.001 409 GAME_PAUSED，首讀仍只第 1 手；B 保持 T+4.5，A 保持 T0。
- **必須不變**：除門檻前新增棋子外，原盤格、棋局 ID 與在線時間不變。
- **預期 Red**：恰 T+5 仍確認第二手。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### B28a 在 30 秒之前用原席返回（A（B 在線））

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止未到期原席返回遭誤判
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+29.999，A 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，恢復 playing；A 的有效席仍原來的，A.lastSeen=T+29.999，B 時間未更新。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 在未達期限時被當成逾期。
- **需求依據**：FR-010、FR-011、US2-3

#### B28b 在 30 秒之前用原席返回（A（B 暫離））

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止僅一方在線時提前復局
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+29.999，A 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，維持 paused；A 的有效席仍原來的，A.lastSeen=T+29.999，B 時間未更新。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 仍暫離卻回到 playing。
- **需求依據**：FR-010、FR-011、US2-3

#### B29a 同庫重啟後原席恢復

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync、同庫 HTTP 重啟
- **意圖**：防止重啟造成原席及棋步遺失
- **前置條件**：Fixture「HTTP 一手棋局」；B 在 T+4.5 sync，關閉服務並用同庫啟動，客戶端停輪詢。
- **輸入**：T+5 由 A 原憑證 POST R/sync。
- **觀測通道**：HTTP 回應、從同庫 savedGame 首讀。
- **預期輸出**：200，原 R、G、A 原席、棋步 (1,1)、B 是下一位，B 仍在線，狀態 playing。
- **必須不變**：先手、棋步、手數、結果、B 在線戳。
- **預期 Red**：重啟後 A 無法復原舊席或 moveCount=0。
- **需求依據**：FR-011、FR-015、SC-004（棋局部分）、US2-3

#### B29b 重啟不得延長原期限

- **類型**：TDD Slice
- **介面／seam**：B3/D3／POST R/sync、同庫 HTTP 重啟
- **意圖**：防止重啟重設過期資格
- **前置條件**：Fixture「HTTP 時間對」；一手棋局，B 最後在線 T+26；T+29 關閉 HTTP 並同庫重啟。
- **輸入**：T+30 A 原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應、members/savedGame。
- **預期輸出**：原 A 可讀，canAct=false；timeout、B 勝，A.lastSeenAt=T0。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 的原在線戳被改成啟動時間，且能復局。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### B30 只有房碼不能接管

- **類型**：TDD Slice
- **介面／seam**：B3/B1／POST R/sync
- **意圖**：防止非原席憑證接管舊身分
- **前置條件**：Fixture「HTTP 一手棋局」；X 得知其房碼並知道該測試房的 R。
- **輸入**：X 以自己 Bearer POST R/sync。
- **觀測通道**：HTTP 回應與 members/savedGame。
- **預期輸出**：403 ROOM_FORBIDDEN，回應無 room 或棋局。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：200 回傳原 A/B 座位或局面。
- **需求依據**：FR-011、FR-016、US2-3

#### B31a A 到期而 B 在線的同步裁定（A）

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止確認到期的同步漏存逾時勝
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=timeout、winner=B；A 最後在線仍為 T0；A 可讀且 HTTP canAct=false；B 最後在線仍為 T+26；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應顯示逾時但首次 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B31b A 到期而 B 在線的同步裁定（B）

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止確認到期的同步漏存逾時勝
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=timeout、winner=B；A 最後在線仍為 T0；B 仍具資格且本次同步後最後在線為 T+30；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應顯示逾時但首次 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B32 到期 A 回來而 B 仍暫離

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止到期者的同步改變仍應等待的資格或結果
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：A 帶原 Bearer POST R/sync，各開一案在 T+30、T+30.001。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，paused，棋局保存為 in_progress、winner=null；A 可讀，HTTP canAct=false；A=T0、B=T+20。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 時間被續到回應時刻，或棋局提早裁定。
- **需求依據**：FR-010、FR-015、US2-4

#### B33 B 返回後成為逾時勝方

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止可續局的 B 已回來卻沒有即時寫入逾時勝
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止；T+30 用 savedGame 確認仍 in_progress，至待測同步前無其他寫入。
- **輸入**：T+31，B 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=timeout、winner=B；B 時間更新至 T+31、A 最後在線仍為 T0；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 時間已續到 T+31，但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B34a 雙到期的同步裁定（A 同時到期）

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止最後一位期限到達後未即時保存作廢
- **前置條件**：Fixture「HTTP 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=void、winner=null；兩人的最後在線均保留原值；原席可讀不可恢復操作；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：同步仍回 paused 或首次 savedGame 未作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### B34b 雙到期的同步裁定（B 隨後到期）

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止最後一位期限到達後未即時保存作廢
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+1 以原身分同步，此後其餘命令與客戶端輪詢停止；T+30 以 A sync 證明 paused 且不續期，重新停止其他請求。
- **輸入**：T+31，B 帶原 Bearer POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=void、winner=null；兩人的最後在線均保留原值；原席可讀不可恢復操作；終局當前行棋者與下一手為 null（回應含快照時）。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：同步仍回 paused 或首次 savedGame 未作廢。
- **需求依據**：FR-010、FR-015、US2-4

#### B34c 雙到期裁定後返回保持作廢

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／POST R/sync
- **意圖**：防止已作廢棋局被到期身分重啟
- **前置條件**：Fixture「HTTP 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。 T+30 先由 A 同步，首讀已保存 void，之後無其他請求。
- **輸入**：T+31 由 B 帶原憑證 POST R/sync。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：同一作廢局、勝方 null，沒有重新開始期限；200 且 canAct=false。
- **必須不變**：兩人的原在線戳、原棋、手數與結果。
- **預期 Red**：回應可行棋或 B 的期限重設。
- **需求依據**：FR-010、FR-015、US2-4

#### B35 到期時原輪到的合法落子

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「HTTP 空棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A POST R/moves M(70,G,1,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=timeout、winner=B；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B36 到期時原輪到的合法落子

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B POST R/moves M(70,G,2,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：409 GAME_FINISHED，保存同一棋局 result=timeout、winner=B；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B37a 到期時原輪到的合法落子（A）

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止仍在等待的合法回合被誤接受
- **前置條件**：Fixture「HTTP 空棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A POST R/moves M(70,G,1,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：403 RECONNECT_EXPIRED，棋局保存為 in_progress、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：沒有到期裁定可存但命令新增了合法欄位的一棋。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B37b 到期時原輪到的合法落子（B）

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止仍在等待的合法回合被誤接受
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B POST R/moves M(70,G,2,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：409 GAME_PAUSED，棋局保存為 in_progress、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：沒有到期裁定可存但命令新增了合法欄位的一棋。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B38a 到期時原輪到的合法落子（A）

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「HTTP 空棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A POST R/moves M(70,G,1,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=void、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B38b 到期時原輪到的合法落子（B）

- **類型**：TDD Slice
- **介面／seam**：B2/D2/D3／POST R/moves
- **意圖**：防止落子被拒後漏存期限裁定
- **前置條件**：Fixture「HTTP 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，B POST R/moves M(70,G,2,2)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members、moves
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=void、winner=null；無新棋步；兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：落子雖拒絕，首次 savedGame 仍 in_progress。
- **需求依據**：FR-005、FR-009、FR-010、FR-015、US2-2、US2-4

#### B39a 未到期成員主動認輸（A 在線）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止仍具資格的玩家離房後未保存認輸
- **前置條件**：Fixture「HTTP 一手棋局」；雙方最後在線都為 T0。
- **輸入**：T+1，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存 resignation、winner=B；A 已釋席，B 仍具原席且在線戳保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開後首次讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### B39b 未到期成員主動認輸（A 暫離）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止仍具資格的玩家離房後未保存認輸
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+4.5 以原身分同步，此後其餘命令與客戶端輪詢停止；已知 A 在 T+5 起暫離。
- **輸入**：T+6，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存 resignation、winner=B；A 已釋席，B 仍具原席且在線戳保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開後首次讀仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、US2-1

#### B40a A 到期且 B 在線時的離房（A）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止期限逾時結果被離房漏存或覆寫
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=timeout、winner=B；兩席仍存在，A 未續期。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應已拒絕或已離開，首讀仍 in_progress 或改成 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### B40b A 到期且 B 在線時的離房（B）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止期限逾時結果被離房漏存或覆寫
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+26 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存同一棋局 result=timeout、winner=B；B 釋出有效席，A 仍為原席且未續期。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：回應已拒絕或已離開，首讀仍 in_progress 或改成 resignation。
- **需求依據**：FR-008、FR-010、FR-015、US2-4

#### B41 A 到期且 B 暫離，A 無權離開

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止到期 A 能在尚未裁定時釋位
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，棋局保存為 in_progress、winner=null；A/B 有效席不動，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：A 的席位消失。
- **需求依據**：FR-010、FR-015、US2-4

#### B42 A 到期且 B 暫離，B 仍可認輸

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止仍有資格的 B 主動離場被誤作逾時勝
- **前置條件**：Fixture「HTTP 一手棋局」；A 最後在線 T0；B 於 T+20 以原身分同步，此後其餘命令與客戶端輪詢停止。
- **輸入**：T+30，B POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，保存 resignation、winner=A；B 釋位，A 時間 T0。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：B 仍符合離房資格卻被拒，或保存為 B 逾時勝。
- **需求依據**：FR-008、FR-010、FR-015、US2-1、US2-4

#### B43a 兩席到期後離開仍作廢（A）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止雙到期時拒絕離房卻漏存作廢
- **前置條件**：Fixture「HTTP 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=void、winner=null；沒有釋位，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開拒絕但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B43b 兩席到期後離開仍作廢（B）

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止雙到期時拒絕離房卻漏存作廢
- **前置條件**：Fixture「HTTP 一手棋局」；兩人最後在線皆 T0，未先取走或裁定任何席位。
- **輸入**：T+30，B POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：403 RECONNECT_EXPIRED，保存同一棋局 result=void、winner=null；沒有釋位，兩人的最後在線均保留原值。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：離開拒絕但 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B44a 已有連四終局只釋位

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止終局離房再次裁定
- **前置條件**：Fixture「HTTP 直連四終局」；已保存 connect_four、勝方是先手 A。
- **輸入**：T+1，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，A 釋位，保存 connect_four、原勝方、7 手。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：結果改成 resignation。
- **需求依據**：FR-008、FR-016、US2-1

#### B44b 離房重送原結果

- **類型**：TDD Slice
- **介面／seam**：B3/D1/D2/D3／POST R/leave
- **意圖**：防止認輸重送失去原有收據
- **前置條件**：Fixture「HTTP 一手棋局」；先在 T+1 以 A、O(71) 成功離房，另組只記錄伺服器原回應不交付客戶端。；已認輸且 A 已釋位。
- **輸入**：T+1，A POST R/leave O(71)。
- **觀測通道**：HTTP 回應；依期限首讀約定讀 savedGame、members
- **預期輸出**：200，回首次離開收據、room=null；同一局、同一 resignation、同勝方。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：重送被視為新離房，回不同收據。
- **需求依據**：FR-008、FR-016

#### B45a 排程保存終局不依賴請求

- **類型**：TDD Slice
- **介面／seam**：B3/D2/D3／online 排程，Store.savedGame
- **意圖**：防止所有裁定只發生在客戶端操作
- **前置條件**：Fixture「HTTP 時間對」；一手棋局，B 在 T+26 sync。確認排程正常啟用，所有客戶端從 T+26 停止在該房送請求。
- **輸入**：業務時鐘移至 T+30 並保持；等待正常運作的排程。
- **觀測通道**：對 savedGame(R) 做有逾時的唯讀觀測，診斷窗口 10 秒；核對測試服務無其他該房請求。
- **預期輸出**：首次發現變更即為持久 timeout、B 勝。10 秒是測試停止條件，沒有產品排程效能主張。
- **必須不變**：原手數與棋盤；未離席者的原座位。
- **預期 Red**：診斷窗口內一直讀到 in_progress。
- **需求依據**：FR-010、FR-015、US2-4

#### B45b 領域評估反映暫停

- **類型**：TDD Slice
- **介面／seam**：B3／OnlineRoom.evaluate
- **意圖**：防止 5 秒到達仍顯示可行棋的房間狀態
- **前置條件**：環境「時間」；用 O(901) 領域棋局，A/B 為固定紅黃席，欄序列 [1]。
- **輸入**：evaluate(T0,T+4.5,T+5)。
- **觀測通道**：公開 RoomState 和 game。
- **預期輸出**：status=paused，棋局 in_progress，moveCount=1。
- **必須不變**：棋局 ID、原棋與勝方 null。
- **預期 Red**：status=playing。
- **需求依據**：FR-009、US2-2

#### J02 離線、原頁續局與期限裁定

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2/F3/B2/B3／雙頁真服務
- **意圖**：防止斷線後原分頁無法按期限恢復同局
- **前置條件**：Fixture「瀏覽器雙席對局」；環境「時間」；由畫面認出先／次手，保留各自原分頁。每場重建同樣兩頁，阻隔明列時刻以外的請求。
- **輸入**

  1. 每個場次由實際先手下第 1 欄，兩頁確認。令先手自 T0 不再請求，次手在 T+4.5 完成 sync。
  2. T+5 次手取得同步，嘗試點空第 2 欄。
  3. 續局場：次手於 T+26 同步，先手在 T+29.999 於原分頁恢復連線並重整。
  4. 逾時勝場：重新按步驟 1–2 設置，次手於 T+26 同步，T+30 再同步並之後讓過期先手重整。
  5. 作廢場：重新按步驟 1–2 設置後，以步驟 2 次手最後同步的 T+5 為基準，停兩頁輪詢，讓次手直到 T+35 才重新同步。
- **觀測通道**：雙頁房碼、座位、盤面、回合及重連／終局畫面，公開同步回應。
- **預期輸出**

  1. 同局 1 手、欄 1 有先手底棋、次手輪第 2 手。
  2. 次手看到「等待重連」且欄停用，仍僅一手。
  3. 原分頁恢復原席，雙頁仍同盤面、次手輪第 2 手，次手可下。
  4. 次手看到自己獲勝及對手逾時，盤面鎖定，先手重整只見原裁定。
  5. 次手重整後見「對局作廢。雙方重連均已逾時」，無勝方且鎖盤。
- **必須不變**：各場原房、原分頁身分、已確認第 1 手。
- **預期 Red**：先手原分頁在 29.999 秒內回來卻看到新的座位或空盤。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004（棋局部分）、US2-2、US2-3、US2-4

#### F39 確認離開後對手見認輸

- **類型**：TDD Slice
- **介面／seam**：F3/F2／離房確認及對手棋盤
- **意圖**：防止對手未見已確認的認輸結果
- **前置條件**：Fixture「瀏覽器雙席對局」；A/B 在線且未到期。
- **輸入**：A 點「離開房間」並確認「離開將判為認輸」；B 以正常畫面同步讀取。
- **觀測通道**：A 模式入口、B 的結果文字與七欄控制。
- **預期輸出**：A 回模式入口，B 顯示「小華獲勝。小明已認輸」且七欄停用。
- **必須不變**：B 原席、盤面與手數。
- **預期 Red**：A 已回入口，B 仍可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息

#### B47a 合法首則原文字提交

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止成功發訊後讀不到原文與作者
- **前置條件**：Fixture「HTTP 空棋局」
- **輸入**：A POST S(60,"第一手")，B GET 訊息。
- **觀測通道**：HTTP 收據、有權原席 GET R/messages；唯讀 Store.savedGame(R)
- **預期輸出**：POST 200；receipt.message 與讀回均 sequenceNumber=1、senderMemberId=A、nickname="小明"、messageText="第一手"。
- **必須不變**：空盤、原回合與原手數。
- **預期 Red**：200 但 B GET 空清單。
- **需求依據**：FR-012、FR-015、US3-1

#### B47b 兩席共見一致順序

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止不同席讀到相反的訊息順序
- **前置條件**：Fixture「HTTP 空棋局」；A 已以 S(60,"第一手") 成功發送第 1 則。
- **輸入**：B POST S(61,"收到")；A、B 依序 GET 訊息。
- **觀測通道**：兩席 GET、發送收據及 savedGame(R)。
- **預期輸出**：兩列表完全相同，依序 [(1,A,小明,第一手),(2,B,小華,收到)]。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：A 讀 [1,2]，B 讀 [2,1]。
- **需求依據**：FR-012、FR-015、US3-1

#### B47c 有資格的房內席位可以發訊

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止此房間狀態錯誤限制原席發訊
- **前置條件**：Fixture「HTTP 等候雙席」；T0，雙席尚未開局。
- **輸入**：B POST S(62,"收到")；A GET。
- **觀測通道**：HTTP POST/GET、savedGame(R)。
- **預期輸出**：200；A 讀到第 1 則，作者小華，文字「收到」。
- **必須不變**：原有棋局狀態、盤面及輪次；等候時仍無棋局。
- **預期 Red**：回應錯拒絕或 GET 未見該則。
- **需求依據**：FR-012、US3-1

#### B47d 有資格的房內席位可以發訊

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止此房間狀態錯誤限制原席發訊
- **前置條件**：Fixture「HTTP 時間對」的空棋局版本；已有一手，A=T0、B=T+4.5，時鐘 T+5；可用 B 同步回傳 paused 先確認暫停，此後在 T+5 發訊。
- **輸入**：B POST S(62,"收到")；A GET。
- **觀測通道**：HTTP POST/GET、savedGame(R)。
- **預期輸出**：200；A 讀到第 1 則，作者小華，文字「收到」。
- **必須不變**：原有棋局狀態、盤面及輪次；等候時仍無棋局。
- **預期 Red**：回應錯拒絕或 GET 未見該則。
- **需求依據**：FR-012、US3-1

#### B47e 有資格的房內席位可以發訊

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止此房間狀態錯誤限制原席發訊
- **前置條件**：Fixture「HTTP 直連四終局」；T0，原席尚在房內。
- **輸入**：B POST S(62,"收到")；A GET。
- **觀測通道**：HTTP POST/GET、savedGame(R)。
- **預期輸出**：200；A 讀到第 1 則，作者小華，文字「收到」。
- **必須不變**：原有棋局狀態、盤面及輪次；等候時仍無棋局。
- **預期 Red**：回應錯拒絕或 GET 未見該則。
- **需求依據**：FR-012、US3-1

#### B48a 接受 1、99、100 碼位的原文

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止合法 Unicode 邊界被視為過長
- **前置條件**：Fixture「已知訊息」；每一字串單獨重建。
- **輸入**：A POST S(63,x)，x 分別為「好」、99 個「好」、99 個「好」加 1 個 😀（U+1F600）。
- **觀測通道**：有權原席 GET R/messages；唯讀 Store.savedGame(R)；HTTP POST 回應。
- **預期輸出**：各組 200，原文全部保存為第 3 則；最長組恰 100 個 Unicode 碼位。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：100 碼位組回 400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2

#### B48b 拒絕無效訊息

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止此無效訊息增加一筆保存紀錄
- **前置條件**：Fixture「已知訊息」
- **輸入**：A POST S(63,兩個 ASCII 空格)。
- **觀測通道**：POST 回應、A GET 首讀。
- **預期輸出**：400 MESSAGE_BLANK，只保留原兩筆。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：200 且多一筆空白。
- **需求依據**：FR-013、US3-2

#### B48c 拒絕無效訊息

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止此無效訊息增加一筆保存紀錄
- **前置條件**：Fixture「已知訊息」
- **輸入**：A POST S(63,101 個「好」)。
- **觀測通道**：POST 回應、A GET 首讀。
- **預期輸出**：400 MESSAGE_TOO_LONG，只保留原兩筆。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：200 且多一筆過長文字。
- **需求依據**：FR-013、US3-2

#### B49ar 房外讀取權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／GET R/messages
- **意圖**：防止此無會籍角色讀取房內訊息
- **前置條件**：Fixture「已知訊息」；X 是未加入的訪客，只持有房碼和其自己的 Bearer。
- **輸入**：X GET 真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；該拒絕回應無任何該房訊息。
- **必須不變**：A 仍看到原兩則。
- **預期 Red**：訪客讀到「第一手」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B49aw 房外寫入權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST R/messages
- **意圖**：防止此無會籍角色寫入房內訊息
- **前置條件**：Fixture「已知訊息」；X 是未加入的訪客，只持有房碼和其自己的 Bearer。
- **輸入**：X POST S(64,"場外") 到真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；無房間或訊息；A 仍讀到原兩筆。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：403 但 A GET 多了「場外」。
- **需求依據**：FR-013、FR-016、US3-2

#### B49br 房外讀取權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／GET R/messages
- **意圖**：防止此無會籍角色讀取房內訊息
- **前置條件**：Fixture「已知訊息」；X 以暱稱小美另建房，持另一房的有效憑證。
- **輸入**：X GET 真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；該拒絕回應無任何該房訊息。
- **必須不變**：A 仍看到原兩則。
- **預期 Red**：訪客讀到「第一手」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B49bw 房外寫入權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST R/messages
- **意圖**：防止此無會籍角色寫入房內訊息
- **前置條件**：Fixture「已知訊息」；X 以暱稱小美另建房，持另一房的有效憑證。
- **輸入**：X POST S(64,"場外") 到真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；無房間或訊息；A 仍讀到原兩筆。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：403 但 A GET 多了「場外」。
- **需求依據**：FR-013、FR-016、US3-2

#### B49cr 房外讀取權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／GET R/messages
- **意圖**：防止此無會籍角色讀取房內訊息
- **前置條件**：Fixture「已知訊息」；B T0 以 O(80) 主動退出此局，取退出後的棋局及訊息前值。
- **輸入**：B GET 真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；該拒絕回應無任何該房訊息。
- **必須不變**：A 仍看到原兩則。
- **預期 Red**：訪客讀到「第一手」。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B49cw 房外寫入權限

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST R/messages
- **意圖**：防止此無會籍角色寫入房內訊息
- **前置條件**：Fixture「已知訊息」；B T0 以 O(80) 主動退出此局，取退出後的棋局及訊息前值。
- **輸入**：B POST S(64,"場外") 到真房 R/messages。
- **觀測通道**：HTTP 回應及 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN；無房間或訊息；A 仍讀到原兩筆。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：403 但 A GET 多了「場外」。
- **需求依據**：FR-013、FR-016、US3-2

#### B49s 房外同步也不揭露訊息

- **類型**：TDD Slice
- **介面／seam**：B3/B4／POST R/sync
- **意圖**：防止透過同步回應繞過聊天的會籍限制
- **前置條件**：Fixture「已知訊息」；X 只持有房碼與 X 原憑證。
- **輸入**：X 對真 R POST R/sync。
- **觀測通道**：HTTP 回應與 A 的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN 且整份回應無訊息。
- **必須不變**：原兩則、棋局與兩個原席。
- **預期 Red**：X 收到含「第一手」的快照。
- **需求依據**：FR-013、FR-016、SC-005、US3-2

#### B50 保存標記的原字串

- **類型**：TDD Slice
- **介面／seam**：B4/D4／POST 與 GET R/messages
- **意圖**：防止訊息經保存而失去原符號
- **前置條件**：Fixture「已知訊息」
- **輸入**：A 送 S(65,"<b>將軍</b>")，B GET。
- **觀測通道**：原收據及 B GET。
- **預期輸出**：回應含第 3 則 messageText 恰「<b>將軍</b>」。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：GET messageText 只剩「將軍」。
- **需求依據**：FR-012、FR-014、US3-3

#### B51a 房內訊息操作收據與次序

- **類型**：TDD Slice
- **介面／seam**：B4/D1/D4／POST 與 GET R/messages
- **意圖**：防止訊息操作的唯一性或順序錯誤
- **前置條件**：Fixture「已知訊息」
- **輸入**：A 送兩份 S(66,"再來")；分兩組，重疊發送及首回應遺失後重送。
- **觀測通道**：POST 收據、A/B 的 GET、savedGame(R)。
- **預期輸出**：均 200、同收據第 3 則，列表恰三則。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：列表多出第 4 則相同文字。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### B51b 房內訊息操作收據與次序

- **類型**：TDD Slice
- **介面／seam**：B4/D1/D4／POST 與 GET R/messages
- **意圖**：防止訊息操作的唯一性或順序錯誤
- **前置條件**：Fixture「已知訊息」
- **輸入**：A 送 S(66,"再來") 同時 B 送 S(67,"好")。
- **觀測通道**：POST 收據、A/B 的 GET、savedGame(R)。
- **預期輸出**：兩個 200、訊息各一則，序號分別對應 3、4 且兩頁同序；次序由提交結果決定。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：兩份收據占用相同 sequenceNumber。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### B51c 房內訊息操作收據與次序

- **類型**：TDD Slice
- **介面／seam**：B4/D1/D4／POST 與 GET R/messages
- **意圖**：防止訊息操作的唯一性或順序錯誤
- **前置條件**：Fixture「已知訊息」
- **輸入**：A 先以 S(66,"再來") 保存第 3 則，再 S(66,"晚點")。
- **觀測通道**：POST 收據、A/B 的 GET、savedGame(R)。
- **預期輸出**：409 OPERATION_CONFLICT；列表保持前三則原值。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：「晚點」覆蓋第 3 則或成為第 4 則。
- **需求依據**：FR-012、FR-015、FR-016、US3-1

#### B52 同庫重啟恢復訊息與棋局

- **類型**：TDD Slice
- **介面／seam**：B4/D4/D2／同庫 HTTP 重啟、GET R/messages、savedGame
- **意圖**：防止重啟後已提交聊天順序遺失
- **前置條件**：Fixture「已知訊息」；於 T0 由先手在欄 1 送 M(69,G,1,1)，停輪詢。
- **輸入**：關閉 HTTP 並同庫重啟；A 與 B 首先各 GET，X GET，最後各自原 Bearer sync。
- **觀測通道**：所有 GET、重啟後 savedGame 首讀及後續同步回應。
- **預期輸出**：A/B GET 原兩則順序、暱稱和文字皆等於重啟前；X 403 且零訊息。A/B 同局、原席、欄 1 一棋和原輪替。
- **必須不變**：同一局既有格、回合與手數；既有訊息保持原序。
- **預期 Red**：重啟後兩席 GET 各自排序不同或清單變空。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### B53a 發訊遇期限（A）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 時間對」的空棋局版本；最後在線 A=T0、B=T+26；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 A POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；隨後用有讀取資格的 B GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED，無成功訊息收據；若 GET 可讀則仍零則；首次 savedGame 顯示 timeout、勝方 B。
- **必須不變**：棋步、兩席、A=T0、B=T+26；發訊本身不續期。
- **預期 Red**：POST 回應拒絕後首讀卻仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B53b 發訊遇期限（B）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 時間對」的空棋局版本；最後在線 A=T0、B=T+26；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 B POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；隨後用有讀取資格的 B GET 訊息。
- **預期輸出**：200，新收據恰一筆「原文」由 B 發送且序號 1；首次 savedGame 顯示 timeout、勝方 B。
- **必須不變**：棋步、兩席、A=T0、B=T+26；發訊本身不續期。
- **預期 Red**：POST 回應成功後首讀卻仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B54a 發訊遇期限（A）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 時間對」的空棋局版本；最後在線 A=T0、B=T+20；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 A POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；隨後用有讀取資格的 B GET 訊息。
- **預期輸出**：403 RECONNECT_EXPIRED，無成功訊息收據；若 GET 可讀則仍零則；首次 savedGame 顯示 in_progress、無勝方；目前結果仍待續局。
- **必須不變**：棋步、兩席、A=T0、B=T+20；發訊本身不續期。
- **預期 Red**：A 被拒但 GET 多「原文」。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B54b 發訊遇期限（B）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 時間對」的空棋局版本；最後在線 A=T0、B=T+20；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 B POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；隨後用有讀取資格的 B GET 訊息。
- **預期輸出**：200，新收據恰一筆「原文」由 B 發送且序號 1；首次 savedGame 顯示 in_progress、無勝方；目前結果仍待續局。
- **必須不變**：棋步、兩席、A=T0、B=T+20；發訊本身不續期。
- **預期 Red**：B 發送成功卻被續時至 T+30，或未返回便成為逾時勝者。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B55a 發訊遇期限（A）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 空棋局」；最後在線 A=T0、B=T+0；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 A POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；到期席的 GET 若仍具讀取會員資格才取證；否則以拒絕及無收據為界。
- **預期輸出**：403 RECONNECT_EXPIRED，無成功訊息收據；若 GET 可讀則仍零則；首次 savedGame 顯示 void、勝方 null。
- **必須不變**：棋步、兩席、A=T0、B=T+0；發訊本身不續期。
- **預期 Red**：POST 回應拒絕後首讀卻仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B55b 發訊遇期限（B）

- **類型**：TDD Slice
- **介面／seam**：B4/D2/D3/D4／POST R/messages、唯讀 Store
- **意圖**：防止合法文字的發訊分支漏處理當下的期限結果
- **前置條件**：Fixture「HTTP 空棋局」；最後在線 A=T0、B=T+0；受測前兩席尚有原會員身分，savedGame 首讀為 in_progress，零既有訊息；停兩頁同步及其他客戶端請求。
- **輸入**：T+30 只由 B POST R/messages S(72,"原文")。
- **觀測通道**：HTTP POST 回應，依期限約定先讀 savedGame(R) 和 members(R)；到期席的 GET 若仍具讀取會員資格才取證；否則以拒絕及無收據為界。
- **預期輸出**：403 RECONNECT_EXPIRED，無成功訊息收據；若 GET 可讀則仍零則；首次 savedGame 顯示 void、勝方 null。
- **必須不變**：棋步、兩席、A=T0、B=T+0；發訊本身不續期。
- **預期 Red**：POST 回應拒絕後首讀卻仍是 in_progress。
- **需求依據**：FR-010、FR-012、FR-015、FR-016、US3-1、US2-4

#### B56a 暫離未逾時的聊天不續期

- **類型**：TDD Slice
- **介面／seam**：B4/D3／R/messages、members
- **意圖**：防止發送被當成重新在線
- **前置條件**：Fixture「已知訊息」；A 最後在線 T0；B 在 T+4.5 同步；之後無其他命令。
- **輸入**：T+5 A POST S(75,"等你")。
- **觀測通道**：HTTP 回應；members(R) 與 savedGame(R) 首讀。
- **預期輸出**：200 且有該則；A.lastSeenAt=T0。
- **必須不變**：B 時戳 T+4.5，棋盤、手數、原結果、既有兩則訊息。
- **預期 Red**：發訊成功後 A 的 lastSeenAt=T+5。
- **需求依據**：FR-010、FR-012、US3-1

#### B56b 暫離未逾時的聊天不續期

- **類型**：TDD Slice
- **介面／seam**：B4/D3／R/messages、members
- **意圖**：防止讀取被當成重新在線
- **前置條件**：Fixture「已知訊息」；A 最後在線 T0；B 在 T+4.5 同步；之後無其他命令。
- **輸入**：T+5 A GET R/messages。
- **觀測通道**：HTTP 回應；members(R) 與 savedGame(R) 首讀。
- **預期輸出**：200 且可讀原訊息；A.lastSeenAt=T0。
- **必須不變**：B 時戳 T+4.5，棋盤、手數、原結果、既有兩則訊息。
- **預期 Red**：GET 回原文但 A.lastSeenAt=T+5。
- **需求依據**：FR-010、FR-012、US3-1

#### J03 兩位玩家與一位訪客驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4/F3/B3/B4／聊天、原頁刷新與房外頁
- **意圖**：防止同房聊天重整後遺失或對訪客可見
- **前置條件**：Fixture「瀏覽器雙席對局」；先手欄 1 下 1 手；另開獨立 X 訪客頁，保有原房碼。環境「時間」保障原分頁未到期。
- **輸入**

  1. A 在聊天輸入「第一手」按「傳送」。
  2. B 在聊天輸入「收到」按「傳送」。
  3. A、B 分別原頁重整。
  4. X 以房外分頁及原房碼查看該房；用 X 原 Bearer 對真 R 執行 GET R/messages 及 POST S(76,"場外")。
- **觀測通道**：兩個原頁的聊天清單、原席、盤面與回合；X 可見的畫面，及其原憑證的房內聊天 HTTP 回應。
- **預期輸出**

  1. 兩頁見第 1 則、小明、「第一手」。
  2. 兩頁增第 2 則、小華、「收到」且排列一致。
  3. 兩頁保留相同的原席及訊息順序、暱稱、原文、棋盤與輪替。
  4. X 看不到房內訊息；受保護讀、寫均拒絕；原雙頁仍只有兩則。
- **必須不變**：兩原席、棋局、已確認欄 1 底棋、手數及回合。
- **預期 Red**：重整後 B 只得到第 2 則，或 X 看見第 1 則。
- **需求依據**：FR-011、FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### F48a 空白聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄
- **意圖**：防止純空白草稿被當成可傳送文字
- **前置條件**：Fixture「瀏覽器雙席對局」；A 已傳「第一手」。
- **輸入**：A 輸入兩個空格，按「傳送」。
- **觀測通道**：A 草稿、提示與兩頁的訊息清單。
- **預期輸出**：顯示「請輸入訊息」，草稿保留，清單仍 1 筆。
- **必須不變**：首則文字、暱稱和順序。
- **預期 Red**：畫面送出一則空訊息。
- **需求依據**：FR-013、US3-2

#### F48b 超長聊天提示

- **類型**：TDD Slice
- **介面／seam**：F4／聊天欄
- **意圖**：防止 101 碼位草稿被當成合法
- **前置條件**：Fixture「瀏覽器雙席對局」；A 已傳「第一手」。
- **輸入**：B 輸入 101 個「好」，按「傳送」。
- **觀測通道**：B 草稿、提示與兩頁的訊息清單。
- **預期輸出**：顯示「訊息最多 100 字」，草稿保留，清單仍 1 筆。
- **必須不變**：首則文字、暱稱和順序。
- **預期 Red**：畫面提交第 2 則過長訊息。
- **需求依據**：FR-013、US3-2

#### F50 標記原樣顯示成文字

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天室把文本解析為 HTML
- **前置條件**：Fixture「瀏覽器雙席對局」。
- **輸入**：A 輸入「<b>將軍</b>」並按「傳送」。
- **觀測通道**：B 的訊息清單公開渲染。
- **預期輸出**：B 看見完整字面「<b>將軍</b>」，文字節點保留兩標記且此則無 b 元素。
- **必須不變**：棋盤、回合。
- **預期 Red**：B 只看到粗體「將軍」。
- **需求依據**：FR-014、US3-3

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 同機無附加延遲，兩個前景頁面的對手在落子確認後 2 秒內看到該手與新回合 | Acceptance Journey 斷言 | J01 步驟 4 | 規格要求單次門檻，可直接判定；無百分位要求。 |

## 需求涵蓋

案例欄為規劃斷言。首讀、接線及隔離上的限制列於下節。

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | D01、D05、B01、B04a、B04b、B05、B09、J01、F04a、F06d |
| FR-002 | US1 | D05、B05、B06a、B06b、B07、B08a、B08b、B09、B14、B06c、B06d、F06b、F06c |
| FR-003 | US1 | D10a、D10b、B10a、B10b、B11a、B11b、B11c、J01 |
| FR-004 | US1 | B16a、B16b、J01、F17、F23a、F23b |
| FR-005 | US1、US2 | D16、B16a、B16b、B17a、B17b、B17c、B17d、B17e、B17f、B17g、B19、B20b、B20c、B20d、B20e、J01、F17、D27p、D35、D36、D37a、D37b、D38a、D38b、B27p、B35、B36、B37a、B37b、B38a、B38b |
| FR-006 | US1 | B20a、B20b、B20c、B20d、B20e、B22a、B22b、B22c、B22d、B22e、B22f、J01 |
| FR-007 | US1 | D13、B13、B14 |
| FR-008 | US1、US2 | B20c、B20d、B20e、D39a、D39b、D40a、D40b、D42、D44a、D44b、B39a、B39b、B40a、B40b、B42、B44a、B44b、F39 |
| FR-009 | US2 | D27s、D27p、D35、D36、D37a、D37b、D38a、D38b、D45a、D45b、D45c、D45d、D45e、B27s、B27p、B35、B36、B37a、B37b、B38a、B38b、B45b、J02 |
| FR-010 | US2、US3 | D27s、D27p、D28a、D28b、D31a、D31b、D32、D33、D34a、D34b、D34c、D35、D36、D37a、D37b、D38a、D38b、D39a、D39b、D40a、D40b、D41、D42、D43a、D43b、D45a、D45b、D45c、D45d、D45e、B27s、B27p、B28a、B28b、B29b、B31a、B31b、B32、B33、B34a、B34b、B34c、B35、B36、B37a、B37b、B38a、B38b、B39a、B39b、B40a、B40b、B41、B42、B43a、B43b、B45a、J02、B53a、B53b、B54a、B54b、B55a、B55b、B56a、B56b |
| FR-011 | US1～US3 | B06a、B06b、B06c、B06d、D28a、D28b、B28a、B28b、B29a、B29b、B30、J02、B52、J03 |
| FR-012 | US3 | B47a、B47b、B47c、B47d、B47e、B50、B51a、B51b、B51c、B52、B53a、B53b、B54a、B54b、B55a、B55b、B56a、B56b、J03 |
| FR-013 | US3 | B48a、B48b、B48c、B49ar、B49aw、B49br、B49bw、B49cr、B49cw、B49s、B52、J03、F48a、F48b |
| FR-014 | US3 | B50、F50 |
| FR-015 | US1～US3 | D01、D05、D10b、D16、B10b、B20a、D31a、D31b、D32、D33、D34a、D34b、D34c、D35、D36、D37a、D37b、D38a、D38b、D39a、D39b、D40a、D40b、D41、D42、D43a、D43b、D45a、D45b、D45c、D45d、D45e、B29a、B29b、B31a、B31b、B32、B33、B34a、B34b、B34c、B35、B36、B37a、B37b、B38a、B38b、B39a、B39b、B40a、B40b、B41、B42、B43a、B43b、B45a、J02、B47a、B47b、B51a、B51b、B51c、B52、B53a、B53b、B54a、B54b、B55a、B55b、J03 |
| FR-016 | US1～US3 | B02、B03a、B03b、B03c、B04a、B04b、B07、B08a、B08b、B11a、B11b、B11c、B12、B15a、B15b、B17a、B17b、B17c、B17d、B17e、B17f、B17g、B18、B19、B20c、B20d、B20e、D44a、D44b、B30、B44a、B44b、B49ar、B49aw、B49br、B49bw、B49cr、B49cw、B49s、B51a、B51b、B51c、B53a、B53b、B54a、B54b、B55a、B55b |
| FR-017 | US1 | F25a、F25b |
| FR-018 | US1 | F26 |
| NFR-001 | US1 | J01 |
| SC-001 | US1 | J01 |
| SC-002 | US1 | J01 |
| SC-003 | US1 | B18 |
| SC-004 | US2、US3 | B29a、J02、B52、J03 |
| SC-005 | US3 | B49ar、B49br、B49cr、B49s、B52、J03 |

| 驗收情境 | 對應案例 |
| --- | --- |
| US1-1 | D01、D05、B01、B05、J01 |
| US1-2 | B06a、B06b、B07、B06c、B06d、F06b、F06c |
| US1-3 | D10a、D10b、B10a、B10b、B11a、B11b、B11c、J01 |
| US1-4 | D16、B16a、B16b、J01、F23a、F23b |
| US1-5 | B17a、B17b、B17c、B17d、B17e、B17f、B17g、B20b、F17 |
| US1-6 | B20a、B22a、B22b、B22c、B22d、B22e、B22f、J01 |
| US1-7 | D13、B13、B14 |
| US1-8 | F25a、F25b、F26 |
| US2-1 | D39a、D39b、D42、D44a、B39a、B39b、B42、B44a、F39 |
| US2-2 | D27s、D27p、D35、D36、D37a、D37b、D38a、D38b、B27s、B27p、B35、B36、B37a、B37b、B38a、B38b、B45b、J02 |
| US2-3 | D28a、D28b、B28a、B28b、B29a、B29b、B30、J02 |
| US2-4 | D31a、D31b、D32、D33、D34a、D34b、D34c、D35、D36、D37a、D37b、D38a、D38b、D40a、D40b、D41、D42、D43a、D43b、D45a、D45b、D45c、D45d、D45e、B29b、B31a、B31b、B32、B33、B34a、B34b、B34c、B35、B36、B37a、B37b、B38a、B38b、B40a、B40b、B41、B42、B43a、B43b、B45a、J02、B53a、B53b、B54a、B54b、B55a、B55b |
| US3-1 | B47a、B47b、B47c、B47d、B47e、B51a、B51b、B51c、B52、B53a、B53b、B54a、B54b、B55a、B55b、B56a、B56b、J03 |
| US3-2 | B48a、B48b、B48c、B49ar、B49aw、B49br、B49bw、B49cr、B49cw、B49s、B52、J03、F48a、F48b |
| US3-3 | B50、F50 |

- FR-016、SC-003 的精確重送、競爭、收據與原子提交由後端真庫保護。瀏覽器保護公開操作路徑與回應呈現，因此不以雙擊畫面推斷交易個數。
- FR-007 的首讀與等候清準備由資料庫及 HTTP 驗證。畫面旅程選用已開局後的續局及認輸，等候釋位交易由 D13、B13–15 驗證。
- FR-017、FR-018 的模式入口、視覺與人機按鈕由瀏覽器判定。HTTP 沒有這些畫面的可觀察結果。
- NFR-001、SC-001、SC-002 的公開成功行為由雙頁瀏覽器判定。後端回應本身無法量到對手畫面或驗證兩頁的共同結果。

## 風險與未涵蓋

1. **HTTP 時間及裁定歸因**。B27–44、B53–56 要先確認 online context 實際採測試時鐘。online 排程可能在受測 POST 回應之前或首讀之前保存結果。若要判定特定 HTTP 命令的提交時點，需已驗證的排程隔離，或獨立觀察同一時鐘下的提交與寫入者。只有時鐘控制、兩事件同時送出或最後看到正確裁定，不足以辨認寫入者。Store 直接案例以未啟動應用的資料庫環境驗證同命令的保存與不變條件，HTTP 保留實際 Bearer、狀態碼、回應與接線。參考 [研究 §3–4](project/specs/001-connect-four-online/research.md) 與 [排程宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)。
2. **發訊有獨立的期限副作用**。B53、B55 保存裁定的歸因缺口與 B54 的等待狀態首讀仍開放。聊天只有已確認的 HTTP POST 合約。GET 不會裁定，sync、moves、leave、排程可能另存裁定，各自不能替代發訊。C55 雙方到期時缺保證可用的房內訊息唯讀原席，若 GET 拒絕，就只能驗 POST 拒絕、無成功收據及棋局首次保存結果。需真庫公開唯讀訊息入口才能獨立排除「回 403 仍寫訊息」。B56 可用 members 檢驗原席時戳。
3. **定時評估**。D45b/d/e 可驗 Store 持久終局；D45a/c 只驗無錯誤終局與沒續時，B45b 驗規則出現 paused。保存的房間暫停狀態需要唯讀 room-status 或可關聯的提交事件。B45a 需證實排程啟用且沒有客戶端寫入才支持接線。C46 交易中寫入錯誤與重試暫不出可執行案例，缺可在已開始交易後且提交前注入指定錯誤的能力。若獲得該能力，首讀要確認失敗後沒半套終局、原在線時間未變，只再評估一次便保存原時點決定的結果。依 [plan B3](project/specs/001-connect-four-online/plan.md#系統介面盤點)。
4. **釋位後的在線紀錄**。members 只回有效席，D39–44/B39–44 的成功離席能證明成員離開、原局裁定保存，以及另一席時戳。成功離席成員自己的最後在線時間需有獨立唯讀成員歷史或提交證據才能證明未更新。未釋位的拒絕路徑仍可直接比對。
5. **早期控制與源碼限制**。研究及參考提供型別、時鐘、先手、連線、讀取及排程摘錄。仍需在實作確認真正的授權、交易接線、兩種抽籤、跨重啟時鐘注入和前端回應交付。B04 未有列出匿名孤立房間的公開查詢，因此拒絕回應的副作用不宣稱已觀測。相同建房收據若隱藏孤立副本，也需公開查詢或提交證據才可辨認。HTTP 未定的精細錯誤排序或提示以契約容許結果及 UI 已定文字判定。參考前端未提供人機選欄細節，F25b 保護輪替與按鈕限制。
6. **操作競態**。先後版用前一步回應及保存作界線；重疊版以允許結果集合和前後收據及保存值判定。測試環境尚無交易內停點，覆蓋請求重疊及明確先後，實際鎖交錯不作覆蓋主張。
