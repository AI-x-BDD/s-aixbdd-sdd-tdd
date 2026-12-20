# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[需求](spec.md)、[系統介面](plan.md)、[技術研究](research.md)、[技術堆疊](techstack.md)、[HTTP 合約](contracts/openapi.yaml)、[資料設計](data/data-model.dbml)、[畫面規劃](ui/plan.md)。沒有獨立通知介面。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管與歷史對局清單。首版僅提供房碼邀請與原分頁恢復，見 spec.md「Out of Scope」。
  - 所有 FR、NFR、SC 均有對應案例。個別情境的證據限制見「風險與未涵蓋」。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建房、席位、準備、棋盤和輪次提供其他故事的起點。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 使用已確認一手棋的棋局測試暫離、同身分返回及到期裁定。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 使用有效房間與棋局驗證聊天，並以重連、到期及終局驗證成員權限和恢復。 |

- 先建立可重建的對局與跨頁同步，再驗證在線期限及受期限約束的聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O1、O5；§4 模式及等候 | US1 | 前端畫面測試 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O2；§4 棋盤與終局 | US1 | 前端畫面測試 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O3；§4 暫停與裁定 | US2、US3 | 前端畫面測試 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | `ui/plan.md` → §3.3 O4；§4 房外限制；§5 訊息回饋 | US3 | 前端畫面測試 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | `contracts/openapi.yaml` → createRoom、joinRoom、markReady | US1、US2 | 後端測試 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | `contracts/openapi.yaml` → playMove、GameSnapshot | US1、US2 | 後端測試 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | `contracts/openapi.yaml` → syncRoom、leaveRoom、RoomSnapshot | US1、US2、US3 | 後端測試 |
| B4 | 房內訊息 | 後端（前端 → 後端） | `contracts/openapi.yaml` → sendMessage、listMessages、Message | US3 | 後端測試 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d1_room_membership | US1、US2、US3 | 後端測試 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d2_game | US1、US2、US3 | 後端測試 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d3_presence | US2、US3 | 後端測試 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | `data/data-model.dbml` → d4_messages | US3 | 後端測試 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端測試 | B1、B2、B3、B4、D1、D2、D3、D4 | 真 MySQL 的公開 Store 與 REST 整合，JUnit 5、Spring Boot Test、Testcontainers、JaCoCo | `mvn -f connect-four/backend/pom.xml verify` |
| 前端畫面測試 | F1、F2、F3、F4 | Playwright Chromium 獨立分頁連真服務，含可控回應交付次序 | `npm --prefix connect-four/frontend run test:e2e` |

- 命令取自 research.md §4。下列是待建介面及計畫的最早案例，參考宣告尚未證實正式應用可執行。D4 沒有已知的公開 Store 訊息方法，使用 B4 讀取跨重啟資料。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

