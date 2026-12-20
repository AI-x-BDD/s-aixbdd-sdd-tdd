# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：`specs/001-connect-four-online/` 下的 spec.md、plan.md、techstack.md、research.md、contracts/openapi.yaml、data/data-model.dbml、ui/plan.md。
- **不納入**：
  - 公開配對、會員、排行榜、對戰技能、線上再戰或單方重開、跨裝置接管、歷史對局清單，均依 spec.md 的 Out of Scope 排除。沒有排除任何 FR、NFR 或 SC。未能驗證的行為部分列在風險段。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立房、席、棋局、實際棋步和快照入口 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已驗證的入房、準備、棋步、離房及首讀 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用既有棋局與原身分續局，重啟後驗同房聊天 |

- NFR-001 是可直接斷言的單次門檻，由 FE-01 量測。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3–5 模式、入房、準備與視覺 | US1 | 前端畫面 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3–5 棋盤、回合、終局、舊快照 | US1 | 前端畫面 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3–5 暫離、續局、裁定 | US2 | 前端畫面 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3–5 聊天、權限及原文 | US3 | 前端畫面 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | contracts/openapi.yaml rooms、join、ready | US1 | 後端和資料 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | contracts/openapi.yaml moves、GameSnapshot | US1、US2 | 後端和資料 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | contracts/openapi.yaml sync、leave、info.description | US1、US2、US3 | 後端和資料 |
| B4 | 房內訊息 | 後端（前端 → 後端） | contracts/openapi.yaml messages、MessageList | US3 | 後端和資料 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data/data-model.dbml d1_room_membership | US1、US2、US3 | 後端和資料 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data/data-model.dbml d2_game | US1、US2、US3 | 後端和資料 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data/data-model.dbml d3_presence | US2 | 後端和資料 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data/data-model.dbml d4_messages | US3 | 後端和資料 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端和資料 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 整合與持久化 | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面 | F1、F2、F3、F4 | Playwright Chromium，與真服務整合 | `npm --prefix connect-four/frontend run test:e2e` |

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### US1

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.registerRoom/joinRoom/ready/play/members/moves/savedGame` | D1、D2 | MySQL 席位、棋步、重送一致性、首讀保存結果 | HTTP 憑證解析、畫面 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、房滿、唯一開局、錯誤和原收據 | 真實頁面呈現 |
| `POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B2、B3 | 行棋授權、切換、裁定、舊快照來源、釋位 | 舊快照到達後的頁面處理 |
| 「線上雙人」「同機雙人」「人機對戰」至等候和對局畫面 | F1、F2 | 模式、配色、走棋限制、對手頁面延時 | 落子交易先後和確切儲存路徑 |

