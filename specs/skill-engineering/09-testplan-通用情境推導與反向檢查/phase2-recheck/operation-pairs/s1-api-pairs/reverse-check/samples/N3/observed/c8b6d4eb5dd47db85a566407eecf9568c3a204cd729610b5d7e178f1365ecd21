# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：spec.md、plan.md 的「系統介面盤點」、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml 與 ui/plan.md。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史清單。依 spec.md Out of Scope 排除，首版不提供。
  - FR、NFR、SC 均有案例。證據限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局 | 無 | 建房、開局與落子供後續共用 |
| 2 | US2 離線後在期限內續局 | US1 | 原席與盤面來自 US1，續局在此驗證 |
| 3 | US3 在同一房間交換訊息 | US1、US2 | 讀回訊息以 US1 房間與 US2 原身分恢復為前提 |

- 以各案例最早驗證的 seam 進行排序，跨案例只重建前提資料。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5 與 §4–5 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml createRoom、joinRoom、markReady | US1 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml sendMessage、listMessages、info.description | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers，含公開 Store 與 REST | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium、獨立頁面及真後端 | `npm --prefix connect-four/frontend run test:e2e` |

認證與期限斷言取合約；色彩與提示取 UI 規劃；提交約束取資料模型。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| --- | --- | --- | --- | --- |
| OnlineRoomStore.registerRoom、joinRoom、ready、play、sync、leave、assessRooms；獨立連線 members、moves、savedGame | D1、D2、D3、B3 | US1、US2 | 提交後丟資料、棋步或裁定重複、在線時間被改寫 | HTTP 認證、狀態映射與畫面；savedGame 無 room.status |
| POST /api/online/rooms、POST /api/online/rooms/join、POST /api/online/rooms/{roomId}/ready | B1 | US1 | 房碼及席位分配、準備、重送與競態 | 前端錯誤呈現 |
| POST /api/online/rooms/{roomId}/moves | B2 | US1、US2 | 重力、行棋資格、終局、棋步重複 | 畫面及同步速度 |
| POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/leave | B3 | US1、US2、US3 | 原位回房、離開認輸與逾時裁定的回應 | 同步可寫，無法當獨立唯讀見證；排程歸因 |
| POST 與 GET /api/online/rooms/{roomId}/messages | B4、D4 | US3 | 讀寫身分、內容、順序、重送及重啟 | DOM 是否使用純文字，參考無獨立聊天 Store 入口 |
| 模式選單、建房入房、準備、欄按鈕 | F1、F2 | US1 | 雙頁回合、色彩、舊快照、同步延遲 | 繞過畫面的並行交易 |
| 斷線提示、原分頁重整、離開及終局畫面 | F3 | US2 | 盤面鎖定、原位恢復、視覺裁定 | 服務內首次寫入者 |
| 聊天輸入區、作者及清單文字 | F4 | US3 | 錯誤回饋、標記渲染、重整排序 | 聊天與逾時裁定的交易範圍 |

公開宣告、查詢摘錄及控制依據見 research.md §3–4 與 reference/connect-four/backend。各 seam 需待實作與接線，在首次引用它的案例才驗證可用。

### 受干擾情境的公開候選比較

下表所列 Store 案例於原有 HTTP context 關閉後，確認目標操作為唯一寫入者，交易結束的首次觀測由獨立連線執行。HTTP 案例保留原連線與原身分驗證，服務為公開候選，但資料接線與排程隔離缺少證據。領域 evaluate、checkIn、play、resign、finish 可比較規則輸出，沒有授權、原收據、原資料提交或真正時間身份。同期畫面輪詢是同步的呼叫者，無法當第一個唯讀觀測。messages GET 是訊息唯讀，不能證明棋局裁定；members、moves、savedGame 是可獨立讀回的部分保存資料。

| 情境與首次可能的干擾 | 候選與選擇 | 可推翻錯誤的斷言 |
| --- | --- | --- |
| 等候房最後席競爭、準備重送、等候離房及補位（BE-03、BE-05、BE-08、BE-09、BE-01、BE-02） | UI 的入房及換人流程可走同一 HTTP 命令，卻不可靠控制並行。Service 與 Store 的 registerRoom、joinRoom、ready、leave 為較窄寫入候選；原 HTTP 可捕捉同一授權與狀態，先讀 members 再補位，禁止同步或補位先清除準備。D1 直接交易保留資料證據。 | 拒絕卻多出第三席、重送回新房、補位前仍準備，或已關房碼可用。 |
| 一般落子、同手重送、不同操作搶第7手、終局後落子（BE-10、BE-11、BE-24、BE-22、BE-12、BE-13、BE-14、BE-15） | UI 欄選擇、HTTP moves、Service.play、Store.play 與領域 play 均可觸發合法落子。Store.addMove 只寫棋步，無法替代身份與輪次。採原 HTTP 回應與 savedGame/ moves 唯讀，時鐘凍結在 T0，沒有到期寫入；較小規則證據不取代 HTTP。 | 拒絕卻多一手、回應同收據卻存兩筆、重送後 turn 多進一手、滿盤勝利被判和局。 |
| 5 秒前／當刻／之後，對手出手前已同步（BE-26）；原席在 29.999999 秒返回（DB-04） | UI、HTTP sync、Service.sync、Store.sync 與領域 checkIn 能反映返回，Store.assessRooms 與領域 evaluate 可判暫離但不更新返回者在線時間。HTTP 案以合約驗狀態，另以隔離 Store 直讀在 T0+29.999999 秒的 lastSeenAt 保護真正續期。兩個時點不可替代。 | 5 秒正好仍可落子；回傳恢復卻未保存返回者時間。 |
| 到期命令由到期當前玩家發動，對手在線（BE-31、BE-36、BE-34、DB-06、DB-11、DB-09） | HTTP moves、leave、sync 各有不同結果；服務同名入口需同一原席。Store.play、leave、sync 用原雜湊與各自資格隔離重現；scheduler 也能保存同一 timeout，但無法證明 RECONNECT_EXPIRED、先後順序或原身分只讀，不能替代。 | 首個獨立已提交結果不能仍為 in_progress；到期 A 不續時且不離席，不可提交棋步。 |
| 對手到期，發動者 B 在線且是原當前玩家（BE-32、BE-37、BE-35、DB-07、DB-12、DB-10） | HTTP 與 Store 的三個入口各別驗證。領域 finish 或評估能保存前的業務結果，少了命令與身分。定時候選相同 timeout 卻不做離房；同步回應若在落子或離房後才讀，可能自己把缺失補好。先 savedGame，離房另看 members。 | B 離開仍維持 B 逾時勝，不可改為認輸；B 落子被終局拒絕，棋步不增加。 |
| A 到期而 B 暫離尚可回來，B 本人出手或離開（BE-33、BE-38、DB-08、DB-13）；A 先查看再由 B 返回（BE-28） | HTTP moves、leave、sync，對應 Service 與 Store 是各自命令。同步 B 會把 B 變在線而取得勝方，不能替代命令。定時只會等待，無法製造 B 合法離開的認輸勝方。Store case 先讀盤與在線時間，HTTP 檢查 paused 及續局可見效果。 | 錯把 B 落子當返回、錯拒 B 合法認輸、或 A 首次讀取就看到勝方。 |
| 兩席正好到期（BE-29、BE-39、BE-40、DB-14、DB-15）；定時自行裁定與既有終局（DB-05、DB-16） | Store.assessRooms 自己保存逾時，不代表任何 HTTP 的回應前義務。Store.play／leave 可在同前提驗拒絕仍保存 void。HTTP 同步兩次驗可讀不可續期。終局不可逆測試首次觀測在每個評估或同步後，其他寫入者停用。 | 晚到命令建立認輸；到期讀取刷新原期限；定時或返回覆寫既有 connect_four。 |
| B4 到期席、在線對手、暫離可續席、雙方到期（BE-49、BE-50、BE-51、BE-52） | UI 與 HTTP POST 會執行命令，GET 只讀訊息。定時、sync、其他受影響命令能先提交裁定，皆不會新增該操作的訊息。Store 沒有公開等價聊天入口，保持 HTTP 授權、回應、首次 savedGame/members 及 GET；不把其觀察到的提交時間歸給聊天。 | 到期身分不能新增訊息；仍有資格者的合法訊息不刷新在線時間；保存的勝方、棋步或訊息錯誤會被捕捉。 |
| 聊天重送、競爭及隔離讀取（BE-41、BE-42、BE-43、BE-44、BE-45、BE-53） | HTTP POST 與頁面傳送都能寫；GET 可在不刷新在線的情況下先觀察。重啟與原房 sync 可讀終局及訊息但會改在線，因此比較重啟前的真回應與唯讀 GET。 | 原收據正確但訊息新增兩次、兩個序號相同、重整遺失作者或房外有內容。 |
| 舊快照及首個對手畫面（FE-02、FE-01、FE-08、FE-10） | 只看 HTTP 正確快照不足以發現 DOM 回退。先向頁面交付已取得的新回應，再交付較舊回應並取首個渲染結果。對手延遲用正常輪詢，不插入能改寫觀測的額外命令。 | 畫面舊棋盤、回合錯誤或對手在門檻後仍未看到該手。 |

