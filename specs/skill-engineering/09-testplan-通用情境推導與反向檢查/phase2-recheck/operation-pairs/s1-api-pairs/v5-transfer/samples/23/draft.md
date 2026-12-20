# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[選案](selected.md)、[候選情境](candidates.md)、[產品規格](project/specs/001-connect-four-online/spec.md)、[系統分析](project/specs/001-connect-four-online/plan.md)、[技術堆疊](project/specs/001-connect-four-online/techstack.md)、[技術研究](project/specs/001-connect-four-online/research.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[DBML](project/specs/001-connect-four-online/data/data-model.dbml)、[UI](project/specs/001-connect-four-online/ui/plan.md)、[參考限制與宣告](project/reference/)。涵蓋准入、準備、行棋、裁定、離房、續局、重啟與聊天，含既有模式入口。
- **不納入**：技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，依 spec「Out of Scope」。既有同機與人機的完整規則和難度只在原規格有斷言時才能驗證，本次涵蓋選定的入口和基本操作。依選案將提交途中失敗回滾列入風險 R01。

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建立房間、原席、準備與確認棋步。 |
| 2 | US2 離線後在期限內續局 | US1 | 以已確認棋步的原房、原席及原憑證驗證續局。 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 以已驗證的原席、棋局、同步與期限建立聊天及重整前提。 |

各故事依序安排資料 TDD Slice、後端 TDD Slice、唯一 Acceptance Journey、前端 TDD Slice。NFR-001 在 J01 直接斷言。

## 待開發系統介面

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI O1、O5、§2、§4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI O2、§2、§3.4、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI O3、§3.4、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI createRoom、joinRoom、markReady | US1 | 後端與資料測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI playMove、GameSnapshot | US1、US2 | 後端與資料測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI syncRoom、leaveRoom、RoomSnapshot 與總則；DBML D2–D3 | US1、US2、US3 | 後端與資料測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI sendMessage、listMessages、MessageList | US3 | 後端與資料測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1～US3 | 後端與資料測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 後端與資料測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 後端與資料測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 後端與資料測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| --- | --- | --- | --- |
| 後端與資料測試 | B1–B4、D1–D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4。Store 直接交易與真 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1–F4 | Playwright Chromium，使用獨立瀏覽器情境測正式畫面及真後端 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

| 介面 | 公開邊界 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| D1 | `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`leave`、`members` | 准入、準備、釋位、收據與有效座位的保存 | Bearer 解析、HTTP 狀態、房碼或錯誤提示 |
| D2 | `OnlineRoomStore.play`、`moves`、`savedGame` | 保存棋步、重複手數、先手與裁定錯誤 | HTTP 認證與錯誤接線、使用者如何看到結果 |
| D3 | `OnlineRoomStore.sync`、`assessRooms`、`members`、`savedGame` | 微秒門檻、選定寫入者、保存的在線時間與棋局結果 | 唯讀查詢無房間狀態，不能證明 paused 已提交。Store 無 HTTP 的 canAct 欄 |
| D4、B4 | `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | 真資料庫訊息順序、保存、重送、權限與重啟 | 無已知等價的獨立訊息寫入入口。排程可能先寫裁定 |
| B1 | `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | 房碼、會籍、操作識別及兩席開局的 HTTP 合約 | 雙頁顯示及傳輸以外的交易內細節 |
| B2 | `POST /api/online/rooms/{roomId}/moves` | 行棋資格、錯誤碼、重送、重力與終局回應 | 畫面輸入鎖定與過期分支的獨立寫入歸因 |
| B3 | `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | 原身分續局、期限、離房與重啟的 HTTP 合約 | 僅由 HTTP 與結果無法斷定命令和排程的提交順序 |
| F1 | O1 建房、加入、準備與 O5 模式選單 | 使用者能入房、看到準備及錯誤、進入既有模式 | DB 收據、寫入者 |
| F2 | O2 欄按鈕、狀態文字、棋盤與結果 | 回合、合法欄、舊盤排除、雙頁同步和鎖盤 | 授權、交易與裁定歸因 |
| F3 | O3 等待重連、原頁重整、確認離開 | 原盤續接、進度提示、裁定與鎖盤 | 保存工作由誰完成 |
| F4 | O4 聊天輸入、清單、暱稱、原樣文字 | 草稿、驗證回饋、渲染及房外畫面隔離 | 訊息提交及逾時裁定的寫入者 |

資料與控制能力取自 [research.md §2–4](project/specs/001-connect-four-online/research.md) 與 [參考 Java 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/)。直接交易、HTTP、畫面皆為待驗證的接線，最早可用點見 Fixtures。候選用途及可觀測限制沿用 [selected.md](selected.md) 的既定去向。

## 測試資料與環境

### 環境

- **資料庫**：每案或表列獨立分支使用重新遷移的空白 MySQL 8.4 `connect_four_test`。重啟案例保留同一容器及同一資料，停止舊服務再啟動新服務。直接 Store 使用已套用遷移的獨立容器及 JDBC 連線來源，建立前提後不開 HTTP 或定時程序。獨立 Store 遷移準備仍待實作接通。HTTP 使用 online context 的實際測試埠，真雙頁驗收規劃使用 API 8194、前端 5194。
- **時間**：`t0 = 2026-12-13T00:00:00Z`。一般動作凍結於 t0。期限案例在 t0 建立兩席在線基線，透過準備階段的原席同步留下表列時間。精度為微秒。狀態前置完成後，推進至指定 now，只送目標命令。HTTP 即使凍結時鐘，online 排程仍可能在同一 now 先寫。首讀用另一次唯讀查詢，排除再同步造成的變更。HTTP 結果與保存結果各自判定。
- **先手**：雙分支依受控抽籤來源固定為指定玩家。若案例以先手／後手描述，依開局回應的 `firstMemberId` 對照會員識別。直接 Store 的 ready 接受首手來源。參考 HTTP 環境僅展示固定分支，兩種 HTTP 先手的可控接線及各命令共用時鐘待驗。
- **身分與識別**：小明、小華、小美各生成不同的高熵分頁憑證，以 Bearer 傳入。小美是目標房外訪客。記下建房回傳的房碼、房間與會員 ID，局 ID 取開局回應。新操作各生成 UUID，原樣重送沿用同 UUID、原角色、原目標、原值。Store 使用該原席對應的 tokenHash、同一操作摘要與指定 now／Clock。需由 Store 呼叫者提供的 UUID、未分配房碼與二進位摘要是測試輸入，與伺服器回傳 ID 區別。
- **前端**：每人用獨立 BrowserContext。重整保留同一分頁身分。時間案例只允許指明的同步。J01 兩頁均前景、連線、無額外網路延遲，使用同一單調時基；其餘受控交付由對應案例指定。
- **首讀**：保存棋局用 `savedGame(roomId)`，棋步用 `moves(gameId)`，有效席位與時間用 `members(roomId)`。讀房內文字使用有會籍原席的 `GET …/messages`。每次目標操作回應後立刻取需要的首讀；先完成所有首讀，再執行任何會更新當前結果的同步或定時評估。無並行寫入的 Store 環境可對照操作前同樣的唯讀快照。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| --- | --- | --- | --- |
| 小明的單席 Store 房 | 小明、未準備、唯一有效席 | t0 以 registerRoom 建立，暱稱小明，記下回傳識別 | US1 D01-C01 之後 |
| 小明小華 Store 等候房 | 兩個不同原席 | 單席 Store 房以小華 joinRoom，使用原房碼、小華新操作識別 | US1 D01-C02 之後 |
| 雙席 Store 空盤 | 6×7、0 手 | Store 等候房兩人以各自新操作 ready；依案例指定先手 | US1 D02 之後 |
| Store 一手盤 | 第 1 手欄 1 列 1 | 雙席 Store 空盤，由指定先手 play 第 1 手第 1 欄 | US1 D04 之後 |
| 小明的單席 HTTP 房 | 小明、未準備 | O1 對應 createRoom，暱稱小明，原憑證；保留回應房碼 | US1 B01-C05 之後 |
| 小明小華 HTTP 等候房 | 雙席、各自憑證 | 單席 HTTP 房由小華以 createRoom 回傳房碼呼叫 joinRoom，暱稱小華 | US1 B01-C05 之後 |
| 雙席 HTTP 空盤 | 6×7、0 手 | HTTP 等候房各用本人憑證及新 ID markReady | US1 B02-C12 之後 |
| HTTP 一手盤 | 第 1 手欄 1 列 1，通常小明先手 | 雙席 HTTP 空盤，指定先手送合法第一手；如案例指定小明輪到，使用小華先手 | US1 B04-C18 之後 |
| 六手滿欄盤 | 只滿第 3 欄，仍進行中 | 從空盤依次落欄 3 六次，兩人交替 | US1 B04-C18 之後 |
| 七手直連四 | 小明勝，7 手 | 空盤小明先手，按欄 1、2、1、2、1、2、1 落子，保留兩席時間及最終回應；依案例使用對應 Store 或 HTTP | Store 在 US1 D04 後可建立，實際保存與裁定由 US2 D06-C53 同案保護；HTTP 在 US1 B06-C28 之後 |
| 一手盤期限前提 | 原席、原局、原一手；兩席分別 t0 與 t0+偏移 | 選對應邊界的一手盤，t0 時兩席已在線；只在案例列出的偏移同步另一原席。偏移 10 或 29 秒時僅該席延壽，如它必須維持在線則先以每 4 秒同步至不需再補，最後一次精確停在指定偏移；小明始終維持 t0 | Store US2 D05-C47 之後；HTTP US2 B08-C65 之後建立，續期由 B09-C67 保護 |
| 雙頁一手盤 | 小明、小華同房且只下一手 | 按 J01 建房、加入、準備。小明先手落第 1 欄，兩頁等到相同盤面 | US1 J01 之後 |
| 一手盤與首則訊息 | HTTP 一手盤，序號 1 是小明「先來」 | 在 t0 小明用新操作 ID POST 訊息，原席 GET 回讀紀錄 | US3 D07 之後 |
| 雙頁首則訊息 | 雙頁一手盤且有一則原樣文字 | 用房內聊天輸入 `<b>將軍</b>` 並傳送，等另一頁顯示 | US3 J03 之後 |

## 測試案例

### 比對方式

- 值相等指逐欄相等。棋盤以頂列到最底列、每列左至右的 6×7 格逐格比對，列號從底部 1 起算。以已保存手數、欄、先手與兩席顏色重建位置及下一手，終局另核對沒有可用下一手。手數以明列的棋步數計。
- 「恰好」對應數量與成員集合。棋步、訊息、收據按來源的欄位及指定順序比較。歷史收據與首次操作比對，當前快照與當前狀態比對。拒絕回應的「無房／訊息」指回應沒有受保護內容，`null` 僅在合約明定時比對。Store 使用公開回傳資料及可見拒絕語意，不自行指定例外或 HTTP 欄位。
- 「不變」指操作前已觀測的投影與首讀相同。棋步不變仍允許期限裁定另行提交。有效席位在 `members` 消失表示釋位，無從讀取離席者的後續時間。時間按 UTC 微秒精確比較。
- 「重疊」指兩次提交均已發起才等待結果。並行案例核對結果集合及單一終局，不把送出順序等同行為生效順序。時限量測取兩個事件的非負毫秒差，合格集合含 2000 ms。
- 下文 `createRoom/joinRoom/markReady/playMove/syncRoom/leaveRoom/sendMessage/listMessages` 指上表 OpenAPI 對應端點。落子 `(手,欄)` 代表以原房、有效局 ID、新 operationId 送出 `turnNumber,columnNumber`；遇重送、錯局、錯手另依案例指定。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 J01 驗證。
- **案例數**：34 個 TDD Slice、1 個 Acceptance Journey。

#### D01-C01 建房重送保留原席

- **類型**：TDD Slice
- **介面／seam**：D1／registerRoom、members
- **意圖**：防止建房重送保留原席。
- **前置條件**：環境「資料庫、時間、身分與識別」
- **輸入**：小明在 t0 傳入預先生成的 roomId、hostId、房碼及自身 tokenHash、operationId、摘要，nickname=小明；重送相同輸入。
- **觀測通道**：兩個 Admission 及各自回傳後 members。
- **預期輸出**：兩個回傳的房 ID、房碼、席 ID、ReceiptData 相等。有效席恰好一席，暱稱小明。
- **必須不變**：首次提交的有效席與原憑證、身分、收據在重送後維持。
- **預期 Red**：重送得到新 roomId，原操作產生兩個不同收據。
- **需求依據**：FR-001、FR-015、FR-016
- **來源**：FR-001、FR-015、FR-016；DBML D1；research.md §3。選案 C01。

#### D01-C02 競爭空席只提交一位

