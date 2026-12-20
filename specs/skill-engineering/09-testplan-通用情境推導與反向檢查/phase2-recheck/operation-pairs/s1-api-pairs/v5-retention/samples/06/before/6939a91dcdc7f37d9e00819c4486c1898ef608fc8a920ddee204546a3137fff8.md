# 四子棋線上雙人對戰測試規劃

Phase 2 步驟 5。以下是測試選案與預期結果。專案來源路徑以 project 為根。引用候選時沿用 [candidates.md](candidates.md) 的前提及公開介面。規格與依據為 project/specs/001-connect-four-online/ 下的 [spec.md](project/specs/001-connect-four-online/spec.md)、[plan.md](project/specs/001-connect-four-online/plan.md)、[research.md](project/specs/001-connect-four-online/research.md)、[techstack.md](project/specs/001-connect-four-online/techstack.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[資料模型](project/specs/001-connect-four-online/data/data-model.dbml) 和 [畫面規劃](project/specs/001-connect-four-online/ui/plan.md)。

## 測試範疇

- 保護建房、席位與準備、盤面交易與終局、在線資格、留言、身份隔離、重送與重啟恢復。拒絕的落子保留棋步及手數。已到期的命令仍應在回應前保存應有裁定。依 OpenAPI 的 info.description、各操作與候選中的語意核對。
- 不納入對戰技能、公開配對、會員、排行、再戰、跨裝置接管與歷史清單，依 spec.md 的 Out of Scope。部分寫入後回滾、首讀能力不足的歸因及部分既有模式行為見風險。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 自空環境建立准入、準備、行棋、快照及公開保存觀測。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用同房原身份、已確認棋步與同步。US2 復原基本棋局；含訊息的復原在 US3。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用有效席位、期限與重啟。先驗證 B4 讀寫再檢查含聊天的恢復及期限。 |

## 測試組

| 組別 | 層級與工具 | 介面 | 依據與執行命令 |
| --- | --- | --- | --- |
| 後端 | JUnit 5 公開規則、Spring Boot Test HTTP、Testcontainers MySQL、JaCoCo | B1–B4、D1–D4 | research.md §§1、4，mvn -f connect-four/backend/pom.xml verify |
| 前端 | Playwright Chromium 真雙頁；可用公開狀態入口後用 Node test runner | F1–F4 | research.md §§2、4，npm --prefix connect-four/frontend run test:e2e；npm --prefix connect-four/frontend test 供前端狀態開發使用。 |

## 待開發系統介面

畫面、合約、資料欄引用以上同目錄的 ui/plan.md、contracts/openapi.yaml、data/data-model.dbml。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | 畫面 §3.3 O1、O5，§4、§5 | US1 | 前端 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | 畫面 §§2、3.3 O2、3.4、4、5 | US1、US2、US3 | 前端 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | 畫面 §3.3 O3、§3.4、§§4–5 | US2、US3 | 前端 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | 畫面 §3.3 O4、§§4–5 | US3 | 前端 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | 合約 createRoom、joinRoom、markReady、Receipt | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | 合約 playMove、GameSnapshot、info.description | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | 合約 syncRoom、leaveRoom；資料 D2/D3；plan.md B3 定時評估 | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | 合約 sendMessage、listMessages、Message、Receipt | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | 資料 D1，席位及操作結果約束 | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | 資料 D2，棋步順序與終態 | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | 資料 D3，last_seen_at | US1、US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | 資料 D4，sequence_number；合約 listMessages | US3 | 後端 |

## 測試資料與環境

- **Store**：每案空的 MySQL 8.4 InnoDB connect_four_test，先完成專案遷移，獨立連線讀取。期限直呼環境只建構 OnlineRoomStore(Connections)，使用該庫的連線來源，無 HTTP context。參考研究 §3、§4 及 OnlineTestEnvironment 公開連線能力。Store 的實際交易效果待驗證。
- **隔離 HTTP**：同一空庫每案初始化，服務經專案線上設定啟動。重啟個案只重啟同一 HTTP 服務，保留同資料庫、原憑證、同一時鐘。回應遺失案例保存伺服器或獨立觀測端的成功證據，客戶端不收到完整回應。只憑重送成功不足以證明第一次已提交。
- **雙頁**：隔離驗收埠 5194／8194，三個獨立 Chromium 分頁身分（兩位成員，第三頁依案例啟用）。時序控制用業務時鐘，雙頁同步門檻另用同一單調經過時間且無人工延遲。驗收端與正式接線、工具可執行性見 research.md §4。
- **時間**：T0 = 2026-12-13T00:00:00Z，UTC 微秒。基本案例固定在 T0。期限房只按資料逐次推進。令 A 在 T0+26 或 T0+20 更新最後在線時，實際上原 A 在這兩時點仍可返回，先完成並從 members 確認 A 最後在線；B 維持 T0。兩次操作的先後用前件完成且可首讀後才放行後件。重疊案例只要求觀察到規格允許的結果集合。
- **身份及參數**：A 小明、B 小華、C 小美，各用獨立的高熵測試憑證。HTTP 房碼、房間、會員、棋局識別自成功回應取得。U1、U2 等為固定測試 UUID，格式 00000000-0000-4000-8000-0000000000NN（NN 為十進位兩位編號）；各案隔離，未指定 ID 時為此案下一個未用 UUID。Store 初始 R1、MA、MB、G1 使用同格式結尾 91–94 的值，HA/HB 與 RA 為不同的 32 bytes（分別重複 0x11、0x22、0x33）；重送沿用首次摘要，改動操作需另一摘要。若要從 HTTP 復用 Store 命令，以當次合法請求及規劃的憑證與請求摘要轉換取得實參，合同與宣告缺轉換細節時見 R2。先手一般固定 A，指定雙分支時逐房選定先手。棋盤欄由左至右 1–7，列從底部算 1–6。
- **請求和首讀**：create body 為 operationId、nickname；join 加 code；ready、leave 只有 operationId；play 加 gameId、turnNumber、columnNumber；chat 加 messageText。sync 無 body。成功資料與缺席情境分別使用有效 Bearer 與案列資格。要求回應前保存時，在回應完成後、任何可能改寫的觀測以前用獨立連線讀 savedGame／moves／members。聊天先用合資格原席的 GET；該路徑只讀。對可能跨越期限的案例，只安排表中目標請求與讀取，其他用戶端輪詢不啟動。排程隔離與寫入歸因見 R1–R3。

| Fixture | 內容 | 透過公開邊界建立 | 最早可用 |
| --- | --- | --- | --- |
| 單席房 | 小明等候朋友 | A 用 U1、暱稱小明建房，使用回應的 code、id、youMemberId | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華皆未準備 | 單席房；B 用 U2、小華、原 code 加入 | US1 BE-02 之後 |
| A 已準備 | A 準備，B 未準備 | 雙席等候房，A 用 U3 準備 | US1 BE-04 之後 |
| 雙席空棋局 | 空盤，A 為先手 | A 已準備，B 用 U4 準備並指定抽籤結果 A | US1 BE-05 之後 |
| 已確認一手 | A 第 1 手欄 3 | 雙席空棋局，A 用 U5 送原 gameId、第 1 手欄 3 | US1 BE-06 之後 |
| 六手待連四 | A 有三顆在欄 1，B 有三顆在欄 2 | 雙席空棋局；雙席以 U5–U10 依序下欄 1、2、1、2、1、2 | US1 BE-06 之後 |
| 七手終局 | A 直連四 | 六手待連四，A 用 U13 以原 gameId 送第 7 手欄 1 | US1 BE-28 之後 |
| 期限房 | 初始化到 T0，一手已確認，原兩席各持有原憑證 | 已確認一手後確認兩席最後在線 T0；按「時間」更新指定方。需隔離 Store 寫入歸因時，以 DB-01 建房並透過 Store 的 joinRoom、ready、play、sync 依相同公開動作建立，需先通過 R2 的實作前提 | HTTP：US1 BE-06 之後；Store：DB-03 建立能力後 |
| 一則已確認訊息 | A 原文「你好」 | 已確認一手，A 用 U7 發訊，由 B4 GET 確認 | US3 BE-52 之後 |

## 選擇結論與 seams

| 公開 seam | 介面 | 能抓到 | 抓不到或選用條件 |
| --- | --- | --- | --- |
| 模式選單、房碼表單、準備；各欄按鈕 | F1、F2 | 可見座位、操作提示、模式、回合與鎖盤、舊回應錯置 | 同一 UI 提示可由不同的保存結果造成，持久效果另以 Store 或 HTTP 驗證。 |
| 原頁重整、離房、等待與結果、聊天輸入和文字節點 | F3、F4 | 原頁恢復、認輸、等待、可用操作、訊息顯示及順序 | 畫面輪詢可能觸發新裁定。使用者旅程保留；首因由具名下層公開邊界比對。 |
| 建房、加入、準備、落子各 POST | B1、B2 | Bearer、錯誤映射、交易回應、快照與收據 | 同名領域規則只可查棋盤或判定。Store addMove 具資料效果，缺行棋資格、收據、期限語意，僅供公開存取案例。 |
| 同步、離房各 POST；實際背景排程 | B3 | 同步的原角色、續期、釋位、結果與快照；背景在無請求時的更新 | 同步本身是寫入者，不能當保存首讀。排程呼叫點僅有參考宣告；實際接線與歸因見 R1。 |
| POST／GET messages | B4、D4 | 發訊、權限、確切文字與序號；GET 以合法席位唯讀訊息 | 無公開 Service／Store 聊天操作證據。保留真 HTTP；兩席皆逾期時查原訊息的限制見 R3。 |
| Store registerRoom／joinRoom／ready／members | D1 | 原席位、準備、最後在線獨立讀回；有完整契約的 Store 寫入可避開 HTTP 排程 | createRoom／addMember 不含完整命令和收據。members 過濾離席，不回傳已存房態或收據。 |
| Store play／moves／savedGame | D2 | 保存棋序、勝方及結果；隔離寫入者後可抓命令漏保存 | 讀取沒有無請求時的房態、渲染或錯誤映射。 |
| Store sync／leave／assessRooms；members | D1、D2、D3 | 以原席的 resolved tokenHash 操作；獨立讀原時間、釋席、終局；Clock 顯式推進 | 須驗明同一資格判定、提交語意。領域 evaluate/checkIn/resign 僅判盤面／時間部分。 |
| OnlineRoomService create／join／ready／play／leave／sync | B1、B2、B3 | 已宣告接收原 Authorization，能作為比較候選 | 完整實作及不啟動排程的服務建構未證實。保留 HTTP 和有獨立連線能力的 Store。 |

從建房到首讀，如安排另一席同步、目標客戶端輪詢或排程，均可能改變首次期限效果。TM-115–124 與 TM-136、TM-139–144 分別保留角色、門檻前後、先後和原操作；落子、同步、離房可規劃 Store 對照，並保留 HTTP 與雙頁。發訊的 TM-125–129、TM-137P、TM-1413 依 B4 合約保留原角色和命令，GET 只取證，D2/D3 取棋局與時間。兩席皆逾期、未處理與已終局各自區分。定時評估直接操作採 Store.assessRooms；它可代表定時的資料處理能力，實際背景接線由獨立 HTTP 情境檢查。

## 測試案例

**比對方式**　「等於／相同」比較所列欄位型別與值。「恰為／只有」同時檢查筆數，若列出順序則依列出順序比對。回合、棋盤逐格、棋步有序、訊息序號及對應人比對。資料維持指輸入前後從同一通道取回的指定可觀察資料相同。拒絕同時觀察 HTTP 結果及適用的保存狀態；錯誤碼無明確優先序時，斷言合約指定的可接受行為。「回應不含」檢查整份回應。重疊組的成功者取實際收據及保存值，無法由起跑順序得知。訊息序號首筆為 1 出自 D4，後續用先前合法收據比對。2 秒門檻含等於。



### US1 與朋友從建房玩到終局


#### DB-01 建房後可從新連線讀回初始席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：建房後可從新連線讀回初始席位
- **前置條件**：環境「Store」
- **輸入**：registerRoom(R1,「K7M4PX」,MA,「小明」,HA,U1,RA,T0)。
- **觀測通道**：Admission；以新連線讀 members(R1)、savedGame(R1)。
- **預期輸出**：Admission 的房間、席位為 R1、MA；成員恰有 MA／小明，未準備，最後在線為 T0；棋局查無。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：成功回傳 MA，但獨立連線讀不到 MA。
- **需求依據**：FR-001、FR-015；候選 [第 43 列](candidates.md#L43)


#### DB-02 棋局與棋步可跨連線有序讀回

- **類型**：TDD Slice
- **介面／seam**：D2／OnlineRoomStore.createGame、addMove、moves、savedGame
- **意圖**：棋局與棋步可跨連線有序讀回
- **前置條件**：環境「Store」；以 DB-01 建 R1／MA，另以公開 addMember(R1,MB,「小華」,YELLOW,HB,T0) 建第二席。
- **輸入**：createGame(R1,G1,MA,T0)，依序 addMove(G1,1,3)、addMove(G1,2,3)。
- **觀測通道**：獨立連線 moves(G1)、savedGame(R1)。
- **預期輸出**：有序棋步恰為 (1,3)、(2,3)；棋局為 G1、先手 MA、in_progress、無勝方。
- **必須不變**：DB-01、addMember 建立的兩席仍在。
- **預期 Red**：只讀回第一手，或棋步順序為 (2,3)、(1,3)。
- **需求依據**：FR-015；候選 [第 58 列](candidates.md#L58)


#### BE-01 房主取得可分享的房碼

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：房主取得可分享的房碼
- **前置條件**：環境「隔離 HTTP」
- **輸入**：A 送 U1 與 nickname=「小明」。
- **觀測通道**：HTTP 回應、D1 members。
- **預期輸出**：201；room.code 非空，room.status=waiting，game=null；youMemberId 為唯一成員，暱稱「小明」。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：201 的等候房缺房碼或房主席位。
- **需求依據**：FR-001、FR-015、US1-1；候選 [第 43 列](candidates.md#L43)


#### BE-02 朋友加入房主的同一房間

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：朋友加入房主的同一房間
- **前置條件**：Fixture「單席房」
- **輸入**：B 送 U2、暱稱「小華」及 A 回傳的 code。
- **觀測通道**：HTTP 回應、D1 members。
- **預期輸出**：201；房間識別等於 A 的房間；成員恰為 A、B，識別與席色各不同。
- **必須不變**：A 的會員識別、暱稱與房碼不變。
- **預期 Red**：201 回傳另一房或 B 取得 A 的席位。
- **需求依據**：FR-001、FR-002、US1-1；候選 [第 44 列](candidates.md#L44)


#### BE-03 同步只回傳原席的當前房間快照

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：同步只回傳原席的當前房間快照
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A、B 各送一個無 body 的原席同步。
- **觀測通道**：兩次 HTTP 回應與 D1 members。
- **預期輸出**：兩次 200；同一房、同樣的兩位成員與 game=null；youMemberId 分別指向 A、B。
- **必須不變**：兩席識別、暱稱與準備不變。
- **預期 Red**：B 取得 A 的 youMemberId。
- **需求依據**：FR-001、FR-011、US1-1


#### BE-04 單席準備維持等候

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：單席準備維持等候
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A 送 U3。
- **觀測通道**：HTTP 回應、D1 members、D2 savedGame。
- **預期輸出**：200，A 的 ready=true，game=null；保存尚無棋局。
- **必須不變**：B 仍未準備，房與兩席相同。
- **預期 Red**：一人準備即開局。
- **需求依據**：FR-003、US1-3；候選 [第 53 列](candidates.md#L53)


#### BE-05 第二席準備以指定先手開出唯一空局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：第二席準備以指定先手開出唯一空局
- **前置條件**：Fixture「A 已準備」
- **輸入**：B 送 U4；各用獨立房令抽籤結果依次是 A、B。
- **觀測通道**：回應、D2 savedGame，再由 B3 各取一次快照。
- **預期輸出**：200；兩頁同一 game.id，firstMemberId、currentMemberId 皆為該組設定的先手；moveCount=0 且 42 格為 null。
- **必須不變**：兩席身分與 A 的準備維持。
- **預期 Red**：B 被指定先手的組仍選 A，或雙方讀到不同 game.id。
- **需求依據**：FR-003、US1-3；候選 [第 54 列](candidates.md#L54)


#### BE-06 合法落子填入本欄最低空格並交給對手

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：合法落子填入本欄最低空格並交給對手
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 送 U5、gameId、turnNumber=1、columnNumber=3；B 再以 U6 送 turnNumber=2、columnNumber=3。
- **觀測通道**：兩次 HTTP 回應、D2 moves；各玩家 B3 快照。
- **預期輸出**：各 200。第 1 手為欄 3 列 1 的 A 色、輪到 B。第 2 手為欄 3 列 2 的 B 色、輪到 A；兩頁棋盤、手數一致。
- **必須不變**：原房、棋局、席位與先手相同；第二手後第一手仍在。
- **預期 Red**：第二手覆寫底格或回合仍是 B。
- **需求依據**：FR-004、FR-005、US1-4；候選 [第 58 列](candidates.md#L58)


#### BE-07 拒絕以空白暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：拒絕以空白暱稱建房
- **前置條件**：環境「隔離 HTTP」
- **輸入**：A 送 U1，nickname="  "。
- **觀測通道**：HTTP 回應。
- **預期輸出**：400 INVALID_NICKNAME。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：空白暱稱得到 201。
- **需求依據**：FR-001；候選 [第 45 列](candidates.md#L45)


#### BE-08 拒絕以空白暱稱入房

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：拒絕以空白暱稱入房
- **前置條件**：Fixture「單席房」
- **輸入**：B 送 U2、原房碼、nickname="  "。
- **觀測通道**：HTTP 回應、D1 members。
- **預期輸出**：400 INVALID_NICKNAME。
- **必須不變**：只保留 A 席。
- **預期 Red**：B 以空白暱稱取得席位。
- **需求依據**：FR-001；候選 [第 45 列](candidates.md#L45)


#### BE-09 缺房碼

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：缺房碼
- **前置條件**：環境「隔離 HTTP」
- **輸入**：B 送 U2、nickname=「小華」、code=""。
- **觀測通道**：HTTP 回應。
- **預期輸出**：400，錯誤指出房碼缺少或無效。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：缺房碼依然入房。
- **需求依據**：FR-001；候選 [第 46 列](candidates.md#L46)


#### BE-10 未知房碼

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：未知房碼
- **前置條件**：環境「隔離 HTTP」
- **輸入**：在空庫，C 送 U3、nickname=「小美」、code="K7M4PX"。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404 ROOM_NOT_FOUND
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：未存在的房碼得到 201。
- **需求依據**：FR-002、US1-2；候選 [第 47 列](candidates.md#L47)


#### BE-11 房滿

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：房滿
- **前置條件**：Fixture「雙席等候房」
- **輸入**：C 送 U7、nickname=「小美」及原房碼。
- **觀測通道**：HTTP 回應、D1 members。
- **預期輸出**：409 ROOM_FULL，仍為 A、B
- **必須不變**：原成員仍恰為 A、B。
- **預期 Red**：C 取代 B 或得到第三席。
- **需求依據**：FR-002、US1-2；候選 [第 49 列](candidates.md#L49)


#### BE-12 同憑證另送加入

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：同憑證另送加入
- **前置條件**：Fixture「雙席等候房」
- **輸入**：B 以自己的原憑證送 U7、原房碼及暱稱「小華」。
- **觀測通道**：HTTP 回應、D1 members。
- **預期輸出**：409 ALREADY_JOINED，原會員識別不變
- **必須不變**：A、B 識別不變。
- **預期 Red**：B 被新 ID 重新分配會員。
- **需求依據**：FR-016；候選 [第 51 列](candidates.md#L51)


#### BE-13 兩訪客爭最後一席

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：兩訪客爭最後一席
- **前置條件**：Fixture「單席房」
- **輸入**：同時放行 B(U2,小華)、C(U7,小美) 對 A 房碼的加入。
- **觀測通道**：兩次 HTTP 回應、D1 members。
- **預期輸出**：恰一個 201、一個房滿，保存 A 與勝出者
- **必須不變**：房主 A 仍在。
- **預期 Red**：兩位訪客都成功，或成功者的會員和保存席不同。
- **需求依據**：FR-002、FR-016；候選 [第 52 列](candidates.md#L52)


#### BE-14 雙席同時準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：雙席同時準備只開一局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：同時放行 A 的 U3 與 B 的 U4；兩次完成後由兩席各同步。
- **觀測通道**：兩次回應，以及已提交後兩個 B3 快照與 D2 savedGame。
- **預期輸出**：兩席只觀察一個相同的 game.id，空盤且同一先手。
- **必須不變**：原房與兩席不變。
- **預期 Red**：不同的準備請求產生不同棋局 ID。
- **需求依據**：FR-003、FR-016；候選 [第 55 列](candidates.md#L55)


#### BE-15 開局後的新準備不另開局

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：開局後的新準備不另開局
- **前置條件**：Fixture「已確認一手」
- **輸入**：A 以 U7 再送準備。
- **觀測通道**：B1 回應、D2 savedGame。
- **預期輸出**：保有原 game.id，沒有新開局；成功回原棋局快照。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：後續準備清空已確認的一手。
- **需求依據**：FR-003、FR-016；候選 [第 55 列](candidates.md#L55)


#### BE-16 拒絕非當前席

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：拒絕非當前席
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：B 送第 1 手欄 3；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：409 WRONG_TURN，不寫入棋步。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：B 的棋子出現在底列。
- **需求依據**：FR-005、US1-5；候選 [第 59 列](candidates.md#L59)


#### BE-17 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：拒絕過時手數
- **前置條件**：Fixture「已確認一手」
- **輸入**：輪到 B，B 送第 1 手欄 3；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：409 STALE_TURN，不寫入棋步。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：舊手被接受為第 2 手。
- **需求依據**：FR-005、US1-5；候選 [第 60 列](candidates.md#L60)


#### BE-18 拒絕另一棋局識別

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：拒絕另一棋局識別
- **前置條件**：Fixture「雙席空棋局」；另建一個空局
- **輸入**：A 對原房送另一房的 gameId、第 1 手欄 3；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：409 STALE_TURN，不寫入棋步。
- **必須不變**：兩房原棋序與結果不變。
- **預期 Red**：任一房被加入棋步。
- **需求依據**：FR-005、US1-5；候選 [第 61 列](candidates.md#L61)


#### BE-19 拒絕已滿欄

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：拒絕已滿欄
- **前置條件**：Fixture「雙席空棋局」；以 BE-06 的合法流程在欄 3 交替下滿 6 手
- **輸入**：A 送第 7 手欄 3；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：409 COLUMN_FULL，不寫入棋步。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：第 7 手被接受。
- **需求依據**：FR-005、US1-5；候選 [第 62 列](candidates.md#L62)


#### BE-20 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：拒絕越界欄
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 送第 1 手欄 0、8，各用獨立房；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：400 INVALID_COLUMN，不寫入棋步。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：欄 0 或欄 8 被接受。
- **需求依據**：FR-005、US1-5；候選 [第 63 列](candidates.md#L63)


#### BE-21 接受兩端合法欄

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：接受兩端合法欄
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 用 U7 送第 1 手欄 1、欄 7，各用獨立房。
- **觀測通道**：HTTP 回應、D2 moves。
- **預期輸出**：各 200；各自落在所請欄的第 1 列。
- **必須不變**：房與兩席不變。
- **預期 Red**：欄 7 合法卻被拒。
- **需求依據**：FR-005、US1-5；候選 [第 63 列](candidates.md#L63)


#### BE-22 未開局不能落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：未開局不能落子
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A 送 gameId=G1、第 1 手欄 3；每組用 U7，未另寫 gameId 時用原局。
- **觀測通道**：HTTP 回應，D2 savedGame 及已知棋局的 moves。
- **預期輸出**：409 GAME_UNAVAILABLE，不寫入棋步。
- **必須不變**：仍未建立棋局，雙席維持原值。
- **預期 Red**：未準備即出現棋步。
- **需求依據**：FR-005、US1-5；候選 [第 64 列](candidates.md#L64)


#### BE-23 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：橫連四
- **前置條件**：Fixture「雙席空棋局」；保持在線，按輸入欄序先完成前綴。
- **輸入**：A、B 輪流按欄序 2,5,4,2,3,7,1 送命令，turnNumber 依序 1–7，原 gameId，操作 ID 依手數分配。目標為最後一手。
- **觀測通道**：各次 B2 回應、最後 D2 savedGame。
- **預期輸出**：前 6 手均 in_progress；第 7 手 connect_four、勝方為 A，currentMemberId、turnNumber 為 null。第 7 手 A，底列欄 1–4。
- **必須不變**：最後一手以前的每一手在首讀保持原順序與位置。
- **預期 Red**：第 7 手後仍 in_progress，或保存與此組不同的終局。
- **需求依據**：FR-006、US1-6；候選 [第 66 列](candidates.md#L66)、[第 78 列](candidates.md#L78)


#### BE-24 右上斜連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：右上斜連四
- **前置條件**：Fixture「雙席空棋局」；保持在線，按輸入欄序先完成前綴。
- **輸入**：A、B 輪流按欄序 6,6,1,7,7,7,4,5,6,3,5,3,7 送命令，turnNumber 依序 1–13，原 gameId，操作 ID 依手數分配。目標為最後一手。
- **觀測通道**：各次 B2 回應、最後 D2 savedGame。
- **預期輸出**：前 12 手均 in_progress；第 13 手 connect_four、勝方為 A，currentMemberId、turnNumber 為 null。第 13 手 A，最後落欄 7 列 4。
- **必須不變**：最後一手以前的每一手在首讀保持原順序與位置。
- **預期 Red**：第 13 手後仍 in_progress，或保存與此組不同的終局。
- **需求依據**：FR-006、US1-6；候選 [第 66 列](candidates.md#L66)、[第 79 列](candidates.md#L79)


#### BE-25 右下斜連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：右下斜連四
- **前置條件**：Fixture「雙席空棋局」；保持在線，按輸入欄序先完成前綴。
- **輸入**：A、B 輪流按欄序 5,2,6,7,2,3,2,3,2,4,3,3,4 送命令，turnNumber 依序 1–13，原 gameId，操作 ID 依手數分配。目標為最後一手。
- **觀測通道**：各次 B2 回應、最後 D2 savedGame。
- **預期輸出**：前 12 手均 in_progress；第 13 手 connect_four、勝方為 A，currentMemberId、turnNumber 為 null。第 13 手 A，最後落欄 4 列 2。
- **必須不變**：最後一手以前的每一手在首讀保持原順序與位置。
- **預期 Red**：第 13 手後仍 in_progress，或保存與此組不同的終局。
- **需求依據**：FR-006、US1-6；候選 [第 66 列](candidates.md#L66)、[第 80 列](candidates.md#L80)


#### BE-26 滿盤和局

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：滿盤和局
- **前置條件**：Fixture「雙席空棋局」；保持在線，按輸入欄序先完成前綴。
- **輸入**：A、B 輪流按欄序 2,6,5,2,3,4,7,3,2,2,3,3,4,3,5,7,2,4,7,3,2,5,5,7,7,7,1,1,4,6,6,5,1,1,1,6,6,6,5,1,4,4 送命令，turnNumber 依序 1–42，原 gameId，操作 ID 依手數分配。目標為最後一手。
- **觀測通道**：各次 B2 回應、最後 D2 savedGame。
- **預期輸出**：前 41 手均 in_progress；第 42 手 draw、勝方為 null，currentMemberId、turnNumber 為 null。第 42 手，draw，勝方空。
- **必須不變**：最後一手以前的每一手在首讀保持原順序與位置。
- **預期 Red**：第 42 手後仍 in_progress，或保存與此組不同的終局。
- **需求依據**：FR-006、US1-6；候選 [第 66 列](candidates.md#L66)、[第 81 列](candidates.md#L81)


#### BE-27 滿盤同時連四

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：滿盤同時連四
- **前置條件**：Fixture「雙席空棋局」；保持在線，按輸入欄序先完成前綴。
- **輸入**：A、B 輪流按欄序 1,4,2,5,7,5,7,2,5,4,2,5,1,7,6,1,1,7,2,6,6,3,3,7,2,3,4,2,3,1,6,1,6,6,3,3,5,4,7,4,5,4 送命令，turnNumber 依序 1–42，原 gameId，操作 ID 依手數分配。目標為最後一手。
- **觀測通道**：各次 B2 回應、最後 D2 savedGame。
- **預期輸出**：前 41 手均 in_progress；第 42 手 connect_four、勝方為 B，currentMemberId、turnNumber 為 null。第 42 手 B，connect_four，最後落欄 4 列 6。
- **必須不變**：最後一手以前的每一手在首讀保持原順序與位置。
- **預期 Red**：第 42 手後仍 in_progress，或保存與此組不同的終局。
- **需求依據**：FR-006、US1-6；候選 [第 66 列](candidates.md#L66)、[第 82 列](candidates.md#L82)


#### BE-28 第七手直連四完成後不再接收落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：第七手直連四完成後不再接收落子
- **前置條件**：Fixture「六手待連四」
- **輸入**：A 以 U13 送第 7 手欄 1；獨立首讀後 B 再用 U14 送原 gameId、第 8 手欄 2。
- **觀測通道**：兩個 B2 回應及各自的 D2 首讀。
- **預期輸出**：第一回 200、connect_four、A 勝及 7 手；第二回 409 GAME_FINISHED。
- **必須不變**：第二次指定命令前的 7 手與終局維持。
- **預期 Red**：第 8 手改變棋盤或既定勝方。
- **需求依據**：FR-005、FR-006、US1-5、US1-6；候選 [第 64 列](candidates.md#L64)


#### BE-29 開局與終局拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：開局與終局拒絕加入
- **前置條件**：Fixture「雙席空棋局」及 Fixture「七手終局」 各一房
- **輸入**：C 用 U7、暱稱「小美」及該房碼加入。
- **觀測通道**：HTTP 回應、D1 members、D2 savedGame。
- **預期輸出**：409 ROOM_UNAVAILABLE，舊位與棋局保持
- **必須不變**：既有兩席、棋局與棋序各保留。
- **預期 Red**：C 在進行或終局房取得席位。
- **需求依據**：FR-002、FR-011、US1-2；候選 [第 50 列](candidates.md#L50)


#### BE-30 等候房補位

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：等候房補位
- **前置條件**：Fixture「A 已準備」
- **輸入**：B 送 U7 離房；首讀後 C 用 U8、暱稱「小美」及原房碼加入，B 以原憑證無 body 同步。
- **觀測通道**：B3 leave 回應、D1 members／D2 savedGame 首讀；B1 join 與 B3 sync 回應。
- **預期輸出**：B 離房確定後僅 A 在房且 A.ready=false；C 201 取得空席；B 舊憑證同步為 403 ROOM_FORBIDDEN。
- **必須不變**：A 會員、房識別與房碼維持；未建立棋局。
- **預期 Red**：B 離房後 A 仍準備，或 C 無法補位。
- **需求依據**：FR-007、FR-011、US1-7；候選 [第 56 列](candidates.md#L56)


#### BE-31 最後一席離開使原房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：最後一席離開使原房碼失效
- **前置條件**：Fixture「單席房」
- **輸入**：A 送 U7 離房；首讀後 B 用 U8、暱稱「小華」及原房碼加入。
- **觀測通道**：離房回應、D1 members、B1 join 回應。
- **預期輸出**：離房確認，成員清單為空；B 的 join 404 ROOM_NOT_FOUND。
- **必須不變**：查無棋局仍保持。
- **預期 Red**：B 用原碼 201 重新取得席位。
- **需求依據**：FR-002、FR-007、US1-2、US1-7；候選 [第 57 列](candidates.md#L57)


#### BE-32 建房同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：建房同 ID 重送
- **前置條件**：環境「隔離 HTTP」
- **輸入**：A 用 U1 和小明建房；各用空庫做立即重送、遺失首回應後重送、兩請求重疊。
- **觀測通道**：兩次回應或記錄的伺服器首回應，D1 members。
- **預期輸出**：兩次 201、同 room.id、code、youMemberId 及原 receipt。
- **必須不變**：已確認 A 席仍唯一。
- **預期 Red**：重送獲配另一房碼。
- **需求依據**：FR-001、FR-015、FR-016；候選 [第 165 列](candidates.md#L165)


#### BE-33 加入同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：加入同 ID 重送
- **前置條件**：Fixture「單席房」
- **輸入**：B 用 U2 和小華加入；立即重送、重疊、成功後開局再重送分開做。
- **觀測通道**：兩次回應、D1 members；開局組另 D2。
- **預期輸出**：兩次 201、同 B 識別和 receipt；開局組的 room 可顯示原已開棋局。
- **必須不變**：A 原席不變；後送未增加席位。
- **預期 Red**：第二次因房已滿而拒絕，或回新會員。
- **需求依據**：FR-002、FR-016；候選 [第 166 列](candidates.md#L166)


#### BE-34 準備同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：準備同 ID 重送
- **前置條件**：Fixture「A 已準備」
- **輸入**：B 用 U4 確認；立即、首回應遺失、重疊三組各送相同請求兩次。
- **觀測通道**：回應、D2 savedGame、雙席 B3 快照。
- **預期輸出**：兩次 200、同 receipt，最多一局，先手一致。
- **必須不變**：A 已準備的席位維持。
- **預期 Red**：仍以新 game.id 回第二次。
- **需求依據**：FR-003、FR-016、US1-3；候選 [第 167 列](candidates.md#L167)


#### BE-35 同一手同時提交

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：同一手同時提交
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 同時送兩次 U5、原 gameId、第 1 手欄 3。
- **觀測通道**：兩次回應、D2 moves、B3 快照。
- **預期輸出**：兩次 200 且 receipt 相同，只有 (1,3)，回合正是 B。
- **必須不變**：房、席、先手不變。
- **預期 Red**：兩個不同收據或出現第二顆棋。
- **需求依據**：FR-005、SC-003、FR-016；候選 [第 168 列](candidates.md#L168)


#### BE-36 落子成功回應遺失，之後才重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子成功回應遺失，之後才重送
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 送 U5、第 1 手欄 3，確認已保存但忽略首回應。B 用 U6 確認第 2 手欄 4；A 重送原請求。
- **觀測通道**：D2 首讀三次與最後 B2 回應。
- **預期輸出**：重送仍 200，receipt 指第 1 手欄 3；room 若有棋局須呈現目前 2 手。
- **必須不變**：原兩手與回合保持。
- **預期 Red**：重送錯誤地增加第三手或回 B 的收據。
- **需求依據**：FR-015、FR-016；候選 [第 169 列](candidates.md#L169)


#### BE-37 同一玩家兩個 ID 爭同一手

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：同一玩家兩個 ID 爭同一手
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 用 U5 與 U6 分送第 1 手欄 3、4；兩種已完成前件的順序與一次重疊分別用新房。
- **觀測通道**：兩個回應、D2 moves 與回合。
- **預期輸出**：恰一個 200；另一個落子拒絕；只保存成功回應所指的欄並換給 B。順序組先送者成功。
- **必須不變**：房、席、先手不變。
- **預期 Red**：兩個不同 ID 均確認同一手。
- **需求依據**：FR-005、FR-016；候選 [第 170 列](candidates.md#L170)


#### BE-38 離房同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房同 ID 重送
- **前置條件**：Fixture「A 已準備」
- **輸入**：B 用 U7 離房，確認後再用原憑證及 U7 重送。
- **觀測通道**：兩次回應、D1 members。
- **預期輸出**：200 且原 receipt 一致，重送 room=null，仍只剩 A，未準備。
- **必須不變**：原 A 識別與房碼維持。
- **預期 Red**：已離席者的原請求重送變 403。
- **需求依據**：FR-007、FR-008、FR-016；候選 [第 171 列](candidates.md#L171)


#### BE-39 重播原拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：重播原拒絕
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：B 用 U7 送第 1 手欄 3，取得 WRONG_TURN。A 確認第 1 手欄 4 後，B 照原請求重送。
- **觀測通道**：首次及重送的 HTTP 回應、D2 moves。
- **預期輸出**：重送仍 409 WRONG_TURN，沒有 B 的新棋步。
- **必須不變**：A 的第一手保留。
- **預期 Red**：原拒絕被重算成 STALE_TURN 或接受。
- **需求依據**：FR-016；候選 [第 174 列](candidates.md#L174)


#### BE-40 重播原拒絕

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：重播原拒絕
- **前置條件**：Fixture「雙席等候房」
- **輸入**：C 用 U7、暱稱小美和原房碼加入取得 ROOM_FULL。B 用 U8 離房後 C 原樣重送。
- **觀測通道**：首次及重送回應、D1 members。
- **預期輸出**：重送仍 409 ROOM_FULL；目前空席不被占用。
- **必須不變**：A 與原房碼保留。
- **預期 Red**：重送拒絕變為成功。
- **需求依據**：FR-016；候選 [第 174 列](candidates.md#L174)


#### BE-41 同 ID 改欄須拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：同 ID 改欄須拒絕
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：A 用 U5 第 1 手欄 3 確認後，同 U5 改欄 4，另留第二筆於首筆完成前重疊的房。
- **觀測通道**：兩回應及兩次 D2 首讀。
- **預期輸出**：順序組 409 OPERATION_CONFLICT；重疊組恰一筆成功另一筆 OPERATION_CONFLICT。
- **必須不變**：成功欄、棋步收據保留且只有一手。
- **預期 Red**：變更欄得到舊成功，或兩欄皆保存。
- **需求依據**：FR-016；候選 [第 175 列](candidates.md#L175)


#### BE-42 同 ID 改房目標須拒絕

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：同 ID 改房目標須拒絕
- **前置條件**：Fixture「雙席空棋局」；A 的同憑證再建一個 A 先手空局
- **輸入**：A 在房一以 U5 送第 1 手欄 3，確認後在房二以同 U5 送合法第 1 手欄 3。
- **觀測通道**：兩房 D2 首讀、B2 回應。
- **預期輸出**：房二 409 OPERATION_CONFLICT。
- **必須不變**：房一原手與房二空盤保持。
- **預期 Red**：房二接受同一鍵。
- **需求依據**：FR-016；候選 [第 175 列](candidates.md#L175)


#### BE-43 同 ID 改動作須拒絕

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：同 ID 改動作須拒絕
- **前置條件**：Fixture「單席房」
- **輸入**：A 用原建房 U1 送此房準備，該請求若使用新 ID 為可用動作。
- **觀測通道**：B1 回應、D1 members、D2 savedGame。
- **預期輸出**：409 OPERATION_CONFLICT，原建房收據不變。
- **必須不變**：A 原座位未準備，棋局仍無。
- **預期 Red**：原建房鍵可拿來準備。
- **需求依據**：FR-016；候選 [第 175 列](candidates.md#L175)


#### BE-44 跨房爭同收據鍵只提交一房

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：跨房爭同收據鍵只提交一房
- **前置條件**：Fixture「雙席空棋局」；A 同憑證在另一空局也是先手
- **輸入**：同時放行 A 在兩房各送 U5、第 1 手欄 3，各帶自己的 gameId。
- **觀測通道**：兩回應、兩房 D2 首讀。
- **預期輸出**：恰一個成功，另一個 409 OPERATION_CONFLICT；只有成功房一手。
- **必須不變**：敗方原棋局與空盤保持。
- **預期 Red**：敗方回錯誤但仍留棋步。
- **需求依據**：FR-016；候選 [第 180 列](candidates.md#L180)


#### BE-45 初次准入爭同收據鍵只認一筆

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：初次准入爭同收據鍵只認一筆
- **前置條件**：環境「隔離 HTTP」
- **輸入**：A 以同憑證同 U1 同時送暱稱小明與小明二兩筆建房。
- **觀測通道**：B1 兩回應；成功房會員；任一敗方回應可識別的資料查驗。
- **預期輸出**：一個 201，一個 409 OPERATION_CONFLICT；成功房的原暱稱與其請求一致。
- **必須不變**：無，隔離環境原無房。
- **預期 Red**：兩筆均回 201。
- **需求依據**：FR-016；候選 [第 180 列](candidates.md#L180)


#### BE-46 各憑證可獨立使用同一準備 ID

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：各憑證可獨立使用同一準備 ID
- **前置條件**：Fixture「雙席等候房」
- **輸入**：A、B 各以原憑證送 U7 準備。
- **觀測通道**：兩次 B1 回應及 D1 members。
- **預期輸出**：兩次 200，receipt.memberId 分別為 A、B，兩人已準備且開一局。
- **必須不變**：原房與原席維持。
- **預期 Red**：B 收到 A 的收據或得到操作衝突。
- **需求依據**：FR-016；候選 [第 176 列](candidates.md#L176)


#### AU-1 無效／房外身分操作

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：無效／房外身分操作
- **前置條件**：Fixture「雙席等候房」
- **輸入**：分房送 U7：缺 Bearer、C 有自己的房外 Bearer、B 已離席仍帶原 Bearer。等候及對局分別以已驗證離房建立前置。
- **觀測通道**：HTTP 回應；首讀 D1/D2；有 B4 時另由存續成員 GET。
- **預期輸出**：缺 Bearer 401 UNAUTHORIZED，另兩組 403 ROOM_FORBIDDEN；錯誤無房內快照或訊息，拒絕不產生有效操作。
- **必須不變**：既有房、席、棋步、準備或訊息依前置保持。
- **預期 Red**：房外 C 取得房內資料，或拒絕後目標狀態仍改變。
- **需求依據**：FR-016；候選 [第 177 列](candidates.md#L177)


#### AU-2 無效／房外身分操作

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：無效／房外身分操作
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：分房送 U7、原 gameId、第 1 手欄 3：缺 Bearer、C 有自己的房外 Bearer、B 已離席仍帶原 Bearer。等候及對局分別以已驗證離房建立前置。
- **觀測通道**：HTTP 回應；首讀 D1/D2；有 B4 時另由存續成員 GET。
- **預期輸出**：缺 Bearer 401 UNAUTHORIZED，另兩組 403 ROOM_FORBIDDEN；錯誤無房內快照或訊息，拒絕不產生有效操作。
- **必須不變**：既有房、席、棋步、準備或訊息依前置保持。
- **預期 Red**：房外 C 取得房內資料，或拒絕後目標狀態仍改變。
- **需求依據**：FR-016；候選 [第 177 列](candidates.md#L177)


#### AU-4 無效／房外身分操作

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：無效／房外身分操作
- **前置條件**：Fixture「雙席等候房」
- **輸入**：分房送 無 body：缺 Bearer、C 有自己的房外 Bearer、B 已離席仍帶原 Bearer。等候及對局分別以已驗證離房建立前置。
- **觀測通道**：HTTP 回應；首讀 D1/D2；有 B4 時另由存續成員 GET。
- **預期輸出**：缺 Bearer 401 UNAUTHORIZED，另兩組 403 ROOM_FORBIDDEN；錯誤無房內快照或訊息，拒絕不產生有效操作。
- **必須不變**：既有房、席、棋步、準備或訊息依前置保持。
- **預期 Red**：房外 C 取得房內資料，或拒絕後目標狀態仍改變。
- **需求依據**：FR-016、FR-011；候選 [第 177 列](candidates.md#L177)


#### HT-01 成功／拒絕回應的傳輸保護

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3
- **意圖**：成功／拒絕回應的傳輸保護
- **前置條件**：環境「隔離 HTTP」；另備雙席空棋局。
- **輸入**：執行 A 建房、B 入房、雙席準備、A 第 1 手欄 3、原 ID 重送、B sync；再由 C sync。
- **觀測通道**：各 HTTP headers 及完整序列化 body。
- **預期輸出**：各回應禁止快取，完整回應沒有任何原 Bearer 或 token 欄位；拒絕帶 code／可理解的繁中 message 且無房內快照。
- **必須不變**：原憑證只能繼續以 Authorization 使用。
- **預期 Red**：任一回應有原 Bearer、允許快取或拒絕時回傳整房內容。
- **需求依據**：FR-016、FR-011；候選 [第 181 列](candidates.md#L181)


#### RP-1 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms
- **意圖**：回應中斷與重啟後重送
- **前置條件**：環境「隔離 HTTP」
- **輸入**：成功送 A／U1／小明；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### RP-2 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/join
- **意圖**：回應中斷與重啟後重送
- **前置條件**：Fixture「單席房」
- **輸入**：成功送 B／U2／原房碼／小華；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### RP-3 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B1 POST /api/online/rooms/{roomId}/ready
- **意圖**：回應中斷與重啟後重送
- **前置條件**：Fixture「A 已準備」
- **輸入**：成功送 B／U4；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### RP-4 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：回應中斷與重啟後重送
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：成功送 A／U5／原 gameId／第 1 手欄 3；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### AJ-01 建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／B1、B2、B3
- **意圖**：建房到七手直連四
- **前置條件**：環境「雙頁」；兩分頁均在模式選單。
- **輸入**：
  1. A 選「線上雙人」，填「小明」並按「建立房間」。
  2. B 選「線上雙人」，填「小華」與 A 的房碼，按「加入房間」。
  3. A、B 各按一次「準備」。
  4. 第 1 手由 A 操作第 1 欄。
  5. 第 2 手由 B 操作第 2 欄。
  6. 第 3 手由 A 操作第 1 欄。
  7. 第 4 手由 B 操作第 2 欄。
  8. 第 5 手由 A 操作第 1 欄。
  9. 第 6 手由 B 操作第 2 欄。
  10. 第 7 手由 A 操作第 1 欄。
- **觀測通道**：各頁的可見標籤、盤面、回合與操作狀態；涉及確認時記錄對應 HTTP 回應。
- **預期輸出**：
  1. A 看到房碼、自己的席位與「等待朋友加入」。
  2. 兩頁看到相同房碼與 A、B 各自的席位。
  3. 兩頁共用唯一空局、同樣的開局先手 A，僅 A 可落子。
  4. 兩頁接受前 1 手，第 1 手落在欄 1 列 1；僅 B 可走下一手。
  5. 兩頁接受前 2 手，第 2 手落在欄 2 列 1；僅 A 可走下一手。
  6. 兩頁接受前 3 手，第 3 手落在欄 1 列 2；僅 B 可走下一手。
  7. 兩頁接受前 4 手，第 4 手落在欄 2 列 2；僅 A 可走下一手。
  8. 兩頁接受前 5 手，第 5 手落在欄 1 列 3；僅 B 可走下一手。
  9. 兩頁接受前 6 手，第 6 手落在欄 2 列 3；僅 A 可走下一手。
  10. 兩頁皆顯示「小明獲勝」、7 手，兩頁各欄均停用。
- **必須不變**：房與席位跨步驟維持；每步均保存已確認的棋步。
- **預期 Red**：出現第 7 手但任一頁仍可落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6；候選 [第 65 列](candidates.md#L65)


#### FE-01 較舊回應晚到

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：較舊回應晚到
- **前置條件**：Fixture「已確認一手」
- **輸入**：讓同房 2 手的 revision 9 先被畫面接受，再交付 1 手的 revision 8。
- **觀測通道**：F2 盤面、手數、回合與回應交付時點。
- **預期輸出**：仍呈現第 2 手、兩顆棋、輪到 A。
- **必須不變**：版 9 的已確認盤與所有控制狀態保持。
- **預期 Red**：畫面重新變成一手且輪到 B。
- **需求依據**：FR-004、US1-4；候選 [第 67 列](candidates.md#L67)


#### FE-02 另一房回應晚到

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：另一房回應晚到
- **前置條件**：Fixture「雙席等候房」
- **輸入**：離開房一並進房二；等房二畫面接受後送達房一較高 revision 的回應。
- **觀測通道**：F1/F2 目前房碼及畫面已確認資料。
- **預期輸出**：仍顯示房二與房二盤面。
- **必須不變**：房二成員與識別不變。
- **預期 Red**：畫面回到房一。
- **需求依據**：FR-004；候選 [第 68 列](candidates.md#L68)


#### FE-03 同機雙人

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：同機雙人
- **前置條件**：環境「雙頁」，以 A 頁從選單開始
- **輸入**：按「同機雙人」，先手點欄 1、後手點欄 2，再回模式選單。
- **觀測通道**：F1/F2 畫面、操作狀態。
- **預期輸出**：兩手呈不同席色並輪替，能回選單。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：第二手仍是同色。
- **需求依據**：FR-017、US1-8；候選 [第 69 列](candidates.md#L69)


#### FE-04 人機

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：人機
- **前置條件**：環境「雙頁」，以 A 頁從選單開始
- **輸入**：按「人機對戰」，玩家點欄 1，等電腦完成一手，再回模式選單。
- **觀測通道**：F1/F2 畫面、操作狀態。
- **預期輸出**：顯示玩家與電腦；電腦回合停用輸入；完成後玩家可繼續並可回選單。
- **必須不變**：無，隔離房原無這項可比較的狀態
- **預期 Red**：電腦行棋期間玩家能下第二手。
- **需求依據**：FR-017、US1-8；候選 [第 70 列](candidates.md#L70)


#### FE-05 線上視覺與操作

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：線上視覺與操作
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：以 1280×800、390×844 各開線上對局，A 以鍵盤在欄 1 落子，B 在欄 2 落子以檢查兩個棋色。
- **觀測通道**：F2 可見樣式、鍵盤焦點、棋盤與面板順序。
- **預期輸出**：背景 #0B1630，棋為 #F76472 與 #FFD15C，系統 sans-serif；窄畫面座位和聊天在棋盤後，可聚焦並以鍵盤落子。
- **必須不變**：觀察樣式時原房與原回合維持。
- **預期 Red**：窄畫面無法用鍵盤操作或棋色與規劃不同。
- **需求依據**：FR-018、US1-8；候選 [第 71 列](candidates.md#L71)


#### FE-06 房滿

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：房滿
- **前置條件**：Fixture「雙席等候房」
- **輸入**：C 進「線上雙人」，以正確房碼和「小美」按「加入房間」。
- **觀測通道**：F1 可見提示。
- **預期輸出**：顯示「房間已滿」。
- **必須不變**：C 留在入房畫面。
- **預期 Red**：C 看到房內座位。
- **需求依據**：FR-002、US1-2；候選 [第 49 列](candidates.md#L49)


#### FE-07 關房碼

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：關房碼
- **前置條件**：Fixture「單席房」；A 完成 BE-31 的關房
- **輸入**：B 用原房碼、暱稱「小華」按「加入房間」。
- **觀測通道**：F1 可見提示。
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：B 留在入房畫面。
- **預期 Red**：B 進入已關閉的房。
- **需求依據**：FR-002、US1-2；候選 [第 48 列](candidates.md#L48)


#### FE-08 空白暱稱

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：空白暱稱
- **前置條件**：環境「雙頁」
- **輸入**：A 開啟「線上雙人」，填兩個空格，按「建立房間」。
- **觀測通道**：F1 入房表單。
- **預期輸出**：顯示「請輸入暱稱」。
- **必須不變**：仍在入房表單。
- **預期 Red**：空白暱稱使 A 進房。
- **需求依據**：FR-001；候選 [第 45 列](candidates.md#L45)


#### FE-09 缺房碼

- **類型**：TDD Slice
- **介面／seam**：F1／F2
- **意圖**：缺房碼
- **前置條件**：環境「雙頁」
- **輸入**：B 填「小華」，房碼留白，按「加入房間」。
- **觀測通道**：F1 入房表單。
- **預期輸出**：顯示「請輸入房碼」。
- **必須不變**：仍在入房表單。
- **預期 Red**：表單送出後顯示房內資訊。
- **需求依據**：FR-001；候選 [第 46 列](candidates.md#L46)


#### FE-10 確認後對手在 2 秒內看見一手及新回合

- **類型**：TDD Slice
- **介面／seam**：F2 真雙頁／B2、B3
- **意圖**：確認後對手在 2 秒內看見一手及新回合
- **前置條件**：環境「雙頁」；經 AJ-01 的建房與準備建立獨立空局，A 先手。
- **輸入**：A 按第 3 欄；記錄該手成功確認時刻，觀察 B 何時同時顯示第 1 手與輪到 B。
- **觀測通道**：B2 本次成功回應與 B 頁畫面，使用同一經過時間座標。
- **預期輸出**：從成功確認起至 B 頁同時顯示欄 3 底格及「輪到你了」的差 ≤ 2.000 秒。
- **必須不變**：房與席位保持。
- **預期 Red**：B 在 2.000 秒時尚未看見該手或仍不能落子。
- **需求依據**：NFR-001、SC-002、FR-004、US1-4；候選 [第 72 列](candidates.md#L72)


### US2 離線後在期限內續局


#### DB-03 以原身分的命令建立可獨立評估的一手 Store 棋局

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store registerRoom、joinRoom、ready、play、sync
- **意圖**：以原身分的命令建立可獨立評估的一手 Store 棋局
- **前置條件**：環境「Store」
- **輸入**：依 DB-01 建 R1／MA；用「K7M4PX」、MB、小華、HB、U2 及加入摘要在 T0 加入；A、B 用各自雜湊與 U3、U4 於 T0 準備，指定 A 先手；A 用 U5、原 gameId、手 1、欄 3、T0 走棋；雙方用原雜湊於 T0 同步。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，逐次核對各操作回傳的 membership／game／receipt。
- **預期輸出**：讀回同房、原席、1 手欄 3、B 為下一手、兩人時間 T0。
- **必須不變**：每步保留已建立的原房與原席。
- **預期 Red**：公開操作回成功但獨立連線只有空棋局。
- **需求依據**：FR-003、FR-005、FR-010、FR-015


#### DB-04 5 秒邊界的背景評估

- **類型**：TDD Slice
- **介面／seam**：D3／Store.assessRooms(Clock)
- **意圖**：5 秒邊界的背景評估
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡依次為 4.999999、5、5.000001 秒，A 在各時點有效在線；各自直接評估。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：首讀棋局 in_progress，無勝方；接續公開快照在界線前 playing、其餘 paused。快照只證可見狀態。
- **必須不變**：棋序、未終局及兩人時間維持。
- **預期 Red**：恰 5 秒仍顯示可下棋，或評估擅自續期。
- **需求依據**：FR-009、US2-2；候選 [第 92 列](candidates.md#L92)


#### DB-05 背景先見對手在線

- **類型**：TDD Slice
- **介面／seam**：D3／Store.assessRooms(Clock)
- **意圖**：背景先見對手在線
- **前置條件**：Fixture「期限房」
- **輸入**：A 年齡 4；各房將 B 推到恰 30 與 30.000001 秒，由 Store 評估。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：直接評估完成後的獨立首讀為 timeout、A 勝。
- **必須不變**：棋步及兩時間不動。
- **預期 Red**：首次讀值仍 in_progress。
- **需求依據**：FR-010、US2-4；候選 [第 98 列](candidates.md#L98)


#### DB-06 一過期、另一仍可回，先做定時評估

- **類型**：TDD Slice
- **介面／seam**：D3／Store.assessRooms(Clock)
- **意圖**：一過期、另一仍可回，先做定時評估
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 30、A 年齡 10，兩原席無請求，由 Store 評估。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：首讀 in_progress、無勝方；若取畫面用已逾期 B 的後續快照，顯示等待。
- **必須不變**：棋步及兩時間不動。
- **預期 Red**：未返回的 A 先被判勝。
- **需求依據**：FR-010、US2-4；候選 [第 101 列](candidates.md#L101)


#### BE-47 離房同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房同 ID 重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：B 用 U7 離房。分房做順序重送、兩請求重疊、首回應遺失後重送。
- **觀測通道**：兩次回應、D2/D3 首讀。
- **預期輸出**：兩次 200，同 receipt，重送 room=null；原結果 resignation、A 勝，B 只釋席一次。
- **必須不變**：原盤及第一個終局保持。
- **預期 Red**：第二筆因已離席拒絕，或重新判定勝方。
- **需求依據**：FR-008、FR-016；候選 [第 171 列](candidates.md#L171)


#### BE-48 原成功命令在期限邊界重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：原成功命令在期限邊界重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：B 以 U7 離房成功。以原身份原 U7 分別在原時間、B 原期限恰達、房已裁定後重送。
- **觀測通道**：B3 回應、D2/D3 首讀。
- **預期輸出**：原 200 與 receipt，room=null。
- **必須不變**：B 仍已離席，原終局與棋步保存。
- **預期 Red**：使用當下在線資格覆蓋原收據。
- **需求依據**：FR-016；候選 [第 173 列](candidates.md#L173)


#### BE-49 原成功命令在期限邊界重送

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：原成功命令在期限邊界重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：以原 A 重送 原 U5／原 gameId／第 1 手欄 3；分三個房：兩席在線、B 已 30 但 A 在線且尚未裁定、已保存 timeout。
- **觀測通道**：兩次回應；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線。
- **預期輸出**：各組同原 200、同原 receipt；未處理的到期組至少首讀 timeout/A，已終局組保持原判。
- **必須不變**：原棋步與已確認訊息不重複，未因重送續期。
- **預期 Red**：曾成功的操作變成拒絕，或未處理組首次有效讀取仍沒有應有裁定。
- **需求依據**：FR-010、FR-016；候選 [第 173 列](candidates.md#L173)


#### BE-51 重啟後在期限內復原原棋局

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：重啟後在期限內復原原棋局
- **前置條件**：Fixture「已確認一手」
- **輸入**：A 在線、B 原分頁中斷，重啟同一 MySQL；T0+10 由 B 原頁無 body 同步，A 於 T0+8 已確認在線。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 及 B3 回應。
- **預期輸出**：200；原房、原成員、游標與一手一致，兩席符合條件時為 playing。
- **必須不變**：B 未回前的資料與已確認結果保持。
- **預期 Red**：重啟後 B 得到新座位或棋盤回到空白。
- **需求依據**：FR-011、FR-015、US2-3；候選 [第 97 列](candidates.md#L97)


#### BE-65 無其他客戶端請求時背景評估保存確定裁定

- **類型**：TDD Slice
- **介面／seam**：B3 排程／D2、D3
- **意圖**：無其他客戶端請求時背景評估保存確定裁定
- **前置條件**：Fixture「期限房」；HTTP context 保持線上，兩個頁面停止送出請求，A 時間為 T0+26。
- **輸入**：推進到 T0+30。保持客戶端靜止；以可識別本次定時完成的信號確認評估發生再首讀。
- **觀測通道**：定時完成證據及 D2 savedGame、D3 members。
- **預期輸出**：timeout、A 勝；未收取客戶端的續期或命令。
- **必須不變**：原棋步與兩人時間保持。
- **預期 Red**：背景運作後仍沒有裁定。
- **需求依據**：FR-010、FR-015；候選 [第 98 列](candidates.md#L98)


#### TM-100 在線者同步，對手逾期

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：在線者同步，對手逾期
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 30、A 年齡 4，A 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 finished、timeout、A 勝；首讀 A 時間為 T0+30 秒。
- **必須不變**：B 時間與棋步不動。
- **預期 Red**：A 讀到勝利但沒續期，或裁定未保存。
- **需求依據**：FR-010、US2-4；候選 [第 100 列](candidates.md#L100)


#### TM-102 一過期、另一仍可回，先由逾期者返

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：一過期、另一仍可回，先由逾期者返
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 30、A 年齡 10；先由 B 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 paused、canAct=false；首讀仍 in_progress、無勝方。
- **必須不變**：棋序及兩時間不改。
- **預期 Red**：B 被恢復操作資格或 timeout 過早寫出。
- **需求依據**：FR-010、US2-4；候選 [第 102 列](candidates.md#L102)


#### TM-103 一過期、另一仍可回，合資格側返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：一過期、另一仍可回，合資格側返回
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 30、A 年齡 10；A 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 finished；首讀 timeout、A 勝，僅 A 時間更新到 T0+30 秒。
- **必須不變**：B 原時間與棋序保持。
- **預期 Red**：A 已返回但仍未裁定，或 B 也被續期。
- **需求依據**：FR-010、FR-011、US2-4；候選 [第 103 列](candidates.md#L103)


#### TM-104 一過期、另一也過期

- **類型**：TDD Slice
- **介面／seam**：D3／Store.assessRooms(Clock)；B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：一過期、另一也過期
- **前置條件**：Fixture「期限房」
- **輸入**：兩類房：兩席同時到期、B 先到期後 A 才恰達 30。各類分開由 Store、原 A 同步、原 B 同步首次處理。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：每次首讀 void、勝方空；同步的房 200 且 canAct=false。
- **必須不變**：兩人時間與既有棋步不變。
- **預期 Red**：先到期者被判負而非作廢，或 B 能續期。
- **需求依據**：FR-010、US2-4；候選 [第 104 列](candidates.md#L104)


#### TM-105 終局後逾時或原席返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：終局後逾時或原席返回
- **前置條件**：Fixture「期限房」
- **輸入**：分別保存 connect_four、draw、resignation、timeout、void；推進原有期限，原未離席的憑證送同步，獨立房亦直接評估。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：原裁定及勝方留存；逾期的同步回覆不可操作。
- **必須不變**：終局、棋步與逾期席時間維持。
- **預期 Red**：評估或同步把既定終局覆寫。
- **需求依據**：FR-006、FR-010、FR-016、US2-4；候選 [第 105 列](candidates.md#L105)


#### TM-106 重啟後逾時不展延

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：重啟後逾時不展延
- **前置條件**：Fixture「期限房」
- **輸入**：A 仍在線時停止 HTTP 並重啟同庫，於 B 年齡恰 30 用 B 原 Bearer 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 finished、timeout、A 勝；首讀 B 不續期。
- **必須不變**：B 原最後在線、房、座與棋步保留。
- **預期 Red**：重啟後 B 的 30 秒被重設。
- **需求依據**：FR-010、FR-011、FR-015、US2-3；候選 [第 106 列](candidates.md#L106)


#### TM-107 房碼接管與離席舊憑證

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：房碼接管與離席舊憑證
- **前置條件**：Fixture「已確認一手」
- **輸入**：C 只帶 A 房碼、帶自己憑證各嘗試同步；另用 C 的 U7／房碼嘗試加入。另在 B 主動離席後，以 B 原憑證同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：無憑證 401；無會籍／主動離房後 403 ROOM_FORBIDDEN；以房碼加入不得取得原席。
- **必須不變**：原棋局與仍有效的席位維持。
- **預期 Red**：房碼或 B 的離席憑證可取回原座。
- **需求依據**：FR-011、FR-016、US2-3；候選 [第 107 列](candidates.md#L107)


#### TM-115 落子遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子遇對手到期，操作者在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；以本組發起者為實際當前席（必要時在 T0 額外補第二手欄 4）；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-005、FR-010；候選 [第 115 列](candidates.md#L115)


#### TM-116 落子遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子遇本人到期，對手在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；以本組發起者為實際當前席（必要時在 T0 額外補第二手欄 4）；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U7 送原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-005、FR-010；候選 [第 116 列](candidates.md#L116)


#### TM-117 落子遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子遇對手到期，操作者暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；以本組發起者為實際當前席（必要時在 T0 額外補第二手欄 4）；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒；回應後首讀預期為 in_progress／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測提前裁定 timeout，或命令錯誤成功。
- **需求依據**：FR-005、FR-010；候選 [第 117 列](candidates.md#L117)


#### TM-118 落子遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子遇本人到期，對手暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；以本組發起者為實際當前席（必要時在 T0 額外補第二手欄 4）；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U7 送原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒；回應後首讀預期為 in_progress／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測提前裁定 timeout，或命令錯誤成功。
- **需求依據**：FR-005、FR-010；候選 [第 118 列](candidates.md#L118)


#### TM-119 落子遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子遇兩人皆到期
- **前置條件**：Fixture「期限房」；A=B=30 秒；以本組發起者為實際當前席（必要時在 T0 額外補第二手欄 4）；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒；回應後首讀預期為 void／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-005、FR-010；候選 [第 119 列](candidates.md#L119)


#### TM-120 離房遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遇對手到期，操作者在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送離房。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令合法，200並只釋出 A 的席位；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-008、FR-010；候選 [第 120 列](candidates.md#L120)


#### TM-121 離房遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遇本人到期，對手在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U7 送離房。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒且有效席不因該請求釋放；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-008、FR-010；候選 [第 121 列](candidates.md#L121)


#### TM-122 離房遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遇對手到期，操作者暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送離房。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令合法，200並只釋出 A 的席位；回應後首讀預期為 resignation／B 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測未保存認輸或誤判 A 勝。
- **需求依據**：FR-008、FR-010；候選 [第 122 列](candidates.md#L122)


#### TM-123 離房遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遇本人到期，對手暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U7 送離房。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒且有效席不因該請求釋放；回應後首讀預期為 in_progress／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測提前裁定 timeout，或命令錯誤成功。
- **需求依據**：FR-008、FR-010；候選 [第 123 列](candidates.md#L123)


#### TM-124 離房遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房遇兩人皆到期
- **前置條件**：Fixture「期限房」；A=B=30 秒；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U7 送離房。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 另以無 HTTP context 的同角色 Store 命令對照，保存結果採獨立連線首讀。
- **預期輸出**：命令遭拒且有效席不因該請求釋放；回應後首讀預期為 void／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-008、FR-010；候選 [第 124 列](candidates.md#L124)


#### TM-130L 首次期限命令前已終局

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：首次期限命令前已終局
- **前置條件**：Fixture「期限房」；先已保存 timeout（A 勝）或 void
- **輸入**：timeout 分房讓 A、B 用 U7 離開；void 由原 A 用 U7。
- **觀測通道**：B3 回應及 D2/D3 首讀。
- **預期輸出**：A 在線的 timeout 組可釋位，原逾期者拒絕；終局不改判。
- **必須不變**：原盤及終局維持。
- **預期 Red**：離房把已有 timeout 變成 resignation。
- **需求依據**：FR-008、FR-010、FR-016；候選 [第 130 列](candidates.md#L130)


#### TM-130P 首次期限命令前已終局

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：首次期限命令前已終局
- **前置條件**：Fixture「期限房」；先已保存 timeout（A 勝）或 void
- **輸入**：timeout 由 A、B 各以獨立房送原局正確下一手欄 3；void 由原 A 送。
- **觀測通道**：B2 回應及 D2/D3 首讀。
- **預期輸出**：均拒絕，原終局保留。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：到期後增寫棋步。
- **需求依據**：FR-005、FR-010、FR-016；候選 [第 130 列](candidates.md#L130)


#### TM-136 落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：落子不確認在線
- **前置條件**：Fixture「雙席空棋局」
- **輸入**：T0+4 由 A 用 U5、原 gameId、第 1 手欄 3。另以獨立房令雙席至 T0+5 且 A 同樣落子。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，加 B2 回應。
- **預期輸出**：4 秒組一手保存，5 秒組拒絕；各組 A、B 的時間仍 T0。
- **必須不變**：原房、席，以及 5 秒組原空盤不動。
- **預期 Red**：合法落子使 A 的時間變成 T0+4。
- **需求依據**：FR-009、FR-010；候選 [第 136 列](candidates.md#L136)


#### TM-138 離房不確認在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：離房不確認在線
- **前置條件**：Fixture「已確認一手」
- **輸入**：獨立房，A 分別在年齡 4、10 時用 U7 離房，B 仍有效。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 與 B3 回應。
- **預期輸出**：保存 resignation、B 勝，A 釋位。
- **必須不變**：B 時間與原棋步維持。
- **預期 Red**：B 的時間被 A 離開更新。
- **需求依據**：FR-008、FR-010；候選 [第 138 列](candidates.md#L138)


#### TM-139 回來先於到期

- **類型**：TDD Slice
- **介面／seam**：Store.sync → Store.assessRooms(Clock)（同一隔離 Store）
- **意圖**：回來先於到期
- **前置條件**：Fixture「期限房」
- **輸入**：A 最後同步 T0+26；B 在 T0+29.999999 同步，先讀取 B 的已提交時間，再推到 T0+30 直接評估。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，兩次各讀。
- **預期輸出**：B 首讀已續，到原 30 秒後仍 in_progress、無勝方。
- **必須不變**：棋步、原房原席維持。
- **預期 Red**：已提交續期仍按原時間裁定。
- **需求依據**：FR-010、FR-016；候選 [第 139 列](candidates.md#L139)


#### TM-140 到期先於回來

- **類型**：TDD Slice
- **介面／seam**：Store.assessRooms(Clock) → Store.sync（同一隔離 Store）
- **意圖**：到期先於回來
- **前置條件**：Fixture「期限房」
- **輸入**：A 最後同步 T0+26；T0+30 先直接評估，首讀後 B 同一時點無 body 同步。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 及 B3 回應。
- **預期輸出**：首讀 timeout、A 勝；B 讀到既定結果且不續期；B3 的可見 canAct=false 由 TM-99 覆蓋。
- **必須不變**：原棋盤、期限與已保存結果保持。
- **預期 Red**：B 讓已保存 timeout 消失。
- **需求依據**：FR-010、FR-016；候選 [第 140 列](candidates.md#L140)


#### TM-1411 過期後另一方的非同步命令早於其返回

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：過期後另一方的非同步命令早於其返回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒，A 保持現有席位
- **輸入**：獨立房一由 A 先落子 U7、正確下一手欄 3，首讀後 A 同步。房二 A 同步並首讀後，再由原 A 落子 U7、正確下一手欄 3。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；各自回應。
- **預期輸出**：房一 拒絕且仍等候；A 回來後 timeout/A；房二先 timeout/A，命令拒絕且不改終局。
- **必須不變**：原有棋步保留。
- **預期 Red**：房一在 A 尚未同步時就以 A 返回為由裁定 timeout。
- **需求依據**：FR-010、FR-005；候選 [第 141 列](candidates.md#L141)


#### TM-1412 過期後另一方的非同步命令早於其返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：過期後另一方的非同步命令早於其返回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒，A 保持現有席位
- **輸入**：獨立房一由 A 先離房 U7，首讀後 A 同步。房二 A 同步並首讀後，再由原 A 離房 U7。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；各自回應。
- **預期輸出**：房一 先 resignation/B，A 隨後以離席憑證同步遭拒；房二先 timeout/A，命令合法釋席且不改終局。
- **必須不變**：原有棋步保留。
- **預期 Red**：房一在 A 尚未同步時就以 A 返回為由裁定 timeout。
- **需求依據**：FR-010、FR-008；候選 [第 141 列](candidates.md#L141)


#### TM-142 最終落子與主動認輸競爭

- **類型**：TDD Slice
- **介面／seam**：B2 play＋B3 leave
- **意圖**：最終落子與主動認輸競爭
- **前置條件**：Fixture「六手待連四」
- **輸入**：分房做：A 用 U13 下第 7 手欄 1 成功後 B 用 U14 離房；反序；兩操作重疊。
- **觀測通道**：兩個回應與 D2 savedGame；順序組在第一回應後先讀。
- **預期輸出**：落子先為 connect_four/A/7 手；離房先為 resignation/A/6 手；重疊只允許其中一個完整結果。
- **必須不變**：原 6 手不可被覆寫。
- **預期 Red**：出現 resignation 與 7 手的混合結果。
- **需求依據**：FR-006、FR-008、FR-016；候選 [第 142 列](candidates.md#L142)


#### TM-143 連四可提交時點與對手到期

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：連四可提交時點與對手到期
- **前置條件**：Fixture「六手待連四」；依期限房調整最後在線
- **輸入**：A 用 U13 送第 7 手欄 1。分房令 B 在線、年齡 29.999999、恰 30 未處理、已保存 timeout；A 在線。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 及 B2 回應。
- **預期輸出**：依序為 200 connect_four/A/7 手；拒絕且等待；拒絕且首讀 timeout/A；拒絕且原 timeout/A。三拒絕組保留 6 手。
- **必須不變**：各組原 6 手、A 與 B 時間不變。
- **預期 Red**：30 秒組仍能以第七手取得 connect_four。
- **需求依據**：FR-005、FR-006、FR-009、FR-010、FR-016；候選 [第 143 列](candidates.md#L143)


#### TM-144 認輸先於到期或到期先於認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：認輸先於到期或到期先於認輸
- **前置條件**：Fixture「期限房」
- **輸入**：A 在線，用 U7 離房；分房令 B 年齡 29.999999、恰 30 未處理、已保存 timeout。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 與 B3 回應。
- **預期輸出**：依序保存 resignation/B、timeout/A、同一 timeout/A；合資格 A 離席。
- **必須不變**：已知棋步與 B 時間不變。
- **預期 Red**：恰 30 未處理卻保存 resignation/B。
- **需求依據**：FR-008、FR-010、FR-016；候選 [第 144 列](candidates.md#L144)


#### TM-90 主動認輸

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：主動認輸
- **前置條件**：Fixture「已確認一手」
- **輸入**：在線 B 用 U7 離開。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200；首讀 resignation、A 勝、B 不在成員；A 同步見鎖盤。
- **必須不變**：棋步原 1 手及 A 最後在線維持。
- **預期 Red**：B 離開但棋局仍可行棋。
- **需求依據**：FR-008、US2-1；候選 [第 90 列](candidates.md#L90)


#### TM-91 暫停中合資格者離房

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：暫停中合資格者離房
- **前置條件**：Fixture「期限房」
- **輸入**：T0+10 秒由年齡 10 的 B 用 U7 離房；A 各組年齡 0、10。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200、resignation、A 勝，B 釋位。
- **必須不變**：棋步與 A 原時間不動。
- **預期 Red**：B 必須先同步才可離房，或不裁成認輸。
- **需求依據**：FR-008、FR-010、US2-1；候選 [第 91 列](candidates.md#L91)


#### TM-93 5 秒邊界的在線同步

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：5 秒邊界的在線同步
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡依次為 4.999999、5、5.000001 秒；A 在線，各房先由 A 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200；界線前 playing 且 B.online，另外兩組 paused 且 B.away。
- **必須不變**：原棋步、B 最後在線維持。
- **預期 Red**：恰 5 秒仍回 playing 或改寫 B 時間。
- **需求依據**：FR-004、FR-009、US2-2；候選 [第 93 列](candidates.md#L93)


#### TM-94 未經暫停處理即落子

- **類型**：TDD Slice
- **介面／seam**：B2 POST /api/online/rooms/{roomId}/moves
- **意圖**：未經暫停處理即落子
- **前置條件**：Fixture「期限房」
- **輸入**：令 A 是當前席；B 年齡恰 5 秒，未先暫停。A 用 U7、原 gameId、正確下一手、欄 3。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：409 GAME_PAUSED；首讀 in_progress，無勝方。
- **必須不變**：棋序及兩人時間保持。
- **預期 Red**：棋步被接受，或時間被更新。
- **需求依據**：FR-005、FR-009、FR-010、US2-2；候選 [第 94 列](candidates.md#L94)


#### TM-95 30 秒前本人返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：30 秒前本人返回
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 29.999999，A 年齡 4；B 以原憑證及無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 playing；原房、原座與原盤；B 的 lastSeenAt 為本次固定時點。
- **必須不變**：原棋步、下一手與 A 最後在線維持。
- **預期 Red**：原 B 被拒絕，或回原座卻沒有續期。
- **需求依據**：FR-009、FR-010、FR-011、US2-3；候選 [第 95 列](candidates.md#L95)


#### TM-96 30 秒前回來但另一人仍暫離

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：30 秒前回來但另一人仍暫離
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 29.999999、A 年齡 10，B 先同步；首讀完成後在 A 到期前由 A 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：第一回 200 paused 且只續 B；第二回 200 playing 且續 A。
- **必須不變**：原棋步、先手、座位均不變。
- **預期 Red**：僅 B 回來就開放落子。
- **需求依據**：FR-009、FR-010、US2-3；候選 [第 96 列](candidates.md#L96)


#### TM-99 逾期本人同步，對手在線

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：逾期本人同步，對手在線
- **前置條件**：Fixture「期限房」
- **輸入**：B 年齡 30、30.000001 秒分房，A 年齡 4；B 用原 Bearer 無 body 同步。
- **觀測通道**：目標回應（有 HTTP 時）；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；有附加快照時在首讀後執行。
- **預期輸出**：200 finished、canAct=false；首讀 timeout、A 勝。
- **必須不變**：B 與 A 時間、棋序不改。
- **預期 Red**：B 回來可操作或未保存 A 勝。
- **需求依據**：FR-010、FR-011、US2-4；候選 [第 99 列](candidates.md#L99)


#### AU-3 無效／房外身分操作

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：無效／房外身分操作
- **前置條件**：Fixture「已確認一手」
- **輸入**：分房送 U7：缺 Bearer、C 有自己的房外 Bearer、B 已離席仍帶原 Bearer。等候及對局分別以已驗證離房建立前置。
- **觀測通道**：HTTP 回應；首讀 D1/D2；有 B4 時另由存續成員 GET。
- **預期輸出**：缺 Bearer 401 UNAUTHORIZED，另兩組 403 ROOM_FORBIDDEN；錯誤無房內快照或訊息，拒絕不產生有效操作。
- **必須不變**：既有房、席、棋步、準備或訊息依前置保持。
- **預期 Red**：房外 C 取得房內資料，或拒絕後目標狀態仍改變。
- **需求依據**：FR-016；候選 [第 177 列](candidates.md#L177)


#### RP-5 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/leave
- **意圖**：回應中斷與重啟後重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：成功送 B／U7；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### AJ-02 保留原頁斷線前棋局與續局期限

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／B2、B3、D2、D3
- **意圖**：保留原頁斷線前棋局與續局期限
- **前置條件**：環境「雙頁」；以 AJ-01 建房流程各重建獨立空局，在 T0 由 A 下欄 3；兩頁確認一手。
- **輸入**：
  1. 第一房隔離 B 的連線，推至 B 年齡恰 5 秒並讓在線 A 頁同步；A 嘗試用欄位操作。
  2. A 完成 T0+26 的同步。於 B 年齡 29.999999 秒恢復 B 網路並重整原分頁。
  3. 第二房重作一手與斷線，A 維持在線，B 年齡恰 30 才重整原頁。
- **觀測通道**：各頁的可見標籤、盤面、回合與操作狀態；涉及確認時記錄對應 HTTP 回應。
- **預期輸出**：
  1. A 顯示「等待重連」且欄位停用，原一手留存。
  2. B 取得原房、原席與原棋局，看到原手及回合；接著可由 B 走下一手。
  3. A 顯示「小明獲勝。對手重連已逾時」，B 看到已裁定結果且不能操作；同一手保留。
- **必須不變**：兩房都保存初始棋步、房與原身份，續局分支的輪替保持。
- **預期 Red**：5 秒時仍可落子，或 30 秒回來能重設期限。
- **需求依據**：FR-009、FR-010、FR-011、US2-2、US2-3、US2-4；候選 [第 95 列](candidates.md#L95)、[第 99 列](candidates.md#L99)


#### FE-11 對局中離開在對手頁顯示認輸並鎖盤

- **類型**：TDD Slice
- **介面／seam**：F3／B3
- **意圖**：對局中離開在對手頁顯示認輸並鎖盤
- **前置條件**：環境「雙頁」；已完成 AJ-02 的一手棋局前提。
- **輸入**：A 按「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：B 的頁面及 D2 首讀。
- **預期輸出**：B 顯示「小華獲勝。小明已認輸」，各欄鎖定；已保存 resignation、B 勝。
- **必須不變**：原一手保持。
- **預期 Red**：B 可繼續落子，或畫面判錯勝方。
- **需求依據**：FR-008、US2-1；候選 [第 90 列](candidates.md#L90)


### US3 在同一房間交換訊息


#### BE-52 等候、對局和終局聊天

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：等候、對局和終局聊天
- **前置條件**：Fixture「雙席等候房」、Fixture「已確認一手」、Fixture「七手終局」
- **輸入**：每組 A 用 U7「你好」、B 用 U8「輪到你了」，雙方各讀。
- **觀測通道**：B4 兩收據、兩 GET；D2 savedGame。
- **預期輸出**：兩次 200，各方讀得相同遞增序號、發訊人及原文；三種房態皆可用。
- **必須不變**：各組的棋步、回合及裁定不受發訊影響。
- **預期 Red**：已終局的有效兩席不能讀寫，或聊天推進回合。
- **需求依據**：FR-012、FR-015、US3-1；候選 [第 151 列](candidates.md#L151)


#### BE-50 原成功命令在期限邊界重送

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：原成功命令在期限邊界重送
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：以原 A 重送 原 U7／「你好」；分三個房：兩席在線、B 已 30 但 A 在線且尚未裁定、已保存 timeout。
- **觀測通道**：兩次回應；D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 與 B4 GET。
- **預期輸出**：各組同原 200、同原 receipt；未處理的到期組至少首讀 timeout/A，已終局組保持原判。
- **必須不變**：原棋步與已確認訊息不重複，未因重送續期。
- **預期 Red**：曾成功的操作變成拒絕，或未處理組首次有效讀取仍沒有應有裁定。
- **需求依據**：FR-010、FR-016；候選 [第 173 列](candidates.md#L173)


#### BE-53 房外讀取

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/{roomId}/messages
- **意圖**：房外讀取
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：C 以他房有效憑證、自身無會籍憑證及缺 Bearer 各自向該房 GET。
- **觀測通道**：C 的回應、A 的公開 GET。
- **預期輸出**：有效房外憑證 403 ROOM_FORBIDDEN，缺 Bearer 401 UNAUTHORIZED；C 各回應零條房內訊息。
- **必須不變**：A 仍讀原訊息。
- **預期 Red**：C 讀到「你好」。
- **需求依據**：FR-013、SC-005、US3-2；候選 [第 152 列](candidates.md#L152)


#### BE-54 房外寫入

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：房外寫入
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：C 以他房有效憑證、自身無會籍憑證及缺 Bearer 各自送 U9 和「外部訊息」。
- **觀測通道**：B4 POST 及 A GET；D2 首讀。
- **預期輸出**：有效房外憑證 403 ROOM_FORBIDDEN，缺 Bearer 401 UNAUTHORIZED；原列表沒有外部訊息。
- **必須不變**：原訊息及棋步保持。
- **預期 Red**：403 但合法 A 讀到外部訊息。
- **需求依據**：FR-013、FR-016、US3-2；候選 [第 153 列](candidates.md#L153)


#### BE-55 會員身分與有效席位

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/{roomId}/messages
- **意圖**：會員身分與有效席位
- **前置條件**：Fixture「一則已確認訊息」；A 用 U8 主動離房
- **輸入**：以已離房 A 原 Bearer GET，再獨立以其原 Bearer POST U9「離席」；以 B GET 查原列表。
- **觀測通道**：B4 GET／POST、D3 members。
- **預期輸出**：A 兩操作皆拒絕且回應沒有房內訊息。
- **必須不變**：B 的成員資格及其原訊息順序不變。
- **預期 Red**：A 離席後仍讀到資料或新訊息被保存。
- **需求依據**：FR-013、US3-2；候選 [第 154 列](candidates.md#L154)


#### BE-56 空白和缺少文字

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：空白和缺少文字
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：A 用 U8 在各旗標獨立房傳兩個空格、空字串，另送只有 operationId 的 body。
- **觀測通道**：B4 POST 回應與合法 B GET。
- **預期輸出**：前兩組拒絕且提示空白，缺欄位為 400 請求錯誤。
- **必須不變**：訊息恰為原有一筆，棋步保持。
- **預期 Red**：空白被入列。
- **需求依據**：FR-013、US3-2；候選 [第 155 列](candidates.md#L155)


#### BE-57 99、100、101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：99、100、101 碼位
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：A 用 U8 各組傳 99 個「好」、100 個「好」、100 個「😀」。
- **觀測通道**：B4 POST 回應與合法 B GET。
- **預期輸出**：各組 200，原字串維持且恰新增一則。
- **必須不變**：先前一則的內容與序號不變。
- **預期 Red**：100 個 emoji 被當 200 字而拒絕。
- **需求依據**：FR-012、FR-013、US3-2；候選 [第 156 列](candidates.md#L156)


#### BE-58 99、100、101 碼位

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：99、100、101 碼位
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：A 用 U8 傳 101 個「好」。
- **觀測通道**：B4 POST 回應與合法 B GET。
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原列表及原棋步保持。
- **預期 Red**：超長的字串被入列。
- **需求依據**：FR-013、US3-2；候選 [第 156 列](candidates.md#L156)


#### BE-59 標記符號及原始空格

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：標記符號及原始空格
- **前置條件**：Fixture「已確認一手」
- **輸入**：A 用 U7 傳「 <b>將軍</b> 」，保留首尾一空格。
- **觀測通道**：B4 POST receipt、B4 GET。
- **預期輸出**：兩者的 messageText 等於完整輸入、nickname 為小明，序號一致。
- **必須不變**：棋步、回合保持。
- **預期 Red**：取回的資料被去除空格或把標記剝除。
- **需求依據**：FR-012、US3-3；候選 [第 157 列](candidates.md#L157)


#### BE-60 兩成員同時發訊

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：兩成員同時發訊
- **前置條件**：Fixture「已確認一手」
- **輸入**：A 用 U7「甲」、B 用 U8「乙」；分開做 A 先確認、B 先確認和重疊三組。
- **觀測通道**：兩次 POST receipt 與雙方 GET。
- **預期輸出**：兩序號唯一且在空聊天室為 1、2；兩席讀序完全相同，已確認先後組第一則對應先確認者。
- **必須不變**：原盤與原回合保持。
- **預期 Red**：並行時兩筆收到同一序號。
- **需求依據**：FR-012、FR-015、FR-016、US3-1；候選 [第 158 列](candidates.md#L158)


#### BE-61 重啟保留訊息和終局

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/{roomId}/messages
- **意圖**：重啟保留訊息和終局
- **前置條件**：Fixture「已確認一手」及 Fixture「七手終局」；各由兩席保存「你好」、「輪到你了」
- **輸入**：重啟同一資料庫；於 T0+4 先用 B 原 Bearer GET，再由原頁 B3 同步。
- **觀測通道**：B4 GET 首讀、D2/D3 首讀、B3 及原頁。
- **預期輸出**：訊息序號、原文與暱稱如重啟前，恢復原房、原位、棋步與既有終局。
- **必須不變**：原手數、棋步、回合與訊息次序一致。
- **預期 Red**：原棋局仍在但訊息從空序列開始。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US2-3、US3-1；候選 [第 159 列](candidates.md#L159)


#### BE-62 聊天同 ID 重送

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：聊天同 ID 重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：A 用 U7「甲」先確認、B 用 U8「乙」、A 再送 U7「甲」；另做重疊、首回應遺失獨立房。
- **觀測通道**：B4 兩原收據及合法 GET。
- **預期輸出**：重播同序號、原文、發訊人和 HTTP 狀態，A 的訊息出現一次。
- **必須不變**：甲、乙順序保持；無乙組原盤保持。
- **預期 Red**：重播後甲出現兩則。
- **需求依據**：FR-012、FR-015、FR-016；候選 [第 172 列](candidates.md#L172)


#### BE-63 相同 ID 不同憑證

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：相同 ID 不同憑證
- **前置條件**：Fixture「已確認一手」
- **輸入**：A、B 分別用同一 U7 傳「甲」與「乙」。
- **觀測通道**：B4 POST 收據及 A、B 的 GET。
- **預期輸出**：各 200、各自 receipt.memberId，兩則序號相異且都有保存。
- **必須不變**：棋步與回合保持。
- **預期 Red**：B 回到 A 的原收據或操作衝突。
- **需求依據**：FR-012、FR-016；候選 [第 176 列](candidates.md#L176)


#### BE-64 早於 30 秒重啟返回

- **類型**：TDD Slice
- **介面／seam**：B3 POST /api/online/rooms/{roomId}/sync
- **意圖**：早於 30 秒重啟返回
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：T0+10 前同庫重啟，A、B 原分頁保有身份；B 在期限內同步，A 最後在線年齡 2。
- **觀測通道**：B3 快照、D2/D3 首讀、B4 GET。
- **預期輸出**：回同房、原會員、原棋局、原一手、原回合和「你好」。
- **必須不變**：重啟、恢復前原棋局與原訊息保持。
- **預期 Red**：一手恢復但訊息消失。
- **需求依據**：FR-011、FR-015、SC-004、US2-3；候選 [第 97 列](candidates.md#L97)


#### TM-125 發訊遇對手到期，操作者在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊遇對手到期，操作者在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；若需比對訊息先保留一筆「你好」；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U8 傳 messageText=「到期檢查」。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 A 的 B4 GET /api/online/rooms/{roomId}/messages 在任何同步前取證。
- **預期輸出**：命令合法，200，只多一則該文字且序號按既有序列遞增；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-012、FR-010；候選 [第 125 列](candidates.md#L125)


#### TM-126 發訊遇本人到期，對手在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊遇本人到期，對手在線
- **前置條件**：Fixture「期限房」；A=4、B=30 秒；若需比對訊息先保留一筆「你好」；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U8 傳 messageText=「到期檢查」。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 A 的 B4 GET /api/online/rooms/{roomId}/messages 在任何同步前取證。
- **預期輸出**：命令遭拒且原訊息清單不變；回應後首讀預期為 timeout／A 勝。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-013、FR-010；候選 [第 126 列](candidates.md#L126)


#### TM-127 發訊遇對手到期，操作者暫離可回

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊遇對手到期，操作者暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；若需比對訊息先保留一筆「你好」；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U8 傳 messageText=「到期檢查」。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 A 的 B4 GET /api/online/rooms/{roomId}/messages 在任何同步前取證。
- **預期輸出**：命令合法，200，只多一則該文字且序號按既有序列遞增；回應後首讀預期為 in_progress／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測提前裁定 timeout。
- **需求依據**：FR-012、FR-010；候選 [第 127 列](candidates.md#L127)


#### TM-128 發訊遇本人到期，對手暫離可回

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊遇本人到期，對手暫離可回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒；若需比對訊息先保留一筆「你好」；首次處理，無其他客戶端發請求。
- **輸入**：B 於 T0+30 用原憑證及新 U8 傳 messageText=「到期檢查」。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。 A 的 B4 GET /api/online/rooms/{roomId}/messages 在任何同步前取證。
- **預期輸出**：命令遭拒且原訊息清單不變；回應後首讀預期為 in_progress／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測提前裁定 timeout，或命令錯誤成功。
- **需求依據**：FR-013、FR-010；候選 [第 128 列](candidates.md#L128)


#### TM-129 發訊遇兩人皆到期

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊遇兩人皆到期
- **前置條件**：Fixture「期限房」；A=B=30 秒；若需比對訊息先保留一筆「你好」；首次處理，無其他客戶端發請求。
- **輸入**：A 於 T0+30 用原憑證及新 U8 傳 messageText=「到期檢查」。
- **觀測通道**：目標回應及立即 D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線，首讀後才取 B3 快照。
- **預期輸出**：命令遭拒；原訊息保存效果受 D4 首讀限制；回應後首讀預期為 void／無勝方。
- **必須不變**：原棋步及仍可讀席位的最後在線保持。
- **預期 Red**：回應後首次有效觀測仍讀到 in_progress。
- **需求依據**：FR-013、FR-010；候選 [第 129 列](candidates.md#L129)


#### TM-130C 首次期限命令前已終局

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：首次期限命令前已終局
- **前置條件**：Fixture「期限房」；先已保存 timeout（A 勝）或 void
- **輸入**：timeout 分房讓 A、B 各送 U7「已結束」；void 由原 A 送。
- **觀測通道**：B4 回應、D2/D3；有可用會籍時取 B4 GET。
- **預期輸出**：A 在線的 timeout 組可傳一則；逾期者拒絕；原裁定保持。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：成功發訊清除了原終局。
- **需求依據**：FR-010、FR-012、FR-013；候選 [第 130 列](candidates.md#L130)


#### TM-137G 發訊不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4 GET /api/online/rooms/{roomId}/messages
- **意圖**：發訊不確認在線
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：T0+4 由 A 讀訊息。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線 及 B4 GET 回應。
- **預期輸出**：正常讀到一則，A 的最後時間仍 T0。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：讀訊息卻更新在線。
- **需求依據**：FR-010、FR-012；候選 [第 137 列](candidates.md#L137)


#### TM-137P 發訊不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：發訊不確認在線
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0+4 由 A 送 U7「保持在線時間」。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線、B4 回應及 B4 GET /api/online/rooms/{roomId}/messages
- **預期輸出**：確認一則且 A 的最後時間仍 T0。
- **必須不變**：原棋局識別、完整有序棋步、終局與勝方保持原值。
- **預期 Red**：發訊令 A 的最後在線變成 T0+4。
- **需求依據**：FR-010、FR-012；候選 [第 137 列](candidates.md#L137)


#### TM-1413 過期後另一方的非同步命令早於其返回

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：過期後另一方的非同步命令早於其返回
- **前置條件**：Fixture「期限房」；A=10、B=30 秒，A 保持現有席位
- **輸入**：獨立房一由 A 先發訊 U7「甲」，首讀後 A 同步。房二 A 同步並首讀後，再由原 A 發訊 U7「甲」。
- **觀測通道**：D2 savedGame(roomId)／moves(gameId)；D3 members(roomId) 含最後在線；各自回應。 可合法取得時另首讀 B4 GET。
- **預期輸出**：房一 先新增「甲」且仍等候；A 回來後 timeout/A；房二先 timeout/A，命令合法新增「甲」且不改終局。
- **必須不變**：原有棋步保留。
- **預期 Red**：房一在 A 尚未同步時就以 A 返回為由裁定 timeout。
- **需求依據**：FR-010、FR-012；候選 [第 141 列](candidates.md#L141)


#### AU-5 無效／房外身分操作

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：無效／房外身分操作
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：分房送 U9、「外部訊息」：缺 Bearer、C 有自己的房外 Bearer、B 已離席仍帶原 Bearer。等候及對局分別以已驗證離房建立前置。
- **觀測通道**：HTTP 回應；首讀 D1/D2；有 B4 時另由存續成員 GET。
- **預期輸出**：缺 Bearer 401 UNAUTHORIZED，另兩組 403 ROOM_FORBIDDEN；錯誤無房內快照或訊息，拒絕不產生有效操作。
- **必須不變**：既有房、席、棋步、準備或訊息依前置保持。
- **預期 Red**：房外 C 取得房內資料，或拒絕後目標狀態仍改變。
- **需求依據**：FR-016、FR-013；候選 [第 177 列](candidates.md#L177)


#### HT-02 成功／拒絕回應的傳輸保護

- **類型**：TDD Slice
- **介面／seam**：B4
- **意圖**：成功／拒絕回應的傳輸保護
- **前置條件**：Fixture「一則已確認訊息」
- **輸入**：A 首送 U8「再見」，重送同一請求，A 與 C 分別 GET，C 另用 U9 發訊。
- **觀測通道**：各 HTTP headers 及完整序列化 body。
- **預期輸出**：各回應禁止快取，完整回應沒有任何原 Bearer 或 token 欄位；拒絕帶 code／可理解的繁中 message 且無房內快照。
- **必須不變**：原憑證只能繼續以 Authorization 使用。
- **預期 Red**：任一回應有原 Bearer、允許快取或拒絕時回傳整房內容。
- **需求依據**：FR-016、FR-013；候選 [第 181 列](candidates.md#L181)


#### RP-6 回應中斷與重啟後重送

- **類型**：TDD Slice
- **介面／seam**：B4 POST /api/online/rooms/{roomId}/messages
- **意圖**：回應中斷與重啟後重送
- **前置條件**：Fixture「已確認一手」
- **輸入**：成功送 A／U7／「你好」；保存通道確認提交、原客戶端未收到完整回應。相同 MySQL 重啟，固定在 T0+4 內，以原 Bearer、原目標、原 body 重送。
- **觀測通道**：兩份 HTTP 狀態／原回應記錄及重送回應，另觀察對應 D1/D2/D3 或 B4 GET 的已提交狀態。
- **預期輸出**：原 HTTP 狀態與原收據相同，只有首次的持久效果。離席重送回 room=null；仍具資格時可從成功快照讀回狀態。
- **必須不變**：第一次提交的對應房、席、手數、裁定或訊息仍維持。
- **預期 Red**：重啟後原收據遺失，重送產生第二個效果。
- **需求依據**：FR-015、FR-016；候選 [第 178 列](candidates.md#L178)


#### AJ-03 雙頁與房外頁驗證聊天及重整順序

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／B4、B3
- **意圖**：雙頁與房外頁驗證聊天及重整順序
- **前置條件**：環境「雙頁」；以 AJ-02 前置建立一手棋局，第三頁 C 只有自己的身分。
- **輸入**：
  1. A 輸入「你好」並傳送。
  2. B 輸入「輪到你了」並傳送。
  3. B 重整原分頁。
  4. C 僅用 A 的房碼在第三頁嘗試查看房內聊天，並以自己的憑證向該房讀寫。
- **觀測通道**：各頁的可見標籤、盤面、回合與操作狀態；涉及確認時記錄對應 HTTP 回應。
- **預期輸出**：
  1. 兩頁同一則，由小明發送「你好」。
  2. 兩頁依序顯示小明「你好」、小華「輪到你了」。
  3. 同序、同發訊者、同原文；恢復原房與原會員。
  4. C 看到 0 則該房訊息，原房兩頁仍恰有兩則。
- **必須不變**：各步保留原盤、手數與輪替。
- **預期 Red**：重整後順序逆轉、訊息重複，或房外頁看見一則。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1、US3-2；候選 [第 150 列](candidates.md#L150)


#### FE-12 聊天標記以文字節點呈現

- **類型**：TDD Slice
- **介面／seam**：F4
- **意圖**：聊天標記以文字節點呈現
- **前置條件**：環境「雙頁」；依 AJ-03 建立兩個成員頁。
- **輸入**：A 傳「 <b>將軍</b> 」。
- **觀測通道**：B 聊天區文字內容及 DOM 元素；觀察新增的一筆。
- **預期輸出**：B 的新增訊息含完整原文，對應區內無 b 元素，發訊者為小明。
- **必須不變**：既有兩則的序號與兩頁盤面維持。
- **預期 Red**：「將軍」被渲染成 b 元素。
- **需求依據**：FR-014、US3-3；候選 [第 157 列](candidates.md#L157)


#### FE-13 聊天輸入拒絕給出對應提示

- **類型**：TDD Slice
- **介面／seam**：F4
- **意圖**：聊天輸入拒絕給出對應提示
- **前置條件**：環境「雙頁」；依 AJ-03 建立兩個成員頁。
- **輸入**：A 各次填兩空格與 101 個「好」，按傳送。
- **觀測通道**：A 的輸入與提示、B 的訊息清單。
- **預期輸出**：分別顯示「請輸入訊息」、「訊息最多 100 字」，草稿與既有訊息不變。
- **必須不變**：既有兩則順序、原棋步與輪替都維持。
- **預期 Red**：101 字進入 B 的清單或畫面未提示。
- **需求依據**：FR-013、US3-2；候選 [第 155 列](candidates.md#L155)、[第 156 列](candidates.md#L156)


## NFR 涵蓋

| 需求 | 覆蓋 | 判定 |
| --- | --- | --- |
| NFR-001 | FE-10，TDD Slice | 單次已確認落子在限定環境內直接斷言 ≤ 2 秒。規格未要求百分位或樣本比例。 |

## 需求涵蓋

| 需求／驗收情境 | 案例 |
| --- | --- |
| FR-001 | DB-01、BE-01、BE-02、BE-03、BE-07、BE-08、BE-09、BE-32、AJ-01、FE-08、FE-09 |
| FR-002 | BE-02、BE-10、BE-11、BE-13、BE-29、BE-31、BE-33、FE-06、FE-07 |
| FR-003 | BE-04、BE-05、BE-14、BE-15、BE-34、AJ-01、DB-03 |
| FR-004 | BE-06、AJ-01、FE-01、FE-02、FE-10、TM-93 |
| FR-005 | BE-06、BE-16、BE-17、BE-18、BE-19、BE-20、BE-22、BE-21、BE-28、BE-35、BE-37、AJ-01、TM-94、TM-115、TM-116、TM-117、TM-118、TM-119、TM-130P、TM-143、TM-1411、DB-03 |
| FR-006 | BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、AJ-01、TM-105、TM-142、TM-143 |
| FR-007 | BE-30、BE-31、BE-38 |
| FR-008 | BE-38、TM-90、TM-91、TM-120、TM-121、TM-122、TM-123、TM-124、TM-130L、TM-138、TM-142、TM-144、TM-1412、BE-47、FE-11 |
| FR-009 | DB-04、TM-93、TM-94、TM-95、TM-96、TM-136、TM-143、AJ-02 |
| FR-010 | TM-91、TM-94、TM-95、TM-96、DB-05、TM-99、TM-100、DB-06、TM-102、TM-103、TM-104、TM-105、TM-106、TM-115、TM-116、TM-117、TM-118、TM-119、TM-120、TM-121、TM-122、TM-123、TM-124、TM-125、TM-126、TM-127、TM-128、TM-129、TM-130P、TM-130L、TM-130C、TM-136、TM-137P、TM-137G、TM-138、TM-139、TM-140、TM-143、TM-144、TM-1411、TM-1412、TM-1413、BE-49、BE-50、AJ-02、DB-03、BE-65 |
| FR-011 | BE-03、BE-29、BE-30、TM-95、TM-99、TM-103、TM-106、TM-107、AJ-02、BE-51、BE-61、BE-64、AU-4、HT-01 |
| FR-012 | TM-125、TM-127、TM-130C、TM-137P、TM-137G、TM-1413、BE-52、BE-57、BE-59、BE-60、BE-61、BE-62、BE-63、AJ-03 |
| FR-013 | TM-126、TM-128、TM-129、TM-130C、BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、AU-5、HT-02、AJ-03、FE-13 |
| FR-014 | FE-12 |
| FR-015 | DB-01、DB-02、BE-01、BE-32、BE-36、TM-106、BE-51、BE-52、BE-60、BE-61、BE-62、BE-64、RP-1、RP-2、RP-3、RP-4、RP-5、RP-6、AJ-03、DB-03、BE-65 |
| FR-016 | BE-12、BE-13、BE-14、BE-15、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、TM-105、TM-107、TM-130P、TM-130L、TM-139、TM-140、TM-142、TM-143、TM-144、BE-47、BE-48、BE-49、BE-50、BE-54、BE-60、BE-62、BE-63、AU-1、AU-2、AU-3、AU-4、AU-5、RP-1、RP-2、RP-3、RP-4、RP-5、RP-6、HT-01、HT-02 |
| FR-017 | FE-03、FE-04 |
| FR-018 | FE-05 |
| NFR-001 | FE-10 |
| SC-001 | AJ-01 |
| SC-002 | FE-10 |
| SC-003 | BE-35 |
| SC-004 | BE-61、BE-64 |
| SC-005 | BE-53、AJ-03 |
| US1-1 | BE-01、BE-02、BE-03、AJ-01 |
| US1-2 | BE-10、BE-11、BE-29、BE-31、FE-06、FE-07 |
| US1-3 | BE-04、BE-05、BE-34、AJ-01 |
| US1-4 | BE-06、AJ-01、FE-01、FE-10 |
| US1-5 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-22、BE-21、BE-28 |
| US1-6 | BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、AJ-01 |
| US1-7 | BE-30、BE-31 |
| US1-8 | FE-03、FE-04、FE-05 |
| US2-1 | TM-90、TM-91、FE-11 |
| US2-2 | DB-04、TM-93、TM-94、AJ-02 |
| US2-3 | TM-95、TM-96、TM-106、TM-107、AJ-02、BE-51、BE-61、BE-64 |
| US2-4 | DB-05、TM-99、TM-100、DB-06、TM-102、TM-103、TM-104、TM-105、AJ-02 |
| US3-1 | BE-52、BE-60、BE-61、AJ-03 |
| US3-2 | BE-53、BE-54、BE-55、BE-56、BE-57、BE-58、AJ-03、FE-13 |
| US3-3 | BE-59、FE-12 |


NFR-001、SC-002、FR-017、FR-018 由前端觀測，API 不具對手頁時點、模式選單或樣式。SC-003 由後端確認同操作是否只提交一手；畫面無法獨立證明資料交易。FR-016 的收據、競爭和交易證據來自後端，前端只能觀察使用者操作與呈現。跨故事 FR-015 由重啟、直接讀取和聊天原頁情境共同覆蓋，FR-016 由具名 B1–B4 的重送與授權案例覆蓋。

## 風險與未涵蓋

- **R1 定時時序與已保存的房態。** HTTP 使用可推進的測試時鐘，但參考只證明註冊與排程呼叫點，未證明正式元件採用它，也沒有公開的排程禁用或完成證據。對 TM-93–105、TM-115–130、TM-139–144 和 BE-65，若不能隔離或獨立證明先後，HTTP 首讀只能證明當時觀察結果，不能由此歸因為該請求或排程完成。D2/D3 可辨識終局與續期，無公開唯讀已保存房態，無法獨立證明 paused/playing 的提交。B3 snapshot 會評估與更新，只作另外的可見行為。另需核對 Store 與 HTTP 共用時鐘是否接線。
- **R2 Store 等價性。** 直接建 Store 不啟動排程。play、sync、leave 具有原資格與保存效果的具名候選，尚須核對 tokenHash、摘要、相同角色與同一交易的判定和提交。若只能證明部分效果，範圍限於該資料效果。領域 play、resign、evaluate、checkIn 可檢查計算，無法證明席位權限、落庫與收據。HTTP 與瀏覽器途徑均保留。成功釋位後 members 過濾離席者，TM-138、TM-120、TM-122 無法證明離席者保存的時間未被改寫。
- **R3 聊天的期限觀測。** B4 GET 只讀，仍要有會籍。TM-129 的兩席均過期，缺能確認不寫入且有權的訊息首讀，保留拒絕、D2/D3 裁定及時間，尚無法證明拒絕後未留下資料。未主動離席但逾期者的 B4 GET 具體映射無充分依據，保留已知的 B3 僅可讀裁定及 B4 已離席拒絕。TM-125–129、BE-50 沒有等價公開聊天 Store，HTTP 無法控制排程時只能觀察結果與訊息，尚無法證明裁定由發訊完成。
- **R4 部分寫入和操作收據。** 保留建房／加入、雙席準備、落子（包含最後一手）、離房認輸、到期評估、寫訊息各自的中途失敗及失敗後重試候選。要驗證回滾需在部分寫入後而提交前精準中斷，獨立首讀原房、成員、棋序、裁定或訊息，並證明無部分結果、重試只生效一次；Connections 僅證實連線來源，未證明中斷能力與寫入次序。無公共唯讀收據或房碼庫存查詢，重送比較保護已知收據，不能揭露不可達的隱藏重複房或中間收據。RP-1–6 還需獨立證明原回應確實未交付且已提交。重疊組須驗證兩請求有重疊，純同時起跑不足以證明實際交錯。
- **R5 前端控制與現況。** FE-01／02 需可證明回應已按指定順序交付的瀏覽器控制，或待建前端公開狀態入口，後者只覆蓋狀態協調。既有模式只斷言規格能查證的入口、輪替與回選單。人機棋力、指定欄演算法、錯誤訊息未給原文的部分未固定。兩頁、真 HTTP、重啟與 MySQL 目前均為規劃，實際接線、資料重置、門檻與傳輸方式仍待可執行應用驗證。


## 候選選擇索引

沿用原候選庫的各列。這張索引記錄選案去向及具體風險的位置。實際合併見 [merges.md](merges.md)。

| 來源列及情境 | 選案去向 |
| --- | --- |
| [43 房主建房](candidates.md#L43) | DB-01、BE-01 |
| [44 合法加入](candidates.md#L44) | BE-02 |
| [45 空白暱稱](candidates.md#L45) | BE-07、BE-08、FE-08 |
| [46 缺房碼](candidates.md#L46) | BE-09、FE-09 |
| [47 未知房碼](candidates.md#L47) | BE-10 |
| [48 關房碼](candidates.md#L48) | BE-31、FE-07 |
| [49 房滿](candidates.md#L49) | BE-11、FE-06 |
| [50 開局與終局拒絕加入](candidates.md#L50) | BE-29 |
| [51 同憑證另送加入](candidates.md#L51) | BE-12 |
| [52 兩訪客爭最後一席](candidates.md#L52) | BE-13 |
| [53 單席準備](candidates.md#L53) | BE-04 |
| [54 第二席準備](candidates.md#L54) | BE-05 |
| [55 同時準備與開局後再次準備](candidates.md#L55) | BE-14、BE-15 |
| [56 等候房補位](candidates.md#L56) | BE-30 |
| [57 最後一席離開](candidates.md#L57) | BE-31 |
| [58 正常落子及換手](candidates.md#L58) | DB-02、BE-06 |
| [59 非當前席](candidates.md#L59) | BE-16 |
| [60 已過時手數](candidates.md#L60) | BE-17 |
| [61 錯棋局識別](candidates.md#L61) | BE-18 |
| [62 滿欄](candidates.md#L62) | BE-19 |
| [63 欄位界線](candidates.md#L63) | BE-20、BE-21 |
| [64 未開局、已終局落子](candidates.md#L64) | BE-22、BE-28 |
| [65 七手直連四完整旅程](candidates.md#L65) | AJ-01 |
| [66 橫勝、兩方向斜勝、滿盤](candidates.md#L66) | BE-23、BE-24、BE-25、BE-26、BE-27 |
| [67 較舊回應晚到](candidates.md#L67) | FE-01 |
| [68 另一房回應晚到](candidates.md#L68) | FE-02 |
| [69 同機雙人](candidates.md#L69) | FE-03 |
| [70 人機](candidates.md#L70) | FE-04 |
| [71 線上視覺與操作](candidates.md#L71) | FE-05 |
| [72 本機確認後同步](candidates.md#L72) | FE-10 |
| [78 橫連四](candidates.md#L78) | BE-23 |
| [79 右上斜連四](candidates.md#L79) | BE-24 |
| [80 右下斜連四](candidates.md#L80) | BE-25 |
| [81 滿盤和局](candidates.md#L81) | BE-26 |
| [82 滿盤同時連四](candidates.md#L82) | BE-27 |
| [90 主動認輸](candidates.md#L90) | TM-90、FE-11 |
| [91 暫停中合資格者離房](candidates.md#L91) | TM-91 |
| [92 5 秒邊界的背景評估](candidates.md#L92) | DB-04 |
| [93 5 秒邊界的在線同步](candidates.md#L93) | TM-93 |
| [94 未經暫停處理即落子](candidates.md#L94) | TM-94 |
| [95 30 秒前本人返回](candidates.md#L95) | TM-95、AJ-02 |
| [96 30 秒前回來但另一人仍暫離](candidates.md#L96) | TM-96 |
| [97 早於 30 秒重啟返回](candidates.md#L97) | BE-51、BE-64 |
| [98 背景先見對手在線](candidates.md#L98) | DB-05、BE-65 |
| [99 逾期本人同步，對手在線](candidates.md#L99) | TM-99、AJ-02 |
| [100 在線者同步，對手逾期](candidates.md#L100) | TM-100 |
| [101 一過期、另一仍可回，先做定時評估](candidates.md#L101) | DB-06 |
| [102 一過期、另一仍可回，先由逾期者返](candidates.md#L102) | TM-102 |
| [103 一過期、另一仍可回，合資格側返回](candidates.md#L103) | TM-103 |
| [104 一過期、另一也過期](candidates.md#L104) | TM-104 |
| [105 終局後逾時或原席返回](candidates.md#L105) | TM-105 |
| [106 重啟後逾時不展延](candidates.md#L106) | TM-106 |
| [107 房碼接管與離席舊憑證](candidates.md#L107) | TM-107 |
| [115 落子遇對手到期，操作者在線](candidates.md#L115) | TM-115 |
| [116 落子遇本人到期，對手在線](candidates.md#L116) | TM-116 |
| [117 落子遇對手到期，操作者暫離可回](candidates.md#L117) | TM-117 |
| [118 落子遇本人到期，對手暫離可回](candidates.md#L118) | TM-118 |
| [119 落子遇兩人皆到期](candidates.md#L119) | TM-119 |
| [120 離房遇對手到期，操作者在線](candidates.md#L120) | TM-120 |
| [121 離房遇本人到期，對手在線](candidates.md#L121) | TM-121 |
| [122 離房遇對手到期，操作者暫離可回](candidates.md#L122) | TM-122 |
| [123 離房遇本人到期，對手暫離可回](candidates.md#L123) | TM-123 |
| [124 離房遇兩人皆到期](candidates.md#L124) | TM-124 |
| [125 發訊遇對手到期，操作者在線](candidates.md#L125) | TM-125 |
| [126 發訊遇本人到期，對手在線](candidates.md#L126) | TM-126 |
| [127 發訊遇對手到期，操作者暫離可回](candidates.md#L127) | TM-127 |
| [128 發訊遇本人到期，對手暫離可回](candidates.md#L128) | TM-128 |
| [129 發訊遇兩人皆到期](candidates.md#L129) | TM-129 |
| [130 首次期限命令前已終局](candidates.md#L130) | TM-130P、TM-130L、TM-130C、TM-105 |
| [136 落子不確認在線](candidates.md#L136) | TM-136 |
| [137 發訊不確認在線](candidates.md#L137) | TM-137P、TM-137G |
| [138 離房不確認在線](candidates.md#L138) | TM-138 |
| [139 回來先於到期](candidates.md#L139) | TM-139 |
| [140 到期先於回來](candidates.md#L140) | TM-140 |
| [141 過期後另一方的非同步命令早於其返回](candidates.md#L141) | TM-1411、TM-1412、TM-1413 |
| [142 最終落子與主動認輸競爭](candidates.md#L142) | TM-142 |
| [143 連四可提交時點與對手到期](candidates.md#L143) | TM-143 |
| [144 認輸先於到期或到期先於認輸](candidates.md#L144) | TM-144 |
| [150 雙頁聊天完整旅程](candidates.md#L150) | AJ-03 |
| [151 等候、對局和終局聊天](candidates.md#L151) | BE-52 |
| [152 房外讀取](candidates.md#L152) | BE-53 |
| [153 房外寫入](candidates.md#L153) | BE-54 |
| [154 會員身分與有效席位](candidates.md#L154) | BE-55 |
| [155 空白和缺少文字](candidates.md#L155) | BE-56、FE-13 |
| [156 99、100、101 碼位](candidates.md#L156) | BE-57、BE-58、FE-13 |
| [157 標記符號及原始空格](candidates.md#L157) | BE-59、FE-12 |
| [158 兩成員同時發訊](candidates.md#L158) | BE-60 |
| [159 重啟保留訊息和終局](candidates.md#L159) | BE-61 |
| [165 建房同 ID 重送](candidates.md#L165) | BE-32 |
| [166 加入同 ID 重送](candidates.md#L166) | BE-33 |
| [167 準備同 ID 重送](candidates.md#L167) | BE-34 |
| [168 同一手同時提交](candidates.md#L168) | BE-35 |
| [169 落子成功回應遺失，之後才重送](candidates.md#L169) | BE-36 |
| [170 同一玩家兩個 ID 爭同一手](candidates.md#L170) | BE-37 |
| [171 離房同 ID 重送](candidates.md#L171) | BE-38、BE-47 |
| [172 聊天同 ID 重送](candidates.md#L172) | BE-62 |
| [173 原成功命令在期限邊界重送](candidates.md#L173) | BE-48、BE-49、BE-50 |
| [174 重播原拒絕](candidates.md#L174) | BE-39、BE-40 |
| [175 同 ID 改輸入／目標／動作](candidates.md#L175) | BE-41、BE-42、BE-43 |
| [176 相同 ID 不同憑證](candidates.md#L176) | BE-46、BE-63 |
| [177 無效／房外身分操作](candidates.md#L177) | AU-1、AU-2、AU-3、AU-4、AU-5 |
| [178 回應中斷與重啟後重送](candidates.md#L178) | RP-1、RP-2、RP-3、RP-4、RP-5、RP-6 |
| [179 部分寫入後交易失敗](candidates.md#L179) | 缺可定位的交易失敗注入及獨立取證能力。保留每種操作的中斷情境，見風險 R4。 |
| [180 跨房收據鍵競爭](candidates.md#L180) | BE-44、BE-45 |
| [181 成功／拒絕回應的傳輸保護](candidates.md#L181) | HT-01、HT-02 |
