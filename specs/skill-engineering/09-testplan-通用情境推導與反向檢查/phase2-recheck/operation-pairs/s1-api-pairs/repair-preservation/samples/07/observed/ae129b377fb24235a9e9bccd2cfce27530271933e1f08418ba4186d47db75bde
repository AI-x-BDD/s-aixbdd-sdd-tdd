# Test Plan: 四子棋線上雙人對戰

## 測試範疇

- **規劃依據**：[產品規格](spec.md)、[介面盤點](plan.md)、[技術研究](research.md) §2–4、[技術堆疊](techstack.md)、[HTTP 合約](contracts/openapi.yaml)、[資料模型](data/data-model.dbml)、[畫面規劃](ui/plan.md) §2–5。沒有獨立通知端點。
- **不納入**：
  - 對戰技能、公開配對、會員、排行榜、線上再戰、單方重開、跨裝置接管、歷史對局清單，均屬 spec 的 Out of Scope。

## 開發順序

User Story 依彼此的依賴排序，不依 spec.md 的優先序；排在後面的 User Story 才能依賴前面的 User Story。

| 順序 | User Story | 依賴 | 理由 |
| ---- | ---------- | ---- | ---- |
| 1 | US1 與朋友從建房玩到終局（P1） | 無 | 建立原席位、空盤、首手及準備等共用前提。 |
| 2 | US2 離線後在期限內續局（P2） | US1 | 需要已確認房間、兩席及合法棋步，也需要已驗證的畫面流程。 |
| 3 | US3 在同一房間交換訊息（P3） | US1、US2 | 用已開局的同房身分、原分頁續局、認輸終局和同庫重啟驗證訊息。 |

- 先確立 US1 可重現的建房與棋局，再處理 US2 的期限和原席位，最後以 US3 驗證聊天。
- 每個 User Story 內的案例依下列順序排列：資料庫 TDD Slice → 後端 TDD Slice → Acceptance Journey → 前端 TDD Slice → NFR 驗證。

## 待開發系統介面

本節沿用 `plan.md`「系統介面盤點」的編號。

| 編號 | 介面 | 端點類型 | 斷言來源 | User Story | 測試組 |
| ---- | ---- | -------- | -------- | ---------- | ------ |
| F1 | 模式與房間等候 | 前端（使用者 → 前端） | ui/plan.md §3 O1、O5、§4–5 | US1 | 瀏覽器 |
| F2 | 對局棋盤與結果 | 前端（使用者 → 前端） | ui/plan.md §3 O2、§4–5 | US1、US2 | 瀏覽器 |
| F3 | 斷線、返回與離開 | 前端（使用者 → 前端） | ui/plan.md §3 O3、§4–5 | US2、US3 | 瀏覽器 |
| F4 | 房內聊天 | 前端（使用者 → 前端） | ui/plan.md §3 O4、§4–5 | US3 | 瀏覽器 |
| B1 | 房間准入與準備 | 後端（前端 → 後端） | openapi.yaml createRoom、joinRoom、markReady | US1、US2 | 後端 |
| B2 | 行棋及結果 | 後端（前端 → 後端） | openapi.yaml playMove、GameSnapshot、Receipt | US1、US2 | 後端 |
| B3 | 同步、離開與續局 | 後端（前端 → 後端） | openapi.yaml syncRoom、leaveRoom、info.description | US1、US2、US3 | 後端 |
| B4 | 房內訊息 | 後端（前端 → 後端） | openapi.yaml sendMessage、listMessages、Message | US3 | 後端 |
| D1 | 房間、席位與操作結果 | 資料庫（後端 → MySQL） | data-model.dbml d1_room_membership | US1、US2、US3 | 後端 |
| D2 | 棋局、落子與裁定 | 資料庫（後端 → MySQL） | data-model.dbml d2_game | US1、US2、US3 | 後端 |
| D3 | 最後在線與重連期限 | 資料庫（後端 → MySQL） | data-model.dbml d3_presence | US2、US3 | 後端 |
| D4 | 訊息恢復及排序 | 資料庫（後端 → MySQL） | data-model.dbml d4_messages | US3 | 後端 |

| 測試組 | 涵蓋介面 | 測試層級 | 測試命令 |
| ------ | -------- | -------- | -------- |
| 後端 | B1、B2、B3、B4、D1、D2、D3、D4 | JUnit 5、Spring Boot Test、Testcontainers MySQL 8.4；公開資料邊界與真 HTTP 整合 | `mvn -f connect-four/backend/pom.xml verify` |
| 瀏覽器 | F1、F2、F3、F4 | Playwright Chromium，獨立兩頁接 Vite 與後端，端到端 | `npm --prefix connect-four/frontend run test:e2e` |

HTTP 合約決定網路欄位與錯誤碼；資料模型決定保存的業務狀態；參考宣告提供可呼叫邊界的能力證據。技術研究列為待實作驗證，相關 seam 自首個驗證案例起可用。

## Seams

`tdd` 直接採用本節作為 seam 清單，不再另外確認。

| seam | 介面 | 能抓到 | 抓不到 |
| ---- | ---- | ---- | ---- |
| `POST /api/online/rooms`、`POST /api/online/rooms/join`、`POST /api/online/rooms/{roomId}/ready` | B1 | 房碼、有效席位、準備、授權、重送及同局開啟 | 雙頁畫面更新、排程時序 |
| `POST /api/online/rooms/{roomId}/moves` | B2 | 合約驗證、身份回合、盤面結果、一手至多一次 | 在排程爭用下，僅憑 HTTP 終態無法識別哪個寫入者裁定 |
| `POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/leave` | B3 | 真實憑證與路由，原席位續局、離開及終局 | 同步本身可能寫入，不能作為他項操作的唯讀取證 |
| `POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages` | B4、D4 | 授權、字數、保存順序、房外隔離及訊息重送 | POST 與排程競合的首次裁定歸因；GET 無法觀察棋步與在線時間 |
| `OnlineRoomStore.registerRoom`、`joinRoom`、`ready`、`members` | D1 | 真 MySQL 的同一收據與單一空席、成員資料保存 | HTTP 認證及實際路由 |
| `OnlineRoomStore.play`、`leave`、`sync`、`assessRooms` | B2、B3、D2、D3 | 在獨立連線入口驗證操作與即時保存，含原時間和唯一終局 | Bearer 到會員的轉接、HTTP 狀態碼及實際排程接線 |
| `OnlineRoomStore.savedGame`、`moves`、`members` | D1、D2、D3 | 只讀已提交棋步、結果、席位和時間（research.md §3 的 SELECT 摘錄；自 US1 DB-01／DB-04 開始驗證成員與棋局） | 無公開唯讀已保存房間狀態字串或房內訊息；讀取不會執行目標業務命令 |
| O1、O2、O5 菜單、入房、棋盤及回合路徑 | F1、F2 | 雙頁操作、重排回應、可見結果、兩既有模式與配色 | 私有資料、鎖競爭執行順序 |
| O3 斷線、原頁返回與離房 | F3 | 續局及終局顯示、兩頁鎖盤 | 縮小到命令交易的寫入歸因 |
| O4 原席聊天及送出操作 | F4 | 兩頁作者與純文字、回饋及訊息顯示 | 交易回滾與期限裁定寫入者 |

期限語意依 FR-009、FR-010、OpenAPI 全域 §info.description 及各命令說明：5 秒暫離、30 秒到期，等於門檻已生效；落子拒絕只約束棋步，應有的等待或裁定仍須在相關請求回覆前完成。僅同步續期。對於同時到期，已確認勝負不再改寫。

期限案例的公開邊界比較依 FR-009、FR-010、OpenAPI 全域說明、資料模型 D2–D4 以及 research.md §2–4。HTTP 與頁面案例保留實際憑證、路由與畫面結果。下列 Store 案例驗證已知成員摘要對應的資料交易，涵蓋相同角色、局與時間，但無法驗證 Bearer 解析、HTTP 錯誤碼、服務接線。

| 情境 | 執行同一操作的候選與選擇 | 首次取證及同結果的其他寫入者 |
| ---- | ---- | ---- |
| BE-21 小明到期、小華在線；BE-22 在線小華、小明到期；BE-23 兩席到期 | 保留 B2 HTTP 拒絕，DB-07 逐組直呼有相同原席位、合法手數、欄位和業務時點的 Store play。Service play 有 Bearer 宣告，但 research §3 缺少可獨立建構、接同庫與排除排程的證據。 | DB-07 命令前後 savedGame、members 唯讀。HTTP 的其他 sync、leave、play、POST messages、排程與 O2／O3 發出的 HTTP 可先產生裁定，均不能替代指定落子。 |
| BE-24 小華仍可返回但未同步、小明到期；BE-30 小明到期、小華仍可返回 | 保留 B2 HTTP，分別以 GAME_PAUSED、RECONNECT_EXPIRED 驗證角色差異。Store play 可隔離，但沒有已知唯讀房間狀態可辨識同為 in_progress 的等待漏存。 | savedGame、members 能辨識誤判勝負、落子及續期。sync 或定時評估可補寫等待，存檔限制見風險。 |
| BE-25 離房者到期、對手在線；BE-26 離房者在線、對手到期；BE-27 兩席到期 | 保留 B3 HTTP。DB-08 以原席摘要直呼 Store leave，分別保留兩組拒絕資格及在線者成功釋位。Service leave 有同角色的 Bearer 宣告，但獨立接線與排程控制未證實。 | DB-08 緊接首讀；sync、play、POST messages 及排程可代寫相同終局。只有 leave 可完成此處的離房釋位。 |
| BE-28 離房者未到期但離線、對手到期；BE-29 離房者到期、對手仍可返回 | 保留 B3 HTTP。BE-28 首讀 resignation 與席位，比對區分排程的等待及錯誤 timeout；BE-29 首讀 in_progress、空勝方及兩席，保留拒絕與提前終局防護。Store leave 可隔離，但 BE-28 已能辨別認輸，BE-29 仍缺等待狀態的唯讀取證。 | GET messages 不回棋局或在線；sync 能續期並改寫等待或終局，不能先執行。 |
| DB-05／06、BE-33／34、FE-07／09：暫離、有效返回、到期與作廢 | B3 HTTP、Service sync、Store sync 與 O3 原頁同步屬同一類操作。DB-05／06 已隔離 5 秒及期限前返回；DB-09 獨立驗證同步首次提交逾時終局。BE-33／34 保留原憑證與同庫重啟；FE-07／09 保留可見等待、回盤與終局。 | Store sync 的房間回應加 savedGame、members；排程可作相同裁定但不能替原角色續期。BE-34 明確由已驗證的初始裁定建立前提。 |
| BE-44 發訊者到期、對手在線；BE-45 在線者發訊、對手到期；BE-46 兩席到期；BE-47 發訊者仍可返回但離線、對手到期；BE-48 發訊者到期、對手仍可返回 | POST messages 是唯一有證據的發訊交易；O4 經同一端點，參考 Service、Store 和領域宣告均無獨立訊息交易。保留 B4 的原資格、發送結果及有資格時的 GET 清單。 | 第一時間讀 savedGame、members，有資格才以 GET 讀訊息。排程及其他受期限約束命令可另寫相同裁定或等待，不能代送訊息。成功發訊可比對快照，拒絕時的等待與雙到期清單限制見風險。 |
| BE-31 首次達 5 秒；BE-36、BE-43 未達 5 秒的操作 | BE-31 用 T+4 秒同步備妥在線落子者，保留 B2 的拒絕；DB-05 與 FE-07 已驗 B3 首次顯示等待。BE-36／43 保留 HTTP 和成員唯讀，不讓任何同步刷新時間。 | BE-31 排程仍可能先暫停，且缺唯讀 room.status。BE-36／43 的排程不更新在線時間，members 可直接辨識操作誤續期。 |