- **類型**：TDD Slice
- **介面／seam**：D1／joinRoom、members
- **意圖**：防止競爭空席只提交一位。
- **前置條件**：Fixture「小明的單席 Store 房」。
- **輸入**：小華與小美各以本人 tokenHash、不同 memberId、operationId、摘要及原房碼在 t0 重疊 joinRoom，重送成功者。
- **觀測通道**：兩次 Admission 或拒絕、重送結果及 members。
- **預期輸出**：恰好一個新加入成功；有效席恰好兩席；重送回同一收據和席。
- **必須不變**：小明的原席、暱稱與準備值。
- **預期 Red**：兩位都拿到成功收據。
- **需求依據**：FR-002、FR-016
- **來源**：FR-002、FR-016；DBML D1；research.md §3。選案 C02。

#### D02 第二席準備只開一局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／ready、savedGame、members
- **意圖**：防止第二席準備只開一局。
- **前置條件**：Fixture「小明小華 Store 等候房」；兩個獨立房，分別固定小明與小華先手。
- **輸入**：兩席用原 tokenHash、各自準備 ID、摘要，於 t0 先小明再小華 ready；原樣重送小華。
- **觀測通道**：每次 Membership 或拒絕、提交後 savedGame 與 members。
- **預期輸出**：第一席準備後只有小明 ready，無局；第二席完成後雙席 ready，保存一個空局及指定先手。重播同一收據與同一局識別，仍 0 手。
- **必須不變**：兩個原會員 ID、暱稱和座位。
- **預期 Red**：第一席準備即保存棋局，或重送回另一局。
- **需求依據**：FR-003、FR-015、FR-016
- **來源**：FR-003、FR-015、FR-016；DBML D1–D2；research.md §3–4。選案 C10。

#### D03 等候房離開釋位

- **類型**：TDD Slice
- **介面／seam**：D1／leave、members
- **意圖**：防止等候房離開釋位。
- **前置條件**：Fixture「小明小華 Store 等候房」，只讓小明 ready；另取「小明的單席 Store 房」。
- **輸入**：雙席房由小華以原 tokenHash、新操作 ID、摘要與 t0 Clock leave；單席房由小明相同方式 leave。
- **觀測通道**：兩次結果、各房 members。
- **預期輸出**：雙席房只剩原小明且 ready=false。單席房讀回 0 席。
- **必須不變**：雙席房小明原席 ID、顏色及暱稱。
- **預期 Red**：小華仍為有效席，或唯一剩下的小明仍 ready。
- **需求依據**：FR-007、FR-016
- **來源**：FR-007、FR-016；DBML D1；research.md §3。選案 C14。

#### D04 同手重送只保存一筆

- **類型**：TDD Slice
- **介面／seam**：D2／play、moves、savedGame
- **意圖**：防止同手重送只保存一筆。
- **前置條件**：Fixture「雙席 Store 空盤」，小明先手，雙席 t0 在線。
- **輸入**：小明在 t0 以原 tokenHash、相同 ID／摘要重疊 play 原局 (1,1) 兩次。
- **觀測通道**：兩個 Played、moves、savedGame。
- **預期輸出**：兩份原棋步收據相同，恰好一筆第 1 手第 1 欄。回傳棋盤底列一顆，輪小華第 2 手。
- **必須不變**：原局 ID、先手、未終局且無勝方。
- **預期 Red**：回讀兩筆棋步或兩份收據落點不同。
- **需求依據**：FR-005、FR-015、FR-016、SC-003
- **來源**：FR-005、FR-015、FR-016、SC-003；DBML D2；research.md §3。選案 C16。

#### B01-C05 合法准入回傳同房原席

- **類型**：TDD Slice
- **介面／seam**：B1／createRoom、joinRoom
- **意圖**：防止合法准入回傳同房原席。
- **前置條件**：環境「資料庫、身分與識別」。
- **輸入**：小明送 nickname=小明建房，小華帶回傳 code、nickname=小華加入。分別原樣重送兩個請求。
- **觀測通道**：四個 HTTP 回應、members。
- **預期輸出**：四次均 201；同房不同會員、各自 youMemberId 正確，重送逐欄回原 receipt，兩席仍是原人。
- **必須不變**：各操作首次成功取得的身分與收據在重送時維持。
- **預期 Red**：加入拿到不同房間，或重送產生新席。
- **需求依據**：FR-001、FR-015、FR-016、US1-1
- **來源**：FR-001、FR-015、FR-016、US1-1；OpenAPI createRoom／joinRoom。選案 C05。

#### B01-C06 不可用房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／joinRoom
- **意圖**：防止不可用房碼拒絕加入。
- **前置條件**：Fixture「小明小華 HTTP 等候房」；空庫中另選一個未分配且合約格式有效的房碼，取與唯一已分配碼同字元集及長度、但不同的合法值。若已分配值為 K7M4PX，用 K7M4PY。
- **輸入**：小美各用新 ID 及 nickname=小美，依序送雙席房 code、未分配 code。
- **觀測通道**：兩個 HTTP 回應與原房 members。
- **預期輸出**：依序 409 ROOM_FULL、404 ROOM_NOT_FOUND。
- **必須不變**：雙席成員與準備原值。
- **預期 Red**：雙席房加入回 201，或未知房碼成立。
- **需求依據**：FR-002、US1-2
- **來源**：FR-002、US1-2；OpenAPI joinRoom。選案 C06。

#### B01-C07 HTTP 搶位只允許一人

- **類型**：TDD Slice
- **介面／seam**：B1／joinRoom
- **意圖**：防止HTTP 搶位只允許一人。
- **前置條件**：Fixture「小明的單席 HTTP 房」。
- **輸入**：小華和小美各送本名、原房碼、新 ID 並重疊；原樣重送成功者。
- **觀測通道**：三個 HTTP 回應及 members。
- **預期輸出**：先前兩次恰好一個 201，另一個 409 ROOM_FULL；成功重送 201、原收據與原席。
- **必須不變**：原房及小明席。
- **預期 Red**：兩個競爭請求都 201。
- **需求依據**：FR-002、FR-016
- **來源**：FR-002、FR-016；OpenAPI joinRoom。選案 C07。

#### B01-C08 變更操作內容不能取得原收據

- **類型**：TDD Slice
- **介面／seam**：B1／createRoom、joinRoom
- **意圖**：防止變更操作內容不能取得原收據。
- **前置條件**：Fixture「小明的單席 HTTP 房」保留原建房 ID；建立其他等候房供目標用。
- **輸入**：獨立重跑同憑證同 ID：建房改 nickname=小明二；改送加入、nickname=小明、另一房 code；另取成功的加入收據，用該加入 ID 改到另一房 code。
- **觀測通道**：HTTP 回應及兩目標房 members。
- **預期輸出**：每次 409 OPERATION_CONFLICT，不產生新成功收據。
- **必須不變**：原房與原席，其他等候房的有效席不變。
- **預期 Red**：同 ID 改值後仍 201 且建立新房。
- **需求依據**：FR-016
- **來源**：FR-016；OpenAPI 總則及 D1。選案 C08。

#### B01-C09 新 ID 不可為同憑證分配另一席

- **類型**：TDD Slice
- **介面／seam**：B1／joinRoom
- **意圖**：防止新 ID 不可為同憑證分配另一席。
- **前置條件**：Fixture「小明的單席 HTTP 房」，刻意保留空席。
- **輸入**：小明原憑證以新 ID、原 code、nickname=小明嘗試加入。
- **觀測通道**：HTTP 回應與 members。
- **預期輸出**：409 ALREADY_JOINED，仍只有小明。
- **必須不變**：原小明 ID、顏色及準備。
- **預期 Red**：201 且同憑證占用兩席。
- **需求依據**：FR-002、FR-016
- **來源**：FR-002、FR-016；OpenAPI joinRoom。選案 C09。

#### B02-C12 單席重準備不能開局

- **類型**：TDD Slice
- **介面／seam**：B1／markReady
- **意圖**：防止單席重準備不能開局。
- **前置條件**：Fixture「小明小華 HTTP 等候房」。
- **輸入**：小明送準備、原樣重送；小華以新 ID 準備、原樣重送。
- **觀測通道**：四份 HTTP 200 快照與收據，最後唯讀 savedGame。
- **預期輸出**：前兩份只有小明 ready、game=null。兩人準備後，同 ID 回原收據且同一局，6×7 全空、0 手、先手為兩席之一，當前人為先手。
- **必須不變**：原席、房碼與角色。
- **預期 Red**：小明重送後已出現空局。
- **需求依據**：FR-003、FR-016、US1-3
- **來源**：FR-003、FR-016、US1-3；OpenAPI markReady。選案 C12。

#### B02-C13 重疊準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／markReady
- **意圖**：防止重疊準備只開一局。
- **前置條件**：Fixture「小明小華 HTTP 等候房」；房外小美有獨立憑證。
- **輸入**：在獨立同前提房送小美準備。競爭房重疊小明、小華及小明原請求副本的準備。
- **觀測通道**：四次 HTTP 回應，members、savedGame。
- **預期輸出**：小美 403 ROOM_FORBIDDEN，既有席未準備且無局。合法提交完成後只見一個空局，重播收據相等。
- **必須不變**：兩席會員 ID 及原座。
- **預期 Red**：房外請求將小明改為準備，或重疊回應指向兩個棋局。
- **需求依據**：FR-003、FR-016
- **來源**：FR-003、FR-016；OpenAPI markReady。選案 C13。

#### B03 等候離房後依剩餘席位開放准入

- **類型**：TDD Slice
- **介面／seam**：B3、B1／leaveRoom、joinRoom
- **意圖**：防止等候離房後依剩餘席位開放准入。
- **前置條件**：Fixture「小明小華 HTTP 等候房」，小明先準備；另取「小明的單席 HTTP 房」。
- **輸入**：小華原席以新 ID 離房，小美填回傳 code 與 nickname=小美補位；小華原樣重送。單席分支小明離開，小美用該舊 code 加入。
- **觀測通道**：HTTP 回應、離房後先讀 members，再做後續動作。
- **預期輸出**：有餘席時小明留座且未準備、小美 201 補位。離房重送 200、原收據且 room=null。單席分支離開後原碼 404 ROOM_NOT_FOUND。
- **必須不變**：小明存留的原席、暱稱和房碼；重送不影響小美已確認席位。
- **預期 Red**：小華已走但小美仍得到 ROOM_FULL。
- **需求依據**：FR-007、FR-016、US1-7
- **來源**：FR-007、FR-016、US1-7；OpenAPI leaveRoom／joinRoom。選案 C15。

#### B04-C18 合法落子依重力推進回合

- **類型**：TDD Slice
- **介面／seam**：B2、B3／playMove、syncRoom
- **意圖**：防止合法落子依重力推進回合。
- **前置條件**：Fixture「雙席 HTTP 空盤」，小明先手且固定在線。
- **輸入**：小明 (1,1)，小華 (2,1)；記錄保存後讓兩席各同步一次。
- **觀測通道**：每手回應，savedGame、moves 與原席同步快照。
- **預期輸出**：每手 200；先底列小明、再第 2 列小華；手數依序 1、2，下一手依序是小華第 2 手、小明第 3 手。兩席回讀同盤同回合。
- **必須不變**：原局、先手、未終局及空勝方。
- **預期 Red**：第二顆棋落在最上列，或確認兩手後仍輪小華。
- **需求依據**：FR-004、FR-005、US1-4
- **來源**：FR-004、FR-005、US1-4；OpenAPI playMove／syncRoom。選案 C18。

#### B04-C27 HTTP 同操作重送只落一手

- **類型**：TDD Slice
- **介面／seam**：B2／playMove
- **意圖**：防止HTTP 同操作重送只落一手。
- **前置條件**：Fixture「雙席 HTTP 空盤」，小明先手且兩席在線。
- **輸入**：小明送兩份相同操作 ID 的 (1,1) 並重疊；首讀後用新 ID 重送 (1,1)。
- **觀測通道**：HTTP 回應、每一階段 savedGame／moves。
- **預期輸出**：前兩次 200、同 receipt，只一手且回合只換一次。新 ID 409，code 在 STALE_TURN、WRONG_TURN 中。
- **必須不變**：新 ID 被拒後原盤、原局、原結果均維持一手。
- **預期 Red**：兩份輸入提交兩顆棋。
- **需求依據**：FR-005、FR-016、SC-003
- **來源**：FR-005、FR-016、SC-003；OpenAPI playMove。選案 C27。

#### B05a 非當前席不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止非當前席不能落子。
- **前置條件**：Fixture「HTTP 一手盤」，固定在線。
- **輸入**：小明送 (2,2)。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 WRONG_TURN，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C19。

#### B05b-C20 錯手數不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止錯手數不能落子。
- **前置條件**：Fixture「HTTP 一手盤」，固定在線。
- **輸入**：小華分別送 (1,2)、(3,2)，獨立重建。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 STALE_TURN，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C20。

#### B05b-C21 錯棋局不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止錯棋局不能落子。
- **前置條件**：Fixture「HTTP 一手盤，另有獨立已開局房」，固定在線。
- **輸入**：小華用另一房回傳的 gameId 送原房 (2,2)。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 STALE_TURN，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C21。