### 後端測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| `OnlineRoomStore.createRoom`、`addMember`、`members`（DB-01 起） | D1 | US1 | 真資料庫的席位保存及成員讀取 | Bearer 解析、REST 收據 |
| `OnlineRoomStore.createGame`、`addMove`、`moves`、`savedGame`（DB-02 起） | D2 | US1、US2、US3 | 保存、排序與首讀終局；後二者唯讀，不刷新期限 | 由哪個 HTTP 處理路徑提交 |
| `OnlineRoomStore.sync`、`play`、`leave`、`assessRooms`（DB-03～DB-14） | D2、D3 | US2 | 原席參數、精確期限與已提交裁定，可直接在無 HTTP context 下分辨寫入者 | 實際 Bearer 解析、Controller 接線及定時器啟用 |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready`（BE-01 起） | B1 | US1 | 房碼、授權身分、競態、開局和重播 | 畫面提示 |
| `POST /api/online/rooms/{roomId}/moves`（BE-10 起） | B2 | US1、US2 | 實際授權及落子回應，保存、輪次與結果 | 瀏覽器更新、啟用排程時的寫入來源 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave`（BE-06、BE-08 起） | B3 | US1、US2、US3 | REST 同步、原憑證與裁定、席位釋出 | 同步會重新評估，無法當作先前操作已保存的首讀 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`（BE-37 起） | B4、D4 | US3 | 成員授權、原文和按序恢復，GET 可唯讀清單 | 底層寫入者、頁面純文字呈現 |

### 前端畫面測試

| seam | 介面 | User Story | 能抓到 | 抓不到 |
| ---- | ---- | ---------- | ------ | ------ |
| 模式選單、建房／入房、準備（FE-01 起） | F1 | US1 | 同房、座位、可操作性及原因提示 | 並發入房的交易細節 |
| 各欄按鍵、盤面、手數、結果（FE-01 起） | F2 | US1、US2 | 回合、鎖盤、晚到快照及顯示時限 | 其他寫入者或落子交易歸因 |
| 原頁重整、等待、認輸及逾時顯示（FE-07 起） | F3 | US2、US3 | 既存身分的使用者路徑 | 毫秒內排程與請求的實際先後 |
| 聊天輸入、文字清單、房外（FE-09 起） | F4 | US3 | 使用者可見順序、純文字及錯誤回饋 | MySQL 同時寫入的交易過程 |

### 期限情境的候選與首讀

能力依據為 research.md §2–4 及其連結的本地 Store、服務、定時與測試環境宣告／摘錄。對相同房間，真實頁面操作、HTTP、`OnlineRoomService.play/leave/sync` 及以原席雜湊進入的 `OnlineRoomStore.play/leave/sync` 分別是對應操作的候選。直接建構 Store 能同時保留原席、手數或離房資格及資料庫交易，且不啟動定時器。應先以第一個可驗證案例確認宣告已有所需行為，尤其是以傳入的時間評估期限和提交拒絕時應保存的獨立裁定。直接 Store 的結果不證明實際 Bearer 解析。HTTP 與畫面仍覆蓋接線、真實授權與結果呈現。

| 情境與可改寫來源 | 同業務效果的候選與取捨 | 保護和觀測 |
| ---- | ---- | ---- |
| 5 秒暫離、原輪次仍在線落子 | B3 同步、Store sync、assessRooms、F3 前景輪詢都可令暫停先發生。B2、服務 play、Store play 才驗原席原輪次的落子限制。領域 `evaluate`、`away` 僅計算，`play` 只驗規則，不能確認持久化。 | DB-04 驗證同步可見門檻，BE-26 驗證已暫停的 HTTP 拒絕與原盤，DB-12 驗證未處理期限時不會因落子刷新。 |
| 30 秒對手剛到期、原輪次在線 | `POST /api/online/rooms/{roomId}/moves`、服務 play、Store play 可讓該人落子；選可單獨執行的 Store play。前景同步、離房、聊天及排程也可能先存 timeout，不能作為等價操作。 | DB-07 在首次唯讀保存前只有目標落子，BE-31 保留 HTTP 測試。 |
| 30 秒雙方到期與原輪次已到期 | 同樣 三層落子候選；先用已認證的原輪次以免由錯誤玩家擋掉。排程、同步、離房、聊天能先存 void，另做會掩蓋拒絕未保存。 | DB-08 首讀 void，BE-32 測實際錯誤碼。 |
| 30 秒對手到期但原輪次仍離線可續局 | 三層落子皆是候選。同步會刷新請求者並可改裁為 timeout，排程可先暫停；離房或聊天不是落子。 | DB-12 先唯讀 lastSeenAt 和棋局。未改棋局與時鐘可直接驗證；無法從保存棋局辨識是否已寫入房間 paused。 |
| 30 秒到期者離房；在線者在對手到期同刻離房；仍可重連的離線者在界線前離房 | F3、HTTP 或服務 leave 及 Store leave 皆可執行離席。領域 `resign`、`finish` 無原身分和交易。排程、同步、落子、聊天可以先裁定，也會讓缺少到期處理的 leave 測試誤過。用同一原席雜湊的獨立 Store leave。 | DB-09 驗拒絕後 timeout 已存；DB-10 驗合法離席無改判；DB-11 驗未到期離席按認輸。BE-25、BE-33、BE-34 及 FE-08 保留授權與呈現。 |
| 30 秒到期原席讀取、另一席仍離線；另一席在期限內返回；雙方先後到期 | F3、HTTP 或服務 sync、Store sync 各自可驗原身分同步。領域 `checkIn` 無提交；`assessRooms` 不會讓原席返回、不能取代同步。其他請求及定時器能先保存共同的結局。 | DB-13、DB-14 從單獨 Store 看首讀裁定和最後在線；BE-28～BE-30 覆蓋 HTTP，FE-07 保留兩頁。DB-05 直接驗定時評估可提交。 |
| 30 秒傳送訊息：發送者在線、離線未到期、本人到期且對手在線／尚離線、雙方到期 | F4 及 B4 POST 均可發送，未見服務或 Store 的公開發送宣告。B4 GET 與 Store savedGame、members 只讀；sync、排程、leave、play 可能另寫裁定，無訊息收據，不能取代發送。 | BE-47～BE-51 先讀保存與在線時間，再讀訊息。定時器可能先補寫，故 HTTP 結果與保存可檢查，提交歸因見風險。BE-37、BE-44、BE-52 驗證原文、序號、重送與保存。 |
| 正常落子或聊天被錯誤當作續期；離席被錯當同步 | Store play／leave 是對應 B2／B3 操作的資料邊界；只有 B4 POST 是已知發送邊界；B4 GET 與 Store 抽取的查詢可唯讀。同步能刷新本人時間，禁止在首次讀前使用；背景評估有可能改裁，但規格禁止代做報到。 | DB-06、DB-09、DB-11、DB-12、BE-45、BE-46、BE-47～BE-51。已離席者最後在線若讀取結果只含有效席，無法取證內部歷史時間。 |
| 晚到畫面、競爭落子／席位、關閉房間及重送 | 只有實際瀏覽器能驗狀態倒退。舊快照可能被下一次同步遮蓋，先阻絕後來回應。入房、準備、落子、離房、聊天的公開命令與原收據驗各自實際副作用；Store members、savedGame、GET messages 只能取證。 | FE-02 驗交付順序；BE-03、BE-05、BE-07、BE-08、BE-09、BE-11、BE-23～BE-25、BE-44 觀察已確認結果，別用再送新命令補正原結果。 |

## 測試資料與環境

### 環境

- **資料庫**：每個案例、資料組以獨立 MySQL 8.4 Testcontainers 資料庫開始，先套用 Flyway。服務重啟案例只重啟 HTTP、保留容器、既有資料、業務時鐘與分頁。直接 Store 案例只啟用資料庫，不啟用 HTTP 或背景工作。research.md §3–4 已有直接連線與啟動參考。
- **時間**：`t0=2026-12-13T00:00:00Z`。非時間案例業務時間固定 t0。有期限案例使用參考環境可控 UTC Clock（到微秒）；前提完成後按列出的絕對偏移推進，不以等待取代。HTTP 整合可能有獨立定時評估，測量接線不等於鑑別寫入來源。瀏覽器 2 秒目標使用實際單調時間，與業務時鐘分開。
- **先手**：固定小明先手，BE-07 加跑小華先手。可控抽籤見 research.md §4。紅黃取座位快照；開發場景小明紅席、小華黃席。
- **測試識別**：Store 直接輸入 R、M、H、G 為測試提供的固定 UUID，分別以十進位 901、902、903、904 左補零填入 `00000000-0000-4000-8000-000000000000` 的末 12 碼。O1～O99 為同樣規則用所列流水號。HTTP 系統產生的 roomId、gameId、memberId、房碼使用該次建立／加入／開局回應，本文的「原棋局」指該 gameId。小明、小華、小美使用不同的測試分頁憑證，只在 Authorization Bearer 傳送，Store 的 HM、HH 為對應身分雜湊，Qn 為同一 O n 的標準化請求摘要。暱稱與輸入按各案例給定。除非指定重送，每次請求使用不同操作識別。
- **雙頁**：Chromium 兩個獨立瀏覽器情境，第三訪客另開情境；本機測試服務 8194／5194。畫面真正呼叫後端及隔離資料庫。期限案例僅放行指定的玩家同步用於建立前提與觀測，遲到回應案例控制交付順序，效能量測的兩頁均保持前景可同步，無額外延遲。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| Store 單席 | 測試房 R、TEST01、小明 M | 在 t0 以 DB-01 的 createRoom 參數建房 | US1 DB-01 之後 |
| Store 一手棋 | R、G，小明紅先手、小華黃，兩席最後在線 t0，原有第 1 手欄 1，下手小華 | Store 單席，加 DB-02 的 addMember、createGame 參數，然後 `addMove(G,1,1)`，此後不啟用 HTTP | US1 DB-02 之後 |
| API 單席 | 小明，原房碼與房間 id | 小明依 BE-01 以 O1 建房 | US1 BE-01 之後 |
| API 雙席等候 | 小明及小華未準備 | API 單席，小華依 BE-02 以 O2 加入 | US1 BE-02 之後 |
| API 空盤 | 小明先手，房內 0 手與原 gameId | API 雙席等候，小明 O4、小華 O5 分別準備 | US1 BE-07 之後 |
| API 一手棋 | 小明紅棋在底列欄 1，下一手小華、兩席最後在線 t0 | API 空盤，依 BE-10 在 t0 落第 1 手並由小華同步 | US1 BE-10 之後 |
| API 直連四 | 原棋局 7 手、勝方小明 | API 空盤，從 O10 起，每手一個操作識別，依 BE-16 交替落欄 1、2、1、2、1、2、1 | US1 BE-16 之後 |
| 雙頁空盤 | 小明、小華各見同房空盤 | 開兩個新頁依 FE-01 步驟 1～2 建房、入房、各按「準備」 | US1 FE-01 之後 |
| 雙頁一手棋 | 兩頁見第 1 手欄 1，小華行第 2 手 | 雙頁空盤，在 t0 小明點第 1 欄，兩頁在 t0 確認在線及收到該手；期限分支隨後依案例控制網路 | US1 FE-01 之後 |
| API 一則訊息 | 原一手棋、小明已確認序號 1 的純文字 | API 一手棋，在 t0 由小明以 O40 送出 BE-37 的首則 ` 你好 `，以成員 GET 確認序號 | US3 BE-37 之後 |

棋步驗算按奇數小明／偶數小華、同欄由底向上累加，快照列由頂到底。BE-16 第 7 手落第 1 欄第 4 列；BE-17 第 7 手落第 4 欄底列；BE-18、BE-19 的最後一手各只形成指定的一種斜向連四；BE-20、BE-21 前 41 手均未連四，末手前者棋盤填滿且雙方無連四，後者末手同時成連四。滿欄組的 3 號欄交替堆 6 手不成連四。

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

- 「等於」「仍為」「原值」「不變」逐欄嚴格比對，含 null、棋譜順序與原訊息的空格；定義的 status／code 逐值比對。原席 id 由成功入房回應取值。
- 「恰好」要求列出的筆數與內容均吻合；盤面、棋步與訊息按指定順序比對，競爭結果只比對成功與拒絕的數量，不預定勝者。
- 「不含」檢查完整輸出無該值或受保護欄位。「顯示」以可見文字或具名控制的狀態比對；「原樣文字」同時檢查內容及文字節點。「停止落子」指全部欄按鈕皆不可操作。
- 「2 秒內」為對手頁首次呈現該手和新回合的時間減發起方成功收到已確認落子的時間，採同一單調時間軸，差值 ≤2000 毫秒；若已呈現則記為 0。

### US1 與朋友從建房玩到終局（開發順序 1）

- **涵蓋需求**：FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-015、FR-016、FR-017、FR-018、NFR-001、SC-001、SC-002、SC-003、US1-1、US1-2、US1-3、US1-4、US1-5、US1-6、US1-7、US1-8
- **Independent Test**：FE-01

#### DB-01 建房保存第一席

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.createRoom`、`members`
- **意圖**：防止建房後查不到原席位
- **前置條件**：環境段「資料庫」、「時間」、「測試識別」
- **輸入**：`createRoom(R, "TEST01", M, "小明", HM, t0)`
- **觀測通道**：`members(R)`
- **預期輸出**：恰好一席，id=M、暱稱小明、紅席、未準備
- **必須不變**：無，R 為新房間
- **預期 Red**：查不到 M
- **需求依據**：FR-001、FR-015

#### DB-02 已保存棋步可讀回

- **類型**：TDD Slice
- **介面／seam**：D2／`OnlineRoomStore.addMember`、`createGame`、`addMove`、`moves`、`savedGame`
- **意圖**：防止已保存的棋步不能復原
- **前置條件**：Fixture「Store 單席」
- **輸入**：`addMember(R,H,"小華",YELLOW,HH,t0)`；`createGame(R,G,M,t0)`；`addMove(G,1,1)` 再 `addMove(G,2,2)`
- **觀測通道**：`moves(G)`、`savedGame(R)`
- **預期輸出**：讀回棋局 G、先手 M、序列恰好為 (G,1,1)、(G,2,2)，結果 in_progress
- **必須不變**：原先小明的 memberId 不變，由先手欄讀回 M
- **預期 Red**：只讀回第 2 手
- **需求依據**：FR-015