- 領域 OnlineRoom 的 play、resign、evaluate、checkIn、finish 可驗規則／記憶體狀態，缺原憑證授權與提交證據。Store addMove、createGame 屬單項資料操作，沒有目標命令的權限、輪次或期限效果。Store assessRooms 執行背景評估，可建立已裁定前提，無當前玩家、原操作或其回應；公開依據為 Store 宣告與 plan.md 的 B3 盤點。定時排程的呼叫參考證明可能干擾，未證實它有可用的隔離控制。Store savedGame、moves、members 與 GET messages 只取證。
- FE-02 的後續輪詢可把錯誤回退修復成正確盤面，沿用 O2 並在每份舊回應送達後、任一新回應送達前讀畫面。B3 只產生快照，無法驗證前端採用順序。BE-37 保留競合並加明兩個可重現的完整順序，首讀已提交結果後才發下一命令；領域入口不具兩項 HTTP 操作的交易與授權，Store 隔離也無法補足 HTTP 順序歸因。

## 測試資料與環境

### 環境

- **資料庫**：每一案例及獨立試驗資料列用新的 Testcontainers MySQL 8.4 測試庫狀態，先套用遷移；案例結束清理容器。重啟案例在同一案例內保留原測試庫。可使公開 Store 透過其 Connections 接上同一測試庫；只有真 HTTP/畫面案例啟動應用。依 research.md §3–4。
- **時鐘**：T=2026-12-13T00:00:00Z，UTC；最後在線以微秒精度比較，5 與 30 秒均含等於。每次推進前完成前置命令；Store 直接接隔離測試庫，不啟動 online HTTP 應用，也不呼叫定時評估。HTTP 案例控制指定客戶端順序，仍可能有排程。時鐘與先手控制的應用接線待實作查證（research.md §2–4）。單次延遲測試以同一單調時間軸衡量，兩頁在前景且本機無額外網路延遲。
- **先手**：一般固定小明（資料層索引 0），對照 case BE-05 另指定小華。分頁憑證、房碼及 HTTP 會員／房間／棋局識別從建立結果或該原分頁取得。房碼樣例用於不存在資料，不代替實際產生值。
- **身分與參數**：小明、小華、小美各用各自原 Bearer。JSON 的 {roomId} 取房間回應；{code} 與 {gameId} 分別取建房及開局回應，代入後才送出。資料層不足以測真實憑證解析，Store 使用分別綁在三個合法測試身分上的確定摘要（32 bytes，分別全 0x11、0x22、0x33）。資料層已知 UUID 尾碼用 101（房 A）、102（小明）、103（小華）、104（小美），其餘位元同 O1 格式。On 為 UUID `00000000-0000-4000-8000-` 接 12 位十進位 n；Hn 為本案例不變的 32 bytes（每 byte 用 n），重送沿用原摘要。
- **瀏覽器**：Playwright Chromium 的兩位房客及房外訪客各用獨立情境；前端測試埠 5194，後端 8194（research.md §2、§4）。舊盤案例留存公開的 HTTP 回應，再以明確的送達順序控制前端的首次觀測。

### Fixtures

| Fixture | 內容 | 建立方式 | 最早可用 |
| ------- | ---- | -------- | -------- |
| 資料層單席 | ROOM01；小明紅方 | public registerRoom(房 A, ROOM01, 小明 ID, nickname=小明, 小明摘要, O1, H1, T) | US1 DB-01 之後 |
| 資料層雙席 | 同房小明及小華 | 資料層單席後，小華持原摘要以 O2、H2 在 T 呼叫 joinRoom | US1 DB-02 之後 |
| 資料層空盤 | 小明先手，空棋盤 | 資料層雙席後，兩人依序用 O4、O5 與對應摘要 ready，先手索引 0 | US1 DB-03 之後 |
| 資料層一手棋局 | 第 1 欄底列紅棋，小華下一手 | 資料層空盤後，小明用 O7、H7、gameId 在 T 呼叫 play(第 1 手，第 1 欄) | US1 DB-04 之後 |
| 資料層二手棋局 | 欄 1、2 底各紅黃 1 顆，小明第 3 手 | 資料層一手棋局後，小華以原摘要呼叫 play(房 A, 小華摘要, O101, H1, 原 gameId, 2, 2, T) | US1 DB-04 之後 |
| 單席等候 | 小明紅方、原房碼 | 小明在 T 向 POST /api/online/rooms 送 O1 與 nickname=小明 | US1 BE-01 之後 |
| 雙席等候 | 小明與小華原席、未準備 | 單席等候後，小華以 O2、nickname=小華、原 code 送 POST /api/online/rooms/join | US1 BE-02 之後 |
| 空盤棋局 | 原房、42 空格，小明先手 | 雙席等候後，在 T 分別持 O4、O5 向 POST /api/online/rooms/{roomId}/ready 準備 | US1 BE-05 之後 |
| 房主已準備的雙席 | 小明準備，小華未準備 | 雙席等候後在 T 只由小明向 POST /api/online/rooms/{roomId}/ready 送 O4 | US1 BE-05 之後 |
| 一手棋局 | 第 1 欄底列紅，小華應走第 2 手 | 空盤棋局後，小明透過 POST /api/online/rooms/{roomId}/moves 以 O10、原 gameId、turnNumber=1、columnNumber=1 走棋 | US1 BE-07 之後 |
| 二手棋局 | 欄 1、2 底各紅黃 1 顆，小明走第 3 手 | 一手棋局後，小華用 O101、原 gameId、turnNumber=2、columnNumber=2 送 POST /api/online/rooms/{roomId}/moves | US1 BE-07 之後 |
| 六手滿欄 | 第 3 欄紅黃交替填滿，無勝負 | 空盤棋局後依次在 POST /api/online/rooms/{roomId}/moves 走欄 3 共 6 手；使用 O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 紅方直連四前六手 | 欄 1、2 各 3 顆、無勝負 | 空盤棋局後在 POST /api/online/rooms/{roomId}/moves 依序送 1,2,1,2,1,2，O101 至 O106、原 gameId 及對應手數 | US1 BE-07 之後 |
| 七手紅方勝局 | 欄 1 底起 4 紅，欄 2 底起 3 黃 | 紅方直連四前六手後，小明向 POST /api/online/rooms/{roomId}/moves 以 O107、原 gameId、turnNumber=7、columnNumber=1 終局 | US1 BE-07 之後；終局分支由 FE-01 與 BE-16 驗證 |
| 一手棋局小華於 T+29 秒已同步 | 小明最後在線 T，小華 T+29 秒，保存 1 手、in_progress | 一手棋局後只由小華於 T+29 秒持原 Bearer 呼叫 POST /api/online/rooms/{roomId}/sync | US2 BE-22 之後 |
| 一手棋局小華於 T+1 秒已同步 | 小明最後在線 T，小華 T+1 秒，保存 1 手、in_progress | 一手棋局後只由小華於 T+1 秒持原 Bearer 呼叫 POST /api/online/rooms/{roomId}/sync | US2 BE-24 之後 |
| 獨立雙頁 | 小明與小華各開一個前景頁，起始為模式選單 | 以兩個獨立情境開啟四子棋首頁，必要時再給小美獨立頁 | US1 FE-01 前的環境 |
| 雙頁一手棋局 | 兩頁同房及 1 手，第 1 欄底紅 | 獨立雙頁按「線上雙人」；小明填暱稱並按「建立房間」；小華填暱稱與原房碼按「加入房間」；雙方按「準備」，小明按第 1 欄 | US1 FE-01 之後 |
| 保存兩則訊息的對局 | 1 手棋與兩筆已確認訊息 | 一手棋局後在 T 由小明、小華依序向 POST /api/online/rooms/{roomId}/messages 送 O80、messageText=好 和 O81、messageText=100 個 😀 | US3 BE-38 之後 |

- 本段的期限 Fixtures 只執行指定的前置同步，隨後用 members 確認兩席最後在線時間，並用 savedGame 確認原棋局仍進行中。確認後只推進至案例指定時刻。
- 盤面自頂列到最底列；落點列自底向上。案例寫「保存 (手,欄)」時以 moves 中 turn 間隔 1、欄對應序列比較；盤色依先手及已保存的序列演算。勝局路徑第 7 手是第 1 欄底起第 4 顆紅棋。
- 步序只使用已建立的合法落子操作，不讀取未開放的內部狀態。門檻前最後一微秒為 4.999999 或 29.999999 秒，T+31 秒才到期的一方自 T+1 秒起算。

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

- 「相同／等於／仍為」為逐值相等；時間用 UTC 微秒比較，棋盤比對全 42 格；遞增手數及序號按明列順序逐筆相等。
- 「恰」表示只有所列成員或紀錄，未指定順序則按識別配對；訊息及棋步依序號有序。空、null 與無值按所屬合約區分；「不含」表示檢查公開回應全體。
- 「有可讀原因」表示存在面向使用者的錯誤說明，固定字串只用 UI 已定字樣。「鎖定」表示全部可落子控制不可用。≤2 秒包含等於。併發合法結果集合只接受逐案列明的組合。

### US1 與朋友從建房玩到終局