#### B05c 滿欄不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止滿欄不能落子。
- **前置條件**：Fixture「六手滿欄盤，小明先手」，固定在線。
- **輸入**：小明送 (7,3)。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 COLUMN_FULL，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C22。

#### B05d 越界欄不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止越界欄不能落子。
- **前置條件**：Fixture「雙席 HTTP 空盤，小明先手」，固定在線。
- **輸入**：小明分別送 (1,0)、(1,8)，獨立重建。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：400 INVALID_COLUMN，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C23。

#### B05e 已確認終局不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止已確認終局不能落子。
- **前置條件**：Fixture「七手直連四」，固定在線。
- **輸入**：小華用新 ID 送 (8,2)。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 GAME_FINISHED，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C24。

#### B05f 外房憑證不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止外房憑證不能落子。
- **前置條件**：Fixture「HTTP 一手盤，另房的小美有有效憑證」，固定在線。
- **輸入**：小美用本人 Bearer，送目標房 (2,2)。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：403 ROOM_FORBIDDEN，無新棋步收據。
- **必須不變**：讀回原棋局 ID、先手、棋步及結果，重建的盤面與回合維持原值。
- **預期 Red**：回 200，保存棋步比輸入前多一筆。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C25。

#### B05g 等候房不能落子

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止等候房不能落子。
- **前置條件**：Fixture「小明小華 HTTP 等候房，另建一局取得格式有效的 gameId」，固定在線。
- **輸入**：小明送等候房 (1,1)，帶另一房的 gameId。
- **觀測通道**：目標 HTTP 回應；任何同步前，以 savedGame、moves 首讀。
- **預期輸出**：409 GAME_UNAVAILABLE，無新棋步收據。
- **必須不變**：原房仍沒有已保存棋局。
- **預期 Red**：回 200，原房新增一手並建立棋局。
- **需求依據**：FR-005、FR-016、US1-5
- **來源**：FR-005、FR-016、US1-5；OpenAPI playMove；research.md §3。選案 C26。

#### B06-C28 直連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止直連四只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 7 手，欄序 1、2、1、2、1、2、1。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 6 手均為 in_progress。第 7 手 200、connect_four，勝方 先手、欄 1 列 1–4，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 7 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C28。

#### B06-C30 橫連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止橫連四只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 13 手，欄序 5、3、6、3、7、6、7、6、6、5、1、7、4。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 12 手均為 in_progress。第 13 手 200、connect_four，勝方 先手、列 1 欄 4–7，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 13 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C30。

#### B06-C32 上升斜連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止上升斜連四只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 13 手，欄序 3、6、4、5、6、5、4、7、5、6、3、5、6。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 12 手均為 in_progress。第 13 手 200、connect_four，勝方 先手、(欄,列) (3,1) 至 (6,4)，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 13 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C32。

#### B06-C34 下降斜連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止下降斜連四只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 13 手，欄序 4、7、2、5、5、3、6、3、4、3、4、1、3。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 12 手均為 in_progress。第 13 手 200、connect_four，勝方 先手、(3,4) 至 (6,1)，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 13 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C34。

#### B06-C36 滿盤和局只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止滿盤和局只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 42 手，欄序 4、4、2、7、6、1、2、2、5、3、7、7、2、5、2、3、4、2、5、4、5、5、6、3、4、7、4、1、7、5、3、7、1、6、6、6、6、3、1、3、1、1。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 41 手均為 in_progress。第 42 手 200、draw，勝方 null、滿 42 格、無連四，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 42 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C36。

#### B06-C38 滿盤最後一手連四只裁定一次

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2／savedGame、moves
- **意圖**：防止滿盤最後一手連四只裁定一次。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席固定在線；先手依回傳。
- **輸入**：依次送第 1 至 42 手，欄序 4、7、3、7、2、5、3、4、7、1、2、3、3、4、1、7、1、2、5、1、1、1、2、4、6、7、5、5、6、7、4、6、6、4、6、6、2、3、5、2、3、5。由末手玩家用原 ID 重送末手。
- **觀測通道**：每手回應、首讀 savedGame 及 moves；重送回應與首讀。
- **預期輸出**：前 41 手均為 in_progress。第 42 手 200、connect_four，勝方 後手、列 6 欄 4–7，terminal game 的 currentMemberId 與 turnNumber 為 null。首讀恰好 42 手、同一結果與勝方；重送同收據。
- **必須不變**：原局 ID、先手及末手前的所有棋步；重送時保存終局保持原值。
- **預期 Red**：末手保存結果仍為 in_progress，或重送後改變原裁定。
- **需求依據**：FR-006、FR-015、FR-016、US1-6
- **來源**：FR-006、FR-015、FR-016、US1-6；OpenAPI playMove。選案 C38。

#### J01 雙頁建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2；B2／playMove 確認時點
- **意圖**：防止雙頁在完整對局中失去一致性或超過同步門檻。
- **前置條件**：環境「前端」及「資料庫」；兩個空白前景情境。
- **輸入**：
  1. 小明選「線上雙人」，暱稱小明，按「建立房間」。
  2. 小華同模式輸入自己暱稱與畫面房碼，按「加入房間」。
  3. 小明和小華各按「準備」。
  4. 先手按第 1 欄。從伺服器成功確認該手開始計時，直到對手畫面同時顯示棋子與新回合。
  5. 兩人依確認的回合交替選 2、1、2、1、2、1 欄，逐手等待兩頁完成更新。
- **觀測通道**：兩頁房碼、席位、可用欄、棋盤、手數與文字；第 1 手 HTTP 200 的確認事件與對手畫面同一單調時基。
- **預期輸出**：
  1. 小明看到新房碼與自己一席。
  2. 兩頁同房碼，恰好小明、小華兩個原席。
  3. 兩頁進入同一局空盤、0 手、同先手，只有當前席有可用欄。
  4. 兩頁欄 1 底列各顯示同一顆棋，當前方改為後手；確認到對手顯示棋子及新回合的差值 ≤2000 ms。
  5. 每手兩頁棋盤及回合一致，非當前席欄停用。第 7 手先手直連四，兩頁同一勝方及 7 手，所有欄鎖定。
- **必須不變**：建房後到終局保持相同房碼、原席與開局先手。
- **預期 Red**：任一頁仍顯示 6 手，或第 1 手到對手畫面差值大於 2000 ms。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002
- **來源**：FR-001、FR-003、FR-004、FR-006、US1 Independent Test、SC-001；UI O1–O2；NFR-001、SC-002；UI O2；research.md §2、§4。選案 C40、C41。

#### F01-C42 舊盤及他房回應不能覆蓋本房

- **類型**：TDD Slice
- **介面／seam**：F2／O2 棋盤及對應同步回應
- **意圖**：防止舊盤及他房回應不能覆蓋本房。
- **前置條件**：Fixture「雙頁一手盤」；可控回應讓本房第 2 手盤面顯示為 revision 9。
- **輸入**：獨立重跑交付本房 revision 8 的第 1 手快照、另一房 revision 10 的空盤回應。
- **觀測通道**：本房畫面的盤面、回合、手數與欄按鈕。
- **預期輸出**：兩次交付後仍呈現本房 revision 9 的 2 手與當前方。
- **必須不變**：房間識別、棋盤、手數、回合與欄位可用性。
- **預期 Red**：顯示 1 手舊盤，或他房空盤覆蓋本房。
- **需求依據**：FR-004、US1-4
- **來源**：FR-004、US1-4；UI §3.4、§5。選案 C42。

#### F01-C43 畫面只接受當前合法輸入

- **類型**：TDD Slice
- **介面／seam**：F2／O2 棋盤與鍵盤欄操作
- **意圖**：防止畫面只接受當前合法輸入。
- **前置條件**：Fixture「雙頁一手盤」的雙頁建局方式，改用「六手滿欄盤」的公開欄序，小明先手。
- **輸入**：看小華的欄、看小明第 3 欄；小明以鍵盤啟動第 4 欄，將確認回應留到觀測後交付。
- **觀測通道**：兩頁可用欄、手數、棋盤及提示。
- **預期輸出**：小華所有欄停用；小明第 3 欄不可用。第 4 欄送出待確認時顯示「確認落子中…」，欄停用。
- **必須不變**：待確認期間兩頁仍是原 6 手與原盤。
- **預期 Red**：確認尚未到達已顯示第 7 顆棋。
- **需求依據**：FR-004、FR-005、FR-016
- **來源**：FR-004、FR-005、FR-016；UI O2、§4–5。選案 C43。

#### F02-C44 既有對戰模式仍可從選單進入

- **類型**：TDD Slice
- **介面／seam**：F1／O5 模式選單
- **意圖**：防止既有對戰模式仍可從選單進入。
- **前置條件**：環境「前端」；兩個獨立空白畫面。
- **輸入**：分別開啟「同機雙人」、「人機對戰」，於開始後選第 1 欄。
- **觀測通道**：棋盤、席位、當前方及欄可用性。
- **預期輸出**：同機模式出現一顆棋並由紅換黃。人機顯示玩家與電腦席位，電腦走棋期間玩家欄停用。
- **必須不變**：無，模式和棋盤是本次操作建立。
- **預期 Red**：兩個入口都進線上房間表單，或電腦走棋時玩家仍可再按欄。
- **需求依據**：FR-017、US1-8
- **來源**：FR-017、US1-8；UI O5、§4。選案 C44。

#### F02-C45 線上房沿用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止線上房沿用指定視覺。
- **前置條件**：環境「前端」；雙頁由模式入口建立同房。
- **輸入**：選「線上雙人」並按 J01 公開操作開局，先手第 1 欄、後手第 2 欄，再讀畫面樣式。
- **觀測通道**：背景、兩顆棋的計算顏色與字體堆疊。
- **預期輸出**：背景 #0B1630，紅棋 #F76472，黃棋 #FFD15C；字體依序 system-ui、-apple-system、BlinkMacSystemFont、sans-serif。
- **必須不變**：無，待比較的棋盤樣式與棋子在本次流程建立。
- **預期 Red**：紅棋與黃棋計算顏色相同。
- **需求依據**：FR-018、US1-8
- **來源**：FR-018、US1-8；UI §2。選案 C45。

#### F03 加入拒絕顯示對應房況

- **類型**：TDD Slice
- **介面／seam**：F1／O1 加入房間
- **意圖**：防止加入拒絕顯示對應房況。
- **前置條件**：Fixture「小明小華 HTTP 等候房」；另用 B03 的單席離房步驟產生已關閉房碼，兩個獨立小美頁。
- **輸入**：小美輸入自己暱稱及各房實際 code，分別按「加入房間」。
- **觀測通道**：入房表單錯誤文字、席位畫面。
- **預期輸出**：依序顯示「房間已滿」及「找不到房間，或房碼已失效」，兩次均未入房。
- **必須不變**：原頁暱稱和目標房仍無小美席。
- **預期 Red**：已關房顯示「房間已滿」，使兩種拒絕不可區分。
- **需求依據**：FR-002、FR-007、US1-2
- **來源**：FR-002、FR-007、US1-2；UI §4–5。選案 C46。

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 J02 驗證。
- **案例數**：60 個 TDD Slice、1 個 Acceptance Journey。

#### D05-C47 5 秒門檻依同步前時間判斷

- **類型**：TDD Slice
- **介面／seam**：D3／Store sync、members、savedGame
- **意圖**：防止5 秒門檻依同步前時間判斷。
- **前置條件**：Fixture「Store 一手盤」，小明 t0 在線後暫停同步，小華為當前席且在目標時點前最後一次為 t0+4 秒。
- **輸入**：獨立重建三次；分別在 t0+4.999999、5.000000、5.000001 秒用小華原 tokenHash 與 Clock 執行 sync。
- **觀測通道**：sync 回傳的房／棋局與 首讀 savedGame、moves、members，操作前後比對兩席時間。
- **預期輸出**：前一筆 playing，達界與超界兩筆 paused。各次僅小華 lastSeenAt 精確等於 now，棋局仍 in_progress。
- **必須不變**：小明 lastSeenAt=t0、原棋步、先手與空勝方。
- **預期 Red**：達 5 秒仍回 playing，或小明時間被小華的同步更新。
- **需求依據**：FR-009、FR-010
- **來源**：FR-009、FR-010；OpenAPI syncRoom；DBML D3；research.md §3–4。選案 C47。

#### D05-C48 最後一微秒可原席返回

- **類型**：TDD Slice
- **介面／seam**：D3／Store sync、members、savedGame
- **意圖**：防止最後一微秒可原席返回。
- **前置條件**：Fixture「一手盤期限前提」的 Store 分支，小明 t0、小華 t0+29 秒。
- **輸入**：小明原 tokenHash，Clock now=t0+29.999999 秒執行 sync。
- **觀測通道**：sync 回傳及 首讀 savedGame、moves、members。
- **預期輸出**：原房、原小明席與同一局，playing；小明精確續期至 t0+29.999999，小華為第 2 手玩家。
- **必須不變**：小華 t0+29、原棋步及結果。
- **預期 Red**：回傳仍 paused，或小明保存時間四捨五入至 30 秒。
- **需求依據**：FR-010、FR-011
- **來源**：FR-010、FR-011；OpenAPI syncRoom；DBML D3；research.md §3–4。選案 C48。