### US2

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `OnlineRoomStore.play/leave/sync/assessRooms`、首讀 `savedGame/moves/members` | D2、D3 | 單一操作在相同憑證摘要、時間、原輪次及真 MySQL 下的已提交效果；獨立定時動作；禁止落子／離開續期 | HTTP 接線、Bearer 解析、排程實際掛載、聊天寫入；members 只讀有效席，無 room.status 唯讀入口 |
| `POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B2、B3 | 角色資格、到期回應、重啟恢復、原收據與裁定可見 | 排程當時先寫仍可能使斷言通過；同步不是唯讀 |
| 「離開房間」及原頁回復流程 | F3 | 等待／逾時提示、原席重整、鎖盤、認輸確認 | 裁定精確寫入者 |

### US3

| seam | 介面 | 能抓到 | 抓不到 |
| --- | --- | --- | --- |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 真 MySQL 經 HTTP 保存、權限、排序、重啟、提交與重送；GET 為訊息唯讀 | 排程也可能先提交裁定，無獨立聊天寫入口宣告 |
| 房內聊天、原頁重整及房外嘗試 | F4 | 暱稱和順序、以純文字呈現、無權回饋 | 真資料庫寫入順序或先前被同步改寫的裁定 |

公開入口依 plan.md 盤點、contracts/openapi.yaml、research.md §2–4 與對應參考宣告規劃，尚待實作。定時動作依 `OnlineRoomStore.assessRooms(Clock)` 公開規劃。Domain 的 `OnlineRoom.play/resign/evaluate/checkIn` 可驗記憶體規則，對應交易證據取自 Store 或 HTTP。

### 期限操作的候選邊界與首次觀測

依據：`specs/001-connect-four-online/spec.md` FR-005、FR-008～FR-011、FR-012、FR-015、FR-016；同目錄 `contracts/openapi.yaml` 的 info.description、moves、leave、sync、messages；`data/data-model.dbml` D1～D4；`research.md` §2～4 及其連結的 Java 宣告與讀取摘錄。

| 情境與案例 | 可維持原角色、前提、事件先後與效果的選擇 | 其餘公開候選與缺少的證據 |
| --- | --- | --- |
| 落子時，到期小明／在線小華、到期小明／暫離小華、雙方到期小華（DB-07～DB-11；BE-20～BE-24） | 同房、同席憑證摘要、正確下一手、空欄、t+30；選 `OnlineRoomStore.play` 的真 MySQL 交易，先讀 `savedGame/moves/members`；保留 B2 Bearer、錯誤及落子禁止。 | HTTP 與 `OnlineRoomService.play` 接受原玩家身分，但前者有排程，後者的獨立建構、Clock 和交易接線無證據。`OnlineRoom.play` 缺憑證、期限及提交；`addMove` 無原身分與裁定；`evaluate/assessRooms/sync` 可另判或續期，不能代替落子。 |
| 離房時，到期小明／在線小華、到期小明／暫離小華、雙方到期小華（DB-12～DB-16；BE-25～BE-29） | 同房、同席憑證摘要、仍保有原會籍，t+30；選 `OnlineRoomStore.leave`，首讀裁定與席位。在線小華只釋原席且保持逾時勝，暫離仍有資格的小華主動離開則由小明獲認輸勝。保留 B3 的原 Bearer、離房回應及實際接線。 | HTTP 與 `OnlineRoomService.leave` 的隔離限制同上。`OnlineRoom.resign/finish` 缺期限、授權、釋位及提交；`assessRooms/sync` 不會完成原玩家的離房，且能先寫裁定。 |
| 同步時，到期小明／在線小華、到期小明／暫離小華、雙方到期小華（DB-17～DB-21；BE-30～BE-34） | 同房同原憑證摘要，t+30；選 `OnlineRoomStore.sync` 並比對回傳 Room 狀態、首讀裁定與在線時間。暫離小華會透過同步返回並獲勝，同時到期者僅讀；保留 B3 資格、快照與續局接線。 | HTTP 與 `OnlineRoomService.sync` 的隔離限制同上。`OnlineRoom.checkIn/evaluate` 缺原憑證與提交；`assessRooms` 無原發起者及續期效果；其他命令無續期權。 |
| 定時評估無房內請求：在線對手、對手仍可返回、其後到期、同時到期（DB-22～DB-25） | 關閉 HTTP 後，以 `assessRooms(Clock)` 提供唯一執行者，在指定的 t+30 或 t+54 首讀。 | `OnlineRoom.evaluate` 只提供規則運算；HTTP 同步會引入房內身分和續期；Spring 定時接線在參考中不是公開測試入口，無執行證據。DB-23 只能確認保持進行中、沒有提早裁定，見風險。 |
| 期限前拒絕的同一手於 t+30 重送（DB-26、BE-35） | 用同席、同識別及同請求摘要執行 `OnlineRoomStore.play`，分別在首次拒絕及重送返回後首讀。B2 核對原 HTTP 錯誤與接線。 | 原錯誤可由收據直接回覆，不能證明做了期限判定。HTTP 排程可先判，小明與小華的同步可另判或改時計。使用新 operationId 不能測收據路徑；DB-07～DB-11 只覆蓋首次命令。 |
| 聊天時，到期小明／在線小華、到期小明／暫離小華、雙方到期小華（BE-43～BE-47） | 保留 B4 HTTP 的原 Bearer、原房、內容有效的 POST 與首讀。訊息 GET 只取證原順序及有無新增，仍有效的兩個小華個案核對收據、成功保存、不改盤或續期。 | 參考 Service/Store/Domain 無相同身分與交易的聊天寫入宣告。GET 缺發送；`assessRooms` 和同步可先裁定但不能提交訊息；現有 HTTP 環境無排程隔離，故裁定寫入歸因未覆蓋。 |
| 舊回應、同房加入與重送、拒絕後的盤／訊息（FE-02；DB-01～DB-03、BE-01～BE-12、BE-36～BE-42） | 沿用公開 UI、HTTP 與 Store；首讀發生在補位、第二命令或更新快照前。FE-02 用同頁獨立落子回應建立新版本，交付舊回應後的首次畫面核對前暫扣其餘新回應。BE-07 的同手重送驗提交次數與原收據，不推定交易先後。 | 新輪詢可能立即修正舊畫面；加住相同席或再送內容可能掩蓋第一次未保存，不能當首次觀測。此類首讀採成員、棋局、棋步或只讀訊息，避免改寫。 |

反查保護：
- 若同一命令回傳正確錯誤卻漏存終局，在沒有 HTTP context 的 DB-07、DB-08、DB-11～DB-13、DB-15～DB-18、DB-20～DB-22、DB-24～DB-26，首讀的 result 或 winner 失敗。若先續期再判資格，已到期同步的 lastSeenAt 及快照資格不符；若把聊天、落子或離房當作返回，成功或拒絕後成員時間及席位斷言會失敗。已被釋出的席位時間無法從 members 讀回。
- 若只回傳暫停卻漏存 `room.status`，DB-19 的同步回傳可檢查 `Room.status`，BE-32 可檢查快照狀態；但產生快照時仍可能重算，而 `savedGame` 只見未終局。受影響的資料分支與補證條件列於風險。
- 若拒絕結果正確卻多存棋步、刪席或多存一則，BE-08～BE-12 的首讀欄序、拒絕離房案例的原席集合，以及聊天拒絕案例授權可讀的清單斷言會失敗。雙方到期時缺少有權讀者，所缺證據列於風險。
- 若最後一手改成正確回應、錯誤保存，BE-13～BE-17 的首讀裁定失敗。若重送覆蓋裁定，BE-18 在重送後的保存值及 FE-06 到期後原頁取得結果會失敗。若丟掉已確認聊天，BE-36 的重啟 GET 會失敗；若渲染時把標記解析成元素，FE-08 的可見原文字會失敗。
- 模式回歸沿用 FE-03～FE-05 的交替棋色、電腦合法最低空位及樣式；FE-01 沿用落子確認到對手同時顯示新棋步和回合的 2 秒門檻。這些結果由同次畫面操作直接觀察。

## 測試資料與環境

### 環境

- **資料隔離**：每個案例及每個資料列重建獨立 MySQL 8.4 Testcontainers `connect_four_test`，用專案 Flyway 遷移。重啟案例保留該案例資料庫。開發資料與測試資料獨立。
- **時間**：業務時鐘 t0 = 2026-12-13T00:00:00Z。文中 t+N 指同一時基加 N 秒。一般非期限案例維持 t0；期限案例只有列出的事件更新時鐘或玩家最後確認時間。前端以兩個獨立、連線中且無額外網路延遲的前景瀏覽器情境驗收；晚到舊回應案例另外扣留指定舊回應。
- **先手**：依 research.md §4 固定小明為先手，檢查兩頁一致。隨機性分布未定義。必要時依首手回應取得身分，不將回傳房碼或 UUID 寫死。
- **角色與操作識別**：小明、小華、小美使用獨立生成的分頁 Bearer；小明紅、小華黃。O1～O9 表示各原操作者依序分配的不同 UUID，重送沿用原值。重複的數字以人與個別 Fixture 區隔。Store 傳同一原 Bearer 的摘要及同一命令有效輸入摘要，按 DBML D1；不同 payload 產生不同摘要。SEQ 欄序的每手使用該名玩家尚未使用的 operationId、最新 gameId、1 起算的下一手。
- **分層控制**：research.md §3–4 的參考環境可重用同一資料庫並控制 Clock。資料案例完成遷移與具名 Fixture 後關閉 HTTP context，且不啟動頁面與輪詢；獨立 Store 公開方法使用該環境 MySQL 連線。HTTP 案例不假設有排程開關。前端保留真 HTTP 與獨立身分。
- **首次取證**：唯讀 Store 成員、棋步及已保存棋局依摘錄 SELECT。先取依法受保護的資料，再送會續期或改判的同步。GET 訊息只取證訊息且不改棋局或在線時間。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 一席資料房 | 小明在 CFTEST 紅席，未準備 | 依 DB-01 以 registerRoom(測試房 UUID, CFTEST, 小明 UUID, 小明, 原摘要, O1, 請求摘要, t0) | US1 DB-01 之後 |
| 一席 HTTP 房 | 小明紅席，未準備，原房碼 | 小明 POST /api/online/rooms，nickname=小明、O1 | US1 BE-01 之後 |
| 雙席等候 | 原房小明紅、小華黃，兩人未準備 | 從一席 HTTP 房，另用小華原 Bearer POST /api/online/rooms/join，nickname=小華、原 code、O1 | US1 BE-01 之後 |
| 空盤對戰 | 同房兩人已準備、先手小明、0 手 | 從雙席等候，兩人以各自 O2 POST /api/online/rooms/{roomId}/ready | US1 BE-03 之後 |
| 一手對戰 | 欄 1 底紅、手數 1、輪到小華 | 從空盤對戰，小明以 O3 POST /api/online/rooms/{roomId}/moves，gameId 為開局回傳值、turnNumber=1、columnNumber=1 | US1 BE-06 之後 |
| 期限房 | 開局後一手，玩家的 t0 在線時基可讀 | 從一手對戰，原小明及原小華在 t0 各 POST /api/online/rooms/{roomId}/sync | US1 BE-06 之後 |
| 雙頁空盤 | 兩頁分別持原席，棋盤空，輪到小明 | 依 FE-01 前兩步，在兩個獨立頁面建房、加入及準備 | US1 FE-01 之後 |
| 雙頁一手 | 雙頁同佈局，欄 1 底紅、輪到小華 | 從「雙頁空盤」在小明頁按欄 1，兩頁各確認一手及小華回合 | US1 FE-01 之後 |
| 有一則訊息 | 一手對戰內小明已發「你好」 | 小明用 O8 POST /api/online/rooms/{roomId}/messages，messageText=你好 | US3 BE-36 之後 |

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

- 「等於」「相同」「維持」「原」指以已取得的相應值逐一比對，清單依明示順序，盤面依指定列欄。
- 「恰好」「只有」「空」「無」「不含」分別比對數量與成員、null 或空集合，以及欄位與內容均未回傳。布林值使用 true／false，整數手數精確比較。
- 「更晚」「≤」以同一單調時基，落子確認到對手兩個畫面條件同時成立的時間差以秒比較。期限以時間戳相減；t+29.999 距 t0 為 29.999 秒，t+30 含等號。暫離 5 秒，重連 30 秒。
- 房與棋局 ID、席 ID、回傳房碼引用相應建房、加入或準備回應。棋盤自頂至底，欄左到右；落點列從底開始。逐碼位比較原文字、不做 Unicode 正規化。
- 狀態、錯誤碼及顯示文字按 OpenAPI 和 UI 文件原文。未逐字指定的提示只核對走到相應狀態。目標落子拒絕的棋步不變與獨立到期結果各自取證。

### US1 與朋友從建房玩到終局（開發順序 1）

- **Independent Test**：由 FE-01 驗證。

#### DB-01 房與原席一起保存

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members`
- **意圖**：防止回傳建房成功但未保存原席
- **前置條件**：環境「資料隔離、時間」
- **輸入**：小明用原憑證摘要、房 UUID、房碼 CFTEST、小明席 UUID、操作 O1 與請求摘要，在 t0 登記，隨即以同一組參數再登記。
- **觀測通道**：每次 Admission 返回後立即呼叫 `members(原房 ID)`；先核對首次保存，再重送、再讀取。
- **預期輸出**：首次與重送的 Admission 房與席相等；每次唯讀均恰為一席，即原小明席／紅、未準備、lastSeenAt=t0。
- **必須不變**：第二次登記前的暱稱、席、準備與時間均保持。
- **預期 Red**：回原席但讀不到小明。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 補最後一席只提交一名

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members`
- **意圖**：防止並發加入超過兩席
- **前置條件**：Fixture「一席資料房」
- **輸入**：小華以 O1、小美以 O2，帶各自席 UUID、原摘要、對應請求摘要與 t0 同時請求 CFTEST。
- **觀測通道**：兩個回傳或拒絕；第一個終止事件後待兩請求均完結，再單獨讀 `OnlineRoomStore.members`。
- **預期輸出**：一個成功且一個被拒；席集合恰為小明與成功者，有不同席色。
- **必須不變**：小明原席、暱稱與未準備狀態。
- **預期 Red**：兩個 Admission 皆成功。
- **需求依據**：FR-002、FR-016、US1-2

#### DB-03 落子重送只保存一手

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止相同操作提交兩個棋步
- **前置條件**：Fixture「一席資料房」；小華用 O1、原憑證摘要、對應請求摘要、t0 經 `joinRoom` 加入 CFTEST。小明、小華各用 O2、各自原摘要、對應請求摘要及 t0 執行 `ready`，先手選小明。用本案例的 `savedGame(原房 ID)` 先確認只建立一局、空盤且先手是小明。
- **輸入**：小明 O3 以同憑證、同摘要、同 gameId、turn=1、column=1、t0 同時提交兩份。
- **觀測通道**：兩份 Played 收據及最後一份回應的下一手；兩個操作均返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：原收據相同；保存棋步恰為 (1,1)，遊戲 ID 單一，下一回合為小華。
- **必須不變**：原小明先手、兩席及兩席 lastSeenAt=t0。
- **預期 Red**：回兩份相同收據卻保存了第二顆。
- **需求依據**：FR-003、FR-005、FR-015、FR-016、SC-003

#### BE-01 建房與加入公開身分

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`、`POST /api/online/rooms/join`
- **意圖**：防止加入落入錯的房或共用座位
- **前置條件**：環境「資料隔離、時間」
- **輸入**：小明用 O1、nickname=小明建立，再由小華用 O1、nickname=小華和回傳 code 加入，重送小華原加入。
- **觀測通道**：三個 HTTP 回應及每次返回後、下一個動作前的 `OnlineRoomStore.members(原房 ID)` 唯讀成員。
- **預期輸出**：各為 201；兩房 ID 同，兩席 ID 不同且歸各原身分；重送原收據、同兩席。
- **必須不變**：原房碼與原小明席、暱稱保持。重送前後都是原兩席。
- **預期 Red**：小華加入回小明的席 ID。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-02 拒絕等候房第三人

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止第三個訪客擠掉原成員
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美以 O1、nickname=小美、同房 code 加入。
- **觀測通道**：HTTP 回應；獨立唯讀 `OnlineRoomStore.members`。
- **預期輸出**：409 ROOM_FULL，已保存成員恰為原兩席。
- **必須不變**：兩個原席與暱稱；兩席未準備。
- **預期 Red**：201 且一個原席被替換。
- **需求依據**：FR-002、US1-2