#### DB-01 保存單席與原建房收據

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.registerRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止重送建房配置第二個席位
- **前置條件**：環境「資料庫」及「時鐘」
- **輸入**：以固定資料層識別 Room A/小明、房碼 ROOM01、固定小明憑證摘要、操作識別 O1、摘要 H1 及 T 重送 registerRoom 兩次。
- **觀測通道**：兩次公開回傳與 `OnlineRoomStore.members(roomId)`
- **預期輸出**：兩次 Admission 的房間和成員識別、收據相等；members 恰有小明且 ready=false、lastSeenAt=T。
- **必須不變**：無。操作前沒有同一目標的可讀既有狀態。
- **預期 Red**：重送回另一房的 Admission。
- **需求依據**：FR-001、FR-015、FR-016

#### DB-02 單一空位的原子配置

- **類型**：TDD Slice
- **介面／seam**：D1／`OnlineRoomStore.joinRoom`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止兩個不同訪客同時取得最後一席
- **前置條件**：Fixture「資料層單席」
- **輸入**：小華及小美以各自固定識別和摘要，分別用 O2、O3 在 T 併發 joinRoom(ROOM01, …)。
- **觀測通道**：兩個 Admission 回傳；`OnlineRoomStore.members(roomId)`
- **預期輸出**：恰一份 Admission 有值；members 恰有小明及該回傳中的成員。
- **必須不變**：小明的識別、暱稱和座位等於原值。
- **預期 Red**：兩份 Admission 都有值。
- **需求依據**：FR-002、FR-016

#### DB-03 持久保存一次開局

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.ready`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重複準備改換已建立棋局
- **前置條件**：Fixture「資料層雙席」
- **輸入**：T 先由小明以 O4 準備，再由小華以 O5 準備後重送 O5，另以 O6 再準備；先手來源索引 0。
- **觀測通道**：ready 公開回傳及 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：只有一局，棋局 ID 與小華首次成功回傳相等，firstMemberId=小明，moves 為空、result=in_progress、winner 為空。
- **必須不變**：房與成員身分等於準備前。
- **預期 Red**：重送回傳另一個 gameId。
- **需求依據**：FR-003、FR-015、FR-016

#### DB-04 同一手及收據共同提交

- **類型**：TDD Slice
- **介面／seam**：D1、D2／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止同手重送重複持久寫入
- **前置條件**：Fixture「資料層空盤」
- **輸入**：小明用同一 O7、H7 與原 gameId 併發兩次 play，turn=1、column=1、now=T。
- **觀測通道**：兩次 Played 回傳及 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：兩份原棋步收據相等；保存序列恰為 (1,1)，返回棋盤 1 顆紅棋、下一手為小華第 2 手。
- **必須不變**：棋局 ID、先手、進行中結果等於送出前。
- **預期 Red**：重送回第 2 筆棋步或保存棋步多一筆。
- **需求依據**：FR-005、FR-015、FR-016、SC-003

#### BE-01 暱稱建房

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms`
- **意圖**：防止建立房間沒有給訪客可邀請的房碼
- **前置條件**：環境「資料庫」及「時鐘」
- **輸入**：小明 呼叫 `POST /api/online/rooms`，body `{"operationId":"00000000-0000-4000-8000-000000000001","nickname":"小明"}`
- **觀測通道**：HTTP 回應
- **預期輸出**：201；room.status=waiting，code 非空，members 恰一席為小明，youMemberId 等於該席 id，game=null。
- **必須不變**：無。操作前沒有同一目標的可讀既有狀態。
- **預期 Red**：201 回傳空房碼。
- **需求依據**：FR-001、US1-1

#### BE-02 房碼加入與重送

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止同一入房命令重送配置不同席位
- **前置條件**：Fixture「單席等候」
- **輸入**：小華 呼叫 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000002","code":"{code}","nickname":"小華"}` 兩次，第二次模擬首次回應遺失後重送。
- **觀測通道**：兩次 HTTP 回應
- **預期輸出**：均 201，同房、同原小華 receipt 與 youMemberId，成員恰為小明與小華，兩席相異。
- **必須不變**：小明的暱稱、會員識別和座位等於原值。
- **預期 Red**：重送回另一個小華 id。
- **需求依據**：FR-001、FR-016、US1-1

#### BE-03 房滿拒絕

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止第三名訪客取得房滿的等候房席位
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美 呼叫 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000003","code":"{code}","nickname":"小美"}`
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(roomId)`
- **預期輸出**：409、code=ROOM_FULL、message 有可讀原因。
- **必須不變**：兩個原席位與準備值等於送出前。
- **預期 Red**：回傳 201，或保存小美為有效席位。
- **需求依據**：FR-002、US1-2

#### BE-04 原身分才可準備

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止房外訪客替房內座位準備
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美 呼叫 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000008"}`
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403、code=ROOM_FORBIDDEN。
- **必須不變**：雙席 ready=false。
- **預期 Red**：任一席 ready 變成 true。
- **需求依據**：FR-016

#### BE-05 雙方準備才開局

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/{roomId}/ready`
- **意圖**：防止雙方準備競爭時重開一局
- **前置條件**：Fixture「雙席等候」；先手來源分別指定小明與小華，各用獨立房。
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/ready`，body `{"operationId":"00000000-0000-4000-8000-000000000004"}`，收到後併發兩份小華 `POST /api/online/rooms/{roomId}/ready` `{"operationId":"00000000-0000-4000-8000-000000000005"}`。
- **觀測通道**：三份 HTTP 回應及 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：小明回應為 waiting、只有小明 ready、game=null；小華兩份均 200 且收據等同，game 只有一個 ID、6×7 全空、moveCount=0、firstMemberId 與 currentMemberId 都等於本次指定人、turnNumber=1。
- **必須不變**：原成員識別、暱稱及席位相同。
- **預期 Red**：首席準備即出現局，或重送給不同棋局 ID。
- **需求依據**：FR-003、FR-016、US1-3

#### BE-06 原身分才可同步

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止房碼或已知房間識別給房外訪客房內狀態
- **前置條件**：Fixture「雙席等候」
- **輸入**：小美 呼叫 `POST /api/online/rooms/{roomId}/sync`
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(roomId)`
- **預期輸出**：403、code=ROOM_FORBIDDEN，整份回應不含席位或房內內容。
- **必須不變**：兩位成員有效席位相同。
- **預期 Red**：小美收到 room 或任一名玩家房內資料。
- **需求依據**：FR-011、FR-016

#### BE-07 合法落子與回合交接

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認的棋子浮在空格或未換手
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000010","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：200；receipt.move 為 (手1,欄1,底列1,紅)，room.game.moveCount=1、currentMemberId=小華、turnNumber=2，棋盤只有底列第 1 欄紅棋。保存恰有 (1,1)。
- **必須不變**：result=in_progress、winnerMemberId=null；room.game.id 等於開局 ID，room.members 內兩席的 id 與 assignedSeat 等於空盤棋局。
- **預期 Red**：棋子出現在頂列，或確認後仍輪到小明。
- **需求依據**：FR-004、FR-005、US1-4

#### BE-08 併發重送同一手

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止一手併發重送造成二次換手
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":"{gameId}","turnNumber":1,"columnNumber":1}` 以同識別及同內容併發兩次。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：兩份 200 的 receipt.move 相等且為 (1,1,1,紅)。首次持久讀恰有 (1,1)，棋盤只多一顆且下一手只換至小華。
- **必須不變**：原 gameId、result、winnerMemberId 相同。
- **預期 Red**：保存有兩手或下一手又回到小明。
- **需求依據**：FR-016、SC-003

#### BE-09 重用識別換欄被拒絕

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止另一個輸入劫用首次操作收據
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000010","gameId":"{gameId}","turnNumber":1,"columnNumber":2}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：409、code=OPERATION_CONFLICT。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：回 200 且把首次收據當作改欄請求的結果。
- **需求依據**：FR-016

#### BE-10 非當前玩家

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止小華搶先走第一手
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000010","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：409、code=WRONG_TURN。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：保存多出黃棋。
- **需求依據**：FR-005、US1-5

#### BE-11 錯誤手數

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止當前玩家提交舊手
- **前置條件**：Fixture「一手棋局」
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000011","gameId":"{gameId}","turnNumber":1,"columnNumber":2}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：409、code=STALE_TURN。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-12 滿欄

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 7 顆越過滿欄
- **前置條件**：Fixture「六手滿欄」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000012","gameId":"{gameId}","turnNumber":7,"columnNumber":3}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：409、code=COLUMN_FULL。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：欄 3 保存第 7 顆。
- **需求依據**：FR-005、US1-5

#### BE-13 欄位越界

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止越界欄被接受
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000013","gameId":"{gameId}","turnNumber":1,"columnNumber":0}`；各用獨立房另測 小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000013","gameId":"{gameId}","turnNumber":1,"columnNumber":8}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：400、code=INVALID_COLUMN。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：多保存一手。
- **需求依據**：FR-005、US1-5

#### BE-14 終局後落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止已確認終局再收新手
- **前置條件**：Fixture「七手紅方勝局」
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000014","gameId":"{gameId}","turnNumber":8,"columnNumber":2}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：409、code=GAME_FINISHED。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：原 7 手變成 8 手。
- **需求依據**：FR-005、US1-5

#### BE-15 房外行棋

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止外部憑證以被授權玩家身分落子
- **前置條件**：Fixture「空盤棋局」
- **輸入**：小美 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000015","gameId":"{gameId}","turnNumber":1,"columnNumber":1}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：403、code=ROOM_FORBIDDEN。
- **必須不變**：同局已保存棋步序列、先手、result 與勝方等於送出前基準；以棋步重建的盤面及手數相同。
- **預期 Red**：多保存一手。
- **需求依據**：FR-016

#### BE-16 任一方向連四判勝

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止合法連四未裁定勝方
- **前置條件**：Fixture「空盤棋局」；各列使用新房且依指定欄序預先提交終手前的所有合法手。
- **輸入**：將以下序列的最後一欄送至 `POST /api/online/rooms/{roomId}/moves`，operationId 用 O16，turnNumber 為序列長度，小明終手。方向與欄序：橫 1,1,2,2,3,3,4；直 1,2,1,2,1,2,1；一斜 1,2,2,3,7,3,3,4,7,4,6,4,4；另一斜 7,6,6,5,1,5,5,4,1,4,2,4,4。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：200；盤面保留新增的合法終手，status=finished、result=connect_four、winnerMemberId=小明，currentMemberId 與 turnNumber 均為 null，持久結果及勝方一致。
- **必須不變**：前面各手位置、已建 gameId 與先手相同。
- **預期 Red**：其中一個方向仍是 in_progress。
- **需求依據**：FR-006、US1-6