#### D06-C49 暫離時尚不裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame、moves、members
- **意圖**：防止暫離時尚不裁定。
- **前置條件**：環境「資料庫、時間」與 Fixture「一手盤期限前提（直接 Store）」，小明最後 t0、小華 t0+4 秒。
- **輸入**：只執行一次 assessRooms，Clock now=t0+5 秒。
- **觀測通道**：首讀 savedGame、moves、members，任何同步前。
- **預期輸出**：首讀保存 in_progress、無勝方。房間應等待。此案的唯讀通道只可判定未終局。
- **必須不變**：原局 ID、先手及原棋步、兩席 lastSeenAt 精確維持 t0 與 t0+4 秒。
- **預期 Red**：保存 timeout。
- **需求依據**：FR-009、FR-010、FR-015、FR-016
- **來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4。選案 C49。

#### D06-C50 單方到期且對手在線時定勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame、moves、members
- **意圖**：防止單方到期且對手在線時定勝。
- **前置條件**：環境「資料庫、時間」與 Fixture「一手盤期限前提（直接 Store）」，小明最後 t0、小華 t0+29 秒。
- **輸入**：只執行一次 assessRooms，Clock now=t0+30 秒。
- **觀測通道**：首讀 savedGame、moves、members，任何同步前。
- **預期輸出**：首讀保存 timeout、勝方小華。
- **必須不變**：原局 ID、先手及原棋步、兩席 lastSeenAt 精確維持 t0 與 t0+29 秒。
- **預期 Red**：首讀仍為 in_progress。
- **需求依據**：FR-010、FR-015、FR-016
- **來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4。選案 C50。

#### D06-C51 對手尚在期限內時維持未終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame、moves、members
- **意圖**：防止對手尚在期限內時維持未終局。
- **前置條件**：環境「資料庫、時間」與 Fixture「一手盤期限前提（直接 Store）」，小明最後 t0、小華 t0+10 秒。
- **輸入**：只執行一次 assessRooms，Clock now=t0+30 秒。
- **觀測通道**：首讀 savedGame、moves、members，任何同步前。
- **預期輸出**：首讀保存 in_progress、無勝方。房間應等待。此案的唯讀通道只可判定未終局。
- **必須不變**：原局 ID、先手及原棋步、兩席 lastSeenAt 精確維持 t0 與 t0+10 秒。
- **預期 Red**：首讀 timeout。
- **需求依據**：FR-010、FR-015、FR-016
- **來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4。選案 C51。

#### D06-C52 雙席同時到期時作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame、moves、members
- **意圖**：防止雙席同時到期時作廢。
- **前置條件**：環境「資料庫、時間」與 Fixture「一手盤期限前提（直接 Store）」，小明最後 t0、小華 t0+0 秒。
- **輸入**：只執行一次 assessRooms，Clock now=t0+30 秒。
- **觀測通道**：首讀 savedGame、moves、members，任何同步前。
- **預期輸出**：首讀保存 void、無勝方。
- **必須不變**：原局 ID、先手及原棋步、兩席 lastSeenAt 精確維持 t0 與 t0+0 秒。
- **預期 Red**：首讀 timeout 且有勝方。
- **需求依據**：FR-010、FR-015、FR-016
- **來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4。選案 C52。

#### D06-C53 定時評估不得改寫已終局

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store assessRooms、savedGame、moves、members
- **意圖**：防止定時評估不得改寫已終局。
- **前置條件**：環境「資料庫、時間」與 Fixture「七手直連四（直接 Store）」，小明最後 t0、小華 t0+0 秒。
- **輸入**：只執行一次 assessRooms，Clock now=t0+30 秒。
- **觀測通道**：首讀 savedGame、moves、members，任何同步前。
- **預期輸出**：首讀保存 connect_four、勝方小明。
- **必須不變**：原局 ID、先手及原棋步、兩席 lastSeenAt 精確維持 t0 與 t0+0 秒。
- **預期 Red**：原連四被 void 覆蓋。
- **需求依據**：FR-010、FR-015、FR-016
- **來源**：FR-009、FR-010、FR-015、FR-016；plan.md B3；research.md §3–4。選案 C53。

#### U2落子x-Store Store 小明於期限點落子須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.play，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、原 gameId、第 2 手第 2 欄與 now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C90。

#### U2離開x-Store Store 小明於期限點離開須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.leave，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C95。

#### U2同步x-Store Store 小明於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.sync，原房 ID、原席 tokenHash、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：回傳原席 Membership，Room.status=finished。資格由原時間、會員及保存狀態佐證，HTTP 另斷言 canAct。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C100。

#### U2落子o-Store Store 小華於期限點落子須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手，使發起者原為第 2 手玩家。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.play，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、原 gameId、第 2 手第 2 欄與 now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 GAME_FINISHED 所代表的棋局已終局。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C108。

#### U2離開o-Store Store 小華於期限點離開須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.leave，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：原席離房成功，小華有效席釋出。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；未離席小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C113。

#### U2同步o-Store Store 小華於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.sync，原房 ID、原席 tokenHash、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：回傳原席 Membership，Room.status=finished。資格由原時間、會員及保存狀態佐證，HTTP 另斷言 canAct。小華 lastSeenAt 更新至 now。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C118。

#### U2落子w-Store Store 小明於期限點落子須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.play，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、原 gameId、第 2 手第 2 欄與 now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C126。

#### U2離開w-Store Store 小明於期限點離開須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.leave，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C132。

#### U2同步w-Store Store 小明於期限點同步須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.sync，原房 ID、原席 tokenHash、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：回傳原席 Membership，Room.status=paused。資格由原時間、會員及保存狀態佐證，HTTP 另斷言 canAct。 首讀保存 in_progress、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C138。

#### U2落子a-Store Store 小華於期限點落子須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手，使發起者原為第 2 手玩家。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.play，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、原 gameId、第 2 手第 2 欄與 now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 GAME_PAUSED 所代表的棋局暫停。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C147。

#### U2離開a-Store Store 小華於期限點離開須反映 resignation

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止同一期限操作得到錯誤裁定（resignation 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.leave，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：原席離房成功，小華有效席釋出。 首讀保存 resignation、勝方 小明，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；未離席小明 lastSeenAt=t0。
- **預期 Red**：小華離房後仍保存 in_progress，或保存 timeout。
- **需求依據**：FR-010、FR-016、FR-008
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C153。

#### U2同步a-Store Store 小華於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小華呼叫 OnlineRoomStore.sync，原房 ID、原席 tokenHash、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：回傳原席 Membership，Room.status=finished。資格由原時間、會員及保存狀態佐證，HTTP 另斷言 canAct。小華 lastSeenAt 更新至 now。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C159。

#### U2落子v-Store Store 小明於期限點落子須反映 void

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.play，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、原 gameId、第 2 手第 2 欄與 now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C168。

#### U2離開v-Store Store 小明於期限點離開須反映 void

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.leave，原房 ID、原席 tokenHash、新操作 UUID、同輸入摘要、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：拒絕，公開語意為 RECONNECT_EXPIRED 所代表的期限已滿。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C173。

#### U2同步v-Store Store 小明於期限點同步須反映 void

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（Store）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。資料庫已就緒，無 HTTP、排程或其他寫入。
- **輸入**：小明呼叫 OnlineRoomStore.sync，原房 ID、原席 tokenHash、Clock now。
- **觀測通道**：命令公開回傳或拒絕；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：回傳原席 Membership，Room.status=finished。資格由原時間、會員及保存狀態佐證，HTTP 另斷言 canAct。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；DBML D2–D3；research.md §3–4。選案 C178。

#### U2r-Store Store 到期重播分開保留原收據與新裁定

- **類型**：TDD Slice
- **介面／seam**：D1、D2、D3／Store play
- **意圖**：防止Store 到期重播分開保留原收據與新裁定。
- **前置條件**：Fixture「一手盤期限前提（直接 Store）」；小明的原 (1,1) 收據已確認，小明最後 t0、小華最後 t0+29 秒，首次觀測設為 t0+30 秒。
- **輸入**：小明用同一 tokenHash、UUID、摘要、原局、手、欄及 now重播 (1,1)。
- **觀測通道**：公開命令收據；首讀 savedGame、moves、members。
- **預期輸出**：重送保留收據的原棋步與原結果；首讀已提交 timeout、小華勝。
- **必須不變**：原局 ID、先手及原棋步；兩席原確認時間維持，且仍僅一手。
- **預期 Red**：收到原收據，但首讀仍 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；DBML D1–D3；research.md §3–4。選案 C186。

#### B08-C66 5 秒邊界決定是否可行棋

- **類型**：TDD Slice
- **介面／seam**：D2、D3／Store play；savedGame、moves、members
- **意圖**：防止5 秒邊界決定是否可行棋。
- **前置條件**：Fixture「Store 一手盤」；小明 t0、小華 t0+4，now=t0+5.000000 秒。只有 MySQL，無 HTTP 或排程。
- **輸入**：當前席小華以原憑證對應 tokenHash、新 UUID、摘要、原局、now送手數 2、欄 2。
- **觀測通道**：Store 回傳或拒絕及 首讀 savedGame、moves、members。
- **預期輸出**：Store 拒絕落子且仍只一手、in_progress。
- **必須不變**：原局、第 1 手、兩席時間、原進行中結果與空勝方。
- **預期 Red**：回傳成功且首讀兩手。
- **需求依據**：FR-009、US2-2
- **來源**：FR-009；OpenAPI playMove；research.md §3–4。選案 C66。

#### B07-C56 在線時合資格離開判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2、D3／首讀
- **意圖**：防止在線時合資格離開判認輸。
- **前置條件**：Fixture「HTTP 一手盤」；兩席 t0 在線。
- **輸入**：小華用原憑證、新 operationId 離房，首讀之後用原樣重送。
- **觀測通道**：兩次 HTTP 回應及各次 首讀 savedGame、moves、members。
- **預期輸出**：首次 200，已保存 resignation、小明勝；小華釋出。重送 200，原 receipt 相等，room=null。
- **必須不變**：原局 ID、先手及原棋步，仍留席的小明時間維持。
- **預期 Red**：仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom。選案 C56。

#### B07-C58 暫離的行棋者仍可在期限內認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2、D3／首讀
- **意圖**：防止暫離的行棋者仍可在期限內認輸。
- **前置條件**：Fixture「HTTP 一手盤」；小華最後 t0、小明 t0+4，now=t0+5。
- **輸入**：小華用原憑證、新 operationId 離房，首讀之後用原樣重送。
- **觀測通道**：兩次 HTTP 回應及各次 首讀 savedGame、moves、members。
- **預期輸出**：首次 200，已保存 resignation、小明勝；小華釋出。重送 200，原 receipt 相等，room=null。
- **必須不變**：原局 ID、先手及原棋步，仍留席的小明時間維持。
- **預期 Red**：拒絕離房或沒有保存認輸。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom。選案 C58。

#### B07-C60 對手暫離時離房仍判認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2、D3／首讀
- **意圖**：防止對手暫離時離房仍判認輸。
- **前置條件**：Fixture「HTTP 一手盤」；小明最後 t0、小華 t0+4，now=t0+5。
- **輸入**：小華用原憑證、新 operationId 離房，首讀之後用原樣重送。
- **觀測通道**：兩次 HTTP 回應及各次 首讀 savedGame、moves、members。
- **預期輸出**：首次 200，已保存 resignation、小明勝；小華釋出。重送 200，原 receipt 相等，room=null。
- **必須不變**：原局 ID、先手及原棋步，仍留席的小明時間維持。
- **預期 Red**：因小明暫離改判其他結果。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom。選案 C60。

#### B07-C62 已終局離房保持原裁定

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2、D3／首讀
- **意圖**：防止已終局離房保持原裁定。
- **前置條件**：Fixture「七手直連四」；七手直連四，小明勝，兩席 t0 在線。
- **輸入**：小華用原憑證、新 operationId 離房，首讀之後用原樣重送。
- **觀測通道**：兩次 HTTP 回應及各次 首讀 savedGame、moves、members。
- **預期輸出**：首次 200，已保存 connect_four、小明勝；小華釋出。重送 200，原 receipt 相等，room=null。
- **必須不變**：原局 ID、先手及原棋步，仍留席的小明時間維持。
- **預期 Red**：終局被改成 resignation。
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-1
- **來源**：FR-008、FR-010、FR-015、FR-016、US2-1；OpenAPI leaveRoom。選案 C62。

#### B08-C64 5 秒邊界決定是否可行棋

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；savedGame、moves、members
- **意圖**：防止5 秒邊界決定是否可行棋。
- **前置條件**：Fixture「HTTP 一手盤」；小明 t0、小華 t0+4，now=t0+5.000000 秒。
- **輸入**：當前席小華以原憑證與新 operationId、原 gameId送手數 2、欄 2。
- **觀測通道**：HTTP 回應及 首讀 savedGame、moves、members。
- **預期輸出**：409 GAME_PAUSED，仍只一手且 in_progress。
- **必須不變**：原局、第 1 手、兩席時間、原進行中結果與空勝方。
- **預期 Red**：200，首讀已有第 2 手。
- **需求依據**：FR-009、US2-2
- **來源**：FR-009、US2-2；OpenAPI playMove。選案 C64。