#### BE-03 第二準備只開一局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止重複準備另開空局
- **前置條件**：Fixture「雙席等候」
- **輸入**：小明用 O2 準備；小華用 O2 同時重送兩份；小華另用 O3 再準備。
- **觀測通道**：HTTP 回應；首讀 `OnlineRoomStore.savedGame`。
- **預期輸出**：小明先準備時 game=null；第二席準備回同一局、空盤、手數 0，固定先手小明；重送收據相同，保存只見同局。
- **必須不變**：原兩席身分。
- **預期 Red**：重複準備後 game.id 改變。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-04 未開局離開可補位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止補位繼承前一輪準備
- **前置條件**：Fixture「雙席等候」；小明用 O2 準備，小華仍未準備。
- **輸入**：小華用 O2 離開；原請求重送；小美用 O1、nickname=小美、原房碼加入。
- **觀測通道**：HTTP 收據與快照；首次離開後 `OnlineRoomStore.members`。
- **預期輸出**：小華首次與重送回相同收據；剩小明且 ready 為 false；小美得釋出的黃席。
- **必須不變**：小明席 ID、房 ID 與房碼。
- **預期 Red**：小美進房時小明仍為已準備。
- **需求依據**：FR-007、FR-016、US1-7

#### BE-05 最後成員離開淘汰房碼

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房舊碼再次入房
- **前置條件**：Fixture「一席 HTTP 房」
- **輸入**：小明 O2 離開；小美 O1、nickname=小美 與原房碼嘗試加入；小華 O1、nickname=小華 與不同且從未建立的 NOCODE 嘗試加入。
- **觀測通道**：HTTP 回應、`OnlineRoomStore.members`。
- **預期輸出**：兩個加入皆 404 ROOM_NOT_FOUND；原房無有效席。
- **必須不變**：舊房碼不能分配給另一個房間；本案例對同一原房碼的兩次加入均讀不到席。
- **預期 Red**：舊碼加入回 201 且產生新席。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### BE-06 落子依重力與輪替

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止確認的合法落子偏離最低空格
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明用 O3、原 gameId、turnNumber=1、columnNumber=1；小華用 O3、原 gameId、turnNumber=2、columnNumber=1；然後小明同步。
- **觀測通道**：兩次落子 HTTP 回應、同步快照；各次讀 `OnlineRoomStore.moves`。
- **預期輸出**：兩手分別在欄 1 底列 1 與列 2；先由小明換小華，再換小明；兩份最新盤面與手數 2 一致。
- **必須不變**：其他六欄皆空，原先手與房席維持。
- **預期 Red**：黃色棋子與紅棋重疊在底列。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-07 HTTP 同手競爭與遺失回應重送

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止回應重送後再落一次
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明以 O3、原 gameId、turnNumber=1、columnNumber=1 同時提交兩次，並在兩者完成後重送同一請求。
- **觀測通道**：三個 HTTP 回應及 `OnlineRoomStore.savedGame`、`OnlineRoomStore.moves` 首讀。
- **預期輸出**：皆 200，原收據相同；只有欄 1 底格紅，手數 1，換小華一次。
- **必須不變**：原房、棋局與兩席。
- **預期 Red**：第三份收據相同但棋步變成 2。
- **需求依據**：FR-004、FR-005、FR-016、SC-003