#### BE-01 暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建房成功卻缺少可邀請的房碼
- **前置條件**：環境段「資料庫」、「測試識別」
- **輸入**：小明 Bearer 送 `{"operationId":"O1","nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，房碼為非空字串，room.status=waiting，恰好一席且 youMemberId 等於該席 id，暱稱小明；整份回應不含 Bearer 值
- **必須不變**：無，新房間無既存狀態
- **預期 Red**：201 但 room.code 為空
- **需求依據**：FR-001、US1-1

#### BE-02 以房碼加入第二席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止合法房碼加入時配到不同房
- **前置條件**：Fixture「API 單席」
- **輸入**：小華 Bearer 送 `{"operationId":"O2","code":"房碼","nickname":"小華"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201，room.id 與 code 等於建立回應，席位恰好為小明與小華且色別不同，youMemberId 等於小華席位 id
- **必須不變**：小明 id、席色與暱稱不變
- **預期 Red**：201 但 room.id 不等於原房
- **需求依據**：FR-001、US1-1

#### BE-03 同一最後空席只分配一次

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止兩個競爭者拿到同一剩餘席位
- **前置條件**：Fixture「API 單席」
- **輸入**：小華與小美使用各自 Bearer、O2 與 O3，各送原房碼與各自暱稱；兩個請求並行
- **觀測通道**：兩個 HTTP 回應，Store `members(roomId)`
- **預期輸出**：狀態及代碼恰好為一個 201 和一個 409 ROOM_FULL；保存的小明加成功者恰好兩席
- **必須不變**：原席小明 id、色別、暱稱不變
- **預期 Red**：兩個 201
- **需求依據**：FR-002、FR-016、US1-2

#### BE-04 不存在的房碼被拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止不存在的房碼建立席位
- **前置條件**：環境段「資料庫」、「測試識別」
- **輸入**：小美送 `{"operationId":"O3","code":"NONE01","nickname":"小美"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：404 ROOM_NOT_FOUND，無房間或席位資料
- **必須不變**：無，資料庫原為空
- **預期 Red**：201 且回傳席位
- **需求依據**：FR-002、US1-2

#### BE-05 重送加入取得原席

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止原加入重送被當成新入房
- **前置條件**：Fixture「API 雙席等候」
- **輸入**：以小華原 Bearer 重送原 O2、房碼與暱稱
- **觀測通道**：HTTP 回應，`members(roomId)`
- **預期輸出**：201，receipt 等於首次；成員仍恰好原雙席
- **必須不變**：原席 id、色別與暱稱不變
- **預期 Red**：409 ALREADY_JOINED
- **需求依據**：FR-016

#### BE-06 房內同步對應原身分

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房外的 Bearer 取得房間狀態
- **前置條件**：Fixture「API 雙席等候」
- **輸入**：小明與僅持房碼的小美各對同一 roomId 送無 body 的 POST sync
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：小明 200 且 youMemberId 等於小明 id；小美 403 ROOM_FORBIDDEN 且不含房內成員、盤面、訊息
- **必須不變**：小明的席位、房碼、房間 id 不變
- **預期 Red**：小美收到 200 與房內資料
- **需求依據**：FR-015、FR-016

#### BE-07 雙方準備才建唯一空盤

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止準備狀態重送多建棋局
- **前置條件**：Fixture「API 雙席等候」
- **輸入**：小明以 O4 準備；再並行兩次小華 `{"operationId":"O5"}`；相同資料另以小華固定先手重建一房
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`
- **預期輸出**：第一回應僅小明 ready、game=null。第二席兩回應 200 且 receipt 相等，同一 game.id、空盤 42 格、moveCount=0、turnNumber=1，firstMemberId=currentMemberId 等於本組固定人選。資料庫只讀得同一局
- **必須不變**：兩個原席的 id、色別不變
- **預期 Red**：同一場兩次第二席準備讀到不同 game.id
- **需求依據**：FR-003、FR-016、US1-3

#### BE-08 等候離房清除留下者準備

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止補位沿用上一組玩家準備
- **前置條件**：Fixture「API 雙席等候」，小明以 O4 準備
- **輸入**：小華以 O6 離開，讀 `members(roomId)` 後小美以 O7 與原房碼加入
- **觀測通道**：離房及加入 HTTP 回應，`members(roomId)`
- **預期輸出**：200 離開後保存的留下席小明 ready=false；新人 201 且兩席皆未準備，game=null
- **必須不變**：房間 id、房碼與留下席 id 不變
- **預期 Red**：新人加入時小明仍 ready=true
- **需求依據**：FR-007、US1-7

#### BE-09 最後一席離開使房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止空房碼被重新加入
- **前置條件**：Fixture「API 單席」
- **輸入**：小明以 O6 離開，取回應後小美以 O7、原房碼、暱稱小美加入
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：離開 200，加入 404 ROOM_NOT_FOUND
- **必須不變**：無，最後席釋出且房關閉
- **預期 Red**：小美加入得到 201
- **需求依據**：FR-007、FR-002、US1-7、US1-2

#### BE-10 合法落子依重力換手

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已確認的合法手沒有更新同房盤面
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明送 `{"operationId":"O10","gameId":"原棋局","turnNumber":1,"columnNumber":1}`，小華取得原房同步
- **觀測通道**：兩個 HTTP 回應
- **預期輸出**：200，room/game 盤面只有紅棋於第 1 欄底列，lastMove=(1,1,1,red)，moveCount=1、turnNumber=2、currentMemberId=小華 id
- **必須不變**：原棋局、先手、房間、席位不變
- **預期 Red**：棋子出現在頂列，或仍為小明回合
- **需求依據**：FR-004、FR-005、US1-4

#### BE-11 同一手並發只確認一次

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止同一操作重送多落一顆棋
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明並行兩次送同一 O10、原棋局、第 1 手第 1 欄
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：兩回應均 200 且 receipt 完全相等；兩快照下一手=2、行棋者=小華；保存序列恰好 (1,1)
- **必須不變**：原棋局、先手、結果 in_progress 不變
- **預期 Red**：保存兩手，或第二回應為 STALE_TURN
- **需求依據**：FR-016、SC-003

#### BE-12 拒絕錯誤玩家

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止接受錯誤玩家的落子
- **前置條件**：Fixture「API 空盤」
- **輸入**：小華以 O30、原棋局、第 1 手第 1 欄落子
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：409 WRONG_TURN
- **必須不變**：已保存的棋步序列、手數、棋局結果與勝方等於輸入前
- **預期 Red**：200 且保存了該落子
- **需求依據**：FR-005、US1-5

#### BE-13 拒絕舊手數

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止接受舊手數的落子
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小華以 O30、原棋局、第 1 手第 2 欄落子
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：409 STALE_TURN
- **必須不變**：已保存的棋步序列、手數、棋局結果與勝方等於輸入前
- **預期 Red**：200 且保存了該落子
- **需求依據**：FR-005、US1-5

#### BE-14 拒絕越界欄位

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止接受越界欄位的落子
- **前置條件**：Fixture「API 空盤」
- **輸入**：小明以 O30、原棋局、第 1 手第 8 欄落子
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：400 INVALID_COLUMN
- **必須不變**：已保存的棋步序列、手數、棋局結果與勝方等於輸入前
- **預期 Red**：200 且保存了該落子
- **需求依據**：FR-005、US1-5

#### BE-15 拒絕滿欄

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止接受滿欄的落子
- **前置條件**：Fixture「API 空盤」，雙方交替完成第 1～6 手均落第 3 欄
- **輸入**：小明以 O30、原棋局、第 7 手第 3 欄落子
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：409 COLUMN_FULL
- **必須不變**：已保存的棋步序列、手數、棋局結果與勝方等於輸入前
- **預期 Red**：200 且保存了該落子
- **需求依據**：FR-005、US1-5

#### BE-16 直向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把直向連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 6 手交替落欄 1、2、1、2、1、2，每手均成功且結果 in_progress
- **輸入**：小明用 O80、原棋局、第 7 手、欄 1 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 connect_four、勝方 小明 id、status=finished、currentMemberId=turnNumber=null，moveCount=7；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：讀到 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-17 橫向連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把橫向連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 6 手交替落欄 1、1、2、2、3、3，每手均成功且結果 in_progress
- **輸入**：小明用 O80、原棋局、第 7 手、欄 4 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 connect_four、勝方 小明 id、status=finished、currentMemberId=turnNumber=null，moveCount=7；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：讀到 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-18 左下至右上連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把左下至右上連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 14 手交替落欄 7、7、2、5、5、6、4、7、1、6、5、4、6、5，每手均成功且結果 in_progress
- **輸入**：小明用 O80、原棋局、第 15 手、欄 7 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 connect_four、勝方 小明 id、status=finished、currentMemberId=turnNumber=null，moveCount=15；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：讀到 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-19 左上至右下連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把左上至右下連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 14 手交替落欄 6、7、1、3、1、2、5、1、3、2、2、3、1、7，每手均成功且結果 in_progress
- **輸入**：小明用 O80、原棋局、第 15 手、欄 4 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 connect_four、勝方 小明 id、status=finished、currentMemberId=turnNumber=null，moveCount=15；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：讀到 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-20 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把滿盤無連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 41 手交替落欄 4、2、1、5、6、6、3、2、7、6、4、3、7、6、3、1、6、1、2、2、5、6、3、1、7、5、5、5、2、2、1、4、1、7、4、5、7、4、4、7、3，每手均成功且結果 in_progress
- **輸入**：小華用 O80、原棋局、第 42 手、欄 3 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 draw、勝方 null、status=finished、currentMemberId=turnNumber=null，moveCount=42；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：滿盤且結果仍為 in_progress
- **需求依據**：FR-006、FR-015、US1-6

#### BE-21 滿盤同時連四

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止把滿盤同時連四判成其他結果
- **前置條件**：Fixture「API 空盤」；雙方依第 1 至 41 手交替落欄 1、2、6、3、2、2、4、1、3、7、5、7、4、3、2、3、6、7、2、3、7、1、3、5、2、1、7、6、4、5、5、6、7、6、5、5、1、4、4、4、1，每手均成功且結果 in_progress
- **輸入**：小華用 O80、原棋局、第 42 手、欄 6 落子
- **觀測通道**：HTTP 回應，立即唯讀 `savedGame(roomId)`
- **預期輸出**：200，結果 connect_four、勝方 小華 id、status=finished、currentMemberId=turnNumber=null，moveCount=42；Store 保存相同結果、勝方與完整棋步順序
- **必須不變**：既有棋步前綴、棋局 id 不變
- **預期 Red**：讀到 draw
- **需求依據**：FR-006、FR-015、US1-6

#### BE-22 拒絕終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止接受終局後落子的落子
- **前置條件**：Fixture「API 直連四」
- **輸入**：小華以 O30、原棋局、第 8 手第 2 欄落子
- **觀測通道**：落子 HTTP 回應，隨後直接讀 Store `savedGame(roomId)`，期間沒有其他落子
- **預期輸出**：409 GAME_FINISHED
- **必須不變**：已保存的棋步序列、手數、棋局結果與勝方等於輸入前
- **預期 Red**：200 且保存了該落子
- **需求依據**：FR-005、US1-5

#### BE-23 舊收據搭配當前而非舊盤

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止重送第一手把已確認第二手藏回舊快照
- **前置條件**：Fixture「API 一手棋」；小華以 O11 落第 2 手第 2 欄
- **輸入**：小明重送原 O10、原棋局、第 1 手、第 1 欄
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`
- **預期輸出**：200 且 receipt 等於第一手原收據；room 的 moveCount=2、turnNumber=3、小明行棋
- **必須不變**：已保存兩手與同一棋局 id 不變
- **預期 Red**：收據相同但 room.moveCount=1
- **需求依據**：FR-004、FR-016

#### BE-24 操作識別不可更換輸入

- **類型**：TDD Slice
- **介面／seam**：B2、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止舊操作識別改欄仍被當成相同操作
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小明使用 O10、原棋局、第 1 手、第 2 欄
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`
- **預期輸出**：409 OPERATION_CONFLICT
- **必須不變**：原一手第 1 欄、棋局 id 與結果不變
- **預期 Red**：返回原操作成功的 200
- **需求依據**：FR-016

#### FE-01 兩頁從建房至七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2、B1、B2、B3／模式選單、準備、棋盤
- **意圖**：防止雙頁無法共用一局直至勝負
- **前置條件**：環境段「雙頁」、「先手」
- **輸入**：
  1. 甲乙各開首頁。甲選「線上雙人」，輸入「小明」，按「建立房間」。乙選相同模式，輸入「小華」與甲畫面的房碼，按「加入房間」。
  2. 甲按「準備」，乙按「準備」。
  3. 甲乙輪流操作欄 1、2、1、2、1、2，各手看到確認後再操作下一手。
  4. 甲操作第 1 欄確認第 7 手。
- **觀測通道**：兩個前景頁的房碼、座位、盤面、回合與欄按鈕；記錄落子成功回應和 DOM 首次顯示的單調時間；由雙頁落子的確認回應讀 game.id
- **預期輸出**：
  1. 共用一個房碼，同見兩個不同席位，小明及小華各為自己。
  2. 只看到一個空盤，雙頁同認小明先手，只有小明的欄可操作。
  3. 每步雙頁同見相同棋盤及已確認手數。紅棋在第 1 欄底部連續 3 格、黃棋在第 2 欄底部連續 3 格；對手自落子確認成功起 2 秒內看到該手及新回合。每步只有下一手玩家可操作。
  4. 兩頁都顯示「小明獲勝」，共 7 手，所有欄停用。
- **必須不變**：建房後的房碼、兩席對應與開局後棋局 id 不變
- **預期 Red**：其中一頁未顯示第七手勝方，仍可落子
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、NFR-001、SC-001、SC-002、US1-1、US1-3、US1-4、US1-6

#### FE-02 較舊快照晚到不回退

- **類型**：TDD Slice
- **介面／seam**：F2、B3／棋盤與同步回應
- **意圖**：防止晚到舊快照覆蓋已確認棋步
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：保留小華的一筆空盤 200 同步回應；小明點第 1 欄，讓小華先收到並顯示新版本，再交付前述同房舊回應；首次觀測前不交付其他快照
- **觀測通道**：小華 DOM 每次快照交付後的棋盤、手數、回合；出入站 HTTP 事件順序
- **預期輸出**：舊回應交付後仍有 1 手，底列第 1 欄紅棋，顯示「輪到你了」
- **必須不變**：新版本顯示的盤面、手數、輪次保持相同
- **預期 Red**：交付舊回應後手數回到 0
- **需求依據**：FR-004、US1-4

#### FE-03 同機雙人保留原玩法

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與棋盤
- **意圖**：防止原有同機雙人模式無法進行首輪
- **前置條件**：環境段「雙頁」中一個全新頁面
- **輸入**：按「同機雙人」，點第 1 欄
- **觀測通道**：該頁席位、盤面、欄與當前回合
- **預期輸出**：紅棋在第 1 欄底，控制切換到黃方
- **必須不變**：本局模式維持 同機雙人
- **預期 Red**：首次落子沒有棋子或後續輪次
- **需求依據**：FR-017、US1-8

#### FE-04 人機對戰保留原玩法

- **類型**：TDD Slice
- **介面／seam**：F1、F2／模式選單與棋盤
- **意圖**：防止原有人機對戰模式無法進行首輪
- **前置條件**：環境段「雙頁」中一個全新頁面
- **輸入**：按「人機對戰」，點第 1 欄
- **觀測通道**：該頁席位、盤面、欄與當前回合
- **預期輸出**：顯示玩家與電腦，紅方在第 1 欄底落子後，電腦確認一手，輪到玩家；電腦行棋期間欄停用
- **必須不變**：本局模式維持 人機對戰
- **預期 Red**：首次落子沒有棋子或後續輪次
- **需求依據**：FR-017、US1-8

#### FE-05 線上棋盤使用指定外觀

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上棋盤
- **意圖**：防止線上房失去指定桌遊視覺
- **前置條件**：Fixture「雙頁空盤」
- **輸入**：小明點第 1 欄，小華點第 2 欄
- **觀測通道**：畫面的計算樣式、棋色文字及焦點
- **預期輸出**：背景色 #0B1630，棋子 #F76472 與 #FFD15C；字型宣告採 §2 系統字型堆疊；存在可聚焦的可用欄，兩席與棋色有文字
- **必須不變**：線上模式與兩席身份不變
- **預期 Red**：板上兩色使用同色且無相應文字
- **需求依據**：FR-018、US1-8

#### FE-06 滿房與失效房碼顯示對應原因

- **類型**：TDD Slice
- **介面／seam**：F1／入房表單
- **意圖**：防止房碼准入拒絕缺少原因
- **前置條件**：環境段「雙頁」，兩組獨立房間。第一組由小明與小華以 FE-01 的步驟 1 入房；另一組小明建房並按「離開房間」
- **輸入**：小美各以第三個獨立頁面填入暱稱和對應房碼，按「加入房間」
- **觀測通道**：小美的頁面
- **預期輸出**：雙席滿房顯示「房間已滿」；已關房顯示「找不到房間，或房碼已失效」
- **必須不變**：小美保持在入房表單
- **預期 Red**：無原因地回到表單或進入房間
- **需求依據**：FR-002、US1-2

### US2 離線後在期限內續局（開發順序 2）

- **涵蓋需求**：FR-008、FR-009、FR-010、FR-011、FR-015、FR-016、US2-1、US2-2、US2-3、US2-4
- **Independent Test**：FE-07

#### DB-03 只讓原席同步續期

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`members`
- **意圖**：防止同步刷新對手期限
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估
- **輸入**：t0+4 秒以 `sync(R,HH,Clock)` 讓小華同步
- **觀測通道**：呼叫完成首次讀 `members(R)`
- **預期輸出**：小華 lastSeenAt=t0+4 秒，小明 lastSeenAt=t0
- **必須不變**：原雙席 id、暱稱與席色不變
- **預期 Red**：小明 lastSeenAt 也變成 t0+4 秒
- **需求依據**：FR-010、FR-015

#### DB-04 離線剛滿五秒才暫停

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`
- **意圖**：防止暫停門檻提前或延後
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估，每組重置房間
- **輸入**：在各組分別於 t0+4.999999 秒、t0+5 秒、t0+5.000001 秒讓小華 `sync(R,HH,Clock)`
- **觀測通道**：單次同步的 `Membership.room.status` 與 `savedGame(R)`
- **預期輸出**：依序 playing、paused、paused；保存結果 in_progress
- **必須不變**：原棋步與先手不變
- **預期 Red**：5 秒時仍 playing
- **需求依據**：FR-009、US2-2

#### DB-05 定時評估保存期限裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.assessRooms`、`savedGame`、`members`
- **意圖**：防止定時評估完成後沒有保存終局
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或背景評估。小華在 t0+26 秒定時檢查以前用 `sync(R,HH,Clock)` 確認在線
- **輸入**：t0+30 秒僅呼叫一次 `assessRooms(Clock)`
- **觀測通道**：方法返回後、任何同步前唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：保存 timeout、winner=H；小明 lastSeenAt=t0、小華仍 t0+26 秒
- **必須不變**：第 1 手、雙席與先手不變
- **預期 Red**：保存仍為 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-06 合法落子不刷新本人期限

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`members`、`savedGame`
- **意圖**：防止已接受落子被當作在線確認
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或其他寫入
- **輸入**：t0+4 秒小華呼叫 `play(R,HH,O11,Q11,G,2,2,t0+4秒)`
- **觀測通道**：回傳與首次唯讀 `members(R)`、`savedGame(R)`
- **預期輸出**：接受第 2 手並保存；小華 lastSeenAt 仍為 t0
- **必須不變**：小明時間、雙席、第一手不變
- **預期 Red**：有第二手且小華 lastSeenAt 更新為 t0+4 秒
- **需求依據**：FR-010、FR-015

#### DB-07 滿三十秒的合法輪次先裁定再拒絕

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止拒絕落子一起回滾應提交的逾時勝負
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估；t0+26 秒小華 `sync(R,HH,Clock)`，小明未再確認；首次讀 `savedGame(R)` 確認尚未終局
- **輸入**：t0+30 秒小華呼叫 `play(R,HH,O11,Q11,G,2,2,t0+30秒)`
- **觀測通道**：呼叫結果，立即唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：落子未接受；當下已保存 timeout、winner=H
- **必須不變**：兩席 lastSeenAt 與原第 1 手不變
- **預期 Red**：落子遭拒，但保存仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-08 到期席位發起落子仍保存雙方作廢

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`savedGame`、`members`
- **意圖**：防止先拒絕到期操作者而漏存雙方作廢
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估、兩席皆僅 t0 確認在線
- **輸入**：t0+30 秒由原輪次的小華 `play(R,HH,O11,Q11,G,2,2,t0+30秒)`
- **觀測通道**：呼叫結果與首次唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：落子未接受，保存 void、winner=null
- **必須不變**：兩席 lastSeenAt=t0，原第 1 手不變
- **預期 Red**：落子遭拒但保存仍 in_progress，或小華時間被刷新
- **需求依據**：FR-010、FR-015、US2-4

#### DB-09 到期席位離開仍保存既定逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止離開的權限拒絕漏存到期裁定
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估；小華在 t0+26 秒同步確認，小明未再確認
- **輸入**：t0+30 秒小明以 `leave(R,HM,O6,Q6,Clock)` 離開
- **觀測通道**：呼叫結果，首次唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：離開未接受，已保存 timeout、winner=H
- **必須不變**：兩席仍在，lastSeenAt 分別 t0 與 t0+26 秒，原第 1 手不變
- **預期 Red**：返回拒絕但仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-10 在線者到期同刻離開不覆寫逾時勝負

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止在線者離開把剛應確定的勝負改成認輸
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估；小華在 t0+26 秒同步確認，小明未再確認
- **輸入**：t0+30 秒小華用 `leave(R,HH,O6,Q6,Clock)`
- **觀測通道**：呼叫結果與首次唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：離開成功，保存 timeout、winner=H，小華席已釋出
- **必須不變**：原棋步序列與先手，以及小明 lastSeenAt=t0 不變
- **預期 Red**：保存 resignation、winner=M
- **需求依據**：FR-008、FR-010、FR-015、FR-016、US2-4

#### DB-11 仍可重連的離線者離開直接認輸

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.leave`、`savedGame`、`members`
- **意圖**：防止把未到期的離席當成同步返場
- **前置條件**：Fixture「Store 一手棋」；無 HTTP 或定時評估，小明在 t0+23 秒同步，小華未再確認
- **輸入**：t0+29 秒小華 `leave(R,HH,O6,Q6,Clock)`
- **觀測通道**：呼叫結果及首次唯讀 `savedGame(R)`、`members(R)`
- **預期輸出**：離開成功並保存 resignation、winner=M
- **必須不變**：小明 lastSeenAt=t0+23 秒，原棋步與先手不變
- **預期 Red**：離開失敗且結果仍 in_progress
- **需求依據**：FR-008、FR-010、US2-1

#### DB-12 對手到期但原輪次仍離線不可落子

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.play`、`members`、`savedGame`
- **意圖**：防止合法輪次的離線者以落子代替同步返場
- **前置條件**：Fixture「Store 一手棋」；直接 Store，無 HTTP、排程或其他寫入；小華於 t0+20 秒同步，小明未再確認
- **輸入**：t0+30 秒小華 `play(R,HH,O11,Q11,G,2,2,t0+30秒)`
- **觀測通道**：回傳結果和首次唯讀 `members(R)`、`savedGame(R)`
- **預期輸出**：落子未接受，保存 in_progress 且 winner=null；小華 lastSeenAt=t0+20 秒
- **必須不變**：小明 lastSeenAt=t0，原第 1 手不變
- **預期 Red**：小華時間被刷新，或保存 timeout、小華勝
- **需求依據**：FR-009、FR-010、US2-2、US2-4

#### DB-13 仍離線的合資格玩家可同步完成逾時裁定

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`members`、`savedGame`
- **意圖**：防止同步已認定勝方卻未保存裁定
- **前置條件**：Fixture「Store 一手棋」；直接 Store，無 HTTP、排程或其他寫入；小華於 t0+20 秒同步，小明未再確認
- **輸入**：t0+30 秒由原席小華 `sync(R,HH,Clock)`
- **觀測通道**：回傳 room 與首次唯讀 `members(R)`、`savedGame(R)`
- **預期輸出**：room.status=finished，保存 timeout、winner=H；小華 lastSeenAt=t0+30 秒
- **必須不變**：小明 lastSeenAt=t0，原第 1 手不變
- **預期 Red**：回傳 finished 但保存結果仍 in_progress
- **需求依據**：FR-010、FR-015、US2-4

#### DB-14 逾期後原席讀取不刷回在線

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`members`、`savedGame`
- **意圖**：防止已到期的原席以同步復活
- **前置條件**：Fixture「Store 一手棋」；直接 Store，無 HTTP、排程或其他寫入；小華於 t0+20 秒同步，小明未再確認
- **輸入**：t0+30 秒由原席小明 `sync(R,HM,Clock)`
- **觀測通道**：回傳 room 與首次唯讀 `members(R)`、`savedGame(R)`
- **預期輸出**：room.status=paused，結果 in_progress、winner=null，兩席最後在線仍 t0、t0+20 秒
- **必須不變**：原第 1 手不變
- **預期 Red**：小明 lastSeenAt=t0+30 秒或 room.status=playing
- **需求依據**：FR-010、FR-015、US2-4

#### BE-25 在線席離開判認輸且重送保留收據

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`savedGame`
- **意圖**：防止重試離開時失去已確認的認輸
- **前置條件**：Fixture「API 一手棋」；兩席在線
- **輸入**：小明用 O6 離開；丟棄第一次回應後，以相同 Bearer 與 O6 重送
- **觀測通道**：攔截的首次 HTTP 回應、丟失後重送回應、Store 首次唯讀結果，最後觀測小華同步
- **預期輸出**：兩個 200 收據相等，重送 room=null；保存及小華快照均為 resignation，勝方小華，房間 finished
- **必須不變**：原棋步序列與棋局 id 不變
- **預期 Red**：重送得到 403 或裁定消失
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-26 離線滿五秒拒絕輪到的在線玩家

- **類型**：TDD Slice
- **介面／seam**：B3、B2／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止等待重連時接受合法輪次落子
- **前置條件**：Fixture「API 一手棋」；小明於 t0 後無流量
- **輸入**：t0+5 秒小華同步並以 O11 出第 2 手第 2 欄
- **觀測通道**：同步和落子 HTTP 回應及 `savedGame(roomId)`
- **預期輸出**：同步 200，status=paused，小明 presence=away，落子 409 GAME_PAUSED
- **必須不變**：原棋步、手數、先手及 in_progress 不變
- **預期 Red**：落子 200 且手數為 2
- **需求依據**：FR-009、US2-2

#### BE-27 原席在未滿三十秒返回後續同一手

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`members`
- **意圖**：防止原席在期限內被錯判為失效
- **前置條件**：Fixture「API 一手棋」；小明無流量，t0+26 秒小華同步
- **輸入**：t0+29.999999 秒小明原 Bearer 同步
- **觀測通道**：HTTP 回應及 `members(roomId)`
- **預期輸出**：200、playing、canAct=true；小明 lastSeenAt=t0+29.999999 秒，currentMemberId=小華 id、turnNumber=2、moveCount=1
- **必須不變**：小華最後在線 t0+26 秒，原第 1 手欄 1、棋局 id、先手與席位 id 不變
- **預期 Red**：paused 或 game.id 改變
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-28 已到期者同步不能續期

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`members`
- **意圖**：防止到期者同步重設原期限
- **前置條件**：Fixture「API 一手棋」；小華在 t0+20 秒同步，此後兩人無其他流量
- **輸入**：每組分別在 t0+30 秒及 t0+30.000001 秒讓小明原 Bearer 同步，再唯讀兩人最後在線
- **觀測通道**：這筆 HTTP 回應及立即 `members(roomId)`
- **預期輸出**：200、status=paused、canAct=false，小明 expired、小華 away；兩席最後在線仍為 t0 與 t0+20 秒
- **必須不變**：原棋盤、手數、in_progress 不變
- **預期 Red**：小明 lastSeenAt 變成請求時間，或返回 playing
- **需求依據**：FR-010、US2-4

#### BE-29 等待中的合資格對手返回即獲勝

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`、`savedGame`
- **意圖**：防止對手返回後仍維持等待
- **前置條件**：Fixture「API 一手棋」；小華於 t0+20 秒同步；t0+30 秒小明到期後同步取得 paused
- **輸入**：t0+31 秒小華以原 Bearer 同步
- **觀測通道**：回應與直接唯讀 `savedGame(roomId)`
- **預期輸出**：200、finished、結果 timeout、勝方小華，下一手欄位皆空；保存同一裁定
- **必須不變**：原棋步與房、席、局 id 不變
- **預期 Red**：回應仍 paused 或錯判 void
- **需求依據**：FR-010、FR-015、US2-4

#### BE-30 雙方都到期保存作廢

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/sync`、`savedGame`
- **意圖**：防止第二席到期後還能接管勝方
- **前置條件**：Fixture「API 一手棋」；小華於 t0+20 秒確認，t0+30 秒小明同步得到 paused
- **輸入**：t0+50 秒小華以原 Bearer 同步
- **觀測通道**：回應、`savedGame(roomId)`、`members(roomId)`
- **預期輸出**：200、finished、canAct=false、void、winnerMemberId=null，已保存同一結果
- **必須不變**：兩席 lastSeenAt 為 t0 與 t0+20 秒，原第 1 手欄 1、棋局 id、先手與席位 id 不變
- **預期 Red**：200 playing 或小華為勝方
- **需求依據**：FR-010、FR-015、US2-4

#### BE-31 在線者落子逢對手到期

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止 HTTP 入口對到期裁定與操作資格的判斷錯誤
- **前置條件**：Fixture「API 一手棋」；小華於 t0+26 秒同步、兩方此後無其他請求；在 t0+30 秒前讀存檔為 in_progress
- **輸入**：t0+30 秒 小華用原 Bearer 送 O11、原棋局、第 2 手欄 2
- **觀測通道**：HTTP 回應；不經同步，首次唯讀 `savedGame(roomId)` 及 `members(roomId)`。直接提交歸因見 DB-07，HTTP 可能受定時評估干擾
- **預期輸出**：409 GAME_FINISHED；首次讀結果為 timeout、小華獲勝
- **必須不變**：原棋步與未離席者最後在線時間不變
- **預期 Red**：拒絕後首次存檔仍 in_progress，或勝方被寫成認輸獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-32 雙方到期的原輪次落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/moves`、`savedGame`
- **意圖**：防止 HTTP 入口對到期裁定與操作資格的判斷錯誤
- **前置條件**：Fixture「API 一手棋」；兩席均未再確認；在 t0+30 秒前讀存檔為 in_progress
- **輸入**：t0+30 秒 小華用原 Bearer 送 O11、原棋局、第 2 手欄 2
- **觀測通道**：HTTP 回應；不經同步，首次唯讀 `savedGame(roomId)` 及 `members(roomId)`。直接提交歸因見 DB-08，HTTP 可能受定時評估干擾
- **預期輸出**：403 RECONNECT_EXPIRED；首次讀結果為 void、無勝方
- **必須不變**：原棋步與未離席者最後在線時間不變
- **預期 Red**：拒絕後首次存檔仍 in_progress，或勝方被寫成認輸獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-33 到期者離開

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/leave`、`savedGame`
- **意圖**：防止 HTTP 入口對到期裁定與操作資格的判斷錯誤
- **前置條件**：Fixture「API 一手棋」；小華於 t0+26 秒同步、兩方此後無其他請求；在 t0+30 秒前讀存檔為 in_progress
- **輸入**：t0+30 秒 小明用原 Bearer 送 O6
- **觀測通道**：HTTP 回應；不經同步，首次唯讀 `savedGame(roomId)` 及 `members(roomId)`。直接提交歸因見 DB-09，HTTP 可能受定時評估干擾
- **預期輸出**：403 RECONNECT_EXPIRED；首次讀結果為 timeout、小華獲勝
- **必須不變**：原棋步與未離席者最後在線時間不變
- **預期 Red**：拒絕後首次存檔仍 in_progress，或勝方被寫成認輸獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-34 在線者離開逢對手到期

- **類型**：TDD Slice
- **介面／seam**：B2、B3、D2／`POST /api/online/rooms/{roomId}/leave`、`savedGame`
- **意圖**：防止 HTTP 入口對到期裁定與操作資格的判斷錯誤
- **前置條件**：Fixture「API 一手棋」；小華於 t0+26 秒同步、兩方此後無其他請求；在 t0+30 秒前讀存檔為 in_progress
- **輸入**：t0+30 秒 小華用原 Bearer 送 O6
- **觀測通道**：HTTP 回應；不經同步，首次唯讀 `savedGame(roomId)` 及 `members(roomId)`。直接提交歸因見 DB-10，HTTP 可能受定時評估干擾
- **預期輸出**：200 且該席成功離房；首次讀結果為 timeout、小華獲勝
- **必須不變**：原棋步與未離席者最後在線時間不變
- **預期 Red**：拒絕後首次存檔仍 in_progress，或勝方被寫成認輸獲勝
- **需求依據**：FR-010、FR-015、US2-4

#### BE-35 重啟仍使用原在線期限

- **類型**：TDD Slice
- **介面／seam**：B3、D3／`POST /api/online/rooms/{roomId}/sync`、`members`
- **意圖**：防止後端重啟替原席重設重連窗口
- **前置條件**：Fixture「API 一手棋」；小華於 t0+26 秒同步，小明無流量
- **輸入**：t0+29 秒停止 HTTP 及其背景程序，用同一 MySQL 與時鐘重啟；t0+30 秒小明用原 Bearer 同步
- **觀測通道**：重啟後首次唯讀 `members(roomId)` 與同步回應
- **預期輸出**：重啟後仍保存原最後在線時間；小明 200、canAct=false、timeout、勝方小華
- **必須不變**：原棋步、房間及兩席 id 相同
- **預期 Red**：能繼續操作或遊戲重新開出
- **需求依據**：FR-010、FR-011、FR-015、US2-3、US2-4

#### BE-36 終局晚到操作不可覆寫勝負

- **類型**：TDD Slice
- **介面／seam**：B3、D2／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/{roomId}/sync`、`savedGame`
- **意圖**：防止終局後的離開覆蓋原勝負
- **前置條件**：Fixture「API 直連四」
- **輸入**：t0+31 秒小華以 O6 離房；小明以原 Bearer 同步
- **觀測通道**：HTTP 回應與 `savedGame(roomId)`
- **預期輸出**：離房 200；保存與回應仍為 connect_four、勝方小明
- **必須不變**：原 7 手及棋局 id 不變
- **預期 Red**：保存結果改為 resignation 或 void
- **需求依據**：FR-008、FR-010、FR-015、FR-016

#### FE-07 一手後離線可復原或裁定

- **類型**：Acceptance Journey
- **介面／seam**：F2、F3、B3／等候、續局與終局
- **意圖**：防止原頁離線後看不到正確續局或裁定
- **前置條件**：Fixture「雙頁一手棋」；各分支重建獨立房間
- **輸入**：
  1. 停止小明頁網路流量；在小明最後在線 t0+5 秒，小華同步並嘗試點第 2 欄。
  2. 第一分支在 t0+26 秒由小華同步，t0+29 秒以原頁恢復網路並重整小明頁。小美以新頁輸入原房碼及暱稱小美，按「加入房間」。
  3. 第二分支在 t0+26 秒由小華同步，小明不返回；t0+30 秒小華同步並查看結果。
  4. 第三分支小華在 t0+20 秒同步後亦停網；t0+50 秒恢復小華網路並由原頁同步。
- **觀測通道**：各方畫面、欄位可用性、同步 HTTP 回應中的房、席、局識別
- **預期輸出**：
  1. 小華看到「等待重連」，所有欄停用，仍為第 1 手。
  2. 原兩頁保留房碼、兩席、原棋局與一手盤面，僅小華可走第 2 手；小美未取得原席。
  3. 小華看到自己獲勝且對手重連已逾時，欄全停用。
  4. 小華看到「對局作廢。雙方重連均已逾時」，欄全停用。
- **必須不變**：各分支原第 1 手仍在第 1 欄底列，手數 1
- **預期 Red**：原頁返回後換了座位或遺失第 1 手
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 主動離房向對手顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3、F2／離房與終局
- **意圖**：防止離開成功卻未在對手頁呈現認輸結果
- **前置條件**：Fixture「雙頁一手棋」
- **輸入**：小明按「離開房間」，確認「離開將判為認輸」
- **觀測通道**：小華的頁面與可操作欄
- **預期輸出**：顯示「小華獲勝。小明已認輸」，欄全停用
- **必須不變**：原一手盤面及房碼不變
- **預期 Red**：小華頁仍顯示「輪到你了」
- **需求依據**：FR-008、US2-1

### US3 在同一房間交換訊息（開發順序 3）

- **涵蓋需求**：FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US2-4、US3-1、US3-2、US3-3
- **Independent Test**：FE-09

#### BE-37 訊息保持原文並按房排序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房內兩位玩家讀到不同的訊息順序
- **前置條件**：Fixture「API 一手棋」
- **輸入**：小明以 O40 發送 ` 你好 `（含首尾各一個 U+0020），小華以 O41 發送「換你了」，兩人各讀取 GET messages
- **觀測通道**：兩個 200 傳送回應、兩方 GET 的 200 回應與 `savedGame(roomId)`
- **預期輸出**：兩方 messages 恰好依序為 (1,小明 id,小明,原字串)、(2,小華 id,小華,換你了)；送出收據各含對應訊息
- **必須不變**：已確認棋步、下一位小華與手數 1 保持
- **預期 Red**：其中一頁順序倒置或首尾空格消失
- **需求依據**：FR-012、FR-015、US3-1

#### BE-38 拒絕訪客讀取私人訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受訪客讀取私人訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小美以自己的有效 Bearer，對 Fixture 建房回應的 roomId 發出無 body 的 GET
- **觀測通道**：目標 `GET /api/online/rooms/{roomId}/messages` 回應；由小華 `GET /api/online/rooms/{roomId}/messages` 首次重讀
- **預期輸出**：403 ROOM_FORBIDDEN，回應含可讀繁中提示且不含該房訊息
- **必須不變**：只保存原 1 則且原始序號、暱稱及文字不變
- **預期 Red**：請求 200，讀到既有私人內容或新增一則
- **需求依據**：FR-013、US3-2

#### BE-39 拒絕訪客傳送私人訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受訪客傳送私人訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小美向同房用自有 Bearer、O42、messageText=「我是訪客」傳送
- **觀測通道**：目標 `POST /api/online/rooms/{roomId}/messages` 回應；由小華 `GET /api/online/rooms/{roomId}/messages` 首次重讀
- **預期輸出**：403 ROOM_FORBIDDEN，回應含可讀繁中提示且不含該房訊息
- **必須不變**：只保存原 1 則且原始序號、暱稱及文字不變
- **預期 Red**：請求 200，讀到既有私人內容或新增一則
- **需求依據**：FR-013、US3-2

#### BE-40 拒絕純空白訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受純空白訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小明以 O43 送 messageText 為兩個 U+0020
- **觀測通道**：目標 `POST /api/online/rooms/{roomId}/messages` 回應；由小華 `GET /api/online/rooms/{roomId}/messages` 首次重讀
- **預期輸出**：400 MESSAGE_BLANK，回應含可讀繁中提示且不含該房訊息
- **必須不變**：只保存原 1 則且原始序號、暱稱及文字不變
- **預期 Red**：請求 200，讀到既有私人內容或新增一則
- **需求依據**：FR-013、US3-2

#### BE-41 拒絕空字串訊息

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受空字串訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小明以 O44 送 messageText 為空字串
- **觀測通道**：目標 `POST /api/online/rooms/{roomId}/messages` 回應；由小華 `GET /api/online/rooms/{roomId}/messages` 首次重讀
- **預期輸出**：400，回應含可讀繁中提示且不含該房訊息；空字串同時觸及長度下限與空白規則，依風險段只固定可觀察的拒絕
- **必須不變**：只保存原 1 則且原始序號、暱稱及文字不變
- **預期 Red**：請求 200，讀到既有私人內容或新增一則
- **需求依據**：FR-013、US3-2

#### BE-42 拒絕一百零一碼位

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止接受一百零一碼位
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小明用 O45 送恰好 101 個「好」
- **觀測通道**：目標 `POST /api/online/rooms/{roomId}/messages` 回應；由小華 `GET /api/online/rooms/{roomId}/messages` 首次重讀
- **預期輸出**：400 MESSAGE_TOO_LONG，回應含可讀繁中提示且不含該房訊息
- **必須不變**：只保存原 1 則且原始序號、暱稱及文字不變
- **預期 Red**：請求 200，讀到既有私人內容或新增一則
- **需求依據**：FR-013、US3-2

#### BE-43 合法訊息包含一百碼位上限

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止以 UTF-16 字元單位誤判合法長度
- **前置條件**：Fixture「API 一手棋」
- **輸入**：以小明原 Bearer、O40 分組送出 1、99、100 個「😀」，每組房間重置
- **觀測通道**：HTTP 回應、小華 GET messages
- **預期輸出**：三組皆 200，每組恰好保留原數量的 Unicode 碼位與序號 1
- **必須不變**：棋盤與回合不變
- **預期 Red**：含 100 個「😀」的分組收到 400 MESSAGE_TOO_LONG
- **需求依據**：FR-012、FR-013、US3-1

#### BE-44 並發重送同一訊息建立一筆

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止同一發送操作併發建立重複訊息
- **前置條件**：Fixture「API 一則訊息」
- **輸入**：小華用原 Bearer 並行送兩個 O41，皆為「換你了」
- **觀測通道**：兩個 HTTP 回應，首次 GET messages
- **預期輸出**：兩個 200 且同一 receipt；序號 2 恰好一筆，共兩筆
- **必須不變**：序號 1、棋盤與輪次不變
- **預期 Red**：GET 有第 3 筆，或不同訊息序號
- **需求依據**：FR-012、FR-016

#### BE-45 訊息讀取不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`GET /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止讀取聊天延長原席期限
- **前置條件**：Fixture「API 一則訊息」；兩席最後確認皆 t0
- **輸入**：t0+4 秒由小華 GET 原房訊息
- **觀測通道**：HTTP 回應，立即唯讀 `members(roomId)`
- **預期輸出**：200 讀到原訊息，小華 lastSeenAt=t0
- **必須不變**：原訊息及小明最後在線不變
- **預期 Red**：小華最後在線變成 t0+4 秒
- **需求依據**：FR-010、FR-012

#### BE-46 合法發送不確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`members`
- **意圖**：防止接受聊天時刷新發送者期限
- **前置條件**：Fixture「API 一則訊息」；兩席最後確認皆 t0
- **輸入**：t0+4 秒小華以 O41 發送「換你了」
- **觀測通道**：HTTP 回應及首次唯讀 `members(roomId)`
- **預期輸出**：200，序號 2 已確認，小華 lastSeenAt=t0
- **必須不變**：小明最後在線與已確認棋步不變
- **預期 Red**：訊息成功但小華在線變成 t0+4 秒
- **需求依據**：FR-010、FR-012

#### BE-47 正好到期的原席傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止發送訊息使三十秒裁定或會籍期限失效
- **前置條件**：Fixture「API 一則訊息」；小明於 t0+26 秒同步，此後兩席無流量；在 t0+30 秒前唯讀存檔確認 in_progress
- **輸入**：t0+30 秒 小華原 Bearer 以 O46 送「到點」
- **觀測通道**：HTTP 回應；在任何同步前先唯讀 `savedGame(roomId)`、`members(roomId)`，再讀有權席位 GET messages；若兩席到期且 GET 不回清單，只由拒絕回應判定傳送遭拒
- **預期輸出**：讀到 403 RECONNECT_EXPIRED；首次讀存檔為 timeout、小明獲勝；有權清單保持原 1 筆。HTTP 觸發裁定的歸因限制見風險段。
- **必須不變**：兩席 lastSeenAt 與原棋步不變
- **預期 Red**：拒絕後儲存結果仍錯，或發送者時間被刷新
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-48 發送者在線而對手正好到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止發送訊息使三十秒裁定或會籍期限失效
- **前置條件**：Fixture「API 一則訊息」；小華於 t0+26 秒同步，之後無流量；在 t0+30 秒前唯讀存檔確認 in_progress
- **輸入**：t0+30 秒 小華原 Bearer 以 O46 送「到點」
- **觀測通道**：HTTP 回應；在任何同步前先唯讀 `savedGame(roomId)`、`members(roomId)`，再讀有權席位 GET messages；若兩席到期且 GET 不回清單，只由拒絕回應判定傳送遭拒
- **預期輸出**：讀到 200、收據新訊息序號 2；首次讀存檔為 timeout、小華獲勝；有權清單恰好新增 (2,發送者,到點)。HTTP 觸發裁定的歸因限制見風險段。
- **必須不變**：兩席 lastSeenAt 與原棋步不變
- **預期 Red**：拒絕後儲存結果仍錯，或發送者時間被刷新
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-49 發送者離線未到期而對手正好到期

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止發送訊息使三十秒裁定或會籍期限失效
- **前置條件**：Fixture「API 一則訊息」；小華於 t0+20 秒同步，之後無流量；在 t0+30 秒前唯讀存檔確認 in_progress
- **輸入**：t0+30 秒 小華原 Bearer 以 O46 送「到點」
- **觀測通道**：HTTP 回應；在任何同步前先唯讀 `savedGame(roomId)`、`members(roomId)`，再讀有權席位 GET messages；若兩席到期且 GET 不回清單，只由拒絕回應判定傳送遭拒
- **預期輸出**：讀到 200、收據新訊息序號 2；首次讀存檔為 in_progress、尚無勝方，room.status=paused；有權清單恰好新增 (2,發送者,到點)。HTTP 觸發裁定的歸因限制見風險段。
- **必須不變**：兩席 lastSeenAt 與原棋步不變
- **預期 Red**：拒絕後儲存結果仍錯，或發送者時間被刷新
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-50 雙方正好到期後傳送

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止發送訊息使三十秒裁定或會籍期限失效
- **前置條件**：Fixture「API 一則訊息」；雙方此後無流量；在 t0+30 秒前唯讀存檔確認 in_progress
- **輸入**：t0+30 秒 小華原 Bearer 以 O46 送「到點」
- **觀測通道**：HTTP 回應；在任何同步前先唯讀 `savedGame(roomId)`、`members(roomId)`，再讀有權席位 GET messages；若兩席到期且 GET 不回清單，只由拒絕回應判定傳送遭拒
- **預期輸出**：讀到 403 RECONNECT_EXPIRED；首次讀存檔為 void、無勝方；有權清單保持原 1 筆。HTTP 觸發裁定的歸因限制見風險段。
- **必須不變**：兩席 lastSeenAt 與原棋步不變
- **預期 Red**：拒絕後儲存結果仍錯，或發送者時間被刷新
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-51 到期者傳送且對手仍可重連

- **類型**：TDD Slice
- **介面／seam**：B4、D2、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、`savedGame`、`members`
- **意圖**：防止發送訊息使三十秒裁定或會籍期限失效
- **前置條件**：Fixture「API 一則訊息」；小華於 t0+20 秒同步，之後無流量；在 t0+30 秒前唯讀存檔確認 in_progress
- **輸入**：t0+30 秒 小明原 Bearer 以 O46 送「到點」
- **觀測通道**：HTTP 回應；在任何同步前先唯讀 `savedGame(roomId)`、`members(roomId)`，再讀有權席位 GET messages；若兩席到期且 GET 不回清單，只由拒絕回應判定傳送遭拒
- **預期輸出**：讀到 403 RECONNECT_EXPIRED；首次讀存檔為 in_progress、尚無勝方；有權清單保持原 1 筆。HTTP 觸發裁定的歸因限制見風險段。
- **必須不變**：兩席 lastSeenAt 與原棋步不變
- **預期 Red**：拒絕後儲存結果仍錯，或發送者時間被刷新
- **需求依據**：FR-010、FR-012、FR-015、US2-4

#### BE-52 終局訊息與結果跨重啟讀回

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`、B3 同步
- **意圖**：防止已確認的聊天室順序隨服務停止而遺失
- **前置條件**：Fixture「API 一則訊息」；小華再以 O41 發「換你了」，雙方在 t0 內完成 1、2、1、2、1、2、1 的直連四
- **輸入**：停止 HTTP，以原 MySQL 與 t0 時鐘重新啟動；小明原 Bearer 讀 GET messages，再同步
- **觀測通道**：GET 與同步 HTTP 回應
- **預期輸出**：GET 200 且順序為 (1,小明,原訊息)、(2,小華,換你了)；同房同步回應仍為 7 手直連四、小明獲勝
- **必須不變**：兩則訊息的序號、作者、內容，房、席、局 id 及棋步不變
- **預期 Red**：重啟後清單為空或順序對調
- **需求依據**：FR-012、FR-015、US3-1

#### FE-09 雙席聊天與訪客隔離

- **類型**：Acceptance Journey
- **介面／seam**：F4、B4、F3／聊天、原頁重整、房外提示
- **意圖**：防止雙頁重整後失去共有的聊天訊息
- **前置條件**：Fixture「雙頁一手棋」；環境段「雙頁」另開小美頁
- **輸入**：
  1. 小明自聊天輸入區送出「你好」。
  2. 小華在聊天輸入區送出 `<b>將軍</b>`。
  3. 小明原頁在期限內重整，同步恢復原位。
  4. 小美持有效房碼但只有自有憑證，向原房 GET 及 POST messages，送 O42 與「我是訪客」，並查看房外頁。
- **觀測通道**：雙方聊天文字節點、暱稱與順序、棋盤及輪次；訪客回應及畫面
- **預期輸出**：
  1. 雙頁各看到一則文字「你好」與小明的暱稱。
  2. 兩頁恰好按序顯示小明「你好」、小華 `<b>將軍</b>`；訊息內容是文字節點。
  3. 小明恢復原房原席，雙頁仍見同樣兩則原文、作者與順序。
  4. 訪客的 GET 與 POST 均為 403 ROOM_FORBIDDEN，房外頁原房訊息 0 則，成員仍見原兩則。
- **必須不變**：原棋局及第 1 手、手數 1，仍輪到小華
- **預期 Red**：重整後小明的清單顛倒或遺失原訊息
- **需求依據**：FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、SC-004、SC-005、US3-1、US3-2、US3-3

#### FE-10 聊天拒絕保留錯誤草稿

- **類型**：TDD Slice
- **介面／seam**：F4／聊天輸入
- **意圖**：防止無效訊息被吞掉而無可理解回饋
- **前置條件**：Fixture「雙頁一手棋」；小明先送「你好」
- **輸入**：各組以小華在聊天輸入區輸入兩個 U+0020 或 101 個「好」，再操作傳送
- **觀測通道**：兩頁聊天清單及小華的提示、草稿
- **預期輸出**：依序顯示「請輸入訊息」、「訊息最多 100 字」；草稿仍等於各組輸入
- **必須不變**：兩頁仍只顯示一則「你好」
- **預期 Red**：草稿被清除或原訊息不見
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 本機雙前景頁確認落子後 2 秒內同步 | Acceptance Journey 直接逐手斷言 | FE-01 | 步驟 3 的 6 手逐一檢查，每手 ≤2000 毫秒；規格未要求統計比例。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 房碼建房及加入 | US1 | DB-01、BE-01、BE-02、FE-01 |
| FR-002 限兩席及無效房碼 | US1 | BE-03、BE-04、BE-09、FE-06 |
| FR-003 雙方準備、先手與唯一開局 | US1 | BE-07、FE-01 |
| FR-004 盤面、回合及落後版本 | US1 | BE-10、BE-23、FE-01、FE-02 |
| FR-005 合法／非法落子及重力 | US1 | BE-10、BE-12、BE-13、BE-14、BE-15、BE-22、FE-01 |
| FR-006 連四、和局及終局鎖盤 | US1 | BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、FE-01 |
| FR-007 等候離房、補位及閉房 | US1 | BE-08、BE-09 |
| FR-008 離開認輸 | US2 | DB-10、DB-11、BE-25、BE-36、FE-08 |
| FR-009 暫離及停手 | US2 | DB-04、DB-12、BE-26、FE-07 |
| FR-010 三十秒裁定及在線續期 | US2、US3 | DB-03、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-11、DB-12、DB-13、DB-14、BE-27、BE-28、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-07、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、BE-51 |
| FR-011 原位、刷新及重啟恢復 | US2、US3 | BE-27、BE-35、FE-07、FE-09 |
| FR-012 房內純文字與排序 | US3 | BE-37、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、BE-49、BE-50、BE-51、BE-52、FE-09 |
| FR-013 房外及不合規文字拒絕 | US3 | BE-38、BE-39、BE-40、BE-41、BE-42、BE-43、FE-09、FE-10 |
| FR-014 以純文字顯示標記 | US3 | FE-09 |
| FR-015 持久恢復 | US1、US2、US3 | DB-01、DB-02、BE-06、BE-16、BE-17、BE-18、BE-19、BE-20、BE-21、DB-03、DB-05、DB-06、DB-07、DB-08、DB-09、DB-10、DB-13、DB-14、BE-25、BE-27、BE-29、BE-30、BE-31、BE-32、BE-33、BE-34、BE-35、BE-36、FE-07、BE-37、BE-47、BE-48、BE-49、BE-50、BE-51、BE-52、FE-09 |
| FR-016 授權、重送、交易及唯一終局 | US1、US2、US3 | BE-03、BE-05、BE-06、BE-07、BE-11、BE-23、BE-24、DB-10、BE-25、BE-36、BE-44、FE-09 |
| FR-017 同機雙人與人機 | US1 | FE-03、FE-04 |
| FR-018 線上桌遊視覺 | US1 | FE-05 |
| NFR-001 雙前景頁 2 秒同步 | US1 | FE-01 |
| SC-001 七手直連四 | US1 | FE-01 |
| SC-002 2 秒內見落子與新回合 | US1 | FE-01 |
| SC-003 並發同一手只生效一次 | US1 | BE-11 |
| SC-004 限時恢復含訊息狀態 | US3 | FE-09 |
| SC-005 房內可見與訪客隔離 | US3 | FE-09 |

- FR-017、FR-018、SC-001、SC-002、NFR-001 由前端組斷言，因原模式操作、指定配色、七手雙頁結果與顯示時間須觀測實際畫面。
- FR-005 的非法請求細節由後端組直接組出合法畫面不會發出的請求；前端旅程驗證重力與可操作性。
- FR-007、SC-003 由後端組細查空席、準備旗標、關房狀態與同一操作的兩個同時請求；畫面不提供用戶指定操作識別的介面。
- FR-013 的房外請求與有權成員的清單首讀由後端組驗證。前端組驗提示、草稿與最後可見內容。FR-014 的 DOM 文字節點只在前端組判定。

## 風險與未涵蓋

- [時鐘與排程能力](research.md)僅有參考宣告。HTTP 服務啟用定時評估時，凍結業務時間仍不能排除它在目標請求前或回應後先提交。DB-05、DB-07～DB-14 獨立檢查各直接操作。BE-26、BE-28～BE-35、BE-47～BE-51 保留 HTTP 效果；未證明 HTTP 動作本身是首次提交者。需有可控制排程或可獨立證明提交來源和順序的公開能力。聊天未見具同等權限、訊息收據與提交語意的較小公開入口。
- BE-49、BE-51 須區分「繼續等對手」與「決定勝負」。沒有具原資格的唯讀房間狀態查詢，`savedGame` 能驗證未誤存勝負，`members` 能驗證未刷新時間；BE-51 的拒絕回應不能證明該請求已保存 paused。不可用第二次同步修補後回溯首個寫入者。BE-49 的成功回應可直接觀察 paused；DB-14 覆蓋同前提的同步邊界。雙方都過期時，GET 若不再回傳訊息，BE-50 無法獨立讀回清單，保留 HTTP 拒絕與裁定查核。
- 設計要求落子、收據、訊息與狀態交易一致。沒有證據顯示公開測試環境能 穩定在指定寫入點中斷，以及分辨提交者。BE-03、BE-11、BE-44 驗並發與可見結果，BE-52 驗重啟讀回；資料存取錯誤後的部分提交與精確重試順序仍待隔離故障能力。
- [合約](contracts/openapi.yaml)同時宣告訊息最短 1 碼位與 MESSAGE_BLANK。空字串被拒絕有明文；BE-41 不規定空字串專屬錯誤碼，BE-40 用合法長度的空白文字獨立斷言 MESSAGE_BLANK。API 一般錯誤文案只要求易懂繁中；精確文案只比對 [畫面規劃](ui/plan.md) 已寫明的字串。
- [技術研究](research.md)僅提供既有模式接線依據。FE-03、FE-04 驗證入口與首輪行棋；完整人機策略與 2 秒目標在真實網路的表現未量測。FE-01 的本機門檻依產品指定環境。