#### B08-C65 5 秒邊界決定是否可行棋

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；savedGame、moves、members
- **意圖**：防止5 秒邊界決定是否可行棋。
- **前置條件**：Fixture「HTTP 一手盤」；小明 t0、小華 t0+4，now=t0+4.999999 秒。
- **輸入**：當前席小華以原憑證與新 operationId、原 gameId送手數 2、欄 2。
- **觀測通道**：HTTP 回應及 首讀 savedGame、moves、members。
- **預期輸出**：200，第二手為小華在欄 2 底列，下手小明，首讀兩手。
- **必須不變**：原局、第 1 手、兩席時間、原進行中結果與空勝方。
- **預期 Red**：409 GAME_PAUSED。
- **需求依據**：FR-005、FR-009
- **來源**：FR-005、FR-009；OpenAPI playMove；DBML D3。選案 C65。

#### B09-C67 界線前回原席

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止界線前回原席。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明最後 t0、小華 t0+29。
- **輸入**：t0+29.999999 小明首次同步。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：200 playing，原小明 youMemberId、canAct=true，原局第 1 手、輪小華，小明續期至 now。
- **必須不變**：原局 ID、先手及原棋步；未同步座位的小華 lastSeenAt=t0+29 秒。
- **預期 Red**：回 paused 或回不同會員 ID。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004
- **來源**：FR-010、FR-011、FR-015、US2-3；OpenAPI syncRoom。選案 C67。

#### B09-C68 房碼不能接管舊席

- **類型**：TDD Slice
- **介面／seam**：B3、B1／syncRoom、joinRoom
- **意圖**：防止房碼不能接管舊席。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明離線，先於期限；小美有實際房碼與本人 Bearer。
- **輸入**：小美用本人憑證向原房 syncRoom，並以自己暱稱、原 code、新 ID 向 joinRoom 送加入。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：同步 403 ROOM_FORBIDDEN，加入 409 ROOM_UNAVAILABLE；兩者不揭露受保護盤面，無法取得原席。
- **必須不變**：原局 ID、先手及原棋步；原席及原有效會員集合。
- **預期 Red**：小美同步取得小明的會員 ID 與盤面。
- **需求依據**：FR-011、FR-016、US2-3
- **來源**：FR-011、FR-016、US2-3；OpenAPI syncRoom／joinRoom。選案 C68。

#### B09-C69 正好到期只讀原局結果

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止正好到期只讀原局結果。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明最後 t0、小華 t0+29。
- **輸入**：t0+30 小明用原憑證首次同步，首讀後小明再同步，然後小華同步。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：首次與重試回 200、canAct=false、timeout 小華勝，且小明不續期；小華看到同結果。
- **必須不變**：原局 ID、先手及原棋步；到期的小明 lastSeenAt=t0。
- **預期 Red**：小明重試後 lastSeenAt 等於 t0+30。
- **需求依據**：FR-010、FR-015、US2-4
- **來源**：FR-010、FR-015、US2-4；OpenAPI syncRoom。選案 C69。

#### B09-C70 等待後由未到期原席返回取勝

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止等待後由未到期原席返回取勝。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明最後 t0、小華 t0+10。
- **輸入**：t0+30 小明首次同步，再於 t0+39 由小華首次返回同步。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：先 200 paused、小明不可操作且保存 in_progress，後 200 finished、保存 timeout、小華勝，小華續期至 t0+39。
- **必須不變**：原局 ID、先手及原棋步；到期的小明 lastSeenAt=t0。
- **預期 Red**：首次同步已逕判小華勝。
- **需求依據**：FR-010、US2-4
- **來源**：FR-010、US2-4；OpenAPI syncRoom。選案 C70。

#### B09-C71 等待後雙席到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止等待後雙席到期作廢。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明最後 t0、小華 t0+10。
- **輸入**：t0+30 小明同步，小華保持沉默至 t0+40 才同步，首讀後重複。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：先 paused、in_progress，後 finished、void、無勝方且 canAct=false，重複一致。
- **必須不變**：原局 ID、先手及原棋步；到期的小明 lastSeenAt=t0。
- **預期 Red**：t0+40 首讀為 timeout 且有勝方。
- **需求依據**：FR-010、FR-016、US2-4
- **來源**：FR-010、FR-016、US2-4；OpenAPI syncRoom。選案 C71。

#### B09-C72 仍可返回者首次同步即可觸發逾時結果

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止仍可返回者首次同步即可觸發逾時結果。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明最後 t0、小華 t0+10。
- **輸入**：只讓小華於 t0+30 發起到達此門檻後的首次同步。
- **觀測通道**：每次 HTTP 回應及 首讀 savedGame、moves、members，每步下一個寫入前觀測。
- **預期輸出**：200 finished，timeout、小華勝，小華續期至 t0+30，首讀同結果。
- **必須不變**：原局 ID、先手及原棋步；到期的小明 lastSeenAt=t0。
- **預期 Red**：小華回來後仍 paused 且保存 in_progress。
- **需求依據**：FR-010、US2-4
- **來源**：FR-010、US2-4；OpenAPI syncRoom。選案 C72。

#### B10-C73 重啟保留原席與原截止點

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止重啟保留原席與原截止點。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」兩個獨立房，小明 t0、小華 t0+29。每房重啟 HTTP 並保留同庫與 Clock。
- **輸入**：分別以原小明 Bearer 在 t0+29.999999 與 t0+30.000000 同步。
- **觀測通道**：首個 HTTP 回應及 首讀 savedGame、moves、members。
- **預期輸出**：期限前 200、原 youMemberId、playing、canAct=true，仍輪到小華；期限點 200、canAct=false、timeout 小華勝。
- **必須不變**：房、席、局、原一手；到期分支小明時間仍 t0。
- **預期 Red**：期限點重啟後仍能續期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004
- **來源**：FR-010、FR-011、FR-015、US2-3、SC-004；OpenAPI syncRoom；research.md §3–4。選案 C73。

#### B10-C74 重啟保留已確認勝方與棋步

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2／首讀
- **意圖**：防止重啟保留已確認勝方與棋步。
- **前置條件**：Fixture「七手直連四」的 HTTP 房，兩席 t0；同庫、同時鐘重啟 HTTP。
- **輸入**：小華以原憑證同步。
- **觀測通道**：HTTP 快照及 首讀 savedGame、moves、members。
- **預期輸出**：200、原房原席、finished、moveCount=7、connect_four、小明勝，保存資料相同。
- **必須不變**：原局 ID、先手及原棋步、原結果與原勝方。
- **預期 Red**：服務重啟後回傳空盤或沒有原勝方。
- **需求依據**：FR-011、FR-015
- **來源**：FR-011、FR-015；OpenAPI syncRoom。選案 C74。

#### U2落子x-HTTP HTTP 小明於期限點落子須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／playMove
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 playMove，原房 ID、原席 Bearer，body 含新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove。選案 C89。

#### U2離開x-HTTP HTTP 小明於期限點離開須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leaveRoom
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 leaveRoom，原房 ID、原席 Bearer，body 含新 operationId。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom。選案 C94。

#### U2同步x-HTTP HTTP 小明於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／syncRoom
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 syncRoom，原房 ID、原席 Bearer，無 body。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 原席快照，status=finished。canAct=false。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom。選案 C99。

#### U2落子o-HTTP HTTP 小華於期限點落子須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／playMove
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手，使發起者原為第 2 手玩家。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 playMove，原房 ID、原席 Bearer，body 含新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：409 GAME_FINISHED，拒絕，無該操作成功收據。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+29 秒且座位相同。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove。選案 C107。

#### U2離開o-HTTP HTTP 小華於期限點離開須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leaveRoom
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 leaveRoom，原房 ID、原席 Bearer，body 含新 operationId。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 成功離房，小華有效席釋出。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；未離席小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom。選案 C112。

#### U2同步o-HTTP HTTP 小華於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／syncRoom
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+29 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 syncRoom，原房 ID、原席 Bearer，無 body。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 原席快照，status=finished。canAct=true。小華 lastSeenAt 更新至 now。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom。選案 C117。

#### U2落子w-HTTP HTTP 小明於期限點落子須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／playMove
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 playMove，原房 ID、原席 Bearer，body 含新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove。選案 C125。

#### U2離開w-HTTP HTTP 小明於期限點離開須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leaveRoom
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 leaveRoom，原房 ID、原席 Bearer，body 含新 operationId。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom。選案 C131。

#### U2同步w-HTTP HTTP 小明於期限點同步須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／syncRoom
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 syncRoom，原房 ID、原席 Bearer，無 body。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 原席快照，status=paused。canAct=false。 首讀保存 in_progress、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom。選案 C137。

#### U2落子a-HTTP HTTP 小華於期限點落子須反映 in_progress

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／playMove
- **意圖**：防止同一期限操作得到錯誤裁定（in_progress 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手，使發起者原為第 2 手玩家。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 playMove，原房 ID、原席 Bearer，body 含新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：409 GAME_PAUSED，拒絕，無該操作成功收據。 首讀保存 in_progress、勝方 null，且仍恰好一手。 狀態應繼續等待，公開首讀只證明未終局，不能斷言已提交 paused。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+10 秒且座位相同。
- **預期 Red**：首讀已為 timeout、出現勝方。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove。選案 C146。

#### U2離開a-HTTP HTTP 小華於期限點離開須反映 resignation

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leaveRoom
- **意圖**：防止同一期限操作得到錯誤裁定（resignation 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 leaveRoom，原房 ID、原席 Bearer，body 含新 operationId。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 成功離房，小華有效席釋出。 首讀保存 resignation、勝方 小明，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；未離席小明 lastSeenAt=t0。
- **預期 Red**：小華離房後仍保存 in_progress，或保存 timeout。
- **需求依據**：FR-010、FR-016、FR-008
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom。選案 C152。

#### U2同步a-HTTP HTTP 小華於期限點同步須反映 timeout

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／syncRoom
- **意圖**：防止同一期限操作得到錯誤裁定（timeout 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+10 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小華呼叫 syncRoom，原房 ID、原席 Bearer，無 body。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 原席快照，status=finished。canAct=true。小華 lastSeenAt 更新至 now。 首讀保存 timeout、勝方 小華，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；小明 lastSeenAt=t0。
- **預期 Red**：回應到達後首讀仍為 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom。選案 C158。

#### U2落子v-HTTP HTTP 小明於期限點落子須反映 void

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／playMove
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小華先手，使發起者原為第 2 手玩家。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 playMove，原房 ID、原席 Bearer，body 含新 operationId、原 gameId、turnNumber=2、columnNumber=2。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI playMove。選案 C167。

#### U2離開v-HTTP HTTP 小明於期限點離開須反映 void

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／leaveRoom
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 leaveRoom，原房 ID、原席 Bearer，body 含新 operationId。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：403 RECONNECT_EXPIRED，拒絕，無該操作成功收據。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI leaveRoom。選案 C172。

#### U2同步v-HTTP HTTP 小明於期限點同步須反映 void

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／syncRoom
- **意圖**：防止同一期限操作得到錯誤裁定（void 情境）。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明 lastSeenAt=t0，小華=t0+0 秒，now=t0+30.000000 秒。第 1 手固定欄 1，由小明先手。只發指定請求並保留排程可能先執行的限制。
- **輸入**：小明呼叫 syncRoom，原房 ID、原席 Bearer，無 body。
- **觀測通道**：HTTP 狀態碼、錯誤欄或回傳快照；首讀 savedGame、moves、members，任何後續同步前。
- **預期輸出**：200 原席快照，status=finished。canAct=false。 首讀保存 void、勝方 null，且仍恰好一手。
- **必須不變**：原局 ID、先手及原棋步；兩席 lastSeenAt 仍為 t0、t0+0 秒且座位相同。
- **預期 Red**：首讀存有勝方或未裁定。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI syncRoom。選案 C177。

#### U2r-HTTP HTTP 到期重播分開保留原收據與新裁定

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2、D3／首讀
- **意圖**：防止HTTP 到期重播分開保留原收據與新裁定。
- **前置條件**：Fixture「一手盤期限前提（HTTP）」；小明的原 (1,1) 收據已確認，小明最後 t0、小華最後 t0+29 秒，首次觀測設為 t0+30 秒。
- **輸入**：小明用同一 Bearer 及原操作 body重播 (1,1)。
- **觀測通道**：200 原收據與現在的 room；首讀 savedGame、moves、members。
- **預期輸出**：重送保留收據的原棋步與原結果；首讀已提交 timeout、小華勝。 HTTP 狀態與第一次相同，若帶 room 則為目前終局。
- **必須不變**：原局 ID、先手及原棋步；兩席原確認時間維持，且仍僅一手。
- **預期 Red**：收到原收據，但首讀仍 in_progress。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 playMove。選案 C185。