#### BE-08 拒絕錯玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止錯玩家錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=1，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 WRONG_TURN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-09 拒絕過時手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止過時手數錯誤請求改寫已確認盤面
- **前置條件**：Fixture「一手對戰」
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=1，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 STALE_TURN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-10 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止滿欄錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」；依序合法下欄 1 六次。
- **輸入**：小明 用新 O9 與原 gameId，turnNumber=7，columnNumber=1。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 COLUMN_FULL；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-11 拒絕越界欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」
- **輸入**：小明 用新 O9 與原 gameId，turnNumber=1，columnNumber=8。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：400 INVALID_COLUMN；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-12 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止終局後落子錯誤請求改寫已確認盤面
- **前置條件**：Fixture「空盤對戰」；依序合法下 1,2,1,2,1,2,1 得小明勝。
- **輸入**：小華 用新 O9 與原 gameId，turnNumber=8，columnNumber=3。
- **觀測通道**：HTTP 錯誤；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`。
- **預期輸出**：409 GAME_FINISHED；無新增棋步。
- **必須不變**：原棋局 ID、先手、逐手欄序、手數及未觸發獨立裁定時的原結果與勝方。
- **預期 Red**：回傳拒絕，但保存棋步多了一筆。
- **需求依據**：FR-005、US1-5

#### BE-13 橫連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止橫連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 6 手，仍在對局中：1,7,2,7,3,6。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=7、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 7；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 6 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-14 左低右高斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止左低右高斜連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 12 手，仍在對局中：1,2,2,3,7,3,3,4,7,4,6,4。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=13、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 13；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 12 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-15 左高右低斜連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止左高右低斜連四被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 12 手，仍在對局中：7,6,6,5,1,5,5,4,1,4,2,4。
- **輸入**：小明 用新操作 ID、原 gameId、turnNumber=13、columnNumber=4 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 13；result=connect_four；winnerMemberId=小明原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 12 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-16 滿盤無連四為和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止滿盤無連四為和局被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 41 手，仍在對局中：4,7,1,5,1,1,5,5,6,1,1,1,2,2,7,5,2,6,7,4,7,2,5,3,4,3,3,7,7,6,4,3,5,2,3,4,2,4,6,6,3。
- **輸入**：小華 用新操作 ID、原 gameId、turnNumber=42、columnNumber=6 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 42；result=draw；winnerMemberId=null，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 41 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 滿盤連四勝於和局

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止滿盤連四勝於和局被裁定為其他結果
- **前置條件**：Fixture「空盤對戰」；按以下欄序交替提交前 41 手，仍在對局中：3,6,1,4,2,5,1,4,5,1,4,5,4,4,5,4,2,5,5,6,7,3,1,6,7,2,2,3,1,1,7,7,6,6,7,3,7,6,2,2,3。
- **輸入**：小華 用新操作 ID、原 gameId、turnNumber=42、columnNumber=3 提交。
- **觀測通道**：HTTP 快照與收據；`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：200；手數 42；result=connect_four；winnerMemberId=小華原席，currentMemberId 與 turnNumber 為 null，保存相同唯一結果。
- **必須不變**：原先手、原棋局及前 41 手。
- **預期 Red**：末手已確認，結果與指定裁定不同。
- **需求依據**：FR-006、FR-015、US1-6

#### FE-01 兩個獨立頁面完成七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／線上雙人→對局
- **意圖**：防止房間共用至直連四的流程中斷
- **前置條件**：環境「資料隔離、時間」
- **輸入**：
  1. 小明在「線上雙人」輸入暱稱小明並按「建立房間」，小華在另一頁填原房碼與暱稱小華，按「加入房間」。
  2. 小明、小華各按「準備」。
  3. 依 1,2,1,2,1,2,1 交替在有操作權的頁面按欄。從第一手小明收到成功確認起，以同一單調時基記錄小華畫面顯示欄 1 紅棋及「輪到你了」的時間。
- **觀測通道**：兩個前景瀏覽器畫面、第一手成功回應、單調量測時間。
- **預期輸出**：
  1. 雙方看到同一生成房碼與相異的原座位。
  2. 雙方看到同一空盤、手數 0，僅小明可落子。
  3. 雙方終盤 7 手，兩欄底起紅四黃三，「小明獲勝」且各欄停用。第一手小華同時看到紅棋與新回合的耗時 ≤2 秒。
- **必須不變**：建房後兩頁原席與房碼保持到終局。
- **預期 Red**：雙方顯示相異勝方，或同盤但超過 2 秒才更換回合。
- **需求依據**：FR-001、FR-003、FR-004、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 扣留的舊快照不能回退畫面

- **類型**：TDD Slice
- **介面／seam**：F2、B3／對局畫面與 `POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止晚到舊回應回退棋盤
- **前置條件**：Fixture「雙頁空盤」；保留小明頁已實際發出並取得的空盤同步回應，延後交付前端。
- **輸入**：小明在同頁按欄 1，由落子成功回應先畫出第 1 手，再交付已保留的空盤同步回應。
- **觀測通道**：在同一小華頁核對新回應確實畫出一手後，才交付保留的舊回應。交付後先讀畫面盤、手數、回合及欄按鈕，其餘同步與命令的回應在首次畫面檢查前不交付。
- **預期輸出**：交付舊回應後仍是手數 1、欄 1 底紅、「等待對手落子」，每欄均停用。
- **必須不變**：交付前後新盤、手數、當前回合皆相同。
- **預期 Red**：小明頁回到手數 0 且顯示「輪到你了」。
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人交替走棋

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單→同機雙人
- **意圖**：防止同機模式改成單色落子
- **前置條件**：環境「資料隔離、時間」
- **輸入**：點「同機雙人」，按欄 1、欄 2。
- **觀測通道**：同機棋盤與回合。
- **預期輸出**：欄 1 底紅，欄 2 底黃，再輪紅。
- **必須不變**：未點的五欄為空。
- **預期 Red**：第二顆仍為紅色。
- **需求依據**：FR-017、US1-8

#### FE-04 人機模式完成電腦回合

- **類型**：TDD Slice
- **介面／seam**：F1／模式選單→人機對戰
- **意圖**：防止電腦回合未走棋
- **前置條件**：環境「資料隔離、時間」
- **輸入**：點「人機對戰」，在玩家合法輪次按欄 1。
- **觀測通道**：畫面玩家與電腦席位、盤面與可操作欄。
- **預期輸出**：玩家落子後停止輸入，電腦回合在合法最低空格加入恰一顆，再開放玩家輸入。
- **必須不變**：玩家已放置棋子的位置不變。
- **預期 Red**：電腦輪次結束後盤面仍只有玩家棋子。
- **需求依據**：FR-017、US1-8

#### FE-05 線上盤面用指定配色與字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上對局畫面
- **意圖**：防止套用錯誤的桌遊樣式
- **前置條件**：Fixture「雙頁一手」；在小華頁按欄 2，待畫面確認第二手。
- **輸入**：查看線上棋盤與可聚焦欄按鈕。
- **觀測通道**：畫面計算樣式及鍵盤焦點。
- **預期輸出**：背景 #0B1630、盤面 #15294B、棋色 #F76472/#FFD15C，使用 system-ui, -apple-system, BlinkMacSystemFont, sans-serif 字體序列，棋欄可受焦點且提供文字辨別。
- **必須不變**：已確認同兩手。
- **預期 Red**：紅黃兩棋在盤面使用同一顏色。
- **需求依據**：FR-018、US1-8

### US2 離線後在期限內續局（開發順序 2）

- **Independent Test**：由 FE-06 驗證。

#### DB-04 未滿 5 秒可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止未達門檻提前暫停
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+4 原身分同步，隨即關 HTTP。
- **輸入**：在 t+4.999 以小華原摘要、O8 及請求摘要呼叫 play，原 gameId、turn=2、column=2、now=t+4.999。
- **觀測通道**：Store 回傳或拒絕；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：收據新增欄 2 底的第二手，換小明。
- **必須不變**：原首手、原席與最後在線時間。
- **預期 Red**：小華取得暫停拒絕，合法欄 2 無棋。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-05 5 秒門檻暫離

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止門檻等號仍接受落子
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+4 原身分同步，隨即關 HTTP。
- **輸入**：在 t+5.000 以小華原摘要、O8 及請求摘要呼叫 play，原 gameId、turn=2、column=2、now=t+5.000。
- **觀測通道**：Store 回傳或拒絕；首讀以唯讀查詢觀察，期間沒有頁面輪詢、第二個命令或測試重送。`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`。
- **預期輸出**：GamePaused；保存 1 手、in_progress、無勝方。
- **必須不變**：原首手、原席與最後在線時間。
- **預期 Red**：第二手被保存。
- **需求依據**：FR-005、FR-009、FR-010、US2-2

#### DB-06 屆期前同步才能更新原在線時間

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members`
- **意圖**：防止期限前的原身分返回不續期
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；先關 HTTP。
- **輸入**：Clock 固定 t+29.999，呼叫 sync(原 roomId, 小明原摘要, Clock)。
- **觀測通道**：Store Membership；`OnlineRoomStore.members`、`OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：恢復原席雙方可續局；小明 lastSeenAt=t+29.999，小華仍 t+28；盤仍一手且小華下一手。
- **必須不變**：原房、原席、原棋局、原欄序及原結果。
- **預期 Red**：小明看似恢復，但第一個成員讀取仍是 t0。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### DB-07 在線情境的小明落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華先在 t0 落第 2 手至欄 2，此後輪到小明。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.play`（原房 ID、小明原憑證摘要、O8、該操作的請求摘要、原 gameId、turn=3、column=3、now=t+30）。
- **觀測通道**：`OnlineRoomStore.play` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原落子被拒絕。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)、(2,2)；小明 lastSeenAt=t0、小華 lastSeenAt=t+28。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-08 在線情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.play`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、原 gameId、turn=2、column=3、now=t+30）。
- **觀測通道**：`OnlineRoomStore.play` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原落子被拒絕。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+28。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-09 暫離情境的小明落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華先在 t0 落第 2 手至欄 2，此後輪到小明。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.play`（原房 ID、小明原憑證摘要、O8、該操作的請求摘要、原 gameId、turn=3、column=3、now=t+30）。
- **觀測通道**：`OnlineRoomStore.play` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原落子被拒絕。首讀 savedGame.result=in_progress、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)、(2,2)；小明 lastSeenAt=t0、小華 lastSeenAt=t+24。兩個原席仍在。
- **預期 Red**：首讀出現過早的終局。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-10 暫離情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.play`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、原 gameId、turn=2、column=3、now=t+30）。
- **觀測通道**：`OnlineRoomStore.play` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原落子被拒絕。首讀 savedGame.result=in_progress、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+24。兩個原席仍在。
- **預期 Red**：首讀出現過早的終局。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-11 同時到期情境的小華落子先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標落子結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.play`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、原 gameId、turn=2、column=3、now=t+30）。
- **觀測通道**：`OnlineRoomStore.play` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原落子被拒絕。首讀 savedGame.result=void、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t0。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 void 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-005