## 測試資料與環境

### 環境

- **隔離與時間**：每個案例與資料列使用全新 MySQL 8.4 Testcontainers 的 connect_four_test，先以 Flyway 遷移。重啟僅停服務，保留同庫。T0 為 2026-12-13T00:00:00Z，只有案例列出偏移才移動業務 Clock。需要隔離的 Store 案例先關閉用於安排前提的 HTTP context 再移動時間，由獨立 Store 連同庫。唯讀觀測使用獨立連線。依 research.md §3–4 與 OnlineTestEnvironment。
- **雙頁**：Playwright Chromium，A、B、C 各獨立 BrowserContext，Vite 同源接真 HTTP 及 MySQL，測試埠 5194、8194。每案重開頁面及 DB。同步效能使用正常連線與前景頁、無額外網路延遲，從成功回應到對手畫面以同一單調時間軸量測。
- **先手**：預設先手小明。抽籤另一分支固定小華。欄由左 1 起，列從底 1 起，HTTP board 由頂列開始。與方向、和局及滿盤連四有關的序列已逐手檢核。
- **身分與操作**：A、B、C 是各頁獨立生成的憑證，對應小明、小華、小美。HTTP 為 Authorization Bearer；Store 使用相應雜湊及正規化請求摘要。O<n> 表示尾數對應標號的測試 UUID，例如 O1 為 00000000-0000-4000-8000-000000000001。重送沿用原值。R、G、房碼及會員識別取自成功回應，唯 Store 初建的 R、M 由測試給定不同 UUID。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席房 | 小明與 K7M4PX | 以 DB 首案的測試 UUID、A 雜湊及 T0 呼叫 registerRoom | US1 DB-01 之後 |
| 單席等候房 | 小明是唯一席位 | A 送 POST /api/online/rooms {operationId: O1, nickname: 小明} | US1 BE-01 之後 |
| 雙席等候房 | 小明、小華各一席 | 用「單席等候房」，B 送 POST /api/online/rooms/join {operationId: O2, code: 房碼, nickname: 小華} | US1 BE-02 之後 |
| 空盤對局 | 雙方已準備，空 6×7 盤 | 用「雙席等候房」，A、B 依序 POST /api/online/rooms/{roomId}/ready {operationId: O4} 與 {operationId: O5} | US1 BE-05 之後 |
| 已確認一手 | 欄1列1為先手，後手待下第2手 | 用「空盤對局」，先手 POST /api/online/rooms/{roomId}/moves {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1} | US1 BE-10 之後 |
| 滿三欄 | 欄3六顆交替 | 用「空盤對局」，依序同欄3由雙方合法送第1至6手，操作 ID O8 至 O13 | US1 BE-10 之後 |
| 七手終局 | 先手直連四 | 用「空盤對局」，透過 moves 按手數選欄1、2、1、2、1、2、1，操作 ID O8 至 O14 | US1 BE-16 之後 |
| 瀏覽器雙席等候房 | 小明及小華各一頁 | A 選線上雙人、暱稱小明、建立房間；B 選線上雙人、暱稱小華、填 A 顯示的房碼、加入房間 | US1 FE-01 之後 |
| 瀏覽器空盤 | 兩頁開同一局空盤 | 用「瀏覽器雙席等候房」，依次按 A、B 的「準備」 | US1 FE-01 之後 |
| 房內已有兩則 | 第1手欄1；小明你好、小華好棋 | 用「已確認一手」，依次 POST /api/online/rooms/{roomId}/messages，A {operationId: O30, messageText: 你好}、B {operationId: O31, messageText: 好棋} | US3 BE-41 之後 |
| 瀏覽器有兩則 | A、B 同房同序 | 用「瀏覽器空盤」，A 落欄1，再依序由 A 發你好、B 回好棋 | US3 FE-10 之後 |

**驗算**：七手欄序 1、2、1、2、1、2、1 使先手在欄1由底往上連四。邊界以 T0 加 5 秒及 30 秒計算，達門檻即生效。😀 為單一 Unicode 碼位。

## 測試案例

每個 TDD Slice 與 Acceptance Journey 是一個紅燈 → 綠燈 → 重構循環。`tasks` 把每個案例拆成 `/tdd 紅燈`、`/tdd 綠燈`、`/tdd 重構` 三個任務。NFR 驗證案例不屬於 TDD 循環，由 `tasks` 排成 `[非 TDD]` 任務。

各欄位的用法：

- **前置條件** → Arrange：依「Fixtures」表的建立方式建立引用的 Fixture，再做本案例列出的步驟。TDD Slice 不以「接續」引用其他案例。
- **輸入** → Act：使用寫出的具體值。
- **觀測通道**：Assert 只從這裡列出的回應、回傳值或畫面讀值。
- **預期輸出** → Assert：本案例要驗證的一個行為結果。Acceptance Journey 的第 n 條對應輸入的第 n 步。
- **必須不變** → Assert：輸入前已經存在、輸入後必須相同的狀態。只從觀測通道讀取，不另做會改變狀態的操作。沒有這種狀態時寫「無」並寫出原因。
- **意圖**、**預期 Red** → 意圖驗證：意圖只寫一個要防止的錯誤；預期 Red 寫這個錯誤發生時，從觀測通道會讀到的值。功能還沒實作時的失敗（例如路由不存在的 404）不寫在預期 Red。
- **需求依據**：意圖被破壞時會違反的需求。流程經過、但沒有斷言的需求不列。
- **量測步驟**、**通過門檻**、**執行時機**：只用在 NFR 驗證。量測步驟寫重複的操作與次數，使用具體值；通過門檻寫可以直接判定通過或失敗的數值條件；執行時機寫在哪個案例或 User Story 之後執行。NFR 驗證的類型、介面／seam、意圖、前置條件、觀測通道與需求依據，用法同 TDD Slice。

比對方式：