#### U2n-C188 期限內暫離玩家落子不構成返回

- **類型**：TDD Slice
- **介面／seam**：B2／playMove；D2、D3／首讀
- **意圖**：防止期限內暫離玩家落子不構成返回。
- **前置條件**：Fixture「HTTP 一手盤」；時間安排依輸入。
- **輸入**：小華 lastSeenAt=t0、小明最後 t0+29；now=t0+29.999999，小華發 (2,2)。
- **觀測通道**：HTTP 回應及 首讀 savedGame、moves、members，先取證再發後續同步。
- **預期輸出**：409 GAME_PAUSED，仍 in_progress，未新增棋步。
- **必須不變**：原局 ID、先手及原棋步；兩席時間均維持。
- **預期 Red**：落子後小華時間等於 now。
- **需求依據**：FR-009、FR-010
- **來源**：FR-009、FR-010；OpenAPI playMove；DBML D3。選案 C188。

#### U2n-C189 到期前一微秒主動離開仍可認輸

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2、D3／首讀
- **意圖**：防止到期前一微秒主動離開仍可認輸。
- **前置條件**：Fixture「HTTP 一手盤」；時間安排依輸入。
- **輸入**：小華 lastSeenAt=t0、小明最後 t0+29；now=t0+29.999999，小華以新 ID 離房。
- **觀測通道**：HTTP 回應及 首讀 savedGame、moves、members，先取證再發後續同步。
- **預期輸出**：200，resignation、小明勝，小華釋位。
- **必須不變**：原局 ID、先手及原棋步；小明時間維持 t0+29。
- **預期 Red**：403 RECONNECT_EXPIRED。
- **需求依據**：FR-008、FR-010
- **來源**：FR-008、FR-010；OpenAPI leaveRoom；DBML D3。選案 C189。

#### U2n-C190 雙席到期後返回只讀既有裁定

- **類型**：TDD Slice
- **介面／seam**：B3／syncRoom；D2、D3／首讀
- **意圖**：防止雙席到期後返回只讀既有裁定。
- **前置條件**：Fixture「HTTP 一手盤」；時間安排依輸入。
- **輸入**：獨立房先依 B09 保存 timeout 小華勝或 void；時間推進至兩席各滿 30 秒，兩者依序用各自原憑證同步。
- **觀測通道**：HTTP 回應及 首讀 savedGame、moves、members，先取證再發後續同步。
- **預期輸出**：兩次 200、canAct=false，結果及勝方如原保存值。
- **必須不變**：原局 ID、先手及原棋步；原裁定、兩席 lastSeenAt、勝方與盤面。
- **預期 Red**：同步後 timeout 被改為 void。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI syncRoom。選案 C190。

#### R02-C194 落子與對手離房只確定一個終局

- **類型**：TDD Slice
- **介面／seam**：B2、B3／playMove、leaveRoom；D2／savedGame
- **意圖**：防止落子與對手離房只確定一個終局。
- **前置條件**：Fixture「雙席 HTTP 空盤」，兩席 t0 在線，小明先手，先落欄 1、2、1、2、1、2，輪小明。
- **輸入**：三個獨立同前提房。第一房重疊小明 (7,1) 與小華新 ID 離房。第二房確認第 7 手及首讀後才離房。第三房先確認離房及首讀，再送第 7 手。
- **觀測通道**：兩個 HTTP 回應、各命令完成後可達的 savedGame、moves。
- **預期輸出**：重疊終局為 connect_four／7 手或 resignation／6 手；小明皆勝，且只保存一種終局。順序房分別固定為 connect_four／7 手、resignation／6 手。
- **必須不變**：最初 6 手及先手；一經可見的終局保持。
- **預期 Red**：先確認第 7 手連四，離房又寫成認輸。
- **需求依據**：FR-006、FR-008、FR-016
- **來源**：FR-006、FR-008、FR-016；OpenAPI playMove／leaveRoom；DBML D1–D2。選案 C194。

#### R02-C195 同時離房不得翻轉第一個裁定

- **類型**：TDD Slice
- **介面／seam**：B3／leaveRoom；D2／savedGame
- **意圖**：防止同時離房不得翻轉第一個裁定。
- **前置條件**：Fixture「HTTP 一手盤」，兩席 t0 在線。
- **輸入**：兩人以各自憑證及不同 ID 重疊離房。
- **觀測通道**：兩個 HTTP 回應及 savedGame、moves；比對可見的已確認結果。
- **預期輸出**：唯一保存 resignation、勝方為首先生效的認輸者的對手。若回應無法獨立證明首個生效者，只判定雙方可接受結果集合與可見裁定一致性。
- **必須不變**：已存在的一手、先手及已確認後可見的原裁定。
- **預期 Red**：兩個成功回應各報不同勝方，或已觀察的裁定翻轉。
- **需求依據**：FR-008、FR-016
- **來源**：FR-008、FR-016；OpenAPI leaveRoom；DBML D2。選案 C195。

#### J02 雙頁暫停、續局與到期

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／O2、O3
- **意圖**：防止斷線後雙頁未依期限保留原局並顯示應有狀態。
- **前置條件**：Fixture「雙頁一手盤」，小明先手；三個獨立同前提房，t0 為各房最後在線起點。
- **輸入**：
  1. 停止小明連線，維持小華可同步，推進至小明最後在線 +5 秒。
  2. 第一房小明於 t0+29.999999 秒恢復連線並重整原分頁，小華保持在線。
  3. 第二房不讓小明返回，至 t0+30 秒小華仍在線。
  4. 第三房兩席最後一次在線均 t0，兩席在 30 秒前保持隔離，無新增同步。t0+30 秒後讓原分頁讀結果。
- **觀測通道**：兩頁房間、原席、棋盤、當前方、等待與結果文字及各欄可用性。
- **預期輸出**：
  1. 小華出現「等待重連」、保留欄 1 的一顆棋並鎖盤。
  2. 原小明頁回原房、原席、原局；保留 1 手、輪到小華，只開放小華的合法欄。
  3. 小華看到自己獲勝與對手重連已逾時，保留 1 手並鎖盤。
  4. 可觀測的首次原席讀取是「對局作廢。雙方重連均已逾時」，保留 1 手並鎖盤。
- **必須不變**：各分支原盤、手數及先手；返回前等待階段不額外落子。
- **預期 Red**：回原頁取得不同席，或逾期仍可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4、SC-004
- **來源**：FR-009、FR-010、FR-011、FR-015、US2 Independent Test；UI O3、§4。選案 C75。

#### F04 確認離房後對手看到認輸

- **類型**：TDD Slice
- **介面／seam**：F3／O3 確認離房
- **意圖**：防止確認離房後對手看到認輸。
- **前置條件**：Fixture「雙頁一手盤」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華的結果文字、棋盤及欄按鈕。
- **預期輸出**：小華看到「小華獲勝。小明已認輸」，所有欄停用。
- **必須不變**：已確認的第 1 手與原小華席。
- **預期 Red**：小華仍停在原回合並能落子。
- **需求依據**：FR-008、US2-1
- **來源**：FR-008、US2-1；UI O3、§4。選案 C76。

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 J03 驗證。
- **案例數**：19 個 TDD Slice、1 個 Acceptance Journey。

#### D07 訊息提交後重啟仍可依序讀回

- **類型**：TDD Slice
- **介面／seam**：D4、B4／sendMessage、listMessages
- **意圖**：防止訊息提交後重啟仍可依序讀回。
- **前置條件**：Fixture「HTTP 一手盤」；兩席 t0 在線，同一 MySQL 容器。
- **輸入**：小明以新 ID 送 messageText=先來，小華以新 ID 送 messageText=換你，小明原樣重送第一則。用同庫與原時鐘重啟服務，以原席GET。
- **觀測通道**：每次 HTTP 回應與重啟前後的兩席 GET。
- **預期輸出**：兩則成功收據，原則重播同收據、不新增。重啟前後兩席皆依序讀 1 小明「先來」、2 小華「換你」，senderMemberId 對應原席。
- **必須不變**：已確認的第一則在重送後原值不變，已確認序列在重啟前後相等。
- **預期 Red**：重啟後序號 2 消失，或原操作重送新增第三則。
- **需求依據**：FR-012、FR-015、FR-016、SC-004
- **來源**：FR-012、FR-015、FR-016、SC-004；OpenAPI sendMessage／listMessages；DBML D4。選案 C77。

#### B20-C78 房內雙席讀回一致的原樣訊息

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止房內雙席讀回一致的原樣訊息。
- **前置條件**：Fixture「HTTP 一手盤」，雙席 t0 在線。
- **輸入**：小明以新 ID 送 messageText=`<b>將軍</b>`，小華以新 ID 送 messageText=換你；用兩席原身分 GET。
- **觀測通道**：兩個 POST、兩份 GET 及 首讀原席 GET messages、savedGame、moves、members。
- **預期輸出**：兩個 POST 200，各房內 GET 200。恰好兩則，依序為小明 `<b>將軍</b>`、小華「換你」，暱稱、ID、內容及 sequenceNumber 兩席相同。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合、保存結果及兩席在線時間。
- **預期 Red**：GET 的第一則只回「將軍」，或兩席順序不同。
- **需求依據**：FR-012、FR-014、US3-1、US3-3
- **來源**：FR-012、FR-014、US3-1、US3-3；OpenAPI sendMessage／listMessages。選案 C78。

#### B20-C79 房外憑證不能讀寫

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止房外憑證不能讀寫。
- **前置條件**：Fixture「一手盤與首則訊息」；小美只有房碼和自己憑證。
- **輸入**：小美分別 GET 該房、以新 ID 送 messageText=你好。
- **觀測通道**：兩個外房 HTTP 回應及 原席 listMessages 讀取的序列。
- **預期輸出**：均 403 ROOM_FORBIDDEN，無目標房與訊息內容。
- **必須不變**：原席 listMessages 讀取的序列恰好原序號 1、原暱稱、原文。
- **預期 Red**：外房 GET 回 200 並含原訊息，或 POST 新增一筆。
- **需求依據**：FR-013、FR-016、US3-2、SC-005
- **來源**：FR-013、FR-016、US3-2、SC-005；OpenAPI sendMessage／listMessages。選案 C79。

#### B20-C85 訊息重送共用原序號

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止訊息重送共用原序號。
- **前置條件**：Fixture「HTTP 一手盤」；無舊訊息，兩席 t0 在線。
- **輸入**：重疊小明送「先來」、小華送「換你」，並加小明同 ID、同文字副本。首讀之後，小明以新 ID 再送「先來」。
- **觀測通道**：四次 HTTP 回應及兩階段的雙席 GET。
- **預期輸出**：起初恰好兩個不同序號 1、2，順序兩席一致。同一 ID 的小明兩次回相同收據。後續第三則是序號 3、暱稱小明、原文「先來」。
- **必須不變**：第三次新操作前的已確認兩筆訊息與其順序。
- **預期 Red**：同操作 ID 收到不同序號，或新 ID 同文被當作重送。
- **需求依據**：FR-012、FR-016
- **來源**：FR-012、FR-016；OpenAPI sendMessage／listMessages；DBML D4。選案 C85。

#### B20-C86 等候與已終局原席仍可聊天

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2／savedGame
- **意圖**：防止等候與已終局原席仍可聊天。
- **前置條件**：Fixture「小明小華 HTTP 等候房」與「七手直連四」各一，兩席在線。
- **輸入**：原小明各以新 ID 送 messageText=你好，原小華分別 GET。
- **觀測通道**：兩房的 HTTP 回應、GET、savedGame。
- **預期輸出**：兩房均 POST、GET 200，各房一筆小明「你好」。
- **必須不變**：等候房仍無棋局；已終局房原 connect_four、小明勝、7 手都保留。
- **預期 Red**：終局後 POST 回拒絕，或保存勝方被清空。
- **需求依據**：FR-012、FR-015
- **來源**：FR-012、FR-015；spec Assumptions；OpenAPI sendMessage／listMessages。選案 C86。

#### B21a 純空白拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止純空白拒絕。
- **前置條件**：Fixture「一手盤與首則訊息」，兩席 t0 在線，每分支獨立重建。
- **輸入**：小華原憑證、新 operationId，messageText 長度與內容為 兩個 U+0020 空格。
- **觀測通道**：POST HTTP code 及錯誤或收據，原席 GET。
- **預期輸出**：400 MESSAGE_BLANK，仍只見序號 1。
- **必須不變**：原第 1 則內容、序號、暱稱、發訊者欄位。
- **預期 Red**：200 且讀回新增一筆空白。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage。選案 C80。