#### BE-17 滿盤無連四

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手被裁成錯誤結果
- **前置條件**：Fixture「空盤棋局」；依欄序 3,5,7,6,4,3,6,5,3,2,4,5,4,7,7,4,7,4,6,4,7,2,2,1,2,1,6,1,3,7,5,5,3,2,5,2,1,1,1,6,6 合法走完 41 手，雙方均未連四。
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000017","gameId":"{gameId}","turnNumber":42,"columnNumber":3}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：200；status=finished、moveCount=42、42 格全滿；result=draw、winnerMemberId=null，持久結果及勝方一致。
- **必須不變**：前 41 手位置及先手相同。
- **預期 Red**：result=connect_four。
- **需求依據**：FR-006、US1-6

#### BE-18 滿盤連四優先

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止第 42 手被裁成錯誤結果
- **前置條件**：Fixture「空盤棋局」；依欄序 1,2,7,2,3,5,7,6,6,2,2,6,2,5,3,6,7,5,3,3,4,4,5,7,2,3,1,6,4,5,1,1,4,1,5,1,7,3,4,4,7 合法走完 41 手，雙方均未連四。
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000018","gameId":"{gameId}","turnNumber":42,"columnNumber":6}`
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面
- **預期輸出**：200；status=finished、moveCount=42、42 格全滿；result=connect_four、winnerMemberId=小華，持久結果及勝方一致。
- **必須不變**：前 41 手位置及先手相同。
- **預期 Red**：result=draw。
- **需求依據**：FR-006、US1-6

#### BE-19 等候離開清準備及釋位

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止離房後剩餘玩家仍帶舊準備
- **前置條件**：Fixture「房主已準備的雙席」
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000019"}`；首次讀取後，小美以 `{"operationId":"00000000-0000-4000-8000-000000000020","code":"{code}","nickname":"小美"}` 加入。
- **觀測通道**：leave 回應；加入前 `OnlineRoomStore.members(roomId)`；小美 join 回應
- **預期輸出**：leave 為 200；首次讀取只有小明且 ready=false；小美 201 取得空席且雙席 ready=false、game=null。
- **必須不變**：小明的暱稱、會員識別及座位等於原值。
- **預期 Red**：首次讀取小明 ready=true，補位沿用舊的準備。
- **需求依據**：FR-007、US1-7

#### BE-20 末席離開後房碼失效

- **類型**：TDD Slice
- **介面／seam**：B3、B1／`POST /api/online/rooms/{roomId}/leave`、`POST /api/online/rooms/join`
- **意圖**：防止等候空房可被舊碼再次開啟
- **前置條件**：Fixture「單席等候」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000021"}`；小美用 `{"operationId":"00000000-0000-4000-8000-000000000022","code":"{code}","nickname":"小美"}` 加入。
- **觀測通道**：HTTP 回應及首次離開後 `OnlineRoomStore.members(roomId)`
- **預期輸出**：離開 200、members 為空，小美 404、code=ROOM_NOT_FOUND。
- **必須不變**：無。操作前沒有同一目標的可讀既有狀態。
- **預期 Red**：小美用舊碼加入成功。
- **需求依據**：FR-002、FR-007、US1-2、US1-7

#### FE-01 雙頁從建房玩到七手直連四

- **類型**：Acceptance Journey
- **介面／seam**：F1、F2／O1、O2
- **意圖**：防止兩個獨立頁面無法共享同一場七手棋局
- **前置條件**：Fixture「獨立雙頁」；指定小明先手。
- **輸入**：
  1. 小明選「線上雙人」，填「暱稱」小明，按「建立房間」。
  2. 小華選「線上雙人」，填「暱稱」小華與小明所見的「房碼」，按「加入房間」。
  3. 小明按「準備」。
  4. 小華按「準備」。
  5. 小明看見輪到自己後選第 1 欄。
  6. 小華看見輪到自己後選第 2 欄。
  7. 小明看見輪到自己後選第 1 欄。
  8. 小華看見輪到自己後選第 2 欄。
  9. 小明看見輪到自己後選第 1 欄。
  10. 小華看見輪到自己後選第 2 欄。
  11. 小明看見輪到自己後選第 1 欄。
- **觀測通道**：兩前景獨立頁面的房碼、席位、準備狀態、42 格盤面、手數、回合提示與各欄啟用狀態。
- **預期輸出**：
  1. 小明看見產生的房碼、自己的席位與「等待朋友加入」。
  2. 兩頁看到同一房碼及兩個各自的席位。
  3. 只小明已準備，尚無可落子棋盤。
  4. 兩頁看到一局空盤、0 手，僅小明可落子。
  5. 兩頁同為 1 手，新增第 1 欄底起第 1 列紅棋，只有小華看見「輪到你了」且可落子。
  6. 兩頁同為 2 手，新增第 2 欄底起第 1 列黃棋，只有小明看見「輪到你了」且可落子。
  7. 兩頁同為 3 手，新增第 1 欄底起第 2 列紅棋，只有小華看見「輪到你了」且可落子。
  8. 兩頁同為 4 手，新增第 2 欄底起第 2 列黃棋，只有小明看見「輪到你了」且可落子。
  9. 兩頁同為 5 手，新增第 1 欄底起第 3 列紅棋，只有小華看見「輪到你了」且可落子。
  10. 兩頁同為 6 手，新增第 2 欄底起第 3 列黃棋，只有小明看見「輪到你了」且可落子。
  11. 兩頁一致顯示第 7 手、第 1 欄底起第 4 顆紅棋及「小明獲勝」，所有欄鎖定。
- **必須不變**：加入後房碼、暱稱及席位保持一致；每步既有棋子留在原格。
- **預期 Red**：第 7 手後任一頁仍顯示可落子或勝方不一致。
- **需求依據**：FR-001、FR-003、FR-004、FR-005、FR-006、SC-001、US1-1、US1-3、US1-4、US1-6

#### FE-02 晚到舊盤無法回退

- **類型**：TDD Slice
- **介面／seam**：F2／對局同步畫面
- **意圖**：防止較低 revision 覆蓋已確認棋步
- **前置條件**：Fixture「雙頁一手棋局」；建局時保存此房小華的 0 手同步回應，雙頁均已顯示 1 手。另以獨立雙頁建另一房並保存其公開同步回應，小明與小華使用不同房間 ID。
- **輸入**：分別以獨立前提向原房小華頁晚送同房較低 revision 的 0 手快照、或另房帶不同 room.id 的空盤快照。每次先送達原房已確認 1 手的回應；待讀完盤面及欄位狀態才交付原房下一次同步回應。
- **觀測通道**：受測頁面在每次交付後、下一次同步前的盤面、手數、回合與欄可用狀態。
- **預期輸出**：仍顯示 1 手、第 1 欄底紅棋；小華有權落子，小明欄位停用。
- **必須不變**：盤面、手數及目前回合等於晚到回應前。
- **預期 Red**：盤面變空或又輪到小明。
- **需求依據**：FR-004、US1-4

#### FE-03 拒絕原因在加入表單可讀

- **類型**：TDD Slice
- **介面／seam**：F1／O1
- **意圖**：防止入房遭拒後沒有可理解原因
- **前置條件**：Fixture「獨立雙頁」。已關房組按 O1 由小明填暱稱「小明」建立單席房並保留房碼，再按「離開房間」。滿房組用同一建房流程、小華填「小華」及該組房碼後按「加入房間」，兩席均不準備。無此房組用當組測試庫未分配的 ZZZ999。
- **輸入**：小美選「線上雙人」，暱稱填小美，依次在獨立前提中填入已關閉房碼、格式合法且不存在的房碼 ZZZ999、以及滿房房碼，再按「加入房間」。
- **觀測通道**：加入區下方錯誤文字及原住客的座位顯示。
- **預期輸出**：關房與不存在房碼都顯示「找不到房間，或房碼已失效」；雙席房顯示「房間已滿」。
- **必須不變**：雙席房的原兩位房客座位保持。
- **預期 Red**：第三個頁面顯示房內席位或沒有對應錯誤文字。
- **需求依據**：FR-002、FR-007、US1-2

#### FE-04 既有模式均可對戰

- **類型**：TDD Slice
- **介面／seam**：F1／O5
- **意圖**：防止既有模式入口不再提供可走棋的棋盤
- **前置條件**：Fixture「獨立雙頁」
- **輸入**：分別按「同機雙人」及「人機對戰」；各選第 1 欄。同機由黃方再選第 2 欄；人機等待電腦完成第一手。
- **觀測通道**：可見模式、盤面、各欄可用狀態及席位。
- **預期輸出**：同機盤第 1 欄底紅、第 2 欄底黃；人機顯示玩家與電腦，電腦行棋中欄停用，完成後恰 2 顆棋且輪到玩家。
- **必須不變**：兩個獨立頁面的模式與棋步不互相覆蓋。
- **預期 Red**：點任一入口後沒有可操作盤，或人機只出現玩家的棋。
- **需求依據**：FR-017、US1-8

#### FE-05 線上桌遊配色及字體

- **類型**：TDD Slice
- **介面／seam**：F1、F2／線上房與棋盤
- **意圖**：防止線上房失去指定的桌遊視覺
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小華選第 2 欄以同時呈現兩種棋色。
- **觀測通道**：兩頁所見背景、棋盤及兩色棋子的實際樣式與字體。
- **預期輸出**：背景 #0B1630、棋盤 #15294B、紅 #F76472、黃 #FFD15C、字體堆疊 system-ui, -apple-system, BlinkMacSystemFont, sans-serif。
- **必須不變**：原有第 1 欄紅棋位置與樣式相同。
- **預期 Red**：畫面使用不同背景或棋色，或字體不是指定堆疊。
- **需求依據**：FR-018、US1-8

#### FE-06 對手 2 秒內看見確認棋步

- **類型**：TDD Slice
- **介面／seam**：F2、B3／O2 及週期同步
- **意圖**：防止已確認棋步超過 2 秒才出現在對手頁
- **前置條件**：Fixture「獨立雙頁」；建房、開局並指定小明先手，兩頁前景連線，無額外網路延遲。
- **輸入**：小明選第 1 欄；從其落子成功回應確認時記錄時間，到小華首次同時顯示 1 手、第 1 欄底紅棋及「輪到你了」為止。
- **觀測通道**：同一單調時間軸的成功回應事件與小華的可見盤面和回合。
- **預期輸出**：時間差 ≤2 秒且看到指定棋步及回合。
- **必須不變**：房間、兩席及先手與送手前相同。
- **預期 Red**：第 2 秒時仍只看到 0 手，或回合仍標成小明。
- **需求依據**：NFR-001、SC-002、US1-4