- **等於、相同、保持**比對列出的欄位。盤逐格比較，棋步按手數，成員依身分，收據比較列出的原資料。
- **恰為、只有、順序**否定其他項目，棋步按手數、訊息按序號逐項比較。**無／不含**比較 null、筆數及回應結構和文字。
- **可用、停用、可聚焦、顯示**以實際操作狀態、焦點和畫面文字判定。**≤2.000 秒**從成功確認到對手頁同時顯示該手及新回合。
- **HTTP 狀態與代碼**同時比對 HTTP 狀態及 Error.code。**較低 revision**依同房兩回應的版本整數比較。時間以微秒 UTC 比較。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證

#### DB-01 提交房間與房主席位

- **類型**：TDD Slice
- **介面／seam**：D1／OnlineRoomStore.registerRoom、members
- **意圖**：防止建房成功後讀不回原房主席位
- **前置條件**：環境「隔離與時間」
- **輸入**：以新測試 UUID R、M、O，房碼 K7M4PX、暱稱小明、M 的測試雜湊、該命令摘要與 T0 呼叫 registerRoom，再讀 members(R)。
- **觀測通道**：Admission 回傳及獨立連線的 members(R)
- **預期輸出**：Admission 的房及會員識別為 R、M。會員清單只有 M，暱稱小明、準備為假。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：Admission 成功但讀回的會員清單為空。
- **需求依據**：FR-001、FR-015

#### DB-02 公開資料層接續保存棋步

- **類型**：TDD Slice
- **介面／seam**：D1、D2／OnlineRoomStore.joinRoom、ready、play、moves、savedGame
- **意圖**：防止公開交易回成功後棋步無法讀回
- **前置條件**：Fixture「Store 單席房」。
- **輸入**：小華用房碼 K7M4PX、測試身分 B、O2 加入。A、B 在 T0 以 O4、O5 準備，先手固定 A；A 以 O8、原 gameId、第1手、欄7 呼叫 play，憑證雜湊及內容摘要使用各原請求值。
- **觀測通道**：Played、獨立連線的 moves 及 savedGame
- **預期輸出**：回傳僅第1手欄7列1。moves 為該局第1手欄7一筆，savedGame 同 gameId、firstMemberId 為 A、result=in_progress。
- **必須不變**：既有房識別、原席位及暱稱不變。
- **預期 Red**：Played 有一手但 moves 為空。
- **需求依據**：FR-003、FR-005、FR-015

#### DB-03 隔離交易： 兩席同步同一最新棋盤

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.sync(R, B的雜湊, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：結果仍為 in_progress，winner=null，棋步仍恰為原第1手。資料層無公開唯讀 room.status，等待狀態由 HTTP 保護。
- **必須不變**：會員、先手及 in_progress 結果不變。 到期 A 的 lastSeenAt 仍為 T0。
- **預期 Red**：操作結果看似被拒絕，獨立首讀卻見到第2手或發起者的 lastSeenAt 被刷新。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-01 原建房操作只建立一次

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止建房回應遺失後重送配置第二組房碼及座位
- **前置條件**：環境「隔離與時間」
- **輸入**：小明以憑證 A 送兩次 {operationId: O1, nickname: 小明}，第二次重送前丟棄第一次回應給呼叫者，獨立記錄第一次原始回應。
- **觀測通道**：兩次 HTTP 回應及第一次 roomId 的 members
- **預期輸出**：兩次 201，原收據、room.id、room.code、room.youMemberId 一致。
- **必須不變**：首次提交後的房主席位仍只有小明。
- **預期 Red**：第二次 201 回另一個 room.id。
- **需求依據**：FR-001、FR-015、FR-016

#### BE-02 加入重送保留原席位

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止重送加入取得另一座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小華 B 以 {operationId: O2, code: 房碼, nickname: 小華} 加入並重送同一請求。
- **觀測通道**：兩次回應及 members
- **預期輸出**：兩次 201 且原收據相同，兩名會員同房、席色互異，B 的 youMemberId 為原收據的 memberId。
- **必須不變**：小明的原房、席位、暱稱不變。
- **預期 Red**：第二次拒絕或回新 memberId。
- **需求依據**：FR-001、FR-002、FR-016、US1-1

#### BE-03 兩人同搶最後一席

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止最後一席分給兩個人
- **前置條件**：Fixture「單席等候房」
- **輸入**：B 小華與 C 小美，各用獨立 operationId O2、O3，以原房碼並行加入。
- **觀測通道**：兩次回應及寫入完成後的 members
- **預期輸出**：一個 201、另一個 409 ROOM_FULL。停在等候階段，會員恰為房主及成功者。
- **必須不變**：房主仍在原座位。
- **預期 Red**：兩次皆 201。
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼拒絕加入

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/join
- **意圖**：防止查無房碼時配置席位
- **前置條件**：環境「隔離與時間」
- **輸入**：C 送 {operationId: O3, code: NONE22, nickname: 小美}，資料庫無房。
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND，無房間資料。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：201 並建立席位。
- **需求依據**：FR-002、US1-2

#### BE-05 準備重送仍開同一局

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms/{roomId}/ready
- **意圖**：防止第二席準備重送建立兩局
- **前置條件**：Fixture「雙席等候房」
- **輸入**：小明送 {operationId: O4}，小華並行兩次送 {operationId: O5}。各獨立資料列以環境「先手」抽籤兩個輸出各執行一次。
- **觀測通道**：各回應、獨立連線的 members 及 savedGame
- **預期輸出**：第一回應僅小明 ready、game=null。小華兩回應 200，原收據一致，同一 game.id、6×7 空盤、moveCount=0、turnNumber=1，firstMemberId 與 currentMemberId 均為該資料列指定席位。
- **必須不變**：暱稱與席位不變。
- **預期 Red**：小華重送回另一個 game.id。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 房外身分無權修改或讀取房間

- **類型**：TDD Slice
- **介面／seam**：B1、B2、B3／ready、moves、leave、sync
- **意圖**：防止房碼被當成受保護操作的身分
- **前置條件**：Fixture「空盤對局」
- **輸入**：各獨立樣本由 C 携原房碼作 Bearer，以房間 id 呼叫 ready {operationId: O6}、moves {operationId: O6, gameId: G, turnNumber: 1, columnNumber: 1}、leave {operationId: O6} 或 sync（無主體）。
- **觀測通道**：HTTP 回應、members、savedGame
- **預期輸出**：拒絕且不回傳房間快照、收據、棋盤或訊息；若以 C 合法的房外憑證送同樣請求，403 ROOM_FORBIDDEN。
- **必須不變**：會員、棋局與棋步不變。
- **預期 Red**：房碼憑證可操控或讀回該房。
- **需求依據**：FR-011、FR-016

#### BE-07 重用同一操作識別但更改請求

- **類型**：TDD Slice
- **介面／seam**：B1／POST /api/online/rooms
- **意圖**：防止同一憑證以原識別執行不同建房命令
- **前置條件**：Fixture「單席等候房」
- **輸入**：A 用建房已確認的 O1 改送 {operationId: O1, nickname: 小美}。
- **觀測通道**：HTTP 回應與原房 members
- **預期輸出**：409 OPERATION_CONFLICT。
- **必須不變**：原會員仍是小明，席位不變。
- **預期 Red**：201 並建立新房。
- **需求依據**：FR-016

#### BE-08 等候離房釋放席位並清除準備

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止等候離房後舊準備隨補位帶入新組合
- **前置條件**：Fixture「雙席等候房」，小明先送準備 O4。
- **輸入**：小華送 leave {operationId: O6}，首讀後小美以 {operationId: O7, code: 房碼, nickname: 小美} 加入。
- **觀測通道**：leave 回應；離房後補位前讀 members，加入回應。
- **預期輸出**：leave 為 200、room=null；首次讀只有小明且 ready=false；加入為 201，兩席為小明與小美，game=null。
- **必須不變**：小明的會員 id 和席色不變。
- **預期 Red**：補位前小明仍是 ready=true。
- **需求依據**：FR-007、US1-7

#### BE-09 最後離開使舊房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／POST /api/online/rooms/{roomId}/leave、POST /api/online/rooms/join
- **意圖**：防止空房的房碼仍能分配座位
- **前置條件**：Fixture「單席等候房」
- **輸入**：小明送 leave {operationId: O6}，C 以 {operationId: O7, code: 原房碼, nickname: 小美} 加入。
- **觀測通道**：兩回應、離開後立即讀 members
- **預期輸出**：200 且 leave 的 room=null；原房活躍會員 0；再加入回 404 ROOM_NOT_FOUND。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：C 收到 201 並取得席位。
- **需求依據**：FR-002、FR-007、US1-7

#### BE-10 重力落子並換手

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止落子跳過該欄最低空格
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，盤只有先手席色在欄1列1，lastMove 對應手數1、欄1、列1。moveCount=1、turnNumber=2、currentMemberId=後手，保存棋步只有第1手欄1。
- **必須不變**：先手、會員與 in_progress 結果不變。
- **預期 Red**：棋子出現在頂列，或目前玩家仍是先手。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同手同時重送只落一子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止重送落子額外加一手
- **前置條件**：Fixture「空盤對局」
- **輸入**：先手並行兩次送 {operationId: O8, gameId: G, turnNumber: 1, columnNumber: 7}。兩回應後再重送同一請求。
- **觀測通道**：三次回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：三次 200，收據為同一棋步，只有欄7列1有先手棋子，moveCount=1、turnNumber=2，後手可動，保存棋步恰一筆。
- **必須不變**：先手及 in_progress 結果不變。
- **預期 Red**：保存兩筆棋步或換手兩次。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-12 錯誤玩家不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤玩家的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 WRONG_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-13 錯誤手數不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止錯誤手數的請求存成有效棋步
- **前置條件**：Fixture「已確認一手」；時間仍 T0。
- **輸入**：後手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 2}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 STALE_TURN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-14 滿欄不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿欄的請求存成有效棋步
- **前置條件**：Fixture「滿三欄」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 7, columnNumber: 3}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 COLUMN_FULL。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-15 越界列不得改盤

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止欄號低於下界的請求存成有效棋步
- **前置條件**：Fixture「空盤對局」；時間仍 T0。
- **輸入**：先手送 {operationId: O40, gameId: G, turnNumber: 1, columnNumber: 0 或 8，各自從同一前提建立獨立房況}。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：400 INVALID_COLUMN。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 不變。
- **預期 Red**：回應拒絕但獨立讀到多一手。
- **需求依據**：FR-005、US1-5