#### B21b-C81 一個碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止一個碼位可送出。
- **前置條件**：Fixture「一手盤與首則訊息」，兩席 t0 在線，每分支獨立重建。
- **輸入**：小華原憑證、新 operationId，messageText 長度與內容為 1 個「好」。
- **觀測通道**：POST HTTP code 及錯誤或收據，原席 GET。
- **預期輸出**：200，列表恰好兩筆，新增序號 2，暱稱小華、原字串逐碼位相等。
- **必須不變**：原第 1 則內容、序號、暱稱、發訊者欄位。
- **預期 Red**：400 驗證拒絕。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage。選案 C81。

#### B21b-C82 99 個 Unicode 碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止99 個 Unicode 碼位可送出。
- **前置條件**：Fixture「一手盤與首則訊息」，兩席 t0 在線，每分支獨立重建。
- **輸入**：小華原憑證、新 operationId，messageText 長度與內容為 連續 99 個 😀。
- **觀測通道**：POST HTTP code 及錯誤或收據，原席 GET。
- **預期輸出**：200，列表恰好兩筆，新增序號 2，暱稱小華、原字串逐碼位相等。
- **必須不變**：原第 1 則內容、序號、暱稱、發訊者欄位。
- **預期 Red**：依 UTF-16 單元長度拒絕。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage。選案 C82。

#### B21b-C83 100 個 Unicode 碼位可送出

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止100 個 Unicode 碼位可送出。
- **前置條件**：Fixture「一手盤與首則訊息」，兩席 t0 在線，每分支獨立重建。
- **輸入**：小華原憑證、新 operationId，messageText 長度與內容為 連續 100 個 😀。
- **觀測通道**：POST HTTP code 及錯誤或收據，原席 GET。
- **預期輸出**：200，列表恰好兩筆，新增序號 2，暱稱小華、原字串逐碼位相等。
- **必須不變**：原第 1 則內容、序號、暱稱、發訊者欄位。
- **預期 Red**：400 MESSAGE_TOO_LONG。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage。選案 C83。

#### B21c 101 個碼位拒絕

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages
- **意圖**：防止101 個碼位拒絕。
- **前置條件**：Fixture「一手盤與首則訊息」，兩席 t0 在線，每分支獨立重建。
- **輸入**：小華原憑證、新 operationId，messageText 長度與內容為 連續 101 個「好」。
- **觀測通道**：POST HTTP code 及錯誤或收據，原席 GET。
- **預期輸出**：400 MESSAGE_TOO_LONG，仍只見序號 1。
- **必須不變**：原第 1 則內容、序號、暱稱、發訊者欄位。
- **預期 Red**：200 且原序列多第 2 筆。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；spec Assumptions；OpenAPI sendMessage。選案 C84。

#### U3訊息x 小明在期限點發訊息的拒絕與保存結果

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限判斷錯誤導致到期原席的聊天效果不符。
- **前置條件**：Fixture「一手盤與首則訊息」；小明最後 t0、小華 t0+29 秒，now=t0+30.000000 秒。保持原盤與原時點。
- **輸入**：小明以原 Bearer、新 operationId 送 messageText=換你。
- **觀測通道**：HTTP 回應、首讀原席 GET messages、savedGame、moves、members；先於後續同步。讀訊息用原有會籍的小華。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 恰好原序號 1。 首讀保存 timeout、勝方 小華。 HTTP 合併觀測以不誤認寫入者為限。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合；兩席 lastSeenAt=t0、t0+29 秒；首則訊息完整維持。
- **預期 Red**：到期小明仍新增序號 2，或首讀保存結果與 timeout 不符。
- **需求依據**：FR-010、FR-012、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage。選案 C104。

#### U3訊息o 小華在期限點發訊息的接受與保存結果

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限判斷錯誤導致有效原席的聊天效果不符。
- **前置條件**：Fixture「一手盤與首則訊息」；小明最後 t0、小華 t0+29 秒，now=t0+30.000000 秒。保持原盤與原時點。
- **輸入**：小華以原 Bearer、新 operationId 送 messageText=換你。
- **觀測通道**：HTTP 回應、首讀原席 GET messages、savedGame、moves、members；先於後續同步。讀訊息用原有會籍的小華。
- **預期輸出**：200；既有序號 1 後恰增一則，序號 2、暱稱小華及原文「換你」。 首讀保存 timeout、勝方 小華。 HTTP 合併觀測以不誤認寫入者為限。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合；兩席 lastSeenAt=t0、t0+29 秒；首則訊息完整維持。
- **預期 Red**：小華發訊息使小華時間被續期，或首讀保存結果與 timeout 不符。
- **需求依據**：FR-010、FR-012、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage。選案 C122。

#### U3訊息w 小明在期限點發訊息的拒絕與保存結果

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限判斷錯誤導致到期原席的聊天效果不符。
- **前置條件**：Fixture「一手盤與首則訊息」；小明最後 t0、小華 t0+10 秒，now=t0+30.000000 秒。保持原盤與原時點。
- **輸入**：小明以原 Bearer、新 operationId 送 messageText=換你。
- **觀測通道**：HTTP 回應、首讀原席 GET messages、savedGame、moves、members；先於後續同步。讀訊息用原有會籍的小華。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 恰好原序號 1。 首讀保存 in_progress、勝方 null。仍應等待，首讀只能斷言未終局。 HTTP 合併觀測以不誤認寫入者為限。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合；兩席 lastSeenAt=t0、t0+10 秒；首則訊息完整維持。
- **預期 Red**：到期小明仍新增序號 2，或首讀保存結果與 in_progress 不符。
- **需求依據**：FR-010、FR-012、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage。選案 C142。

#### U3訊息a 小華在期限點發訊息的接受與保存結果

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限判斷錯誤導致有效原席的聊天效果不符。
- **前置條件**：Fixture「一手盤與首則訊息」；小明最後 t0、小華 t0+10 秒，now=t0+30.000000 秒。保持原盤與原時點。
- **輸入**：小華以原 Bearer、新 operationId 送 messageText=換你。
- **觀測通道**：HTTP 回應、首讀原席 GET messages、savedGame、moves、members；先於後續同步。讀訊息用原有會籍的小華。
- **預期輸出**：200；既有序號 1 後恰增一則，序號 2、暱稱小華及原文「換你」。 首讀保存 in_progress、勝方 null。仍應等待，首讀只能斷言未終局。 HTTP 合併觀測以不誤認寫入者為限。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合；兩席 lastSeenAt=t0、t0+10 秒；首則訊息完整維持。
- **預期 Red**：小華發訊息使小華時間被續期，或首讀保存結果與 in_progress 不符。
- **需求依據**：FR-010、FR-012、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage。選案 C163。

#### U3訊息v 小明在期限點發訊息的拒絕與保存結果

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限判斷錯誤導致到期原席的聊天效果不符。
- **前置條件**：Fixture「一手盤與首則訊息」；小明最後 t0、小華 t0+0 秒，now=t0+30.000000 秒。保持原盤與原時點。
- **輸入**：小明以原 Bearer、新 operationId 送 messageText=換你。
- **觀測通道**：HTTP 回應、首讀原席 GET messages、savedGame、moves、members；先於後續同步。讀訊息用原有會籍的小華。
- **預期輸出**：403 RECONNECT_EXPIRED，GET 恰好原序號 1。 首讀保存 void、勝方 null。 HTTP 合併觀測以不誤認寫入者為限。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合；兩席 lastSeenAt=t0、t0+0 秒；首則訊息完整維持。
- **預期 Red**：到期小明仍新增序號 2，或首讀保存結果與 void 不符。
- **需求依據**：FR-010、FR-012、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 11 行；OpenAPI sendMessage。選案 C182。

#### U3r 到期聊天重播保留歷史收據

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止到期聊天重播保留歷史收據。
- **前置條件**：Fixture「一手盤與首則訊息」；保留小明送「先來」的成功 receipt、operationId。小明 t0、小華 t0+29，now=t0+30 秒。
- **輸入**：小明以同 Bearer、ID 與 messageText=先來重播。
- **觀測通道**：HTTP 回應及 首讀原席 GET messages、savedGame、moves、members。
- **預期輸出**：回原 200 與原訊息收據，清單仍一則。保存 timeout、小華勝；若帶快照，以當前裁定為準。HTTP 與首讀可判定外顯結果，命令裁定歸因依風險。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合、原一則訊息與兩席最後在線 t0、t0+29。
- **預期 Red**：回原收據，首讀仍 in_progress，或清單出現第二個「先來」。
- **需求依據**：FR-010、FR-016
- **來源**：FR-010、FR-016；OpenAPI 總則第 7–11 行及 sendMessage。選案 C187。

#### U3n-C191 期限前仍具會籍可聊天且不續期

- **類型**：TDD Slice
- **介面／seam**：B4／sendMessage、listMessages；D2、D3／首讀
- **意圖**：防止期限前仍具會籍可聊天且不續期。
- **前置條件**：Fixture「一手盤與首則訊息」；小華最後 t0、小明 t0+29、now=t0+29.999999 秒，輪小華。
- **輸入**：小華原憑證、新 ID，送 messageText=換你。
- **觀測通道**：HTTP 回應及 首讀原席 GET messages、savedGame、moves、members。
- **預期輸出**：200、序號 2、暱稱小華、原樣「換你」，清單依序兩則。
- **必須不變**：原棋局 ID、先手、已確認棋步與可重建回合、原進行中結果、兩席原在線時間 t0+29 與 t0。
- **預期 Red**：訊息成功，但小華時間變成 t0+29.999999。
- **需求依據**：FR-010、FR-012
- **來源**：FR-010、FR-012；OpenAPI sendMessage；DBML D3–D4。選案 C191。

#### U3n-C192 唯讀訊息不續期及裁定

- **類型**：TDD Slice
- **介面／seam**：B4／listMessages；D2、D3／首讀
- **意圖**：防止唯讀訊息不續期及裁定。
- **前置條件**：Fixture「一手盤與首則訊息」；小明 t0、小華 t0+29，推至 t0+30，送 GET 前以 savedGame 與 members 記下結果與時間。保留 HTTP 排程干擾限制。
- **輸入**：只用仍具會籍的原小華讀 listMessages。
- **觀測通道**：GET 回應及 首讀原席 GET messages、savedGame、moves、members 中的 Store 首讀。
- **預期輸出**：200，恰好原序號 1、小明、先來。
- **必須不變**：兩席最後在線、已存在棋步及操作前保存的結果。保存結果的差異需先排除排程提交才能歸因給 GET。
- **預期 Red**：GET 後小華 lastSeenAt 由 t0+29 變成 t0+30，或可歸因 GET 的裁定寫入。
- **需求依據**：FR-010、FR-012
- **來源**：FR-010、FR-012；OpenAPI listMessages；DBML D3–D4。選案 C192。

#### J03 雙頁聊天並重整，房外頁無訊息

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／O4 聊天、原頁重整
- **意圖**：防止房內聊天及重整流程破壞原序列或房間隔離。
- **前置條件**：Fixture「雙頁一手盤」，小美用第三個獨立前景瀏覽器情境，只有實際房碼。
- **輸入**：
  1. 小明輸入 `<b>將軍</b>` 並傳送。
  2. 小華輸入「換你」並傳送。
  3. 小華重整原頁。
  4. 小美在獨立頁輸入原房碼，以自己的身分嘗試該房聊天的讀取及送出「你好」。
- **觀測通道**：房內兩頁的聊天清單、文字節點、暱稱、棋盤、座位及回合；第三頁的限制與可見訊息數。
- **預期輸出**：
  1. 兩頁均恰好顯示小明的一則原樣文字 `<b>將軍</b>`；內容為文字，無代表輸入標記的子元素。
  2. 兩頁同序先小明原文，再小華「換你」。
  3. 小華回原席及同一房局，兩則及順序一致，棋盤仍 1 手且輪小華。
  4. 小美看到「僅房內玩家可讀取或傳送訊息」，可見該房訊息共 0 則。
- **必須不變**：兩位房內玩家的原席、棋盤及輪次；重整前已確認的順序、暱稱、原文。
- **預期 Red**：原頁重整後順序反轉，或第三頁出現任何一則原房訊息。
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、US3-1、US3-2、US3-3、SC-004、SC-005
- **來源**：FR-011、FR-012、FR-013、FR-014、FR-015、US3 Independent Test、SC-004、SC-005；UI O4、§5。選案 C87。

#### F05 無效草稿保留並顯示對應提示

