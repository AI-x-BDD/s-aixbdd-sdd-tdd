# 測試計畫草稿｜四子棋線上雙人對戰

## 測試範疇

沿用 [已選情境](selected.md) 的 77 個來源，保留 C74、C75 的未涵蓋去向。行為依 [規格](project/specs/001-connect-four-online/spec.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 與 [UI 規劃](project/specs/001-connect-four-online/ui/plan.md)。入口與環境依 [分析計畫](project/specs/001-connect-four-online/plan.md)、[研究](project/specs/001-connect-four-online/research.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md) 及 `project/reference` 的宣告和摘錄。

**不納入**　對戰技能、公開配對、會員、排行、線上再戰、單方重開、跨裝置接管、歷史清單依規格排除。C74、C75 的中斷與重試缺口列於文末。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 驗證房間、席位、落子與同步，建立可確認的棋局 |
| 2 | US2 離線後在期限內續局 | US1 | 沿用已確認棋局、身分及回合，驗證時鐘、恢復與裁定 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 沿用房與棋局、原席恢復及到期時間，驗證聊天與共同恢復 |

各故事依資料庫 TDD Slice、後端 TDD Slice、Acceptance Journey、前端 TDD Slice、NFR 驗證排列。保留候選編號作來源索引，案例編號按開發次序排列。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3 O1/O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3 O2、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3 O3、§4–5 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI rooms、join、ready | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI moves、GameSnapshot | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI sync、leave、總則 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI POST/GET messages | US1、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 瀏覽器 | F1–F4 | Playwright Chromium，原生畫面及雙頁整合 | `npm --prefix connect-four/frontend run test:e2e` |
| 後端 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4 | `mvn -f connect-four/backend/pom.xml verify` |

F2 若有具名的公開狀態入口，可由同一前端測試組以 `npm --prefix connect-four/frontend test` 補強。C26/C77 的指定入口為瀏覽器。

## Seams

| 公開操作 | 介面 | 可辨識錯誤 | 驗證限制及最早可用 |
| --- | --- | --- | --- |
| 模式選單、建立房間、加入房間、準備 | F1 | 入口、拒絕提示、座位、準備呈現 | 資料庫交易由後端驗證。接上相應模式及 B1 後使用。UI §3–5 |
| 欄按鈕、盤面、輪替和結果 | F2 | 棋盤和操作權、舊版回退、端到端時間 | 無法歸因至個別交易。F2 接 B2/B3 後使用。UI §2–5 |
| 離開房間、原分頁重整、盤面狀態 | F3 | 原座位、等待、認輸及逾時呈現 | 精確邊界及保存由後端驗證。F3 接 B3 後使用。UI §3–5 |
| 聊天輸入、傳送、訊息清單 | F4 | 提示、順序、文字渲染及隔離 | 無法辨別提交者。F4 接 B4 後使用。UI §3–5 |
| POST rooms / join / ready；Service.create / join / ready；Store.registerRoom / joinRoom / ready | B1、D1、D2 | HTTP 驗認證、狀態碼、收據，Store 驗准入交易、唯一席及唯一局 | Service 具 authorization 宣告，接線未證實。HTTP 合約、Service、Store 各自在實作及遷移就緒後使用 |
| POST moves；Service.play；Store.play | B2、D2、D3 | HTTP 驗原憑證與錯誤；Store 以相同角色及手數直接驗可歸因的落子及裁定交易 | Store 缺 HTTP 認證接線與序列化觀測。各自在實作及遷移就緒後使用 |
| POST sync / leave；Service.sync / leave；Store.sync / leave / assessRooms | B3、D1–D3 | 期限、原席資格、離房及可歸因裁定 | assessRooms 只做評估，不能替原玩家同步或離開。各自在實作及遷移就緒後使用 |
| Store.createRoom / addMember / createGame / addMove；Store.members / moves / savedGame | D1–D3 | 低階讀寫約束、已提交結果、手數、有效成員及最後在線時間 | 低階寫入不等於帶權限及收據的命令。先有遷移與公開寫入，讀取已有 SELECT 摘錄 |
| POST/GET messages | B4、D4 | 原身分、訊息及原收據、次序與重啟恢復 | GET 受會籍限制。無具名公開聊天 Store 寫入可替代 POST。B4 和資料保存實作後使用 |
| OnlineRoom.play / resign / evaluate / checkIn / snapshot；away / expired / finish | B2、B3 的領域候選 | 棋步、結果及門檻計算 | 領域輸入沒有原憑證、收據及提交，故維持上述公開整合及交易路徑。研究 §3 |

### 時序與首次觀測

- C40–C55、C59 分別按各列的發起席、雙席時間及目標命令執行。前提建立完成後停送其他命令、兩頁自動同步和重試。HTTP `online` context 可能每秒評估，尚無已證實的停用或寫入者識別。這些 HTTP 案只以回應、當前可見結果及首讀取得的終態驗整合，不把終態歸因給 HTTP 命令。
- C40/C47/C51/C52/C59 的直接 `sync` 保留同一原席及期限。C41/C42/C48/C53 的直接 `play` 保留原憑證雜湊及合法輪次。C43/C44/C49/C54 的直接 `leave` 保留原席及資格。三種 Store 路徑全程不啟 HTTP context，唯讀確認前提尚未裁定，命令完成或拒絕後立即以 `savedGame(R)`、`moves(G)`、`members(R)` 取首讀。C56/C57 單獨呼叫 `assessRooms`。控制及候選依研究 §3–4、Store 宣告、SELECT 摘錄與排程參考。
- `members` 只列有效席位。席位離開後僅從仍可讀的成員斷言在線時間。先行 POST sync 會續期並可觸發裁定，定時評估也可以寫入裁定，兩者都不充當唯讀觀測。C45/C46/C50/C55 在首讀棋局及成員後才查聊天。C55 缺可確認有權的 GET 讀者與直接讀取方法時，保留 HTTP 拒絕、裁定和在線時間的證據。
- C60/C61 以首個命令提交並收到回應作第二個命令的交付條件。C05/C08/C18/C19/C70/C73 同時交付，依成功數與已提交效果判定，勝方以確認回應識別。

## 測試資料與環境

### 環境

- **資料庫**　各案例及各獨立資料列使用空的隔離 MySQL 8.4 `connect_four_test` 與專案遷移。重啟案保留同案的容器、資料及時間，結束後關閉容器。直接 Store 案需要能獨立準備遷移的資料庫，從建立前提到首讀只連該資料庫。研究 §3–4。
- **時間**　`T0 = 2026-12-13T00:00:00Z`，`T+n` 是相對秒數。DBML D3 保留 UTC 微秒。以原席最後一次確認時間計算，滿 5 秒暫離，滿 30 秒到期。HTTP 使用已宣告的受控業務時鐘，直接 Store 使用指定 Instant 或固定 UTC Clock。兩路各自建立時間前提。除量測案外不靠真實等待判斷時間門檻。
- **身分及請求**　A 小明，B 小華，C 小美，分別使用獨立分頁生成的 Bearer。R、房碼、G、座位 ID 取自成功回應或 Store 返回。每項新操作的 `operationId` 用不同的測試 UUID（例如 `00000000-0000-4000-8000-000000000001` 起依序分配），重送沿用相同 Bearer、ID、路徑和 body。Store 使用同一原角色的 tokenHash、固定且與同一操作輸入一致的 requestHash；衝突列對變更的輸入使用不同摘要。HTTP body 的具體值由下列簡記展開。
- **先手**　後端以可控先手選指定席。瀏覽器依開局回應識別先手，用席位結果比對雙頁。C41/C42 等期限案維持指定操作者為當前玩家，透過先手及已確認步數建立前提。
- **瀏覽器**　每位玩家用獨立前景 Chromium 情境，原分頁重整保留該席身分。本機瀏覽器隔離服務依研究 §2 使用 5194/8194，HTTP 測試環境參考則可使用動態埠。C27 無附加網路延遲。C77 必須能延遲交付已收到的同步回應，並按指定次序交付其餘回應。

### Fixtures

| Fixture | 內容 | 公開建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 小明等候房 | A 一席、未準備 | A 建房，暱稱「小明」，取回 R、房碼與 A 席 | US1 TP-002 後 |
| 小明小華雙席 | A、B 均未準備 | 由「小明等候房」以 B、該房碼、「小華」加入 | US1 TP-003 後 |
| 雙席空盤 | 首手可控的一局七欄六列 | 由「小明小華雙席」兩席各送準備；Store 案用公開建房、加席、建局 | US1 TP-009 後；Store 低階建置自 TP-001 後 |
| 已確認一手 | 先手下欄 1，輪另一席 | 由「雙席空盤」以當前 G 送第 1 手欄 1；Store 案以 TP-001 的公開建置及棋步寫入建立 | US1 TP-011 後；Store 低階建置自 TP-001 後 |
| 六手待勝 | 先手下一手欄 1 即勝 | 由「雙席空盤」按欄序 1、2、1、2、1、2 交替落子 | US1 TP-011 後 |
| 七手直連四 | 先手直連四且已終局 | 由「六手待勝」再送第 7 手欄 1 | US1 TP-011 可建立；終局驗證自 TP-017、TP-027 |
| 控時一手 | 「已確認一手」，A、B 最後在線時間可分別固定 | 在 T0 讓雙席最後確認並建立該盤。需要 B 較晚時，只由 B 在列明時刻以原憑證同步一次，A 停止同步。用 members 首讀時間。Store 案先用公開建置並用已驗 sync 路徑建立 B 時間 | US2 TP-034 起由同案驗證 Store sync，HTTP 自 TP-011 的同步觀測可設置 |
| 兩則已確認訊息 | A、B 在「已確認一手」的房依序送「先手」、「輪你」 | B4 POST 兩則，GET 讀出序號 1、2，保存兩個收據 | US3 TP-072 後；並發保存自 TP-077 後 |

## 測試案例

**比對方式**

- 「等於／維持」比較輸入前記錄的可見值，盤面逐格、紀錄逐欄、清單逐筆比對。「恰一／僅」同時比較集合大小及成員。「空」依欄位指 `null`、空集合或無有效記錄。「無洩露」檢查整份回應與畫面沒有受保護資料。拒絕案若同時觸發到期，只把盤面、棋步與未被允許更新的在線時間列為不變，裁定另斷言。
- 「同收據」逐欄比較 `receipt` 與原 HTTP 狀態。房間快照依當前版本另驗。「不回退」比對交付前已確認的盤面、手數、回合與欄位操作權。強制鎖盤查各欄皆不可操作。終局還檢查結果與勝方，HTTP 棋局的 `currentMemberId`、`turnNumber` 為空。
- 「落子」的第 n 手是 `turnNumber=n`，`moveCount` 是已確認手數。列 1 為底列。依棋步及重力逐格得出棋色，結果使用 OpenAPI 的枚舉。「遞增」按伺服器確認順序比較序號，初始為 1，兩筆時為 1、2。原文比較完整 Unicode 字串。
- HTTP 簡記使用 `/api/online/rooms` 前綴。`建房(暱稱)` 為 POST 根路徑，body 為 `{operationId,nickname}`。`加入(房碼,暱稱)` 為 POST `/join`，body 為 `{operationId,code,nickname}`。`準備／離開` 為 POST `/R/ready`、`/R/leave`，body 為 `{operationId}`。`落子(G,n,c)` 為 POST `/R/moves`，body 為 `{operationId,gameId:G,turnNumber:n,columnNumber:c}`。`同步` 為 POST `/R/sync`，無 body。`送訊(o,文字)` 為 POST `/R/messages`，body 為 `{operationId:o,messageText:文字}`。`讀訊` 為 GET 同路徑。
- Store 命令用宣告中的完整參數。play 依序用 R、原席 tokenHash、該案 operationId/requestHash、G、手數、欄、列內 Instant。leave 用 R、原席 tokenHash、該案 operationId/requestHash、列內固定 Clock。sync 用 R、原席 tokenHash、列內固定 Clock。標示「首讀」即命令結果或拒絕後、其他寫入前取得的獨立 SELECT 結果。HTTP 的錯誤代碼依各操作合約，未指定的回應細節只判斷可觀察的接受或拒絕。

### US1 與朋友從建房玩到終局

本節使用房間准入、等候、棋步及瀏覽器 seams。等候及空盤資料從本節公開入口建立。

#### TP-001 低階公開存取與唯一資料

- **類型**　TDD Slice
- **選案來源**　C76
- **介面／seam**　D1/D2 Store.createRoom、addMember、createGame、addMove
- **意圖**　防止公開存取重讀到重複席位、棋局或棋步
- **前置條件**　環境「資料庫／時間」，預先產生 R、G、A/B/C 的 UUID 和各自 tokenHash，房碼 K7M4PX
- **輸入**　在 T0 建 A「小明」的房，addMember 加 B「小華」至黃席，createGame 建 G 由 A 先手，addMove(G,1,1)。以獨立資料列嘗試加 C「小美」至已占的黃席、為 R 建第二個 G、以 addMove(G,1,2) 重用手數
- **觀測通道**　Store 回傳及首讀 members、savedGame、moves
- **預期輸出**　讀回 A/B 兩席、唯一 G（A 先手）及唯一棋步 (1,1)。各重複寫入不生效
- **必須不變**　各重複寫入前已保存的席位、G、首手欄位維持原值
- **預期 Red**　第 1 手讀回第 2 欄，覆蓋原棋步
- **需求依據**　FR-002、FR-003、FR-005、FR-015；DBML D1/D2

#### TP-002 建房重送取回原收據

- **類型**　TDD Slice
- **選案來源**　C01
- **介面／seam**　B1/D1 POST rooms、Store.registerRoom
- **意圖**　防止重送建出第二間房
- **前置條件**　環境「資料庫／身分及請求」，A 無房
- **輸入**　A 用「小明」建房後立即同請求重送。直接 Store 另以 R、K7M4PX、A 的識別與雜湊、「小明」、同操作鍵及 T0 註冊與重送
- **觀測通道**　兩次命令回應；members(R)
- **預期輸出**　HTTP 兩次 201，房碼非空、同 R，A 取得第一席、原 receipt 一致，Store 返回同一房同一席
- **必須不變**　首次已確認的 R、房碼、A 席與準備狀態維持
- **預期 Red**　第二次回 201 但 R 不同
- **需求依據**　FR-001、FR-016；OpenAPI createRoom

#### TP-003 加入重送取回原席

- **類型**　TDD Slice
- **選案來源**　C02
- **介面／seam**　B1/D1 POST join、Store.joinRoom
- **意圖**　防止同一加入操作重送另配席
- **前置條件**　Fixture「小明等候房」
- **輸入**　B 加入已知房碼、暱稱「小華」後同請求重送。直接 Store 另以房碼、B UUID、「小華」、B tokenHash、同操作鍵、T0 呼叫兩次
- **觀測通道**　命令回應；members(R)
- **預期輸出**　兩次 201，B 所得席位與收據相同，B 席與 A 相異，房間為 R
- **必須不變**　原 A 的有效席、原 B 的成功收據維持
- **預期 Red**　重送返回另一個 memberId 或原 B 變成兩筆
- **需求依據**　FR-001、FR-002、FR-016、US1-1；OpenAPI joinRoom

#### TP-004 房滿拒絕第三席

- **類型**　TDD Slice
- **選案來源**　C03
- **介面／seam**　B1/D1 POST join；F1 加入表單
- **意圖**　防止等候房滿時仍分配第三席
- **前置條件**　Fixture「小明小華雙席」；C 有正確房碼
- **輸入**　C 用「小美」送加入，瀏覽器列用「暱稱」「房碼」並按「加入房間」
- **觀測通道**　HTTP 回應、members(R)、表單提示
- **預期輸出**　409 ROOM_FULL；表單顯示「房間已滿」且留在加入路徑
- **必須不變**　A/B 兩席及準備狀態維持
- **預期 Red**　201 或有效成員出現 C
- **需求依據**　FR-002、US1-2；OpenAPI joinRoom；UI §4–5

#### TP-005 不存在及關閉房的房碼均不可加入

- **類型**　TDD Slice
- **選案來源**　C04、C10
- **介面／seam**　B1/B3/D1 POST join、leave、Store.leave；F1 加入表單
- **意圖**　防止無效房碼配出席位
- **前置條件**　環境「資料庫」以未分配 K7M4PX；另一列用「小明等候房」由 A 離開並保留舊碼
- **輸入**　C 用「小美」分別加入兩列的房碼；瀏覽器填同值按「加入房間」
- **觀測通道**　HTTP 回應；舊 R 的 members；表單提示
- **預期輸出**　兩列 404 ROOM_NOT_FOUND，表單顯示「找不到房間，或房碼已失效」；離開列無有效席
- **必須不變**　舊 R 已釋出的席位仍無人，空庫列無既有房席可比
- **預期 Red**　關房列回 201 並出現 C 的有效席
- **需求依據**　FR-002、FR-007、US1-2、US1-7；OpenAPI join/leave；UI §5

#### TP-006 競爭最後一席

- **類型**　TDD Slice
- **選案來源**　C05
- **介面／seam**　B1/D1 POST join、Store.joinRoom
- **意圖**　防止兩筆重疊交易取得同一空席
- **前置條件**　Fixture「小明等候房」
- **輸入**　B、C 用各自憑證及不同 ID 同時送同房碼、「小華」「小美」
- **觀測通道**　兩回應與 members(R) 首讀
- **預期輸出**　恰一 201，另一筆 409 ROOM_FULL；有效成員恰 A 和取得 201 者
- **必須不變**　A 的席位仍有效
- **預期 Red**　兩筆均為 201 或讀回第三席
- **需求依據**　FR-002、FR-016；OpenAPI joinRoom；DBML D1

#### TP-007 已用操作識別的衝突

- **類型**　TDD Slice
- **選案來源**　C06
- **介面／seam**　B1/D1 POST join、ready；Store.joinRoom、ready
- **意圖**　防止變更操作內容仍套用既有操作 ID
- **前置條件**　兩個獨立「小明等候房」；B 已用 ID o 加入第一房成為「小華」，兩房尚無人準備
- **輸入**　B 分別以 o 改暱稱成「小美」、改目標成第二房碼、改為第一房準備，各列獨立
- **觀測通道**　回應、兩房 members 與 savedGame
- **預期輸出**　各 409 OPERATION_CONFLICT
- **必須不變**　第一房成員、暱稱及準備不變，第二房仍一席、兩房均無 G
- **預期 Red**　改目標後成功在第二房取得席位
- **需求依據**　FR-016；OpenAPI 總則及 join/ready；DBML D1

#### TP-008 單席準備仍等候

- **類型**　TDD Slice
- **選案來源**　C07
- **介面／seam**　B1/D1/D2 POST ready、Store.ready
- **意圖**　防止單席準備便開局
- **前置條件**　Fixture「小明小華雙席」
- **輸入**　A 準備一次再以同 ID 重送
- **觀測通道**　命令回應、members(R)、savedGame(R)
- **預期輸出**　200，僅 A 的 ready 為 true、同收據，室內仍 waiting，game=null
- **必須不變**　B 未準備、兩席身分及無棋局狀態維持
- **預期 Red**　只有 A 準備時已回傳 G
- **需求依據**　FR-003、FR-016；OpenAPI markReady

#### TP-009 雙席同時準備只開一局

- **類型**　TDD Slice
- **選案來源**　C08
- **介面／seam**　B1/D1/D2 POST ready、Store.ready
- **意圖**　防止雙席交錯準備建立多局
- **前置條件**　Fixture「小明小華雙席」；後端先手設定 A
- **輸入**　A、B 同時以各自新 ID 準備，確定雙方回應後重送完成開局的那筆操作
- **觀測通道**　命令回應、members(R)、savedGame(R)、moves(G)；雙方同步回應於首讀之後觀察
- **預期輸出**　兩席皆已準備，唯一 G、A 先手、42 格皆空，兩席看同一 G；重送原收據
- **必須不變**　開局後 G、先手及零棋步維持
- **預期 Red**　重送得到不同 G 或先手
- **需求依據**　FR-003、FR-016、US1-3；OpenAPI markReady；DBML D2

#### TP-010 等候離房清除準備並釋位

- **類型**　TDD Slice
- **選案來源**　C09
- **介面／seam**　B3/B1/D1 POST leave、join；Store.leave
- **意圖**　防止等候房離開後遺留準備或有效席
- **前置條件**　Fixture「小明小華雙席」，A 已準備，B 尚未準備；分別以 A、B 為離開者
- **輸入**　由指定席送離開並重送，確認結果後 C 用「小美」加入同碼
- **觀測通道**　原及重送回應、每步後的 members 和 savedGame
- **預期輸出**　離開與重送 200、同 receipt、room=null；先只剩另一席且 ready=false，再由 C 補入唯一空席，二人仍未開局
- **必須不變**　留下者的原席身份與房碼維持
- **預期 Red**　B 離開後 A 仍 ready=true，C 加入時繼承已準備狀態
- **需求依據**　FR-007、FR-016、US1-7；OpenAPI leave/join

#### TP-011 落子按重力並輪替

- **類型**　TDD Slice
- **選案來源**　C12
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止同欄棋子落點或輪替錯誤
- **前置條件**　Fixture「雙席空盤」，A 先手，兩席在線
- **輸入**　A 落子(G,1,1)，B 落子(G,2,1)
- **觀測通道**　每次回應的 room.game、receipt.move、moves(G) 及雙席同步所見棋盤
- **預期輸出**　兩次 200，落點依序 (列1,欄1)、(列2,欄1)，手數 1、2，下一席依序 B、A，已保存棋步欄序 [1,1]
- **必須不變**　其他 40 格維持空、G 與先手維持
- **預期 Red**　第二手棋子覆蓋底列或下一席仍為 B
- **需求依據**　FR-004、FR-005、US1-4；OpenAPI playMove/Move

#### TP-012 非當前玩家遭拒

- **類型**　TDD Slice
- **選案來源**　C13
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止非當前席落子
- **前置條件**　Fixture「雙席空盤」，A 先手
- **輸入**　B 落子(G,1,1)
- **觀測通道**　回應；savedGame、moves 首讀
- **預期輸出**　409 WRONG_TURN
- **必須不變**　G 原空盤、零手、in_progress 且無勝方
- **預期 Red**　回 200 並保存 B 提交的第一手
- **需求依據**　FR-005、US1-5；OpenAPI playMove

#### TP-013 舊手數遭拒

- **類型**　TDD Slice
- **選案來源**　C14
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止舊手數覆蓋已確認棋步
- **前置條件**　Fixture「雙席空盤」，依 C12 確認欄 1 兩手，輪 A
- **輸入**　A 落子(G,1,2)
- **觀測通道**　回應；savedGame、moves 首讀
- **預期輸出**　409 STALE_TURN
- **必須不變**　原兩手欄序 [1,1]、盤、結果不變
- **預期 Red**　首手欄由 1 改成 2
- **需求依據**　FR-005、US1-5；OpenAPI playMove

#### TP-014 錯誤棋局遭拒

- **類型**　TDD Slice
- **選案來源**　C14
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止異房棋局識別被當作本局
- **前置條件**　兩個「雙席空盤」；R 先確認欄 1 兩手，另房的 G2 由開局回應取得
- **輸入**　R 當前玩家於 R 落子(G2,3,2)
- **觀測通道**　回應；兩局 savedGame、moves 首讀
- **預期輸出**　409 STALE_TURN
- **必須不變**　R 的兩手及另房的空盤、兩局結果不變
- **預期 Red**　R 新增第 3 手，或 G2 被寫入
- **需求依據**　FR-005、US1-5；OpenAPI playMove

#### TP-015 滿欄拒絕第七顆

- **類型**　TDD Slice
- **選案來源**　C15
- **介面／seam**　B2/D2 POST moves、Store.play；F2 滿欄
- **意圖**　防止已滿欄位仍保存棋子
- **前置條件**　Fixture「雙席空盤」，交替於第 3 欄下滿六手，仍未終局
- **輸入**　當前席落子(G,7,3)；畫面觀察第 3 欄
- **觀測通道**　回應；savedGame、moves 首讀；欄控制
- **預期輸出**　409 COLUMN_FULL；第 3 欄不可選
- **必須不變**　六手、盤面與結果維持，其他欄仍空
- **預期 Red**　回 200 或保存第 7 手至欄 3
- **需求依據**　FR-005、US1-5；OpenAPI playMove；UI §5

#### TP-016 欄位界線

- **類型**　TDD Slice
- **選案來源**　C16
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止欄位範圍判定偏一
- **前置條件**　Fixture「雙席空盤」，每個欄值使用獨立房
- **輸入**　先手落子(G,1,c)，c 逐列為 0、1、7、8
- **觀測通道**　回應；savedGame、moves 首讀
- **預期輸出**　0、8 各 400 INVALID_COLUMN；1、7 各 200 且在所選欄的底列保存第一手
- **必須不變**　拒絕列維持空盤、零手和原結果；合法列其餘 41 格維持空
- **預期 Red**　第 7 欄被拒，或第 8 欄成功
- **需求依據**　FR-005、US1-5；OpenAPI playMove/PlayMove

#### TP-017 終局拒絕新落子

- **類型**　TDD Slice
- **選案來源**　C17
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止終局後仍保存棋步
- **前置條件**　由「六手待勝」確認第 7 手欄 1，雙席仍在線
- **輸入**　另一席用新操作 ID 送落子(G,8,2)
- **觀測通道**　回應；savedGame、moves 首讀
- **預期輸出**　409 GAME_FINISHED
- **必須不變**　保存七手、原連四結果、原勝方及 G
- **預期 Red**　出現第 8 手或結果變回 in_progress
- **需求依據**　FR-005、FR-006、US1-5；OpenAPI playMove

#### TP-018 同一手同時重送只換手一次

- **類型**　TDD Slice
- **選案來源**　C18
- **介面／seam**　B2/D1/D2 POST moves、Store.play
- **意圖**　防止重複提交同一手多加棋或多換手
- **前置條件**　Fixture「雙席空盤」，A 先手
- **輸入**　A 以同 ID 同時送兩筆落子(G,1,1)
- **觀測通道**　兩次回應、savedGame、moves 首讀
- **預期輸出**　均 200，receipt 同一棋步，棋步清單恰 [(1,1)]；moveCount=1，下一席 B
- **必須不變**　棋局、先手及其他 41 格維持
- **預期 Red**　多一筆、改成 A 行棋，或兩收據的棋步不同
- **需求依據**　FR-016、SC-003；OpenAPI playMove；DBML D1/D2

#### TP-019 遺失落子回應後取回原棋步

- **類型**　TDD Slice
- **選案來源**　C72
- **介面／seam**　B2/D1/D2 POST moves、Store.play
- **意圖**　防止重播回傳較新棋步替代原收據
- **前置條件**　Fixture「雙席空盤」，A 送第 1 手欄 1 已提交，服務回應保留為比較證據而 A 未收到；B 再確認第 2 手欄 2
- **輸入**　A 用原 ID 重送落子(G,1,1)
- **觀測通道**　原服務回應、重送 response、savedGame、moves 首讀
- **預期輸出**　200、原 receipt.move=(1,1,底列,A 席)，room 為兩手新快照且輪 A
- **必須不變**　已確認的欄序 [1,2] 和現有 G 維持
- **預期 Red**　重送 receipt 回第 2 手或首步重複入盤
- **需求依據**　FR-015、FR-016；OpenAPI 總則/playMove

#### TP-020 不同操作競爭同一回合

- **類型**　TDD Slice
- **選案來源**　C19
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止兩個新操作共用同一手數成功
- **前置條件**　Fixture「雙席空盤」，A 先手
- **輸入**　A 以不同 ID 同時送落子(G,1,1) 及 (G,1,2)
- **觀測通道**　兩次回應，moves、savedGame 首讀
- **預期輸出**　恰一 200，另一拒絕；唯一棋步為成功回應的欄位，下一席 B
- **必須不變**　落敗欄仍空，G 與先手維持
- **預期 Red**　兩筆均確認，或保存的欄與成功回應不符
- **需求依據**　FR-005、FR-016；OpenAPI playMove；DBML D2

#### TP-021 三個方向的連四

- **類型**　TDD Slice
- **選案來源**　C20、C22、C23
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止依方向漏掉連四
- **前置條件**　各方向從「雙席空盤」開始，A 先手
- **輸入**　依欄序交替落子。橫：1,1,2,2,3,3,4；上升斜：5,5,5,4,4,6,6,6,3,1,2,1,6；下降斜：4,4,4,1,6,3,3,3,7,5,3,2,5
- **觀測通道**　逐次回應、savedGame、moves
- **預期輸出**　前三列各在第 7、13、13 手首次 connect_four，勝方 A；之前 in_progress 且無勝方，終局禁止落子
- **必須不變**　各列最後一手之前的棋步仍在原欄與順序
- **預期 Red**　斜向最後一手已回 200 但結果仍 in_progress
- **需求依據**　FR-006、US1-6；OpenAPI playMove

#### TP-022 滿盤無連四判和局

- **類型**　TDD Slice
- **選案來源**　C24
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止無連四滿盤仍進行或有勝方
- **前置條件**　「雙席空盤」A 先手，交替確認前 41 手欄序 4,7,7,5,1,7,6,1,6,4,4,6,1,5,6,7,7,6,1,7,6,1,1,4,5,5,5,4,2,3,2,5,3,3,3,2,3,4,2,2,3；第 41 手仍 in_progress
- **輸入**　B 落子(G,42,2)
- **觀測通道**　回應、savedGame、moves
- **預期輸出**　200，42 格均滿，draw，winnerMemberId=null，停止落子
- **必須不變**　前 41 手與原先手維持
- **預期 Red**　盤已滿，結果仍 in_progress 或有勝方
- **需求依據**　FR-006、US1-6；OpenAPI playMove

#### TP-023 最後一格連四優先於和局

- **類型**　TDD Slice
- **選案來源**　C25
- **介面／seam**　B2/D2 POST moves、Store.play
- **意圖**　防止最後一格遮蔽連四勝負
- **前置條件**　「雙席空盤」A 先手，交替確認前 41 手欄序 1,3,3,1,5,5,6,4,4,3,5,4,2,5,1,6,4,1,1,1,4,7,2,6,3,7,3,2,6,5,6,6,3,2,5,7,7,7,7,2,4；第 41 手仍 in_progress
- **輸入**　B 落子(G,42,2)
- **觀測通道**　回應、savedGame、moves
- **預期輸出**　200，42 格均滿，connect_four，B 勝，停止落子
- **必須不變**　前 41 手與原先手維持
- **預期 Red**　42 手時讀出 draw 且無勝方
- **需求依據**　FR-006、US1-6；OpenAPI playMove

#### TP-024 各受保護棋局端點拒絕房外操作者

- **類型**　TDD Slice
- **選案來源**　C31
- **介面／seam**　B1/B2/B3/D1/D2 POST ready、moves、leave、sync
- **意圖**　防止持原房碼的房外訪客執行命令或取得快照
- **前置條件**　Fixture「小明小華雙席」供 ready；「雙席空盤」供 moves、leave、sync；C 只有房碼和自己憑證
- **輸入**　各列獨立由 C 送準備、落子(G,1,1)、離開、同步
- **觀測通道**　各 HTTP 回應、members、savedGame、moves 首讀
- **預期輸出**　每列 403 ROOM_FORBIDDEN，回應不含 room、棋步或成員
- **必須不變**　有效成員、準備、最後在線、棋局與棋步維持
- **預期 Red**　任一列接受動作或洩露房內快照
- **需求依據**　FR-011、FR-016；OpenAPI ready/moves/leave/sync

#### TP-025 跨房競爭相同操作識別

- **類型**　TDD Slice
- **選案來源**　C73
- **介面／seam**　B1/D1 POST join、Store.joinRoom
- **意圖**　防止同一操作鍵在兩房各提交有效席位
- **前置條件**　兩個獨立「小明等候房」，兩房均只剩一個空位
- **輸入**　B 憑同一身分與 ID、暱稱「小華」，同時提交兩個不同的有效房碼
- **觀測通道**　兩次回應與兩房 members 首讀
- **預期輸出**　恰一 201，另一 409 OPERATION_CONFLICT；只有成功房多出 B，勝出原請求重送同收據
- **必須不變**　兩房原本的 A 席、失敗房的空席維持
- **預期 Red**　兩個房均出現 B，即使其中一方回 409
- **需求依據**　FR-016；OpenAPI 總則及 join；DBML D1

#### TP-026 等候房補位隔離舊席身分

- **類型**　TDD Slice
- **選案來源**　C78
- **介面／seam**　B3/B4/D1 POST sync、leave；GET messages；Store.leave
- **意圖**　防止已離開的原身分仍有會籍
- **前置條件**　依 C09 由 A 離開等候房並由 C 補位，保留 A 的憑證及原離開操作 ID
- **輸入**　A 用原憑證分別同步、讀訊；最後重送原離開請求
- **觀測通道**　HTTP 回應；每步後 members(R)
- **預期輸出**　同步及讀訊各 403 ROOM_FORBIDDEN，無原房狀態或訊息；離開回原收據、room=null，C 仍有效
- **必須不變**　B/C 兩席、準備與最後在線維持
- **預期 Red**　A 仍可讀原房，或重送後 C 被釋位
- **需求依據**　FR-007、FR-011、FR-013、FR-016；OpenAPI sync/leave/listMessages

#### TP-027 雙頁從建房到七手直連四

- **類型**　Acceptance Journey
- **選案來源**　C11、C21
- **介面／seam**　F1/F2、B1–B3／建房、加入、準備、棋盤與同步
- **意圖**　防止兩名訪客無法共同完成並看見同一局結果
- **前置條件**　環境「瀏覽器」，A、B 為兩個初始模式選單頁。
- **輸入**

  1. A 選「線上雙人」，輸入「小明」並按「建立房間」。
  2. B 選「線上雙人」，填入 A 所得房碼與「小華」，按「加入房間」。
  3. A、B 各按「準備」，以雙頁確認的先手識別第 1 手發起者。
  4. 由當前席輪流點第 1、2、1、2、1、2、1 欄，每手確認後才送下一手。

- **觀測通道**　兩個原生畫面、房間與落子確認回應。
- **預期輸出**

  1. A 看到系統產生的房碼、第一席與「等待朋友加入」。
  2. 兩頁顯示同一房碼、兩個不同的座位及同樣準備狀態。
  3. 兩頁顯示同一 G、同一先手、零手與空盤；只有先手頁的欄位可用。
  4. 前六手每次盤面、手數及輪替相符。第七手兩頁顯示先手勝，欄 1 最底四格為先手棋，欄 2 最底三格為對手棋，兩頁全部欄位停用。

- **必須不變**　建立後的房碼、各席身分及開局後 G 維持至終局。
- **預期 Red**　第七手一頁顯示先手勝，對手頁仍顯示六手或可落子。
- **需求依據**　FR-001、FR-003、FR-004、FR-005、FR-006、US1-1、US1-3、US1-4、US1-6、SC-001

#### TP-028 晚到或異房回應維持新盤

- **類型**　TDD Slice
- **選案來源**　C26
- **介面／seam**　F2 棋盤與回合；B3 POST sync
- **意圖**　防止已接受的同房新版本被晚到回應覆寫
- **前置條件**　由模式選單建立「雙席空盤」，指定 A 頁已接受 revision 9，棋局與欄位權限可見
- **輸入**　依序交付同 R 的 revision 8；獨立列另交付 R2 的快照，令其棋盤或回合與 R 不同
- **觀測通道**　A 的盤面、已確認手數、回合文字、欄按鈕及回應到達記錄
- **預期輸出**　每列仍顯示原 R 的 revision 9 所對應的棋盤與回合，只開放原先合法欄
- **必須不變**　四項可見狀態與房身分逐一等於交付前
- **預期 Red**　收到 revision 8 後棋步從已確認值減少，或異房盤被套到 R
- **需求依據**　FR-004、US1-4；UI §3.4/§5

#### TP-029 真雙頁延遲同步回應

- **類型**　TDD Slice
- **選案來源**　C77
- **介面／seam**　F2/B2/B3 棋盤、POST sync/moves
- **意圖**　防止真雙頁中較舊回應覆蓋對手新落子
- **前置條件**　由 F1 建「雙席空盤」，B 為當前席，兩頁在線
- **輸入**　保留 A 一個已完成的同步回應；B 同步並確認第 1 手欄 2，A 的後續回應先顯示該手，再交付所保留的舊回應
- **觀測通道**　A 畫面的棋子、手數、回合與七欄可用狀態；記下兩回應 revision 與交付先後
- **預期輸出**　新回應已顯示第 1 手、輪 A。舊回應交付後仍是底列第 2 欄有 B 的棋、1 手、輪 A
- **必須不變**　交付舊回應前的房、盤、手數、輪次及欄位權限維持
- **預期 Red**　舊回應交付後畫面退回 0 手並鎖住 A 的欄
- **需求依據**　FR-004、US1-4；UI §5

#### TP-030 同機雙人紅黃輪替

- **類型**　TDD Slice
- **選案來源**　C28
- **介面／seam**　F1 模式選單→同機雙人棋盤
- **意圖**　防止線上模式加入後既有同機雙人失去輪替
- **前置條件**　環境「瀏覽器」，模式選單可見
- **輸入**　按「同機雙人」，依次點第 1 欄、第 2 欄
- **觀測通道**　同機盤面、座位和回合提示
- **預期輸出**　兩手分別在第 1、2 欄底列落下，兩顆為紅黃不同席，完成第二手後回到首手席
- **必須不變**　其他 40 格仍空
- **預期 Red**　第二手仍是同色或無法落子
- **需求依據**　FR-017、US1-8；UI §3 O5、§4

#### TP-031 人機模式能完成電腦回合

- **類型**　TDD Slice
- **選案來源**　C29
- **介面／seam**　F1 模式選單→人機對戰棋盤
- **意圖**　防止玩家的第一手後人機回合停擺
- **前置條件**　環境「瀏覽器」，模式選單可見
- **輸入**　按「人機對戰」，於玩家回合點第 4 欄，觀察電腦回合及完成後畫面
- **觀測通道**　人機棋盤、回合與欄控制
- **預期輸出**　第 4 欄底列有玩家棋；電腦行棋期間停止輸入，落下恰一顆合法電腦棋後回到玩家
- **必須不變**　玩家已放入的棋仍在原格
- **預期 Red**　電腦回合結束後仍只有玩家一顆棋，或輸入一直鎖定
- **需求依據**　FR-017、US1-8；UI §3 O5、§4

#### TP-032 線上棋盤可辨識與鍵盤落子

- **類型**　TDD Slice
- **選案來源**　C30
- **介面／seam**　F1/F2 線上雙人、欄按鈕
- **意圖**　防止線上棋盤缺少指定的辨識及鍵盤操作
- **前置條件**　環境「瀏覽器」，原生操作建立「雙席空盤」
- **輸入**　兩頁查看席位；當前席以鍵盤聚焦第 1 欄並按 Enter
- **觀測通道**　畫面計算樣式、座位文字、焦點、棋盤與回合提示
- **預期輸出**　深藍背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C，system-ui/-apple-system/BlinkMacSystemFont/sans-serif 字體堆疊；紅黃有文字名稱；第 1 欄聚焦可落子，確認後底列出現一顆並提示新回合
- **必須不變**　房間、席位文字和其餘空格維持
- **預期 Red**　第 1 欄鍵盤無法聚焦或按 Enter 沒有確認棋步
- **需求依據**　FR-018、US1-8；UI §2、§3.4

#### TP-033 兩個前景頁面同步上限

- **類型**　NFR 驗證
- **選案來源**　C27
- **介面／seam**　F2/B2/B3，雙頁棋盤、POST moves/sync。
- **意圖**　防止對手看到已確認棋步和回合晚於 2 秒。
- **前置條件**　環境「瀏覽器」，同機真前後端、兩個前景頁皆已連線、無附加網路延遲。
- **量測步驟**　建立 4 個獨立「雙席空盤」。每局先手、後手、先手依次下欄 1、2、1，共 12 手。每手用同一單調時間基準記錄發起頁首次確認成功與對手頁同時顯示該棋及新回合的時間差，取得對手顯示才送下一手。
- **觀測通道**　發起頁成功確認事件、對手盤面及回合提示，記錄各次毫秒數。
- **通過門檻**　12/12 次均 ≤ 2,000 毫秒。任何一手缺對手結果也不通過。
- **執行時機**　US1 瀏覽器旅程及畫面案例通過後，在本機驗收環境執行。
- **需求依據**　NFR-001、SC-002；UI §3 O2，研究 §2、§4。

### US2 離線後在期限內續局

本節沿用 US1 的已確認棋局。直接 Store 與 HTTP 使用獨立資料庫，逐列重建相同時間、原席和輪次。每個直接交易案例取得未經其他寫入修復的首讀。

#### TP-034 到期原席同步可讀且不續期（Store）

- **類型**　TDD Slice
- **選案來源**　C40
- **介面／seam**　D3/D2／Store.sync
- **意圖**　防止原席到期後以同步重設重連期限
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30、T+30.000001（獨立列） 呼叫 Store.sync，傳入 R、原席雜湊及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　timeout，B 勝；A 可讀已確認終局且 canAct=false
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　保存結果仍 in_progress，或 A 的 lastSeenAt 被更新
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-035 到期原席同步仍等對手（Store）

- **類型**　TDD Slice
- **選案來源**　C47
- **介面／seam**　D3/D2／Store.sync
- **意圖**　防止另一席仍有期限且離線時提前裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30 呼叫 Store.sync，傳入 R、原席雜湊及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　in_progress、無勝方；A 可讀 paused 且不續期
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　A 的同步把 lastSeenAt 續到 T+30，或提前裁定
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-036 仍有期限的 B 返回後逾時勝（Store）

- **類型**　TDD Slice
- **選案來源**　C51
- **介面／seam**　D3/D2／Store.sync
- **意圖**　防止有效返回後未保存在線對手的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 B 於 T+30 呼叫 Store.sync，傳入 R、原席雜湊及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　timeout，B 勝；B 的 lastSeenAt 更新至 T+30
- **必須不變**　已確認棋步、盤和 G 維持。A 最後在線維持 T0；原席識別不變。
- **預期 Red**　B 的同步成功卻仍 in_progress，或寫成 A 勝
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-037 兩席恰好到期同步保存作廢（Store）

- **類型**　TDD Slice
- **選案來源**　C52
- **介面／seam**　D3/D2／Store.sync
- **意圖**　防止雙席在 30 秒邊界仍未作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A、B 各一獨立列 於 T+30 呼叫 Store.sync，傳入 R、原席雜湊及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　void，勝方空，發起者只可讀
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　仍 in_progress 或有勝方
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-038 已到期身分重複同步不改終局（Store）

- **類型**　TDD Slice
- **選案來源**　C59
- **介面／seam**　D3/D2／Store.sync
- **意圖**　防止到期身分重播同步時改寫既定裁定或重設期限
- **前置條件**　Fixture「控時一手」。先各自以 C40、C52 的前提與入口在 T+30 確認並首讀終局。全程由 Store 建立前提，未啟 HTTP context。原 A 席重複讀取既定結果。
- **輸入**　由 A 於 T+31、T+32（同列連續） 呼叫 Store.sync，傳入 R、原席雜湊及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　結果、勝方及在線與 T+30 首讀完全相同
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　第二次同步將 A 的最後在線時間更新至 T+32
- **需求依據**　FR-010、FR-016、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-039 到期當前席落子遭拒並保存逾時勝（Store）

- **類型**　TDD Slice
- **選案來源**　C41
- **介面／seam**　D2/D3／Store.play
- **意圖**　防止以過期身分拒絕落子時漏存獨立逾時裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 A 為當前席，另一席先確認第 1 手欄 1。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30 呼叫 Store.play，傳入 R、原席雜湊、操作鍵、G、2、2、該時點 Instant。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；已提交 timeout，B 勝
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　落子確遭拒，但首讀仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-040 在線當前席落子先保存逾時勝（Store）

- **類型**　TDD Slice
- **選案來源**　C42
- **介面／seam**　D2/D3／Store.play
- **意圖**　防止拒絕在線席落子時漏存其已到期應得的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 B 為當前席，另一席先確認第 1 手欄 1。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 B 於 T+30 呼叫 Store.play，傳入 R、原席雜湊、操作鍵、G、2、2、該時點 Instant。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；已提交 timeout，B 勝
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　回已終局，首讀仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-041 可返回的暫離席落子維持等待（Store）

- **類型**　TDD Slice
- **選案來源**　C48
- **介面／seam**　D2/D3／Store.play
- **意圖**　防止把暫離席落子當成返回
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 B 為當前席，另一席先確認第 1 手欄 1。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 B 於 T+30 呼叫 Store.play，傳入 R、原席雜湊、操作鍵、G、2、2、該時點 Instant。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；維持等待所對應的 in_progress、無勝方
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　以落子當成 B 已返回，更新 B 最後在線或裁定 B 勝
- **需求依據**　FR-005、FR-009、FR-010；OpenAPI 總則與 moves；DBML D2/D3

#### TP-042 雙席到期落子遭拒並保存作廢（Store）

- **類型**　TDD Slice
- **選案來源**　C53
- **介面／seam**　D2/D3／Store.play
- **意圖**　防止拒絕雙席到期後的落子時漏存作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 A 為當前席，另一席先確認第 1 手欄 1。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30 呼叫 Store.play，傳入 R、原席雜湊、操作鍵、G、2、2、該時點 Instant。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；已提交 void、勝方空
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　落子確遭拒，但仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-043 過期席離房遭拒並保存逾時勝（Store）

- **類型**　TDD Slice
- **選案來源**　C43
- **介面／seam**　D1/D2/D3／Store.leave
- **意圖**　防止拒絕過期席離房時漏存逾時裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30 呼叫 Store.leave，傳入 R、原席雜湊、操作鍵及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；已提交 timeout，B 勝，A 有效席紀錄未被清除
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　拒絕後仍 in_progress，或 A 被當成主動離房
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-044 在線勝方離房保留逾時勝（Store）

- **類型**　TDD Slice
- **選案來源**　C44
- **介面／seam**　D1/D2/D3／Store.leave
- **意圖**　防止在線勝方離房反轉原應取得的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 B 於 T+30 呼叫 Store.leave，傳入 R、原席雜湊、操作鍵及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　離開生效，已提交 timeout 且 B 勝，B 有效席自 members 移除
- **必須不變**　已確認棋步、盤和 G 維持。仍可讀的 A 席最後在線維持 T0。
- **預期 Red**　儲存 resignation，勝方成為 A
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-045 可返回的暫離席離房按認輸（Store）

- **類型**　TDD Slice
- **選案來源**　C49
- **介面／seam**　D1/D2/D3／Store.leave
- **意圖**　防止把有資格的暫離者離房誤當成返回與逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 B 於 T+30 呼叫 Store.leave，傳入 R、原席雜湊、操作鍵及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　離開生效，已提交 resignation，A 勝
- **必須不變**　已確認棋步、盤和 G 維持。仍可讀的 A 席最後在線維持 T0。
- **預期 Red**　將離開當成 B 上線後裁定 timeout 且 B 勝
- **需求依據**　FR-008、FR-010；OpenAPI 總則與 leave；DBML D2/D3

#### TP-046 雙席到期離房遭拒並保存作廢（Store）

- **類型**　TDD Slice
- **選案來源**　C54
- **介面／seam**　D1/D2/D3／Store.leave
- **意圖**　防止拒絕雙席到期後的離房時漏存作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。全程由 Store 建立前提，未啟 HTTP context。
- **輸入**　由 A 於 T+30 呼叫 Store.leave，傳入 R、原席雜湊、操作鍵及該時點 UTC Clock。
- **觀測通道**　命令的返回或拒絕，加上獨立連線首讀 savedGame(R)、moves(G)、members(R)。
- **預期輸出**　命令拒絕；已提交 void，勝方空，兩席未被釋出
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　保存成 resignation 或仍 in_progress
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-047 單次定時評估提交在線對手勝

- **類型**　TDD Slice
- **選案來源**　C56
- **介面／seam**　B3/D2/D3 Store.assessRooms
- **意圖**　防止房間定時評估只算出勝方而漏寫
- **前置條件**　Fixture「控時一手」，A 最後在線 T0，B 在 T+29 確認一次；全程沒有 HTTP context
- **輸入**　T+30 時只呼叫一次 assessRooms，傳固定 UTC Clock
- **觀測通道**　評估返回後首讀 savedGame、moves、members
- **預期輸出**　保存結果 timeout，勝方 B
- **必須不變**　原棋步、G、兩席和最後在線 T0/T+29 維持
- **預期 Red**　評估無錯誤，但首讀 in_progress
- **需求依據**　FR-010；plan B3；DBML D2/D3；研究 §3

#### TP-048 兩席先等待後作廢

- **類型**　TDD Slice
- **選案來源**　C57
- **介面／seam**　B3/D2/D3 Store.assessRooms
- **意圖**　防止第一席到期就裁定仍有期限的對手
- **前置條件**　Fixture「控時一手」，A 最後在線 T0，B 在 T+10 確認一次；全程沒有 HTTP context
- **輸入**　T+30 執行一次 assessRooms；首讀後到 T+40 再執行一次；首讀後於 T+41 重跑一次，每次傳固定 UTC Clock
- **觀測通道**　每次返回後依序首讀 savedGame、moves、members
- **預期輸出**　T+30 仍 in_progress 且勝方空；T+40 剛好雙席到期保存 void，勝方空；T+41 同一作廢結果
- **必須不變**　原棋步、G、兩席及各自最後在線時間維持
- **預期 Red**　T+30 提前出現 timeout，或 T+40 首讀仍 in_progress
- **需求依據**　FR-010、FR-016；plan B3；DBML D2/D3

#### TP-049 到期原席同步可讀且不續期（HTTP）

- **類型**　TDD Slice
- **選案來源**　C40
- **介面／seam**　B3／POST sync
- **意圖**　防止原席到期後以同步重設重連期限
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30、T+30.000001（獨立列） 以原 Bearer 同步。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200；status=finished，game.result=timeout，勝方 B，A 的 canAct=false
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　保存結果仍 in_progress，或 A 的 lastSeenAt 被更新
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-050 到期原席同步仍等對手（HTTP）

- **類型**　TDD Slice
- **選案來源**　C47
- **介面／seam**　B3／POST sync
- **意圖**　防止另一席仍有期限且離線時提前裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30 以原 Bearer 同步。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200；status=paused，canAct=false，無勝方
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　A 的同步把 lastSeenAt 續到 T+30，或提前裁定
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-051 仍有期限的 B 返回後逾時勝（HTTP）

- **類型**　TDD Slice
- **選案來源**　C51
- **介面／seam**　B3／POST sync
- **意圖**　防止有效返回後未保存在線對手的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 B 於 T+30 以原 Bearer 同步。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200；B 原席 presence=online、status=finished、timeout，B 勝
- **必須不變**　已確認棋步、盤和 G 維持。A 最後在線維持 T0；原席識別不變。
- **預期 Red**　B 的同步成功卻仍 in_progress，或寫成 A 勝
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-052 兩席恰好到期同步保存作廢（HTTP）

- **類型**　TDD Slice
- **選案來源**　C52
- **介面／seam**　B3／POST sync
- **意圖**　防止雙席在 30 秒邊界仍未作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A、B 各一獨立列 於 T+30 以原 Bearer 同步。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200；status=finished，canAct=false，game.result=void
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　仍 in_progress 或有勝方
- **需求依據**　FR-010、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-053 已到期身分重複同步不改終局（HTTP）

- **類型**　TDD Slice
- **選案來源**　C59
- **介面／seam**　B3／POST sync
- **意圖**　防止到期身分重播同步時改寫既定裁定或重設期限
- **前置條件**　Fixture「控時一手」。先各自以 C40、C52 的前提與入口在 T+30 確認並首讀終局。使用 online HTTP context，停送瀏覽器自動同步。原 A 席重複讀取既定結果。
- **輸入**　由 A 於 T+31、T+32（同列連續） 以原 Bearer 同步。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　兩次 200；相同終局、勝方及 canAct=false
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　第二次同步將 A 的最後在線時間更新至 T+32
- **需求依據**　FR-010、FR-016、US2-4；OpenAPI 總則與 sync；DBML D2/D3

#### TP-054 到期當前席落子遭拒並保存逾時勝（HTTP）

- **類型**　TDD Slice
- **選案來源**　C41
- **介面／seam**　B2／POST moves
- **意圖**　防止以過期身分拒絕落子時漏存獨立逾時裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 A 為當前席，另一席先確認第 1 手欄 1。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30 以原 Bearer 落子(G,2,2)。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　403 RECONNECT_EXPIRED；首讀 timeout，B 勝
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　落子確遭拒，但首讀仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-055 在線當前席落子先保存逾時勝（HTTP）

- **類型**　TDD Slice
- **選案來源**　C42
- **介面／seam**　B2／POST moves
- **意圖**　防止拒絕在線席落子時漏存其已到期應得的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 B 為當前席，另一席先確認第 1 手欄 1。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 B 於 T+30 以原 Bearer 落子(G,2,2)。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　409 GAME_FINISHED；首讀 timeout，B 勝
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　回已終局，首讀仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-056 可返回的暫離席落子維持等待（HTTP）

- **類型**　TDD Slice
- **選案來源**　C48
- **介面／seam**　B2／POST moves
- **意圖**　防止把暫離席落子當成返回
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 B 為當前席，另一席先確認第 1 手欄 1。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 B 於 T+30 以原 Bearer 落子(G,2,2)。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　409 GAME_PAUSED；首讀 in_progress、無勝方
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　以落子當成 B 已返回，更新 B 最後在線或裁定 B 勝
- **需求依據**　FR-005、FR-009、FR-010；OpenAPI 總則與 moves；DBML D2/D3

#### TP-057 雙席到期落子遭拒並保存作廢（HTTP）

- **類型**　TDD Slice
- **選案來源**　C53
- **介面／seam**　B2／POST moves
- **意圖**　防止拒絕雙席到期後的落子時漏存作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。指定 A 為當前席，另一席先確認第 1 手欄 1。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30 以原 Bearer 落子(G,2,2)。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　403 RECONNECT_EXPIRED；首讀 void、勝方空
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　落子確遭拒，但仍 in_progress
- **需求依據**　FR-005、FR-010、FR-016；OpenAPI 總則與 moves；DBML D2/D3

#### TP-058 過期席離房遭拒並保存逾時勝（HTTP）

- **類型**　TDD Slice
- **選案來源**　C43
- **介面／seam**　B3／POST leave
- **意圖**　防止拒絕過期席離房時漏存逾時裁定
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30 以原 Bearer 送新離開操作。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　403 RECONNECT_EXPIRED；首讀 timeout，B 勝，A 席仍存在
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　拒絕後仍 in_progress，或 A 被當成主動離房
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-059 在線勝方離房保留逾時勝（HTTP）

- **類型**　TDD Slice
- **選案來源**　C44
- **介面／seam**　B3／POST leave
- **意圖**　防止在線勝方離房反轉原應取得的逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+29。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 B 於 T+30 以原 Bearer 送新離開操作。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200、room=null；首讀 timeout、B 勝，B 有效席消失
- **必須不變**　已確認棋步、盤和 G 維持。仍可讀的 A 席最後在線維持 T0。
- **預期 Red**　儲存 resignation，勝方成為 A
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-060 可返回的暫離席離房按認輸（HTTP）

- **類型**　TDD Slice
- **選案來源**　C49
- **介面／seam**　B3／POST leave
- **意圖**　防止把有資格的暫離者離房誤當成返回與逾時勝
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+10。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 B 於 T+30 以原 Bearer 送新離開操作。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　200、room=null；首讀 resignation，A 勝
- **必須不變**　已確認棋步、盤和 G 維持。仍可讀的 A 席最後在線維持 T0。
- **預期 Red**　將離開當成 B 上線後裁定 timeout 且 B 勝
- **需求依據**　FR-008、FR-010；OpenAPI 總則與 leave；DBML D2/D3

#### TP-061 雙席到期離房遭拒並保存作廢（HTTP）

- **類型**　TDD Slice
- **選案來源**　C54
- **介面／seam**　B3／POST leave
- **意圖**　防止拒絕雙席到期後的離房時漏存作廢
- **前置條件**　Fixture「控時一手」。A 最終確認為 T0，B 最終確認為 T+0。在目標操作前首讀確認尚未終局並停送其他業務命令。使用 online HTTP context，停送瀏覽器自動同步。
- **輸入**　由 A 於 T+30 以原 Bearer 送新離開操作。
- **觀測通道**　HTTP 回應，接著唯讀 savedGame(R)、moves(G)、members(R)，期間不送額外同步。排程干擾的歸因限制依 Seams。
- **預期輸出**　403 RECONNECT_EXPIRED；首讀 void，勝方空
- **必須不變**　已確認棋步、盤和 G 維持。原兩席及最後在線值維持。
- **預期 Red**　保存成 resignation 或仍 in_progress
- **需求依據**　FR-008、FR-010、FR-016；OpenAPI 總則與 leave；DBML D2/D3

#### TP-062 進行中主動離開按認輸且可重送

- **類型**　TDD Slice
- **選案來源**　C32
- **介面／seam**　B3/D1/D2 POST leave、Store.leave；F3 離開房間
- **意圖**　防止認輸重送覆寫已確認勝負
- **前置條件**　Fixture「已確認一手」，A、B 在 T0 且在線
- **輸入**　A 在 T+1 用新 ID 離開後原請求重送；畫面列由 A 點「離開房間」並確認「離開將判為認輸」
- **觀測通道**　每次回應；savedGame、moves、members 首讀；B 原畫面在首讀後觀察
- **預期輸出**　兩次 200、同首份 receipt、room=null；B 勝、result=resignation，B 盤鎖定，A 席已釋出
- **必須不變**　原 G、已確認的一手及 B 原最後在線時間維持
- **預期 Red**　首次回應成功但仍 in_progress，或重送改寫 B 勝
- **需求依據**　FR-008、FR-016、US2-1；OpenAPI leave；UI §4

#### TP-063 暫停時仍具資格者離開按認輸

- **類型**　TDD Slice
- **選案來源**　C33
- **介面／seam**　B3/D2/D3 POST leave、Store.leave
- **意圖**　防止仍有資格的暫離者離開時等待繼續
- **前置條件**　Fixture「控時一手」，A 最後在線 T0、B 在 T+5 確認，原盤已暫停
- **輸入**　A 不同步，在 T+6 送新 ID 離開
- **觀測通道**　回應、savedGame、moves、members 首讀
- **預期輸出**　200，保存 resignation、B 勝、A 席釋出
- **必須不變**　原一手與 B 最後在線 T+5 維持
- **預期 Red**　離開成功但結果仍 in_progress，或改成 timeout
- **需求依據**　FR-008、FR-010；OpenAPI leave

#### TP-064 連四先提交時離房維持勝方

- **類型**　TDD Slice
- **選案來源**　C34、C60
- **介面／seam**　B2/B3/D1/D2 POST moves/leave、Store.play/leave
- **意圖**　防止連四提交後的離開改判認輸
- **前置條件**　Fixture「六手待勝」，A 先手，兩席在線
- **輸入**　A 落子(G,7,1)，已確認連四且首讀完成後，以 A 的新 ID 離開，再重送該離開
- **觀測通道**　落子與離開回應；每步 savedGame、moves、members；相同離開收據
- **預期輸出**　第七手提交 connect_four、A 勝。其後離開生效，A 席釋出，200 重送同收據
- **必須不變**　自第七手提交起，G、七手、原連四與勝方 A 維持
- **預期 Red**　離開後結果改為 resignation 或 B 勝
- **需求依據**　FR-006、FR-008、FR-016；OpenAPI playMove/leave

#### TP-065 認輸先提交時晚到最後一手無效

- **類型**　TDD Slice
- **選案來源**　C61
- **介面／seam**　B2/B3/D2 POST leave/moves、Store.leave/play
- **意圖**　防止晚到的勝著覆蓋已確認認輸
- **前置條件**　Fixture「六手待勝」，A 當前，兩席在線。保留 A 已送出且尚未交付至伺服器的落子(G,7,1)
- **輸入**　先讓 A 離開並取得提交回應，首讀完成後交付保留的第 7 手，使用原 G、輪次、新落子 ID 及 A 原憑證
- **觀測通道**　離開、落子回應與各步 savedGame、moves 首讀
- **預期輸出**　離開 200，已提交 resignation、B 勝；晚到落子遭拒，未保存七手
- **必須不變**　原六手、原 G 與已確認的 resignation(B) 維持
- **預期 Red**　拒絕回覆但讀出第七手，或改判 A 連四勝
- **需求依據**　FR-005、FR-008、FR-016；OpenAPI leave/moves

#### TP-066 5 秒前在線當前席仍能下棋

- **類型**　TDD Slice
- **選案來源**　C35
- **介面／seam**　B2/D2/D3 POST moves、Store.play
- **意圖**　防止提前一微秒鎖盤
- **前置條件**　Fixture「控時一手」，A 最後在線 T0，B 仍在線且下一手
- **輸入**　B 於 T+4.999999 落子(G,2,2)；直接 Store 的 now 取同 Instant
- **觀測通道**　回應與 savedGame、moves、members 首讀
- **預期輸出**　200，保存第 2 手第 2 欄底列，輪 A
- **必須不變**　原第一手、兩席的最後在線時間維持
- **預期 Red**　在 4.999999 秒已回 GAME_PAUSED
- **需求依據**　FR-005、FR-009；OpenAPI moves；DBML D3

#### TP-067 滿 5 秒即鎖盤

- **類型**　TDD Slice
- **選案來源**　C36
- **介面／seam**　B2/D2/D3 POST moves、Store.play；F3 等待呈現
- **意圖**　防止達到暫離門檻仍接受在線方落子
- **前置條件**　Fixture「控時一手」，A 最後在線 T0；B 最後在線 T+4 且輪 B
- **輸入**　B 分列於 T+5 或 T+5.000001 落子(G,2,2)；各列使用獨立棋局
- **觀測通道**　回應與 savedGame、moves、members 首讀；有畫面時首讀後觀察 B 的等待提示
- **預期輸出**　各 409 GAME_PAUSED，B 畫面顯示「等待重連」且欄位停用
- **必須不變**　原一手、G、結果與兩席最後在線時間維持
- **預期 Red**　精確 T+5 時回 200 或保存第二手
- **需求依據**　FR-009、US2-2；OpenAPI moves；UI §4

#### TP-068 暫離的當前席不能靠落子返回

- **類型**　TDD Slice
- **選案來源**　C37
- **介面／seam**　B2/D2/D3 POST moves、Store.play
- **意圖**　防止合法輪次的暫離席用落子刷新期限
- **前置條件**　Fixture「控時一手」，A 當前且最後在線 T0，B 在 T+4 已同步
- **輸入**　A 在 T+5.000001 用原憑證落子(G,2,2)
- **觀測通道**　回應與 savedGame、moves、members 首讀
- **預期輸出**　409 GAME_PAUSED，沒有確認返回
- **必須不變**　原一手、原結果、兩席最後在線時間維持
- **預期 Red**　A 最後在線寫成 T+5.000001，或第 2 手已保存
- **需求依據**　FR-009、FR-010；OpenAPI moves；DBML D3

#### TP-069 服務重啟保留棋局與原期限

- **類型**　TDD Slice
- **選案來源**　C39
- **介面／seam**　B3/D1/D2/D3 POST sync/join，Store 唯讀；F3 原席
- **意圖**　防止重啟遺失已確認棋局或把原期限重設
- **前置條件**　Fixture「控時一手」，A 最後在線 T0，B 在 T+20 確認；記錄席位、棋步、G 及回合
- **輸入**　在 T+20 停送兩頁背景同步並關閉 HTTP 服務、同資料庫重啟；於 T+24 先讀成員及存檔，再使 A 原身分同步；另由 C 用房碼和「小美」加入
- **觀測通道**　啟動後首讀 savedGame、moves、members，A 同步回應、C 加入回應
- **預期輸出**　首讀時間 T0/T+20；A 200 取回原 R、G、席與棋局並續期為 T+24；C 不能接管座位
- **必須不變**　原棋步一手、先手、輪次、結果及 B 最後在線 T+20 維持
- **預期 Red**　A 無法復原原席，或重啟後首讀時間已變新
- **需求依據**　FR-010、FR-011、FR-015、US2-3、SC-004；OpenAPI sync/join；研究 §3–4

#### TP-070 成功落子及重播不續期

- **類型**　TDD Slice
- **選案來源**　C58
- **介面／seam**　B2/D2/D3 POST moves、Store.play
- **意圖**　防止成功落子及收據重播刷新在線時間
- **前置條件**　Fixture「雙席空盤」，雙席最後在線 T0，A 當前
- **輸入**　A 於 T+1 落子(G,1,1)，首讀後於 T+2 同請求重送
- **觀測通道**　各 HTTP 回應與每步 members、moves、savedGame 首讀
- **預期輸出**　首次 200 確認一手，重送 200 同原收據且仍一手
- **必須不變**　兩次首讀 A/B lastSeenAt 均為 T0，原 G 維持
- **預期 Red**　棋步只增加一次但 A 的 lastSeenAt 變為 T+1 或 T+2
- **需求依據**　FR-010、FR-016；OpenAPI 總則/moves；DBML D3

#### TP-071 原分頁等待、續局與逾時

- **類型**　Acceptance Journey
- **選案來源**　C38、C62
- **介面／seam**　F2/F3、B3／盤面、原分頁重整、等待與同步
- **意圖**　防止原玩家斷線後無法從最後確認棋局得到正確續局結果
- **前置條件**　環境「瀏覽器／時間」；以原生操作建立同房雙席，確認先手第 1 欄一顆，於 T0 讓二人最後同步。每種分支獨立建立同一前提。
- **輸入**

  1. 隔離 A 的連線，B 在 T+4 及 T+5 同步並看盤，查看第 2 欄操作狀態。
  2. 續局列讓 B 在 T+29 保持在線，A 於 T+29.999999 恢復連線並重整原頁，讓原頁第一次同步於該時刻處理。
  3. 在線逾時列獨立重建步驟 1，讓 B 於 T+29 維持在線，T+30 讓 B 顯示裁定，再讓 A 重整。
  4. 雙席逾時列獨立從共同前提隔離兩頁，自 T0 停止全部同步，於 T+30 讓原身分恢復讀取。

- **觀測通道**　原頁面座位、盤面、回合及提示，搭配同步回應與已確認時間證據。
- **預期輸出**

  1. B 看到「等待重連」，盤面仍一手，所有欄位停用。
  2. A 回到原 R、原 G 和原座位；兩頁都顯示同一顆棋及原下一手，僅當前席可落子。
  3. 兩頁結果相符，B 勝，原因為重連逾時；A 只讀且盤面鎖定。
  4. 結果為「對局作廢。雙方重連均已逾時」，無勝方，棋盤鎖定。

- **必須不變**　各分支保留原 G 的第 1 手、位置、顏色及各席原識別。
- **預期 Red**　A 未滿 30 秒以原分頁重整卻回到模式選單，或某一到期分支仍開放落子。
- **需求依據**　FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4、SC-004

### US3 在同一房間交換訊息

本節使用原席、已確認棋局及 US2 的期限分支。聊天寫入藉 B4 驗證保存，D4 由 B4 唯讀及重啟取證。

#### TP-072 合法訊息保留原文並延續序號

- **類型**　TDD Slice
- **選案來源**　C64
- **介面／seam**　B4/D4 POST/GET messages；D2 Store 唯讀
- **意圖**　防止合法訊息寫入破壞已確認棋局
- **前置條件**　Fixture「已確認一手」，A、B 各在線，訊息清單空
- **輸入**　A 送訊(o,「先手」)，先讀棋局再由 A、B 分別讀訊
- **觀測通道**　回應、雙席 GET、savedGame、moves 首讀
- **預期輸出**　200，receipt.message 等於雙席唯一一筆訊息，sequenceNumber=1、senderMemberId=A、nickname=小明、messageText=先手
- **必須不變**　原 G、盤面、手數、輪次和原結果維持
- **預期 Red**　成功收據正確但保存棋步減為零或下一手改變
- **需求依據**　FR-012、FR-014、FR-015；OpenAPI sendMessage/listMessages；DBML D4

#### TP-073 空白與 Unicode 碼位上下界

- **類型**　TDD Slice
- **選案來源**　C65、C66
- **介面／seam**　B4/D4 POST/GET messages；F4 訊息輸入
- **意圖**　防止字數檢查接受純空白或以 UTF-16 單元錯算碼位
- **前置條件**　Fixture「已確認一手」，A 已確認送出「先手」，B 具會籍
- **輸入**　B 送兩空格，另送 101 個「好」，再依序送 99、100、101 個「😀」，每次用新 ID；畫面列以聊天欄輸入空格與 101 個「好」並按傳送
- **觀測通道**　POST 回應、每步後 A 的 GET、畫面提示及草稿
- **預期輸出**　空格為 400 MESSAGE_BLANK；101 個「好」與 101 個「😀」各 400 MESSAGE_TOO_LONG；99/100 個「😀」各 200，seq=2、3，逐碼位保留原字串。畫面錯誤為「請輸入訊息」、「訊息最多 100 字」
- **必須不變**　每次拒絕時原訊息清單、順序及畫面草稿維持
- **預期 Red**　100 個「😀」被拒，或純空白新增一筆
- **需求依據**　FR-013、US3-2；規格 Assumptions；OpenAPI sendMessage；UI §5

#### TP-074 房外讀訊被拒絕且無資料

- **類型**　TDD Slice
- **選案來源**　C67
- **介面／seam**　B4 GET messages
- **意圖**　防止僅有房碼的房外訪客讀到原訊息
- **前置條件**　Fixture「兩則已確認訊息」，C 僅有房碼和自己的憑證
- **輸入**　C 對 R 讀訊，之後 A 以原憑證讀訊比對
- **觀測通道**　C、A 各自 HTTP 回應
- **預期輸出**　C 收 403 ROOM_FORBIDDEN，整份回應無任何房內訊息
- **必須不變**　A 原清單精確等於序號 1、2 及其內容
- **預期 Red**　C 的拒絕回應附帶已有的「先手」
- **需求依據**　FR-013、FR-016、US3-2、SC-005；OpenAPI listMessages

#### TP-075 房外發訊被拒絕且無寫入

- **類型**　TDD Slice
- **選案來源**　C67
- **介面／seam**　B4 POST/GET messages
- **意圖**　防止房外訪客送入合法文字
- **前置條件**　Fixture「兩則已確認訊息」，C 僅有房碼和自己的憑證
- **輸入**　C 送訊(o,「在嗎」)；隨後 A 讀訊
- **觀測通道**　C 回應、A 讀訊
- **預期輸出**　C 403 ROOM_FORBIDDEN，回應無原訊息或房內快照
- **必須不變**　A 原清單精確等於序號 1、2，沒有「在嗎」
- **預期 Red**　回應拒絕但 A 讀到序號 3「在嗎」
- **需求依據**　FR-013、FR-016、US3-2、SC-005；OpenAPI sendMessage

#### TP-076 讀訊不續期也不改棋局

- **類型**　TDD Slice
- **選案來源**　C68
- **介面／seam**　B4/D3/D4 GET messages、Store.members/savedGame
- **意圖**　防止只讀操作影響在線紀錄及已確認棋局
- **前置條件**　Fixture「兩則已確認訊息」，兩席最後在線 T0。各列保留對局中棋局、或提交第 7 手欄 1 形成終局後記錄原狀
- **輸入**　A 於 T+2 讀訊，各狀態一列
- **觀測通道**　GET 回應及 members、savedGame、moves 首讀
- **預期輸出**　200，依序回原兩筆
- **必須不變**　最後在線、G、棋步、結果與勝方均維持
- **預期 Red**　GET 200 且文字正確，A 的 lastSeenAt 卻變 T+2
- **需求依據**　FR-010、FR-012、FR-015；OpenAPI listMessages

#### TP-077 訊息競爭與重送保持唯一序號

- **類型**　TDD Slice
- **選案來源**　C70
- **介面／seam**　B4/D4 POST/GET messages
- **意圖**　防止重疊送訊分配重複序號或重送再新增
- **前置條件**　Fixture「已確認一手」，未發過訊息，雙席在線
- **輸入**　A 送訊(oA,「先手」)，B 同時送訊(oB,「輪你」)；兩次回應確認後 A 用 oA 原樣重送
- **觀測通道**　兩次確認回應、重送回應、雙席各 GET
- **預期輸出**　首批 200 回兩個不同序號，集合恰 {1,2}；兩席 GET 皆依序號上升；重送 200 回 A 的原 receipt，無第三筆
- **必須不變**　已分配的序號、發訊者、原文及棋盤維持
- **預期 Red**　兩則同序號，或重送後讀回三筆
- **需求依據**　FR-012、FR-015、FR-016；OpenAPI sendMessage；DBML D4

#### TP-078 訊息回應遺失後取回原收據

- **類型**　TDD Slice
- **選案來源**　C70、C72
- **介面／seam**　B4/D1/D4 POST/GET messages
- **意圖**　防止遺失回應後重播錯取較新訊息
- **前置條件**　Fixture「已確認一手」，A 的「先手」已提交為 seq=1，該服務回應留作證據、A 未收到；B 的「輪你」已提交為 seq=2
- **輸入**　A 以原 oA 重送「先手」，雙席讀訊
- **觀測通道**　原服務回應、重送回應、雙席 GET
- **預期輸出**　重送 200、原 receipt.message 序號 1，room 及 GET 看到當前兩則
- **必須不變**　原兩則、順序、發訊者、文字與已確認棋局維持
- **預期 Red**　重播回 seq=2 的收據或清單增加 seq=3
- **需求依據**　FR-015、FR-016；OpenAPI 總則/sendMessage；DBML D4

#### TP-079 重啟後同時復原訊息和盤面

- **類型**　TDD Slice
- **選案來源**　C71
- **介面／seam**　B4/B3/D2–D4 GET messages、POST sync；F3/F4 原頁復原
- **意圖**　防止重啟只持久化棋局而失去聊天次序
- **前置條件**　Fixture「兩則已確認訊息」，G 有第 1 手，A 最後在線 T0、B 在 T+10 同步，兩頁保留原身分
- **輸入**　T+11 停止兩頁背景同步並重啟同一資料庫的 HTTP 服務；先讀訊和 Store 存檔，T+12 由原 A 頁重整同步
- **觀測通道**　GET、members/savedGame/moves 首讀、原頁棋盤與聊天、同步回應
- **預期輸出**　GET 200，兩則原序號、原暱稱、原文完整。A 重整恢復原 R/G/座位、棋步及回合，兩頁同一訊息順序
- **必須不變**　重啟首讀的雙席時間與已確認棋局、訊息均維持
- **預期 Red**　原席與盤面正確，但訊息空白或順序反轉
- **需求依據**　FR-011、FR-015、SC-004；OpenAPI sync/listMessages；DBML D2–D4

#### TP-080 成功訊息不刷新暫離與到期基準

- **類型**　TDD Slice
- **選案來源**　C58、C79
- **介面／seam**　B4/D2–D4 POST/GET messages、Store.assessRooms
- **意圖**　防止成功聊天延後發訊者暫離或到期
- **前置條件**　Fixture「控時一手」，A/B 最後在線 T0，A 在 T+1 首次發「先手」，直接首讀；各門檻分列重建︰5 秒列 B 已於 T+0.5 最後確認且是當前席，30 秒列 B 單獨於 T+29 同步以維持在線
- **輸入**　發訊成功後讀成員和原盤，並在 T+5 或 T+30 用固定 Clock 評估一次；5 秒列以已驗的等待畫面或當前席命令見暫停，命令須在評估後交付
- **觀測通道**　發訊收據、GET、members/savedGame/moves 首讀及門檻結果
- **預期輸出**　文字保存一次；最後在線 A 仍 T0；T+5 已暫離且禁止落子，T+30 為 timeout、B 勝
- **必須不變**　聊天與評估前原棋步維持；原 A 的確認時間從未續期
- **預期 Red**　當下訊息正常但 A 的 lastSeenAt=T+1，逾時裁定因而延後
- **需求依據**　FR-009、FR-010、FR-012；OpenAPI 總則；DBML D3

#### TP-081 過期席發訊先完成逾時裁定並拒絕

- **類型**　TDD Slice
- **選案來源**　C45
- **介面／seam**　B4/D2–D4 POST/GET messages、Store 唯讀
- **意圖**　防止到期原席仍新增聊天
- **前置條件**　Fixture「兩則已確認訊息」，A 最後在線 T0、B 在 T+29 最後同步，首讀前停送其他命令
- **輸入**　A 於 T+30 送訊(o,「好」)
- **觀測通道**　HTTP 回應；savedGame、moves、members 首讀；B 原憑證讀訊
- **預期輸出**　403 RECONNECT_EXPIRED；首讀 timeout、B 勝；B 的清單恰兩則
- **必須不變**　原盤、棋步、兩席最後在線、原兩則訊息維持
- **預期 Red**　回 403 卻可由 B 讀到「好」，或首讀結果尚未裁定
- **需求依據**　FR-010、FR-012、FR-016；OpenAPI 總則/sendMessage

#### TP-082 在線勝方到期時仍可聊天

- **類型**　TDD Slice
- **選案來源**　C46
- **介面／seam**　B4/D2–D4 POST/GET messages、Store 唯讀
- **意圖**　防止有效會員因對手到期而被錯誤禁言
- **前置條件**　Fixture「兩則已確認訊息」，A 最後在線 T0、B 在 T+29 最後同步
- **輸入**　B 於 T+30 送訊(o,「好」)
- **觀測通道**　HTTP 回應；savedGame、moves、members 首讀；B 讀訊
- **預期輸出**　200，seq=3、暱稱小華、原文「好」；首讀 timeout、B 勝，GET 依原順序後接第 3 則
- **必須不變**　原盤、兩席最後在線時間 T0/T+29 和前兩訊息維持
- **預期 Red**　已裁定 B 勝且仍有會籍，卻拒絕寫入合法訊息
- **需求依據**　FR-010、FR-012；OpenAPI 總則/sendMessage；規格入房前提

#### TP-083 可返回的暫離席發訊不構成返回

- **類型**　TDD Slice
- **選案來源**　C50
- **介面／seam**　B4/D2–D4 POST/GET messages、Store 唯讀
- **意圖**　防止聊天觸發原席返回並誤判 timeout
- **前置條件**　Fixture「兩則已確認訊息」，A 最後在線 T0、B 在 T+10 最後同步
- **輸入**　B 於 T+30 送訊(o,「好」)，期間不送同步
- **觀測通道**　HTTP 回應；savedGame、moves、members 首讀；以 B 原憑證讀訊
- **預期輸出**　B 具會籍可送訊，200、seq=3；仍 paused，保存 in_progress、無勝方，GET 包含 B 的「好」
- **必須不變**　原盤、A/B 最後在線 T0/T+10 及前兩則訊息維持
- **預期 Red**　訊息成功卻把 B 最後在線改成 T+30，或判 B 逾時勝
- **需求依據**　FR-009、FR-010、FR-012；OpenAPI 總則/sendMessage

#### TP-084 雙席到期拒絕發訊並保存作廢

- **類型**　TDD Slice
- **選案來源**　C55
- **介面／seam**　B4/D2–D4 POST messages、Store 唯讀；GET messages 受會籍限制
- **意圖**　防止雙席到期發訊後仍停在未裁定棋局
- **前置條件**　Fixture「兩則已確認訊息」，A、B 最後在線均 T0
- **輸入**　A 於 T+30 送訊(o,「好」)；首讀前不送其他請求
- **觀測通道**　HTTP 回應；savedGame、moves、members 首讀。僅在有合約可用的具資格 GET 讀者時取訊息清單
- **預期輸出**　403 RECONNECT_EXPIRED、首讀 void 且無勝方；可合法讀取時訊息仍為原兩則且無「好」
- **必須不變**　原棋步、G、最後在線 T0/T0、原兩則訊息（限有觀測時）維持
- **預期 Red**　回 403 但首讀 in_progress；若可讀訊，出現第三則「好」亦失敗
- **需求依據**　FR-010、FR-012、FR-016；OpenAPI 總則/sendMessage

#### TP-085 同房雙頁收送、重整及房外隔離

- **類型**　Acceptance Journey
- **選案來源**　C63
- **介面／seam**　F3/F4、B3/B4／聊天、原頁重整、POST/GET messages
- **意圖**　防止兩席恢復或房外讀寫時破壞聊天隔離與排序
- **前置條件**　環境「瀏覽器」，A/B 以原生操作建同房並先確認第 1 欄一手；C 獨立頁只有房碼與自己憑證。
- **輸入**

  1. A 輸入「先手」並按傳送，雙頁均收到後，B 輸入「輪你」並按傳送。
  2. A 在原頁重整，在重連期限內以原身分返回。
  3. C 以自己的憑證對 R 讀訊，再嘗試傳送「在嗎」，並查看房外頁。

- **觀測通道**　雙席和房外頁、B4 回應與原頁同步回應。
- **預期輸出**

  1. 雙頁各恰見兩則，按「小明／先手」、「小華／輪你」順序顯示。
  2. A 恢復原座位、原訊息順序與原棋局、回合，B 所見相同。
  3. C 兩次 403 ROOM_FORBIDDEN，房外頁顯示「僅房內玩家可讀取或傳送訊息」且見到零則，雙席仍只見原兩則。

- **必須不變**　原一手、原座位與輪次維持；C 嘗試後兩則訊息順序及原文維持。
- **預期 Red**　重整後兩筆順序交換，或房外頁看見原訊息。
- **需求依據**　FR-012、FR-013、FR-015、US3-1、US3-2、SC-004、SC-005

#### TP-086 標記字串以純文字呈現

- **類型**　TDD Slice
- **選案來源**　C69
- **介面／seam**　F4 聊天輸入與聊天清單；B4 POST/GET messages
- **意圖**　防止訊息中的標記被當成元素渲染
- **前置條件**　環境「瀏覽器」，以原生操作建立同房雙席並進入對局
- **輸入**　A 在聊天欄輸入 `<b>將軍</b>` 並按傳送，B 觀看聊天清單
- **觀測通道**　B 的聊天項目文字與元素呈現；GET 訊息原文
- **預期輸出**　B 可見完整 `<b>將軍</b>` 及小明暱稱，沒有由該訊息產生的粗體標記元素，GET 文字相同
- **必須不變**　已確認的棋盤和輪替維持
- **預期 Red**　B 只看到變粗的「將軍」，括號和標記文字消失
- **需求依據**　FR-014、US3-3；UI §5；OpenAPI listMessages

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機雙前景頁，對手 2 秒內見新棋步與回合 | NFR 驗證 | TP-033 | 以真雙頁量測 4 局、12 次確認至呈現的完整路徑 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 | US1 | TP-002、TP-003、TP-027 |
| FR-002 | US1 | TP-001、TP-003、TP-004、TP-005、TP-006 |
| FR-003 | US1 | TP-001、TP-008、TP-009、TP-027 |
| FR-004 | US1 | TP-011、TP-027、TP-028、TP-029 |
| FR-005 | US1、US2 | TP-001、TP-011、TP-012、TP-013、TP-014、TP-015、TP-016、TP-017、TP-020、TP-027、TP-039、TP-040、TP-041、TP-042、TP-054、TP-055、TP-056、TP-057、TP-065、TP-066 |
| FR-006 | US1、US2 | TP-017、TP-021、TP-022、TP-023、TP-027、TP-064 |
| FR-007 | US1 | TP-005、TP-010、TP-026 |
| FR-008 | US2 | TP-043、TP-044、TP-045、TP-046、TP-058、TP-059、TP-060、TP-061、TP-062、TP-063、TP-064、TP-065 |
| FR-009 | US2、US3 | TP-041、TP-056、TP-066、TP-067、TP-068、TP-071、TP-080、TP-083 |
| FR-010 | US2、US3 | TP-034、TP-035、TP-036、TP-037、TP-038、TP-039、TP-040、TP-041、TP-042、TP-043、TP-044、TP-045、TP-046、TP-047、TP-048、TP-049、TP-050、TP-051、TP-052、TP-053、TP-054、TP-055、TP-056、TP-057、TP-058、TP-059、TP-060、TP-061、TP-063、TP-068、TP-069、TP-070、TP-071、TP-076、TP-080、TP-081、TP-082、TP-083、TP-084 |
| FR-011 | US1、US2、US3 | TP-024、TP-026、TP-069、TP-071、TP-079 |
| FR-012 | US3 | TP-072、TP-076、TP-077、TP-080、TP-081、TP-082、TP-083、TP-084、TP-085 |
| FR-013 | US1、US3 | TP-026、TP-073、TP-074、TP-075、TP-085 |
| FR-014 | US3 | TP-072、TP-086 |
| FR-015 | US1、US2、US3 | TP-001、TP-019、TP-069、TP-071、TP-072、TP-076、TP-077、TP-078、TP-079、TP-085 |
| FR-016 | US1、US2、US3 | TP-002、TP-003、TP-006、TP-007、TP-008、TP-009、TP-010、TP-018、TP-019、TP-020、TP-024、TP-025、TP-026、TP-038、TP-039、TP-040、TP-042、TP-043、TP-044、TP-046、TP-048、TP-053、TP-054、TP-055、TP-057、TP-058、TP-059、TP-061、TP-062、TP-064、TP-065、TP-070、TP-074、TP-075、TP-077、TP-078、TP-081、TP-084 |
| FR-017 | US1 | TP-030、TP-031 |
| FR-018 | US1 | TP-032 |
| NFR-001 | US1 | TP-033 |
| SC-001 | US1 | TP-027 |
| SC-002 | US1 | TP-033 |
| SC-003 | US1 | TP-018 |
| SC-004 | US2、US3 | TP-069、TP-071、TP-079、TP-085 |
| SC-005 | US3 | TP-074、TP-075、TP-085 |
| US1-1 | US1 | TP-003、TP-027 |
| US1-2 | US1 | TP-004、TP-005 |
| US1-3 | US1 | TP-009、TP-027 |
| US1-4 | US1 | TP-011、TP-027、TP-028、TP-029 |
| US1-5 | US1 | TP-012、TP-013、TP-014、TP-015、TP-016、TP-017 |
| US1-6 | US1 | TP-021、TP-022、TP-023、TP-027 |
| US1-7 | US1 | TP-005、TP-010 |
| US1-8 | US1 | TP-030、TP-031、TP-032 |
| US2-1 | US2 | TP-062 |
| US2-2 | US2 | TP-067、TP-071 |
| US2-3 | US2 | TP-069、TP-071 |
| US2-4 | US2 | TP-034、TP-035、TP-036、TP-037、TP-038、TP-049、TP-050、TP-051、TP-052、TP-053、TP-071 |
| US3-1 | US3 | TP-085 |
| US3-2 | US3 | TP-073、TP-074、TP-075、TP-085 |
| US3-3 | US3 | TP-086 |

- FR-017、FR-018、SC-001、NFR-001、SC-002 用瀏覽器驗證。HTTP 與 Store 沒有模式入口、視覺、操作控制或雙頁時間的觀測能力。連四規則另有後端 FR-006 斷言。
- SC-003 的同手同時提交以後端驗收，使用同操作識別與提交首讀。瀏覽器保留可操作畫面和同步驗收；畫面可能由重繪掩蓋重複提交的效果。
- 其他需求依公開入口取證。精確期限、收據、跨房競爭及保存值使用後端，原席重整、呈現、回合操作和訊息純文字由瀏覽器補足。

## 風險與未涵蓋

- **C74，交易中斷**　若缺可控制「棋步或訊息已變更、收據尚未提交」的公開失敗注入點，無法獨立證明故障時無部分提交。正常保存及重送由 TP-018、TP-077、TP-078、TP-019、TP-078 規劃取證。
- **C75，定時評估失敗重試**　缺可指定評估交易中斷時點的控制，無法證明失敗後重新以原最後在線時間評估。TP-047、TP-048 保護正常評估提交和唯一裁定。
- **HTTP 到期寫入歸因**　研究 §3 的 `online` 排程也可以保存裁定。固定 Clock 及停止自動同步可限制變因，仍需確認排程停用或寫入順序證據。選取的直接 Store 案保護相同角色及時間下的落子、離房、同步和評估的交易效果，HTTP 另驗公開接線和回應。各時間情境的 HTTP 結果只證明可見回應及確認得到的終態。
- **聊天到期**　TP-081、TP-082、TP-083、TP-084 依 HTTP 合約檢查送訊資格及可讀狀態。公開摘錄缺同效果的聊天寫入入口。雙席均過期的 TP-084 缺可保證合法的 GET 讀者或具名唯讀訊息入口，因而無法獨立確認訊息未寫入。若能查明具會籍的讀者，可依該案首讀流程比對。
- **上線前提**　HTTP 路由、端到端時間、實際 Clock／先手注入與 HTTP-free 遷移均待環境建成驗證。來源提供公開宣告、SELECT 摘錄及環境接線範例。Controller 摘錄沒有可核實的路由內容；錯誤結構與狀態依 OpenAPI。
- **可觀測資料**　members 只回有效席。離房後無法透過它直接確認已釋出席的最後在線記錄，案例比對仍可觀測的成員與裁定。後端未指定的繁體錯誤訊息只驗可理解與對應原因，UI 指定文案依 UI §4–5。
- **瀏覽器控制**　TP-028、TP-029 的逐回應交付需在真接線確認。未有具名公開前端狀態模組，因此沒有以 Node 狀態測試宣稱保護這條路徑。人機案保護模式、輪替與可操作性，參考資料未含既有 AI 策略細節。