#### BE-16 直連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止直連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、2、1、2、1、2 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列4第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6、SC-001

#### BE-17 橫連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止橫連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 1、1、2、2、3、3 逐手送合法落子，前綴無終局。
- **輸入**：第 7 手由先手送 {operationId: O90, gameId: G, turnNumber: 7, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列1第7手。status=finished、result=connect_four、winnerMemberId=先手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 6 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-18 右上斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右上斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 4、4、5、3、7、6、6、1、5、7、4、5、6、4、2 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 6}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄6列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-19 右下斜連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止右下斜連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 6、7、2、5、2、6、5、4、6、5、2、5、4、7、4 逐手送合法落子，前綴無終局。
- **輸入**：第 16 手由後手送 {operationId: O90, gameId: G, turnNumber: 16, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列4第16手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 15 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-20 滿盤和局裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤和局被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 3、6、1、2、3、7、6、5、3、5、1、6、2、3、3、2、4、4、4、5、3、6、2、6、1、1、6、2、5、7、2、7、5、5、7、4、4、4、7、7、1 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 1}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄1列6第42手。status=finished、result=draw、winnerMemberId=null；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-21 滿盤連四裁定

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止滿盤連四被錯判
- **前置條件**：Fixture「空盤對局」，時間 T0，依欄序 5、6、6、3、7、5、7、6、2、4、5、7、2、3、3、1、1、2、1、3、5、6、1、1、1、6、7、2、2、3、7、3、6、2、5、7、4、5、4、4、4 逐手送合法落子，前綴無終局。
- **輸入**：第 42 手由後手送 {operationId: O90, gameId: G, turnNumber: 42, columnNumber: 4}。
- **觀測通道**：回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：200，lastMove 為欄4列6第42手。status=finished、result=connect_four、winnerMemberId=後手；currentMemberId、turnNumber 均為 null，保存結果等於回應。
- **必須不變**：既有 41 手的棋步及席色不變。
- **預期 Red**：最終棋步保存但 result 為 draw。
- **需求依據**：FR-006、US1-6

#### BE-22 終局後拒絕落子

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止終局後再落一子
- **前置條件**：Fixture「七手終局」
- **輸入**：後手以 {operationId: O91, gameId: G, turnNumber: 8, columnNumber: 2} 送出。
- **觀測通道**：HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：409 GAME_FINISHED。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；connect_four 與先手勝方不變。
- **預期 Red**：加入第八手。
- **需求依據**：FR-005、FR-006、FR-016、US1-5

#### BE-23 兩席同步同一最新棋盤

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止同步回傳已確認手數之前的快照
- **前置條件**：Fixture「已確認一手」
- **輸入**：T0 下 A、B 分別以原憑證同步無主體。
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：均 200，同 room、同 game、同盤同手，moveCount=1、turnNumber=2、currentMemberId=後手；youMemberId 各對應本人。
- **必須不變**：會員、先手及 in_progress 結果不變。
- **預期 Red**：其中一頁收到空盤。
- **需求依據**：FR-004、FR-015、US1-4

#### BE-24 不同操作同搶終局手數只確定一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／POST /api/online/rooms/{roomId}/moves、OnlineRoomStore.savedGame
- **意圖**：防止兩個不同操作在同一手數各自提交
- **前置條件**：Fixture「空盤對局」，T0 下依序確認欄1、2、1、2、1、2，共6手，先手仍為 A。
- **輸入**：A 用 O90、O91 同時各送 {gameId: G, turnNumber: 7, columnNumber: 1}，僅 operationId 不同。
- **觀測通道**：並行回應及全部結束後獨立唯讀 savedGame。
- **預期輸出**：恰有一次成功確認第7手，另一操作遭拒。保存棋步恰7手，欄1底部四顆 A，result=connect_four，winner=A。
- **必須不變**：原前6手、兩席位置及暱稱不變。
- **預期 Red**：兩個 operationId 都成功，或者保存兩筆第7手。
- **需求依據**：FR-005、FR-006、FR-016

#### FE-01 雙頁從建房到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／模式、入房、準備及棋盤
- **意圖**：防止兩頁無法共用同一局並看到同一勝方
- **前置條件**：環境「雙頁」與「先手」，小明 A、小華 B 從首頁出發。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華選「線上雙人」，填「暱稱」小華與小明頁上的「房碼」，按「加入房間」。
  3. 小明先按「準備」，等兩頁顯示小明已準備，小華再按「準備」。
  4. 從顯示「輪到你了」者開始交替點欄 1、2、1、2、1、2，在每手雙頁更新後才點下一手。
  5. 先手點欄1完成第7手。