#### DB-12 在線情境的小明離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.leave`（原房 ID、小明原憑證摘要、O8、該操作的請求摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.leave` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原離房被拒絕，成員仍為原兩席。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+28。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-13 在線情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.leave`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.leave` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原離房成功，成員只剩小明原席。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-14 暫離情境的小明離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.leave`（原房 ID、小明原憑證摘要、O8、該操作的請求摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.leave` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原離房被拒絕，成員仍為原兩席。首讀 savedGame.result=in_progress、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+24。兩個原席仍在。
- **預期 Red**：首讀出現過早的終局。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-15 暫離情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.leave`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.leave` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原離房成功，成員只剩小明原席。首讀 savedGame.result=resignation、winner=小明原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0。
- **預期 Red**：即使回傳正確，首讀仍缺 resignation 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4、FR-008

#### DB-16 同時到期情境的小華離房先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標離房結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.leave`（原房 ID、小華原憑證摘要、O8、該操作的請求摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.leave` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原離房被拒絕，成員仍為原兩席。首讀 savedGame.result=void、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t0。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 void 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-17 在線情境的小明同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.sync`（原房 ID、小明原憑證摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.sync` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原身分讀到 `Membership.room.status=finished`，回傳成員為小明原席。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+28。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-18 在線情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+28 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.sync`（原房 ID、小華原憑證摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.sync` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原身分讀到 `Membership.room.status=finished`，回傳成員為小華原席。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-19 暫離情境的小明同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小明首次呼叫 `OnlineRoomStore.sync`（原房 ID、小明原憑證摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.sync` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原身分讀到 `Membership.room.status=paused`，回傳成員為小明原席。首讀 savedGame.result=in_progress、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t+24。兩個原席仍在。
- **預期 Red**：回傳的 Room.status 仍為 playing。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-20 暫離情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。小華以原身分在 t+24 同步。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.sync`（原房 ID、小華原憑證摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.sync` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原身分讀到 `Membership.room.status=finished`，回傳成員為小華原席。首讀小華 lastSeenAt=t+30。首讀 savedGame.result=timeout、winner=小華原席 ID。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 timeout 裁定，或小華 lastSeenAt 仍為 t+24。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-21 同時到期情境的小華同步先處理期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止目標同步結束後缺少應有的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0。於 t+30 前關閉 HTTP context，不啟動頁面、排程或其他房內命令；推進業務時鐘至 t+30。
- **輸入**：小華首次呼叫 `OnlineRoomStore.sync`（原房 ID、小華原憑證摘要、Clock=t+30）。
- **觀測通道**：`OnlineRoomStore.sync` 返回或拒絕後，直接使用 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀；期間沒有同步或其他寫入。
- **預期輸出**：原身分讀到 `Membership.room.status=finished`，回傳成員為小華原席。首讀 savedGame.result=void、winner=null。
- **必須不變**：原局、原先手與按手數排序的棋步恰為 (1,1)；小明 lastSeenAt=t0、小華 lastSeenAt=t0。兩個原席仍在。
- **預期 Red**：即使回傳正確，首讀仍缺 void 裁定。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### DB-22 獨立定時評估：在線對手勝

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=timeout、勝方 小華；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後首讀仍為 in_progress、winner=null。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-23 獨立定時評估：另一席仍可返回

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估在另一席仍可返回時提早裁定。
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=in_progress、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：首讀已存成 timeout 或 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-24 獨立定時評估：另一席其後亦屆期

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；關閉 HTTP context。先於 t+30 評估並唯讀確認 in_progress。
- **輸入**：在 t+54 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=void、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後首讀仍為 in_progress 而非 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-25 獨立定時評估：同時到期作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止定時評估漏存依期限應有的結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t0 最後同步；保留小明欄 1 為第 1 手；關閉 HTTP context。
- **輸入**：在 t+30 只執行 assessRooms(Clock)。
- **觀測通道**：定時方法返回後首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`；無房內請求。
- **預期輸出**：已保存 result=void、勝方 空；維持一手。
- **必須不變**：小明 t0 與小華原最後確認時間。
- **預期 Red**：呼叫返回後首讀仍為 in_progress 而非 void。
- **需求依據**：FR-010、FR-015、US2-4

#### DB-26 重送原落子拒絕仍處理本次期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`、`OnlineRoomStore.members`
- **意圖**：防止返回原拒絕時略過當前期限所需的保存結果
- **前置條件**：Fixture「期限房」；小明最後在線 t0、小華以原身分在 t+28 同步。關閉 HTTP context，沒有頁面或背景排程。小華於 t+29 以原房、原憑證摘要、O8、該請求摘要、原局、turn=2、column=3 呼叫 `play` 得到 GamePaused；唯讀已保存棋局為 in_progress、無勝方、僅原棋步。
- **輸入**：推進至 t+30，小華沿用同房、原憑證摘要、同 O8、同請求摘要、原局、turn=2、column=3，僅將 now 改為 t+30 再呼叫 `play`。
- **觀測通道**：本次拒絕；結束後直接呼叫 `savedGame(原房 ID)`、`moves(原局 ID)`、`members(原房 ID)` 首讀，期間沒有其他可寫操作。
- **預期輸出**：仍得到原 GamePaused；首讀保存 result=timeout、winner=小華原席 ID。
- **必須不變**：原房兩席、原棋局、原先手，棋步恰為 (1,1)，小明 lastSeenAt=t0、小華 lastSeenAt=t+28。
- **預期 Red**：仍為原 GamePaused，但第一筆保存讀取仍回 in_progress、winner=null。
- **需求依據**：FR-010、FR-015、FR-016、US2-4