- **類型**：TDD Slice
- **介面／seam**：F4／O4 聊天輸入與傳送
- **意圖**：防止無效草稿保留並顯示對應提示。
- **前置條件**：Fixture「雙頁首則訊息」，兩個獨立房。
- **輸入**：小華分別輸入兩個 U+0020 空格、101 個「好」並傳送。
- **觀測通道**：聊天輸入值、提示與兩席訊息清單。
- **預期輸出**：依序顯示「請輸入訊息」、「訊息最多 100 字」。
- **必須不變**：原草稿分別仍是兩個空格及 101 個「好」；兩席既有清單及原順序維持。
- **預期 Red**：空白提示顯示後草稿被清空，或 101 字成為新訊息。
- **需求依據**：FR-013、US3-2
- **來源**：FR-013、US3-2；UI §5。選案 C88。

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | --- | --- | --- | --- |
| NFR-001 | 本機雙前景頁面，落子確認後對手在 2 秒內看到該手和新回合 | Acceptance Journey 直接斷言 | J01 第 4 步 | 起點採第 1 手伺服器確認，終點須棋子及回合同時可見。條件為 ≤2000 ms，來源無統計門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| --- | --- | --- |
| FR-001 線上准入 | US1 | D01-C01、B01-C05、J01 |
| FR-002 兩席限制與無效房碼 | US1 | D01-C02、B01-C06、B01-C07、B01-C09、F03 |
| FR-003 獨立準備與單一開局 | US1 | D02、B02-C12、B02-C13、J01 |
| FR-004 同步、輪次與晚到回應 | US1 | B04-C18、J01、F01-C42、F01-C43 |
| FR-005 合法行棋與非法拒絕 | US1、US2 | D04、B04-C18、B04-C27、B05a、B05b-C20、B05b-C21、B05c、B05d、B05e、B05f、B05g、F01-C43、B08-C65 |
| FR-006 連四、和局與單一終局 | US1、US2 | B06-C28、B06-C30、B06-C32、B06-C34、B06-C36、B06-C38、J01、R02-C194 |
| FR-007 等候房離開與關房 | US1 | D03、B03、F03 |
| FR-008 主動離開認輸 | US2 | U2離開a-Store、B07-C56、B07-C58、B07-C60、B07-C62、U2離開a-HTTP、U2n-C189、R02-C194、R02-C195、F04 |
| FR-009 5 秒暫停 | US2 | D05-C47、D06-C49、B08-C66、B08-C64、B08-C65、U2n-C188、J02 |
| FR-010 30 秒、僅同步可續期 | US2、US3 | D05-C47、D05-C48、D06-C49、D06-C50、D06-C51、D06-C52、D06-C53、U2落子x-Store、U2離開x-Store、U2同步x-Store、U2落子o-Store、U2離開o-Store、U2同步o-Store、U2落子w-Store、U2離開w-Store、U2同步w-Store、U2落子a-Store、U2離開a-Store、U2同步a-Store、U2落子v-Store、U2離開v-Store、U2同步v-Store、U2r-Store、B07-C56、B07-C58、B07-C60、B07-C62、B09-C67、B09-C69、B09-C70、B09-C71、B09-C72、B10-C73、U2落子x-HTTP、U2離開x-HTTP、U2同步x-HTTP、U2落子o-HTTP、U2離開o-HTTP、U2同步o-HTTP、U2落子w-HTTP、U2離開w-HTTP、U2同步w-HTTP、U2落子a-HTTP、U2離開a-HTTP、U2同步a-HTTP、U2落子v-HTTP、U2離開v-HTTP、U2同步v-HTTP、U2r-HTTP、U2n-C188、U2n-C189、U2n-C190、J02、U3訊息x、U3訊息o、U3訊息w、U3訊息a、U3訊息v、U3r、U3n-C191、U3n-C192 |
| FR-011 原頁及重啟恢復 | US2、US3 | D05-C48、B09-C67、B09-C68、B10-C73、B10-C74、J02、J03 |
| FR-012 房內訊息與順序 | US3 | D07、B20-C78、B20-C85、B20-C86、U3訊息x、U3訊息o、U3訊息w、U3訊息a、U3訊息v、U3n-C191、U3n-C192、J03 |
| FR-013 房外及無效訊息拒絕 | US3 | B20-C79、B21a、B21b-C81、B21b-C82、B21b-C83、B21c、J03、F05 |
| FR-014 訊息純文字 | US3 | B20-C78、J03 |
| FR-015 持久化及恢復 | US1、US2、US3 | D01-C01、D02、D04、B01-C05、B06-C28、B06-C30、B06-C32、B06-C34、B06-C36、B06-C38、D06-C49、D06-C50、D06-C51、D06-C52、D06-C53、B07-C56、B07-C58、B07-C60、B07-C62、B09-C67、B09-C69、B10-C73、B10-C74、J02、D07、B20-C86、J03 |
| FR-016 身分、重送與競合 | US1、US2、US3 | D01-C01、D01-C02、D02、D03、D04、B01-C05、B01-C07、B01-C08、B01-C09、B02-C12、B02-C13、B03、B04-C27、B05a、B05b-C20、B05b-C21、B05c、B05d、B05e、B05f、B05g、B06-C28、B06-C30、B06-C32、B06-C34、B06-C36、B06-C38、F01-C43、D06-C49、D06-C50、D06-C51、D06-C52、D06-C53、U2落子x-Store、U2離開x-Store、U2同步x-Store、U2落子o-Store、U2離開o-Store、U2同步o-Store、U2落子w-Store、U2離開w-Store、U2同步w-Store、U2落子a-Store、U2離開a-Store、U2同步a-Store、U2落子v-Store、U2離開v-Store、U2同步v-Store、U2r-Store、B07-C56、B07-C58、B07-C60、B07-C62、B09-C68、B09-C71、U2落子x-HTTP、U2離開x-HTTP、U2同步x-HTTP、U2落子o-HTTP、U2離開o-HTTP、U2同步o-HTTP、U2落子w-HTTP、U2離開w-HTTP、U2同步w-HTTP、U2落子a-HTTP、U2離開a-HTTP、U2同步a-HTTP、U2落子v-HTTP、U2離開v-HTTP、U2同步v-HTTP、U2r-HTTP、U2n-C190、R02-C194、R02-C195、D07、B20-C79、B20-C85、U3訊息x、U3訊息o、U3訊息w、U3訊息a、U3訊息v、U3r |
| FR-017 既有模式 | US1 | F02-C44 |
| FR-018 線上外觀 | US1 | F02-C45 |
| NFR-001 本機雙頁 2 秒同步 | US1 | J01 |
| SC-001 雙頁同房七手 | US1 | J01 |
| SC-002 落子確認後同步 | US1 | J01 |
| SC-003 同手重送換一次 | US1 | D04、B04-C27 |
| SC-004 可重連的原席、盤與訊息 | US2、US3 | B09-C67、B10-C73、J02、D07、J03 |
| SC-005 房內訊息及房外隔離 | US3 | B20-C79、J03 |
| US1-1 驗收情境 | US1 | B01-C05 |
| US1-2 驗收情境 | US1 | B01-C06、F03 |
| US1-3 驗收情境 | US1 | B02-C12 |
| US1-4 驗收情境 | US1 | B04-C18、F01-C42 |
| US1-5 驗收情境 | US1 | B05a、B05b-C20、B05b-C21、B05c、B05d、B05e、B05f、B05g |
| US1-6 驗收情境 | US1 | B06-C28、B06-C30、B06-C32、B06-C34、B06-C36、B06-C38 |
| US1-7 驗收情境 | US1 | B03 |
| US1-8 驗收情境 | US1 | F02-C44、F02-C45 |
| US2-1 驗收情境 | US2 | B07-C56、B07-C58、B07-C60、B07-C62、F04 |
| US2-2 驗收情境 | US2 | B08-C66、B08-C64、J02 |
| US2-3 驗收情境 | US2 | B09-C67、B09-C68、B10-C73、J02 |
| US2-4 驗收情境 | US2 | B09-C69、B09-C70、B09-C71、B09-C72、J02 |
| US3-1 驗收情境 | US3 | B20-C78、J03 |
| US3-2 驗收情境 | US3 | B20-C79、B21a、B21b-C81、B21b-C82、B21b-C83、B21c、J03、F05 |
| US3-3 驗收情境 | US3 | B20-C78、J03 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 的斷言需使用者介面、實際雙頁或瀏覽器樣式，由前端驗證。後端本身無法觀測這些結果。SC-003 的重疊請求、交易與收據由後端和資料組直接觀測，雙頁案例使用一般使用步驟。
- FR-005、FR-008、FR-009、FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016 以介面所能讀取的效果分別取證。US1-5 的錯誤分支、US2 的期限精度、競合與歸因證據由後端和資料組讀取，畫面案例觀測呈現與操作資格。跨故事保存用 D01–D07、B10、J03，跨故事授權與重複副作用用 B01、B02、B04、B05、B07、B09、B20、期限操作及 R02。

## 風險與未涵蓋

- **期限裁定的歸因**。對 U2 落子、離開、同步在 x（到期者／對手在線）、o（仍在線對手）、w（到期者／對手仍暫離）、a（仍在期限內的暫離對手）、v（兩席皆到期），以及 U2r 的原動作重播，均保留 HTTP 與直接 Store 的同原席、原資格、原時點及同合法入參。HTTP 保護 Bearer 接線、傳輸、當前快照與公開錯誤碼。Store 僅啟動 MySQL，回傳後立即使用唯讀查詢，能判定需要獨立歸因的提交效果。Service 的同名操作保留 authorization，但參考宣告未證明能獨立建構、使用同一交易並排除排程。領域 evaluate／checkIn 能比較時間與快照，無真憑證及已提交副作用。assessRooms 會另寫同類裁定，無操作者與原命令效果，只有 D06 用它當受測目標。同步會推進狀態或續期，禁止用於替代其他操作的首讀。各情境候選及拒選依據沿用 [selected.md](selected.md) 的同名選案；可重現性以 [research.md §3–4](project/specs/001-connect-four-online/research.md) 及 [Store 公開宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) 為限。
- **聊天與 HTTP 排程競合**。U3訊息 x/o/w/a/v、U3r、U3n-C192 保留 HTTP 首讀，不使用之後的同步補證。POST 是唯一有證據的公開訊息寫入入口。GET 只有讀取能力。其他公開寫入者是定時評估與原席同步，前者沒有聊天身分與訊息提交，後者可能重設期限或完成裁定。排程可能先保存同一終局，僅注入 Clock 無法歸因給指定 HTTP 命令，也無法從有排程的環境可靠判斷 GET 自身是否改寫結果。缺可獨立停排程、控制交易先後或證明寫入者的公開能力。[排程參考](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)、[research.md §3–4](project/specs/001-connect-four-online/research.md)。
- **等候狀態的保存觀測**。D06-C49、D06-C51、B08-C66、U2落子w/a、U2離開w、U3訊息w/a 可驗時間、棋步、未終局。savedGame 與 members 沒有唯讀房間狀態，無法證明 paused 已持久提交。U2同步w、B09-C70/C71 與 J02 可觀察等待快照和畫面。Store 的 Membership 沒有 HTTP canAct，canAct 交由 HTTP 配對案。補足證據需要只讀的房間狀態公開回傳及其交易可見時點。
- **U2離開a 的結果取用**。同一段選案摘要先提到保留 timeout，後明列 C152/C153 的保存結果是 resignation、小明勝。採 C152/C153 明示的原前提及結果。小華仍暫離，沒有藉離房確認在線，故其離開前沒有應保留的 timeout。仍可原席離房，依合約的暫停中認輸規則裁定。若上游另有「到期時對手尚離線但離房視為在線」政策，會改變此案的勝方及結果，須由 FR-010 和 leaveRoom 合約明示。[選案](selected.md)、[FR-008、FR-010](project/specs/001-connect-four-online/spec.md)、[OpenAPI 總則與 leaveRoom](project/specs/001-connect-four-online/contracts/openapi.yaml)。
- **競合與回滾**。R02-C194 的明確先後以先前已觀察的完成為證據，重疊組只判定允許的結果集合。R02-C195 若收據未證明首個提交者，只能核對唯一結果及前後可見一致性。R01／C193 需要可公開重現的中斷點，才能辨識同房交易中未提交的棋步、裁定、訊息與收據是否全數回滾。現有宣告無此能力。[plan.md B3](project/specs/001-connect-four-online/plan.md)、[DBML Project Note](project/specs/001-connect-four-online/data/data-model.dbml)。
- **能力與文案待驗**。D4 以 HTTP 與同庫重啟驗證，不假定專用 Store 聊天入口。前端受控晚到回應、原頁處理房外讀寫提示、先手來源以及測試 HTTP 的 Clock／排程接線需於實作後接通。J03 房外畫面的入口與聊天送出按鈕的精確名稱尚缺公開細節，使用 O4 描述的公開操作與 §4–5 的確定提示。B01-C06 的有效未知房碼由實際產碼形狀及空測試庫確認，合約未限定產品用的字元集。其他錯誤只斷言合約代碼與可理解提示。[UI O4、§4–5](project/specs/001-connect-four-online/ui/plan.md)、[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml)、[research.md §2–4](project/specs/001-connect-four-online/research.md)。
- **其他已排除候選**。C03/C04 原始准入資料寫入缺房碼、授權或重送效果。C11 直接建棋局缺第二席準備及收據。C17 直接新增棋步缺座位授權、重送與結果交易。C29/C31/C33/C35/C37/C39、C55、C57/C59/C61/C63 只涵蓋領域結果或快照，不能代替既定 HTTP 與資料保護。C54 的定時接線無獨立時序控制。C130/C136/C145/C151/C157/C166 的獨立唯讀候選保留作證據，不能單獨斷言寫入或已提交的 paused。[選案逐案記錄](selected.md)。