### US2 離線後在期限內續局

#### DB-05 同步以原時間辨認短暫離線

- **類型**：TDD Slice
- **介面／seam**：D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止同步把已達 5 秒的對手當作在線
- **前置條件**：Fixture「資料層一手棋局」；兩席 lastSeenAt=T。
- **輸入**：各用新房，小華以原摘要呼叫 sync(房 A, 小華摘要, Clock)，時鐘分別為 T+4.999999 秒與 T+5.000000 秒。
- **觀測通道**：sync 的 Membership.room.status，隨即 OnlineRoomStore.members(roomId) 及 OnlineRoomStore.savedGame(roomId)。
- **預期輸出**：4.999999 秒為 playing；5 秒為 paused。小華 lastSeenAt 等於呼叫時刻。
- **必須不變**：小明 lastSeenAt=T，保存棋步為 (1,1)。
- **預期 Red**：5 秒仍為 playing。
- **需求依據**：FR-009、US2-2

#### DB-06 未到期本人同步可續原席

- **類型**：TDD Slice
- **介面／seam**：D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **意圖**：防止重連期限前拒絕原玩家續局
- **前置條件**：Fixture「資料層一手棋局」；於 T+28 秒先以小華原摘要呼叫 sync(房 A, 小華摘要, Clock)，小明最後在線仍是 T。
- **輸入**：小明用原摘要呼叫 sync(房 A, 小明摘要, Clock)，時鐘固定 T+29.999999 秒。
- **觀測通道**：回傳 Membership.room、memberId，隨即 `OnlineRoomStore.members(roomId)` 與 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：playing；memberId 仍是小明，lastSeenAt 更新為 T+29.999999 秒。
- **必須不變**：小華 lastSeenAt=T+28 秒；棋局 ID、(1,1)、先手及 in_progress 保持。
- **預期 Red**：T+29.999999 秒已遭當作過期而不能續局。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### DB-07 達期限的落子拒絕仍提交應有終局

- **類型**：TDD Slice
- **介面／seam**：B2、D2、D3／`OnlineRoomStore.play`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止拒絕合法輪次落子時漏存應有的逾時終局。
- **前置條件**：使用下列資料層 Fixture，各組獨立。指定同步完成後、推進前，用 savedGame 與 members 確認 in_progress、原棋步、原成員與表列時間。只啟用隔離測試庫；從前置結束到首次取證，不啟動應用、不執行 assessRooms 或其他寫入操作。
- **輸入**：每組在 T+30 秒用 `play(房 A, 列示玩家的原摘要, On, Hn, Fixture 回傳的 gameId, 列示手數, 3, T+30 秒)`；操作值與對應 HTTP 情境如下。
  - BE-21：資料層二手棋局；小華於 T+29 秒以原摘要 sync(房 A, 小華摘要, Clock)，小明仍是 T。小明以 O61、H61 送第 3 手。
  - BE-22：資料層一手棋局；小華於 T+29 秒以原摘要同樣同步，小明仍是 T。小華以 O62、H62 送第 2 手。
  - BE-23：資料層一手棋局；兩席原時間為 T，均未同步。小華以 O63、H63 送第 2 手。
- **觀測通道**：play 結束後，立即從獨立資料庫連線唯讀 savedGame(房 A)、members(房 A)。即使 play 回報拒絕也執行首次讀取。
- **預期輸出**：BE-21 與 BE-22 對應組首次保存 result=timeout、winner=小華；BE-23 組首次保存 result=void、winner 為空。
- **必須不變**：棋局 ID、先手、原棋步、原席、兩席最後在線時間均等於各組基準。沒有提交第 3 欄。
- **預期 Red**：play 結束後 savedGame 仍為 in_progress、勝方為空，即使原 HTTP 組可能在排程後讀到終局。
- **需求依據**：FR-005、FR-010、FR-016、US2-4