#### BE-18 有效離開判認輸，重送不改判

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止主動離開未保存對手勝
- **前置條件**：Fixture「一手對戰」
- **輸入**：小明 O8 主動離開並以同 O8 重送；仍在線小華原身分同步。
- **觀測通道**：第一次 200 回應後首讀 `OnlineRoomStore.savedGame`，重送返回後在小華同步前再次唯讀同一棋局；再比對收據與快照。
- **預期輸出**：首次已保存 resignation、小華勝；重送回首次收據、room=null。小華快照 finished 且 game.result 為 resignation。
- **必須不變**：第一手欄 1、棋局 ID、先手。重送前已保存的 resignation 與小華原席勝方維持。
- **預期 Red**：兩次回成功，首讀仍是 in_progress。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-19 原頁重開服務續回資料

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止重啟後找不回有效原席
- **前置條件**：Fixture「一手對戰」；小明 t0、小華 t+24 同步後關 HTTP，保留同資料庫。
- **輸入**：t+29.999 重啟 HTTP，小明用同一原憑證同步；小美持原 code 用 O1、nickname=小美 加入。
- **觀測通道**：同步快照、加入錯誤與 `OnlineRoomStore.savedGame` 首讀。
- **預期輸出**：同步 200，同 room、youMemberId、gameId、原棋步、下一手屬小華；小美被拒，無法取得小明席。
- **必須不變**：小明紅、小華黃、欄 1 底紅及一手。
- **預期 Red**：小明只能建立新局，原 gameId 取不回。
- **需求依據**：FR-010、FR-011、FR-015、SC-004、US2-3

#### BE-20 HTTP 在線情境的小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 落子 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-21 HTTP 在線情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 落子 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：409 GAME_FINISHED；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 409 GAME_FINISHED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-22 HTTP 暫離情境的小明落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 落子 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":3,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-23 HTTP 暫離情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 落子 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：409 GAME_PAUSED；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 409 GAME_PAUSED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-24 HTTP 同時到期情境的小華落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 落子 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t0 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8,"gameId":原局,"turnNumber":2,"columnNumber":3}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=void，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4、FR-005

#### BE-25 HTTP 在線情境的小明離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 離房 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-26 HTTP 在線情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 離房 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200 離開；首讀保存 result=timeout，勝方 小華。成員唯讀只剩小明原席。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：回傳 200，但成員首讀仍有小華，或保存終局的原因及勝方不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-27 HTTP 暫離情境的小明離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 離房 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=in_progress，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-28 HTTP 暫離情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 離房 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200 離開；首讀保存 result=resignation，勝方 小明。成員唯讀只剩小明原席。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：回傳 200，但成員首讀仍有小華，或保存終局的原因及勝方不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-29 HTTP 同時到期情境的小華離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 離房 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t0 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 `{"operationId":O8}`。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：403 RECONNECT_EXPIRED；首讀保存 result=void，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：應回 403 RECONNECT_EXPIRED 時卻回 200。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 HTTP 在線情境的小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 同步 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 無 body。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=timeout、canAct=false；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：回傳 200，快照卻顯示未裁定，或與首讀已保存的終局不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 HTTP 在線情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 同步 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 無 body。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=timeout；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步、小明原席與 lastSeenAt=t0。
- **預期 Red**：回傳 200，快照卻顯示未裁定，或與首讀已保存的終局不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 HTTP 暫離情境的小明同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 同步 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小明 以原 Bearer、原 roomId 送 無 body。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照 status=paused、canAct=false、game.result=in_progress、game.winnerMemberId=null；首讀已保存棋局仍未終局。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：回傳 200，快照卻仍是 playing 或允許已到期席位操作。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 HTTP 暫離情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 同步 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 無 body。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=timeout；首讀保存 result=timeout，勝方 小華。
- **必須不變**：原棋步、小明原席與 lastSeenAt=t0。
- **預期 Red**：回傳 200，快照卻顯示未裁定，或與首讀已保存的終局不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 HTTP 同時到期情境的小華同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.savedGame`
- **意圖**：防止依原憑證執行的 同步 提供錯誤期限結果
- **前置條件**：Fixture「期限房」；小明 t0、小華 t0 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令，HTTP context 保持啟動。
- **輸入**：t+30，小華 以原 Bearer、原 roomId 送 無 body。
- **觀測通道**：HTTP 回應與首個唯讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：200；快照的 result=void、canAct=false；首讀保存 result=void，勝方 空。
- **必須不變**：原棋步，以及操作前的原席集合與各席 lastSeenAt（成功離房只移除操作者）。
- **預期 Red**：回傳 200，快照卻顯示未裁定，或與首讀已保存的終局不符。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 過期前拒絕落子的回應重送

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.moves`
- **意圖**：防止重送原拒絕時期限裁定延後
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；小華在 t+29 用 O8、原 gameId、turnNumber=2、columnNumber=3 收到 409 GAME_PAUSED，且之後不做同步。
- **輸入**：小華 t+30 以相同原請求再送一次。
- **觀測通道**：HTTP 原拒絕狀態；首讀 `OnlineRoomStore.savedGame`、`OnlineRoomStore.members`。
- **預期輸出**：仍為原 409 GAME_PAUSED；保存 timeout、小華勝。
- **必須不變**：只有原第 1 手，原兩席最後在線時間未更新。
- **預期 Red**：重送仍回 409 GAME_PAUSED，但首讀是 in_progress，沒有應有的 timeout。隔離歸因見 DB-26。
- **需求依據**：FR-010、FR-016、US2-4

#### FE-06 兩頁離線後原位續局與到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、B3／隔離頁面、同步、回原席
- **意圖**：防止重整復原走到錯誤席位或忽略逾期
- **前置條件**：環境「資料隔離、時間」
- **輸入**：
  1. 由小明、小華在獨立頁面建房、加入、準備，小明按欄 1；隔離小明頁，保留小華在線。
  2. 依環境推時至小明最後確認在線 +5 秒，小華查看畫面。
  3. 保留小華在線，在小明最後確認在線 +29 秒恢復原頁並重整。
  4. 重建獨立的一手房，隔離小明至其最後確認在線 +30 秒，小華維持在線後查看，原小明再重整。
- **觀測通道**：兩個前景頁面的房、席、棋盤、回合／結果文字與欄按鈕。
- **預期輸出**：
  1. 雙方手數 1，欄 1 底紅，小華是下一手。
  2. 小華看到「等待重連」、保留原盤且各欄停用。
  3. 小明看到原房、原紅席與原棋局；兩頁仍只有一手、小華下一手且可操作。
  4. 小華勝，原因為對手重連已逾時；小明返回無法改變裁定，雙方盤面鎖住。