- **觀測通道**：兩頁房碼、暱稱、席色、準備、棋盤、輪替提示與終局。第 1 至 6 手記錄伺服器成功回應與對手畫面更新時間。
- **預期輸出**：
  1. 小明看到新房碼與「等待朋友加入」。
  2. 兩頁同房碼，看到不同且各自正確的席位。
  3. 第一次準備後尚未開局，第二次後雙頁同一 6×7 空盤，同一人先手。
  4. 每步按重力落子，雙頁手數及輪替相同，只有當前玩家可落子。自每手成功確認至對手看到該手與新回合 ≤2.000 秒。
  5. 兩頁七手、欄1底部四顆先手棋、同一勝方，欄全停用。
- **必須不變**：建房後房碼及原席位保持一致。
- **預期 Red**：一頁終局顯示先手勝，另一頁仍能落子。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 舊同步回應不能回退

- **類型**：TDD Slice
- **介面／seam**：F2／棋盤畫面
- **意圖**：防止舊房間版本回退已確認棋盤
- **前置條件**：Fixture「瀏覽器空盤」；保留 B 開局的真實同步回應，先完成 A 的欄1落子並顯示新版於 B。
- **輸入**：向 B 交付先前保留的同房較低 revision 回應。
- **觀測通道**：交付前及交付後首個畫面的盤、手數、提示、欄可用性
- **預期輸出**：交付後仍顯示欄1列1有第1手、手數1、B「輪到你了」。
- **必須不變**：首個新版畫面的盤與可選欄維持一樣。
- **預期 Red**：舊回應把盤清空並停用 B 的欄。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止同機雙人既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「同機雙人」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現先手棋，另一席輪到，待走欄可用。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰入口仍可玩

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單
- **意圖**：防止人機對戰既有落子流程失效
- **前置條件**：環境「雙頁」之一開首頁。
- **輸入**：選「人機對戰」，在空盤點欄1。
- **觀測通道**：棋盤、席位及輪替畫面
- **預期輸出**：欄1底部出現玩家棋，電腦行棋期間停用輸入，電腦合法走一手後輪回玩家。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：點欄後棋盤不更新。
- **需求依據**：FR-017、US1-8

#### FE-05 線上對局使用指定視覺

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上棋盤失去指定棋色與配色
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：依回合在欄1、2各確認一手，聚焦可用的欄3。
- **觀測通道**：兩頁渲染樣式、棋子和欄按鈕
- **預期輸出**：深藍 #0B1630，紅 #F76472、黃 #FFD15C，字體配置為 system-ui, -apple-system, BlinkMacSystemFont, sans-serif，欄3可聚焦且回合有文字。
- **必須不變**：盤面仍為 7 欄×6列。
- **預期 Red**：紅黃同色。
- **需求依據**：FR-018、US1-8

#### FE-06 第三人看到房滿

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：Fixture「瀏覽器雙席等候房」；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、已滿房碼，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「房間已滿」。
- **必須不變**：兩原席位及房碼不變。
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

#### FE-07 第三人看到房碼失效

- **類型**：TDD Slice
- **介面／seam**：F1／加入房間
- **意圖**：防止加入被拒時沒有原因
- **前置條件**：環境「隔離與時間」無房；環境「雙頁」增第三獨立頁。
- **輸入**：小美選「線上雙人」，填暱稱小美、NONE22，按「加入房間」。
- **觀測通道**：小美表單及可用的房內畫面
- **預期輸出**：小美仍在表單，顯示「找不到房間，或房碼已失效」。
- **必須不變**：無，輸入前沒有對應的新資料
- **預期 Red**：小美入房或表單沒有原因。
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-08 驗證

#### DB-04 Store 同步保存本人在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／OnlineRoomStore.sync、members、savedGame
- **意圖**：防止讀取並返回時沒有保存本人在線時間
- **前置條件**：Fixture「已確認一手」；關閉建立前提用的 HTTP context 後才推進時鐘。
- **輸入**：以後手的原雜湊呼叫 sync(R, 後手雜湊, T0+29.999999 秒的 Clock)，先手在 T0+28 秒剛同步。
- **觀測通道**：同步回傳，隨即 於獨立連線讀 `OnlineRoomStore.members(roomId)`；操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：同步回傳 playing；後手 lastSeenAt 等於 T0+29.999999 秒。
- **必須不變**：先手的 lastSeenAt 恰為 T0+28 秒，棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：回傳 playing 但後手讀回仍是 T0。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-3

#### DB-05 定時評估自行保存逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、savedGame、members
- **意圖**：防止定時掃描漏存已到期結果
- **前置條件**：Fixture「已確認一手」；後手 B 在 T0+29 秒同步，A 自 T0 未同步。關掉 HTTP context，獨立 Store 連同庫。
- **輸入**：在 T0+30 秒呼叫 assessRooms(Clock) 一次。
- **觀測通道**：操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：savedGame 的 result=timeout，winner 為 B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；A、B 的 lastSeenAt 不變。
- **預期 Red**：savedGame 仍為 in_progress，直到另一次同步才裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-06 隔離交易： move 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.play(R, A的雜湊, O23, 原請求摘要, G, 2, 2, T0+30秒) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-07 隔離交易： move 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.play(R, B的雜湊, O23, 原請求摘要, G, 2, 2, T0+30秒) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-08 隔離交易： move 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.play(R, B的雜湊, O23, 原請求摘要, G, 2, 2, T0+30秒) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：結果仍為 in_progress，winner=null，棋步仍恰為原第1手。資料層無公開唯讀 room.status，等待狀態由 HTTP 保護。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：操作結果看似被拒絕，獨立首讀卻見到第2手或發起者的 lastSeenAt 被刷新。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### DB-09 隔離交易： sync 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.sync(R, A的雜湊, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-10 隔離交易： sync 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.sync、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.sync(R, B的雜湊, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。 到期 A 的 lastSeenAt 仍為 T0。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-11 隔離交易： leave 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.leave(R, A的雜湊, O23, 原請求摘要, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-12 隔離交易： leave 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.leave(R, B的雜湊, O23, 原請求摘要, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=timeout，winner=B。活躍席位只剩 A。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-13 隔離交易： leave 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.leave(R, B的雜湊, O23, 原請求摘要, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=resignation，winner=A。活躍席位只剩 A。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 resignation。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### DB-14 隔離交易： 雙方到期的move不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.play、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.play(R, A的雜湊, O25, 原請求摘要, G, 1, 1, T0+30秒) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=void，winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 void。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-15 隔離交易： 雙方到期的leave不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：D2、D3／OnlineRoomStore.leave、savedGame、members
- **意圖**：防止公開資料命令回傳後沒有留下應有的棋局與在線紀錄
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。 完成前提後關閉建立前提的 HTTP context，在 T0+30 秒到達前完成關閉，直接 Store 連同一資料庫。
- **輸入**：呼叫 OnlineRoomStore.leave(R, A的雜湊, O25, 原請求摘要, T0+30秒的Clock) 一次。不發第二個同步、其他命令或 assessRooms。
- **觀測通道**：不論 Store 回傳或拒絕，在呼叫結束後且沒有其他寫入時，立即用獨立連線唯讀 savedGame(R)、members(R)。
- **預期輸出**：已提交 result=void，winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：操作已結束，但獨立首讀仍為 in_progress 或結果不是 void。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-16 已確定連四不被定時或到期返回覆寫

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／OnlineRoomStore.assessRooms、sync、savedGame
- **意圖**：防止定時或到期返回改寫已確認的終局
- **前置條件**：Fixture「七手終局」；雙方最後 T0；關閉 HTTP context 並維持同庫。
- **輸入**：在 T0+30 秒評估一次 assessRooms(Clock)，首讀後再以 A 原雜湊同步；在 T0+31 秒各操作再跑一次，逐次首讀。
- **觀測通道**：每個操作後立即唯讀 savedGame(R)、members(R)。
- **預期輸出**：四次首讀均為 connect_four、勝方為先手 A，兩席最後時間保持 T0，七手棋序完全相同。
- **必須不變**：房間原棋局識別、先手、七手及勝方不變。
- **預期 Red**：評估或到期同步把結果改為 void，或刷新已過期身分。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-25 對局成員離開只認輸一次

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止主動離房重送破壞已保存的認輸結果
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：小明以 {operationId: O20} 離開，首讀後重送。
- **觀測通道**：兩回應；首次回應後、重送前及重送後各讀 savedGame、members。
- **預期輸出**：兩次 200、原收據相同、room=null；第一次首讀 result=resignation，winner=小華，且活躍席位只剩小華。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；重送前後裁定與小華 lastSeenAt 相同。
- **預期 Red**：第一次首讀仍在下棋，或重送覆寫勝方。
- **需求依據**：FR-008、FR-010、FR-016、US2-1

