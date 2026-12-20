# 四子棋線上雙人對戰｜測試規劃初稿

## 測試範疇

沿用[固定選案](selected.md)的 US1 → US2 → US3 與 C01～C86。C80 僅保留已提交、回應遺失後的重播，沿用 C02、C07、C22、C72。C87 與 C80 的交易中斷分支列在風險。案例標題保留 C 編號供追溯，同一情境在不同層的斷言共用來源。

不納入對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史清單，因為首版範圍限於房碼邀請、原身分續局及房內結果。[規格 Out of Scope](project/specs/001-connect-four-online/spec.md)

## 待開發系統介面

[介面盤點](project/specs/001-connect-four-online/plan.md) · [HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [資料模型](project/specs/001-connect-four-online/data/data-model.dbml) · [UI 規劃](project/specs/001-connect-four-online/ui/plan.md)

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| --- | --- | --- | --- | --- | --- |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | UI §3.3 O1/O3/O5、§4～5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | UI §2、§3.3 O2、§3.4、§4～5 | US1、US2、US3 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | UI §3.3 O3、§3.4、§4～5 | US1、US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | UI §3.3 O4、§4～5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | OpenAPI POST rooms、join、ready | US1、US2、US3 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | OpenAPI POST moves、Move、GameSnapshot | US1、US2、US3 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | OpenAPI POST sync、leave、RoomSnapshot | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | OpenAPI POST/GET messages、Message | US1、US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | DBML d1_room_membership | US1、US2、US3 | 真庫 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | DBML d2_game | US1、US2、US3 | 真庫 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | DBML d3_presence | US2、US3 | 真庫 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | DBML d4_messages | US3 | 真庫 |

## 測試組

以下命令以未來應用的專案根為準，現有參考檔為規劃證據。兩個 Maven 組使用同一 verify 流程，按觀測邊界劃分個案責任。[研究 §1～4](project/specs/001-connect-four-online/research.md) · [參考 POM](project/reference/connect-four/backend/pom.xml)

| 測試組 | 介面 | 層級與命令 |
| --- | --- | --- |
| 真庫 | D1～D4 | JUnit 5／Testcontainers MySQL；`mvn -f connect-four/backend/pom.xml -Ponline-tests verify` |
| 後端 | B1～B4 | Spring Boot Test HTTP、JUnit 5 公開領域；`mvn -f connect-four/backend/pom.xml -Ponline-tests verify` |
| 瀏覽器 | F1～F4 | Playwright Chromium；`npm --prefix connect-four/frontend run test:e2e` |

## 開發順序

| 順序 | User Story | 依賴 | 理由 |
| --- | --- | --- | --- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 從全新訪客建立有效房、席位與棋步。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 從雙席開局與已確認的一手建立續局前提。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 聊天使用有效房與原席，重整及重啟沿用原身分恢復。 |

## 測試資料與環境

- **資料庫**　每案及互斥參數組使用隔離的 MySQL 8.4 `connect_four_test`，套用 Flyway 遷移。直接 Store 測試先完成遷移，關閉 HTTP 應用後才建資料，保留容器連線。每案重建資料，重啟案例保留原容器、時間和用戶分頁。
- **時間**　`T0=2026-12-13T00:00:00Z`。非時間案凍結 T0。US2/US3 的 T+n 指 T0 後 n 秒，雙席的在線確認時點各自保存。未受測的頁面請求在跨門檻前停止，需要保證對手在線時只在指定時點放行對手同步。真庫單次目標交易後先以 Store 唯讀取證，HTTP 先讀回應與唯讀通道，之後才放行任何有寫入的操作；已知背景排程限制見風險。
- **身分與抽籤**　小明 A、小華 B、小美 C、小安 D 各使用獨立分頁憑證及瀏覽器情境。一般開局固定 A 先手，C11 另固定 B 先手。HTTP 使用同頁原 Bearer，Store 使用同一身分的配對 `tokenHash`；請求指紋配合各指定動作、目標與內容，只有相同請求重送沿用該指紋。Store 低階建房與加入如需預配 UUID，由呼叫端生成並保留；HTTP 房碼、成員及棋局 ID 取實際回應。
- **請求記法**　`O1`、`O2` 等各為測試呼叫端生成的不同有效 UUID，只有同案明定重播或衝突時沿用。路徑以 `/api/online/rooms` 為基底，`R` 為建房回傳房 ID，`G` 為本局開局取得的 ID。Ready/Leave 的 JSON 為 `{"operationId":O}`，`Play(O,G,n,c)` 表示 `{"operationId":O,"gameId":G,"turnNumber":n,"columnNumber":c}`，`Msg(O,s)` 表示 `{"operationId":O,"messageText":s}`。Sync 與 GET 無 body。Store 同名業務操作使用案例指定的身分、目標、暱稱、手序或欄，以及本段定義的識別、指紋、時間與抽籤。
- **網路與雙頁**　測試前後端埠 5194、8194；真 HTTP／真庫。以請求放行及回應完成作為時序依據。晚到情境在公開 HTTP 邊界控制回應抵達順序。NFR 以同一單調時間基準量測兩個前景頁，兩頁均在線、沒有額外網路延遲；領域時鐘與量測時間各自獨立。「回應遺失」在原成功已由測試端收到後，只隔離呼叫端對原回應的接收，再用原身分與原內容重送。

[時鐘、抽籤及同庫重啟證據](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) · [研究 §2～4](project/specs/001-connect-four-online/research.md) · [排程宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)

### Fixtures

| Fixture | 內容與建立方式 | 最早可用 |
| --- | --- | --- |
| 小明的等候房 | A 建房 `{"operationId":O1,"nickname":"小明"}`；保存房碼及原 A 身分，未準備。Store 用 registerRoom，HTTP 用 POST rooms。 | US1-DB-01 後；HTTP 層在 US1-BE-01 後 |
| 小明與小華的雙席房 | 在小明的等候房由 B 加入 `{"operationId":O2,"code":實際房碼,"nickname":"小華"}`；兩席未準備。 | US1-DB-03 後；HTTP 層在 US1-BE-01 後 |
| 小明先手空盤 | 從雙席房，由 A、B 以 O3、O4 依序準備，記錄唯一 G，A 先手、手數 0。 | US1-DB-08 後；HTTP 層在 US1-BE-10 後 |
| 小明已在欄 1 下一手 | 從小明先手空盤以 A 送 Play(O5,G,1,1)。第 1 欄底格紅棋，下一手 B。 | US1-DB-13 後；HTTP 層在 US1-BE-16 後 |
| 小明七手直連四 | 從小明先手空盤由 A、B 按手交替確認 `1,2,1,2,1,2,1`。結果 connect_four，勝方 A。 | US1-AJ-01 後 |
| 一席暫離 | 用空盤或已下一手當作底盤。指定暫離者為 A 時，A 最後在線 T0，B 在 T29 同步；T30 時 A 逾期、B 在線。恰 5 秒組將 B 同步改 T4、測試時點 T5；4.999999 秒與 29.999999 秒組依案例調整。 | US2-DB-05 後，HTTP 層在 US2-BE-06 後；首次驗證直接建立時間 |
| 兩席暫離 | 用同一底盤，A 留 T0，B 於 T10 同步。T30 時 A 逾期、B 已暫離 20 秒。兩席皆逾期組兩席留 T0、在 T30 執行；兩席皆未逾期組兩席留 T0、在 T5 執行。 | US2-DB-08 後，HTTP 層在 US2-BE-08 後；首次驗證直接建立時間 |
| 已保存房內訊息 | 在指定房由 A 送 `Msg(O6,"你好")`，用還有會籍的 B 讀 GET，保存發訊者、文字及序號。 | US3-DB-01 後 |

### 比對方式

- 身分、房碼、棋局、座位及隨機產生的識別，以首次成功回應或 Store 公開回傳取得的原值作相等比對。收據比對全部合約欄位與原 HTTP 狀態，房間快照按最新同房 revision 另判。
- 棋盤以 6 列 × 7 欄逐格相等，棋步以手序、欄、列、席位逐項比較，Store 的棋步列表以手序、欄與棋局識別逐項比較。畫面「鎖盤」指兩頁各欄落子控制均不可用。「原盤／原結果」指輸入前的盤、手數、先手及結果、勝方逐項相等，回合另外比較；終局回合為空。暫停保留應續走的回合，合約允許暫停快照的當前玩家及手數提示留空，恢復後須回到原回合。
- 「只有／恰一」對數量及身分斷言，集合無額外項。訊息清單按序號升序逐列比對序號、原發訊者、暱稱、原 Unicode 字串；兩個並行送出者不指定誰先。時間以 UTC 微秒比對；NFR 以單調時基的毫秒差逐手比較。拒絕依合約驗狀態及錯誤代碼，來源只列可能分支而無優先規則時驗可理解的拒絕原因與明確的保存效果。房外回應不含房間或訊息資料，UI 房外頁無該房訊息。
- 結果以規格、OpenAPI 與 DBML 為準。參考 service DTO 的 `roomCode` 與少 `canAct` 只是摘錄證據，HTTP 驗 OpenAPI 的 `code`、`canAct`。Store 傳回值依其公開宣告，HTTP 專用欄位只從 HTTP 取證。

## 測試案例

### US1 與朋友從建房玩到終局

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 建房、加入、準備、離開及模式選單 | F1/F3 | 房碼、席位、準備、釋位與表單錯誤；既有模式還能行棋 | 持久交易競爭及 Bearer 接線細節 |
| 真實對局雙頁與晚到的 HTTP 回應 | F2 | 手數、輪替、勝負與欄控制、跨房與版本順序、本機 2 秒 | MySQL 提交及精準逾時寫入者 |
| POST rooms、join、ready、moves、leave、sync | B1～B3 | JSON、原 Bearer、錯誤與收據、可見快照 | 單憑回應無法確認資料已提交或同時請求誰先 |
| OnlineRoom.play／snapshot | B2 | 重力、橫斜連四、滿盤結果優先順序 | 身分接線、收據、持久化 |
| Store.registerRoom／joinRoom／ready／play／leave、members／moves／savedGame | D1/D2 | 真庫席位、收據、棋局、棋步；members 先讀可辨識準備是否在補位前清除 | 真 HTTP 與畫面；資料最終狀態不能單獨證明命令實際提交的先後 |

同名 service 可檢查原 Bearer 到領域交易的路徑，但以 HTTP 保留傳輸接線，直接 Store 保留原 tokenHash 和真提交。Store.createRoom/addMember/createGame/addMove 是較低階公開入口，可改寫相關資料，單獨呼叫缺少准入、準備、行棋與收據的合約效果。members/moves/savedGame 只取證。跨房競爭用各自成功回應及兩房首讀；晚到回應由 F2 逐筆觀察，收據回傳本身不決定畫面版本。[OpenAPI](project/specs/001-connect-four-online/contracts/openapi.yaml) · [Store](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) · [Domain](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt)

##### 資料庫 TDD Slice

#### US1-DB-01 建房保留首席（C01）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.registerRoom / members
- **意圖**：防止建立房間卻沒有保存原訪客的席位。
- **前置條件**：環境「資料庫、身分與抽籤」，A 無房。
- **輸入**：A 註冊，暱稱「小明」，O1。
- **觀測通道**：交易回傳後立即 members(R)。
- **預期輸出**：回傳非空房碼，持久有效席恰 A、暱稱小明、ready=false，可用房東原身分辨識。
- **必須不變**：無，起始無房。
- **預期 Red**：取得房碼，但 members(R) 無小明。
- **需求依據**：FR-001、FR-015、US1-1。來源見 DBML D1、OpenAPI create。

#### US1-DB-02 建房重送取原房（C02、C80）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.registerRoom / members
- **意圖**：防止重播已提交的建房操作另開新房。
- **前置條件**：環境「資料庫、網路與雙頁」，A 無房。
- **輸入**：A O1 建房「小明」，保留原結果並令呼叫端遺失回應；以相同 O1 與內容重送，可再次配置候選新房 ID。
- **觀測通道**：兩次准入結果和兩個候選房的 members。
- **預期輸出**：原房、房碼、會員與收據相同，第二候選房無有效席。
- **必須不變**：原房恰一有效席。
- **預期 Red**：重送回另一房，或第二候選房出現小明。
- **需求依據**：FR-001、FR-016。來源見 OpenAPI create 與重送規則、DBML 收據鍵。

#### US1-DB-03 同房分配第二席（C01）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.joinRoom / members
- **意圖**：防止加入後沒有保存同房第二席。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：B 用實際房碼、暱稱「小華」、O2 加入。
- **觀測通道**：回傳與 members(R) 首讀。
- **預期輸出**：加入取得原 R；members 恰 A、B，為不同席、暱稱分別小明、小華，皆未準備。
- **必須不變**：A 的原席與身分。
- **預期 Red**：加入回傳成功但房只有 A。
- **需求依據**：FR-001、FR-015、US1-1。來源見 OpenAPI join、DBML D1。

#### US1-DB-04 最後空席競爭（C06）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.joinRoom / members
- **意圖**：防止同一房的最後空席被兩個訪客占用。
- **前置條件**：Fixture「小明的等候房」，B、C 各有獨立身分。
- **輸入**：同時放行 B O2「小華」、C O3「小美」用同一房碼加入，等兩筆交易結束。
- **觀測通道**：兩筆結果和 members(R) 首讀。
- **預期輸出**：恰一個提交入席，另一個拒絕；兩席是 A 和本次成功者，不預先指定成功者。
- **必須不變**：A 的原席、暱稱、身分。
- **預期 Red**：兩個准入成功，或有效席與成功身分不符。
- **需求依據**：FR-002、FR-016。來源見 OpenAPI join、DBML active_seat 約束。

#### US1-DB-05 加入重播原席（C07、C80）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.joinRoom / members
- **意圖**：防止重播最後席位的加入結果時遺失原收據。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：B 用同房碼 O2「小華」加入，在提交後隔離回應，以原 O2、B、暱稱及房碼重送。
- **觀測通道**：准入結果、收據及 members(R) 首讀。
- **預期輸出**：回原會員 ID、房 ID、席位及原收據，恰兩席。
- **必須不變**：首筆提交後的 A、B 席位。
- **預期 Red**：重播被當作新入房而拒絕，或改配不同 ID。
- **需求依據**：FR-016。來源見 OpenAPI join 及重送規則、DBML D1。

#### US1-DB-06 跨房同收據鍵競爭（C09）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.joinRoom / members
- **意圖**：防止跨房同一收據鍵提交兩項准入。
- **前置條件**：Fixture「小明的等候房」，另由 D O9「小安」建一房，各餘一席。
- **輸入**：以 B 同一 O2 及「小華」，分別用兩房實際房碼同時加入；等兩筆交易結束。
- **觀測通道**：兩個結果及兩房 members 首讀。
- **預期輸出**：恰一房提交 B；另一路為請求衝突且輸家房只剩原房主占一席。
- **必須不變**：兩房房主與其席位。
- **預期 Red**：輸家回衝突但其 members 已有 B。
- **需求依據**：FR-016。來源見 OpenAPI 共同衝突規則、DBML 收據鍵與跨房交易說明。

#### US1-DB-07 單席準備不開局（C10）

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.ready / members / savedGame
- **意圖**：防止只有一席準備即建立棋局。
- **前置條件**：Fixture「小明與小華的雙席房」。
- **輸入**：A 準備 O3。
- **觀測通道**：members、savedGame 首讀。
- **預期輸出**：A ready=true，B ready=false，無 savedGame。
- **必須不變**：兩人的身分與席位。
- **預期 Red**：A 一準備便出現棋局。
- **需求依據**：FR-003、US1-3。來源見 OpenAPI ready、DBML D1/D2。

#### US1-DB-08 兩有效席位確認後唯一開局（C11、C82）

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.ready / joinRoom / savedGame / members
- **意圖**：防止準備競合破壞「雙有效席皆準備才有唯一棋局」條件。
- **前置條件**：Fixture「小明的等候房」或「小明與小華的雙席房」，兩組獨立重置。
- **輸入**：順序組：B 未入房以原身分 O8 嘗試準備；A O3 準備；B O2 入房後以新 O4 準備並重送。雙席組：A O3、B O4 同時準備，重送 B O4。各用固定 A 或固定 B 先手重跑。
- **觀測通道**：每次生效後 savedGame/members，完成後回傳及持久棋局 ID。
- **預期輸出**：未入房 B 拒絕，單席與尚未兩席準備時無局；雙席皆準備後恰一空局，先手是本資料組指定席；重送仍同 G。
- **必須不變**：原有效席位及開局後 G、先手與空盤。
- **預期 Red**：B 入房前的準備能觸發開局，或重送換了 G。
- **需求依據**：FR-002、FR-003、FR-016、US1-3。來源見 OpenAPI ready/join、DBML D1/D2。

#### US1-DB-09 已開局再次準備沿用本局（C12）

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.ready / savedGame
- **意圖**：防止新操作識別的再次準備重開對局。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：A 以新的 O8 再次準備。
- **觀測通道**：ready 回傳及 savedGame 首讀。
- **預期輸出**：仍只有原 G 與原先手，未建立第二局。
- **必須不變**：G、先手、0 手及兩席。
- **預期 Red**：持久讀回另一個 G 或先手被替換。
- **需求依據**：FR-003。來源見 OpenAPI ready、DBML 每房唯一棋局。

#### US1-DB-10 等候離開立即清準備並可補位（C13）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.leave / members / joinRoom
- **意圖**：防止釋位後對房內準備狀態留下殘值。
- **前置條件**：Fixture「小明與小華的雙席房」；A O3 已準備。
- **輸入**：B O4 離開；先讀成員，才由 C O5、小美和原房碼補位。
- **觀測通道**：離開後 members 首讀，補位回傳及補位後 members。
- **預期輸出**：首讀只有 A 且 ready=false；補位後同 R 恰 A、C，C 取得空席且兩人未準備。
- **必須不變**：A 的身分、席位與原房。
- **預期 Red**：首讀 A 仍 ready=true，即使 C 加入後清除亦失敗。
- **需求依據**：FR-007、US1-7。來源見 OpenAPI leave/join、DBML D1。

#### US1-DB-11 最後一席離開使舊房碼失效（C14）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.leave / members / joinRoom
- **意圖**：防止空的等候房仍接受舊碼加入。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：A O2 離開，首讀成員後 C O3 以「小美」和舊房碼加入。
- **觀測通道**：members 首讀及 joinRoom 結果。
- **預期輸出**：首讀無有效席，舊碼准入遭拒。
- **必須不變**：無，輸入解除唯一有效席。
- **預期 Red**：C 可以加入已空房。
- **需求依據**：FR-002、FR-007、US1-7。來源見 OpenAPI leave/join、DBML closed。

#### US1-DB-12 離場重播原收據（C15）

- **類型**：TDD Slice
- **介面／seam**：D1 Store.leave / members
- **意圖**：防止已釋位後重送同一離場失去原確認。
- **前置條件**：Fixture「小明與小華的雙席房」。
- **輸入**：B O4 先離開，提交後原 B 以相同 O4 重送。
- **觀測通道**：原回傳、重播回傳及 members。
- **預期輸出**：重播保留原收據，有效席仍只有 A。
- **必須不變**：A 的席位及首筆確認的離開結果。
- **預期 Red**：重播被當成新離開而拒絕或有效席再被清空。
- **需求依據**：FR-016。來源見 OpenAPI leave 及重送規則、DBML D1。

#### US1-DB-13 合法落子持久且落至最低空格（C17）

- **類型**：TDD Slice
- **介面／seam**：D2 Store.play / moves / savedGame
- **意圖**：防止合法的同欄第二手落錯格。
- **前置條件**：Fixture「小明先手空盤」；本案先讓 A 確認 Play(O5,G,1,1)，讀到第 1 手、欄 1、列 1、輪 B。
- **輸入**：B Play(O6,G,2,1)。
- **觀測通道**：play 回傳、moves(G) 及 savedGame(R) 首讀。
- **預期輸出**：第 2 手在欄 1、列 2，屬 B；持久棋步恰為兩手、欄皆 1，輪 A，下手 3。
- **必須不變**：既有第 1 手、G、先手及 in_progress／空勝方。
- **預期 Red**：B 的棋落在列 1 或列 3、仍輪 B，或持久少一手。
- **需求依據**：FR-004、FR-005、FR-015、US1-4。來源見 OpenAPI Move/GameSnapshot、DBML 棋步重播。

#### US1-DB-14 同手重送只確認一次（C22、C80）

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.play / moves / savedGame
- **意圖**：防止同一落子操作重播造成額外棋步。
- **前置條件**：Fixture「小明先手空盤」，A 待下首手。
- **輸入**：同案資料組一同時放行兩份 A Play(O5,G,1,1)；另一組在原成功回應遺失後以原值重送。
- **觀測通道**：兩份收據、moves/savedGame 首讀及兩個回傳棋局。
- **預期輸出**：兩次原收據相同；只保存首手欄 1，換至 B、下一手 2。
- **必須不變**：G、先手、兩席與 in_progress。
- **預期 Red**：多出棋步、回到 A 或重送未回原收據。
- **需求依據**：FR-016、SC-003。來源見 OpenAPI moves/Receipt、DBML D1/D2。

#### US1-DB-15 不同操作競爭同一手（C23）

- **類型**：TDD Slice
- **介面／seam**：D2 Store.play / moves / savedGame
- **意圖**：防止同一輪的不同操作各自提交。
- **前置條件**：Fixture「小明先手空盤」，A 待下首手。
- **輸入**：同時放行 A Play(O5,G,1,1) 和 Play(O6,G,1,2)。
- **觀測通道**：兩筆結果及 moves/savedGame 首讀。
- **預期輸出**：恰一成功、另一筆拒絕；已保存首手的欄等於成功收據，輪 B、下一手 2。
- **必須不變**：G、先手及 in_progress。
- **預期 Red**：兩操作都成功，或失敗者的欄出現在持久手序。
- **需求依據**：FR-005、FR-016。來源見 OpenAPI moves、DBML 每局每手唯一。

##### 後端 TDD Slice

#### US1-BE-01 HTTP 建房及加入識別一致（C01）

- **類型**：TDD Slice
- **介面／seam**：B1 POST rooms/join，D1 members
- **意圖**：防止瀏覽器各自拿到不同房或同一席。
- **前置條件**：環境「資料庫、身分與抽籤」。
- **輸入**：A O1 建房「小明」，B 以 O2 和回傳 code 加入「小華」。
- **觀測通道**：201 回應及 members。
- **預期輸出**：兩回應同 R；B 的 youMemberId 與 A 不同，准入收據對應各原身分，兩席暱稱正確。
- **必須不變**：B 加入後保留 A 的原席。
- **預期 Red**：B 成功但 room.id 改變或指向 A 的會員。
- **需求依據**：FR-001、FR-015、US1-1。來源見 OpenAPI create/join/RoomSnapshot。

#### US1-BE-02 HTTP 建房重播（C02）

- **類型**：TDD Slice
- **介面／seam**：B1 POST rooms
- **意圖**：防止遺失建房回應後重播改配房碼。
- **前置條件**：環境「網路與雙頁」、A 無房。
- **輸入**：A 以 O1「小明」建房，丟棄呼叫端首個成功回應後重送相同 body/Bearer。
- **觀測通道**：兩次 HTTP 回應及原房 members。
- **預期輸出**：皆 201，原 R、code、memberId 及 receipt 相同。
- **必須不變**：原房有效席恰 A。
- **預期 Red**：重送回新的 code 或替換會員。
- **需求依據**：FR-001、FR-016。來源見 OpenAPI create、共同重送規則。

#### US1-BE-03 HTTP 加入重播（C07）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join
- **意圖**：防止遺失加入回應後因房已滿而失去原結果。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：B O2「小華」與原房碼首次加入，再按環境回應遺失條件重送。
- **觀測通道**：HTTP 回應及 members。
- **預期輸出**：皆 201，相同會員、席位及收據，房內只有原兩席。
- **必須不變**：首次加入成功後的雙席。
- **預期 Red**：重送回 ROOM_FULL 或另一會員。
- **需求依據**：FR-016。來源見 OpenAPI join、共同重送規則。

#### US1-BE-04 滿房拒絕（C03）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join，D1 members
- **意圖**：防止第三位訪客擠占有效席。
- **前置條件**：Fixture「小明與小華的雙席房」。
- **輸入**：C 以 O5、原房碼及「小美」加入。
- **觀測通道**：HTTP 回應及 members 首讀。
- **預期輸出**：409 ROOM_FULL。
- **必須不變**：原兩席身分、暱稱及準備狀態。
- **預期 Red**：第三人獲入席，或拒絕後原席被替換。
- **需求依據**：FR-002、US1-2。來源見 OpenAPI join、UI §4～5。

#### US1-BE-05 未知房碼拒絕（C04）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join
- **意圖**：防止查無房碼時發出有效入席確認。
- **前置條件**：環境「資料庫」，新庫無任何房。
- **輸入**：C 以 O5、房碼「K7M4PX」與「小美」加入。
- **觀測通道**：HTTP 回應。
- **預期輸出**：404 ROOM_NOT_FOUND，不回房間或收據。
- **必須不變**：無，庫內本來無房。
- **預期 Red**：回 201 或表單顯示進房成功。
- **需求依據**：FR-002、US1-2。來源見 OpenAPI join、UI §4～5。

#### US1-BE-06 HTTP 最後一席只有一個成功（C06）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join；D1 members
- **意圖**：防止 HTTP 准入對兩位競爭者都回成功。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：B O2「小華」、C O3「小美」各持原 Bearer 對同房碼並行加入。
- **觀測通道**：兩份 HTTP 回應、members。
- **預期輸出**：恰一 201；另一份 409 ROOM_FULL。有效座位對應 A 與成功呼叫人。
- **必須不變**：A 的原席。
- **預期 Red**：兩個 201 或持久席不是成功者。
- **需求依據**：FR-002、FR-016。來源見 OpenAPI join、DBML D1。

#### US1-BE-07 HTTP 跨房收據鍵衝突（C09）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join；D1 members
- **意圖**：防止 HTTP 對跨房同鍵競爭確認兩次。
- **前置條件**：Fixture「小明的等候房」；D 另建「小安」房。
- **輸入**：B 以相同 Bearer/O2/「小華」並行向兩個實際房碼加入。
- **觀測通道**：兩份 HTTP 回應、兩房 members。
- **預期輸出**：恰一 201，另一路 409 OPERATION_CONFLICT；失敗房仍只有房主。
- **必須不變**：兩個房主身分及原席。
- **預期 Red**：兩個 201 或失敗房多一席。
- **需求依據**：FR-016。來源見 OpenAPI 共同規則、DBML 收據鍵。

#### US1-BE-08 收據鍵綁定原請求（C08）

- **類型**：TDD Slice
- **介面／seam**：B1/B2/B3 HTTP；同選案 B4 變體見 US3
- **意圖**：防止同鍵改請求覆寫已提交的收據。
- **前置條件**：Fixture「小明與小華的雙席房」。準備 A 的憑證可先在 D 建的第二房合法加入；受保護目標先確認該原身分有會籍。
- **輸入**：三組獨立資料：A O1 建房「小明」後同 O1 改「小明二」；A O3 對 R 準備後同 O3 對同 R 離開；A O3 對 R 準備後同 O3 改對第二房準備。
- **觀測通道**：衝突回應、members/savedGame，最後以原請求驗原收據重播。
- **預期輸出**：每組 409 OPERATION_CONFLICT，原操作仍回當初收據；第二請求沒有新增房、離席或準備副作用。
- **必須不變**：原主房及成員、原準備結果、第二房原準備值。
- **預期 Red**：改請求成功、出現相應副作用，或原收據被取代。
- **需求依據**：FR-016。來源見 OpenAPI 共同規則、DBML request_hash。

#### US1-BE-09 HTTP 單席準備快照（C10）

- **類型**：TDD Slice
- **介面／seam**：B1 POST ready；D2 savedGame
- **意圖**：防止單席準備即回傳可玩的棋局。
- **前置條件**：Fixture「小明與小華的雙席房」。
- **輸入**：A O3 準備。
- **觀測通道**：HTTP 回應與 savedGame。
- **預期輸出**：200，room.status=waiting、game=null，只有 A ready=true。
- **必須不變**：B 未準備、原兩席。
- **預期 Red**：回應 playing 或已保存棋局。
- **需求依據**：FR-003、US1-3。來源見 OpenAPI ready/RoomSnapshot。

#### US1-BE-10 HTTP 雙席準備後只開一局（C11、C82）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join/ready；D2 savedGame
- **意圖**：防止 HTTP 準備接線越過有效席位及唯一開局條件。
- **前置條件**：Fixture「小明的等候房」或「小明與小華的雙席房」。
- **輸入**：單席組 B 入房前 POST ready O8；A O3 準備，B O2 入房後 O4 準備並重送。雙席組 A O3、B O4 同時準備並重送 B O4。各資料組固定抽到 A 或 B。
- **觀測通道**：逐步 HTTP 回應；每筆提交後讀 savedGame。
- **預期輸出**：未入房 403 ROOM_FORBIDDEN；單人未開局；兩席 ready 後同 G、一個 42 格全空盤、moveCount=0、指定 firstMemberId/currentMemberId；B 重送回原收據與同 G。
- **必須不變**：原有效席及確認後的 G、空盤和先手。
- **預期 Red**：首席準備即有局、未入房 B 可準備，或重送導致 G 不同。
- **需求依據**：FR-003、FR-016、US1-3。來源見 OpenAPI join/ready/GameSnapshot。

#### US1-BE-11 HTTP 新一筆準備維持原棋局（C12）

- **類型**：TDD Slice
- **介面／seam**：B1 POST ready；D2 savedGame
- **意圖**：防止開局後重新準備覆蓋局號。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：A 送新 O8 準備。
- **觀測通道**：HTTP 回應及 savedGame。
- **預期輸出**：原 G 與 firstMemberId 相同，沒有第二局。
- **必須不變**：原空盤及先手。
- **預期 Red**：HTTP 或持久記錄出現不同 G。
- **需求依據**：FR-003。來源見 OpenAPI ready、DBML D2。

#### US1-BE-12 HTTP 等候房離開可補位（C13）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、B1 POST join；D1 members
- **意圖**：防止離場回應成功但有效席或準備保留。
- **前置條件**：Fixture「小明與小華的雙席房」，A 準備 O3。
- **輸入**：B O4 離開，首讀 members 後 C O5 以實際房碼、小美加入。
- **觀測通道**：HTTP 回應、members 首讀、補位回應。
- **預期輸出**：離開 200，首讀只有未準備的 A；C 201 加入原 R 取得釋出的席。
- **必須不變**：A 的席位與身分。
- **預期 Red**：首讀 A 仍 ready=true，或 C 被拒房滿。
- **需求依據**：FR-007、US1-7。來源見 OpenAPI leave/join、DBML D1。

#### US1-BE-13 HTTP 已關房碼不能加入（C14）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave、B1 POST join
- **意圖**：防止原房已空仍允許舊碼入場。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：A O2 離場後，C O3 用原碼及「小美」加入。
- **觀測通道**：離開與加入 HTTP 回應。
- **預期輸出**：離開 200；加入 404 ROOM_NOT_FOUND。
- **必須不變**：無，唯一有效席已依離場釋出。
- **預期 Red**：加入 201 或顯示房內頁。
- **需求依據**：FR-002、FR-007、US1-7。來源見 OpenAPI leave/join、UI §5。

#### US1-BE-14 HTTP 離開重播回原收據（C15）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D1 members
- **意圖**：防止重送離開命令時洩露離開後房況。
- **前置條件**：Fixture「小明與小華的雙席房」。
- **輸入**：B O4 離開後用原 O4 和 Bearer 重送。
- **觀測通道**：HTTP 回應及 members。
- **預期輸出**：兩次 200，收據相同，重播 room=null。
- **必須不變**：第一次後只留原 A。
- **預期 Red**：重送拒絕或帶回房間快照。
- **需求依據**：FR-016。來源見 OpenAPI leave 共同規則。

#### US1-BE-15 未開局不能落子（C16）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止等候房透過落子請求建立棋局。
- **前置條件**：Fixture「小明與小華的雙席房」，沒有 G。
- **輸入**：A Play(O5,本次客戶端產生且未對應任何局的 UUID,1,1)。
- **觀測通道**：HTTP 回應及 savedGame 首讀。
- **預期輸出**：409 GAME_UNAVAILABLE；沒有棋局或棋步。
- **必須不變**：原雙席、兩席未準備。
- **預期 Red**：回成功或持久讀回新局。
- **需求依據**：FR-005。來源見 OpenAPI moves、DBML D2。

#### US1-BE-16 HTTP 合法同欄落子確認（C17）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 moves/savedGame
- **意圖**：防止 API 確認的列或輪替與合法棋步不符。
- **前置條件**：Fixture「小明先手空盤」；以 A 送 Play(O5,G,1,1) 並確認首手，作本案 B 的前提。
- **輸入**：B 送 Play(O6,G,2,1)。
- **觀測通道**：200 的 receipt.move/room.game；moves/savedGame 首讀。
- **預期輸出**：第 2 手欄 1、列 2、B 的顏色，moveCount=2、turnNumber=3、currentMemberId=A，庫中恰兩手。
- **必須不變**：第一手欄 1 列 1、先手、G 及進行中結果。
- **預期 Red**：200 卻回列 1、仍輪 B 或持久缺第 2 手。
- **需求依據**：FR-004、FR-005、US1-4。來源見 OpenAPI Move/GameSnapshot。

#### US1-BE-17 他席不能走當前手（C18）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止非當前玩家用正確手數改盤。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：B Play(O5,G,1,1)。
- **觀測通道**：HTTP 及 savedGame 首讀。
- **預期輸出**：409 WRONG_TURN；0 手且仍輪 A。
- **必須不變**：G、空盤、原回合及結果。
- **預期 Red**：B 獲確認或庫中有首手。
- **需求依據**：FR-005、US1-5。來源見 OpenAPI moves。

#### US1-BE-18 過時棋局或手數拒絕（C19）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止過時目標的請求落入現行盤。
- **前置條件**：Fixture「小明已在欄 1 下一手」，另以獨立房取得 G2。
- **輸入**：B 分別送 Play(O6,G,1,2) 和 Play(O7,G2,2,2)，各用同一可達前提。
- **觀測通道**：HTTP 及 savedGame 首讀。
- **預期輸出**：各 409 STALE_TURN。
- **必須不變**：原 G、第 1 手、輪 B 第 2 手、原結果。
- **預期 Red**：任一變體增加棋步或換回 A。
- **需求依據**：FR-005、US1-5。來源見 OpenAPI moves。

#### US1-BE-19 滿欄拒絕（C20）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止第七顆棋進入已滿的欄。
- **前置條件**：Fixture「小明先手空盤」；交替合法確認欄 3 六手，現輪 A。
- **輸入**：A Play(O9,G,7,3)。
- **觀測通道**：HTTP 與 savedGame 首讀。
- **預期輸出**：409 COLUMN_FULL，仍為 6 手、下一手 A。
- **必須不變**：欄 3 的六顆與原結果。
- **預期 Red**：出現第 7 筆或原回合變動。
- **需求依據**：FR-005、US1-5。來源見 OpenAPI moves、UI §5。

#### US1-BE-20 欄界之外拒絕（C21）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止越界欄改變棋盤。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：分別以 A Play(O5,G,1,0)、Play(O6,G,1,8)。
- **觀測通道**：HTTP 與 savedGame 首讀。
- **預期輸出**：各 400 INVALID_COLUMN，手數 0。
- **必須不變**：G、空盤、原回合與結果。
- **預期 Red**：任一越界請求成功或留下棋步。
- **需求依據**：FR-005、US1-5。來源見 OpenAPI moves/PlayMove。

#### US1-BE-21 HTTP 同手重送原結果（C22、C80）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 moves/savedGame
- **意圖**：防止傳輸重播被當成第二手。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：A Play(O5,G,1,1) 同時送兩份；另一獨立組在首次成功回應遺失後重送同值。
- **觀測通道**：兩份 HTTP 回應、moves/savedGame 首讀。
- **預期輸出**：兩份 200 且收據相同，只保留首手欄 1，下一手輪 B。
- **必須不變**：G、先手及進行中結果。
- **預期 Red**：重送回 STALE_TURN 或保存兩手。
- **需求依據**：FR-016、SC-003。來源見 OpenAPI moves/Receipt。

#### US1-BE-22 HTTP 不同操作同手競爭（C23）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 moves/savedGame
- **意圖**：防止不同操作 ID 各自確認同一手。
- **前置條件**：Fixture「小明先手空盤」。
- **輸入**：A 同時送 Play(O5,G,1,1)、Play(O6,G,1,2)。
- **觀測通道**：兩份回應、moves/savedGame 首讀。
- **預期輸出**：恰一 200、另一份因回合或手數不符遭拒；庫中唯一第 1 手的欄等於成功收據。
- **必須不變**：G、先手及進行中結果。
- **預期 Red**：兩份成功或庫中欄位與成功回應不同。
- **需求依據**：FR-005、FR-016。來源見 OpenAPI moves、DBML D2。

#### US1-BE-23 橫與雙斜方向連四（C25、C26、C27）

- **類型**：TDD Slice
- **介面／seam**：B2 OnlineRoom.play / snapshot
- **意圖**：防止已連四的非直向棋子未判勝。
- **前置條件**：環境「身分與抽籤」，A 為 first、紅，B 為 second、黃；建立 OnlineRoom，依輸入序列的前 k−1 欄作合法棋步前綴且結果 in_progress。
- **輸入**：橫 `1,7,2,7,3,6,4`；斜一 `1,2,2,3,7,3,3,4,7,4,6,4,4`；斜二 `7,6,6,5,1,5,5,4,1,4,2,4,4`。各以前綴後 A 執行 play(A,k,末欄)，k 分別 7、13、13。
- **觀測通道**：play 返回與 snapshot 首讀。
- **預期輸出**：橫末棋欄 4 列 1、兩個斜向皆欄 4 列 4；result=connect_four、winnerMemberId=A、moveCount=k，當前玩家與下一手為空。
- **必須不變**：所有前綴棋子、G、先手。
- **預期 Red**：任一方向仍 in_progress 或誤判 B 獲勝。
- **需求依據**：FR-006、US1-6。來源見 規格重力、連四規則；領域公開宣告。

#### US1-BE-24 無連四的滿盤判和局（C28）

- **類型**：TDD Slice
- **介面／seam**：B2 OnlineRoom.play / snapshot
- **意圖**：防止滿盤無連四被判為勝局。
- **前置條件**：環境「身分與抽籤」，依欄序 `5,4,6,1,5,7,1,4,2,2,3,5,7,3,2,4,4,1,4,1,3,2,6,3,4,3,3,5,2,6,6,2,7,5,5,1,1,7,6,6,7,7` 以前 41 手建局且結果 in_progress。
- **輸入**：B play(B,42,7)。
- **觀測通道**：snapshot 首讀。
- **預期輸出**：42 格佔滿，result=draw、winnerMemberId=null、回合欄位皆空。
- **必須不變**：原 41 顆位置、G、先手。
- **預期 Red**：判出勝方或滿盤後仍有下一手。
- **需求依據**：FR-006、US1-6。來源見 規格 FR-006、OpenAPI GameSnapshot。

#### US1-BE-25 最後一格連四優先（C29）

- **類型**：TDD Slice
- **介面／seam**：B2 OnlineRoom.play / snapshot
- **意圖**：防止填滿末格覆蓋應得的連四勝。
- **前置條件**：環境「身分與抽籤」，依欄序 `1,2,2,2,5,4,4,3,3,5,2,3,5,7,4,2,2,5,3,4,6,5,3,3,6,5,4,1,1,4,1,1,7,6,7,1,7,7,7,6,6,6` 以前 41 手建局且結果 in_progress。
- **輸入**：B play(B,42,6)。
- **觀測通道**：snapshot 首讀。
- **預期輸出**：42 格佔滿，result=connect_four、winnerMemberId=B，下一手空。
- **必須不變**：原 41 顆位置、G、先手。
- **預期 Red**：結果 draw，或無勝方。
- **需求依據**：FR-006、US1-6。來源見 規格 FR-006、OpenAPI GameSnapshot。

#### US1-BE-26 終局後不得追加棋步（C30）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2 savedGame
- **意圖**：防止有效原會員在終局後更改唯一結果。
- **前置條件**：Fixture「小明先手空盤」；用已驗的橫向序列 `1,7,2,7,3,6,4` 經 HTTP 確認，保留 7 手、A 連四初值。
- **輸入**：以 B 送 Play(O9,G,8,2)。
- **觀測通道**：HTTP 回應及 savedGame 首讀。
- **預期輸出**：409 GAME_FINISHED，仍只有 7 手、connect_four、勝方 A。
- **必須不變**：原盤、G、手數、裁定。
- **預期 Red**：出現第 8 手或勝方改變。
- **需求依據**：FR-005、FR-006、FR-016、US1-5。來源見 OpenAPI moves、DBML 終局。

##### Acceptance Journey

#### US1-AJ-01 從建房到七手直連四（C01、C24、C35）

- **類型**：Acceptance Journey
- **介面／seam**：F1/F2 真實雙頁、B1～B3
- **意圖**：防止兩名訪客從入房到終局看見分歧的棋局。
- **前置條件**：環境「資料庫、網路與雙頁」，A、B 兩個前景頁，先手固定 A。
- **輸入**：
  1. A 按「線上雙人」，輸入「小明」後按「建立房間」；B 用另一頁輸入「小華」與 A 畫面取得的房碼，按「加入房間」。
  2. A、B 分別按「準備」，留存原開局的房與棋局識別。
  3. 按 `1,2,1,2,1,2,1` 交替按欄。每手成功後等對手顯示該手與新回合狀態，再走下一手。兩頁操作使用同一單調時基，從落子方收到成功確認起，到對手頁同時顯示該棋與新回合或終局的第一個時點。
- **觀測通道**：兩個真實頁面的房碼、座位、棋盤、手數、回合文字、欄控制與結果；moves 成功確認時點、對手畫面生效時點。持久席位由 US1-DB-01／03 取證。
- **預期輸出**：
  1. A、B 同房、不同席，兩頁顯示小明與小華及各自狀態。
  2. 同一 G、42 個空格、0 手，兩頁一致顯示小明先手，僅 A 能落子。
  3. 每步只增加一顆，底列向上，1～6 手輪替且只有當前頁可落子；第 7 手後兩頁均顯示「小明獲勝」，欄 1 為 A 的四顆連直線，欄 2 有 B 三顆，兩頁鎖盤。七筆確認至對手可見的時間各 ≤2,000 ms，最後一筆的回合狀態為終局。
- **必須不變**：房、原兩席及每手前已確認的棋子位置。
- **預期 Red**：第 7 手後有一頁仍可落子、顯示不同結果，或任一已確認的棋步及新回合狀態超過 2,000 ms 才可見。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6。來源見規格 Independent Test、OpenAPI moves/sync、UI §3～4。

##### 前端 TDD Slice

#### US1-FE-01 缺暱稱提示（C05）

- **類型**：TDD Slice
- **介面／seam**：F1 建立房間
- **意圖**：防止空白暱稱提交後無對應欄位提示。
- **前置條件**：環境「身分與抽籤」，A 在「線上雙人」表單。
- **輸入**：「暱稱」輸入兩個空格，按「建立房間」。
- **觀測通道**：表單錯誤區與畫面狀態。
- **預期輸出**：顯示「請輸入暱稱」，留在入房表單。
- **必須不變**：原訪客沒有會員席位。
- **預期 Red**：無提示或進入等候房。
- **需求依據**：FR-001。來源見 UI §5。

#### US1-FE-02 缺房碼提示（C05）

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止空白房碼提交後無對應欄位提示。
- **前置條件**：環境「身分與抽籤」，B 在「線上雙人」表單。
- **輸入**：輸入暱稱「小華」，房碼空白，按「加入房間」。
- **觀測通道**：表單錯誤區。
- **預期輸出**：顯示「請輸入房碼」。
- **必須不變**：暱稱小華與入房表單。
- **預期 Red**：顯示暱稱有誤，或空碼後沒有提示。
- **需求依據**：FR-001。來源見 UI §5。

#### US1-FE-03 同房晚到舊盤不能回退（C31、C83）

- **類型**：TDD Slice
- **介面／seam**：F2 對局棋盤與回合；B2 moves/B3 sync 回應
- **意圖**：防止晚到收據或快照覆蓋同房已確認的新盤。
- **前置條件**：Fixture「小明已在欄 1 下一手」；從同房公開回應保留相鄰快照，按 UI 版號資料以舊 8、新 9 表示，分別對應 1 手及 B 下欄 2 後的 2 手。
- **輸入**：先讓頁面套新快照，再送達舊同步及舊落子回應，各獨立重跑；另重播 A 原落子，使舊棋步收據和最新 room 同回應抵達。
- **觀測通道**：每份回應抵達後立即讀畫面盤、手數、回合及欄控制。
- **預期輸出**：畫面保留新盤 2 手、輪 A；重播 A 的原操作只確認原手，畫面採最新 room。
- **必須不變**：同房 ID、已確認新盤及回合。
- **預期 Red**：畫面退成 1 手或恢復 B 的操作。
- **需求依據**：FR-004、FR-016、US1-4。來源見 OpenAPI 共同快照規則、UI §3.4/§5。

#### US1-FE-04 跨房晚到不得換房（C32）

- **類型**：TDD Slice
- **介面／seam**：F1/F2 房間及棋盤；B2/B3 回應
- **意圖**：防止舊房晚到回應覆蓋目前房。
- **前置條件**：環境「網路與雙頁」，同頁先在 R1 進入有棋房，保留一份其合法回應；經選單進入獨立新 R2，兩房盤不同。
- **輸入**：先讓 R2 已確認的一手可見，再送達先前保留的 R1 moves 或 sync 回應。
- **觀測通道**：收到舊回應後立即讀房碼、盤、手數、當前玩家。
- **預期輸出**：房碼、盤與回合均等於已套用的 R2。
- **必須不變**：目前房 ID 與可見盤、輪替。
- **預期 Red**：R1 房碼或 R1 棋步出現在 R2 畫面。
- **需求依據**：FR-004。來源見 OpenAPI 同房 revision、UI §3.4。

#### US1-FE-05 和局頁鎖盤（C28）

- **類型**：TDD Slice
- **介面／seam**：F2 終局；B2 moves
- **意圖**：防止和局後畫面仍可落子。
- **前置條件**：Fixture「小明先手空盤」；以 BE 滿盤和局的同一欄序重建前 41 手，原兩頁保留各自身分。
- **輸入**：B 在最後可用欄 7 下第 42 手。
- **觀測通道**：真雙頁結果、盤、操作控制。
- **預期輸出**：兩頁顯示「和局」、滿盤、所有欄不可操作。
- **必須不變**：前 41 顆棋及原房身份。
- **預期 Red**：有一頁顯示勝方或仍有可落子欄。
- **需求依據**：FR-006、US1-6。來源見 UI §4、OpenAPI GameSnapshot。

#### US1-FE-06 同機雙人可輪流行棋（C33）

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單及同機棋盤
- **意圖**：防止線上入口更新後無法繼續同機輪流。
- **前置條件**：環境「身分與抽籤」，首頁模式選單。
- **輸入**：按「同機雙人」，依次選欄 1、2。
- **觀測通道**：同機棋盤與回合區。
- **預期輸出**：兩手分屬紅黃、各在欄 1、2 底格，輪回首席。
- **必須不變**：第一手在第二手後仍在原格。
- **預期 Red**：第二手未落下或同一顏色連走兩次。
- **需求依據**：FR-017、US1-8。來源見 UI §3.3 O5、§4。

#### US1-FE-07 人機對戰可完成一輪（C33）

- **類型**：TDD Slice
- **介面／seam**：F1 模式選單及人機棋盤
- **意圖**：防止人機模式失去電腦輪次控制。
- **前置條件**：環境「身分與抽籤」，首頁模式選單；觀察各模式原回合。
- **輸入**：按「人機對戰」，在人類回合選欄 1；觀察電腦走棋期間及該次確認後。
- **觀測通道**：公開棋盤、席位、欄控制及手數。
- **預期輸出**：玩家與電腦各確認一手，電腦回合無法輸入，電腦一步確認後可再次由玩家操作。
- **必須不變**：玩家首手保留在欄 1；兩席識別固定。
- **預期 Red**：電腦回合仍可落子，或玩家走後一直沒有電腦的確認棋步。
- **需求依據**：FR-017、US1-8。來源見 UI §3.3 O5、§4。

#### US1-FE-08 線上桌遊外觀與欄可聚焦（C34）

- **類型**：TDD Slice
- **介面／seam**：F1/F2 線上對局
- **意圖**：防止線上棋盤偏離指定外觀或欄不可用鍵盤操作。
- **前置條件**：Fixture「小明已在欄 1 下一手」；B 再下欄 2，輪 A，盤上有紅黃棋且欄 3 有空。
- **輸入**：從 A 線上頁看盤，鍵盤移焦至欄 3。
- **觀測通道**：可見盤、計算後樣式、當前焦點與欄控制。
- **預期輸出**：背景 #0B1630；紅棋 #F76472、黃棋 #FFD15C；系統 sans-serif 字體堆疊；欄 3 可聚焦且具文字名稱。
- **必須不變**：移焦前後同盤、手數與回合。
- **預期 Red**：背景或棋色偏離指定值，或焦點無法到欄 3。
- **需求依據**：FR-018、US1-8。來源見 UI §2。

#### US1-FE-09 滿房表單顯示拒絕原因（C03）

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止滿房時顯示錯誤的入房原因。
- **前置條件**：Fixture「小明與小華的雙席房」；C 是第三個獨立頁。
- **輸入**：C 填「小美」及兩席房的實際房碼，按「加入房間」。
- **觀測通道**：C 表單錯誤區與原兩頁。
- **預期輸出**：顯示「房間已滿」，C 留在表單。
- **必須不變**：原兩位席位及準備狀態。
- **預期 Red**：顯示房碼無效或讓 C 進房。
- **需求依據**：FR-002、US1-2。來源見 UI §4～5。

#### US1-FE-10 未知房碼顯示拒絕原因（C04）

- **類型**：TDD Slice
- **介面／seam**：F1 加入房間
- **意圖**：防止查無房碼時顯示房滿提示。
- **前置條件**：環境「資料庫」，空庫，C 在入房表單。
- **輸入**：填「小美」和「K7M4PX」，按「加入房間」。
- **觀測通道**：C 表單錯誤區。
- **預期輸出**：顯示「找不到房間，或房碼已失效」。
- **必須不變**：原入房表單，未取得房內席位。
- **預期 Red**：顯示「房間已滿」或進房。
- **需求依據**：FR-002、US1-2。來源見 UI §4～5。

#### US1-FE-11 等候離場後原房可補位（C13）

- **類型**：TDD Slice
- **介面／seam**：F1/F3 等候房離開及加入
- **意圖**：防止換人後畫面仍顯示前一輪準備狀態。
- **前置條件**：Fixture「小明與小華的雙席房」，A 已準備。
- **輸入**：B 按「離開房間」。A 先觀察原房，再由 C 填「小美」及原碼按「加入房間」。
- **觀測通道**：A 畫面與 C 加入後的兩個房內頁。
- **預期輸出**：離場後 A 回到等待朋友加入且未準備；補位後 A/C 同房、兩席待準備。
- **必須不變**：A 身分及房碼。
- **預期 Red**：補位前 A 仍顯示已準備，或 C 看見已開局。
- **需求依據**：FR-007、US1-7。來源見 UI §3.2～3.3/§4。

#### US1-FE-12 空房舊碼顯示已失效（C14）

- **類型**：TDD Slice
- **介面／seam**：F1/F3 等候房離開及加入
- **意圖**：防止最後一席走後舊邀請仍可從表單使用。
- **前置條件**：Fixture「小明的等候房」。
- **輸入**：A 按「離開房間」。C 填「小美」和 A 的舊房碼，按「加入房間」。
- **觀測通道**：A 模式頁及 C 表單提示。
- **預期輸出**：A 回模式頁；C 留在表單並見「找不到房間，或房碼已失效」。
- **必須不變**：C 原房外身分。
- **預期 Red**：C 進入舊房。
- **需求依據**：FR-007、US1-7。來源見 UI §3.2、§4～5。

#### US1-FE-13 滿欄在畫面禁止選取（C20）

- **類型**：TDD Slice
- **介面／seam**：F2 欄控制
- **意圖**：防止已滿的欄仍顯示可操作。
- **前置條件**：Fixture「小明先手空盤」；交替下欄 3 六次，原兩頁已看到 6 手，輪 A。
- **輸入**：A 檢視欄 3 的控制與理由。
- **觀測通道**：A 欄位、狀態文字與盤。
- **預期輸出**：欄 3 不可選，有「這一欄已滿」，其他空欄仍可用。
- **必須不變**：原盤 6 手、輪 A。
- **預期 Red**：欄 3 仍可選或所有欄都無法選。
- **需求依據**：FR-005、US1-5。來源見 UI §4～5。


### US2 離線後在期限內續局

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 斷線後棋盤、原頁重整、離房確認 | F2/F3 | 等候、續局原席、裁定與鎖盤 | 哪個寫入者先提交 |
| POST sync、leave、moves | B2/B3 | 同一原 Bearer 授權、傳輸、拒絕與輸出狀態 | HTTP 啟動的排程可能先評估，凍結時間無法隔離它 |
| Store.sync／play／leave、Store.assessRooms(Clock) | D1～D3 | 無 HTTP context 的原 tokenHash 交易、單次時間評估、提交的棋步／勝方／期限 | 排程接線、畫面、獨立唯讀房況及已釋位成員的在線時間 |
| Store.savedGame／members／moves | D1～D3 | 取得已提交的棋局、有效席與最後在線；拒絕後仍可讀出意外副作用 | 成員釋位後的舊在線值、獨立持久 paused |
| OnlineRoom.evaluate／checkIn／play／resign／finish／snapshot | B2/B3 | 時間與棋局結果的領域計算 | 同等 Bearer、交易效果及寫入者 |

受時間干擾情境使用原身分和原輪次。只有 sync／checkIn 對應返回，領域 checkIn 只輔助對時；assessRooms 可評估同一結果但無發起玩家，不能替某個席位返回。類似地，領域 play、resign、finish 可計算結果，缺真持久化及資格檢查。Store 單獨執行提供交易歸因的待實作路徑，HTTP 同情境保留授權與畫面。C40、C46～C50、C54～C57、C60～C61、C63、C85 等請求，在首讀前不能由其他 sync、play、leave、POST messages、背景評估或其他頁先寫入。C51～C53、C81 的指定作者是直接呼叫 assessRooms。[Plan B3](project/specs/001-connect-four-online/plan.md) · [測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) · [領域宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/domain/OnlineRoom.java.txt) · [Store](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)

##### 資料庫 TDD Slice

#### US2-DB-01 進行中離開保存認輸（C36）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止有效玩家離房時只釋位而未提交認輸。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席最後在線 T0，執行時點 T1。
- **輸入**：A 以 O8 和原身分離開 R。
- **觀測通道**：leave 回傳及 savedGame/members 首讀。
- **預期輸出**：提交 resignation、勝方 B，A 已不在有效席，B 仍在。
- **必須不變**：G、原一手、B 的 T0 在線時間。
- **預期 Red**：A 已釋位但持久結果仍 in_progress。
- **需求依據**：FR-008、FR-010、FR-016、US2-1。來源見 OpenAPI leave、DBML D1/D2/D3。

#### US2-DB-02 暫停中有效離開保存認輸（C37）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止暫停時拒絕仍具資格的原席認輸。
- **前置條件**：Fixture「小明已在欄 1 下一手」，B 留 T0，A 在 T4 同步，T5 先完成獨立時間評估建立 paused，B 暫離且兩席皆未期滿。
- **輸入**：T5 由 A O8 離開。
- **觀測通道**：leave 與 savedGame/members 首讀。
- **預期輸出**：提交 resignation、勝方 B，A 退出，B 尚在。
- **必須不變**：G、原一手、B 的 T0 在線時間。
- **預期 Red**：仍 in_progress 或誤判為 timeout。
- **需求依據**：FR-008、FR-010、US2-1。來源見 OpenAPI leave、DBML D2/D3。

#### US2-DB-03 終局離開保留裁定（C38）

- **類型**：TDD Slice
- **介面／seam**：D1/D2 Store.leave / savedGame / members
- **意圖**：防止終局離場被改判成認輸。
- **前置條件**：Fixture「小明七手直連四」，兩席具會籍，時點 T1。
- **輸入**：A O8 離開。
- **觀測通道**：leave 及 savedGame/members 首讀。
- **預期輸出**：A 有效席解除；持久結果仍 connect_four，勝方 A。
- **必須不變**：G、7 手、先手、B 的席位。
- **預期 Red**：A 離場後勝方變 B 或結果變 resignation。
- **需求依據**：FR-016。來源見 OpenAPI leave、DBML 終局不可覆蓋。

#### US2-DB-04 短於五秒仍在線（C39）

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync / members / savedGame
- **意圖**：防止暫離門檻提前一微秒生效。
- **前置條件**：Fixture「小明先手空盤」；B 留 T0，A T4 同步。
- **輸入**：T4.999999 由當前玩家 A 同步。
- **觀測通道**：sync 回傳、members/savedGame 首讀。
- **預期輸出**：playing，B 仍在線，原回合 A 可下第 1 手；只有 A 的 lastSeenAt 更新為 T4.999999。
- **必須不變**：B 時間 T0、原空盤與結果。
- **預期 Red**：回傳 paused 或 B 暫離。
- **需求依據**：FR-009、FR-010、US2-2。來源見 OpenAPI sync、DBML 微秒門檻。

#### US2-DB-05 恰五秒同步暫停（C41）

- **類型**：TDD Slice
- **介面／seam**：D3 Store.sync / members / savedGame
- **意圖**：防止同步在恰五秒時仍當對手在線。
- **前置條件**：Fixture「小明已在欄 1 下一手」；A 留 T0，B T4 同步，輪 B。
- **輸入**：T5 由 B 同步。
- **觀測通道**：sync 回傳，members/savedGame 首讀。
- **預期輸出**：回傳 paused，A 暫離，仍未裁定，B 的時間為 T5。
- **必須不變**：A 時間 T0、原一手與應續走的 B 回合。
- **預期 Red**：回傳 playing 或空盤。
- **需求依據**：FR-009、FR-010、US2-2。來源見 OpenAPI sync、DBML D3。

#### US2-DB-06 恰五秒拒絕在線席落子（C40）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play / savedGame / members
- **意圖**：防止有效輪次的在線玩家在對手達五秒時仍能落子。
- **前置條件**：Fixture「小明已在欄 1 下一手」；A 留 T0，B T4 同步；跨至 T5 後沒有其他交易。
- **輸入**：T5 由 B Play(O8,G,2,2)。
- **觀測通道**：play 拒絕及 savedGame/members 首讀，不先同步。
- **預期輸出**：以暫停原因拒絕；庫內只有第一手，沒有終局。
- **必須不變**：原 G、第一手及 A=T0、B=T4 的時間。
- **預期 Red**：落到欄 2，或拒絕時 B 被續期到 T5。
- **需求依據**：FR-009、FR-010、US2-2。來源見 OpenAPI moves/sync、DBML D3。

#### US2-DB-07 到期前最後一微秒可續局（C42）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / savedGame / members
- **意圖**：防止仍具資格的原玩家提早逾期。
- **前置條件**：Fixture「小明已在欄 1 下一手」；A 留 T0，B 在 T29 同步保持在線。
- **輸入**：T29.999999 由 A 原憑證同步。
- **觀測通道**：sync 回傳及 members/savedGame 首讀。
- **預期輸出**：R、A、G 均為原值，playing，回合 B、下一手 2；A lastSeenAt=T29.999999。
- **必須不變**：B=T29，原一步與 in_progress。
- **預期 Red**：回逾時結果、分配新席，或 B 一併被續期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004。來源見 OpenAPI sync、DBML D2/D3。

#### US2-DB-08 兩席暫離只回一席仍等待（C43）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / members / savedGame
- **意圖**：防止一人的返回被計為雙方回來。
- **前置條件**：Fixture「小明已在欄 1 下一手」；A、B 皆留 T0，T5 皆暫離且未逾期。
- **輸入**：T5 由 A 同步；完成首讀後由 B 在相同時點同步。
- **觀測通道**：逐次 sync 回傳及各自 members/savedGame 首讀。
- **預期輸出**：第一次 paused，A=T5、B=T0；第二次 playing，兩席皆 T5，下一手仍 B 第 2 手。
- **必須不變**：原 R、G、第一手及未裁定結果。
- **預期 Red**：A 一回便 playing 或 B 在第一筆後被續期。
- **需求依據**：FR-009、FR-010。來源見 OpenAPI sync、DBML D3。

#### US2-DB-09 逾期來訪者同步時保存在線對手勝（C46）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / savedGame / members
- **意圖**：防止逾期原席同步悄悄續期。
- **前置條件**：Fixture「一席暫離」，A=T0、B=T29、已有一手，T30 尚無終局。
- **輸入**：A 原身分在 T30 同步。
- **觀測通道**：sync 回傳與 savedGame/members 首讀。
- **預期輸出**：回傳 finished、timeout、勝方 B；A 只能讀裁定；同一裁定已保存。
- **必須不變**：原第一手和兩席有效資料、A=T0、B=T29。
- **預期 Red**：A lastSeenAt 被寫 T30、結果仍未保存，或 A 獲勝。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync 共用規則、DBML D2/D3。

#### US2-DB-10 在線者同步時保存自己的逾時勝（C47）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / savedGame / members
- **意圖**：防止在線席同步只更新自身時間而漏掉對手到期裁定。
- **前置條件**：Fixture「一席暫離」，A=T0、B=T29、已有一手，T30 尚無終局。
- **輸入**：B 在 T30 同步。
- **觀測通道**：sync 回傳、savedGame/members 首讀。
- **預期輸出**：回傳 finished、timeout、勝方 B，持久結果一致。
- **必須不變**：A=T0，兩原席與第一手。
- **預期 Red**：回成功或終局快照，但 savedGame 還是 in_progress。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync、DBML D2/D3。

#### US2-DB-11 逾期原席等候時僅可讀（C48）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / members / savedGame
- **意圖**：防止逾期返回打破對手尚可重連的等待。
- **前置條件**：Fixture「兩席暫離」，A=T0、B=T10、已有一手，T30 尚未裁定。
- **輸入**：T30 由 A 原身分同步。
- **觀測通道**：sync 回傳、members/savedGame 首讀。
- **預期輸出**：回傳 paused；沒有裁定或新增棋步。操作資格以同情境 HTTP 的 canAct 取證。
- **必須不變**：兩席、G、第一手、A=T0、B=T10；保存的房況狀態見風險。
- **預期 Red**：A 獲續期，或已判 timeout。
- **需求依據**：FR-010、US2-4。來源見 OpenAPI sync、DBML D3。

#### US2-DB-12 具期限的暫離者返回時判勝（C49）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / savedGame / members
- **意圖**：防止合格的最後一席返回後仍卡在等待。
- **前置條件**：Fixture「兩席暫離」，A=T0、B=T10、已有一手，T30 尚未裁定。
- **輸入**：T30 由 B 原身分同步。
- **觀測通道**：sync 回傳、savedGame/members 首讀。
- **預期輸出**：回傳並持久保存 timeout、勝方 B，原 R/G/原席仍對應回來者。
- **必須不變**：A=T0、第一手與原會員。
- **預期 Red**：回傳仍 paused 或 timeout 只存在快照。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync、DBML D2/D3。

#### US2-DB-13 雙逾期同步保存作廢（C50）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.sync / savedGame / members
- **意圖**：防止第一個逾期來訪者被當成復活的勝方。
- **前置條件**：Fixture「兩席暫離」雙逾期組，A=B=T0、已有一手，T30 尚無裁定。
- **輸入**：T30 由 A 原身分同步。
- **觀測通道**：sync 回傳與 savedGame/members 首讀。
- **預期輸出**：回傳 finished、void、無勝方；結果持久讀回一致。操作資格由同情境 HTTP 取證。
- **必須不變**：原局、雙席、第一手、兩席時間均 T0。
- **預期 Red**：作廢有勝方，或 A 時間變 T30。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync、DBML D2/D3。

#### US2-DB-14 恰五秒定時評估保留棋步與期限（C81）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms / savedGame / members；B3 OnlineRoom.evaluate
- **意圖**：防止定時暫離評估誤動棋步或續期。
- **前置條件**：Fixture「一席暫離」T5 組，A=T0、B=T4、已有一手；無 HTTP context。
- **輸入**：時鐘置 T5，單獨 assessRooms 一次；領域 evaluate(T0,T4,T5) 用同一一手盤核對。
- **觀測通道**：定時交易後 savedGame/members 首讀；領域回傳。
- **預期輸出**：交易後仍只有原一手且未裁定，時間原值；領域狀態為 paused。
- **必須不變**：原 G、盤、A=T0、B=T4。
- **預期 Red**：定時後時間被寫成 T5或領域仍顯示 playing。
- **需求依據**：FR-009、FR-010。來源見 Plan B3、DBML D2/D3、領域宣告。

#### US2-DB-15 定時評估保存在線者勝（C51）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms / savedGame / members
- **意圖**：防止定時評估只計算逾時勝方卻漏交交易。
- **前置條件**：Fixture「一席暫離」T30 組，A=T0、B=T29、已有一手，沒有終局；無 HTTP context。
- **輸入**：T30 單獨 assessRooms 一次。
- **觀測通道**：savedGame/members 首讀。
- **預期輸出**：持久 timeout、勝方 B。
- **必須不變**：原盤、兩席與各自最後在線時間。
- **預期 Red**：交易後 savedGame 仍 in_progress。
- **需求依據**：FR-010、FR-015、US2-4。來源見 Plan B3、DBML D2/D3。

#### US2-DB-16 定時評估維持尚可返回者的等待（C52）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms / savedGame / members
- **意圖**：防止定時評估在對手仍暫離且可返回時提早裁定。
- **前置條件**：Fixture「兩席暫離」等待組，A=T0、B=T10、已有一手；無 HTTP context。
- **輸入**：T30 單獨 assessRooms 一次。
- **觀測通道**：savedGame/members 首讀。
- **預期輸出**：仍無裁定、勝方為空、無新棋步；持久房況的 paused 另列觀測限制。
- **必須不變**：原 G、第一手、雙席及時間。
- **預期 Red**：交易後出現 timeout 或期限被重設。
- **需求依據**：FR-010、US2-4。來源見 Plan B3、DBML D2/D3。

#### US2-DB-17 定時評估保存雙逾期作廢（C53）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms / savedGame / members
- **意圖**：防止排程評估任選一個逾期玩家當勝方。
- **前置條件**：Fixture「兩席暫離」雙逾期組，兩席 T0、已有一手；無 HTTP context。
- **輸入**：T30 單獨 assessRooms 一次。
- **觀測通道**：savedGame/members 首讀。
- **預期輸出**：已保存 void、無勝方、無新增棋步。
- **必須不變**：原 G、第一手、雙席及兩個 T0。
- **預期 Red**：仍未裁定或有勝方。
- **需求依據**：FR-010、FR-015、US2-4。來源見 Plan B3、DBML D2/D3。

#### US2-DB-18 逾期當前玩家落子觸發逾時裁定（C54）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.play / savedGame / members
- **意圖**：防止獨立交易出現「被拒絕但保存結果仍 in_progress，或新增第 1 手」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=T0、B=T29，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 Play(O8,G,1,2)。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：拒絕落子，首讀保存 timeout、勝方 B。
- **必須不變**：兩席仍在，原空盤及兩席在線時間。
- **預期 Red**：被拒絕但保存結果仍 in_progress，或新增第 1 手。
- **需求依據**：FR-005、FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-DB-19 在線當前玩家落子前保存逾時勝（C55）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.play / savedGame / members
- **意圖**：防止獨立交易出現「先新增第 2 手，或只回拒絕而未保存勝負」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手、輪 B，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 B 的原 tokenHash 提交 Play(O8,G,2,2)。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：拒絕落子，首讀保存 timeout、勝方 B。
- **必須不變**：兩席仍在，原一手及兩席在線時間。
- **預期 Red**：先新增第 2 手，或只回拒絕而未保存勝負。
- **需求依據**：FR-005、FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-DB-20 逾期原席離場不得釋位（C56）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止獨立交易出現「拒絕後 A 消失，或沒有保存 timeout」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 O8 離開。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：逾期拒絕且 A 未被釋位，首讀保存 timeout、勝方 B。
- **必須不變**：兩席身份、原一手及兩席在線時間。
- **預期 Red**：拒絕後 A 消失，或沒有保存 timeout。
- **需求依據**：FR-008、FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-DB-21 在線原席先逾時裁定再按終局離開（C57）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止獨立交易出現「裁成 A 因 B 認輸獲勝，或 B 未離場」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 B 的原 tokenHash 提交 O8 離開。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：B 按終局離開成功，首讀保存 timeout、勝方 B，只有 A 仍在有效席。
- **必須不變**：原第一手、A=T0 及 A 的席位。
- **預期 Red**：裁成 A 因 B 認輸獲勝，或 B 未離場。
- **需求依據**：FR-008、FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-DB-22 暫離但未逾期的玩家落子不算返回（C60）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.play / savedGame / members
- **意圖**：防止獨立交易出現「B 被續期或被認作返回而獲勝」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手、輪 B，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 B 的原 tokenHash 提交 Play(O8,G,2,2)。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：因暫停拒絕，首讀仍未裁定，無新增棋步。
- **必須不變**：原棋步、兩席身份及兩席在線時間。
- **預期 Red**：B 被續期或被認作返回而獲勝。
- **需求依據**：FR-009、FR-010。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-DB-23 暫離但未逾期的玩家可在等待中認輸（C61）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止獨立交易出現「先將 B 算成返回並判 B 逾時勝，或拒絕仍具資格的 B」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 B 的原 tokenHash 提交 O8 離開。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：按暫停認輸，保存 resignation、勝方 A，B 釋出有效席。
- **必須不變**：原一手、A 的席位與 T0。
- **預期 Red**：先將 B 算成返回並判 B 逾時勝，或拒絕仍具資格的 B。
- **需求依據**：FR-008、FR-010。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-DB-24a 雙逾期落子拒絕並先保存作廢（C63）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.play / savedGame / members
- **意圖**：防止獨立交易出現「新增一手或仍無作廢裁定」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=B=T0，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 Play(O8,G,1,2)。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：拒絕本手並保存 void、無勝方。
- **必須不變**：雙席、原空盤、雙席在線時間。
- **預期 Red**：新增一手或仍無作廢裁定。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-DB-24b 雙逾期離場拒絕並先保存作廢（C63）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止獨立交易出現「釋位，或回拒絕後沒有保存作廢」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=B=T0，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 O8 離開。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：離場拒絕並保存 void、無勝方。
- **必須不變**：原一手、原兩席、雙席在線時間。
- **預期 Red**：釋位，或回拒絕後沒有保存作廢。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-DB-25a 等待中的逾期席無法落子（C85）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.play / savedGame / members
- **意圖**：防止獨立交易出現「A 被續期、落子或先行裁定」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=T0、B=T10，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 Play(O8,G,1,2)。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：拒絕已逾期 A 的有效輪次，仍未裁定且沒有新棋步。
- **必須不變**：原兩席、原空盤及兩個在線時間。
- **預期 Red**：A 被續期、落子或先行裁定。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-DB-25b 等待中的逾期席無法離場（C85）

- **類型**：TDD Slice
- **介面／seam**：D1/D2/D3 Store.leave / savedGame / members
- **意圖**：防止獨立交易出現「A 被釋位或已有終局」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；建立時間後至目標交易之間無 HTTP context 或其他寫入者。
- **輸入**：T30 由 A 的原 tokenHash 提交 O8 離開。
- **觀測通道**：目標方法回傳或拒絕，接著 savedGame/members 首讀；這之前不得執行 assessRooms 或 sync。
- **預期輸出**：拒絕 A 離開，保留原會籍且仍未裁定。
- **必須不變**：兩席、原一手及兩個在線時間。
- **預期 Red**：A 被釋位或已有終局。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-DB-27 時間推進不覆蓋已確認終局（C65、C84）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.assessRooms / sync / savedGame / members
- **意圖**：防止在線規則覆寫較早提交的終局。
- **前置條件**：Fixture「小明七手直連四」，另用獨立房各先確認 C36 認輸及 C51 timeout；保存首個終局結果，保留仍有會籍的原身分。
- **輸入**：先讀到原終局，再推至 T60；單獨 assessRooms，首讀後讓仍具會籍且已逾期的原席同步，再首讀。
- **觀測通道**：兩次 savedGame/members，以及 sync 回傳。
- **預期輸出**：兩個觀察點均只有原終局，原勝方不變；返回無法續期。時間先到而尚無終局的命令路徑見 C54～C57。
- **必須不變**：原盤、G、結果、勝方與仍在房的兩個或一個原期限。
- **預期 Red**：評估或逾期同步將存檔改成 void 或改勝方。
- **需求依據**：FR-010、FR-015、FR-016。來源見 OpenAPI 共同規則/sync、Plan B3、DBML 終態。

#### US2-DB-28 合法落子不續期（C66）

- **類型**：TDD Slice
- **介面／seam**：D2/D3 Store.play / savedGame / members
- **意圖**：防止成功移動順便更新玩家在線時間。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席最后在線 T0，輪 B。
- **輸入**：時鐘 T4，B Play(O8,G,2,2)。
- **觀測通道**：play 回傳、savedGame/members 首讀。
- **預期輸出**：合法確認第 2 手欄 2、輪 A。
- **必須不變**：兩席 lastSeenAt 均 T0，第一手及進行中結果保留。
- **預期 Red**：正確落子但 B 的時間變成 T4。
- **需求依據**：FR-010。來源見 OpenAPI moves/sync、DBML D3。

##### 後端 TDD Slice

#### US2-BE-01 進行中離開的 HTTP 結果（C36）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave/sync；D2 savedGame；F3 提示
- **意圖**：防止原席確認離場後對手仍看不到認輸結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席 T0，時點 T1。
- **輸入**：A 點「離開房間」，確認「離開將判為認輸」，送 O8；讀保存結果後 B 同步。
- **觀測通道**：離開 200、savedGame 首讀、對手同步及畫面。
- **預期輸出**：resignation、B 勝；B 頁顯示「小華獲勝。小明已認輸」，欄鎖住。
- **必須不變**：原 G 及第一手。
- **預期 Red**：離場 200，對手仍在可操作盤。
- **需求依據**：FR-008、US2-1。來源見 OpenAPI leave/sync、UI §4。

#### US2-BE-02 暫停且有資格仍可認輸（C37）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2 savedGame
- **意圖**：防止 HTTP 將暫停誤當成全面禁止具資格席位離開。
- **前置條件**：Fixture「小明已在欄 1 下一手」；B=T0，T5 由 A 同步確認 paused，A=T5，兩席皆未到期。
- **輸入**：A 用原 Bearer O8 離場。
- **觀測通道**：HTTP 及 savedGame/members 首讀。
- **預期輸出**：200，保存 resignation、勝方 B，A 釋位。
- **必須不變**：第一手、原 G、B 的在線時間 T0。
- **預期 Red**：回 403 或已退出但仍未裁定。
- **需求依據**：FR-008、FR-010。來源見 OpenAPI leave、DBML D2/D3。

#### US2-BE-03 已終局仍可離場（C38）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2 savedGame；F3 離開
- **意圖**：防止離房操作把已定終局改成另一個勝方。
- **前置條件**：Fixture「小明七手直連四」，A 仍具會籍。
- **輸入**：T1 A 點「離開房間」，以原憑證離開 O8。
- **觀測通道**：HTTP、畫面退出、savedGame 首讀。
- **預期輸出**：200 並離開房間；保存結果仍 A 連四獲勝。
- **必須不變**：原 G 及 7 手。
- **預期 Red**：回 200 但勝方改 B。
- **需求依據**：FR-016。來源見 OpenAPI leave、UI §3.2。

#### US2-BE-04 門檻前同步維持可行棋（C39）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D3 members
- **意圖**：防止 HTTP 提前宣告對手暫離。
- **前置條件**：Fixture「小明先手空盤」，A=T4、B=T0，輪 A。
- **輸入**：T4.999999 由 A 原 Bearer 同步。
- **觀測通道**：HTTP 回應及 members 首讀。
- **預期輸出**：200，status=playing、B presence=online，還輪 A。
- **必須不變**：B=T0、原空盤與結果。
- **預期 Red**：回 paused 或 B 已 away。
- **需求依據**：FR-009、US2-2。來源見 OpenAPI sync/RoomSnapshot。

#### US2-BE-05 門檻上有效手因暫停拒絕（C40）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有效在線手在暫離瞬間經 HTTP 落盤。
- **前置條件**：Fixture「一席暫離」T5 組，A=T0、B=T4，已有一手、輪 B。
- **輸入**：B 原 Bearer 送 Play(O8,G,2,2)。
- **觀測通道**：HTTP、savedGame/members 首讀，之後才恢復同步。
- **預期輸出**：409 GAME_PAUSED，持久無第 2 手。
- **必須不變**：原一手、未裁定、A=T0 及 B=T4。
- **預期 Red**：HTTP 拒絕但持久多一手，或 B 被續期。
- **需求依據**：FR-009、FR-010、US2-2。來源見 OpenAPI moves/sync。

#### US2-BE-06 恰五秒同步與畫面等待（C41）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync、F3 等待重連；D2/D3 savedGame/members
- **意圖**：防止同步或畫面漏掉五秒暫停。
- **前置條件**：Fixture「一席暫離」T5 組，A=T0、B=T4、已有一手。
- **輸入**：T5 只放行 B 一次同步。
- **觀測通道**：200 回應、首讀、B 頁棋盤。
- **預期輸出**：paused、A presence=away、顯示「等待重連」且欄鎖定，原一手留存。
- **必須不變**：A=T0、原盤及結果。
- **預期 Red**：畫面仍可落子、A 仍標在線或盤面清空。
- **需求依據**：FR-009、US2-2。來源見 OpenAPI sync、UI §4。

#### US2-BE-07 原身分期限內續局（C42）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止 HTTP 返回變成新席位或新局。
- **前置條件**：Fixture「一席暫離」；A=T0、B=T29、原一手，測試時點在期限前一微秒。
- **輸入**：T29.999999 由 A 原 Bearer 同步。
- **觀測通道**：HTTP、savedGame/members 首讀。
- **預期輸出**：200，原 R、youMemberId=A、G、playing、輪 B 第 2 手，A 新時間等於 T29.999999。
- **必須不變**：B=T29、第一手、原結果。
- **預期 Red**：200 但分配新席、換局或回逾期。
- **需求依據**：FR-010、FR-011、FR-015、US2-3、SC-004。來源見 OpenAPI sync/RoomSnapshot。

#### US2-BE-08 先回一席仍等待第二席（C43）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止一個原憑證可同時替兩席確認在線。
- **前置條件**：Fixture「兩席暫離」皆未期滿組，兩席 T0、已有一手。
- **輸入**：T5 先送 A 原 Bearer sync，首讀後才送 B 的 sync。
- **觀測通道**：兩筆 HTTP 及各筆後 members/savedGame。
- **預期輸出**：第一個 200 paused，只有 A=T5；第二個 200 playing、B=T5，原回合恢復。
- **必須不變**：兩席、第一手及原結果。
- **預期 Red**：A 的同步已恢復對局或替 B 續期。
- **需求依據**：FR-009、FR-010。來源見 OpenAPI sync、DBML D3。

#### US2-BE-09 同庫重啟沿用原期限與原席（C44）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync，F3 原頁重整；D2/D3 savedGame/members
- **意圖**：防止重啟重新初始化期限或遺失一手。
- **前置條件**：Fixture「小明已在欄 1 下一手」；A=T0，B=T24；保持 A 原頁離線。
- **輸入**：在 T25 停啟服務但保留同一容器。首讀時間與棋局後，於 T29 由 B 保持在線，T29.999999 讓 A 原頁重整後同步。
- **觀測通道**：重啟後首次 members/savedGame、HTTP 和原頁。
- **預期輸出**：重啟首讀仍是 A=T0、B=T24、原 G/一手；A 返回後原房、原席、同局，輪 B。
- **必須不變**：重啟前後第一手、G 與原身分，A 的在線時間只在成功返回後改變。
- **預期 Red**：重啟立即重設 A 時間或原頁收到空盤。
- **需求依據**：FR-011、FR-015、US2-3、SC-004。來源見 OpenAPI sync、研究 §4。

#### US2-BE-10 房碼不能接管暫離原席（C45）

- **類型**：TDD Slice
- **介面／seam**：B1 POST join、B3 POST sync；F1/F3
- **意圖**：防止訪客憑房碼接管原席或讀房。
- **前置條件**：Fixture「一席暫離」T5 組，A 暫離但仍保留原席，C 只知實際房碼；同步以測試端已知的 R 證明即使猜中資源也無授權。
- **輸入**：C O8 以「小美」與房碼加入；再用 C 原 Bearer sync R。
- **觀測通道**：兩份 HTTP、members、C 頁畫面。
- **預期輸出**：加入 409 ROOM_UNAVAILABLE，sync 403 ROOM_FORBIDDEN，C 無房況。
- **必須不變**：A/B 原有效席與盤。
- **預期 Red**：C 得到 A 的席或收到房況。
- **需求依據**：FR-011、FR-016、US2-3。來源見 OpenAPI join/sync、UI §3.4/§5。

#### US2-BE-11 同步期限分支 C46 的 HTTP 表現（C46）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止原憑證同步時發生「已逾期 A 取得操作權或持久結果遺漏」。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A=T0、B=T29、T30，A 已逾期而 B 在線；其他頁保持閉鎖，背景評估可能先執行。
- **輸入**：T30 用 A 的原 Bearer POST R/sync。
- **觀測通道**：HTTP 及 savedGame/members 首讀，歸因沿用同情境 DB 案。
- **預期輸出**：200、原 R/G、finished、timeout，勝方 B，canAct=false；需要裁定時首讀須有相同持久結果。
- **必須不變**：A=T0、B=T29、已確認第一手與原席。
- **預期 Red**：已逾期 A 取得操作權或持久結果遺漏。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync/共同期限、DBML D2/D3。

#### US2-BE-12 同步期限分支 C47 的 HTTP 表現（C47）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止原憑證同步時發生「只更新 B 時間而漏保存 timeout」。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A=T0、B=T29、T30，A 已逾期而 B 在線；其他頁保持閉鎖，背景評估可能先執行。
- **輸入**：T30 用 B 的原 Bearer POST R/sync。
- **觀測通道**：HTTP 及 savedGame/members 首讀，歸因沿用同情境 DB 案。
- **預期輸出**：200、原 R/G、finished、timeout，勝方 B；需要裁定時首讀須有相同持久結果。
- **必須不變**：A=T0、已確認第一手與原席。
- **預期 Red**：只更新 B 時間而漏保存 timeout。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync/共同期限、DBML D2/D3。

#### US2-BE-13 同步期限分支 C48 的 HTTP 表現（C48）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止原憑證同步時發生「允許 A 操作或提早判勝」。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A=T0、B=T10、T30，A 已逾期而 B 仍在期限內且暫離；其他頁保持閉鎖，背景評估可能先執行。
- **輸入**：T30 用 A 的原 Bearer POST R/sync。
- **觀測通道**：HTTP 及 savedGame/members 首讀，歸因沿用同情境 DB 案。
- **預期輸出**：200、原 R/G、paused、canAct=false，沒有裁定；需要裁定時首讀須有相同持久結果。
- **必須不變**：A=T0、B=T10、已確認第一手與原席。
- **預期 Red**：允許 A 操作或提早判勝。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync/共同期限、DBML D2/D3。

#### US2-BE-14 同步期限分支 C49 的 HTTP 表現（C49）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止原憑證同步時發生「B 回來後仍等待或欠缺已保存的結果」。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A=T0、B=T10、T30，A 已逾期而 B 仍在期限內且暫離；其他頁保持閉鎖，背景評估可能先執行。
- **輸入**：T30 用 B 的原 Bearer POST R/sync。
- **觀測通道**：HTTP 及 savedGame/members 首讀，歸因沿用同情境 DB 案。
- **預期輸出**：200、原 R/G、finished、timeout，勝方 B；需要裁定時首讀須有相同持久結果。
- **必須不變**：A=T0、已確認第一手與原席。
- **預期 Red**：B 回來後仍等待或欠缺已保存的結果。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync/共同期限、DBML D2/D3。

#### US2-BE-15 同步期限分支 C50 的 HTTP 表現（C50）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；D2/D3 savedGame/members
- **意圖**：防止原憑證同步時發生「逾期返回變成勝方或作廢未保存」。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A=B=T0、T30，兩席皆逾期；其他頁保持閉鎖，背景評估可能先執行。
- **輸入**：T30 用 A 的原 Bearer POST R/sync。
- **觀測通道**：HTTP 及 savedGame/members 首讀，歸因沿用同情境 DB 案。
- **預期輸出**：200、原 R/G、finished、void、勝方空、canAct=false；需要裁定時首讀須有相同持久結果。
- **必須不變**：兩席時間均 T0、已確認第一手與原席。
- **預期 Red**：逾期返回變成勝方或作廢未保存。
- **需求依據**：FR-010、FR-015、US2-4。來源見 OpenAPI sync/共同期限、DBML D2/D3。

#### US2-BE-16 HTTP 已確認落子不續期（C66）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止 HTTP 成功落子接線額外寫在線時間。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席 T0，時點 T4。
- **輸入**：B 原 Bearer 送 Play(O8,G,2,2)。
- **觀測通道**：200 收據、savedGame/members 首讀。
- **預期輸出**：合法第 2 手，輪 A，兩席時間仍 T0。
- **必須不變**：原 G、第一手與 in_progress。
- **預期 Red**：回應及棋步正確但 B 的時間變 T4。
- **需求依據**：FR-010。來源見 OpenAPI moves/sync、DBML D3。

#### US2-BE-17 先完成的終局命令決定結果（C79）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves、B3 POST leave；D2 savedGame
- **意圖**：防止後到命令覆寫已提交的終局。
- **前置條件**：Fixture「小明先手空盤」；依 `1,2,1,2,1,2` 完成 6 手，A 待下；兩席在線，時鐘 T1。
- **輸入**：獨立組一 A Play(O8,G,7,1) 完成且首讀後，B O9 離開；組二 B O9 離開完成且首讀後，A 送同一合法欄與輪次的 Play(O8,G,7,1)。
- **觀測通道**：每次保存後立即 savedGame 及 HTTP 回應。
- **預期輸出**：組一後續離開按終局退出，A 勝 connect_four、7 手；組二 A 勝 resignation、6 手，落子拒絕。
- **必須不變**：兩組各自第一項已提交的結果、勝方和棋步於第二筆後相等。
- **預期 Red**：組一改為 resignation，或組二追加第 7 手。
- **需求依據**：FR-006、FR-008、FR-016。來源見 OpenAPI moves/leave 共同規則、DBML 唯一終局。

#### US2-BE-18 逾期當前玩家落子觸發逾時裁定的 HTTP 表現（C54）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「被拒絕但保存結果仍 in_progress，或新增第 1 手」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=T0、B=T29，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 Play(O8,G,1,2)；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：逾期身份拒絕，403 RECONNECT_EXPIRED；拒絕落子，首讀保存 timeout、勝方 B。
- **必須不變**：兩席仍在，原空盤及兩席在線時間。
- **預期 Red**：被拒絕但保存結果仍 in_progress，或新增第 1 手。
- **需求依據**：FR-005、FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-BE-19 在線當前玩家落子前保存逾時勝的 HTTP 表現（C55）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「先新增第 2 手，或只回拒絕而未保存勝負」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手、輪 B，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 B 原 Bearer 提交 Play(O8,G,2,2)；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：因棋局已裁定而拒絕有效輪次的命令；拒絕落子，首讀保存 timeout、勝方 B。
- **必須不變**：兩席仍在，原一手及兩席在線時間。
- **預期 Red**：先新增第 2 手，或只回拒絕而未保存勝負。
- **需求依據**：FR-005、FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-BE-20 逾期原席離場不得釋位的 HTTP 表現（C56）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「拒絕後 A 消失，或沒有保存 timeout」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 O8 離開；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：403 RECONNECT_EXPIRED；逾期拒絕且 A 未被釋位，首讀保存 timeout、勝方 B。
- **必須不變**：兩席身份、原一手及兩席在線時間。
- **預期 Red**：拒絕後 A 消失，或沒有保存 timeout。
- **需求依據**：FR-008、FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-BE-21 在線原席先逾時裁定再按終局離開的 HTTP 表現（C57）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「裁成 A 因 B 認輸獲勝，或 B 未離場」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T29，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 B 原 Bearer 提交 O8 離開；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：200 且按終局退出；B 按終局離開成功，首讀保存 timeout、勝方 B，只有 A 仍在有效席。
- **必須不變**：原第一手、A=T0 及 A 的席位。
- **預期 Red**：裁成 A 因 B 認輸獲勝，或 B 未離場。
- **需求依據**：FR-008、FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-BE-22 暫離但未逾期的玩家落子不算返回的 HTTP 表現（C60）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「B 被續期或被認作返回而獲勝」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手、輪 B，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 B 原 Bearer 提交 Play(O8,G,2,2)；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：409 GAME_PAUSED；因暫停拒絕，首讀仍未裁定，無新增棋步。
- **必須不變**：原棋步、兩席身份及兩席在線時間。
- **預期 Red**：B 被續期或被認作返回而獲勝。
- **需求依據**：FR-009、FR-010。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-BE-23 暫離但未逾期的玩家可在等待中認輸的 HTTP 表現（C61）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「先將 B 算成返回並判 B 逾時勝，或拒絕仍具資格的 B」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 B 原 Bearer 提交 O8 離開；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：200；按暫停認輸，保存 resignation、勝方 A，B 釋出有效席。
- **必須不變**：原一手、A 的席位與 T0。
- **預期 Red**：先將 B 算成返回並判 B 逾時勝，或拒絕仍具資格的 B。
- **需求依據**：FR-008、FR-010。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-BE-24a 雙逾期落子拒絕並先保存作廢的 HTTP 表現（C63）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「新增一手或仍無作廢裁定」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=B=T0，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 Play(O8,G,1,2)；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：拒絕逾期席的操作；拒絕本手並保存 void、無勝方。
- **必須不變**：雙席、原空盤、雙席在線時間。
- **預期 Red**：新增一手或仍無作廢裁定。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-BE-24b 雙逾期離場拒絕並先保存作廢的 HTTP 表現（C63）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「釋位，或回拒絕後沒有保存作廢」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=B=T0，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 O8 離開；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：拒絕逾期席的操作；離場拒絕並保存 void、無勝方。
- **必須不變**：原一手、原兩席、雙席在線時間。
- **預期 Red**：釋位，或回拒絕後沒有保存作廢。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

#### US2-BE-25a 等待中的逾期席無法落子的 HTTP 表現（C85）

- **類型**：TDD Slice
- **介面／seam**：B2 POST moves；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「A 被續期、落子或先行裁定」的結果。
- **前置條件**：Fixture「小明先手空盤」及環境「時間」；A=T0、B=T10，T30、空盤、輪 A，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 Play(O8,G,1,2)；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕已逾期 A 的有效輪次，仍未裁定且沒有新棋步。
- **必須不變**：原兩席、原空盤及兩個在線時間。
- **預期 Red**：A 被續期、落子或先行裁定。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 moves、DBML D1/D2/D3。

#### US2-BE-25b 等待中的逾期席無法離場的 HTTP 表現（C85）

- **類型**：TDD Slice
- **介面／seam**：B3 POST leave；D2/D3 savedGame/members
- **意圖**：防止有權原憑證的期限命令呈現「A 被釋位或已有終局」的結果。
- **前置條件**：Fixture「小明已在欄 1 下一手」及環境「時間」；A=T0、B=T10，T30、已有一手，兩席仍有原會籍且基準結果 in_progress；其他頁暫無命令，背景評估仍可能執行。
- **輸入**：T30 由 A 原 Bearer 提交 O8 離開；回應後先唯讀，之後才同步取得畫面狀態。
- **觀測通道**：HTTP 回應、savedGame/members 首讀；命令歸因使用同情境的 DB 案。
- **預期輸出**：403 RECONNECT_EXPIRED；拒絕 A 離開，保留原會籍且仍未裁定。
- **必須不變**：兩席、原一手及兩個在線時間。
- **預期 Red**：A 被釋位或已有終局。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共同期限及 leave、DBML D1/D2/D3。

##### Acceptance Journey

#### US2-AJ-01 原頁期限內恢復，逾期保留裁定（C64）

- **類型**：Acceptance Journey
- **介面／seam**：F2/F3 真實雙頁，B3 sync。
- **意圖**：防止暫離玩家在期限內失去原盤，或逾期仍能繼續原局。
- **前置條件**：兩組獨立 Fixture「小明已在欄 1 下一手」；原 A、B 頁分別保留身分。B 最後在線 T0，輪 B。
- **輸入**：
  1. 重建各自房的同一首手；隔離 B 頁，A 在 T4 同步，跨至 T5 後只放行 A 同步。
  2. 期限內組讓 A 在 T29 同步，T29.999999 恢復 B 網路並重整同一頁，放行 B 同步及 A 的後續確認。
  3. 逾期組另由 A 在 T29 同步，T30 讓 A 取得裁定，再恢復 B 的原頁讀取。
- **觀測通道**：原分頁房、席、棋盤、回合、欄控制、提示及 sync 回應。交易生效順序以已完成的請求與時間控制為準。
- **預期輸出**：
  1. T5 的 A 頁顯示「等待重連」，保留欄 1 的第一手，棋盤鎖住。
  2. B 恢復原席、原 R/G、第一手及 B 的第 2 手回合。兩頁同盤，只有 B 的非滿欄可用。
  3. T30 結果 timeout、A 勝。A 頁顯示「小明獲勝。對手重連已逾時」，B 返回仍看到同一裁定，canAct=false，兩頁鎖盤。
- **必須不變**：每組的原 R/G、原兩人身份及已確認的第一手。
- **預期 Red**：期限內回來是新局或新席，或逾期後有任一頁可落子。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4。來源見規格 Independent Test、OpenAPI sync、UI §3.4/§4。

##### 前端 TDD Slice

#### US2-FE-01 主動離房的認輸提示與鎖盤（C36）

- **類型**：TDD Slice
- **介面／seam**：F3 離開房間；F2 結果
- **意圖**：防止對手沒有看見主動離房的既定裁定。
- **前置條件**：Fixture「小明已在欄 1 下一手」，T1 兩席仍在線。
- **輸入**：A 點「離開房間」，確認「離開將判為認輸」。
- **觀測通道**：A 退出與 B 同步後的畫面。
- **預期輸出**：B 顯示「小華獲勝。小明已認輸」，欄均鎖定；A 退出房。
- **必須不變**：原一手在 B 盤上仍可見。
- **預期 Red**：B 還能落子或顯示等候重連。
- **需求依據**：FR-008、US2-1。來源見 UI §3.3、§4。

#### US2-FE-02 終局離開維持對手所見裁定（C38）

- **類型**：TDD Slice
- **介面／seam**：F3 離開、F2 結果
- **意圖**：防止離場後剩餘原席見到改判結果。
- **前置條件**：Fixture「小明七手直連四」，T1 兩席仍具會籍。
- **輸入**：A 從終局選「離開房間」。
- **觀測通道**：A 返回畫面、B 原房終局。
- **預期輸出**：A 回模式選單；B 仍顯示「小明獲勝」、棋盤鎖定。
- **必須不變**：B 畫面原 7 手及勝方。
- **預期 Red**：B 改看自己勝或仍可落子。
- **需求依據**：FR-016。來源見 UI §3.2/§4、OpenAPI leave。

#### US2-FE-03 同庫重啟後原頁回到原座位（C44）

- **類型**：TDD Slice
- **介面／seam**：F3 原頁重整／B3 sync
- **意圖**：防止重啟後原頁被送回模式入口或得到新座。
- **前置條件**：Fixture「小明已在欄 1 下一手」；同 C44 後端時點，A=T0，B 最後在線先為 T24。
- **輸入**：T25 重啟服務，B 在 T29 同步；A 於 T29.999999 重整原頁。
- **觀測通道**：A 原頁房碼、席位、盤、手數、回合。
- **預期輸出**：A 回原房原席，棋盤一手，顯示等待小華落下一手。
- **必須不變**：原房、原有效座位與欄 1 底格。
- **預期 Red**：原頁要求重新入房，或顯示 0 手。
- **需求依據**：FR-011、FR-015、US2-3、SC-004。來源見 UI §3.4/§4、OpenAPI sync。


### US3 在同一房間交換訊息

#### Seams

| 公開 seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| 聊天輸入、訊息清單、原頁重整 | F4/F3 | 草稿與錯誤、跨頁原順序、純文字及原身分恢復 | 提交與期限的寫入者 |
| POST messages、GET messages（真庫） | B4/D4 | 內容邊界、房內授權、原發訊者、順序、重播及重啟讀回 | 獨立呼叫聊天交易或排除 HTTP 排程 |
| POST sync、Store.savedGame／members | B3/D2/D3 | 同步授權與重整、讀出原盤、持久裁定和在線時間副作用 | sync 會寫入或裁定，不能作首個無副作用的證據 |

訊息寫入只有 OpenAPI 的 POST 宣告提供。GET 只能取證，sync 可能續期或裁定，Store.assessRooms、具資格的其他命令與其他分頁亦可能先裁定。所有聊天期限例先讀 GET 及 Store 的聲明結果，保留原 HTTP 的業務與授權；歸因限制見風險。[OpenAPI messages/sync](project/specs/001-connect-four-online/contracts/openapi.yaml) · [Store 宣告](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt)

##### 資料庫 TDD Slice

#### US3-DB-01 真庫原訊息可讀回（C67）

- **類型**：TDD Slice
- **介面／seam**：D4／B4 POST/GET messages
- **意圖**：防止訊息確認後未提交房內訊息。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席有效且未到門檻。
- **輸入**：A 送 Msg(O6,"你好")，再由 B GET，留存首筆清單作「已保存房內訊息」。
- **觀測通道**：POST 回應與獨立 GET 首讀。
- **預期輸出**：200，房內首筆序號 1、senderMemberId=A、暱稱小明、原文「你好」。
- **必須不變**：原盤與 B 的第 2 手輪次。
- **預期 Red**：POST 成功而 GET 是空清單或作者不符。
- **需求依據**：FR-012、FR-015。來源見 OpenAPI messages/Message、DBML D4。

#### US3-DB-02 真庫訊息重播原序號（C72、C80）

- **類型**：TDD Slice
- **介面／seam**：D4／B4 POST/GET messages
- **意圖**：防止訊息重送寫入第二筆。
- **前置條件**：Fixture「小明已在欄 1 下一手」，聊天室起始空。
- **輸入**：A Msg(O6,"你好") 首次確認後隔離原回應並重送；另一組同時送兩份同一命令。
- **觀測通道**：兩份 HTTP 收據及 B GET。
- **預期輸出**：原收據相同、訊息序號均 1；清單只有該筆。
- **必須不變**：提交後原訊息作者、內容、序號及原盤。
- **預期 Red**：有第 2 筆「你好」，或重送序號不同。
- **需求依據**：FR-016。來源見 OpenAPI messages/Receipt、DBML D4。

#### US3-DB-03 並行聊天在兩席具一致順序（C73）

- **類型**：TDD Slice
- **介面／seam**：D4／B4 POST/GET messages
- **意圖**：防止兩個平行訊息競爭同一序號。
- **前置條件**：Fixture「小明已在欄 1 下一手」，聊天室起始空。
- **輸入**：同時放行 A Msg(O6,"你好") 與 B Msg(O7,"換你")，完成兩份回應後各自 GET。
- **觀測通道**：兩份原收據、兩席 GET。
- **預期輸出**：兩筆皆成功；序號 1、2 各出現一次，原發訊者和文字配對正確，兩席讀回順序完全相同。
- **必須不變**：原棋局與 B 的輪次。
- **預期 Red**：少一筆、兩筆同序號，或兩席排序相反。
- **需求依據**：FR-012、FR-016。來源見 OpenAPI messages/MessageList、DBML D4。

#### US3-DB-04 同庫重啟保留終局與訊息（C77）

- **類型**：TDD Slice
- **介面／seam**：D4／B4 GET messages，D1/D2/D3 members/savedGame、B3 sync、F3/F4 原頁
- **意圖**：防止重啟後原席讀到重排或失去作者的訊息。
- **前置條件**：Fixture「小明七手直連四」，兩席有效，依「已保存房內訊息」由 A 發「你好」，B 再發 Msg(O7,"換你")，在 T1 前記錄房、席、棋局、結果與兩筆訊息。
- **輸入**：T1 停啟服務，同一資料庫。先讀 members、savedGame、兩席 GET，才從 A 原頁重整同步。
- **觀測通道**：首讀、HTTP 回應、原頁的盤、結果與訊息列表。
- **預期輸出**：原 R、席位、G、7 手、connect_four 及勝方 A 均一致；GET 和重整頁保留先小明「你好」、後小華「換你」與原序號。
- **必須不變**：原席、棋步、終局、訊息作者／文字／序號。
- **預期 Red**：服務重啟後漏訊、順序變更、發訊者或終局丟失。
- **需求依據**：FR-015、SC-004。來源見 OpenAPI sync/messages、DBML D1～D4、研究 §4。

##### 後端 TDD Slice

#### US3-BE-01 房外讀訊息拒絕（C68）

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages；D4
- **意圖**：防止僅有房碼的訪客讀取房內資料。
- **前置條件**：Fixture「已保存房內訊息」，另有房外原憑證 C。
- **輸入**：C 用自己的 Bearer 對 R/messages GET；B 以原憑證 GET 對照。
- **觀測通道**：房外錯誤回應及房內唯讀清單。
- **預期輸出**：C 403 ROOM_FORBIDDEN，回應不含房間或任何訊息；B 仍可讀原訊息。
- **必須不變**：原訊息及順序。
- **預期 Red**：C 的回應或頁有一筆「你好」。
- **需求依據**：FR-013、FR-016、US3-2、SC-005。來源見 OpenAPI GET messages、UI §4/§5。

#### US3-BE-02 房外發訊息拒絕（C68）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止房外憑證向內新增訊息。
- **前置條件**：Fixture「已保存房內訊息」，C 只持房碼與自己的憑證。
- **輸入**：C 向 R 送 Msg(O8,"房外訊息")。
- **觀測通道**：錯誤回應與 B 的 GET 首讀。
- **預期輸出**：403 ROOM_FORBIDDEN，無房況或訊息外洩。
- **必須不變**：B GET 仍只含原一筆。
- **預期 Red**：C 回成功，或首讀新增「房外訊息」。
- **需求依據**：FR-013、FR-016、US3-2。來源見 OpenAPI POST messages、GET MessageList。

#### US3-BE-03 房外同步不能旁讀聊天（C68）

- **類型**：TDD Slice
- **介面／seam**：B3 POST sync；B4 GET messages
- **意圖**：防止房外憑證繞過訊息讀取限制取得 room.messages。
- **前置條件**：Fixture「已保存房內訊息」，C 有正規訪客身分但無本房會員。
- **輸入**：C 自己的 Bearer 同步 R，B 再 GET R/messages 對照。
- **觀測通道**：錯誤回應與成員的 GET。
- **預期輸出**：403 ROOM_FORBIDDEN，C 的回應無房況或訊息。
- **必須不變**：房內原資料、原清單。
- **預期 Red**：sync 200 且夾帶 room.messages，或回錯誤仍附訊息。
- **需求依據**：FR-013、FR-016、US3-2。來源見 OpenAPI sync/RoomSnapshot。

#### US3-BE-04 公開命令驗原房 Bearer（C78）

- **類型**：TDD Slice
- **介面／seam**：B1 ready、B2 moves、B3 leave/sync、B4 POST/GET messages
- **意圖**：防止房內指令以無權身分送達仍產生業務效果。
- **前置條件**：Fixture「小明已在欄 1 下一手」與「已保存房內訊息」；準備命令另用合法等候房，資料組每次獨立；D 另有外房有效憑證。
- **輸入**：對各端點分別去除 Authorization、給無效的 Bearer、給 D 的外房 Bearer。寫入 body 為 ready/leave O8、moves Play(O8,G,2,2)、聊天 Msg(O8,"房外訊息")；GET 和 sync 無 body。
- **觀測通道**：HTTP、savedGame/members 與房內 GET 首讀。
- **預期輸出**：缺少／無效憑證 401 UNAUTHORIZED，合法外房憑證 403 ROOM_FORBIDDEN；回應無房況或訊息。
- **必須不變**：準備、有效席、棋步、回合、兩席在線時間及原清單。
- **預期 Red**：任一無權請求可準備、改盤、釋位、續期、寫入或讀回資料。
- **需求依據**：FR-016。來源見 OpenAPI 各端點及 SeatBearer。

#### US3-BE-05 空白訊息拒絕（C69）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止無非空白碼位的內容被保存。
- **前置條件**：Fixture「已保存房內訊息」。
- **輸入**：B 分別送 Msg(O7,"  ")、Msg(O8,"")。
- **觀測通道**：HTTP 及成員 GET 首讀。
- **預期輸出**：各 400，雙空格 MESSAGE_BLANK；空字串依合約驗訊息空白或請求格式錯誤，不固定優先次序。
- **必須不變**：GET 仍只有原一筆且順序不改。
- **預期 Red**：200 或 GET 顯示一筆空白訊息。
- **需求依據**：FR-013、US3-2。來源見 OpenAPI POST messages/SendMessage、UI §5。

#### US3-BE-06 超過 100 碼位拒絕（C69）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages
- **意圖**：防止第 101 個碼位被截斷後當成合法訊息。
- **前置條件**：Fixture「已保存房內訊息」。
- **輸入**：B Msg(O7,連續 101 個「好」)。
- **觀測通道**：HTTP 與成員 GET 首讀。
- **預期輸出**：400，錯誤指向上限（MESSAGE_TOO_LONG）；沒有新增訊息。
- **必須不變**：原清單及原序。
- **預期 Red**：200，或清單出現截至 100 碼位的訊息。
- **需求依據**：FR-013、US3-2。來源見 OpenAPI POST messages、UI §5。

#### US3-BE-07 1、99、100 碼位完整保存（C70）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D4
- **意圖**：防止以 UTF-16 長度拒絕有效的 Unicode 邊界內容。
- **前置條件**：Fixture「小明已在欄 1 下一手」，兩席有權。
- **輸入**：A 依序送 O6「😀」、O7「😀」加 98 個「好」、O8「😀」加 99 個「好」。
- **觀測通道**：三筆 HTTP 回應及 B GET。
- **預期輸出**：皆 200；清單恰三筆，原字串完整且序號按發送順序。
- **必須不變**：原盤與回合。
- **預期 Red**：100 碼位案例被拒絕，或補充平面字元遭截斷。
- **需求依據**：FR-013。來源見 OpenAPI SendMessage/Message、DBML D4。

#### US3-BE-08 合法讀訊息不續期（C74）

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages；D2/D3 savedGame/members
- **意圖**：防止合法讀取聊天被當成在線確認。
- **前置條件**：Fixture「已保存房內訊息」，兩席在線時間 T0，盤一手、輪 B，操作時間 T4。
- **輸入**：B 以原 Bearer GET R/messages。
- **觀測通道**：GET 及 savedGame/members 首讀。
- **預期輸出**：200 及原清單。
- **必須不變**：兩席 lastSeenAt 均 T0，原棋步、輪次及結果。
- **預期 Red**：相同清單回來，但 B 時間變成 T4。
- **需求依據**：FR-010、FR-012。來源見 OpenAPI GET messages、DBML D3。

#### US3-BE-09 合法送訊息不續期或改盤（C74）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止合法送訊息被當成在線確認。
- **前置條件**：Fixture「已保存房內訊息」，兩席在線時間 T0、原一手且輪 B，操作 T4。
- **輸入**：B Msg(O7,"換你")。
- **觀測通道**：POST，先讀 GET、savedGame/members。
- **預期輸出**：200，追加一筆原序訊息；原局仍一手、B 下一手。
- **必須不變**：兩席 lastSeenAt=T0，原棋步、結果與第一筆內容。
- **預期 Red**：新增訊息正確但 B 被續期或改盤。
- **需求依據**：FR-010、FR-012。來源見 OpenAPI POST messages、DBML D3/D4。

#### US3-BE-10 等候與終局仍具會籍可聊天（C75）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2 savedGame
- **意圖**：防止聊天被誤限於可行棋狀態。
- **前置條件**：獨立 Fixtures「小明與小華的雙席房」與「小明七手直連四」，兩組兩席均有會籍、T1。
- **輸入**：每組由 A 送 Msg(O8,"你好")，B GET 讀回。
- **觀測通道**：POST、GET、savedGame/members 首讀。
- **預期輸出**：兩組皆 200，B 讀到一筆由 A 發送的原文字串；等候房仍無棋局。
- **必須不變**：終局組 G、7 手、connect_four 及勝方 A；原席。
- **預期 Red**：等候或終局回無權，或聊天改寫終局。
- **需求依據**：FR-012、FR-015。來源見 規格入房前提、OpenAPI messages、DBML D2/D4。

#### US3-BE-11 原會籍在等待和終局仍可唯讀（C86）

- **類型**：TDD Slice
- **介面／seam**：B4 GET messages；D2/D3 savedGame/members
- **意圖**：防止 GET 依行棋資格錯拒仍有會籍者，或把讀取當成返回。
- **前置條件**：Fixture「已保存房內訊息」；等待組為 A=T0、B=T10、T30 尚無裁定，終局組用 A 七手勝且兩席仍有會籍。房外 C 只有房碼。
- **輸入**：B 各用原 Bearer GET；C 對相同 R GET。
- **觀測通道**：兩種權限回應及 savedGame/members 首讀。
- **預期輸出**：B 200 讀原清單；C 403 ROOM_FORBIDDEN 且無資料。
- **必須不變**：兩席在線時間不變；等待組仍未裁定，終局組仍 A 勝，原盤原序。
- **預期 Red**：B 讀不到，C 得到一筆，或 GET 後 B lastSeenAt 被刷新。
- **需求依據**：FR-010、FR-012、FR-013。來源見 OpenAPI GET messages、DBML D3/D4。

#### US3-BE-12 逾期席發訊不能新增且須有裁定（C58）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止原身分送訊發生「逾期席新增訊息，或回拒絕時未保存 timeout」。
- **前置條件**：Fixture「已保存房內訊息」以一手盤建房；環境「時間」建立 A=T0、B=T29，A 逾期而 B 在線，在 T30 送訊。最後一次可見的棋局為 in_progress，其他分頁不發需要寫入的命令。
- **輸入**：A 原 Bearer 送 Msg(O8,"換你")。
- **觀測通道**：先讀 POST，再由仍具原會籍的 B GET，並立即讀 savedGame/members；取得首讀後才放行同步。排程仍可能先裁定。
- **預期輸出**：403 RECONNECT_EXPIRED，無新訊息，首讀為 timeout、勝方 B。
- **必須不變**：原局及第一手、兩席原最後在線時間；A 仍具原會籍，B 的 GET 仍只有原訊息。
- **預期 Red**：逾期席新增訊息，或回拒絕時未保存 timeout。
- **需求依據**：FR-010、FR-013、FR-016。來源見 OpenAPI 共用期限與 messages、DBML D2～D4。

#### US3-BE-13 在線席送訊前先確認逾時勝（C59）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止原身分送訊發生「新增訊息但未保存 timeout，或在線 B 被拒絕」。
- **前置條件**：Fixture「已保存房內訊息」以一手盤建房；環境「時間」建立 A=T0、B=T29，A 逾期而 B 在線，在 T30 送訊。最後一次可見的棋局為 in_progress，其他分頁不發需要寫入的命令。
- **輸入**：B 原 Bearer 送 Msg(O8,"換你")。
- **觀測通道**：先讀 POST，再由仍具原會籍的 B GET，並立即讀 savedGame/members；取得首讀後才放行同步。排程仍可能先裁定。
- **預期輸出**：200，依終局會籍新增一則「換你」，作者 B、序號緊接原訊息；首讀為 timeout、勝方 B。
- **必須不變**：原局及第一手、兩席原最後在線時間；原訊息文字、發訊者及序號。
- **預期 Red**：新增訊息但未保存 timeout，或在線 B 被拒絕。
- **需求依據**：FR-010、FR-012、FR-016。來源見 OpenAPI 共用期限與 messages、DBML D2～D4。

#### US3-BE-14 尚有期限的暫離席發訊不算返回（C62）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止原身分送訊發生「發訊後將 B 認作已返回、續期或判 B 勝」。
- **前置條件**：Fixture「已保存房內訊息」以一手盤建房；環境「時間」建立 A=T0、B=T10，A 逾期而 B 暫離且未逾期，在 T30 送訊。最後一次可見的棋局為 in_progress，其他分頁不發需要寫入的命令。
- **輸入**：B 原 Bearer 送 Msg(O8,"換你")。
- **觀測通道**：先讀 POST，再由仍具原會籍的 B GET，並立即讀 savedGame/members；取得首讀後才放行同步。排程仍可能先裁定。
- **預期輸出**：200，追加 B 的「換你」一次；首讀仍未裁定。
- **必須不變**：原局及第一手、兩席原最後在線時間；原訊息及順序。
- **預期 Red**：發訊後將 B 認作已返回、續期或判 B 勝。
- **需求依據**：FR-010、FR-012。來源見 OpenAPI 共用期限與 messages、DBML D2～D4。

#### US3-BE-15 雙逾期發訊拒絕且保存作廢（C63）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止原身分送訊發生「發訊遭拒但未保存作廢、或新增了訊息」。
- **前置條件**：Fixture「已保存房內訊息」以一手盤建房；環境「時間」建立 A=B=T0，兩席已逾期，在 T30 送訊。最後一次可見的棋局為 in_progress，其他分頁不發需要寫入的命令。
- **輸入**：A 原 Bearer 送 Msg(O8,"換你")。
- **觀測通道**：先讀 POST，再由仍具原會籍的 B GET，並立即讀 savedGame/members；取得首讀後才放行同步。排程仍可能先裁定。
- **預期輸出**：403 RECONNECT_EXPIRED，保存 void、無勝方，無新增訊息。
- **必須不變**：原局及第一手、兩席原最後在線時間；兩席仍具原會籍；剩餘會籍依 GET 合約讀原清單。
- **預期 Red**：發訊遭拒但未保存作廢、或新增了訊息。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共用期限與 messages、DBML D2～D4。

#### US3-BE-16 等待時逾期席不得發訊（C85）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages；D2/D3 savedGame/members
- **意圖**：防止原身分送訊發生「A 獲續期或新增訊息，或等待中提早裁定」。
- **前置條件**：Fixture「已保存房內訊息」以一手盤建房；環境「時間」建立 A=T0、B=T10，A 逾期而 B 暫離且未逾期，在 T30 送訊。最後一次可見的棋局為 in_progress，其他分頁不發需要寫入的命令。
- **輸入**：A 原 Bearer 送 Msg(O8,"換你")。
- **觀測通道**：先讀 POST，再由仍具原會籍的 B GET，並立即讀 savedGame/members；取得首讀後才放行同步。排程仍可能先裁定。
- **預期輸出**：403 RECONNECT_EXPIRED，無新增訊息、無終局與勝方。
- **必須不變**：原局及第一手、兩席原最後在線時間；原訊息序號、有效會籍及等待資格。
- **預期 Red**：A 獲續期或新增訊息，或等待中提早裁定。
- **需求依據**：FR-010、FR-016。來源見 OpenAPI 共用期限與 messages、DBML D2～D4。

#### US3-BE-17 聊天命令沿用跨動作收據衝突（C08）

- **類型**：TDD Slice
- **介面／seam**：B4 POST/GET messages、B1 POST ready
- **意圖**：防止聊天接線以新動作覆寫原收據。
- **前置條件**：Fixture「小明與小華的雙席房」；A 已以 O3 準備，聊天室可用。
- **輸入**：A 用同 O3 Msg(O3,"你好")，首讀 GET 後再送原 O3 ready。
- **觀測通道**：HTTP、GET、原收據重播。
- **預期輸出**：POST messages 409 OPERATION_CONFLICT、清單空；原準備重播回原收據。
- **必須不變**：A 的準備與原會籍、B 未準備。
- **預期 Red**：聊天成功、清單出現新增文字，或 ready 收據被改寫。
- **需求依據**：FR-016。來源見 OpenAPI 共用收據規則、DBML D1/D4。

##### Acceptance Journey

#### US3-AJ-01 房內交換訊息並原頁重整（C67、C76）

- **類型**：Acceptance Journey
- **介面／seam**：F2/F4 真實雙頁、B3 sync、B4 POST/GET messages。
- **意圖**：防止重整改變房內訊息的呈現順序並驗證房外頁維持隔離。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A、B 有原分頁及會籍，C 使用第三個獨立分頁，只有房碼。
- **輸入**：
  1. A 在房內聊天輸入「你好」並傳送，兩頁顯示後才進下一步。
  2. B 送「換你」，確認兩頁顯示；C 留在房外頁檢查顯示。
  3. 逐一重整 A、B 原頁並同步恢復，C 仍以房外身分觀察。
- **觀測通道**：兩個原房頁、房外頁的訊息文字、暱稱、列順序，棋盤、手數與回合；房外公開讀寫拒絕由 US3-BE-01～03 驗證。
- **預期輸出**：
  1. 兩房內頁都只有小明「你好」一筆。
  2. 兩房內頁依次顯示小明「你好」、小華「換你」，C 顯示該房訊息零筆。
  3. A、B 讀回原兩筆、順序及發訊者一致；仍在原房、原席，欄 1 一顆紅棋，輪 B 第 2 手。C 仍是零筆。
- **必須不變**：原 R/G、兩席、棋步與回合，重整前後原訊息順序。
- **預期 Red**：任一原頁重整後交換訊息順序、顯示不同作者，或 C 看見一筆該房文字。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1。來源見規格 Independent Test、OpenAPI messages/sync、UI §3.3/§4。

##### 前端 TDD Slice

#### US3-FE-01 空白草稿保留與提示（C69）

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止空白訊息失敗時清掉草稿或無提示。
- **前置條件**：Fixture「已保存房內訊息」，B 為原頁成員。
- **輸入**：輸入兩個空格並啟動傳送。
- **觀測通道**：草稿、錯誤區與訊息清單。
- **預期輸出**：顯示「請輸入訊息」，輸入值仍為兩空格。
- **必須不變**：只有原訊息，順序不改。
- **預期 Red**：草稿被清空，或房內多一筆空白訊息。
- **需求依據**：FR-013、US3-2。來源見 UI §5。

#### US3-FE-02 過長草稿保留與提示（C69）

- **類型**：TDD Slice
- **介面／seam**：F4 聊天輸入
- **意圖**：防止過長內容悄悄截斷送出。
- **前置條件**：Fixture「已保存房內訊息」，B 為原頁成員。
- **輸入**：輸入 101 個「好」並啟動傳送。
- **觀測通道**：草稿、上限提示與清單。
- **預期輸出**：顯示「訊息最多 100 字」，草稿原 101 碼位保留。
- **必須不變**：原清單與原序。
- **預期 Red**：草稿被截到 100 並送出，或沒有上限提示。
- **需求依據**：FR-013、US3-2。來源見 UI §5。

#### US3-FE-03 含標記訊息以純文字顯示（C71）

- **類型**：TDD Slice
- **介面／seam**：F4 訊息清單，B4 POST/GET messages
- **意圖**：防止合法訊息被當成 HTML 元素呈現。
- **前置條件**：Fixture「小明已在欄 1 下一手」，A、B 兩個原頁。
- **輸入**：A 在聊天室輸入 `<b>將軍</b>` 並傳送。
- **觀測通道**：B 的 F4 可見訊息文字、該訊息 DOM 與 B GET。
- **預期輸出**：原字串含兩側標記均可見，該訊息沒有對應的 b 子元素；GET 原字串相同。
- **必須不變**：原盤、手數與回合。
- **預期 Red**：只顯示粗體「將軍」，或產生 b 子元素。
- **需求依據**：FR-014、US3-3。來源見 OpenAPI Message、UI §5。


## NFR 涵蓋

| NFR | 涵蓋方式 | 案例 | 門檻與理由 |
| --- | --- | --- | --- |
| NFR-001 | Acceptance Journey 的逐手斷言 | US1-AJ-01 | 真後端、本機兩前景頁無額外延遲。七筆從確認到對手可見棋步與新回合狀態各 ≤2,000 ms。規格是每手的門檻，可以隨旅程直接斷言。 |

## 需求涵蓋

| 需求／情境 | 受保護結果 | 案例 |
| --- | --- | --- |
| FR-001 | 建房與入房 | US1-DB-01、US1-DB-02、US1-DB-03、US1-BE-01、US1-BE-02、US1-AJ-01、US1-FE-01、US1-FE-02 |
| FR-002 | 兩席與准入拒絕 | US1-DB-04、US1-DB-08、US1-DB-11、US1-BE-04、US1-BE-05、US1-BE-06、US1-BE-13、US1-FE-09、US1-FE-10 |
| FR-003 | 雙準備唯一開局 | US1-DB-07、US1-DB-08、US1-DB-09、US1-BE-09、US1-BE-10、US1-BE-11、US1-AJ-01 |
| FR-004 | 同步棋盤與回合 | US1-DB-13、US1-BE-16、US1-AJ-01、US1-FE-03、US1-FE-04 |
| FR-005 | 合法與拒絕行棋 | US1-AJ-01、US1-BE-15、US1-BE-16、US1-BE-17、US1-DB-13、US1-DB-15、US1-FE-13、US2-DB-18；其他案例見各案需求依據 |
| FR-006 | 勝和局與鎖盤 | US1-BE-23、US1-BE-24、US1-BE-25、US1-BE-26、US1-AJ-01、US1-FE-05、US2-BE-17 |
| FR-007 | 等候房離開 | US1-DB-10、US1-DB-11、US1-BE-12、US1-BE-13、US1-FE-11、US1-FE-12 |
| FR-008 | 對局離場認輸 | US2-DB-01、US2-DB-02、US2-DB-20、US2-DB-21、US2-DB-23、US2-BE-01、US2-BE-02、US2-BE-17、US2-BE-20、US2-BE-21、US2-BE-23、US2-FE-01 |
| FR-009 | 五秒暫離 | US2-DB-04、US2-DB-05、US2-DB-06、US2-DB-08、US2-DB-14、US2-DB-22、US2-BE-04、US2-BE-05、US2-BE-06、US2-BE-08、US2-BE-22、US2-AJ-01 |
| FR-010 | 三十秒期限及裁定 | US2-AJ-01、US2-BE-02、US2-BE-05、US2-BE-07、US2-DB-01、US2-DB-02、US2-DB-04；其他案例見各案需求依據 |
| FR-011 | 原席恢復 | US2-DB-07、US2-BE-07、US2-BE-09、US2-BE-10、US2-AJ-01、US2-FE-03 |
| FR-012 | 房內訊息 | US3-DB-01、US3-DB-03、US3-BE-08、US3-BE-09、US3-BE-10、US3-BE-11、US3-BE-13、US3-BE-14、US3-AJ-01 |
| FR-013 | 權限及內容限制 | US3-BE-01、US3-BE-02、US3-BE-03、US3-BE-05、US3-BE-06、US3-BE-07、US3-BE-11、US3-BE-12、US3-AJ-01、US3-FE-01、US3-FE-02 |
| FR-014 | 純文字 | US3-FE-03 |
| FR-015 | 持久恢復 | US1-BE-01、US1-DB-01、US1-DB-03、US1-DB-13、US2-AJ-01、US2-BE-07、US2-BE-09、US2-FE-03、US3-AJ-01；其他案例見各案需求依據 |
| FR-016 | 操作資格／重播／競合 | US1-BE-02、US1-BE-03、US1-BE-06、US1-DB-02、US1-DB-04、US1-DB-05、US1-FE-03、US2-FE-02；其他案例見各案需求依據 |
| FR-017 | 既有模式 | US1-FE-06、US1-FE-07 |
| FR-018 | 線上外觀 | US1-FE-08 |
| NFR-001 | 雙前景兩秒 | US1-AJ-01 |
| SC-001 | 七手直連四 | US1-AJ-01 |
| SC-002 | 兩秒同步 | US1-AJ-01 |
| SC-003 | 同手提交一次 | US1-DB-14、US1-BE-21 |
| SC-004 | 保持房席與棋步訊息 | US2-DB-07、US2-BE-07、US2-BE-09、US2-AJ-01、US2-FE-03、US3-DB-04 |
| SC-005 | 房內訊息可見性與房外隔離 | US3-BE-01、US3-AJ-01 |
| US1-1 | Acceptance Scenario US1-1 | US1-DB-01、US1-DB-03、US1-BE-01、US1-AJ-01 |
| US1-2 | Acceptance Scenario US1-2 | US1-BE-04、US1-BE-05、US1-FE-09、US1-FE-10 |
| US1-3 | Acceptance Scenario US1-3 | US1-DB-07、US1-DB-08、US1-BE-09、US1-BE-10、US1-AJ-01 |
| US1-4 | Acceptance Scenario US1-4 | US1-DB-13、US1-BE-16、US1-AJ-01、US1-FE-03 |
| US1-5 | Acceptance Scenario US1-5 | US1-BE-17、US1-BE-18、US1-BE-19、US1-BE-20、US1-BE-26、US1-FE-13 |
| US1-6 | Acceptance Scenario US1-6 | US1-BE-23、US1-BE-24、US1-BE-25、US1-AJ-01、US1-FE-05 |
| US1-7 | Acceptance Scenario US1-7 | US1-DB-10、US1-DB-11、US1-BE-12、US1-BE-13、US1-FE-11、US1-FE-12 |
| US1-8 | Acceptance Scenario US1-8 | US1-FE-06、US1-FE-07、US1-FE-08 |
| US2-1 | Acceptance Scenario US2-1 | US2-DB-01、US2-DB-02、US2-BE-01、US2-FE-01 |
| US2-2 | Acceptance Scenario US2-2 | US2-DB-04、US2-DB-05、US2-DB-06、US2-BE-04、US2-BE-05、US2-BE-06、US2-AJ-01 |
| US2-3 | Acceptance Scenario US2-3 | US2-DB-07、US2-BE-07、US2-BE-09、US2-BE-10、US2-AJ-01、US2-FE-03 |
| US2-4 | Acceptance Scenario US2-4 | US2-DB-09、US2-DB-10、US2-DB-11、US2-DB-12、US2-DB-13、US2-DB-15、US2-DB-16、US2-DB-17、US2-BE-11、US2-BE-12、US2-BE-13、US2-BE-14、US2-BE-15、US2-AJ-01 |
| US3-1 | Acceptance Scenario US3-1 | US3-AJ-01 |
| US3-2 | Acceptance Scenario US3-2 | US3-BE-01、US3-BE-02、US3-BE-03、US3-BE-05、US3-BE-06、US3-FE-01、US3-FE-02 |
| US3-3 | Acceptance Scenario US3-3 | US3-FE-03 |

全域 FR-015 情境由 US2-BE-09、US3-DB-04 與續局、聊天旅程驗證。全域 FR-016 情境由 US3-BE-04 的無權操作及 US1-DB-04／06／08／14／15、US2-BE-17、US3-DB-02／03 的重送、競合與唯一終局驗證。

- FR-014、FR-017、FR-018、NFR-001、SC-001、SC-002 的關鍵觀測在實際頁面，HTTP／Store 無法判斷 DOM、安全文字呈現、既有模式操作或對手畫面何時更新。
- SC-003 與 US1-5 的競爭、非法輸入主要由後端及真庫施加。正常畫面限制同時操作，也不提供越界欄、過時手序或未授權按鈕，畫面本身無法穩定打到相同條件。微秒邊界、唯讀首證及指定交易歸因在真庫，瀏覽器驗對應可見結果。

## 風險與未涵蓋

| 來源案例 | 未證明事項 | 需要的證據 |
| --- | --- | --- |
| C40、C41、C46～C53、C54～C57、C60～C61、C63、C81、C85 | HTTP 的前台 sync、另一席的落子／離開／發訊與背景排程可能先產生相同期限結果。隔離 Store 的公開宣告可安排等價前提與首讀，但各命令是否在拒絕前完成同一裁定交易，仍待實作確認。 | 同庫遷移後關閉 HTTP context，以原 tokenHash 單獨執行 Store，首讀 savedGame/members；真 HTTP 需獨立控制排程或觀察寫入來源才可歸因。 |
| C41、C48、C52、C81 及仍需等待的命令類案例 | 回傳 paused、領域 paused、已保存棋步及期限可驗。已提交的房間狀態 paused 缺公開唯讀房況，事後 sync 可能自行修正。 | 公開、無副作用且可讀提交後房況的觀測；C81 的支援目前限於領域暫停計算及保存的棋步和期限。 |
| C36、C37、C57、C61 | members 只讀有效席，已釋位者的 lastSeenAt 無法用該入口觀察。 | 能按原會員持久識別唯讀其最後在線時間；現有案例以對手原值及活動席釋位取證。 |
| C58、C59、C62、C63 發訊、C85 發訊 | GET 與 Store 首讀能查回訊息、棋局及期限，無法證明裁定是 POST 自行提交。同時到期時，沒有已證實可隔離的公開聊天寫入方法。 | 可單獨執行且維持原資格與提交語意的聊天邊界，或停用排程／公開識別裁定寫入者及順序的能力。 |
| C06、C09、C11、C23、C73、C79、C82、C84 | 結果驗贏家與唯一提交，明定先完成再送可驗兩種命令順序。並行起跑不證明交易重疊或鎖取得順序。 | 可控制或觀察實際交易生效順序。C82 保留未入房準備拒絕及雙有效席開局；C84 的期限先到使用 C54～C57，終局先到使用 C65。 |
| C80 | 只選已提交回應遺失的重播，對應 C02、C07、C22、C72。缺少指定提交前中斷點的證據，無法驗證失敗是否留下房、席、棋步或收據殘值。 | 可重現的失敗點與提交邊界，並能在重送前以公開唯讀通道取得狀態。 |
| C51～C53、C81、C87 | 單次無故障 assessRooms 能驗其公開交易。現有排程摘錄證明啟用宣告和呼叫方向，不能驗證實際啟用、時鐘注入接線、部分交易失敗，以及依原期限重試。 | 可執行 online profile、確認時鐘來源，並具可識別的房間交易失敗點及故障後首讀；C87 依選案排除。 |
| C33、C35 | 人機只驗能走一輪及電腦回合停手。NFR 僅代表雙前景、本機無額外延遲；摘錄環境尚無完整可執行應用。 | 既有人機策略規格與可執行應用才能比對策略；2 秒條件由實際雙前景瀏覽器量測。 |
| C08、C55、C63、C69 | 多重拒絕原因同時適用時，未明定每種內部檢查的錯誤優先順序；參考 DTO 也可能與 OpenAPI 不同。 | 只根據合約驗明定代碼、拒絕效果和必要裁定；若要限定優先順序，以新增的合約明文為準。 |

[固定選案](selected.md) · [規格](project/specs/001-connect-four-online/spec.md) · [HTTP 合約](project/specs/001-connect-four-online/contracts/openapi.yaml) · [資料模型](project/specs/001-connect-four-online/data/data-model.dbml) · [介面盤點](project/specs/001-connect-four-online/plan.md) · [研究](project/specs/001-connect-four-online/research.md) · [Store 摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/persistence/OnlineRoomStore.java.txt) · [測試環境](project/reference/connect-four/backend/src/test/java/tw/connectfour/online/OnlineTestEnvironment.java) · [排程摘錄](project/reference/connect-four/backend/src/main/java/tw/connectfour/service/OnlinePresenceScheduler.java)