- **必須不變**：每組隔離前已確認的房、局、手數與欄 1 棋子。
- **預期 Red**：原小明重整進入新席，或已逾時返回恢復了行棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、SC-004、US2-2、US2-3、US2-4

#### FE-07 畫面確認離開後對手獲勝

- **類型**：TDD Slice
- **介面／seam**：F3／「離開房間」
- **意圖**：防止認輸後仍允許對手落子
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：小明按「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小華頁面終局文字與欄按鈕。
- **預期輸出**：顯示「小華獲勝。小明已認輸」，全欄停用。
- **必須不變**：保持原欄 1 紅棋。
- **預期 Red**：畫面顯示勝方，但欄可繼續使用。
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **Independent Test**：由 FE-08 驗證。

#### BE-36 兩則訊息原順序保存

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止保存後讀回的訊息順序錯誤
- **前置條件**：Fixture「一手對戰」
- **輸入**：先由小明 O8 送 messageText=你好，再由小華 O8 送 messageText=收到。保留資料庫重啟 HTTP，再由雙方各讀一次。
- **觀測通道**：兩個送出 HTTP 收據；每次送出後先用 `OnlineRoomStore.savedGame(原房 ID)` 唯讀。重開後用兩位原席的 GET 查看排序。
- **預期輸出**：雙方 GET 200，恰好兩則依 1、2 值排序，暱稱與發訊者 ID 分別原小明、小華，文字逐碼位為你好、收到。
- **必須不變**：原房、原先手、棋局 result=in_progress、棋步恰為 (1,1)；依原先手與手數推得下一手仍小華。
- **預期 Red**：重開後首列先顯示小華，或失去其中一列。
- **需求依據**：FR-012、FR-015、SC-004、US3-1

#### BE-37 合法訊息重送只留一則

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止兩個同一傳送操作各新增一則
- **前置條件**：Fixture「一手對戰」
- **輸入**：讓小明同 O8、messageText=你好 同時送兩次；兩次都完成後再重送一次。
- **觀測通道**：三次收據、兩席各用 GET messages 首讀、`OnlineRoomStore.savedGame(原房 ID)` 唯讀。
- **預期輸出**：200 收據訊息與序號相同；兩席清單恰好一則原小明的「你好」。
- **必須不變**：原局、先手、原第 1 手及原裁定；依先手與手數推得下一手仍小華。
- **預期 Red**：重送回原收據但讀得兩筆。
- **需求依據**：FR-012、FR-016、SC-005

#### BE-38 拒絕房外讀

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外讀破壞房內訊息保障
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小美 以原 Bearer 送 無 body。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：403 ROOM_FORBIDDEN；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：HTTP 錯誤回應讀到房內內容，或小華首讀的清單不是原本一則。
- **需求依據**：FR-013、US3-2、SC-005

#### BE-39 拒絕房外寫

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房外寫破壞房內訊息保障
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小美 以原 Bearer 送 你好 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：403 ROOM_FORBIDDEN；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：HTTP 錯誤回應讀到房內內容，或小華首讀的清單不是原本一則。
- **需求依據**：FR-013、US3-2

#### BE-40 拒絕純空白

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止純空白破壞房內訊息保障
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小明 以原 Bearer 送 兩個 U+0020 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：400 MESSAGE_BLANK；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：HTTP 錯誤回應讀到房內內容，或小華首讀的清單不是原本一則。
- **需求依據**：FR-013、US3-2

#### BE-41 拒絕超長

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止超長破壞房內訊息保障
- **前置條件**：Fixture「有一則訊息」
- **輸入**：小明 以原 Bearer 送 101 個 😀（U+1F600） 及新 O9。
- **觀測通道**：HTTP 錯誤，房內小華 GET 既有訊息。
- **預期輸出**：400 MESSAGE_TOO_LONG；錯誤回應無房間、盤面、訊息或其他玩家資料。
- **必須不變**：GET 仍只有小明原訊息、原暱稱與原順序。
- **預期 Red**：HTTP 錯誤回應讀到房內內容，或小華首讀的清單不是原本一則。
- **需求依據**：FR-013、US3-2

#### BE-42 恰好 100 個 Unicode 碼位可送

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止把 100 個非 BMP 碼位誤判為超過上限
- **前置條件**：Fixture「一手對戰」
- **輸入**：在獨立資料重置中，小明 O8 分別送 99 個、100 個 😀（U+1F600）。
- **觀測通道**：HTTP 收據、小華 GET、`OnlineRoomStore.savedGame(原房 ID)`。
- **預期輸出**：兩個獨立分支各為 200，收據與 GET 逐碼位等於原訊息，字數分別 99 與 100。
- **必須不變**：原棋局、原先手、欄序恰為第 1 手欄 1。
- **預期 Red**：100 碼位被拒為 MESSAGE_TOO_LONG。
- **需求依據**：FR-012、FR-013、US3-2