#### BE-26 5 秒正好暫停並拒絕在線玩家

- **類型**：TDD Slice
- **介面／seam**：B2、B3／POST /api/online/rooms/{roomId}/sync、POST /api/online/rooms/{roomId}/moves
- **意圖**：防止把 5 秒離線門檻作成大於 5 秒
- **前置條件**：Fixture「已確認一手」；A 未再同步，後手 B 於 T0+4 秒同步。
- **輸入**：各獨立樣本在 T0+4.999999 秒、T0+5 秒及 T0+5.000001 秒，由 B 先同步，再送 {operationId: O21, gameId: G, turnNumber: 2, columnNumber: 2}。
- **觀測通道**：B 的同步／落子回應與落子後 savedGame
- **預期輸出**：界線前 playing、A online，落子 200。到達及越過時 paused、A away，落子 409 GAME_PAUSED。
- **必須不變**：拒絕列維持第1手、原先手、in_progress、無勝方。
- **預期 Red**：在 5 秒正好仍接受第2手。
- **需求依據**：FR-005、FR-009、US2-2

#### BE-27 重啟同資料庫保有原席和棋步

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止重啟後遺失棋局及原座位
- **前置條件**：Fixture「已確認一手」；A 自 T0 未同步，B 在 T0+28 秒同步。
- **輸入**：停止 HTTP 服務，以同 MySQL 重啟，T0+29 秒 A 用原憑證同步。
- **觀測通道**：重啟前參照與新服務第一個 A 同步回應
- **預期輸出**：200，room、youMemberId、game.id、棋盤與先手與原值相同，第1手欄1列1、moveCount=1、目前後手、下一手2、playing、in_progress、無勝方。
- **必須不變**：原房碼與兩席的顏色、名稱不變。
- **預期 Red**：回到新房、空盤或錯誤席位。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-28 一人到期後等另一人返回

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止一人到期時把仍可回來的離線對手提前裁成輸贏
- **前置條件**：Fixture「已確認一手」；A 最後 T0，B 最後 T0+2 秒，無其他同步。
- **輸入**：A 在 T0+30 秒同步；B 在 T0+31 秒以原憑證同步。
- **觀測通道**：兩個同步回應及各回應後 savedGame、members
- **預期輸出**：A 得 200，paused、A expired、B away、canAct=false，無勝方。B 同步後得 200、finished、timeout、B 獲勝。
- **必須不變**：初次同步後兩席 lastSeenAt 仍為 T0、T0+2 秒；棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：A 首次讀到 B 勝或 A 的期限被刷新。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 雙方到期作廢

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止雙方同於門檻到期仍分出勝方
- **前置條件**：Fixture「已確認一手」；雙方最後 T0。
- **輸入**：A 在 T0+30 秒及 T0+31 秒各以原身分同步。
- **觀測通道**：兩個回應及各回應後 savedGame、members
- **預期輸出**：兩次 200，狀態 finished、result=void、winnerMemberId=null、canAct=false，首次保存已為 void。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；兩席 lastSeenAt 不變。
- **預期 Red**：第一個回應顯示發出請求的一方獲勝。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-30 合法落子不確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／POST /api/online/rooms/{roomId}/moves、members
- **意圖**：防止落子延長行棋者的重連期限
- **前置條件**：Fixture「空盤對局」；兩席最後時間 T0。
- **輸入**：T0+4 秒先手送 {operationId: O22, gameId: G, turnNumber: 1, columnNumber: 1}。
- **觀測通道**：HTTP 回應及 於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200、確認第1手，A 與 B 的 lastSeenAt 仍為 T0。
- **必須不變**：原房席與先手不變。
- **預期 Red**：200 且 A 的 lastSeenAt 變成 T0+4 秒。
- **需求依據**：FR-010、US2-4