#### DB-08 達期限的離房先提交應有終局

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.leave`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止離房交易漏存應有的逾時終局。
- **前置條件**：各組獨立使用 Fixture「資料層一手棋局」。前兩組小華於 T+29 秒以原摘要呼叫 sync(房 A, 小華摘要, Clock)，小明仍是 T；第三組兩人仍是 T。先以 savedGame 與 members 確認原棋局進行中及兩席時間。目標離房至首讀使用隔離測試庫，期間不啟動應用、不執行 assessRooms、sync 或其他寫入。
- **輸入**：T+30 秒固定 Clock。BE-25 對應組呼叫 leave(房 A, 小明摘要, O65, H65, Clock)；BE-26 組呼叫 leave(房 A, 小華摘要, O66, H66, Clock)；BE-27 組呼叫 leave(房 A, 小華摘要, O67, H67, Clock)。
- **觀測通道**：leave 結束後，立即從獨立資料庫連線唯讀 savedGame(房 A)、members(房 A)。即使 leave 回報拒絕也執行首次讀取。
- **預期輸出**：BE-25 組首次保存 timeout、小華勝，兩席仍在。BE-26 組首次保存 timeout、小華勝，members 只剩小明。BE-27 組首次保存 void、勝方為空，兩席仍在。
- **必須不變**：先手、棋局 ID、棋步恰為 (1,1)，仍在的席位及其時間同各組基準。
- **預期 Red**：仍讀到 in_progress，或在線小華的離房使保存結果為 resignation、小明勝。
- **需求依據**：FR-010、FR-016、US2-4

#### DB-09 到期時的原席同步提交裁定

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`OnlineRoomStore.sync`、`OnlineRoomStore.savedGame`、`OnlineRoomStore.members`
- **意圖**：防止原席同步讀到終局卻未提交裁定。
- **前置條件**：各組獨立使用 Fixture「資料層一手棋局」。在線及到期請求者兩組於 T+29 秒由小華同步一次；返回組由小華於 T+1 秒同步一次；雙到期組沒有額外同步。最後在線分別為小明 T、小華指定時刻或 T。先唯讀確認 in_progress 及時間；從前置結束至首讀，只有目標 sync 可寫入，應用及定時處理均未啟動。
- **輸入**：以 T+30 秒的 Clock 呼叫 sync(房 A, 原玩家摘要, Clock)。在線組及返回組由小華呼叫；到期請求者以及雙到期組由小明呼叫。
- **觀測通道**：sync 的 Membership 房間與棋局，以及緊接的獨立連線 savedGame(房 A)、members(房 A)。
- **預期輸出**：各組回傳 finished。在線組、到期請求者組和返回組首讀 timeout、勝方小華；雙到期組首讀 void、勝方為空。由小華同步的兩組存小華 lastSeenAt=T+30 秒；由小明同步的兩組小明 lastSeenAt 仍為 T。
- **必須不變**：小明原席及時間、棋局 ID、先手、(1,1) 保持。由小明同步的兩組，小華原席及時間和輸入前相同。
- **預期 Red**：Membership 回終局但首讀仍為 in_progress、勝方為空。
- **需求依據**：FR-010、FR-015、US2-4

#### BE-21 過期當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 過期當前玩家落子 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「二手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000061","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：拒絕卻沒有完成逾時裁定。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-22 在線當前玩家落子遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 在線當前玩家落子遇對手到期 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000062","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：409、code=GAME_FINISHED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：接受落子或讀不到逾時勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-23 雙方到期時落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 雙方到期時落子 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000063","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=void，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：拒絕落子後持久結果仍為 in_progress。
- **需求依據**：FR-010、FR-016、US2-4、FR-005

#### BE-24 尚未到期的離線當前玩家落子

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手到期時，把仍在期限內的離線當前玩家落子誤算成返回。
- **前置條件**：環境「時鐘」、Fixture「一手棋局」；小明最後在線為 T，小華於 T+1 秒持原 Bearer 呼叫 POST /api/online/rooms/{roomId}/sync。用 members 確認最後在線時間為 T、T+1 秒，savedGame 確認原局進行中。小華輪到第 2 手，第 3 欄可落；完成前置後兩席均不再同步。
- **輸入**：T+30 秒，小明恰到期，小華已離線 29 秒、仍在期限。小華持原 Bearer 呼叫 POST /api/online/rooms/{roomId}/moves，body `{"operationId":"00000000-0000-4000-8000-000000000064","gameId":"{gameId}","turnNumber":2,"columnNumber":3}`。
- **觀測通道**：落子 HTTP 回應，緊接 OnlineRoomStore.savedGame(roomId) 和 OnlineRoomStore.members(roomId)。首讀前不送任何其他命令或同步。
- **預期輸出**：409、code=GAME_PAUSED；首次保存 result=in_progress、勝方為空。
- **必須不變**：同局 ID、先手、保存棋步恰為 (1,1)；兩席仍為原成員，小明 lastSeenAt=T、小華 lastSeenAt=T+1 秒。
- **預期 Red**：把落子當成小華返回，首讀小華 lastSeenAt=T+30 秒，或首讀已成 timeout、小華勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-25 已過期者離房仍須逾時裁定

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 已過期者離房仍須逾時裁定 時未依原期限處理
- **前置條件**：環境「時鐘」、Fixture「一手棋局小華於 T+29 秒已同步」；前置完成後兩席都不再同步。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000065"}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=timeout，勝方=小華。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：改作 resignation 或留下 in_progress。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-26 在線者離房遇對手到期

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 在線者離房遇對手到期 時未依原期限處理
- **前置條件**：環境「時鐘」、Fixture「一手棋局小華於 T+29 秒已同步」；前置完成後兩席都不再同步。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000066"}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；首次保存 timeout、勝方小華；room=null；members 只剩原席小明。
- **必須不變**：保存棋步序列和先手等於輸入前。小明仍是原席，lastSeenAt=T。
- **預期 Red**：即使已到期仍讓小華認輸，原本過期的小明勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-27 雙方到期時離房

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 雙方到期時離房 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000067"}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=void，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：拒絕後仍保存 in_progress，或誤判認輸。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-28 尚未到期的離線玩家從暫停局離開

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 尚未到期的離線玩家從暫停局離開 時未依原期限處理
- **前置條件**：環境「時鐘」、Fixture「一手棋局小華於 T+1 秒已同步」；前置完成後兩席都不再同步。
- **輸入**：T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000068"}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：200；首次保存 resignation、勝方小明；room=null；members 只剩原席小明。
- **必須不變**：保存棋步序列和先手等於輸入前。小明仍是原席，lastSeenAt=T。
- **預期 Red**：把非同步離開當作在線，將已過期的小明判負。
- **需求依據**：FR-010、FR-016、US2-4、FR-008

#### BE-29 過期者離房時對手還有返回時間

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止 過期者離房時對手還有返回時間 時未依原期限處理
- **前置條件**：環境「時鐘」、Fixture「一手棋局小華於 T+1 秒已同步」；前置完成後兩席都不再同步。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000069"}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=in_progress，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：把過期離開當成認輸並提前判勝。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-30 過期當前玩家落子時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B2／`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止 過期當前玩家落子時對手還可返回 時未依原期限處理
- **前置條件**：環境「時鐘」與Fixture「二手棋局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。
- **輸入**：T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000070","gameId":"{gameId}","turnNumber":3,"columnNumber":3}`。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；並於第一個房內同步之前讀 `OnlineRoomStore.members(roomId)`。
- **預期輸出**：403、code=RECONNECT_EXPIRED；首次保存 result=in_progress，勝方=空。
- **必須不變**：保存棋步序列和先手等於輸入前。兩席及時間不變。
- **預期 Red**：把過期落子當成恢復並接受棋步。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-31 5 秒暫停拒絕合法輪次的落子

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/sync`、`POST /api/online/rooms/{roomId}/moves`
- **意圖**：防止對手剛達暫離門檻仍接受己方落子
- **前置條件**：環境「時鐘」與 Fixture「一手棋局」；兩席於 T 均在線。小華於 T+4 秒持原 Bearer 同步一次，其回應 status=playing。以 members 確認兩席時間為 T、T+4 秒；其後兩席均不再同步。
- **輸入**：T+5 秒，小華持原 Bearer 向 POST /api/online/rooms/{roomId}/moves 送 `{"operationId":"00000000-0000-4000-8000-000000000074","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`。
- **觀測通道**：moves HTTP 回應；緊接 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，首讀前不送其他命令。
- **預期輸出**：409、code=GAME_PAUSED。首次保存只有第 1 手，result=in_progress、勝方為空。
- **必須不變**：同局 ID、先手、棋步及已保存的棋局結果與勝方等於送出前。兩席 lastSeenAt 分別為 T 與 T+4 秒。
- **預期 Red**：回 200 並保存第 2 手，即使小明已離線整 5 秒。
- **需求依據**：FR-009、US2-2

#### BE-32 主動認輸及重送

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止對局中的離開漏存對手獲勝
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明 呼叫 `POST /api/online/rooms/{roomId}/leave`，body `{"operationId":"00000000-0000-4000-8000-000000000075"}`；首次持久讀後原憑證以同操作 ID 重送。
- **觀測通道**：命令回應及緊接的 `OnlineRoomStore.savedGame(roomId)`，以已提交棋步重建盤面；兩次 HTTP 回應。
- **預期輸出**：兩份 200、原收據相同、room=null；首次及重送後均保存 resignation、winner=小華。
- **必須不變**：保存棋步仍為 (1,1)，先手仍為小明。
- **預期 Red**：首讀 in_progress 或重送覆寫勝方。
- **需求依據**：FR-008、FR-015、FR-016、US2-1

#### BE-33 到期前服務重啟回原席

- **類型**：TDD Slice
- **介面／seam**：B3、D2、D3／`POST /api/online/rooms/{roomId}/sync`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止重啟遺失最後已確認手數與在線期限
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T+28 秒小華同步，小明保持 T；保存兩席時間及在先棋局回應。
- **輸入**：停止服務、用同一資料庫啟動；新服務在 T+29.999999 秒先以唯讀取證，再由小明持原頁憑證同步。
- **觀測通道**：`OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)` 與新服務第一個 sync 回應
- **預期輸出**：重啟後、同步前兩席時間仍為 T、T+28 秒；小明取得 200，同一 room.id、youMemberId、game.id，moveCount=1、底列第 1 欄紅、輪到小華、in_progress，status=playing。
- **必須不變**：先手、既有棋步、會員識別及房碼等於重啟前。
- **預期 Red**：同步回空盤；或小明錯失原座位。
- **需求依據**：FR-010、FR-011、FR-015、US2-3

#### BE-34 31 秒才回來不能重設原結局

- **類型**：TDD Slice
- **介面／seam**：B3／`POST /api/online/rooms/{roomId}/sync`
- **意圖**：防止已作廢棋局在服務重啟後被重新啟用
- **前置條件**：環境「時鐘」、Fixture「一手棋局」；兩席於 T 後不再同步。停止 HTTP 應用後，在同一測試庫以 OnlineRoomStore.assessRooms(Clock 固定 T+30 秒) 執行一次定時評估。在沒有其他命令時以 savedGame 確認已保存 void、勝方為空，members 確認兩席仍為 T。
- **輸入**：同庫重啟後 T+31 秒，小明與小華各持原憑證同步。
- **觀測通道**：HTTP 回應與每個同步前後 `OnlineRoomStore.savedGame(roomId)`、`OnlineRoomStore.members(roomId)`
- **預期輸出**：均為 200；兩次 status=finished、game.result=void、winnerMemberId=null、canAct=false。
- **必須不變**：原兩席 lastSeenAt=T，棋步序列及作廢裁定相同。
- **預期 Red**：同步回 playing 或兩席之一的 lastSeenAt 再次更新。
- **需求依據**：FR-010、FR-011、FR-015、FR-016、US2-4

#### BE-35 房碼不能在對局後接管

- **類型**：TDD Slice
- **介面／seam**：B1／`POST /api/online/rooms/join`
- **意圖**：防止持房碼的訪客取代暫離玩家
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；T+5 秒小華同步使對局暫停。
- **輸入**：小美 呼叫 `POST /api/online/rooms/join`，body `{"operationId":"00000000-0000-4000-8000-000000000076","code":"{code}","nickname":"小明"}`
- **觀測通道**：HTTP 回應及 `OnlineRoomStore.members(roomId)`
- **預期輸出**：409、code=ROOM_UNAVAILABLE；回應未交付原席位。
- **必須不變**：小明與小華的會員識別、兩席與最後在線值相同。
- **預期 Red**：回 201 並改派小明的原座位。
- **需求依據**：FR-011、FR-016、US2-3

#### BE-36 落子不能確認在線

- **類型**：TDD Slice
- **介面／seam**：B2、D3／`POST /api/online/rooms/{roomId}/moves`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止合法落子在期限前偷偷續期
- **前置條件**：環境「時鐘」與Fixture「一手棋局」；雙席最後在線=T，無前景輪詢。
- **輸入**：小華 呼叫 `POST /api/online/rooms/{roomId}/moves`，body `{"operationId":"00000000-0000-4000-8000-000000000077","gameId":"{gameId}","turnNumber":2,"columnNumber":2}`，在 T+4 秒提交。
- **觀測通道**：HTTP 回應及下一次同步前的 `OnlineRoomStore.members(roomId)`
- **預期輸出**：200，確認第 2 手；小華 lastSeenAt=T。
- **必須不變**：小明 lastSeenAt=T、棋局身份及首手相同。
- **預期 Red**：落子回 200 但小華 lastSeenAt=T+4 秒。
- **需求依據**：FR-010

#### BE-37 不同操作搶終局只能保存一次

- **類型**：TDD Slice
- **介面／seam**：B2、B3／`POST /api/online/rooms/{roomId}/moves`、`POST /api/online/rooms/{roomId}/leave`
- **意圖**：防止臨界最後一手改寫已提交的終局
- **前置條件**：Fixture「紅方直連四前六手」；時鐘固定 T，兩席仍在線。
- **輸入**：小明持原 Bearer 向 POST /api/online/rooms/{roomId}/moves 送 `{"operationId":"00000000-0000-4000-8000-000000000078","gameId":"{gameId}","turnNumber":7,"columnNumber":1}`，向 POST /api/online/rooms/{roomId}/leave 送 `{"operationId":"00000000-0000-4000-8000-000000000079"}`。用三個獨立房，分別併發、落子回應及首讀完成後才離房、離房回應及首讀完成後才落子。所有組時間皆固定 T，第一個回應至最後首讀間無別的客戶端操作。
- **觀測通道**：兩個 HTTP 回應以及 OnlineRoomStore.savedGame(roomId)。有順序的兩組在第一個回應後、第二個請求前首讀，再於第二個回應後讀一次。
- **預期輸出**：落子先提交時，首次和末次皆為 7 手、connect_four、小明勝；離房先提交時皆為 6 手、resignation、小華勝，後送落子被拒。併發組只接受上述兩個最終組合，落子成功須對應 7 手。任何成功回傳的終局結果須等於已保存裁定。
- **必須不變**：首 6 手棋步、棋局 id、先手相同。
- **預期 Red**：首讀已為 connect_four、小明勝，離房後卻變為 resignation、小華勝；或離房後首讀為 resignation，後送落子覆寫該裁定。
- **需求依據**：FR-006、FR-008、FR-016

#### FE-07 獨立雙頁斷線後返回或到期

- **類型**：Acceptance Journey
- **介面／seam**：F3、F2／O2、O3
- **意圖**：防止原頁無法恢復棋局或無法看到到期裁定
- **前置條件**：Fixture「雙頁一手棋局」；相互獨立的復原組與到期組；時鐘 T，雙頁完成最後一次有效同步後停住小明連線。
- **輸入**：
  1. 控制業務時間至 T+5 秒，讓小華同步，嘗試操作第 2 欄。
  2. 復原組在 T+29 秒回到原小明頁面並重整，在小華同步確認仍在線時讓小明以原身分返回。
  3. 到期組維持小明離線，小華先於 T+29 秒確認在線，再在 T+30 秒接收最新狀態。
- **觀測通道**：兩份獨立房的小華畫面與原小明畫面；公開同步回應的房、席、game.id 供比對。
- **預期輸出**：
  1. 小華看到「等待重連」，棋盤鎖定，仍顯示原 1 手。
  2. 兩頁回同房、原席、同局、第 1 欄底紅 1 手，僅小華可以走第 2 手。
  3. 原小華頁顯示其勝方與對手重連逾時，棋盤鎖定且仍 1 手。
- **必須不變**：所有分支既有棋盤、房碼、暱稱、席位與手數相同。
- **預期 Red**：原頁重整取得新座位，或到期組仍可走棋。
- **需求依據**：FR-009、FR-010、FR-011、FR-015、US2-2、US2-3、US2-4

#### FE-08 離開確認並顯示認輸

- **類型**：TDD Slice
- **介面／seam**：F3／O3
- **意圖**：防止對手離房之後另一頁仍可落子
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小明點「離開房間」並確認「離開將判為認輸」。
- **觀測通道**：小明確認提示與小華結果、棋盤及欄位啟用狀態。
- **預期輸出**：小華看見「小華獲勝。小明已認輸」，所有欄鎖定。
- **必須不變**：小華的 1 手棋盤位置與手數保持。
- **預期 Red**：小華看到的第 2 欄仍可按。
- **需求依據**：FR-008、US2-1

#### FE-09 兩席皆逾時的可見終局

- **類型**：TDD Slice
- **介面／seam**：F3／O3
- **意圖**：防止兩席逾時的原頁仍顯示可重連
- **前置條件**：Fixture「雙頁一手棋局」；兩席在 T 最後同步，隔離兩頁至 T+30 秒。
- **輸入**：在 T+30 秒恢復連線並以原身分同步。
- **觀測通道**：原兩頁的可見結果及棋盤；各次同步回應。
- **預期輸出**：兩頁均顯示「對局作廢。雙方重連均已逾時」，所有欄鎖定。
- **必須不變**：原有席位與已確認 1 手棋盤保持。
- **預期 Red**：原頁顯示 playing 或其中一方錯誤獲勝。
- **需求依據**：FR-010、US2-4

### US3 在同一房間交換訊息

#### BE-38 合法訊息與遞增順序

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止房內兩頁讀出不同的訊息序列
- **前置條件**：Fixture「一手棋局」
- **輸入**：小明傳 `{"operationId":"00000000-0000-4000-8000-000000000080","messageText":"好"}`，確認後小華傳 `{"operationId":"00000000-0000-4000-8000-000000000081","messageText":"😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀😀"}`。
- **觀測通道**：兩次送出回應、兩個成員的 GET messages 回應與送出前後 `OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：均 200；兩頁各讀到恰兩筆，以序號 1、2 排列，發訊者及暱稱依序是小明、小華，原字串逐碼位相同。
- **必須不變**：原棋步 (1,1)、棋盤、下一手（小華）及 in_progress 不變。
- **預期 Red**：兩個清單排序不同，或正好 100 個單碼位的內容被拒絕。
- **需求依據**：FR-012、FR-013、FR-015、SC-005、US3-1

#### BE-39 空白與超長都被隔離在清單外

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止不合格文字污染原清單
- **前置條件**：Fixture「保存兩則訊息的對局」
- **輸入**：小華用獨立前提分別傳 `{"operationId":"00000000-0000-4000-8000-000000000082","messageText":"  "}` 與 `{"operationId":"00000000-0000-4000-8000-000000000083","messageText":"好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好好"}`。
- **觀測通道**：HTTP 回應及小明透過 `GET /api/online/rooms/{roomId}/messages` 取得的有序 messages
- **預期輸出**：兩組都 400；空白 code=MESSAGE_BLANK，超長 code=MESSAGE_TOO_LONG；兩個 message 均有可理解原因。
- **必須不變**：小明讀到的有序 messages 等於送出前基準。
- **預期 Red**：回 200，或原兩筆外多出無效訊息。
- **需求依據**：FR-013、US3-2

#### BE-40 房外不能讀取

- **類型**：TDD Slice
- **介面／seam**：B4／`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止持房碼的訪客看見房內文字
- **前置條件**：Fixture「保存兩則訊息的對局」
- **輸入**：只有房碼及已知 roomId 的小美 呼叫 `GET /api/online/rooms/{roomId}/messages`
- **觀測通道**：小美的 HTTP 回應及小明的 GET messages 回應。
- **預期輸出**：小美 403、code=ROOM_FORBIDDEN，整份回應含 0 則房內訊息且沒有兩筆原文。
- **必須不變**：小明讀到的有序 messages 等於送出前基準。
- **預期 Red**：403 仍夾帶原訊息，或回 200 並返回其中一筆。
- **需求依據**：FR-013、SC-005、US3-2

#### BE-41 房外不能寫入

- **類型**：TDD Slice
- **介面／seam**：B4／`POST /api/online/rooms/{roomId}/messages`
- **意圖**：防止錯誤身分把內容寫進既有清單
- **前置條件**：Fixture「保存兩則訊息的對局」
- **輸入**：小美 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000084","messageText":"訪客"}`
- **觀測通道**：HTTP 回應及小明透過 `GET /api/online/rooms/{roomId}/messages` 取得的有序 messages
- **預期輸出**：403、code=ROOM_FORBIDDEN，回應不含房內資料。
- **必須不變**：小明讀到的有序 messages 等於送出前基準。
- **預期 Red**：錯誤回應雖正確，唯讀清單仍新增「訪客」。
- **需求依據**：FR-013、FR-016、US3-2

#### BE-42 同一則訊息只提交一次

- **類型**：TDD Slice
- **介面／seam**：B4、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止重送訊息被當作新操作
- **前置條件**：Fixture「保存兩則訊息的對局」
- **輸入**：小華併發提交兩份 `{"operationId":"00000000-0000-4000-8000-000000000085","messageText":"再下一手"}`，收到後增加一次同內容同識別重送。
- **觀測通道**：全部 HTTP 回應；兩個成員各自 GET messages；`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：三次均 200，receipt.message 相同，序號為 3，清單恰新增一筆且序號 3。
- **必須不變**：前兩個訊息的文字及序號、原棋步和先手相同。
- **預期 Red**：清單有 4 筆以上或三份的原收據不同。
- **需求依據**：FR-012、FR-015、FR-016

#### BE-43 聊天不構成確認在線

- **類型**：TDD Slice
- **介面／seam**：B4、D3／`POST /api/online/rooms/{roomId}/messages`、`OnlineRoomStore.members(roomId)`
- **意圖**：防止發訊或讀取暗中延長會員期限
- **前置條件**：Fixture「保存兩則訊息的對局」；兩席 T 最後確認在線，無前景同步。
- **輸入**：T+4 秒由小華送 `{"operationId":"00000000-0000-4000-8000-000000000086","messageText":"我回來了"}`，立即唯讀確認時間，再由小華 GET messages，緊接再唯讀。
- **觀測通道**：兩個 HTTP 回應，兩次 `OnlineRoomStore.members(roomId)`、`OnlineRoomStore.savedGame(roomId)`
- **預期輸出**：送與讀均 200；兩次小華 lastSeenAt 都等於 T。
- **必須不變**：原棋步、先手及小明 lastSeenAt=T。
- **預期 Red**：送出或 GET 後小華 lastSeenAt 變成 T+4 秒。
- **需求依據**：FR-010、FR-012

#### BE-44 到期發訊者

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期發訊者 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000074","messageText":"到點"}`。
- **觀測通道**：POST 回應、緊接 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，其後由仍有會籍的小華 GET messages。任何 sync 皆在取證之後。
- **預期輸出**：403、code=RECONNECT_EXPIRED；保存 result=timeout，勝方=小華。有效席位可讀的清單恰是原兩筆。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：保存結果與上述不同，或送訊令發送者的 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-45 到期時在線對手發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期時在線對手發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+29 秒持原憑證同步，lastSeenAt=T+29 秒。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000075","messageText":"到點"}`。
- **觀測通道**：POST 回應、緊接 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，其後由仍有會籍的小華 GET messages。任何 sync 皆在取證之後。
- **預期輸出**：200；保存 result=timeout，勝方=小華。訊息收據及 GET 都是第 3 筆、發送者小華、原文「到點」；room.status=finished。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。原兩筆及其順序、原作者保持。
- **預期 Red**：保存結果與上述不同，或送訊令發送者的 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-46 兩席到期的發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 兩席到期的發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華最後在線也是 T。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000076","messageText":"到點"}`。
- **觀測通道**：POST 拒絕回應，以及緊接的 OnlineRoomStore.savedGame(roomId) 和 OnlineRoomStore.members(roomId)。兩席均到期，無有效成員可用 GET 驗證清單。
- **預期輸出**：403、code=RECONNECT_EXPIRED；保存 result=void，勝方=空。拒絕回應未交付訊息。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：保存結果與上述不同，或送訊令發送者的 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-47 另一席到期時仍在期限內的離線者發訊

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 另一席到期時仍在期限內的離線者發訊 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。
- **輸入**：時間固定 T+30 秒，小華 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000077","messageText":"到點"}`。
- **觀測通道**：POST 回應、緊接 OnlineRoomStore.savedGame(roomId) 與 OnlineRoomStore.members(roomId)，其後由仍有會籍的小華 GET messages。任何 sync 皆在取證之後。
- **預期輸出**：200；保存 result=in_progress，勝方=空。訊息收據及 GET 都是第 3 筆、發送者小華、原文「到點」；room.status=paused。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。原兩筆及其順序、原作者保持。
- **預期 Red**：保存結果與上述不同，或送訊令發送者的 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4、FR-012

#### BE-48 到期者發訊時對手還可返回

- **類型**：TDD Slice
- **介面／seam**：B4、D3、D4／`POST /api/online/rooms/{roomId}/messages`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止 到期者發訊時對手還可返回 時發訊被當成續局
- **前置條件**：環境「時鐘」與Fixture「保存兩則訊息的對局」；T 時已確認全部棋步，小明最後在線為 T，小華於 T+1 秒持原憑證同步，lastSeenAt=T+1 秒。
- **輸入**：時間固定 T+30 秒，小明 呼叫 `POST /api/online/rooms/{roomId}/messages`，body `{"operationId":"00000000-0000-4000-8000-000000000078","messageText":"到點"}`。
- **觀測通道**：POST 拒絕回應，緊接 OnlineRoomStore.savedGame(roomId)、OnlineRoomStore.members(roomId)；其後只由仍具資格的小華 GET messages。任何 sync 皆在取證之後。
- **預期輸出**：403、code=RECONNECT_EXPIRED；保存 result=in_progress，勝方=空。有效席位可讀的清單恰是原兩筆。
- **必須不變**：兩席 lastSeenAt、原棋步、先手與棋局 ID 同輸入前。
- **預期 Red**：保存結果與上述不同，或送訊令發送者的 lastSeenAt 變成 T+30 秒。
- **需求依據**：FR-010、FR-016、US2-4

#### BE-49 終局與聊天跨重啟保存

- **類型**：TDD Slice
- **介面／seam**：B3、B4、D2、D4／`POST /api/online/rooms/{roomId}/sync`、`GET /api/online/rooms/{roomId}/messages`
- **意圖**：防止只在程序記憶體留住最終局與聊天
- **前置條件**：Fixture「保存兩則訊息的對局」；小華主動離開，依已驗證 leave 行為保存小明勝；小明原席仍有效。
- **輸入**：在時間固定的 T 停止並同資料庫重啟服務；小明持原憑證先 GET messages，再同步房間。
- **觀測通道**：重啟前後的 GET messages、`OnlineRoomStore.savedGame(roomId)`、以及原席位的 sync 回應。
- **預期輸出**：GET 依序回原兩筆且作者未遺失；sync 為同房、原席、同局、1 手、底列第 1 欄紅棋，保存和回應均為 resignation、勝方小明。
- **必須不變**：房碼、原席位、棋步、先手、終局及訊息順序等於重啟前。
- **預期 Red**：局已恢復但訊息清單在重啟後變空。
- **需求依據**：FR-011、FR-015、SC-004

#### FE-10 房內交換訊息與原頁重整

- **類型**：Acceptance Journey
- **介面／seam**：F4、F3／O4、原分頁返回
- **意圖**：防止兩席重整後看到不同訊息與舊盤
- **前置條件**：Fixture「雙頁一手棋局」；小美另開第三個房外頁面。
- **輸入**：
  1. 小明輸入並傳送「你好」。
  2. 小華輸入並傳送「輪到我」；小美用自己的身分請求同一房的訊息。
  3. 小華在原頁重整，期限內以原身分回房。
- **觀測通道**：三個頁面的可見聊天內容、作者與相對順序，房外 GET 回應，兩成員頁的座位、棋盤及回合。
- **預期輸出**：
  1. 小明及小華都看到小明的「你好」一次。
  2. 兩位成員都依序看到小明「你好」、小華「輪到我」，小美 403、不包含任何該房訊息。
  3. 小華回同一房及原席，與小明所見的兩筆文字、作者及順序一致，仍是第 1 欄底紅棋、1 手、小華可行棋。
- **必須不變**：房間、座位、盤面、手數及輪替均保持。
- **預期 Red**：重整後失去一筆訊息、顛倒順序或回到空盤。
- **需求依據**：FR-012、FR-013、FR-015、SC-004、SC-005、US3-1、US3-2

#### FE-11 聊天顯示原樣文字

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止把訊息標記當成格式解讀
- **前置條件**：Fixture「雙頁一手棋局」
- **輸入**：小明在聊天輸入 <b>將軍</b> 並傳送。
- **觀測通道**：小華聊天清單顯示的文字及該筆內容的可見結構。
- **預期輸出**：可見完整文字 <b>將軍</b>，以普通文字顯示。
- **必須不變**：棋盤、手數及下一手小華不變。
- **預期 Red**：只顯示粗體「將軍」而沒有角括號文字。
- **需求依據**：FR-014、US3-3

#### FE-12 不合規文字仍可修正

- **類型**：TDD Slice
- **介面／seam**：F4／O4
- **意圖**：防止輸入遭拒後收不到原因提示
- **前置條件**：Fixture「雙頁一手棋局」；先傳並確認原訊息「你好」。
- **輸入**：兩個獨立前提中，小華分別輸入兩個空格及 101 個「好」後嘗試傳送。
- **觀測通道**：小華輸入區錯誤文字、原草稿與兩頁訊息清單。
- **預期輸出**：對應顯示「請輸入訊息」或「訊息最多 100 字」。
- **必須不變**：草稿維持輸入原值；兩頁清單仍只含小明的「你好」。
- **預期 Red**：空白送出沒有提示，或超長輸入覆蓋原訊息。
- **需求依據**：FR-013、US3-2

## NFR 涵蓋

| NFR | 內容 | 涵蓋方式 | 案例 | 理由 |
| --- | ---- | -------- | ---- | ---- |
| NFR-001 | 落子確認成功後 2 秒內，對手看見棋步與新回合 | TDD Slice 的單次時間斷言 | FE-06 | 規格給每次確認的固定門檻。 |

## 需求涵蓋

| 需求 | User Story | 案例 |
| ---- | ---------- | ---- |
| FR-001 | US1 | BE-01、BE-02、DB-01、FE-01 |
| FR-002 | US1 | BE-03、BE-20、DB-02、FE-03 |
| FR-003 | US1 | BE-05、DB-03、FE-01 |
| FR-004 | US1 | BE-07、FE-01、FE-02 |
| FR-005 | US1、US2 | BE-07、BE-10、BE-11、BE-12、BE-13、BE-14、BE-23、DB-04、FE-01、DB-07 |
| FR-006 | US1、US2 | BE-16、BE-17、BE-18、BE-37、FE-01 |
| FR-007 | US1 | BE-19、BE-20、FE-03 |
| FR-008 | US2 | BE-28、BE-32、BE-37、FE-08 |
| FR-009 | US2 | BE-31、DB-05、FE-07 |
| FR-010 | US2、US3 | BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-33、BE-34、BE-36、BE-43、BE-44、BE-45、BE-46、BE-47、BE-48、DB-06、FE-07、FE-09、DB-07、DB-08、DB-09 |
| FR-011 | US1、US2、US3 | BE-06、BE-33、BE-34、BE-35、BE-49、DB-06、FE-07 |
| FR-012 | US3 | BE-38、BE-42、BE-43、BE-45、BE-47、FE-10 |
| FR-013 | US3 | BE-38、BE-39、BE-40、BE-41、FE-10、FE-12 |
| FR-014 | US3 | FE-11 |
| FR-015 | US1、US2、US3 | BE-32、BE-33、BE-34、BE-38、BE-42、BE-49、DB-01、DB-03、DB-04、DB-06、FE-07、FE-10、DB-09 |
| FR-016 | US1、US2、US3 | BE-02、BE-04、BE-05、BE-06、BE-08、BE-09、BE-15、BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-32、BE-34、BE-35、BE-37、BE-41、BE-42、BE-44、BE-45、BE-46、BE-47、BE-48、DB-01、DB-02、DB-03、DB-04、DB-07、DB-08 |
| FR-017 | US1 | FE-04 |
| FR-018 | US1 | FE-05 |
| NFR-001 | US1 | FE-06 |
| SC-001 | US1 | FE-01 |
| SC-002 | US1 | FE-06 |
| SC-003 | US1 | BE-08、DB-04 |
| SC-004 | US3 | BE-49、FE-10 |
| SC-005 | US3 | BE-38、BE-40、FE-10 |
| US1-1 | US1 | BE-01、BE-02、FE-01 |
| US1-2 | US1 | BE-03、BE-20、FE-03 |
| US1-3 | US1 | BE-05、FE-01 |
| US1-4 | US1 | BE-07、FE-01、FE-02、FE-06 |
| US1-5 | US1 | BE-10、BE-11、BE-12、BE-13、BE-14 |
| US1-6 | US1 | BE-16、BE-17、BE-18、FE-01 |
| US1-7 | US1 | BE-19、BE-20 |
| US1-8 | US1 | FE-04、FE-05 |
| US2-1 | US2 | BE-32、FE-08 |
| US2-2 | US2 | BE-31、DB-05、FE-07 |
| US2-3 | US2 | BE-33、BE-35、DB-06、FE-07 |
| US2-4 | US2、US3 | BE-21、BE-22、BE-23、BE-24、BE-25、BE-26、BE-27、BE-28、BE-29、BE-30、BE-34、BE-44、BE-45、BE-46、BE-47、BE-48、FE-07、FE-09、DB-07、DB-08、DB-09 |
| US3-1 | US3 | BE-38、FE-10 |
| US3-2 | US3 | BE-39、BE-40、BE-41、FE-10、FE-12 |
| US3-3 | US3 | FE-11 |

- FR-017、FR-018、NFR-001、SC-001、SC-002 由瀏覽器量度指定模式或可見狀態，後端回應無法斷言畫面內容及延遲。
- FR-016、SC-003 的交易競合由後端驗證，瀏覽器按鈕及傳輸時機不足以穩定安排同操作併發。FR-005 的無效手由後端斷言，畫面已阻止無資格送出。
- 只由後端驗證的到期命令、續期時間、保存與併發分支，需要原始命令回應和資料唯讀取證。頁面用 FE-07～09 驗證等待、續局及終局；該組無法觀察交易寫入者。FR-017、FR-018、FR-014 的模式、樣式及文字呈現由瀏覽器驗證；HTTP 無畫面。
- FR-013 的輸入回饋由畫面驗證，房外鑑權由 HTTP 驗證。FR-014 的渲染由瀏覽器驗證，HTTP 文字回應不足以確認其畫面呈現。

## 風險與未涵蓋

- HTTP 服務與頁面可能有排程在命令與首讀之間完成裁定。本地參考無證據可停排程並維持原接線，也無寫入者紀錄。DB-07／08／09 只確認公開 Store 邊界的命令歸因。BE-44～46 缺獨立的發訊交易或排程歸因能力，僅確認 HTTP 回應、到首讀已保存的終局及可觀察的訊息效果。固定時鐘不能隔離排程。
- BE-24／29／30／31／48 可確認拒絕、未新增棋步或未改結果，以及能唯讀的席位與時間，缺少公開唯讀的持久 room.status，無法確定命令於回應前保存了 paused。BE-47 能從成功快照看見 paused，仍無法證明誰已保存。若先同步求證，該同步可能補寫狀態。BE-46 兩席均無讀取資格，無法以訊息清單排除拒絕後暗寫；現有公開資料唯讀介面不回傳訊息。
- BE-37 的順序對照確認兩個固定先後都保留首次終局；併發組只確認可接受結果集合。若競合期間短暫出現後又恢復的非法結果未出現在回應或首讀，現有邊界缺少完整交易順序與中途觀測證據。

- 只用參考宣告及規劃文件描述待建能力，應用接線、排程實際啟用及效能需待實作執行。格式查核只驗文件。
- FE-06 驗證指定本機條件及一次確認，規格未定義統計比例。外部網路延遲及抽籤分布沒有門檻。
- FR-017 驗證兩個既有模式的入口、基本輪替及電腦回合。既有人機策略細節的樣本和判準未隨規劃提供。
- HTTP 錯誤只比對合約已列的狀態與代碼及提示存在。除 UI 計畫給定的文字，合約沒有固定 message 原文。
- 隔離環境缺少可實證的儲存部分失敗注入點及指定故障時點；交易回滾的故障情境未涵蓋。