#### BE-43 HTTP 在線情境的小明聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令。
- **輸入**：t+30，小明 以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後先以 `OnlineRoomStore.savedGame(原房 ID)`、`members(原房 ID)` 唯讀；小華再用原身分 GET 同房訊息，期間沒有其他玩家的命令。
- **預期輸出**：首讀保存 result=timeout、勝方 小華。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原局、先手、原棋步及原席集合；兩席的 lastSeenAt 各與送出前相同。小華 GET 的清單仍空。
- **預期 Red**：HTTP 的訊息處理正確但首讀結果錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-44 HTTP 在線情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+28 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令。
- **輸入**：t+30，小華 以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後先以 `OnlineRoomStore.savedGame(原房 ID)`、`members(原房 ID)` 唯讀；小華再用原身分 GET 同房訊息，期間沒有其他玩家的命令。
- **預期輸出**：首讀保存 result=timeout、勝方 小華。200；receipt.message 與小華 GET 的唯一一則均為 sequenceNumber=1、原小華席、暱稱「小華」、messageText「收到」。
- **必須不變**：原局、先手、原棋步及原席集合；兩席的 lastSeenAt 各與送出前相同。
- **預期 Red**：HTTP 的訊息處理正確但首讀結果錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-45 HTTP 暫離情境的小明聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手。小華在 t0 加下欄 2 為第 2 手，使小明是當前玩家；停用頁面流量與額外命令。
- **輸入**：t+30，小明 以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後先以 `OnlineRoomStore.savedGame(原房 ID)`、`members(原房 ID)` 唯讀；小華再用原身分 GET 同房訊息，期間沒有其他玩家的命令。
- **預期輸出**：首讀保存 result=in_progress、勝方 空。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原局、先手、原棋步及原席集合；兩席的 lastSeenAt 各與送出前相同。小華 GET 的清單仍空。
- **預期 Red**：HTTP 的訊息處理正確但首讀結果錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-46 HTTP 暫離情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；小明 t0、小華 t+24 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令。
- **輸入**：t+30，小華 以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後先以 `OnlineRoomStore.savedGame(原房 ID)`、`members(原房 ID)` 唯讀；小華再用原身分 GET 同房訊息，期間沒有其他玩家的命令。
- **預期輸出**：首讀保存 result=in_progress、勝方 空。200；receipt.message 與小華 GET 的唯一一則均為 sequenceNumber=1、原小華席、暱稱「小華」、messageText「收到」。
- **必須不變**：原局、先手、原棋步及原席集合；兩席的 lastSeenAt 各與送出前相同。
- **預期 Red**：HTTP 的訊息處理正確但首讀結果錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### BE-47 HTTP 同時到期情境的小華聊天

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.savedGame`
- **意圖**：防止傳送訊息回應後留下錯誤的期限裁定
- **前置條件**：Fixture「期限房」；小明 t0、小華 t0 最後同步；保留小明欄 1 為第 1 手；停用頁面流量與額外命令。
- **輸入**：t+30，小華 以原 Bearer 對原房送 `{"operationId":O8,"messageText":"收到"}`。
- **觀測通道**：HTTP 回應後先以 `OnlineRoomStore.savedGame(原房 ID)`、`members(原房 ID)` 唯讀；雙方均屆期，沒有已確認可讀取清單的觀測身分。
- **預期輸出**：首讀保存 result=void、勝方 空。403 RECONNECT_EXPIRED，回應無訊息與房間。
- **必須不變**：原局、先手、原棋步及原席集合；兩席的 lastSeenAt 各與送出前相同。
- **預期 Red**：HTTP 的訊息處理正確但首讀結果錯誤。
- **需求依據**：FR-010、FR-012、FR-013、FR-015、US2-4

#### FE-08 房內兩頁與房外頁面驗證聊天

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4、B3／聊天、原頁重整
- **意圖**：防止重整、權限與顯示破壞同房聊天
- **前置條件**：Fixture「雙頁一手」。
- **輸入**：
  1. 小明送「你好」，小華接著送「<b>將軍</b>」。
  2. 小華原分頁重整。
  3. 以第三個獨立頁面情境的小美原 Bearer，直接對同一原房的 messages 發 GET 及帶 O9、messageText=你好 的 POST。
- **觀測通道**：三個隔離頁面聊天清單及房內盤、回合；房外讀寫回應。
- **預期輸出**：
  1. 雙方有相同兩則，暱稱依序小明、小華；「<b>將軍</b>」以可見文字完整呈現。兩頁仍同一手及小華回合。
  2. 小華恢復原席，兩則順序、暱稱、內容、盤面及回合均相同。
  3. 小美的兩個 HTTP 回應都拒絕，兩份回應共 0 則該房訊息。兩原頁訊息順序、盤面與回合未變。
- **必須不變**：原房、兩房內席、欄 1 紅棋與小華下一手。
- **預期 Red**：重整後順序反轉，或小美讀到任一則。
- **需求依據**：FR-012、FR-013、FR-014、FR-015、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-09 輸入錯誤保留原清單與草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止拒絕非法輸入時清掉原內容
- **前置條件**：Fixture「有一則訊息」
- **輸入**：分別在資料重置後輸入兩個空格、101 個「好」，按傳送。
- **觀測通道**：輸入區、提示、兩頁聊天清單。
- **預期輸出**：兩空格顯示「請輸入訊息」；101 個好顯示「訊息最多 100 字」。各分支原草稿保留。
- **必須不變**：兩頁仍只有小明原訊息。
- **預期 Red**：顯示提示但刪掉原清單或草稿。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁落子確認後對手 ≤ 2 秒顯示手與新回合 | Acceptance Journey | FE-01 | 落子確認和畫面達標都有可直接量測的單次門檻 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | DB-01、BE-01、FE-01 |
| FR-002 | US1 | DB-02、BE-02、BE-05 |
| FR-003 | US1 | DB-03、BE-03、FE-01 |
| FR-004 | US1 | BE-06、BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | DB-03、BE-06、BE-07、BE-08、BE-09、BE-10、BE-11、BE-12、DB-04、DB-05、DB-07、DB-08、DB-09、DB-10、DB-11、BE-20、BE-21、BE-22、BE-23、BE-24 |
| FR-006 | US1 | BE-13、BE-14、BE-15、BE-16、BE-17、FE-01 |
| FR-007 | US1 | BE-04、BE-05 |
| FR-008 | US2 | DB-15、BE-18、FE-07 |
| FR-009 | US2 | DB-04、DB-05、FE-06 |
| FR-010 | US2、US3 | DB-04、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、FE-06、BE-43、BE-44、BE-45、BE-46、BE-47 |
| FR-011 | US2 | DB-06、BE-19、FE-06 |
| FR-012 | US3 | BE-36、BE-37、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-08 |
| FR-013 | US3 | BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、BE-44、BE-45、BE-46、BE-47、FE-08、FE-09 |
| FR-014 | US3 | FE-08 |
| FR-015 | US1、US2、US3 | DB-01、DB-03、BE-13、BE-14、BE-15、BE-16、BE-17、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-22、DB-23、DB-24、DB-25、DB-26、BE-18、BE-19、BE-20、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、FE-06、BE-36、BE-43、BE-44、BE-45、BE-46、BE-47、FE-08 |
| FR-016 | US1、US2、US3 | DB-01、DB-02、DB-03、BE-01、BE-03、BE-04、BE-07、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、DB-15、DB-16、DB-17、DB-18、DB-19、DB-20、DB-21、DB-26、BE-18、BE-35、BE-37 |
| FR-017 | US1 | FE-03、FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-01 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-01 |
| SC-003 | US1 | DB-03、BE-07 |
| SC-004 | US2、US3 | DB-06、BE-19、FE-06、BE-36、FE-08 |
| SC-005 | US3 | BE-37、BE-38、FE-08 |

NFR-001、SC-001、SC-002、FR-014、FR-017、FR-018 由前端畫面組驗證。後端不能斷言頁面延時、實際雙頁使用、文字渲染、模式或樣式。FR-005 的非法請求、FR-016 的重送與競爭，以及 SC-003 的實際提交次數由後端驗證。正常畫面會停用相關按鈕，無法可靠產生這些請求。FR-002、FR-007 的房碼失效與補位在 B1、B3 及資料介面確認，兩頁完整旅程使用正常房碼。FR-008、FR-009、FR-010、FR-011 與 FR-012～FR-013 依各組合約及畫面可觀測結果覆蓋。

## 風險與未涵蓋

- OpenAPI 將期限裁定要求與請求拒絕分開。保存證據用公開唯讀方法。HTTP 測試環境的 Clock 不隔離 `OnlinePresenceScheduler`。實際注入接線、定時註冊及鎖行為待 TDD。
- DB-09、DB-10、DB-14、DB-19、DB-23、BE-22、BE-23、BE-27、BE-32、BE-45、BE-46 的唯讀 `savedGame` 只能確認維持 in_progress、無勝方與原棋步。DB-19、BE-32 另外驗同步回傳 paused。若先前同步已寫 paused，或本次快照只從時間計算 paused，這些斷言可能通過。缺少不會修改房況的公開 room.status 讀取，無法獨立證實哪個入口提交等待房態。
- `members` 只回有效席，成功離房後無法讀操作者的歷史最後在線時間。BE-47 雙方到期時，沒有已確認有權且不會續期的訊息讀取身分，故只驗拒絕、沒有洩露內容、裁定與可讀席時間，無法證明資料庫零新增訊息。
- 參考能力未提供帶原玩家身分的獨立聊天寫入入口、可證明排程未介入的 HTTP 時序、或確定裁定寫入者的證據。聊天期限案例保留 HTTP 回應、首讀保存結果與不續期，無法歸因裁定到該聊天操作。
- 沒有查證真 MySQL 交易指定語句失敗的控制入口。暫未規劃對該中斷點注入錯誤，避免以資料庫替身證明真交易。同房正常交易的保存結果、競爭、重送、同資料庫重啟仍列案例。
- 既有應用在隔離專案無可執行來源。FR-017 驗可進入雙模式、同機輪替，及電腦在合法欄下一手。原電腦策略、其局面選點與效能基線缺資料，暫無精度斷言。

- FE-08 由第三個隔離頁面情境直接存取已知 HTTP 合約。UI 來源未提供讓房外訪客直接開啟房內聊天室的入口；這個案例不取證不存在的房外畫面路徑。