#### BE-31 move 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。互換先手設定，Fixture 的第1手改由 B，A 是原當前玩家。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-32 move 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：409 GAME_FINISHED，應已保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-33 move 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止move在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/moves {operationId: O23, gameId: G, turnNumber: 2, columnNumber: 2}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：409 GAME_PAUSED，仍待 B 回來，無人獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。兩席 lastSeenAt 不變。
- **預期 Red**：錯誤實作會把 B 的落子當成返回並增加第2手。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-34 sync 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，finished、result=timeout，B 獲勝、A canAct=false。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-35 sync 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/sync
- **意圖**：防止sync在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/sync（無主體），在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，finished、result=timeout，B 獲勝。首讀的結果與回應一致。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-36 leave 在 30 秒時由到期席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：A 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：403 RECONNECT_EXPIRED，應先保存 timeout、B 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。A 未離席且 lastSeenAt 仍為 T0。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-37 leave 在 30 秒時由在線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+29 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，離開回應 room=null，保存 timeout、B 獲勝，沒有改判認輸。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會讓保存結果停在 in_progress，或讓目標命令覆蓋 timeout。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-38 leave 在 30 秒時由可續局的離線席發出

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止leave在重連期限交會時採用過時資格與裁定
- **前置條件**：Fixture「已確認一手」；A 最後同步 T0，B 最後同步 T0+2 秒。目標請求在 T0+30 秒。
- **輸入**：B 送 POST /api/online/rooms/{roomId}/leave {operationId: O23}，在觀測前不發其他請求。
- **觀測通道**：首個 HTTP 回應；立即 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`；若席位仍有效再讀 members。
- **預期輸出**：200，離開回應 room=null，保存 resignation、A 獲勝。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同。
- **預期 Red**：錯誤實作會將仍有資格的 B 拒絕或先判 B 逾時勝。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-39 雙方到期的move不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B2／POST /api/online/rooms/{roomId}/moves
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25, gameId: G, turnNumber: 1, columnNumber: 1}，之後不發同步。
- **觀測通道**：首個 HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-40 雙方到期的leave不能產生新效果

- **類型**：TDD Slice
- **介面／seam**：B3／POST /api/online/rooms/{roomId}/leave
- **意圖**：防止兩席到期後由到期命令建立棋步或認輸結果
- **前置條件**：Fixture「空盤對局」；兩席最後同步 T0，請求時 T0+30 秒，先手 A。
- **輸入**：A 送 {operationId: O25}，之後不發同步。
- **觀測通道**：首個 HTTP 回應與 操作完成後立即在獨立連線讀 `OnlineRoomStore.savedGame(roomId)`、於獨立連線讀 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403 RECONNECT_EXPIRED；首讀 result=void、winner=null。
- **必須不變**：空盤、兩席及其 lastSeenAt 不變。
- **預期 Red**：首讀仍 in_progress 或誤判 resignation。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-08 斷線、原位返回和到期的雙頁流程

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3／棋盤及等待重連
- **意圖**：防止頁面在暫離後遺失原席或顯示錯誤裁定
- **前置條件**：Fixture「瀏覽器空盤」，環境「隔離與時間」與「雙頁」。
- **輸入**：
  1. A 在欄1落第1手，保持兩頁原憑證。
  2. 隔離 A 的同步，B 的最後同步為 T0+4 秒，推時鐘到 T0+5 秒，B 保持同步並點欄2。
  3. 保持 B 前景並在 T0+28 秒同步，T0+29 秒讓原 A 頁恢復連線並重整。
  4. 獨立一局重走第1、2步，讓 A 持續隔離到 T0+30 秒，B 在 T0+29 秒同步後再於門檻同步。
- **觀測通道**：兩頁原房碼、座位、手數、回合及欄按鈕，觀察 B 的等待及勝方提示。
- **預期輸出**：
  1. 兩頁第1手落欄1列1，B 是當前玩家。
  2. B 顯示「等待重連」且無法點出第2手。
  3. A 回到原房與原位，兩頁保留第1手與 B 的原回合，B 可落子。
  4. B 顯示自己因對手重連逾時而獲勝，全部欄鎖定。
- **必須不變**：同一局的原席位、房碼與第1手落點在暫停及返回後保持相同。
- **預期 Red**：原頁重整後回到線上入口，無法取回原座位。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-09 原對手畫面顯示認輸勝利

- **類型**：TDD Slice
- **介面／seam**：F3／離開房間
- **意圖**：防止主動離開後對手畫面仍能落子
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華的結果、棋盤與欄按鈕
- **預期輸出**：顯示「小華獲勝。小明已認輸」，各欄停用。
- **必須不變**：空盤不變。
- **預期 Red**：小華畫面仍顯示可落子。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-10 驗證

#### BE-41 訊息按確認順序、跨服務保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息快照看似正確但重啟後順序或內容遺失
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 送 {operationId: O30, messageText: 你好}，B 收到成功後再送 {operationId: O31, messageText: 好棋}；立即以兩原憑證各讀 GET，續以同資料庫重啟再讀。
- **觀測通道**：兩 POST 收據、各 GET 回應、savedGame、members
- **預期輸出**：兩 POST 200，兩 GET 均 200，排序為 sequenceNumber 1 小明 你好、2 小華 好棋，senderMemberId 為相應原會員；重啟仍相同。
- **必須不變**：棋局識別、先手、已確認棋步及其欄位與輸入前相同；result、winner 與兩席 lastSeenAt 不變。
- **預期 Red**：重啟後清單為空或第2則排在第1則前。
- **需求依據**：FR-010、FR-012、FR-015、SC-004、US3-1

#### BE-42 同一聊天操作重送只存一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息成功重送取得第二個序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 以同一 {operationId: O30, messageText: 好棋} 並行送兩次。
- **觀測通道**：兩回應與其後原身分唯讀 GET
- **預期輸出**：兩次 200，收據訊息序號同為1，GET 恰有 1 則小明的好棋。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：GET 出現兩則同文訊息。
- **需求依據**：FR-012、FR-016

#### BE-43 同房不同訊息並行仍有唯一順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／POST /api/online/rooms/{roomId}/messages、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止不同合法訊息並行分得同一序號
- **前置條件**：Fixture「已確認一手」；時間 T0。
- **輸入**：A 送 {operationId: O30, messageText: 先看這欄}，B 並行送 {operationId: O31, messageText: 收到}。
- **觀測通道**：兩收據與完成後雙方 GET
- **預期輸出**：兩次 200，各得不同序號；兩 GET 均按 1、2 升序，序號與原發送收據及發訊者配對。
- **必須不變**：第1手及原回合由成功快照保持。
- **預期 Red**：一則訊息遭覆蓋或兩收據序號相同。
- **需求依據**：FR-012、FR-016

#### BE-44 房外讀取被拒

- **類型**：TDD Slice
- **介面／seam**：B4／GET /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：GET 以 C 的獨立憑證與指定 roomId，無主體。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-45 房外傳送被拒

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止房碼持有人獲得聊天權限
- **前置條件**：Fixture「房內已有兩則」；C 只知道房碼和房 id。
- **輸入**：POST 以 C 的獨立憑證與指定 roomId，{operationId: O32, messageText: 打擾}。
- **觀測通道**：C 的 HTTP 回應，其後 A 的唯讀 GET
- **預期輸出**：C 回 403 ROOM_FORBIDDEN，整份回應不含房間快照、訊息、發訊者及會員資料。
- **必須不變**：A 的清單仍為第1則小明你好、第2則小華好棋。
- **預期 Red**：C 取得任一則訊息或 A 的清單新增打擾。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-46 純空白的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的純空白條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 兩個 ASCII 空格}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_BLANK。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### BE-47 長度合規的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的長度合規條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 99 或 100 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：200，原文逐碼位相同並分配序號3。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。
- **預期 Red**：100 個碼位因被算為 200 個 UTF-16 單位而遭拒。
- **需求依據**：FR-013、US3-2

#### BE-48 超出上限的內容

- **類型**：TDD Slice
- **介面／seam**：B4／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止聊天內容的超出上限條件判斷錯誤
- **前置條件**：Fixture「房內已有兩則」；每個長度使用獨立房況。
- **輸入**：A 送 {operationId: O32, messageText: 單碼位 😀 重複 101 次}。
- **觀測通道**：回應及 A 的唯讀 GET
- **預期輸出**：400 MESSAGE_TOO_LONG。
- **必須不變**：原第1、2則的序號、暱稱與文字不變。總數恰為 2。
- **預期 Red**：回 200 且保存第3則。
- **需求依據**：FR-013、US3-2

#### BE-49 期限交會時到期席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=timeout、winner 為 B。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-50 期限交會時在線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+29 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=timeout、winner 為 B。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-51 期限交會時可續局離線席送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+2 秒，目標 T0+30 秒。
- **輸入**：B 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：200，訊息總數3，新增末筆原文仍在嗎。 已保存 result=in_progress、無勝方。 回應 room.status=paused。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 B 已被視為返回或提前獲勝。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-52 期限交會時雙方均到期送訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／POST /api/online/rooms/{roomId}/messages
- **意圖**：防止訊息命令跳過重連期限的保存規則
- **前置條件**：Fixture「房內已有兩則」；A 最後 T0，B 最後 T0+0 秒，目標 T0+30 秒。
- **輸入**：A 送 {operationId: O32, messageText: 仍在嗎}，期間不發其他指令。
- **觀測通道**：首個 HTTP 回應，立即唯讀 savedGame、members，其後由仍有會籍的席位 GET messages。
- **預期輸出**：403 RECONNECT_EXPIRED，訊息總數仍2。 已保存 result=void、無勝方。
- **必須不變**：兩席 lastSeenAt 及已確認棋步維持原值；原前兩則同序同文。
- **預期 Red**：命令返回時 保存結果仍 in_progress，待背景同步才修正。
- **需求依據**：FR-010、FR-012、FR-015、FR-016

#### BE-53 同一終局與訊息跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／POST /api/online/rooms/{roomId}/sync、GET /api/online/rooms/{roomId}/messages
- **意圖**：防止恢復同房只讀回棋步或訊息其中一項
- **前置條件**：Fixture「房內已有兩則」；在 T0 補完欄序 2、1、2、1、2、1 至七手，由先手 A 獲勝。
- **輸入**：同 MySQL 重啟，T0+1 秒原 A 同步後讀 GET。
- **觀測通道**：重啟前的最後落子回應、重啟後同步與 GET
- **預期輸出**：仍是原 room、member、game，七手、欄1有4顆 A 棋，result=connect_four、勝方 A、無下一手；兩則原文、作者與順序相同。
- **必須不變**：原房碼、席色、盤及結果不變。
- **預期 Red**：有盤但找不到舊訊息，或訊息齊全但終局變 in_progress。
- **需求依據**：FR-011、FR-012、FR-015、SC-004、US3-1

#### FE-10 三頁交換訊息、驗證房外限制及重整

- **類型**：Acceptance Journey
- **介面／seam**：F2、F4、B4／聊天與原頁返回
- **意圖**：防止房內訊息不能按原順序跨頁及重整取回
- **前置條件**：Fixture「瀏覽器空盤」；環境「雙頁」增獨立小美頁；A 先下欄1。
- **輸入**：
  1. 小明的聊天輸入區送「你好」，等小華讀到。
  2. 小華送「好棋」。
  3. 小美獨立頁在僅知房碼及房 id 下讀取該房訊息。
  4. 小明原分頁重整，回到聊天室。
- **觀測通道**：A、B 的聊天清單、棋盤與輪替，小美頁的確切 GET 回應。
- **預期輸出**：
  1. 兩房內頁列出小明的「你好」。
  2. 兩頁清單依序是小明「你好」、小華「好棋」。
  3. 小美收到 403 ROOM_FORBIDDEN 且訊息數為 0。
  4. 小明回原房，清單的兩則作者、內容及排序保持。
- **必須不變**：第1手在欄1列1，輪到小華，聊天室操作期間保持。
- **預期 Red**：小明重整後順序顛倒，或小美收到一則房內訊息。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 聊天標記以文字呈現

- **類型**：TDD Slice
- **介面／seam**：F4／聊天清單
- **意圖**：防止聊天標記被當成畫面指令
- **前置條件**：Fixture「瀏覽器空盤」。
- **輸入**：A 在聊天區傳送 `<b>將軍</b>`。
- **觀測通道**：B 聊天清單的文字與元素
- **預期輸出**：字面顯示 `<b>將軍</b>`，該訊息只有字元文本，沒有由內容建立的粗體元素。
- **必須不變**：原盤與回合不變。
- **預期 Red**：B 只看到被格式化的將軍。
- **需求依據**：FR-014、US3-3

#### FE-12 聊天驗證顯示「請輸入訊息」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入兩個空格並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「請輸入訊息」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

#### FE-13 聊天驗證顯示「訊息最多 100 字」

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕訊息時沒有對應提示
- **前置條件**：Fixture「瀏覽器有兩則」。
- **輸入**：A 輸入101 個「好」並送出。
- **觀測通道**：原清單、輸入內容與錯誤區
- **預期輸出**：顯示「訊息最多 100 字」。
- **必須不變**：草稿仍是原輸入，清單保持原兩則及順序。
- **預期 Red**：未顯示錯誤或清掉原草稿。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁從成功確認至對手看到該手及新回合 ≤2 秒 | Acceptance Journey 逐手斷言 | FE-01 | 固定數值門檻可直接斷言，沒有統計比例要求 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 | US1 | BE-02、BE-03、BE-04、BE-09、FE-06、FE-07 |
| FR-003 | US1 | DB-02、BE-05、FE-01 |
| FR-004 | US1 | DB-03、BE-10、BE-11、BE-23、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-02、BE-10、BE-11、BE-12、BE-13、BE-14、BE-15、BE-22、BE-24、FE-01、DB-06、DB-07、DB-08、BE-26、BE-31、BE-32、BE-33 |
| FR-006 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、BE-22、BE-24、FE-01 |
| FR-007 | US1 | BE-08、BE-09 |
| FR-008 | US2 | DB-13、BE-25、BE-38、FE-09 |
| FR-009 | US2 | DB-04、BE-26、FE-08 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-25、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、FE-08、BE-41、BE-49、BE-50、BE-51、BE-52 |
| FR-011 | US1、US2、US3 | BE-06、DB-04、BE-27、FE-08、BE-53 |
| FR-012 | US3 | BE-41、BE-42、BE-43、BE-49、BE-50、BE-51、BE-52、BE-53、FE-10 |
| FR-013 | US3 | BE-44、BE-45、BE-46、BE-47、BE-48、FE-10、FE-12、FE-13 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-23、DB-04、DB-05、DB-16、BE-27、BE-28、BE-29、FE-08、BE-41、BE-49、BE-50、BE-51、BE-52、BE-53、FE-10 |
| FR-016 | US1、US2、US3 | BE-01、BE-02、BE-03、BE-05、BE-06、BE-07、BE-11、BE-22、BE-24、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、BE-25、BE-29、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、BE-37、BE-38、BE-39、BE-40、BE-42、BE-43、BE-49、BE-50、BE-51、BE-52 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | BE-16、FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | BE-11 |
| SC-004 | US2、US3 | BE-27、BE-41、BE-53、FE-10 |
| SC-005 | US3 | BE-44、BE-45、FE-10 |

- 僅前端驗證 FR-014、FR-017、FR-018、NFR-001、SC-002。斷言目標為畫面、端到端延遲或原玩法。
- 僅後端驗證 FR-007、FR-016、SC-003。斷言目標為 HTTP 併發、重送收據與保存效果。

## 風險與未涵蓋

- 參考包含公開宣告與查詢摘錄，實際認證、交易、排程與應用接線待驗。結構查核不等於執行功能測試。
- HTTP online context 宣告每 1 秒排程。可注入時鐘、啟停 context、跨 HTTP 重啟保留同庫。沒有已證實的 HTTP 排程停用、單步或作者事件。凍結業務時間不會停排程；排程可能在命令回應前完成裁定。
- 公開唯讀 Store 能讀已提交棋步、勝方、結果與活躍席時間，未公開讀取等待狀態、revision、收據或全房終局寫入歷程。拒絕時若只能觀察等候狀態，無法證明其獨立提交時點。
- 缺少可控且已驗證的 MySQL 部分寫入失敗點及跨層提交順序證據。安排重送、並行操作及重啟，定時評估的寫入失敗、回滾及補做未具可重現條件。
- 沒有正式 UI selector 或電腦策略基準。用 UI 規劃的文字及可操作效果測試。延遲只在 NFR-001 指定本機環境量測。
- 暫停的下手欄位依合約可保留。各案例比較暫停狀態、欄停用及原回合回復。若兩個拒絕理由同時成立，依產品規格的可見效果斷言，只有分支可隔離時比對特定錯誤代碼。
- HTTP 的歸因限制適用 BE-31、BE-32、BE-33、BE-39、BE-34、BE-35、BE-36、BE-37、BE-38、BE-40、BE-49、BE-50、BE-51、BE-52、BE-29、BE-28。排程可先提交相同終局，隨後同步也能補正。公開 Store 隔離案只證明對應公開資料交易的保存，不聲稱證明 HTTP 請求必經該交易。沒有 B4 公開 Store／服務寫入口，也沒有 HTTP 排程控制，因此聊天只驗 HTTP 回應、唯讀清單與保存終態，無法證明聊天端點本身何時提交獨立裁定。
- 等候狀態未提供公共持久化讀取。BE-33 與 BE-51 的等待回應、未新增棋步及未續期可直接斷言，但不能從 savedGame 的 in_progress 證明 room.status 已提交為 paused。
- 未強制兩個競爭交易在鎖內順序。BE-03、BE-11、BE-24、BE-42、BE-43 使用結果集合與最終唯讀資料驗證安全性。分先後的案例以前一成功回應或到達指定 Clock 界線作屏障。
